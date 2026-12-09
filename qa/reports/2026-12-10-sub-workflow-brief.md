# QA: sub workflow brief (2026-12-10)

Cakupan: `sub/brief/`, aturan brief di `scripts/check.py`, contoh `examples/catatan-belanja/brief/`, pengaturan `brief-depth`, dokumen.

Alasan ada: gerbang A0 hanya memeriksa bahwa kolom BRIEF terisi, padahal semua angka di tahap berikutnya berasal dari brief. Sebelumnya `Puncak` di `STACK.md` Kapasitas ditulis tangan dan hanya dijelaskan dalam prosa.

## Hasil eksekusi

| Pemeriksaan | Hasil |
|---|---|
| `python3 scripts/check.py all` | OK |
| Selftest mutasi | 247/247 terdeteksi (sebelumnya 210) |
| Kontrol positif | 13/13 lolos (sebelumnya 11); baru: `brief-depth ringkas` tanpa folder, dan beban brief diperiksa terhadap kapasitas yang dinyatakan dalam GB |
| Contoh `catatan-belanja` dengan empat sub `rinci` | lolos |
| Kontrol rilis penuh (empat sub `rinci`) | OK |
| Scaffold dari templat dengan empat sub `rinci` | tidak ada galat |

## Perubahan pada contoh

Beban kini dihitung, bukan diperkirakan dalam prosa: 6 pengguna, tiga tindakan harian menghasilkan 1998 permintaan, 36078 baris dibaca, 198 baris ditulis, 120 baris baru per hari, dan 43.8 MB selama lima tahun. Akibatnya `Puncak` "Baris ditulis D1 per hari" di `STACK.md` diubah dari 2000 menjadi 200, dan teks Alasan menunjuk ke `brief/BEBAN.md`. Angka sebelumnya (2000) adalah tebakan sepuluh kali lipat dari kebutuhan.

## Probe di luar tes bawaan

| Kasus | Hasil |
|---|---|
| Faktor puncak 2 dengan total lama | ditolak (`BEBAN`): total tidak sama dan Puncak di bawah beban |
| 1000 kali lihat daftar per hari | ditolak: Puncak permintaan dan baris dibaca di bawah beban |
| Scaffold dari templat, empat sub `rinci`, A0 belum selesai | tidak ada galat |

## Yang dicek mesin

Jumlah pengguna sama di BRIEF Beban, LINGKUP, dan parameter BEBAN; lingkup punya butir masuk dan keluar dengan alasan; kriteria keberhasilan berangka dengan satuan dan cara ukur; kendala biaya menyebut mode biaya yang berlaku; asumsi berdampak tinggi tidak boleh `terbuka` saat A0 selesai; jumlah asumsi tidak kurang dari butir asumsi di BRIEF Terbuka; total beban dihitung ulang dari parameter dan tindakan; setiap baris Kapasitas bersatuan permintaan, baris, atau ukuran punya baris Turunan dan Puncak-nya tidak kurang dari hasil hitung (satuan MB, GB, MiB, GiB dikonversi); baris dan byte di `backend/DATA.md` menutup pertumbuhan data selama horizon.

## Batas

- Mesin menghitung dari angka yang operator tulis. Jika "300 kali lihat per hari" salah, hasilnya salah tetapi konsisten; karena itu asumsi berdampak tinggi harus dikonfirmasi dan R10 manual.
- R8 (pilihan ditetapkan masuk akal untuk beban), R9 (pembaca independen), dan R10 (konfirmasi operator) manual.
- Aturan "minimal satu butir keluar" dan "kriteria berangka" adalah heuristik workflow ini, bukan standar.
- Model beban sederhana: tidak menangani lonjakan sesaat, pertumbuhan pengguna, atau biaya per permintaan pada paket berbayar. Mode `low` dan `full` tetap memakai estimasi USD di STACK.
- Keterlacakan ke UX belum ada: kriteria keberhasilan belum dirujuk dari aliran di `UX.md`. Kandidat perbaikan berikutnya.
