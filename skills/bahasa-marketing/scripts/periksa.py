#!/usr/bin/env python3
"""Pemeriksa slop dan salah tulis untuk teks bahasa Indonesia (bahasa-skills).

Pemakaian:
  python3 periksa.py draf.md
  python3 periksa.py --ragam resmi laporan.md
  cat caption.txt | python3 periksa.py -
  python3 periksa.py --json --ketat draf.md

Tingkat temuan:
  KERAS   melanggar kaidah atau aturan paket. Perbaiki bila berlaku pada naskah.
  TINJAU  butuh penilaian. Sah bila ada alasannya; ubah bila hanya kebiasaan.

Kode mengikuti sepuluh kelompok pola di aturan-dasar.md (L1 sampai L10), ditambah
EJ (ejaan dan kata baku), TB (tata bahasa), KS (konsistensi), dan PG (pola
pengganti). Teks di dalam backtick dan blok kode dilewati. Temuan di dalam
petikan berpasangan sebaris dan teks beku hanya perlu ditinjau.
Skrip ini hanya mengenali pola yang tampak dari kata
dan tanda baca. Spesifisitas, dasar klaim, dan ketepatan ragam tetap harus dibaca
sendiri: nol temuan tidak berarti teks sudah baik.

Hanya memakai pustaka standar Python 3.8+. Skrip ini hanya membaca berkas yang
disebut (atau stdin) dan mencetak temuan: tanpa akses jaringan, tanpa menulis
berkas, dan tanpa mengeksekusi isi teks yang diperiksa.
"""

import argparse
import json
import re
import statistics
import sys

KERAS, TINJAU = "KERAS", "TINJAU"

