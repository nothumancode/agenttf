"""Build the original Astra, Astra Sans and Astra Mono install kit."""

import hashlib
import shutil
import unicodedata
import zipfile
from pathlib import Path

from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program

from draw import draw, path
from styles import FAMILIES, STYLES
from terminal import BOTTOM, CELL, TOP, fit_cell
from text import draw_text
from variants import ANGLE, slope, vary


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "astra"
COPYRIGHT = "Copyright 2026 The Astra Project Authors (https://github.com/nothumancode/codex-fonts)"
NAMES = {
    "copyright": COPYRIGHT,
    "familyName": "Astra",
    "styleName": "Regular",
    "uniqueFontIdentifier": "1.000;NTHC;Astra-Regular",
    "fullName": "Astra Regular",
    "psName": "Astra-Regular",
    "version": "Version 1.000",
    "manufacturer": "The Astra Project Authors",
    "description": "An original orbital display typeface, drawn for agenTTF.",
    "vendorURL": "https://github.com/nothumancode/codex-fonts",
    "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
    "licenseInfoURL": "https://openfontlicense.org/",
}


def sans_pairs():
    rounds = "CGOQØŒ"
    low = "acdegoqæøœ"
    marked = "àáâãäåāăèéêëēěòóôõöōçćčğşśš"
    rules = [
        ("A", "V", -105), ("V", "AÆ", -91), ("A", "W", -71), ("W", "AÆ", -63),
        ("A", "Y", -88), ("Y", "AÆ", -101), ("A", "T", -84), ("T", "AÆ", -87),
        ("A", rounds, -23), ("DOØ", "AÆ", -22), ("A", "U", -14), ("U", "AÆ", -15),
        ("A", "ft", -13), ("A", "vwy", -43), ("A", "’”'\"*", -64), ("‘“'\"*", "AÆ", -59),
        ("LŁ", "T", -67), ("LŁ", "V", -64), ("LŁ", "W", -46), ("LŁ", "Y", -86),
        ("LŁ", "vwy", -36), ("LŁ", rounds, -20), ("LŁ", "’”'\"*", -72), ("LŁ", "AÆ", 22),
        ("DOØ", "TVWX", -20), ("DOØ", "Y", -28), ("B", "TYV", -12),
        ("KX", rounds, -29), ("KX", low, -18), ("K", "vwy", -20),
        ("R", rounds, -10), ("R", "TVWY", -26), ("R", "AÆ", 27),
        ("P", "AÆ", -52), ("F", "AÆ", -47), ("P", ".,…", -68), ("F", ".,…", -58),
        ("T", rounds, -28), ("V", rounds, -19), ("W", rounds, -17), ("Y", rounds, -32),
        ("T", "T", 37), ("T", "VWXY", 25), ("VWY", "TVWXY", 28),
        ("F", "VWY", 23), ("VWY", "7", 12), ("7", "VWY", 12),
        ("TVWY", ".,…", -64), ("TVY", "-–—", -48), ("W", "-–—", -33),
        ("T", "J", -48), ("VWY", "J", -42), ("T", ":", -41), ("F", "J", -34),
        ("r", ".,…", -43), ("vwy", ".,…", -43), ("vwy", low, -11),
        ("bopø", "vwy", -10), ("k", low, -15), ("x", low, -9), ("bo", "x", -9),
        ("r", "vwy", 27), ("st", "t", 10), ("r", "ft", 19), ("r", low, -10),
        ("q", "j", 10), ("([{]¡\\", "j", 20), ("_", "j", 52), ("_", "ƒ", 14),
        ("f", "7TVWXYZ\\¥™", 35), ("f", "i", 18), ("f", "f", 21),
        ("’", "s", -19), ("’", low, -25), ("‘“", rounds, -18),
        ("0", "1", -18), ("1", "047", -17), ("7", "04", -25), ("4", "7", -16),
        ("02", "7", -12), ("7", ".,", -58), ("9", "4", -14), ("7", "7", 12),
        ("7", "1", -16), ("6", "1", -12), ("3", "1", -9),
        ("TVWY¥", "™", 26), ("\\", "_", 15), ("_", "/", 15), ("~", "Ð", 14),
        ("vwy", "vwyx", 28), ("x", "vwyx", 28), ("XY", "x", 26),
        ("A", "AXx", 22), ("K", "AVWXYx¥", 27), ("X", "AXY¥", 25),
        ("LVWY", "¥", 24), ("L", "Xx", 27), ("k", "AXtvwxyÆ", 23),
        ("t", "vwxy", 26), ("vwxy", "ft", 24), ("x", "AX", 25), ("&", "Xx", 20),
        ("¥", "VWY¥", 22), ("T", "¥", 23), ("F", "¥", 21),
        ("Kx", "Æ", 22), ("Łł", "Xx", 22), ("ł", "A", 22),
        ("([{", "_", 26), ("_", "),;]}‚„", 26),
    ]
    bare = [
        ("T", low + "s", -68), ("T", "mnpruvwyxz", -50), ("F", low, -37), ("F", "s", -25),
        ("V", low + "s", -38), ("W", low + "s", -29), ("YŸÝ", low + "s", -59),
        ("TVWYŸÝ", marked, -23), ("F", marked, -18), ("TVWYŸÝ", "ùúûüūñńň", -22),
        ("VW", "mnpru", -24), ("YŸÝ", "mnpru", -37), ("f", "ř", 65), ("f", "j", 22),
        ("F", "îï", 38), ("î", "î7T", 48), ("Î", "Î", 51),
        ("/", "Îř", 36), ("'\"", "ř", 56), ("'\"", "\\", 16),
        ("ř", "ř", 50), ("FTVWYŸÝ¥K[", "ř", 42), ("[f", "Î", 43),
        ("Xí˜", "ř", 36), ("ř", "TVWXY]¥ÝìŸ™", 41), ("Î", "]", 25),
    ]
    return rules, bare


