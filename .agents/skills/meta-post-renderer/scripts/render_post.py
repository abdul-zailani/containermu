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
    "masjid",
]

HASHTAG_BANKS = {
    "ADAB DI JALAN": [
        "#containermu", "#adabdijalan", "#vespasunnah",
        "#hadistshahih", "#vespaindonesia"
    ],
    "REZEKI HALAL": [
        "#containermu", "#rezekihalal", "#vespasunnah",
        "#hadistshahih", "#pengingatdiri"
    ],
    "ISTIQOMAH": [
        "#containermu", "#istiqomah", "#vespasunnah",
        "#hadistshahih", "#pengingatdiri"
    ],
    "DOA SAFAR": [
        "#containermu", "#doasafar", "#vespasunnah",
        "#hadistshahih", "#vespaindonesia"
    ],
    "SHALAT BERJAMAAH": [
        "#containermu", "#shalatberjamaah", "#vespasunnah",
        "#hadistshahih", "#pengingatdiri"
    ],
    "QANA'AH": [
        "#containermu", "#qanaah", "#vespasunnah",
        "#hadistshahih", "#pengingatdiri"
    ],
    "DEFAULT": [
        "#containermu", "#vespasunnah", "#hadistshahih",
        "#vespaindonesia", "#pengingatdiri"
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


def resolve_image_and_theme(data: dict, default_theme: str = "auto") -> tuple[Path, str]:
    if data.get("image_path"):
        p = Path(data["image_path"]).expanduser().resolve()
        return p, data.get("theme", p.stem)
    theme_name = data.get("theme", default_theme)
    if theme_name == "auto":
        theme_name = pick_next_theme()
        print(f"Auto-rotated theme: {theme_name}")
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        candidate = THEMES_DIR / f"{theme_name}{ext}"
        if candidate.exists():
            return candidate, theme_name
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


def pick_card_size_class(headline: str, quote: str, note: str = "") -> str:
    total = len((headline or "").strip()) + len((quote or "").strip()) + len((note or "").strip())
    if total > 460:
        return "card--xl"
    if total > 300:
        return "card--long"
    if total > 180:
        return "card--medium"
    return ""


def render_html_to_png(html_content: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        page.set_content(html_content, wait_until="networkidle")
        page.screenshot(path=str(output_path), type="png")
        browser.close()


def get_hashtags(data: dict, cap: dict) -> list[str]:
    hashtags = cap.get("hashtags")
    if not hashtags:
        tag_key = data.get("tag", "").upper()
        hashtags = HASHTAG_BANKS.get(tag_key, HASHTAG_BANKS["DEFAULT"])
    return list(hashtags)


def clean_outer_quotes(text: str) -> str:
    s = (text or "").strip()
    while len(s) >= 2 and s[0] in ('"', "“", "'") and s[-1] in ('"', "”", "'"):
        s = s[1:-1].strip()
    return s


def format_card_source(item: dict) -> str:
    source = (item.get("source") or "").strip()
    attr = (item.get("source_attribution") or "").strip()
    if attr and attr not in source:
        return f"{source} · {attr}" if source else attr
    return source


def format_attribution_lines(data: dict, existing_text: str) -> list[str]:
    lines: list[str] = []
    attr = (data.get("source_attribution") or "").strip()
    if attr and attr not in existing_text:
        lines.append(attr)
    expl_url = (data.get("explanation_url") or "").strip()
    if expl_url and expl_url not in existing_text:
        lines.append(f"Penjelasan utuh: {expl_url}")
    return lines


def build_ig_caption(data: dict) -> str | None:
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

    explanation = (cap.get("explanation") or "").replace("\r\n", "\n").strip()
    reflection = (cap.get("reflection") or "").strip()

    tail_parts = []
    if cap.get("cta"):
        tail_parts.append(cap["cta"].strip())
    tail_parts.extend(format_attribution_lines(data, "\n".join(parts + tail_parts)))
    loc_line = format_location_line(get_place_data(data), include_url=True)
    if loc_line:
        tail_parts.append(loc_line)
    hashtags = get_hashtags(data, cap)
    if len(hashtags) > 5:
        print(f"WARNING: Jumlah hashtag IG ({len(hashtags)}) > 5, dipangkas ke 5 agar tetap clean.")
        hashtags = hashtags[:5]
    if hashtags:
        tail_parts.append(" ".join(hashtags))

    if explanation:
        candidate = "\n\n".join(parts + [f"Penjelasan:\n{explanation}"] + tail_parts) + "\n"
        if len(candidate) <= 2200:
            return candidate
        print(f"INFO: Penjelasan utuh ({len(explanation)} karakter) membuat caption IG > 2200; memakai tautan penjelasan utuh saja.")

    if reflection:
        parts.append(reflection)
    parts.extend(tail_parts)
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

    card_source = format_card_source(data)
    if data.get("quote") and card_source:
        parts.append(f'“{clean_outer_quotes(data["quote"])}” ({card_source})')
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
        # Keep auto-derived Threads post strictly <= 500 chars
        short_parts = [p for p in (hook, f'“{clean_outer_quotes(data["quote"])}” ({card_source})' if data.get("quote") and card_source else "", loc_line) if p]
        text = "\n\n".join(short_parts)
        if len(text) > 500:
            text = text[:497].rstrip() + "..."
    if len(text) > 500:
        print(f"WARNING: Post Threads ({len(text)} karakter) > 500 karakter!")
    return text + "\n"


def build_fb_post(data: dict) -> str | None:
    custom = data.get("facebook")
    if custom:
        return custom.strip() + "\n"

    cap = data.get("caption")
    if not cap:
        return None
    if isinstance(cap, str):
        return cap.strip() + "\n"

    parts = []
    for key in ("hook", "body"):
        val = cap.get(key, "").strip()
        if val:
            parts.append(val)
    expl = (cap.get("explanation") or "").replace("\r\n", "\n").strip()
    if expl:
        parts.append(f"Penjelasan:\n{expl}")
    for key in ("reflection", "cta"):
        val = cap.get(key, "").strip()
        if val:
            parts.append(val)

    parts.extend(format_attribution_lines(data, "\n".join(parts)))

    loc_line = format_location_line(get_place_data(data), include_url=True)
    if loc_line:
        parts.append(loc_line)

    hashtags = get_hashtags(data, cap)[:4]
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

    card_source = format_card_source(data)
    if data.get("quote") and card_source:
        parts.append(f'“{clean_outer_quotes(data["quote"])}”\n— {card_source}')
    elif cap.get("body"):
        parts.append(cap["body"].strip())

    expl = (cap.get("explanation") or "").replace("\r\n", "\n").strip()
    if expl:
        parts.append(f"Penjelasan:\n{expl}")

    reflection = cap.get("reflection", "").strip() or data.get("note", "").strip()
    if reflection:
        parts.append(reflection)

    parts.extend(format_attribution_lines(data, "\n".join(parts)))

    loc_line = format_location_line(get_place_data(data), include_url=True)
    if loc_line:
        parts.append(loc_line)

    return "\n\n".join(parts) + "\n"


def build_single(data: dict) -> str:
    template = (ASSETS_DIR / "single_quote.html").read_text(encoding="utf-8")
    img_path, _theme_name = resolve_image_and_theme(data)
    img_uri = to_data_uri(img_path)
    quote_clean = clean_outer_quotes(data["quote"])
    note_clean = (data.get("note") or "").strip()
    card_class = pick_card_size_class(data["headline"], quote_clean, note_clean)
    replacements = {
        "{{TAG}}": html.escape(data.get("tag", "PENGINGAT HARIAN")),
        "{{IMAGE_SRC}}": img_uri,
        "{{CARD_CLASS}}": card_class,
        "{{HEADLINE}}": html.escape(data["headline"]),
        "{{QUOTE}}": html.escape(quote_clean),
        "{{SOURCE}}": html.escape(format_card_source(data)),
        "{{NOTE}}": html.escape(note_clean),
    }
    for k, v in replacements.items():
        template = template.replace(k, v)
    return template


def build_carousel_slide(tag: str, default_theme: str, slide: dict, _global_place: dict | None) -> str:
    template = (ASSETS_DIR / "carousel_slide.html").read_text(encoding="utf-8")
    slide_type = slide.get("type", "content")
    img_path, _theme_name = resolve_image_and_theme(slide, default_theme=default_theme)
    img_uri = to_data_uri(img_path)
    card_class = pick_card_size_class(slide.get("headline", ""), slide.get("quote", ""), slide.get("subtitle", ""))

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
          <p class="quote-text">“{html.escape(clean_outer_quotes(slide['quote']))}”</p>
          <div class="quote-source">— {html.escape(format_card_source(slide))}</div>
        </div>
        """
        footer_right = "Swipe →"

    return (
        template.replace("{{TAG}}", html.escape(tag))
        .replace("{{IMAGE_SRC}}", img_uri)
        .replace("{{CARD_CLASS}}", card_class)
        .replace("{{BODY_HTML}}", body_html)
        .replace("{{FOOTER_RIGHT}}", footer_right)
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render @containermu Meta posts (1080x1350 PNG + IG/Threads/FB/WA Channel copy)"
    )
    parser.add_argument("--input", required=True, help="Path to JSON post definition")
    parser.add_argument("--output-dir", required=True, help="Output directory for PNG and Meta copy files")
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
        global_place = get_place_data(data)
        for idx, slide in enumerate(data.get("slides", []), start=1):
            html_str = build_carousel_slide(tag, default_theme, slide, global_place)
            out_file = out_dir / f"slide_{idx:02d}.png"
            render_html_to_png(html_str, out_file)
            print(f"Rendered: {out_file}")
    else:
        raise ValueError(f"Unknown mode: {mode}")

    outputs = [
        ("caption_ig.txt", build_ig_caption(data)),
        ("post_threads.txt", build_threads_post(data)),
        ("post_fb.txt", build_fb_post(data)),
        ("post_wa_channel.txt", build_wa_channel_post(data)),
    ]
    for filename, content in outputs:
        if content:
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / filename
            out_path.write_text(content, encoding="utf-8")
            print(f"Generated: {out_path}")

    if any(data.get(k) for k in ("source_provider", "source_attribution", "explanation_url")):
        out_dir.mkdir(parents=True, exist_ok=True)
        meta_path = out_dir / "source_meta.json"
        meta = {
            "source_provider": data.get("source_provider", ""),
            "source_attribution": data.get("source_attribution", ""),
            "explanation_url": data.get("explanation_url", ""),
        }
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Generated: {meta_path}")


if __name__ == "__main__":
    main()
