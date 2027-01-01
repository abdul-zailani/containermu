---
name: dalil-validator
description: Memvalidasi keabsahan sumber Al-Qur'an, hadist shahih/hasan, dan atsar Salafush Shalih serta mencegah duplikasi konten dengan mengecek data/posted-history.json sebelum render.
---

# Dalil Validator & Anti-Duplikat (`@containermu`)

Gunakan skill ini **sebelum** menjalankan `hadist-quote-generator` atau `meta-post-renderer` untuk memastikan setiap dalil **valid sumbernya** dan **belum pernah diposting**.

## File & Tooling

- Script CLI: [scripts/dalil_registry.py](./scripts/dalil_registry.py)
- Bank Dalil Terkurasi: `data/dalil-bank.json`
- Riwayat Postingan (Anti-Duplikat): `data/posted-history.json`

## Prosedur Wajib

1. **Cek Anti-Duplikat:**
   Jalankan perintah cek sebelum memilih dalil:
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py check --dalil-id muslim-35
   ```
   Atau lihat daftar dalil di bank yang **belum** pernah dipakai:
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py available
   ```

2. **Verifikasi Sumber Dalil (Hybrid — QuranEnc, HadeethEnc, & Bank Lokal):**
   - **Ayat Al-Qur'an (QuranEnc.com / equran.id):** Gunakan `verify-quran` (default `quranenc` dengan cache lokal di `data/cache/`):
     ```bash
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py verify-quran --surah 2 --ayah 168 --translation indonesian_affairs
     ```
     Terjemahan resmi QuranEnc yang tersedia: `indonesian_affairs` (Terjemahan Kementerian Agama v1.0.1) dan `indonesian_sabiq` (Terjemahan Sabiq v1.1.3).
   - **Hadist (HadeethEnc.com):** Cari kategori/hadist atau ambil hadis verbatim beserta takhrij & tautan syarah utuh (otomatis ter-cache lokal di `data/cache/`, atau membaca `data/cache/hadeethenc.sqlite` bila tersedia):
     ```bash
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py hadeethenc-categories
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py search-hadith --category-id 5 --query "adab"
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py verify-hadith --id 66535
     ```
   - **Artikel/Materi (IslamHouse.com) & Simpan ke Bank Dalil:**
     ```bash
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py search-islamhouse --type articles
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py verify-islamhouse --id 2845325
     python3 .agents/skills/dalil-validator/scripts/dalil_registry.py populate-bank --provider hadeethenc --count 5
     ```
   - **Ketentuan Izin IslamHouse / QuranEnc / HadeethEnc (WAJIB):**
     - Teks ayat/hadist harus dikutip **persis apa adanya** (*verbatim*) — AI **dilarang** menerjemahkan ulang, meringkas, atau menjelaskan ulang teks mereka. Penjelasan (*syarah*) HadeethEnc ditampilkan utuh atau cukup diberi tautannya.
     - Atribusi sumber wajib tampil **di gambar/video AND keterangan**:
       - Al-Qur'an: `<Nama Terjemahan> v<versi> · Sumber: QuranEnc.com`
       - Hadis: `Sumber: HadeethEnc.com`
       - Artikel IslamHouse: `<Judul>, Sumber: IslamHouse.com, <tautan>`
     - **Jangan** commit/distribusikan ulang dataset atau cache mentah (`data/cache/`, `*.sqlite`) ke repositori terbuka.
   - **Aturan Ketat:** Hanya terima hadist **Shahih** atau **Hasan** dengan nomor hadist & perawi jelas. Tolak hadist dhaif, maudhu', atau kutipan tanpa sumber.

3. **Catat Setelah Render / Posting:**
   Setiap kali postingan selesai dirender, catat ke `data/posted-history.json` agar tidak pernah terduplikasi:
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py log \
     --dalil-id muslim-35 \
     --headline "Tenang di Jalan, Berkah di Tujuan." \
     --format single \
     --theme golden-hour \
     --status draft
   ```
   Setelah postingan benar-benar tayang di IG/Meta, perbarui statusnya menjadi `posted` (dan catat audio murottal bila ada):
   ```bash
   python3 .agents/skills/dalil-validator/scripts/dalil_registry.py mark-posted \
     --dalil-id bukhari-645-muslim-650 \
     --audio "AHMAD ABDUL NASIR · Al Baqarah 153-156"
   ```
