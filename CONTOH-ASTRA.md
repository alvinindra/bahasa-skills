# Contoh Penggunaan dengan GPT-6.3 Astra

Contoh ini disusun bersama GPT-6.3 Astra pada 17 Desember 2026 untuk memperagakan cara memakai paket. Prompt, hasil, dan catatan sudah disunting untuk pembaca. Semua produk dan data contoh bersifat fiktif. Ini bukan rekaman percobaan buta, pengukuran model, atau bagian dari [studi v1.4.0](penelitian/laporan.md).

Jika paket sudah terpasang, coba teks pada bagian **Permintaan**. Jika bekerja langsung dari klon, awali dengan "Gunakan `SKILL.md` di akar bahasa-skills dan ikuti rujukan yang sesuai." Bagian **Yang diperiksa** adalah panduan penilaian bagi pembaca, bukan bagian jawaban yang harus dihasilkan.

## 1. Sunting ejaan saja

**Permintaan**

> Benerin ejaannya aja, jangan ubah nada chat ini: "Kamu pilih yang mana? Aku bisa bantu mengkonfirmasi jadwalnya. Kapanpun kamu siap, kabari aku disini, ya."

**Hasil**

```text
Kamu pilih yang mana? Aku bisa bantu mengonfirmasi jadwalnya. Kapan pun kamu siap, kabari aku di sini, ya.
```

**Yang diperiksa:** [Inti](skills/bahasa-inti/SKILL.md) mempertahankan *aku*, *kamu*, dan pertanyaan pilihan. *Yang mana* tidak perlu diganti. Tidak ada alasan untuk mengubah percakapan ini menjadi surat resmi.

## 2. Cek tanpa menulis ulang

**Permintaan**

> Periksa pesan ini. Tunjukkan dua masalah terpenting, jangan tulis versi baru. "Anda bisa mengunduh bukti pembayaranmu disini."

**Hasil**

> 1. "Anda" dan "-mu" menyapa orang yang sama dengan dua ragam berbeda. Jika memakai "Anda", gunakan "bukti pembayaran Anda".
> 2. "Disini" menunjukkan tempat. Pisahkan kata depannya menjadi "di sini".

**Yang diperiksa:** [Penyuntingan](skills/bahasa-inti/references/penyuntingan.md) menghasilkan dua temuan, bukan satu paragraf pengganti. Pindaian otomatis tidak menggantikan pemeriksaan makna dan sapaan.

## 3. Terjemahkan pesan aplikasi

**Permintaan**

> Lokalkan pesan ini ke bahasa Indonesia. Kembalikan JSON saja. Pertahankan nama kunci dan variabel. `{"notice":"Hi {name}, you don't have to upload a receipt for orders under {limit}."}`

**Hasil**

```json
{"notice":"Halo, {name}. Untuk pesanan di bawah {limit}, Anda tidak perlu mengunggah struk."}
```

**Yang diperiksa:** [Penerjemahan](skills/bahasa-inti/references/penerjemahan.md) menjaga arti *tidak wajib*, bukan *dilarang*. Pesanan yang nilainya tepat sama dengan batas tidak termasuk. Tidak ada angka, mata uang, atau kunci baru.

## 4. Ringkas pengumuman kerja

**Permintaan**

> Jadikan dua kalimat untuk grup kantor. Perubahan jam layanan hanya berlaku Jumat, 18 Desember 2026. Loket pengambilan dokumen tutup pukul 14.00, bukan 16.00 seperti biasa. Loket pengembalian tetap tutup pukul 16.00. Tidak ada perubahan lain.

**Hasil**

```text
Khusus Jumat, 18 Desember 2026, loket pengambilan dokumen tutup pukul 14.00, bukan pukul 16.00 seperti biasanya. Loket pengembalian tetap tutup pukul 16.00.
```

**Yang diperiksa:** [Komunikasi kerja](skills/bahasa-inti/references/komunikasi-kerja.md) membedakan *khusus Jumat* dari *mulai Jumat*. Kedua loket disebut agar pembaca tidak mengira semua layanan tutup lebih awal.

## 5. Jualan tanpa mengarang detail

**Permintaan**

