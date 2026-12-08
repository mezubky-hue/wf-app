# QA: katalog stack zero cost dan syarat daftar

Tanggal: 2026-12-08 | Lingkup: `catalog/facts.md`, `catalog/stacks.md`, kunci `no-card` dan `no-phone`, validator | Perintah: `python3 scripts/check.py all`

## Hasil

Repo, katalog (termasuk pola stack), dan contoh OK. Selftest: 73/73 mutasi terdeteksi, 5/5 kontrol positif lolos.

## Hasil riset syarat daftar (sumber resmi kecuali dicatat)

| Penyedia | Kartu | HP | Dasar |
|---|---|---|---|
| Cloudflare (akun Free) | tidak | tidak | Prosedur: email dan kata sandi; tanpa pernyataan eksplisit |
| GitHub | tidak | tidak | Prosedur: akun dan email terverifikasi; penagihan opsional |
| MongoDB Atlas | tidak | tidak | Eksplisit "No credit card required"; form hanya nama, email, kata sandi |
| Neon, Turso, Upstash, Netlify, Clerk, Firebase Spark | tidak | belum-dirinci | Kartu dinyatakan eksplisit; HP tidak disebut |
| Supabase, Render, Deno Deploy, Convex, Appwrite | belum-dirinci | belum-dirinci | Halaman tidak menyebut |
| Cloudflare R2 | belum-dirinci | belum-dirinci | Dokumentasi tidak menyebut kartu; forum komunitas menyebut kartu diminta (bukan resmi) |
| Vercel | belum-dirinci | ya | Staf Vercel di forum komunitas mengonfirmasi verifikasi HP (bukan dokumentasi; salinan bertanggal 2026-10-24) |
| Fly.io | ya | belum-dirinci | Dokumentasi: organisasi non-Linked butuh kartu |

Temuan utama: tidak ada penyedia yang menyatakan "tanpa HP" secara eksplisit; hanya Cloudflare, GitHub, dan Atlas yang terverifikasi lewat prosedur pendaftaran. Karena itu pola yang memenuhi kartu tidak dan HP tidak (terverifikasi) hanya yang berbasis Cloudflare, Atlas, atau GitHub Pages. Penyedia lain memerlukan konfirmasi operator bila `no-phone: yes`.

## Perubahan

- Katalog fakta: baris syarat daftar per penyedia, batas Durable Objects, Queues, Cron, GitHub Pages, Turso, Firebase Spark, Convex, Deno Deploy (termasuk pemberitahuan penghentian April 2027), Clerk, dan tambahan Vercel.
- `catalog/stacks.md`: 14 pola dengan kolom `Daftar` yang dihitung dari fakta syarat daftar; validator menolak nilai yang tidak sesuai hitungan.
- Kunci `no-card` dan `no-phone` (default yes): komponen gratis wajib mengutip fakta `-signup` dengan nilai `tidak`; `belum-dirinci` gagal. Komponen berbayar dikecualikan.
- Sumber `operator-konfirmasi` hanya untuk fakta `-signup` dan menua seperti fakta lain.
- Contoh `catatan-belanja` diperbarui dengan fakta `cf-signup`.
- 20 mutasi baru dan 2 kontrol positif baru (sebelumnya 53 dan 3).

## Batas

- Banyak halaman disajikan dari salinan tersimpan alat fetch (tanggal pada catatan hasil 2026-10-24 sampai 2026-12-08); tanggal akses di katalog mengikuti hari akses.
- `tidak` berbasis prosedur adalah inferensi dari halaman yang menguraikan langkah daftar, bukan jaminan; pendaftaran nyata dapat menambah tantangan anti-penyalahgunaan (misalnya verifikasi tambahan).
- Sumber Vercel adalah balasan staf di forum, bukan dokumentasi; Netlify memakai pengumuman paket Free lama, sedangkan halaman harga sekarang berbasis kredit tanpa pernyataan soal kartu.
- Konektivitas Workers ke Atlas, Neon, Turso, dan Upstash tidak diverifikasi di katalog.
- Keputusan pola stack tetap di tangan operator; pola hanyalah titik awal.
