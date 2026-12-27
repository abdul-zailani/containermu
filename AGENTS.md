# AGENTS.md — Panduan Workspace `@containermu`

Repositori ini berisi tooling dan **Antigravity Skills** untuk mengelola konten akun Instagram **`@containermu`** (*"Wadah pengingatmu"* — berbagi hadist dan nasihat sunnah bernuansa komunitas Vespa).

## 1. Identitas & Manhaj (Internal Guardrails)

- **Rujukan Pemahaman:** Konten berlandaskan Al-Qur'an dan As-Sunnah sesuai pemahaman **Salafush Shalih**.
- **Pendekatan Publik:** Gunakan pendekatan yang **halus, hangat, bijak (hikmah), dan ramah bagi teman-teman komunitas Vespa** maupun audiens umum.
  - Hindari melabeli diri atau menggunakan istilah yang memicu perdebatan khilafiyah/politik.
  - Fokus pada tema tauhid, adab harian, akhlak berkendara, ukhuwah, tazkiyatun nafs, serta sunnah-sunnah praktis saat safar/touring.

## 2. Standar Validasi Dalil & Hadist

Setiap kali menghasilkan atau menyunting konten keagamaan:
- **Wajib Takhrij Jelas:** Cantumkan nama perawi atau kitab rujukan utama (contoh: *HR. Bukhari no. ...*, *HR. Muslim no. ...*, atau keterangan derajat dari ulama ahli hadist seperti *Shahih menurut Syaikh Al-Albani*).
- **Hanya Shahih atau Hasan:** Dilarang menggunakan hadist *dhaif* (lemah), *maudhu'* (palsu), atau kutipan tanpa asal-usul yang jelas. Jika status hadist diragukan, ganti dengan hadist lain yang shahih.
- **Kutipan Ulama / Atsar:** Diperbolehkan mengutip perkataan Salafush Shalih atau ulama mu'tabar (misalnya Ibnu Qayyim al-Jauziyyah, Ibnul Jauzi, Syaikh Bin Baz, Syaikh Utsaimin) dengan mencantumkan nama ulama/kitabnya secara jelas.

## 3. Gaya Bahasa (Gen Z & Alpha Friendly)

- **Kasual, hangat, dan to-the-point** — kalimat pendek, mudah dipindai (*scannable*), tidak kaku, dan tidak menggurui, namun tetap menjaga adab dan kehormatan ilmu syar'i.
- Hubungkan nasihat hadist secara natural dengan realita pengendara Vespa muda (sabar di jalan, menjaga salat saat riding/touring, rezeki halal, merawat silaturahmi, rendah hati).

## 4. Identitas Visual Original (`Clean Minimalist Editorial`) & Batasan Audio

- **Estetika Feed:** **Clean Minimalist Editorial** — latar *warm off-white* (`#F7F5F0`), *whitespace* luas (30–40% area bersih), tipografi *sans-serif* modern yang super jelas terbaca bahkan dari thumbnail feed IG (`1080x1350` / `4:5`), dan aksen warna tenang (*charcoal* `#1C1E21`, *sage* `#4E5D4E`, *terracotta* `#B56345`).
- **Audio Reels/Video:** **Tanpa musik atau instrumen.** Gunakan suara asli mesin Vespa (2-tak/4-tak), *ambient* jalanan, atau *voiceover* narasi yang tenang.
- **Visual & Gambar:** Fokus pada unit Vespa klasik, detail stang/spion/lampu, jalanan pagi/sore, pemandangan alam, atau siluet/*back-view* pengendara berhelm. **Minimalkan atau hindari** *close-up* wajah/makhluk bernyawa yang tidak diperlukan.

## 5. Daftar Workspace Skills

Seluruh prosedur generasi konten berada di `.agents/skills/`:
- `dalil-validator`: Memvalidasi sumber dalil (Qur'an API / bank dalil terkurasi) dan mencegah duplikasi via `data/posted-history.json`.
- `hadist-quote-generator`: Generate hadist shahih, refleksi sunnah, & caption IG.
- `vespa-visual-prompt`: Generate prompt foto/ilustrasi Vespa klasik yang clean untuk latar quote.
- `ig-content-planner`: Menyusun jadwal konten mingguan, ide Reels, & hashtag.
- `ig-post-renderer`: Merender poster Single Quote Card & Carousel (`1080x1350` PNG) bergaya Clean Minimalist Editorial.