def display_pairs():
    rounds = "CGOQØŒ"
    low = "acdegoqæøœ"
    rules = [
        ("A", "V", -235), ("V", "AÆ", -192), ("A", "W", -174), ("W", "AÆ", -162),
        ("A", "Y", -213), ("Y", "AÆ", -213), ("A", "T", -184), ("T", "AÆ", -171),
        ("A", rounds, -50), ("DOØ", "AÆ", -48), ("A", "U", -33), ("U", "AÆ", -32),
        ("A", "ft", -40), ("A", "vwy", -112), ("A", "s", -6), ("A", "S", -9),
        ("A", "’”'\"*", -127), ("‘“'\"*", "AÆ", -128),
        ("LŁ", "T", -159), ("LŁ", "V", -140), ("LŁ", "W", -110), ("LŁ", "Y", -173),
        ("LŁ", "vwy", -86), ("LŁ", rounds, -38), ("LŁ", "’”'\"*", -127),
        ("LŁ", "AÆ", 12), ("LŁ", "U", -23),
        ("DOØ", "TVWX", -34), ("DOØ", "Y", -50), ("B", "TYV", -32),
        ("KX", rounds, -48), ("KX", low, -38), ("K", "vwy", -27),
        ("R", rounds, -23), ("R", "TVWY", -48), ("R", "AÆ", 10),
        ("P", "AÆ", -113), ("F", "AÆ", -115),
        ("P", ".,…", -124), ("F", ".,…", -103), ("P", low, -27), ("P", "y", 13),
        ("T", rounds, -54), ("V", rounds, -49), ("W", rounds, -39), ("Y", rounds, -58),
        ("T", "T", 42), ("T", "VWXY", 22), ("VWY", "TVWXY", 18),
        ("F", "VWY", 12), ("VWY", "7", 12), ("7", "VWY", 12),
        ("TVWY", ".,…", -135), ("TVY", "-–—", -79), ("W", "-–—", -58),
        ("T", "J", -74), ("VWY", "J", -64), ("S", "T", 9), ("T", "S", -14),
        ("T", ":", -55), ("F", "J", -60),
        ("r", ".,…", -74), ("vwy", ".,…", -85), ("vwy", low, -23),
        ("bopø", "vwy", -21), ("k", low, -24), ("x", low, -20), ("bo", "x", -18),
        ("r", "vwy", 16), ("st", "t", 10), ("r", "ft", 14), ("r", low, -16),
        ("q", "j", 50), ("([{]¡\\", "j", 65), ("_", "j", 87), ("_\\", "ƒ", 21),
        ("fƒ", "7TVWXYZ\\¥™", 34), ("fƒ", "i", 18),
        ("’", "s", -38), ("’", low, -50), ("‘“", rounds, -35),
        ("0", "1", -24), ("1", "047", -29), ("7", "04", -56), ("4", "7", -38),
        ("02", "7", -27), ("7", ".,", -105), ("9", "4", -19), ("7", "7", 15),
        ("7", "1", -26), ("6", "1", -14), ("3", "1", -16),
        ("TVWY¥", "™", 28), ("\\", "_", 21), ("_", "/", 21), ("~", "Ð", 15),
    ]
    marked = "àáâãäåāăèéêëēěòóôõöōçćčğşśš"
    bare = [
        ("T", low + "s", -115), ("T", "mnpruvwyxz", -82), ("F", low, -66), ("F", "s", -44),
        ("V", low + "s", -88), ("W", low + "s", -72), ("YŸÝ", low + "s", -119),
        ("TVWYŸÝ", marked, -58), ("F", marked, -41),
        ("TVWYŸÝ", "ùúûüūñńň", -47),
        ("VW", "mnpru", -53), ("YŸÝ", "mnpru", -75), ("fƒ", "ř", 64), ("fƒ", "j", 19),
        ("F", "îï", 26), ("î", "î7T", 38), ("Î", "Î", 30),
        ("/", "Îř", 36), ("'\"", "ř", 56), ("'\"", "\\", 16),
    ]
    return rules, bare


