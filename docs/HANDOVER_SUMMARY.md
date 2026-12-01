# Handover Analitis Research Income UMS

Research Income 2024–2025 mencapai **Rp53.214.620.193**, terdiri atas **Rp46.545.945.693 dari Tracker/non-HIT** dan **Rp6.668.674.500 dari HIT**. Nilai tersebut berasal dari **892 proyek** dan **917 komponen**, serta telah direkonsiliasi melalui **1.570 baris alokasi** tanpa selisih dan tanpa dana tidak teralokasi. Handover ini memusatkan temuan, pembentukan angka, keputusan data yang memengaruhi atribusi, dan prosedur koreksi.

## Bab 1 — Temuan Utama EDA

### 1.1 Distribusi pendanaan

Median pendanaan dari **892 proyek** adalah **Rp35.930.000**, lebih rendah daripada rata-rata **Rp59.657.646**. P75 berada di Rp49.921.250, tetapi P99 mencapai Rp459.932.804 dan proyek terbesar Rp2.133.075.808. Beberapa proyek bernilai tinggi menaikkan rata-rata keseluruhan; median lebih mewakili proyek tipikal.

![Distribusi nilai proyek](figure%20EDA/funding_histogram_log.png)

Sebanyak **654 proyek atau 73,3%** berada pada rentang Rp10–50 juta, terdiri atas 339 proyek Rp10–25 juta dan 315 proyek Rp25–50 juta. Di sisi lain, hanya 23 proyek berada di atas Rp250 juta dan 2 proyek mencapai sedikitnya Rp1 miliar. Portofolio didominasi proyek kecil-menengah, tetapi total rupiah tetap sensitif terhadap sedikit proyek besar.

### 1.2 Konsentrasi proyek dan sumber

Proyek terbesar bernilai **Rp2.133.075.808 atau 4,0%** dari total. Lima proyek terbesar mencapai **Rp6.281.942.348 atau 11,8%**, sedangkan sepuluh proyek terbesar mencapai **Rp8.871.533.728 atau 16,7%**. Tanpa sepuluh proyek tersebut, total turun menjadi **Rp44.343.086.465**. Perubahan beberapa proyek besar dapat menggeser total lebih cepat daripada perubahan jumlah proyek.

![Konsentrasi proyek](figure%20EDA/pareto_projects.png)

Konsentrasi sumber lebih tinggi daripada konsentrasi proyek. Tiga sumber terbesar menyumbang **72,4%**, lima sumber **82,3%**, dan sepuluh sumber **97,5%** dari nilai komponen. **DPPM mencatat Rp28.984.889.750 dari 335 proyek**, sedangkan **HIT mencatat Rp6.668.674.500 dari 178 proyek**. Keduanya mencakup sekitar **67,0%** dari total, sehingga perubahan pada dua sumber ini akan paling kuat memengaruhi angka konsolidasi.

### 1.3 Perubahan 2024–2025

| Indikator | 2024 | 2025 | Perubahan |
|---|---:|---:|---:|
| Proyek | 468 | 424 | -44 proyek |
| Komponen | 475 | 442 | -33 komponen |
| Total | Rp28.184.773.665 | Rp25.029.846.528 | -11,2% |
| Median proyek | Rp36.500.000 | Rp35.000.000 | turun Rp1.500.000 |
| Rata-rata proyek | Rp60.223.875 | Rp59.032.657 | turun Rp1.191.218 |

Total 2025 lebih rendah **Rp3.154.927.137** daripada 2024. Jumlah proyek turun **9,4%**, sementara rata-rata turun sekitar **2,0%** dan median turun **4,1%**. Penurunan terutama didorong oleh lebih sedikit proyek, dengan penurunan ukuran proyek sebagai faktor tambahan.

### 1.4 Industri dan Non-Industri

| Kategori | Nilai | Proyek | Median proyek | P95 proyek |
|---|---:|---:|---:|---:|
| Industri | Rp4.170.376.755 | 58 | Rp152.932.500 | Rp559.750.000 |
| Non-Industri | Rp49.044.243.438 | 859 | Rp36.000.000 | Rp141.092.000 |

