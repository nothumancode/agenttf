"""Run after python blood/build.py. All drawing checks read the exported fonts."""

import json
import shutil
import subprocess
import sys
import unicodedata
from hashlib import sha256
from io import BytesIO
from math import radians, tan
from pathlib import Path
from zipfile import ZipFile

import freetype as ft
import ots
import pathops
import pytest
import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTCollection, TTFont

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "dist" / "blood"
PROFILES = {
    "Blood": (548, 746, 11),
    "Blood Mono": (530, 704, 8),
    "Blood Sans": (530, 716, 9),
    "Blood Serif": (486, 694, 11),
}
VERSIONS = {"Blood": "1.100", "Blood Mono": "1.000", "Blood Sans": "1.101", "Blood Serif": "1.000"}
STYLES = {
    "Light": (300, False),
    "LightItalic": (300, True),
    "Regular": (400, False),
    "Italic": (400, True),
    "Medium": (500, False),
    "MediumItalic": (500, True),
    "Bold": (700, False),
    "BoldItalic": (700, True),
}
CUTS = [(family, style) for family in PROFILES for style in STYLES]
TEXT = set(map(chr, range(0x100, 0x180)))
for codepage in ("cp1250", "cp1252", "cp1254", "cp1257"):
    TEXT.update(bytes(range(32, 256)).decode(codepage, errors="ignore"))
TEXT -= {"\xad", "\x7f"}
TEXT.update("ȘșȚț˚ẀẁẂẃẄẅỲỳ′″−ȷ∞≈≠≤≥ƑΛΠδωΜμλπΔΩẞ")
TEXT.update("←↑→↓↔↕↖↗↘↙↩↵⇐⇒⇔⇧⇥↦∅∑∏∫√∧∨∩∪∈∉⊕⊗≡≔⋅⟨⟩⌘✓✗●○■□▲▼◆◇")
CELLS = set(map(chr, range(0x2500, 0x25A0)))
SAMPLE = "0O1Il| rn m 8B fn interval(rate: u32) -> u32 { .Some(bpm) => 60_000 / bpm }"
ACCENTS = "Água, coração, Groẞ, Ångström, Ľúbiť, Łódź, Ģimene, saída, İzmir, Moș, Žluťoučký."


def file(family, style):
    return OUTPUT / f"{family.replace(' ', '')}-{style}.ttf"


def shape(font, text, kern=True):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": kern})
    return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True)]


def test_specimen_uses_the_released_bold_contours():
    site = HERE.parent / "site"
    actual = subprocess.check_output([sys.executable, site / "blood_outlines.py"])
    assert json.loads(actual) == json.loads((site / "blood-outlines.json").read_bytes())


def test_install_collection(tmp_path):
    """Resolve each index and check that the collection preserves the original TTF."""
    manifest = json.loads((OUTPUT / "manifest.json").read_bytes())["collection"]
    assert manifest["file"] == "Blood.ttc"
    faces = manifest["faces"]
    assert faces[0] == "Blood-Regular.ttf"
    assert sorted(faces) == sorted(file(*cut).name for cut in CUTS)
    path = OUTPUT / manifest["file"]
    data = path.read_bytes()
    ots.sanitize(str(path), str(tmp_path / "verified.ttc"), check=True)
    with TTCollection(path, lazy=True, recalcTimestamp=False, checkChecksums=2) as ttc:
        assert len(ttc) == len(CUTS)
        for i, (member, name) in enumerate(zip(ttc.fonts, faces, strict=True)):
            # Save before reading tables so only offsets and checksums are rebuilt.
            standalone = BytesIO()
            member.save(standalone)
            assert standalone.getvalue() == (OUTPUT / name).read_bytes()
            source = hb.Face(standalone.getvalue())
            face = hb.Face(data, i)
            assert face.get_name(6) == source.get_name(6)
            assert shape(hb.Font(face), SAMPLE) == shape(hb.Font(source), SAMPLE)
            installed = ft.Face(str(path), index=i)
            assert installed.num_faces == len(CUTS)
            assert installed.postscript_name.decode() == face.get_name(6)


