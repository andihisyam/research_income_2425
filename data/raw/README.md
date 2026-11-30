# Input workbook privat

Tempatkan file berikut di folder ini sebelum menjalankan pipeline:

- `Research_Income_Tracker_2024_2025.xlsx`
- `pembersihan_data_dosen.xlsx`
- `Master Data Author UMS.xlsx`
- `data mybima.xlsx`

File tidak dikomit oleh default karena dapat memuat identitas dosen dan data internal. Jalankan:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
```
