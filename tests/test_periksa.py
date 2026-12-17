"""Uji pemeriksa slop. Jalankan: python3 -m unittest discover -s tests"""

import contextlib
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

AKAR = pathlib.Path(__file__).resolve().parent.parent
INTI = AKAR / "skills" / "bahasa-inti"
sys.path.insert(0, str(INTI / "scripts"))
import periksa  # noqa: E402


def kode(teks, ragam=None, tingkat=None):
    temuan, _ = periksa.periksa(teks, ragam)
    return [t["kode"] for t in temuan if tingkat is None or t["tingkat"] == tingkat]


def nama(teks, ragam=None):
    return [t["nama"] for t in periksa.periksa(teks, ragam)[0]]


class PolaBahasa(unittest.TestCase):
    def test_pembuka_klise(self):
        self.assertIn("L1", kode("Di era digital yang serba cepat ini, bisnis berubah."))
        self.assertIn("L1", kode("Seiring perkembangan teknologi, cara belanja ikut berubah."))
        self.assertIn("L1", kode("Tak bisa dimungkiri, harga naik."))

    def test_penutup_ritual(self):
        self.assertIn("L2", kode("Semoga bermanfaat!"))
        self.assertIn("L2", kode("Jadi, tunggu apa lagi?"))

    def test_paralelisme_negatif(self):
        self.assertIn("L3", kode("Aplikasi ini bukan hanya cepat, tetapi juga hemat baterai."))
        self.assertIn("L3", kode("Caption bukan sekadar teks, ia sarana membangkitkan emosi."))
        self.assertIn("L3", kode("Digitalisasi bukan lagi pilihan, melainkan keharusan."))

    def test_tripel_kata_sifat(self):
        self.assertIn("L4", kode("Layanan kami cepat, mudah, dan terjangkau."))
        self.assertNotIn("L4", kode("Kamu butuh domain, hosting, dan CMS."))

    def test_kosakata_slop(self):
        for teks in ("Di tengah hiruk pikuk kota.", "Ini sangat krusial.", "Mari menyelami topiknya.",
                     "Kini hadir Kasirin untuk UMKM.", "Bawa bisnismu ke level berikutnya."):
            self.assertIn("L5", kode(teks), teks)
        self.assertNotIn("L5", kode("Lanskap Bromo berubah setelah erupsi."))

    def test_istilah_harfiah_bukan_klise(self):
        for teks in ("Kapal melewati mercusuar.", "Orkestra itu memainkan simfoni.",
                     "Perawat mengukur denyut nadi.", "Wali kelas sudah hadir.",
                     "Kasir menutup buku pada akhir hari kerja.", "Ia memainkan peran dokter."):
            with self.subTest(teks=teks):
                self.assertEqual([], kode(teks))
        self.assertIn("L5", kode("Ia menjadi mercusuar harapan.", tingkat="KERAS"))
        self.assertIn("L5", kode("Kafe itu jadi denyut nadi kota.", tingkat="KERAS"))
        self.assertNotIn("L5", kode("Penyelam itu menyelami gua.", tingkat="KERAS"))

    def test_transisi_beruntun(self):
        teks = "Selain itu, biayanya turun.\n\nOleh karena itu, kami pindah.\n"
        self.assertIn("L6", kode(teks))
        self.assertNotIn("L6", kode("Biayanya turun.\n\nOleh karena itu, kami pindah.\n"))

    def test_meta_dan_pengisi(self):
        self.assertIn("L7", kode("Artikel ini akan membahas cara menabung."))
        self.assertIn("L7", kode("Penting untuk dicatat bahwa harga berubah."))

    def test_atribusi_kabur(self):
        self.assertIn("L8", kode("Para ahli menilai tren ini berlanjut."))
        self.assertNotIn("L8", kode("Kobak dkk. (2025) menemukan 379 kata berlebih."))
        teks = "Beberapa penelitian menunjukkan hasil berbeda (Nadia, 2022; Dika, 2025)."
        self.assertIn("L8", kode(teks, tingkat="TINJAU"))
        self.assertNotIn("L8", kode(teks, tingkat="KERAS"))

    def test_jejak_asisten(self):
        self.assertIn("L9", kode("Tentu! Berikut caption untuk produk Anda."))
        self.assertIn("L9", kode("Semoga membantu."))
        self.assertIn("L9", kode("Pertanyaan yang sangat bagus."))

    def test_superlatif_hanya_tinjau(self):
        self.assertIn("L9", kode("Sabun terlaris di kategori ini.", tingkat="TINJAU"))
        self.assertNotIn("L9", kode("Sabun terlaris di kategori ini.", tingkat="KERAS"))


