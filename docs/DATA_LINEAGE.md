# Alur Data

```text
Excel tracker + master author + data HIT/MyBIMA
        ↓
scripts/pipeline/phase3_revision.py
  data/processed/phase3/
        ↓
scripts/pipeline/build_dashboard_data.py
        ↓
public/data/dashboard.json
public/data/metadata.json
        ↓
Pinia store + pure TypeScript aggregation
        ↓
Dashboard overview / detail fakultas / modal proyek
```

## Langkah pipeline

1. `phase3_revision.py` membaca workbook privat dan membangun komponen serta relasi ke `data/processed/phase3/`.
2. Hanya komponen dengan `Masuk Aggregated? = Ya` yang masuk baseline tracker.
3. Komponen dipetakan ke proyek melalui `projectId`.
4. Relasi personel dipasang ke proyek; pending-master dibaca dari `scripts/approved_pending_master_overrides.json`.
5. Laboratorium dipetakan melalui tabel unit → fakultas/prodi.
6. HIT dibaca dari `data mybima.xlsx`, difilter tahun/status, lalu ditambahkan sebagai komponen `HIT` Non-Industri dengan owner unit.
7. `annual`, `components`, `projects`, `facultyProfiles`, dan QA metrics ditulis ke JSON.
8. `validate_data.py` memeriksa baseline, ID, relasi, laboratorium, HIT, dan bucket atribusi.

## Keputusan pemetaan sumber

- Komponen rupiah berasal dari `data/processed/phase3/PROJECT_LEVEL_DATA/project_components.csv` dan dipertahankan satu kali per `componentId`.
- Proyek berasal dari `project_level.csv`; relasi personel berasal dari `project_lecturer_links.csv`.
- Koreksi nama historis dibaca dari `data/reference/user_confirmed_name_overrides.csv` dan project-specific overrides.
- `Industry` dipetakan ke `Industri`, sedangkan `Non Industry` ke `Non-Industri`.
- Label sumber dibersihkan dari whitespace, tetapi tidak ditafsirkan sebagai pemberi dana akhir. DPPM tetap label tercatat.
- Fakultas/prodi berasal dari relasi final untuk fractional attribution; laboratorium dan HIT memakai owner unit langsung.
- Staff/tendik yang telah disetujui dipertahankan sesuai keputusan identity audit. Aris Purwanto memakai synthetic ID yang terpisah dari kandidat lain.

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

Tidak ada tahap produksi yang membaca folder eksternal historis. Pipeline yang dipindahkan menulis seluruh intermediate output ke `data/processed/`.