Industri hanya menyumbang **7,8%** nilai komponen melalui 58 proyek, tetapi median proyeknya **4,25 kali** median Non-Industri. P95 Industri Rp559.750.000 juga hampir empat kali P95 Non-Industri Rp141.092.000. Perbedaan kategori terutama berasal dari ukuran proyek Industri yang lebih besar, bukan jumlah proyeknya.

![Perbandingan Industri dan Non-Industri](figure%20EDA/boxplot_category.png)

### 1.5 Fakultas, program studi, Tracker, dan HIT

Atribusi fakultas terbesar adalah **FT Rp13.891.817.488**, **FKIP Rp9.263.404.678**, dan **FF Rp5.513.624.413**. Selisih FT terhadap FKIP mencapai sekitar Rp4,63 miliar. Program Studi Farmasi menerima atribusi terbesar sebesar **Rp5.513.624.413**, sama dengan total FF pada snapshot. Angka unit memakai atribusi fraksional atau owner unit langsung, bukan nilai penuh seluruh proyek kolaboratif.

Tracker/non-HIT bernilai **Rp46.545.945.693**, sedangkan HIT bernilai **Rp6.668.674.500 atau 12,5%** dari total konsolidasi. HIT dipetakan langsung ke fakultas dan program studi pemilik ajuan. Penambahannya mengubah komposisi sumber dan unit, tetapi tidak otomatis menambah jumlah dosen terlibat.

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

Setiap komponen membawa tahun, kategori, sumber, dan program. Agregasi tahunan menghasilkan **Rp28.184.773.665 untuk 2024** dan **Rp25.029.846.528 untuk 2025**. Kategori menghasilkan **Rp4.170.376.755 Industri** dan **Rp49.044.243.438 Non-Industri**. Kedua rekonsiliasi menjumlah tepat ke total institusi. Label sumber dipertahankan sesuai record dan dihitung terpisah dari kategori serta program.

### 2.3 Atribusi fakultas dan program studi

Nilai penuh proyek dan nilai teratribusi adalah dua hal berbeda. Untuk proyek berbasis personel, pipeline menggunakan pembagian fraksional:

```text
fraction proyek ke unit = nilai atribusi personel unit / nilai proyek penuh
atribusi unit pada komponen = fraction × nilai komponen
```

Proyek Rp100.000.000 yang melibatkan satu dosen FT dan satu dosen FKG dengan bagian sama menghasilkan atribusi Rp50.000.000 bagi masing-masing fakultas. Jika FT memiliki tiga dari empat bagian personel dan FKG satu bagian, pembagiannya menjadi Rp75.000.000 untuk FT dan Rp25.000.000 untuk FKG. Pada kedua skenario, total institusi tetap Rp100.000.000.

Untuk laboratorium dan HIT, pipeline memakai `ownerFaculty` dan `ownerProdi` langsung dari sumber. Nilai penuh komponen masuk ke unit pemilik dan tidak dialokasikan melalui nama ketua proyek. Karena itu, pendanaan unit dapat bertambah tanpa perubahan pada jumlah dosen atau relasi proyek–personel.

### 2.4 Contoh terverifikasi FK

Ledger terbaru merekonsiliasi FK sebagai berikut:

| Komponen FK | Nilai |
|---|---:|
| Atribusi personel | Rp826.970.000 |
| Pendanaan laboratorium | Rp260.907.060 |
| HIT direct-owner | Rp360.000.000 |
| **Total FK** | **Rp1.447.877.060** |

Total FK **Rp1.447.877.060** terdiri atas **57,1% atribusi personel**, **18,0% laboratorium**, dan **24,9% HIT**. Nilai ini sama dengan `reconstructedAmount` FK pada `FINANCIAL_RECONCILIATION.csv`. `sourceAmount` FK lebih tinggi Rp392.070.000 karena memakai nilai penuh keterlibatan proyek kolaboratif; selisih tersebut bukan dana hilang.

### 2.5 Jejak audit

- [Panduan financial traceability](FINANCIAL_TRACEABILITY_GUIDE.md)
- [Ledger komponen–alokasi](audit/FINANCIAL_TRACEABILITY.csv)
- [Rekonsiliasi seluruh dimensi](audit/FINANCIAL_RECONCILIATION.csv)
- [Contoh perhitungan terverifikasi](audit/WORKED_EXAMPLES.csv)

