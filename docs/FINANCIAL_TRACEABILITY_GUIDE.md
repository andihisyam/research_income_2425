# Panduan Audit Financial Traceability

## Output audit

Ledger publik yang tidak memuat nama dosen atau UniID berada di:

- `docs/audit/FINANCIAL_TRACEABILITY.csv`
- `docs/audit/FINANCIAL_RECONCILIATION.csv`
- `docs/audit/WORKED_EXAMPLES.csv`
- `docs/audit/traceability_summary.json`

Ledger dibuat satu baris per hubungan komponen–alokasi. Satu `componentId` dapat muncul beberapa kali jika komponen dibagi ke beberapa unit. Karena itu, jangan menjumlahkan baris ledger tanpa mengelompokkan kembali berdasarkan dimensi atau `componentId`.

## Cara membuat ulang

Setelah pipeline staging selesai:

```bash
npm run data:audit-financial
```

Untuk menjaga data pribadi, ledger hanya memuat source workbook/sheet/row, component ID, project ID, unit, fraction, nominal, dan status. Nama dosen dan UniID tidak ditulis.

## Invariant akuntansi

Pada snapshot approved:

- Komponen: 917.
- Baris ledger: 1.570.
- Setiap 917 komponen memiliki allocation rows.
- Selisih alokasi per komponen: Rp0.
- Total komponen: Rp53.214.620.193.
- Total ledger: Rp53.214.620.193.
- Unallocated amount: Rp0 pada ledger allocation basis.
- HIT: Rp6.668.674.500.
- Raafika pending-master: Rp15.000.000.

## Cara membaca rekonsiliasi

Institution, year, category, source, program, HIT, laboratory, dan project memiliki source amount yang dapat direkonstruksi langsung dari komponen.

Faculty dan study program mempunyai dua makna berbeda:

- `sourceAmount`: full-counted unit involvement. Proyek kolaboratif dapat muncul pada lebih dari satu unit.
- `reconstructedAmount`: atribusi fraksional/owner-unit yang benar-benar dipakai dashboard.

Selisih pada faculty/prodi bukan selisih institusi. Selisih tersebut adalah konsekuensi expected dari membandingkan full-counted involvement dengan fractional attribution. Total institusi tetap hanya dihitung satu kali.

## Contoh penting

Lihat `WORKED_EXAMPLES.csv`. Contoh yang dicakup:

- proyek multi-personel;
- laboratorium dengan owner unit langsung;
- proyek HIT dengan owner unit langsung;
- Raafika pada FK/Kedokteran.

Untuk Raafika, ledger menunjukkan total atribusi FK/Kedokteran Rp15.000.000. Statusnya tetap `APPROVED_PENDING_MASTER`; nominal tersebut tidak menjadikan `Rsd554` bagian dari populasi UniID master atau denominator participation rate.

## Koreksi data

Jika nominal sumber salah:

1. koreksi workbook sumber;
2. jalankan pipeline staging;
3. jalankan validasi input, master reconciliation, integrity, dan historical regression;
4. regenerasi ledger;
5. bandingkan `FINANCIAL_RECONCILIATION.csv` sebelum promosi;
6. promosi hanya snapshot staging yang telah diperiksa.

Jika unit atau identitas berubah, periksa perubahan faculty/prodi dan pastikan total komponen tetap sama kecuali memang nilai sumber berubah.
