#!/usr/bin/env python3
import argparse
import json
import sqlite3
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
BANK_PATH = ROOT_DIR / "data" / "dalil-bank.json"
HISTORY_PATH = ROOT_DIR / "data" / "posted-history.json"
CACHE_DIR = ROOT_DIR / "data" / "cache"
DEFAULT_SQLITE = CACHE_DIR / "hadeethenc.sqlite"

USER_AGENT = "containermu-validator/1.0"

QURANENC_TRANSLATIONS = {
    "indonesian_affairs": {
        "name": "Terjemahan Kementerian Agama",
        "version": "1.0.1",
        "browse_url": "https://quranenc.com/en/browse/indonesian_affairs",
    },
    "indonesian_sabiq": {
        "name": "Terjemahan Sabiq",
        "version": "1.1.3",
        "browse_url": "https://quranenc.com/en/browse/indonesian_sabiq",
    },
}


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def fetch_json_cached(url: str, cache_path: Path, refresh: bool = False):
    if cache_path.exists() and not refresh:
        return load_json(cache_path, None)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    save_json(cache_path, data)
    return data


def format_quranenc_attribution(translation_key: str) -> str:
    meta = QURANENC_TRANSLATIONS[translation_key]
    return f"{meta['name']} v{meta['version']} · Sumber: QuranEnc.com"


def fetch_quranenc_ayah(surah: int, ayah: int, translation_key: str = "indonesian_affairs", refresh: bool = False) -> dict:
    if translation_key not in QURANENC_TRANSLATIONS:
        raise ValueError(f"Terjemahan QuranEnc tidak dikenal: {translation_key}")
    cache_path = CACHE_DIR / "quranenc" / translation_key / f"{surah}_{ayah}.json"
    url = f"https://quranenc.com/api/v1/translation/aya/{translation_key}/{surah}/{ayah}"
    payload = fetch_json_cached(url, cache_path, refresh=refresh)
    res = payload.get("result") or {}
    if not res.get("translation"):
        raise ValueError(f"QS. {surah}:{ayah} tidak ditemukan di QuranEnc ({translation_key}).")
    meta = QURANENC_TRANSLATIONS[translation_key]
    return {
        "dalil_id": f"qs-{surah}-{ayah}",
        "provider": "quranenc",
        "surah": int(res.get("sura", surah)),
        "ayah": int(res.get("aya", ayah)),
        "arabic": res.get("arabic_text", ""),
        "translation_id": res["translation"],
        "footnotes": res.get("footnotes", ""),
        "translation_key": translation_key,
        "translation_name": meta["name"],
        "translation_version": meta["version"],
        "source": f"QS. {surah}:{ayah}",
        "source_attribution": format_quranenc_attribution(translation_key),
        "reference_url": f"{meta['browse_url']}/{surah}/{ayah}",
    }


def fetch_equran_ayah(surah: int, ayah: int, refresh: bool = False) -> dict:
    cache_path = CACHE_DIR / "equran" / f"surah_{surah}.json"
    url = f"https://equran.id/api/v2/surat/{surah}"
    payload = fetch_json_cached(url, cache_path, refresh=refresh)
    surah_data = payload["data"]
    ayah_obj = next((a for a in surah_data["ayat"] if a["nomorAyat"] == ayah), None)
    if not ayah_obj:
        raise ValueError(f"QS. {surah}:{ayah} tidak ditemukan di equran.id.")
    return {
        "dalil_id": f"qs-{surah}-{ayah}",
        "provider": "equran",
        "surah": surah_data["namaLatin"],
        "ayah": ayah,
        "arabic": ayah_obj["teksArab"],
        "translation_id": ayah_obj["teksIndonesia"],
        "source": f"QS. {surah_data['namaLatin']}: {ayah}",
        "source_attribution": "Sumber: equran.id",
        "reference_url": f"https://quran.com/{surah}/{ayah}",
    }


def query_hadeethenc_sqlite(sqlite_path: Path, hadith_id: str) -> dict | None:
    if not sqlite_path.exists():
        return None
    conn = sqlite3.connect(str(sqlite_path))
    conn.row_factory = sqlite3.Row
    try:
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        for tbl in tables:
            cols = [r[1] for r in conn.execute(f"PRAGMA table_info({tbl})")]
            if "id" in cols and ("hadeeth" in cols or "hadith" in cols):
                row = conn.execute(f"SELECT * FROM {tbl} WHERE CAST(id AS TEXT) = ?", (str(hadith_id),)).fetchone()
                if row:
                    return dict(row)
    finally:
        conn.close()
    return None


