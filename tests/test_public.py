from io import BytesIO
from itertools import product
from zipfile import ZipFile

import freetype
import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from codex_fonts import build
from codex_fonts.light import draw_light


PUBLIC = build.DIST / "public"


def shape(font, text, **features):
    data = BytesIO()
    font.save(data)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb.Font(hb.Face(data.getvalue())), buf, features)
    return [font.getGlyphName(g.codepoint) for g in buf.glyph_infos]


def outline(font, name):
    return font["glyf"][name].getCoordinates(font["glyf"])


def source_font(kind, style):
    spec = build.load_lock()["ibm_plex"][kind]
    with ZipFile(build.CACHE / f"ibm-plex-{kind}-{spec['version']}.zip") as bundle:
        original = TTFont(BytesIO(bundle.read(
            f"{spec['archive_root']}/fonts/complete/ttf/{spec['source_prefix']}-{style}.ttf"
        )))
        assert bundle.read(f"{spec['archive_root']}/LICENSE.txt") == (
            PUBLIC / "licenses" / "IBM-Plex-OFL-1.1.txt"
        ).read_bytes()
    return original


@pytest.fixture(scope="module", params=product(build.FAMILIES, build.STYLES), ids=lambda p: "-".join(p))
def cut(request):
    kind, style = request.param
    original = source_font(kind, style)
    stem = f"Codex{kind.title()}-{style}"
    return kind, style, original, TTFont(PUBLIC / "ttf" / f"{stem}.ttf"), TTFont(PUBLIC / "web" / f"{stem}.woff2")


@pytest.fixture(scope="module")
def screen_master(cut):
    """Compare the existing screen edits with their input, including the new 300 pressure."""
    kind, style, original, _, _ = cut
    if not style.startswith("Light"):
        return original
    master = source_font(kind, style)
    draw_light(master, kind)
    return master


def test_public_edition_matches_licensed_source(cut):
    kind, style, original, font, web = cut
    cmap, source = font.getBestCmap(), original.getBestCmap()
    assert cmap.keys() == source.keys()
    assert font.getGlyphOrder() == original.getGlyphOrder()
    assert {0xE0A0, 0xE0B0, 0xF09B}.isdisjoint(cmap)
    assert web.flavor == "woff2" and web.getBestCmap() == cmap
    assert web["hmtx"].metrics == font["hmtx"].metrics
    assert all(font["hmtx"][name][0] == original["hmtx"][source[cp]][0] for cp, name in cmap.items())
    for binary in (font, web):
        names = binary["name"]
        family = f"Codex {kind.title()}"
        group = " Light" if "Light" in style else " Medium" if "Medium" in style else ""
        label = style.replace("Italic", " Italic").strip()
        assert names.getDebugName(1) == family + group
        assert names.getDebugName(2) == (("Italic" if "Italic" in style else "Regular") if group else label)
        assert names.getDebugName(16) == family and names.getDebugName(17) == label
        assert names.getDebugName(6) == f"Codex{kind.title()}-{style}"
        assert names.getDebugName(3) == "2.401;CDX2;" + names.getDebugName(6)
        for name_id in (0, 8, 9):
            assert names.getDebugName(name_id) == original["name"].getDebugName(name_id)
        assert "SIL Open Font License" in names.getDebugName(13)
        assert names.getDebugName(5) == "Version 2.401"
        assert not any(r.platformID == 1 for r in names.names)
        assert abs(binary["head"].fontRevision - 2.401) < 0.0001
        assert binary["OS/2"].usWeightClass == original["OS/2"].usWeightClass == build.STYLES[style][0]
        assert binary["head"].macStyle == original["head"].macStyle
        assert binary["post"].italicAngle == original["post"].italicAngle
        assert bool(binary["OS/2"].fsSelection & (1 << 5)) == ("Bold" in style)
        assert bool(binary["OS/2"].fsSelection & 1) == ("Italic" in style)
        assert bool(binary["OS/2"].fsSelection & (1 << 6)) == (style in ("Light", "Regular", "Medium"))
        assert "fvar" not in binary
        stat = binary["STAT"].table
        assert [axis.AxisTag for axis in stat.DesignAxisRecord.Axis] == ["wght", "ital"]
        axis_values = stat.AxisValueArray.AxisValue
        assert [v.Value for v in axis_values] == [binary["OS/2"].usWeightClass, int("Italic" in style)]
        assert names.getDebugName(axis_values[0].ValueNameID) == (style.removesuffix("Italic") or "Regular")
        if binary["OS/2"].usWeightClass == 400:
            assert axis_values[0].LinkedValue == 700 and axis_values[0].Flags == 2
        if "Italic" not in style:
            assert axis_values[1].LinkedValue == 1 and axis_values[1].Flags == 2
        assert bool(binary["post"].isFixedPitch) == (kind == "mono")
        assert (binary["post"].underlinePosition, binary["post"].underlineThickness) == {
            "mono": (-140, 60), "sans": (-95, 60), "serif": (-78, 44),
        }[kind]
        assert binary["prep"].program.getBytecode().startswith(original["prep"].program.getBytecode())
        os2 = binary["OS/2"]
        assert (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap) == (1025, -275, 0)
        assert (binary["hhea"].ascent, binary["hhea"].descent, binary["hhea"].lineGap) == (1025, -275, 0)
        assert os2.fsSelection & (1 << 7)
        assert os2.usWinAscent >= binary["head"].yMax and os2.usWinDescent >= -binary["head"].yMin
        if kind == "mono":
            assert os2.panose.bProportion == 9 and binary["hhea"].advanceWidthMax == 600
            assert {binary["hmtx"][name][0] for name in cmap.values()} == {0, 600}
            assert sum(binary["hmtx"][name][0] == 0 for name in cmap.values()) == 32
            for cp in (*range(32, 127), *range(0x2500, 0x25A0)):
                assert binary["hmtx"][cmap[cp]][0] == 600