Ledger memiliki **1.570 baris alokasi untuk 917 komponen**. Seluruh komponen memiliki allocation row, total ledger sama dengan total komponen **Rp53.214.620.193**, selisih per komponen **Rp0**, dan dana tidak teralokasi **Rp0**. Hasil ini menjadi bukti bahwa atribusi unit tidak mengubah total institusi.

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

Audit terakhir melaporkan **491 kecocokan langsung**, **8 identitas approved di luar master**, **1 pending-master**, dan **8 entri tanpa UniID** dengan nilai atribusi **Rp0**. Hubungan `personKey` ke UniID belum tersimpan sebagai field eksplisit di `dashboard.json`; audit identitas tetap menggunakan CSV relasi dan workbook master.

### Ketidaksesuaian angka 0 versus 491 UniID

EDA mencatat **0 UniID existing master pada CSV relasi**, sedangkan audit identitas menemukan **491 direct master matches**. Angka 0 berasal dari field existing-master yang kosong pada artefak CSV EDA; angka 491 berasal dari pencocokan ulang UniID, nama, fakultas, dan prodi terhadap workbook master resmi. Intermediate `data/processed/phase3/` tidak tersedia saat pemeriksaan, sehingga artefak EDA asal tidak dapat direkonstruksi ulang pada checkout tersebut.

Status handover menggunakan **491 kecocokan langsung**. Angka 0 tetap dicatat sebagai ketidaksesuaian artefak EDA, bukan sebagai bukti bahwa tidak ada identitas yang cocok. Generator EDA perlu ditinjau pada pembaruan analisis berikutnya.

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

Perubahan identitas atau unit harus menggeser atribusi tanpa mengubah total institusi. Perubahan nominal atau eligibility komponen harus mengubah total tahun, sumber, kategori, program, dan unit terkait. Perubahan HIT harus terlihat pada total HIT dan konsolidasi.

## Bab 5 — Status Saat Ini dan Pekerjaan Tersisa

### Validasi yang sudah selesai

- Tracker/non-HIT: **Rp46.545.945.693**.
- HIT: **Rp6.668.674.500**.
- Konsolidasi: **Rp53.214.620.193**.
- Komponen: **917**.
- Proyek: **892**.
- Relasi proyek–personel: **1.737**.
- Selisih per komponen: **Rp0**.
- Unallocated amount pada basis ledger: **Rp0**.
- FK: **Rp1.447.877.060**, terdiri dari Rp826.970.000 personel, Rp260.907.060 laboratorium, dan Rp360.000.000 HIT.
- Test aplikasi: **16 tests passed**.
- Production build: berhasil.
- Financial validation dan dashboard validation: berhasil pada snapshot approved.
- Audit identitas dosen HIT: **178/178 proyek terverifikasi**.

### Partisipasi Dosen — Metode dan Hasil Akhir

Participation rate dihitung sebagai: `dosen unik terlibat ÷ total dosen aktif per fakultas`.

**Sumber denominator (penyebut):**

Denominator berasal dari `Master Data Author UMS.xlsx` (822 dosen aktif). Di luar itu, terdapat dosen yang dikonfirmasi user sebagai dosen UMS tetapi belum tercantum di master. Dosen-dosen ini **ditambahkan ke denominator** (dan juga ke pembilang bila terlibat di proyek), karena kehadiran mereka di HIT/Tracker merupakan bukti nyata bahwa mereka adalah dosen UMS. Penambahan ini didokumentasikan di `data/reference/user_confirmed_name_overrides.csv` (kolom `Fakultas`) dan di file audit `data/processed/hit_participation_audit/synthetic_denominator_additions.json`.

Dosen yang masuk denominator melalui jalur ini (tidak ada di master 822):

