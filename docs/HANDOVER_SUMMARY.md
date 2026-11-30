# Handover Analitis — Research Income UMS

Dokumen ini memusatkan informasi yang dibutuhkan untuk memeriksa angka, memahami keputusan pengolahan data, dan melakukan pembaruan secara aman. Dashboard dan tujuan proyek sudah dipahami; fokus handover adalah temuan data, rekonsiliasi keuangan, keputusan identitas, serta prosedur koreksi.

## Bab 1 — Temuan Utama EDA

### 1.1 Distribusi pendanaan

Snapshot 2024–2025 mencakup **892 proyek** dan **917 komponen** dengan total **Rp53.214.620.193**. Pada level proyek, median pendanaan adalah **Rp35.930.000**, mean **Rp59.657.646**, P25 **Rp17.500.000**, P75 **Rp49.921.250**, P90 **Rp122.643.000**, P95 **Rp144.832.000**, dan P99 **Rp459.932.804**. Nilai maksimum mencapai **Rp2.133.075.808**; skewness **11,34** dan koefisien variasi **2,08** menunjukkan distribusi sangat miring ke kanan. Kesimpulannya, rata-rata tidak cukup untuk menggambarkan proyek tipikal karena sebagian kecil proyek bernilai sangat besar.

![Distribusi nilai proyek](figure%20EDA/funding_histogram_log.png)

Sebanyak **156 proyek** berada di atas batas outlier Tukey. Kelas terbesar adalah **Rp10–25 juta: 339 proyek** dan **Rp25–50 juta: 315 proyek**, sedangkan hanya **2 proyek** bernilai setidaknya Rp1 miliar. Perbandingan ini menunjukkan bahwa portofolio didominasi proyek kecil-menengah, tetapi total rupiah tetap sensitif terhadap proyek besar.

### 1.2 Konsentrasi proyek dan sumber

Top 1 proyek bernilai **Rp2.133.075.808 atau 4,0%** dari total. Top 5 mencapai **Rp6.281.942.348 atau 11,8%**, dan Top 10 mencapai **Rp8.871.533.728 atau 16,7%**. Jika Top 10 dikeluarkan, total turun dari Rp53.214.620.193 menjadi **Rp44.343.086.465**. Kesimpulannya, perubahan beberapa proyek besar dapat mengubah total tahunan tanpa perubahan yang sebanding pada jumlah proyek.

![Konsentrasi proyek](figure%20EDA/pareto_projects.png)

Konsentrasi juga terlihat pada sumber pendanaan: Top 3 sumber menyumbang **72,4%**, Top 5 **82,3%**, dan Top 10 **97,5%** dari nilai komponen. **DPPM** merupakan sumber terbesar dengan **Rp28.984.889.750 dari 335 proyek**. Kesimpulannya, diversifikasi sumber masih rendah dan interpretasi perubahan total harus memeriksa sumber utama, bukan hanya jumlah proyek.

### 1.3 Perubahan 2024–2025

| Indikator | 2024 | 2025 | Perubahan |
|---|---:|---:|---:|
| Proyek | 468 | 424 | -44 proyek |
| Komponen | 475 | 442 | -33 komponen |
| Total | Rp28.184.773.665 | Rp25.029.846.528 | -11,2% |
| Median proyek | Rp36.500.000 | Rp35.000.000 | turun Rp1.500.000 |
| Rata-rata proyek | Rp60.223.875 | Rp59.032.657 | turun Rp1.191.218 |

Total 2025 lebih rendah **Rp3.154.927.137** daripada 2024. Jumlah proyek turun **9,4%**, sementara rata-rata turun sekitar **2,0%** dan median turun **4,1%**. Kesimpulannya, penurunan terutama didorong oleh lebih sedikit proyek, dengan pelemahan ukuran proyek sebagai faktor tambahan; angka ini tidak boleh disimpulkan sebagai perubahan produktivitas tanpa analisis sumber dan outlier.

### 1.4 Industri dan Non-Industri

| Kategori | Nilai | Proyek | Median proyek | P95 proyek |
|---|---:|---:|---:|---:|
| Industri | Rp4.170.376.755 | 58 | Rp152.932.500 | Rp559.750.000 |
| Non-Industri | Rp49.044.243.438 | 859 | Rp36.000.000 | Rp141.092.000 |

