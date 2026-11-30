# Dokumentasi Serah Terima Dashboard Research Income UMS

Dokumentasi ini dibuat untuk membantu pengelola baru memahami data, perhitungan, aplikasi Vue, dan proses pembaruan snapshot.

Urutan baca yang disarankan:

1. [Ringkasan Eksekutif](EXECUTIVE_SUMMARY.md)
2. [EDA Pendapatan Penelitian](EDA_RESEARCH_INCOME.md)
3. [Kamus Data](DATA_DICTIONARY.md)
4. [Metodologi](METHODOLOGY.md)
5. [Alur Data](DATA_LINEAGE.md)
6. [Panduan Repository](REPOSITORY_GUIDE.md)
7. [Panduan Pembaruan Data](DATA_UPDATE_GUIDE.md)
8. [Checklist Validasi](VALIDATION_CHECKLIST.md)
9. [Keterbatasan yang Diketahui](KNOWN_LIMITATIONS.md)
10. [Audit Migrasi Pipeline](PIPELINE_MIGRATION_AUDIT.md)
11. [Panduan Financial Traceability](FINANCIAL_TRACEABILITY_GUIDE.md)

Dokumen ringkas satu-file untuk handover tersedia di [`HANDOVER_SUMMARY.md`](HANDOVER_SUMMARY.md). Dokumen historis yang dipertahankan untuk audit tersedia di [`archive/QA_REPORT_PHASE3_HISTORICAL.md`](archive/QA_REPORT_PHASE3_HISTORICAL.md).

Grafik EDA berada di folder canonical [`figure EDA/`](figure%20EDA/). EDA dapat dibuat ulang dengan:

```bash
python3 scripts/eda/generate_deep_eda.py
```

Script tersebut membaca snapshot dashboard dan intermediate pipeline, lalu menulis PNG hanya ke `docs/figure EDA/`. Semua dokumentasi merujuk pada source code dan snapshot yang tersimpan di repository ini; tidak ada angka produksi yang diubah oleh dokumentasi.