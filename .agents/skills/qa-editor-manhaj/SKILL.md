---
name: qa-editor-manhaj
description: Gatekeeper QA otomatis dan checklist editor manhaj untuk memverifikasi output @containermu (PNG ada, hook IG ≤125 karakter, maks. 5 hashtag IG, Threads ≤500 karakter, FB ≤4 hashtag, WA Channel tanpa hashtag, dan bebas teks iklan UMKM di caption).
---

# QA / Editor Manhaj (`@containermu`)

Gunakan skill ini sebagai tahap pemeriksaan terakhir setelah `meta-post-renderer` dan **sebelum** Content Manager mencatat riwayat ke `data/posted-history.json` atau mengirim ke Telegram.

## Script Pemeriksaan Otomatis

```bash
python3 .agents/skills/qa-editor-manhaj/scripts/qa_check.py <output-dir>
```

Pemeriksaan yang dilakukan:
1. File visual PNG (`post_single.png` atau `slide_01.png`, ...) tersedia dan tidak kosong.
2. `caption_ig.txt`:
   - Baris hook pertama ≤125 karakter.
   - Jumlah hashtag **≤5**.
   - Tidak mengandung teks promosi iklan (`Support UMKM`, `Diskon`, `Kode promo`).
3. `post_threads.txt`: panjang total **≤500 karakter** dan tanpa *hashtag wall*.
4. `post_fb.txt`: jumlah hashtag **≤4**.
5. `post_wa_channel.txt`: **0 hashtag**.
6. Jika `source_meta.json` ada, memeriksa atribusi wajib pada caption & metadata (`Sumber: QuranEnc.com` + nama terjemahan & versi, `Sumber: HadeethEnc.com`, atau judul + `Sumber: IslamHouse.com` + tautan).

## Checklist Manual Editor

- Dalil terverifikasi (Al-Qur'an via `verify-quran` atau hadist Shahih/Hasan via `verify-hadith` / `data/dalil-bank.json`), bebas duplikat.
- Jika memakai konten **QuranEnc / HadeethEnc / IslamHouse**: teks dikutip **apa adanya** (tidak diringkas/diterjemahkan ulang oleh AI), atribusi sumber tampil **pada gambar/video** sekaligus caption, dan syarah HadeethEnc tidak diringkas (tampilkan utuh atau beri tautan).
- Pendekatan sesuai manhaj Salafush Shalih, lembut, tanpa debat khilafiyah/labelisasi.
- Teks kartu visual & hook **universal/*timeless*** (cerita momen spesifik hanya di isi caption).
- Gaya bahasa alami (sudah lewat `ig-humanizer`), visual *faceless* rapi, dan *safe-zone* kanan bawah aman dari ikon *mute* IG.
- Audio rekomendasi tanpa musik/instrumen (murottal Al-Qur'an terverifikasi, suara mesin Vespa, ambient, atau voiceover).