@pytest.mark.parametrize("kind", build.FAMILIES)
@pytest.mark.parametrize("style,reference", (("Light", "Regular"), ("LightItalic", "Italic")))
def test_light_stays_between_previous_screen_cut_and_regular(kind, style, reference):
    previous = source_font(kind, style)
    if kind == "mono":
        build.align_mono_x_height(previous)
    build.apply_screen_cut(previous, kind, style)
    data = BytesIO()
    previous.save(data)
    base = PUBLIC / "ttf"
    faces = [freetype.Face.from_bytes(data.getvalue())]
    faces.extend(freetype.Face(str(base / f"Codex{kind.title()}-{suffix}.ttf")) for suffix in (style, reference))

    def ink(face, px):
        face.set_pixel_sizes(0, px)
        total = 0
        for ch in "H0O1  rn/m  São João  coffee() != 0x1f;":
            face.load_char(ch, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_AUTOHINT)
            total += sum(face.glyph.bitmap.buffer)
        return total

    for px in range(12, 19):
        before, proposed, regular = (ink(face, px) for face in faces)
        assert before < proposed < regular, px
        assert .20 < (proposed - before) / (regular - before) < .50, px


@pytest.mark.parametrize("style", build.STYLES)
def test_mono_grid_fit_at_terminal_sizes(style):
    face = freetype.Face(str(PUBLIC / "ttf" / f"CodexMono-{style}.ttf"))
    for px in range(11, 21):
        face.set_pixel_sizes(0, px)
        for letters, height in (("H0O1", 698), ("pqy", 516)):
            for letter in letters:
                face.load_char(letter, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_AUTOHINT)
                assert face.glyph.bitmap_top == round(px * height / 1000), (style, letter, px)


@pytest.mark.parametrize("style", build.STYLES)
def test_mono_combining_mark_does_not_take_a_cell(style):
    font = hb.Font(hb.Face((PUBLIC / "ttf" / f"CodexMono-{style}.ttf").read_bytes()))
    buf = hb.Buffer()
    buf.add_str("q\u0323")
    buf.guess_segment_properties()
    hb.shape(font, buf)
    assert all(g.codepoint for g in buf.glyph_infos)
    assert [p.x_advance for p in buf.glyph_positions] == [600, 0]


