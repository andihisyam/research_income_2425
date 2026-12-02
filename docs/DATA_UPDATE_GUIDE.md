# Panduan Pembaruan Data

## Sebelum mulai

1. Backup snapshot `public/data/dashboard.json` dan `metadata.json`.
2. Pastikan workbook privat tersedia pada `data/raw/` dan override identitas pada `data/reference/`.
3. Pastikan master author dan workbook HIT yang akan dipakai sudah disetujui.
4. Jangan mengubah workbook sumber langsung.

## Proses standar

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
npm run data:validate
npm test
npm run build
```

Atau:

```bash
npm run build:refresh-data
```

## Jika master berubah

- Perbarui proses matching/override upstream, bukan `dashboard.json` manual.
- Pastikan UniID, nama, fakultas, dan prodi dibandingkan kembali.
- Pertahankan `APPROVED_PENDING_MASTER` jika mentor sudah menyetujui atribusi tetapi master resmi belum diperbarui.
- Pisahkan populasi master resmi dari dosen yang masuk denominator melalui konfirmasi pengelola. Saat master diperbarui, pastikan identitas yang sama tidak dihitung dua kali.

## Jika HIT berubah

`build_data.py` membaca `data mybima.xlsx`, sheet `1_Ajuan`, dan hanya status/tahun yang ditentukan di source code. Setelah mengganti file, jalankan build dan validasi; pastikan jumlah proyek dan nominal HIT tetap dapat direkonsiliasi.

## Regenerasi EDA

EDA tidak mengubah snapshot produksi. Jalankan:

```bash
python3 scripts/eda/generate_deep_eda.py
```

Script membaca `public/data/dashboard.json` dan intermediate `data/processed/phase3/`, kemudian membuat laporan `docs/EDA_RESEARCH_INCOME.md`, ringkasan eksekutif, serta figure di `docs/figure EDA/`.

## Pipeline terintegrasi di repository

Pipeline migrasi tersedia di:

- `scripts/pipeline/phase3_revision.py`: matching, project grouping, relasi, fractional attribution, QA, dan intermediate outputs.
- `scripts/pipeline/build_dashboard_data.py`: intermediate outputs + HIT → dashboard JSON staging.
- `scripts/validation/validate_dashboard_data.py`: validasi rekonsiliasi staging.
- `scripts/pipeline/refresh_all.py`: orkestrasi satu perintah.

Pipeline baru memakai environment/path relatif dan tidak lagi membutuhkan folder eksternal historis. Sumber tetap diletakkan oleh operator pada `data/raw/`, sedangkan keputusan identitas diletakkan pada `data/reference/`. Output intermediate dibuat otomatis di `data/processed/`.

Struktur input privat:

```text
data/raw/
├── Research_Income_Tracker_2024_2025.xlsx
├── pembersihan_data_dosen.xlsx
└── data mybima.xlsx

data/reference/
├── approved_pending_master_overrides.json
├── user_confirmed_name_overrides.csv          (wajib untuk snapshot approved)
├── user_confirmed_project_name_overrides.csv (wajib untuk snapshot approved)
└── FORM_VERIFIKASI_NAMA_DOSEN_SEDERHANA.xlsx  (opsional, bila tersedia)
```

`Master Data Author UMS.xlsx` tetap merupakan master resmi untuk audit identitas. `pembersihan_data_dosen.xlsx` adalah workbook normalisasi/matching yang dibaca oleh `scripts/pipeline/phase3_revision.py`. Keduanya harus disimpan oleh mentor sesuai kebijakan akses data.

Kedua file override historis wajib. Pipeline berhenti jika salah satunya hilang; keputusan historis tidak boleh dianggap aman untuk diabaikan karena dapat mengubah jumlah relasi, identitas, dan atribusi unit.

Jalankan `npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference`. Perintah ini hanya menghasilkan staging dan berhenti jika input/validasi gagal. Gunakan `--promote` setelah rekonsiliasi untuk menyalin hasil tervalidasi ke `public/data/`, kemudian regenerasi EDA.

Validasi dipisahkan menjadi dua lapisan:

- `validate_integrity.py` selalu memeriksa struktur, ID, orphan, nilai negatif, dan exception pending-master.
- `validate_dashboard_data.py` menjalankan historical regression terhadap `data/reference/approved_baseline.json`.

Untuk pembaruan data yang sudah disetujui tetapi memang mengubah baseline historis, gunakan `--no-historical-regression`, lalu simpan baseline baru melalui review terpisah. Jangan mengubah source code untuk mengganti angka historical regression.

Promosi snapshot dapat dilakukan tanpa rebuild menggunakan `scripts/pipeline/promote_staging.py`. Script menyalin tepat tiga file staging dan memulihkan backup jika penyalinan gagal.

## Setelah build

Periksa `public/data/dashboard.json` secara programatik, bukan hanya tampilan:

- total tracker/non-HIT;
- total HIT;
- total konsolidasi;
- annual/category;
- jumlah project/component/relasi;
- pending-master;
- laboratorium dan owner unit;
- duplikasi ID.

Simpan laporan perubahan sebelum menerbitkan snapshot baru.
