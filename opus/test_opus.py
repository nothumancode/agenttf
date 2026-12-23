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
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from face import Face, repertoire
from outline import Shape, bearing, contours, length, wrap

OUT = HERE.parent / "dist" / "opus"
VERSION = "2.000"
STYLES = (
    ("Light", 300, False), ("LightItalic", 300, True), ("Regular", 400, False), ("Italic", 400, True),
    ("Medium", 500, False), ("MediumItalic", 500, True), ("Bold", 700, False), ("BoldItalic", 700, True),
)
# family, file prefix, PostScript family, role, (x-height, cap height)
FAMILIES = (
    ("Opus", "Opus", "OpusAgenTTF", "display", (500, 690)),
    ("Opus Mono", "OpusMono", "OpusMonoAgenTTF", "mono", (530, 690)),
    ("Opus Sans", "OpusSans", "OpusSansAgenTTF", "sans", (530, 700)),
    ("Opus Serif", "OpusSerif", "OpusSerifAgenTTF", "serif", (495, 680)),
)
SPEC = {prefix: (family, ps, role, heights) for family, prefix, ps, role, heights in FAMILIES}
BY_FAMILY = {prefix: [OUT / f"{prefix}-{style}.ttf" for style, _, _ in STYLES] for _, prefix, *_ in FAMILIES}
DESKTOP = [ttf for files in BY_FAMILY.values() for ttf in files]
FONTS = [file for ttf in DESKTOP for file in (ttf, ttf.with_suffix(".woff2"))]
MONO = BY_FAMILY["OpusMono"]
PROPORTIONAL = [ttf for ttf in DESKTOP if ttf not in MONO]
SOURCES = ("build.py", "capitals.py", "cells.py", "cursive.py", "face.py", "figures.py", "fit.py", "kern.py",
           "letters.py", "lower.py", "marks.py", "outline.py", "parts.py", "signs.py", "styles.py", "voice.py",
           "OFL.txt", "README.md")
CLEARANCE = 20
CELL = 600
TOP, BOTTOM = 982, -277
BOXES = range(0x2500, 0x25A0)
SAMPLE = "OPUS Opus agenTTF São João, Órbita — opções, ação; Ærøskøbing, Œuvre, naïve, Ðakovo, Łódź, Žluťoučký kůň"
TURKISH = "Iğdır, İstanbul, Şişli, Çağrı, ılık, Öğün"
SLANT = 8


def prefix_of(file):
    return file.stem.split("-")[0]


def style_of(file):
    return next(row for row in STYLES if row[0] == file.stem.split("-")[1])


