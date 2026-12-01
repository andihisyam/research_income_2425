# Ringkasan Eksekutif Research Income 2024–2025

Research Income UMS pada snapshot 2024–2025 mencapai **Rp53.214.620.193** dari **892 proyek** dan **917 komponen pendanaan**. Nilai tersebut terdiri atas **Rp46.545.945.693 dari Tracker/non-HIT** dan **Rp6.668.674.500 dari HIT**. Kedua sumber direkonsiliasi tanpa selisih terhadap total dashboard.

## Temuan utama

Pendanaan 2025 sebesar **Rp25.029.846.528**, turun **Rp3.154.927.137 atau 11,2%** dari **Rp28.184.773.665** pada 2024. Jumlah proyek turun dari **468 menjadi 424 (-9,4%)**, sedangkan rata-rata nilai proyek turun sekitar **2,0%** dari Rp60.223.875 menjadi Rp59.032.657. Penurunan total terutama berasal dari berkurangnya proyek, disertai pelemahan ukuran proyek.

Portofolio didominasi proyek kecil-menengah. Median proyek sebesar **Rp35.930.000**, jauh di bawah rata-rata **Rp59.657.646**, sementara proyek terbesar mencapai **Rp2.133.075.808**. Sebanyak **654 dari 892 proyek** berada pada rentang Rp10–50 juta. Pada saat yang sama, sepuluh proyek terbesar menyumbang **Rp8.871.533.728 atau 16,7%** dari total. Total pendanaan karena itu lebih mudah berubah akibat proyek bernilai besar daripada angka median proyek.

Pendanaan juga terkonsentrasi pada sedikit sumber. **DPPM mencatat Rp28.984.889.750 dari 335 proyek**, sedangkan **HIT mencatat Rp6.668.674.500 dari 178 proyek**. Keduanya menyumbang sekitar **67,0%** dari total Research Income. Sepuluh sumber terbesar secara keseluruhan mencakup **97,5%** nilai komponen, sehingga perubahan pada sumber utama akan lebih menentukan total daripada penambahan sumber kecil.

Kategori Industri bernilai **Rp4.170.376.755 atau 7,8%** dari total, jauh di bawah Non-Industri sebesar **Rp49.044.243.438**. Namun, median proyek Industri mencapai **Rp152.932.500**, sekitar **4,25 kali** median Non-Industri sebesar Rp36.000.000. Portofolio Industri kecil dalam jumlah proyek, tetapi ukuran proyeknya lebih besar.

Pada tingkat fakultas, atribusi terbesar berada di **FT Rp13.891.817.488**, **FKIP Rp9.263.404.678**, dan **FF Rp5.513.624.413**. Angka unit menggunakan atribusi fraksional untuk proyek berbasis personel dan nilai penuh untuk laboratorium atau HIT yang memiliki pemilik unit langsung. Nilai proyek kolaboratif tetap dihitung satu kali pada total institusi.

## Akuntabilitas keuangan

Ledger audit memuat **1.570 baris alokasi untuk 917 komponen**. Seluruh komponen memiliki baris alokasi, total ledger sama dengan total institusi **Rp53.214.620.193**, selisih per komponen **Rp0**, dan dana yang tidak teralokasi **Rp0**. Setiap angka dapat ditelusuri melalui `FINANCIAL_TRACEABILITY.csv`, `FINANCIAL_RECONCILIATION.csv`, dan `WORKED_EXAMPLES.csv`.

Sebagai contoh, total FK sebesar **Rp1.447.877.060** terbentuk dari **Rp826.970.000 atribusi proyek berbasis personel**, **Rp260.907.060 pendapatan laboratorium**, dan **Rp360.000.000 HIT**. Komposisi tersebut menjelaskan angka dashboard tanpa menggunakan nilai penuh seluruh proyek yang melibatkan FK.

## Hal yang masih memerlukan perhatian

Audit identitas menghasilkan **491 kecocokan langsung dengan master**, **8 identitas yang disetujui di luar master**, **1 pending-master**, dan **8 entri tanpa UniID dengan atribusi Rp0**. Artefak EDA lama mencatat 0 existing-master karena field sumbernya tidak terisi; angka itu tidak sebanding dengan audit ulang langsung dan tidak digunakan sebagai status handover.

Raafika tetap berstatus `APPROVED_PENDING_MASTER` dengan atribusi **Rp15.000.000** ke FK/Kedokteran. Nilainya masuk atribusi unit, tetapi belum menambah populasi UniID resmi atau denominator keterlibatan. Status ini harus dipertahankan sampai workbook master diperbarui dan dampaknya diuji.
