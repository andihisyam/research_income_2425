# Audit Migrasi Pipeline

## Dependency sebelum migrasi

Pipeline dashboard sebelumnya membaca:

```text
data/processed/phase3/
```

`build_data.py` lama langsung mengharapkan folder tersebut, termasuk CSV komponen, project-level, relasi dosen–proyek, QA metrics, dan analisis fakultas.

Selain itu, `run_revision.py` historis memakai absolute path workstation dan menulis seluruh hasil Phase 3 ke folder eksternal.

## Kode yang dimigrasikan

| Kode | Status | Fungsi |
|---|---|---|
| `run_revision.py` | Diadaptasi menjadi `scripts/pipeline/phase3_revision.py` | Matching, project grouping, relasi, fractional attribution, QA, laporan intermediate. |
| `build_data.py` | Diadaptasi menjadi `scripts/pipeline/build_dashboard_data.py` | Mengubah output Phase 3 dan HIT menjadi JSON dashboard staging. |
| `validate_data.py` | Digantikan oleh `scripts/validation/validate_dashboard_data.py` | Validasi baseline, ID, relasi, HIT, laboratorium, dan exception. |
| — | Baru: `scripts/validation/validate_inputs.py` | Pemeriksaan file, sheet, dan kolom wajib sebelum pipeline berjalan. |
| — | Baru: `scripts/pipeline/refresh_all.py` | Orkestrasi staging-first satu perintah. |

Script eksplorasi/form verifikasi yang hanya membuat workbook manual atau memakai absolute path tidak dimigrasikan sebagai tahap produksi.

## Struktur final

```text
UMS_RESEARCH_INCOME_DASHBOARD/
├── data/
│   ├── raw/              # workbook privat yang disediakan operator
│   ├── reference/        # override dan keputusan identitas
│   └── processed/        # intermediate staging, dibuat otomatis
├── scripts/
│   ├── pipeline/
│   │   ├── phase3_revision.py
│   │   ├── build_dashboard_data.py
│   │   └── refresh_all.py
│   ├── validation/
│   │   ├── validate_inputs.py
│   │   └── validate_dashboard_data.py
│   └── eda/
├── public/data/          # JSON production snapshot
├── docs/
└── src/
```

## Perintah utama

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
```

Perintah ini membuat staging dan tidak menimpa `public/data`.

Setelah staging diperiksa:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference --promote
```

## Hasil rekonsiliasi staging

Pipeline terintegrasi dijalankan menggunakan input sumber yang sama dengan snapshot saat ini. Hasil:

| Ukuran | Hasil |
|---|---:|
| Komponen | 917 |
| Proyek teridentifikasi | 892 |
| Relasi proyek–personel | 1.279 |
| Total dashboard | Rp53.214.620.193 |
| Tracker/non-HIT | Rp46.545.945.693 |
| HIT | Rp6.668.674.500 |
| Raafika FK/Kedokteran | Rp15.000.000 |

Perbandingan struktur menunjukkan `components`, `projects`, `annual`, dan `facultyProfiles` staging sama dengan snapshot produksi. Perbedaan checksum file JSON hanya berasal dari metadata waktu pembuatan/source mtime; nilai dan struktur data utama sama.

## Rekonsiliasi master resmi

`pembersihan_data_dosen.xlsx` dibandingkan langsung dengan `Master Data Author UMS.xlsx` berdasarkan UniID, nama, fakultas, dan prodi.

Hasil pada input tervalidasi saat ini:

- Baris cleaned master: 822.
- Baris master resmi: 837.
- UniID cleaned yang tidak ada di master resmi: 0.
- UniID master resmi yang tidak ada di cleaned workbook: 0.
- Perbedaan nama/fakultas/prodi pada UniID yang sama: 0.

Pemeriksaan ini sekarang dijalankan oleh `scripts/validation/reconcile_master_sources.py` sebelum matching. Jika ada perbedaan, pipeline berhenti dan tidak mengubah mapping production.

## Override historis

`user_confirmed_name_overrides.csv` dan `user_confirmed_project_name_overrides.csv` wajib tersedia di `data/reference/`. Keduanya tidak disimpan ke Git karena dapat memuat data identitas, tetapi pipeline tidak lagi menganggap ketiadaannya aman: pipeline berhenti dengan error yang jelas. Pada clean run memakai input approved, kedua file tersebut hadir dan QA Phase 3 melaporkan 14 override ID tanpa missing override ID.

## Status keamanan produksi

- Uji migrasi dilakukan dalam staging.
- `public/data` tidak ditimpa oleh uji migrasi.
- Tidak ada source workbook pribadi yang dipindahkan ke repository.
- Pipeline menolak file wajib yang hilang atau kolom wajib yang berubah.
- Pipeline tidak memiliki referensi absolute path atau folder Phase 3 eksternal pada tahap produksi.
- Promosi diuji melalui `promote_staging.py`; script mempromosikan snapshot staging yang sudah divalidasi tanpa rebuild dan memiliki rollback protection.
- `--no-historical-regression` diuji untuk future authorized updates: integrity validation tetap berjalan tanpa memaksa angka historical baseline.

## Blocker yang masih perlu dikelola mentor

- Workbook privat harus tersedia di `data/raw/` pada mesin mentor.
- Override identitas yang disetujui harus tersedia di `data/reference/`.
- `Master Data Author UMS.xlsx` wajib disediakan untuk preflight/audit identitas.
- Deployment cloud tetap menggunakan JSON yang sudah tervalidasi; deployment tidak menjalankan refresh workbook.
