<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { rpFull } from "../lib/data";

interface AnnualBaseline {
  year: number;
  industry: number;
  nonIndustry: number;
  total: number;
  unclassified?: number;
}

interface Metadata {
  refreshDate: string;
  sources: string[];
  baseline: AnnualBaseline[];
  coverage: {
    matchedFraction: number;
    approvedPendingMaster?: number;
    unallocatedFraction: number;
    withoutInternalNames: number;
  };
  limitations: string[];
}

const meta = ref<Metadata | null>(null);
const error = ref("");
onMounted(async () => {
  try {
    const response = await fetch("./data/metadata.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    meta.value = await response.json();
  } catch {
    error.value = "Metadata belum dapat dimuat. Silakan muat ulang halaman.";
  }
});
const combinedTotal = computed(() =>
  meta.value?.baseline.reduce((sum, year) => sum + year.total, 0) || 0,
);
const coverageTotal = computed(() =>
  meta.value
    ? meta.value.coverage.matchedFraction +
      (meta.value.coverage.approvedPendingMaster || 0) +
      meta.value.coverage.unallocatedFraction +
      meta.value.coverage.withoutInternalNames
    : 0,
);
const matchedRate = computed(() =>
  coverageTotal.value && meta.value
    ? (meta.value.coverage.matchedFraction / coverageTotal.value) * 100
    : 0,
);
const pct = (value: number) =>
  `${value.toLocaleString("id-ID", { maximumFractionDigits: 1 })}%`;
</script>
<template>
  <div v-if="error" class="loading">{{ error }}</div>
  <div v-else-if="!meta" class="loading">Memuat informasi data…</div>
  <div v-else class="metadata">
    <section class="hero">
      <div>
        <span class="eyebrow">TENTANG DATA DASHBOARD</span>
        <h1>Panduan memahami angka dashboard</h1>
        <p>
          Definisi indikator, metode penghitungan, asal data, dan batasan
          interpretasi pendanaan penelitian UMS 2024–2025.
        </p>
      </div>
    </section>

    <div class="meta-grid">
      <article class="card wide">
        <h2>1. Penjelasan Indikator</h2>
        <div class="metadata-table-wrap">
          <table class="metadata-table">
            <thead>
              <tr>
                <th>Indikator</th>
                <th>Yang dihitung</th>
                <th>Satuan dan cara membaca</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><b>Total Pendapatan Penelitian</b></td>
                <td>
                  Jumlah seluruh nilai pendanaan yang memenuhi cakupan dashboard.
                  Data tracker dihitung dari komponen yang dinyatakan masuk
                  agregasi, sedangkan HIT dihitung dari dana yang disetujui.
                </td>
                <td>Rupiah. Setiap komponen pendanaan dihitung satu kali.</td>
              </tr>
              <tr>
                <td><b>Pendanaan dari Industri</b></td>
                <td>
                  Komponen yang pada sumber diklasifikasikan sebagai Industri.
                </td>
                <td>Rupiah dan persentase terhadap total yang relevan.</td>
              </tr>
              <tr>
                <td><b>Pendapatan Non-Industri</b></td>
                <td>
                  Komponen Non-Industri dari tracker serta seluruh hibah internal
                  HIT.
                </td>
                <td>Rupiah. HIT diperlakukan sebagai pendanaan Non-Industri.</td>
              </tr>
              <tr>
                <td><b>Jumlah Proyek Teridentifikasi</b></td>
                <td>
                  Banyaknya proyek berbeda yang mempunyai sedikitnya satu
                  komponen sesuai filter aktif.
                </td>
                <td>
                  Jumlah proyek, bukan nilai fraksional. Proyek lintas fakultas
                  dapat muncul pada lebih dari satu halaman fakultas.
                </td>
              </tr>
              <tr>
                <td><b>Dosen yang Terlibat dan Tingkat Keterlibatan Dosen</b></td>
                <td>
                  Dosen yang terlibat adalah jumlah dosen unik yang terhubung
                  ke proyek fakultas. Tingkat keterlibatan dosen membandingkan
                  jumlah tersebut dengan jumlah dosen pada daftar fakultas.
                </td>
                <td>
                  Jumlah orang dan persentase. Angka ini menunjukkan cakupan
                  keterlibatan pada data proyek yang tersedia.
                </td>
              </tr>
              <tr>
                <td><b>Sumber dan Program/Skema</b></td>
                <td>
                  Pendanaan dikelompokkan menurut label sumber atau program yang
                  tercatat pada data.
                </td>
                <td>
                  Rupiah. Klik batang membuka rincian; penyaringan dilakukan
                  melalui pilihan filter di bagian atas dashboard.
                </td>
              </tr>
              <tr>
                <td><b>Nilai pada Rincian Proyek</b></td>
                <td>
                  Nilai penuh proyek pada daftar umum. Pada modal sumber, tahun,
                  kategori, fakultas, atau prodi, nominal mengikuti bagian yang
                  sesuai dengan lingkup modal tersebut.
                </td>
                <td>
                  Rupiah. Satu proyek dapat terdiri dari beberapa sumber atau
                  kategori pendanaan.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </article>

      <article class="card wide">
        <h2>2. Cara Penghitungan Pendanaan</h2>
        <div class="method-grid">
          <section>
            <h3>Institusi</h3>
            <p>
              Total institusi berasal dari penjumlahan komponen pendanaan, bukan
              dari penjumlahan nilai per dosen atau per fakultas. Cara ini
              mencegah satu proyek dihitung berulang karena melibatkan beberapa
              personel.
            </p>
          </section>
          <section>
            <h3>Fakultas dan Program Studi</h3>
            <p>
              Proyek yang mempunyai personel internal dibagi secara proporsional
              kepada personel yang terhubung, kemudian dijumlahkan menurut
              fakultas dan program studi. Pembagian ini adalah atribusi statistik,
              bukan pembayaran kepada personel.
            </p>
          </section>
          <section>
            <h3>Laboratorium dan HIT</h3>
            <p>
              Pendapatan laboratorium dipetakan langsung ke program studi/unit
              pemilik. HIT dipetakan langsung ke fakultas dan program studi yang
              tercatat pada ajuan, tanpa dibagi melalui nama ketua.
            </p>
          </section>
          <section>
            <h3>Contoh sederhana</h3>
            <p>
              Proyek Rp100 juta dengan dua personel internal yang mendapat bagian
              sama akan memberi atribusi Rp50 juta pada unit masing-masing. Total
              institusi tetap Rp100 juta, bukan Rp200 juta.
            </p>
          </section>
        </div>
        <p class="notice">
          Jumlah proyek antarhalaman fakultas tidak boleh dijumlahkan untuk
          memperoleh jumlah proyek institusi, karena proyek kolaboratif dapat
          tercatat pada setiap fakultas yang terlibat.
        </p>
      </article>

      <article class="card wide">
        <h2>3. Ringkasan Pendanaan per Tahun</h2>
        <div class="metadata-table-wrap annual-metadata-table">
          <table class="metadata-table">
            <thead>
              <tr>
                <th>Tahun</th>
                <th>Industri</th>
                <th>Non-Industri</th>
                <th>Total</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="x in meta.baseline" :key="x.year">
                <td>{{ x.year }}</td>
                <td>{{ rpFull(x.industry) }}</td>
                <td>{{ rpFull(x.nonIndustry) }}</td>
                <td><b>{{ rpFull(x.total) }}</b></td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="notice">
          Total pendanaan 2024–2025: <b>{{ rpFull(combinedTotal) }}</b>. Tahun
          HIT mengikuti tahun pada tanggal ajuan. Nilai HIT menggunakan dana
          disetujui dan hanya mencakup status Disetujui, Monev, Laporan, Revisi
          Laporan, dan Selesai.
        </p>
      </article>

      <article class="card">
        <h2>4. Asal Data</h2>
        <ul class="source-list">
          <li>
            <b>Tracker pendapatan penelitian 2024–2025</b><br />
            Sumber komponen pendanaan, kategori, program, dan pengelola proyek.
          </li>
          <li>
            <b>Data MyBIMA/HIT</b><br />
            Sumber hibah internal, status ajuan, fakultas, program studi, dan
            dana disetujui.
          </li>
          <li>
            <b>Data daftar dosen</b><br />
            Dasar jumlah dosen fakultas yang digunakan untuk menghitung tingkat
            keterlibatan dosen.
          </li>
          <li>
            <b>Hasil integrasi dan pemeriksaan kualitas data</b><br />
            Digunakan untuk menghubungkan proyek, personel, fakultas, dan program
            studi tanpa menampilkan identitas internal pada halaman ini.
          </li>
        </ul>
        <p><b>Periode dashboard:</b> 2024–2025</p>
        <p>
          <b>Pembaruan snapshot:</b>
          {{ new Date(meta.refreshDate).toLocaleString("id-ID") }}
        </p>
      </article>

      <article class="card">
        <h2>Kelengkapan Pencocokan</h2>
        <p>
          Angka berikut hanya menjelaskan cakupan tracker utama sebelum
          penambahan HIT. HIT dan pendapatan laboratorium tertentu menggunakan
          pemetaan langsung ke unit, bukan pencocokan personel.
        </p>
        <dl class="definitions compact-definitions">
          <div>
            <dt>Nilai tracker utama</dt>
            <dd>{{ rpFull(coverageTotal) }}</dd>
          </div>
          <div>
            <dt>Terhubung ke personel</dt>
            <dd>
              {{ rpFull(meta.coverage.matchedFraction) }}
              ({{ pct(matchedRate) }})
            </dd>
          </div>
          <div v-if="meta.coverage.approvedPendingMaster">
            <dt>Disetujui, menunggu master</dt>
            <dd>{{ rpFull(meta.coverage.approvedPendingMaster) }}</dd>
          </div>
          <div>
            <dt>Belum teralokasi</dt>
            <dd>{{ rpFull(meta.coverage.unallocatedFraction) }}</dd>
          </div>
          <div>
            <dt>Tanpa nama internal</dt>
            <dd>{{ rpFull(meta.coverage.withoutInternalNames) }}</dd>
          </div>
        </dl>
        <p>
          Pada snapshot ini, nilai tanpa nama internal pada cakupan tracker utama
          berasal dari pendapatan laboratorium dan tetap dipetakan melalui unit
          pemilik.
        </p>
      </article>

      <article class="card wide">
        <h2>5. Hal yang Perlu Diperhatikan</h2>
        <div class="attention-grid">
          <ul>
            <li>
              Dashboard adalah snapshot statis. Perubahan pada sumber baru
              terlihat setelah data dibangun dan diterbitkan kembali.
            </li>
            <li>
              “Proyek teridentifikasi” menggunakan pengelompokan konservatif;
              angka tersebut bukan klaim bahwa seluruh duplikasi lintas sumber
              telah dihapus secara universal.
            </li>
            <li>
              Proyek multikomponen dapat memiliki lebih dari satu sumber atau
              kategori. Nilai pada modal mengikuti komponen yang sesuai, sedangkan
              daftar proyek umum menampilkan nilai proyek secara keseluruhan.
            </li>
            <li>
              DPPM adalah label yang tercatat pada sumber dan tidak selalu dapat
              ditafsirkan sebagai pemberi dana akhir.
            </li>
            <li>
              Grafik distribusi fakultas pada overview menampilkan maksimal 12
              fakultas dengan nilai terbesar pada lingkup filter aktif.
            </li>
          </ul>
          <ul>
            <li>
              Detail fakultas menggunakan seluruh snapshot fakultas dan tidak
              meneruskan pilihan filter dari halaman overview.
            </li>
            <li>
              HIT dan laboratorium yang dipetakan langsung ke unit menambah
              pendanaan, tetapi tidak otomatis menambah jumlah personel terlibat
              atau participation rate.
            </li>
          </ul>
        </div>
      </article>
    </div>
  </div>
</template>