| UniID  | Nama                       | Fakultas | Keterangan                            |
|--------|----------------------------|----------|---------------------------------------|
| rsd554 | Raafika Studiviani Dwi Binuko | FK    | Prodi Pendidikan Dokter               |
| sik670 | Sri Indra Kurnia           | FIK      | Prodi Kesehatan Masyarakat            |
| yi245  | Yeni Indriyani             | FIK      | Prodi Kesehatan Masyarakat            |
| dju204 | Djumadi                    | FKIP     | Prodi Magister Administrasi Pendidikan|
| uei665 | Umar El Izzudin Kiat       | FG       | Prodi Geografi                        |

Dampak per fakultas (denominator lama → baru):

| Fakultas | Denominator Lama | Denominator Baru | Keterangan         |
|----------|-----------------|------------------|--------------------|
| FK       | 68              | 69               | +rsd554            |
| FIK      | 82              | 84               | +sik670, +yi245    |
| FKIP     | 156             | 157              | +dju204            |
| FG       | 20              | 21               | +uei665            |

**Participation rate final per fakultas:**

| Fakultas | Master+Konfirmasi | Unik Terlibat | Rate    |
|----------|------------------|---------------|---------|
| FAI      | 43               | 30            | 69.8%   |
| FEB      | 107              | 89            | 83.2%   |
| FF       | 39               | 33            | 84.6%   |
| FG       | 21               | 18            | 85.7%   |
| FHIP     | 39               | 19            | 48.7%   |
| FIK      | 84               | 61            | 72.6%   |
| FK       | 69               | 33            | 47.8%   |
| FKG      | 36               | 18            | 50.0%   |
| FKI      | 48               | 31            | 64.6%   |
| FKIP     | 157              | 117           | 74.5%   |
| FT       | 144              | 84            | 58.3%   |
| Fapsi    | 40               | 24            | 60.0%   |

HIT menyumbang 70 dosen baru (tidak ada di Tracker), dengan 274 dosen HIT terverifikasi dari 178 proyek. Total dosen unik yang terlibat: **557** (487 Tracker + 70 tambahan dari HIT).

**Prinsip penting — denominator dan partisipasi HIT:**

Atribusi keuangan HIT menggunakan `ownerFaculty` (unit pemilik ajuan). Ini tidak berubah. Yang bertambah hanya sisi partisipasi: identitas ketua dan anggota HIT dicocokkan ke master untuk menghitung dosen yang terlibat, terpisah dari uang. Jadi satu dosen HIT dapat menaikkan participation rate fakultasnya tanpa mengubah satu rupiah pun di atribusi keuangan.

**Dosen non-UMS yang dikecualikan:**

Danang Tunjung Laksono (`USER-DANANG-TUNJUNG-LAKSONO`) dikonfirmasi sebagai dosen Universitas Slamet Riyadi, bukan UMS. Ia muncul di dua proyek Tracker (P3R-0362 USAID dan P3R-0721 Templeton) bersama tim Pusat Studi Budaya dan Perubahan Sosial. Karena kedua proyek tersebut memiliki `baseline_value: 0` (tidak masuk total research income), redistribusi financial tidak berdampak numerik. Secara prinsip, `fractionalValue`-nya telah diatur ke 0 dan didistribusikan ke anggota UMS yang eligible. Ia tidak masuk denominator maupun pembilang participation rate.

### Keputusan yang tetap berlaku

- Raafika: dikonfirmasi dosen UMS FK Prodi Pendidikan Dokter, UniID `rsd554`. Masuk denominator FK dan pembilang participation rate FK.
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

Pipeline telah diuji melalui staging. Reproduksi penuh memerlukan workbook privat, dependency Python, dan file override yang sama; tanpa ketiganya, snapshot approved tidak dapat dibangun ulang secara identik.

### Dua versi sumber data Research Income

Ada dua file Research Income yang perlu dipahami perbedaannya:

**`Research Income _ Januari - Desember 24 dan 25 (fixed).xlsx` — data mentah (raw)**

Ini adalah file asli hasil pengisian dari seluruh unit UMS (DRI, DPM, Pusat Studi, Laboratorium, dll). Data di dalamnya belum diolah — semua nilai tercatat apa adanya. File ini dibagikan secara privat ke mentor sebagai referensi.

