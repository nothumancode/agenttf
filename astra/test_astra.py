"""Exercise the shipped fonts, not the drawing in memory. Build first."""

import shutil
import subprocess
import sys
import unicodedata
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import freetype
import ots
import pathops
import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "astra"
TTF = OUT / "Astra-Regular.ttf"
WEB = OUT / "Astra-Regular.woff2"
SANS = OUT / "AstraSans-Regular.ttf"
MONO = OUT / "AstraMono-Regular.ttf"
DESKTOP = (TTF, SANS, MONO)
FONTS = [file for ttf in DESKTOP for file in (ttf, ttf.with_suffix(".woff2"))]


def shape(font, text, kern=True):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": kern})
    return [(info.codepoint, pos.x_advance)
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


def test_install_kit_is_self_contained_and_reproducible(tmp_path):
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
    for name in ("build.py", "draw.py", "text.py", "terminal.py", "README.md", "OFL.txt"):
        shutil.copyfile(HERE / name, source / name)
    subprocess.run([sys.executable, "astra/build.py"], cwd=tmp_path, check=True)
    assert (tmp_path / "dist/astra/Astra.zip").read_bytes() == (OUT / "Astra.zip").read_bytes()


def test_first_specimen_fonts_are_unchanged():
    assert sha256(TTF.read_bytes()).hexdigest() == "6631a7e85cad2f00b645a3a77bb1d6bc311b32b09b1c1c5d537ad53b6ef00639"
    assert sha256(WEB.read_bytes()).hexdigest() == "48632c69ff7074c778501ec03c2857fac38cb950073bb8b437e5b25ca7a377bf"


@pytest.mark.parametrize("file", FONTS)
def test_integrity_and_names(file, tmp_path):
    family = {"Astra": "Astra", "AstraSans": "Astra Sans", "AstraMono": "Astra Mono"}[file.stem.split("-")[0]]
    mono = family == "Astra Mono"
    clean = tmp_path / "sanitized.ttf"
    ots.sanitize(str(file), str(clean), check=True)
    with TTFont(clean) as font:
        name = font["name"].getDebugName
        assert name(0) == (OUT / "OFL.txt").read_text().splitlines()[0]
        assert (name(1), name(2), name(4), name(6)) == (family, "Regular", f"{family} Regular", file.stem)
        assert name(3) == f"1.000;NTHC;{file.stem}"
        assert name(5) == "Version 1.000" and font["head"].fontRevision == 1
        assert "SIL Open Font License" in name(13)
        os2 = font["OS/2"]
        assert os2.fsType == 0 and os2.usWeightClass == 400 and os2.fsSelection == 0xC0
        assert os2.ulCodePageRange1 & 1
        assert os2.usWinAscent >= font["head"].yMax
        assert os2.usWinDescent >= -font["head"].yMin
        assert font["post"].italicAngle == 0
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


@pytest.mark.parametrize("ttf", DESKTOP)
def test_repertoire_and_shaping(ttf):
    text = "ASTRA Astra agenTTF Perihelion COSMOS NORTE • São João, Órbita — 14° 32′ 09″"
    with TTFont(ttf) as font, TTFont(TTF) as display:
        cmap = font.getBestCmap()
        western = bytes(range(32, 256)).decode("cp1252", errors="ignore")
        required = set(western + text + "←↑→↓−") - {"\x7f", "\xad"}
        assert required <= set(map(chr, cmap))
        assert len(cmap) == len(set(cmap.values())) == (428 if ttf == MONO else 268)
        extra = set(range(0x2500, 0x25A0)) if ttf == MONO else set()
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


@pytest.mark.parametrize("ttf", [TTF, SANS])
def test_spacing_in_a_shaper(ttf):
    font = hb.Font(hb.Face(ttf.read_bytes()))

    def adjustment(pair):
        return shape(font, pair)[0][1] - shape(font, pair, kern=False)[0][1]

    assert adjustment("AV") == adjustment("ÁV") < adjustment("VA") < 0
    assert adjustment("To") < adjustment("Tó") < 0
    assert adjustment("TT") > 0 and adjustment("qj") > 0
    assert adjustment("HH") == 0
    if ttf == SANS:
        assert adjustment("ww") > 0


def test_mono_cells_and_terminal_support():
    font = hb.Font(hb.Face(MONO.read_bytes()))
    with TTFont(MONO) as tt:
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
            assert 0 <= glyph.xMin < glyph.xMax <= 620
            assert -230 <= glyph.yMin < glyph.yMax <= 930
            assert len(glyph.program.getBytecode()) <= tt["maxp"].maxSizeOfInstructions


def test_terminal_grid_fit_reaches_both_cell_edges():
    face = freetype.Face(str(MONO))
    for size in range(12, 17):
        face.set_pixel_sizes(0, size)
        for char in "│┃║█":
            face.load_char(char, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_PEDANTIC)
            bitmap = face.glyph.bitmap
            assert face.glyph.bitmap_top * 64 == face.size.ascender
            assert bitmap.rows * 64 == face.size.ascender - face.size.descender
            assert bitmap.buffer[:bitmap.pitch] == bitmap.buffer[-bitmap.pitch:]


@pytest.mark.parametrize("ttf", [SANS, MONO])
def test_native_reading_sizes(ttf):
    face = freetype.Face(str(ttf))
    for size in range(12, 17):
        face.set_pixel_sizes(0, size)
        advances = set()
        for cp, _ in face.get_chars():
            face.load_char(cp, freetype.FT_LOAD_RENDER)
            advances.add(face.glyph.advance.x)
            if not chr(cp).isspace():
                assert any(face.glyph.bitmap.buffer), (chr(cp), size)
        assert (len(advances) == 1) == (ttf == MONO)
        for group in ("0Oo", "1Il|", ".,:;", "()[]{}", "vw", "rn"):
            prints = set()
            for char in group:
                face.load_char(char, freetype.FT_LOAD_RENDER)
                prints.add(bytes(face.glyph.bitmap.buffer))
            assert len(prints) == len(group), (group, size)


@pytest.mark.parametrize("ttf, clearance", [(TTF, 25), (SANS, 45), (MONO, 45)])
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
        for right, other in ink.items():
            if left == right == "_":
                continue
            advance = shape(font, left + right)[0][1]
            if advance + other.bounds[0] < margin.bounds[2]:
                placed = other.transform(translateX=advance)
                contact = pathops.op(margin, placed, pathops.PathOp.INTERSECTION)
                assert contact.area == 0, left + right