@pytest.mark.parametrize("style", ("Light", "LightItalic"))
def test_light_junctions_meet_horizontal_rail(style):
    face = freetype.Face(str(PUBLIC / "ttf" / f"CodexMono-{style}.ttf"))

    def left_edge(character):
        face.load_char(character, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_AUTOHINT)
        bitmap = face.glyph.bitmap
        ink = bitmap.buffer
        return [face.glyph.bitmap_top - y for y in range(bitmap.rows) if ink[y * bitmap.pitch + 2] > 120]

    for px in range(11, 21):
        face.set_pixel_sizes(0, px)
        rows = left_edge("─")
        assert rows and all(left_edge(c) == rows for c in "┬┴┼"), (style, px)


def test_screen_fit_and_pair_spacing(cut, screen_master):
    kind, style, original, font, web = cut
    if kind == "mono":
        assert font["prep"].program.getBytecode() == web["prep"].program.getBytecode()
        assert font["glyf"]["W"].program.getBytecode() == original["glyf"]["W"].program.getBytecode()
        for name in ("W", "w"):
            before = outline(screen_master, name)[0]
            after = outline(font, name)[0]
            assert outline(web, name) == outline(font, name)
            if name == "w" and "Italic" in style:
                assert [x for x, _ in after] == [x for x, _ in before]
                continue
            left, right = (1, 10 if "Light" in style else 12) if name == "W" else (0, 9)
            assert before[left][1] == before[right][1] == original["glyf"][name].yMax
            assert 600 + after[left][0] - after[right][0] >= 66
            assert after[left][0] > before[left][0] and after[right][0] < before[right][0]
            for suffix in ("acute", "circumflex", "dieresis", "grave"):
                accented = name + suffix
                assert name in font["glyf"][accented].getComponentNames(font["glyf"])
                assert outline(web, accented) == outline(font, accented)
        return

    assert font.getTableData("GPOS") == web.getTableData("GPOS")
    path = PUBLIC / "ttf" / f"Codex{kind.title()}-{style}.ttf"
    hb_font = hb.Font(hb.Face(path.read_bytes()))

    def adjustment(text, **features):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(hb_font, buf, features)
        first = font.getGlyphName(buf.glyph_infos[0].codepoint)
        return buf.glyph_positions[0].x_advance - font["hmtx"][first][0]

    if kind == "sans":
        left, right = (font["glyf"][name] for name in ("parenleft", "parenright"))
        advance = font["hmtx"]["parenleft"][0] + adjustment("()")
        for y in (left.yMin, left.yMax):
            tip = max(x for x, h in left.coordinates if h == y)
            other = min(x for x, h in right.coordinates if h == y)
            assert 80 <= advance + other - tip <= 81
        assert adjustment("()", kern=False) == adjustment("(1") == 0
    elif "Italic" in style:
        assert adjustment("(f", kern=False) == 0
        assert adjustment("(j") == adjustment("(ĵ") >= 100
        assert 120 <= adjustment("(f") <= 140
        assert adjustment("[f") == adjustment("{f") == 100
        for left in "([{":
            assert adjustment(left + "j") == adjustment(left + "ĵ") >= 70
            for right in ("fi", "fl", "ſ", "ß"):
                text = left + right
                assert adjustment(text) == adjustment(left + "f") == adjustment(text, liga=False)
    else:
        assert adjustment("(f") == adjustment("(fi") == 0


