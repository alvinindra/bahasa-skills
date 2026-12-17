"""Uji rujukan untuk klon lengkap dan instalasi satu kategori bersama Inti."""

import json
import re
import unittest
from pathlib import Path


AKAR = Path(__file__).resolve().parent.parent
SKILLS = AKAR / "skills"
INTI = SKILLS / "bahasa-inti"


def rujukan_lokal(berkas):
    isi = berkas.read_text(encoding="utf-8")
    for tautan in re.findall(r"\]\(([^)\s]+)\)", isi):
        jalur = tautan.partition("#")[0]
        if jalur and "://" not in jalur:
            yield (berkas.parent / jalur).resolve()


class Paket(unittest.TestCase):
    def test_pemandu_menjangkau_semua_skill(self):
        tujuan = set(rujukan_lokal(AKAR / "SKILL.md"))
        self.assertIn(INTI / "SKILL.md", tujuan)
        for panduan in SKILLS.glob("*/SKILL.md"):
            with self.subTest(panduan=panduan):
                self.assertIn(panduan, tujuan)
                if panduan.parent != INTI:
                    self.assertIn(INTI / "SKILL.md", set(rujukan_lokal(panduan)))

    def test_rujukan_instalasi_parsial(self):
        for berkas in SKILLS.rglob("*.md"):
            kategori = SKILLS / berkas.relative_to(SKILLS).parts[0]
            for tujuan in rujukan_lokal(berkas):
                with self.subTest(berkas=berkas, tujuan=tujuan):
                    self.assertTrue(tujuan.is_file(), "Berkas rujukan tidak ditemukan")
                    self.assertTrue(kategori in tujuan.parents or INTI in tujuan.parents,
                                    "Rujukan perlu skill lain di luar kategori dan Inti")

    def test_rujukan_paket_lengkap(self):
        for berkas in AKAR.glob("*.md"):
            for tujuan in rujukan_lokal(berkas):
                with self.subTest(berkas=berkas, tujuan=tujuan):
                    self.assertTrue(tujuan.exists(), "Tautan lokal putus")

    def test_lokalisasi_json_menjaga_kunci_dan_variabel(self):
        contoh = (AKAR / "CONTOH-ASTRA.md").read_text(encoding="utf-8")
        sumber = json.loads(re.search(r"`(\{[^\n]+\})`", contoh)[1])
        hasil = json.loads(re.search(r"```json\n(.*?)\n```", contoh, re.S)[1])
        self.assertEqual(sumber.keys(), hasil.keys())
        for kunci, asli in sumber.items():
            self.assertCountEqual(re.findall(r"\{\w+\}", asli), re.findall(r"\{\w+\}", hasil[kunci]))
