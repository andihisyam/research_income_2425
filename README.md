# Dasbor Research Income UMS

Dashboard Research Income UMS menyajikan pendanaan penelitian 2024–2025 pada tingkat institusi, tahun, kategori, sumber, program, fakultas, program studi, proyek, dan partisipasi dosen. Aplikasi dibangun dengan Vue 3, TypeScript, Pinia, dan ECharts serta membaca snapshot JSON yang telah divalidasi.

Repository ini memuat aplikasi, pipeline pengolahan, hasil audit yang telah disanitasi, dan dokumentasi handover. Workbook sumber tidak disimpan di Git karena memuat data internal dan identitas personel.

## Snapshot saat ini

| Indikator | Nilai |
|---|---:|
| Total Research Income | Rp53.214.620.193 |
| Tracker/non-HIT | Rp46.545.945.693 |
| HIT | Rp6.668.674.500 |
| Komponen pendanaan | 917 |
| Proyek teridentifikasi | 892 |
| Tahun pelaporan | 2024–2025 |

Total 2024 sebesar Rp28.184.773.665 dan total 2025 sebesar Rp25.029.846.528. Nilai 2025 turun 11,2%, terutama karena jumlah proyek berkurang dari 468 menjadi 424.

## Cara membaca dashboard

- Total institusi dihitung dengan menjumlahkan setiap komponen pendanaan satu kali.
- Beberapa komponen dapat berasal dari proyek yang sama; total proyek tidak ditambahkan kembali setelah komponennya dihitung.
- Proyek berbasis personel menggunakan atribusi fraksional agar proyek kolaboratif tidak dihitung penuh pada setiap fakultas.
- Pendapatan laboratorium dan HIT dialokasikan langsung ke fakultas/program studi pemilik unit atau ajuan.
- Dana HIT memengaruhi atribusi keuangan, sedangkan identitas ketua dan anggota HIT digunakan secara terpisah untuk menghitung partisipasi dosen.
- Nilai atribusi personel adalah pembagian statistik untuk analisis, bukan pembayaran atau pendapatan pribadi dosen.
- Pusat Studi tercatat pada sumber, tetapi tidak masuk agregat karena keputusan pengelola pada Tracker.
- Snapshot bersifat statis dan hanya berubah setelah sumber diperbarui, diproses, serta divalidasi ulang.

## Dokumentasi audit dan handover

Mulai dari [`docs/README.md`](docs/README.md) untuk urutan baca lengkap. Dokumen utama:

- [`docs/HANDOVER_SUMMARY.md`](docs/HANDOVER_SUMMARY.md): hasil analisis, metode, keputusan data, dan status akhir.
- [`docs/EXECUTIVE_SUMMARY.md`](docs/EXECUTIVE_SUMMARY.md): ringkasan hasil untuk pengambil keputusan.
- [`docs/EDA_RESEARCH_INCOME.md`](docs/EDA_RESEARCH_INCOME.md): distribusi, tren, konsentrasi, sumber, dan unit.
- [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md): cara total dan atribusi dihitung.
- [`docs/FINANCIAL_TRACEABILITY_GUIDE.md`](docs/FINANCIAL_TRACEABILITY_GUIDE.md): cara menelusuri angka dashboard ke komponen sumber.
- [`docs/DECISION_REGISTER.md`](docs/DECISION_REGISTER.md): keputusan final mengenai identitas, Pusdi, HIT, laboratorium, dan proyek kolaboratif.
- [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md): batas interpretasi dan hal yang masih perlu dijaga.

Artefak audit yang sudah disanitasi berada di [`docs/audit/`](docs/audit/). Artefak tersebut tidak memuat nama dosen atau UniID.

## Menjalankan aplikasi

```bash
npm install
npm run dev
```

Dashboard memakai snapshot tervalidasi di `public/data/`, sehingga workbook privat tidak diperlukan hanya untuk membuka aplikasi.

Pemeriksaan dan build produksi:

```bash
npm run test
npm run build
npm run preview
```

## Memperbarui data

Pembaruan data hanya dilakukan oleh operator yang memiliki akses ke workbook privat dan file keputusan identitas. Tempatkan input pada `data/raw/` dan `data/reference/` sesuai [`docs/DATA_UPDATE_GUIDE.md`](docs/DATA_UPDATE_GUIDE.md), kemudian jalankan:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
npm run data:validate
npm run data:audit-financial
```



