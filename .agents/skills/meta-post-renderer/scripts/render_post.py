#!/usr/bin/env python3
import argparse
import base64
import html
import json
import mimetypes
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = SKILL_DIR.parents[2]
ASSETS_DIR = SKILL_DIR / "assets"
GLOBAL_THEMES_DIR = ASSETS_DIR / "themes"

sys.path.insert(0, str(ROOT_DIR / "scripts"))
from tenant_config import (  # noqa: E402
    DEFAULT_TENANT,
    get_tenant_history_path,
    get_tenant_themes_dir,
    load_tenant_config,
)


def pick_next_theme(cfg: dict) -> str:
    rotation = cfg["themes"]["rotation"]
    if not rotation:
        return "jalanan-iklan"
    history_path = get_tenant_history_path(cfg["slug"])
    if history_path.exists():
        posts = json.loads(history_path.read_text(encoding="utf-8")).get("posts", [])
        if posts:
            last_theme = posts[-1].get("theme", "")
            if last_theme in rotation:
                idx = (rotation.index(last_theme) + 1) % len(rotation)
                return rotation[idx]
    return rotation[0]


def resolve_image_and_theme(data: dict, cfg: dict, default_theme: str = "auto") -> tuple[Path, str]:
    if data.get("image_path"):
        p = Path(data["image_path"]).expanduser().resolve()
        return p, data.get("theme", p.stem)
    theme_name = data.get("theme", default_theme)
    if theme_name == "auto":
        theme_name = pick_next_theme(cfg)
        print(f"Auto-rotated theme [{cfg['slug']}]: {theme_name}")

    search_dirs = [get_tenant_themes_dir(cfg["slug"]), GLOBAL_THEMES_DIR]
    for base_dir in search_dirs:
        if not base_dir.exists():
            continue
        for ext in (".jpg", ".jpeg", ".png", ".webp"):
            candidate = base_dir / f"{theme_name}{ext}"
            if candidate.exists():
                return candidate, theme_name

    raise FileNotFoundError(
        f"Theme '{theme_name}' tidak ditemukan di {search_dirs}. "
        f"Pilihan rotasi: {', '.join(cfg['themes']['rotation'])}, 'auto', atau isi 'image_path'."
    )


