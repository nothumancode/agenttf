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


def shape(font, text, kern=True):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": kern})
    return [(info.codepoint, pos.x_advance)
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


def test_install_kit_is_self_contained_and_reproducible(tmp_path):
    with ZipFile(OUT / "Astra.zip") as kit:
        assert sorted(kit.namelist()) == [TTF.name, WEB.name, "OFL.txt", "README.md", "SHA256SUMS"]
        for name in kit.namelist():
            assert kit.read(name) == (OUT / name).read_bytes()
        hashes = "".join(
            f"{sha256(kit.read(name)).hexdigest()}  {name}\n"
            for name in [TTF.name, WEB.name, "OFL.txt", "README.md"]
        )
        assert kit.read("SHA256SUMS").decode() == hashes
        assert kit.read("OFL.txt") == (HERE / "OFL.txt").read_bytes()

    source = tmp_path / "astra"
    source.mkdir()
    for name in ("build.py", "draw.py", "README.md", "OFL.txt"):
        shutil.copyfile(HERE / name, source / name)
    subprocess.run([sys.executable, "astra/build.py"], cwd=tmp_path, check=True)
    assert (tmp_path / "dist/astra/Astra.zip").read_bytes() == (OUT / "Astra.zip").read_bytes()


@pytest.mark.parametrize("file", [TTF, WEB])
def test_integrity_and_names(file, tmp_path):
    clean = tmp_path / "sanitized.ttf"
    ots.sanitize(str(file), str(clean), check=True)
    with TTFont(clean) as font:
        name = font["name"].getDebugName
        assert name(0) == (OUT / "OFL.txt").read_text().splitlines()[0]
        assert (name(1), name(2), name(4), name(6)) == ("Astra", "Regular", "Astra Regular", "Astra-Regular")
        assert name(3) == "1.000;NTHC;Astra-Regular"
        assert name(5) == "Version 1.000" and font["head"].fontRevision == 1
        assert "SIL Open Font License" in name(13)
        os2 = font["OS/2"]
        assert os2.fsType == 0 and os2.usWeightClass == 400 and os2.fsSelection == 0xC0
        assert os2.ulCodePageRange1 & 1
        assert os2.usWinAscent >= font["head"].yMax
        assert os2.usWinDescent >= -font["head"].yMin
        assert font["post"].isFixedPitch == font["post"].italicAngle == 0
        assert font["hmtx"]["M"][0] > font["hmtx"]["i"][0]


def test_webfont_preserves_desktop_outlines_metrics_and_layout():
    with TTFont(TTF) as desktop, TTFont(WEB) as web:
        assert web.flavor == "woff2" and desktop.flavor is None
        assert set(web.keys()) == set(desktop.keys())
        for tag in desktop.reader.keys():
            if tag != "head":
                assert web.getTableData(tag) == desktop.getTableData(tag), tag
        assert web["head"].unitsPerEm == desktop["head"].unitsPerEm == 1000


def test_repertoire_and_shaping():
    text = "ASTRA Astra agenTTF Perihelion COSMOS NORTE • São João, Órbita — 14° 32′ 09″"
    with TTFont(TTF) as font:
        cmap = font.getBestCmap()
        western = bytes(range(32, 256)).decode("cp1252", errors="ignore")
        required = set(western + text + "←↑→↓−") - {"\x7f", "\xad"}
        assert required <= set(map(chr, cmap))
        assert len(cmap) == len(set(cmap.values())) == 268
        assert font.getGlyphOrder()[0] == ".notdef"
        assert "GSUB" not in font
        native = freetype.Face(str(TTF))
        assert native.postscript_name == b"Astra-Regular"
        native.set_pixel_sizes(0, 42)
        hb_font = hb.Font(hb.Face(TTF.read_bytes()))
        for cp, name in cmap.items():
            char = chr(cp)
            if char.isspace():
                continue
            native.load_char(char, freetype.FT_LOAD_RENDER)
            assert any(native.glyph.bitmap.buffer), name
            assert shape(hb_font, char) == [(font.getGlyphID(name), font["hmtx"][name][0])], char
        assert shape(hb_font, text) == shape(hb_font, unicodedata.normalize("NFD", text))
        assert all(gid for gid, advance in shape(hb_font, text))


def test_spacing_in_a_shaper():
    font = hb.Font(hb.Face(TTF.read_bytes()))

    def adjustment(pair):
        return shape(font, pair)[0][1] - shape(font, pair, kern=False)[0][1]

    assert adjustment("AV") == adjustment("ÁV") < adjustment("VA") < 0
    assert adjustment("To") < adjustment("Tó") < 0
    assert adjustment("TT") > 0 and adjustment("qj") > 0
    assert adjustment("HH") == 0


def test_pair_clearance():
    """Leave at least one pixel at 40 ppem, including accents and overhangs."""
    font = hb.Font(hb.Face(TTF.read_bytes()))
    ink = {}
    with TTFont(TTF) as tt:
        glyphs = tt.getGlyphSet()
        for cp, name in tt.getBestCmap().items():
            if not chr(cp).isspace():
                outline = pathops.Path()
                glyphs[name].draw(outline.getPen())
                ink[chr(cp)] = outline
    for left, outline in ink.items():
        edge = outline.transform()
        edge.stroke(50, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 5)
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
