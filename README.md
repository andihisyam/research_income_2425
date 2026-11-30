# Dasbor Research Income UMS

Aplikasi statis Vue 3 untuk memantau pendanaan penelitian UMS 2024–2025. Dashboard membaca snapshot JSON yang dibangun dari tracker penelitian, master author, dan integrasi HIT.

Dokumentasi serah-terima lengkap tersedia di [`docs/README.md`](docs/README.md). Mulai dari [Ringkasan Eksekutif](docs/EXECUTIVE_SUMMARY.md), lalu baca [EDA](docs/EDA_RESEARCH_INCOME.md), [Metodologi](docs/METHODOLOGY.md), dan [Panduan Pembaruan Data](docs/DATA_UPDATE_GUIDE.md).

## Menjalankan

```bash
npm install
npm run data:build
npm run data:validate
npm run dev
```

Build produksi:

```bash
npm test
npm run build
npm run preview
```

## Memperbarui data

`scripts/pipeline/refresh_all.py` membaca workbook privat dari `data/raw/`, menjalankan seluruh pipeline, dan menulis staging sebelum promosi ke `public/data/`. Jalankan validasi setelah setiap perubahan sumber. Panduan lengkap ada di [`docs/DATA_UPDATE_GUIDE.md`](docs/DATA_UPDATE_GUIDE.md).

Snapshot saat ini: 917 komponen, 892 proyek teridentifikasi, 1.279 relasi proyek–personel, dan Rp53.214.620.193 total dashboard.

## Semantik penting

- KPI institusi menjumlah komponen satu kali.
- Fakultas/prodi menggunakan atribusi fraksional atau owner unit langsung.
- Nilai proyek penuh bukan pendapatan pribadi.
- HIT dan laboratorium tetap masuk total melalui owner unit yang tercatat.
- Raafika pending-master tidak masuk populasi UniID master atau participation rate.
- Snapshot bersifat statis, bukan waktu nyata.

Lihat [`docs/README.md`](docs/README.md) untuk seluruh dokumentasi, EDA, checklist, dan keterbatasan.