# (kode, tingkat, nama, pola, saran)
ATURAN = [
    # ---- L1 pembuka klise
    ("L1", KERAS, "pembuka klise zaman",
     r"\b(di|pada) (tengah )?(era|zaman) (yang )?(digital|modern|globalisasi|teknologi|informasi|disrupsi"
     r"|serba \w+|sekarang|kini|saat ini|transformasi digital|kecerdasan buatan|industri 4\.0|society 5\.0)\b"
     r"|\bseiring (dengan )?(perkembangan|kemajuan|pesatnya|berkembangnya|berjalannya) "
     r"(teknologi|zaman|waktu|ilmu pengetahuan|era)\b"
     r"|\bdewasa ini\b|\b(tidak|tak) (dapat|bisa) di[pm]ungkiri\b"
     r"|\bdalam dunia [^.,\n]{1,30} yang (terus|semakin|kian|serba) \w+\b"
     r"|\bdi tengah (gempuran|derasnya arus|pesatnya)\b",
     "Hapus. Mulai dari fakta, angka, atau situasi yang khas topik ini."),
    ("L1", KERAS, "pembuka pertanyaan basa-basi",
     r"\b(pernahkah|pernah ?kah|pernah (nggak|gak|enggak) sih) (anda|kamu|kalian|kita) "
     r"(bertanya-tanya|merasa|membayangkan|berpikir|mengalami)\b"
     r"|\btahukah (anda|kamu|kalian)\b"
     r"|\bsiapa (sih )?yang (tidak|tak|nggak|gak) (kenal|mengenal|tahu)\b"
     r"|\bseperti yang (sudah |telah )?kita (ketahui|tahu)\b",
     "Sebut faktanya langsung, atau ajukan pertanyaan yang memuat detail nyata."),
    # ---- L2 penutup ritual
    ("L2", KERAS, "penutup ritual",
     r"\bsemoga (artikel|tulisan|informasi|penjelasan|ulasan|panduan) ini\b|\bsemoga bermanfaat\b"
     r"|\bsebagai (kesimpulan|penutup)\b|\bkesimpulannya\b"
     r"|\bdemikian(lah)? (artikel|pembahasan|ulasan|penjelasan|informasi)\b"
     r"|\bitulah (tadi )?(pembahasan|ulasan|penjelasan|beberapa|sejumlah)\b"
     r"|\bselamat mencoba\b|\btunggu apa lagi\b|\bjangan ragu untuk\b"
     r"|\bmari (kita )?bersama-sama\b"
     r"|\bdengan memahami (hal-hal|hal|penjelasan|uraian) (di atas|ini|tersebut)\b"
     r"|\bsemua (kembali|tergantung) (ke|kepada|pada) (anda|kamu|preferensi|kebutuhan|pilihan)\b"
     r"|\bmasa depan [^.\n]{1,40} (terlihat|tampak) (sangat )?(cerah|menjanjikan)\b",
     "Akhiri di kalimat terakhir yang berisi informasi, atau beri satu langkah konkret."),
    # ---- L3 paralelisme negatif
    ("L3", TINJAU, "paralelisme negatif",
     r"\b(bukan|tidak|tak|nggak|gak|enggak) (hanya|cuma|sekadar|sekedar|semata|melulu)\b"
     r"[^.!?\n]{0,120}?\b(tetapi|tapi|namun|melainkan)\b"
     r"|\bbukan (lagi )?(sekadar|sekedar)\b|\blebih dari (sekadar|sekedar)\b"
     r"|\bbukan lagi [^.!?\n]{1,60}?,? ?(melainkan|tetapi|tapi)\b"
     r"|\bbukan (soal|tentang)\b[^.!?\n]{0,80}?\b(melainkan|tapi|tetapi|ini) (soal|tentang)\b",
     "Ringkas kontras kosong; pertahankan kedua fakta atau koreksi yang memang perlu."),
    # ---- L5 kosakata slop
    ("L5", KERAS, "kosakata slop",
     r"\bmengupas tuntas\b|\bmercusuar harapan\b|\bpermadani (kehidupan|budaya)\b"
     r"|\blanskap (digital|bisnis|industri|persaingan|teknologi|pendidikan|politik|media|ekonomi|pemasaran|kompetitif)\b"
     r"|\bmembuka potensi\b|\bbukti nyata komitmen\b|\bgame[- ]changer\b|\bpengubah permainan\b"
     r"|\b(ke )?level (berikutnya|selanjutnya)\b"
     r"|\byang terus berkembang\b|\bsegudang\b|\bmengungkap (rahasia|misteri)\b"
     r"|\b(memainkan|memegang) peran(an)? (yang )?(sangat )?(penting|krusial|vital|kunci)\b",
     "Pakai kata biasa (penting, membahas, di, memakai) atau sebut faktanya."),
    ("L5", TINJAU, "kosakata bergantung konteks",
     r"\b(hiruk[- ]pikuk|krusial|menyelami|menyelam lebih dalam|menggali lebih dalam|menggarisbawahi"
     r"|garda terdepan|(?:dalam|di) ranah|holistik|sinergi|transformatif|menavigasi|beresonansi"
     r"|tanpa hambatan|(?:secara|dengan) mulus)\b",
     "Pertahankan makna harfiah atau teknis. Perjelas bila sekadar penguat."),
    ("L5", KERAS, "kiasan puitis klise",
     r"\b(merajut|menenun|menyulam) (masa depan|asa|mimpi|kebersamaan|harapan|kisah|cerita|makna|kenangan)\b"
     r"|\bmenjelma (menjadi|sebagai)\b|\bsaksi bisu\b|\btak lekang oleh waktu\b|\bsurga tersembunyi\b"
     r"|\bmemanjakan (mata|lidah)\b|\bdenyut nadi (kota|ekonomi|kehidupan)\b|\bsimfoni (rasa|kehidupan)\b",
     "Ganti kiasan dengan deskripsi konkret."),
    ("L5", KERAS, "jembatan pemasaran klise",
     r"\bkini hadir\b|\bhadir (sebagai solusi|untuk menjawab kebutuhan|menjawab kebutuhan|memberikan solusi)\b"
     r"|\bsolusi (terbaik|tepat|jitu|lengkap|terpercaya|tepercaya|praktis|cerdas|all-in-one)\b"
     r"|\b(tak|tidak|nggak|gak) perlu (pusing|khawatir|repot|bingung|ribet) lagi\b"
     r"|\bsiap menemani\b|\brasakan (perbedaannya|sensasinya|pengalaman)\b"
     r"|\bbayangkan (jika|kalau|betapa|bila)\b"
     r"|\bjangan (sampai )?(lewatkan|ketinggalan|terlewat|kelewatan)\b"
     r"|\bpengalaman (yang )?(tak|tidak) terlupakan\b|\bdirancang khusus untuk\b"
     r"|\bpilihan (tepat|cerdas|terbaik)\b|\bwajib (dicoba|diketahui|dikunjungi|punya|dimiliki)\b"
     r"|\bkualitas terbaik\b|\bdengan bangga (mengumumkan|mempersembahkan|menghadirkan|memperkenalkan)\b",
     "Sebut produk dan tindakannya langsung; ganti janji dengan fakta dari brief."),
    # ---- L7 kalimat meta dan kata pengisi
    ("L7", KERAS, "kalimat meta",
     r"\b(artikel|tulisan|panduan|pembahasan|makalah) ini akan (membahas|mengulas|menjelaskan|mengupas)\b"
     r"|\b(dalam|di|pada) (artikel|tulisan|pembahasan|kesempatan) (ini|kali ini),? "
     r"(kita|kami|saya|penulis|kamu|anda) akan\b"
     r"|\bmari (kita )?(simak|bahas|telusuri|kupas|lihat lebih)\b|\byuk,? (kita )?(simak|bahas|intip|kupas)\b"
     r"|\bsimak (ulasan|penjelasan|pembahasan|selengkapnya|sampai (habis|akhir|selesai))\b"
     r"|\btanpa berlama-lama\b|\bsebelum (membahas|masuk) lebih (lanjut|jauh|dalam)\b"
     r"|\bseperti yang (telah|sudah) (disebutkan|dijelaskan|dibahas)\b",
     "Hapus; langsung sampaikan isinya."),
    ("L7", KERAS, "kata pengisi",
     r"\b(perlu|penting) (untuk )?(diingat|diketahui|dicatat|diperhatikan|digarisbawahi|dipahami) bahwa\b"
     r"|\bpatut dicatat\b|\bdapat dikatakan bahwa\b|\bmerupakan hal yang (sangat )?penting\b",
     "Hapus; kalimatnya tetap berdiri."),
    ("L7", TINJAU, "kata pengisi",
     r"\b(tentunya|pastinya|sejatinya|pada dasarnya|pada hakikatnya|secara keseluruhan|dalam hal ini"
     r"|tidak dapat dipisahkan dari)\b",
     "Ringkas hanya jika makna tetap utuh."),
    ("L7", TINJAU, "pertanyaan dijawab sendiri",
     r"(^|[.!?]\s+)(hasilnya|kabar baiknya|masalahnya|jawabannya|artinya|faktanya|intinya|solusinya)\?\s"
     r"|\b(mengapa|kenapa) (ini|hal ini|itu) penting\?",
     "Ubah jadi pernyataan."),
    ("L7", TINJAU, "pembuka bertahap",
     r"(^|[.!?]\s+)(faktanya,|jujur saja,|sejujurnya,|begini,|menariknya,|yang menarik(nya)?,?"
     r"|inilah (kuncinya|intinya)|nah, ini dia|pertanyaannya:|kabar (baiknya|gembira(nya)?)( lagi)?[:,!])",
     "Hapus pengantarnya; sampaikan isinya."),
    # ---- L8 kabur
    ("L8", TINJAU, "atribusi kabur",
     r"\b(para|banyak|sejumlah|beberapa|sebagian) (ahli|pakar|peneliti|pengamat|orang)( \w+)? "
     r"(menilai|berpendapat|percaya|mengatakan|menyebut(kan)?|sepakat|meyakini)\b"
     r"|\b(sejumlah|banyak|beberapa|berbagai) (penelitian|studi|riset|survei|sumber) "
     r"(menunjukkan|membuktikan|menyebutkan|mengungkap(kan)?)\b"
     r"|\bmenurut (para ahli|para pakar|berbagai sumber)\b",
     "Periksa apakah sumbernya sudah jelas dan mendukung klaim. Jangan mengarang rujukan."),
    ("L8", TINJAU, "lindung nilai bertumpuk",
     r"\b(mungkin|barangkali|bisa jadi|cenderung|relatif|agaknya)\b[^.!?\n]{0,25}"
     r"\b(mungkin|barangkali|bisa jadi|cenderung|relatif)\b",
     "Satu penanda ketidakpastian cukup."),
    # ---- L9 jejak asisten, menjilat, superlatif
    ("L9", KERAS, "jejak asisten",
     r"(^|\n)\s*(tentu|tentu saja|baik|baiklah)[!,]\s+(berikut|ini dia|saya akan)\b"
     r"|\bsemoga membantu\b|\bsebagai (sebuah )?(model bahasa|asisten ai)\b"
     r"|\b(apakah (anda|kamu) (ingin|mau)|mau|perlu) saya "
     r"(buatkan|bantu|tambahkan|sesuaikan|lanjutkan|perpendek|ubah)\b"
     r"|\bsaya (juga )?bisa (membuatkan|menambahkan|menyesuaikan|menyusun)\b"
     r"|\bjika (ada|anda memiliki|kamu punya) pertanyaan (lain|lebih lanjut)\b",
     "Serahkan teksnya saja, tanpa pengantar dan tanpa tawaran lanjutan."),
    ("L9", KERAS, "menjilat",
     r"\b(pertanyaan|ide|poin|pemikiran) yang (sangat )?(bagus|menarik|luar biasa|tepat)\b"
     r"|\b(anda|kamu) benar sekali\b",
     "Hapus; langsung jawab."),
    ("L9", TINJAU, "superlatif butuh bukti",
     r"\b(terbaik|termurah|terlengkap|tercepat|terdepan|terlaris|nomor satu"
     r"|no\. ?1|satu-satunya|revolusioner|dijamin)\b",
     "Jika ini klaim keunggulan dalam iklan, sebutkan buktinya atau gunakan fakta produk."),
    # ---- L10 format dan jejak alat
    ("L10", KERAS, "jejak alat",
     r"oaicite|contentReference|turn\d+(search|view|news)\d+"
     r"|【[^】\n]*】|\[cite: ?\d+\]",
     "Hapus; itu sisa keluaran mesin."),
    ("L10", KERAS, "templat belum diisi",
     r"\[(nama|tanggal|alamat|nomor|link|tautan|url|perusahaan|produk|merek|brand|kota|jabatan|judul|harga)"
     r"\b[^\]\n]{0,30}\](?![\[(])",
     "Isi dengan data nyata, atau tanyakan ke pengguna."),
    ("L10", KERAS, "tanda seru ganda", r"!{2,}", "Satu tanda seru sudah keras."),
    ("L10", KERAS, "hashtag generik",
     r"(?<!\w)#(fyp|foryou|foryoupage|viral|trending|xyzbca|fypシ)\b",
     "Pakai hashtag yang spesifik untuk isi unggahan."),
    # ---- EJ / TB
    ("EJ", KERAS, "kata depan dirangkai",
     r"\b(dimana|kemana|disini|disitu|disana|diantara|diatas|dibawah|didalam|diluar|disamping"
     r"|kedalam|keatas|kebawah|kesana|kesini|kesitu|dimanakah|kemanakah)\b",
     "Kata depan di/ke ditulis terpisah: di mana, di sini, ke dalam."),
    ("EJ", KERAS, "awalan di- dipisah",
     r"\bdi\s+(baca|tulis|kirim|terima|unduh|unggah|hapus|simpan|ubah|buat|pakai|pilih|lihat|jual|beli"
     r"|bayar|buka|minta|gunakan|lakukan|berikan|sampaikan|temukan|perlukan|tentukan)(kan|nya)?\b",
     "Rangkaikan awalan pasif dengan kata kerja, misalnya ditulis atau dikirim."),
    ("EJ", TINJAU, "di tutup atau ditutup",
     r"\bdi\s+tutup\b",
     "Tulis ditutup untuk tindakan. Pisahkan jika tutup adalah benda, misalnya di tutup botol."),
    ("EJ", KERAS, "partikel pun dirangkai",
     r"\b(apa|siapa|kapan|(?:di|ke)?mana|saya|kamu|kami|kita|mereka|dia|satu|sedikit)pun\b",
     "Pisahkan pun: apa pun, siapa pun, kapan pun, di mana pun."),
    ("EJ", KERAS, "partikel per dirangkai",
     r"\bper(jam|hari|minggu|bulan|tahun|orang|lembar)\b",
     "Untuk arti 'tiap', pisahkan per: per jam, per bulan."),
    ("EJ", KERAS, "penulisan rupiah",
     r"\brp(?:\.?\s*\d+(?:\.\d{3})*,-|(?:\.\s*|\s+)(?=\d))",
     "Rangkaikan Rp dengan angka tanpa titik setelah Rp. Tulis sen dengan angka, misalnya Rp50.000,00."),
    ("EJ", KERAS, "gabungan kata",
     r"\b(terimakasih|(?:ber)?tanggungjawab|(?:be)?kerjasama|orangtua|walikota|sosial media)\b",
     "terima kasih, tanggung jawab, kerja sama, orang tua, wali kota, media sosial."),
    ("EJ", KERAS, "bentuk serangkai dipisah",
     r"\b(nara sumber|olah raga|pasca (sarjana|panen|pandemi)|non aktif|ekstra kurikuler)\b",
     "Tulis serangkai: narasumber, olahraga, pascasarjana, pascapanen, pascapandemi, nonaktif, ekstrakurikuler."),
    ("TB", KERAS, "kopula ganda", r"\badalah merupakan\b|\bmerupakan adalah\b", "Pilih satu."),
    ("TB", TINJAU, "adalah + untuk", r"\badalah untuk\b", "'tujuannya adalah untuk X' menjadi 'tujuannya X'."),
    ("TB", TINJAU, "keterangan arah",
     r"\b(naik ke atas|turun ke bawah|mundur ke belakang|maju ke depan)\b",
     "Buang keterangan yang berlebih, tetapi pertahankan tujuan seperti ke atas panggung."),
    ("TB", KERAS, "pleonasme",
     r"\bagar supaya\b|\bdemi untuk\b|\bsejak dari\b|\bmulai sejak\b|\bdalam rangka untuk\b|\bdisebabkan karena\b"
     r"|\bseperti misalnya\b|\bpara hadirin\b|\bsangat \w+ sekali\b|\bsaling \w+-me\w+\b",
     "Buang salah satu."),
    ("TB", KERAS, "konjungsi ganda",
     r"\b(meskipun|walaupun|meski|walau)\b[^.!?\n]{3,100}?,\s*(tetapi|tapi|namun)\b"
     r"|\bkarena\b[^.!?\n]{3,100}?,\s*maka\b",
     "Satu konjungsi per hubungan."),
    ("TB", TINJAU, "subjek berkata depan",
     r"(^|[.!?]\s+)(bagi|kepada|dalam|dari|menurut|berdasarkan) [^.,!?\n]{3,60} "
     r"(menunjukkan|menyatakan|menyebutkan|membuktikan|mengatakan|memutuskan|dipersilakan)\b",
     "'Dalam laporan ini menunjukkan' menjadi 'Laporan ini menunjukkan'."),
    ("TB", TINJAU, "verba semu",
     r"\b(melakukan|memberikan|mengadakan) pe\w+an\b"
     r"|\bmengalami (peningkatan|penurunan|kenaikan)\b",
     "Verba tunggal lebih kuat: menganalisis, menjelaskan, naik."),
    ("TB", TINJAU, "kalke",
     r"\b(pada|di) (akhir|penghujung) hari(?: ini| itu)?,|\bmembuat (sebuah )?perbedaan\b"
     r"|\bsemoga (email|surel|pesan) ini menemukan\b",
     "Pakai ungkapan Indonesia yang wajar."),
]

