"""Uji metadata yang terbaca tanpa menjalankan JavaScript."""

import json
import struct
import unittest
from html.parser import HTMLParser
from pathlib import Path


LAMAN = Path(__file__).resolve().parents[1] / "pratinjau" / "laman"
URL = "https://alvinindra.github.io/bahasa-skills/"


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        atribut = dict(attrs)
        if tag == "meta" and "content" in atribut:
            nama = atribut.get("property") or atribut.get("name")
            self.meta[nama] = atribut["content"]
        elif tag == "link" and atribut.get("rel") == "canonical":
            self.kanonis = atribut["href"]
        elif tag == "script":
            self.json_ld = atribut.get("type") == "application/ld+json"

    def handle_data(self, data):
        if self.lasttag == "title" and data.strip():
            self.judul = data.strip()
        elif self.lasttag == "script" and self.json_ld and data.strip():
            self.halaman = json.loads(data)


class Laman(unittest.TestCase):
    def setUp(self):
        self.head = Metadata()
        html = (LAMAN / "index.html").read_text(encoding="utf-8")
        self.head.feed(html.partition("</head>")[0])
        self.meta = self.head.meta

    def test_identitas_halaman(self):
        self.assertEqual(self.head.kanonis, URL)
        self.assertEqual(self.meta["og:url"], URL)
        self.assertEqual(self.head.halaman["url"], URL)
        self.assertEqual(self.head.halaman["name"], self.head.judul)
        for kartu in ("og", "twitter"):
            self.assertEqual(self.meta[f"{kartu}:title"], self.head.judul)
            self.assertEqual(self.meta[f"{kartu}:description"], self.meta["description"])

    def test_gambar_diterbitkan_bersama_laman(self):
        url = self.meta["og:image"]
        self.assertTrue(url.startswith(URL))
        self.assertEqual(self.head.halaman["primaryImageOfPage"], url)
        self.assertEqual(self.meta["twitter:card"], "summary_large_image")
        self.assertEqual(self.meta["twitter:image"], url)
        self.assertTrue(self.meta["og:image:alt"])
        self.assertEqual(self.meta["twitter:image:alt"], self.meta["og:image:alt"])

        gambar = (LAMAN / url[len(URL):]).resolve()
        self.assertIn(LAMAN, gambar.parents)
        self.assertEqual(self.meta["og:image:type"], "image/png")
        with gambar.open("rb") as berkas:
            header = berkas.read(24)
        self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
        lebar, tinggi = struct.unpack(">II", header[16:24])
        self.assertEqual(self.meta["og:image:width"], str(lebar))
        self.assertEqual(self.meta["og:image:height"], str(tinggi))
