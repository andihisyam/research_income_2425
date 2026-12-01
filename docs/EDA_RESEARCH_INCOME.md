# EDA Research Income UMS 2024–2025

Snapshot mencatat **Rp53.214.620.193** dari **892 proyek** dan **917 komponen pendanaan**. Analisis proyek digunakan untuk membaca distribusi nilai, analisis komponen untuk rekonsiliasi keuangan, dan relasi proyek–personel untuk mengukur keterlibatan serta atribusi unit. Ketiga level tidak dijumlahkan secara silang.

## 1. Struktur dataset dan kualitas data

| Level | Baris | Identifier utama | Catatan |
|---|---:|---|---|
| Components | 917 | `componentId` | satu komponen pendanaan |
| Projects | 892 | `projectId` | proyek teridentifikasi |
| People relations | 1,279 | `projectId` + person key | hubungan proyek–personel |

Seluruh `projectId` dan `componentId` unik, dan semua 917 komponen terhubung ke proyek. Struktur ini memungkinkan total institusi dihitung satu kali pada level komponen, sedangkan 892 proyek digunakan untuk membaca ukuran dan konsentrasi portofolio.

Pada level proyek, `subject`, `program`, `faculties`, dan `prodis` terisi untuk seluruh 892 proyek. Field `people` kosong pada **202 proyek atau 22,6%**. Artefak yang tersedia tidak memisahkan seluruh penyebab kekosongan tersebut, tetapi nilai pendanaan proyek tetap tercatat dan masuk agregasi sesuai basis komponennya.

![Kelengkapan field](figure%20EDA/missingness_projects.png)

Rata-rata proyek memiliki **1,03 komponen** dan **1,43 relasi personel**. Sebanyak **354 proyek atau 39,7%** melibatkan lebih dari satu personel, dan **76 proyek** melibatkan lebih dari satu fakultas. Skala kolaborasi ini menjelaskan mengapa nilai penuh proyek dan atribusi per unit harus dipisahkan.

CSV relasi yang dipakai EDA mencatat **0 UniID** pada field existing-master, tetapi audit ulang langsung terhadap workbook master menghasilkan **491 kecocokan**, **8 identitas approved di luar master**, **1 pending-master**, dan **8 entri tanpa UniID dengan atribusi Rp0**. Angka 0 berasal dari field artefak yang tidak terisi dan tidak digunakan sebagai hasil matching handover; status yang dipakai adalah hasil audit ulang 491 kecocokan langsung.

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

Median pendanaan proyek sebesar **Rp35.930.000**, sedangkan rata-ratanya **Rp59.657.646** dan nilai maksimum **Rp2.133.075.808**. P75 berada di Rp49.921.250, tetapi P99 sudah mencapai Rp459.932.804. Selisih tersebut menunjukkan bahwa sebagian kecil proyek bernilai tinggi menaikkan rata-rata; median lebih mewakili proyek tipikal.

![Histogram](figure%20EDA/funding_histogram.png)
![Histogram log](figure%20EDA/funding_histogram_log.png)
![ECDF](figure%20EDA/ecdf_projects.png)
![Kelas ukuran](figure%20EDA/funding_size_bands.png)

Sebanyak **156 proyek** berada di atas batas outlier Tukey. Portofolio tetap didominasi proyek Rp10–50 juta, yaitu **339 proyek pada Rp10–25 juta** dan **315 proyek pada Rp25–50 juta**. Hanya **23 proyek** bernilai di atas Rp250 juta dan **2 proyek** mencapai sedikitnya Rp1 miliar. Jumlah proyek besar kecil, tetapi pengaruhnya terhadap total rupiah cukup kuat.

### 2.2 Komponen pendanaan

Pada level komponen, median sebesar **Rp35.500.000**, rata-rata **Rp58.031.211**, P95 **Rp140.784.000**, dan maksimum **Rp2.133.075.808**. Nilainya dekat dengan distribusi proyek karena rata-rata hanya 1,03 komponen per proyek, tetapi statistik komponen digunakan untuk rekonsiliasi dan tidak menggantikan statistik proyek.

![Distribusi komponen Tracker vs HIT](figure%20EDA/tracker_hit_distribution.png)

## 3. Konsentrasi dan sensitivitas outlier

