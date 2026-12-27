# Lean Team Roles — `@containermu`

Struktur tim ringan satu pintu (*single entry point*) yang selaras dengan **`/agy-customizations`**. User cukup memberi tugas ke **Content Manager** (agent utama), lalu Content Manager mengorkestrasi 4 karyawan spesialis di bawah ini.

## Bagan Tim

```text
Owner (User)
   └── Content Manager  (content-manager.md)  → meta-content-planner
         ├── 1. Peneliti Dalil       (peneliti-dalil.md)    → dalil-validator
         ├── 2. Penulis Meta         (penulis-meta.md)      → hadist-quote-generator + ig-hook-extractor + ig-humanizer + ig-repurposer
         ├── 3. Desainer & Render    (desainer-render.md)   → vespa-visual-prompt + meta-post-renderer
         └── 4. QA / Editor Manhaj   (qa-editor-manhaj.md)  → qa-editor-manhaj (qa_check.py)
```

## Daftar Role

| Role | File SOP | Skills Utama | Tugas Inti |
| :--- | :--- | :--- | :--- |
| **Content Manager** | [content-manager.md](./content-manager.md) | `meta-content-planner` | Satu pintu terima tugas, atur mode (Ad-hoc/Harian/Mingguan), bagi tugas, & kelola status `posted-history.json`. |
| **Peneliti Dalil** | [peneliti-dalil.md](./peneliti-dalil.md) | `dalil-validator` | Cari & verifikasi ayat Al-Qur'an (API resmi) / hadist Shahih-Hasan & cek anti-duplikat. |
| **Penulis Meta** | [penulis-meta.md](./penulis-meta.md) | `hadist-quote-generator`, `ig-hook-extractor`, `ig-humanizer`, `ig-repurposer` | Susun headline universal, catatan kartu, & teks native untuk IG, Threads, FB Page, WA Channel. |
| **Desainer & Render** | [desainer-render.md](./desainer-render.md) | `vespa-visual-prompt`, `meta-post-renderer` | Pilih/rotasi tema keluarga Vespa *faceless*, isi papan polos opsional, & render PNG `1080x1350`. |
| **QA / Editor Manhaj** | [qa-editor-manhaj.md](./qa-editor-manhaj.md) | `qa-editor-manhaj` (`qa_check.py`) | Gatekeeper terakhir: cek otomatis + audit manhaj, takhrij, teks universal, visual, & audio. |

## Mode Eksekusi

- **Mode Cepat (Ad-hoc / 1 post harian):** Dijalankan berurutan oleh agent utama dengan mengikuti SOP tiap role.
- **Mode Batch (7 hari / banyak post sekaligus):** Content Manager boleh mendelegasikan tugas ke subagent per role secara paralel.
