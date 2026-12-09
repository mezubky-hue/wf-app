<!-- app: catatan-belanja -->
# Blueprint

## Struktur
```text
catatan-belanja/
  wrangler.jsonc
  package.json
  migrations/0001_buat_item.sql
  src/index.ts
  src/rute-item.ts
  public/index.html
  public/app.js
  public/gaya.css
  tests/item.test.ts
```

## Data
| Entitas | Kolom | Relasi | Indeks |
|---|---|---|---|
| item | id, nama, jumlah, selesai, dibuat | - | selesai |

## API
| ID | Metode | Jalur | Auth | Masukan | Keluaran | Galat |
|---|---|---|---|---|---|---|
| A1 | GET | /api/items | token | status (opsional) | daftar item | 400, 401, 429, 500 |
| A2 | POST | /api/items | token | nama, jumlah | item baru | 400, 401, 429, 500 |
| A3 | PATCH | /api/items/:id | token | selesai atau nama, jumlah | item diperbarui | 400, 401, 404, 429, 500 |

## Rahasia
| Nama | Dipakai oleh | Disimpan di |
|---|---|---|
| AKSES_TOKEN | Cloudflare Workers | rahasia Worker, diatur lewat wrangler secret put |