| Kelompok | Nilai | Pangsa total |
|---|---:|---:|
| Top 1 proyek | Rp2.133.075.808 | 4.0% |
| Top 5 proyek | Rp6.281.942.348 | 11.8% |
| Top 10 proyek | Rp8.871.533.728 | 16.7% |
| Top 20 proyek | Rp12.624.905.141 | 23.7% |

Sepuluh proyek terbesar menyumbang **Rp8.871.533.728 atau 16,7%** dari total, sedangkan 20 proyek terbesar mencapai **23,7%**. Konsentrasi ini berarti perubahan beberapa proyek besar dapat menggeser total tahunan meskipun jumlah proyek relatif stabil.

![Pareto](figure%20EDA/pareto_projects.png)

### Sensitivitas, bukan baseline resmi

| Skenario | Jumlah proyek | Total | Rata-rata proyek |
|---|---:|---:|---:|
| Baseline | 892 | Rp53.214.620.193 | Rp59.657.646 |
| Tanpa Top 1 | 891 | Rp51.081.544.385 | Rp57.330.577 |
| Tanpa Top 5 | 887 | Rp46.932.677.845 | Rp52.911.700 |
| Tanpa Top 10 | 882 | Rp44.343.086.465 | Rp50.275.608 |

Tanpa proyek terbesar, total turun **Rp2.133.075.808** menjadi Rp51.081.544.385. Tanpa sepuluh proyek terbesar, total menjadi Rp44.343.086.465 dan rata-rata proyek turun dari Rp59.657.646 menjadi Rp50.275.608. Skenario ini menunjukkan sensitivitas portofolio terhadap proyek besar; total resmi tetap **Rp53.214.620.193**.

Konsentrasi sumber lebih tinggi daripada konsentrasi proyek. Tiga sumber terbesar menyumbang **72,4%**, lima sumber **82,3%**, dan sepuluh sumber **97,5%** dari nilai komponen. Perubahan pada sedikit sumber utama karena itu menjadi penggerak utama perubahan total.

## 4. Perubahan 2024–2025

| Tahun | Proyek | Komponen | Total | Median proyek | Rata-rata proyek |
|---|---:|---:|---:|---:|---:|
| 2024 | 468 | 475 | Rp28.184.773.665 | Rp36.500.000 | Rp60.223.875 |
| 2025 | 424 | 442 | Rp25.029.846.528 | Rp35.000.000 | Rp59.032.657 |

Total 2025 turun **Rp3.154.927.137 atau 11,2%** dibanding 2024. Jumlah proyek turun **44 proyek atau 9,4%**, sedangkan rata-rata proyek turun sekitar **2,0%** dan median turun **4,1%**. Penurunan volume proyek menjadi faktor utama, sementara penurunan ukuran proyek memperkuat penurunan total.

Analisis sensitivitas tanpa proyek terbesar tersedia pada skrip EDA untuk menguji apakah arah perubahan tahunan tetap sama setelah pengaruh outlier dikurangi. Angka baseline pada tabel tetap menjadi nilai resmi.

## 5. Industri vs Non-Industri

| Kategori | Nilai | Proyek | Komponen | Median proyek | P95 proyek |
|---|---:|---:|---:|---:|---:|
| Industri | Rp4.170.376.755 | 58 | 58 | Rp152.932.500 | Rp559.750.000 |
| Non-Industri | Rp49.044.243.438 | 859 | 859 | Rp36.000.000 | Rp141.092.000 |

Industri menyumbang **Rp4.170.376.755 atau 7,8%** dari total melalui **58 proyek**, sedangkan Non-Industri menyumbang Rp49.044.243.438 melalui 859 proyek. Median proyek Industri **Rp152.932.500**, sekitar **4,25 kali** median Non-Industri Rp36.000.000; P95 Industri juga hampir empat kali lebih tinggi. Perbedaan kategori terutama berasal dari ukuran proyek Industri yang lebih besar, bukan volumenya.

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