def italic_pairs(pairs):
    """The descending f needs room beside descenders, not beside a round shoulder."""
    def without_f(rows):
        for left, right, value in rows:
            left, right = left.replace("f", ""), right.replace("f", "")
            if left and right:
                yield left, right, value

    rules, bare = (list(without_f(rows)) for rows in pairs)
    rules.extend([
        ("abcdehijklmnoprstuvwxzæœø", "f", -68),
        ("f", "f", -135), ("f", "adegnopquvxyzæœø", -65),
        ("f", "bhiklmw", -45), ("f", ".,", -79),
        ("abcdehiklmnoprstuvwxz", "j", -61),
    ])
    bare.extend([("f", "csçćśş", -65), ("f", "čš", -40), ("f", "r", -56)])
    return rules, bare


def features(cmap, pairs):
    groups = {}
    for code, name in cmap.items():
        base = unicodedata.normalize("NFD", chr(code))[0]
        groups.setdefault(base, []).append(name)

    def names(chars, accents=True):
        return " ".join(name for char in chars for name in (groups[char] if accents else [cmap[ord(char)]]))

    rules, bare = pairs
    positions = [
        f"enum pos [{names(left, full)}] [{names(right, full)}] {value};"
        for full, pairs in ((True, rules), (False, bare))
        for left, right, value in pairs
    ]
    return "\n".join(["languagesystem DFLT dflt;", "languagesystem latn dflt;",
                      "feature kern {", *positions, "} kern;"])


