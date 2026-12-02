# Register Keputusan Audit

Dokumen ini merangkum keputusan yang memengaruhi interpretasi, identitas, atribusi unit, atau cakupan Research Income. Mentor dapat mengaudit keputusan final dan dampaknya tanpa membuka file override teknis. File override tetap dipertahankan oleh operator untuk reproduksi pipeline.

| Kasus | Keputusan final | Dasar audit | Dampak |
|---|---|---|---|
| Pusat Studi | Sebanyak 13 proyek senilai Rp2.110.540.344 tetap tercatat, tetapi tidak masuk agregat karena kolom `Masuk Aggregated?` ditetapkan `Tidak` oleh pengelola Tracker. | Tracker dan catatan kebijakan pengelola. | Total resmi tetap Rp53.214.620.193. |
| Raafika Studiviani Dwi Binuko | Dikonfirmasi sebagai dosen UMS, FK, Program Studi Kedokteran, dengan UniID `rsd554`; status identitas tetap dibedakan dari master resmi sampai master diperbarui. | Konfirmasi pengelola dan dua relasi proyek. | Rp15.000.000 tetap masuk atribusi FK/Kedokteran; masuk penghitungan partisipasi berdasarkan konfirmasi. |
| Siti Zulaekah | Menggunakan UniID `sz102`. | Verifikasi identitas. | Mencegah identitas ganda atau atribusi ke personel yang salah. |
| Sri Indra Kurnia | Dikonfirmasi sebagai dosen UMS FIK dengan UniID `sik670`. | Konfirmasi pengelola. | Masuk denominator dan partisipasi FIK. |
| Yeni Indriyani | Dikonfirmasi sebagai dosen UMS FIK dengan UniID `yi245`. | Konfirmasi pengelola. | Masuk denominator dan partisipasi FIK. |
| Djumadi | Dikonfirmasi sebagai dosen UMS FKIP dengan UniID `dju204`. | Konfirmasi pengelola. | Masuk denominator dan partisipasi FKIP. |
| Umar El Izzudin Kiat | Dikonfirmasi sebagai dosen UMS FG dengan UniID `uei665`. | Konfirmasi pengelola. | Masuk denominator dan partisipasi FG. |
| Danang Tunjung Laksono | Dikonfirmasi bukan dosen UMS dan dikeluarkan dari denominator serta pembilang partisipasi UMS. | Institusi asal Universitas Slamet Riyadi dan konteks proyek Pusdi. | Tidak memengaruhi total karena proyek terkait tidak masuk agregat Research Income. |
| Fery Indra Kurniawan | Dikonfirmasi bukan dosen UMS dan dikeluarkan dari denominator serta pembilang partisipasi UMS. | Institusi asal Universitas Muhammadiyah Madiun dan konteks proyek Pusdi. | Tidak memengaruhi total karena proyek terkait tidak masuk agregat Research Income. |
| Proyek kolaboratif | Nilai penuh proyek dihitung satu kali pada tingkat institusi; fakultas/prodi menerima atribusi fraksional. | Rekonsiliasi komponen dan ledger alokasi. | Mencegah penggandaan total antarunit. |
| Laboratorium | Pendapatan dialokasikan langsung kepada fakultas/prodi pemilik unit. | Unit pemilik pada sumber dan crosswalk yang disetujui. | Menambah pendapatan unit tanpa otomatis menambah dosen terlibat. |
| HIT | Dana Disetujui dari record yang lolos tahun dan status masuk sebagai Non-Industri serta dialokasikan ke unit pemilik ajuan. | Sheet `1_Ajuan` dan aturan status/periode. | Menambah Rp6.668.674.500 ke total konsolidasi. |
| Judul proyek serupa | Judul yang sama atau generik tidak otomatis dianggap duplikat; pemeriksaan mempertahankan record yang memiliki sumber, nilai, atau konteks berbeda. | Pemeriksaan kelompok judul dan komponen sumber. | Tidak ada dana yang dihapus tanpa bukti duplikasi. |

## Tindakan bila keputusan berubah

- Perubahan kebijakan Pusdi dilakukan pada kolom `Masuk Aggregated?`, kemudian seluruh validasi dan rekonsiliasi dijalankan ulang.
- Perubahan identitas atau unit diperbarui pada sumber resmi atau keputusan yang disetujui; perubahan tersebut tidak boleh mengubah total institusi jika nominal pendanaan tetap.
- Perubahan nominal, status HIT, kategori, atau sumber dana harus terlihat pada dimensi terkait dan direkonsiliasi kembali ke total institusi.