ATURAN_TERKOMPILASI = [(k, t, n, re.compile(p, re.IGNORECASE), s) for k, t, n, p, s in ATURAN]

# Kata nonbaku -> baku. Rujukan akhir: KBBI Daring (kbbi.kemendikdasmen.go.id).
# Harus sama dengan references/kata-baku.md (diperiksa tests/test_periksa.py).
NONBAKU = {
    "silahkan": "silakan", "sekedar": "sekadar", "resiko": "risiko", "praktek": "praktik",
    "analisa": "analisis", "ijin": "izin", "idzin": "izin", "aktifitas": "aktivitas", "ambulan": "ambulans",
    "handal": "andal", "antri": "antre", "apotik": "apotek", "azas": "asas", "asik": "asyik",
    "atlit": "atlet", "otentik": "autentik", "cabe": "cabai",
    "cinderamata": "cendera mata", "cenderamata": "cendera mata",
    "detil": "detail", "diagnosa": "diagnosis", "efektifitas": "efektivitas", "ekstrim": "ekstrem",
    "elit": "elite", "hembus": "embus", "esei": "esai", "pebruari": "Februari", "pondasi": "fondasi",
    "frekwensi": "frekuensi", "hapal": "hafal", "hipotesa": "hipotesis", "ijasah": "ijazah",
    "himbau": "imbau", "hisap": "isap", "isteri": "istri", "jadual": "jadwal", "kaedah": "kaidah",
    "karir": "karier", "katagori": "kategori", "kuatir": "khawatir", "kawatir": "khawatir",
    "komplit": "komplet", "komplek": "kompleks", "konkrit": "konkret", "konsekwensi": "konsekuensi",
    "kreatifitas": "kreativitas", "produktifitas": "produktivitas", "kwalitas": "kualitas",
    "kwitansi": "kuitansi", "lembab": "lembap", "mahluk": "makhluk", "materai": "meterai",
    "milyar": "miliar", "nahkoda": "nakhoda", "nafas": "napas", "nasehat": "nasihat",
    "nopember": "November", "nomer": "nomor", "obyek": "objek", "faham": "paham", "perduli": "peduli",
    "fikir": "pikir", "parafrase": "parafrasa", "prihal": "perihal", "propinsi": "provinsi",
    "rapih": "rapi", "respon": "respons",
    "rejeki": "rezeki", "seksama": "saksama", "syaraf": "saraf", "sekertaris": "sekretaris",
    "sintesa": "sintesis", "supir": "sopir", "standard": "standar", "subyek": "subjek",
    "survey": "survei", "tehnik": "teknik", "tauladan": "teladan", "terlanjur": "telanjur", "terlentang": "telentang",
    "tentram": "tenteram", "teoritis": "teoretis", "trampil": "terampil", "hutang": "utang",
    "jaman": "zaman", "terpercaya": "tepercaya", "sholat": "salat", "shalat": "salat",
    "ramadhan": "Ramadan", "adzan": "azan", "mushola": "musala", "musholla": "musala",
}
# Bentuk yang hanya salah sebagai kata utuh (tidak diberi imbuhan otomatis).
NONBAKU_UTUH = {
    "merubah": "mengubah", "dirubah": "diubah",
    "mempengaruhi": "memengaruhi", "mempesona": "memesona", "memerhatikan": "memperhatikan",
    "mengkonfirmasi": "mengonfirmasi", "mengkonsumsi": "mengonsumsi",
    "mengkoordinasikan": "mengoordinasikan", "mengkomunikasikan": "mengomunikasikan",
    "mempublikasikan": "memublikasikan", "menterjemahkan": "menerjemahkan",
    "mempraktikan": "mempraktikkan", "jum'at": "Jumat", "do'a": "doa", "berdo'a": "berdoa",
}
# Perubahan imbuhan tidak selalu bisa ditebak dari penggantian kata dasar.
KOREKSI_BERIMBUHAN = {
    "beresiko": "berisiko", "mempraktekkan": "mempraktikkan", "menganalisa": "menganalisis",
    "mengantri": "mengantre", "menghimbau": "mengimbau", "merespon": "merespons",
    "dipersilahkan": "dipersilakan", "ketrampilan": "keterampilan",
    "berhutang": "berutang", "beraktifitas": "beraktivitas",
}
# Hanya akar berikut yang dicocokkan bersama imbuhan (beresiko, mempraktekkan,
# ketrampilan). Akar lain dicocokkan sebagai kata utuh agar "penelitian" tidak
# terbaca sebagai pen-elit-i-an.
BERIMBUHAN = {
    "resiko", "praktek", "analisa", "ijin", "antri", "himbau", "hisap", "hembus", "nafas", "nasehat",
    "fikir", "faham", "hutang", "respon", "survey", "kuatir", "hapal", "perduli", "rapih", "trampil",
    "aktifitas", "silahkan", "handal",
}
_AWALAN = r"(?:me|mem|men|meng|di|be|ber|ter|pe|pem|pen|peng|per|se|ke|memper|diper)?"
_AKHIRAN = r"(?:kan|i|an|nya|lah|kah|ku|mu){0,2}"


