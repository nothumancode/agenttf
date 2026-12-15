"""Exercise the shipped Opus files, not the drawing in memory. Build first: python opus/build.py"""

import json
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

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "opus"
STYLES = (
    ("Light", 300, False), ("LightItalic", 300, True), ("Regular", 400, False), ("Italic", 400, True),
    ("Medium", 500, False), ("MediumItalic", 500, True), ("Bold", 700, False), ("BoldItalic", 700, True),
)
DESKTOP = [OUT / f"Opus-{style}.ttf" for style, _, _ in STYLES]
FONTS = [file for ttf in DESKTOP for file in (ttf, ttf.with_suffix(".woff2"))]
ROMAN, ITALIC = DESKTOP[0::2], DESKTOP[1::2]
SOURCES = ("build.py", "common.py", "fit.py", "italic.py", "kern.py", "kit.py", "marks.py", "params.py", "pen.py",
           "roman.py", "styles.py", "OFL.txt", "README.md")
CLEARANCE = 20
SAMPLE = "OPUS Opus agenTTF São João, Órbita — opções, ação; Ærøskøbing, Œuvre, naïve, Ðakovo, Łódź, Žluťoučký kůň"


def shape(font, text, kern=True):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": kern})
    return [(info.codepoint, pos.x_advance)
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


def outlines(ttf):
    with TTFont(ttf) as tt:
        glyphs = tt.getGlyphSet()
        out = {}
        for cp, name in tt.getBestCmap().items():
            ink = pathops.Path()
            glyphs[name].draw(ink.getPen())
            out[chr(cp)] = (ink, tt["hmtx"][name][0])
        return out


def test_kit_is_self_contained_and_reproducible(tmp_path):
    fonts = [file.name for file in FONTS]
    files = [*fonts, "OFL.txt", "README.md", "manifest.json"]
    with ZipFile(OUT / "Opus.zip") as kit:
        assert sorted(kit.namelist()) == sorted([*files, "SHA256SUMS"])
        for name in kit.namelist():
            assert kit.read(name) == (OUT / name).read_bytes()
        sums = "".join(f"{sha256(kit.read(name)).hexdigest()}  {name}\n" for name in files)
        assert kit.read("SHA256SUMS").decode() == sums
        assert kit.read("OFL.txt") == (HERE / "OFL.txt").read_bytes()
        assert kit.read("README.md") == (HERE / "README.md").read_bytes()
        manifest = json.loads(kit.read("manifest.json"))
    assert (manifest["family"], manifest["version"], manifest["license"]) == ("Opus", "1.000", "OFL-1.1")
    assert [(row["style"], row["weight"], row["italic"]) for row in manifest["styles"]] == list(STYLES)
    for row in manifest["styles"]:
        assert row["css"] == {"font-weight": row["weight"], "font-style": "italic" if row["italic"] else "normal"}
        assert (row["ttf"], row["woff2"]) == (f"Opus-{row['style']}.ttf", f"Opus-{row['style']}.woff2")
    digest = sha256((OUT / "Opus.zip").read_bytes()).hexdigest()
    assert (OUT / "Opus.zip.sha256").read_text() == f"{digest}  Opus.zip\n"

    source = tmp_path / "opus"
    source.mkdir()
    for name in SOURCES:
        shutil.copyfile(HERE / name, source / name)
    assert sorted(p.name for p in HERE.glob("*.py") if p.name != "test_opus.py") == sorted(
        n for n in SOURCES if n.endswith(".py"))
    subprocess.run([sys.executable, "opus/build.py"], cwd=tmp_path, check=True, capture_output=True)
    assert (tmp_path / "dist/opus/Opus.zip").read_bytes() == (OUT / "Opus.zip").read_bytes()


@pytest.mark.parametrize("file", FONTS, ids=lambda f: f.name)
def test_integrity_and_names(file, tmp_path):
    style, weight, italic = next(row for row in STYLES if row[0] == file.stem.split("-")[1])
    legacy = "Opus" + {300: " Light", 500: " Medium"}.get(weight, "")
    subfamily = style.replace("Italic", " Italic").strip()
    link = {(False, False): "Regular", (True, False): "Bold", (False, True): "Italic",
            (True, True): "Bold Italic"}[weight == 700, italic]
    clean = tmp_path / "sanitized.ttf"
    ots.sanitize(str(file), str(clean), check=True)
    with TTFont(clean) as font:
        name = font["name"].getDebugName
        assert name(0) == (HERE / "OFL.txt").read_text().splitlines()[0]
        assert (name(1), name(2), name(4), name(6)) == (legacy, link, f"Opus {subfamily}", f"OpusAgenTTF-{style}")
        assert (name(3), name(5)) == (f"1.000;NTHC;OpusAgenTTF-{style}", "Version 1.000")
        assert (name(16), name(17)) == ("Opus", subfamily)
        assert "SIL Open Font License" in name(13) and name(14) == "https://openfontlicense.org/"
        assert round(font["head"].fontRevision, 3) == 1.0
        assert font["head"].macStyle == (weight == 700) + 2 * italic
        os2 = font["OS/2"]
        assert os2.fsType == 0 and os2.usWeightClass == weight and os2.usWidthClass == 5
        assert os2.fsSelection == {"Regular": 0xC0, "Italic": 0x81, "Bold": 0xA0, "Bold Italic": 0xA1}[link]
        assert os2.ulCodePageRange1 & 1 and os2.ulCodePageRange1 & 2
        assert os2.usWinAscent >= font["head"].yMax and os2.usWinDescent >= -font["head"].yMin
        assert (os2.sxHeight, os2.sCapHeight) == (500, 690)
        angle = 9 if italic else 0
        assert font["post"].italicAngle == -angle
        assert font["hhea"].caretSlopeRun == round(tan(radians(angle)) * font["hhea"].caretSlopeRise)
        assert font["hmtx"]["M"][0] > font["hmtx"]["i"][0]


def test_vertical_metrics_match_across_styles():
    rows = set()
    for ttf in DESKTOP:
        with TTFont(ttf) as font:
            os2, hhea = font["OS/2"], font["hhea"]
            rows.add((hhea.ascent, hhea.descent, hhea.lineGap, os2.sTypoAscender, os2.sTypoDescender,
                      os2.sTypoLineGap, os2.usWinAscent, os2.usWinDescent, font["head"].unitsPerEm))
    assert len(rows) == 1
    ascent, descent, gap, *_ = rows.pop()
    assert gap == 0 and 1.15 <= (ascent - descent) / 1000 <= 1.3


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_webfont_preserves_desktop_outlines_metrics_and_layout(ttf):
    with TTFont(ttf) as desktop, TTFont(ttf.with_suffix(".woff2")) as web:
        assert web.flavor == "woff2" and desktop.flavor is None
        assert set(web.keys()) == set(desktop.keys())
        for tag in desktop.reader.keys():
            if tag != "head":
                assert web.getTableData(tag) == desktop.getTableData(tag), tag
        stat = desktop["STAT"].table
        assert [a.AxisTag for a in stat.DesignAxisRecord.Axis] == ["wght", "ital"]
        weight, italic = stat.AxisValueArray.AxisValue
        assert weight.Value == desktop["OS/2"].usWeightClass
        assert italic.Value == int(desktop["post"].italicAngle < 0)
        if not italic.Value:
            assert italic.Flags == 2 and italic.LinkedValue == 1
        if weight.Value == 400:
            assert weight.Flags == 2 and weight.LinkedValue == 700
    assert ttf.with_suffix(".woff2").stat().st_size < 32_000


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_repertoire_and_shaping(ttf):
    with TTFont(ttf) as font, TTFont(DESKTOP[2]) as regular:
        cmap = font.getBestCmap()
        western = bytes(range(32, 256)).decode("cp1252", errors="ignore")
        central = bytes(range(32, 256)).decode("cp1250", errors="ignore")
        required = set(western + central + SAMPLE + "←↑→↓−") - {"\x7f", "\xad"}
        assert required <= set(map(chr, cmap))
        assert len(cmap) == len(set(cmap.values())) == 322
        assert cmap == regular.getBestCmap()
        assert font.getGlyphOrder()[0] == ".notdef" and "GSUB" not in font
        native = freetype.Face(str(ttf))
        assert native.postscript_name == f"OpusAgenTTF-{ttf.stem.split('-')[1]}".encode()
        native.set_pixel_sizes(0, 42)
        hb_font = hb.Font(hb.Face(ttf.read_bytes()))
        for cp, name in cmap.items():
            char = chr(cp)
            if char.isspace():
                continue
            native.load_char(char, freetype.FT_LOAD_RENDER)
            assert any(native.glyph.bitmap.buffer), name
            assert shape(hb_font, char) == [(font.getGlyphID(name), font["hmtx"][name][0])], char
        assert shape(hb_font, SAMPLE) == shape(hb_font, unicodedata.normalize("NFD", SAMPLE))
        assert all(gid for gid, _ in shape(hb_font, SAMPLE))


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_outlines_stay_in_their_box_and_have_no_slivers(ttf):
    """Ink within [0, advance] keeps a style change (where kerning stops) from colliding."""
    with TTFont(ttf) as tt:
        for char, (ink, advance) in outlines(ttf).items():
            if char.isspace():
                assert not list(ink.contours)
                continue
            glyph = tt["glyf"][tt.getBestCmap()[ord(char)]]
            assert 0 <= glyph.xMin < glyph.xMax <= advance, char
            assert all(abs(part.area) > 1500 for part in ink.contours), char
            assert -300 < glyph.yMin and glyph.yMax < 1000, char


@pytest.mark.parametrize("family", [ROMAN, ITALIC], ids=["roman", "italic"])
def test_weights_progress_with_the_same_construction(family):
    """Every glyph gains ink from Light to Bold and keeps its counters (same contour count)."""
    drawn = [outlines(ttf) for ttf in family]
    for char in drawn[0]:
        if char.isspace():
            continue
        areas = [abs(sum(c.area if c.clockwise else -c.area for c in d[char][0].contours)) for d in drawn]
        counts = {len(list(d[char][0].contours)) for d in drawn}
        assert areas == sorted(areas) and len(set(areas)) == 4, char
        assert len(counts) == 1, (char, counts)
    for char in "Oo":
        assert len(list(drawn[0][char][0].contours)) == 2


def test_light_is_airy_but_visible():
    """H stems in a one-unit strip under the bar: Light keeps about four fifths of Regular."""
    strip = pathops.Path()
    strip.moveTo(0, 200)
    strip.lineTo(2000, 200)
    strip.lineTo(2000, 201)
    strip.lineTo(0, 201)
    strip.close()

    def stem(ttf):
        ink = outlines(ttf)["H"][0]
        return pathops.op(ink, strip, pathops.PathOp.INTERSECTION).area / 2

    for faces in (ROMAN, ITALIC):
        light, regular, medium, bold = map(stem, faces)
        assert light < regular < medium < bold
        assert light >= 62 and 0.74 < light / regular < 0.9 and bold / regular > 1.45


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_spacing_in_a_shaper(ttf):
    font = hb.Font(hb.Face(ttf.read_bytes()))

    def adjustment(pair):
        return shape(font, pair)[0][1] - shape(font, pair, kern=False)[0][1]

    assert adjustment("AV") == adjustment("ÁV") < 0 and adjustment("VA") < 0
    assert adjustment("To") <= adjustment("Tô") and adjustment("To") < 0
    assert adjustment("HH") == adjustment("oo") == 0
    assert adjustment("qj") > -120
    if ttf in ITALIC:
        assert adjustment("of") < -100 and adjustment("nj") < -100
    else:
        assert adjustment("nn") == 0


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_native_reading_sizes(ttf):
    face = freetype.Face(str(ttf))
    for size in range(11, 19):
        face.set_pixel_sizes(0, size)
        for cp, _ in face.get_chars():
            face.load_char(cp, freetype.FT_LOAD_RENDER)
            if not chr(cp).isspace():
                assert any(face.glyph.bitmap.buffer), (chr(cp), size)
        for group in ("0Oo", "1Il|", ".,:;", "()[]{}", "vw", "rn", "ij", "ce", "ao", "hb", "nu"):
            prints = set()
            for char in group:
                face.load_char(char, freetype.FT_LOAD_RENDER)
                prints.add(bytes(face.glyph.bitmap.buffer))
            assert len(prints) == len(group), (group, size)


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_pair_clearance(ttf):
    """Every pair, kerned, keeps CLEARANCE units of white between the two letters."""
    font = hb.Font(hb.Face(ttf.read_bytes()))
    ink = {char: path for char, (path, _) in outlines(ttf).items() if not char.isspace()}
    for left, outline in ink.items():
        edge = outline.transform()
        edge.stroke(2 * CLEARANCE, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 5)
        edge.convertConicsToQuads(.1)
        margin = pathops.op(outline, edge, pathops.PathOp.UNION)
        run = "".join(left + right + " " for right in ink)
        advances = shape(font, run)[::3]
        for (right, other), (_, advance) in zip(ink.items(), advances, strict=True):
            if advance + other.bounds[0] < margin.bounds[2]:
                placed = other.transform(translateX=advance)
                assert pathops.op(margin, placed, pathops.PathOp.INTERSECTION).area == 0, left + right
