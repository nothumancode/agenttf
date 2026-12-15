"""Exercise the shipped fonts, not the drawing in memory. Build first."""

import shutil
import subprocess
import sys
import unicodedata
from hashlib import sha256
from math import radians, tan
from pathlib import Path
from zipfile import ZipFile

import freetype
import ots
import pathops
import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from styles import FAMILIES, STYLES


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "astra"
TTF = OUT / "Astra-Regular.ttf"
WEB = OUT / "Astra-Regular.woff2"
SANS = OUT / "AstraSans-Regular.ttf"
MONO = OUT / "AstraMono-Regular.ttf"
DESKTOP = [OUT / f"{family.replace(' ', '')}-{style}.ttf" for family in FAMILIES for style, _, _ in STYLES]
FONTS = [file for ttf in DESKTOP for file in (ttf, ttf.with_suffix(".woff2"))]
DISPLAY_FACES, SANS_FACES, MONO_FACES = DESKTOP[:8], DESKTOP[8:16], DESKTOP[16:]


def shape(font, text, kern=True):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": kern})
    return [(info.codepoint, pos.x_advance)
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


def test_install_kit_is_self_contained_and_reproducible(tmp_path):
    assert FAMILIES == ("Astra", "Astra Sans", "Astra Mono")
    assert STYLES == (
        ("Light", 300, False), ("LightItalic", 300, True), ("Regular", 400, False), ("Italic", 400, True),
        ("Medium", 500, False), ("MediumItalic", 500, True), ("Bold", 700, False), ("BoldItalic", 700, True),
    )
    files = [file.name for file in FONTS] + ["OFL.txt", "README.md"]
    with ZipFile(OUT / "Astra.zip") as kit:
        assert sorted(kit.namelist()) == sorted([*files, "SHA256SUMS"])
        for name in kit.namelist():
            assert kit.read(name) == (OUT / name).read_bytes()
        hashes = "".join(
            f"{sha256(kit.read(name)).hexdigest()}  {name}\n"
            for name in files
        )
        assert kit.read("SHA256SUMS").decode() == hashes
        assert kit.read("OFL.txt") == (HERE / "OFL.txt").read_bytes()

    source = tmp_path / "astra"
    source.mkdir()
    for name in ("build.py", "draw.py", "text.py", "terminal.py", "styles.py", "variants.py", "README.md", "OFL.txt"):
        shutil.copyfile(HERE / name, source / name)
    subprocess.run([sys.executable, "astra/build.py"], cwd=tmp_path, check=True)
    assert (tmp_path / "dist/astra/Astra.zip").read_bytes() == (OUT / "Astra.zip").read_bytes()


def test_first_specimen_fonts_are_unchanged():
    """Pin v2.3.0 tables except naming, STAT, head revision and checksum, plus the new containers."""
    for path, expected in (
        (TTF, "0f1adca46d4924d8d54a4596f8aae78a1090b64b80c4e01ab19896023942dd5d"),
        (MONO, "53ebf756a641702d8a61aaab524fbf093412e42c61d2c132834219b468277f3e"),
    ):
        digest = sha256()
        with TTFont(path) as font:
            for tag in sorted(set(font.reader.keys()) - {"name", "STAT"}):
                data = font.getTableData(tag)
                if tag == "head":
                    data = data[:4] + data[12:]
                digest.update(tag.encode() + data)
        assert digest.hexdigest() == expected
    assert sha256(TTF.read_bytes()).hexdigest() == "9dd7eb4a5bf27dcc746410052438d5f74d7650d3ff0e5f504e11a46eb7e5f441"
    assert sha256(WEB.read_bytes()).hexdigest() == "d25e682c8fafd2309e1ae3f0c4541dff5d412e1cc66710d9ab718b125344261c"
    assert sha256(MONO.read_bytes()).hexdigest() == "50bca852735e0b94660c5eea2873df0898c6904db13a5ebfd2868393f6de1429"
    assert sha256(MONO.with_suffix(".woff2").read_bytes()).hexdigest() == "1be21e5fd20b1fe00c1ea72d9a29f62fb18d7b24931572ec9c10041028ccbcc0"


@pytest.mark.parametrize("file", FONTS)
def test_integrity_and_names(file, tmp_path):
    family = {"Astra": "Astra", "AstraSans": "Astra Sans", "AstraMono": "Astra Mono"}[file.stem.split("-")[0]]
    mono = family == "Astra Mono"
    style, weight, italic = next(row for row in STYLES if row[0] == file.stem.split("-")[1])
    legacy = family + {300: " Light", 500: " Medium"}.get(weight, "")
    subfamily = style.replace("Italic", " Italic").strip()
    link = {(False, False): "Regular", (True, False): "Bold", (False, True): "Italic",
            (True, True): "Bold Italic"}[weight == 700, italic]
    clean = tmp_path / "sanitized.ttf"
    ots.sanitize(str(file), str(clean), check=True)
    with TTFont(clean) as font:
        name = font["name"].getDebugName
        assert name(0) == (OUT / "OFL.txt").read_text().splitlines()[0]
        assert (name(1), name(2), name(4), name(6)) == (legacy, link, f"{family} {subfamily}", file.stem)
        assert name(3) == f"1.101;NTHC;{file.stem}"
        assert name(5) == "Version 1.101" and round(font["head"].fontRevision, 3) == 1.101
        assert (name(16), name(17)) == (family, subfamily)
        assert font["head"].macStyle == (weight == 700) + 2 * italic
        assert "SIL Open Font License" in name(13)
        os2 = font["OS/2"]
        assert os2.fsType == 0 and os2.usWeightClass == weight
        assert os2.fsSelection == {"Regular": 0xC0, "Italic": 0x81, "Bold": 0xA0, "Bold Italic": 0xA1}[link]
        assert os2.ulCodePageRange1 & 1
        assert os2.usWinAscent >= font["head"].yMax
        assert os2.usWinDescent >= -font["head"].yMin
        angle = {"Astra": 11, "Astra Sans": 10, "Astra Mono": 8}[family] if italic else 0
        assert font["post"].italicAngle == -angle
        assert font["hhea"].caretSlopeRun == round(tan(radians(angle)) * font["hhea"].caretSlopeRise)
        assert font["post"].isFixedPitch == int(mono)
        assert os2.sxHeight == (508 if family == "Astra" else 525)
        if mono:
            assert os2.panose.bProportion == 9
            assert os2.xAvgCharWidth == font["hhea"].advanceWidthMax == 620
            assert not {"GSUB", "GPOS", "kern"} & set(font.keys())
            assert {font["hmtx"][name][0] for name in font.getBestCmap().values()} == {620}
        else:
            assert font["hmtx"]["M"][0] > font["hmtx"]["i"][0]


@pytest.mark.parametrize("ttf", DESKTOP)
def test_webfont_preserves_desktop_outlines_metrics_and_layout(ttf):
    with TTFont(ttf) as desktop, TTFont(ttf.with_suffix(".woff2")) as web:
        assert web.flavor == "woff2" and desktop.flavor is None
        assert set(web.keys()) == set(desktop.keys())
        for tag in desktop.reader.keys():
            if tag != "head":
                assert web.getTableData(tag) == desktop.getTableData(tag), tag
        assert web["head"].unitsPerEm == desktop["head"].unitsPerEm == 1000
        stat = desktop["STAT"].table
        assert [a.AxisTag for a in stat.DesignAxisRecord.Axis] == ["wght", "ital"]
        weight, italic = stat.AxisValueArray.AxisValue
        assert weight.Value == desktop["OS/2"].usWeightClass
        assert italic.Value == int(desktop["post"].italicAngle < 0)
        if not italic.Value:
            assert italic.Flags == 2 and italic.LinkedValue == 1
        if weight.Value == 400:
            assert weight.Flags == 2 and weight.LinkedValue == 700


@pytest.mark.parametrize("ttf", DESKTOP)
def test_repertoire_and_shaping(ttf):
    text = "ASTRA Astra agenTTF Perihelion COSMOS NORTE • São João, Órbita — 14° 32′ 09″ O próximo voo, opções, olho"
    with TTFont(ttf) as font, TTFont(TTF) as display:
        cmap = font.getBestCmap()
        western = bytes(range(32, 256)).decode("cp1252", errors="ignore")
        required = set(western + text + "←↑→↓−") - {"\x7f", "\xad"}
        assert required <= set(map(chr, cmap))
        assert len(cmap) == len(set(cmap.values())) == (428 if ttf in MONO_FACES else 268)
        extra = set(range(0x2500, 0x25A0)) if ttf in MONO_FACES else set()
        assert cmap.keys() == display.getBestCmap().keys() | extra
        assert font.getGlyphOrder()[0] == ".notdef"
        assert "GSUB" not in font
        native = freetype.Face(str(ttf))
        assert native.postscript_name == ttf.stem.encode()
        native.set_pixel_sizes(0, 42)
        hb_font = hb.Font(hb.Face(ttf.read_bytes()))
        for cp, name in cmap.items():
            char = chr(cp)
            if char.isspace():
                continue
            native.load_char(char, freetype.FT_LOAD_RENDER)
            assert any(native.glyph.bitmap.buffer), name
            assert shape(hb_font, char) == [(font.getGlyphID(name), font["hmtx"][name][0])], char
        assert shape(hb_font, text) == shape(hb_font, unicodedata.normalize("NFD", text))
        assert all(gid for gid, advance in shape(hb_font, text))


@pytest.mark.parametrize("faces,previous", [
    (DISPLAY_FACES, (97, 92.8)), (SANS_FACES, (70, 67)), (MONO_FACES, (71, 71)),
], ids=FAMILIES)
def test_light_stems_between_1100_and_regular(faces, previous):
    """Average the two H stems in a one-unit strip below the crossbar."""
    strip = pathops.Path()
    strip.moveTo(0, 200)
    strip.lineTo(1000, 200)
    strip.lineTo(1000, 201)
    strip.lineTo(0, 201)
    strip.close()

    def stems(ttf):
        with TTFont(ttf) as font:
            ink = pathops.Path()
            font.getGlyphSet()["H"].draw(ink.getPen())
            return pathops.op(ink, strip, pathops.PathOp.INTERSECTION).area / 2

    for before, light, regular in zip(previous, faces[:2], faces[2:4], strict=True):
        assert .25 < (stems(light) - before) / (stems(regular) - before) < .45


@pytest.mark.parametrize("ttf", DISPLAY_FACES + SANS_FACES)
def test_spacing_in_a_shaper(ttf):
    font = hb.Font(hb.Face(ttf.read_bytes()))

    def adjustment(pair):
        return shape(font, pair)[0][1] - shape(font, pair, kern=False)[0][1]

    assert adjustment("AV") == adjustment("ÁV") < adjustment("VA") < 0
    assert adjustment("To") < adjustment("Tó") < 0
    assert adjustment("TT") > 0 and adjustment("qj") > 0
    assert adjustment("HH") == 0
    if ttf in SANS_FACES:
        assert adjustment("ww") > 0


@pytest.mark.parametrize("ttf", MONO_FACES)
def test_mono_cells_and_terminal_support(ttf):
    font = hb.Font(hb.Face(ttf.read_bytes()))
    with TTFont(ttf) as tt, TTFont(MONO) as regular:
        cmap = tt.getBestCmap()
        run = "0O 1Il| www rn/m -> != []{}() " + "".join(map(chr, cmap))
        expected = [(tt.getGlyphID(cmap[ord(char)]), 620) for char in run]
        assert shape(font, run, True) == shape(font, run, False) == expected
        for char in "─━═█":
            glyph = tt["glyf"][cmap[ord(char)]]
            assert (glyph.xMin, glyph.xMax) == (0, 620)
        for char in "│┃║█":
            glyph = tt["glyf"][cmap[ord(char)]]
            assert (glyph.yMin, glyph.yMax) == (-230, 930)
        for code in range(0x2500, 0x25A0):
            glyph = tt["glyf"][cmap[code]]
            assert glyph.compile(tt["glyf"]) == regular["glyf"][cmap[code]].compile(regular["glyf"])
            assert 0 <= glyph.xMin < glyph.xMax <= 620
            assert -230 <= glyph.yMin < glyph.yMax <= 930
            assert len(glyph.program.getBytecode()) <= tt["maxp"].maxSizeOfInstructions


@pytest.mark.parametrize("ttf", MONO_FACES)
def test_terminal_grid_fit_reaches_both_cell_edges(ttf):
    face = freetype.Face(str(ttf))
    for size in range(12, 19):
        face.set_pixel_sizes(0, size)
        for char in "│┃║█":
            face.load_char(char, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_PEDANTIC)
            bitmap = face.glyph.bitmap
            assert face.glyph.bitmap_top * 64 == face.size.ascender
            assert bitmap.rows * 64 == face.size.ascender - face.size.descender
            assert bitmap.buffer[:bitmap.pitch] == bitmap.buffer[-bitmap.pitch:]


@pytest.mark.parametrize("ttf", SANS_FACES + MONO_FACES)
def test_native_reading_sizes(ttf):
    face = freetype.Face(str(ttf))
    for size in range(12, 19):
        face.set_pixel_sizes(0, size)
        advances = set()
        for cp, _ in face.get_chars():
            face.load_char(cp, freetype.FT_LOAD_RENDER)
            advances.add(face.glyph.advance.x)
            if not chr(cp).isspace():
                assert any(face.glyph.bitmap.buffer), (chr(cp), size)
        assert (len(advances) == 1) == (ttf in MONO_FACES)
        for group in ("0Oo", "1Il|", ".,:;", "()[]{}", "vw", "rn"):
            prints = set()
            for char in group:
                face.load_char(char, freetype.FT_LOAD_RENDER)
                prints.add(bytes(face.glyph.bitmap.buffer))
            assert len(prints) == len(group), (group, size)


@pytest.mark.parametrize("ttf, clearance", [(ttf, 25 if ttf in DISPLAY_FACES else 45) for ttf in DESKTOP])
def test_pair_clearance(ttf, clearance):
    """Check accents and overhangs; box and block glyphs intentionally join."""
    font = hb.Font(hb.Face(ttf.read_bytes()))
    ink = {}
    with TTFont(ttf) as tt:
        glyphs = tt.getGlyphSet()
        for cp, name in tt.getBestCmap().items():
            if not chr(cp).isspace() and cp < 0x2500:
                outline = pathops.Path()
                glyphs[name].draw(outline.getPen())
                if ttf != TTF:
                    assert 0 <= outline.bounds[0] < outline.bounds[2] <= tt["hmtx"][name][0], name
                ink[chr(cp)] = outline
    for left, outline in ink.items():
        edge = outline.transform()
        edge.stroke(2 * clearance, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 5)
        edge.convertConicsToQuads(.1)
        margin = pathops.op(outline, edge, pathops.PathOp.UNION)
        run = "".join(left + right + " " for right in ink)
        advances = shape(font, run)[::3]
        for (right, other), (_, advance) in zip(ink.items(), advances, strict=True):
            if left == right == "_":
                continue
            if advance + other.bounds[0] < margin.bounds[2]:
                placed = other.transform(translateX=advance)
                contact = pathops.op(margin, placed, pathops.PathOp.INTERSECTION)
                assert contact.area == 0, left + right


@pytest.mark.parametrize("family", [DISPLAY_FACES, SANS_FACES, MONO_FACES], ids=FAMILIES)
def test_ink_progression_and_mixed_style_boundaries(family):
    """At style changes the previous run's kerning no longer protects the next letter."""
    areas = {}
    overhangs = []
    endings = []
    for ttf, (_, _, italic) in zip(family, STYLES, strict=True):
        with TTFont(ttf) as tt:
            glyphs = tt.getGlyphSet()
            for cp, name in tt.getBestCmap().items():
                if cp >= 0x2500 or chr(cp).isspace():
                    continue
                ink = pathops.Path()
                glyphs[name].draw(ink.getPen())
                assert ink.area > areas.get((cp, italic), 0), (ttf, name)
                areas[cp, italic] = ink.area
                assert all(part.area > 500 for part in ink.contours), (ttf, name)
                left, _, right, _ = ink.bounds
                advance = tt["hmtx"][name][0]
                assert right <= advance
                if ttf != TTF:
                    glyph = tt["glyf"][name]
                    assert 0 <= glyph.xMin < glyph.xMax <= advance, (ttf, name)
                if left < 0:
                    overhangs.append((ttf, name, ink))
                endings.append((ttf, name, ink, advance))
                if chr(cp) in "Oo":
                    assert len(list(ink.contours)) == 2
                    assert sum(c.clockwise for c in ink.contours) == (1 if family == SANS_FACES else 2)
                if chr(cp) in "A0":
                    assert len(list(ink.contours)) == (2 if chr(cp) == "A" else 3)
    for ttf, name, ink, advance in endings:
        for following, other_name, other in overhangs:
            if following != ttf and advance + other.bounds[0] < ink.bounds[2]:
                placed = other.transform(translateX=advance)
                assert pathops.op(ink, placed, pathops.PathOp.INTERSECTION).area == 0, (ttf, name, other_name)


@pytest.mark.parametrize("ttf", SANS_FACES)
def test_sans_counter_does_not_leak_at_reading_sizes(ttf):
    face = freetype.Face(str(ttf))
    for size in range(12, 19):
        face.set_pixel_sizes(0, size)
        for char in "Oo":
            face.load_char(char, freetype.FT_LOAD_RENDER)
            bitmap = face.glyph.bitmap
            w, h, pixels = bitmap.pitch, bitmap.rows, bitmap.buffer
            assert pixels[(h // 2) * w + w // 2] < 32
            pending = {(h // 2, w // 2)}
            counter = set()
            while pending:
                y, x = pending.pop()
                if (y, x) in counter or pixels[y * w + x] >= 90:
                    continue
                assert 0 < x < w - 1 and 0 < y < h - 1, (char, size)
                counter.add((y, x))
                pending.update(((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)))
            assert len(counter) >= 4 and any(pixels[y * w + x] == 0 for y, x in counter)
