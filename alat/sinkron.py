"""Salin aturan dasar dari bahasa-inti ke setiap skill kategori.

Sumber tunggalnya ada di skills/bahasa-inti. Sunting di sana, lalu jalankan:

    python3 alat/sinkron.py          # perbarui salinan
    python3 alat/sinkron.py --cek    # gagal jika ada salinan yang berbeda
"""

import sys
from pathlib import Path


SKILLS = Path(__file__).resolve().parent.parent / "skills"
INTI = SKILLS / "bahasa-inti"
KATEGORI = ("bahasa-marketing", "bahasa-website", "bahasa-seo", "bahasa-peneliti")
BERSAMA = (
    "references/aturan-dasar.md",
    "references/ejaan-eyd.md",
    "references/frasa-terlarang.md",
    "references/kata-baku.md",
    "references/padanan-istilah.md",
    "references/penerjemahan.md",
    "references/penyuntingan.md",
    "scripts/periksa.py",
)


def isi(berkas):
    return berkas.read_bytes().replace(b"\r\n", b"\n") if berkas.is_file() else None


def salinan_berbeda():
    for kategori in KATEGORI:
        for nama in BERSAMA:
            tujuan, sumber = SKILLS / kategori / nama, INTI / nama
            if isi(tujuan) != isi(sumber):
                yield tujuan, sumber


def main():
    berbeda = list(salinan_berbeda())
    if "--cek" in sys.argv[1:]:
        for tujuan, _ in berbeda:
            print(f"Berbeda dari bahasa-inti: {tujuan.relative_to(SKILLS.parent).as_posix()}")
        return int(bool(berbeda))
    for tujuan, sumber in berbeda:
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tujuan.write_bytes(isi(sumber))
    print(f"{len(berbeda)} salinan diperbarui.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
