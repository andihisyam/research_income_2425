# Panduan Repository

## Struktur penting

- `src/views/DashboardView.vue`: overview, filter, KPI, grafik, daftar/modal proyek.
- `src/views/FacultyDetailView.vue`: detail fakultas, atribusi unit, grafik prodi/sumber/tren, modal.
- `src/views/MetadataView.vue`: definisi dan batasan data.
- `src/lib/data.ts`: tipe data, format rupiah, filter, `unitShare`, agregasi.
- `src/stores/dashboard.ts`: pemuatan JSON dan computed state Pinia.
- `src/components/InteractiveChart.vue`: pembungkus ECharts dan interaksi klik.
- `scripts/pipeline/build_dashboard_data.py`: intermediate pipeline + HIT → JSON staging.
- `scripts/validation/validate_dashboard_data.py`: validasi snapshot dan historical regression.
- `public/data/`: snapshot yang disajikan browser.
- `tests/aggregation.test.ts`: pengujian agregasi TypeScript.

## Prasyarat dan perintah

Versi runtime aktual tidak dipatok di `package.json`; gunakan Node.js dan Python 3 yang kompatibel dengan Vite/Vue dan `openpyxl` pada environment pengolah data. Dependency frontend dipasang dari `package.json`.

```bash
npm install
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
npm run data:validate
npm test
npm run build
npm run dev
npm run preview
```

`npm run build:refresh-data` menjalankan build data, validasi, dan build produksi berurutan.

## Arsitektur hitungan

Pinia memuat `./data/dashboard.json`. `filteredValue` menghitung KPI, `groupWeighted` menghitung ranking, dan `annualBreakdown` menghitung tren. `unitShare` membedakan agregat institusi, atribusi personel, dan owner unit langsung.

## Pipeline yang sudah dikonsolidasi

Tahap produksi tidak lagi mengimpor folder eksternal historis. Kode yang dibutuhkan telah diadaptasi ke `scripts/pipeline/` dan menggunakan input/output yang dapat dikonfigurasi:

- `phase3_revision.py`: essential matching, grouping, relasi, atribusi, QA.
- `build_dashboard_data.py`: essential dashboard JSON + HIT builder.
- `validate_inputs.py`: required workbook/sheet/column preflight.
- `validate_dashboard_data.py`: financial and identity regression checks.
- `refresh_all.py`: staging-first orchestration.
- `promote_staging.py`: promosi snapshot tervalidasi tanpa rebuild, dengan rollback jika penyalinan gagal.

Script eksplorasi/form verifikasi lama yang bergantung pada absolute path tidak dimigrasikan sebagai tahap produksi. Jika diperlukan untuk audit manual, jalankan dari sumber historis secara terpisah.


- Input workbook dan override identitas harus disediakan secara lokal sesuai kebijakan akses.
- Deployment cloud tidak menjalankan refresh data; deployment memakai JSON tervalidasi yang sudah dikomit.
- Perubahan identity harus dilakukan upstream/reference, lalu seluruh output diregenerasi.
- Jangan menjumlahkan nilai penuh proyek dari tabel relasi personel.