def make_font(cut, style, weight, italic):
    mono = cut == "Mono"
    glyphs = draw_text(mono) if cut else draw()
    if style != "Regular":
        glyphs = vary(glyphs, cut, weight, italic)
    cmap = {n: agl.UV2AGL.get(n, f"uni{n:04X}") for n in sorted(map(ord, glyphs))}
    missing = path("M66 0 V700 H579 V0 Z M130 60 H515 V640 H130 Z")
    sources = {".notdef": (CELL if mono else 645, missing)}
    if mono:
        sources[".null"] = (0, path(""))
    sources.update((name, glyphs[chr(n)]) for n, name in cmap.items())
    outlines = {}
    metrics = {}
    cell_edges = {name for cp, name in cmap.items() if 0x2500 <= cp < 0x25A0}
    for name, (advance, ink) in sources.items():
        ink.simplify(clockwise=True)
        pen = TTGlyphPen(None)
        ink.draw(Cu2QuPen(pen, max_err=0.7))
        glyph = pen.glyph()
        glyph.recalcBounds(None)
        if name in cell_edges:
            fit_cell(glyph)
        outlines[name] = glyph
        metrics[name] = (advance, glyph.xMin)

    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(list(outlines))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(outlines)
    builder.setupHorizontalMetrics(metrics)
    caret = {"caretSlopeRise": 1000, "caretSlopeRun": round(slope(cut) * 1000)} if italic else {}
    builder.setupHorizontalHeader(ascent=TOP, descent=BOTTOM, **caret)
    names = NAMES
    if cut:
        family = f"Astra {cut}"
        postscript = f"Astra{cut}-Regular"
        use = "fixed-cell terminal" if mono else "proportional text"
        names = {
            **NAMES, "familyName": family, "fullName": f"{family} Regular", "psName": postscript,
            "uniqueFontIdentifier": f"1.000;NTHC;{postscript}",
            "description": f"An original orbital {use} typeface, drawn for agenTTF.",
        }
    original = style == "Regular" and cut != "Sans"
    bold = weight == 700
    if not original:
        family = names["familyName"]
        postscript = f"Astra{cut}-{style}"
        typographic = style.replace("Italic", " Italic").strip()
        legacy = f"{family} {style.removesuffix('Italic')}" if weight in (300, 500) else family
        names = {
            **names, "familyName": legacy, "styleName": typographic if bold else "Italic" if italic else "Regular",
            "typographicFamily": family, "typographicSubfamily": typographic,
            "fullName": f"{family} {typographic}", "psName": postscript,
            "uniqueFontIdentifier": f"1.100;NTHC;{postscript}", "version": "Version 1.100",
            "vendorURL": "https://github.com/nothumancode/agenttf",
        }
        builder.updateHead(fontRevision=1.100, macStyle=int(bold) | (int(italic) << 1))
    builder.setupNameTable(names, mac=False)
    if not original:
        weight_axis = {"name": style.removesuffix("Italic") or "Regular", "value": weight}
        if weight == 400:
            weight_axis.update(flags=2, linkedValue=700)
        slant_axis = ({"name": "Italic", "value": 1} if italic else
                      {"name": "Roman", "value": 0, "flags": 2, "linkedValue": 1})
        buildStatTable(builder.font, [
            {"tag": "wght", "name": "Weight", "values": [weight_axis]},
            {"tag": "ital", "name": "Italic", "values": [slant_axis]},
        ], macNames=False)
    selection = 0x80 | (0x20 if bold else 0) | int(italic)
    if not (bold or italic):
        selection |= 0x40
    builder.setupOS2(
        version=4, usWeightClass=weight, fsType=0, fsSelection=selection, achVendID="NTHC", ulCodePageRange1=1,
        sTypoAscender=TOP, sTypoDescender=BOTTOM, sTypoLineGap=0,
        usWinAscent=TOP, usWinDescent=-BOTTOM, sCapHeight=700, sxHeight=525 if cut else 508,
        yStrikeoutPosition=274, yStrikeoutSize=50,
    )
    if cut:
        panose = builder.font["OS/2"].panose
        panose.bFamilyType, panose.bSerifStyle = 2, 11
        panose.bWeight = {300: 3, 400: 5, 500: 6, 700: 8}[weight]
        panose.bProportion = 9 if mono else 3
    builder.setupPost(underlinePosition=-120, underlineThickness=48, isFixedPitch=int(mono),
                      italicAngle=-ANGLE[cut] if italic else 0)
    builder.setupMaxp()
    builder.font["maxp"].maxStackElements = 1
    if cell_edges:
        builder.font["maxp"].maxSizeOfInstructions = max(
            len(outlines[name].program.getBytecode()) for name in cell_edges
        )
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromAssembly(["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]"])
    builder.font["prep"] = prep
    builder.updateHead(created=3880051200, modified=3880051200)
    builder.font.recalcTimestamp = False
    if not mono:
        pairs = sans_pairs() if cut else display_pairs()
        if italic:
            pairs = italic_pairs(pairs)
        addOpenTypeFeaturesFromString(builder.font, features(cmap, pairs))
    return builder.font


def build(output=OUT):
    output.mkdir(parents=True, exist_ok=True)
    files = []
    for family in FAMILIES:
        cut = family.removeprefix("Astra").strip()
        for style, weight, italic in STYLES:
            ttf = output / f"Astra{cut}-{style}.ttf"
            make_font(cut, style, weight, italic).save(ttf)
            web = TTFont(ttf, recalcTimestamp=False)
            web.flavor = "woff2"
            web.save(ttf.with_suffix(".woff2"))
            files.extend((ttf.name, ttf.with_suffix(".woff2").name))
    for name in ("OFL.txt", "README.md"):
        shutil.copyfile(HERE / name, output / name)
        files.append(name)
    manifest = "".join(
        f"{hashlib.sha256((output / name).read_bytes()).hexdigest()}  {name}\n"
        for name in files
    )
    (output / "SHA256SUMS").write_text(manifest, encoding="utf-8")
    with zipfile.ZipFile(output / "Astra.zip", "w") as kit:
        for name in [*files, "SHA256SUMS"]:
            entry = zipfile.ZipInfo(name, date_time=(2026, 12, 14, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            kit.writestr(entry, (output / name).read_bytes(), zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    build()
    print(f"Built Astra, Astra Sans and Astra Mono in {OUT}")
