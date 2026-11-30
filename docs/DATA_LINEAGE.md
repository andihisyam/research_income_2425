# Alur Data

```text
Excel tracker + master author + data HIT/MyBIMA
        ↓
PHASE3_FRACTIONAL_ATTRIBUTION_REVISION
  project_components.csv
  project_level.csv
  project_lecturer_links.csv
  qa_metrics.json
        ↓
scripts/build_data.py
        ↓
public/data/dashboard.json
public/data/metadata.json
        ↓
Pinia store + pure TypeScript aggregation
        ↓
Dashboard overview / detail fakultas / modal proyek
```

## Langkah pipeline

1. `build_data.py` membaca komponen dan relasi dari keluaran Phase 3.
2. Hanya komponen dengan `Masuk Aggregated? = Ya` yang masuk baseline tracker.
3. Komponen dipetakan ke proyek melalui `projectId`.
4. Relasi personel dipasang ke proyek; pending-master dibaca dari `scripts/approved_pending_master_overrides.json`.
5. Laboratorium dipetakan melalui tabel unit → fakultas/prodi.
6. HIT dibaca dari `data mybima.xlsx`, difilter tahun/status, lalu ditambahkan sebagai komponen `HIT` Non-Industri dengan owner unit.
7. `annual`, `components`, `projects`, `facultyProfiles`, dan QA metrics ditulis ke JSON.
8. `validate_data.py` memeriksa baseline, ID, relasi, laboratorium, HIT, dan bucket atribusi.

## Alur reproduksi mandiri

```text
data/raw/*.xlsx + data/reference/*
        ↓
scripts/pipeline/phase3_revision.py
        ↓
data/processed/phase3/
        ↓
scripts/pipeline/build_dashboard_data.py
        ↓
data/processed/dashboard/
        ↓
scripts/validation/validate_dashboard_data.py
        ↓
--promote → public/data/
        ↓
scripts/eda/generate_deep_eda.py
        ↓
docs/figure EDA/ + docs/EDA_RESEARCH_INCOME.md
```

Tidak ada tahap produksi yang membaca `../PHASE3_FRACTIONAL_ATTRIBUTION_REVISION/`. Folder eksternal hanya menjadi sumber historis yang diaudit; pipeline yang dipindahkan menulis seluruh intermediate output ke `data/processed/`.
