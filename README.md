# wf-app

Workflow pembuat aplikasi untuk agen atau model AI apa pun. Anda menentukan stack, kerangka, gambaran UI/UX dalam teks, aliran, target deploy, dan mode biaya; agen memverifikasi fakta penyedia dari sumber resmi, menyusun rencana, membangun, menguji, lalu merilis atas persetujuan Anda.

Instruksi untuk agen berbahasa Inggris agar efisien; semua hasil yang dibaca manusia berbahasa Indonesia (`output-language`, default `id`).

## Prinsip

- **Fakta, bukan contoh.** Nama penyedia di repo ini hanyalah contoh. Batas, harga, kebijakan, dan perintah CLI wajib diambil dari sumber resmi dengan URL dan tanggal akses; fakta lebih tua dari `fact-max-age-days` (default 30) harus diperiksa ulang. Tidak terverifikasi berarti ditandai dan tidak boleh dipakai untuk klaim biaya.
- **Pilihan Anda dijaga.** Yang ditetapkan di brief (`lapisan: nama`) tidak diganti diam-diam; bila bentrok dengan fakta atau biaya, agen melaporkan opsi dan Anda yang memutuskan.
- **Biaya adalah gerbang.** Mode `zero`, `low`, `full`, atau `custom`; validator memeriksa kendali biaya tiap komponen, estimasi bulanan, dan beban puncak terhadap batas. Margin yang sempit tidak memblokir: ia ditulis jujur sebagai `ketat` di README app. Hanya puncak di atas batas yang ditolak.
- **Jujur dan tidak memaksakan.** Tabel `Kebutuhan` di `STACK.md` menjawab setiap lapisan `ya` atau `tidak` dengan asal atau alasan. Satu komponen cukup bila hanya satu lapisan yang dibutuhkan; komponen tanpa kebutuhan dan kebutuhan tanpa komponen ditolak. Katalog hanya menyediakan pilihan, bukan kewajiban.
- **README app dengan batasan di awal.** Setiap app yang sudah dibangun (A6) punya `README.md` yang bagian pertamanya "Batasan dan estimasi": batas dari STACK, estimasi puncak, persentase terpakai, `aman` atau `ketat`, dan akibat bila terlewati, ditambah estimasi kinerja. Angkanya dihitung dan dicek mesin.
- **Preferensi elemen UI.** [`catalog/elemen.md`](catalog/elemen.md) memuat pilihan kerangka CSS, komponen, ikon, font, interaksi, dan grafik, masing-masing dengan pilihan tanpa pustaka sebagai bawaan. Preferensi Anda ditulis di BRIEF (`- elemen-css: tailwind`) dan mengikat; pustaka lain hanya masuk dengan asal yang tercatat.
- **UI/UX sebagai teks.** Layar, keadaan, aliran, dan navigasi ditulis sebelum kode; layar atau endpoint yatim ditolak.
- **Tanpa kartu dan tanpa HP.** `no-card` dan `no-phone` (default `yes`) mewajibkan setiap komponen gratis mengutip fakta syarat daftar. `tidak` hanya bila sumber resmi menyatakannya atau menguraikan prosedur daftar lengkap tanpa item itu; diam berarti `belum-dirinci`. Anda bisa mengonfirmasi sendiri lewat pendaftaran (`operator-konfirmasi`).
- **Tanpa menebak.** Titik yang tidak jelas dicatat di `CELAH.md` dan ditangani menurut jenisnya: fakta dan praktik diriset dengan sumber resmi atau standar (URL dan tanggal), sedangkan niat Anda (tujuan, lingkup, pengguna, anggaran, selera) ditanyakan, tidak diriset. Bawaan hanya boleh berdampak rendah dan tetap terbuka sampai Anda konfirmasi. Aturannya ada di `AGENTS.md` (protokol celah) dan dicek `check.py`.
- **UI dan alur tidak dikarang.** Setiap layar, aliran, gaya visual, dan persona wajib punya asal di tabel `Asal` (`UX.md` dan `ux/PENGGUNA.md`): kata-kata Anda (`operator: ...`), butir lingkup yang masuk di brief (`lingkup:L1`), atau celah niat di `CELAH.md` (`celah:C1`). Butir tanpa asal ditolak saat A4 selesai.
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

