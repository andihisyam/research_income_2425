# Metodologi Penghitungan

## Prinsip dasar

Pendanaan institusi dihitung dari komponen pendanaan satu kali. Tabel personel hanya digunakan untuk atribusi unit dan analisis keterlibatan, bukan untuk menjumlahkan ulang total institusi.

## Atribusi personel fraksional

Jika sebuah proyek bernilai Rp100 juta memiliki dua dosen internal dengan bagian yang sama, masing-masing menerima atribusi statistik Rp50 juta. Total institusi tetap Rp100 juta, bukan Rp200 juta.

Pipeline menyimpan `fractionalValue` pada relasi dosen–proyek. Frontend menghitung `unitShare` dari jumlah atribusi personel yang sesuai dibagi nilai proyek, lalu mengalikan share tersebut ke setiap komponen proyek.

## Kepemilikan langsung

Jika proyek memiliki `ownerFaculty` atau `ownerProdi`, `unitShare` menggunakan pemilik tersebut secara langsung. Ini dipakai untuk pendapatan laboratorium dan proyek HIT yang unitnya tercatat pada sumber. Nilainya tidak dialokasikan melalui nama ketua proyek.

## HIT

`build_data.py` membaca sheet `1_Ajuan` dari `data mybima.xlsx`, memilih tahun 2024–2025 dan status `Disetujui`, `Laporan`, `Monev`, `Revisi Laporan`, atau `Selesai`. Nilai yang dipakai adalah `Dana Disetujui`. HIT dimasukkan sebagai `program: HIT`, kategori `Non-Industri`, dan owner fakultas/prodi dari ajuan.

Kontribusi HIT saat ini Rp6.668.674.500. Integrasi ini menjelaskan selisih antara tracker Rp46.545.945.693 dan dashboard Rp53.214.620.193.

## Identitas

Matching dilakukan oleh `scripts/pipeline/phase3_revision.py` dari workbook matching dan override historis. Snapshot memakai nama, fakultas, prodi, dan status hasil relasi tersebut. Pipeline juga membandingkan UniID, nama, fakultas, dan prodi langsung dengan sheet `Master Data Author UMS` sebelum matching.

Raafika memiliki status `APPROVED_PENDING_MASTER`, pending UniID `Rsd554`, FK, dan Kedokteran. Nilai Rp15 juta boleh masuk atribusi unit yang sudah dikonfirmasi, tetapi tidak dihitung sebagai UniID master atau denominator participation rate.

## Filter dan dashboard

`baseMatch` memfilter tahun, kategori, sumber, program, dan bidang. `unitShare` kemudian menerapkan filter fakultas/prodi. `filteredValue` digunakan KPI, `groupWeighted` digunakan ranking sumber/program, dan `annualBreakdown` digunakan grafik tahunan. Modal membangun daftar proyek dari predicate yang sama agar nominal rincian mengikuti grafik.

## Pembulatan

Atribusi disimpan dengan presisi penuh. Pembulatan digunakan saat tampilan nominal atau laporan, bukan saat membentuk total sumber.