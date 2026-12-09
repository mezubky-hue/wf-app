# QA: sub workflow backend (2026-12-10)

Cakupan: `sub/backend/`, aturan backend di `scripts/check.py`, contoh `examples/catatan-belanja/backend/`, pengaturan `backend-depth` dan `page-max`, perubahan dokumen.

## Hasil eksekusi

| Pemeriksaan | Hasil |
|---|---|
| `python3 scripts/check.py all` | OK |
| Selftest mutasi | 164/164 terdeteksi (sebelumnya 110) |
| Kontrol positif | 8/8 lolos (sebelumnya 7); baru: `backend-depth ringkas` tanpa folder backend |
| Contoh `catatan-belanja` dengan `backend-depth: rinci` | lolos; BLUEPRINT Galat disesuaikan (400 dan 429 ditambahkan) |

## Probe di luar tes bawaan

| Kasus | Hasil |
|---|---|
| Dua peran tanpa 403 pada endpoint non-publik | ditolak (`KONTRAK`) |
| Entitas baru di DATA yang tidak ada di BLUEPRINT | ditolak (`DATA`); probe ini awalnya dimaksudkan sebagai relasi valid dan salah rancang, perilaku validator sudah benar |
| Daftar origin `https://` pada CORS | lolos |
| Desimal berkoma (`50,0`) pada perkiraan MB | ditolak (`DATA`) |
| Batas laju `0/menit` | ditolak (`KONTRAK`) |

## Yang dicek mesin

Paritas dengan BLUEPRINT (entitas, kolom, indeks, id endpoint, daftar galat, nama rahasia), kunci utama dan relasi, ukuran data (baris dikali byte, dibandingkan dengan puncak Kapasitas satuan MB), berkas migrasi ada di struktur, idempotensi menurut metode, batas laju, ukuran halaman terhadap `page-max`, kode galat wajib per endpoint, masukan berbatas, matriks akses dan pemeriksaan objek, sepuluh risiko OWASP dengan judul persis, CORS tanpa wildcard, transport https, komponen pembatas laju ada di STACK atau `kode-aplikasi`.

## Batas

- Mesin memeriksa keberadaan dan konsistensi, bukan mutu isi kendali. Teks kendali minimal enam kata, dan kecukupannya dinilai pemeriksa independen.
- B11 hanya membuktikan teks migrasi dan cadangan ada; uji pemulihan nyata ada di A7.
- B12 (perilaku saat batas tercapai dan pencatatan) sepenuhnya manual.
- Ukuran data memakai perkiraan operator (baris puncak dan byte per baris); mesin hanya memastikan hitungannya benar dan tidak melebihi kapasitas A2.
- Contoh bersifat fiktif. Sumber: OWASP API Top 10 2023, RFC 9110 bagian 9.2.2 dan RFC 6585 bagian 4 (salinan tersimpan alat fetch, tanggal 2026-12-08).
