"""Rebuild Sonnet from the drawings, including the desktop and web kit."""

import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "sonnet"
if __package__ in (None, ""):
    sys.path.insert(0, str(HERE.parent))

from sonnet.meter.font import VERSION, compile_face
from sonnet.meter.repertoire import CELLS, TEXT
from sonnet.styles import FAMILIES, STYLES


def style_file(row):
    output, family, style, weight, italic = row
    stem = f"{family.replace(' ', '')}-{style}"
    ttf, web = output / f"{stem}.ttf", output / f"{stem}.woff2"
    compile_face(family, style, weight, italic).save(ttf)
    with TTFont(ttf, recalcTimestamp=False) as font:
        postscript = font["name"].getDebugName(6)
        font.flavor = "woff2"
        font.save(web)
    return {
        "family": family,
        "key": family.lower().replace(" ", "-"),
        "style": style,
        "weight": weight,
        "italic": italic,
        "postscript": postscript,
        "css": {"font-weight": weight, "font-style": "italic" if italic else "normal"},
        "ttf": ttf.name,
        "woff2": web.name,
    }


def package(output, styles):
    families = []
    for family, role in zip(FAMILIES, ("display", "mono", "sans", "serif"), strict=True):
        prefix = family.replace(" ", "")
        entry = {
            "key": family.lower().replace(" ", "-"),
            "family": family,
            "role": role,
            "postscript": prefix + "AgenTTF",
            "prefix": prefix,
            "fixed_pitch": role == "mono",
            "characters": len(TEXT),
        }
        if role == "mono":
            entry.update(advance=600, characters=len(TEXT) + len(CELLS))
        families.append(entry)
    manifest = {
        "family": "Sonnet",
        "version": VERSION,
        "license": "OFL-1.1",
        "designer": "Claude Sonnet 5.6",
        "characters": len(TEXT),
        "families": families,
        "styles": styles,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for name in ("OFL.txt", "README.md"):
        shutil.copyfile(HERE / name, output / name)
    files = [style[fmt] for style in styles for fmt in ("ttf", "woff2")] + ["OFL.txt", "README.md", "manifest.json"]

    def checksum(file):
        return f"{sha256((output / file).read_bytes()).hexdigest()}  {file}\n"

    (output / "SHA256SUMS").write_text("".join(map(checksum, files)), encoding="utf-8")
    with ZipFile(output / "Sonnet.zip", "w") as archive:
        for file in [*files, "SHA256SUMS"]:
            info = ZipInfo(file, (2026, 12, 23, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (output / file).read_bytes(), ZIP_DEFLATED)
    (output / "Sonnet.zip.sha256").write_text(checksum("Sonnet.zip"), encoding="utf-8")


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    jobs = [(OUT, family, *style) for family in FAMILIES for style in STYLES]
    with ProcessPoolExecutor(max_workers=4) as pool:
        styles = list(pool.map(style_file, jobs))
    package(OUT, styles)
    print(f"Built {len(styles)} cuts in {OUT}")


if __name__ == "__main__":
    build()
