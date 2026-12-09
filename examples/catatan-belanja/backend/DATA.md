<!-- app: catatan-belanja -->
# Data

Catatan: contoh fiktif untuk memperlihatkan format.

## Kolom
| Entitas | Kolom | Tipe | Wajib |
|---|---|---|---|
| item | id | id | ya |
| item | nama | teks | ya |
| item | jumlah | bulat | ya |
| item | selesai | boolean | ya |
| item | dibuat | waktu | ya |

## Kunci
| Entitas | Kunci utama | Indeks | Relasi |
|---|---|---|---|
| item | id | selesai | - |

## Ukuran
| Entitas | Baris puncak | Byte per baris | Perkiraan MB | Retensi |
|---|---|---|---|---|
| item | 250000 | 200 | 50 | tanpa penghapusan otomatis |

## Migrasi
| Berkas | Isi | Balik |
|---|---|---|
| 0001_buat_item.sql | Membuat tabel item dan indeks pada selesai | Hapus tabel item setelah mengekspor data |

## Cadangan
Ekspor database ke berkas SQL sebelum setiap migrasi produksi, simpan salinannya di luar akun penyedia, dan pulihkan dengan mengimpor berkas itu ke database baru.
