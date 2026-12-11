<!-- app: catatan-belanja -->
# Sistem desain

## Gaya
Satu kolom yang lega dan mudah dibaca dengan satu tangan; hierarki jelas lewat ukuran dan jarak, bukan hiasan; warna netral dengan satu aksen biru untuk aksi utama; nada tulisan singkat, ramah, dan langsung.

## Warna
| Token | Hex | Peran |
|---|---|---|
| latar | #FFFFFF | latar |
| permukaan | #F5F7FA | latar |
| teks | #1F2933 | teks |
| teks-lembut | #52606D | teks |
| aksen | #0B6BCB | ui |
| aksen-teks | #FFFFFF | teks |
| galat | #B42318 | status |
| garis | #7B8794 | ui |
| fokus | #1D4ED8 | ui |

## Kontras
| Teks | Latar | Jenis | Rasio |
|---|---|---|---|
| teks | latar | teks | 14.75 |
| teks | permukaan | teks | 13.74 |
| teks-lembut | latar | teks | 6.45 |
| teks-lembut | permukaan | teks | 6.01 |
| aksen-teks | aksen | teks | 5.27 |
| galat | latar | teks | 6.57 |
| garis | latar | ui | 3.66 |
| aksen | latar | ui | 5.27 |
| fokus | latar | ui | 6.70 |

## Tipografi
| Token | Ukuran | Tinggi baris | Bobot | Pakai |
|---|---|---|---|---|
| judul | 28 | 36 | 700 | Judul layar |
| badan | 16 | 24 | 400 | Isi, nama item, tombol |
| kecil | 14 | 20 | 400 | Keterangan dan pesan galat |

## Jarak
| Token | Nilai |
|---|---|
| j1 | 4 |
| j2 | 8 |
| j3 | 16 |
| j4 | 24 |

## Titik henti
| Nama | Lebar min | Kolom |
|---|---|---|
| ponsel | 320 | 1 |
| tablet | 768 | 1 |
| desktop | 1024 | 2 |

## Komponen
| Komponen | Interaktif | Keadaan | Token | Target | Akses |
|---|---|---|---|---|---|
| tombol | ya | normal, fokus, aktif, nonaktif | aksen, aksen-teks, fokus, badan, j3 | 44 | Label teks jelas; bisa ditekan dengan Enter dan Spasi |
| kotak-centang | ya | normal, fokus, tercentang | garis, aksen, fokus, j2 | 44 | Berlabel nama item; status dibacakan |
| kolom-isian | ya | normal, fokus, galat, nonaktif | garis, galat, fokus, badan, kecil, j2 | 44 | Label terlihat di atas kolom; pesan galat terhubung ke kolom |
| tautan | ya | normal, fokus | aksen, fokus, badan | 44 | Teks tautan menjelaskan tujuan |
| daftar-item | tidak | normal, kosong | teks, teks-lembut, badan, j2 | - | Dibacakan sebagai daftar dengan jumlah item |
| banner-galat | tidak | normal | galat, permukaan, kecil, j3 | - | Berisi ikon dan teks, bukan hanya warna |

## Elemen
| Kategori | Pilihan | Dasar |
|---|---|---|
| css | e-css-polos | polos |
| komponen | e-komp-polos | polos |
| ikon | e-ikon-lucide | operator: ikon Lucide dipilih operator |
| font | e-font-sistem | polos |
| interaksi | e-int-polos | polos |
| grafik | tidak-perlu | tidak ada grafik di layar mana pun |

## Interaksi
| ID | Pemicu | Respons | Umpan balik | Gerak |
|---|---|---|---|---|
| X1 | Ketuk kotak centang | Item berpindah ke daftar selesai | Penghitung sisa berubah seketika | singkat |
| X2 | Tekan Simpan | Form menutup dan daftar tampil dengan item baru | Pesan singkat "Item ditambahkan" | tidak |

Gerak singkat pada X1 dimatikan bila prefers-reduced-motion aktif; item langsung berpindah tanpa animasi.
