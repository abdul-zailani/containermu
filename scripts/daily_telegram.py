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
BANK_PATH = ROOT_DIR / "data" / "dalil-bank.json"
HISTORY_PATH = ROOT_DIR / "data" / "posted-history.json"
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


def resolve_dalil_from_provider(dalil: dict) -> dict:
    provider = (dalil.get("provider") or "").lower()
    if not provider or (dalil.get("translation_id") and dalil.get("source_attribution")):
        return dalil

    sys.path.insert(0, str(REGISTRY_SCRIPT.parent))
    import dalil_registry  # noqa: E402

    resolved = dict(dalil)
    if provider == "quranenc":
        q = dalil_registry.fetch_quranenc_ayah(
            int(dalil["surah"]),
            int(dalil["ayah"]),
            translation_key=dalil.get("translation_key", "indonesian_affairs"),
        )
        resolved.setdefault("translation_id", q["translation_id"])
        resolved.setdefault("quote", q["translation_id"])
        resolved.setdefault("source", q["source"])
        resolved.setdefault("source_attribution", q["source_attribution"])
        resolved.setdefault("reference_url", q["reference_url"])
    elif provider == "hadeethenc":
        h = dalil_registry.fetch_hadeethenc_one(str(dalil["hadeethenc_id"]))
        resolved.setdefault("translation_id", h["hadeeth"])
        resolved.setdefault("quote", extract_verbatim_sabda(h["hadeeth"]))
        resolved.setdefault("source", h["attribution"] or f"HadeethEnc #{h['hadeethenc_id']}")
        resolved.setdefault("grade", h["grade"])
        resolved.setdefault("explanation", (h.get("explanation") or "").replace("\r\n", "\n").strip())
        resolved.setdefault("source_attribution", h["source_attribution"])
        resolved.setdefault("explanation_url", h["explanation_url"])
    elif provider == "islamhouse":
        ih = dalil_registry.fetch_islamhouse_item(str(dalil["islamhouse_id"]))
        text = ih["description"] or ih["title"]
        resolved.setdefault("translation_id", text)
        resolved.setdefault("quote", text)
        resolved.setdefault("source", ih["title"])
        resolved.setdefault("grade", "IslamHouse")
        resolved.setdefault("source_attribution", ih["source_attribution"])
        resolved.setdefault("reference_url", ih["reference_url"])
    return resolved


CATEGORY_PRESETS = {
    "5": ("ADAB & KEUTAMAAN", "Mutiara Adab & Keutamaan."),
    "3": ("AKIDAH & TAUHID", "Menjaga Kemurnian Akidah."),
}


def is_bukhari_muslim(attribution: str) -> bool:
    low = (attribution or "").lower()
    return any(k in low for k in ("bukhari", "bukhārī", "muslim", "muttafaqun"))


def extract_verbatim_sabda(text: str) -> str:
    """Ambil kutipan sabda Nabi secara verbatim dari tanda kutip pertama yang utuh."""
    s = (text or "").strip()
    m = re.search(r'[“"]([^“"]{15,})[”"]', s)
    if m:
        return m.group(1).strip()
    return s


def pick_from_hadeethenc(used_ids: set[str], category_id: str = "5", max_card_chars: int = 550, persist_to_bank: bool = True) -> dict:
    sys.path.insert(0, str(REGISTRY_SCRIPT.parent))
    import dalil_registry  # noqa: E402

    categories = [category_id] if category_id != "5" else ["5", "3"]
    for cat in categories:
        theme_tag, headline = CATEGORY_PRESETS.get(cat, ("PENGINGAT SUNNAH", "Mutiara Hadis Shahih."))
        for page in range(1, 11):
            cache_path = dalil_registry.CACHE_DIR / "hadeethenc" / f"list_id_{cat}_p{page}_n20.json"
            url = (
                f"https://hadeethenc.com/api/v1/hadeeths/list/?language=id"
                f"&category_id={cat}&page={page}&per_page=20"
            )
            payload = dalil_registry.fetch_json_cached(url, cache_path)
            items = payload.get("data", [])
            if not items:
                break
            for item in items:
                hid = str(item["id"])
                dalil_id = f"hadeethenc-{hid}"
                if dalil_id in used_ids:
                    continue
                h = dalil_registry.fetch_hadeethenc_one(hid)
                attr = (h.get("attribution") or "").strip()
                if not is_bukhari_muslim(attr):
                    continue
                full_text = h["hadeeth"].strip()
                card_quote = extract_verbatim_sabda(full_text)
                if len(card_quote) <= max_card_chars:
                    tag, headline, hook = dalil_registry.pick_editorial_framing(
                        h.get("title", ""), full_text, cat, index_seed=len(used_ids)
                    )
                    entry = {
                        "id": dalil_id,
                        "type": "hadist",
                        "theme_tag": tag,
                        "provider": "hadeethenc",
                        "hadeethenc_id": hid,
                        "source": attr,
                        "grade": (h.get("grade") or "").strip(),
                        "headline": headline,
                        "note": "",
                        "hook": hook,
                        "reflection": "Semoga Allah memudahkan kita mengamalkan sunnah Nabi ﷺ dalam keseharian.",
                        "cta": "Simpan & bagikan pengingat ini.",
                        "reference_url": h["explanation_url"],
                    }
                    if persist_to_bank:
                        dalil_registry.save_entry_to_bank(entry)
                    entry["quote"] = card_quote
                    entry["translation_id"] = full_text
                    entry["explanation"] = (h.get("explanation") or "").replace("\r\n", "\n").strip()
                    entry["source_attribution"] = h["source_attribution"]
                    entry["explanation_url"] = h["explanation_url"]
                    return entry

    raise SystemExit(
        f"ERROR: Tidak ditemukan hadis Bukhari/Muslim baru di HadeethEnc (kategori {categories}) yang <= {max_card_chars} karakter."
    )


