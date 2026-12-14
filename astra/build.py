"""Build the original Astra display typeface and install kit."""

import hashlib
import shutil
import zipfile
from pathlib import Path

from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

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
    kern = {"AV": -93, "VA": -91, "AW": -60, "WA": -60, "TA": -76, "AT": -71,
            "AY": -98, "YA": -98, "LT": -65, "LV": -63, "LY": -89, "Te": -84,
            "To": -88, "Ta": -87, "Tr": -55, "Ts": -74, "TW": 16, "TT": 20,
            "VO": -30, "Ve": -63, "Vo": -66, "Va": -69, "Yo": -85, "FA": -48,
            "PA": -54, "KA": 6, "KO": -41, "LO": -20, "RO": -23, "AC": -24,
            "AO": -25, "OA": -25, "RA": 4, "AS": -8, "ST": -12, "As": -12}
    positions = "".join(
        f"pos {cmap[ord(a)]} {cmap[ord(b)]} {value};\n" for (a, b), value in kern.items()
    )
    return "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature kern {\n" + positions + "} kern;"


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
    builder.setupNameTable(NAMES)
    builder.setupOS2(
        version=4, usWeightClass=400, fsType=0, fsSelection=0xC0, achVendID="NTHC",
        sTypoAscender=930, sTypoDescender=-230, sTypoLineGap=0,
        usWinAscent=930, usWinDescent=230, sCapHeight=700, sxHeight=508,
        yStrikeoutPosition=274, yStrikeoutSize=50,
    )
    builder.setupPost(underlinePosition=-120, underlineThickness=48)
    builder.setupMaxp()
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
