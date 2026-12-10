# QA: asal UI dan alur, platform gratis tambahan, bagian Batasan (2026-12-10)

Cakupan: tabel `Asal` pada `UX.md` dan `ux/PENGGUNA.md`, aturan di `AGENTS.md`, `check_origins` di `scripts/check.py`, riset platform gratis (`catalog/facts.md`, `catalog/stacks.md`), lapisan baru `realtime`, bagian Batasan di `README.md`.

## 1. Bagian Batasan di README

Semua batasan yang sebelumnya diulang di tiap laporan dipindah ke `README.md` bagian "Batasan", dengan catatan bahwa pada mode `zero` tidak ada biaya yang perlu dikhawatirkan dan yang tersisa hanya risiko teknis (layanan dijeda atau menolak permintaan saat batas gratis terlewati). Isinya: yang diperiksa mesin, pemeriksaan manual, fakta yang cepat basi, syarat daftar, platform yang tidak cocok nol biaya, contoh fiktif, aplikasi tanpa data atau API, model beban sederhana, anggaran kinerja sebagai target, dan agen yang melanggar tanpa jejak.

## 2. UI, aliran, dan gaya tidak dikarang

Masalah: layar, aliran, gaya, dan persona ditulis agen tanpa jejak asal. Contoh lama bahkan menulis konteks persona ("di dapur", "koneksi seluler kadang lambat") yang tidak pernah dinyatakan operator.

Perbaikan:

- Tabel `Asal` (`Butir | Sumber`) di `UX.md` untuk setiap layar, aliran, dan `Gaya`; di `ux/PENGGUNA.md` untuk setiap persona.
- Sumber yang sah: `operator: <kata-kata operator, minimal 3 kata>`, `lingkup:L<n>` (butir berstatus `masuk` di `brief/LINGKUP.md`), atau `celah:C<n>` (celah `niat` di `CELAH.md` yang diselesaikan dengan bertanya atau bawaan berdampak rendah; riset ditolak).
- Wajib lengkap saat A4 selesai (UX) atau saat A4 selesai dengan `ux-depth: rinci` (persona).
- Aturan agen di `AGENTS.md`: UI, aliran, teks, dan gaya adalah niat; usulan ditawarkan sebagai opsi berlabel, bukan ditulis seolah sudah diputuskan.
- Contoh disesuaikan: persona dipangkas ke yang bisa dilacak ke asalnya, dan semua layar, aliran, serta gaya punya sumber.

## 3. Riset platform gratis tanpa kartu dan tanpa HP

Sumber halaman resmi, diakses 2026-12-10 (sebagian dari salinan tersimpan alat fetch bertanggal 2026-12-06 sampai 2026-12-09). Syarat daftar mengikuti aturan repo: `tidak` hanya bila dinyatakan eksplisit atau prosedur daftar lengkap dijelaskan.

| Kebutuhan | Penyedia | Batas gratis yang dicatat | Kartu | HP |
|---|---|---|---|---|
| Websocket dan realtime | Ably | 500 koneksi, 6 juta pesan per bulan, 500 kanal, 500 pesan per detik | tidak (eksplisit) | belum-dirinci |
| | Pusher Channels Sandbox | 100 koneksi, 200000 pesan per hari | belum-dirinci | belum-dirinci |
| | Supabase Realtime | 200 koneksi, 100 pesan per detik, payload 256 KB | belum-dirinci | belum-dirinci |
| | Firebase Realtime Database (Spark) | 100 koneksi, 1 GB, 10 GB unduhan per bulan | tidak (eksplisit) | belum-dirinci |
| Penyimpanan | Backblaze B2 | 10 GB gratis, egress gratis hingga 3 kali penyimpanan | tidak (prosedur lengkap) | tidak (prosedur lengkap) |
| | Cloudinary | 25 kredit per bulan | tidak (eksplisit) | belum-dirinci |
| | Firebase Cloud Storage | kuota hanya tercantum di Blaze; tidak tampak di Spark | | |
| Autentikasi | Auth0 | 25000 MAU; domain kustom butuh verifikasi kartu | tidak (eksplisit) | belum-dirinci |
| | Kinde | 10500 MAU; fitur telepon 10 SMS | tidak (eksplisit) | belum-dirinci |
| | Firebase Auth (Spark) | 50000 MAU; autentikasi telepon tidak gratis | tidak (eksplisit) | belum-dirinci |
| Server | Render Free | 750 jam per bulan, mati setelah 15 menit tanpa lalu lintas (pesan WebSocket menghitung), Postgres gratis kedaluwarsa 30 hari | belum-dirinci (ada petunjuk tidak langsung bahwa kartu opsional) | belum-dirinci |

Tidak cocok untuk nol biaya menurut halaman resmi: Hugging Face Docker Spaces (butuh paket berbayar; Static Spaces gratis), Koyeb (tidak ada paket komputasi gratis yang tercantum), Fly.io (kartu wajib; sudah ada di katalog), Appwrite (halaman harga tidak memuat batas Free sehingga tetap `belum-dirinci`).

Perubahan katalog: 31 fakta baru, satu pembaruan (`render-signup`), tujuh pola baru (`s-cf-ably`, `s-cf-pusher`, `s-cf-b2`, `s-cloudinary`, `s-auth0`, `s-kinde`, `s-render`), pembaruan `s-firebase` dan `s-supabase`, dan lapisan baru `realtime` di daftar lapisan. Kolom `Daftar` setiap pola dihitung validator dari fakta syarat daftarnya.

## Hasil eksekusi

| Pemeriksaan | Hasil |
|---|---|
| `python3 scripts/check.py all` | OK |
| Selftest mutasi | 282/282 terdeteksi (sebelumnya 268); 14 mutasi `ASAL` baru |
| Kontrol positif | 15/15 lolos; dua kontrol disesuaikan karena kini bergantung pada `Asal` |
| Scaffold dari templat dengan empat sub `rinci` | tidak ada galat |
| Layar bersumber butir di luar lingkup | ditolak (`ASAL`) |

## Batas

- Mesin memeriksa bahwa asal tercatat dan bentuknya sah, bukan bahwa kutipan operator benar-benar diucapkan. Agen yang mengarang kutipan `operator:` hanya tertangkap oleh pemeriksa independen atau saat Anda meninjau di K2.
- Tidak ada penyedia baru yang menyatakan "tanpa HP" secara eksplisit selain Backblaze (dari prosedur daftar); sisanya `belum-dirinci`. Cara pasti: mendaftar sendiri dan mencatat `operator-konfirmasi`.
- Cara menghubungkan Worker ke Backblaze B2, Ably, atau Render belum diverifikasi di katalog; hanya syarat daftar dan batas gratis yang dicatat.
- Hasil Pusher dan Render berasal dari halaman yang tidak menyebut kartu atau HP; ketiadaan pernyataan bukan bukti.
