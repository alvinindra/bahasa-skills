# UX Writing: Komponen Antarmuka

Empat standar (jelas, ringkas, konsisten, berguna) diturunkan ke tiap komponen. Contoh memakai sapaan *kamu*; ganti *Anda* untuk produk formal, dan jangan campur.

## Suara produk

Personifikasi (metode praktisi Gojek dan tiket.com): tulis dulu 3 kata sifat persona produk (misalnya "teman yang sigap, hangat, tidak lebay"), lalu uji tiap teks: "apakah orang ini akan mengatakannya begini?"

Contoh pilar suara Gojek sebagai referensi (bukan default semua produk): *colloquial* (bahasa sehari-hari), *bright* (melihat sisi terang), *empathetic* (fokus menolong pengguna). Sesuaikan nada dengan keadaan, khususnya ketika uang, akses, atau data pengguna terlibat.

Empati bukan berarti meminta maaf berlebihan. Satu "maaf" pada kegagalan sistem cukup; tiga "mohon maaf atas ketidaknyamanannya" dalam satu alur terasa seperti robot yang panik.

## Tombol & tautan

- Verba + objek/hasil: "Simpan perubahan", "Kirim ulasan", "Bayar Rp150.000" (menyebut nominal di tombol pembayaran mengurangi kaget).
- Larangan: "Klik di sini", "Submit", "OK" untuk aksi berakibat, "Ya/Tidak" pada dialog destruktif.
- Pasangan aksi: primer memakai verba aksi; sekunder "Batal" atau alternatif jujur ("Nanti saja").
- Tautan inline menyebut tujuannya: "Lihat syarat lengkap", bukan "di sini".
- Kapitalisasi label: default paket ini gaya kalimat ("Simpan perubahan"), konvensi yang lazim di sistem desain. Kalau produk sudah memakai kapital di tiap kata ("Simpan Perubahan"), ikuti. Yang wajib: seragam seproduk, dan kata tugas tetap kecil ("Masuk dengan Google").

## Pesan galat

Pola: **[apa yang terjadi, bahasa awam] + [cara memperbaiki] (+ tombol aksi)**. Tanpa menyalahkan ("karena Anda…"), tanpa dramatisasi ("GAGAL TOTAL"), tanpa jargon ("unprocessable entity").

| Situasi | Buruk | Baik |
|---|---|---|
| Validasi email | "Email tidak valid" | "Formatnya belum lengkap. Contoh: nama@domain.com" |
| Login gagal | "Autentikasi gagal" | "Email atau kata sandi salah. Coba lagi, atau klik 'Lupa kata sandi'." |
| Koneksi | "Network error occurred" | "Internetmu terputus. Cek koneksi, lalu coba lagi." + [Coba lagi] |
| Daftar produk gagal dimuat | "Terjadi kesalahan sistem" | "Daftar produk belum bisa ditampilkan. Muat ulang halaman ini." |
| Stok ukuran M habis | "Item unavailable" | "Ukuran M habis. Pilih ukuran lain." (bila ukuran lain tersedia) |

Metafora lokal (gaya Gojek: server sibuk itu "padat merayap") hanya bila persona produk memang bermain, dan cara keluar dari masalah tetap wajib disebut.

## Status yang mirip, tindakan yang berbeda

Contoh ini mengandaikan ada halaman riwayat. Gunakan nama tujuan dan tombol yang benar-benar tersedia.

| Kondisi yang sudah dipastikan | Pesan | Tombol |
|---|---|---|
| Setoran belum dikirim; aman mengulang | Koneksi terputus sebelum setoran terkirim. Periksa koneksi Anda. | Coba lagi |
| Koneksi terputus setelah pengiriman; hasil belum diketahui | Status setoran belum diketahui. Periksa riwayat sebelum menyetor lagi. | Lihat riwayat |
| Setoran berhasil, tanda terima tidak termuat | Setoran berhasil. Tanda terima belum bisa ditampilkan. | Muat tanda terima |
| Data siswa bisa dipulihkan selama 30 hari | Hapus data {nama}? Anda bisa memulihkannya dalam 30 hari. | Batal / Hapus data |

Jika penyebab belum diketahui, jangan menyalahkan jaringan pengguna. Jika hasil transaksi belum pasti, jangan menyatakan uang belum terpotong atau mengarahkan pengguna mengirim ulang. Jangan menambahkan nilai, nama siswa, atau variabel yang tidak tersedia.

