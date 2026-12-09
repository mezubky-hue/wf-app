<!-- app: catatan-belanja -->
# Evaluasi

Catatan: evaluasi pada contoh ini fiktif untuk memperlihatkan format; pada app nyata bukti harus hasil pemeriksaan sungguhan.

## Pemeriksaan
| ID | Pemeriksaan | Acuan | Hasil | Bukti |
|---|---|---|---|---|
| E1 | Kontras teks | WCAG 1.4.3 | lulus | Semua pasangan jenis teks dihitung check.py; terendah 5.27 (aksen-teks pada aksen) |
| E2 | Kontras komponen UI dan fokus | WCAG 1.4.11 | lulus | Pasangan garis, aksen, dan fokus terhadap latar; terendah 3.66 |
| E3 | Ukuran target sentuh | WCAG 2.5.8 dan pengaturan touch-target | lulus | Semua komponen interaktif bertarget 44 piksel |
| E4 | Keadaan fokus terlihat | WCAG 2.4.7 | lulus | Semua komponen interaktif memiliki keadaan fokus (SISTEM Komponen) |
| E5 | Label dan petunjuk kolom formulir | WCAG 3.3.2 | lulus | Kolom nama dan jumlah berlabel terlihat (WIREFRAME S2) |
| E6 | Urutan fokus logis | WCAG 2.4.3 | lulus | Setiap layar menyatakan urutan fokus dari atas ke bawah |
| E7 | Galat dinyatakan dengan teks, bukan warna saja | WCAG 1.4.1 dan 3.3.1 | lulus | Galat berisi ikon dan kalimat (WIREFRAME keadaan galat) |
| E8 | Alternatif teks untuk konten non-teks | WCAG 1.1.1 | lulus | Ikon dan ilustrasi memiliki teks pengganti atau ditandai dekoratif |
| E9 | Reflow pada lebar 320 piksel CSS | WCAG 1.4.10 | lulus | Titik henti terkecil 320 dengan satu kolom |
| E10 | Gerak dapat dikurangi | WCAG 2.3.3 | lulus | Aturan prefers-reduced-motion pada SISTEM Interaksi |
| E11 | Bahasa halaman dinyatakan | WCAG 3.1.1 | lulus | Dokumen HTML menyatakan bahasa Indonesia (rencana BLUEPRINT public/index.html) |
| E12 | Jalan kognitif: setiap aliran selesai tanpa jalan buntu | heuristik | lulus | Aliran U1 sampai U3 punya jalur galat dan jalan kembali ke S1 |
