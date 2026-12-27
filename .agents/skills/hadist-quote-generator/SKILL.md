---
name: hadist-quote-generator
description: Menghasilkan konten hadist shahih/hasan, ayat Al-Qur'an terverifikasi, atsar Salafush Shalih, refleksi sunnah, dan copywriting lintas ekosistem Meta (IG, Threads, FB Page, WA Channel) untuk @containermu.
---

# Hadist Quote Generator (`@containermu`)

Gunakan skill ini saat user meminta ide quote hadist, terjemahan, refleksi sunnah, atau copywriting postingan untuk `@containermu` di **Instagram, Threads, Facebook Page, dan WhatsApp Channel**.

## Referensi Wajib

1. Pastikan dalil sudah lolos cek validitas & anti-duplikat melalui skill **`dalil-validator`**.
2. Baca panduan gaya dan daftar tema di [style-and-sources.md](./references/style-and-sources.md).

## Prosedur Eksekusi

1. **Pahami Tema, Lokasi Opsional, & Format:**
   - Tentukan topik yang diminta user (misal: adab di jalan, safar/touring, sabar, qana'ah, shalat berjamaah, rezeki halal, keluarga).
   - Tentukan format output: **Single Post (Feed 4:5)**, **Carousel (3–5 slide)**, atau **Ide Reels Tanpa Musik**.
   - Jika user menyebut nama tempat/masjid/UMKM atau melampirkan alamat Google Maps, siapkan objek `"place"` (`name`, opsional `promo`, `address`, `gmaps_url`) — **jangan** taruh teks promosi iklan di dalam caption.

2. **Pilih & Verifikasi Dalil:**
   - Pilih **hanya hadist berderajat Shahih atau Hasan** (utamakan *Muttafaqun 'alaih* / Bukhari / Muslim, atau yang dishahihkan/dihasankan oleh ulama ahli hadist seperti Syaikh Al-Albani).
   - Boleh menambahkan atsar Salafush Shalih atau perkataan ulama mu'tabar sebagai penguat makna.
   - **Dilarang** memakai hadist dhaif, maudhu', atau kutipan tanpa sumber jelas. Jika ragu, ganti dengan dalil yang shahih.

3. **Susun Konten Lintas Platform Meta (Gen Z & Alpha):**
   - **Teks Poster / Slide (Clean, Scannable, & Universal):**
     - *Headline* singkat & ngena (maksimal 5–8 kata, terbaca jelas dari thumbnail feed).
     - Kutipan inti hadist/dalil ringkas (1–2 kalimat) + nama perawi/takhrij yang jelas.
     - Catatan pendek (*note*) 1 kalimat yang hangat dan **universal/*timeless*** (hindari mengunci ke satu waktu shalat/acara spesifik di kartu gambar — simpan cerita momen spesifik hari itu di paragraf isi caption).
   - **Copywriting Multi-Platform (terintegrasi dengan `meta-post-renderer`):**
     - **Instagram (`caption_ig.txt`):** Hook ≤125 karakter, dalil + takhrij, refleksi lembut, CTA ringan, `📍` alamat GMaps opsional, maks. 5 hashtag.
     - **Threads (`post_threads.txt`):** Gaya ngobrol Gen Z/Alpha ringkas **≤500 karakter**, tanpa *hashtag wall*.
     - **Facebook Page (`post_fb.txt`):** Storytelling hangat untuk komunitas Vespa, 2–4 hashtag, link GMaps clickable opsional.
     - **WhatsApp Channel (`post_wa_channel.txt`):** Broadcast ringkas dengan `*bold*`, tanpa hashtag.

4. **Humanize & Cek Kepatuhan:**
   - Haluskan draf menggunakan skill vendor **`ig-humanizer`** (tetap **tanpa** mengubah teks dalil, nomor hadist, maupun terjemahan resmi Al-Qur'an).
   - Pastikan bahasa Indonesia terasa santai, hangat, ramah komunitas, tanpa nada menghakimi atau debat khilafiyah.
   - Setelah konten selesai dirender lewat `meta-post-renderer`, catat `dalil_id` ke `data/posted-history.json` memakai `dalil_registry.py log`.
