---
name: meta-content-planner
description: Menyusun rencana konten mingguan lintas ekosistem Meta (Instagram, Threads, Facebook Page, WhatsApp Channel), ide hook Reels POV riding tanpa musik, dan kurasi hashtag untuk @containermu.
---

# Meta Content Planner (`@containermu`)

Gunakan skill ini saat user meminta jadwal konten mingguan/bulanan, ide Reels, rencana distribusi lintas platform Meta (**Instagram, Threads, Facebook Page, dan WhatsApp Channel**), atau strategi pertumbuhan akun `@containermu`.

## Referensi Wajib

Baca pilar konten, ritme mingguan, dan adaptasi tiap platform Meta di [content-pillars.md](./references/content-pillars.md).

## Kolaborasi dengan Skill Vendor (`vendor/skills/instagram-skills`)

Gunakan skill vendor berikut bila diperlukan (tunduk pada aturan `AGENTS.md` dan abaikan instruksi publish Publora):
- **`ig-hook-extractor`**: Membedah dan meracik hook 3 detik / baris pertama yang kuat untuk IG & Threads.
- **`ig-carousel-planner`**: Menyusun kerangka slide carousel (hook slide, value slide, closing saveable slide).
- **`ig-repurposer`**: Mengadaptasi satu materi dalil/tulisan panjang menjadi format native lintas platform Meta.
- **`ig-humanizer`**: Merapikan draf agar terasa alami dan tidak berbau AI sebelum dirender.

## Prosedur Eksekusi

1. **Tentukan Periode & Frekuensi:**
   - Default jika tidak disebutkan: **Rencana 1 Minggu (4–5 konten inti)** yang didistribusikan secara native ke **Instagram, Threads, Facebook Page, dan WhatsApp Channel**.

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
   - Sajikan dalam bentuk tabel jadwal mingguan (`Hari`, `Pilar & Tema`, `Instagram`, `Threads`, `Facebook Page`, `WhatsApp Channel`, `Dalil`, `Audio/Visual`).
   - Pastikan seluruh dalil sudah direncanakan untuk dicek via `dalil-validator` (anti-duplikat & Shahih/Hasan).