Industri hanya menyumbang **7,8%** nilai komponen, tetapi median proyeknya **4,25 kali** median Non-Industri. P95 Industri juga hampir **4 kali** P95 Non-Industri. Kesimpulannya, perbedaan kategori lebih kuat dijelaskan oleh ukuran proyek Industri yang lebih besar daripada jumlah proyeknya.

![Perbandingan Industri dan Non-Industri](figure%20EDA/boxplot_category.png)

### 1.5 Fakultas, program studi, Tracker, dan HIT

Atribusi fakultas terbesar adalah **FT Rp13.891.817.488**, **FKIP Rp9.263.404.678**, dan **FF Rp5.513.624.413**. FK berada pada **Rp1.447.877.060**. Pada tingkat program studi, nilai terbesar adalah **Program Studi Farmasi Rp5.513.624.413**. Angka ini adalah pendanaan teratribusi, bukan nilai penuh semua proyek yang melibatkan unit tersebut dan bukan ukuran mutu akademik.

Tracker/non-HIT bernilai **Rp46.545.945.693**, sedangkan HIT bernilai **Rp6.668.674.500 atau 12,5%** dari total konsolidasi. Tracker merepresentasikan komponen Research Income utama; HIT berasal dari ajuan internal dengan owner fakultas/prodi dan dipetakan langsung ke unit tersebut. Kesimpulannya, HIT bukan koreksi atas tracker, melainkan sumber tambahan yang mengubah komposisi sumber dan unit tanpa otomatis menambah jumlah dosen terlibat.

![Distribusi Tracker dan HIT](figure%20EDA/tracker_hit_distribution.png)

## Bab 2 — Perhitungan Keuangan dan Rekonsiliasi

### 2.1 Rekonsiliasi institusi

| Basis | Nilai | Cara memperoleh |
|---|---:|---|
| Tracker/non-HIT | Rp46.545.945.693 | Penjumlahan komponen tracker yang lolos agregasi |
| HIT | Rp6.668.674.500 | Penjumlahan `Dana Disetujui` HIT yang lolos status dan periode |
| Total konsolidasi | Rp53.214.620.193 | Tracker + HIT |

Rumus institusi adalah:

```text
Total institusi = Σ nilai setiap componentId yang eligible
Total konsolidasi = Rp46.545.945.693 + Rp6.668.674.500
                 = Rp53.214.620.193
```

Setiap komponen dihitung satu kali. `projectId` mengelompokkan komponen ke proyek, tetapi bukan unit penjumlahan kedua. Satu proyek dapat memiliki beberapa komponen dari sumber, program, tahun, atau kategori berbeda.

### 2.2 Tahun, kategori, sumber, dan program

Setiap komponen membawa tahun, kategori Industri/Non-Industri, funding source, dan program. Agregasi tahunan pada snapshot adalah **Rp28.184.773.665 untuk 2024** dan **Rp25.029.846.528 untuk 2025**. Kategori menjumlahkan **Rp4.170.376.755 Industri** dan **Rp49.044.243.438 Non-Industri**. Sumber adalah label provenance yang tercatat; DPPM, misalnya, berjumlah Rp28.984.889.750 dan tidak otomatis berarti seluruhnya berasal dari satu pemberi dana akhir.

### 2.3 Atribusi fakultas dan program studi

Nilai penuh proyek dan nilai teratribusi adalah dua hal berbeda. Untuk proyek berbasis personel, pipeline menggunakan pembagian fraksional:

```text
fraction proyek ke unit = nilai atribusi personel unit / nilai proyek penuh
atribusi unit pada komponen = fraction × nilai komponen
```

Contoh: proyek Rp100.000.000 dengan dua dosen internal yang memiliki bagian sama tetap bernilai Rp100.000.000 pada institusi. Masing-masing unit/personel dapat menerima atribusi statistik Rp50.000.000. Jika dua fakultas terlibat, penjumlahan atribusi fakultas tetap Rp100.000.000, bukan Rp200.000.000.

Untuk laboratorium dan HIT, pipeline memakai `ownerFaculty` dan `ownerProdi` langsung dari sumber. Nilai penuh komponen masuk ke owner unit dan tidak dialokasikan melalui nama ketua proyek. Dengan demikian, nilai laboratorium atau HIT dapat menambah pendanaan fakultas tanpa menambah denominator dosen atau relasi proyek-personel.

### 2.4 Contoh terverifikasi FK

Ledger terbaru merekonsiliasi FK sebagai berikut:

