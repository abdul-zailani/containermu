#!/usr/bin/env python3
import argparse
import base64
import html
import json
import mimetypes
from pathlib import Path
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SKILL_DIR / "assets"
THEMES_DIR = ASSETS_DIR / "themes"


def resolve_image_path(data: dict, default_theme: str = "golden-hour") -> Path:
    if data.get("image_path"):
        return Path(data["image_path"]).expanduser().resolve()
    theme_name = data.get("theme", default_theme)
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        candidate = THEMES_DIR / f"{theme_name}{ext}"
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"Theme '{theme_name}' tidak ditemukan di {THEMES_DIR}. "
        f"Gunakan 'golden-hour', 'morning-ride', atau isi 'image_path'."
    )


def to_data_uri(path_obj: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path_obj))
    if not mime:
        mime = "image/png"
    b64 = base64.b64encode(path_obj.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def render_html_to_png(html_content: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        page.set_content(html_content, wait_until="networkidle")
        page.screenshot(path=str(output_path), type="png")
        browser.close()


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
    }
    for k, v in replacements.items():
        template = template.replace(k, v)
    return template


def build_carousel_slide(tag: str, default_theme: str, slide: dict) -> str:
    template = (ASSETS_DIR / "carousel_slide.html").read_text(encoding="utf-8")
    slide_type = slide.get("type", "content")
    img_uri = to_data_uri(resolve_image_path(slide, default_theme=default_theme))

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
        .replace("{{FOOTER_RIGHT}}", footer_right)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render @containermu IG posts (1080x1350 PNG)")
    parser.add_argument("--input", required=True, help="Path to JSON post definition")
    parser.add_argument("--output-dir", required=True, help="Output directory for PNG files")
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
        default_theme = data.get("theme", "golden-hour")
        for idx, slide in enumerate(data.get("slides", []), start=1):
            html_str = build_carousel_slide(tag, default_theme, slide)
            out_file = out_dir / f"slide_{idx:02d}.png"
            render_html_to_png(html_str, out_file)
            print(f"Rendered: {out_file}")
    else:
        raise ValueError(f"Unknown mode: {mode}")


if __name__ == "__main__":
    main()
