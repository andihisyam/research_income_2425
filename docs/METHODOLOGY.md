# Metodologi Penghitungan Research Income

Nama field dan fungsi sistem dicantumkan agar perhitungan dapat ditelusuri ke pipeline. Mentor tidak perlu mengubahnya. Contohnya, `componentId` adalah kode unik komponen pendanaan, `projectId` adalah kode penghubung komponen ke proyek, `fractionalValue` adalah bagian nilai yang dialokasikan kepada personel, dan `unitShare` adalah proporsi yang dialokasikan kepada fakultas atau program studi.

## Basis penghitungan institusi

Total Research Income dihitung dari **917 komponen pendanaan**, masing-masing satu kali. Hasilnya adalah **Rp53.214.620.193**, terdiri atas **Rp46.545.945.693 dari Tracker/non-HIT** dan **Rp6.668.674.500 dari HIT**.

```text
Total institusi = Σ nilai componentId yang eligible
Total institusi = Rp46.545.945.693 + Rp6.668.674.500
                  = Rp53.214.620.193
```

Total institusi dihitung dengan menjumlahkan nilai setiap komponen pendanaan satu kali. `projectId` hanya menandai komponen yang berasal dari proyek yang sama; total proyek tidak ditambahkan lagi setelah seluruh komponennya dihitung. Contohnya, proyek dengan komponen Rp40 juta dan Rp60 juta menyumbang Rp100 juta ke total institusi. Tabel relasi personel juga tidak menambah total tersebut; tabel itu hanya membagi Rp100 juta ke fakultas, program studi, dan personel terkait.

## Atribusi proyek berbasis personel

Setiap relasi dosen–proyek menyimpan `fractionalValue`. Atribusi unit dihitung dari porsi seluruh personel internal unit tersebut terhadap nilai proyek penuh, kemudian diterapkan ke setiap komponen proyek.

```text
unitShare = Σ fractionalValue personel unit / nilai penuh proyek
atribusi unit pada komponen = unitShare × nilai komponen
```

Proyek Rp100 juta yang melibatkan satu dosen FT dan satu dosen FKG dengan bagian sama menghasilkan atribusi Rp50 juta bagi masing-masing fakultas. Jika FT memiliki tiga dari empat bagian personel dan FKG satu bagian, atribusinya menjadi Rp75 juta untuk FT dan Rp25 juta untuk FKG. Pada kedua contoh, total institusi tetap Rp100 juta.

Metode ini membedakan dua ukuran:

- nilai penuh proyek menunjukkan besarnya proyek yang melibatkan suatu unit;
- nilai teratribusi menunjukkan bagian proyek yang dialokasikan secara statistik kepada unit.

Dashboard menggunakan nilai teratribusi untuk KPI fakultas dan program studi. Nilai penuh proyek kolaboratif tidak dijumlahkan pada setiap unit karena cara itu akan menggandakan total institusi.

## Pendapatan dengan pemilik unit langsung

Pendapatan laboratorium dan HIT menggunakan `ownerFaculty` dan `ownerProdi` dari sumber. Seluruh nilai komponen dialokasikan ke unit tersebut tanpa melalui pembagian personel.

Perbedaan basis ini terlihat pada FK. Total FK **Rp1.447.877.060** terdiri atas:

| Basis atribusi | Nilai |
|---|---:|
| Proyek berbasis personel | Rp826.970.000 |
| Laboratorium | Rp260.907.060 |
| HIT | Rp360.000.000 |
| **Total FK** | **Rp1.447.877.060** |

Pendapatan laboratorium dan HIT dapat menaikkan total unit tanpa menaikkan jumlah dosen yang terlibat. Karena itu, total pendanaan unit dan tingkat partisipasi dosen tidak menggunakan denominator yang sama.

## Konsolidasi HIT

Data HIT berasal dari sheet `1_Ajuan` pada `data mybima.xlsx`. Pipeline memilih periode 2024–2025, status `Disetujui`, `Laporan`, `Monev`, `Revisi Laporan`, atau `Selesai`, serta memakai `Dana Disetujui` sebagai nominal. Record yang lolos dicatat sebagai program HIT, kategori Non-Industri, dan dialokasikan langsung ke fakultas/program studi pemilik ajuan.

HIT menyumbang **Rp6.668.674.500 atau 12,5%** dari total konsolidasi. Nilai tersebut menambah Tracker/non-HIT **Rp46.545.945.693** menjadi **Rp53.214.620.193**; HIT bukan pengganti atau koreksi terhadap nilai Tracker.

## Kategori, tahun, sumber, dan program

Setiap komponen membawa tahun, kategori, sumber, dan program. Penjumlahan kategori menghasilkan **Rp4.170.376.755 Industri** dan **Rp49.044.243.438 Non-Industri**, tepat sama dengan total institusi. Penjumlahan tahun menghasilkan **Rp28.184.773.665 untuk 2024** dan **Rp25.029.846.528 untuk 2025**, juga tanpa selisih.

Label sumber digunakan sesuai catatan provenance pada data. Label tersebut tidak ditukar dengan kategori atau program. Koreksi label sumber dapat mengubah distribusi analitis tanpa mengubah total institusi selama nominal komponen tetap sama.

## Identitas dan pengecualian

Pipeline mencocokkan UniID, nama, fakultas, dan program studi terhadap `Master Data Author UMS`, lalu menerapkan workbook matching dan override historis yang sudah disetujui. UniID menjadi kunci identitas; nama saja tidak cukup untuk mengubah atribusi.

Raafika berstatus `APPROVED_PENDING_MASTER` dengan UniID terkonfirmasi `rsd554`, FK, dan Kedokteran. Atribusi **Rp15.000.000** masuk ke unit yang telah dikonfirmasi. Ia belum termasuk populasi master resmi, tetapi sudah masuk denominator dan pembilang partisipasi FK melalui daftar konfirmasi pengelola yang diaudit terpisah.

## Penggunaan angka di dashboard

Pemilihan record berdasarkan tahun, kategori, sumber, program, dan bidang dilakukan oleh fungsi `baseMatch`. Proporsi fakultas atau program studi diterapkan melalui `unitShare`. Nilai KPI dibentuk oleh `filteredValue`, distribusi sumber/program oleh `groupWeighted`, dan grafik tahunan oleh `annualBreakdown`. Nama fungsi dicantumkan untuk penelusuran teknis; prinsip auditnya adalah rincian proyek dan agregat memakai aturan filter serta atribusi yang sama.

## Presisi dan pembulatan

Pipeline mempertahankan presisi penuh pada alokasi fraksional. Pembulatan hanya diterapkan pada tampilan dan laporan. Ledger membuktikan bahwa total 1.570 baris alokasi tetap sama dengan total 917 komponen, dengan selisih per komponen Rp0 dan dana tidak teralokasi Rp0.
