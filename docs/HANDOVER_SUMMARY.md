# Ringkasan Handover Repository
## UMS Research Income Dashboard

Dokumen ini merangkum seluruh komponen yang sudah tersedia di repository agar pengelola baru dapat memahami dataset, metodologi, aplikasi Vue, EDA, validasi, dan proses pembaruan data tanpa membaca seluruh file satu per satu.

Repository: `UMS_RESEARCH_INCOME_DASHBOARD`

Periode data: 2024–2025

Status: siap untuk dipelajari dan dipindahkan kepada mentor, dengan beberapa isu identitas yang masih harus dipantau.

---

## 1. Tujuan project

Repository ini berisi dashboard Vue 3 untuk memantau Research Income UMS berdasarkan:

- pendanaan penelitian;
- sumber pendanaan;
- kategori Industri dan Non-Industri;
- program/skema pendanaan;
- fakultas;
- program studi;
- proyek teridentifikasi;
- keterlibatan dosen/personel;
- pendapatan laboratorium;
- integrasi pendanaan HIT.

Dashboard bersifat snapshot statis. Browser membaca file JSON yang sudah dibangun sebelumnya, bukan membaca workbook Excel secara langsung.

---

## 2. Angka utama snapshot saat ini

| Ukuran | Nilai |
|---|---:|
| Research Income Tracker/non-HIT | Rp46.545.945.693 |
| Kontribusi HIT | Rp6.668.674.500 |
| Total dashboard konsolidasi | Rp53.214.620.193 |
| Komponen pendanaan | 917 |
| Proyek teridentifikasi | 892 |
| Relasi proyek–personel | 1.279 |
| Periode | 2024–2025 |

Total dashboard konsolidasi sama dengan:

```text
Rp46.545.945.693 + Rp6.668.674.500
= Rp53.214.620.193
```

HIT bukan koreksi terhadap tracker. HIT adalah sumber pendanaan tambahan yang sudah diintegrasikan ke dalam total konsolidasi.

---

## 3. Struktur repository

### Aplikasi Vue

- `src/views/DashboardView.vue`
  - halaman overview universitas;
  - filter tahun, kategori, sumber, fakultas, program, bidang, dan program studi;
  - KPI utama;
  - grafik sumber pendanaan;
  - grafik fakultas;
  - grafik proyek terbesar;
  - daftar dan modal rincian proyek.

- `src/views/FacultyDetailView.vue`
  - halaman detail fakultas;
  - KPI fakultas;
  - pendanaan berdasarkan sumber;
  - distribusi program studi;
  - tren tahunan;
  - pendapatan laboratorium;
  - modal rincian proyek.

- `src/views/MetadataView.vue`
  - definisi indikator;
  - metode penghitungan;
  - sumber data;
  - keterbatasan interpretasi;
  - rekonsiliasi tahunan.

- `src/components/InteractiveChart.vue`
  - pembungkus ECharts;
  - interaksi klik bar/grafik;
  - dukungan modal dan drill-down.

- `src/stores/dashboard.ts`
  - memuat `public/data/dashboard.json`;
  - menyimpan filter aktif;
  - menghitung KPI overview;
  - menghubungkan data dengan fungsi agregasi.

- `src/lib/data.ts`
  - tipe `Component`, `Project`, `Person`, dan `DashboardData`;
  - fungsi format Rupiah;
  - mapping nama lengkap fakultas;
  - `baseMatch`;
  - `unitShare`;
  - `filteredValue`;
  - `filteredProjects`;
  - `groupWeighted`;
  - `annualBreakdown`;
  - helper atribusi dan format label.

### Data produksi

- `public/data/dashboard.json`
  - snapshot utama yang dibaca dashboard.

- `public/data/metadata.json`
  - metadata, baseline tahunan, coverage, dan keterbatasan.

- `public/data/hit_projects.json`
  - daftar proyek HIT yang lolos filter pipeline.

### Pipeline

- `scripts/pipeline/refresh_all.py`
  - menjalankan input validation, master reconciliation, matching, build, dan staging validation.

- `scripts/pipeline/phase3_revision.py`
  - membangun komponen, proyek, relasi personel, atribusi fraksional, dan QA.

- `scripts/pipeline/build_dashboard_data.py`
  - mengintegrasikan intermediate output dan HIT menjadi JSON staging.

- `scripts/validation/validate_integrity.py` dan `scripts/validation/validate_dashboard_data.py`
  - memvalidasi total tahunan;
  - memvalidasi kategori;
  - memvalidasi ID unik;
  - memvalidasi hubungan komponen–proyek;
  - memvalidasi laboratorium;
  - memvalidasi HIT;
  - memvalidasi bucket atribusi;
  - memvalidasi exception Raafika dan koreksi identitas lain.

