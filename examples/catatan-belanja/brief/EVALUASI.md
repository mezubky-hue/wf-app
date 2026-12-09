<!-- app: catatan-belanja -->
# Evaluasi brief

Catatan: evaluasi pada contoh ini fiktif untuk memperlihatkan format; pada app nyata bukti harus hasil pemeriksaan sungguhan.

## Pemeriksaan
| ID | Pemeriksaan | Acuan | Hasil | Bukti |
|---|---|---|---|---|
| R1 | Pengguna konsisten di BRIEF, LINGKUP, dan BEBAN | konsistensi | lulus | Enam pengguna pada BRIEF Beban, LINGKUP P1, dan parameter BEBAN |
| R2 | Lingkup punya butir masuk dan keluar beserta alasan | heuristik | lulus | Dua butir masuk, dua keluar, satu nanti; semua dengan alasan |
| R3 | Kriteria keberhasilan terukur | heuristik | lulus | T1 sampai T3 punya angka, satuan, dan cara ukur |
| R4 | Kendala dan asumsi lengkap; kendala biaya sesuai mode biaya | konsistensi | lulus | Kendala biaya menyebut mode zero; empat asumsi terkonfirmasi |
| R5 | Total beban sama dengan hasil hitung | aritmetika | lulus | Total dihitung check.py: 1998, 36078, 198, 120 baris, dan 43.8 MB |
| R6 | Kapasitas di STACK minimal sebesar beban terhitung | STACK Kapasitas | lulus | Puncak 2000, 40000, 200, dan 50 MB tidak kurang dari hasil hitung |
| R7 | Ukuran dan baris data di backend DATA menutup pertumbuhan | backend/DATA | lulus | 250000 baris dan 200 byte menutup 219000 baris selama lima tahun |
| R8 | Pilihan ditetapkan masuk akal untuk beban | manual | lulus | Contoh fiktif: Workers dan D1 jauh di bawah batas harian |
| R9 | Pembaca independen menyebut ulang tujuan dan lingkup dengan benar | manual | lulus | Contoh fiktif: ditandai lulus untuk memperlihatkan format |
| R10 | Operator mengonfirmasi asumsi | manual | lulus | Contoh fiktif: As1 sampai As4 terkonfirmasi operator |
