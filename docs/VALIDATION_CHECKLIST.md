# Checklist Validasi Sebelum Publikasi

## Data dan rekonsiliasi

- [ ] `npm run data:refresh-all -- --input-dir data/raw --reference-dir data/reference` berhasil.
- [ ] `npm run data:validate` berhasil.
- [ ] Tracker/non-HIT = Rp46.545.945.693, jika sumber yang sama digunakan.
- [ ] HIT = Rp6.668.674.500, jika sumber yang sama digunakan.
- [ ] Dashboard = Rp53.214.620.193.
- [ ] Total tahunan menjumlah tepat ke total dashboard.
- [ ] Industri + Non-Industri (+ unclassified bila ada) menjumlah tepat.

## Identitas

- [ ] UniID unik tidak terduplikasi.
- [ ] Nama, fakultas, dan prodi dibandingkan langsung dengan master.
- [ ] Siti Zulaekah tetap `sz102`.
- [ ] Raafika tetap `APPROVED_PENDING_MASTER`, `rsd554`, FK, Kedokteran sampai master resmi diperbarui.
- [ ] Raafika masuk denominator dan pembilang partisipasi FK melalui konfirmasi pengelola, tetapi tetap dibedakan dari populasi master resmi.
- [ ] Pembaruan master tidak menggandakan identitas yang sebelumnya masuk melalui konfirmasi pengelola.
- [ ] Entitas mahasiswa/eksternal tanpa UniID tidak dihitung sebagai dosen.

## Struktur dan atribusi

- [ ] `projectId` dan `componentId` unik.
- [ ] Semua komponen memiliki proyek.
- [ ] Nilai penuh proyek tidak dijumlahkan per personel.
- [ ] Atribusi fraksional dan owner unit dipisahkan.
- [ ] Laboratorium memiliki owner fakultas/prodi.
- [ ] HIT memiliki owner fakultas/prodi.

## Aplikasi

- [ ] `npm test` berhasil.
- [ ] `npm run build` berhasil.
- [ ] Overview, detail fakultas, filter, grafik, dan modal dibuka di browser.
- [ ] Grafik/modal menggunakan snapshot yang sama.
- [ ] Tidak ada error fetch pada `public/data/dashboard.json`.
