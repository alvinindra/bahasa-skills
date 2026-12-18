# Situs bahasa-skills

Situs statis ini memakai satu topik, kopi, untuk menunjukkan perbedaan kelima
skill. Coba matikan sakelar **Suntingan** pada kalimat pembuka. Pilih satu
skill untuk membaca permintaan, contoh hasil, dan alasan penyuntingannya.
Semua contoh adalah ilustrasi yang sudah disiapkan, bukan respons langsung
model atau hasil pengujian.

Sentuh cangkir di awal halaman untuk membuat riak. Cangkir di bagian
penutup memutar ulang animasi kopi habis. Keduanya juga bisa dipilih
dengan Tab lalu diaktifkan dengan Enter atau spasi. Jika pengurangan
gerak aktif di perangkat, kedua adegan tampil sebagai gambar diam.
Sakelar **Suntingan** dan semua contoh tetap bisa digunakan.

## Menjalankan di komputer sendiri

Dari akar repositori:

```sh
python -m http.server 4173 --bind 127.0.0.1 --directory pratinjau/laman
```

Buka `http://127.0.0.1:4173/`. Tidak ada tahap kompilasi atau dependensi
tambahan. Jika peramban tidak mengizinkan penyalinan, teks dipilih agar
bisa disalin secara manual.

## Gambar pratinjau tautan

[Templat kartu](thumbnail.html) memakai huruf, warna, dan gambar dari situs.
Untuk memperbaruinya, jalankan server dengan `--directory pratinjau`, buka
`http://127.0.0.1:4173/thumbnail.html`, lalu ambil tangkapan layar area
halaman berukuran 1200 × 630 piksel pada skala 1×. Simpan
[gambar](laman/images/bahasa-skills.png) di `laman/images/` dalam format PNG. Jika gambarnya berubah,
gunakan nama berkas baru dan perbarui URL di Open Graph, Twitter Card,
dan JSON-LD agar aplikasi berbagi bisa mengambil gambar baru.

## Publikasi

Hanya isi [laman](laman/index.html) yang diterbitkan ke akar cabang
`gh-pages`. Setelah perubahan situs masuk ke `main`, jalankan dari akar
repositori pada `main` yang sudah diperbarui:

```sh
git subtree push --prefix=pratinjau/laman origin gh-pages
```

Sumber GitHub Pages: `gh-pages` dan `/(root)`. Perbarui nomor versi pada
tautan situs saat memperbarui contoh untuk rilis baru.

## Aset dan lisensi

- Gambar cangkir dibuat khusus untuk situs ini. Ikon bahasa-skills berasal dari paket.
- [Newsreader](laman/fonts/newsreader-OFL.txt) dan [Rethink Sans](laman/fonts/rethink-OFL.txt) dari Google Fonts, SIL Open Font License.
- Ikon empat agen dari [Lobe Icons](https://github.com/lobehub/lobe-icons) ([MIT](laman/images/lobehub-LICENSE.txt)) dan ikon GitHub dari [Octicons](https://github.com/primer/octicons) ([MIT](laman/images/octicons-LICENSE.txt)). Logo menunjukkan pilihan pemasangan, bukan dukungan dari pemilik merek.
- Dasar CSS dari [Hallmark](https://github.com/Nutlope/hallmark) ([MIT](laman/hallmark-LICENSE.txt)).
