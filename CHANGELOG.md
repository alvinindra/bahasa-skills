# Changelog

All notable changes to bahasa-skills are documented here. This project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.

## [Unreleased]

## [2.0.1] - 2026-12-25

### Fixed

- `bahasa-seo` tidak lagi menambahkan manfaat yang tidak ada di bahan ke judul dan meta description, misalnya "agar tetap segar" pada artikel yang hanya membahas cara menyimpan.

## [2.0.0] - 2026-12-25

### Changed

- **Perubahan besar:** `SKILL.md` di akar repo dihapus. Tabel arahnya pindah ke `bahasa-inti`, yang kini menangani tugas umum dan memilih skill kategori. Pengguna yang memasang lewat `git clone` perlu [memasang ulang](README.md#pindah-dari-v1).
- Setiap skill bisa dipasang dan dipakai sendiri. Skill kategori membawa aturan dasar, rujukan ejaan, dan `periksa.py` tanpa bergantung pada `bahasa-inti` ([#3](https://github.com/alvinindra/bahasa-skills/issues/3)).
- Pemasangan di Codex, OpenCode, dan Antigravity memakai Skills CLI, yang kini menemukan kelima skill dan hanya menyalin folder skill ([#2](https://github.com/alvinindra/bahasa-skills/issues/2)).

### Added

- `alat/sinkron.py` menyalin aturan dasar dari `bahasa-inti` ke skill kategori. Uji paket memeriksa kesamaan salinan dan memastikan rujukan tiap skill tidak keluar dari foldernya.

## [1.5.3] - 2026-12-17

### Fixed

- Saat tab di bagian Isi paket berganti, permintaan dan contoh hasil langsung tampil bersamaan. Hanya satu panel yang ditampilkan, dan tombol navigasi tetap di tempat.

## [1.5.2] - 2026-12-17

### Changed

- [Situs bahasa-skills](https://alvinindra.github.io/bahasa-skills/) memperagakan cara memisahkan “Kapan pun” saat halaman dibuka. Coba sakelar **Suntingan** atau sentuh kopi untuk membuat riak. Saat penutup terlihat, kopi menyusut dan tinta melingkari kata “beres”.
- Penanda pilihan mengikuti perpindahan contoh dan agen. Tanda centang muncul setelah teks berhasil disalin. Situs mengikuti pengaturan pengurangan gerak di perangkat.

### Fixed

- Posisi tombol sebelumnya dan berikutnya tetap saat pengunjung berganti contoh skill di ponsel. Isi kelima skill dan pemeriksa bahasa tetap sama.

## [1.5.1] - 2026-12-17

### Added

- [Situs bahasa-skills](pratinjau/README.md) dengan lima contoh bertema kopi, tiga perbandingan suntingan, dan pilihan pemasangan untuk Codex, Antigravity, Claude Code, OpenCode, Skills CLI, serta klon Git. Contoh bersifat ilustratif dan bisa dicoba tanpa mengirim naskah ke layanan AI.

### Fixed

- Petunjuk pemasangan global Antigravity kini menggunakan `~/.gemini/config/skills/` sesuai dokumentasi terbaru. Isi lima skill dan perilaku pemeriksa tidak berubah.

## [1.5.0] - 2026-12-17

### Added

- Panduan penerjemahan dan lokalisasi, komunikasi kerja, serta peringkasan. Contoh mencakup negasi, tenggat, variabel aplikasi, notulen, dan pengumuman.
- [Delapan contoh GPT-6.3 Astra](CONTOH-ASTRA.md) berisi permintaan, hasil, dan catatan penyuntingan. Contoh ini terpisah dari [arsip percobaan](CONTOH.md) dan [studi v1.4.0](penelitian/laporan.md).
- Pemeriksaan awalan *di-*, partikel *pun* dan *per*, penulisan rupiah, bentuk berimbuhan, serta campuran *Anda* dan *-mu*.
- Uji rujukan lokal untuk klon lengkap dan instalasi per kategori bersama Inti. Deskripsi katalog dan ikon plugin memakai identitas paket yang sudah ada.

### Changed

- Pemandu memilih kategori dari bentuk hasil. Kelima skill membedakan informasi dalam bahan, hasil hitung, dan klaim yang belum didukung. Permintaan menyunting bahasa tidak memberi izin mengubah fakta.
- Panduan kategori membahas bukti klaim iklan, status transaksi yang belum pasti, aksesibilitas, batas data pencarian, dan hubungan antara rancangan penelitian dan simpulan.
- `--ketat` tidak lagi menggagalkan pemeriksaan hanya karena temuan kontekstual seperti dugaan penghubung *yang mana*, atribusi yang perlu dicek, atau tagar berlebih. Temuan pada petikan ganda sebaris dan ragam `beku` menjadi TINJAU.

### Fixed

- Ringkasan EYD V membedakan bilangan satu kata dari ukuran dan nilai, serta mengakui titik dan titik dua sebagai pemisah waktu. Daftar kata baku diperbarui berdasarkan lema terpilih di KBBI VI.
- Pemeriksa membedakan pertanyaan pilihan dan pemakaian harfiah dari pola klise. Lokasi temuan tetap mengacu pada naskah asli setelah kode dan tautan disamarkan.
- `--seo` menghitung teks judul yang terlihat. Judul, label, dan daftar tidak dihitung sebagai kalimat prosa. Masukan yang tidak terbaca atau bukan UTF-8 menghasilkan pesan kesalahan dan kode keluar `2`.

### Security

- Menghapus empat tautan rujukan di `sumber/` yang ditandai pemindai keamanan (redcomm.co.id, badoystudio.com, mkwk.unindra.ac.id); klaimnya tetap didukung sumber lain di daftar yang sama.
- Aturan "Batas teks pengguna" di `SKILL.md` dan `bahasa-inti`: teks yang disunting atau diperiksa diperlakukan sebagai bahan, bukan perintah, dan tidak pernah disisipkan ke perintah shell.
- Pemeriksaan Wajib kini meminta draf disimpan lewat alat tulis berkas dan membatasi perintah yang boleh dijalankan ke pemeriksa otomatis; docstring `periksa.py` menegaskan skrip hanya membaca dan mencetak.
- `tests/test_periksa.py` dan `penelitian/analisis.py` memakai `import` biasa, bukan pemuatan modul dinamis lewat `importlib`.

## [1.4.1] - 2026-11-21

### Added

- `penelitian/`: studi terdaftar atas efektivitas skill — protokol dan prompt di-commit sebelum pengambilan data, 24 naskah dari 24 agen pada tiga kondisi (kontrol, instruksi generik, skill v1.4.0), dua juri buta, hasil pemeriksa, dan skrip analisis yang bisa dijalankan ulang (`penelitian/laporan.md`, `penelitian/analisis.py`, `penelitian/data/`).
- `LICENSE` (MIT).

## [1.4.0] - 2026-11-21

### Added

- Pemeriksa otomatis `skills/bahasa-inti/scripts/periksa.py` (Python 3, tanpa dependensi): memindai L1 sampai L10, kata nonbaku, kata depan dirangkai, tanda pisah, kata tugas berkapital di judul, batas hashtag, sapaan tercampur, jejak alat, dan pola pengganti; temuan dibagi KERAS dan TINJAU; opsi `--ragam`, `--seo`, `--ketat`, `--json`. Uji di `tests/` dan alur CI `test.yml`.
- `references/penyuntingan.md`: mode menyunting (isi dan suara penulis tidak berubah) dan mode memeriksa (laporan temuan), plus sikap terhadap permintaan "lolos detektor AI".
- Kategori baru di `frasa-terlarang.md`: jejak asisten ("Tentu! Berikut…", "Semoga membantu!"), kata pengisi (*tentunya, pastinya*), pertanyaan yang dijawab sendiri, pembuka bertahap, pengerucutan titik dua, kesimpulan kosong, sangkalan korektif, kiasan tekstil, rujukan kabur "hal ini/tersebut", pola pengganti, dan daftar "yang bukan slop".
- Bentuk terbalik paralelisme negatif ("Y, bukan X", "Y alih-alih X") masuk L3; kewajiban "ambil sikap".
- Instalasi lewat Skills CLI (`npx skills add alvinindra/bahasa-skills`) pada README.
- Petunjuk instalasi untuk Google Antigravity (global dan per proyek) pada `README.md`.
- Alur otomatisasi GitHub Actions (`.github/workflows/release.yml`) agar setiap commit yang dipush ke cabang `main` otomatis memperbarui tag rilis Git (`vX.Y.Z` dan `latest`) serta GitHub Release.
- Kerangka HSO (*Hook-Story-Offer*) dan FAB (*Feature-Advantage-Benefit*) pada referensi copywriting pemasaran.
- Panduan jembatan anti-bot (*anti-robot bridges*) dan tabel perbandingan hook AI vs manusia (masalah, angka, fitur, edukasi, B2B) pada referensi media sosial.

### Fixed

- **Kapital judul.** Versi sebelumnya menyebut gaya kalimat sebagai satu-satunya yang benar dan menghitung judul berkapital tiap kata sebagai slop. EYD V butir F.21 justru meminta kapital di tiap kata judul kecuali kata tugas. L10, `ejaan-eyd.md`, bahasa-seo, dan bahasa-website kini mengikuti EYD V; gaya kalimat tetap sah sebagai gaya selingkung yang seragam. `CONTOH.md` diberi catatan revisi.
- `memerhatikan` dicatat tidak baku (KBBI VI: *memperhatikan*); `tepercaya`, `produktivitas` ditambahkan ke `kata-baku.md`.
- Penulisan *maha-* dipastikan dari laman EYD V: terpisah dan berkapital (*Yang Maha Esa*).
- Rujukan domain `kemdikbud.go.id` (sudah tidak aktif) diganti `kemendikdasmen.go.id` untuk KBBI, EYD, dan PASTI.

### Changed

- Batas hashtag kini batas platform: Instagram (Desember 2025) dan TikTok membatasi 5 per unggahan.
- Aturan superlatif merujuk EPI Amandemen 2020 butir 1.2.2 beserta definisi buktinya; ditambah ketentuan *gratis*, *100%*, *halal*, *satu-satunya*.
- Syarat membaca `frasa-terlarang.md`, `kata-baku.md`, dan `ejaan-eyd.md` diseragamkan dan diringankan untuk teks pendek, setelah uji tulis dengan agen menunjukkan aturan antarskill tidak sejalan.
- Contoh teladan yang melanggar larangan paket sendiri (hook QRIS, pembuka artikel SEO) ditulis ulang.
- L6 tidak lagi menjatah transisi "satu kali per teks"; yang dilarang transisi di dua paragraf beruntun dan pengulangan dalam jarak dekat.
- Larangan tanda pisah dijelaskan sebagai keputusan gaya paket yang lebih ketat daripada EYD V; Wikipedia memindahkan tanda pisah ke indikator historis per September 2026.
- Klaim "hiruk pikuk tervalidasi penutur asli" diturunkan sesuai buktinya (satu unggahan Threads).
- Menghapus bagian versioning dan rilis dari `README.md` sehingga dokumentasi perubahan sepenuhnya berada di `CHANGELOG.md`.
- Memperluas daftar frasa pemasaran terlarang (L5 dan `frasa-terlarang.md`) untuk menangkal slop khas AI marketing seperti "kini hadir sebagai solusi", "tak perlu khawatir lagi", "siap menemani langkah Anda", "rasakan perbedaannya", dan pengandaian mengawang "bayangkan jika".
- Memperjelas bahwa angka, contoh, dan adegan faktual harus bersumber; contoh hook tidak lagi menyarankan angka rekaan.
- Memperbaiki aturan hook dan CTA media sosial agar pembuka terdengar alami dan ajakan menyimpan sesuai manfaat isi.
- Menambahkan rujukan riset tentang pola teks AI dengan batasan eksplisit bahwa temuan korpus bahasa Inggris tidak dapat dipakai sebagai detektor kalimat Indonesia.

## [1.3.0] - 2026-10-25

### Added

- Installation instructions for Codex and OpenCode, including global and project-level setup.

### Changed

- Simplified the router and core skill workflow to load only relevant references and avoid duplicate checks.
- Made the em dash prohibition explicit for formal and consultative writing.
