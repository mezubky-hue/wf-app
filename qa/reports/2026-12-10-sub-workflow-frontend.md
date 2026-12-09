# QA: sub workflow frontend (2026-12-10)

Cakupan: `sub/frontend/`, aturan frontend di `scripts/check.py`, contoh `examples/catatan-belanja/frontend/`, pengaturan `frontend-depth`, dokumen.

Alasan ada: UX menjelaskan apa yang dilihat pengguna dan backend menjelaskan server; sub workflow ini memastikan setiap layar, keadaan, API aliran, dan kode galat punya pemilik di sisi klien.

## Hasil eksekusi

| Pemeriksaan | Hasil |
|---|---|
| `python3 scripts/check.py all` | OK |
| Selftest mutasi | 208/208 terdeteksi (sebelumnya 164) |
| Kontrol positif | 10/10 lolos (sebelumnya 8); baru: `frontend-depth ringkas` tanpa folder, dan polling 60 detik yang masih dalam kapasitas |
| Contoh `catatan-belanja` dengan `frontend-depth: rinci` | lolos |

## Temuan saat QA

- Mutasi "beban polling melebihi kapasitas" awalnya tidak terdeteksi karena contoh memang cukup lapang: 6 pengguna dengan polling 10 detik menjadi 17280 permintaan per hari, dan (2000 + 17280) x 2 masih di bawah 100000. Validator benar, mutasinya yang salah; sekarang mutasi juga menaikkan jumlah pengguna menjadi 60, dan ada mutasi terpisah untuk jumlah pengguna yang tidak tertulis.

## Yang dicek mesin

Satu rute per layar UX dan akses `sesi` bila datanya memakai API non-publik; berkas komponen ada di struktur; gabungan keadaan komponen sama dengan keadaan layar UX; setiap komponen desain interaktif dari `ux/SISTEM.md` terpakai; setiap API pada aliran punya titik panggil di layar aliran itu; pemicu dan cache valid (polling minimal 10 detik, hanya GET, hanya GET yang boleh di-cache); beban polling (pengguna x 28800 / n) ditambahkan ke puncak lalu dikali `headroom` dan dibandingkan dengan batas `permintaan/hari`; kredensial di penyimpanan lokal wajib beralasan; setiap kode galat BLUEPRINT punya perilaku UI pada layar berkeadaan `galat`; jumlah aset tidak melebihi anggaran; LCP, INP, dan CLS tidak melebihi ambang baik.

## Batas

- Anggaran adalah target. Pengukuran pada perangkat nyata baru terjadi di A7; mesin hanya memastikan angkanya tertulis dan tidak melebihi ambang.
- Asumsi beban polling: 8 jam aktif per pengguna per hari, dan jumlah pengguna dari baris `pengguna:` di BRIEF.
- F10 (dukungan peramban dan rencana pengukuran) sepenuhnya manual.
- Mesin tidak menilai mutu teks perilaku UI, hanya panjang minimal empat kata dan keberadaannya.
- Contoh fiktif. Ambang Core Web Vitals dari web.dev (salinan tersimpan alat fetch, 2026-12-09).
