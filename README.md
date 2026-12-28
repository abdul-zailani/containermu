# Containermu — Antigravity Skills & Meta Content Tooling

> [!NOTE]
> **Bukan Aplikasi Container / Docker:** Meskipun bernama `containermu`, repositori ini **bukan** software container, Docker, atau Kubernetes. Nama **Containermu** berarti *"wadah pengingatmu"* dan merupakan repositori **Antigravity Skills & Content Tooling** untuk akun **`@containermu`** di ekosistem **Meta** (**Instagram, Threads, Facebook Page, dan WhatsApp Channel**) — wadah berbagi hadist shahih, ayat Al-Qur'an, dan nasihat sunnah bernuansa keluarga & komunitas Vespa.

## Struktur Workspace (`agy-customizations`)

Repositori ini mengikuti standar **Antigravity Customization System** (`.agents/skills/` + `.agents/skills.json` + `AGENTS.md`) sehingga seluruh aturan, skill internal, dan skill vendor otomatis terdeteksi saat workspace dibuka di Antigravity:

```text
containermu/
├── AGENTS.md                                  # Aturan brand Meta, manhaj, pipeline, & override vendor
├── README.md                                  # Dokumentasi repositori
├── assets/
│   └── brand/
│       ├── logo_avatar_ig.png                 # Logo icon-only batok Vespa klasik (avatar bulat)
│       └── logo_full_wordmark.png             # Logo batok Vespa + tipografi containermu
├── data/
│   ├── dalil-bank.json                        # Bank dalil terkurasi (Shahih/Hasan & Al-Qur'an)
│   └── posted-history.json                    # Riwayat postingan (anti-duplikat & rotasi tema)
├── output/
│   ├── batch-01/                              # Contoh batch konten perdana (siap upload)
│   ├── preview-umkm/                          # Preview polos kosong 4 tema berpapan
│   └── YYYY-MM-DD-<slug>/                     # Output harian / ad-hoc (mis. -02- jika >1 post/hari)
├── scripts/
│   └── daily_telegram.py                      # Generator & pengirim harian ke Telegram (tanpa GH Actions)
├── requirements.txt                           # Dependensi eksternal Python (playwright)
├── .env.example                               # Template credential lokal (.env di-gitignore)
├── vendor/
│   └── skills/
│       └── instagram-skills/                  # Vendored sergebulaev/instagram-skills (MIT)
└── .agents/
    ├── skills.json                            # Mendaftarkan 5 skill vendor terpilih (include_only)
    ├── roles/                                 # Lean Team SOP (satu pintu via Content Manager)
    │   ├── README.md
    │   ├── content-manager.md
    │   ├── peneliti-dalil.md
    │   ├── penulis-meta.md
    │   ├── desainer-render.md
    │   └── qa-editor-manhaj.md
    └── skills/
        ├── dalil-validator/                   # Validasi dalil (API Qur'an) & anti-duplikat
        │   ├── SKILL.md
        │   └── scripts/dalil_registry.py
        ├── hadist-quote-generator/            # Generator quote hadist & copywriting Meta
        │   ├── SKILL.md
        │   └── references/style-and-sources.md
        ├── vespa-visual-prompt/               # Prompt tema baru keluarga Vespa faceless
        │   ├── SKILL.md
        │   └── references/visual-guidelines.md
        ├── meta-content-planner/              # Perencana konten ad-hoc, harian, & mingguan (7 hari)
        │   ├── SKILL.md
        │   └── references/content-pillars.md
        ├── meta-post-renderer/                # Renderer PNG 1080x1350 + 4 file teks Meta
        │   ├── SKILL.md
        │   ├── assets/
        │   │   ├── single_quote.html
        │   │   ├── carousel_slide.html
        │   │   └── themes/                    # 6 preset keluarga Vespa faceless (polos kosong)
        │   │       ├── golden-hour.jpg
        │   │       ├── jalanan-iklan.jpg
        │   │       ├── masjid.jpg
        │   │       ├── morning-ride.jpg
        │   │       ├── pom-bensin.jpg
        │   │       └── tempat-makan.jpg
        │   └── scripts/render_post.py
        └── qa-editor-manhaj/                  # Gatekeeper QA otomatis & checklist manhaj
            ├── SKILL.md
            └── scripts/qa_check.py
```

## Ekosistem Meta yang Didukung

Satu kali render JSON melalui `meta-post-renderer` menghasilkan visual universal **`1080x1350` (`4:5`) PNG** sekaligus **4 file teks siap copy-paste**:

