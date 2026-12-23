"""Build the Opus family: Opus, Opus Mono, Opus Sans and Opus Serif, eight static styles each,
desktop TTF and web WOFF2, and the single Opus.zip kit."""

import hashlib
import json
import shutil
import sys
import unicodedata
import zipfile
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pathops
from fontTools import agl
from fontTools.misc.bezierTools import splitCubicAtT
from fontTools.misc.roundTools import otRound
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program

import cells
from face import Face
from fit import boxed
from kern import TABULAR, features, pairs
from outline import rect
from styles import FAMILIES, STYLES
from voice import Voice

OUT = HERE.parent / "dist" / "opus"
VERSION = "2.000"
PS_FAMILY = "OpusAgenTTF"
TOP, BOTTOM = 982, -277
SPECS = {
    "Opus": dict(key="opus", role="display", ps="OpusAgenTTF", prefix="Opus", kind="opus",
                 description="Opus: an original phrased text and display typeface, drawn for agenTTF."),
    "Opus Mono": dict(key="opus-mono", role="mono", ps="OpusMonoAgenTTF", prefix="OpusMono", kind="mono",
                      description="Opus Mono: the fixed-width coding voice of the original Opus family, drawn for agenTTF."),
    "Opus Sans": dict(key="opus-sans", role="sans", ps="OpusSansAgenTTF", prefix="OpusSans", kind="sans",
                      description="Opus Sans: the quiet interface voice of the original Opus family, drawn for agenTTF."),
    "Opus Serif": dict(key="opus-serif", role="serif", ps="OpusSerifAgenTTF", prefix="OpusSerif", kind="serif",
                       description="Opus Serif: the reading voice of the original Opus family, drawn for agenTTF."),
}
COPYRIGHT = "Copyright 2026 The Opus Project Authors (https://github.com/nothumancode/agenttf)"
NAMES = {
    "copyright": COPYRIGHT,
    "version": f"Version {VERSION}",
    "manufacturer": "The Opus Project Authors",
    "designer": "Claude Opus 5.5 and Claude Opus 5.6 (Anthropic), for agenTTF",
    "vendorURL": "https://github.com/nothumancode/agenttf",
    "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
    "licenseInfoURL": "https://openfontlicense.org/",
}


def glyph_name(code):
    return agl.UV2AGL.get(code, f"uni{code:04X}")


class ExtremaPen:
    """Split cubic segments at horizontal and vertical extrema before quadratic conversion."""

    def __init__(self, out):
        self.out = out
        self.cur = None

    def moveTo(self, p):
        self.cur = p
        self.out.moveTo(p)

    def lineTo(self, p):
        self.cur = p
        self.out.lineTo(p)

    def curveTo(self, *pts):
        if len(pts) != 3:
            raise ValueError("expected a cubic")
        p0 = self.cur
        p1, p2, p3 = pts
        ts = set()
        for i in (0, 1):
            a = -p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]
            b = 2 * (p0[i] - 2 * p1[i] + p2[i])
            c = p1[i] - p0[i]
            if abs(a) < 1e-12:
                if abs(b) > 1e-12:
                    ts.add(-c / b)
            else:
                disc = b * b - 4 * a * c
                if disc >= 0:
                    r = sqrt(disc)
                    ts.update(((-b + r) / (2 * a), (-b - r) / (2 * a)))
        ts = sorted(t for t in ts if 0.03 < t < 0.97)
        pieces = splitCubicAtT(p0, p1, p2, p3, *ts) if ts else [(p0, p1, p2, p3)]
        for piece in pieces:
            self.out.curveTo(piece[1], piece[2], piece[3])
        self.cur = p3

    def qCurveTo(self, *pts):
        self.cur = pts[-1]
        self.out.qCurveTo(*pts)

    def closePath(self):
        self.out.closePath()


def to_tt(ink):
    ink = pathops.Path(ink)
    ink.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    tt = TTGlyphPen(None)
    ink.draw(ExtremaPen(Cu2QuPen(SkipDegenerate(tt), max_err=0.4)))
    return tt.glyph()


class SkipDegenerate:
    """Round to the unit grid and drop what collapses there: segments of no length and
    one-unit back-and-forth spikes."""

    def __init__(self, out):
        self.out = out
        self.start = None
        self.segs = []

    def moveTo(self, p):
        self.start = otRound(p[0]), otRound(p[1])
        self.segs = []

    def lineTo(self, p):
        self.segs.append([(otRound(p[0]), otRound(p[1]))])

    def qCurveTo(self, *pts):
        self.segs.append([(otRound(x), otRound(y)) for x, y in pts])

    def _flush(self):
        segs, start = self.segs, self.start
        changed = True
        while changed and segs:
            changed = False
            cur, kept = start, []
            for pts in segs:
                if all(q == cur for q in pts):
                    changed = True
                    continue
                if all(q == pts[-1] for q in pts[:-1]):
                    pts = [pts[-1]]
                kept.append((cur, pts))
                cur = pts[-1]
            segs = [pts for _, pts in kept]
            for i in range(1, len(kept)):
                (a, first), (b, second) = kept[i - 1], kept[i]
                small = max(abs(q[0] - a[0]) + abs(q[1] - a[1]) for q in first + second) <= 3
                if second[-1] == a and small:
                    del segs[i - 1:i + 1]
                    changed = True
                    break
        if len(segs) < 2:
            return
        self.out.moveTo(start)
        for pts in segs:
            if len(pts) == 1:
                self.out.lineTo(pts[0])
            else:
                self.out.qCurveTo(*pts)
        self.out.closePath()

    def closePath(self):
        self._flush()

    def endPath(self):
        self._flush()


