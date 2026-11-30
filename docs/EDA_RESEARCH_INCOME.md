# EDA Riset Pendapatan UMS — Deep Dive

Analisis ini menggunakan snapshot aktual `public/data/dashboard.json` dan intermediate `data/processed/phase3/` yang dibuat pipeline terintegrasi. Unit analisis dibedakan secara eksplisit: **proyek** untuk distribusi proyek, **komponen** untuk rekonsiliasi keuangan, dan **relasi proyek–personel** untuk keterlibatan serta atribusi.

## 1. Struktur dataset dan kualitas data

| Level | Baris | Identifier utama | Catatan |
|---|---:|---|---|
| Components | 917 | `componentId` | satu komponen pendanaan |
| Projects | 892 | `projectId` | proyek teridentifikasi |
| People relations | 1,279 | `projectId` + person key | hubungan proyek–personel |

`projectId` unik: True. `componentId` unik: True. Semua komponen memiliki proyek: True.

Pada level proyek, field kosong: `subject` 0/892, `program` 0/892, `people` 202/892, `faculties` 0/892, dan `prodis` 0/892. Field kosong pada sumber tidak otomatis berarti nilai nol; interpretasinya mengikuti pipeline.

![Kelengkapan field](figure%20EDA/missingness_projects.png)

Relasi cardinality: rata-rata 1.03 komponen per proyek dan 1.43 relasi per proyek. Proyek multi-personel: 354 (39.7%). Proyek lintas fakultas berdasarkan daftar unit: 76.

Matching identitas dari relasi sumber: 0 UniID tercatat sebagai existing master pada CSV relasi. Audit lanjutan membedakan 491 cocok langsung, 8 approved di luar master, 1 pending-master, dan 8 entri tanpa UniID. Nilai atribusi delapan entri tanpa UniID adalah Rp0.

## 2. Distribusi pendanaan

### 2.1 Nilai proyek

| Statistik | Nilai |
|---|---:|
| n | 892 |
| min | Rp0 |
| max | Rp2.133.075.808 |
| mean | Rp59.657.646 |
| median | Rp35.930.000 |
| sd | Rp124.001.012 |
| cv | 2.079 |
| p10 | Rp10.000.000 |
| p25 | Rp17.500.000 |
| p50 | Rp35.930.000 |
| p75 | Rp49.921.250 |
| p90 | Rp122.643.000 |
| p95 | Rp144.832.000 |
| p99 | Rp459.932.804 |
| iqr | Rp32.421.250 |
| skew | 11.345 |
| gini | 0.563 |

Koefisien variasi 2.08; skewness 11.34; Gini 0.56. Q3–Q1 (IQR) = Rp32.421.250. Nilai maksimum Rp2.133.075.808 jauh di atas median Rp35.930.000; distribusi sangat miring ke kanan dan tidak dapat diringkas oleh rata-rata saja.

![Histogram](figure%20EDA/funding_histogram.png)
![Histogram log](figure%20EDA/funding_histogram_log.png)
![ECDF](figure%20EDA/ecdf_projects.png)
![Kelas ukuran](figure%20EDA/funding_size_bands.png)

Outlier menurut aturan Tukey (di atas Q3 + 1,5×IQR): 156 proyek. Kelas nilai proyek: {'<10 jt': 15, '10–25 jt': 339, '25–50 jt': 315, '50–100 jt': 67, '100–250 jt': 133, '250–500 jt': 16, '500 jt–1 M': 5, '≥1 M': 2}.

### 2.2 Komponen pendanaan

Untuk komponen, bukan proyek: n=917, minimum Rp0, median Rp35.500.000, mean Rp58.031.211, P95 Rp140.784.000, maksimum Rp2.133.075.808, skewness 11.21. Angka ini tidak boleh dicampur dengan statistik proyek.

![Distribusi komponen Tracker vs HIT](figure%20EDA/tracker_hit_distribution.png)

