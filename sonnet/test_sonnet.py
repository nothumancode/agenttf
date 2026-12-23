"""Black-box checks on the shipped collection. Run after `python sonnet/build.py`."""

import json
import shutil
import subprocess
import sys
import unicodedata
from hashlib import sha256
from math import atan2, degrees, radians, tan
from pathlib import Path
from zipfile import ZipFile

import freetype as ft
import ots
import pathops
import pytest
import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "sonnet"
FAMILIES = ("Sonnet", "Sonnet Mono", "Sonnet Sans", "Sonnet Serif")
# x-height, cap height and italic angle of each family
PROFILES = dict(zip(FAMILIES, [(500, 700, 10), (528, 700, 9), (522, 704, 9), (474, 682, 11)], strict=True))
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
SAMPLE = "Sonnet · À luz de São João: ação. Ærøskøbing ß Œuvre Łódź Žluťoučký kůň, Ķīšiņeva İğne Ŵyl Șț."


def desktop(family, style):
    return OUT / f"{family.replace(' ', '')}-{style}.ttf"


TTFS = [desktop(family, style) for family, style, _, _ in MATRIX]
MONO = [file for file in TTFS if file.name.startswith("SonnetMono-")]
PROPORTIONAL = [file for file in TTFS if file not in MONO]


def shape(font, text, kern=True):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": kern})
    return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True)]