| Komponen FK | Nilai |
|---|---:|
| Atribusi personel | Rp826.970.000 |
| Pendanaan laboratorium | Rp260.907.060 |
| HIT direct-owner | Rp360.000.000 |
| **Total FK** | **Rp1.447.877.060** |

Penjumlahan tersebut sama dengan nilai `reconstructedAmount` FK pada `FINANCIAL_RECONCILIATION.csv`. Perbedaannya dengan `sourceAmount` FK sebesar **Rp392.070.000** bukan kehilangan dana; `sourceAmount` adalah full-counted unit involvement, sedangkan `reconstructedAmount` adalah atribusi fraksional/owner-unit yang dipakai dashboard.

### 2.5 Jejak audit

- [Panduan financial traceability](FINANCIAL_TRACEABILITY_GUIDE.md)
- [Ledger komponen–alokasi](audit/FINANCIAL_TRACEABILITY.csv)
- [Rekonsiliasi seluruh dimensi](audit/FINANCIAL_RECONCILIATION.csv)
- [Contoh perhitungan terverifikasi](audit/WORKED_EXAMPLES.csv)

Ledger memiliki **1.570 baris alokasi untuk 917 komponen**. Setiap komponen memiliki allocation rows, total ledger sama dengan total komponen **Rp53.214.620.193**, selisih per komponen **Rp0**, dan unallocated amount pada basis alokasi **Rp0**. Baris ledger tidak memuat nama dosen atau UniID.

## Bab 3 — Keputusan Pengolahan Data

| Keputusan | Aturan saat ini | Dampak dan implementasi |
|---|---|---|
| Master identitas resmi | `Master Data Author UMS.xlsx` adalah referensi resmi UniID, nama, fakultas, dan prodi. | Menjadi dasar rekonsiliasi; diperiksa oleh `scripts/validation/reconcile_master_sources.py`. |
| Workbook matching | `pembersihan_data_dosen.xlsx` dipakai pipeline untuk normalisasi dan matching produksi. | Tidak menggantikan master resmi; digunakan oleh `scripts/pipeline/phase3_revision.py`. |
| Matching dan deduplikasi | UniID menjadi kunci deduplikasi dosen; nama saja tidak cukup. | Menghindari satu dosen dihitung berulang ketika memiliki beberapa relasi. |
| Override historis | Override nama dan project name yang disetujui dibaca dari `data/reference/`. | Keputusan lama yang dibutuhkan untuk mereproduksi snapshot tidak boleh dihilangkan. |
| Proyek kolaboratif | Pengelompokan project konservatif; nilai penuh dijumlah dari komponen. | Menjaga total institusi satu kali, sementara unit memakai fractional attribution. |
| Laboratorium | Owner laboratorium dipetakan langsung ke unit yang tercatat. | Tidak dipaksa melalui personel dan tidak otomatis menambah dosen terlibat. |
| HIT | Hanya periode 2024–2025 dan status yang disetujui; nilai memakai `Dana Disetujui`. | Masuk Non-Industri, program HIT, dan owner fakultas/prodi langsung. |
| Personel eksternal/tidak cocok | Dipertahankan sebagai status audit; tidak dipaksakan menjadi UniID master. | Atribusi dan denominator hanya berubah bila ada keputusan koreksi yang disetujui. |

### Exception identitas

**Raafika** tetap berstatus `APPROVED_PENDING_MASTER`, pending UniID `Rsd554`, fakultas **FK**, prodi **Kedokteran**, dengan atribusi **Rp15.000.000** pada dua proyek. Nominal tersebut boleh masuk FK dan Kedokteran, tetapi tidak masuk populasi resmi master dan tidak menaikkan denominator tingkat keterlibatan dosen.

**Siti Zulaekah** memakai UniID terkonfirmasi **`sz102`**.

Audit terakhir melaporkan **491 kecocokan langsung**, **8 identitas approved di luar master**, **1 pending-master**, dan **8 entri tanpa UniID** dengan nilai atribusi snapshot **Rp0**. Hubungan `personKey` ke UniID belum menjadi field eksplisit di `dashboard.json`, sehingga audit identitas harus memakai CSV relasi dan workbook master, bukan hanya JSON frontend.

### Ketidaksesuaian angka 0 versus 491 UniID