def fetch_hadeethenc_one(hadith_id: str, sqlite_path: Path | None = None, refresh: bool = False) -> dict:
    db_path = sqlite_path or DEFAULT_SQLITE
    row = query_hadeethenc_sqlite(db_path, hadith_id) if not refresh else None
    if row is None:
        cache_path = CACHE_DIR / "hadeethenc" / "hadiths_id" / f"{hadith_id}.json"
        url = f"https://hadeethenc.com/api/v1/hadeeths/one/?language=id&id={hadith_id}"
        row = fetch_json_cached(url, cache_path, refresh=refresh)

    text = row.get("hadeeth") or row.get("hadith") or ""
    if not text:
        raise ValueError(f"Hadis HadeethEnc id={hadith_id} tidak ditemukan.")

    return {
        "dalil_id": f"hadeethenc-{hadith_id}",
        "provider": "hadeethenc",
        "hadeethenc_id": str(row.get("id", hadith_id)),
        "title": row.get("title", ""),
        "hadeeth": text,
        "attribution": row.get("attribution", ""),
        "grade": row.get("grade", ""),
        "explanation": row.get("explanation", ""),
        "hints": row.get("hints", []),
        "source_attribution": "Sumber: HadeethEnc.com",
        "explanation_url": f"https://hadeethenc.com/id/browse/hadith/{hadith_id}",
    }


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
        src = d.get("source") or d.get("provider", "-")
        grade = d.get("grade", "-")
        print(f"  - {d['id']}: [{d['theme_tag']}] {src} ({grade})")
    return 0


def cmd_verify_quran(args) -> int:
    if args.provider == "equran":
        data = fetch_equran_ayah(args.surah, args.ayah, refresh=args.refresh)
    else:
        data = fetch_quranenc_ayah(args.surah, args.ayah, translation_key=args.translation, refresh=args.refresh)
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0


def cmd_hadeethenc_categories(args) -> int:
    cache_path = CACHE_DIR / "hadeethenc" / "categories_id.json"
    url = "https://hadeethenc.com/api/v1/categories/roots/?language=id"
    cats = fetch_json_cached(url, cache_path, refresh=args.refresh)
    print(json.dumps(cats, indent=2, ensure_ascii=False))
    return 0


def cmd_search_hadith(args) -> int:
    cache_path = CACHE_DIR / "hadeethenc" / f"list_id_{args.category_id}_p{args.page}_n{args.per_page}.json"
    url = (
        f"https://hadeethenc.com/api/v1/hadeeths/list/?language=id"
        f"&category_id={args.category_id}&page={args.page}&per_page={args.per_page}"
    )
    payload = fetch_json_cached(url, cache_path, refresh=args.refresh)
    items = payload.get("data", [])
    if args.query:
        q = args.query.lower()
        items = [it for it in items if q in it.get("title", "").lower()]
    print(json.dumps({"meta": payload.get("meta", {}), "data": items}, indent=2, ensure_ascii=False))
    return 0


def cmd_verify_hadith(args) -> int:
    sqlite_path = Path(args.sqlite) if args.sqlite else None
    data = fetch_hadeethenc_one(args.id, sqlite_path=sqlite_path, refresh=args.refresh)
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0


def cmd_cache_status(_args) -> int:
    q_files = list((CACHE_DIR / "quranenc").rglob("*.json")) if (CACHE_DIR / "quranenc").exists() else []
    h_files = list((CACHE_DIR / "hadeethenc" / "hadiths_id").glob("*.json")) if (CACHE_DIR / "hadeethenc" / "hadiths_id").exists() else []
    print(f"Cache dir: {CACHE_DIR}")
    print(f"  QuranEnc cached ayahs: {len(q_files)}")
    print(f"  HadeethEnc cached hadiths: {len(h_files)}")
    print(f"  HadeethEnc SQLite ({DEFAULT_SQLITE.name}): {'ada' if DEFAULT_SQLITE.exists() else 'tidak ada'}")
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

    p_quran = sub.add_parser("verify-quran", help="Verifikasi teks & terjemah Al-Qur'an via QuranEnc / equran.id (cached)")
    p_quran.add_argument("--surah", type=int, required=True)
    p_quran.add_argument("--ayah", type=int, required=True)
    p_quran.add_argument("--provider", choices=("quranenc", "equran"), default="quranenc")
    p_quran.add_argument("--translation", choices=tuple(QURANENC_TRANSLATIONS.keys()), default="indonesian_affairs")
    p_quran.add_argument("--refresh", action="store_true")
    p_quran.set_defaults(func=cmd_verify_quran)

    p_cats = sub.add_parser("hadeethenc-categories", help="Lihat kategori utama HadeethEnc (id)")
    p_cats.add_argument("--refresh", action="store_true")
    p_cats.set_defaults(func=cmd_hadeethenc_categories)

    p_search = sub.add_parser("search-hadith", help="Cari hadis HadeethEnc berdasarkan kategori & kata kunci")
    p_search.add_argument("--category-id", required=True)
    p_search.add_argument("--query", default="")
    p_search.add_argument("--page", type=int, default=1)
    p_search.add_argument("--per-page", type=int, default=20)
    p_search.add_argument("--refresh", action="store_true")
    p_search.set_defaults(func=cmd_search_hadith)

    p_hadith = sub.add_parser("verify-hadith", help="Ambil hadis HadeethEnc verbatim + takhrij + link syarah")
    p_hadith.add_argument("--id", required=True, help="ID hadis di HadeethEnc")
    p_hadith.add_argument("--sqlite", default="", help="Path opsional ke berkas SQLite HadeethEnc")
    p_hadith.add_argument("--refresh", action="store_true")
    p_hadith.set_defaults(func=cmd_verify_hadith)

    p_cache = sub.add_parser("cache-status", help="Lihat status cache lokal QuranEnc & HadeethEnc")
    p_cache.set_defaults(func=cmd_cache_status)

    p_log = sub.add_parser("log", help="Catat postingan ke posted-history.json")
    p_log.add_argument("--dalil_id", "--dalil-id", dest="dalil_id", required=True)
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