class Format(unittest.TestCase):
    def test_tanda_pisah(self):
        self.assertIn("L10", kode("Toko ini—yang baru buka—ramai.", tingkat="KERAS"))
        self.assertIn("L10", kode("Periode 2019—2022 dicatat.", tingkat="TINJAU"))
        self.assertNotIn("L10", kode("Periode 2019—2022 dicatat.", tingkat="KERAS"))
        self.assertIn("L10", kode("Periode 2019—2022 dicatat.", ragam="resmi", tingkat="KERAS"))

    def test_judul_eyd(self):
        self.assertIn("kata tugas berhuruf kapital di judul", nama("# Dampak Teknologi Dan Digitalisasi"))
        self.assertEqual([], kode("# Cara Mengatur Keuangan Rumah Tangga dengan Gaji UMR"))
        self.assertEqual([], kode("# Cara mengatur keuangan rumah tangga"))
        self.assertEqual([], kode("Judul: Dari Ave Maria ke Jalan Lain ke Roma"))
        teks = "Cara Mengatur Keuangan Rumah Tangga: 50/30/20 Untuk Gaji UMR\n\nRumus ini membagi gaji jadi tiga pos.\n"
        self.assertIn("kata tugas berhuruf kapital di judul", nama(teks))
        self.assertEqual(2, nama("# 5 Tips Memilih Laptop Untuk Mahasiswa Yang Tepat").count(
            "kata tugas berhuruf kapital di judul"))
        self.assertEqual([], kode("Kasirin sekarang bisa terima QRIS\n\nBiayanya gratis sampai Oktober.\n"))
        self.assertEqual([], kode("Ia Pergi Ke Pasar.\n"))

    def test_panjang_judul_seo(self):
        panjang = "# Cara Mengatur Keuangan Rumah Tangga dengan Gaji UMR Pakai Rumus 50/30/20\n"
        self.assertIn("judul lebih dari 60 karakter", [t["nama"] for t in periksa.periksa(panjang, seo=True)[0]])
        self.assertNotIn("judul lebih dari 60 karakter", nama(panjang))

    def test_judul_seo_dengan_berbagai_gaya(self):
        panjang = "Cara menghitung biaya pesanan buku per lembar untuk kelas Anda"
        for judul in (panjang, panjang.upper(), "# " + panjang, "**Judul:** " + panjang, "Title tag: " + panjang):
            with self.subTest(judul=judul):
                temuan, st = periksa.periksa(judul, seo=True)
                self.assertEqual(0, st["keras"])
                self.assertIn(f"{len(panjang)} karakter", [t["kutipan"] for t in temuan])
        for teks in ("Meta description: " + panjang, "# " + "a" * 60, "# Singkat\n\n## " + panjang):
            temuan, _ = periksa.periksa(teks, seo=True)
            self.assertNotIn("judul lebih dari 60 karakter", [t["nama"] for t in temuan])

    def test_kolom_kata_tugas_yang_berulang(self):
        teks = "\nJudul: Dari Desa Ke Kota Dan Dari Kota Ke Desa"
        temuan, _ = periksa.periksa(teks)
        self.assertEqual([(2, 18, "Ke"), (2, 26, "Dan"), (2, 30, "Dari"), (2, 40, "Ke")],
                         [(t["baris"], t["kolom"], t["kutipan"]) for t in temuan])

    def test_panjang_judul_mengikuti_teks_yang_tampak(self):
        pendek = "# [Cara](https://contoh.id/panduan_(baru)) **Membuat** Roti"
        judul = "Cara menghitung biaya pengiriman paket untuk wilayah di luar Jawa dan Bali"
        for teks, panjang in ((pendek, None), ("\n" + judul + "\nIsi artikel.", len(judul)),
                             ("Judul: " + judul.replace("Bali", "[Bali](https://contoh.id)"), len(judul))):
            with self.subTest(teks=teks):
                temuan, _ = periksa.periksa(teks, seo=True)
                panjangnya = [t["kutipan"] for t in temuan if t["nama"] == "judul lebih dari 60 karakter"]
                self.assertEqual([f"{panjang} karakter"] if panjang else [], panjangnya)

    def test_judul_lepas_bukan_kalimat_pembuka(self):
        artikel = "Cara mengirim paket ke luar kota\n\nTimbang paket. Catat beratnya."
        temuan, st = periksa.periksa(artikel, seo=True)
        self.assertEqual(2, st["kalimat"])
        self.assertEqual([], temuan)

    def test_hashtag(self):
        self.assertIn("hashtag berlebih", nama("Promo. #a1 #b2 #c3 #d4 #e5 #f6"))
        self.assertNotIn("hashtag berlebih", nama("Promo. #a1 #b2 #c3 #d4 #e5"))
        self.assertIn("hashtag generik", nama("Promo. #fyp"))

    def test_jejak_alat_dan_templat(self):
        self.assertIn("jejak alat", nama("Harga naik. :contentReference[oaicite:1]{index=1}"))
        self.assertIn("templat belum diisi", nama("Halo [Nama Pelanggan], pesananmu dikirim."))
        self.assertEqual([], kode("Angka ini belum dicek. [RUJUKAN DIPERLUKAN: data BI 2025]"))

    def test_frontmatter_dan_kode_dilewati(self):
        teks = "---\nname: x\ndescription: Di era digital ini\n---\n\n```\nsemoga bermanfaat\n```\nIsi `resiko` bersih.\n"
        self.assertEqual([], kode(teks))

    def test_pagar_kode_berpasangan_dan_kolom_asli(self):
        teks = ("\ufeff---\ntitle: resiko\n---\n````md\n```\nsilahkan\n```\n````\n"
                "~~~\nresiko\n~~~\nPeriksa ``kode `resiko` `` dan silahkan.")
        temuan, st = periksa.periksa(teks)
        self.assertEqual(1, st["keras"])
        self.assertEqual((12, teks.splitlines()[-1].index("silahkan") + 1, "silahkan"),
                         (temuan[0]["baris"], temuan[0]["kolom"], temuan[0]["kutipan"]))
        self.assertIn("EJ", kode("---\nAda resiko.\n---"))

    def test_pranala_dan_alamat_tidak_dianggap_prosa(self):
        teks = "[Nama produk](https://contoh.id/resiko_(lama)) dan anda@contoh.id. Sapa @kamu."
        self.assertEqual([], kode(teks))
        temuan, _ = periksa.periksa("[silahkan](https://contoh.id/resiko) atau `silahkan`")
        self.assertEqual([("silahkan", 2)], [(t["kutipan"], t["kolom"]) for t in temuan])
        self.assertIn("templat belum diisi", nama("Hubungi [Nama Toko]."))

    def test_jejak_url_diperiksa_sebelum_alamat_disamarkan(self):
        teks = "[Baca](https://contoh.id/resiko?utm_source=chatgpt.com) atau `utm_source=chatgpt.com`"
        temuan, _ = periksa.periksa(teks)
        self.assertEqual([("parameter pelacakan", teks.index("utm_source") + 1)],
                         [(t["nama"], t["kolom"]) for t in temuan])

    def test_statistik_bukan_tanda_baca(self):
        _, st = periksa.periksa("Pesan Rp28.000,00.\nAmbil pukul 17.00.\n---\n")
        self.assertEqual(5, st["kata"])
        self.assertEqual(2, st["kalimat"])

    def test_ritme_prosa_bukan_format_komponen(self):
        for teks in ("Judul: Koneksi terputus\nIsi: Periksa koneksi.\nTombol: Coba lagi",
                     "Nomor surat: 24/II/2026\nLampiran: 1 berkas\nPerihal: Usulan jadwal",
                     "1. Buka menu\n2. Pilih berkas\n3. Ketuk Simpan"):
            self.assertNotIn("PG", kode(teks))
        self.assertIn("PG", kode("Cepat. Tepat. Selesai."))

    def test_singkatan_tidak_memecah_kalimat(self):
        teks = "Prof. Dr. Dina hadir. Rapat berlangsung pukul 09.30 s.d. 11.00."
        temuan, st = periksa.periksa(teks)
        self.assertEqual(2, st["kalimat"])
        self.assertEqual([], temuan)

    def test_petikan_tidak_menyembunyikan_temuan_di_luarnya(self):
        for petikan in ('"Silahkan"', '“Silahkan”'):
            teks = f'Ia menulis {petikan}. Silahkan masuk.'
            temuan, _ = periksa.periksa(teks)
            self.assertEqual([("TINJAU", teks.index("Silahkan") + 1),
                              ("KERAS", teks.rindex("Silahkan") + 1)],
                             [(t["tingkat"], t["kolom"]) for t in temuan])

    def test_ragam_beku_tidak_menyuruh_menulis_ulang(self):
        teks = "Silahkan bawa kartu identitas Anda. Kamu wajib hadir."
        temuan, st = periksa.periksa(teks, "beku")
        self.assertEqual({"EJ", "KS"}, {t["kode"] for t in temuan})
        self.assertEqual(0, st["keras"])
        self.assertEqual(len(temuan), st["tinjau"])