## Teks alternatif dan aksesibilitas

- Gambar informatif: sampaikan informasi yang berguna di tempat gambar muncul. Grafik rumit perlu penjelasan atau tabel data di halaman.
- Gambar yang menjadi satu-satunya label tombol: sebut tindakan, misalnya "Cari", bukan "Gambar kaca pembesar". Gambar dekoratif atau yang hanya mengulang label di sebelahnya: gunakan `alt=""`.
- Pertahankan teks bantuan dan galat di dekat kontrol. "Tanggal mulai harus sebelum tanggal selesai" lebih jelas daripada "Perbaiki kolom merah di atas".
- Uji label dengan nama panjang, jumlah nol dan satu, serta tanpa melihat gambar. Jika diminta satu set teks, gunakan urutan **keadaan, judul, isi, tindakan** atau ikuti skema produk.

## Form

- Label di atas kolom, selalu tampak. Placeholder berisi contoh isian ("cth: 081234567890") dan hilang saat diketik; karena itu, placeholder bukan pengganti label.
- Teks bantuan *sebelum* galat untuk format ketat: "Min. 8 karakter dengan 1 angka".
- Sampaikan galat saat informasinya tersedia. Jangan menegur pengguna yang masih mengetik. Jika galat baru diketahui setelah pengiriman, hubungkan dengan label kolom yang sesuai.
- Satu pesan galat per kolom, spesifik. Jangan merangkum "Ada 3 kesalahan pada form" tanpa menandai kolomnya.
- Kolom opsional ditandai "(opsional)", bukan menandai yang wajib dengan asterisk saja.
- Minta data seperlunya; jelaskan tujuan kolom yang mungkin tidak dipahami pengguna.

## Empty state

Untuk pengguna baru: (1) nyatakan kosong, (2) katakan cara mengisi, (3) tawarkan langkah awal bila ada. Untuk daftar yang tersaring, arahkan ke filter; untuk galat pemuatan, jangan menyatakan data kosong.

> ❌ "Belum ada data."
> ✅ "Belum ada transaksi bulan ini. Transaksi pertamamu akan muncul di sini begitu ada penjualan. [Buat transaksi]"

Pola Tokopedia (wishlist): "Yah, Wishlist-mu masih kosong" + cara menambah ("ketuk ♡ pada produk idamanmu") + [Telusuri Produk]. Perhatikan "produk idaman": padanan yang terasa Indonesia, bukan terjemahan kaku "daftar keinginan".

## Onboarding & permission

- Minta izin (notifikasi, lokasi, kamera) dengan alasan bernilai bagi pengguna, tepat sebelum dibutuhkan: "Nyalakan notifikasi biar tahu pas pesananmu sampai". Bukan di detik pertama buka aplikasi.
- Layar perkenalan maksimal 3, masing-masing satu manfaat konkret; sediakan "Lewati".
- Jangan mengajari yang sudah jelas ("Ini tombol beranda").

## Notifikasi, toast, dialog

- Toast sukses: kabar + detail penting: "Tersimpan. Draf bisa diakses di menu Draf." Hilang sendiri; jangan pakai toast untuk galat yang butuh tindakan.
- Push notification: baris pertama berisi isi utamanya, bukan "Halo!", karena pengguna memutuskan dari lockscreen. Jangan kirim "Kami kangen kamu 🥺" tanpa isi.
- Dialog interupsi hanya untuk keputusan yang benar-benar menghentikan alur. Judul berupa pertanyaannya; tombol berupa jawabannya ("Simpan sebagai draf?" [Buang] [Simpan]).

## Mikrodetail yang sering salah

- "Silakan" (bukan *silahkan*). Kebanyakan kalimat perintah antarmuka bahkan tak butuh "silakan": "Masukkan email" sudah sopan.
- "Gratis" tidak perlu "100%".
- Angka di antarmuka pakai format Indonesia: Rp1.500.000; "10rb" boleh untuk ruang sempit, konsisten.
- Tanggal: "14 Sep 2026" atau "14 September 2026"; jangan campur "Sep 14".
- Zona waktu disebut bila relevan: "Webinar 19.00 WIB".
- Elipsis pada proses berjalan: "Mengunggah…", bukan "Mengunggah...." (empat titik).
