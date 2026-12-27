---
name: ig-post-renderer
description: Merender desain poster Instagram 4:5 (1080x1350 PNG) bergaya Clean Minimalist Editorial untuk @containermu menggunakan template HTML/CSS dan Playwright. Mendukung Single Quote Card dan Carousel.
---

# IG Post Renderer (`@containermu`)

Gunakan skill ini untuk menghasilkan gambar PNG siap posting (`1080x1350` / rasio `4:5`) bergaya **Clean Minimalist Editorial** yang mudah dibaca di feed IG oleh Gen Z dan Gen Alpha.

## Aset & Script

- Template Single Quote: [assets/single_quote.html](./assets/single_quote.html)
- Template Carousel Slide: [assets/carousel_slide.html](./assets/carousel_slide.html)
- Script Renderer: [scripts/render_post.py](./scripts/render_post.py)

## Cara Menggunakan

1. **Siapkan data JSON** sesuai format di bawah ini:

   **Untuk Single Quote Card (`mode: "single"`):**
   ```json
   {
     "mode": "single",
     "tag": "REZEKI HALAL",
     "image_path": "/path/ke/foto-vespa.png",
     "headline": "Yang Halal Selalu Bikin Tenang.",
     "quote": "Wahai manusia, makanlah dari makanan yang halal lagi baik yang terdapat di bumi.",
     "source": "QS. Al-Baqarah: 168",
     "note": "Motor boleh sederhana, yang penting sumbernya berkah."
   }
   ```

   **Untuk Carousel (`mode: "carousel"`):**
   ```json
   {
     "mode": "carousel",
     "tag": "ADAB DI JALAN",
     "slides": [
       {
         "type": "cover",
         "image_path": "/path/ke/foto-vespa.png",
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
   - Buka PNG hasil render menggunakan `view_file` untuk memastikan teks tidak terpotong, kontras jelas, dan *whitespace* tetap lega.