> Tulis caption Instagram singkat, santai, tanpa tagar, untuk pembeli yang ingin sarapan roti pada Senin. Menu baru: roti sobek pandan keju Rp28.000. Pesan lewat WhatsApp paling lambat sehari sebelumnya pukul 17.00. Gunakan hanya informasi ini.

**Hasil**

```text
Mau sarapan roti sobek pandan keju hari Senin? Menu baru ini harganya Rp28.000.

Pesan lewat WhatsApp paling lambat Minggu pukul 17.00, ya.
```

**Yang diperiksa:** [Marketing](skills/bahasa-marketing/SKILL.md) mengubah batas relatif menjadi hari yang jelas. Tidak ada nomor rekaan, "tautan di bio", janji pengantaran, atau klaim stok.

## 6. Bedakan transaksi gagal dari status yang belum jelas

**Permintaan**

> Tulis judul, isi, dan satu tombol untuk aplikasi tabungan kelas. Koneksi terputus setelah wali kelas mengirim setoran. Hasilnya belum diketahui. Ada halaman Riwayat Setoran. Gunakan sapaan Anda.

**Hasil**

```text
Judul: Status setoran belum diketahui
Isi: Koneksi terputus setelah Anda mengirim setoran. Periksa Riwayat Setoran sebelum mengirim lagi.
Tombol: Lihat riwayat
```

**Yang diperiksa:** [Website](skills/bahasa-website/SKILL.md) tidak menjamin saldo tetap atau menyuruh pengguna mengulang setoran. Jika sistem sudah memastikan setoran gagal, barulah pesan dan tindakannya bisa berbeda.

## 7. Jawab kueri tanpa mengarang daya tahan

**Permintaan**

> Buat judul dan pembuka blog tiga kalimat untuk kueri "cara menyimpan cabai agar tahan lama". Sapa pembaca dengan kamu. Hanya pakai bahan ini: cuci cabai, keringkan, buang tangkai, simpan di kulkas dalam wadah kedap udara berlapis tisu, ganti tisu bila lembap.

**Hasil**

```text
Cara Menyimpan Cabai agar Tahan Lama di Kulkas

Setelah kamu mencuci dan mengeringkan cabai, buang tangkainya. Lapisi wadah kedap udara dengan tisu, masukkan cabai, lalu simpan di kulkas. Ganti tisu jika sudah lembap.
```

**Yang diperiksa:** [SEO](skills/bahasa-seo/SKILL.md) menjawab dengan langkah yang tersedia. Judul tidak menjanjikan "awet 30 hari". Pembuka tidak mengulang kueri hanya untuk mengejar kata kunci.

## 8. Bedakan data survei dari pertanyaan penelitian

**Permintaan**

> Tulis latar belakang proposal dalam tiga kalimat. Survei internal SMA Puspa tahun 2026 terhadap 312 siswa mencatat 58% responden tidur kurang dari 7 jam pada malam sekolah. Penelitian akan mengkaji hubungan durasi tidur dengan konsentrasi belajar. Gunakan hanya data ini.

**Hasil**

```text
Menurut survei internal SMA Puspa tahun 2026, 58% dari 312 siswa yang disurvei tidur kurang dari 7 jam pada malam sekolah. Angka itu menggambarkan durasi tidur, tetapi belum menunjukkan kaitannya dengan konsentrasi belajar. Penelitian ini akan mengkaji hubungan antara durasi tidur dan konsentrasi belajar siswa.
```

**Yang diperiksa:** [Peneliti](skills/bahasa-peneliti/SKILL.md) tidak menghitung balik jumlah siswa dari persentase yang mungkin dibulatkan. Tidak ada hubungan sebab-akibat, nilai *p*, atau sitasi tambahan.

## Cara menilai hasil lain

Gunakan prompt yang sama tanpa menyalin jawabannya. Periksa apakah hasil tetap memenuhi batas di setiap contoh walau pilihan katanya berbeda. Ubah satu fakta untuk menguji kepekaan konteks: ganti *under* dengan *up to and including* pada contoh 3 atau *khusus* dengan *mulai* pada contoh 4. Jawaban harus ikut berubah. Hitungan pola dari [pemeriksa](skills/bahasa-inti/scripts/periksa.py) tidak menguji perbedaan makna ini.
