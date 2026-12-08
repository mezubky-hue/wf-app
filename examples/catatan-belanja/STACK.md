---
slug: catatan-belanja
diperiksa: 2026-12-08
---
# Stack

## Fakta
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| cf-workers-req-day | Workers Free: requests per hari | 100000 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-workers-cpu-ms | Workers Free: CPU time per HTTP request (ms) | 10 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-d1-read-day | D1 Free: rows read per hari | 5000000 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-write-day | D1 Free: rows written per hari | 100000 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-storage-gb | D1 Free: penyimpanan total (GB) | 5 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-workers-paid | Workers Paid: minimum USD per bulan; pindah paket adalah tindakan eksplisit | 5 | https://developers.cloudflare.com/workers/platform/pricing/ | 2026-12-07 |
| cf-workers-overage | Perilaku saat batas Free terlewati untuk Workers tidak dirinci di halaman harga | belum-dirinci | https://developers.cloudflare.com/workers/platform/pricing/ | 2026-12-07 |

## Komponen
| Lapisan | Komponen | Peran | Paket | Fakta | Kendali biaya | USD/bln |
|---|---|---|---|---|---|---|
| frontend | Aset statis Cloudflare Workers | Menyajikan HTML, JS, dan CSS | gratis | cf-workers-req-day | tanpa-kartu | 0 |
| runtime | Cloudflare Workers | API daftar belanja | gratis | cf-workers-req-day, cf-workers-cpu-ms | tanpa-kartu | 0 |
| data | Cloudflare D1 | Menyimpan item belanja | gratis | cf-d1-read-day, cf-d1-write-day, cf-d1-storage-gb | tanpa-kartu | 0 |
| ci-cd | Wrangler CLI | Deploy dan migrasi dari terminal | mandiri | - | tidak-berlaku | 0 |

## Kapasitas
| Metrik | Puncak | Batas | Satuan | Fakta |
|---|---|---|---|---|
| Permintaan Worker per hari | 2000 | 100000 | permintaan/hari | cf-workers-req-day |
| CPU per permintaan | 3 | 10 | ms | cf-workers-cpu-ms |
| Baris dibaca D1 per hari | 40000 | 5000000 | baris/hari | cf-d1-read-day |
| Baris ditulis D1 per hari | 2000 | 100000 | baris/hari | cf-d1-write-day |
| Penyimpanan D1 | 0.05 | 5 | GB | cf-d1-storage-gb |

## Risiko
| Risiko | Kendali |
|---|---|
| Perilaku saat batas harian Workers Free terlewati tidak dirinci di halaman harga (cf-workers-overage) | Beban jauh di bawah batas; pantau penggunaan harian; tanpa metode pembayaran sehingga tidak ada tagihan otomatis |
| Naik paket tanpa sengaja | Pindah paket hanya atas persetujuan operator (cf-workers-paid); K1 diulang bila biaya berubah |
| CPU 10 ms sempit untuk pemrosesan berat | Worker hanya validasi ringan dan query tunggal; tanpa komputasi berat |

## Alasan
Beban: 6 pengguna dengan sekitar 330 permintaan per orang per hari pada puncak menjadi 2000 permintaan per hari; setiap permintaan membaca sekitar 20 baris (40000 baris) dan menulis sekitar satu baris. Pilihan runtime dan data ditetapkan operator; satu platform mengurangi jumlah vendor dan kredensial. Alternatif basis data terkelola lain tidak dipilih karena menambah vendor tanpa kebutuhan beban.