def _gabung(kata):
    return "|".join(sorted(map(re.escape, kata), key=len, reverse=True))


RE_NONBAKU = re.compile(
    r"\b(?:" + _AWALAN + r"(" + _gabung(BERIMBUHAN) + r")" + _AKHIRAN
    + r"|(" + _gabung(set(NONBAKU) - BERIMBUHAN) + r")(?:nya)?)\b", re.IGNORECASE)
RE_NONBAKU_UTUH = re.compile(
    r"\b(" + _gabung(NONBAKU_UTUH) + r")(nya|lah|kah|ku|mu)?\b", re.IGNORECASE)
RE_MANA = re.compile(
    r"\b(?:yang (?:di )?mana|di mana) (?=harus\b|akan\b|dapat\b|bisa\b|di\w+\b|pengguna\b|"
    r"kita\b|kami\b|anda\b|kamu\b|mereka\b|ia\b|dia\b|setiap\b|semua\b|para\b|orang\b|saya\b)",
    re.IGNORECASE)
RE_TANYA_TAK_LANGSUNG = re.compile(
    r"\b(?:tahu|mengetahui|bertanya|menanyakan|tanyakan|kira|paham|mengerti|lupa|ingat|menentukan|"
    r"tentukan|memilih|pilih|menunjukkan|tunjukkan|memutuskan|putuskan|bingung|yakin)\b", re.IGNORECASE)

