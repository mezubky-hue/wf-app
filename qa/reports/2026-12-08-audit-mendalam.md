# QA mendalam: wf-app

Tanggal: 2026-12-08 | Lingkup: validator, aturan biaya, katalog fakta, contoh, dokumen | Pendekatan: probe kasus tepi di luar mutasi bawaan, verifikasi ulang sampel fakta ke sumber resmi, perbaikan, tes regresi.

## Hasil akhir

`python3 scripts/check.py all`: repo, katalog, contoh OK; selftest 63/63 mutasi terdeteksi (sebelumnya 53), 3/3 kontrol lolos (ditambah kontrol "app di luar repo tidak boleh crash").

## Temuan dan perbaikan

| # | Tingkat | Temuan | Perbaikan | Uji regresi |
|---|---|---|---|---|
| 1 | tinggi | Fakta contoh tidak memakai batas paling ketat: D1 Free dibatasi 500 MB per database (halaman Limits), bukan hanya 5 GB total (halaman harga); batas 50 query per invokasi tidak tercatat | Katalog dan contoh memakai kedua batas; kapasitas dihitung terhadap 500 MB dan 50 query; aturan baru di `docs/method.md`: kumpulkan semua batas dari semua halaman dan pakai yang paling ketat | Contoh lolos dengan rasio 10x dan 16x |
| 2 | tinggi | Celah biaya: komponen `mandiri` pada lapisan data dengan USD 0 dan tanpa fakta lolos di mode zero (mis. VPS berbayar dilabeli mandiri) | Infrastruktur mandiri (runtime, data, cache, storage, queue) wajib mengutip fakta tempat berjalan dan batasnya | mutasi "self-run data layer without fact" |
| 3 | sedang | Paket `berbayar` dengan USD 0 dan paket `gratis` dengan USD lebih dari 0 lolos di mode low | Paket gratis dan mandiri wajib 0; berbayar wajib lebih dari 0 | 2 mutasi |
| 4 | sedang | Rahasia di `.env` dan `.dev.vars` tidak terpindai (pemindai hanya melihat ekstensi) | Semua berkas teks di folder app dipindai berdasarkan isi (batas 1 MB, biner dilewati) | 2 mutasi |
| 5 | sedang | Nama platform deploy dicocokkan sebagai substring ("Cloud" lolos); nama pilihan operator juga longgar ("D" cocok dengan "Cloudflare D1") | Platform deploy harus persis sama dengan nama komponen; pilihan operator dicocokkan pada batas kata | 2 mutasi |
| 6 | sedang | `check.py app <dir>` crash (ValueError) untuk folder di luar repo | Jalur relatif aman | kontrol selftest baru |
| 7 | rendah | `--asof` tidak valid diabaikan diam-diam sehingga memakai hari ini | Keluar dengan kode 2 dan pesan jelas | uji manual |
| 8 | rendah | App tanpa komponen frontend atau runtime lolos | Kode `LAPISAN` pada A2 | mutasi |
| 9 | rendah | Angka dengan pemisah ribuan pada Nilai fakta menghasilkan pesan kapasitas yang menyesatkan | Fakta ditolak langsung dengan pesan "angka polos" | mutasi |
| 10 | rendah | K2 oleh `auto` pada mode checkpoint tidak ditandai (hanya K1) | Keduanya diperiksa | mutasi |

## Verifikasi ulang sampel fakta (2026-12-08)

| Fakta | Hasil |
|---|---|
| Netlify Free: 300 kredit per bulan, jeda saat habis, semua proyek ikut dijeda; 20 kredit per GB; 15 kredit per deploy; Personal USD 9 dengan 1000 kredit | Cocok dengan katalog |
| D1 Free: 500 MB per database, 50 query per invokasi, 10 database | Batas 500 MB dan 50 query tidak ada di katalog sebelumnya: ditambahkan (temuan 1). Halaman Limits tidak membahas batas harian maupun perilaku saat terlampaui |
| Supabase: dua proyek gratis (lintas organisasi; proyek yang dijeda tidak dihitung) | Cocok; aturan jeda karena tidak aktif tidak tercantum di halaman billing, hanya di halaman harga (sumber yang dikutip katalog); rujuk halaman Project Pausing sebelum dipakai |

Beberapa halaman disajikan dari salinan tersimpan alat fetch (tertulis pada catatan hasil, bertanggal 2026-12-07 sampai 2026-12-08); tanggal akses di katalog tetap mengikuti hari akses saya.

## Pemeriksaan yang lolos tanpa perubahan

Kesegaran fakta (contoh ditandai basi bila diukur 2027-02-01: 14 temuan), tautan dan jangkar dokumen, urutan tahap, kunci defaults, pengelolaan K1 sampai K3, struktur multi-berkas, keterlacakan aliran ke API ke irisan, kontrol positif rilis penuh.

## Batas yang tetap berlaku

- Kendali `batas-keras`, `jeda-otomatis`, dan `tanpa-kartu` hanya diperiksa keberadaannya dan adanya fakta yang dikutip, bukan isi fakta; kebenaran semantiknya perlu pemeriksa independen (A1) dan operator (K1).
- Nilai di katalog dan contoh adalah cache bertanggal; `fact-max-age-days` memaksa pemeriksaan ulang, tetapi validator tidak memanggil penyedia.
- Perintah Wrangler pada contoh dikutip dari dokumentasi dan belum dijalankan.
- `all` mengukur kesegaran dari tanggal `diperiksa` tiap app agar kesehatan repo tidak membusuk; untuk pemakaian nyata jalankan `check.py app apps/<slug>` (memakai hari ini).