def get_unused_ready_dalil() -> list[dict]:
    bank = json.loads(BANK_PATH.read_text(encoding="utf-8")).get("dalil", [])
    history = json.loads(HISTORY_PATH.read_text(encoding="utf-8")).get("posts", [])
    used_ids = {p["dalil_id"] for p in history}
    return [d for d in bank if d["id"] not in used_ids and d.get("headline") and (d.get("quote") or d.get("provider"))]


def pick_dalil(requested_id: str | None, source_mode: str = "auto", category_id: str = "5") -> dict | None:
    history = json.loads(HISTORY_PATH.read_text(encoding="utf-8")).get("posts", [])
    used_ids = {p["dalil_id"] for p in history}

    if requested_id:
        if requested_id.startswith("hadeethenc-"):
            hid = requested_id.split("-", 1)[1]
            resolved = resolve_dalil_from_provider({
                "id": requested_id,
                "type": "hadist",
                "theme_tag": "ADAB & KEUTAMAAN",
                "provider": "hadeethenc",
                "hadeethenc_id": hid,
                "headline": "Mutiara Adab & Keutamaan.",
                "note": "",
            })
            resolved["quote"] = extract_verbatim_sabda(resolved["translation_id"])
            return resolved
        bank = json.loads(BANK_PATH.read_text(encoding="utf-8")).get("dalil", [])
        match = next((d for d in bank if d["id"] == requested_id), None)
        if not match:
            raise SystemExit(f"ERROR: dalil_id '{requested_id}' tidak ditemukan di {BANK_PATH}")
        return resolve_dalil_from_provider(match)

    if source_mode == "hadeethenc":
        return pick_from_hadeethenc(used_ids, category_id=category_id)

    available = get_unused_ready_dalil()
    if available:
        return resolve_dalil_from_provider(available[0])

    if source_mode == "auto":
        return pick_from_hadeethenc(used_ids, category_id=category_id)

    return None


def build_output_dir(dalil_id: str) -> Path:
    date_str = datetime.now(WIB).strftime("%Y-%m-%d")
    slug = re.sub(r"[^a-z0-9-]+", "-", dalil_id.lower()).strip("-")
    base = ROOT_DIR / "output" / f"{date_str}-{slug}"
    if not base.exists():
        return base
    idx = 2
    while True:
        cand = ROOT_DIR / "output" / f"{date_str}-{idx:02d}-{slug}"
        if not cand.exists():
            return cand
        idx += 1