def to_data_uri(path_obj: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path_obj))
    if not mime:
        mime = "image/png"
    b64 = base64.b64encode(path_obj.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def get_place_data(data: dict) -> dict | None:
    return data.get("place") or data.get("umkm")


def format_location_line(place: dict | None, include_url: bool = True) -> str:
    if not place or not (place.get("address") or place.get("gmaps_url")):
        return ""
    loc_title = place.get("name", "").strip()
    addr = place.get("address", "").strip()
    loc_line = f"📍 {loc_title} — {addr}" if (loc_title and addr) else f"📍 {loc_title or addr}"
    if include_url and place.get("gmaps_url"):
        loc_line += f"\n{place['gmaps_url'].strip()}"
    return loc_line


def build_signboard_html(theme_name: str, place: dict | None, cfg: dict) -> str:
    signboard_themes = set(cfg["themes"].get("signboard_themes", []))
    if not place or not place.get("name") or theme_name not in signboard_themes:
        return ""
    name = html.escape(place["name"])
    promo = html.escape(place.get("promo", ""))
    promo_html = f'<div class="sign-promo">{promo}</div>' if promo else ""
    return f"""
    <div class="in-scene-sign sign-{theme_name}">
      <div class="sign-name">{name}</div>
      {promo_html}
    </div>
    """


def build_tenant_css(cfg: dict) -> str:
    pal = cfg.get("palette", {})
    rules = [
        f"body {{ background-color: {pal.get('background', '#F4EFE6')}; color: {pal.get('text', '#1C1E21')}; }}",
        f".glass-card {{ background: {pal.get('card_bg', 'rgba(250, 248, 243, 0.84)')}; }}",
        f".brand-pill, .headline, .footer-right {{ color: {pal.get('text', '#1C1E21')}; }}",
        f".brand-dot {{ background-color: {pal.get('accent', '#B56345')}; }}",
        f".quote-box {{ border-left-color: {pal.get('accent', '#B56345')}; }}",
        f".step-badge {{ color: {pal.get('accent', '#B56345')}; }}",
        f".tag-pill, .quote-source {{ color: {pal.get('muted', '#4E5D4E')}; }}",
    ]
    for theme_key, pos in cfg["themes"].get("signboard_positions", {}).items():
        props = []
        for k in ("left", "top", "width", "height", "padding"):
            if k in pos:
                props.append(f"{k}: {pos[k]};")
        if "rotate" in pos:
            props.append(f"transform: rotate({pos['rotate']});")
        if props:
            rules.append(f".sign-{theme_key} {{ {' '.join(props)} }}")
    return "\n    ".join(rules)


def render_html_to_png(html_content: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        page.set_content(html_content, wait_until="networkidle")
        page.screenshot(path=str(output_path), type="png")
        browser.close()


def get_hashtags(data: dict, cap: dict, cfg: dict) -> list[str]:
    hashtags = cap.get("hashtags")
    if not hashtags:
        tag_key = data.get("tag", "").upper()
        bank = cfg.get("hashtags", {})
        hashtags = bank.get(tag_key) or bank.get("DEFAULT", [])
    return list(hashtags)


def build_ig_caption(data: dict, cfg: dict) -> str | None:
    cap = data.get("caption")
    if not cap:
        return None
    if isinstance(cap, str):
        return cap.strip() + "\n"

    hook = cap.get("hook", "").strip()
    if len(hook) > 125:
        print(f"WARNING: IG hook ({len(hook)} karakter) > 125 karakter, berisiko terpotong 'More...' di IG.")

    parts = []
    if hook:
        parts.append(hook)
    if cap.get("body"):
        parts.append(cap["body"].strip())
    if cap.get("reflection"):
        parts.append(cap["reflection"].strip())
    if cap.get("cta"):
        parts.append(cap["cta"].strip())

    loc_line = format_location_line(get_place_data(data), include_url=True)
    if loc_line:
        parts.append(loc_line)

    hashtags = get_hashtags(data, cap, cfg)
    if len(hashtags) > 5:
        print(f"WARNING: Jumlah hashtag IG ({len(hashtags)}) > 5, dipangkas ke 5 agar tetap clean.")
        hashtags = hashtags[:5]
    if hashtags:
        parts.append(" ".join(hashtags))

    return "\n\n".join(parts) + "\n"


def build_threads_post(data: dict) -> str | None:
    custom = data.get("threads")
    if custom:
        text = custom.strip()
        if len(text) > 500:
            print(f"WARNING: Post Threads ({len(text)} karakter) > 500 karakter!")
        return text + "\n"

    cap = data.get("caption")
    if not cap:
        return None
    if isinstance(cap, str):
        text = cap.strip()
        if len(text) > 500:
            text = text[:497].rstrip() + "..."
        return text + "\n"

    parts = []
    hook = cap.get("hook", "").strip()
    if hook:
        parts.append(hook)

    if data.get("quote") and data.get("source"):
        parts.append(f'“{data["quote"].strip()}” ({data["source"].strip()})')
    elif cap.get("body"):
        parts.append(cap["body"].strip())

    reflection = cap.get("reflection", "").strip()
    if reflection:
        parts.append(reflection)

    loc_line = format_location_line(get_place_data(data), include_url=False)
    if loc_line:
        parts.append(loc_line)

    text = "\n\n".join(parts)
    if len(text) > 500:
        short_parts = [
            p
            for p in (
                hook,
                f'“{data["quote"].strip()}” ({data["source"].strip()})' if data.get("quote") and data.get("source") else "",
                loc_line,
            )
            if p
        ]
        text = "\n\n".join(short_parts)
        if len(text) > 500:
            text = text[:497].rstrip() + "..."
    if len(text) > 500:
        print(f"WARNING: Post Threads ({len(text)} karakter) > 500 karakter!")
    return text + "\n"


def build_fb_post(data: dict, cfg: dict) -> str | None:
    custom = data.get("facebook")
    if custom:
        return custom.strip() + "\n"

    cap = data.get("caption")
    if not cap:
        return None
    if isinstance(cap, str):
        return cap.strip() + "\n"

    parts = []
    for key in ("hook", "body", "reflection", "cta"):
        val = cap.get(key, "").strip()
        if val:
            parts.append(val)

    loc_line = format_location_line(get_place_data(data), include_url=True)
    if loc_line:
        parts.append(loc_line)

    hashtags = get_hashtags(data, cap, cfg)[:4]
    if hashtags:
        parts.append(" ".join(hashtags))

    return "\n\n".join(parts) + "\n"


def build_wa_channel_post(data: dict) -> str | None:
    custom = data.get("whatsapp")
    if custom:
        return custom.strip() + "\n"

    cap = data.get("caption")
    if not cap:
        return None
    if isinstance(cap, str):
        return cap.strip() + "\n"

    parts = []
    headline = data.get("headline", "").strip()
    if not headline and data.get("slides"):
        headline = data["slides"][0].get("headline", "").strip()
    if headline:
        parts.append(f"*{headline}*")

    if data.get("quote") and data.get("source"):
        parts.append(f'“{data["quote"].strip()}”\n— {data["source"].strip()}')
    elif cap.get("body"):
        parts.append(cap["body"].strip())

    reflection = cap.get("reflection", "").strip() or data.get("note", "").strip()
    if reflection:
        parts.append(reflection)

    loc_line = format_location_line(get_place_data(data), include_url=True)
    if loc_line:
        parts.append(loc_line)

    return "\n\n".join(parts) + "\n"


def build_single(data: dict, cfg: dict) -> str:
    template = (ASSETS_DIR / "single_quote.html").read_text(encoding="utf-8")
    img_path, theme_name = resolve_image_and_theme(data, cfg)
    img_uri = to_data_uri(img_path)
    replacements = {
        "{{TENANT_CSS}}": build_tenant_css(cfg),
        "{{BRAND_NAME}}": html.escape(cfg["name"]),
        "{{HANDLE}}": html.escape(cfg["handle"]),
        "{{TAGLINE}}": html.escape(cfg["tagline"]),
        "{{FOOTER_CTA}}": html.escape(cfg.get("footer_cta", "Save & Share")),
        "{{TAG}}": html.escape(data.get("tag", cfg.get("default_tag", "PENGINGAT HARIAN"))),
        "{{IMAGE_SRC}}": img_uri,
        "{{SIGNBOARD_HTML}}": build_signboard_html(theme_name, get_place_data(data), cfg),
        "{{HEADLINE}}": html.escape(data["headline"]),
        "{{QUOTE}}": html.escape(data["quote"]),
        "{{SOURCE}}": html.escape(data["source"]),
        "{{NOTE}}": html.escape(data.get("note", "")),
    }
    for k, v in replacements.items():
        template = template.replace(k, v)
    return template


def build_carousel_slide(tag: str, default_theme: str, slide: dict, global_place: dict | None, cfg: dict) -> str:
    template = (ASSETS_DIR / "carousel_slide.html").read_text(encoding="utf-8")
    slide_type = slide.get("type", "content")
    img_path, theme_name = resolve_image_and_theme(slide, cfg, default_theme=default_theme)
    img_uri = to_data_uri(img_path)
    place_data = get_place_data(slide) or global_place
    signboard_html = build_signboard_html(theme_name, place_data, cfg)

    if slide_type == "cover":
        body_html = f"""
        <h1 class="headline">{html.escape(slide['headline'])}</h1>
        <p class="subtitle">{html.escape(slide.get('subtitle', 'Geser pelan-pelan →'))}</p>
        """
        footer_right = "Swipe →"
    elif slide_type == "closing":
        body_html = f"""
        <div class="step-badge">PENUTUP</div>
        <h1 class="headline">{html.escape(slide['headline'])}</h1>
        <p class="subtitle">{html.escape(slide.get('subtitle', 'Simpan pengingat ini untuk hari-harimu.'))}</p>
        """
        footer_right = html.escape(slide.get("handle", cfg["handle"]))
    else:
        step = html.escape(slide.get("step", ""))
        step_html = f'<div class="step-badge">{step}</div>' if step else ""
        body_html = f"""
        {step_html}
        <h1 class="headline">{html.escape(slide['headline'])}</h1>
        <div class="quote-box">
          <p class="quote-text">“{html.escape(slide['quote'])}”</p>
          <div class="quote-source">— {html.escape(slide['source'])}</div>
        </div>
        """
        footer_right = "Swipe →"

    return (
        template.replace("{{TENANT_CSS}}", build_tenant_css(cfg))
        .replace("{{BRAND_NAME}}", html.escape(cfg["name"]))
        .replace("{{HANDLE}}", html.escape(cfg["handle"]))
        .replace("{{TAGLINE}}", html.escape(cfg["tagline"]))
        .replace("{{TAG}}", html.escape(tag))
        .replace("{{IMAGE_SRC}}", img_uri)
        .replace("{{SIGNBOARD_HTML}}", signboard_html)
        .replace("{{BODY_HTML}}", body_html)
        .replace("{{FOOTER_RIGHT}}", footer_right)
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render multi-tenant Meta posts (1080x1350 PNG + IG/Threads/FB/WA Channel copy)"
    )
    parser.add_argument("--input", required=True, help="Path to JSON post definition")
    parser.add_argument("--output-dir", required=True, help="Output directory for PNG and Meta copy files")
    parser.add_argument("--tenant", default=None, help=f"Slug tenant (default: dari JSON atau '{DEFAULT_TENANT}')")
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    tenant_slug = args.tenant or data.get("tenant") or DEFAULT_TENANT
    cfg = load_tenant_config(tenant_slug)

    out_dir = Path(args.output_dir)
    mode = data.get("mode", "single")

    if mode == "single":
        html_str = build_single(data, cfg)
        out_file = out_dir / "post_single.png"
        render_html_to_png(html_str, out_file)
        print(f"Rendered [{cfg['slug']}]: {out_file}")
    elif mode == "carousel":
        tag = data.get("tag", cfg.get("default_tag", "CATATAN PERJALANAN"))
        default_theme = data.get("theme", "auto")
        if default_theme == "auto":
            default_theme = pick_next_theme(cfg)
            print(f"Auto-rotated carousel theme [{cfg['slug']}]: {default_theme}")
        global_place = get_place_data(data)
        for idx, slide in enumerate(data.get("slides", []), start=1):
            html_str = build_carousel_slide(tag, default_theme, slide, global_place, cfg)
            out_file = out_dir / f"slide_{idx:02d}.png"
            render_html_to_png(html_str, out_file)
            print(f"Rendered [{cfg['slug']}]: {out_file}")
    else:
        raise ValueError(f"Unknown mode: {mode}")

    outputs = [
        ("caption_ig.txt", build_ig_caption(data, cfg)),
        ("post_threads.txt", build_threads_post(data)),
        ("post_fb.txt", build_fb_post(data, cfg)),
        ("post_wa_channel.txt", build_wa_channel_post(data)),
    ]
    for filename, content in outputs:
        if content:
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / filename
            out_path.write_text(content, encoding="utf-8")
            print(f"Generated: {out_path}")


if __name__ == "__main__":
    main()
