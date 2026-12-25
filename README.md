<p align="center">
  <img src="assets/thumbnail.webp" alt="bahasa-skills" width="800">
</p>

# bahasa-skills

Paket skill untuk Claude Code, Antigravity, Codex, dan OpenCode untuk menulis bahasa Indonesia yang bermutu: diksi tepat, kaidah benar, ragam sesuai situasi, dan **bebas AI slop** (frasa klise, struktur generik, serta kosakata khas keluaran mesin).

Repo: https://github.com/alvinindra/bahasa-skills

## Coba dengan satu permintaan

> Benerin ejaannya aja, jangan ubah nada chat ini: "Kamu pilih yang mana? Aku bisa bantu mengkonfirmasi jadwalnya. Kapanpun kamu siap, kabari aku disini, ya."

Hasil:

> Kamu pilih yang mana? Aku bisa bantu mengonfirmasi jadwalnya. Kapan pun kamu siap, kabari aku di sini, ya.

Tiga ejaan berubah. *Aku*, *kamu*, dan pertanyaan *yang mana* tetap ada. Permintaan membetulkan ejaan bukan izin untuk mengganti suara penulis.

Lihat [delapan contoh GPT-6.3 Astra](CONTOH-ASTRA.md), termasuk terjemahan JSON, pesan transaksi yang belum terkonfirmasi, dan latar belakang proposal dengan sumber terbatas. Setiap contoh menyertakan permintaan, hasil, dan hal yang perlu diperiksa.

## Apa yang diperiksa

- **Keutuhan makna.** Bedakan "tidak perlu" dari "tidak boleh", "hingga 70%" dari "70%", dan "diusulkan" dari "disetujui". Saat pengguna membatasi bahan, jangan menambahkan fakta dari luar.
- **Kaidah dan konteks.** Gunakan EYD V dan KBBI sesuai ragam. Bahasa laporan berbeda dari bahasa percakapan. Label produk, kode, variabel, dan kutipan langsung perlu dijaga.
- **Kejelasan.** Pangkas kalimat generik seperti "Di era digital yang serba cepat ini" jika tidak membawa informasi. Jangan menghapus istilah teknis, kata harfiah, atau penanda ketidakpastian yang penting.

Paket ini membantu menyunting tulisan, **bukan mendeteksi siapa penulisnya**. [Percobaan awal](CONTOH.md) memuat keluaran lintas model dengan aturan lama. [Studi v1.4.0](penelitian/laporan.md) membandingkan 24 naskah dalam tiga kondisi. Tidak ada selisih yang signifikan pada ukuran yang diuji. Salah satu keluaran dengan skill tetap menyisipkan rujukan hukum dari ingatan. Karena itu, pemeriksaan sumber tidak boleh digantikan oleh hitungan pola.

## Isi paket

| Berkas | Untuk apa |
|---|---|
| [bahasa-inti](skills/bahasa-inti/SKILL.md) | Pemandu arah ke skill kategori dan panduan tugas umum: [aturan dasar](skills/bahasa-inti/references/aturan-dasar.md), ragam, kata baku, padanan istilah, EYD V, [penyuntingan](skills/bahasa-inti/references/penyuntingan.md), [penerjemahan](skills/bahasa-inti/references/penerjemahan.md), dan [komunikasi kerja](skills/bahasa-inti/references/komunikasi-kerja.md). |
| [periksa.py](skills/bahasa-inti/scripts/periksa.py) | Pemeriksa lokal: pola klise, kesalahan ejaan, judul, tagar, dan konsistensi sapaan. Python 3.8+, tanpa dependensi tambahan. |
| [bahasa-marketing](skills/bahasa-marketing/SKILL.md) | Materi pemasaran: caption media sosial (Instagram, TikTok, X, LinkedIn, Facebook), iklan, email, tagline, brand voice. |
| [bahasa-website](skills/bahasa-website/SKILL.md) | Teks situs dan antarmuka: UX writing, microcopy, tombol, pesan galat, halaman landing, produk, tentang kami, FAQ. |
| [bahasa-seo](skills/bahasa-seo/SKILL.md) | Konten organik: riset kata kunci, search intent, title dan meta description, struktur heading, standar helpful content Google. |
| [bahasa-peneliti](skills/bahasa-peneliti/SKILL.md) | Karya ilmiah: ragam akademik, kalimat efektif, struktur IMRaD, abstrak, dan larangan mutlak referensi fiktif. |
| [sumber/](sumber/) | Dokumentasi semua rujukan riset yang dipakai menyusun paket ini, beserta catatan mutu sumbernya. |
| [CONTOH-ASTRA.md](CONTOH-ASTRA.md) | Delapan contoh penggunaan dan kriteria penilaian, terpisah dari [arsip percobaan](CONTOH.md) serta [penelitian](penelitian/laporan.md). |

