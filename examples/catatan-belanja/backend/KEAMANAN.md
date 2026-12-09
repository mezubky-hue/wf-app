<!-- app: catatan-belanja -->
# Keamanan

## Peran
| Peran | Cara masuk | Kredensial |
|---|---|---|
| anggota | token bersama pada header Authorization | AKSES_TOKEN |

## Akses
| API | Peran | Pemeriksaan objek |
|---|---|---|
| A1 | anggota | - |
| A2 | anggota | - |
| A3 | anggota | Semua item milik satu keluarga, jadi token yang valid mencakup seluruh item dan id hanya diperiksa keberadaannya |

## Ancaman
| ID | Risiko | Status | Kendali |
|---|---|---|---|
| API1 | Broken Object Level Authorization | berlaku | Satu keluarga memakai satu token dan semua item milik keluarga itu; id diperiksa keberadaannya pada A3 |
| API2 | Broken Authentication | berlaku | Token acak panjang disimpan sebagai rahasia Worker, dibandingkan dalam waktu konstan, dan diganti lewat rotasi terjadwal |
| API3 | Broken Object Property Level Authorization | berlaku | Hanya kolom yang tercantum di tabel Masukan diterima; kolom lain ditolak dengan galat 400 |
| API4 | Unrestricted Resource Consumption | berlaku | Batas laju per endpoint, ukuran halaman maksimum 100, dan panjang setiap masukan dibatasi |
| API5 | Broken Function Level Authorization | tidak-berlaku | Hanya ada satu peran dan tidak ada fungsi administratif yang perlu dibedakan |
| API6 | Unrestricted Access to Sensitive Business Flows | tidak-berlaku | Tidak ada alur bisnis sensitif seperti pembelian, pendaftaran, atau pengiriman pesan |
| API7 | Server Side Request Forgery | tidak-berlaku | Server tidak pernah mengambil URL yang berasal dari masukan pengguna |
| API8 | Security Misconfiguration | berlaku | Hanya HTTPS, CORS same-origin, dan pesan galat tanpa jejak tumpukan atau detail internal |
| API9 | Improper Inventory Management | berlaku | Daftar endpoint di API.md adalah inventaris; rute di luar daftar itu tidak dipasang |
| API10 | Unsafe Consumption of APIs | tidak-berlaku | Aplikasi tidak memanggil API pihak ketiga sama sekali |

## Kebijakan
| Kebijakan | Nilai |
|---|---|
| cors | same-origin |
| transport | https |
| batas-laju | kode-aplikasi |

## Rahasia
| Nama | Rotasi |
|---|---|
| AKSES_TOKEN | Ganti setiap 90 hari atau saat ada anggota yang pergi, lewat perintah rahasia Wrangler |

## Pencatatan
| Peristiwa | Isi log | Dilarang di log |
|---|---|---|
| Galat 401 | waktu, jalur, kode | nilai token dan header Authorization |
| Galat 429 | waktu, jalur, kode | nilai token dan header Authorization |
| Galat 500 | waktu, jalur, kode, pesan singkat | isi permintaan dan rahasia |
