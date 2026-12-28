#!/usr/bin/env python3
import argparse
import json
import mimetypes
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from tenant_config import (  # noqa: E402
    BANK_PATH,
    DEFAULT_TENANT,
    filter_dalil_for_tenant,
    get_tenant_history_path,
    get_tenant_output_root,
    list_tenant_slugs,
    load_tenant_config,
)

RENDER_SCRIPT = ROOT_DIR / ".agents" / "skills" / "meta-post-renderer" / "scripts" / "render_post.py"
QA_SCRIPT = ROOT_DIR / ".agents" / "skills" / "qa-editor-manhaj" / "scripts" / "qa_check.py"
REGISTRY_SCRIPT = ROOT_DIR / ".agents" / "skills" / "dalil-validator" / "scripts" / "dalil_registry.py"

WIB = timezone(timedelta(hours=7))


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def pick_dalil(cfg: dict, requested_id: str | None) -> dict:
    bank = json.loads(BANK_PATH.read_text(encoding="utf-8")).get("dalil", [])
    scoped = filter_dalil_for_tenant(bank, cfg)
    history_path = get_tenant_history_path(cfg["slug"])
    history = json.loads(history_path.read_text(encoding="utf-8")).get("posts", []) if history_path.exists() else []
    used_ids = {p["dalil_id"] for p in history}

    if requested_id:
        match = next((d for d in bank if d["id"] == requested_id), None)
        if not match:
            raise SystemExit(f"ERROR: dalil_id '{requested_id}' tidak ditemukan di {BANK_PATH}")
        return match

    for d in scoped:
        if d["id"] not in used_ids and d.get("headline") and d.get("quote"):
            return d

    raise SystemExit(
        f"ERROR [{cfg['slug']}]: Semua dalil siap-render yang cocok di {BANK_PATH} sudah pernah digunakan. "
        "Tambahkan entri baru terverifikasi sebelum menjalankan lagi."
    )


def build_output_dir(tenant_slug: str, dalil_id: str) -> Path:
    date_str = datetime.now(WIB).strftime("%Y-%m-%d")
    slug = re.sub(r"[^a-z0-9-]+", "-", dalil_id.lower()).strip("-")
    output_root = get_tenant_output_root(tenant_slug)
    base = output_root / f"{date_str}-{slug}"
    if not base.exists():
        return base
    idx = 2
    while True:
        cand = output_root / f"{date_str}-{idx:02d}-{slug}"
        if not cand.exists():
            return cand
        idx += 1


def build_post_payload(cfg: dict, dalil: dict, theme: str) -> dict:
    headline = dalil.get("headline") or f"Pengingat {dalil['theme_tag'].title()}."
    quote = dalil.get("quote") or dalil["translation_id"]
    note = dalil.get("note") or "Semoga jadi pengingat ringan yang menenangkan hati hari ini."
    hook = dalil.get("hook") or "Pengingat ringan sebelum lanjut beraktivitas hari ini."
    reflection = dalil.get("reflection") or note
    cta = dalil.get("cta") or "Simpan pengingat ini untuk hari-harimu."

    if dalil.get("type") == "quran":
        body = f'Allah ﷻ berfirman:\n"{dalil["translation_id"]}"\n({dalil["source"]})'
    else:
        body = f'Rasulullah ﷺ bersabda:\n"{dalil["translation_id"]}"\n({dalil["source"]} — {dalil["grade"]})'

    return {
        "tenant": cfg["slug"],
        "mode": "single",
        "theme": theme,
        "tag": dalil["theme_tag"],
        "headline": headline,
        "quote": quote,
        "source": dalil["source"],
        "note": note,
        "caption": {
            "hook": hook,
            "body": body,
            "reflection": reflection,
            "cta": cta,
        },
    }