## 3. Konsentrasi dan sensitivitas outlier

| Kelompok | Nilai | Pangsa total |
|---|---:|---:|
| Top 1 proyek | Rp2.133.075.808 | 4.0% |
| Top 5 proyek | Rp6.281.942.348 | 11.8% |
| Top 10 proyek | Rp8.871.533.728 | 16.7% |
| Top 20 proyek | Rp12.624.905.141 | 23.7% |

Gini proyek = 0.56. Top 10 sudah menyumbang 16.7%, sehingga perubahan beberapa proyek besar dapat mengubah total tanpa perubahan yang sama pada jumlah proyek.

![Pareto](figure%20EDA/pareto_projects.png)

### Sensitivitas, bukan baseline resmi

| Skenario | Jumlah proyek | Total | Rata-rata proyek |
|---|---:|---:|---:|
| Baseline | 892 | Rp53.214.620.193 | Rp59.657.646 |
| Tanpa Top 1 | 891 | Rp51.081.544.385 | Rp57.330.577 |
| Tanpa Top 5 | 887 | Rp46.932.677.845 | Rp52.911.700 |
| Tanpa Top 10 | 882 | Rp44.343.086.465 | Rp50.275.608 |

Skenario ini hanya membantu membaca ketergantungan pada outlier. Total resmi tetap **Rp53.214.620.193**.

Konsentrasi sumber: Top 3 = 72.4%, Top 5 = 82.3%, Top 10 = 97.5% dari nilai komponen.

## 4. Perubahan 2024–2025

| Tahun | Proyek | Komponen | Total | Median proyek | Rata-rata proyek |
|---|---:|---:|---:|---:|---:|
| 2024 | 468 | 475 | Rp28.184.773.665 | Rp36.500.000 | Rp60.223.875 |
| 2025 | 424 | 442 | Rp25.029.846.528 | Rp35.000.000 | Rp59.032.657 |

Total turun -11.2%. Perubahan decomposition sederhana: jumlah proyek berubah 468 → 424; rata-rata proyek berubah Rp60.223.875 → Rp59.032.657. Jadi penurunan dipengaruhi oleh jumlah proyek dan ukuran rata-rata, bukan hanya satu faktor.

Setelah mengeluarkan Top 10 global, total per tahun dihitung ulang dalam skrip EDA; gunakan tabel sensitivitas dan script untuk menelusuri apakah arah perubahan tetap sama. Perbandingan kategori per tahun disajikan pada bagian berikut.

## 5. Industri vs Non-Industri

| Kategori | Nilai | Proyek | Komponen | Median proyek | P95 proyek |
|---|---:|---:|---:|---:|---:|
| Industri | Rp4.170.376.755 | 58 | 58 | Rp152.932.500 | Rp559.750.000 |
| Non-Industri | Rp49.044.243.438 | 859 | 859 | Rp36.000.000 | Rp141.092.000 |

Industri = 7.8% dari komponen. Perbedaan kategori perlu dibaca melalui volume dan ukuran tipikal: median Industri Rp152.932.500 dibanding Non-Industri Rp36.000.000, sementara P95 masing-masing Rp559.750.000 dan Rp141.092.000.

![Boxplot kategori](figure%20EDA/boxplot_category.png)

## 6. Sumber pendanaan

![Ranking sumber](figure%20EDA/sources_ranked.png)

| Sumber | Nilai | Proyek |
|---|---:|---:|
| DPPM | Rp28.984.889.750 | 335 |
| HIT | Rp6.668.674.500 | 178 |
| LPDP | Rp2.883.866.540 | 2 |
| Risetmu | Rp2.797.500.000 | 187 |
| Sekjen Kemdiktisaintek | Rp2.453.162.000 | 8 |
| USAID | Rp2.133.075.808 | 1 |
| PP Muhammadiyah | Rp1.972.500.000 | 132 |
| DHK | Rp1.896.953.000 | 8 |
| Laboratorium | Rp1.628.990.215 | 24 |
| Australia Indonesia Institute | Rp487.463.380 | 1 |
| Tokyo Foundation | Rp474.975.000 | 2 |
| Matching Fund Univ Malang | Rp320.000.000 | 5 |
| Sinica Academia Taiwan | Rp246.570.000 | 1 |
| Matching Fund Telkom University | Rp161.000.000 | 6 |
| Matching Fund UMSIDA | Rp105.000.000 | 2 |

