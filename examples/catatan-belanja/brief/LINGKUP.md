<!-- app: catatan-belanja -->
# Lingkup

Catatan: contoh fiktif untuk memperlihatkan format.

## Pengguna
| ID | Pengguna | Jumlah | Peran |
|---|---|---|---|
| P1 | Anggota keluarga | 6 | Mencatat, mencentang, dan meninjau item belanja bersama |

## Lingkup
| ID | Butir | Status | Alasan |
|---|---|---|---|
| L1 | Tambah, ubah, dan centang item belanja | masuk | Inti kebutuhan keluarga |
| L2 | Lihat item selesai dan pulihkan | masuk | Mencegah item hilang saat salah centang |
| L3 | Akun pengguna terpisah | keluar | Satu token bersama cukup untuk satu keluarga |
| L4 | Notifikasi dan sinkronisasi waktu nyata | nanti | Tidak diperlukan untuk enam pengguna |
| L5 | Aplikasi seluler asli | keluar | Web yang responsif sudah cukup untuk ponsel |

## Keberhasilan
| ID | Kriteria | Nilai | Satuan | Cara ukur |
|---|---|---|---|---|
| T1 | Daftar belanja terbuka | 2 | detik | Diukur pada ponsel kelas menengah di tahap A7 |
| T2 | Menambah satu item | 3 | ketukan | Dihitung dari aliran U1 pada UX.md |
| T3 | Biaya bulanan | 0 | USD | Ditinjau pada dasbor penyedia setiap bulan |

## Kendala
| Jenis | Isi |
|---|---|
| biaya | Mode biaya zero: semua komponen paket gratis tanpa metode pembayaran |
| platform | Pendaftaran penyedia tanpa kartu kredit dan tanpa nomor HP |
| data | Tanpa data pribadi sensitif |

## Asumsi
| ID | Asumsi | Dampak | Verifikasi | Status |
|---|---|---|---|---|
| As1 | Frontend berupa HTML dan JavaScript statis tanpa kerangka kerja berat | rendah | operator | terkonfirmasi |
| As2 | Akses dibatasi satu token bersama tanpa akun pengguna | sedang | operator | terkonfirmasi |
| As3 | Sekitar 300 kali lihat daftar per anggota per hari pada puncak | sedang | operator | terkonfirmasi |
| As4 | Sekitar 20 item baru per anggota per hari pada puncak | sedang | operator | terkonfirmasi |
