#!/usr/bin/env python3
import argparse
import re
import sys
from pathlib import Path

HASHTAG_RE = re.compile(r"(?<!\w)#[A-Za-z0-9_]+")
AD_TERMS = ("support umkm", "kode promo", "diskon ", "order sekarang", "klik link bio")


def check_dir(out_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not out_dir.exists() or not out_dir.is_dir():
        return [f"Folder output tidak ditemukan: {out_dir}"], warnings

    pngs = sorted(p for p in out_dir.glob("*.png") if p.stat().st_size > 0)
    if not pngs:
        errors.append("Tidak ada file PNG valid (non-empty) di folder output.")

    # Instagram caption
    ig_path = out_dir / "caption_ig.txt"
    if not ig_path.exists():
        errors.append("caption_ig.txt tidak ditemukan.")
    else:
        ig_text = ig_path.read_text(encoding="utf-8").strip()
        if not ig_text:
            errors.append("caption_ig.txt kosong.")
        else:
            first_line = ig_text.splitlines()[0].strip()
            if len(first_line) > 125:
                warnings.append(f"Hook IG {len(first_line)} karakter (>125, rawan terpotong 'More...').")
            tags = HASHTAG_RE.findall(ig_text)
            if len(tags) > 5:
                errors.append(f"Hashtag IG berjumlah {len(tags)} (maks. 5): {' '.join(tags)}")
            low = ig_text.lower()
            for term in AD_TERMS:
                if term in low:
                    errors.append(f"caption_ig.txt mengandung indikasi teks iklan ('{term.strip()}').")

    # Threads
    th_path = out_dir / "post_threads.txt"
    if th_path.exists():
        th_text = th_path.read_text(encoding="utf-8").strip()
        if len(th_text) > 500:
            errors.append(f"post_threads.txt {len(th_text)} karakter (maks. 500).")
        th_tags = HASHTAG_RE.findall(th_text)
        if len(th_tags) > 2:
            warnings.append(f"post_threads.txt memiliki {len(th_tags)} hashtag (hindari hashtag wall).")

    # Facebook Page
    fb_path = out_dir / "post_fb.txt"
    if fb_path.exists():
        fb_text = fb_path.read_text(encoding="utf-8").strip()
        fb_tags = HASHTAG_RE.findall(fb_text)
        if len(fb_tags) > 4:
            errors.append(f"Hashtag FB berjumlah {len(fb_tags)} (maks. 4).")
        low = fb_text.lower()
        for term in AD_TERMS:
            if term in low:
                errors.append(f"post_fb.txt mengandung indikasi teks iklan ('{term.strip()}').")

    # WhatsApp Channel
    wa_path = out_dir / "post_wa_channel.txt"
    if wa_path.exists():
        wa_text = wa_path.read_text(encoding="utf-8").strip()
        wa_tags = HASHTAG_RE.findall(wa_text)
        if wa_tags:
            errors.append(f"post_wa_channel.txt tidak boleh memakai hashtag: {' '.join(wa_tags)}")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="QA checker untuk output konten Meta multi-tenant")
    parser.add_argument("output_dir", help="Path ke folder output postingan")
    parser.add_argument("--tenant", default="containermu", help="Slug tenant (opsional, untuk info log)")
    args = parser.parse_args()

    errors, warnings = check_dir(Path(args.output_dir))
    for w in warnings:
        print(f"WARN [{args.tenant}]: {w}")
    for e in errors:
        print(f"FAIL [{args.tenant}]: {e}")

    if errors:
        print(f"QA STATUS [{args.tenant}]: REVISI ({len(errors)} error, {len(warnings)} warning)")
        return 1

    print(f"QA STATUS [{args.tenant}]: LULUS ({len(warnings)} warning)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
