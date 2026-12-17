# Sumber

Folder ini mencatat rujukan penyusunan paket. Riset awal berlangsung pada 1 Agustus 2026, disusul pemeriksaan kaidah dan pola klise pada 21 November. Pada 17 Desember 2026, peninjauan berfokus pada butir EYD V, lema KBBI terpilih, etika iklan, aksesibilitas, panduan pencarian, dan pelaporan penelitian. Catatan lama dipertahankan untuk penelusuran; tidak semua tautan lama diperiksa ulang.

| Berkas | Isi | Dipakai di skill |
|---|---|---|
| [ivan-lanin-dan-kaidah.md](ivan-lanin-dan-kaidah.md) | Prinsip Ivan Lanin, padanan istilah, kata baku, EYD V, kesalahan struktur kalimat | bahasa-inti |
| [ai-slop.md](ai-slop.md) | Ciri tulisan AI (Indonesia & internasional), kajian frekuensi kata, penanda format | bahasa-inti (frasa-terlarang) |
| [copywriting-ux-writing.md](copywriting-ux-writing.md) | UX writing praktisi Indonesia, sapaan/register, konvensi platform, CTA, aturan iklan EPI, bahasa Jaksel | bahasa-marketing, bahasa-website |
| [seo-dan-akademik.md](seo-dan-akademik.md) | Perilaku pencarian Indonesia, on-page, helpful content Google, kalimat efektif akademik, sitasi & referensi fiktif | bahasa-seo, bahasa-peneliti |

## Penanda mutu sumber

- **[P] Primer/praktisi**: dokumen resmi, tulisan pelaku langsung (Google Search Central, Medium tim Gojek/tiket.com, tulisan Ivan Lanin sendiri).
- **[S] Sekunder**: blog agensi/media; mutunya campuran. Angka dari sumber [S] tanpa sitasi primer tidak dijadikan aturan keras.
- **[A] Akademik**: jurnal/repositori kampus.

## Aturan pemeliharaan

1. Klaim kebahasaan diverifikasi ke kbbi.kemendikdasmen.go.id, ejaan.kemendikdasmen.go.id, atau pasti.kemendikdasmen.go.id sebelum diubah di skill.
2. Tiap berkas mencantumkan "catatan keandalan": butir yang sumbernya lemah atau bertentangan. Jangan menghapus catatan itu; perbarui bila ada bukti baru.
3. Pola klise adalah penilaian redaksi, bukan bukti kepengarangan. Bedakan kaidah bahasa, saran genre, dan dugaan tentang perilaku pembaca. Jangan menjadikan panjang judul, jumlah subjudul, atau pilihan gaya sebagai aturan resmi tanpa sumber.
4. Untuk setiap pola baru di pemeriksa, uji contoh bermasalah **dan** pemakaian sah yang mirip. Jika penilaian tergantung makna, gunakan TINJAU atau serahkan kepada penyunting. Jalankan `python3 -m unittest discover -s tests` sebelum merilis.
5. [Studi paket](../penelitian/laporan.md) menyoroti klaim tambahan di luar bahan, misalnya aturan hukum yang belum diperiksa. Itulah dasar pemeriksaan balik terhadap brief. Jangan mengubah pemeriksa beku atau keluaran studi saat memperbarui panduan.