def shape(font, text, kern=True):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": kern})
    return [(info.codepoint, pos.x_advance)
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


def outlines(ttf, boxes=False):
    with TTFont(ttf) as tt:
        glyphs = tt.getGlyphSet()
        out = {}
        for cp, name in tt.getBestCmap().items():
            if cp in BOXES and not boxes:
                continue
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
    assert (manifest["family"], manifest["version"], manifest["license"]) == ("Opus", VERSION, "OFL-1.1")
    assert [(row["family"], row["prefix"], row["postscript"], row["role"]) for row in manifest["families"]] == [
        (family, prefix, ps, role) for family, prefix, ps, role, _ in FAMILIES]
    assert [row["fixed_pitch"] for row in manifest["families"]] == [False, True, False, False]
    assert manifest["characters"] == 322
    assert [(row["family"], row["style"], row["weight"], row["italic"]) for row in manifest["styles"]] == [
        (family, *row) for family, *_ in FAMILIES for row in STYLES]
    for row in manifest["styles"]:
        prefix = next(p for f, p, *_ in FAMILIES if f == row["family"])
        assert row["css"] == {"font-weight": row["weight"], "font-style": "italic" if row["italic"] else "normal"}
        assert (row["ttf"], row["woff2"]) == (f"{prefix}-{row['style']}.ttf", f"{prefix}-{row['style']}.woff2")
        assert row["postscript"] == f"{SPEC[prefix][1]}-{row['style']}"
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
    family, ps, role, heights = SPEC[prefix_of(file)]
    style, weight, italic = style_of(file)
    legacy = family + {300: " Light", 500: " Medium"}.get(weight, "")
    subfamily = style.replace("Italic", " Italic").strip()
    link = {(False, False): "Regular", (True, False): "Bold", (False, True): "Italic",
            (True, True): "Bold Italic"}[weight == 700, italic]
    clean = tmp_path / "sanitized.ttf"
    ots.sanitize(str(file), str(clean), check=True)
    with TTFont(clean) as font:
        name = font["name"].getDebugName
        assert name(0) == (HERE / "OFL.txt").read_text().splitlines()[0]
        assert (name(1), name(2), name(4), name(6)) == (legacy, link, f"{family} {subfamily}", f"{ps}-{style}")
        assert (name(3), name(5)) == (f"{VERSION};NTHC;{ps}-{style}", f"Version {VERSION}")
        assert (name(16), name(17)) == (family, subfamily)
        assert "SIL Open Font License" in name(13) and name(14) == "https://openfontlicense.org/"
        assert round(font["head"].fontRevision, 3) == float(VERSION)
        assert font["head"].macStyle == (weight == 700) + 2 * italic
        os2 = font["OS/2"]
        assert os2.fsType == 0 and os2.usWeightClass == weight and os2.usWidthClass == 5
        assert os2.fsSelection == {"Regular": 0xC0, "Italic": 0x81, "Bold": 0xA0, "Bold Italic": 0xA1}[link]
        assert os2.ulCodePageRange1 & 1 and os2.ulCodePageRange1 & 2
        assert os2.usWinAscent >= font["head"].yMax and os2.usWinDescent >= -font["head"].yMin
        assert (os2.sxHeight, os2.sCapHeight) == heights
        angle = SLANT if italic else 0
        assert font["post"].italicAngle == -angle
        assert font["hhea"].caretSlopeRun == round(tan(radians(angle)) * font["hhea"].caretSlopeRise)
        assert font["post"].isFixedPitch == (role == "mono")
        if role != "mono":
            assert font["hmtx"]["M"][0] > font["hmtx"]["i"][0]


def test_postscript_names_are_unique_and_never_bare_opus():
    seen = set()
    for ttf in DESKTOP:
        with TTFont(ttf) as font:
            ps = font["name"].getDebugName(6)
            ids = {font["name"].getDebugName(3), ps}
        assert ps.split("-")[0].endswith("AgenTTF") and ps not in seen
        seen.add(ps)
        assert all("Opus-" not in value for value in ids)
    assert len(seen) == 32


def test_vertical_metrics_match_across_every_family_and_style():
    rows = set()
    for ttf in DESKTOP:
        with TTFont(ttf) as font:
            os2, hhea = font["OS/2"], font["hhea"]
            rows.add((hhea.ascent, hhea.descent, hhea.lineGap, os2.sTypoAscender, os2.sTypoDescender,
                      os2.sTypoLineGap, os2.usWinAscent, os2.usWinDescent, font["head"].unitsPerEm))
    assert rows == {(TOP, BOTTOM, 0, TOP, BOTTOM, 0, TOP, -BOTTOM, 1000)}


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
    assert ttf.with_suffix(".woff2").stat().st_size < 40_000


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_repertoire_and_shaping(ttf):
    with TTFont(ttf) as font, TTFont(BY_FAMILY[prefix_of(ttf)][2]) as regular, TTFont(BY_FAMILY["Opus"][2]) as opus:
        cmap = font.getBestCmap()
        western = bytes(range(32, 256)).decode("cp1252", errors="ignore")
        central = bytes(range(32, 256)).decode("cp1250", errors="ignore")
        required = set(western + central + SAMPLE + TURKISH + "←↑→↓−") - {"\x7f", "\xad"}
        assert required <= set(map(chr, cmap))
        text = {cp: name for cp, name in cmap.items() if cp not in BOXES}
        assert set(text) == set(opus.getBestCmap()) and len(text) == len(set(text.values())) == 322
        assert set(cmap) - set(text) == (set(BOXES) if ttf in MONO else set())
        assert cmap == regular.getBestCmap()
        assert font.getGlyphOrder()[0] == ".notdef" and "GSUB" not in font
        native = freetype.Face(str(ttf))
        assert native.postscript_name == f"{SPEC[prefix_of(ttf)][1]}-{style_of(ttf)[0]}".encode()
        native.set_pixel_sizes(0, 42)
        hb_font = hb.Font(hb.Face(ttf.read_bytes()))
        for cp, name in cmap.items():
            char = chr(cp)
            if char.isspace():
                continue
            native.load_char(char, freetype.FT_LOAD_RENDER)
            assert any(native.glyph.bitmap.buffer), name
            assert shape(hb_font, char) == [(font.getGlyphID(name), font["hmtx"][name][0])], char
        for sample in (SAMPLE, TURKISH):
            assert shape(hb_font, sample) == shape(hb_font, unicodedata.normalize("NFD", sample))
            assert all(gid for gid, _ in shape(hb_font, sample))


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
            assert BOTTOM <= glyph.yMin and glyph.yMax <= TOP, char


def turns(sides):
    """Each corner of a contour: where it is and how far the outline turns there, in degrees."""
    def leaving(side):
        return next(p for p in side[1:] if p != side[0])

    def arriving(side):
        return next(p for p in side[-2::-1] if p != side[-1])

    for before, after in zip(sides[-1:] + sides, sides):
        yield after[0], abs(wrap(bearing(after[0], leaving(after)) - bearing(arriving(before), before[-1])))


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_outlines_are_drawn_without_debris(ttf):
    """No crumbs, nicks or spikes where strokes join, in any letter, figure or sign of any cut.

    Measured on the drawing itself: a side is at least 3 units long, a contour encloses real ink or
    a real hole, and the outline either runs smoothly through a point or turns a corner there. A turn
    of a few degrees is neither: it is a kink left by two curves that miss each other."""
    kind = {"display": "opus"}.get(SPEC[prefix_of(ttf)][2], SPEC[prefix_of(ttf)][2])
    _, weight, italic = style_of(ttf)
    found = []
    for char, (_, ink) in Face(kind, weight, italic).draw(repertoire()).items():
        if not ink:
            continue
        for sides in contours(ink):
            box = [p for side in sides for p in side]
            wide, high = (max(p[i] for p in box) - min(p[i] for p in box) for i in (0, 1))
            if min(wide, high) < 20:
                found.append((char, "sliver", box[0]))
            found += [(char, "crumb", side[0]) for side in sides if length(side) < 2.9]
            found += [(char, f"{turn:.0f} degrees", at) for at, turn in turns(sides) if 4 < turn < 11 or turn > 172]
    assert not found


class Points(BasePen):
    """Every point on each contour's curve, implied ones included, so every extreme is there."""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.rings = []

    def _moveTo(self, p):
        self.rings.append([p])

    def _lineTo(self, p):
        self.rings[-1].append(p)

    def _qCurveToOne(self, _, p):
        self.rings[-1].append(p)


def lean(points):
    """How far left of its lowest point a contour's highest point lies, for its height."""
    high, low = max(points, key=lambda p: p[1]), min(points, key=lambda p: p[1])
    return (low[0] - high[0]) / (high[1] - low[1])


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_every_cut_carries_the_turned_hole(ttf):
    """The idea of the family: a steady outside round a hole that turns to the left, in every cut."""
    plain = prefix_of(ttf) in ("OpusMono", "OpusSans")
    with TTFont(ttf) as font:
        glyphs = font.getGlyphSet()
        for char in "oO":
            pen = Points(glyphs)
            glyphs[char].draw(pen)
            outside, hole = sorted(pen.rings, key=min)
            assert lean(hole) - lean(outside) > (.08 if plain else .2), char


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_turned_letters_land_on_themselves(ttf):
    """s, S and z, and in Opus and Opus Serif the italic x, are their own shape turned half round."""
    drawn = outlines(ttf)
    cursive = style_of(ttf)[2] and prefix_of(ttf) in ("Opus", "OpusSerif")
    for char in "sSz" + "x" * cursive:
        ink = Shape(drawn[char][0])
        l, b, r, t = ink.bounds
        other = ink.turn((l + r) / 2, (b + t) / 2)
        assert ((ink - other).area + (other - ink).area) / ink.area < .02, char


@pytest.mark.parametrize("ttf", DESKTOP, ids=lambda f: f.stem)
def test_k_cannot_be_read_as_h(ttf):
    """The right side of k comes in to a waist between arm and leg, well inside that of h."""
    drawn = outlines(ttf)
    upright = -tan(radians(SLANT)) if style_of(ttf)[2] else 0
    top = drawn["x"][0].bounds[3]
    waist = {}
    for char in "kh":
        ink = Shape(drawn[char][0]).slant(upright)
        l, _, r, _ = ink.bounds
        waist[char] = min((ink.span(top * y / 100 - 1, top * y / 100 + 1)[1] - l) / (r - l) for y in range(40, 91, 2))
    assert waist["k"] < waist["h"] - .08, waist


@pytest.mark.parametrize("family", [files[i::2] for files in BY_FAMILY.values() for i in (0, 1)],
                         ids=[f"{p}-{s}" for p in BY_FAMILY for s in ("roman", "italic")])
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


@pytest.mark.parametrize("prefix", list(BY_FAMILY))
def test_light_is_airy_but_visible(prefix):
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

    files = BY_FAMILY[prefix]
    for faces in (files[0::2], files[1::2]):
        light, regular, medium, bold = map(stem, faces)
        assert light < regular < medium < bold
        assert light >= 62 and 0.74 < light / regular < 0.9 and bold / regular > 1.45


@pytest.mark.parametrize("ttf", PROPORTIONAL, ids=lambda f: f.stem)
def test_spacing_in_a_shaper(ttf):
    font = hb.Font(hb.Face(ttf.read_bytes()))

    def adjustment(pair):
        return shape(font, pair)[0][1] - shape(font, pair, kern=False)[0][1]

    assert adjustment("AV") == adjustment("ÁV") < 0 and adjustment("VA") < 0
    assert adjustment("To") <= adjustment("Tô") and adjustment("To") < 0
    assert adjustment("HH") == adjustment("oo") == 0
    assert len({shape(font, sign)[0][1] for sign in "+−=±×÷<>¬~"}) == 1
    assert adjustment("qj") > -120
    if prefix_of(ttf) == "Opus":
        if style_of(ttf)[2]:
            assert adjustment("of") < -100 and adjustment("nj") < -100
        else:
            assert adjustment("nn") == 0
    else:
        assert adjustment("nn") == adjustment("ll") == adjustment("mn") == 0
    if prefix_of(ttf) == "OpusSans":
        figures = "0123456789"
        assert len({shape(font, figure)[0][1] for figure in figures}) == 1
        with TTFont(ttf) as tt:
            others = [chr(cp) for cp in tt.getBestCmap() if not chr(cp).isspace()]
        assert all(adjustment(a + b) == adjustment(b + a) == 0 for a in figures for b in others)


@pytest.mark.parametrize("ttf", MONO, ids=lambda f: f.stem)
def test_mono_keeps_one_cell(ttf):
    """Every glyph, space and .notdef included, is one 600-unit cell, unkerned, with its ink inside."""
    with TTFont(ttf) as font:
        assert {advance for advance, _ in font["hmtx"].metrics.values()} == {CELL}
        assert font["hhea"].advanceWidthMax == CELL and font["OS/2"].xAvgCharWidth == CELL
        assert font["OS/2"].panose.bProportion == 9 and font["post"].isFixedPitch == 1
        assert not {"GPOS", "GSUB", "kern"} & set(font.keys())
        for name in font.getGlyphOrder():
            glyph = font["glyf"][name]
            if glyph.numberOfContours:
                assert 0 <= glyph.xMin and glyph.xMax <= CELL, name
    font = hb.Font(hb.Face(ttf.read_bytes()))
    assert {advance for _, advance in shape(font, SAMPLE + " {[(0O1lI|rn m)]} <=> -> != ~=")} == {CELL}


@pytest.mark.parametrize("ttf", MONO, ids=lambda f: f.stem)
def test_mono_cells_join_into_continuous_rails(ttf):
    """Box and block glyphs reach the cell edges, and hinted they tile without seams."""
    with TTFont(ttf) as font:
        cmap = font.getBestCmap()
        for cp in BOXES:
            glyph = font["glyf"][cmap[cp]]
            for x, y in glyph.coordinates:
                assert (abs(x) > 3 or x == 0) and (abs(x - CELL) > 3 or x == CELL), (hex(cp), x)
                assert (abs(y - TOP) > 3 or y == TOP) and (abs(y - BOTTOM) > 3 or y == BOTTOM), (hex(cp), y)
        for cp, edges in ((0x2500, "lr"), (0x2502, "tb"), (0x253C, "lrtb"), (0x2550, "lr"), (0x2551, "tb"),
                          (0x2588, "lrtb"), (0x2580, "lrt"), (0x2584, "lrb"), (0x258C, "ltb"), (0x2590, "rtb")):
            glyph = font["glyf"][cmap[cp]]
            reach = {"l": glyph.xMin == 0, "r": glyph.xMax == CELL, "t": glyph.yMax == TOP, "b": glyph.yMin == BOTTOM}
            assert all(reach[edge] for edge in edges), (hex(cp), reach)
    face = freetype.Face(str(ttf))
    for size in range(11, 25):
        face.set_pixel_sizes(0, size)
        ascent, descent = face.size.ascender >> 6, -(face.size.descender >> 6)
        for mode in (freetype.FT_LOAD_TARGET_NORMAL, freetype.FT_LOAD_TARGET_MONO):
            for char in "█─═━▀▄│║┃▌▐":
                face.load_char(char, freetype.FT_LOAD_RENDER | mode)
                glyph, bitmap = face.glyph, face.glyph.bitmap
                cell = glyph.advance.x >> 6
                if mode == freetype.FT_LOAD_TARGET_MONO:
                    rows = [bytes(bitmap.buffer[r * bitmap.pitch:(r + 1) * bitmap.pitch]) for r in range(bitmap.rows)]
                    ink = [[bool(row[c // 8] & (0x80 >> c % 8)) * 255 for c in range(bitmap.width)] for row in rows]
                else:
                    ink = [bitmap.buffer[r * bitmap.pitch:r * bitmap.pitch + bitmap.width] for r in range(bitmap.rows)]
                if char in "█─═━▀▄":
                    assert (glyph.bitmap_left, bitmap.width) == (0, cell), (char, size, mode)
                    assert all(row[0] == row[cell // 2] == row[-1] for row in ink), (char, size, mode)
                if char in "█│║┃▌▐":
                    assert (glyph.bitmap_top, bitmap.rows) == (ascent, ascent + descent), (char, size, mode)
                    assert [max(row) for row in ink] == [max(ink[bitmap.rows // 2])] * bitmap.rows, (char, size, mode)


RAIL = {"LIGHT": "─│", "SINGLE": "─│", "HEAVY": "━┃", "DOUBLE": "═║"}
JOINS = ("┌┐└┘├┤┬┴┼╭╮╯╰┏┓┗┛┣┫┳┻╋╔╗╚╝╠╣╦╩╬╒╓╕╖╘╙╛╜╞╟╡╢╤╥╧╨╪╫┍┎┑┒┕┖┙┚┝┞┟┠┡┢┥┦┧┨┩┪┭┮┯┰┱┲┵┶┷┸┹┺┽┾┿"
         "╀╁╂╃╄╅╆╇╈╉╊")


def arms(char):
    """Which cell edges a box glyph's arms reach, and the rail style of each."""
    words = unicodedata.name(char).replace("BOX DRAWINGS ", "").replace("ARC ", "").split(" AND ")
    edges = {"LEFT": "l", "RIGHT": "r", "UP": "t", "DOWN": "b", "HORIZONTAL": "lr", "VERTICAL": "tb"}
    out, style = {}, None
    for part in words:
        style = next((w for w in part.split() if w in RAIL), style)
        for word in part.split():
            for edge in edges.get(word, ""):
                out[edge] = style
    return {edge: (style or "LIGHT") for edge, style in out.items()}


@pytest.mark.parametrize("ttf", MONO, ids=lambda f: f.stem)
def test_mono_junctions_meet_their_rails(ttf):
    """Hinted, every junction's arm lands on the same pixels as the plain rule it continues."""
    face = freetype.Face(str(ttf))
    for size in range(11, 21):
        face.set_pixel_sizes(0, size)
        ascent, height = face.size.ascender >> 6, (face.size.ascender - face.size.descender) >> 6
        for mode, slack in ((freetype.FT_LOAD_TARGET_NORMAL, 8), (freetype.FT_LOAD_TARGET_MONO, 0)):
            def cell(char):
                face.load_char(char, freetype.FT_LOAD_RENDER | mode)
                glyph, bitmap = face.glyph, face.glyph.bitmap
                grid = [[0] * (glyph.advance.x >> 6) for _ in range(height)]
                for r in range(bitmap.rows):
                    for c in range(bitmap.width):
                        if mode == freetype.FT_LOAD_TARGET_MONO:
                            value = 255 * bool(bitmap.buffer[r * bitmap.pitch + c // 8] & (0x80 >> c % 8))
                        else:
                            value = bitmap.buffer[r * bitmap.pitch + c]
                        grid[ascent - glyph.bitmap_top + r][glyph.bitmap_left + c] = value
                return grid

            def edge(grid, side):
                return {"l": [row[0] for row in grid], "r": [row[-1] for row in grid], "t": grid[0], "b": grid[-1]}[side]

            rails = {char: cell(char) for pair in RAIL.values() for char in pair}
            for char in JOINS:
                grid = cell(char)
                for side, style in arms(char).items():
                    rule = rails[RAIL[style][side in "tb"]]
                    pairs = zip(edge(grid, side), edge(rule, side), strict=True)
                    assert all(abs(a - b) <= slack for a, b in pairs), (char, side, size, mode)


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


@pytest.mark.parametrize("ttf", PROPORTIONAL, ids=lambda f: f.stem)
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