class EjaanDanTataBahasa(unittest.TestCase):
    def test_kata_baku(self):
        for salah in ("silahkan", "resiko", "mempraktekkan", "menganalisa", "beresiko", "merubah",
                      "mempengaruhi", "memerhatikan", "terpercaya", "dimana", "kerjasama", "ketrampilan",
                      "dipersilahkan", "merespon", "berhutang", "elit"):
            self.assertIn("EJ", kode(f"Kata {salah} muncul."), salah)

    def test_bukan_salah_eja(self):
        for benar in ("Seekor rubah lewat.", "Silakan masuk.", "Ia memperhatikan detail.",
                      "Risiko kecil.", "Kami bekerja sama.", "Layanan tepercaya.",
                      "Penelitian ini melibatkan 40 responden.", "Sistemnya responsif dan kompleks.",
                      "Ia bernapas lega.", "Pemahaman peserta naik."):
            self.assertNotIn("EJ", kode(benar), benar)

    def test_anda_kapital(self):
        self.assertIn("Anda tanpa kapital", nama("Silakan cek email anda."))
        self.assertNotIn("Anda tanpa kapital", nama("Silakan cek email Anda."))

    def test_saran_bentuk_berimbuhan(self):
        for salah, baku in (("Mempublikasikan", "memublikasikan"), ("mengkonfirmasi", "mengonfirmasi"),
                            ("menterjemahkan", "menerjemahkan"), ("dipersilahkan", "dipersilakan"),
                            ("mempraktikan", "mempraktikkan"), ("merespon", "merespons"),
                            ("menganalisa", "menganalisis"), ("mengantri", "mengantre"),
                            ("berhutang", "berutang"), ("beraktifitas", "beraktivitas"),
                            ("beresiko", "berisiko"), ("Jum’at", "Jumat"), ("berdo’a", "berdoa")):
            with self.subTest(salah=salah):
                temuan, _ = periksa.periksa(salah)
                self.assertEqual([salah], [t["kutipan"] for t in temuan])
                self.assertIn(baku, temuan[0]["saran"])
                self.assertNotIn("EJ", kode(baku))

    def test_partikel_dan_bentuk_serangkai(self):
        for salah in ("apapun", "Kapanpun", "siapapun", "manapun", "dimanapun", "perbulan",
                      "non aktif", "pasca sarjana", "nara sumber", "olah raga", "bekerjasama"):
            self.assertIn("EJ", kode(salah), salah)
        for benar in ("Siapa pun bisa ikut.", "Ia belum pernah datang sekali pun.",
                      "Sekalipun hujan, siapa pun boleh datang.", "Adapun tarifnya Rp10.000 per bulan.",
                      "Apa pun pilihannya, kami mendukung.", "Narasumber itu bekerja sama dengan kami.",
                      "Ia dikenal sebagai pemimpin yang bertanggung jawab."):
            self.assertNotIn("EJ", kode(benar), benar)

    def test_awalan_pasif_dan_kata_depan(self):
        for salah in ("Data di simpan.", "Saya di minta hadir.", "Berkas akan di unggah.", "Kesitu saja."):
            self.assertIn("EJ", kode(salah), salah)
        for benar in ("Buku itu disimpan di rak.", "Di balik bukit itu ada rumah.",
                      "Ia keluar dari kamar.", "Ia pergi ke luar kota.", "Ia tinggal di antara dua toko."):
            self.assertNotIn("EJ", kode(benar), benar)

    def test_tempat_dan_arah_perlu_konteks(self):
        for teks in ("Kode tercetak di tutup botol.", "Pemain naik ke atas panggung.", "Mira maju ke depan kelas."):
            self.assertEqual([], kode(teks, tingkat="KERAS"), teks)
        self.assertIn("EJ", kode("Pendaftaran telah di tutup.", tingkat="TINJAU"))
        self.assertIn("TB", kode("Ia naik ke atas.", tingkat="TINJAU"))

    def test_angka_dan_waktu(self):
        for salah in ("Rp 15.000", "Rp.15.000", "Rp. 15.000", "Rp\u00a015.000", "Rp10.000,-", "Rp. 10.000,-"):
            self.assertEqual(1, nama(salah).count("penulisan rupiah"), salah)
        self.assertEqual([], kode("Harga Rp15.000,50. Loket buka pukul 07.30 sampai 16:30."))

    def test_nama_diri_dan_nama_bulan(self):
        teks = "Ramadhan kuliah di Institut Teknologi Sepuluh Nopember."
        self.assertNotIn("EJ", kode(teks, tingkat="KERAS"))
        for teks in ("Tenggatnya 10 Nopember.", "Kami berpuasa pada bulan Ramadhan."):
            self.assertIn("EJ", kode(teks, tingkat="KERAS"), teks)

    def test_kosakata_rujukan(self):
        for salah, benar in (("parafrase", "parafrasa"), ("prihal", "perihal"), ("cenderamata", "cendera mata")):
            self.assertIn("EJ", kode(salah), salah)
            self.assertNotIn("EJ", kode(benar), benar)

    def test_pertanyaan_dan_pilihan_bukan_penghubung(self):
        for teks in ("Kamu pilih yang mana?", "Yang mana yang kamu pilih?",
                     "Saya tahu di mana mereka tinggal.", "Tentukan di mana kita bertemu.",
                     "Ia belum tahu yang mana harus dipilih.", "Berapa biayanya? Di mana saya bayar?"):
            self.assertNotIn("TB", kode(teks), teks)
        self.assertIn("TB", kode("Rumah di mana kami tinggal.", tingkat="TINJAU"))
        self.assertIn("TB", kode("Buku yang mana diberikan kemarin.", tingkat="TINJAU"))

    def test_penghubung_dan_pleonasme(self):
        self.assertIn("TB", kode("Sistem yang mana harus diganti."))
        self.assertIn("TB", kode("Ini adalah merupakan masalah."))
        self.assertIn("TB", kode("Meskipun hujan, tetapi ia datang."))

    def test_sapaan_tercampur(self):
        self.assertIn("sapaan tercampur", nama("Tingkatkan bisnis Anda. Kamu bisa mulai gratis."))
        self.assertNotIn("sapaan tercampur", nama('Pembeli bertanya, "Anda buka?" Kamu jawab: buka.'))

    def test_anda_dan_kepemilikan_mu(self):
        self.assertIn("KS", kode("Anda dapat melihat pesananmu.", tingkat="TINJAU"))
        for teks in ("Anda dapat melihat pesanan Anda.", "Kamu dapat melihat pesananmu.",
                     'Anda memilih "Lihat pesananmu".', "Anda akan bertemu tamu yang membawa jamu."):
            self.assertNotIn("KS", kode(teks), teks)

    def test_ragam_formal(self):
        self.assertIn("KS", kode("Hasilnya nggak signifikan.", ragam="resmi"))
        self.assertNotIn("KS", kode("Hasilnya nggak signifikan.", ragam="santai"))


