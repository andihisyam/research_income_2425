# Reference inputs privat

Letakkan file keputusan identitas yang disetujui di sini:

- `approved_pending_master_overrides.json` (wajib; template aktif disimpan di repository);
- `user_confirmed_name_overrides.csv` (opsional, jika ada keputusan alias);
- `user_confirmed_project_name_overrides.csv` (opsional, jika keputusan bersifat project-specific);
- `FORM_VERIFIKASI_NAMA_DOSEN_SEDERHANA.xlsx` (opsional, untuk regresi matching lama).

Workbook `Master Data Author UMS.xlsx` wajib ditempatkan di `data/raw/` untuk preflight dan audit identitas. File person-level dan workbook master dapat mengandung data sensitif; jangan commit ke repository tanpa persetujuan akses.