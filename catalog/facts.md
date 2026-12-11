# Fact cache

A cache, not a source of truth. Rows ending in `-signup` record sign-up requirements as `kartu=<ya|tidak|belum-dirinci>;hp=<ya|tidak|belum-dirinci>`: `tidak` only when the source says so explicitly or describes the full sign-up procedure without it; silence is `belum-dirinci`, never `tidak`. Providers change limits and prices; a row older than `fact-max-age-days` must be re-fetched from its official source before use. Numbers are written as plain digits (no separators) so they can be traced mechanically. Accessed 2026-12-07 unless stated; some pages were served from the fetch tool's stored copy dated 2026-12-06 or 2026-12-07.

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

## Syarat daftar (kartu kredit dan nomor HP)
Dasar tiap baris ada di teks Fakta: "eksplisit" bila halaman menyatakannya, "prosedur" bila halaman hanya menguraikan langkah pendaftaran tanpa kartu atau HP, "komunitas" bila hanya forum. Pendaftaran nyata dapat menambah tantangan anti-penyalahgunaan; konfirmasi dengan mendaftar sendiri bila ragu (sumber `operator-konfirmasi`).

| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| cf-signup | Cloudflare: akun Free dibuat dengan email dan kata sandi (prosedur; tidak ada pernyataan eksplisit soal kartu atau HP) | kartu=tidak;hp=tidak | https://developers.cloudflare.com/fundamentals/account/create-account/ | 2026-12-08 |
| cf-r2-signup | Cloudflare R2: butuh langganan R2 lewat checkout; dokumentasi tidak menyebut kartu; laporan komunitas menyebut kartu diminta (bukan sumber resmi) | kartu=belum-dirinci;hp=belum-dirinci | https://developers.cloudflare.com/r2/get-started/ | 2026-12-08 |
| gh-signup | GitHub: butuh akun pribadi dan email terverifikasi; paket penagihan opsional (prosedur; HP tidak disebut) | kartu=tidak;hp=tidak | https://docs.github.com/en/get-started/start-your-journey/creating-an-account-on-github | 2026-12-08 |
| atlas-signup | MongoDB Atlas: "No credit card required" (eksplisit); form daftar hanya nama, email, kata sandi (prosedur) | kartu=tidak;hp=tidak | https://www.mongodb.com/cloud/atlas/register | 2026-12-08 |
| neon-signup | Neon: Free "no credit card required" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://neon.com/pricing | 2026-12-08 |
| turso-signup | Turso: "no credit card required" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://turso.tech/pricing | 2026-12-08 |
| upstash-signup | Upstash: "does not require a credit card for Free databases" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://upstash.com/docs/common/account/add-payment-method | 2026-12-08 |
| netlify-signup | Netlify: "no credit card required" pada pengumuman paket Free (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://www.netlify.com/blog/introducing-netlify-free-plan/ | 2026-12-08 |
| clerk-signup | Clerk Hobby: "No credit card required" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://clerk.com/pricing | 2026-12-08 |
| fb-signup | Firebase Spark: "No payment method needed" (eksplisit); HP tidak disebut; butuh akun Google | kartu=tidak;hp=belum-dirinci | https://firebase.google.com/pricing | 2026-12-08 |
| sb-signup | Supabase: halaman harga dan FAQ tidak menyebut kartu atau HP untuk paket Free | kartu=belum-dirinci;hp=belum-dirinci | https://supabase.com/docs/guides/platform/billing-faq | 2026-12-08 |
| vc-signup | Vercel: staf Vercel di forum komunitas mengonfirmasi persyaratan verifikasi HP (komunitas, bukan dokumentasi); kartu tidak disebut | kartu=belum-dirinci;hp=ya | https://community.vercel.com/t/why-is-there-so-much-friction-in-the-signup-process-for-v0-app/30128 | 2026-12-08 |
| render-signup | Render: halaman harga tidak menyebut kartu atau HP; dokumen paket gratis menyatakan "Without a payment method" layanan gratis ditangguhkan saat bandwidth lewat batas, yang menyiratkan kartu opsional tetapi bukan pernyataan eksplisit soal pendaftaran | kartu=belum-dirinci;hp=belum-dirinci | https://render.com/docs/free | 2026-12-10 |
| fly-signup | Fly.io: "All organizations (except for Linked Organizations) require a credit card on file" | kartu=ya;hp=belum-dirinci | https://docs.fly.io/about/pricing | 2026-12-08 |
| dd-signup | Deno Deploy: halaman harga tidak menyebut kartu atau HP | kartu=belum-dirinci;hp=belum-dirinci | https://deno.com/deploy/pricing | 2026-12-08 |
| cx-signup | Convex: halaman harga tidak menyebut kartu atau HP | kartu=belum-dirinci;hp=belum-dirinci | https://www.convex.dev/pricing | 2026-12-08 |
| aw-signup | Appwrite: halaman harga tidak menyebut kartu atau HP | kartu=belum-dirinci;hp=belum-dirinci | https://appwrite.io/pricing | 2026-12-08 |

## Cloudflare tambahan
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| cf-do-req-day | Durable Objects Free: request per hari (hanya SQLite-backed) | 100000 | https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-08 |
| cf-do-rowsread-day | Durable Objects Free: baris SQLite dibaca per hari | 5000000 | https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-08 |
| cf-do-rowswrite-day | Durable Objects Free: baris SQLite ditulis per hari | 100000 | https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-08 |
| cf-do-storage-gb | Durable Objects Free: penyimpanan SQL total (GB) | 5 | https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-08 |
| cf-queues-ops-day | Queues Free: operasi standar per hari; retensi pesan 24 jam | 10000 | https://developers.cloudflare.com/queues/platform/pricing/ | 2026-12-08 |
| cf-cron-count | Workers Free: Cron Triggers per akun | 5 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-08 |
| cf-workers-size-mib | Workers Free: ukuran skrip tanpa kompresi (MiB) | 64 | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-08 |

## GitHub Pages
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| ghp-size-gb | Ukuran situs terbit maksimum (GB) | 1 | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | 2026-12-08 |
| ghp-bw-gb | Bandwidth per bulan, batas lunak (GB) | 100 | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | 2026-12-08 |
| ghp-builds-hour | Build per jam, batas lunak (tidak berlaku bila memakai workflow Actions sendiri) | 10 | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | 2026-12-08 |
| ghp-commercial | Tidak dimaksudkan atau diizinkan sebagai layanan untuk menjalankan bisnis daring, e-commerce, atau SaaS komersial | dibatasi | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | 2026-12-08 |

## Turso
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| turso-dbs | Free: jumlah database | 100 | https://turso.tech/pricing | 2026-12-08 |
| turso-storage-gb | Free: penyimpanan (GB) | 5 | https://turso.tech/pricing | 2026-12-08 |
| turso-rows-read | Free: baris dibaca per bulan | 500000000 | https://turso.tech/pricing | 2026-12-08 |
| turso-rows-write | Free: baris ditulis per bulan | 10000000 | https://turso.tech/pricing | 2026-12-08 |

## Firebase (Spark)
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| fb-fs-store-gib | Spark: Firestore Standard penyimpanan total (GiB) | 1 | https://firebase.google.com/pricing | 2026-12-08 |
| fb-fs-writes-day | Spark: Firestore Standard tulis per hari | 20000 | https://firebase.google.com/pricing | 2026-12-08 |
| fb-fs-reads-day | Spark: Firestore Standard baca per hari | 50000 | https://firebase.google.com/pricing | 2026-12-08 |
| fb-host-gb | Spark: Hosting penyimpanan (GB); transfer data 360 MB per hari | 10 | https://firebase.google.com/pricing | 2026-12-08 |
| fb-functions | Spark: Cloud Functions tidak tersedia (baris tabel "Not applicable") | tidak-tersedia | https://firebase.google.com/pricing | 2026-12-08 |

## Convex, Deno Deploy, Clerk
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| cx-calls | Convex Free dan Starter: pemanggilan fungsi termasuk per bulan | 1000000 | https://www.convex.dev/pricing | 2026-12-08 |
| cx-db-gb | Convex Free dan Starter: penyimpanan database termasuk (GB) | 0.5 | https://www.convex.dev/pricing | 2026-12-08 |
| dd-req-month | Deno Deploy Free: request per bulan | 1000000 | https://deno.com/deploy/pricing | 2026-12-08 |
| dd-egress-gib | Deno Deploy Free: egress per bulan (GiB) | 20 | https://deno.com/deploy/pricing | 2026-12-08 |
| dd-sunset | Halaman harga menyatakan Deno Deploy akan dihentikan pada April 2027 (periksa pengumuman sebelum memakai) | 2027-04 | https://deno.com/deploy/pricing | 2026-12-08 |
| clerk-mru | Clerk Hobby: MRU (pengguna yang kembali setelah 24 jam) per aplikasi | 50000 | https://clerk.com/pricing | 2026-12-08 |

## Vercel tambahan
| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| vc-hobby-projects | Hobby: jumlah proyek | 200 | https://vercel.com/docs/plans/hobby | 2026-12-08 |
| vc-hobby-deploys-day | Hobby: deployment per hari | 100 | https://vercel.com/docs/plans/hobby | 2026-12-08 |
| vc-hobby-wait-days | Hobby: bila melewati batas, tunggu hari sebelum fitur dipakai lagi (umumnya) | 30 | https://vercel.com/docs/plans/hobby | 2026-12-08 |

## Realtime, autentikasi, penyimpanan, dan hosting (riset 2026-12-10)

Diakses 2026-12-10; beberapa halaman dilayani dari salinan tersimpan alat fetch bertanggal 2026-12-06 sampai 2026-12-09. Pernyataan "tidak" pada syarat daftar hanya bila sumber menyatakannya atau memerinci seluruh prosedur daftar.

| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| ably-free-conn | Ably Free: koneksi realtime bersamaan | 500 | https://ably.com/docs/platform/pricing/limits | 2026-12-10 |
| ably-free-msg-month | Ably Free: pesan terkirim dan diterima per bulan | 6000000 | https://ably.com/docs/platform/pricing/limits | 2026-12-10 |
| ably-free-channels | Ably Free: kanal aktif bersamaan | 500 | https://ably.com/docs/platform/pricing/limits | 2026-12-10 |
| ably-free-rate | Ably Free: pesan per detik | 500 | https://ably.com/docs/platform/pricing/limits | 2026-12-10 |
| ably-signup | Ably: halaman harga menyatakan "Free to start, no credit card" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://ably.com/pricing | 2026-12-10 |
| pusher-free-conn | Pusher Channels Sandbox: koneksi bersamaan maksimum | 100 | https://pusher.com/channels/pricing/ | 2026-12-10 |
| pusher-free-msg-day | Pusher Channels Sandbox: pesan per hari | 200000 | https://pusher.com/channels/pricing/ | 2026-12-10 |
| pusher-signup | Pusher: halaman harga tidak menyebut kartu atau HP untuk Sandbox | kartu=belum-dirinci;hp=belum-dirinci | https://pusher.com/channels/pricing/ | 2026-12-10 |
| sb-rt-conn | Supabase Realtime Free: koneksi bersamaan | 200 | https://supabase.com/docs/guides/realtime/limits | 2026-12-10 |
| sb-rt-msg-sec | Supabase Realtime Free: pesan per detik | 100 | https://supabase.com/docs/guides/realtime/limits | 2026-12-10 |
| sb-rt-payload-kb | Supabase Realtime Free: ukuran payload broadcast (KB) | 256 | https://supabase.com/docs/guides/realtime/limits | 2026-12-10 |
| fb-rtdb-conn | Firebase Spark Realtime Database: koneksi bersamaan | 100 | https://firebase.google.com/pricing | 2026-12-10 |
| fb-rtdb-storage-gb | Firebase Spark Realtime Database: penyimpanan (GB) | 1 | https://firebase.google.com/pricing | 2026-12-10 |
| fb-rtdb-download-gb | Firebase Spark Realtime Database: unduhan per bulan (GB) | 10 | https://firebase.google.com/pricing | 2026-12-10 |
| fb-auth-mau | Firebase Spark Authentication (Identity Platform): MAU; autentikasi telepon tidak gratis di Spark, ditagih per SMS di Blaze | 50000 | https://firebase.google.com/pricing | 2026-12-10 |
| fb-storage-spark | Firebase Cloud Storage: semua baris kuota ditandai Not applicable di Spark dan kuota gratis hanya tercantum di Blaze; halaman tidak menyatakan "butuh Blaze" secara eksplisit | belum-dirinci | https://firebase.google.com/pricing | 2026-12-10 |
| b2-free-gb | Backblaze B2: penyimpanan pertama gratis (GB) | 10 | https://www.backblaze.com/cloud-storage/pricing | 2026-12-10 |
| b2-egress-x | Backblaze B2: egress gratis hingga kelipatan penyimpanan rata-rata bulanan (kali) | 3 | https://www.backblaze.com/cloud-storage/pricing | 2026-12-10 |
| b2-signup | Backblaze B2: prosedur pembuatan akun hanya email terverifikasi, kata sandi, wilayah data, dan syarat layanan; kartu dan HP tidak disebut (SMS 2FA baru tersedia setelah pembayaran pertama) | kartu=tidak;hp=tidak | https://backblaze.com/b2/docs/quick_account.html | 2026-12-10 |
| cld-free-credits | Cloudinary Free: kredit per bulan (1 kredit = 1000 transformasi, 1 GB penyimpanan terkelola, atau 1 GB bandwidth gambar) | 25 | https://cloudinary.com/pricing | 2026-12-10 |
| cld-signup | Cloudinary Free: "No credit card required" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://cloudinary.com/pricing | 2026-12-10 |
| auth0-free-mau | Auth0 Free: MAU; domain kustom butuh verifikasi kartu | 25000 | https://auth0.com/pricing | 2026-12-10 |
| auth0-signup | Auth0 Free: "No credit card needed to sign up" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://auth0.com/pricing | 2026-12-10 |
| kinde-free-mau | Kinde Free: MAU; masuk tanpa kata sandi lewat telepon dan MFA SMS dibatasi 10 SMS | 10500 | https://kinde.com/pricing/ | 2026-12-10 |
| kinde-signup | Kinde Free: "No credit card required" (eksplisit); HP tidak disebut | kartu=tidak;hp=belum-dirinci | https://kinde.com/pricing/ | 2026-12-10 |
| render-free-hours | Render Free: jam instans per bulan per workspace; layanan ditangguhkan sampai bulan berikutnya bila habis | 750 | https://render.com/docs/free | 2026-12-10 |
| render-spindown-min | Render Free: menit tanpa lalu lintas (HTTP dan pesan WebSocket dari koneksi yang ada) sebelum layanan dimatikan; bangun sekitar satu menit | 15 | https://render.com/docs/free | 2026-12-10 |
| render-pg-days | Render Free Postgres: kedaluwarsa setelah hari; 14 hari masa tenggang sebelum dihapus; 1 GB, tanpa cadangan | 30 | https://render.com/docs/free | 2026-12-10 |
| hf-docker-paid | Hugging Face Spaces: Docker dan Gradio Spaces butuh paket berbayar untuk akun pribadi gratis (pengecualian: 2 Gradio Spaces ZeroGPU); Static Spaces gratis; disk tidak persisten | belum-dirinci | https://huggingface.co/docs/hub/spaces-overview | 2026-12-10 |
| koyeb-pro | Koyeb: halaman harga tidak mencantumkan paket gratis untuk komputasi; paket terendah Pro (USD per bulan) dengan USD 10 komputasi termasuk; Postgres "Free 5h" tanpa penjelasan | 29 | https://www.koyeb.com/pricing | 2026-12-10 |

## Fungsi, vektor, antrean, pencarian, dan pengganti Redis (riset 2026-12-10)
Nilai `belum-dirinci` berarti halaman resmi yang dibuka tidak menyatakannya; itu bukan jawaban "tidak". Sebagian halaman disajikan dari salinan tersimpan alat fetch tertanggal 2026-12-09 atau 2026-12-10.

| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| val-sunset | Val Town menyatakan layanan berhenti pada 10 Januari 2027; jangan dipakai untuk app baru | 2027-01-10 | https://www.val.town/pricing | 2026-12-10 |
| val-free-runs-day | Val Town Free: run per hari (hanya referensi; layanan berhenti) | 100000 | https://www.val.town/pricing | 2026-12-10 |
| val-free-cron-min | Val Town Free: interval cron minimum (menit) | 15 | https://www.val.town/pricing | 2026-12-10 |
| val-free-wall-s | Val Town Free: waktu jam dinding per run (detik) | 60 | https://www.val.town/pricing | 2026-12-10 |
| val-signup | Val Town: halaman harga tidak menyebut syarat kartu atau HP | kartu=belum-dirinci;hp=belum-dirinci | https://www.val.town/pricing | 2026-12-10 |
| sb-fn-invoc-month | Supabase Edge Functions Free: invokasi per bulan | 500000 | https://supabase.com/docs/guides/functions/pricing | 2026-12-10 |
| sb-fn-count | Supabase Edge Functions Free: jumlah fungsi per proyek | 100 | https://supabase.com/docs/guides/functions/limits | 2026-12-10 |
| sb-fn-cpu-s | Supabase Edge Functions: waktu CPU per permintaan (detik) | 2 | https://supabase.com/docs/guides/functions/limits | 2026-12-10 |
| sb-fn-wall-s | Supabase Edge Functions Free: waktu jam dinding per permintaan (detik) | 150 | https://supabase.com/docs/guides/functions/limits | 2026-12-10 |
| sb-fn-mem-mb | Supabase Edge Functions: memori (MB) | 256 | https://supabase.com/docs/guides/functions/limits | 2026-12-10 |
| sb-embed-model | Supabase Edge Functions: model embedding bawaan adalah gte-small (hanya bahasa Inggris); halaman tidak menyebut bge-small | gte-small | https://supabase.com/docs/guides/functions/ai-models | 2026-12-10 |
| sb-embed-tokens | Supabase gte-small: masukan dipotong pada token | 512 | https://supabase.com/docs/guides/functions/ai-models | 2026-12-10 |
| sb-embed-bge | Embedding bge-small di Supabase Edge Functions tidak ditemukan di dokumentasi resmi; belum terverifikasi | belum-dirinci | https://supabase.com/docs/guides/functions/ai-models | 2026-12-10 |
| sb-storage-file-mb | Supabase Storage Free: batas global ukuran satu berkas (MB) | 50 | https://supabase.com/docs/guides/storage/uploads/file-limits | 2026-12-10 |
| sb-pgvector-plan | pgvector di Supabase: ketersediaan per paket tidak dinyatakan di halaman ekstensi (diaktifkan dari Dashboard; IVFFlat dan HNSW disebut) | belum-dirinci | https://supabase.com/docs/guides/database/extensions/pgvector | 2026-12-10 |
| sb-fts | Supabase: pencarian teks lengkap memakai fungsi bawaan Postgres; halaman tidak menyebut ekstensi atau paket khusus | bawaan-postgres | https://supabase.com/docs/guides/database/full-text-search | 2026-12-10 |
| sb-pause-week | Supabase Free: proyek dijeda setelah satu minggu tanpa aktivitas (minggu) | 1 | https://supabase.com/pricing | 2026-12-10 |
| up-vec-dim | Upstash Vector Free: dimensi maksimum | 1536 | https://upstash.com/pricing/vector | 2026-12-10 |
| up-vec-queries-day | Upstash Vector Free: query atau pembaruan per hari | 10000 | https://upstash.com/pricing/vector | 2026-12-10 |
| up-vec-namespaces | Upstash Vector Free: namespace | 100 | https://upstash.com/pricing/vector | 2026-12-10 |
| up-vec-dbs | Upstash Vector Free: basis data | 1 | https://upstash.com/pricing/vector | 2026-12-10 |
| up-vec-gb | Upstash Vector Free: ukuran total data dan metadata (GB) | 1 | https://upstash.com/pricing/vector | 2026-12-10 |
| up-qstash-msg-day | QStash Free: pesan per hari (setiap percobaan ulang dihitung) | 1000 | https://upstash.com/pricing/qstash | 2026-12-10 |
| up-qstash-bw-gb | QStash Free: bandwidth per bulan (GB) | 50 | https://upstash.com/pricing/qstash | 2026-12-10 |
| up-qstash-msg-mb | QStash Free: ukuran pesan maksimum (MB) | 1 | https://upstash.com/pricing/qstash | 2026-12-10 |
| up-qstash-schedules | QStash Free: jadwal aktif | 10 | https://upstash.com/pricing/qstash | 2026-12-10 |
| up-wf-steps-day | Upstash Workflow Free: langkah per hari | 1000 | https://upstash.com/pricing/workflow | 2026-12-10 |
| up-wf-steps-run | Upstash Workflow Free: langkah per satu run | 1000 | https://upstash.com/pricing/workflow | 2026-12-10 |
| atlas-m0-dbs | Atlas M0: jumlah database | 100 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-10 |
| atlas-m0-collections | Atlas M0: jumlah koleksi | 500 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-10 |
| atlas-m0-pause-days | Atlas M0: dijeda setelah hari tanpa aktivitas | 30 | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ | 2026-12-10 |
| atlas-vs-m0 | Atlas Vector Search di M0: halaman ikhtisar tidak menyebut M0 atau jumlah indeks (batas dimensi 8192); cek halaman Compatibility and Limitations | belum-dirinci | https://www.mongodb.com/docs/atlas/atlas-vector-search/vector-search-overview/ | 2026-12-10 |
| cf-ai-neurons-day | Workers AI Free: neuron per hari (reset 00:00 UTC; melewati batas gagal sampai reset, tidak bisa membeli tambahan di Free) | 10000 | https://developers.cloudflare.com/workers-ai/platform/pricing/ | 2026-12-10 |
| cf-ai-bge-small | Workers AI menyediakan model embedding @cf/baai/bge-small-en-v1.5 (dimensi tidak dinyatakan di halaman harga) | tersedia | https://developers.cloudflare.com/workers-ai/platform/pricing/ | 2026-12-10 |
| cf-vec-qdim-month | Vectorize Free: dimensi vektor yang di-query per bulan | 30000000 | https://developers.cloudflare.com/vectorize/platform/pricing/ | 2026-12-10 |
| cf-vec-stored-dim | Vectorize Free: dimensi vektor tersimpan | 5000000 | https://developers.cloudflare.com/vectorize/platform/pricing/ | 2026-12-10 |
| cf-vec-indexes | Vectorize Free: jumlah indeks | 100 | https://developers.cloudflare.com/vectorize/platform/pricing/ | 2026-12-10 |

## Elemen antarmuka (riset 2026-12-10)
Hanya yang dinyatakan halaman resmi yang dibuka. Lisensi yang tidak tertulis di halaman dokumentasi dicatat `belum-dirinci` dan harus diperiksa di repositori sebelum dipakai.

| ID | Fakta | Nilai | Sumber | Diakses |
|---|---|---|---|---|
| el-tw-play | Tailwind Play CDN dirancang hanya untuk pengembangan dan tidak untuk produksi | tidak-untuk-produksi | https://tailwindcss.com/docs/installation/play-cdn | 2026-12-10 |
| el-tw-install | Tailwind untuk produksi lewat Vite, PostCSS, atau Tailwind CLI: memindai kelas dan menulis satu berkas CSS statis | build-diperlukan | https://tailwindcss.com/docs/installation/play-cdn | 2026-12-10 |
| el-tw-license | Halaman instalasi Tailwind tidak menyatakan lisensi | belum-dirinci | https://tailwindcss.com/docs/installation/play-cdn | 2026-12-10 |
| el-shadcn-kind | shadcn/ui menyebut dirinya bukan pustaka komponen: kode komponen diterima lewat CLI dan dimiliki sendiri | kode-sendiri | https://ui.shadcn.com/docs | 2026-12-10 |
| el-shadcn-req | Prasyarat shadcn/ui (React, Tailwind) tidak dinyatakan jelas di halaman dokumentasi awal | belum-dirinci | https://ui.shadcn.com/docs | 2026-12-10 |
| el-bs-version | Bootstrap: versi terkini pada halaman pengantar | 5.3.9 | https://getbootstrap.com/docs/5.3/getting-started/introduction/ | 2026-12-10 |
| el-bs-license | Bootstrap: lisensi kode (dokumentasi CC BY 3.0) | MIT | https://getbootstrap.com/docs/5.3/getting-started/introduction/ | 2026-12-10 |
| el-bs-delivery | Bootstrap: CSS dan bundel JS (termasuk Popper) tersedia lewat CDN jsDelivr tanpa langkah build | cdn-tanpa-build | https://getbootstrap.com/docs/5.3/getting-started/introduction/ | 2026-12-10 |
| el-pico-version | Pico CSS: versi pada halaman dokumentasi | 2.1.1 | https://picocss.com/docs | 2026-12-10 |
| el-pico-license | Pico CSS: lisensi kode (dokumentasi CC BY-SA 4.0) | MIT | https://picocss.com/docs | 2026-12-10 |
| el-pico-maintained | Situs Pico CSS menyatakan Pico CSS tidak lagi dipelihara | tidak-dipelihara | https://picocss.com/docs | 2026-12-10 |
| el-pico-delivery | Pico CSS: CDN jsDelivr, npm, atau berkas manual; tanpa dependensi; ada versi tanpa kelas | cdn-tanpa-build | https://picocss.com/docs | 2026-12-10 |
| el-daisy-req | daisyUI: butuh Node.js dan Tailwind CSS, dipasang lewat npm dan plugin CSS | tailwind-npm | https://daisyui.com/docs/install/ | 2026-12-10 |
| el-daisy-license | Halaman instalasi daisyUI tidak menyatakan lisensi | belum-dirinci | https://daisyui.com/docs/install/ | 2026-12-10 |
| el-lucide-count | Lucide: jumlah ikon SVG yang disebut halaman panduan (lebih dari) | 2000 | https://lucide.dev/guide/ | 2026-12-10 |
| el-lucide-license | Lucide: lisensi | ISC | https://lucide.dev/guide/ | 2026-12-10 |
| el-htmx-size-kb | htmx: ukuran min.gz menurut halaman dokumentasi (KB) | 14 | https://htmx.org/docs/ | 2026-12-10 |
| el-htmx-delivery | htmx: satu tag script dari CDN atau berkas lokal; tidak butuh sistem build; tanpa dependensi | cdn-tanpa-build | https://htmx.org/docs/ | 2026-12-10 |
| el-alpine-delivery | Alpine.js: dipasang lewat satu tag script defer dari jsDelivr | cdn-tanpa-build | https://alpinejs.dev/start-here | 2026-12-10 |
| el-alpine-license | Halaman awal Alpine.js tidak menyatakan lisensi | belum-dirinci | https://alpinejs.dev/start-here | 2026-12-10 |
| el-chartjs-delivery | Chart.js: dipasang dari npm atau CDN dengan satu tag script | cdn-tanpa-build | https://www.chartjs.org/docs/latest/getting-started/ | 2026-12-10 |
| el-chartjs-license | Halaman awal Chart.js tidak menyatakan lisensi | belum-dirinci | https://www.chartjs.org/docs/latest/getting-started/ | 2026-12-10 |
| el-fontsource-self | Fontsource: font sumber terbuka dipasang sebagai paket npm dan disajikan dari server sendiri | self-host-npm | https://fontsource.org/docs/getting-started/introduction | 2026-12-10 |
| el-fontsource-privacy | Fontsource menyatakan self-host menghindari permintaan CDN pihak ketiga dan pelacakan penggunaan font oleh Google | self-host-alternatif | https://fontsource.org/docs/getting-started/introduction | 2026-12-10 |
