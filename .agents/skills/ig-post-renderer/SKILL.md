---
name: ig-post-renderer
description: Merender desain poster Instagram 4:5 (1080x1350 PNG) bergaya Full-Bleed Scene + Clean Glass Card dengan ilustrasi signature keluarga Vespa tanpa wajah untuk @containermu.
---

# IG Post Renderer (`@containermu`)

Gunakan skill ini untuk menghasilkan gambar PNG siap posting (`1080x1350` / rasio `4:5`) secara **plug-and-play** menggunakan preset background ilustrasi keluarga naik Vespa sidecar (*faceless*).

## Preset Background Plug-and-Play (Rotasi Otomatis)

Tersedia 6 preset ilustrasi keluarga Vespa (*faceless*) dengan papan nama **polos kosong** di [assets/themes/](./assets/themes/):
- `"jalanan-iklan"` — Jalanan dengan papan reklame kosong di tepi jalan.
- `"pom-bensin"` — SPBU klasik minimalis dengan papan reklame kosong.
- `"tempat-makan"` — Kedai / rumah makan santai dengan papan nama kayu kosong.
- `"masjid"` — Masjid minimalis modern dengan papan nama kosong di depan gerbang.
- `"morning-ride"` — Suasana pagi sejuk cerah.
- `"golden-hour"` — Suasana senja keemasan hangat.
- `"auto"` *(Default)* — Otomatis memutar tema berikutnya berdasarkan `data/posted-history.json`.

*(Opsional: jika user menyebutkan nama tempat/masjid/UMKM atau melampirkan alamat Google Maps di sesi chat, tambahkan blok `"place": {"name": "...", "promo": "...", "address": "...", "gmaps_url": "..."}`. `name`/`promo` akan tampil di papan ilustrasi, sedangkan `address`/`gmaps_url` tampil sebagai `📍` di `caption.txt`. Jika tidak diisi, papan dan caption tetap polos bersih.)*

## Aset & Script

- Template Single Quote: [assets/single_quote.html](./assets/single_quote.html)
- Template Carousel Slide: [assets/carousel_slide.html](./assets/carousel_slide.html)
- Script Renderer: [scripts/render_post.py](./scripts/render_post.py)

## Cara Menggunakan

1. **Siapkan data JSON** (cukup pilih `"theme"`):

   **Untuk Single Quote Card (`mode: "single"`):**
   ```json
   {
     "mode": "single",
     "theme": "golden-hour",
     "tag": "ADAB DI JALAN",
     "headline": "Tenang di Jalan, Berkah di Tujuan.",
     "quote": "Menyingkirkan gangguan dari jalan adalah bagian dari cabang keimanan.",
     "source": "HR. Muslim no. 35",
     "note": "Pelan bukan berarti tertinggal. Jaga adab, jaga lisan, dan hargai sesama.",
     "caption": {
       "hook": "Pelan di jalan bukan berarti tertinggal.",
       "body": "Menyingkirkan gangguan dari jalan adalah bagian dari cabang keimanan (HR. Muslim no. 35 — Shahih).",
       "reflection": "Jaga adab, jaga lisan, dan hargai sesama pengguna jalan.",
       "cta": "Save pengingat ini sebelum riding berikutnya."
     }
   }
   ```
   *(Blok `"caption"` opsional. Jika diisi, script otomatis membuat `caption.txt` siap copy-paste ke IG, mengecek panjang hook ≤125 karakter, dan menambahkan 5–8 hashtag sesuai `"tag"`.)*

   **Untuk Carousel (`mode: "carousel"`):**
   ```json
   {
     "mode": "carousel",
     "theme": "morning-ride",
     "tag": "ADAB DI JALAN",
     "slides": [
       {
         "type": "cover",
         "headline": "3 Adab Riding Biar Perjalanan Berkah.",
         "subtitle": "Geser pelan-pelan →"
       },
       {
         "type": "content",
         "step": "01 / 03",
         "headline": "Singkirkan Gangguan, Jangan Jadi Gangguan.",
         "quote": "Menyingkirkan gangguan dari jalan adalah bagian dari cabang keimanan.",
         "source": "HR. Muslim no. 35"
       },
       {
         "type": "closing",
         "headline": "Pelan di Jalan, Tenang di Hati.",
         "subtitle": "Simpan pengingat ini untuk riding berikutnya.",
         "handle": "@containermu"
       }
     ]
   }
   ```

2. **Jalankan script renderer:**
   ```bash
   python3 .agents/skills/ig-post-renderer/scripts/render_post.py \
     --input data.json \
     --output-dir ./output
   ```

3. **Verifikasi Hasil:**
   - Buka PNG hasil render menggunakan `view_file` untuk memastikan teks tidak menutupi karakter keluarga/Vespa dan kontras kartu tetap bersih.