def drawn(kind):
    """Each style's glyphs, boxed, with how much the box widened each side. Mono keeps its cells and
    is never boxed or kerned."""
    out = {}
    for style, weight, it in STYLES:
        glyphs = {ch: (advance, ink.path) for ch, (advance, ink) in Face(kind, weight, it).draw().items()}
        if kind == "mono":
            glyphs.update(cells.draw(weight, it))
            out[style] = (glyphs, {ch: (0, 0) for ch in glyphs})
        else:
            out[style] = boxed(glyphs)
    return out


def reach(styles):
    """The highest and lowest ink of the text characters."""
    boxes = [ink.bounds for glyphs, _ in styles.values() for ch, (_, ink) in glyphs.items() if ord(ch) < 0x2500 and not ch.isspace()]
    return max(box[3] for box in boxes), min(box[1] for box in boxes)


def notdef_glyph(width):
    x0, x1 = (60, 440) if width == 500 else (110, 490)
    return (rect(x0, 0, x1, 690) - rect(x0 + 50, 50, x1 - 50, 640)).path


def make_font(style, weight, italic_, glyphs, grown, family):
    spec = SPECS[family]
    kind = spec["kind"]
    P = Voice(kind, weight, italic_)
    mono = kind == "mono"
    cmap = {ord(ch): glyph_name(ord(ch)) for ch in glyphs}
    names = [".notdef"] + [cmap[code] for code in sorted(cmap)]
    notdef_w = P.cell if mono else 500
    outlines = {".notdef": to_tt(notdef_glyph(notdef_w))}
    metrics = {".notdef": (notdef_w, 60 if not mono else 110)}
    cell_names = set()
    for ch, (advance, ink) in glyphs.items():
        name = cmap[ord(ch)]
        tt = to_tt(ink)
        tt.recalcBounds(None)
        if mono and 0x2500 <= ord(ch) < 0x25A0:
            cells.hint(tt, P.cell, weight, rails=ord(ch) < 0x2580)
            cell_names.add(name)
        outlines[name] = tt
        metrics[name] = (advance, getattr(tt, "xMin", 0))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics(metrics)
    caret = {"caretSlopeRise": 1000, "caretSlopeRun": round(P.tan * 1000)} if italic_ else {}
    fb.setupHorizontalHeader(ascent=TOP, descent=BOTTOM, lineGap=0, **caret)
    typographic = style.replace("Italic", " Italic").strip()
    bold = weight == 700
    legacy = f"{family} {style.removesuffix('Italic')}" if weight in (300, 500) else family
    ps = f"{spec['ps']}-{style}"
    fb.updateHead(fontRevision=float(VERSION), macStyle=int(bold) | (int(italic_) << 1),
                  created=3880051200, modified=3880051200)
    fb.font.recalcTimestamp = False
    fb.setupNameTable({
        **NAMES, "familyName": legacy,
        "styleName": typographic if bold else "Italic" if italic_ else "Regular",
        "typographicFamily": family, "typographicSubfamily": typographic,
        "fullName": f"{family} {typographic}", "psName": ps,
        "uniqueFontIdentifier": f"{VERSION};NTHC;{ps}",
        "description": spec["description"],
    }, mac=False)
    weight_axis = {"name": style.removesuffix("Italic") or "Regular", "value": weight}
    if weight == 400:
        weight_axis.update(flags=2, linkedValue=700)
    slant_axis = ({"name": "Italic", "value": 1} if italic_ else
                  {"name": "Roman", "value": 0, "flags": 2, "linkedValue": 1})
    buildStatTable(fb.font, [
        {"tag": "wght", "name": "Weight", "values": [weight_axis]},
        {"tag": "ital", "name": "Italic", "values": [slant_axis]},
    ], macNames=False)
    selection = 0x80 | (0x20 if bold else 0) | int(italic_)
    if not (bold or italic_):
        selection |= 0x40
    fb.setupOS2(
        version=4, usWeightClass=weight, usWidthClass=5, fsType=0, fsSelection=selection, achVendID="NTHC",
        sTypoAscender=TOP, sTypoDescender=BOTTOM, sTypoLineGap=0,
        usWinAscent=TOP, usWinDescent=-BOTTOM, sCapHeight=round(P.cap), sxHeight=round(P.xh),
        yStrikeoutPosition=round(P.xh * 0.5 + 10), yStrikeoutSize=50,
        ySubscriptXSize=650, ySubscriptYSize=600, ySubscriptYOffset=75,
        ySuperscriptXSize=650, ySuperscriptYSize=600, ySuperscriptYOffset=350,
        usDefaultChar=0, usBreakChar=32, usMaxContext=2 if not mono else 0,
    )
    os2 = fb.font["OS/2"]
    pan = os2.panose
    pan.bFamilyType = 2
    pan.bSerifStyle = {"opus": 13, "mono": 11, "sans": 11, "serif": 2}[kind]
    pan.bWeight = {300: 4, 400: 5, 500: 6, 700: 8}[weight]
    pan.bProportion, pan.bLetterForm = (9 if mono else 3), (9 if italic_ else 2)
    fb.setupPost(underlinePosition=-150, underlineThickness=50, isFixedPitch=int(mono),
                 italicAngle=-P.slope)
    fb.setupMaxp()
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromAssembly(["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]"])
    fb.font["prep"] = prep
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x000F}
    fb.font["gasp"] = gasp
    if not mono:
        fea, _ = features(cmap, glyphs, grown, pairs(kind, italic_), TABULAR.get(kind, ""))
        addOpenTypeFeaturesFromString(fb.font, fea)
    os2.recalcUnicodeRanges(fb.font)
    os2.ulCodePageRange1, os2.ulCodePageRange2 = code_pages(set(glyphs)), 0
    fb.font["maxp"].maxStackElements = 1
    if cell_names:
        prep.program.fromAssembly(["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]", "PUSHB[] 4 3", "INSTCTRL[]"])
        fb.font["maxp"].maxStackElements = 2
        fb.font["maxp"].maxSizeOfInstructions = max(
            len(outlines[name].program.getBytecode()) for name in cell_names)
    return fb.font