def multipart_photo_request(url: str, chat_id: str, photo_path: Path, caption: str) -> dict:
    boundary = f"----containermu-{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    def add_field(name: str, value: str) -> None:
        chunks.append(f"--{boundary}\r\n".encode())
        chunks.append(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
        chunks.append(value.encode("utf-8"))
        chunks.append(b"\r\n")

    add_field("chat_id", chat_id)
    if caption:
        add_field("caption", caption)

    mime, _ = mimetypes.guess_type(str(photo_path))
    mime = mime or "image/png"
    chunks.append(f"--{boundary}\r\n".encode())
    chunks.append(
        f'Content-Disposition: form-data; name="photo"; filename="{photo_path.name}"\r\n'.encode()
    )
    chunks.append(f"Content-Type: {mime}\r\n\r\n".encode())
    chunks.append(photo_path.read_bytes())
    chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode())

    body = b"".join(chunks)
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_message_request(url: str, chat_id: str, text: str) -> dict:
    payload = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_to_telegram(token: str, chat_id: str, photo_path: Path, caption_text: str) -> None:
    photo_url = f"https://api.telegram.org/bot{token}/sendPhoto"
    msg_url = f"https://api.telegram.org/bot{token}/sendMessage"
    if len(caption_text) <= 1024:
        res = multipart_photo_request(photo_url, chat_id, photo_path, caption_text)
        if not res.get("ok"):
            raise RuntimeError(f"Telegram sendPhoto gagal: {res}")
    else:
        res = multipart_photo_request(photo_url, chat_id, photo_path, "")
        if not res.get("ok"):
            raise RuntimeError(f"Telegram sendPhoto gagal: {res}")
        res2 = send_message_request(msg_url, chat_id, caption_text)
        if not res2.get("ok"):
            raise RuntimeError(f"Telegram sendMessage gagal: {res2}")