- `scripts/approved_pending_master_overrides.json`
  - menyimpan keputusan approved pending-master untuk Raafika.

### Pengujian

- `tests/aggregation.test.ts`
  - pengujian fungsi agregasi dan filter TypeScript.

### Dokumentasi dan EDA

- `docs/README.md`
- `docs/EXECUTIVE_SUMMARY.md`
- `docs/EDA_RESEARCH_INCOME.md`
- `docs/DATA_DICTIONARY.md`
- `docs/METHODOLOGY.md`
- `docs/DATA_LINEAGE.md`
- `docs/REPOSITORY_GUIDE.md`
- `docs/DATA_UPDATE_GUIDE.md`
- `docs/VALIDATION_CHECKLIST.md`
- `docs/KNOWN_LIMITATIONS.md`
- `docs/HANDOVER_SUMMARY.md`

Figure EDA:

- `docs/figure EDA/`

`docs/figure EDA/` adalah satu-satunya direktori figure canonical.

Script EDA:

- `scripts/eda/generate_deep_eda.py`

---

## 4. Sumber data

### Research Income Tracker

Sumber utama pendanaan penelitian 2024–2025.

Informasi yang digunakan antara lain:

- tahun;
- bulan;
- unit pengelola;
- bidang THE;
- prodi/unit;
- lembaga pemberi dana;
- skema pendanaan;
- judul kegiatan/proyek;
- penerima dosen internal;
- kategori dana;
- jumlah dana;
- status apakah masuk agregasi.

### Master Data Author UMS

Workbook master resmi yang digunakan untuk matching identitas.

Field utama:

- UniID;
- nama dengan gelar;
- program studi;
- fakultas;
- status kepegawaian;
- NIDN;
- SINTA ID;
- Scopus ID;
- atribut publikasi dan sitasi.

Untuk dokumentasi umum, jangan menyebarkan NIDN, Scopus ID, atau data pribadi dosen secara luas. Detail sensitif hanya digunakan pada proses audit internal.

### Data HIT/MyBIMA

Pipeline membaca sheet `1_Ajuan` pada `data mybima.xlsx`.

Data HIT disaring berdasarkan:

- tahun pengajuan 2024 atau 2025;
- status `Disetujui`;
- `Laporan`;
- `Monev`;
- `Revisi Laporan`;
- `Selesai`.

Nilai yang digunakan adalah `Dana Disetujui`.

HIT diperlakukan sebagai pendanaan Non-Industri dan dipetakan langsung ke fakultas/prodi yang tercatat pada ajuan.

### Intermediate pipeline

Pipeline membuat intermediate output di:

```text
data/processed/phase3/
```

File penting:

- `PROJECT_LEVEL_DATA/project_components.csv`
- `PROJECT_LEVEL_DATA/project_level.csv`
- `PROJECT_LECTURER_LINKS/project_lecturer_links.csv`
- `REVISED_ANALYSIS/lecturer_funding_summary.csv`
- `REVISED_ANALYSIS/faculty_analysis.csv`
- `MATCHING_QA/qa_metrics.json`

Folder tersebut dibuat otomatis dari workbook privat dan override identitas; tidak membutuhkan folder eksternal historis.

---

## 5. Tingkatan data

### Komponen pendanaan

Satu baris adalah satu komponen dana. Satu proyek dapat memiliki beberapa komponen dari sumber atau kategori berbeda.

Komponen adalah unit yang dipakai untuk menghitung total institusi.

### Proyek teridentifikasi

Satu baris adalah satu `projectId` hasil pengelompokan konservatif.

Istilah “proyek teridentifikasi” dipakai karena deduplikasi universal lintas semua sumber belum dibuktikan secara independen.

Nilai proyek penuh adalah jumlah komponen proyek. Nilai ini tidak boleh dijumlah ulang pada setiap personel.

### Relasi proyek–personel

Satu baris relasi menunjukkan satu personel yang terhubung dengan satu proyek.

Seorang dosen yang terhubung ke lima proyek menghasilkan lima relasi, tetapi tetap dihitung sebagai satu dosen unik jika UniID-nya sama.

---

## 6. Metodologi pendanaan

### Total institusi

Total institusi dihitung dari komponen pendanaan satu kali.

Tabel personel tidak digunakan untuk menjumlahkan ulang total institusi karena satu proyek dapat memiliki banyak personel.

