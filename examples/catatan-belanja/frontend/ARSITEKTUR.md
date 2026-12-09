<!-- app: catatan-belanja -->
# Arsitektur frontend

Catatan: contoh fiktif untuk memperlihatkan format.

## Rute
| Rute | Layar | Akses |
|---|---|---|
| / | S1 | sesi |
| /tambah | S2 | sesi |
| /selesai | S3 | sesi |

## Komponen
| Berkas | Komponen | Layar | Keadaan | Pakai |
|---|---|---|---|---|
| app.js | DaftarBelanja | S1 | normal, kosong, memuat, galat | daftar-item, kotak-centang, tautan, banner-galat |
| app.js | FormItem | S2 | normal, galat | kolom-isian, tombol, banner-galat |
| app.js | DaftarSelesai | S3 | normal, kosong, galat | daftar-item, tombol, tautan |

## Data
| Layar | API | Pemicu | Cache |
|---|---|---|---|
| S1 | A1 | muat | waktu:10detik |
| S1 | A3 | aksi | tidak |
| S2 | A2 | aksi | tidak |
| S3 | A1 | muat | tidak |
| S3 | A3 | aksi | tidak |

## Status
| Data | Tempat | Alasan |
|---|---|---|
| kredensial akses | memori | Token dimasukkan sekali per sesi dan tidak disimpan di penyimpanan peramban agar tidak terbaca skrip lain |
| daftar item | server | Sumber kebenaran ada di basis data; klien hanya memegang salinan sementara |
| isian form | memori | Hilang saat halaman ditutup; cukup untuk satu item |

## Galat
| Kode | Perilaku UI | Layar |
|---|---|---|
| 400 | Pesan di bawah kolom yang salah dan isian form tetap | S2 |
| 401 | Banner token salah dan kolom token dikosongkan | S1 |
| 404 | Pesan item tidak ditemukan lalu daftar dimuat ulang | S3 |
| 429 | Banner coba lagi sebentar dengan tombol muat ulang | S1 |
| 500 | Banner galat umum dengan tombol coba lagi | S1 |

## Aset
| Berkas | kB |
|---|---|
| index.html | 3 |
| app.js | 12 |
| gaya.css | 4 |

## Anggaran
| Metrik | Nilai | Satuan | Sumber |
|---|---|---|---|
| aset-total | 50 | kB | operator |
| lcp | 2000 | ms | cwv |
| inp | 200 | ms | cwv |
| cls | 0.1 | rasio | cwv |

## Dukungan
| Lingkungan | Cara uji |
|---|---|
| Peramban versi terbaru: Chrome, Firefox, Safari | Uji manual di tiga peramban pada tahap A7 |
