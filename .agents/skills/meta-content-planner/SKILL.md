---
name: meta-content-planner
description: Merencanakan dan memproduksi konten ad-hoc, harian (1–2 post/hari), maupun jadwal mingguan 7 hari penuh lintas ekosistem Meta (Instagram, Threads, Facebook Page, WhatsApp Channel) dengan audio tanpa musik untuk @containermu.
---

# Meta Content Planner (`@containermu`)

Gunakan skill ini saat user meminta pembuatan konten **ad-hoc** (sesuai momen/lokasi/topik tertentu), **harian** (1–2 postingan/hari), atau **jadwal mingguan 7 hari penuh** lintas ekosistem Meta (**Instagram, Threads, Facebook Page, dan WhatsApp Channel**).

## Referensi Wajib

Baca pilar konten, ritme harian 7 hari, dan adaptasi tiap platform Meta di [content-pillars.md](./references/content-pillars.md).

## Kolaborasi dengan Skill Vendor (`vendor/skills/instagram-skills`)

Gunakan skill vendor berikut bila diperlukan (tunduk pada aturan `AGENTS.md` dan abaikan instruksi publish Publora):
- **`ig-hook-extractor`**: Membedah dan meracik hook 3 detik / baris pertama yang kuat untuk IG & Threads.
- **`ig-carousel-planner`**: Menyusun kerangka slide carousel (hook slide, value slide, closing saveable slide).
- **`ig-repurposer`**: Mengadaptasi satu materi dalil/tulisan panjang menjadi format native lintas platform Meta.
- **`ig-humanizer`**: Merapikan draf agar terasa alami dan tidak berbau AI sebelum dirender.

## Prosedur Eksekusi

1. **Pilih Mode Frekuensi (Tidak Terbatas Seminggu Sekali):**
   - **Mode Ad-hoc *(Default saat user menyebut topik/tempat/momen)*:** Langsung eksekusi 1 konten siap render (`dalil-validator` → `hadist-quote-generator` → `meta-post-renderer`) dan simpan ke `output/YYYY-MM-DD-<slug>/` (jika >1 post di hari yang sama, gunakan `output/YYYY-MM-DD-02-<slug>/`).
   - **Mode Harian *(saat user minta "postingan hari ini" / rutin harian)*:** Buat 1–2 konten per hari memakai `"theme": "auto"` agar 6 tema bergantian terus tanpa monoton.
   - **Mode Mingguan *(saat user minta rencana/batch 1 minggu)*:** Susun jadwal **7 hari penuh** (Senin–Ahad) lintas IG, Threads, Facebook Page, dan WhatsApp Channel.

2. **Pastikan Keseimbangan Pilar Konten & Tema Visual:**
   - Distribusikan tema secara merata antara:
     - Hadist & Sunnah Harian (`golden-hour` / `morning-ride`)
     - Adab Berkendara & Safar (`jalanan-iklan` / `pom-bensin`)
     - Rezeki Halal & Keluarga (`tempat-makan`)
     - Shalat & Pengingat Masjid (`masjid`)
   - Putar preset tema secara bergantian (`"theme": "auto"` di `meta-post-renderer`) agar feed tidak monoton.

3. **Aturan Khusus Tiap Platform Meta:**
   - **Instagram (Feed 4:5, Carousel, Reels):**
     - **Tanpa musik atau instrumen** — untuk Feed & Reels gunakan **murottal Al-Qur'an** (tanpa BGM/instrumen), suara asli mesin Vespa, *ambient* jalanan/angin, atau *voiceover* narasi tenang.
     - Hook caption ≤125 karakter; maks. 5 hashtag relevan.
   - **Threads:**
     - Nada ngobrol santai khas Gen Z/Alpha, ringkas **≤500 karakter** + gambar 4:5 opsional, tanpa *hashtag wall*.
   - **Facebook Page:**
     - Storytelling sedikit lebih hangat untuk komunitas Vespa FB, 2–4 hashtag, boleh menyertakan link Google Maps yang bisa diklik jika ada lokasi yang dilampirkan user.
   - **WhatsApp Channel:**
     - Format broadcast ringkas dengan penekanan `*bold*`, **tanpa hashtag**.

4. **Output Terstruktur:**
   - Untuk mode **Ad-hoc / Harian**: langsung simpan hasil render PNG + 4 file teks Meta ke `output/YYYY-MM-DD-<slug>/` dan catat di `data/posted-history.json`.
   - Untuk mode **Mingguan (7 Hari)**: sajikan dalam tabel jadwal (`Hari`, `Pilar & Tema`, `Instagram`, `Threads`, `Facebook Page`, `WhatsApp Channel`, `Dalil`, `Audio/Visual`).
   - Pastikan seluruh dalil sudah dicek via `dalil-validator` (anti-duplikat & Shahih/Hasan).
