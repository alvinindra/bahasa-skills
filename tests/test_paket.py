"""Uji rujukan paket dan kemandirian setiap skill."""

import json
import re
import sys
import unittest
from pathlib import Path


AKAR = Path(__file__).resolve().parent.parent
SKILLS = AKAR / "skills"
INTI = SKILLS / "bahasa-inti"
sys.path.insert(0, str(AKAR / "alat"))

import sinkron


def rujukan_lokal(berkas):
    isi = berkas.read_text(encoding="utf-8")
    for tautan in re.findall(r"\]\(([^)\s]+)\)", isi):
        jalur = tautan.partition("#")[0]
        if jalur and "://" not in jalur:
            yield (berkas.parent / jalur).resolve()


class Paket(unittest.TestCase):
    def test_pemandu_menjangkau_semua_skill(self):
        self.assertFalse((AKAR / "SKILL.md").exists(),
                         "SKILL.md di akar membuat Skills CLI menyalin seluruh repo")
        pemandu = (INTI / "SKILL.md").read_text(encoding="utf-8")
        for panduan in SKILLS.glob("*/SKILL.md"):
            with self.subTest(panduan=panduan):
                self.assertIn(panduan.parent / "references" / "aturan-dasar.md", set(rujukan_lokal(panduan)))
                if panduan.parent != INTI:
                    self.assertIn(f"`{panduan.parent.name}`", pemandu)

    def test_setiap_skill_mandiri(self):
        for berkas in SKILLS.rglob("*.md"):
            skill = SKILLS / berkas.relative_to(SKILLS).parts[0]
            for tujuan in rujukan_lokal(berkas):
                with self.subTest(berkas=berkas, tujuan=tujuan):
                    self.assertTrue(tujuan.is_file(), "Berkas rujukan tidak ditemukan")
                    self.assertIn(skill, tujuan.parents, "Rujukan keluar dari folder skill")

    def test_salinan_aturan_dasar_sama(self):
        self.assertEqual({INTI.name, *sinkron.KATEGORI}, {p.parent.name for p in SKILLS.glob("*/SKILL.md")})
        berbeda = [str(tujuan) for tujuan, _ in sinkron.salinan_berbeda()]
        self.assertEqual(berbeda, [], "Sunting di bahasa-inti, lalu jalankan python3 alat/sinkron.py")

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
