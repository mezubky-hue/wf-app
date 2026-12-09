<!-- app: catatan-belanja -->
# Evaluasi frontend

Catatan: evaluasi pada contoh ini fiktif untuk memperlihatkan format; pada app nyata bukti harus hasil pemeriksaan sungguhan.

## Pemeriksaan
| ID | Pemeriksaan | Acuan | Hasil | Bukti |
|---|---|---|---|---|
| F1 | Satu rute per layar; akses sesuai auth API | konsistensi | lulus | Tiga layar S1 sampai S3 punya satu rute; semua sesi karena token |
| F2 | Komponen mencakup setiap keadaan layar dan ada di struktur | konsistensi | lulus | Keadaan tiap layar sama dengan UX; app.js ada di struktur |
| F3 | Setiap API aliran punya titik panggil di layar aliran itu | konsistensi | lulus | A1 sampai A3 punya titik panggil di layar aliran U1 sampai U3 |
| F4 | Cache dan polling valid; beban polling dalam kapasitas | STACK Kapasitas | lulus | Tanpa polling; cache hanya pada A1 yang GET |
| F5 | Berkas aset dalam anggaran aset | anggaran | lulus | 19 kB dari anggaran 50 kB |
| F6 | Anggaran kinerja dalam ambang baik Core Web Vitals | web.dev | lulus | LCP 2000 ms, INP 200 ms, CLS 0.1 pada atau di bawah ambang |
| F7 | Penempatan status klien; penyimpanan kredensial beralasan | OWASP API2 | lulus | Kredensial di memori, bukan penyimpanan lokal |
| F8 | Setiap komponen desain interaktif dipakai | ux/SISTEM | lulus | tombol, kotak-centang, kolom-isian, dan tautan dipakai |
| F9 | Setiap kode galat API punya perilaku UI | konsistensi | lulus | Kode 400, 401, 404, 429, 500 punya baris pada tabel Galat |
| F10 | Dukungan peramban ditinjau; rencana pengukuran untuk A7 | manual | lulus | Contoh fiktif: tiga peramban dijadwalkan diuji pada A7 |