def test_kit_and_isolated_rebuild(tmp_path):
    kit = OUTPUT / "Blood.zip"
    assert kit.with_suffix(".zip.sha256").read_text() == f"{sha256(kit.read_bytes()).hexdigest()}  Blood.zip\n"
    fonts = [file(*cut).with_suffix(ext).name for cut in CUTS for ext in (".ttf", ".woff2")]
    entries = ["Blood.ttc", "OFL.txt", "README.md", "manifest.json", *fonts]
    with ZipFile(kit) as z:
        assert sorted(z.namelist()) == sorted([*entries, "SHA256SUMS"])
        assert len({z.read(f) for f in fonts}) == 64
        for name in z.namelist():
            assert z.read(name) == (OUTPUT / name).read_bytes()
        assert z.read("SHA256SUMS").decode() == "".join(f"{sha256(z.read(f)).hexdigest()}  {f}\n" for f in entries)
        m = json.loads(z.read("manifest.json"))
    assert (m["family"], m["version"], m["license"], m["characters"]) == ("Blood", "1.101", "OFL-1.1", 424)
    assert {row["family"]: row["version"] for row in m["families"]} == VERSIONS
    assert [(f["family"], f["characters"]) for f in m["families"]] == [
        ("Blood", 424),
        ("Blood Mono", 584),
        ("Blood Sans", 424),
        ("Blood Serif", 424),
    ]
    for (family, style), row in zip(CUTS, m["styles"], strict=True):
        weight, italic = STYLES[style]
        assert (row["family"], row["style"], row["weight"], row["italic"]) == (family, style, weight, italic)
        assert row["css"] == {"font-style": "italic" if italic else "normal", "font-weight": weight}
        assert row["ttf"] == file(family, style).name
        assert row["woff2"] == file(family, style).with_suffix(".woff2").name
    source = tmp_path / "blood"
    source.mkdir()
    for name in [*HERE.glob("*.py"), HERE / "README.md", HERE / "OFL.txt"]:
        shutil.copyfile(name, source / name.name)
    subprocess.run([sys.executable, "blood/build.py"], cwd=tmp_path, check=True)
    assert (tmp_path / "dist/blood/Blood.zip").read_bytes() == kit.read_bytes()


@pytest.mark.parametrize("family,style", CUTS)
def test_exports_and_style_linking(family, style, tmp_path):
    weight, italic = STYLES[style]
    xheight, cap, angle = PROFILES[family]
    desktop = file(family, style)
    web = desktop.with_suffix(".woff2")
    for source in (desktop, web):
        ots.sanitize(str(source), str(tmp_path / "sanitized.ttf"), check=True)
    with TTFont(desktop) as f, TTFont(web) as w:
        assert not f.flavor and w.flavor == "woff2"
        assert f.keys() == w.keys()
        for table in f.reader.tables.keys() - {"head"}:
            assert f.getTableData(table) == w.getTableData(table), table
        name = f["name"].getDebugName
        assert name(0) == (HERE / "OFL.txt").read_text().splitlines()[0]
        label = style.replace("Italic", " Italic").strip()
        assert name(1) == family + {300: " Light", 500: " Medium"}.get(weight, "")
        assert name(2) == (label if weight == 700 else "Italic" if italic else "Regular")
        assert (name(4), name(16), name(17)) == (family + " " + label, family, label)
        assert name(6) == f"{family.replace(' ', '')}AgenTTF-{style}"
        version = VERSIONS[family]
        assert name(3) == f"{version};NTHC;" + name(6) and name(5) == "Version " + version
        assert f"{f['head'].fontRevision:.3f}" == version
        assert "SIL Open Font License" in name(13) and name(14) == "https://openfontlicense.org/"
        assert f["head"].macStyle == (weight == 700) + 2 * italic
        assert f["post"].italicAngle == -angle * italic
        os2, hh = f["OS/2"], f["hhea"]
        assert os2.fsType == 0 and os2.usWeightClass == weight and os2.ulCodePageRange1 == 147
        assert os2.fsSelection == {"Regular": 192, "Bold": 160, "Italic": 129, "Bold Italic": 161}[name(2)]
        assert (os2.sxHeight, os2.sCapHeight) == (xheight, cap)
        assert (hh.ascent, hh.descent, hh.lineGap) == (980, -270, 0)
        assert (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap) == (980, -270, 0)
        assert hh.caretSlopeRun == round(hh.caretSlopeRise * tan(radians(angle * italic)))
        axes = f["STAT"].table
        assert [a.AxisTag for a in axes.DesignAxisRecord.Axis] == ["wght", "ital"]
        assert [v.Value for v in axes.AxisValueArray.AxisValue] == [weight, int(italic)]