## Instalasi

**Claude Code: pasang sebagai plugin** (skill terpicu otomatis lewat description masing-masing):

```bash
claude plugin marketplace add alvinindra/bahasa-skills
```

Lalu di sesi Claude Code jalankan `/plugin install bahasa-skills@bahasa-skills`.

**Codex, OpenCode, dan Antigravity: pasang lewat [Skills CLI](https://skills.sh/).** Perintah ini hanya menyalin folder skill, tanpa berkas penelitian, situs, atau uji. Butuh Node.js.

```bash
npx skills add alvinindra/bahasa-skills
```

CLI akan menanyakan skill dan agen yang dipilih. Untuk langsung memasang kelima skill di semua proyek, sebutkan agennya:

```bash
npx skills add alvinindra/bahasa-skills --skill "*" -g -a codex
npx skills add alvinindra/bahasa-skills --skill "*" -g -a opencode
npx skills add alvinindra/bahasa-skills --skill "*" -g -a antigravity
```

Codex dan OpenCode memakai folder yang sama (`~/.agents/skills/`), jadi cukup jalankan salah satu. Hilangkan `-g` untuk memasang di proyek yang sedang dibuka saja.

**Pasang satu skill saja.** Setiap skill bisa dipakai sendiri, lengkap dengan aturan dasar dan pemeriksa otomatis:

```bash
npx skills add alvinindra/bahasa-skills --skill bahasa-marketing
```

| Kebutuhan | Skill |
|---|---|
| Satu skill serbaguna untuk menyunting, menerjemahkan, dan komunikasi kerja | `bahasa-inti` |
| Caption, iklan, dan email penawaran | `bahasa-marketing` |
| Teks situs dan aplikasi | `bahasa-website` |
| Artikel untuk mesin pencari | `bahasa-seo` |
| Skripsi, jurnal, dan laporan riset | `bahasa-peneliti` |
| Naskah campuran | Semuanya; `bahasa-inti` membantu memilih kategorinya |

**Tanpa Node.js.** Klon repo di folder mana pun, lalu salin folder yang diperlukan dari `skills/` ke folder skill agen, misalnya `~/.agents/skills/`.

**Setelah memasang,** buka sesi baru di agen, lalu coba [contoh permintaan di awal](#coba-dengan-satu-permintaan). Untuk melihat skill yang dipasang lewat Skills CLI, jalankan `npx skills list` di folder proyek atau `npx skills list -g` untuk instalasi global.

### Pindah dari v1

Mulai v2.0.0, `SKILL.md` di akar repo dihapus dan perannya dipindahkan ke `bahasa-inti`. Pengguna plugin Claude Code cukup memperbarui plugin, lalu memulai ulang Claude Code:

```bash
claude plugin marketplace update bahasa-skills
claude plugin update bahasa-skills@bahasa-skills
```

Jika sebelumnya memasang lewat `git clone`, hapus folder klon lama, lalu pasang ulang dengan perintah di atas:

- Codex dan OpenCode: `~/.agents/skills/bahasa-skills`
- Antigravity: `~/.gemini/config/skills/bahasa-skills`
- Per proyek: `.agents/skills/bahasa-skills`

Jika sebelumnya memakai Skills CLI, jalankan `npx skills remove bahasa-skills` (tambahkan `-g` untuk instalasi global) sebelum memasang ulang.

## Cara kerja

Setiap skill kategori membawa salinan aturan dasar, jadi bisa bekerja sendiri. `bahasa-inti` menangani tugas umum dan mengarahkan ke kategori yang terpasang. Bila kategorinya tidak terpasang, tugas tetap dikerjakan dengan aturan dasar.

Tentukan hasil yang diminta, lalu gunakan aturan dasar dan satu kategori utama bila perlu. Misalnya, caption tentang riset mengikuti Marketing, tetapi abstrak riset mengikuti Peneliti. Untuk tugas campuran, ambil rujukan tambahan seperlunya. "Cek saja" menghasilkan daftar temuan; "cek dan perbaiki" menghasilkan temuan dan suntingan.

Tanpa instalasi, buka klon ini di agen yang dapat membaca berkas lokal. Awali tugas dengan "Gunakan `skills/bahasa-inti/SKILL.md`." Python hanya diperlukan untuk pemeriksa otomatis; panduan tetap bisa dipakai tanpa menjalankan skrip.

## Pemeriksa otomatis

Skrip membaca berkas UTF-8 atau masukan standar dan mencetak temuan. Skrip tidak mengubah naskah atau memakai jaringan. Dari akar klon, jalankan perintah berikut dengan nama berkas yang sesuai. Di Windows, gunakan `python` bila itu nama perintah Python 3 di komputer Anda.

```bash
python3 skills/bahasa-inti/scripts/periksa.py draf.md
python3 skills/bahasa-inti/scripts/periksa.py --ragam resmi laporan.md
python3 skills/bahasa-inti/scripts/periksa.py --seo --json --ketat artikel.md
python3 skills/bahasa-inti/scripts/periksa.py - < draf.md
```

**KERAS** menandai pelanggaran yang perlu diperbaiki bila berlaku pada naskah. **TINJAU** meminta penilaian konteks. Jangan mengubah kutipan atau nama diri demi menurunkan hitungan. Periksa satu naskah atau unggahan per berkas agar sapaan dan tagar tidak dihitung bersama.

- `--ragam beku|resmi|konsultatif|santai|akrab` menyesuaikan pemeriksaan dengan ragam teks. Pada ragam `beku`, semua temuan menjadi TINJAU karena rumusan harus dicocokkan dengan sumber.
- `--seo` meninjau judul pertama yang dikenali bila lebih dari 60 karakter. Ini patokan redaksi, bukan batas resmi Google.
- `--json` menghasilkan daftar hasil per berkas. `--keras-saja` menyembunyikan detail TINJAU, bukan hitungan dalam statistik.
- `--ketat` memberi kode keluar `1` jika ada temuan KERAS. Tanpa pelanggaran yang menggagalkan pemeriksaan, kodenya `0`. Kesalahan argumen atau pembacaan masukan menghasilkan `2`.

Blok kode, kode sebaris, dan tujuan tautan dilewati saat memeriksa ejaan. Temuan di dalam petikan ganda berpasangan pada satu baris hanya perlu ditinjau. Jika tanda petik sekadar mengapit seluruh draf, periksa isi draf tanpa pembungkus. Statistik kalimat memperkirakan ritme prosa, bukan menghitung semua judul, label, dan butir daftar.

Uji paket: `python3 -m unittest discover -s tests -v`. Pindaian otomatis tidak bisa membuktikan kebenaran data atau kesetiaan terjemahan.

## Dasar rujukan

Seluruh sumber terdokumentasi di [sumber/](sumber/). Garis besarnya:

- Ivan Lanin: kerangka "baik, benar, luwes", lima ragam formalitas, *Xenoglosofilia: Kenapa Harus Nginggris?* (2018), *Recehan Bahasa* (2020), Narabahasa.
- [EYD Edisi V](https://ejaan.kemendikdasmen.go.id/), [KBBI VI Daring](https://kbbi.kemendikdasmen.go.id/), dan [PASTI](https://pasti.kemendikdasmen.go.id/). Catatan pemeriksaan kaidah dan lema terpilih ada di [rujukan bahasa](sumber/ivan-lanin-dan-kaidah.md).
- Wikipedia *Signs of AI writing* (dibaca ulang November 2026), kajian *excess vocabulary* (Kobak dkk., Science Advances 2025), kerangka Antislop (Paech dkk., 2025), serta pengamatan penyunting Indonesia, diadaptasi ke penanda slop berbahasa Indonesia.
- Etika Pariwara Indonesia Amandemen 2020, panduan aksesibilitas W3C WAI, Google Search Central, serta pedoman pelaporan dan sitasi sesuai jenis penelitian.

## Struktur

```
bahasa-skills/
├── .claude-plugin/           # manifest plugin & marketplace
├── alat/                     # skrip penyalin aturan dasar
├── assets/                   # thumbnail repo
├── pratinjau/laman/          # situs statis dan contoh interaktif
├── skills/
│   ├── bahasa-inti/          # pemandu arah + sumber aturan dasar + scripts/periksa.py
│   ├── bahasa-marketing/     # panduan media sosial dan copywriting + salinan aturan dasar
│   ├── bahasa-website/       # panduan UX writing dan halaman situs + salinan aturan dasar
│   ├── bahasa-seo/           # panduan kata kunci dan on-page + salinan aturan dasar
│   └── bahasa-peneliti/      # panduan kalimat akademik dan sitasi + salinan aturan dasar
├── sumber/                   # dokumentasi rujukan riset
├── tests/                    # uji paket dan pemeriksa otomatis
├── penelitian/               # studi v1.4.0 beserta data dan pemeriksa beku
├── CONTOH-ASTRA.md           # contoh penggunaan saat ini
├── CONTOH.md                 # arsip percobaan lintas model
└── README.md
```

## Pemeliharaan

Aturan dasar, rujukan ejaan, dan `periksa.py` di skill kategori adalah salinan dari `bahasa-inti`. Sunting hanya di `skills/bahasa-inti/`, lalu jalankan `python3 alat/sinkron.py`. Uji paket gagal jika ada salinan yang berbeda.

Jika ragu pada satu lema, periksa makna dan label ragamnya di KBBI. Lihat [catatan keandalan](sumber/ai-slop.md) untuk batas bukti pola klise dan [riwayat perubahan](CHANGELOG.md) untuk pembaruan paket.