class Sinkron(unittest.TestCase):
    def test_teks_bersih(self):
        teks = ("Ada pembeli di warungmu pegang HP. \"Bisa bayar QRIS?\" Kamu jawab apa?\n\n"
                "Kasirin sekarang terima pembayaran QRIS dari aplikasi yang biasa kamu pakai.\n\n"
                "Buka aplikasi Kasirin, lalu aktifkan QRIS di menu pembayaran.\n\n#kasirin #qriswarung\n")
        self.assertEqual([], kode(teks, tingkat="KERAS"))

    def test_daftar_nonbaku_ada_di_referensi(self):
        rujukan = (INTI / "references" / "kata-baku.md").read_text(encoding="utf-8").lower()
        hilang = [k for k in list(periksa.NONBAKU) + list(periksa.NONBAKU_UTUH) + list(periksa.KOREKSI_BERIMBUHAN)
                  if not re.search(r"(?<![a-z])" + re.escape(k) + r"(?![a-z])", rujukan)]
        self.assertEqual([], hilang, "kata di periksa.py belum tercantum di kata-baku.md")


class AntarmukaPerintah(unittest.TestCase):
    def test_kode_keluar(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            f = pathlib.Path(d) / "draf kerja.txt"
            f.write_text("Semoga bermanfaat!\n", encoding="utf-8")
            self.assertEqual(0, periksa.main([str(f)]))
            self.assertEqual(1, periksa.main(["--ketat", str(f)]))
            self.assertEqual("Semoga bermanfaat!\n", f.read_text(encoding="utf-8"))

    def test_masukan_gagal_tanpa_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            rusak = pathlib.Path(d) / "rusak.txt"
            rusak.write_bytes(b"\xff\xfe")
            for path in (rusak, rusak.with_name("tidak-ada.txt")):
                with self.subTest(path=path), contextlib.redirect_stderr(io.StringIO()) as err:
                    with self.assertRaises(SystemExit) as keluar:
                        periksa.main([str(path)])
                    self.assertEqual(2, keluar.exception.code)
                    self.assertIn(path.name, err.getvalue())

    def test_pipa_utf8_dan_json(self):
        hasil = subprocess.run([sys.executable, periksa.__file__, "--json", "--ketat", "--keras-saja", "-"],
                               input="\ufeff📌 Hari Jum’at.\n".encode("utf-8"), capture_output=True)
        self.assertEqual(1, hasil.returncode, hasil.stderr)
        data = json.loads(hasil.stdout)[0]
        self.assertEqual(1, data["statistik"]["tinjau"])
        self.assertEqual(["Jum’at"], [t["kutipan"] for t in data["temuan"]])
        self.assertEqual(8, data["temuan"][0]["kolom"])

    def test_tinjau_tidak_menggagalkan_mode_ketat(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as out:
            f = pathlib.Path(d) / "draf.txt"
            f.write_text("Penyelam itu menyelami gua.", encoding="utf-8")
            self.assertEqual(0, periksa.main(["--keras-saja", "--ketat", str(f)]))
            self.assertNotIn("Tidak ada pola", out.getvalue())

if __name__ == "__main__":
    unittest.main()
