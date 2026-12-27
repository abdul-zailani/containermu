#!/usr/bin/env python3
import argparse
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
BANK_PATH = ROOT_DIR / "data" / "dalil-bank.json"
HISTORY_PATH = ROOT_DIR / "data" / "posted-history.json"


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def cmd_check(args) -> int:
    history = load_json(HISTORY_PATH, {"posts": []})
    used_ids = {p["dalil_id"] for p in history.get("posts", [])}
    if args.dalil_id in used_ids:
        matches = [p for p in history["posts"] if p["dalil_id"] == args.dalil_id]
        print(f"DUPLICATE: '{args.dalil_id}' sudah pernah digunakan:")
        for m in matches:
            print(f"  - [{m.get('status')}] {m.get('headline')} ({m.get('created_at')})")
        return 1
    print(f"OK: '{args.dalil_id}' belum pernah digunakan.")
    return 0


def cmd_available(_args) -> int:
    bank = load_json(BANK_PATH, {"dalil": []})
    history = load_json(HISTORY_PATH, {"posts": []})
    used_ids = {p["dalil_id"] for p in history.get("posts", [])}

    avail = [d for d in bank.get("dalil", []) if d["id"] not in used_ids]
    print(f"Dalil tersedia ({len(avail)}/{len(bank.get('dalil', []))}):")
    for d in avail:
        print(f"  - {d['id']}: [{d['theme_tag']}] {d['source']} ({d['grade']})")
    return 0


def cmd_verify_quran(args) -> int:
    url = f"https://equran.id/api/v2/surat/{args.surah}"
    req = urllib.request.Request(url, headers={"User-Agent": "containermu-validator/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    surah_data = payload["data"]
    ayah_obj = next((a for a in surah_data["ayat"] if a["nomorAyat"] == args.ayah), None)
    if not ayah_obj:
        print(f"ERROR: QS. {args.surah}:{args.ayah} tidak ditemukan.")
        return 1
    print(json.dumps({
        "dalil_id": f"qs-{args.surah}-{args.ayah}",
        "surah": surah_data["namaLatin"],
        "ayah": args.ayah,
        "arabic": ayah_obj["teksArab"],
        "translation_id": ayah_obj["teksIndonesia"],
        "source": f"QS. {surah_data['namaLatin']}: {args.ayah}"
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_log(args) -> int:
    history = load_json(HISTORY_PATH, {"posts": []})
    entry = {
        "dalil_id": args.dalil_id,
        "headline": args.headline,
        "format": args.format,
        "theme": args.theme,
        "status": args.status,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    history.setdefault("posts", []).append(entry)
    save_json(HISTORY_PATH, history)
    print(f"Logged: {args.dalil_id} -> {HISTORY_PATH}")
    return 0


def cmd_mark_posted(args) -> int:
    history = load_json(HISTORY_PATH, {"posts": []})
    updated = False
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for post in reversed(history.get("posts", [])):
        if post.get("dalil_id") == args.dalil_id:
            post["status"] = "posted"
            post["posted_at"] = now_str
            if args.audio:
                post["audio"] = args.audio
            updated = True
            break
    if not updated:
        print(f"ERROR: '{args.dalil_id}' tidak ditemukan di {HISTORY_PATH}.")
        return 1
    save_json(HISTORY_PATH, history)
    print(f"Marked posted: {args.dalil_id} -> {HISTORY_PATH}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Dalil validator & anti-duplicate registry")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Cek apakah dalil_id sudah pernah dipakai")
    p_check.add_argument("--dalil-id", required=True)
    p_check.set_defaults(func=cmd_check)

    p_avail = sub.add_parser("available", help="Lihat dalil terkurasi yang belum dipakai")
    p_avail.set_defaults(func=cmd_available)

    p_quran = sub.add_parser("verify-quran", help="Verifikasi teks & terjemah Al-Qur'an via API")
    p_quran.add_argument("--surah", type=int, required=True)
    p_quran.add_argument("--ayah", type=int, required=True)
    p_quran.set_defaults(func=cmd_verify_quran)

    p_log = sub.add_parser("log", help="Catat postingan ke posted-history.json")
    p_log.add_argument("--dalil-id", required=True)
    p_log.add_argument("--headline", required=True)
    p_log.add_argument("--format", default="single")
    p_log.add_argument("--theme", default="golden-hour")
    p_log.add_argument("--status", default="draft")
    p_log.set_defaults(func=cmd_log)

    p_posted = sub.add_parser("mark-posted", help="Ubah status postingan menjadi posted dan catat audio opsional")
    p_posted.add_argument("--dalil-id", required=True)
    p_posted.add_argument("--audio", default="", help="Nama audio/murottal yang digunakan (opsional)")
    p_posted.set_defaults(func=cmd_mark_posted)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
