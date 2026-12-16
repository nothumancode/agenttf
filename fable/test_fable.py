"""Black-box checks on the shipped collection. Run after `python fable/build.py`."""

import json
import shutil
import subprocess
import sys
import unicodedata
from hashlib import sha256
from math import radians, tan
from pathlib import Path
from zipfile import ZipFile

import freetype as ft
import ots
import pathops
import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "fable"
FAMILIES = ("Fable", "Fable Mono", "Fable Sans", "Fable Serif")
PROFILES = dict(zip(FAMILIES, [(500, 700, 11), (530, 700, 10), (522, 700, 9), (478, 680, 10)], strict=True))
STYLES = (
    ("Light", 300, False),
    ("LightItalic", 300, True),
    ("Regular", 400, False),
    ("Italic", 400, True),
    ("Medium", 500, False),
    ("MediumItalic", 500, True),
    ("Bold", 700, False),
    ("BoldItalic", 700, True),
)
MATRIX = [(f, *s) for f in FAMILIES for s in STYLES]
REQUIRED = set("ŴŵŶŷȘșȚț˚ẀẁẂẃẄẅỲỳ′″←↑→↓−ȷ∞≈≠≤≥")
for encoding in ("cp1250", "cp1252", "cp1254", "cp1257"):
    REQUIRED.update(bytes(range(32, 256)).decode(encoding, errors="ignore"))
REQUIRED -= {"\xad", "\x7f"}
BOXES = set(map(chr, range(0x2500, 0x25A0)))
SAMPLE = "Fable · À luz de São João — ação. Ærøskøbing ß Œuvre Łódź Žluťoučký kůň, Ķīšiņeva İğne Ŵyl Șț."


def desktop(family, style):
    return OUT / f"{family.replace(' ', '')}-{style}.ttf"


TTFS = [desktop(family, style) for family, style, _, _ in MATRIX]
TERM = [file for file in TTFS if file.name.startswith("FableMono-")]


def shape(font, text, kern=True):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": kern})
    return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True)]


def outlines(file):
    result = {}
    with TTFont(file) as font:
        glyphs = font.getGlyphSet()
        for cp, name in font.getBestCmap().items():
            if chr(cp) in BOXES or chr(cp).isspace():
                continue
            path = pathops.Path()
            glyphs[name].draw(path.getPen())
            result[chr(cp)] = path
    return result


def test_public_kit_and_isolated_rebuild(tmp_path):
    fonts = [file.with_suffix(suffix).name for file in TTFS for suffix in (".ttf", ".woff2")]
    files = [*fonts, "OFL.txt", "README.md", "manifest.json"]
    kit = OUT / "Fable.zip"
    with ZipFile(kit) as archive:
        assert sorted(archive.namelist()) == sorted([*files, "SHA256SUMS"])
        assert len({archive.read(file) for file in fonts}) == 64
        for file in archive.namelist():
            assert archive.read(file) == (OUT / file).read_bytes()
        for file in ["OFL.txt", "README.md"]:
            assert archive.read(file) == (HERE / file).read_bytes()
        assert archive.read("SHA256SUMS").decode() == "".join(
            f"{sha256(archive.read(file)).hexdigest()}  {file}\n" for file in files
        )
        m = json.loads(archive.read("manifest.json"))
    assert (m["family"], m["version"], m["license"], m["characters"]) == ("Fable", "1.000", "OFL-1.1", 330)
    assert [f["family"] for f in m["families"]] == list(FAMILIES)
    for row in m["families"]:
        mono = row["family"] == "Fable Mono"
        assert row["key"] == row["family"].lower().replace(" ", "-")
        assert row["fixed_pitch"] == mono and row.get("advance") == (600 if mono else None)
        assert row["characters"] == (490 if mono else 330)
        assert row["prefix"] == row["family"].replace(" ", "")
        assert row["postscript"] == row["prefix"] + "AgenTTF"
    for row, (family, style, weight, italic), file in zip(m["styles"], MATRIX, TTFS, strict=True):
        assert (row["family"], row["style"], row["weight"], row["italic"]) == (family, style, weight, italic)
        assert row["key"] == family.lower().replace(" ", "-")
        assert row["css"] == {"font-weight": weight, "font-style": "italic" if italic else "normal"}
        assert (row["ttf"], row["woff2"]) == (file.name, file.with_suffix(".woff2").name)
        assert row["postscript"] == family.replace(" ", "") + "AgenTTF-" + style
    assert (OUT / "Fable.zip.sha256").read_text() == f"{sha256(kit.read_bytes()).hexdigest()}  Fable.zip\n"
    source = tmp_path / "fable"
    for file in [*HERE.rglob("*.py"), HERE / "OFL.txt", HERE / "README.md"]:
        dest = source / file.relative_to(HERE)
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(file, dest)
    subprocess.run([sys.executable, "-I", "fable/build.py"], cwd=tmp_path, check=True)
    assert (tmp_path / "dist/fable/Fable.zip").read_bytes() == kit.read_bytes()