EDA mencatat **0 UniID existing master pada CSV relasi**, sementara audit identitas mencatat **491 direct master matches**. Ini bukan dua hasil yang menghitung populasi yang sama. Angka 0 berasal dari field/status existing-master yang kosong atau tidak terisi pada artefak CSV yang dipakai saat EDA dibuat; angka 491 berasal dari pencocokan ulang langsung terhadap UniID, nama, fakultas, dan prodi menggunakan workbook master resmi. Intermediate `data/processed/phase3/` juga tidak tersedia pada checkout saat pemeriksaan ini, sehingga perbedaan tidak dapat diuji ulang dari artefak EDA asal.

Karena itu, **491 adalah angka audit master yang digunakan untuk status handover**, sedangkan angka 0 harus diperlakukan sebagai masalah kualitas/kelengkapan artefak EDA dan bukan bukti bahwa tidak ada identitas yang cocok. Generator EDA tidak diubah dalam lingkup handover ini; angka tersebut harus diperbaiki atau dijelaskan pada audit generator sebelum EDA berikutnya dipakai sebagai bukti matching.

## Bab 4 — Panduan Koreksi dan Pembaruan

Semua koreksi harus dilakukan pada workbook sumber atau reference file yang berwenang. Jangan mengedit `public/data/dashboard.json` secara manual.

| Skenario | Kondisi saat ini | File yang diperbarui | Tindakan wajib | Dampak keuangan/pelaporan | Validasi |
|---|---|---|---|---|---|
| Raafika masuk master resmi | Masih `APPROVED_PENDING_MASTER` | `data/raw/Master Data Author UMS.xlsx` | Tambahkan/verifikasi UniID resmi, lalu tinjau override `data/reference/approved_pending_master_overrides.json`. | Status identitas dan denominator dapat berubah; Rp15 juta tidak boleh hilang dari FK/Kedokteran. Total institusi tetap kecuali sumber berubah. | Master reconciliation, full refresh, baseline/impact review. |
| Dosen pindah fakultas/prodi | Mapping organisasi berubah | `data/raw/Master Data Author UMS.xlsx` dan, bila relevan, `data/raw/pembersihan_data_dosen.xlsx` | Perbarui sumber berwenang dan cek UniID yang sama. | Atribusi fakultas/prodi dapat berubah; total institusi seharusnya tetap. | `data:refresh-all`, audit ledger, bandingkan faculty/prodi. |
| Nama atau UniID salah | Identity mapping tidak sesuai | Workbook master atau `data/reference/user_confirmed_name_overrides.csv` | Koreksi sumber/override yang disetujui; jangan mengganti personKey di JSON. | Dapat memindahkan atribusi antar-personel/unit; total institusi tetap bila component mapping tidak berubah. | Reconcile master, cek status matched, financial audit. |
| Nilai proyek berubah | Nominal sumber salah | `data/raw/Research_Income_Tracker_2024_2025.xlsx` | Koreksi baris sumber dan pertahankan identifier proyek/komponen. | Total tahun, sumber, kategori, program, proyek, dan unit terkait berubah sesuai komponen. | Input validation, integrity, financial traceability, regression review. |
| Proyek baru ditambahkan | Komponen belum ada di snapshot | `data/raw/Research_Income_Tracker_2024_2025.xlsx` | Tambahkan record lengkap dengan status eligible dan metadata sumber. | Total institusi dan dimensi terkait bertambah; jumlah proyek/komponen dapat berubah. | Full refresh, unique ID, allocation reconciliation. |
| HIT diperbarui | Ajuan, status, atau Dana Disetujui berubah | `data/raw/data mybima.xlsx` | Perbaiki sheet `1_Ajuan`, tahun, status, nominal, dan owner unit. | Total HIT, total konsolidasi, program HIT, dan owner fakultas/prodi dapat berubah; tidak otomatis mengubah dosen. | Input validation, HIT validation, financial audit. |
| Sumber/kategori dikoreksi | Label funding source atau Industri/Non-Industri salah | Workbook tracker yang memuat baris komponen | Perbaiki field authoritative, bukan JSON. | Total institusi tetap bila nominal sama; distribusi sumber/kategori berubah. | Category/source reconciliation dan EDA review. |
| Kepemilikan laboratorium berubah | Owner unit tidak sesuai | Workbook tracker atau sumber laboratorium terkait | Perbaiki owner fakultas/prodi pada sumber yang berwenang. | Total institusi tetap; atribusi laboratorium dan fakultas/prodi berpindah. | Owner-unit check dan ledger comparison. |
| Identitas tak cocok menjadi terkonfirmasi | Saat ini unresolved/external | Master resmi atau approved override di `data/reference/` | Dokumentasikan keputusan dan UniID; jangan mengarang matching dari nama saja. | Atribusi personel dapat berpindah; denominator hanya berubah bila masuk master resmi. | Reconcile master, identity audit, financial audit. |