| Platform | File Output | Optimasi Format |
| :--- | :--- | :--- |
| **Instagram** | `caption_ig.txt` | Hook ≤125 karakter, spasi rapi, `📍` opsional, maks. 5 hashtag |
| **Threads** | `post_threads.txt` | Gaya ngobrol Gen Z/Alpha ringkas **≤500 karakter**, tanpa *hashtag wall* |
| **Facebook Page** | `post_fb.txt` | Storytelling hangat komunitas Vespa, 2–4 hashtag, link GMaps clickable |
| **WhatsApp Channel** | `post_wa_channel.txt` | Broadcast harian ringkas dengan `*bold*`, tanpa hashtag |

## Daftar Skills & Roles

### Lean Team Roles (`.agents/roles/`)
1. **Content Manager** (`content-manager.md`) — Koordinator tunggal (satu pintu) & pemilik status `posted-history.json`.
2. **Peneliti Dalil** (`peneliti-dalil.md`) — Validasi sumber Al-Qur'an/Hadist & anti-duplikat.
3. **Penulis Meta** (`penulis-meta.md`) — Copywriting universal di kartu + teks native 4 platform Meta + `ig-humanizer`.
4. **Desainer & Render** (`desainer-render.md`) — Pemilihan/rotasi tema keluarga Vespa *faceless* & render PNG `1080x1350`.
5. **QA / Editor Manhaj** (`qa-editor-manhaj.md`) — Gatekeeper otomatis (`qa_check.py`) & checklist manhaj (auto-revisi maks. 2x).

### Skills Internal (`.agents/skills/`)
1. **`dalil-validator`** — Memvalidasi ayat Al-Qur'an lewat API resmi (`equran.id`), merujuk `data/dalil-bank.json` (Shahih/Hasan), dan mencegah duplikasi lewat `data/posted-history.json`.
2. **`hadist-quote-generator`** — Meracik headline, kutipan hadist, refleksi sunnah, dan copywriting ramah Gen Z/Alpha untuk 4 platform Meta.
3. **`vespa-visual-prompt`** — Menyusun prompt tema lokasi baru bergaya *Warm Flat Lo-Fi Clean Illustration* (keluarga Muslim *faceless* 4 orang + Vespa PX sidecar + 60% langit kosong + papan kosong opsional).
4. **`meta-content-planner`** — Merancang konten **ad-hoc, harian (1–2 post/hari), maupun mingguan (7 hari penuh)** untuk Instagram (Feed/Reels tanpa musik), Threads, Facebook Page, dan WhatsApp Channel.
5. **`meta-post-renderer`** — Merender PNG `1080x1350` (rotasi otomatis `"theme": "auto"` dari 6 preset tema + dukungan opsional `"place"` untuk papan nama & alamat GMaps) serta 4 file teks Meta.
6. **`qa-editor-manhaj`** — Menjalankan cek otomatis (`qa_check.py`) pada PNG, hook ≤125 karakter, maks. 5 hashtag IG, Threads ≤500 karakter, FB ≤4 hashtag, WA Channel tanpa hashtag, dan bebas teks iklan.