@pytest.mark.parametrize("family,style,weight,italic", MATRIX)
@pytest.mark.parametrize("ext", [".ttf", ".woff2"])
def test_sanitized_names_style_links_and_vertical_metrics(tmp_path, family, style, weight, italic, ext):
    file = desktop(family, style).with_suffix(ext)
    clean = tmp_path / "clean.ttf"
    ots.sanitize(str(file), str(clean), check=True)
    ps = family.replace(" ", "") + "AgenTTF-" + style
    subfamily = style.replace("Italic", " Italic").strip()
    legacy = family + {300: " Light", 500: " Medium"}.get(weight, "")
    link = subfamily if weight == 700 else "Italic" if italic else "Regular"
    xh, cap, angle = PROFILES[family]
    with TTFont(clean) as font:
        name = font["name"].getDebugName
        assert name(0) == (HERE / "OFL.txt").read_text().splitlines()[0]
        assert [name(i) for i in (1, 2, 3, 4, 5, 6, 16, 17)] == [
            legacy,
            link,
            "1.000;NTHC;" + ps,
            f"{family} {subfamily}",
            "Version 1.000",
            ps,
            family,
            subfamily,
        ]
        assert "SIL Open Font License" in name(13) and name(14) == "https://openfontlicense.org/"
        assert font["head"].fontRevision == 1 and font["head"].unitsPerEm == 1000
        assert font["head"].macStyle == (weight == 700) + 2 * italic
        os2, header = font["OS/2"], font["hhea"]
        assert os2.fsType == 0 and os2.achVendID == "NTHC" and os2.usWeightClass == weight
        assert os2.fsSelection == {"Regular": 192, "Italic": 129, "Bold": 160, "Bold Italic": 161}[link]
        assert os2.ulCodePageRange1 == 147
        assert (os2.sxHeight, os2.sCapHeight) == (xh, cap)
        assert (os2.usWinAscent, os2.usWinDescent) == (980, 270)
        assert (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap) == (980, -270, 0)
        assert (header.ascent, header.descent, header.lineGap) == (980, -270, 0)
        assert font["post"].italicAngle == -angle * italic
        assert header.caretSlopeRun == round(header.caretSlopeRise * tan(radians(angle * italic)))


