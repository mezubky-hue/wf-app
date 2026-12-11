---
slug: catatan-belanja
diperiksa: 2026-12-08
---
# Stack

## Fakta
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| cf-signup | Cloudflare: akun Free dibuat dengan email dan kata sandi (prosedur; tidak ada pernyataan eksplisit soal kartu atau HP) | kartu=tidak;hp=tidak | https://developers.cloudflare.com/fundamentals/account/create-account/ | 2026-12-08 |
| cf-workers-req-day | Workers Free: requests per hari | 100000 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-workers-cpu-ms | Workers Free: CPU time per HTTP request (ms) | 10 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-d1-read-day | D1 Free: rows read per hari | 5000000 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-write-day | D1 Free: rows written per hari | 100000 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-db-mb | D1 Free: ukuran maksimum satu database (MB); halaman Limits, berbeda dari total penyimpanan 5 GB di halaman harga | 500 | https://developers.cloudflare.com/d1/platform/limits/ | 2026-12-08 |
| cf-d1-queries-invoc | D1 Free: query per invokasi Worker (db.batch dihitung satu) | 50 | https://developers.cloudflare.com/d1/platform/limits/ | 2026-12-08 |
| cf-workers-paid | Workers Paid: minimum USD per bulan; pindah paket adalah tindakan eksplisit | 5 | https://developers.cloudflare.com/workers/platform/pricing/ | 2026-12-07 |
| cf-workers-overage | Perilaku saat batas Free terlewati untuk Workers tidak dirinci di halaman harga | belum-dirinci | https://developers.cloudflare.com/workers/platform/pricing/ | 2026-12-07 |

## Kebutuhan
| Lapisan | Perlu | Dasar |
|---|---|---|
| frontend | ya | lingkup:L1 |
| runtime | ya | operator: runtime Cloudflare Workers ditetapkan operator |
| data | ya | operator: data Cloudflare D1 ditetapkan operator |
| cache | tidak | beban kecil sehingga tidak perlu lapisan cache |
| storage | tidak | tidak ada berkas unggahan pengguna |
| auth | tidak | lingkup:L3 |
| queue | tidak | tidak ada pekerjaan latar belakang |
| realtime | tidak | lingkup:L4 |
| ci-cd | ya | operator: deploy lewat Wrangler ditetapkan operator |
| observabilitas | tidak | dasbor penyedia cukup untuk enam pengguna |

## Komponen
| Lapisan | Komponen | Peran | Paket | Fakta | Kendali biaya | USD/bln |
|---|---|---|---|---|---|---|
| frontend | Aset statis Cloudflare Workers | Menyajikan HTML, JS, dan CSS | gratis | cf-signup, cf-workers-req-day | tanpa-kartu | 0 |
| runtime | Cloudflare Workers | API daftar belanja | gratis | cf-signup, cf-workers-req-day, cf-workers-cpu-ms | tanpa-kartu | 0 |
| data | Cloudflare D1 | Menyimpan item belanja | gratis | cf-signup, cf-d1-read-day, cf-d1-write-day, cf-d1-db-mb, cf-d1-queries-invoc | tanpa-kartu | 0 |
| ci-cd | Wrangler CLI | Deploy dan migrasi dari terminal | mandiri | - | tidak-berlaku | 0 |

## Kapasitas
| Metrik | Puncak | Batas | Satuan | Fakta |
|---|---|---|---|---|
| Permintaan Worker per hari | 2000 | 100000 | permintaan/hari | cf-workers-req-day |
| CPU per permintaan | 3 | 10 | ms | cf-workers-cpu-ms |
| Baris dibaca D1 per hari | 40000 | 5000000 | baris/hari | cf-d1-read-day |
| Baris ditulis D1 per hari | 200 | 100000 | baris/hari | cf-d1-write-day |
| Ukuran database D1 | 50 | 500 | MB | cf-d1-db-mb |
| Query D1 per invokasi | 3 | 50 | query/invokasi | cf-d1-queries-invoc |

## Risiko
| Risiko | Kendali |
|---|---|
| Perilaku saat batas harian Workers Free terlewati tidak dirinci di halaman harga (cf-workers-overage) | Beban jauh di bawah batas; pantau penggunaan harian; tanpa metode pembayaran sehingga tidak ada tagihan otomatis |
| Naik paket tanpa sengaja | Pindah paket hanya atas persetujuan operator (cf-workers-paid); K1 diulang bila biaya berubah |
| CPU 10 ms sempit untuk pemrosesan berat | Worker hanya validasi ringan dan query tunggal; tanpa komputasi berat |

## Alasan
Batas yang dipakai adalah yang paling ketat dari semua halaman sumber: ukuran satu database 500 MB (halaman Limits) lebih ketat daripada total 5 GB (halaman harga). Beban dihitung di brief/BEBAN.md: 6 pengguna menghasilkan 1998 permintaan, 36078 baris dibaca, dan 198 baris ditulis per hari; Puncak di Kapasitas adalah pembulatan angka itu ke atas. Pilihan runtime dan data ditetapkan operator; satu platform mengurangi jumlah vendor dan kredensial. Alternatif basis data terkelola lain tidak dipilih karena menambah vendor tanpa kebutuhan beban.
