"""Compile drawn glyphs into a TrueType font."""

from fontTools import agl
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program

from .cells import BOTTOM, TOP, Grid
from .face import MONO_ADVANCE, Face
from .fit import add_kerning, fit_text
from .geom import cubic, with_extrema
from .pen import contours_of, minus, rect
from .repertoire import TEXT

VERSION = "1.000"
URL = "https://github.com/nothumancode/agenttf"
MAKER = "The Fable Project Authors"


def glyph_name(code):
    return agl.UV2AGL.get(code, f"uni{code:04X}")


class Rounded:
    """Round to the unit grid and drop what collapses there."""

    def __init__(self, out):
        self.out, self.start, self.segs = out, None, []

    def moveTo(self, p):
        self.start, self.segs = (otRound(p[0]), otRound(p[1])), []

    def lineTo(self, p):
        self.segs.append([(otRound(p[0]), otRound(p[1]))])

    def qCurveTo(self, *pts):
        self.segs.append([(otRound(x), otRound(y)) for x, y in pts])

    def closePath(self):
        cur, kept = self.start, []
        for pts in self.segs:
            if all(q == cur for q in pts):
                continue
            if all(q == pts[-1] for q in pts[:-1]) or all(q == cur for q in pts[:-1]):
                pts = [pts[-1]]
            if len(pts) == 1 and kept and len(kept[-1]) == 1:
                before = kept[-2][-1] if len(kept) > 1 else self.start
                if pts[0] == before:
                    kept.pop()
                    cur = before
                    continue
            kept.append(pts)
            cur = pts[-1]
        if kept and kept[-1][-1] != self.start:
            kept.append([self.start])
        if len(kept) < 3 and not any(len(p) > 1 for p in kept):
            return
        self.out.moveTo(self.start)
        for pts in kept:
            if len(pts) == 1:
                self.out.lineTo(pts[0])
            else:
                self.out.qCurveTo(*pts)
        self.out.closePath()

    endPath = closePath


def to_tt(contours, err=0.5):
    tt = TTGlyphPen(None)
    pen = Cu2QuPen(Rounded(tt), max_err=err, reverse_direction=False)
    for contour in contours:
        if not contour:
            continue
        pen.moveTo((contour[0][0].real, contour[0][0].imag))
        for seg in contour:
            if len(seg) == 2:
                pen.lineTo((seg[1].real, seg[1].imag))
            else:
                for piece in with_extrema(cubic(seg)):
                    pen.curveTo(*((z.real, z.imag) for z in piece[1:]))
        pen.closePath()
    return tt.glyph()