### Atribusi fakultas dan program studi

Untuk proyek berbasis personel:

```text
Atribusi unit = fractionalValue personel / nilai proyek
                 × nilai komponen proyek
```

Contoh:

- Nilai proyek: Rp100 juta.
- Dua dosen internal dengan bagian sama.
- Masing-masing menerima atribusi statistik Rp50 juta.
- Total institusi tetap Rp100 juta.

Atribusi tersebut bukan pembayaran, gaji, atau kontribusi akademik aktual.

### Owner unit langsung

Jika proyek memiliki `ownerFaculty` atau `ownerProdi`, nilai langsung dipetakan ke owner tersebut.

Metode ini digunakan untuk:

- pendapatan laboratorium;
- proyek HIT;
- sumber lain yang unit pemiliknya tercatat langsung.

### Laboratorium

Pendapatan laboratorium tidak dipaksa melalui nama dosen. Nilainya dipetakan melalui unit/prodi pemilik yang tersedia pada sumber.

### HIT

HIT masuk total institusi dan unit melalui pemetaan owner fakultas/prodi. HIT tidak otomatis menambah jumlah dosen terlibat atau participation rate.

---

## 7. Identitas dan exception

### Status matching

Status identitas dapat mencakup:

- matched dari master;
- matched user-confirmed;
- `APPROVED_PENDING_MASTER`;
- unresolved atau tanpa UniID.

### Raafika

Raafika dipertahankan sebagai:

- Nama: Raafika Studiviani Dwi Binuko.
- Pending UniID: `Rsd554`.
- Fakultas: FK.
- Program studi: Kedokteran.
- Status: `APPROVED_PENDING_MASTER`.
- Nilai atribusi: Rp15.000.000.

Aturan:

- boleh masuk atribusi FK dan Kedokteran;
- tidak masuk populasi UniID master resmi;
- tidak meningkatkan denominator participation rate;
- tidak boleh dianggap sudah tercantum di 822 UniID master.

### Siti Zulaekah

Siti Zulaekah menggunakan identitas terkonfirmasi:

```text
UniID: sz102
```

### Status audit identitas terakhir

- 491 identitas cocok langsung dengan master.
- 8 identitas approved di luar master.
- 1 identitas pending-master.
- 8 entri tanpa UniID dan belum dapat dipastikan sebagai dosen master.
- Nilai atribusi kelompok tanpa UniID: Rp0.

### personKey dan UniID

`personKey` adalah kunci internal/tampilan yang dibuat pipeline. Field tersebut tidak boleh dianggap sebagai UniID master tanpa pemeriksaan ke CSV relasi dan workbook master.

Hubungan eksplisit `personKey → UniID` belum disimpan langsung sebagai field terpisah dalam `dashboard.json`. Ini masih menjadi perhatian audit dan migrasi.

---

## 8. EDA yang tersedia

EDA berada di `docs/EDA_RESEARCH_INCOME.md`.

Analisis mencakup:

- struktur dataset dan cardinality;
- missing values dan completeness;
- distribusi nilai proyek;
- distribusi nilai komponen;
- mean, median, standar deviasi, CV;
- P10, P25, P50, P75, P90, P95, P99;
- IQR;
- skewness;
- Gini coefficient;
- outlier Tukey;
- funding-size bands;
- histogram biasa;
- histogram log-scale;
- ECDF;
- boxplot per tahun;
- boxplot Industri/Non-Industri;
- Pareto proyek;
- sensitivitas tanpa Top 1, Top 5, dan Top 10;
- konsentrasi sumber pendanaan;
- heatmap fakultas per tahun;
- perbandingan Tracker vs HIT;
- distribusi faculty/prodi;
- pola relasi personel;
- rekonsiliasi finansial.

Figure tersedia di:

```text
docs/figure EDA/
```

EDA dapat dibuat ulang dengan:

```bash
python3 scripts/eda/generate_deep_eda.py
```

Script tersebut membaca snapshot JSON dan intermediate pipeline. Script tidak mengubah JSON produksi.

---

## 9. Cara menjalankan project

### Instalasi

```bash
npm install
```

### Menjalankan dashboard

```bash
npm run dev
```

### Menjalankan test

```bash
npm run test
```

### Build produksi

```bash
npm run build
```

### Preview build

```bash
npm run preview
```

