---
name: hadist-quote-generator
description: Menghasilkan konten hadist shahih/hasan, atsar Salafush Shalih, refleksi sunnah, dan caption Instagram yang hangat untuk akun @containermu bernuansa komunitas Vespa.
---

# Hadist Quote Generator (`@containermu`)

Gunakan skill ini saat user meminta ide quote hadist, terjemahan, refleksi sunnah, atau caption Instagram untuk `@containermu`.

## Referensi Wajib

Sebelum menulis konten, baca panduan gaya dan daftar tema di [style-and-sources.md](./references/style-and-sources.md).

## Prosedur Eksekusi

1. **Pahami Tema & Format:**
   - Tentukan topik yang diminta user (misal: adab di jalan, safar/touring, sabar, ukhuwah, menjaga salat, keikhlasan).
   - Tentukan format output: **Single Post (Feed)**, **Carousel (3–5 slide)**, atau **Caption Reels**.

2. **Pilih & Verifikasi Dalil:**
   - Pilih **hanya hadist berderajat Shahih atau Hasan** (utamakan *Muttafaqun 'alaih* / Bukhari / Muslim, atau yang dishahihkan/dihasankan oleh ulama ahli hadist seperti Syaikh Al-Albani).
   - Boleh menambahkan atsar Salafush Shalih atau perkataan ulama mu'tabar sebagai penguat makna.
   - **Dilarang** memakai hadist dhaif, maudhu', atau kutipan tanpa sumber jelas.
   - Pastikan teks terjemahan akurat dan tidak mengubah maksud syar'i.

3. **Susun Konten dengan Pendekatan `@containermu` (Gen Z & Alpha):**
   - **Teks Poster / Slide (Clean & Scannable):**
     - *Headline* singkat & ngena (maksimal 5–8 kata, ukuran besar agar terbaca dari thumbnail feed).
     - Kutipan inti hadist/dalil yang ringkas (1–2 kalimat) + nama perawi/takhrij yang jelas di bagian bawah.
     - Hindari paragraf panjang di dalam gambar; pindahkan penjelasan detail ke caption atau pecah menjadi Carousel.
   - **Caption Instagram (terintegrasi dengan `ig-post-renderer`):**
     - *Hook* pembuka (maksimal 125 karakter agar tidak terpotong *"More..."* di IG) yang dekat dengan keseharian anak Vespa.
     - Penjelasan ringkas atau terjemahan lengkap hadist + sumber takhrij yang jelas.
     - Refleksi praktis (*actionable reminder*) yang lembut dan tidak menggurui.
     - Ajakan kebaikan (*call to reflection*) + 5–8 hashtag relevan (otomatis diformat ke `caption.txt` oleh `render_post.py` jika disertakan dalam JSON).

4. **Cek Kepatuhan:**
   - Pastikan bahasa Indonesia terasa santai, hangat, dan ramah untuk komunitas.
   - Pastikan tidak ada nada menghakimi, debat khilafiyah, atau labelisasi yang memicu perpecahan.
