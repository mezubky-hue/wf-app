<!-- app: catatan-belanja -->
# Deploy

## Lingkungan
| Lingkungan | Platform | Perintah | Sumber | Diakses |
|---|---|---|---|---|
| lokal | Cloudflare Workers | `npx wrangler dev` | https://developers.cloudflare.com/workers/wrangler/commands/workers/ | 2026-12-07 |
| lokal | Cloudflare D1 | `npx wrangler d1 migrations apply catatan-belanja --local` | https://developers.cloudflare.com/workers/wrangler/commands/d1/ | 2026-12-07 |
| produksi | Cloudflare D1 | `npx wrangler d1 create catatan-belanja` | https://developers.cloudflare.com/workers/wrangler/commands/d1/ | 2026-12-07 |
| produksi | Cloudflare D1 | `npx wrangler d1 migrations apply catatan-belanja --remote` | https://developers.cloudflare.com/workers/wrangler/commands/d1/ | 2026-12-07 |
| produksi | Cloudflare Workers | `npx wrangler secret put AKSES_TOKEN` | https://developers.cloudflare.com/workers/wrangler/commands/workers/ | 2026-12-07 |
| produksi | Cloudflare Workers | `npx wrangler deploy` | https://developers.cloudflare.com/workers/wrangler/commands/workers/ | 2026-12-07 |
| produksi | Cloudflare Workers | `npx wrangler rollback` | https://developers.cloudflare.com/workers/wrangler/commands/workers/ | 2026-12-07 |

## Urutan
1. Buat database produksi dan catat binding-nya di konfigurasi.
2. Terapkan migrasi ke database produksi.
3. Atur rahasia AKSES_TOKEN lewat penyimpanan rahasia Worker.
4. Deploy Worker beserta aset statis.
5. Jalankan uji asap terhadap alamat produksi.

## Pemulihan
Jalankan rollback ke versi sebelumnya; migrasi bersifat menambah, sehingga data lama tetap aman. Bila migrasi gagal, hentikan deploy dan perbaiki sebelum lanjut.

## Uji asap
- GET /api/items tanpa token mengembalikan 401
- POST /api/items dengan token menyimpan satu item dan mengembalikan 200 atau 201
- Halaman utama termuat dan menampilkan daftar

## Pengawasan biaya
- Lihat penggunaan Workers dan D1 di dasbor Cloudflare setiap minggu; tindak lanjut bila di atas 20 persen batas harian.
- Jangan menambah metode pembayaran atau pindah paket tanpa persetujuan operator.