### Skills Vendor GitHub (`.agents/skills.json`)
Terintegrasi dari [`sergebulaev/instagram-skills`](https://github.com/sergebulaev/instagram-skills) (`include_only`):
- **`ig-humanizer`** — Menghilangkan gaya bahasa kaku khas AI pada caption/slide & audit hook 125 karakter.
- **`ig-hook-extractor`** — Meracik hook pembuka yang kuat.
- **`ig-carousel-planner`** — Menyusun kerangka carousel multi-slide yang mendorong *swipe* & *save*.
- **`ig-profile-optimizer`** — Optimasi bio, display name, dan highlight profil.
- **`ig-repurposer`** — Mengadaptasi konten lintas platform ke format native.

*(Catatan: sesuai `AGENTS.md`, seluruh skill vendor tunduk pada manhaj & gaya `@containermu`, serta langkah publish via Publora diabaikan karena rendering dilakukan lokal lewat `meta-post-renderer`.)*

## 6 Preset Tema Plug-and-Play & Slot Lokasi Opsional

Semua tema tersimpan di `.agents/skills/meta-post-renderer/assets/themes/` dengan karakter keluarga *faceless* + Vespa sidecar:
- **Rotasi otomatis (`"theme": "auto"`):** hanya memutar 4 tema **berpapan kosong polos** (`jalanan-iklan` · `pom-bensin` · `tempat-makan` · `masjid`).
- **Pilihan manual (tanpa papan):** `morning-ride` · `golden-hour`.

Jika di sesi chat kamu menyebutkan nama tempat/masjid/UMKM atau melampirkan alamat Google Maps, cukup tambahkan blok opsional `"place"` pada JSON:
- `name` (+ opsional `promo`) ditampilkan **di dalam papan ilustrasi** (bukan di caption).
- `address` (+ opsional `gmaps_url`) ditampilkan sebagai `📍` di caption.

## Aset Brand (`assets/brand/`)

- `logo_avatar_ig.png` — Ikon batok lampu & stang Vespa klasik (`1:1`, *icon-only*) untuk avatar bulat.
- `logo_full_wordmark.png` — Ikon batok Vespa klasik + wordmark `containermu` (`1:1`) untuk header/stiker/merchandise.

## Otomasi Harian ke Telegram (2x Sehari Jam Viral: `07:00` & `19:30 WIB`)

> [!IMPORTANT]
> **Status Penjadwalan:** Script ini **tidak** berjalan otomatis dari GitHub Actions (billing issue) maupun dari VM chat sementara. Untuk jalan otomatis 2x sehari di jam viral (`07:00` & `19:30 WIB`), pasang `cron` / `systemd timer` di PC, VPS, atau home server pribadi. File `.venv/`, `*.log`, dan folder `output/` baru otomatis diabaikan oleh `.gitignore`. Jika sisa stok dalil siap-kirim tinggal `<= 2` atau habis (`0`), bot otomatis mengirim peringatan ke Telegram.

Gunakan token **raw secret** (bukan placeholder proxy-swapped `http_secret`) karena Telegram Bot API menaruh token di path URL `/bot<TOKEN>/method`.

```bash
# 1. Siapkan virtualenv & Chromium (atau pakai `uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt`)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium

# 2. Salin .env.example ke .env dan isi token baru + Chat ID (JANGAN commit .env)
cp .env.example .env

# 3. (Opsional) Cari Chat ID tujuan setelah kirim /start ke bot
.venv/bin/python scripts/daily_telegram.py --get-chat-id

# 4. Uji render & QA tanpa mengirim ke Telegram
.venv/bin/python scripts/daily_telegram.py --dry-run

# 5. Generate 1 konten harian, kirim ke Telegram, & sinkronkan data/posted-history.json ke GitHub
.venv/bin/python scripts/daily_telegram.py --git-sync
```

**Contoh jadwal `cron` Linux / VPS 2x sehari jam viral (`07:00` & `19:30 WIB` untuk server `Asia/Jakarta`, atau `0 0 * * *` & `30 12 * * *` untuk `UTC`):**
```cron
0 7 * * * cd /path/to/containermu && /path/to/containermu/.venv/bin/python /path/to/containermu/scripts/daily_telegram.py --git-sync >> /path/to/containermu/telegram.log 2>&1
30 19 * * * cd /path/to/containermu && /path/to/containermu/.venv/bin/python /path/to/containermu/scripts/daily_telegram.py --git-sync >> /path/to/containermu/telegram.log 2>&1
```

## Alur Kerja End-to-End

```bash
# 1. Cek dalil tersedia & verifikasi ayat Al-Qur'an
python3 .agents/skills/dalil-validator/scripts/dalil_registry.py available
python3 .agents/skills/dalil-validator/scripts/dalil_registry.py verify-quran --surah 2 --ayah 168

# 2. Render PNG 1080x1350 + 4 file teks Meta (IG, Threads, FB Page, WA Channel)
python3 .agents/skills/meta-post-renderer/scripts/render_post.py \
  --input data.json \
  --output-dir ./output/YYYY-MM-DD-slug

# 3. Jalankan QA otomatis
python3 .agents/skills/qa-editor-manhaj/scripts/qa_check.py ./output/YYYY-MM-DD-slug

# 4. Catat ke riwayat agar tidak duplikat & rotasi tema berlanjut
python3 .agents/skills/dalil-validator/scripts/dalil_registry.py log \
  --dalil-id qs-2-168 \
  --headline "Yang Halal Selalu Bikin Tenang." \
  --format single \
  --theme golden-hour \
  --status draft
```

## Lisensi & Atribusi

Skill vendor pada `vendor/skills/instagram-skills/` berasal dari [`sergebulaev/instagram-skills`](https://github.com/sergebulaev/instagram-skills) di bawah lisensi **MIT** (lihat [LICENSE](./vendor/skills/instagram-skills/LICENSE)).
