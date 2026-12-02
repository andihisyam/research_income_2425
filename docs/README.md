# Dokumentasi Handover Dashboard Research Income UMS

Dokumentasi ini dibuat untuk membantu pengelola baru memahami data, perhitungan, aplikasi Vue, dan proses pembaruan snapshot.

Urutan baca yang disarankan:

1. [Handover Analitis](HANDOVER_SUMMARY.md)
2. [Ringkasan Eksekutif](EXECUTIVE_SUMMARY.md)
3. [EDA Pendapatan Penelitian](EDA_RESEARCH_INCOME.md)
4. [Metodologi](METHODOLOGY.md)
5. [Panduan Financial Traceability](FINANCIAL_TRACEABILITY_GUIDE.md)
6. [Register Keputusan Audit](DECISION_REGISTER.md)
7. [Kamus Data](DATA_DICTIONARY.md)
8. [Keterbatasan yang Diketahui](KNOWN_LIMITATIONS.md)

Lampiran teknis opsional untuk operator dan developer:

1. [Alur Data](DATA_LINEAGE.md)
2. [Panduan Pembaruan Data](DATA_UPDATE_GUIDE.md)
3. [Checklist Validasi](VALIDATION_CHECKLIST.md)
4. [Panduan Repository](REPOSITORY_GUIDE.md)
5. [Audit Migrasi Pipeline](PIPELINE_MIGRATION_AUDIT.md)

Dokumen ringkas satu-file untuk handover tersedia di [`HANDOVER_SUMMARY.md`](HANDOVER_SUMMARY.md). Dokumen historis yang dipertahankan untuk audit tersedia di [`archive/QA_REPORT_PHASE3_HISTORICAL.md`](archive/QA_REPORT_PHASE3_HISTORICAL.md).

Grafik EDA berada di folder canonical [`figure EDA/`](figure%20EDA/). EDA dapat dibuat ulang dengan:

```bash
python3 scripts/eda/generate_deep_eda.py
```

Script tersebut membaca snapshot dashboard dan intermediate pipeline, lalu menulis PNG hanya ke `docs/figure EDA/`. Semua dokumentasi merujuk pada source code dan snapshot yang tersimpan di repository ini; tidak ada angka produksi yang diubah oleh dokumentasi.
