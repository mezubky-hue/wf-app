<!-- app: catatan-belanja -->
# API

## Kontrak
| ID | Idempoten | Batas laju | Halaman | Sukses | Galat |
|---|---|---|---|---|---|
| A1 | ya | 60/menit | maks 100 | 200 | 400, 401, 429, 500 |
| A2 | tidak | 30/menit | - | 201 | 400, 401, 429, 500 |
| A3 | ya | 60/menit | - | 200 | 400, 401, 404, 429, 500 |

## Masukan
| API | Kolom | Tipe | Wajib | Aturan |
|---|---|---|---|---|
| A1 | status | teks | tidak | maks 8; salah satu dari belum, selesai |
| A2 | nama | teks | ya | maks 100 |
| A2 | jumlah | bulat | ya | 1..999 |
| A3 | selesai | boolean | tidak | true atau false |
| A3 | nama | teks | tidak | maks 100 |
| A3 | jumlah | bulat | tidak | 1..999 |
