# Containermu — Antigravity Skills & Content Tooling

> [!NOTE]
> **Bukan Aplikasi Container / Docker:** Meskipun bernama `containermu`, repositori ini **bukan** software container, Docker, atau Kubernetes. Nama **Containermu** berarti *"wadah pengingatmu"* dan merupakan repositori **Antigravity Skills & Content Tooling** untuk akun Instagram **[@containermu](https://instagram.com/containermu)** — wadah berbagi hadist shahih dan quote Islami bernuansa komunitas Vespa.

## Struktur Workspace (`agy-customizations`)

Repositori ini mengikuti standar **Antigravity Customization System** sehingga seluruh aturan dan skill otomatis terdeteksi saat workspace dibuka di Antigravity:

```text
containermu/
├── AGENTS.md                                  # Panduan brand, standar dalil, & batasan audio/visual
├── README.md                                  # Dokumentasi repositori
└── .agents/
    └── skills/
        ├── hadist-quote-generator/            # Generator hadist shahih, refleksi sunnah, & caption IG
        │   ├── SKILL.md
        │   └── references/
        │       └── style-and-sources.md
        ├── vespa-visual-prompt/               # Generator prompt visual Vespa klasik untuk background quote
        │   ├── SKILL.md
        │   └── references/
        │       └── visual-guidelines.md
        ├── ig-content-planner/                # Perencana konten mingguan, hook Reels, & hashtag
        │   ├── SKILL.md
        │   └── references/
        │       └── content-pillars.md
        └── ig-post-renderer/                  # Renderer poster & carousel 1080x1350 PNG (Clean Editorial)
            ├── SKILL.md
            ├── assets/
            │   ├── single_quote.html
            │   └── carousel_slide.html
            └── scripts/
                └── render_post.py
```

## Daftar Skills

1. **`hadist-quote-generator`**
   Menghasilkan konten kutipan hadist shahih/hasan lengkap dengan teks Arab (opsional), terjemahan bahasa Indonesia yang hangat, perawi/takhrij yang jelas, serta caption Instagram yang *relatable* dengan keseharian anak Vespa.
2. **`vespa-visual-prompt`**
   Menyusun prompt gambar/foto bernuansa Vespa klasik (*clean minimalist editorial*) untuk latar poster quote maupun carousel, dengan batasan visual yang selaras dengan pedoman akun.
3. **`ig-content-planner`**
   Merancang jadwal konten mingguan, ide *hook* Reels POV *riding* (tanpa musik, fokus *ambient* mesin Vespa atau *voiceover*), serta kurasi hashtag yang relevan.
4. **`ig-post-renderer`**
   Merender desain poster **Single Quote Card** dan **Carousel** (`1080x1350` / `4:5` PNG) bergaya **Clean Minimalist Editorial** yang mudah dibaca di feed IG oleh Gen Z & Alpha.

## Cara Menggunakan

1. Buka atau clone repositori ini sebagai workspace di **Antigravity**.
2. Antigravity akan otomatis membaca `AGENTS.md` dan mendeteksi seluruh skill di `.agents/skills/`.
3. Panggil skill secara langsung di chat atau minta agent membuat konten, misalnya:
   - *"Buatkan quote hadist tentang adab di jalan untuk feed Instagram @containermu"*
   - *"Buatkan prompt visual Vespa klasik sore hari untuk background quote"*
   - *"Susun jadwal konten IG minggu ini untuk @containermu"*
