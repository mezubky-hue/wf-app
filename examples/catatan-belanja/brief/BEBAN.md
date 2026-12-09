<!-- app: catatan-belanja -->
# Beban

## Parameter
| Parameter | Nilai | Satuan | Sumber |
|---|---|---|---|
| pengguna | 6 | orang | operator |
| faktor-puncak | 1 | kali | As3 |
| tahun | 5 | tahun | operator |
| byte-per-baris | 200 | byte | operator |

## Tindakan
| ID | Tindakan | Per pengguna per hari | Permintaan | Baris dibaca | Baris ditulis | Baris baru |
|---|---|---|---|---|---|---|
| H1 | Lihat daftar | 300 | 1 | 20 | 0 | 0 |
| H2 | Tambah item | 20 | 1 | 0 | 1 | 1 |
| H3 | Centang atau pulihkan item | 13 | 1 | 1 | 1 | 0 |

## Total
| Metrik | Nilai | Satuan |
|---|---|---|
| permintaan | 1998 | permintaan/hari |
| baca | 36078 | baris/hari |
| tulis | 198 | baris/hari |
| baru | 120 | baris/hari |
| data | 43.8 | MB |

## Turunan
| Metrik | Total |
|---|---|
| Permintaan Worker per hari | permintaan |
| Baris dibaca D1 per hari | baca |
| Baris ditulis D1 per hari | tulis |
| Ukuran database D1 | data |