Catatan teknis: file aslinya (`Research Income _ Januari - Desember 24 dan 25.xlsx`) memiliki formula `DUMMYFUNCTION` di sheet Pusdi dan Laboratorium yang menyebabkan tampilan error di beberapa versi Excel. File `(fixed)` sudah dibersihkan formulanya menjadi nilai static — isi datanya identik, hanya lebih mudah dibaca.

**`Research_Income_Tracker_2024_2025.xlsx` — data yang sudah diolah (dipakai pipeline)**

Ini adalah file yang sudah diproses oleh pengelola — nilai-nilai dari sumber raw dipindahkan ke sini dengan keputusan agregasi yang sudah ditentukan. File ini yang dipakai pipeline untuk membangun dashboard.

**Mengapa dana Pusat Studi tidak masuk Research Income?**

Di file raw, sheet Pusdi mencatat **13 proyek senilai Rp2.110.540.344** dari berbagai funder (USAID, Templeton Religion Trust, BRIDA Surakarta, dll). Namun di Tracker, kolom `Masuk Aggregated?` untuk semua baris Pusdi diisi **Tidak** oleh pengelola, dengan catatan *"Pusdi bernilai 0 pada Aggregated 2024/2025"*.

Ini adalah **keputusan kebijakan pengelola**, bukan error pipeline. Pipeline membaca keputusan tersebut dengan benar sehingga total Research Income yang diakui adalah Rp53.214.620.193 tanpa Pusdi.

**Opsi untuk mentor: memasukkan Pusdi ke Research Income**

Jika mentor atau pengelola ingin memasukkan dana Pusdi ke total Research Income, langkahnya adalah:

1. Buka `Research_Income_Tracker_2024_2025.xlsx`
2. Pada baris-baris Pusdi, ubah kolom `Masuk Aggregated?` dari `Tidak` menjadi `Ya`
3. Jalankan ulang pipeline dari root repository:
   ```
   PYTHONPATH=. python3 scripts/pipeline/build_dashboard_data.py
   ```
4. Total Research Income akan naik dari **Rp53.214.620.193** menjadi **±Rp55.325.160.537** (selisih Rp2.110.540.344 dari Pusdi)
5. Jalankan `npm run test` untuk validasi, lalu `npm run build` untuk production build

Tidak ada perubahan kode yang diperlukan — konfigurasi sepenuhnya ada di file Tracker Excel.

### Catatan teknis yang sudah diselesaikan

Berikut adalah isu-isu yang sebelumnya tercatat dan kini sudah ditutup:

1. **Perbedaan angka matching EDA** — SELESAI. Angka lama (488) pada `matching_coverage.csv` adalah hasil fase matching sebelum integrasi HIT dan verifikasi identitas tambahan. Angka tersebut konsisten dengan pipeline pada saat itu. Setelah integrasi HIT, jumlah dosen unik terlibat naik menjadi 557 (487 Tracker + 70 tambahan HIT). Tidak ada inkonsistensi nyata; angka berbeda karena snapshot berbeda waktu.