### Perintah pembaruan yang diverifikasi

Siapkan input privat berikut:

```text
data/raw/Research_Income_Tracker_2024_2025.xlsx
data/raw/pembersihan_data_dosen.xlsx
data/raw/Master Data Author UMS.xlsx
data/raw/data mybima.xlsx
data/reference/approved_pending_master_overrides.json
data/reference/user_confirmed_name_overrides.csv
data/reference/user_confirmed_project_name_overrides.csv
```

Bangun staging tanpa mengubah production JSON:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
```

Validasi snapshot saat ini:

```bash
npm run data:validate
```

Buat ledger financial traceability setelah intermediate tersedia:

```bash
npm run data:audit-financial
```

Promosikan hanya staging yang sudah diperiksa:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference --promote
```

Setelah perubahan data, jalankan pemeriksaan aplikasi:

```bash
npm run test
npm run build
python3 scripts/eda/generate_deep_eda.py
```

Secara umum, perubahan identitas/unit tidak boleh mengubah total institusi. Perubahan nominal atau eligibility komponen harus mengubah total yang relevan. Perubahan HIT harus mengubah total HIT dan konsolidasi, sedangkan perubahan fakultas dosen harus mengubah atribusi unit tanpa mengubah nilai komponen.

## Bab 5 — Status Saat Ini dan Pekerjaan Tersisa

### Validasi yang sudah selesai

- Tracker/non-HIT: **Rp46.545.945.693**.
- HIT: **Rp6.668.674.500**.
- Konsolidasi: **Rp53.214.620.193**.
- Komponen: **917**.
- Proyek: **892**.
- Relasi proyek–personel: **1.279**.
- Ledger alokasi: **1.570 baris**.
- Selisih per komponen: **Rp0**.
- Unallocated amount pada basis ledger: **Rp0**.
- FK: **Rp1.447.877.060**, terdiri dari Rp826.970.000 personel, Rp260.907.060 laboratorium, dan Rp360.000.000 HIT.
- Test aplikasi: **16 tests passed**.
- Production build: berhasil.
- Financial validation dan dashboard validation: berhasil pada snapshot approved.

### Keputusan yang tetap berlaku

- Raafika: `APPROVED_PENDING_MASTER`, `Rsd554`, FK/Kedokteran, Rp15 juta, di luar populasi master dan denominator.
- Siti Zulaekah: UniID `sz102`.
- Fractional attribution dipakai untuk proyek berbasis personel.
- Direct-owner attribution dipakai untuk laboratorium dan HIT.
- Nilai penuh proyek tidak boleh dijumlahkan ulang per fakultas atau personel.

### Input privat yang diperlukan untuk reproduksi

Workbook dan reference berikut tidak disimpan di repository karena privasi:

- `Research_Income_Tracker_2024_2025.xlsx`;
- `pembersihan_data_dosen.xlsx`;
- `Master Data Author UMS.xlsx`;
- `data mybima.xlsx`;
- tiga file override historis di `data/reference/`.

Pipeline reproducibility sudah tersedia dan telah diuji melalui staging. Reproduksi penuh pada komputer baru tetap mensyaratkan file privat tersebut, dependency Python, dan keputusan override yang sama.

### Isu yang belum selesai

1. **Perbedaan artefak matching EDA:** angka 0 pada CSV EDA tidak konsisten dengan 491 direct master matches. Handover menggunakan 491 sebagai hasil audit langsung, tetapi generator/artefak EDA perlu ditinjau pada audit terpisah.
2. **Raafika belum resmi tercantum di master:** jangan menghapus exception sebelum master diperbarui dan dampaknya diuji.
3. **Delapan entri tanpa UniID:** nilai atribusinya Rp0 pada snapshot, tetapi status identitasnya tetap perlu dipantau.
4. **personKey belum menjadi mapping UniID eksplisit di JSON:** gunakan CSV relasi dan master resmi untuk audit identitas.
5. **Deduplikasi proyek konservatif:** `projectId` adalah pengelompokan yang dipakai pipeline, bukan klaim bahwa seluruh duplikasi lintas sumber telah terbukti hilang.

Dokumen ini menjawab empat kebutuhan handover: temuan data, asal-usul dan distribusi uang, keputusan pengolahan yang sudah disepakati, serta file dan validasi yang harus diperbarui ketika data berubah.