@pytest.mark.parametrize("file", TTFS, ids=lambda p: p.stem)
def test_web_desktop_parity_and_repertoire(file):
    with TTFont(file) as font, TTFont(file.with_suffix(".woff2")) as web:
        assert web.flavor == "woff2" and not font.flavor and font.keys() == web.keys()
        for table in font.reader.tables:
            if table != "head":
                assert font.getTableData(table) == web.getTableData(table), table
        stat = web["STAT"].table
        assert [axis.AxisTag for axis in stat.DesignAxisRecord.Axis] == ["wght", "ital"]
        weight, italic = stat.AxisValueArray.AxisValue
        assert weight.Value == font["OS/2"].usWeightClass
        assert italic.Value == int(font["post"].italicAngle != 0)
        if weight.Value == 400:
            assert weight.Flags == 2 and weight.LinkedValue == 700
        if italic.Value == 0:
            assert italic.Flags == 2 and italic.LinkedValue == 1
        required = REQUIRED | BOXES if file in TERM else REQUIRED
        cmap = font.getBestCmap()
        assert set(map(chr, cmap)) == required and len(set(cmap.values())) == len(required)
        for cp, name in cmap.items():
            g = font["glyf"][name]
            if chr(cp).isspace():
                assert not g.numberOfContours
                continue
            assert 0 <= g.xMin < g.xMax <= font["hmtx"][name][0], chr(cp)
            assert -270 <= g.yMin < g.yMax <= 980, chr(cp)
            char = chr(cp)
            decomp = unicodedata.normalize("NFD", char)
            if char == "≠":
                assert decomp == "=\u0338" and g.numberOfContours == 1
            elif len(decomp) == 2:
                root, accent = decomp
                if root == "i" and accent != "\u0328":
                    root = "ı"
                base = font["glyf"][cmap[ord(root)]]
                attached = char in "ÇçŞşŢţ" or accent == "\u0328"
                count = 0 if attached else 2 if accent in "\u0308\u030a\u030b" else 1
                assert g.numberOfContours == base.numberOfContours + count, char
        shaped = hb.Font(hb.Face(file.read_bytes()))
        assert shape(shaped, SAMPLE) == shape(shaped, unicodedata.normalize("NFD", SAMPLE))
        assert all(gid for gid, _ in shape(shaped, SAMPLE))
        for cp, name in cmap.items():
            assert shape(shaped, chr(cp)) == [(font.getGlyphID(name), font["hmtx"][name][0])]
        if file in TERM:
            assert not {"GPOS", "GSUB", "kern"} & set(font.keys())
            assert font["post"].isFixedPitch == 1 and font["OS/2"].panose.bProportion == 9
            assert font["OS/2"].xAvgCharWidth == 600
            assert {adv for adv, _ in font["hmtx"].metrics.values()} == {600}
        else:
            assert "GPOS" in font and not font["post"].isFixedPitch
            for pair in ("AV", "VA", "ÁV", "To"):
                assert shape(shaped, pair)[0][1] < shape(shaped, pair, False)[0][1], pair
        if file.name.startswith("FableSans-"):
            assert len({font["hmtx"][cmap[ord(c)]][0] for c in "0123456789"}) == 1


def test_signature_stays_true_to_the_original_proof():
    """Digest of the original Bold prototype's outlines and advances, independent of font metadata."""
    file = OUT / "Fable-Bold.ttf"
    with TTFont(file) as font:
        data = b"".join(
            font["glyf"][c].compile(font["glyf"]) + font["hmtx"][c][0].to_bytes(2, "big") for c in "Ffable"
        )
        assert sha256(data).hexdigest() == "cdb9e87b5ab2c33d78be7ab5c24c856bf897852aca5fb777070a794c5ae1f9d4"
    shaper = hb.Font(hb.Face(file.read_bytes()))
    assert [adv for _, adv in shape(shaper, "fable")] == [529, 576, 588, 261, 660]


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("italic", [False, True])
def test_ink_ladder_and_counters(family, italic):
    drawings = [outlines(desktop(family, style)) for style, _, it in STYLES if it == italic]
    for char in drawings[0]:
        forms = [d[char] for d in drawings]
        areas = [p.area for p in forms]
        assert areas == sorted(set(areas)), (char, areas)
        assert len({len(list(p.contours)) for p in forms}) == 1, char
        assert all(c.area > 800 for p in forms for c in p.contours), char
    for g in drawings:
        assert len(list(g["k"].contours)) == (2 if italic else 1)
        assert len(list(g["0"].contours)) == (3 if family == "Fable Mono" else 2)
        assert len(list(g["g"].contours)) == (3 if family == "Fable Serif" and not italic else 2)
        assert all(len(list(g[c].contours)) == 2 for c in "aebdOopq69")
    ink = [sum(g[c].area for c in "Fable Mono manhã 0Ol1".replace(" ", "")) for g in drawings]
    assert 0.75 < ink[0] / ink[1] < 0.93


@pytest.mark.parametrize("file", TTFS, ids=lambda p: p.stem)
def test_native_rendering(file):
    face = ft.Face(str(file))
    for px in range(11, 19):
        face.set_pixel_sizes(0, px)
        masks = {}
        for cp, _ in face.get_chars():
            if chr(cp).isspace():
                continue
            face.load_char(cp, ft.FT_LOAD_RENDER)
            bitmap = face.glyph.bitmap
            assert any(bitmap.buffer), (px, chr(cp))
            masks[chr(cp)] = bytes(bitmap.buffer)
        for group in ("0Oo", "1Il|", ".,:;", "()[]{}", "vw", "rn", "ij", "ce", "ao", "+-=~", "5S"):
            assert len({masks[ch] for ch in group}) == len(group), (px, group)


