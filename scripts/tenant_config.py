#!/usr/bin/env python3
"""Shared multi-tenant configuration and path resolution helpers."""
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TENANTS_DIR = ROOT_DIR / "tenants"
BANK_PATH = ROOT_DIR / "data" / "dalil-bank.json"
DEFAULT_TENANT = "containermu"

DEFAULT_PALETTE = {
    "background": "#F4EFE6",
    "text": "#1C1E21",
    "accent": "#B56345",
    "muted": "#4E5D4E",
    "card_bg": "rgba(250, 248, 243, 0.84)",
}

DEFAULT_ROTATION = [
    "jalanan-iklan",
    "pom-bensin",
    "tempat-makan",
    "masjid",
]


def resolve_tenant_slug(tenant: str | None) -> str:
    slug = (tenant or DEFAULT_TENANT).strip()
    if not slug:
        return DEFAULT_TENANT
    return slug


def get_tenant_dir(tenant: str | None = None) -> Path:
    return TENANTS_DIR / resolve_tenant_slug(tenant)


def get_tenant_config_path(tenant: str | None = None) -> Path:
    return get_tenant_dir(tenant) / "config.json"


def get_tenant_history_path(tenant: str | None = None) -> Path:
    return get_tenant_dir(tenant) / "posted-history.json"


def get_tenant_themes_dir(tenant: str | None = None) -> Path:
    return get_tenant_dir(tenant) / "themes"


def get_tenant_output_root(tenant: str | None = None) -> Path:
    return get_tenant_dir(tenant) / "output"


def load_tenant_config(tenant: str | None = None) -> dict:
    slug = resolve_tenant_slug(tenant)
    cfg_path = get_tenant_config_path(slug)
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"Config tenant '{slug}' tidak ditemukan di {cfg_path}. "
            f"Gunakan salah satu folder di {TENANTS_DIR} (selain _template)."
        )
    raw = json.loads(cfg_path.read_text(encoding="utf-8"))
    themes_cfg = raw.get("themes", {})
    palette_cfg = {**DEFAULT_PALETTE, **raw.get("palette", {})}
    return {
        "slug": raw.get("slug", slug),
        "active": bool(raw.get("active", True)),
        "name": raw.get("name", slug.title()),
        "handle": raw.get("handle", f"@{slug}"),
        "tagline": raw.get("tagline", f"Wadah Pengingatmu · {slug}"),
        "default_tag": raw.get("default_tag", "PENGINGAT HARIAN"),
        "footer_cta": raw.get("footer_cta", "Save & Share"),
        "dalil_filter": raw.get("dalil_filter", {"theme_tags": []}),
        "themes": {
            "rotation": themes_cfg.get("rotation", list(DEFAULT_ROTATION)),
            "signboard_themes": themes_cfg.get("signboard_themes", list(DEFAULT_ROTATION)),
            "signboard_positions": themes_cfg.get("signboard_positions", {}),
        },
        "palette": palette_cfg,
        "hashtags": raw.get("hashtags", {"DEFAULT": [f"#{slug}", "#hadistshahih", "#pengingatdiri"]}),
        "telegram": raw.get("telegram", {
            "bot_token_env": "TELEGRAM_BOT_TOKEN",
            "chat_id_env": "TELEGRAM_CHAT_ID",
        }),
    }


def list_tenant_slugs(only_active: bool = False) -> list[str]:
    if not TENANTS_DIR.exists():
        return []
    slugs: list[str] = []
    for entry in sorted(TENANTS_DIR.iterdir()):
        if not entry.is_dir() or entry.name.startswith("_"):
            continue
        cfg_path = entry / "config.json"
        if not cfg_path.exists():
            continue
        if only_active:
            cfg = load_tenant_config(entry.name)
            if not cfg.get("active", False):
                continue
        slugs.append(entry.name)
    return slugs


def filter_dalil_for_tenant(dalil_list: list[dict], config: dict) -> list[dict]:
    allowed = config.get("dalil_filter", {}).get("theme_tags", [])
    if not allowed:
        return dalil_list
    allowed_upper = {str(t).strip().upper() for t in allowed if str(t).strip()}
    if not allowed_upper:
        return dalil_list
    return [d for d in dalil_list if str(d.get("theme_tag", "")).strip().upper() in allowed_upper]
