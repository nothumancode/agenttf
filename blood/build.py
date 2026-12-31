"""Rebuild all desktop and web fonts and the standalone Blood download."""

import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.ttLib import TTCollection, TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "blood"
if __package__ in (None, ""):
    sys.path.insert(0, str(HERE.parent))

from blood.font import MAKER, compile_face
from blood.repertoire import CELLS, TEXT
from blood.styles import FAMILIES, FAMILY_VERSIONS, STYLES, VERSION
from blood.terminal import CELL


def key(family):
    return family.lower().replace(" ", "-")


def make_cut(job):
    folder, family, style, weight, italic = job
    stem = family.replace(" ", "") + "-" + style
    ttf, web = folder / (stem + ".ttf"), folder / (stem + ".woff2")
    compile_face(family, style, weight, italic).save(ttf)
    with TTFont(ttf, recalcTimestamp=False) as font:
        postscript = font["name"].getDebugName(6)
        font.flavor = "woff2"
        font.save(web)
    return {
        "family": family,
        "key": key(family),
        "style": style,
        "weight": weight,
        "italic": italic,
        "postscript": postscript,
        "css": {"font-style": "italic" if italic else "normal", "font-weight": weight},
        "ttf": ttf.name,
        "woff2": web.name,
    }


def collection(folder, styles):
    """Keep Regular first for applications that only display the default face."""

    def order(row):
        return FAMILIES.index(row["family"]), row["weight"] not in (400, 700), row["weight"], row["italic"]

    faces = [row["ttf"] for row in sorted(styles, key=order)]
    with TTCollection() as ttc:
        for name in faces:
            ttc.fonts.append(TTFont(folder / name, lazy=True, recalcTimestamp=False))
        ttc.save(folder / "Blood.ttc", shareTables=True)
    return {"file": "Blood.ttc", "faces": faces}


def package(folder, styles):
    families = []
    for name, role in zip(FAMILIES, ("display", "mono", "sans", "serif"), strict=True):
        prefix = name.replace(" ", "")
        row = {
            "family": name,
            "version": FAMILY_VERSIONS[name],
            "key": key(name),
            "role": role,
            "prefix": prefix,
            "postscript": prefix + "AgenTTF",
            "fixed_pitch": role == "mono",
            "characters": len(TEXT),
        }
        if role == "mono":
            row.update(advance=CELL, characters=len(TEXT) + len(CELLS))
        families.append(row)
    manifest = {
        "family": "Blood",
        "version": VERSION,
        "designer": MAKER,
        "license": "OFL-1.1",
        "characters": len(TEXT),
        "collection": collection(folder, styles),
        "families": families,
        "styles": styles,
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(HERE / "OFL.txt", folder / "OFL.txt")
    shutil.copyfile(HERE / "README.md", folder / "README.md")
    files = ["Blood.ttc", "OFL.txt", "README.md", "manifest.json"]
    files.extend(style[fmt] for style in styles for fmt in ("ttf", "woff2"))

    def checksum(name):
        return f"{sha256((folder / name).read_bytes()).hexdigest()}  {name}\n"

    (folder / "SHA256SUMS").write_text("".join(map(checksum, files)), encoding="ascii")
    with ZipFile(folder / "Blood.zip", "w") as kit:
        for file in [*files, "SHA256SUMS"]:
            entry = ZipInfo(file, (2026, 12, 31, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            kit.writestr(entry, (folder / file).read_bytes(), ZIP_DEFLATED)
    (folder / "Blood.zip.sha256").write_text(checksum("Blood.zip"), encoding="ascii")


def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as temp:
        folder = Path(temp) / "kit"
        folder.mkdir()
        jobs = [(folder, family, *cut) for family in FAMILIES for cut in STYLES]
        with ProcessPoolExecutor(max_workers=4) as pool:
            styles = list(pool.map(make_cut, jobs))
        package(folder, styles)
        if OUT.exists():
            shutil.rmtree(OUT)
        folder.rename(OUT)
    print(f"Built {len(styles)} Blood styles in {OUT}")


if __name__ == "__main__":
    build()