def git_pull_sync() -> bool:
    """Pull latest changes from remote before picking dalil to avoid duplicate posts."""
    proc = subprocess.run(
        ["git", "pull", "--rebase"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        print(f"ERROR: git pull --rebase gagal, proses dihentikan untuk mencegah duplikat:\n{detail}", file=sys.stderr)
        return False
    if proc.stdout.strip():
        print(f"GIT PULL: {proc.stdout.strip()}")
    return True


def git_push_history(tenant_slug: str, dalil_id: str) -> None:
    """Commit and push updated tenant posted-history.json after Telegram delivery; warn on failure."""
    rel_history = f"tenants/{tenant_slug}/posted-history.json"
    add_proc = subprocess.run(
        ["git", "add", "--", rel_history],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )
    if add_proc.returncode != 0:
        detail = (add_proc.stderr or add_proc.stdout).strip()
        print(f"WARNING: Telegram sudah terkirim, tetapi git add gagal: {detail}", file=sys.stderr)
        return

    diff_proc = subprocess.run(
        ["git", "diff", "--cached", "--quiet", "--", rel_history],
        cwd=ROOT_DIR,
    )
    if diff_proc.returncode == 0:
        print(f"GIT SYNC: tidak ada perubahan baru pada {rel_history}.")
        return

    commit_proc = subprocess.run(
        ["git", "commit", "-m", f"chore(history): log {tenant_slug} dalil {dalil_id}", "--", rel_history],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )
    if commit_proc.returncode != 0:
        detail = (commit_proc.stderr or commit_proc.stdout).strip()
        print(f"WARNING: Telegram sudah terkirim, tetapi git commit gagal: {detail}", file=sys.stderr)
        return

    push_proc = subprocess.run(
        ["git", "push"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )
    if push_proc.returncode != 0:
        detail = (push_proc.stderr or push_proc.stdout).strip()
        print(f"WARNING: Telegram sudah terkirim dan history ter-commit lokal, tetapi git push gagal: {detail}", file=sys.stderr)
        return

    print(f"GIT SYNC OK: {rel_history} ({dalil_id}) berhasil di-push ke remote.")


def resolve_token(cfg: dict | None = None) -> str:
    env_candidates = []
    if cfg:
        custom_env = cfg.get("telegram", {}).get("bot_token_env", "").strip()
        if custom_env:
            env_candidates.append(custom_env)
    env_candidates.extend(["TELEGRAM_BOT_TOKEN_NEW", "TELEGRAM_BOT_TOKEN"])
    for key in env_candidates:
        val = os.environ.get(key, "").strip()
        if val:
            return val
    return ""


def resolve_chat_id(cfg: dict) -> tuple[str, str]:
    env_name = cfg.get("telegram", {}).get("chat_id_env", "TELEGRAM_CHAT_ID").strip() or "TELEGRAM_CHAT_ID"
    return env_name, os.environ.get(env_name, "").strip()


def validate_token(token: str) -> None:
    if not token:
        raise ValueError(
            "TELEGRAM_BOT_TOKEN_NEW (atau TELEGRAM_BOT_TOKEN) belum diset di environment atau file .env lokal."
        )
    if ":" not in token:
        raise ValueError(
            "Format token Telegram tidak valid (harus token raw dengan tanda ':'). "
            "Jika memakai kartu kredensial Antigravity, gunakan kind=\"raw_secret\", bukan http_secret."
        )


def list_recent_chats(token: str) -> list[dict]:
    url = f"https://api.telegram.org/bot{token}/getUpdates"
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not data.get("ok"):
        raise RuntimeError(f"Telegram getUpdates gagal: {data}")
    chats: dict[int, dict] = {}
    for update in data.get("result", []):
        msg = update.get("message") or update.get("channel_post") or update.get("my_chat_member") or {}
        chat = msg.get("chat")
        if chat and "id" in chat:
            chats[chat["id"]] = {
                "id": chat["id"],
                "type": chat.get("type"),
                "title": chat.get("title"),
                "username": chat.get("username"),
                "first_name": chat.get("first_name"),
            }
    return list(chats.values())


def run_for_tenant(tenant_slug: str, args) -> int:
    cfg = load_tenant_config(tenant_slug)
    dalil = pick_dalil(cfg, args.dalil_id)
    out_dir = Path(args.output_dir) if args.output_dir else build_output_dir(cfg["slug"], dalil["id"])
    payload = build_post_payload(cfg, dalil, args.theme)

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(payload, tmp, indent=2, ensure_ascii=False)
        tmp_path = Path(tmp.name)

    try:
        render_proc = subprocess.run(
            [
                sys.executable, str(RENDER_SCRIPT),
                "--tenant", cfg["slug"],
                "--input", str(tmp_path),
                "--output-dir", str(out_dir),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        print(render_proc.stdout.strip())
        chosen_theme = args.theme
        for line in render_proc.stdout.splitlines():
            if line.startswith("Auto-rotated theme"):
                chosen_theme = line.split(":", 1)[1].strip()
    finally:
        tmp_path.unlink(missing_ok=True)

    qa_proc = subprocess.run(
        [sys.executable, str(QA_SCRIPT), "--tenant", cfg["slug"], str(out_dir)],
        capture_output=True,
        text=True,
    )
    print(qa_proc.stdout.strip())
    if qa_proc.returncode != 0:
        print(f"ABORT [{cfg['slug']}]: QA tidak lulus, konten tidak dikirim ke Telegram.")
        return 1

    photo_path = out_dir / "post_single.png"
    caption_text = (out_dir / "caption_ig.txt").read_text(encoding="utf-8").strip()

    if args.dry_run:
        print(f"DRY RUN OK [{cfg['slug']}]: {photo_path} & caption_ig.txt siap ({len(caption_text)} karakter).")
        if args.log:
            subprocess.run(
                [
                    sys.executable, str(REGISTRY_SCRIPT),
                    "--tenant", cfg["slug"],
                    "log",
                    "--dalil-id", dalil["id"],
                    "--headline", payload["headline"],
                    "--format", "single",
                    "--theme", chosen_theme,
                    "--status", "draft",
                ],
                check=True,
            )
        return 0

    token = resolve_token(cfg)
    chat_id_env, chat_id = resolve_chat_id(cfg)
    try:
        validate_token(token)
    except ValueError as e:
        print(f"ERROR [{cfg['slug']}]: {e}", file=sys.stderr)
        return 1

    if not chat_id:
        print(
            f"ERROR [{cfg['slug']}]: {chat_id_env} wajib diset. Kirim /start ke bot lalu jalankan: "
            "python3 scripts/daily_telegram.py --get-chat-id",
            file=sys.stderr,
        )
        return 1

    bot_id = token.split(":", 1)[0]
    if chat_id == bot_id:
        print(
            f"ERROR [{cfg['slug']}]: {chat_id_env} ({chat_id}) sama dengan ID bot itu sendiri. "
            "Kirim /start ke bot lalu jalankan 'python3 scripts/daily_telegram.py --get-chat-id' untuk mendapat Chat ID tujuan yang benar.",
            file=sys.stderr,
        )
        return 1

    try:
        send_to_telegram(token, chat_id, photo_path, caption_text)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace").replace(token, "[REDACTED]")
        print(f"ERROR [{cfg['slug']}]: Telegram HTTP {e.code}: {body}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERROR [{cfg['slug']}]: {str(e).replace(token, '[REDACTED]')}", file=sys.stderr)
        return 1

    subprocess.run(
        [
            sys.executable, str(REGISTRY_SCRIPT),
            "--tenant", cfg["slug"],
            "log",
            "--dalil-id", dalil["id"],
            "--headline", payload["headline"],
            "--format", "single",
            "--theme", chosen_theme,
            "--status", "sent-telegram",
        ],
        check=True,
    )
    print(f"SENT TO TELEGRAM [{cfg['slug']}]: {dalil['id']} ({chosen_theme}) -> {out_dir}")
    if args.git_sync:
        git_push_history(cfg["slug"], dalil["id"])
    return 0


def main() -> int:
    load_dotenv(ROOT_DIR / ".env")

    parser = argparse.ArgumentParser(
        description="Generate 1 konten multi-tenant (PNG 1080x1350 + caption IG) dan kirim ke Telegram"
    )
    parser.add_argument("--tenant", default=DEFAULT_TENANT, help=f"Slug tenant (default: {DEFAULT_TENANT})")
    parser.add_argument("--all-tenants", action="store_true", help="Jalankan untuk semua tenant dengan active=true")
    parser.add_argument("--dalil-id", default=None, help="Pilih dalil_id spesifik (opsional)")
    parser.add_argument("--theme", default="auto", help="Nama tema atau 'auto' (default: rotasi tema tenant)")
    parser.add_argument("--output-dir", default=None, help="Override folder output (hanya mode 1 tenant)")
    parser.add_argument("--dry-run", action="store_true", help="Render & QA saja tanpa kirim Telegram")
    parser.add_argument("--log", action="store_true", help="Paksa catat ke posted-history.json saat dry-run")
    parser.add_argument(
        "--get-chat-id",
        action="store_true",
        help="Tampilkan daftar chat_id terbaru dari Telegram getUpdates tanpa menampilkan token",
    )
    parser.add_argument(
        "--git-sync",
        action="store_true",
        help="Jalankan git pull --rebase sebelum mulai, lalu commit & push posted-history.json tenant setelah kirim Telegram",
    )
    args = parser.parse_args()

    if args.get_chat_id:
        cfg = load_tenant_config(args.tenant) if args.tenant else None
        token = resolve_token(cfg)
        try:
            validate_token(token)
            chats = list_recent_chats(token)
            if not chats:
                print("Belum ada chat terbaru. Kirim /start ke bot Telegram terlebih dahulu, lalu jalankan ulang.")
            else:
                print(json.dumps(chats, indent=2, ensure_ascii=False))
            return 0
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace").replace(token, "[REDACTED]")
            print(f"ERROR: Telegram HTTP {e.code}: {body}", file=sys.stderr)
            return 1
        except Exception as e:
            print(f"ERROR: {str(e).replace(token, '[REDACTED]')}", file=sys.stderr)
            return 1

    if args.git_sync and not args.dry_run:
        if not git_pull_sync():
            return 1

    if args.all_tenants:
        tenants = list_tenant_slugs(only_active=True)
        if not tenants:
            print("Tidak ada tenant aktif (active: true) di folder tenants/.")
            return 1
        exit_code = 0
        for slug in tenants:
            rc = run_for_tenant(slug, args)
            if rc != 0:
                exit_code = rc
        return exit_code

    return run_for_tenant(args.tenant, args)


if __name__ == "__main__":
    raise SystemExit(main())
