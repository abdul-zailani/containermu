---
name: vespa-visual-prompt
description: Menghasilkan prompt ilustrasi signature Warm Flat Lo-Fi Clean Illustration (keluarga Muslim tanpa wajah 4 orang + Vespa klasik sidecar) untuk membuat tema background baru yang konsisten di @containermu.
---

# Vespa Visual Prompt (`@containermu`)

Gunakan skill ini saat user ingin **membuat tema background lokasi baru** yang konsisten dengan 6 tema plug-and-play `@containermu` (`jalanan-iklan`, `pom-bensin`, `tempat-makan`, `masjid`, `morning-ride`, `golden-hour`).

## Referensi Wajib

Baca standar karakter keluarga *faceless*, palet warna, komposisi langit, dan aturan papan nama kosong di [visual-guidelines.md](./references/visual-guidelines.md).

## Prosedur Eksekusi

1. **Tentukan Lokasi & Suasana Baru:**
   - Contoh lokasi: bengkel Vespa klasik, taman kota, tepi pantai/bukit, minimarket/warung kopi, atau area rest area safar.
   - Rasio aspek default: **`3:4`** (agar pas mengisi kanvas `1080x1350` / `4:5` di `meta-post-renderer` tanpa memotong karakter keluarga).

2. **Kunci Identitas Karakter & Vespa Signature (`Faceless`):**
   - **Ayah:** Jaket kasual *olive* atau *sand* + helm retro.
   - **Ibu:** Gamis & hijab syar'i warna *terracotta* atau *sage* + helm retro.
   - **2 Anak Perempuan (usia 5 & 3 tahun):** Gamis/busana tertutup pastel *earth-tone*, kerudung kecil, + helm anak.
   - **Wajib Tanpa Wajah:** Wajah mulus polos tanpa mata, hidung, atau mulut (*completely faceless*).
   - **Kendaraan:** Vespa PX klasik *sage green* atau *cream* dengan *sidecar*/sespan serasi.

3. **Kunci Komposisi Template Plug-and-Play:**
   - Letakkan seluruh karakter, Vespa, dan bangunan di **1/3 bagian bawah** kanvas.
   - Sisakan **~60% bagian atas sebagai langit bersih/polos** (*negative space*) untuk kartu quote kaca (*frosted glass card*) di `meta-post-renderer`.
   - Jika lokasi butuh ruang promo/nama tempat/masjid, sertakan **papan reklame atau papan kayu kosong polos** (*completely blank signboard, zero text, zero logo*).

4. **Susun Output Prompt:**
   - Berikan prompt siap pakai dalam bahasa Inggris (optimal untuk image generator) + ringkasan komposisi dalam bahasa Indonesia.
   - Ingatkan langkah integrasi bila tema disimpan ke `.agents/skills/meta-post-renderer/assets/themes/<nama-tema>.jpg`, lalu tambahkan ke `ROTATION_ORDER` dan CSS `.sign-<nama-tema>` (jika ada papan kosong).
