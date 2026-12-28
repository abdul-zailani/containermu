---
name: dalil-validator
description: Memvalidasi keabsahan sumber Al-Qur'an, hadist shahih/hasan, dan atsar Salafush Shalih serta mencegah duplikasi konten dengan mengecek tenants/<slug>/posted-history.json sebelum render.
---

# Dalil Validator & Anti-Duplikat (`@containermu`)

Gunakan skill ini **sebelum** menjalankan `hadist-quote-generator` atau `meta-post-renderer` untuk memastikan setiap dalil **valid sumbernya** dan **belum pernah diposting**.

## File & Tooling

- Script CLI: [scripts/dalil_registry.py](./scripts/dalil_registry.py)
- Bank Dalil Terkurasi: `data/dalil-bank.json`
- Riwayat Postingan (Anti-Duplikat): `tenants/<slug>/posted-history.json` (default `--tenant containermu`)

## Prosedur Wajib

1. **Cek Anti-Duplikat:**
   Jalankan perintah cek sebelum memilih dalil:
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py --tenant containermu check --dalil-id muslim-35
   ```
   Atau lihat daftar dalil di bank yang **belum** pernah dipakai oleh tenant (otomatis terfilter sesuai `dalil_filter.theme_tags` di `tenants/<slug>/config.json`):
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py --tenant containermu available
   ```

2. **Verifikasi Sumber Dalil (Hybrid):**
   - **Ayat Al-Qur'an:** Gunakan sub-perintah `verify-quran` untuk mengambil teks Arab & terjemahan Indonesia resmi langsung dari API (`api.quran.com` / `equran.id`):
     ```bash
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py verify-quran --surah 2 --ayah 168
     ```
   - **Hadist / Atsar:** Ambil dari `data/dalil-bank.json` yang sudah terkurasi, atau verifikasi silang melalui `sunnah.com` / `dorar.net` sebelum menambahkannya ke `data/dalil-bank.json`.
   - **Aturan Ketat:** Hanya terima hadist **Shahih** atau **Hasan** dengan nomor hadist & perawi jelas. Tolak hadist dhaif, maudhu', atau kutipan tanpa sumber.

3. **Catat Setelah Render / Posting:**
   Setiap kali postingan selesai dirender, catat ke `tenants/<slug>/posted-history.json` agar tidak pernah terduplikasi:
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py --tenant containermu log \
     --dalil-id muslim-35 \
     --headline "Tenang di Jalan, Berkah di Tujuan." \
     --format single \
     --theme golden-hour \
     --status draft
   ```
   Setelah postingan benar-benar tayang di IG/Meta, perbarui statusnya menjadi `posted` (dan catat audio murottal bila ada):
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py --tenant containermu mark-posted \
     --dalil-id bukhari-645-muslim-650 \
     --audio "AHMAD ABDUL NASIR · Al Baqarah 153-156"
   ```