def test_screen_details_and_alternates_survive_packaging(cut, screen_master):
    kind, style, original, font, _ = cut
    if kind == "sans":
        for name in ("c", "e"):
            tip = original["glyf"][name].endPtsOfContours[0] - 3
            assert outline(font, name)[0][tip][1] < outline(screen_master, name)[0][tip][1]
        for name in ("c", "e", "ccedilla", "eogonek", "ae", "oe"):
            assert outline(font, name) != outline(screen_master, name)
            assert font["glyf"][name].program.getBytecode() == original["glyf"][name].program.getBytecode()
        if style == "MediumItalic":
            assert font["glyf"]["ccedilla"].coordinates[20] == (428, 93)
            assert font["glyf"]["oe"].coordinates[76] == (729, 132)
        if style == "Regular":
            assert font["glyf"]["ae"].coordinates[27] == (730, 123)
        assert outline(font, "a") == outline(screen_master, "a")
    elif kind == "serif":
        sample = "1934/580"
        assert shape(font, sample) == shape(original, sample, onum=True)
        assert shape(font, sample, lnum=True) == shape(original, sample)
        for feature in ("frac", "numr", "dnom", "sups", "subs", "sinf"):
            assert shape(font, sample, **{feature: True}) == shape(original, sample, **{feature: True})
        assert shape(font, "0", zero=True) == shape(original, "0", onum=True, zero=True)
        for alternate in (1, 2):
            assert shape(font, "010", lnum=True, aalt=alternate) == shape(original, "010", lnum=True, aalt=alternate)
    else:
        weight = font["OS/2"].usWeightClass
        lift, retreat = {300: (68, 28), 400: (78, 32), 500: (88, 36), 700: (100, 40)}[weight]
        assert font["glyf"]["r"].xMax == original["glyf"]["r"].xMax - retreat
        for name in ("racute", "rcaron", "rcommaaccent"):
            components = [c.getComponentInfo() for c in font["glyf"][name].components]
            assert components == [c.getComponentInfo() for c in original["glyf"][name].components]
            assert ("r", (1, 0, 0, 1, 0, 0)) in components
            assert font["glyf"][name].xMax == max(x for x, _ in outline(font, name)[0])
        for name in ("m", "uni1E41", "uni1E43"):
            coords = outline(font, name)[0]
            assert sum(y == -12 + lift for _, y in coords) == 2
            assert sum(y == -12 for _, y in coords) == 4
        assert font["glyf"]["uni0442" if "Italic" in style else "uni0442.loclBGR"].getComponentNames(font["glyf"]) == ["m"]
        sample = ",;‘’“”‚„"
        for before, after in (({"ss09": True}, {}), ({}, {"ss09": True})):
            source = [outline(screen_master, name) for name in shape(original, sample, **before)]
            assert [outline(font, name) for name in shape(font, sample, **after)] == source
        assert outline(font, "zero") != outline(screen_master, "zero")
        for name in ("zero", "zero.tosf"):
            assert font["glyf"][name].program.getBytecode() == original["glyf"][name].program.getBytecode()
        assert outline(font, "O") == outline(screen_master, "O")
        assert (outline(font, "l") == outline(screen_master, "l")) == ("Italic" in style)
        if "Italic" not in style:
            assert outline(font, shape(font, "l", ss08=True)[0]) == outline(screen_master, "l")
        assert outline(font, "hyphen") != outline(screen_master, "hyphen")
        assert font["glyf"]["hyphen"].program.getBytecode() == original["glyf"]["minus"].program.getBytecode()
        for cp in range(0x2500, 0x25A0):
            name = font.getBestCmap()[cp]
            before = outline(original, name)[0]
            expected = [(x, 1100 if y == 950 else y) for x, y in before] if (
                cp < 0x2580 and original["glyf"][name].yMax == 950
            ) else list(before)
            assert list(outline(font, name)[0]) == expected


def test_packagers_replace_only_their_own_outputs(tmp_path, monkeypatch):
    inputs = {"mono": sorted((PUBLIC / "ttf").glob("CodexMono-*.ttf"))}
    assert len(inputs["mono"]) == 8
    monkeypatch.setattr(build, "DIST", tmp_path / "dist")
    build.package_public(inputs)
    public = build.DIST / "public"
    public_files = {p: build.sha256(p) for p in public.rglob("*") if p.is_file()}
    private_files = build.package_fonts(inputs, "3.5.1")
    assert {p: build.sha256(p) for p in public.rglob("*") if p.is_file()} == public_files
    private_hashes = {p: build.sha256(p) for p in private_files}
    stray = public / "ttf" / "stale.ttf"
    stray.touch()
    build.package_public(inputs)
    assert not stray.exists()
    assert {p: build.sha256(p) for p in private_files} == private_hashes
