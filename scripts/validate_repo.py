#!/usr/bin/env python3
"""Lightweight repository validator for local checks and GitHub Actions CI."""
import json
import py_compile
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TENANTS_DIR = ROOT_DIR / "tenants"
BANK_PATH = ROOT_DIR / "data" / "dalil-bank.json"

TELEGRAM_TOKEN_RE = re.compile(r"\b\d{6,12}:[A-Za-z0-9_-]{25,}\b")
REQUIRED_TENANT_KEYS = ("slug", "active", "name", "handle", "tagline", "themes", "telegram")
REQUIRED_DALIL_KEYS = ("id", "type", "theme_tag", "source", "grade", "translation_id")


def validate_no_secrets(path: Path, text: str, errors: list[str]) -> None:
    if TELEGRAM_TOKEN_RE.search(text):
        errors.append(f"Potensi Telegram bot token terdeteksi di {path.relative_to(ROOT_DIR)}")


def validate_tenants(errors: list[str]) -> None:
    if not TENANTS_DIR.exists():
        errors.append("Folder tenants/ tidak ditemukan.")
        return

    for entry in sorted(TENANTS_DIR.iterdir()):
        if not entry.is_dir():
            continue
        cfg_path = entry / "config.json"
        if not cfg_path.exists():
            errors.append(f"Missing config.json di {entry.relative_to(ROOT_DIR)}")
            continue
        raw_text = cfg_path.read_text(encoding="utf-8")
        validate_no_secrets(cfg_path, raw_text, errors)
        try:
            cfg = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            errors.append(f"JSON tidak valid di {cfg_path.relative_to(ROOT_DIR)}: {exc}")
            continue

        for key in REQUIRED_TENANT_KEYS:
            if key not in cfg:
                errors.append(f"Key '{key}' wajib ada di {cfg_path.relative_to(ROOT_DIR)}")

        if entry.name != "_template" and cfg.get("slug") != entry.name:
            errors.append(
                f"Slug '{cfg.get('slug')}' di {cfg_path.relative_to(ROOT_DIR)} "
                f"tidak cocok dengan nama folder '{entry.name}'"
            )

        hist_path = entry / "posted-history.json"
        if hist_path.exists():
            try:
                hist = json.loads(hist_path.read_text(encoding="utf-8"))
                if not isinstance(hist.get("posts"), list):
                    errors.append(f"'posts' harus berupa list di {hist_path.relative_to(ROOT_DIR)}")
            except json.JSONDecodeError as exc:
                errors.append(f"JSON tidak valid di {hist_path.relative_to(ROOT_DIR)}: {exc}")


def validate_dalil_bank(errors: list[str]) -> None:
    if not BANK_PATH.exists():
        errors.append("data/dalil-bank.json tidak ditemukan.")
        return
    raw_text = BANK_PATH.read_text(encoding="utf-8")
    validate_no_secrets(BANK_PATH, raw_text, errors)
    try:
        bank = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        errors.append(f"JSON tidak valid di data/dalil-bank.json: {exc}")
        return

    items = bank.get("dalil")
    if not isinstance(items, list) or not items:
        errors.append("data/dalil-bank.json harus memiliki array 'dalil' yang tidak kosong.")
        return

    seen_ids: set[str] = set()
    for idx, item in enumerate(items):
        for key in REQUIRED_DALIL_KEYS:
            if not item.get(key):
                errors.append(f"Entri dalil[{idx}] ({item.get('id', '?')}) kekurangan key '{key}'")
        did = item.get("id", "")
        if did in seen_ids:
            errors.append(f"Duplikat dalil id '{did}' di data/dalil-bank.json")
        seen_ids.add(did)


def validate_python_syntax(errors: list[str]) -> None:
    py_files = list((ROOT_DIR / "scripts").glob("*.py")) + list((ROOT_DIR / ".agents").rglob("*.py"))
    for py_file in sorted(py_files):
        try:
            py_compile.compile(str(py_file), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Python syntax error di {py_file.relative_to(ROOT_DIR)}: {exc}")


def main() -> int:
    errors: list[str] = []
    if (ROOT_DIR / ".env").exists():
        # Only warn if .env is tracked in git; local untracked .env is normal.
        pass

    validate_tenants(errors)
    validate_dalil_bank(errors)
    validate_python_syntax(errors)

    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("VALIDATION OK: Semua config tenant, dalil-bank.json, dan syntax Python valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