def cell(face, ch, mode):
    face.load_char(ch, ft.FT_LOAD_RENDER | mode)
    g, b = face.glyph, face.glyph.bitmap
    w, h = g.advance.x >> 6, (face.size.ascender - face.size.descender) >> 6
    out = [bytearray(w) for _ in range(h)]
    buf = bytes(b.buffer)
    for y in range(b.rows):
        row = out[y + (face.size.ascender >> 6) - g.bitmap_top]
        for x in range(b.width):
            if mode == ft.FT_LOAD_TARGET_MONO:
                val = 255 if buf[y * b.pitch + x // 8] & (128 >> (x % 8)) else 0
            else:
                val = buf[y * b.pitch + x]
            row[x + g.bitmap_left] = val
    return (bytes(r[0] for r in out), bytes(r[-1] for r in out), bytes(out[0]), bytes(out[-1])), out


@pytest.mark.parametrize("file", TERM, ids=lambda p: p.stem)
def test_native_edges_and_junctions(file):
    face = ft.Face(str(file))
    rails = {"SINGLE": "─│", "LIGHT": "─│", "HEAVY": "━┃", "DOUBLE": "═║"}
    sides = {"LEFT": [0], "RIGHT": [1], "UP": [2], "DOWN": [3], "HORIZONTAL": [0, 1], "VERTICAL": [2, 3]}
    for px in range(11, 25):
        face.set_pixel_sizes(0, px)
        for mode in (ft.FT_LOAD_TARGET_NORMAL, ft.FT_LOAD_TARGET_MONO):
            _, filled = cell(face, "█", mode)
            assert all(min(row) == 255 for row in filled), px
            for a, b in ("▀▄", "▌▐", "▚▞"):
                _, p = cell(face, a, mode)
                _, q = cell(face, b, mode)
                assert all(x + y == 255 for r, s in zip(p, q) for x, y in zip(r, s)), (px, a)
            samples = {ch: cell(face, ch, mode)[0] for ch in "─│━┃═║"}
            for cp in range(0x2500, 0x2580):
                char = chr(cp)
                desc = unicodedata.name(char)
                if "DIAGONAL" in desc or "DASH" in desc:
                    continue
                render = cell(face, char, mode)[0]
                kind = "LIGHT"
                for clause in desc.split(" AND "):
                    words = clause.split()
                    kind = next((s for s in words if s in rails), kind)
                    for token in words:
                        for side in sides.get(token, ()):
                            expected = samples[rails[kind][side >= 2]][side]
                            assert any(expected)
                            assert max(abs(x - y) for x, y in zip(render[side], expected)) <= 8, (char, px, side)


@pytest.mark.parametrize("file", [file for file in TTFS if file not in TERM], ids=lambda p: p.stem)
def test_kerning_clearance(file):
    """Shape the pairs in HarfBuzz; intersect an 18-unit margin with each possible next outline."""
    font, paths = hb.Font(hb.Face(file.read_bytes())), outlines(file)
    with TTFont(file) as tt:
        shear = tan(radians(tt["post"].italicAngle))
    limits = [(p.bounds[0], p.transform(skewX=shear).bounds[0]) for p in paths.values()]
    for left, path in paths.items():
        run = "".join(left + right + " " for right in paths)
        steps = shape(font, run)[::3]
        expanded = path.transform()
        expanded.stroke(36, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 5)
        expanded.convertConicsToQuads(0.1)
        bound = expanded.bounds[2]
        tilted = expanded.transform(skewX=shear).bounds[2]
        for (right, ink), (_, advance), (x0, x1) in zip(paths.items(), steps, limits, strict=True):
            if advance + x0 < bound and advance + x1 < tilted:
                overlap = pathops.op(expanded, ink.transform(translateX=advance), pathops.PathOp.INTERSECTION)
                assert not overlap.area, (left + right, advance, overlap.area)
