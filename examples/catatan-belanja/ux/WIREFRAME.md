<!-- app: catatan-belanja -->
# Wireframe

## S1 Daftar belanja
```text
[ Judul: Daftar belanja ]            [ Selesai > ]
[ Sisa 3 item ]
[ ] Beras 5 kg
[ ] Telur 1 lusin
[ ] Minyak goreng 2 liter
[ Tambah item ]
```
Komponen: tombol, kotak-centang, daftar-item, tautan, banner-galat
Urutan fokus: tautan Selesai > kotak centang item > tombol Tambah
Responsif:
- ponsel: satu kolom, tombol Tambah selebar layar di bawah daftar
- tablet: satu kolom dengan lebar isi maksimum 640 piksel di tengah
- desktop: dua kolom, daftar di kiri dan petunjuk singkat di kanan

| Keadaan | Tampilan | Teks |
|---|---|---|
| normal | Daftar item dengan kotak centang dan penghitung sisa | - |
| kosong | Ilustrasi sederhana dan tombol Tambah | Belum ada yang perlu dibeli. Tekan Tambah untuk mulai. |
| memuat | Tiga baris kerangka abu-abu | - |
| galat | Banner galat di atas daftar dengan tombol Coba lagi | Daftar belum bisa dimuat. Periksa koneksi lalu coba lagi. |

## S2 Tambah atau ubah item
```text
[ Judul: Tambah item ]
Nama
[ kolom nama ]
Jumlah
[ kolom jumlah ]
[ Simpan ]  [ Batal ]
```
Komponen: kolom-isian, tombol, banner-galat
Urutan fokus: kolom nama > kolom jumlah > tombol Simpan > tombol Batal
Responsif:
- ponsel: kolom dan tombol bertumpuk, Simpan di atas Batal
- tablet: form selebar 480 piksel di tengah
- desktop: form selebar 480 piksel di kolom kiri

| Keadaan | Tampilan | Teks |
|---|---|---|
| normal | Dua kolom kosong dan dua tombol | - |
| galat | Pesan di bawah kolom yang salah, ikon peringatan, isi form tetap | Nama tidak boleh kosong. Isi nama item lalu simpan lagi. |

## S3 Item selesai
```text
[ Judul: Item selesai ]              [ < Kembali ]
[ v ] Gula 1 kg           [ Pulihkan ]
[ v ] Sabun cuci          [ Pulihkan ]
[ Sisa riwayat disimpan 30 hari ]
```
Komponen: tombol, daftar-item, tautan, banner-galat
Urutan fokus: tautan Kembali > tombol Pulihkan pertama > tombol Pulihkan berikutnya
Responsif:
- ponsel: satu kolom, tombol Pulihkan di bawah nama item
- tablet: satu kolom dengan tombol Pulihkan di kanan nama
- desktop: dua kolom, daftar selesai di kiri

| Keadaan | Tampilan | Teks |
|---|---|---|
| normal | Daftar item selesai dengan tombol Pulihkan | - |
| kosong | Teks tengah dan tautan Kembali | Belum ada item yang selesai. |
| galat | Banner galat dan tombol Coba lagi | Item belum bisa dipulihkan. Coba lagi sebentar lagi. |