@pytest.mark.parametrize("family,style", CUTS)
def test_coverage_and_shaping(family, style):
    mono = family == "Blood Mono"
    path = file(family, style)
    with TTFont(path) as f:
        cmap = f.getBestCmap()
        assert set(map(chr, cmap)) == (TEXT | CELLS if mono else TEXT)
        assert len(set(cmap.values())) == len(cmap)
        for code, name in cmap.items():
            g = f["glyf"][name]
            if chr(code).isspace():
                assert g.numberOfContours == 0
                continue
            assert g.numberOfContours and -270 <= g.yMin < g.yMax <= 980, chr(code)
            if mono:
                assert 0 <= g.xMin < g.xMax <= 600, chr(code)
        hbfont = hb.Font(hb.Face(path.read_bytes()))
        assert shape(hbfont, ACCENTS) == shape(hbfont, unicodedata.normalize("NFD", ACCENTS))
        run = shape(hbfont, SAMPLE)
        assert len(run) == len(SAMPLE) and all(gid for gid, _ in run)
        assert bool(f["post"].isFixedPitch) == mono
        if mono:
            assert not {"GSUB", "GPOS", "kern"} & set(f.keys())
            assert {w for w, _ in f["hmtx"].metrics.values()} == {600}
            assert {a for _, a in run} == {600}
            assert f["OS/2"].xAvgCharWidth == 600 and f["OS/2"].panose.bProportion == 9
        else:
            for pair in ("To", "AV", "ÁV", "VA"):
                assert shape(hbfont, pair)[0][1] < shape(hbfont, pair, False)[0][1]
            assert len({w for _, w in shape(hbfont, "+<=>¬±×÷∈∉−≈≔≠≡≤≥")}) == 1
            assert len({w for _, w in shape(hbfont, "0123456789")}) == 1
            for n in "0123456789":
                assert shape(hbfont, n + ".7,") == shape(hbfont, n + ".7,", False)


def outline(f, ch):
    glyphs = f.getGlyphSet()
    p = pathops.Path()
    glyphs[f.getBestCmap()[ord(ch)]].draw(p.getPen(glyphSet=glyphs))
    return p


@pytest.mark.parametrize("style", ["Light", "Regular", "Medium", "Bold"])
def test_display_spacing_and_sans_counters(style):
    def taper(font, ch):
        hole = min(outline(font, ch).contours, key=lambda p: abs(p.area))
        l, b, r, t = hole.bounds
        y = t - (t - b) * 0.1
        return sum(hole.contains((x, y)) for x in range(round(l), round(r))) / (r - l)

    with TTFont(file("Blood", style)) as display, TTFont(file("Blood Sans", style)) as sans:
        for ch in "onm":
            glyph = display["glyf"][ch]
            gap = display["hmtx"][ch][0] - (glyph.xMax - glyph.xMin)
            # At least one pixel of nominal clearance at a 14 px setting.
            assert gap * 14 >= display["head"].unitsPerEm
        for ch in "Oobdpqg":
            # The opening is more pointed than 1.000 Sans (~50% here)
            # and still substantially rounder than the display cut.
            assert taper(display, ch) < 0.30
            assert 0.37 < taper(sans, ch) < 0.45