def quadratics(glyphs, name):
    """Contours as lists of line and quadratic segments, components resolved."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    out, segments, current, start = [], [], 0j, 0j
    for op, points in pen.value:
        points = [complex(*p) for p in points]
        if op == "moveTo":
            current, start, segments = points[0], points[0], []
        elif op == "lineTo":
            segments.append((current, points[0]))
            current = points[0]
        elif op == "qCurveTo":
            for i, control in enumerate(points[:-1]):
                end = points[-1] if i == len(points) - 2 else (control + points[i + 1]) / 2
                segments.append((current, control, end))
                current = end
        else:
            if abs(current - start) > 0.01:
                segments.append((current, start))
            out.append(segments)
    return out


def flat(segment, steps=8):
    if len(segment) == 2:
        return list(segment)
    a, c, b = segment
    return [a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t for t in (i / steps for i in range(steps + 1))]


def outlines(file):
    result = {}
    with TTFont(file) as font:
        glyphs = font.getGlyphSet()
        for cp, name in font.getBestCmap().items():
            if chr(cp) in BOXES or chr(cp).isspace():
                continue
            path = pathops.Path()
            glyphs[name].draw(path.getPen(glyphSet=glyphs))
            result[chr(cp)] = path
    return result


def test_public_kit_and_isolated_rebuild(tmp_path):
    fonts = [file.with_suffix(suffix).name for file in TTFS for suffix in (".ttf", ".woff2")]
    files = [*fonts, "OFL.txt", "README.md", "manifest.json"]
    kit = OUT / "Sonnet.zip"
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
    assert (m["family"], m["version"], m["license"], m["characters"]) == ("Sonnet", "1.000", "OFL-1.1", 330)
    assert [f["family"] for f in m["families"]] == list(FAMILIES)
    for row in m["families"]:
        mono = row["family"] == "Sonnet Mono"
        assert row["key"] == row["family"].lower().replace(" ", "-")
        assert row["fixed_pitch"] == mono and row.get("advance") == (600 if mono else None)
        assert row["characters"] == (490 if mono else 330)
        assert row["postscript"] == row["prefix"] + "AgenTTF" == row["family"].replace(" ", "") + "AgenTTF"
    for row, (family, style, weight, italic), file in zip(m["styles"], MATRIX, TTFS, strict=True):
        assert (row["family"], row["style"], row["weight"], row["italic"]) == (family, style, weight, italic)
        assert row["css"] == {"font-weight": weight, "font-style": "italic" if italic else "normal"}
        assert (row["ttf"], row["woff2"]) == (file.name, file.with_suffix(".woff2").name)
        assert row["postscript"] == family.replace(" ", "") + "AgenTTF-" + style
    assert (OUT / "Sonnet.zip.sha256").read_text() == f"{sha256(kit.read_bytes()).hexdigest()}  Sonnet.zip\n"
    source = tmp_path / "sonnet"
    for file in [*HERE.rglob("*.py"), HERE / "OFL.txt", HERE / "README.md"]:
        dest = source / file.relative_to(HERE)
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(file, dest)
    subprocess.run([sys.executable, "-I", "sonnet/build.py"], cwd=tmp_path, check=True)
    assert (tmp_path / "dist/sonnet/Sonnet.zip").read_bytes() == kit.read_bytes()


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
        required = REQUIRED | BOXES if file in MONO else REQUIRED
        cmap = font.getBestCmap()
        assert set(map(chr, cmap)) == required and len(set(cmap.values())) == len(required)
        for cp, name in cmap.items():
            g = font["glyf"][name]
            if chr(cp).isspace():
                assert not g.numberOfContours
                continue
            assert g.numberOfContours, chr(cp)
            assert -270 <= g.yMin < g.yMax <= 980, chr(cp)
            if file in MONO:
                assert 0 <= g.xMin < g.xMax <= 600, chr(cp)
        shaped = hb.Font(hb.Face(file.read_bytes()))
        assert shape(shaped, SAMPLE) == shape(shaped, unicodedata.normalize("NFD", SAMPLE))
        assert all(gid for gid, _ in shape(shaped, SAMPLE))
        if file in MONO:
            assert not {"GPOS", "GSUB", "kern"} & set(font.keys())
            assert font["post"].isFixedPitch == 1 and font["OS/2"].panose.bProportion == 9
            assert font["OS/2"].xAvgCharWidth == 600
            assert {adv for adv, _ in font["hmtx"].metrics.values()} == {600}
        else:
            assert "GPOS" in font and not font["post"].isFixedPitch
            for pair in ("AV", "VA", "ÁV", "To"):
                assert shape(shaped, pair)[0][1] < shape(shaped, pair, False)[0][1], pair
        if file.name.startswith("SonnetSans-"):
            assert len({font["hmtx"][cmap[ord(c)]][0] for c in "0123456789"}) == 1


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("italic", [False, True], ids=["upright", "italic"])
def test_weight_ladder(family, italic):
    drawings = [outlines(desktop(family, style)) for style, _, it in STYLES if it == italic]
    for char in drawings[0]:
        areas = [abs(d[char].area) for d in drawings]
        assert areas == sorted(set(areas)), (char, areas)
    ink = [sum(abs(d[c].area) for c in "SonnetmanhãOl1") for d in drawings]
    assert 0.6 < ink[0] / ink[1] < 0.9 and 1.2 < ink[3] / ink[1] < 1.75


def proper_crossing(a, b, c, d):
    def cross(u, v):
        return u.real * v.imag - u.imag * v.real

    d1, d2 = cross(b - a, c - a), cross(b - a, d - a)
    d3, d4 = cross(d - c, a - c), cross(d - c, b - c)
    return d1 * d2 < -1e-3 and d3 * d4 < -1e-3


def blemishes(contours):
    """Slivers, needle points and outlines that cross: the things that read as nicks."""
    lines = []
    for index, segments in enumerate(contours):
        points = [p for s in segments for p in flat(s)[:-1]]
        area = sum(a.real * b.imag - b.real * a.imag for a, b in zip(points, points[1:] + points[:1])) / 2
        if abs(area) < 700:
            yield "sliver", points[0]
        for first, second in zip(segments, segments[1:] + segments[:1]):
            u, v = first[-1] - first[-2], second[1] - second[0]
            if min(abs(u), abs(v)) > 1.5:
                turn = abs(degrees(atan2(u.real * v.imag - u.imag * v.real, u.real * v.real + u.imag * v.imag)))
                if turn > 168:
                    yield "needle", first[-1]
        count = len(points)
        lines += [(index, j, count, points[j], points[(j + 1) % count]) for j in range(count)]
    lines = [line for line in lines if abs(line[3] - line[4]) > 0.01]
    lines.sort(key=lambda s: min(s[3].real, s[4].real))
    for k, (i, j, n, a, b) in enumerate(lines):
        reach = max(a.real, b.real)
        for i2, j2, _, c, d in lines[k + 1 :]:
            if min(c.real, d.real) > reach:
                break
            if i == i2 and (abs(j - j2) <= 2 or abs(j - j2) >= n - 2):
                continue
            if proper_crossing(a, b, c, d):
                yield "crossing", a
                return


@pytest.mark.parametrize("file", TTFS, ids=lambda p: p.stem)
def test_every_glyph_is_one_clean_drawing(file):
    with TTFont(file) as font:
        glyphs = font.getGlyphSet()
        found = [
            (chr(cp), *problem)
            for cp, name in font.getBestCmap().items()
            if chr(cp) not in BOXES
            for problem in blemishes(quadratics(glyphs, name))
        ]
    assert not found, found[:12]


def runs(glyphs, name, y):
    """Widths of the ink along the horizontal line at height y, left to right."""
    xs = []
    for segments in quadratics(glyphs, name):
        for segment in segments:
            points = flat(segment, 24)
            for a, b in zip(points, points[1:]):
                if (a.imag > y) != (b.imag > y):
                    xs.append(a.real + (b.real - a.real) * (y - a.imag) / (b.imag - a.imag))
    xs.sort()
    return [b - a for a, b in zip(xs[::2], xs[1::2])]


@pytest.mark.parametrize("file", TTFS, ids=lambda p: p.stem)
def test_every_cut_reads_light_then_stressed(file):
    family = next(f for f, s, _, _ in MATRIX if desktop(f, s) == file)
    xh, cap, _ = PROFILES[family]
    with TTFont(file) as font:
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        level = xh * 0.36 + 0.5
        light, stressed = runs(glyphs, cmap[ord("n")], level)
        (lone,) = runs(glyphs, cmap[ord("l")], level)
        assert light < lone < stressed, (light, lone, stressed)
        for char, height in (("o", xh * 0.5 + 0.5), ("O", cap * 0.5 + 0.5), ("H", cap * 0.3 + 0.5)):
            left, *_, right = runs(glyphs, cmap[ord(char)], height)
            assert left < right, (char, left, right)


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("style", ["Regular", "Bold"])
def test_italic_lowercase_is_drawn_not_slanted(family, style):
    _, _, angle = PROFILES[family]
    upright = outlines(desktop(family, style))
    italic = outlines(desktop(family, "Italic" if style == "Regular" else "BoldItalic"))
    for char in "abdefhiklmnpqruvwy":
        a, b = upright[char], italic[char].transform(skewX=-tan(radians(angle)))
        ax0, _, ax1, _ = a.bounds
        bx0, _, bx1, _ = b.bounds
        scale = (ax1 - ax0) / (bx1 - bx0)
        b = b.transform(scaleX=scale, translateX=ax0 - bx0 * scale)
        difference = pathops.op(a, b, pathops.PathOp.XOR)
        assert abs(difference.area) > 0.09 * abs(a.area), (char, abs(difference.area) / abs(a.area))


@pytest.mark.parametrize("file", TTFS, ids=lambda p: p.stem)
def test_lookalikes_stay_apart_at_text_sizes(file):
    face = ft.Face(str(file))
    for px in range(12, 19):
        face.set_pixel_sizes(0, px)
        masks = {}
        for cp, _ in face.get_chars():
            if chr(cp).isspace():
                continue
            face.load_char(cp, ft.FT_LOAD_RENDER)
            bitmap = face.glyph.bitmap
            assert any(bitmap.buffer), (px, chr(cp))
            masks[chr(cp)] = (face.glyph.bitmap_left, face.glyph.bitmap_top, bitmap.width, bytes(bitmap.buffer))
        groups = ["0Oo", ".,:;", "()[]{}", "vw", "ij", "ce", "ao", "+-=~", "5S", "-–—"]
        if file in MONO:
            groups.append("1Il|")
        if file.name.startswith("SonnetSans-"):
            groups.append("1Il")
        for group in groups:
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
                value = 255 if buf[y * b.pitch + x // 8] & (128 >> (x % 8)) else 0
            else:
                value = buf[y * b.pitch + x]
            row[x + g.bitmap_left] = value
    edges = (bytes(r[0] for r in out), bytes(r[-1] for r in out), bytes(out[0]), bytes(out[-1]))
    return edges, out


@pytest.mark.parametrize("file", MONO, ids=lambda p: p.stem)
def test_terminal_cells_meet(file):
    face = ft.Face(str(file))
    rails = {"SINGLE": "─│", "LIGHT": "─│", "HEAVY": "━┃", "DOUBLE": "═║"}
    sides = {"LEFT": [0], "RIGHT": [1], "UP": [2], "DOWN": [3], "HORIZONTAL": [0, 1], "VERTICAL": [2, 3]}
    for px in range(11, 25):
        face.set_pixel_sizes(0, px)
        for mode in (ft.FT_LOAD_TARGET_NORMAL, ft.FT_LOAD_TARGET_MONO):
            _, filled = cell(face, "█", mode)
            assert all(min(row) == 255 for row in filled), px
            for a, b in ("▀▄", "▌▐"):
                _, p = cell(face, a, mode)
                _, q = cell(face, b, mode)
                assert all(x + y == 255 for r, s in zip(p, q) for x, y in zip(r, s)), (px, a)
            samples = {ch: cell(face, ch, mode)[0] for ch in "─│━┃═║"}
            for cp in range(0x2500, 0x2580):
                char = chr(cp)
                description = unicodedata.name(char)
                if "DIAGONAL" in description or "DASH" in description:
                    continue
                edges = cell(face, char, mode)[0]
                kind = "LIGHT"
                for clause in description.split(" AND "):
                    words = clause.split()
                    kind = next((w for w in words if w in rails), kind)
                    for word in words:
                        for side in sides.get(word, ()):
                            expected = samples[rails[kind][side >= 2]][side]
                            assert any(expected)
                            assert max(abs(x - y) for x, y in zip(edges[side], expected)) <= 8, (char, px, side)


def profile(contours, step=14):
    """Leftmost and rightmost ink in horizontal bands."""
    left, right = {}, {}
    for segments in contours:
        for segment in segments:
            points = flat(segment, 6)
            for a, b in zip(points, points[1:]):
                lo, hi = sorted((a.imag, b.imag))
                for k in range(int(lo // step), int(hi // step) + 1):
                    if hi - lo < 1e-9:
                        xs = (a.real, b.real)
                    else:
                        slope = (b.real - a.real) / (b.imag - a.imag)
                        xs = [a.real + slope * (y - a.imag) for y in (max(k * step, lo), min(k * step + step, hi))]
                    left[k] = min(left.get(k, 1e9), *xs)
                    right[k] = max(right.get(k, -1e9), *xs)
    return left, right


@pytest.mark.parametrize("file", PROPORTIONAL, ids=lambda p: p.stem)
def test_shaped_neighbours_never_touch(file):
    """Every pair of characters, shaped with HarfBuzz and compared band by band."""
    with TTFont(file) as glyf:
        glyphs = glyf.getGlyphSet()
        profiles = {
            chr(cp): profile(quadratics(glyphs, name))
            for cp, name in glyf.getBestCmap().items()
            if not chr(cp).isspace()
        }
    font = hb.Font(hb.Face(file.read_bytes()))
    chars = list(profiles)
    worst = []
    for first in chars:
        run = "".join(first + second + " " for second in chars)
        steps = shape(font, run)[::3]
        _, right = profiles[first]
        for second, (_, advance) in zip(chars, steps, strict=True):
            left, _ = profiles[second]
            gap = min((advance + left[k] - x for k, x in right.items() if k in left), default=None)
            if gap is not None and gap < 8:
                worst.append((round(gap), first + second))
    assert not worst, (len(worst), sorted(worst)[:20])