def build_post_payload(dalil: dict, theme: str) -> dict:
    headline = dalil.get("headline") or f"Pengingat {dalil['theme_tag'].title()}."
    quote = dalil.get("quote") or dalil["translation_id"]
    note = dalil["note"] if "note" in dalil else "Semoga jadi pengingat ringan yang menenangkan hati hari ini."
    hook = dalil.get("hook") or f"Pengingat ringan sebelum lanjut beraktivitas hari ini."
    explanation = (dalil.get("explanation") or "").replace("\r\n", "\n").strip()
    reflection = "" if explanation else (dalil.get("reflection") or note)
    cta = dalil.get("cta") or "Simpan pengingat ini untuk hari-harimu."

    if dalil.get("type") == "quran":
        body = f'Allah ﷻ berfirman:\n"{dalil["translation_id"]}"\n({dalil["source"]})'
    elif dalil.get("provider") in ("hadeethenc", "islamhouse"):
        grade_suffix = f" — {dalil['grade']}" if dalil.get("grade") else ""
        body = f'{dalil["translation_id"]}\n({dalil["source"]}{grade_suffix})'
    else:
        body = f'Rasulullah ﷺ bersabda:\n"{dalil["translation_id"]}"\n({dalil["source"]} — {dalil["grade"]})'

    caption_obj = {
        "hook": hook,
        "body": body,
        "reflection": reflection,
        "cta": cta,
    }
    if explanation:
        caption_obj["explanation"] = explanation

    payload = {
        "mode": "single",
        "theme": theme,
        "tag": dalil["theme_tag"],
        "headline": headline,
        "quote": quote,
        "source": dalil["source"],
        "note": note,
        "caption": caption_obj,
    }
    if dalil.get("provider"):
        payload["source_provider"] = dalil["provider"]
    if dalil.get("source_attribution"):
        payload["source_attribution"] = dalil["source_attribution"]
    if dalil.get("explanation_url"):
        payload["explanation_url"] = dalil["explanation_url"]
    return payload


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


def notify_telegram_text(text: str) -> None:
    """Best-effort text notification to Telegram (redacts token on failure)."""
    token = resolve_token()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or ":" not in token or not chat_id or chat_id == token.split(":", 1)[0]:
        return
    try:
        msg_url = f"https://api.telegram.org/bot{token}/sendMessage"
        res = send_message_request(msg_url, chat_id, text)
        if not res.get("ok"):
            print(f"WARNING: Notifikasi Telegram gagal: {res}", file=sys.stderr)
    except Exception as e:
        print(f"WARNING: Notifikasi Telegram gagal: {str(e).replace(token, '[REDACTED]')}", file=sys.stderr)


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