### Build data dan validasi

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
npm run data:validate
```

### Refresh data lengkap

```bash
npm run build:refresh-data
```

Perintah tersebut menjalankan:

1. build data;
2. validasi data;
3. build Vue produksi.

---

## 10. Alur pembaruan data

### Pipeline terintegrasi

Pipeline produksi sekarang berada di repository:

- `scripts/pipeline/refresh_all.py`
- `scripts/pipeline/phase3_revision.py`
- `scripts/pipeline/build_dashboard_data.py`
- `scripts/validation/validate_inputs.py`
- `scripts/validation/validate_dashboard_data.py`

Perintah utama:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
```

Perintah tersebut:

1. memeriksa workbook, sheet, dan kolom wajib;
2. menjalankan matching dan project grouping;
3. membuat relasi proyek–personel dan atribusi fraksional;
4. mengintegrasikan laboratorium dan HIT;
5. membuat JSON staging;
6. menjalankan validasi rekonsiliasi;
7. berhenti tanpa menyentuh `public/data`.

Setelah hasil staging dibandingkan dengan snapshot produksi, gunakan:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference --promote
```

Mode `--promote` menyalin JSON staging ke `public/data`. Setelah itu jalankan regenerasi EDA:

```bash
python3 scripts/eda/generate_deep_eda.py
```

### Sumber input

Input privat yang wajib disediakan mentor:

- `Research_Income_Tracker_2024_2025.xlsx`;
- `pembersihan_data_dosen.xlsx`;
- `Master Data Author UMS.xlsx`;
- `data mybima.xlsx`;
- override identity yang disetujui pada `data/reference/`.

Source workbook dan override personal tidak disimpan sebagai bagian dari kode pipeline karena kebijakan privasi. Pipeline menolak proses jika file wajib atau kolom wajib tidak tersedia.

### Reproducibility result

Pipeline terintegrasi sudah diuji dengan input sumber saat ini dalam mode staging. Hasilnya menghasilkan 917 komponen, 892 proyek, dan 1.279 relasi, serta lolos validasi baseline, HIT, ID unik, relasi, dan bucket atribusi. Snapshot produksi tidak ditimpa selama uji.

---

## 11. Validasi minimum sebelum publikasi

Checklist lengkap tersedia di `docs/VALIDATION_CHECKLIST.md`.

Poin wajib:

- semua `projectId` unik;
- semua `componentId` unik;
- semua komponen memiliki proyek;
- total tahunan menjumlah ke total dashboard;
- kategori menjumlah ke total yang relevan;
- HIT tidak hilang atau terduplikasi;
- laboratorium mempunyai owner unit;
- Raafika tetap pending-master;
- pending-master tidak masuk population master;
- Siti tetap `sz102`;
- tidak ada perubahan formula atribusi tanpa persetujuan;
- tests dan production build berhasil.

---

## 12. Masalah yang masih harus diperhatikan mentor

1. **Workbook sumber dan override identitas bersifat privat.**
   Repository menyediakan pipeline dan placeholder, tetapi mentor harus menaruh input approved secara lokal sebelum regenerasi.

2. **personKey–UniID belum eksplisit di JSON.**
   Audit identitas harus menggunakan CSV relasi dan master resmi.

3. **Raafika belum masuk master resmi.**
   Jangan menghapus override sebelum master benar-benar diperbarui dan pipeline diuji ulang.

4. **Delapan entri tanpa UniID.**
   Entitas ini teridentifikasi sebagai mahasiswa, institusi, atau pihak eksternal dan tidak memiliki nilai atribusi pada snapshot saat ini, tetapi tetap perlu dipertahankan sebagai isu audit sampai keputusan final dibuat.

5. **Deduplikasi proyek masih konservatif.**
   Jumlah proyek bukan klaim bahwa semua duplikasi lintas sumber sudah dihapus.

6. **Atribusi bukan ukuran kualitas akademik.**
   Nilai tinggi pada fakultas/prodi menunjukkan nilai pendanaan teratribusi, bukan otomatis kualitas riset atau produktivitas dosen.

---

## 13. Status handover

Repository sudah memiliki:

- aplikasi Vue;
- snapshot data produksi;
- pipeline build;
- validasi;
- test;
- dokumentasi metodologi;
- data dictionary;
- data lineage;
- panduan pembaruan;
- EDA mendalam;
- figure EDA;
- financial traceability ledger dan reconciliation tables;
- checklist publikasi;
- daftar keterbatasan.

Repository dapat dipelajari dan dijalankan oleh mentor. Namun, repository belum boleh disebut sepenuhnya bebas isu identitas karena masih terdapat pending-master Raafika, entri tanpa UniID, dan kebutuhan untuk memperjelas hubungan `personKey` dengan UniID resmi.
