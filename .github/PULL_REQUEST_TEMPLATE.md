## Ringkasan Perubahan

<!-- Jelaskan secara singkat apa yang ditambahkan atau diperbaiki -->

## Jenis Kontribusi

- [ ] Tambah / perbarui tenant (`tenants/<slug>/`)
- [ ] Tambah dalil terverifikasi (`data/dalil-bank.json`)
- [ ] Fitur baru / integrasi API / bugfix (`scripts/` atau `.agents/`)
- [ ] Dokumentasi

## Checklist Kontributor

- [ ] `python3 scripts/validate_repo.py` lulus tanpa error
- [ ] Tidak ada token, API key, chat ID rahasia, atau `.env` yang ikut ter-commit
- [ ] Jika menambah dalil: sumber Al-Qur'an / hadist Shahih/Hasan sudah terverifikasi dengan takhrij jelas
- [ ] Jika mengubah tampilan/renderer: sudah dicek dengan `--dry-run` atau `qa_check.py` (jika Playwright tersedia)