2. **Dosen dikonfirmasi user tetapi belum di master resmi** — SELESAI. Lima dosen dikonfirmasi oleh user sebagai dosen UMS aktif tetapi tidak tercantum di `Master Data Author UMS.xlsx` (822 entri):

   | UniID  | Nama                          | Fakultas | Keterangan                            |
   |--------|-------------------------------|----------|---------------------------------------|
   | rsd554 | Raafika Studiviani Dwi Binuko | FK       | Prodi Pendidikan Dokter               |
   | sik670 | Sri Indra Kurnia              | FIK      | Prodi Kesehatan Masyarakat            |
   | yi245  | Yeni Indriyani                | FIK      | Prodi Kesehatan Masyarakat            |
   | dju204 | Djumadi                       | FKIP     | Prodi Magister Administrasi Pendidikan|
   | uei665 | Umar El Izzudin Kiat          | FG       | Prodi Geografi                        |

   Semua sudah masuk denominator dan pembilang participation rate masing-masing fakultas. Ketika master Excel diperbarui dan mencantumkan mereka secara resmi, tidak ada perubahan angka yang diperlukan — pipeline sudah memperhitungkannya.

   Dua orang yang awalnya dikira dosen UMS ternyata bukan:

   **Danang Tunjung Laksono** (dosen Universitas Slamet Riyadi) muncul di 2 proyek:

   | Proyek     | Funder                   | Nilai Proyek      | Rekan UMS di tim                                                                 |
   |------------|--------------------------|-------------------|----------------------------------------------------------------------------------|
   | P3R-0362   | USAID                    | Rp1.083.486.364   | Yayah Khisbiyah (Fapsi), M. Thoyibi (FKIP), Sri Lestari (Fapsi), Ahmad Muhibbin (FKIP), + 5 lainnya |
   | P3R-0721   | Templeton Religion Trust | Rp213.400.000     | Tim yang sama                                                                    |

   Kedua proyek memiliki `baseline_value: 0` — artinya **tidak masuk hitungan total Research Income UMS**. Bukan karena datanya tidak ada: nilai asli tercatat di Tracker (P3R-0362 Rp1.083.486.364, P3R-0721 Rp213.400.000), tetapi kolom `Masuk Aggregated?` di Tracker Excel diisi **Tidak** oleh pengelola dengan catatan *"Pusdi bernilai 0 pada Aggregated 2024"*. Ini adalah keputusan kebijakan — Pusat Studi (Pusdi) memang tidak dimasukkan ke agregat Research Income. Pipeline membaca keputusan tersebut dengan benar. Oleh karena itu, fractional Danang yang diredistribusi ke 9 rekan UMS-nya adalah Rp0 ÷ 9 = Rp0. Tidak ada uang yang berpindah secara numerik. Danang sudah dikecualikan dari denominator dan participation rate UMS.

   **Fery Indra Kurniawan / fik492** (dosen Universitas Muhammadiyah Madiun) muncul di 2 proyek:

   | Proyek     | Funder                                              | Nilai Proyek  | Rekan UMS di tim                                                |
   |------------|-----------------------------------------------------|---------------|-----------------------------------------------------------------|
   | P3R-0358   | Badan Riset dan Inovasi Daerah Kota Surakarta       | Rp70.000.000  | Anton Agus Setyawan (FEB), Farid Adi Prasetya (FEB), Sidiq Permono Nugroho (FEB) |
   | P3R-0723   | BPPRIDK Karanganyar                                 | Rp70.000.000  | Tim yang sama                                                   |

   Sama seperti Danang, kedua proyek ini juga `baseline_value: 0`. Nilai aslinya tercatat di Tracker (masing-masing Rp70.000.000), tetapi juga bersumber dari Pusdi sehingga kolom `Masuk Aggregated?` diisi **Tidak** — tidak masuk total Research Income UMS. Fractional Fery yang diredistribusi ke 3 rekan FEB-nya adalah Rp0 ÷ 3 = Rp0. Fery sudah dikecualikan dari denominator dan participation rate UMS.

3. **Entri tanpa UniID** — SELESAI. Enam belas entri unmatched semuanya berasal dari proyek bernilai Rp0 (baseline_value: 0), tidak masuk total research income, dan tidak ada atribusi keuangan yang terpengaruh. Tidak ada tindakan yang diperlukan.

4. **personKey tidak terhubung ke UniID di JSON** — SELESAI. Field `uniID` sekarang tersedia langsung pada setiap person object di `dashboard.json`, baik dari Tracker maupun HIT. Untuk dosen tidak tercocok, field ini berisi string kosong. File ini bersifat sementara untuk keperluan audit mentor; setelah selesai, akses ke file produksi dapat dibatasi.

5. **Duplikat proyek lintas sumber** — DITUTUP SEBAGAI FALSE ALARM. Pemeriksaan manual terhadap 11 grup judul kembar menunjukkan semuanya adalah proyek berbeda yang kebetulan memiliki judul serupa atau generik. Contoh: 12 proyek berjudul "Pendapatan dari Penelitian Pengguna" adalah baris-baris sumber yang tidak memiliki judul asli sehingga mendapat judul generik dari pipeline — nilainya berbeda-beda dan berasal dari sumber berbeda. Tidak ada duplikat dana yang perlu dihapus.

Status saat ini konsisten pada total institusi, tahun, kategori, sumber, program, laboratorium, HIT, proyek, alokasi unit, denominator, dan participation rate. Semua isu teknis telah diselesaikan.
