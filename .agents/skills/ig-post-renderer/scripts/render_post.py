#!/usr/bin/env python3
import argparse
import base64
import html
import json
import mimetypes
from pathlib import Path
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = SKILL_DIR.parents[2]
ASSETS_DIR = SKILL_DIR / "assets"
THEMES_DIR = ASSETS_DIR / "themes"
HISTORY_PATH = ROOT_DIR / "data" / "posted-history.json"

ROTATION_ORDER = [
    "jalanan-iklan",
    "pom-bensin",
    "tempat-makan",
    "morning-ride",
    "golden-hour",
]

HASHTAG_BANKS = {
    "ADAB DI JALAN": [
        "#containermu", "#adabdijalan", "#vespasunnah",
        "#hadistshahih", "#vespaindonesia", "#sunmorivespa"
    ],
    "REZEKI HALAL": [
        "#containermu", "#rezekihalal", "#vespasunnah",
        "#vespakeluarga", "#adabmuslim", "#pengingatdiri"
    ],
    "ISTIQOMAH": [
        "#containermu", "#istiqomah", "#vespasunnah",
        "#hadistshahih", "#vespaindonesia", "#pengingatdiri"
    ],
    "DOA SAFAR": [
        "#containermu", "#doasafar", "#vespasunnah",
        "#touringvespa", "#hadistshahih", "#vespakeluarga"
    ],
    "DEFAULT": [
        "#containermu", "#vespasunnah", "#hadistshahih",
        "#vespaindonesia", "#pengingatdiri", "#sunnahharian"
    ],
}


def pick_next_theme() -> str:
    if HISTORY_PATH.exists():
        posts = json.loads(HISTORY_PATH.read_text(encoding="utf-8")).get("posts", [])
        if posts:
            last_theme = posts[-1].get("theme", "")
            if last_theme in ROTATION_ORDER:
                idx = (ROTATION_ORDER.index(last_theme) + 1) % len(ROTATION_ORDER)
                return ROTATION_ORDER[idx]
    return ROTATION_ORDER[0]


def resolve_image_path(data: dict, default_theme: str = "auto") -> Path:
    if data.get("image_path"):
        return Path(data["image_path"]).expanduser().resolve()
    theme_name = data.get("theme", default_theme)
    if theme_name == "auto":
        theme_name = pick_next_theme()
        print(f"Auto-rotated theme: {theme_name}")
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        candidate = THEMES_DIR / f"{theme_name}{ext}"
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"Theme '{theme_name}' tidak ditemukan di {THEMES_DIR}. "
        f"Pilihan: {', '.join(ROTATION_ORDER)}, 'auto', atau isi 'image_path'."
    )


