# QA: protokol celah, tanpa menebak (2026-12-10)

Cakupan: `AGENTS.md` (protokol celah), `templates/CELAH.md`, aturan `check_celah` di `scripts/check.py`, contoh `examples/catatan-belanja/CELAH.md`, `WORKFLOW.md`, `docs/method.md`, `README.md`, `prompts/start.md`.

## Penilaian gagasan

Usul: bila masukan pengguna kurang jelas, agen mencari praktik terbaik alih-alih berasumsi.

- **Baik** untuk celah yang jawabannya ada di dunia luar: fakta (batas, harga, sintaks) dan praktik (cara menjaga token, cara paginasi). Riset dengan sumber resmi atau standar menggantikan tebakan.
- **Buruk** bila dipakai untuk niat operator: tujuan, lingkup, jumlah pengguna, anggaran, tenggat, selera. Praktik terbaik tidak tahu kebutuhan operator; hasilnya tebakan yang terdengar resmi ("rata-rata aplikasi seperti ini punya 1000 pengguna").
- **Risiko lain:** sumber umum yang tidak cocok, sumber usang, dan keputusan berdampak besar yang lolos tanpa persetujuan.

Karena itu aturannya tidak "riset semua", tetapi diklasifikasi: `fakta` dan `praktik` diriset dengan sumber, `niat` ditanyakan, bawaan hanya untuk dampak rendah dan tetap terbuka sampai operator mengonfirmasi.

## Yang diterapkan

| Bagian | Isi |
|---|---|
| `AGENTS.md` | Bagian "Gaps: the gap protocol" dengan tiga jenis celah, larangan mengganti angka operator dengan angka "lazim", dan aturan sumber |
| `CELAH.md` per app | Kolom ID, Tahap, Celah, Jenis, Cara, Dampak, Sumber, Diakses, Keputusan, Status; wajib saat A0 selesai |
| Validator `check_celah` | Aturan di bawah |
| Dokumen | A0 di `WORKFLOW.md` memakai protokol ini menggantikan "assume and log", `docs/method.md`, README, `prompts/start.md` |

Aturan yang dicek mesin:

- Niat tidak boleh diselesaikan lewat riset.
- Celah berdampak tinggi tidak boleh diselesaikan lewat bawaan.
- Riset wajib bersumber https; dampak tinggi wajib dua host berbeda.
- Tanggal akses riset valid, tidak di masa depan, dan dalam `fact-max-age-days`.
- Cara selain riset tidak boleh mengaku bersumber.
- Keputusan wajib tertulis untuk celah terkonfirmasi dan bawaan.
- Celah berdampak sedang atau tinggi tidak boleh masih terbuka pada tahap yang sudah selesai.
- Tabel kosong hanya sah dengan pernyataan "Tidak ada celah".

## Hasil eksekusi

| Pemeriksaan | Hasil |
|---|---|
| `python3 scripts/check.py all` | OK |
| Selftest mutasi | 268/268 terdeteksi (sebelumnya 247) |
| Kontrol positif | 15/15 lolos (sebelumnya 13); baru: tanpa celah dengan pernyataan eksplisit, dan riset berdampak tinggi dengan dua host |
| Scaffold dari templat (termasuk `CELAH.md`) | tidak ada galat |
| Contoh pada `--asof` 2026-12-10 | OK |
| Contoh pada `--asof` 2027-02-15 | fakta basi ditolak, seperti seharusnya |
| Status git setelah QA | bersih; commit terakhir di remote sama dengan lokal (lihat laporan penutup) |

## Batas

- Mesin memeriksa bentuk dan jenis penanganan, bukan benar tidaknya klasifikasi. Agen bisa menandai niat sebagai praktik. Pemeriksa independen dan K1 yang menilai.
- "Sumber resmi atau standar" tidak diperiksa mesin; hanya bahwa URL https ada dan, untuk dampak tinggi, ada dua host.
- Agen yang tidak mencatat celah sama sekali tidak terlihat oleh mesin; pencegahnya adalah aturan di `AGENTS.md` dan pemeriksa independen.
- Pada sesi tanpa operator, bawaan berdampak rendah tetap boleh; semuanya tercatat sehingga operator bisa menolak pada checkpoint berikutnya.