KATA_SIFAT_IKLAN = set(
    "cepat mudah murah aman nyaman terpercaya tepercaya terjangkau praktis efektif efisien inovatif "
    "kreatif inspiratif andal handal modern elegan berkualitas profesional terbaik lengkap canggih "
    "hemat fleksibel akurat transparan ramah responsif tangguh stabil simpel sederhana gampang lancar "
    "berkelanjutan terintegrasi optimal unggul dinamis adaptif kolaboratif".split())
RE_TRIPEL = re.compile(r"\b(\w+), (\w+),? (?:dan|serta|&) (\w+)\b", re.IGNORECASE)

KATA_TUGAS = set(
    "dan atau yang di ke dari untuk dengan pada dalam bagi oleh tentang sebagai serta terhadap kepada "
    "karena agar supaya tetapi hingga sampai antara tanpa daripada".split())
RE_JUDUL = re.compile(
    r"^\s*(?:#{1,6}\s+|(?:\*\*|__)?(?:judul(?: artikel)?|title(?: tag)?|headline|subjudul|h[1-6])"
    r"(?:\*\*|__)?\s*:(?:\*\*|__)?\s*)(\S.*)$", re.IGNORECASE)
RE_KATA_JUDUL = re.compile(r"[A-Za-zÀ-ÿ0-9'/%-]+|[:?!]")

TRANSISI = (
    "selain itu", "tidak hanya itu", "tak hanya itu", "terlebih lagi", "lebih lanjut", "lebih jauh",
    "tak kalah penting", "yang tidak kalah", "namun demikian", "oleh karena itu", "oleh sebab itu",
    "dengan demikian", "di sisi lain", "sementara itu", "adapun", "selanjutnya", "dalam hal ini",
    "pada akhirnya", "secara keseluruhan", "di samping itu", "maka dari itu", "dengan kata lain",
    "meski demikian", "meskipun demikian", "kendati demikian",
)
RE_TRANSISI = re.compile(r"^(" + "|".join(TRANSISI) + r")\b", re.IGNORECASE)

CAKAPAN = re.compile(
    r"\b(nggak|gak|ga|enggak|banget|gimana|kayak|bikin|doang|udah|aja|dong|sih|deh|nih|lho|yuk|kok)\b",
    re.IGNORECASE)
RE_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B06]")
RE_HASHTAG = re.compile(r"(?<![\w&])#(?!\d+\b)[A-Za-z0-9_]{2,}")
RE_PISAH = re.compile(r"—|(?<=\s)–(?=\s)|(?<=\w) -- (?=\w)")
RE_RENTANG = re.compile(r"(?<=\d)—(?=\d)|(?<=[A-Za-z])—(?=[A-Z])")
RE_KALIMAT = re.compile(r"(?<=[.!?…])[\"”')\]]*\s+")
RE_SINGKATAN = re.compile(r"\b(?:Prof|Dr|Ir|Hj|Sdr|Yth|Jl|No|hlm|a\.n|s\.d)\.(?=\s+\S)", re.IGNORECASE)
RE_KUTIPAN = re.compile(r"[\"“][^\"”\n]*[\"”]")
RE_MILIK_MU = re.compile(
    r"\b(?:akun|alamat|berkas|bisnis|data|dokumen|email|foto|kata sandi|nama|pembayaran|pesanan|ponsel|"
    r"produk|saldo|tagihan|transaksi|uang|usaha|warung)mu\b", re.IGNORECASE)
RE_PAGAR = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
RE_KODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
TUJUAN_PRANALA = r"\((?:[^()]|\([^()]*\))*\)"
RE_TUJUAN = re.compile(r"(?<=\])" + TUJUAN_PRANALA)
RE_PRANALA = re.compile(r"!?\[([^\[\]]*)\]" + TUJUAN_PRANALA)
RE_ALAMAT = re.compile(r"https?://\S+|(?<![\w.+-])[\w.+-]*@[\w.-]+", re.IGNORECASE)
RE_PELACAK = re.compile(r"\butm_source=(?:chatgpt|openai|claude|gemini|copilot)\b", re.IGNORECASE)
RE_KATA = re.compile(r"[^\W_]+(?:[-'’][^\W_]+|(?<=\d)[.,:](?=\d)\d+)*")
RE_NONPROSA = re.compile(
    r"^\s*(?:[#|]|[-*•]\s+|\d+[.)]\s+|(?:\*\*)?(?:judul|isi|tombol(?: utama| kedua| sekunder)?|"
    r"label tombol|subjek|headline|subheadline|catatan|nomor(?: surat)?|lampiran|perihal|hal)\s*:"
    r"|(?:salam|hormat (?:saya|kami)),?\s*$)",
    re.IGNORECASE)
RAGAM_FORMAL = ("beku", "resmi", "konsultatif")


def _spasi(m):
    return " " * len(m.group())


def baris_bersih(teks, temuan=None):
    """Lewati kode dan alamat tanpa menggeser nomor baris atau kolom naskah."""
    baris = teks.lstrip("\ufeff").splitlines()
    mulai = 0
    if baris and baris[0].strip() == "---":
        for i in range(1, len(baris)):
            if baris[i].strip() in ("---", "..."):
                if any(re.match(r"^[\w-]+:\s", b) for b in baris[1:i]):
                    mulai = i + 1
                break
    pagar = None
    for no in range(mulai, len(baris)):
        isi = baris[no]
        m = RE_PAGAR.match(isi)
        if pagar:
            if m and m.group(1).startswith(pagar) and not m.group(2).strip():
                pagar = None
            continue
        if m and not (m.group(1).startswith("`") and "`" in m.group(2)):
            pagar = m.group(1)
            continue
        isi = RE_KODE.sub(_spasi, isi)
        # Jejak alat bisa berada di URL. Periksa sebelum menyamarkan tujuannya.
        if temuan is not None:
            for m in RE_PELACAK.finditer(isi):
                _tambah(temuan, "L10", TINJAU, "parameter pelacakan", m.group(),
                        "Periksa asal tautan; jangan mengubah URL sumber tanpa izin.", no + 1, m.start() + 1)
        # Pertahankan '(' agar nama tautan tidak dibaca sebagai kolom templat.
        isi = RE_TUJUAN.sub(lambda m: "(" + " " * (len(m.group()) - 1), isi)
        isi = RE_ALAMAT.sub(_spasi, isi)
        yield no + 1, isi


def _tambah(temuan, kode, tingkat, nama, kutipan, saran, baris=0, kolom=0):
    temuan.append({"kode": kode, "tingkat": tingkat, "nama": nama, "kutipan": kutipan.strip()[:90],
                   "saran": saran, "baris": baris, "kolom": kolom})


