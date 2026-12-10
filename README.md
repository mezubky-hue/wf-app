# wf-app

Workflow pembuat aplikasi untuk agen atau model AI apa pun. Anda menentukan stack, kerangka, gambaran UI/UX dalam teks, aliran, target deploy, dan mode biaya; agen memverifikasi fakta penyedia dari sumber resmi, menyusun rencana, membangun, menguji, lalu merilis atas persetujuan Anda.

Instruksi untuk agen berbahasa Inggris agar efisien; semua hasil yang dibaca manusia berbahasa Indonesia (`output-language`, default `id`).

## Prinsip

- **Fakta, bukan contoh.** Nama penyedia di repo ini hanyalah contoh. Batas, harga, kebijakan, dan perintah CLI wajib diambil dari sumber resmi dengan URL dan tanggal akses; fakta lebih tua dari `fact-max-age-days` (default 30) harus diperiksa ulang. Tidak terverifikasi berarti ditandai dan tidak boleh dipakai untuk klaim biaya.
- **Pilihan Anda dijaga.** Yang ditetapkan di brief (`lapisan: nama`) tidak diganti diam-diam; bila bentrok dengan fakta atau biaya, agen melaporkan opsi dan Anda yang memutuskan.
- **Biaya adalah gerbang.** Mode `zero`, `low`, `full`, atau `custom`; validator memeriksa kendali biaya tiap komponen, estimasi bulanan, dan rasio batas terhadap beban puncak (`headroom`).
- **UI/UX sebagai teks.** Layar, keadaan, aliran, dan navigasi ditulis sebelum kode; layar atau endpoint yatim ditolak.
- **Tanpa kartu dan tanpa HP.** `no-card` dan `no-phone` (default `yes`) mewajibkan setiap komponen gratis mengutip fakta syarat daftar. `tidak` hanya bila sumber resmi menyatakannya atau menguraikan prosedur daftar lengkap tanpa item itu; diam berarti `belum-dirinci`. Anda bisa mengonfirmasi sendiri lewat pendaftaran (`operator-konfirmasi`).
- **Tanpa menebak.** Titik yang tidak jelas dicatat di `CELAH.md` dan ditangani menurut jenisnya: fakta dan praktik diriset dengan sumber resmi atau standar (URL dan tanggal), sedangkan niat Anda (tujuan, lingkup, pengguna, anggaran, selera) ditanyakan, tidak diriset. Bawaan hanya boleh berdampak rendah dan tetap terbuka sampai Anda konfirmasi. Aturannya ada di `AGENTS.md` (protokol celah) dan dicek `check.py`.
- **Sub workflow brief.** Dengan `brief-depth: rinci`, tahap A0 menjalankan [sub workflow brief](sub/brief/WORKFLOW.md): pengguna dan lingkup (termasuk yang sengaja di luar lingkup), kriteria keberhasilan berangka, asumsi dengan pemilik dan dampak, serta model beban yang dihitung mesin dari tindakan pengguna. Kapasitas di STACK dan ukuran data di backend wajib menutup hasil hitung itu, sehingga angka tidak lagi ditebak.
- **Sub workflow UI/UX.** Dengan `ux-depth: rinci`, tahap A4 menjalankan [sub workflow UX](sub/ux/WORKFLOW.md): persona dan tugas, sistem desain (warna, kontras yang dihitung mesin menurut WCAG 2.2, tipografi, jarak, titik henti, komponen, interaksi), wireframe teks per layar dengan keadaan dan teks nyata, serta evaluasi aksesibilitas E1-E12. `python3 scripts/check.py contrast #RRGGBB #RRGGBB` menghitung rasio kontras.
- **Sub workflow backend.** Dengan `backend-depth: rinci`, tahap A3 menjalankan [sub workflow backend](sub/backend/WORKFLOW.md): model data dengan kunci, relasi, dan ukuran yang dihitung dari baris dikali byte lalu dibandingkan dengan kapasitas A2, migrasi dengan jalan balik, kontrak API (idempotensi sesuai RFC 9110, batas laju, ukuran halaman, kode galat lengkap, masukan berbatas), matriks keamanan dengan sepuluh risiko OWASP API Top 10 2023, serta evaluasi B1-B12.
- **Sub workflow frontend.** Dengan `frontend-depth: rinci`, tahap A5 menjalankan [sub workflow frontend](sub/frontend/WORKFLOW.md): satu rute per layar, komponen yang menutup setiap keadaan layar, titik panggil untuk setiap API aliran, cache dan polling dengan beban yang dihitung terhadap kapasitas, penempatan status dan kredensial, perilaku UI untuk setiap kode galat API, serta anggaran aset dan kinerja menurut ambang Core Web Vitals.
- **Multi-berkas.** Struktur proyek harus berupa beberapa berkas, bukan satu berkas.

## Mulai

1. Salin prompt "Build an app" dari [`prompts/start.md`](prompts/start.md), isi brief Anda, kirim ke agen.
2. Agen membaca [`AGENTS.md`](AGENTS.md) lalu [`WORKFLOW.md`](WORKFLOW.md) dan bekerja di `apps/<slug>/`.
3. Anda memutuskan di tiga titik: K1 (stack, biaya, kapasitas), K2 (blueprint dan UX), K3 (rilis dan deploy).

## Alur

| Tahap | Hasil |
|---|---|
| A0 Brief | Tujuan, beban, pilihan tetap, target deploy |
| A1 Facts | Fakta penyedia bersumber dan bertanggal |
| A2 Stack | Komponen, kendali biaya, kapasitas, risiko |
| A3 Blueprint | Struktur berkas, data, API, nama rahasia |
| A4 UX text | Layar, aliran, navigasi, gaya, aksesibilitas |
| A5 Plan | Rencana deploy bersumber dan irisan kerja |
| A6 Build | Aplikasi dibangun per irisan dengan tes |
| A7 Verify | Gerbang tes, build, biaya, rahasia, smoke |
| A8 Release | Deploy hanya setelah K3 dan persetujuan eksplisit |

## Mode biaya

Lihat [`docs/method.md`](docs/method.md#cost-modes). Contoh `zero`: setiap komponen berbiaya 0, paket gratis atau mandiri, dan memiliki kendali `batas-keras`, `jeda-otomatis`, atau `tanpa-kartu` yang didukung fakta.

## Validasi

```bash
python3 scripts/check.py all                       # repo, katalog, contoh, selftest mutasi
python3 scripts/check.py app apps/<slug>           # satu app; kesegaran fakta dihitung dari hari ini
```

Hanya butuh Python 3 (stdlib). Contoh lengkap sampai A5: [`examples/catatan-belanja`](examples/catatan-belanja) (fiktif; keputusan di dalamnya bukan keputusan nyata). Pola stack zero cost: [`catalog/stacks.md`](catalog/stacks.md). Cache fakta: [`catalog/facts.md`](catalog/facts.md) (per 2026-12-07, wajib diperiksa ulang bila tua). Metode: [`docs/method.md`](docs/method.md); sumber: [`docs/techniques.md`](docs/techniques.md); laporan QA: `qa/reports/`.

Rahasia tidak pernah disimpan di repo: hanya nama. Validator memindai pola kunci, token, dan URL berkredensial.
