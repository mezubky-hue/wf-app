# Fact cache

A cache, not a source of truth. Providers change limits and prices; a row older than `fact-max-age-days` must be re-fetched from its official source before use. Numbers are written as plain digits (no separators) so they can be traced mechanically. Accessed 2026-12-07 unless stated; some pages were served from the fetch tool's stored copy dated 2026-12-06 or 2026-12-07.

The providers listed are examples of what exists, not a recommendation or a closed list. Add rows for any provider the operator chooses.

## Cloudflare Workers platform
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| cf-workers-req-day | Workers Free: requests per hari | 100000 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-workers-cpu-ms | Workers Free: CPU time per HTTP request (ms) | 10 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-workers-subreq | Workers Free: subrequests per request | 50 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-workers-count | Workers Free: jumlah Worker per akun | 100 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-07 |
| cf-workers-paid | Workers Paid: minimum USD per bulan, 10000000 request/bulan termasuk, lalu USD 0.30 per juta | 5 | https://developers.cloudflare.com/workers/platform/pricing/ | 2026-12-07 |
| cf-workers-overage | Perilaku saat batas Free terlewati untuk Workers tidak dinyatakan di halaman harga; rujuk halaman Limits | belum-dirinci | https://developers.cloudflare.com/workers/platform/pricing/ | 2026-12-07 |
| cf-d1-read-day | D1 Free: rows read per hari | 5000000 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-write-day | D1 Free: rows written per hari | 100000 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-storage-gb | D1 Free: penyimpanan total semua database (GB) | 5 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-dbs | D1 Free: jumlah database | 10 | https://developers.cloudflare.com/d1/platform/pricing/ | 2026-12-07 |
| cf-d1-db-mb | D1 Free: ukuran maksimum satu database (MB); halaman Limits, berbeda dari total penyimpanan 5 GB di halaman harga | 500 | https://developers.cloudflare.com/d1/platform/limits/ | 2026-12-08 |
| cf-d1-queries-invoc | D1 Free: query per invokasi Worker (db.batch dihitung satu) | 50 | https://developers.cloudflare.com/d1/platform/limits/ | 2026-12-08 |
| cf-kv-read-day | KV Free: key read per hari | 100000 | https://developers.cloudflare.com/kv/platform/pricing/ | 2026-12-07 |
| cf-kv-write-day | KV Free: key write per hari; operasi melewati batas gagal dengan error, reset 00:00 UTC | 1000 | https://developers.cloudflare.com/kv/platform/pricing/ | 2026-12-07 |
| cf-kv-storage-gb | KV Free: penyimpanan (GB) | 1 | https://developers.cloudflare.com/kv/platform/pricing/ | 2026-12-07 |
| cf-r2-storage-gb | R2 Free: penyimpanan Standard per bulan (GB-bulan), egress gratis | 10 | https://developers.cloudflare.com/r2/pricing/ | 2026-12-07 |
| cf-r2-classa | R2 Free: operasi Class A per bulan | 1000000 | https://developers.cloudflare.com/r2/pricing/ | 2026-12-07 |
| cf-r2-classb | R2 Free: operasi Class B per bulan | 10000000 | https://developers.cloudflare.com/r2/pricing/ | 2026-12-07 |

## Supabase
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| sb-free-projects | Free: proyek aktif; dijeda setelah 1 minggu tidak aktif | 2 | https://supabase.com/pricing | 2026-12-07 |
| sb-free-db-mb | Free: ukuran database per proyek (MB) | 500 | https://supabase.com/pricing | 2026-12-07 |
| sb-free-storage-gb | Free: penyimpanan berkas (GB), unggahan maks 50 MB | 1 | https://supabase.com/pricing | 2026-12-07 |
| sb-free-mau | Free: MAU termasuk | 50000 | https://supabase.com/pricing | 2026-12-07 |
| sb-free-egress-gb | Free: egress (GB); tanpa backup otomatis atau PITR | 5 | https://supabase.com/pricing | 2026-12-07 |
| sb-pro | Pro: USD per bulan, spend cap aktif secara default | 25 | https://supabase.com/pricing | 2026-12-07 |

## Upstash Redis
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| up-free-cmd-month | Free: perintah per bulan | 500000 | https://upstash.com/pricing/redis | 2026-12-07 |
| up-free-data-mb | Free: ukuran data (MB) | 250 | https://upstash.com/pricing/redis | 2026-12-07 |
| up-free-bw-gb | Free: bandwidth per bulan (GB) | 10 | https://upstash.com/pricing/redis | 2026-12-07 |
| up-free-dbs | Free: jumlah database | 1 | https://upstash.com/pricing/redis | 2026-12-07 |
| up-payg | Pay as you go: USD per 100000 perintah (0.20) | 0.20 | https://upstash.com/pricing/redis | 2026-12-07 |