Sumber adalah dimensi provenance/label tercatat, bukan sinonim kategori Industri/Non-Industri dan bukan sinonim program/skema. Perubahan tahunan per sumber tersedia dalam data yang dipakai skrip; sumber terbesar adalah **DPPM** dengan Rp28.984.889.750.

## 7. Fakultas dan program studi

Atribusi dihitung mengikuti `unitShare`: personel matched/pending memakai `fractionalValue`; laboratorium/HIT memakai owner unit langsung.

![Heatmap fakultas](figure%20EDA/faculty_year_heatmap.png)

| Fakultas | Atribusi |
|---|---:|
| FT | Rp13.891.817.488 |
| FKIP | Rp9.263.404.678 |
| FF | Rp5.513.624.413 |
| FEB | Rp5.379.090.378 |
| FIK | Rp3.879.353.952 |
| Fapsi | Rp3.854.786.550 |
| FKI | Rp3.713.042.840 |
| FAI | Rp2.223.268.000 |
| FG | Rp1.602.924.833 |
| FHIP | Rp1.457.913.333 |
| FK | Rp1.447.877.060 |
| FKG | Rp987.516.667 |

Sebaran fakultas memiliki median Rp3.783.914.695 dan Gini 0.41. Ini adalah distribusi pendanaan teratribusi, bukan ranking kualitas akademik atau rasio kinerja per dosen.

Program studi terbesar: **Program Studi Farmasi** (Rp5.513.624.413). Nilai penuh proyek kolaboratif dan atribusi prodi dapat berbeda; perbandingan harus menggunakan unit analisis yang sama.

## 8. Personel dan kolaborasi

Jumlah person key matched unik pada snapshot: 487; jumlah relasi: 1,279. Distribusi relasi per proyek: median 1, maksimum 12.

- Proyek dengan lebih dari satu personel: 354.
- Proyek dengan lebih dari satu fakultas pada relasi: 76.
- `APPROVED_PENDING_MASTER`: 2 relasi pada dashboard, seluruhnya Raafika, nilai Rp15.000.000.

Relasi proyek menunjukkan keterlibatan pada data yang tersedia; bukan ukuran kualitas akademik atau kontribusi ilmiah.

## 9. Tracker, HIT, dan konsolidasi

| Dataset | Nilai | Karakter |
|---|---:|---|
| Tracker/non-HIT | Rp46.545.945.693 | komponen tracker yang masuk agregasi |
| HIT | Rp6.668.674.500 | ajuan internal dengan owner unit |
| Konsolidasi | Rp53.214.620.193 | gabungan keduanya |

HIT menyumbang 12.5%. HIT mengubah komposisi sumber, fakultas, dan program karena dipetakan langsung ke unit yang tercatat. Ia tidak boleh diperlakukan sebagai relasi dosen biasa.

## 10. Rekonsiliasi dan batasan

Reference reconciliation: Tracker Rp46.545.945.693 + HIT Rp6.668.674.500 = dashboard Rp53.214.620.193. QA snapshot memvalidasi total tahun, kategori, ID, relasi, dan bucket atribusi. Tidak ada perubahan produksi yang dilakukan oleh script EDA.

Interpretasi tidak boleh melampaui data: konsentrasi bukan bukti ketergantungan kausal, ranking unit bukan ranking mutu, dan perubahan tahunan bukan otomatis perubahan produktivitas.
