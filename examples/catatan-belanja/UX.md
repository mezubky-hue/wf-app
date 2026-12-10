<!-- app: catatan-belanja -->
# UX

## Layar
| ID | Layar | Tujuan | Elemen | Keadaan |
|---|---|---|---|---|
| S1 | Daftar belanja | Melihat dan mencentang item | Daftar item dengan kotak centang, tombol Tambah, penghitung sisa, tautan Selesai | normal, kosong, memuat, galat |
| S2 | Tambah atau ubah item | Memasukkan satu item | Kolom nama, kolom jumlah, tombol Simpan, tombol Batal, pesan galat di bawah kolom | normal, galat |
| S3 | Item selesai | Meninjau yang sudah dibeli | Daftar item selesai, tombol Pulihkan, tautan Kembali | normal, kosong, galat |

## Aliran
| ID | Aliran | Langkah | Layar | API | Galat |
|---|---|---|---|---|---|
| U1 | Tambah item | buka daftar -> tekan Tambah -> isi nama dan jumlah -> tekan Simpan -> item tampil di daftar | S1, S2 | A2, A1 | Nama kosong: pesan di bawah kolom; gagal simpan: banner galat dan isi form tetap |
| U2 | Centang item | buka daftar -> ketuk kotak centang -> item pindah ke selesai | S1 | A3 | Gagal: kotak kembali ke semula dengan pesan singkat |
| U3 | Pulihkan item | buka Selesai -> pilih item -> tekan Pulihkan -> item kembali ke daftar | S3, S1 | A1, A3 | Item tidak ditemukan: pesan dan daftar dimuat ulang |

## Navigasi
| Dari | Ke | Pemicu |
|---|---|---|
| S1 | S2 | tekan Tambah atau ketuk item |
| S2 | S1 | tekan Simpan atau Batal |
| S1 | S3 | tekan tautan Selesai |
| S3 | S1 | tekan Kembali |

## Asal
| Butir | Sumber |
|---|---|
| S1 | lingkup:L1 |
| S2 | lingkup:L1 |
| S3 | lingkup:L2 |
| U1 | lingkup:L1 |
| U2 | lingkup:L1 |
| U3 | lingkup:L2 |
| Gaya | celah:C4 |

## Gaya
Satu kolom, ramah layar ponsel; daftar besar dengan jarak lega; warna netral dengan satu aksen untuk tombol utama; teks bahasa Indonesia singkat dan ramah.

## Aksesibilitas
Semua kontrol bisa dioperasikan dengan papan tombol; kontras teks minimal 4.5 banding 1; kotak centang berlabel nama item; target sentuh minimal 44 piksel.
