# Keterbatasan yang Diketahui

- Dashboard adalah snapshot statis, bukan data waktu nyata.
- `projectId` adalah pengelompokan konservatif; deduplikasi universal lintas sumber belum dibuktikan.
- Atribusi fakultas/prodi adalah atribusi statistik, bukan pembayaran atau kontribusi aktual dosen.
- Nilai penuh proyek kolaboratif dapat terlihat pada konteks proyek; jangan menjumlahkannya sebagai pendanaan tiap personel.
- Laboratorium dan HIT dipetakan langsung melalui unit pemilik sehingga tidak otomatis menambah dosen terlibat.
- DPPM adalah label sumber tercatat; dashboard tidak menyimpulkan pemberi dana akhir.
- Raafika masih `APPROVED_PENDING_MASTER`; nilai Rp15 juta masuk atribusi unit yang dikonfirmasi tetapi tidak masuk populasi UniID resmi.
- Audit master menemukan 491 identitas cocok langsung, 8 identitas approved di luar master, 1 pending-master, dan 8 entri tanpa UniID yang belum dapat dipastikan sebagai dosen. Nilai atribusi kelompok terakhir Rp0 pada snapshot.
- `personKey` adalah kunci internal/tampilan yang dibuat pipeline. Hubungan setiap `personKey` ke UniID resmi belum menjadi field eksplisit di `dashboard.json`; validasi UniID harus memakai CSV relasi dan workbook master.
- Workbook sumber dan override identitas tetap disediakan secara lokal karena privasi; pipeline terintegrasi tidak membutuhkan folder eksternal historis.
- Snapshot produksi tidak boleh diubah hanya untuk membuat angka terlihat sama; setiap perbedaan harus ditelusuri ke komponen, proyek, dan relasi sumber.
