# AGENTS.md — Panduan Workspace `@containermu` (Ekosistem Meta)

Repositori ini berisi tooling, aset brand, dan **Antigravity Skills** untuk mengelola konten akun **`@containermu`** (*"Wadah pengingatmu"* — berbagi hadist shahih, ayat Al-Qur'an, dan nasihat sunnah bernuansa keluarga & komunitas Vespa) di seluruh **ekosistem Meta**: **Instagram, Threads, Facebook Page, dan WhatsApp Channel**.

## 1. Identitas & Manhaj (Internal Guardrails)

- **Rujukan Pemahaman:** Seluruh konten berlandaskan Al-Qur'an dan As-Sunnah sesuai pemahaman **Salafush Shalih**.
- **Pendekatan Publik:** Gunakan pendekatan yang **halus, hangat, bijak (hikmah), dan ramah bagi komunitas Vespa** maupun audiens umum (khususnya Gen Z & Alpha).
  - Hindari melabeli diri atau menggunakan istilah yang memicu perdebatan khilafiyah/politik.
  - Fokus pada tema tauhid, adab harian, akhlak berkendara, safar, rezeki halal, shalat berjamaah, qana'ah, ukhuwah, dan tazkiyatun nafs.

## 2. Standar Validasi Dalil & Anti-Duplikat

Setiap kali menghasilkan atau menyunting konten keagamaan:
- **Wajib Melalui `dalil-validator`:** Cek keabsahan sumber dan pastikan `dalil_id` belum pernah digunakan di `tenants/<slug>/posted-history.json` (default tenant: `containermu`).
- **Wajib Takhrij Jelas:** Cantumkan nama perawi dan nomor hadist/kitab rujukan (contoh: *HR. Bukhari no. 6464 & Muslim no. 783*, atau keterangan derajat dari ulama ahli hadist seperti *Shahih menurut Syaikh Al-Albani*).
- **Ayat Al-Qur'an:** Verifikasi teks Arab & terjemahan resmi melalui `dalil_registry.py verify-quran`. Jangan menebak atau memparafrase ayat dari ingatan.
- **Hanya Shahih atau Hasan:** Dilarang memakai hadist *dhaif* (lemah), *maudhu'* (palsu), atau kutipan tanpa asal-usul jelas. Dilarang mengarang nomor hadist.
- **Kutipan Ulama / Atsar:** Diperbolehkan mengutip perkataan Salafush Shalih atau ulama mu'tabar (misalnya Ibnu Qayyim al-Jauziyyah, Ibnul Jauzi, Syaikh Bin Baz, Syaikh Utsaimin) dengan menyebutkan nama ulama/kitabnya.

## 3. Gaya Bahasa & Aturan Lintas Platform Meta

- **Gaya Utama:** Bahasa Indonesia **kasual, hangat, to-the-point, dan mudah dipindai** (ramah Gen Z & Alpha) tanpa mengurangi adab ilmu syar'i.
- **Universal di Kartu, Spesifik di Caption:** Teks pada gambar (`headline`, `quote`, `note`) dan `hook` harus bersifat **universal & *timeless*** (misal: *"saat adzan memanggil"*, bukan hanya *"adzan Dzuhur"*). Cerita momen spesifik hari itu (singgah shalat Dzuhur, tempat tertentu, dll.) diletakkan di paragraf isi caption.
- **Adaptasi 4 Platform Meta** (dihasilkan otomatis oleh `meta-post-renderer`):
  - **Instagram (`caption_ig.txt`):** Hook ≤125 karakter, spasi rapi, dalil + takhrij, refleksi ringan, maks. 5 hashtag.
  - **Threads (`post_threads.txt`):** Nada ngobrol ringkas **≤500 karakter**, tanpa *hashtag wall*.
  - **Facebook Page (`post_fb.txt`):** Storytelling lebih hangat untuk komunitas Vespa, 2–4 hashtag, link GMaps clickable (bila dilampirkan user).
  - **WhatsApp Channel (`post_wa_channel.txt`):** Format broadcast harian ringkas dengan `*bold*`, tanpa hashtag.

## 4. Identitas Visual Signature, Iklan Papan Polos, & Batasan Audio

- **Gaya Visual Kanonis:** **Warm Flat Lo-Fi Clean Illustration** dengan kartu kaca bersih (*frosted glass card*) di atas langit kosong (~60% area atas) pada kanvas `1080x1350` (`4:5` universal).
- **Karakter Signature (`Faceless`):** Keluarga Muslim 4 orang tanpa wajah (Ayah, Ibu berhijab/gamis rapi, 2 anak perempuan usia 5 & 3 tahun berhijab kecil & helm anak) bersama **Vespa PX klasik bersespan (*sidecar*)** warna *sage green*/*cream*.
- **Palet Warna:** *Warm Off-White* `#F7F5F0`, *Soft Sand* `#EAE5DC`, *Charcoal* `#1C1E21`, *Sage Olive* `#4E5D4E`, *Warm Terracotta* `#B56345`.
- **6 Preset Tema Plug-and-Play** (di `.agents/skills/meta-post-renderer/assets/themes/`):
  - **Rotasi otomatis (`"theme": "auto"`, default — 4 tema berpapan polos kosong):** `jalanan-iklan`, `pom-bensin`, `tempat-makan`, dan `masjid`.
  - **Pilihan manual (tanpa papan reklame):** `morning-ride` dan `golden-hour`.
- **Aturan Tempat / Promosi UMKM & Google Maps Opsional:**
  - Semua template default dibiarkan **polos kosong**.
  - Jika user menyebutkan nama tempat/masjid/UMKM di sesi chat, isi blok opsional `"place"` (`name`, opsional `promo`). Teks tempat/promo hanya tampil **di dalam papan ilustrasi** — **jangan** menaruh teks promosi iklan di dalam caption.
  - Jika user melampirkan alamat/link Google Maps, isi `place.address` dan/atau `place.gmaps_url` agar otomatis tampil sebagai `📍` di caption (di atas hashtag).
- **Audio Feed & Reels/Video:** **Tanpa musik atau instrumen.** Gunakan **murottal Al-Qur'an** (tanpa BGM/instrumen), suara asli mesin Vespa, *ambient* jalanan, atau *voiceover* tenang. Saat merekomendasikan ayat/murottal, selalu verifikasi via `dalil_registry.py verify-quran`.

## 5. Lean Team & Pipeline Kerja Standar (End-to-End)

- **Satu Pintu lewat Content Manager:** Owner cukup memberi tugas ke Content Manager (agent utama), yang mengorkestrasi 4 karyawan spesialis di `.agents/roles/` (`content-manager.md`, `peneliti-dalil.md`, `penulis-meta.md`, `desainer-render.md`, `qa-editor-manhaj.md`). Mode ad-hoc/harian dijalankan langsung berurutan; mode batch besar boleh didelegasikan ke subagent per role.
- **Frekuensi Fleksibel:** `@containermu` tidak dibatasi jadwal mingguan. Dukung 3 mode: **Ad-hoc (Default)** — langsung buat 1 postingan sesuai permintaan/momen/lokasi hari itu; **Harian** — 1–2 postingan per hari dengan rotasi tema otomatis (tersedia `scripts/daily_telegram.py` untuk pengiriman harian ke Telegram tanpa GitHub Actions); **Mingguan** — batch rencana 7 hari penuh.
- **Arsitektur Multi-Tenant (`tenants/<slug>/`):** Setiap akun/komunitas memiliki `config.json`, `posted-history.json`, `themes/` (opsional, fallback ke `.agents/skills/meta-post-renderer/assets/themes/`), dan `output/YYYY-MM-DD-<dalil_id>/` (atau `02-<dalil_id>` jika lebih dari 1 post di hari yang sama). Template tenant baru tersedia di `tenants/_template/`.

1. **Peneliti Dalil (`dalil-validator`)** — Cek validitas sumber (API Al-Qur'an / `data/dalil-bank.json`) dan pastikan bebas duplikat di `tenants/<slug>/posted-history.json` (`--tenant <slug>`).
2. **Penulis Meta (`hadist-quote-generator` + `ig-carousel-planner` / `ig-hook-extractor` + `ig-humanizer`)** — Susun headline universal, catatan kartu, & draf teks 4 platform Meta yang alami (**tanpa** mengubah lafaz/terjemahan dalil & nomor hadist).
3. **Desainer & Render (`vespa-visual-prompt` + `meta-post-renderer`)** — Render PNG `1080x1350` (`--tenant <slug>`, `"theme": "auto"` + `"place"` opsional) beserta 4 file teks Meta, lalu inspeksi visual PNG. Jika `playwright` belum ada di system `python3`, jalankan via `uv run --with playwright python3 ...`.
4. **QA / Editor Manhaj (`qa-editor-manhaj` + `qa_check.py`)** — Gatekeeper terakhir (`--tenant <slug>`). Jika `REVISI`, role terkait melakukan **auto-revisi maks. 2x** sebelum Content Manager berhenti & melapor ke Owner.
5. **Content Manager (`dalil_registry.py --tenant <slug> log` / `mark-posted`)** — Catat `dalil_id`, `headline`, `format`, `theme`, dan `status` ke `tenants/<slug>/posted-history.json` setelah QA **LULUS**.

## 6. Daftar Workspace Skills & Roles

### Roles (`.agents/roles/`)
- `content-manager.md` · `peneliti-dalil.md` · `penulis-meta.md` · `desainer-render.md` · `qa-editor-manhaj.md`

### Skills Internal (`.agents/skills/`)
- `dalil-validator`: Validasi sumber Al-Qur'an/hadist Shahih/Hasan & anti-duplikat (`tenants/<slug>/posted-history.json`).
- `hadist-quote-generator`: Racik hadist shahih, refleksi sunnah, & copywriting lintas platform Meta.
- `vespa-visual-prompt`: Prompt tema lokasi baru bergaya *Warm Flat Lo-Fi Clean Illustration* (keluarga *faceless* + Vespa sidecar).
- `meta-content-planner`: Perencana konten **ad-hoc, harian, & mingguan (7 hari)** untuk IG, Threads, FB Page, & WA Channel (tanpa musik).
- `meta-post-renderer`: Renderer PNG `1080x1350` (6 tema + rotasi otomatis + papan polos opsional) & 4 file teks Meta.
- `qa-editor-manhaj`: Gatekeeper QA otomatis (`qa_check.py`) & checklist editor manhaj.

### Tooling Harian Portable (`scripts/`)
- `scripts/daily_telegram.py`: Pilih dalil belum terpakai dari `data/dalil-bank.json` (difilter per `dalil_filter.theme_tags` tenant), render PNG + teks Meta, jalankan QA, dan kirim ke Telegram Bot sesuai env var pada `tenants/<slug>/config.json` (`--tenant <slug>` atau `--all-tenants`; mendukung `--dry-run` dan `--git-sync`). Belum terjadwal otomatis di GitHub Actions/VM chat; pasang `cron` (`0 23 * * *` UTC = `06.00 WIB`) di PC/VPS/Termux pribadi.
- `scripts/validate_repo.py`: Validator ringan untuk CI/PR (cek schema `tenants/*/config.json`, `data/dalil-bank.json`, anti-secret, dan `py_compile`).

### Skills Vendor GitHub (`.agents/skills.json` → `vendor/skills/instagram-skills/skills`)
Diaktifkan lewat `include_only` dari `sergebulaev/instagram-skills` (MIT):
- `ig-humanizer`: Menghilangkan gaya bahasa AI pada caption/slide & audit hook 125 karakter.
- `ig-hook-extractor`: Meracik dan membedah hook pembuka yang kuat.
- `ig-carousel-planner`: Merancang struktur carousel multi-slide yang mendorong *swipe* & *save*.
- `ig-profile-optimizer`: Optimasi bio, display name, dan highlight profil.
- `ig-repurposer`: Mengadaptasi materi panjang/lintas platform ke format native.

## 7. Override Wajib untuk Skill Vendor

Saat menjalankan salah satu dari 5 skill vendor (`ig-*`):
1. **Tunduk pada `AGENTS.md`:** Wajib menjaga manhaj Salafush Shalih, dalil Shahih/Hasan, bahasa Indonesia santai-hangat (Gen Z/Alpha), Reels tanpa musik, dan larangan teks iklan UMKM di caption.
2. **Jangan Ubah Teks Dalil:** `ig-humanizer` hanya boleh menyunting kalimat pengantar/refleksi/CTA — teks hadist, ayat, perawi, dan nomor takhrij tidak boleh diubah.
3. **Abaikan Publora & Publish Eksternal:** Seluruh instruksi publish/upload melalui **Publora** di skill vendor **diabaikan sepenuhnya**. Output akhir selalu dirender secara lokal melalui **`meta-post-renderer`** (`1080x1350` PNG + 4 file teks Meta).
