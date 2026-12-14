"""Build the original Astra display typeface and install kit."""

import hashlib
import shutil
import unicodedata
import zipfile
from pathlib import Path

from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program

from draw import draw, path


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


def features(cmap):
    groups = {}
    for code, name in cmap.items():
        base = unicodedata.normalize("NFD", chr(code))[0]
        groups.setdefault(base, []).append(name)

    def names(chars, accents=True):
        return " ".join(name for char in chars for name in (groups[char] if accents else [cmap[ord(char)]]))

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
    positions = [
        f"enum pos [{names(left, full)}] [{names(right, full)}] {value};"
        for full, pairs in ((True, rules), (False, bare))
        for left, right, value in pairs
    ]
    return "\n".join(["languagesystem DFLT dflt;", "languagesystem latn dflt;",
                      "feature kern {", *positions, "} kern;"])


def make_font():
    glyphs = draw()
    cmap = {n: agl.UV2AGL.get(n, f"uni{n:04X}") for n in sorted(map(ord, glyphs))}
    missing = path("M66 0 V700 H579 V0 Z M130 60 H515 V640 H130 Z")
    sources = {".notdef": (645, missing)}
    sources.update((name, glyphs[chr(n)]) for n, name in cmap.items())
    outlines = {}
    metrics = {}
    for name, (advance, ink) in sources.items():
        ink.simplify(clockwise=True)
        pen = TTGlyphPen(None)
        ink.draw(Cu2QuPen(pen, max_err=0.7))
        glyph = pen.glyph()
        glyph.recalcBounds(None)
        outlines[name] = glyph
        metrics[name] = (advance, glyph.xMin)

    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(list(outlines))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(outlines)
    builder.setupHorizontalMetrics(metrics)
    builder.setupHorizontalHeader(ascent=930, descent=-230)
    builder.setupNameTable(NAMES, mac=False)
    builder.setupOS2(
        version=4, usWeightClass=400, fsType=0, fsSelection=0xC0, achVendID="NTHC", ulCodePageRange1=1,
        sTypoAscender=930, sTypoDescender=-230, sTypoLineGap=0,
        usWinAscent=930, usWinDescent=230, sCapHeight=700, sxHeight=508,
        yStrikeoutPosition=274, yStrikeoutSize=50,
    )
    builder.setupPost(underlinePosition=-120, underlineThickness=48)
    builder.setupMaxp()
    builder.font["maxp"].maxStackElements = 1
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromAssembly(["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]"])
    builder.font["prep"] = prep
    builder.updateHead(created=3880051200, modified=3880051200)
    builder.font.recalcTimestamp = False
    addOpenTypeFeaturesFromString(builder.font, features(cmap))
    return builder.font


def build(output=OUT):
    output.mkdir(parents=True, exist_ok=True)
    ttf = output / "Astra-Regular.ttf"
    make_font().save(ttf)
    web = TTFont(ttf, recalcTimestamp=False)
    web.flavor = "woff2"
    web.save(ttf.with_suffix(".woff2"))
    files = ["Astra-Regular.ttf", "Astra-Regular.woff2", "OFL.txt", "README.md"]
    for name in files[2:]:
        shutil.copyfile(HERE / name, output / name)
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
    print(f"Built Astra Regular in {OUT}")
