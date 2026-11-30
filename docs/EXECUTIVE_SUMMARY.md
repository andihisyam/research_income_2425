# Ringkasan Eksekutif — Deep Dive EDA

Snapshot 2024–2025 berisi 892 proyek teridentifikasi, 917 komponen, dan total Rp53.214.620.193. Tracker/non-HIT Rp46.545.945.693 dan HIT Rp6.668.674.500 direkonsiliasi tepat ke total konsolidasi.

## Temuan distribusi

- Median proyek Rp35.930.000, sedangkan maksimum Rp2.133.075.808; skewness 11.34 dan Gini 0.56 menunjukkan ketimpangan tinggi.
- Top 5 proyek menyumbang 11.8% dan Top 10 16.7%.
- Top 10 sumber menyumbang 97.5% dari komponen.
- Penghapusan Top 1/5/10 menghasilkan skenario sensitivitas, tetapi tidak menggantikan total resmi.

## Perubahan tahun

Total 2025 -11.2% dibanding 2024. EDA memisahkan perubahan jumlah proyek, ukuran median/rata-rata, komposisi kategori, dan sumber; perubahan tidak dijelaskan hanya dengan headline total.

## Unit dan personel

Fakultas/prodi menggunakan atribusi fraksional atau owner unit langsung. Ini bukan ranking mutu akademik. Terdapat 491 identitas yang cocok dengan master, 8 approved di luar master, 1 pending-master, dan 8 entri tanpa UniID dengan nilai atribusi Rp0.

## Perhatian mentor

- Pastikan workbook privat dan override identitas tersedia di `data/raw/` dan `data/reference/` saat migrasi.
- Selesaikan kebijakan personKey–UniID agar audit downstream tidak hanya bergantung pada CSV relasi.
- Pertahankan exception Raafika dan jangan memasukkannya ke populasi 822 UniID resmi sebelum master diperbarui.
- Gunakan grafik di `docs/figure EDA/` untuk membaca outlier, konsentrasi, dan pergeseran distribusi, bukan hanya KPI total.