def git_push_history(dalil_id: str) -> None:
    """Commit and push updated data/posted-history.json and data/dalil-bank.json after Telegram delivery; warn on failure."""
    add_proc = subprocess.run(
        ["git", "add", "--", "data/posted-history.json", "data/dalil-bank.json"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )
    if add_proc.returncode != 0:
        detail = (add_proc.stderr or add_proc.stdout).strip()
        print(f"WARNING: Telegram sudah terkirim, tetapi git add gagal: {detail}", file=sys.stderr)
        return

    diff_proc = subprocess.run(
        ["git", "diff", "--cached", "--quiet", "--", "data/posted-history.json", "data/dalil-bank.json"],
        cwd=ROOT_DIR,
    )
    if diff_proc.returncode == 0:
        print("GIT SYNC: tidak ada perubahan baru pada data/posted-history.json / data/dalil-bank.json.")
        return

    commit_proc = subprocess.run(
        ["git", "commit", "-m", f"chore(history): log sent dalil {dalil_id}", "--", "data/posted-history.json", "data/dalil-bank.json"],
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

    print(f"GIT SYNC OK: data/posted-history.json ({dalil_id}) berhasil di-push ke remote.")


def resolve_token() -> str:
    token = os.environ.get("TELEGRAM_BOT_TOKEN_NEW", "").strip()
    if not token:
        token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    return token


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


def main() -> int:
    load_dotenv(ROOT_DIR / ".env")

    parser = argparse.ArgumentParser(
        description="Generate 1 konten @containermu (PNG 1080x1350 + caption IG) dan kirim ke Telegram"
    )
    parser.add_argument("--dalil-id", default=None, help="Pilih dalil_id spesifik (opsional)")
    parser.add_argument("--source", choices=("auto", "bank", "hadeethenc"), default="auto", help="Sumber dalil (auto: bank lalu fallback HadeethEnc)")
    parser.add_argument("--category-id", default="5", help="Kategori HadeethEnc saat mengambil otomatis (default: 5 = Keutamaan dan Adab)")
    parser.add_argument("--theme", default="auto", help="Nama tema atau 'auto' (default: 4 tema berpapan)")
    parser.add_argument("--output-dir", default=None, help="Override folder output")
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
        help="Jalankan git pull --rebase sebelum mulai, lalu commit & push data/posted-history.json setelah kirim Telegram",
    )
    args = parser.parse_args()

    if args.get_chat_id:
        token = resolve_token()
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

    dalil = pick_dalil(args.dalil_id, source_mode=args.source, category_id=args.category_id)
    if dalil is None:
        msg = (
            "ERROR: Semua dalil siap-render di data/dalil-bank.json sudah pernah digunakan. "
            "Tambahkan entri baru terverifikasi sebelum menjalankan lagi."
        )
        print(msg, file=sys.stderr)
        if not args.dry_run:
            notify_telegram_text(
                "⚠️ Stok dalil @containermu di data/dalil-bank.json sudah habis! "
                "Tambahkan entri baru terverifikasi agar pengiriman harian bisa lanjut."
            )
        return 1
    out_dir = Path(args.output_dir) if args.output_dir else build_output_dir(dalil["id"])
    payload = build_post_payload(dalil, args.theme)

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(payload, tmp, indent=2, ensure_ascii=False)
        tmp_path = Path(tmp.name)

    try:
        render_proc = subprocess.run(
            [sys.executable, str(RENDER_SCRIPT), "--input", str(tmp_path), "--output-dir", str(out_dir)],
            capture_output=True,
            text=True,
            check=True,
        )
        print(render_proc.stdout.strip())
        chosen_theme = args.theme
        for line in render_proc.stdout.splitlines():
            if line.startswith("Auto-rotated theme:"):
                chosen_theme = line.split(":", 1)[1].strip()
    finally:
        tmp_path.unlink(missing_ok=True)

    qa_proc = subprocess.run(
        [sys.executable, str(QA_SCRIPT), str(out_dir)],
        capture_output=True,
        text=True,
    )
    print(qa_proc.stdout.strip())
    if qa_proc.returncode != 0:
        print("ABORT: QA tidak lulus, konten tidak dikirim ke Telegram.")
        return 1

    photo_path = out_dir / "post_single.png"
    caption_text = (out_dir / "caption_ig.txt").read_text(encoding="utf-8").strip()

    if args.dry_run:
        remaining_after = len([d for d in get_unused_ready_dalil() if d["id"] != dalil["id"]])
        print(f"DRY RUN OK: {photo_path} & caption_ig.txt siap ({len(caption_text)} karakter). Sisa stok: {remaining_after} dalil.")
        if args.log:
            subprocess.run(
                [
                    sys.executable, str(REGISTRY_SCRIPT), "log",
                    "--dalil-id", dalil["id"],
                    "--headline", payload["headline"],
                    "--format", "single",
                    "--theme", chosen_theme,
                    "--status", "draft",
                ],
                check=True,
            )
        return 0

    token = resolve_token()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    try:
        validate_token(token)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if not chat_id:
        print(
            "ERROR: TELEGRAM_CHAT_ID wajib diset. Kirim /start ke bot lalu jalankan: python3 scripts/daily_telegram.py --get-chat-id",
            file=sys.stderr,
        )
        return 1

    bot_id = token.split(":", 1)[0]
    if chat_id == bot_id:
        print(
            f"ERROR: TELEGRAM_CHAT_ID ({chat_id}) sama dengan ID bot itu sendiri. "
            "Kirim /start ke bot lalu jalankan 'python3 scripts/daily_telegram.py --get-chat-id' untuk mendapat Chat ID tujuan yang benar.",
            file=sys.stderr,
        )
        return 1

    try:
        send_to_telegram(token, chat_id, photo_path, caption_text)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace").replace(token, "[REDACTED]")
        print(f"ERROR: Telegram HTTP {e.code}: {body}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERROR: {str(e).replace(token, '[REDACTED]')}", file=sys.stderr)
        return 1

    subprocess.run(
        [
            sys.executable, str(REGISTRY_SCRIPT), "log",
            "--dalil-id", dalil["id"],
            "--headline", payload["headline"],
            "--format", "single",
            "--theme", chosen_theme,
            "--status", "sent-telegram",
        ],
        check=True,
    )
    print(f"SENT TO TELEGRAM: {dalil['id']} ({chosen_theme}) -> {out_dir}")
    remaining = len(get_unused_ready_dalil())
    if remaining == 0:
        notify_telegram_text(
            "⚠️ Info @containermu: dalil terakhir baru saja terkirim! "
            "Sisa stok dalil siap-kirim di data/dalil-bank.json sekarang 0. "
            "Segera tambahkan entri baru sebelum jadwal berikutnya."
        )
    elif remaining <= 2:
        notify_telegram_text(
            f"ℹ️ Info @containermu: sisa stok dalil siap-kirim di data/dalil-bank.json "
            f"tinggal {remaining} lagi (~1 hari). Segera isi ulang ya."
        )
    if args.git_sync:
        git_push_history(dalil["id"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