def name_and_link(fb, K, family, style):
    """Separate legacy style groups, with a common typographic family and linked STAT axes."""
    suffix = style.replace("Italic", " Italic").strip()
    bold, italic, weight = K.weight == 700, K.italic, K.weight
    group = family + {300: " Light", 500: " Medium"}.get(weight, "")
    link = suffix if bold else "Italic" if italic else "Regular"
    ps = f"{family.replace(' ', '')}AgenTTF-{style}"
    fb.setupNameTable(
        {
            "familyName": group,
            "styleName": link,
            "fullName": f"{family} {suffix}",
            "typographicFamily": family,
            "typographicSubfamily": suffix,
            "psName": ps,
            "uniqueFontIdentifier": f"{VERSION};NTHC;{ps}",
            "version": f"Version {VERSION}",
            "manufacturer": MAKER,
            "vendorURL": URL,
            "copyright": f"Copyright 2026 {MAKER} ({URL})",
            "description": f"{family}, an original typeface from the Fable collection for agenTTF.",
            "designer": "Original design: Claude Fable 5.2; completion: GPT-6.3 Astra, for agenTTF",
            "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
            "licenseInfoURL": "https://openfontlicense.org/",
        },
        mac=False,
    )
    wght = {"name": style.removesuffix("Italic") or "Regular", "value": weight}
    ital = {"name": "Italic" if italic else "Roman", "value": int(italic)}
    if weight == 400:
        wght.update(flags=2, linkedValue=700)
    if not italic:
        ital.update(flags=2, linkedValue=1)
    buildStatTable(
        fb.font,
        [
            {"tag": "wght", "name": "Weight", "values": [wght]},
            {"tag": "ital", "name": "Italic", "values": [ital]},
        ],
        macNames=False,
    )
    fb.updateHead(
        fontRevision=float(VERSION), macStyle=int(bold) + 2 * italic, created=3880137600, modified=3880137600
    )
    fb.font.recalcTimestamp = False
    fb.setupOS2(
        version=4,
        usWeightClass=weight,
        fsType=0,
        achVendID="NTHC",
        fsSelection=128 + 32 * bold + int(italic) + 64 * (not bold and not italic),
        sTypoAscender=TOP,
        sTypoDescender=BOTTOM,
        sTypoLineGap=0,
        usWinAscent=TOP,
        usWinDescent=-BOTTOM,
        sCapHeight=K.cap,
        sxHeight=K.xh,
        yStrikeoutPosition=round(K.xh / 2),
        yStrikeoutSize=50,
        ySubscriptXSize=650,
        ySubscriptYSize=600,
        ySubscriptYOffset=75,
        ySuperscriptXSize=650,
        ySuperscriptYSize=600,
        ySuperscriptYOffset=350,
        usMaxContext=0 if K.mono else 2,
        usBreakChar=32,
        ulCodePageRange1=0b10010011,
        ulCodePageRange2=0,
    )
    p = fb.font["OS/2"].panose
    p.bFamilyType, p.bSerifStyle = 2, 2 if K.serif else 13 if K.display else 11
    p.bProportion, p.bLetterForm = (9 if K.mono else 3), (9 if italic else 2)
    p.bWeight = {300: 4, 400: 5, 500: 6, 700: 8}[weight]
    fb.setupPost(underlinePosition=-150, underlineThickness=50, isFixedPitch=int(K.mono), italicAngle=-K.slant)


def compile_face(family, style, weight, italic):
    """Compile one independent drawing, including fitted pairs or hinted terminal cells."""
    face = Face(family.removeprefix("Fable").lower().strip() or "display", weight, italic)
    K = face.K
    glyphs = face.draw(TEXT)
    growth = fit_text(K, glyphs)
    box = minus(rect(110, 0, 490, 680), rect(166, 56, 434, 624))
    outlines = {".notdef": to_tt(contours_of(box))}
    metrics = {".notdef": (600, 110)}
    cmap = {}

    def add(ch, contours, advance):
        name = cmap[ord(ch)] = glyph_name(ord(ch))
        g = outlines[name] = to_tt(contours)
        g.recalcBounds(None)
        metrics[name] = advance, getattr(g, "xMin", 0)
        if g.numberOfContours and not (0 <= g.xMin < g.xMax <= advance and BOTTOM <= g.yMin < g.yMax <= TOP):
            raise ValueError((family, style, ch, advance, (g.xMin, g.yMin, g.xMax, g.yMax)))
        return g

    for ch in TEXT:
        add(ch, glyphs[ch].contours, glyphs[ch].advance)
    if K.mono:
        grid = Grid(weight)
        for ch, contours in grid.outlines():
            grid.hint(add(ch, contours, MONO_ADVANCE), ch)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(outlines))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(
        ascent=TOP,
        descent=BOTTOM,
        lineGap=0,
        caretSlopeRise=1000 if italic else 1,
        caretSlopeRun=round(K.shear * 1000),
    )
    name_and_link(fb, K, family, style)
    fb.setupMaxp()
    font = fb.font
    font["gasp"] = newTable("gasp")
    font["gasp"].version = 1
    font["gasp"].gaspRange = {65535: 15}
    font["prep"] = newTable("prep")
    font["prep"].program = Program()
    prep = ["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]"]
    if K.mono:
        prep += ["PUSHB[] 4 3", "INSTCTRL[]"]
    else:
        add_kerning(font, glyphs, growth)
    font["prep"].program.fromAssembly(prep)
    font["maxp"].maxStackElements = 2
    font["maxp"].maxSizeOfInstructions = max(len(g.program.getBytecode()) for g in outlines.values())
    font["OS/2"].recalcUnicodeRanges(font)
    return font
