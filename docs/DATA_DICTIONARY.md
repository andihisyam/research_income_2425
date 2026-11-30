# Kamus Data

## Sumber

| File/sumber | Isi dan fungsi |
|---|---|
| `Research_Income_Tracker_2024_2025.xlsx` | Tracker pendanaan penelitian 2024–2025. |
| `Master Data Author UMS.xlsx` | Master resmi UniID, nama, fakultas, prodi, dan atribut author. |
| `Data HIT.xlsx` / `data mybima.xlsx` | Ajuan HIT; pipeline memakai sheet `1_Ajuan` pada `data mybima.xlsx`. |
| `data/processed/phase3/` | Komponen, proyek, relasi, dan QA hasil transformasi yang dibuat pipeline terintegrasi. |

## Level komponen (`components`)

Satu baris adalah satu komponen pendanaan, bukan selalu satu proyek.

| Field | Sumber/makna |
|---|---|
| `componentId` | ID unik komponen. |
| `projectId` | Penghubung ke proyek. |
| `year`, `month` | Tahun/bulan sumber. |
| `category` | `Industri`, `Non-Industri`, atau `Belum diklasifikasi`. |
| `value` | Nilai `Jumlah Dana (IDR)`; komponen dihitung satu kali. |
| `sourceRaw`, `sourceStandard`, `sourceNote` | Label sumber dan catatan provenance. |
| `program` | Skema/program pendanaan. |
| `manager` | Unit pengelola. |
| `subject` | Bidang THE. |
| `sourceCell` | Jejak lokasi sumber. |

## Level proyek (`projects`)

`projectId` dibentuk secara konservatif oleh pipeline. `value` adalah jumlah komponen proyek, bukan jumlah nilai per-personel. `componentCount` menunjukkan banyaknya komponen. `faculties`/`prodis` adalah unit terkait; `ownerFaculty`/`ownerProdi` dipakai untuk pendapatan unit langsung seperti laboratorium dan HIT.

## Level relasi proyek–personel (`people`)

Satu objek adalah satu hubungan personel–proyek. `name`, `faculty`, `prodi`, `matchStatus`, `matched`, dan `fractionalValue` berasal dari keluaran matching. `personKey` adalah kunci tampilan/agregasi yang dibuat pipeline, bukan pengganti bukti UniID. Validasi UniID harus merujuk CSV relasi dan master resmi.

## Tiga nilai yang tidak boleh dicampur

1. **Total institusi:** komponen baseline dihitung sekali.
2. **Nilai proyek penuh:** konteks keterlibatan; dapat muncul pada beberapa unit/personel.
3. **Atribusi fraksional:** bagian komponen yang dialokasikan ke relasi personel; bukan pembayaran nyata.

## Hitungan

- Dosen unik: distinct UniID master.
- Relasi: setiap baris hubungan proyek–personel.
- Proyek unik: distinct `projectId`.
- Pending-master: dilaporkan terpisah dari populasi master resmi.
