# Panduan Audit Financial Traceability

## Hasil rekonsiliasi snapshot

Ledger menghubungkan **917 komponen pendanaan** dengan **1.570 baris alokasi**. Seluruh komponen memiliki alokasi, total ledger sama dengan total dashboard **Rp53.214.620.193**, selisih per komponen **Rp0**, dan nilai yang tidak teralokasi **Rp0**.

| Pemeriksaan | Hasil |
|---|---:|
| Komponen | 917 |
| Baris alokasi | 1.570 |
| Komponen tanpa allocation row | 0 |
| Total komponen | Rp53.214.620.193 |
| Total ledger | Rp53.214.620.193 |
| Selisih alokasi per komponen | Rp0 |
| Dana tidak teralokasi | Rp0 |
| HIT | Rp6.668.674.500 |
| Atribusi Raafika pending-master | Rp15.000.000 |

Hasil tersebut membuktikan bahwa pembagian ke fakultas, program studi, laboratorium, HIT, dan personel tidak menambah atau mengurangi total institusi.

## Artefak audit

- [`FINANCIAL_TRACEABILITY.csv`](audit/FINANCIAL_TRACEABILITY.csv) memuat satu baris untuk setiap hubungan komponen–alokasi.
- [`FINANCIAL_RECONCILIATION.csv`](audit/FINANCIAL_RECONCILIATION.csv) membandingkan angka sumber dan hasil rekonstruksi per dimensi.
- [`WORKED_EXAMPLES.csv`](audit/WORKED_EXAMPLES.csv) menyimpan contoh proyek personel, laboratorium, HIT, dan pending-master.
- [`traceability_summary.json`](audit/traceability_summary.json) merangkum invariant akuntansi utama.

Ledger tidak memuat nama dosen atau UniID. Kolom yang dipertahankan mencakup workbook, sheet, baris sumber, `componentId`, `projectId`, unit, fraksi, nominal, status, dan alasan jika alokasi tidak tersedia.

## Cara menelusuri angka dashboard

Untuk menelusuri satu nilai:

1. pilih dimensi dan nilai pada `FINANCIAL_RECONCILIATION.csv`, misalnya tahun 2025, sumber DPPM, atau fakultas FK;
2. filter `FINANCIAL_TRACEABILITY.csv` pada dimensi atau unit yang sama;
3. kelompokkan baris berdasarkan `componentId` agar satu komponen yang dibagi ke beberapa unit tidak dihitung dua kali;
4. gunakan `sourceWorkbook`, `sourceSheet`, dan `sourceRow` untuk kembali ke record sumber;
5. cocokkan jumlah hasil filter dengan `reconstructedAmount` pada tabel rekonsiliasi.

Satu `componentId` dapat muncul lebih dari satu kali karena alokasi fraksional. Penjumlahan seluruh baris tanpa mempertimbangkan dimensi dapat menghasilkan interpretasi yang salah meskipun total ledger institusi tetap benar.

## Makna `sourceAmount` dan `reconstructedAmount`

Untuk institusi, tahun, kategori, sumber, program, HIT, laboratorium, dan proyek, kedua nilai direkonstruksi langsung dari komponen dan harus sama. Snapshot saat ini menunjukkan selisih Rp0 pada seluruh dimensi tersebut.

Untuk fakultas dan program studi, kedua kolom menjawab pertanyaan berbeda:

- `sourceAmount` adalah nilai penuh proyek yang melibatkan unit;
- `reconstructedAmount` adalah atribusi fraksional personel ditambah pendapatan milik unit secara langsung.

Contoh FK menunjukkan perbedaannya. `sourceAmount` FK sebesar **Rp1.839.947.060**, sedangkan `reconstructedAmount` yang digunakan dashboard sebesar **Rp1.447.877.060**. Selisih **Rp392.070.000** berasal dari proyek kolaboratif yang nilai penuhnya muncul sebagai keterlibatan FK, tetapi hanya bagian FK yang masuk atribusi dashboard. Selisih ini bukan dana hilang dan tidak memengaruhi total institusi.

## Pola alokasi yang diverifikasi

### Proyek berbasis personel

Komponen `C-0245` pada proyek `P3R-0048` bernilai **Rp10.000.000** dan memiliki dua alokasi masing-masing **Rp5.000.000**. Total kedua alokasi tetap Rp10.000.000. Contoh ini menunjukkan pembagian fraksional tanpa penggandaan nilai proyek.

### Laboratorium

Komponen laboratorium `C-0352` pada proyek `P3R-0345` bernilai **Rp547.500**. Seluruh nilai dialokasikan langsung ke FT/Program Studi Arsitektur sebagai unit pemilik.

### HIT

Komponen `HIT-4093.0-DANA` bernilai **Rp38.424.500**. Seluruh nilai dialokasikan ke FIK/Program Studi Ilmu Gizi sesuai owner unit pada ajuan.

### Pending-master

Dua relasi Raafika pada `P3R-0015` dan `P3R-0114` menghasilkan atribusi total **Rp15.000.000** ke FK/Kedokteran. Status `APPROVED_PENDING_MASTER` mempertahankan nilai tersebut pada unit. UniID `rsd554` belum tercantum pada master resmi, tetapi sudah masuk denominator dan pembilang partisipasi FK melalui konfirmasi pengelola.

## Koreksi data dan dampaknya

| Perubahan | Sumber yang diperbarui | Dampak yang diharapkan |
|---|---|---|
| Nominal proyek/komponen | `Research_Income_Tracker_2024_2025.xlsx` | Total institusi, tahun, sumber, kategori, program, proyek, dan unit terkait berubah. |
| Status atau `Dana Disetujui` HIT | `data mybima.xlsx`, sheet `1_Ajuan` | Total HIT, konsolidasi, dan owner unit berubah. |
| Fakultas/prodi dosen | `Master Data Author UMS.xlsx` dan workbook matching bila relevan | Atribusi unit berubah; total institusi tetap jika nominal komponen tidak berubah. |
| Nama atau UniID | Master resmi atau override yang disetujui | Relasi personel dan atribusi unit dapat berpindah; nominal sumber tetap. |
| Owner laboratorium | Workbook sumber laboratorium | Atribusi berpindah antarunit; total institusi tetap. |
| Kategori atau sumber | Record komponen pada Tracker | Distribusi kategori/sumber berubah; total tetap jika nominal sama. |

Setelah koreksi, jalankan staging dan audit sebelum promosi:

```bash
npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference
npm run data:validate
npm run data:audit-financial
```

Bandingkan `FINANCIAL_RECONCILIATION.csv` sebelum dan sesudah perubahan. Promosi hanya dilakukan jika total dan perubahan dimensi sesuai dengan jenis koreksi. Perubahan identitas atau unit tidak boleh mengubah total institusi; perubahan nominal atau eligibility komponen harus mengubah total yang relevan.