@pytest.mark.parametrize("style,margin", [
    ("LightItalic", 16), ("Italic", 22), ("MediumItalic", 28), ("BoldItalic", 36),
])
def test_sans_italic_bowl_joins(style, margin):
    # The lower join should carry about 30% of the nominal horizontal
    # stroke. Expand the counter by that amount and check it stays inside.
    with TTFont(file("Blood Sans", style)) as font:
        for ch in "abdgqp":
            hole, shell = sorted(outline(font, ch).contours, key=lambda p: abs(p.area))
            hole.stroke(2 * margin, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
            spill = pathops.op(hole, shell, pathops.PathOp.DIFFERENCE)
            assert len(spill) == 0, ch


def test_sans_ui_text_keeps_its_original_widths():
    # Shaped advances in font units from the 1.000 release, including kerning.
    expected = {
        "Light": 9029, "LightItalic": 9004, "Regular": 9137, "Italic": 9100,
        "Medium": 9261, "MediumItalic": 9224, "Bold": 9604, "BoldItalic": 9554,
    }
    for style, width in expected.items():
        font = hb.Font(hb.Face(file("Blood Sans", style).read_bytes()))
        assert sum(dx for _, dx in shape(font, "Book a room · 08:00")) == width


@pytest.mark.parametrize("family", PROFILES)
@pytest.mark.parametrize("italic", [False, True])
def test_progressive_weights(family, italic):
    def ink(style):
        with TTFont(file(family, style)) as f:
            glyphs = f.getGlyphSet()
            areas = {}
            for ch in TEXT:
                if not ch.isspace():
                    pen = AreaPen(glyphs)
                    glyphs[f.getBestCmap()[ord(ch)]].draw(pen)
                    areas[ch] = abs(pen.value)
            return areas

    drawings = [ink(style) for style, (_, it) in STYLES.items() if it == italic]
    for ch in drawings[0]:
        sizes = [d[ch] for d in drawings]
        assert sorted(set(sizes)) == sizes and sizes[0] > 0, (ch, sizes)


@pytest.mark.parametrize("family", PROFILES)
@pytest.mark.parametrize(
    "regular,italic",
    [("Light", "LightItalic"), ("Regular", "Italic"), ("Medium", "MediumItalic"), ("Bold", "BoldItalic")],
)
def test_pressure_and_italic_forms(family, regular, italic):
    with TTFont(file(family, regular)) as roman, TTFont(file(family, italic)) as sloped:
        # The dot floats inside zero. The drop in O has visibly more room
        # near the foot than near its tip, even in the quiet text cuts.
        assert len(list(outline(roman, "0").contours)) == 3
        assert len(list(outline(roman, "i").contours)) == 2
        counter, _ = sorted(outline(roman, "O").contours, key=lambda p: p.area)
        l, b, r, t = counter.bounds

        def width(y):
            return sum(counter.contains((x, b + y * (t - b))) for x in range(round(l), round(r)))

        assert width(0.25) > width(0.75) * 1.05
        # Remove slant and compensate for width before comparing actual drawings.
        for ch in "afknpqvy":
            a, i = outline(roman, ch), outline(sloped, ch)
            i = i.transform(skewX=tan(radians(sloped["post"].italicAngle)))
            scale = (a.bounds[2] - a.bounds[0]) / (i.bounds[2] - i.bounds[0])
            i = i.transform(scaleX=scale, translateX=a.bounds[0] - i.bounds[0] * scale)
            diff = pathops.op(a, i, pathops.PathOp.XOR)
            assert abs(diff.area) > 0.075 * abs(a.area), ch


@pytest.mark.parametrize("family,style", CUTS)
def test_small_text(family, style):
    face = ft.Face(str(file(family, style)))
    for px in range(12, 19):
        face.set_pixel_sizes(0, px)
        for group in ("0Oo", "1Il|", "{}()[]", "ce", "+=-~", ".,:;", "5S", "2Z", "vw", "ij", "8B"):
            masks = set()
            for ch in group:
                face.load_char(ch, ft.FT_LOAD_RENDER)
                glyph = face.glyph
                bits = bytes(glyph.bitmap.buffer)
                assert any(bits), (ch, px)
                masks.add((bits, glyph.bitmap.width, glyph.bitmap_left, glyph.bitmap_top))
            assert len(masks) == len(group), (group, px)


@pytest.mark.parametrize("style", STYLES)
def test_grid_alignment(style):
    face = ft.Face(str(file("Blood Mono", style)))
    for px in range(11, 25):
        face.set_pixel_sizes(0, px)

        def cell(ch):
            face.load_char(ch, ft.FT_LOAD_RENDER)
            g = face.glyph
            w = g.advance.x >> 6
            top, bottom = face.size.ascender >> 6, face.size.descender >> 6
            rows = [bytearray(w) for _ in range(top - bottom)]
            bitmap = g.bitmap
            bits = bytes(bitmap.buffer)
            assert g.bitmap_left >= 0 and g.bitmap_left + bitmap.width <= w
            for i in range(bitmap.rows):
                start = i * bitmap.pitch
                row = rows[top - g.bitmap_top + i]
                row[g.bitmap_left : g.bitmap_left + bitmap.width] = bits[start : start + bitmap.width]
            return rows

        assert all(min(row) == 255 for row in cell("█"))
        for a, b in ("▀▄", "▌▐"):
            assert all(x + y == 255 for p, q in zip(cell(a), cell(b)) for x, y in zip(p, q))
        for junction, horizontal, vertical in (
            ("┼", "─", "│"),
            ("╋", "━", "┃"),
            ("╬", "═", "║"),
            ("┿", "━", "│"),
            ("╂", "─", "┃"),
            ("╫", "─", "║"),
        ):
            c, h, v = cell(junction), cell(horizontal), cell(vertical)
            for edge in (0, -1):
                assert c[edge] == v[edge], (px, junction)
                assert all(p[edge] == q[edge] for p, q in zip(c, h)), (px, junction)
