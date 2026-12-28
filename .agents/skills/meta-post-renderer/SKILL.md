---
name: meta-post-renderer
description: Merender desain visual universal 4:5 (1080x1350 PNG) dan 4 file teks siap copy-paste lintas ekosistem Meta (Instagram, Threads, Facebook Page, WhatsApp Channel) untuk berbagai tenant (default @containermu).
---

# Meta Post Renderer (`@containermu`)

Gunakan skill ini untuk menghasilkan gambar PNG siap posting (`1080x1350` / rasio `4:5` universal untuk IG, Threads, FB Page, dan WA Channel) secara **plug-and-play**, sekaligus 4 file teks yang dioptimalkan untuk masing-masing platform Meta.

## Preset Background Plug-and-Play (Rotasi Otomatis)

Tersedia 6 preset ilustrasi keluarga Vespa (*faceless*) di [assets/themes/](./assets/themes/) sebagai fallback global. Untuk tenant khusus, taruh aset di `tenants/<slug>/themes/<nama-tema>.{png,jpg}` dan atur branding/palet/rotasi di `tenants/<slug>/config.json`:
- **Rotasi otomatis (`"theme": "auto"`, default — 4 tema berpapan polos kosong):**
  - `"jalanan-iklan"` — Jalanan dengan papan reklame kosong di tepi jalan.
  - `"pom-bensin"` — SPBU klasik minimalis dengan papan reklame kosong.
  - `"tempat-makan"` — Kedai / rumah makan santai dengan papan nama kayu kosong.
  - `"masjid"` — Masjid minimalis modern dengan papan nama kosong di depan gerbang.
- **Pilihan manual (tanpa papan reklame):**
  - `"morning-ride"` — Suasana pagi sejuk cerah.
  - `"golden-hour"` — Suasana senja keemasan hangat.

*(Opsional: jika user menyebutkan nama tempat/masjid/UMKM atau melampirkan alamat Google Maps di sesi chat, tambahkan blok `"place": {"name": "...", "promo": "...", "address": "...", "gmaps_url": "..."}`. `name`/`promo` tampil di papan ilustrasi, sedangkan `address`/`gmaps_url` tampil sebagai `📍` di teks caption. **Jangan** taruh teks promosi iklan di caption. Jika `"place"` tidak diisi, papan dan caption tetap polos bersih.)*

## Output Lintas Ekosistem Meta

Jika JSON menyertakan blok `"caption"`, script otomatis membuat 4 file teks siap copy-paste di `--output-dir`:
- `caption_ig.txt` — Hook ≤125 karakter (diperingatkan jika melebihi), isi, refleksi, CTA, `📍` opsional, dan maks. 5 hashtag.
- `post_threads.txt` — Gaya ngobrol Gen Z/Alpha ringkas **≤500 karakter** tanpa *hashtag wall* (bisa di-override lewat field `"threads"`).
- `post_fb.txt` — Storytelling lebih hangat untuk komunitas Vespa Facebook, `📍` + link GMaps clickable opsional, 2–4 hashtag (bisa di-override lewat field `"facebook"`).
- `post_wa_channel.txt` — Format broadcast WhatsApp Channel (`*bold*`), tanpa hashtag (bisa di-override lewat field `"whatsapp"`).

## Aset & Script

- Template Single Quote: [assets/single_quote.html](./assets/single_quote.html)
- Template Carousel Slide: [assets/carousel_slide.html](./assets/carousel_slide.html)
- Script Renderer: [scripts/render_post.py](./scripts/render_post.py)

## Cara Menggunakan

1. **Siapkan data JSON:**

   **Untuk Single Quote Card (`mode: "single"`):**
   ```json
   {
     "mode": "single",
     "theme": "auto",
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

   **Untuk Carousel (`mode: "carousel"`):**
   ```json
   {
     "mode": "carousel",
     "theme": "auto",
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
   Gunakan `--tenant <slug>` (default `containermu`, atau isi `"tenant"` di JSON). Jika `playwright` belum terpasang di Python sistem, jalankan lewat `uv run --with playwright`:
   ```bash
   python3 .agents/skills/meta-post-renderer/scripts/render_post.py \
     --tenant containermu \
     --input data.json \
     --output-dir ./output

   # Alternatif via uv (tambahkan --offline jika wheel cache sudah tersedia):
   uv run --with playwright python3 .agents/skills/meta-post-renderer/scripts/render_post.py \
     --tenant containermu \
     --input data.json \
     --output-dir ./output
   ```

3. **Verifikasi Hasil:**
   - Buka PNG hasil render menggunakan `view_file` untuk memastikan teks tidak menutupi karakter keluarga/Vespa dan teks papan (bila ada) berada tepat di tengah.
   - Cek isi `caption_ig.txt`, `post_threads.txt` (≤500 karakter), `post_fb.txt`, dan `post_wa_channel.txt`.