## MongoDB Atlas (M0 Free)
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| atlas-m0-storage-gb | M0: penyimpanan maksimum (GB) | 0.5 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-07 |
| atlas-m0-conn | M0: koneksi maksimum | 500 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-07 |
| atlas-m0-ops | M0: operasi per detik; lewat batas dibatasi throttling | 100 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-07 |
| atlas-m0-transfer-gb | M0: transfer masuk dan keluar masing-masing per 7 hari bergulir (GB) | 10 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-07 |
| atlas-m0-per-project | M0: klaster gratis per proyek; dijeda setelah 30 hari tanpa koneksi | 1 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-07 |

## Neon
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| neon-free-projects | Free: jumlah proyek | 100 | https://neon.com/pricing | 2026-12-07 |
| neon-free-cuh | Free: CU-jam per proyek | 100 | https://neon.com/pricing | 2026-12-07 |
| neon-free-storage-gb | Free: penyimpanan per proyek (GB); total akun 20 | 1 | https://neon.com/pricing | 2026-12-07 |
| neon-free-egress-gb | Free: egress per proyek (GB) | 5 | https://neon.com/pricing | 2026-12-07 |
| neon-free-suspend-min | Free: autosuspend setelah menit tidak aktif, selalu aktif | 5 | https://neon.com/pricing | 2026-12-07 |
| neon-launch-cuh | Launch: USD per CU-jam, ditagih per penggunaan tanpa minimum bulanan | 0.106 | https://neon.com/pricing | 2026-12-07 |

## Netlify
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| nl-free-credits | Free: kredit per bulan; situs dijeda saat habis, semua proyek akun ikut dijeda; batas keras tanpa tagihan | 300 | https://www.netlify.com/pricing/ | 2026-12-07 |
| nl-rate-deploy | Kredit per deploy produksi | 15 | https://www.netlify.com/pricing/ | 2026-12-07 |
| nl-rate-bw | Kredit per GB bandwidth | 20 | https://www.netlify.com/pricing/ | 2026-12-07 |
| nl-rate-compute | Kredit per GB-jam compute | 10 | https://www.netlify.com/pricing/ | 2026-12-07 |
| nl-rate-req | Kredit per 10000 web request (2) | 2 | https://www.netlify.com/pricing/ | 2026-12-07 |
| nl-personal | Personal: USD per bulan, 1000 kredit | 9 | https://www.netlify.com/pricing/ | 2026-12-07 |

## Vercel
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| vc-hobby-fn | Hobby: function invocation per bulan | 1000000 | https://vercel.com/pricing | 2026-12-07 |
| vc-hobby-fdt-gb | Hobby: Fast Data Transfer per bulan (GB) | 100 | https://vercel.com/pricing | 2026-12-07 |
| vc-hobby-cdn | Hobby: CDN request per bulan | 1000000 | https://vercel.com/pricing | 2026-12-07 |
| vc-hobby-commercial | Hobby: halaman harga tidak menyebut izin penggunaan komersial; periksa syarat layanan sebelum dipakai | belum-dirinci | https://vercel.com/pricing | 2026-12-07 |
| vc-pro | Pro: USD per bulan dengan kredit penggunaan 20 | 20 | https://vercel.com/pricing | 2026-12-07 |

## Perintah CLI (Wrangler)
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| wr-deploy | Sintaks deploy: `wrangler deploy [<PATH>] [OPTIONS]` | cmd | https://developers.cloudflare.com/workers/wrangler/commands/workers/ | 2026-12-07 |
| wr-rollback | Sintaks rollback: `wrangler rollback [<VERSION_ID>]` | cmd | https://developers.cloudflare.com/workers/wrangler/commands/workers/ | 2026-12-07 |
| wr-secret | Sintaks rahasia: `npx wrangler secret put <KEY>` | cmd | https://developers.cloudflare.com/workers/wrangler/commands/workers/ | 2026-12-07 |
| wr-d1-create | Sintaks: `npx wrangler d1 create <NAME>` | cmd | https://developers.cloudflare.com/workers/wrangler/commands/d1/ | 2026-12-07 |
| wr-d1-migrate | Sintaks: `npx wrangler d1 migrations apply <DATABASE>` dengan --local atau --remote | cmd | https://developers.cloudflare.com/workers/wrangler/commands/d1/ | 2026-12-07 |
| wr-assets | Konfigurasi aset statis: objek `assets` dengan `directory`, `binding`, `not_found_handling`, `run_worker_first` | config | https://developers.cloudflare.com/workers/static-assets/ | 2026-12-07 |
