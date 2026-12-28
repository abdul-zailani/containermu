# Panduan Kontribusi (`CONTRIBUTING.md`)

Terima kasih sudah tertarik ikut mengembangkan pipeline konten multi-tenant ini! Repositori ini berlisensi **MIT** dan terbuka untuk kontribusi komunitas.

## Jenis Kontribusi yang Paling Membantu

1. **Menambah Tenant / Komunitas Baru (`tenants/<slug>/`)**
   - Salin folder `tenants/_template/` menjadi `tenants/<slug>/` (gunakan huruf kecil dan tanda hubung, misal `bengkel-vespa-jakarta`).
   - Edit `tenants/<slug>/config.json`:
     - Isi `slug`, `name`, `handle`, `tagline`, `palette`, `hashtags`, dan `dalil_filter.theme_tags`.
     - Pada `telegram.chat_id_env`, **hanya tulis nama environment variable** (misal `TELEGRAM_CHAT_ID_BENGKEL_VESPA`), **jangan pernah menaruh token atau chat ID asli** di dalam file JSON.
     - Jika komunitasmu belum siap masuk rotasi otomatis `--all-tenants` atau belum punya gambar tema sendiri, set `"active": false` atau gunakan tema global default (`jalanan-iklan`, `pom-bensin`, `tempat-makan`, `masjid`).
   - Opsional: tambahkan ilustrasi latar `1080x1350` ke `tenants/<slug>/themes/<nama-tema>.png` (atau `.jpg`).

2. **Menambah Dalil Terverifikasi (`data/dalil-bank.json`)**
   - Pastikan dalil berlandaskan Al-Qur'an atau hadist **Shahih / Hasan** dengan takhrij jelas (perawi & nomor hadist, atau derajat dari ulama ahli hadist).
   - Untuk ayat Al-Qur'an, verifikasi teks & terjemahan terlebih dahulu:
     ```bash
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py verify-quran --surah 13 --ayah 28
     ```
   - Hindari hadist *dhaif*, *maudhu'*, atau kutipan tanpa asal-usul yang jelas.

3. **Menambah Fitur, Adapter, atau Sumber Hadist API (`scripts/`, `.agents/skills/`)**
   - Contoh area kontribusi yang sangat dibutuhkan: integrasi API hadist shahih/hasan otomatis, adapter auto-post Threads/IG/WA, atau tema visual baru.

## Setup & Test Lokal (Tanpa Token Telegram)

Kamu bisa menguji seluruh pipeline render & QA secara lokal tanpa perlu membuat bot Telegram:

```bash
# 1. Validasi struktur repo, JSON tenant, dalil-bank, & syntax Python
python3 scripts/validate_repo.py

# 2. Cek dalil yang tersedia untuk sebuah tenant
python3 .agents/skills/dalil-validator/scripts/dalil_registry.py --tenant containermu available

# 3. Render + QA dry-run (membutuhkan Playwright + Chromium)
python3 scripts/daily_telegram.py --tenant containermu --dry-run
# Atau menggunakan uv (tanpa perlu install manual ke Python sistem):
uv run --with playwright python3 scripts/daily_telegram.py --tenant containermu --dry-run
```

## Aturan Pull Request

- Pastikan `python3 scripts/validate_repo.py` lulus tanpa error.
- Jangan commit `.env`, token bot, API key, atau folder `output/`.
- Jelaskan perubahanmu secara ringkas pada template PR yang tersedia.
