# QA: Kebutuhan, elemen UI, README app, katalog diperluas

Tanggal: 2026-12-11. Ruang lingkup: perubahan setelah commit `eb3139e`.

## Yang berubah
- **Katalog fakta:** 37 baris baru bertanggal 2026-12-10 (Val Town, Supabase Functions dan Storage, embedding gte-small, Upstash Vector, QStash, Workflow, Atlas M0, Workers AI, Vectorize) dan 24 baris elemen UI.
- **Pola stack:** tujuh baru (`s-cf-saja`, `s-supabase-fn`, `s-supabase-cari`, `s-cf-ai-vec`, `s-cf-upstash-vec`, `s-cf-qstash`, `s-valtown`). `s-cf-saja` adalah pola satu komponen tanpa basis data.
- **Katalog elemen:** `catalog/elemen.md`, 15 pilihan di enam kategori; setiap kategori punya pilihan tanpa pustaka.
- **Kebutuhan:** tabel di STACK; setiap lapisan dijawab `ya` atau `tidak` dengan asal atau alasan; komponen harus sama dengan lapisan `ya`.
- **Elemen di app:** preferensi operator di BRIEF (`- elemen-<kategori>: nama`) mengikat; pilihan dicatat di `ux/SISTEM.md` Elemen.
- **README app:** bagian pertama "Batasan dan estimasi", angkanya dihitung mesin; margin sempit ditulis `ketat`, tidak memblokir.
- **Gerbang A3:** baris Data dan API tidak dituntut bila Kebutuhan menjawab `data` dan `runtime` tidak.

## Hasil
- `python3 scripts/check.py all`: lolos. Selftest 319 dari 319 mutasi terdeteksi, 19 dari 19 kontrol positif lolos (sebelumnya 282 dan 15).
- Kontrol baru: margin sempit yang diungkap lolos; elemen di luar katalog yang disebut operator lolos; puncak tepat di bawah batas lolos; app statis (hanya frontend dan ci-cd) lolos.

## Temuan saat QA dan perbaikannya
| # | Temuan | Perbaikan |
|---|---|---|
| 1 | Preferensi yang hanya menyebut kata kategori (`css`) cocok dengan pilihan apa pun di kategori itu karena id memuat kata itu | Pencocokan memakai bagian nama id (`tailwind`, `lucide`) atau nama kustom; kata kategori saja ditolak. Mutasi baru. |
| 2 | Pemeriksaan headroom lama memblokir margin sempit padahal maksud operator adalah mengungkapkan batas, bukan menolak | Hanya puncak di atas batas yang ditolak; rasio di bawah headroom menjadi `ketat` di README. Mutasi lama diganti dua mutasi. |
| 3 | Gerbang A3 menolak app tanpa data atau API | Dilonggarkan oleh Kebutuhan; app statis diuji sebagai kontrol. |
| 4 | Mutasi dan kontrol lama gagal karena README, Kebutuhan, dan Elemen baru | Fixture diperbarui (`_keb_plain`, `_static`). |

## Uji di luar selftest
- Scaffold app baru dari semua templat: tanpa galat (templat kosong diterima sebagai draf).
- Preferensi `tailwind` dengan pilihan `e-css-tailwind` dan asal operator: lolos.

## Batas
- Mesin memeriksa bentuk dan keterlacakan, bukan benarnya klasifikasi kebutuhan atau kelayakan pilihan elemen.
- Fakta baru dibaca dari halaman resmi; sebagian dari salinan tersimpan alat fetch (tanggal 2026-12-09 atau 2026-12-10). Lisensi yang tidak tertulis di halaman dokumentasi dicatat `belum-dirinci`.
- bge-small di Supabase tidak ditemukan di dokumentasi resmi (yang ada gte-small); pgvector pada paket Free dan Atlas Vector Search di M0 belum dirinci. Dicatat apa adanya.
- App statis dengan sub workflow backend atau frontend `rinci` belum diuji.
- Contoh `catatan-belanja` tetap fiktif dan berhenti di A5.