## Batasan

Dengan mode `zero`, tidak ada biaya yang perlu dikhawatirkan. Yang tersisa hanya risiko teknis: layanan gratis bisa dijeda atau menolak permintaan saat batasnya terlewati, dan perilakunya berbeda per penyedia. Semua batasan di bawah sengaja ditulis di sini, bukan diulang di setiap laporan.

- **Yang diperiksa mesin.** `check.py` memeriksa struktur, keterlacakan antar berkas, dan hitungan (kontras, ukuran data, beban, polling). Ia tidak memeriksa apakah isi sebuah fakta benar-benar tertulis di halaman sumbernya, mutu teks (kendala, wireframe, perilaku UI), atau ketepatan klasifikasi celah. Itu dinilai pemeriksa independen dan keputusan Anda di K1 sampai K3.
- **Pemeriksaan manual.** Beberapa poin evaluasi tidak bisa dihitung mesin (R8-R10 di brief, sebagian E di UX, B12 di backend, F10 di frontend) dan butuh pemeriksa independen atau Anda.
- **Fakta cepat basi.** Batas gratis berubah. Fakta lebih tua dari 30 hari wajib diambil ulang. Sebagian halaman dibaca dari salinan tersimpan alat fetch, tanggalnya dicatat.
- **Tanpa kartu dan tanpa HP.** Hampir tidak ada penyedia yang menyatakan "tanpa HP" secara eksplisit; kebanyakan berstatus `belum-dirinci`. Cara paling pasti adalah mendaftar sendiri dan mencatatnya sebagai `operator-konfirmasi`. Pendaftaran nyata bisa menambah verifikasi anti-penyalahgunaan.
- **Perlu diverifikasi sendiri.** Val Town menyatakan berhenti pada 10 Januari 2027, jadi jangan dipilih untuk app baru. Model embedding bawaan Supabase Edge Functions yang tertulis di dokumentasi adalah gte-small (bahasa Inggris, 512 token); bge-small tidak ditemukan di sana, tetapi bge-small tersedia di Cloudflare Workers AI. Ketersediaan pgvector pada paket Free Supabase tidak dinyatakan di halaman ekstensinya. Atlas Vector Search di M0 belum dirinci di halaman ikhtisar. Pilihan elemen UI yang lisensinya tidak tertulis di halaman dokumentasi (Tailwind, daisyUI, Alpine.js, Chart.js, shadcn/ui) ditandai `belum-dirinci`; cek repositorinya sebelum dipakai.
- **Platform yang tampak tidak cocok untuk nol biaya** (menurut halaman resmi pada 2026-12-10): Firebase Cloud Storage tidak tampak tersedia di paket Spark, Docker Spaces di Hugging Face butuh paket berbayar, Koyeb tidak mencantumkan paket gratis, dan Fly.io mewajibkan kartu. Periksa ulang sebelum memutuskan.
- **Contoh fiktif.** Satu-satunya contoh (`catatan-belanja`) fiktif dan berhenti di A5. Belum ada app nyata yang dibangun sampai rilis lewat workflow ini; perintah deploy dikutip dari dokumentasi tetapi belum dijalankan.
- **Aplikasi statis.** Bila `Kebutuhan` menjawab `data` dan `runtime` tidak, gerbang A3 tidak lagi menuntut baris Data dan API; sebuah app statis (hanya frontend dan ci-cd) sudah lolos sampai A5 dalam uji. Sub workflow backend dan frontend yang rinci mengandaikan data dan API, jadi untuk app statis pakai `ringkas`; kombinasinya belum diuji.
- **Model beban sederhana.** Beban dihitung dari angka yang Anda tulis; lonjakan sesaat dan pertumbuhan pengguna tidak dimodelkan. Angka yang salah menghasilkan hasil yang salah tetapi konsisten, sehingga asumsi berdampak tinggi harus Anda konfirmasi.
- **Anggaran kinerja adalah target** sampai diukur pada perangkat nyata di A7.
- **Agen yang melanggar aturan tanpa jejak.** Agen yang tidak mencatat celah atau mengarang UI tanpa menulis asalnya tidak tertangkap mesin; pencegahnya adalah aturan di `AGENTS.md` dan pemeriksa independen.