DPPM mencatat pendanaan terbesar sebesar **Rp28.984.889.750 dari 335 proyek**, sedangkan HIT menyumbang **Rp6.668.674.500 dari 178 proyek**. Keduanya mencakup sekitar **67,0%** dari total Research Income. LPDP hanya memiliki 2 proyek tetapi mencapai Rp2.883.866.540, sedangkan Risetmu mencatat 187 proyek dengan Rp2.797.500.000. Perbandingan ini menunjukkan dua pola berbeda: sumber bernilai besar karena volume proyek dan sumber bernilai besar karena ukuran proyek.

Label sumber dipertahankan sesuai provenance pada record. Kategori Industri/Non-Industri dan program tetap dihitung sebagai dimensi terpisah.

## 7. Fakultas dan program studi

Atribusi fakultas dan program studi menggunakan dua basis: `fractionalValue` untuk proyek berbasis personel, serta owner unit langsung untuk laboratorium dan HIT. Nilai unit karena itu menunjukkan bagian pendanaan yang dialokasikan, bukan penjumlahan penuh semua proyek yang melibatkan unit.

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

FT menerima atribusi terbesar sebesar **Rp13.891.817.488**, sekitar Rp4,63 miliar di atas FKIP **Rp9.263.404.678**. FF berada di posisi ketiga dengan **Rp5.513.624.413**. Median fakultas sebesar Rp3.783.914.695 dan Gini 0,41 menunjukkan pendanaan terkonsentrasi pada beberapa unit, tetapi tidak setajam konsentrasi pada level proyek.

Program Studi Farmasi menerima atribusi terbesar sebesar **Rp5.513.624.413**, sama dengan total atribusi FF pada snapshot. Kesamaan nominal tersebut tercatat pada agregat, tetapi artefak EDA ini tidak digunakan untuk menyimpulkan struktur relasi di bawahnya. Untuk program kolaboratif, nilai penuh keterlibatan dapat lebih besar daripada atribusi karena dashboard hanya mengambil bagian unit yang bersangkutan.

## 8. Personel dan kolaborasi

Snapshot memuat **487 person key matched unik** dan **1.279 relasi proyek–personel**. Median relasi adalah satu personel per proyek, dengan maksimum 12. Sebanyak 354 proyek memiliki lebih dari satu personel dan 76 proyek melibatkan lebih dari satu fakultas, sehingga atribusi fraksional diperlukan untuk menjaga total institusi tetap satu kali.

- Proyek dengan lebih dari satu personel: 354.
- Proyek dengan lebih dari satu fakultas pada relasi: 76.
- `APPROVED_PENDING_MASTER`: 2 relasi pada dashboard, seluruhnya Raafika, nilai Rp15.000.000.

Dua relasi `APPROVED_PENDING_MASTER` seluruhnya terkait Raafika dan membawa atribusi Rp15.000.000. Nilai tersebut masuk FK/Kedokteran, tetapi belum menaikkan jumlah UniID resmi.

## 9. Tracker, HIT, dan konsolidasi

| Dataset | Nilai | Karakter |
|---|---:|---|
| Tracker/non-HIT | Rp46.545.945.693 | komponen tracker yang masuk agregasi |
| HIT | Rp6.668.674.500 | ajuan internal dengan owner unit |
| Konsolidasi | Rp53.214.620.193 | gabungan keduanya |

HIT menyumbang **12,5%** dari total konsolidasi. Karena seluruh nilai HIT dialokasikan langsung ke owner unit, penambahannya mengubah distribusi sumber, fakultas, dan program studi tanpa otomatis menambah relasi dosen.

## 10. Rekonsiliasi dan kesimpulan

Tracker **Rp46.545.945.693** ditambah HIT **Rp6.668.674.500** menghasilkan tepat **Rp53.214.620.193**. Total tahunan, kategori, sumber, program, proyek, laboratorium, dan HIT seluruhnya direkonsiliasi tanpa selisih. Analisis ini tidak mengubah snapshot produksi.

Data menunjukkan tiga penggerak utama. Pertama, penurunan 2025 terutama berasal dari berkurangnya jumlah proyek. Kedua, nilai total sensitif terhadap proyek besar dan sumber utama karena sepuluh proyek mencakup 16,7% total dan sepuluh sumber mencakup 97,5%. Ketiga, perbandingan fakultas dan program studi harus memakai atribusi, bukan nilai penuh proyek kolaboratif, agar total institusi tidak dihitung berulang.