def _buang_markup(isi):
    return re.sub(r"^\s*(>\s*)*([-*•]\s+|\d+[.)]\s+|#{1,6}\s+)?", "", isi)


def _teks_judul(baris, idx, awal_seo=False):
    """Kembalikan teks judul dan posisi awalnya, atau None.

    Kenali penanda eksplisit dan judul lepas. Dalam mode SEO, baris isi
    pertama juga boleh berupa judul bergaya kalimat.
    """
    isi = baris[idx][1]
    m = RE_JUDUL.match(isi)
    if m:
        return m.group(1), m.start(1)
    t = isi.strip()
    if not t or t[0] in "#>|-*•" or "#" in t or re.match(r"\d+[.)]\s", t):
        return None
    if re.match(r"(?i)(?:meta(?: description)?|deskripsi meta)\s*:", t):
        return None
    awal = len(isi) - len(isi.lstrip())
    if awal_seo and t[-1] not in ".,:;":
        return t, awal
    sebelum = baris[idx - 1][1].strip() if idx > 0 else ""
    sesudah = baris[idx + 1][1].strip() if idx + 1 < len(baris) else ""
    if sebelum or sesudah:
        return None
    if len(t) > 110 or t[-1] in ".!?:,;":
        return None
    kata = re.findall(r"[A-Za-zÀ-ÿ'-]+", t)
    if len(kata) < 3:
        return None
    isi_kata = [k for k in kata if k.lower() not in KATA_TUGAS]
    if not isi_kata or sum(k[0].isupper() for k in isi_kata) / len(isi_kata) < 0.7:
        return None
    return t, awal


def _panjang_judul(asli):
    """Hitung teks tampak, bukan spasi penyamar URL atau penanda Markdown."""
    teks = RE_PRANALA.sub(r"\1", asli)
    teks = RE_KODE.sub(r"\2", teks)
    teks = re.sub(r"(\*{1,2}|_{1,2}|~~)(.+?)\1", r"\2", teks)
    return len(re.sub(r"\s+#+\s*$", "", teks).strip())


def _periksa_mana(isi, no, temuan):
    """Periksa calon penghubung, bukan pertanyaan tentang pilihan atau tempat."""
    for m in RE_MANA.finditer(isi):
        sebelum = re.split(r"[.!?]", isi[:m.start()])[-1].strip()
        sesudah = re.split(r"[.!]", isi[m.end():], maxsplit=1)[0]
        if not sebelum or "?" in sesudah or RE_TANYA_TAK_LANGSUNG.search(sebelum):
            continue
        _tambah(temuan, "TB", TINJAU, "kemungkinan penghubung yang mana / di mana", m.group(),
                "Untuk pilihan atau tempat, pertahankan. Jika penghubung, pilih yang, tempat, atau saat.",
                no, m.start() + 1)


def _periksa_kata(isi, no, temuan):
    for m in RE_NONBAKU.finditer(isi):
        akar = (m.group(1) or m.group(2)).lower()
        if (akar in {"pebruari", "nopember", "ramadhan"} and m.group()[0].isupper()
                and not re.search(r"\b(?:bulan|\d{1,2})\s+$", isi[:m.start()], re.IGNORECASE)):
            _tambah(temuan, "EJ", TINJAU, "nama bulan atau nama diri", m.group(),
                    f"Untuk bulan, tulis {NONBAKU[akar]}. Untuk nama diri, ikuti ejaan resminya.",
                    no, m.start() + 1)
            continue
        baku = KOREKSI_BERIMBUHAN.get(m.group().lower())
        if baku is None and m.group().lower() == akar:
            baku = NONBAKU[akar]
        saran = f"Bentuk baku: {baku}." if baku else f"Periksa imbuhannya; kata dasar: {NONBAKU[akar]}."
        _tambah(temuan, "EJ", KERAS, "kata tidak baku", m.group(), saran, no, m.start() + 1)
    # Samakan apostrof hanya untuk pencocokan; kutipan tetap mengikuti naskah.
    for m in RE_NONBAKU_UTUH.finditer(isi.replace("’", "'")):
        baku = NONBAKU_UTUH[m.group(1).lower()] + (m.group(2) or "")
        _tambah(temuan, "EJ", KERAS, "kata tidak baku", isi[m.start():m.end()],
                f"Bentuk baku: {baku}.", no, m.start() + 1)
    for m in re.finditer(r"(?<![\w@./-])anda\b", isi):
        _tambah(temuan, "EJ", KERAS, "Anda tanpa kapital", m.group(),
                "Anda selalu berhuruf kapital.", no, m.start() + 1)
    _periksa_mana(isi, no, temuan)


