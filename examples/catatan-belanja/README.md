<!-- app: catatan-belanja -->
# Catatan Belanja

Contoh fiktif untuk memperlihatkan format; bukan keputusan nyata siapa pun.

## Batasan dan estimasi
Aplikasi ini berjalan di paket gratis tanpa metode pembayaran. Tabel di bawah menyalin batas dari halaman resmi penyedia pada tanggal pemeriksaan di STACK.md dan membandingkannya dengan beban puncak hasil hitung dari brief/BEBAN.md untuk enam pengguna.

| Metrik | Estimasi puncak | Batas | Terpakai | Status | Bila terlewati |
|---|---|---|---|---|---|
| Permintaan Worker per hari | 2000 | 100000 | 2.0% | aman | Tidak dirinci di halaman harga Workers; pantau lewat dasbor penyedia |
| CPU per permintaan | 3 | 10 | 30.0% | aman | Tidak dirinci di halaman sumber; hanya validasi ringan dan satu query per permintaan |
| Baris dibaca D1 per hari | 40000 | 5000000 | 0.8% | aman | Tidak dirinci di halaman sumber; dicatat sebagai risiko di STACK.md |
| Baris ditulis D1 per hari | 200 | 100000 | 0.2% | aman | Tidak dirinci di halaman sumber; dicatat sebagai risiko di STACK.md |
| Ukuran database D1 | 50 | 500 | 10.0% | aman | Tidak dirinci di halaman sumber; pantau ukuran setiap bulan |
| Query D1 per invokasi | 3 | 50 | 6.0% | aman | Tidak dirinci di halaman sumber; query dikelompokkan dengan batch |

## Estimasi kinerja
Dengan enam pengguna, beban puncak sekitar 2000 permintaan per hari, jauh di bawah batas harian Workers, sehingga tidak ada metrik yang ketat. Kecepatan buka daftar dan jumlah ketukan per item diukur pada ponsel nyata di tahap A7, dan angka ukurannya dicatat di BUILD.md.

## Menjalankan
Perintah deploy dan migrasi ada di DEPLOY.md. Hanya nama rahasia yang dicatat; nilainya tidak disimpan di repositori.
