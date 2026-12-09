# QA: sub workflow UI/UX (2026-12-09)

Cakupan: `sub/ux/`, aturan UX di `scripts/check.py`, contoh `examples/catatan-belanja/ux/`, perubahan dokumen.

## Hasil eksekusi

| Pemeriksaan | Hasil |
|---|---|
| `python3 scripts/check.py all` | OK |
| Selftest mutasi | 110/110 terdeteksi (sebelumnya 73) |
| Kontrol positif | 7/7 lolos (sebelumnya 5) |
| `check.py contrast '#767676' '#FFFFFF'` | 4.54 (lantai dibulatkan ke bawah, tidak ke atas) |
| Contoh `catatan-belanja` dengan `ux-depth: rinci` | lolos, A0-A5 selesai |

## Probe di luar tes bawaan

| Kasus | Hasil |
|---|---|
| Warna latar sama dengan teks | ditolak (`EVAL`, `KONTRAS`) |
| Rasio memakai koma desimal | ditolak (`KONTRAS`) |
| Token warna ganda | ditolak (`KONTRAS`) |
| Komponen ganda | ditolak (`KOMP`) |
| Judul `## S1` tanpa nama | ditolak (`KOMP`, `WIRE`) |
| Klaim `teks-besar` tanpa token tipografi yang memenuhi syarat | ditolak |
| Baris `|` di dalam blok kode wireframe | lolos (disengaja, blok kode dikecualikan) |

## Temuan yang sudah diperbaiki

- Klaim teks besar bisa dipakai untuk menurunkan ambang kontras tanpa dasar. Sekarang wajib merujuk token tipografi yang benar-benar besar.
- Konversi luminans memakai ambang 0.04045 sesuai glosarium WCAG 2.2, bukan 0.03928.
- Rasio ditampilkan dengan pembulatan ke bawah agar 4.499 tidak tampil sebagai 4.5.

## Batas

- Mesin hanya memeriksa yang bisa dihitung: kontras, ukuran target, tipografi, jarak, titik henti 320 px, keberadaan keadaan fokus dan gerak.
- E5, E7, E8, E11, E12 (urutan fokus, label, bahasa, konsistensi, kejelasan galat) butuh pemeriksa independen. Validator hanya memastikan ada bukti tertulis, bukan benarnya.
- Kontras dihitung dari token hex di dokumen, bukan dari app yang dirender.
- Contoh bersifat fiktif. Sumber W3C dibaca 2026-12-09, tercatat di `docs/techniques.md`.