def periksa(teks, ragam=None, seo=False):
    """Kembalikan (daftar temuan, statistik)."""
    temuan = []
    baris = list(baris_bersih(teks, temuan))
    formal = ragam in RAGAM_FORMAL

    pertama = next((i for i, (_, isi) in enumerate(baris) if isi.strip()), None)
    sudah_cek_panjang = False
    prosa = []
    for idx, (no, isi) in enumerate(baris):
        awal_temuan = len(temuan)
        for kode, tingkat, nama, rx, saran in ATURAN_TERKOMPILASI:
            for m in rx.finditer(isi):
                _tambah(temuan, kode, tingkat, nama, m.group(), saran, no, m.start() + 1)

        _periksa_kata(isi, no, temuan)

        for m in RE_TRIPEL.finditer(isi):
            if sum(k.lower() in KATA_SIFAT_IKLAN for k in m.groups()) >= 2:
                _tambah(temuan, "L4", KERAS, "tripel kata sifat", m.group(),
                        "Pilih satu yang paling benar, atau ganti dengan bukti.", no, m.start() + 1)

        for m in RE_PISAH.finditer(isi):
            rentang = RE_RENTANG.match(isi, m.start()) is not None
            if rentang and not formal:
                _tambah(temuan, "L10", TINJAU, "tanda pisah untuk rentang", isi[max(0, m.start() - 8):m.end() + 8],
                        "Sah menurut EYD V; paket ini menyarankan 'sampai'.", no, m.start() + 1)
            else:
                _tambah(temuan, "L10", KERAS, "tanda pisah sebagai tanda baca gaya",
                        isi[max(0, m.start() - 12):m.end() + 12],
                        "Ganti koma, titik, atau kurung; rentang ditulis 'sampai'.", no, m.start() + 1)

        sisa = _buang_markup(isi)
        if len(sisa) > 3 and RE_EMOJI.match(sisa):
            _tambah(temuan, "L10", TINJAU, "emoji membuka baris", sisa[:30],
                    "Emoji sebagai butir daftar atau hiasan judul: buang, kecuali penanda genre.",
                    no, len(isi) - len(sisa) + 1)

        hasil_judul = _teks_judul(baris, idx, seo and idx == pertama)
        if hasil_judul:
            judul, awal = hasil_judul
            if seo and not sudah_cek_panjang:
                sudah_cek_panjang = True
                asli = teks.lstrip("\ufeff").splitlines()[no - 1]
                panjang_judul = _panjang_judul(asli[awal:])
                if panjang_judul > 60:
                    _tambah(temuan, "L10", TINJAU, "judul lebih dari 60 karakter", f"{panjang_judul} karakter",
                            "60 karakter adalah patokan redaksi, bukan batas Google. Tinjau kejelasan judul.",
                            no, awal + 1)
            sebelumnya = None
            for m in RE_KATA_JUDUL.finditer(judul) if not judul.isupper() else ():
                k = m.group()
                if sebelumnya and sebelumnya not in ":?!" and k[0].isupper() and k.lower() in KATA_TUGAS:
                    _tambah(temuan, "L10", KERAS, "kata tugas berhuruf kapital di judul", k,
                            "EYD V: kata tugas (dan, di, untuk, yang, ...) huruf kecil kecuali di awal judul.",
                            no, awal + m.start() + 1)
                sebelumnya = k
        elif sisa and not RE_NONPROSA.match(isi):
            prosa.append(sisa)

        if formal:
            for m in CAKAPAN.finditer(isi):
                _tambah(temuan, "KS", TINJAU, "kata percakapan di ragam formal", m.group(),
                        "Sesuaikan dengan ragam, kecuali di dalam kutipan.", no, m.start() + 1)

        if len(temuan) > awal_temuan:
            rentang = [m.span() for m in RE_KUTIPAN.finditer(isi)]
            for t in temuan[awal_temuan:]:
                if any(a < t["kolom"] - 1 < b for a, b in rentang):
                    t["tingkat"] = TINJAU
                    t["saran"] = "Cocokkan petikan dengan sumber. Jangan mengubah kutipan langsung."

    # ---------- pemeriksaan seluruh teks
    isi_semua = "\n".join(isi for _, isi in baris)
    n_kata = len(RE_KATA.findall(isi_semua))

    tagar = RE_HASHTAG.findall(isi_semua)
    if len(tagar) > 5:
        _tambah(temuan, "L10", TINJAU, "hashtag berlebih", f"{len(tagar)} hashtag",
                "Untuk satu unggahan Instagram atau TikTok, patokan paket maksimal 5 tagar spesifik.")
    n_emoji = len(RE_EMOJI.findall(isi_semua))
    if n_emoji > 3 and "❌" not in isi_semua and "✅" not in isi_semua:
        _tambah(temuan, "L10", TINJAU, "emoji banyak", f"{n_emoji} emoji",
                "Maksimal 2 sampai 3 per caption, hanya bila menambah nada.")
    n_garis = len(re.findall(r"(?m)^\s*(-{3,}|\*{3,}|_{3,})\s*$", isi_semua))
    if n_garis >= 2:
        _tambah(temuan, "L10", TINJAU, "garis pemisah antarbagian", f"{n_garis} garis",
                "Buang kecuali format medium menuntutnya.")
    n_label = len(re.findall(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+\*\*[^*\n]+\*\*\s*:|^\s*(?:[-*•]|\d+[.)])\s+\*\*[^*\n]+:\*\*",
                             isi_semua))
    if n_label >= 3:
        _tambah(temuan, "L10", TINJAU, "butir berlabel tebal berulang", f"{n_label} butir",
                "Pola 'label tebal: penjelasan' beruntun: tulis sebagai prosa atau daftar biasa.")
    n_judul = len(re.findall(r"(?m)^#{1,6}\s", isi_semua))
    if n_judul >= 2 and n_kata < 300:
        _tambah(temuan, "L10", TINJAU, "subjudul pada teks pendek", f"{n_judul} judul, {n_kata} kata",
                "Teks di bawah 300 kata umumnya cukup prosa.")
    if re.search(r"[“”]", isi_semua) and '"' in isi_semua:
        _tambah(temuan, "L10", TINJAU, "tanda petik campur", "kutip lurus dan keriting",
                "Seragamkan satu gaya.")

    # paragraf dan transisi
    paragraf = [p.strip() for p in re.split(r"\n\s*\n", isi_semua) if p.strip()]
    bersih = [_buang_markup(p.splitlines()[0]) for p in paragraf]
    for i in range(1, len(bersih)):
        a, b = RE_TRANSISI.match(bersih[i - 1]), RE_TRANSISI.match(bersih[i])
        if a and b:
            _tambah(temuan, "L6", TINJAU, "dua paragraf beruntun dibuka transisi",
                    f"{a.group()} … / {b.group()} …", "Pertahankan bila hubungan antargagasan perlu ditandai.")
    hitung = {}
    for t in TRANSISI:
        n = len(re.findall(r"\b" + re.escape(t) + r"\b", isi_semua, re.IGNORECASE))
        if n:
            hitung[t] = n
    for t, n in hitung.items():
        if n >= 2 and n > max(1, n_kata // 400):
            _tambah(temuan, "L6", TINJAU, "transisi berulang", f"'{t}' {n} kali dalam {n_kata} kata",
                    "Pakai sekali, atau biarkan urutan isi yang menyambung.")

    # sapaan dan kata ganti
    tanpa_kutipan = RE_KUTIPAN.sub(" ", isi_semua)
    kedua = {"Anda": len(re.findall(r"\banda\b", tanpa_kutipan, re.IGNORECASE)),
             "kamu": len(re.findall(r"\bkamu\b", tanpa_kutipan, re.IGNORECASE)),
             "lo": len(re.findall(r"\b(lo|lu|elo)\b", tanpa_kutipan))}
    dipakai = {k: v for k, v in kedua.items() if v}
    if len(dipakai) > 1:
        _tambah(temuan, "KS", KERAS, "sapaan tercampur", ", ".join(f"{k} ({v})" for k, v in dipakai.items()),
                "Satu teks satu sapaan.")
    elif kedua["Anda"]:
        milik = RE_MILIK_MU.search(tanpa_kutipan)
        if milik:
            _tambah(temuan, "KS", TINJAU, "Anda dan -mu", f"Anda / {milik.group()}",
                    "Jika merujuk pembaca yang sama, pilih Anda atau kamu beserta bentuk -mu.")
    pertama = {"saya": len(re.findall(r"\bsaya\b", tanpa_kutipan, re.IGNORECASE)),
               "aku": len(re.findall(r"\baku\b", tanpa_kutipan, re.IGNORECASE)),
               "gue": len(re.findall(r"\b(gue|gw|gua)\b", tanpa_kutipan, re.IGNORECASE))}
    dipakai = {k: v for k, v in pertama.items() if v}
    if len(dipakai) > 1:
        _tambah(temuan, "KS", TINJAU, "kata ganti orang pertama tercampur",
                ", ".join(f"{k} ({v})" for k, v in dipakai.items()), "Seragamkan sesuai ragam.")

    # rujukan kabur
    n_hal = len(re.findall(r"\b(hal ini|hal tersebut|tersebut)\b", isi_semua, re.IGNORECASE))
    if n_hal >= 3 and n_hal * 100 > n_kata:
        _tambah(temuan, "TB", TINJAU, "'hal ini/tersebut' berulang", f"{n_hal} kali dalam {n_kata} kata",
                "Sebut bendanya langsung, atau gabungkan kalimatnya.")

    # ritme dan pola pengganti
    untuk_dipenggal = (RE_SINGKATAN.sub(lambda m: m.group()[:-1], p) for p in prosa)
    panjang = [len(RE_KATA.findall(k)) for p in untuk_dipenggal for k in RE_KALIMAT.split(p) if RE_KATA.search(k)]
    if len(panjang) >= 6:
        rata = statistics.mean(panjang)
        simpang = statistics.pstdev(panjang)
        if rata >= 10 and simpang / rata < 0.28:
            _tambah(temuan, "PG", TINJAU, "panjang kalimat seragam",
                    f"rata-rata {rata:.0f} kata, simpangan {simpang:.1f}",
                    "Selingi kalimat pendek; gabung atau pecah beberapa kalimat.")
    runtun = 0
    for p in panjang:
        runtun = runtun + 1 if p <= 3 else 0
        if runtun == 3:
            _tambah(temuan, "PG", TINJAU, "kalimat sangat pendek beruntun", "3 kalimat ≤3 kata berturut-turut",
                    "Dramatisasi staccato adalah pengganti slop lama; gabungkan.")
            break
    teks_prosa = "\n".join(prosa)
    n_titik_dua = len(re.findall(r"(?<=[a-zà-ÿ]): (?=\S)", teks_prosa))
    if n_titik_dua >= 3 and n_titik_dua * 60 > n_kata:
        _tambah(temuan, "PG", TINJAU, "titik dua bertubi", f"{n_titik_dua} kali dalam {n_kata} kata",
                "Titik dua pembuka rincian wajar; titik dua 'pengumuman' yang berulang diganti kalimat biasa.")
    n_titik_koma = teks_prosa.count(";")
    if n_titik_koma >= 3 and n_titik_koma * 100 > n_kata:
        _tambah(temuan, "PG", TINJAU, "titik koma bertubi", f"{n_titik_koma} kali dalam {n_kata} kata",
                "Pecah jadi kalimat terpisah.")
    n_bukan = len(re.findall(r", bukan\b|\balih-alih\b|\bketimbang\b", teks_prosa, re.IGNORECASE))
    if n_bukan >= 3 and n_bukan * 120 > n_kata:
        _tambah(temuan, "PG", TINJAU, "kontras 'X, bukan Y' berulang", f"{n_bukan} kali dalam {n_kata} kata",
                "Bentuk terbalik paralelisme negatif; nyatakan X saja bila Y tak pernah diduga pembaca.")

    if ragam == "beku":
        for t in temuan:
            t["tingkat"] = TINJAU
            t["saran"] = "Cocokkan dengan sumber asli. Pertahankan rumusan baku naskah."
    temuan.sort(key=lambda t: (t["baris"] == 0, t["baris"], t["kolom"]))
    statistik = {"kata": n_kata, "kalimat": len(panjang),
                 "keras": sum(t["tingkat"] == KERAS for t in temuan),
                 "tinjau": sum(t["tingkat"] == TINJAU for t in temuan)}
    return temuan, statistik


def cetak(sumber, temuan, st):
    print(f"== {sumber}: {st['kata']} kata, {st['kalimat']} kalimat | KERAS {st['keras']}, TINJAU {st['tinjau']}")
    for t in temuan:
        letak = f"{t['baris']}:{t['kolom']}" if t["baris"] else "teks"
        print(f"  {letak:>8}  {t['tingkat']:<6} [{t['kode']}] {t['nama']}: \"{t['kutipan']}\"\n"
              f"            -> {t['saran']}")
    if not temuan and st["tinjau"]:
        print("  Tidak ada temuan KERAS. Detail TINJAU disembunyikan.")
    elif not temuan:
        print("  Tidak ada pola yang dikenali.")
    print("  Catatan: spesifisitas, dasar klaim, dan ketepatan ragam tidak bisa diperiksa skrip; baca ulang.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pemeriksa slop dan salah tulis bahasa Indonesia.")
    ap.add_argument("berkas", nargs="+", help="path berkas, atau - untuk stdin")
    ap.add_argument("--ragam", choices=["beku", "resmi", "konsultatif", "santai", "akrab"],
                    help="ragam formal memeriksa kata percakapan; beku hanya memberi temuan TINJAU")
    ap.add_argument("--seo", action="store_true", help="periksa juga panjang judul pertama (patokan title tag 60 karakter)")
    ap.add_argument("--json", action="store_true", help="keluaran JSON")
    ap.add_argument("--keras-saja", action="store_true", help="sembunyikan temuan TINJAU")
    ap.add_argument("--ketat", action="store_true", help="kode keluar 1 bila ada temuan KERAS")
    args = ap.parse_args(argv)

    hasil, ada_keras = [], False
    for path in args.berkas:
        try:
            if path == "-":
                teks = sys.stdin.read()
            else:
                with open(path, encoding="utf-8") as f:
                    teks = f.read()
        except UnicodeDecodeError:
            ap.error(f"{path}: masukan harus berupa teks UTF-8.")
        except OSError as exc:
            ap.error(f"{path}: tidak bisa membaca berkas ({exc.strerror}).")
        temuan, st = periksa(teks, args.ragam, args.seo)
        if args.keras_saja:
            temuan = [t for t in temuan if t["tingkat"] == KERAS]
        ada_keras = ada_keras or st["keras"] > 0
        hasil.append({"berkas": path, "statistik": st, "temuan": temuan})

    if args.json:
        json.dump(hasil, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        for h in hasil:
            cetak(h["berkas"], h["temuan"], h["statistik"])
    return 1 if (args.ketat and ada_keras) else 0


if __name__ == "__main__":
    # Pipa di Windows dapat memakai penyandian lokal yang tidak memuat emoji.
    if not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding="utf-8", errors="strict")
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
