<!-- app: catatan-belanja -->
# Evaluasi

Catatan: evaluasi pada contoh ini fiktif untuk memperlihatkan format; pada app nyata bukti harus hasil pemeriksaan sungguhan.

## Pemeriksaan
| ID | Pemeriksaan | Acuan | Hasil | Bukti |
|---|---|---|---|---|
| B1 | Kontrak API sepadan dengan BLUEPRINT (id, galat) | konsistensi | lulus | Tiga endpoint A1 sampai A3 dan daftar galatnya sama dengan BLUEPRINT API |
| B2 | Autentikasi, peran, dan akses tingkat fungsi tercakup | OWASP API2, API5 | lulus | Satu peran anggota dengan token; semua endpoint non-publik ada di matriks Akses |
| B3 | Otorisasi tingkat objek dinyatakan per endpoint berparameter | OWASP API1 | lulus | A3 menyatakan pemeriksaan objek dan alasan satu keluarga satu token |
| B4 | Masukan divalidasi dan dibatasi | OWASP API3 | lulus | Setiap kolom masukan bertipe dan berbatas pada tabel Masukan |
| B5 | Konsumsi sumber daya dibatasi: laju dan ukuran halaman | OWASP API4 | lulus | Batas laju di semua endpoint; A1 maks 100 sesuai page-max |
| B6 | Kontrak galat lengkap | RFC 6585 | lulus | 401, 404, 400, 429, dan 500 hadir sesuai aturan |
| B7 | Semantik metode dan idempotensi | RFC 9110 | lulus | GET dan PATCH ya, POST tidak; sesuai RFC 9110 bagian 9.2.2 |
| B8 | Integritas model data: kunci, relasi, indeks | konsistensi | lulus | Kolom dan indeks sama dengan BLUEPRINT Data; id sebagai kunci utama |
| B9 | Ukuran data dalam kapasitas dari A2 | STACK Kapasitas | lulus | 250000 baris kali 200 byte menjadi 50 MB, sama dengan puncak Kapasitas |
| B10 | Rahasia, CORS, transport, komponen pembatas laju | OWASP API8 | lulus | AKSES_TOKEN sama dengan BLUEPRINT; CORS same-origin; https; pembatas di kode aplikasi |
| B11 | Migrasi dengan jalan balik dan cadangan dijelaskan | kehadiran saja | lulus | Migrasi 0001 ada di struktur dengan jalan balik; cadangan ditulis |
| B12 | Perilaku saat batas tercapai dan pencatatan ditinjau | STACK Risiko | lulus | Contoh fiktif: pembatas laju di memori bersifat pagar kasar saja; log tanpa token |