def to_data_uri(path_obj: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path_obj))
    if not mime:
        mime = "image/png"
    b64 = base64.b64encode(path_obj.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_umkm_html(data: dict) -> str:
    umkm = data.get("umkm")
    if not umkm:
        return ""
    name = html.escape(umkm.get("name", ""))
    promo = html.escape(umkm.get("promo", ""))
    location = html.escape(umkm.get("location", ""))
    right_text = " · ".join(p for p in (promo, location) if p)
    return f"""
      <div class="umkm-banner">
        <div class="umkm-left">
          <span class="umkm-badge">Support UMKM</span>
          <span class="umkm-name">{name}</span>
        </div>
        <span class="umkm-promo">{right_text}</span>
      </div>
    """


def render_html_to_png(html_content: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        page.set_content(html_content, wait_until="networkidle")
        page.screenshot(path=str(output_path), type="png")
        browser.close()


def build_caption(data: dict) -> str | None:
    cap = data.get("caption")
    if not cap:
        return None

    if isinstance(cap, str):
        return cap.strip() + "\n"

    hook = cap.get("hook", "").strip()
    if len(hook) > 125:
        print(f"WARNING: Hook caption ({len(hook)} karakter) > 125 karakter, berisiko terpotong 'More...' di IG.")

    parts = []
    if hook:
        parts.append(hook)
    if cap.get("body"):
        parts.append(cap["body"].strip())
    if cap.get("reflection"):
        parts.append(cap["reflection"].strip())
    if cap.get("cta"):
        parts.append(cap["cta"].strip())

    umkm = data.get("umkm")
    if umkm and umkm.get("name"):
        ig = f" ({umkm['ig_handle']})" if umkm.get("ig_handle") else ""
        promo_line = f" — {umkm['promo']}" if umkm.get("promo") else ""
        parts.append(f"🤝 Support UMKM Lokal: {umkm['name']}{ig}{promo_line}")

    hashtags = cap.get("hashtags")
    if not hashtags:
        tag_key = data.get("tag", "").upper()
        hashtags = HASHTAG_BANKS.get(tag_key, HASHTAG_BANKS["DEFAULT"])
    if len(hashtags) > 8:
        print(f"WARNING: Jumlah hashtag ({len(hashtags)}) > 8, dipangkas ke 8 agar tetap clean.")
        hashtags = hashtags[:8]

    parts.append(" ".join(hashtags))
    return "\n\n".join(parts) + "\n"


def build_single(data: dict) -> str:
    template = (ASSETS_DIR / "single_quote.html").read_text(encoding="utf-8")
    img_uri = to_data_uri(resolve_image_path(data))
    replacements = {
        "{{TAG}}": html.escape(data.get("tag", "PENGINGAT HARIAN")),
        "{{IMAGE_SRC}}": img_uri,
        "{{HEADLINE}}": html.escape(data["headline"]),
        "{{QUOTE}}": html.escape(data["quote"]),
        "{{SOURCE}}": html.escape(data["source"]),
        "{{NOTE}}": html.escape(data.get("note", "")),
        "{{UMKM_HTML}}": build_umkm_html(data),
    }
    for k, v in replacements.items():
        template = template.replace(k, v)
    return template


def build_carousel_slide(tag: str, default_theme: str, slide: dict, global_umkm: dict | None) -> str:
    template = (ASSETS_DIR / "carousel_slide.html").read_text(encoding="utf-8")
    slide_type = slide.get("type", "content")
    img_uri = to_data_uri(resolve_image_path(slide, default_theme=default_theme))
    umkm_data = slide.get("umkm") or (global_umkm if slide_type in ("cover", "closing") else None)
    umkm_html = build_umkm_html({"umkm": umkm_data}) if umkm_data else ""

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
        <p class="subtitle">{html.escape(slide.get('subtitle', 'Simpan pengingat ini untuk riding berikutnya.'))}</p>
        """
        footer_right = html.escape(slide.get("handle", "@containermu"))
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
        template.replace("{{TAG}}", html.escape(tag))
        .replace("{{IMAGE_SRC}}", img_uri)
        .replace("{{BODY_HTML}}", body_html)
        .replace("{{UMKM_HTML}}", umkm_html)
        .replace("{{FOOTER_RIGHT}}", footer_right)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render @containermu IG posts (1080x1350 PNG + caption.txt)")
    parser.add_argument("--input", required=True, help="Path to JSON post definition")
    parser.add_argument("--output-dir", required=True, help="Output directory for PNG and caption files")
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    out_dir = Path(args.output_dir)
    mode = data.get("mode", "single")

    if mode == "single":
        html_str = build_single(data)
        out_file = out_dir / "post_single.png"
        render_html_to_png(html_str, out_file)
        print(f"Rendered: {out_file}")
    elif mode == "carousel":
        tag = data.get("tag", "CATATAN PERJALANAN")
        default_theme = data.get("theme", "auto")
        if default_theme == "auto":
            default_theme = pick_next_theme()
            print(f"Auto-rotated carousel theme: {default_theme}")
        global_umkm = data.get("umkm")
        for idx, slide in enumerate(data.get("slides", []), start=1):
            html_str = build_carousel_slide(tag, default_theme, slide, global_umkm)
            out_file = out_dir / f"slide_{idx:02d}.png"
            render_html_to_png(html_str, out_file)
            print(f"Rendered: {out_file}")
    else:
        raise ValueError(f"Unknown mode: {mode}")

    caption_text = build_caption(data)
    if caption_text:
        out_dir.mkdir(parents=True, exist_ok=True)
        cap_file = out_dir / "caption.txt"
        cap_file.write_text(caption_text, encoding="utf-8")
        print(f"Generated: {cap_file}")


if __name__ == "__main__":
    main()