def code_pages(chars):
    bits = 0
    for bit, cp in ((0, "cp1252"), (1, "cp1250"), (4, "cp1254"), (7, "cp1257")):
        table = set(bytes(range(0x20, 0x100)).decode(cp, errors="ignore")) - {"\x7f", "\xad"}
        table = {c for c in table if unicodedata.category(c)[0] != "C"}
        if table <= chars:
            bits |= 1 << bit
    return bits


def family_files(family):
    return [f"{SPECS[family]['prefix']}-{style}" for style, _, _ in STYLES]


def build(output=OUT, families=FAMILIES):
    shutil.rmtree(output, ignore_errors=True)
    output.mkdir(parents=True)
    files = []
    manifest = {"family": "Opus", "version": VERSION, "license": "OFL-1.1", "families": [], "styles": []}
    common = None
    for family in families:
        spec = SPECS[family]
        styles = drawn(spec["kind"])
        high, low = reach(styles)
        if high > TOP or low < BOTTOM:
            raise ValueError(f"{family} reaches {high}/{low}, outside {TOP}/{BOTTOM}")
        for style, weight, it in STYLES:
            font = make_font(style, weight, it, *styles[style], family)
            ttf = output / f"{spec['prefix']}-{style}.ttf"
            font.save(ttf)
            web = TTFont(ttf, recalcTimestamp=False)
            web.flavor = "woff2"
            web.save(ttf.with_suffix(".woff2"))
            files.extend((ttf.name, ttf.with_suffix(".woff2").name))
            manifest["styles"].append({
                "family": family, "key": spec["key"], "style": style, "weight": weight, "italic": it,
                "css": {"font-weight": weight, "font-style": "italic" if it else "normal"},
                "postscript": f"{spec['ps']}-{style}", "ttf": ttf.name, "woff2": ttf.with_suffix(".woff2").name,
            })
        chars = set(styles["Regular"][0])
        common = chars if common is None else common & chars
        entry = {"key": spec["key"], "family": family, "role": spec["role"], "postscript": spec["ps"],
                 "prefix": spec["prefix"], "fixed_pitch": spec["kind"] == "mono", "characters": len(chars)}
        if spec["kind"] == "mono":
            entry["advance"] = 600
        manifest["families"].append(entry)
    manifest["characters"] = len(common)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for name in ("OFL.txt", "README.md"):
        shutil.copyfile(HERE / name, output / name)
    files += ["OFL.txt", "README.md", "manifest.json"]
    sums = "".join(f"{hashlib.sha256((output / n).read_bytes()).hexdigest()}  {n}\n" for n in files)
    (output / "SHA256SUMS").write_text(sums, encoding="utf-8")
    kit = output / "Opus.zip"
    with zipfile.ZipFile(kit, "w") as z:
        for name in [*files, "SHA256SUMS"]:
            entry = zipfile.ZipInfo(name, date_time=(2026, 12, 15, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, (output / name).read_bytes(), zipfile.ZIP_DEFLATED)
    digest = hashlib.sha256(kit.read_bytes()).hexdigest()
    (output / "Opus.zip.sha256").write_text(f"{digest}  Opus.zip\n", encoding="utf-8")
    return output


if __name__ == "__main__":
    build()
    print(f"Built the Opus family ({len(FAMILIES)} families, {len(FAMILIES) * len(STYLES)} styles) in {OUT}")
