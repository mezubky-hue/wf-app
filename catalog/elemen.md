# Katalog elemen antarmuka

Pilihan untuk merancang tampilan: kerangka CSS, pustaka komponen, ikon, font, interaksi, dan grafik. Bukan rekomendasi dan bukan daftar tertutup. Setiap kategori selalu punya pilihan `tanpa` (tanpa pustaka), karena satu elemen hanya dipakai bila kebutuhan nyata memintanya. Setiap entri berpustaka mengutip baris [`facts.md`](facts.md). `Pengiriman`: `tanpa`, `cdn` (satu tag, tanpa build), `npm` (dipasang lewat paket), `build` (butuh langkah build), `salin-kode` (kode disalin ke repositori).

| ID | Kategori | Elemen | Pengiriman | Fakta | Catatan |
|---|---|---|---|---|---|
| e-css-polos | css | CSS sendiri dengan token dari ux/SISTEM.md | tanpa | - | Tanpa dependensi; paling sedikit yang dikirim ke pengguna; semua gaya ditulis sendiri |
| e-css-tailwind | css | Tailwind CSS | build | el-tw-play, el-tw-install, el-tw-license | Produksi butuh langkah build ke satu berkas CSS statis; Play CDN bukan untuk produksi; lisensi diperiksa di repositori |
| e-css-bootstrap | css | Bootstrap 5.3 | cdn | el-bs-version, el-bs-license, el-bs-delivery | Siap pakai lewat CDN; tampilan khas Bootstrap perlu ditimpa lewat token bila ingin berbeda |
| e-css-pico | css | Pico CSS | cdn | el-pico-version, el-pico-license, el-pico-maintained, el-pico-delivery | Cocok untuk halaman sederhana tanpa kelas; situs menyatakan tidak lagi dipelihara, jadi risiko jangka panjang |
| e-komp-polos | komponen | Komponen HTML sendiri sesuai ux/SISTEM.md | tanpa | - | Setiap komponen ditulis dan diuji sendiri, termasuk keadaan fokus dan galat |
| e-komp-shadcn | komponen | shadcn/ui | salin-kode | el-shadcn-kind, el-shadcn-req | Kode komponen dimiliki sendiri; prasyarat kerangka diperiksa di dokumentasi sebelum dipakai |
| e-komp-daisyui | komponen | daisyUI | build | el-daisy-req, el-daisy-license | Plugin di atas Tailwind; hanya masuk akal bila Tailwind sudah dipilih |
| e-ikon-svg | ikon | SVG sebaris buatan sendiri | tanpa | - | Tanpa dependensi; cocok untuk sedikit ikon |
| e-ikon-lucide | ikon | Lucide | npm | el-lucide-count, el-lucide-license | Lebih dari 2000 ikon SVG; cukup salin hanya ikon yang dipakai |
| e-font-sistem | font | Tumpukan font sistem | tanpa | - | Tanpa permintaan font dan tanpa pihak ketiga; tampilan mengikuti perangkat |
| e-font-fontsource | font | Fontsource (font di server sendiri) | npm | el-fontsource-self, el-fontsource-privacy | Menghindari CDN pihak ketiga; tambah berkas font ke anggaran aset |
| e-int-polos | interaksi | JavaScript polos | tanpa | - | Tanpa dependensi; cukup untuk interaksi sedikit |
| e-int-htmx | interaksi | htmx | cdn | el-htmx-size-kb, el-htmx-delivery | Interaksi lewat atribut HTML dan respons HTML dari server; sekitar 14 KB min.gz |
| e-int-alpine | interaksi | Alpine.js | cdn | el-alpine-delivery, el-alpine-license | Keadaan kecil di dalam HTML; satu tag script |
| e-graf-svg | grafik | SVG sebaris buatan sendiri | tanpa | - | Cukup untuk grafik sederhana dengan sedikit data |
| e-graf-chartjs | grafik | Chart.js | cdn | el-chartjs-delivery, el-chartjs-license | Grafik berbasis kanvas dengan satu tag script; tambah ukurannya ke anggaran aset |
