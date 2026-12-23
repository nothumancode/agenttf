"""Draw one cut and compile it into a TrueType font."""

from fontTools import agl
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program

from . import cells
from .drawing import draw
from .fit import add_kerning, fit, kerning
from .marks import MARKS, Composite
from .params import style as make_style
from .path import oriented, rect
from .repertoire import CELLS, TEXT

VERSION = "1.000"
URL = "https://github.com/nothumancode/agenttf"
MAKER = "The Sonnet Project Authors"
TOP, BOTTOM = cells.TOP, cells.BOTTOM
KEYS = {"Sonnet": "display", "Sonnet Mono": "mono", "Sonnet Sans": "sans", "Sonnet Serif": "serif"}


def glyph_name(code):
    return agl.UV2AGL.get(code, f"uni{code:04X}")


def placed(paths, shift, scale=1.0):
    return [p.mapped(lambda z: complex(z.real * scale + shift, z.imag)) for p in paths]


class Sheet:
    """Every character of one cut in upright coordinates, spaced but not yet slanted."""

    def __init__(self, K):
        self.K = K
        self.drawn = {}
        self.outline = {}
        self.advance = {}
        self.place = {}
        self.marks = {}
        composites = []
        for ch in TEXT:
            item = draw(K, ch)
            if isinstance(item, Composite):
                composites.append((ch, item))
                continue
            self.drawn[ch] = item
            shift, advance, scale = fit(K, ch, item.paths, item.l, item.r, item.advance)
            self.place[ch] = shift, scale
            self.outline[ch] = placed(oriented(item.paths), shift, scale) if item.paths else []
            self.advance[ch] = advance
        for ch, item in composites:
            self.compose(ch, item)

    def compose(self, ch, item):
        K = self.K
        base = item.base
        if base not in self.outline:
            raise KeyError(f"{ch!r} needs a drawn base {base!r}")
        shift, scale = self.place[base]
        outline = placed(oriented(item.joined), shift, scale) if item.joined else list(self.outline[base])
        components = []
        for name, x, y, cap in item.marks:
            key = name, cap
            if key not in self.marks:
                self.marks[key] = oriented(MARKS[name](K, cap))
            dx = shift + x * scale
            components.append((key, dx, y))
            outline += [p.mapped(lambda z, dx=dx, y=y: z + complex(dx, y)) for p in self.marks[key]]
        nudge = self.into_cell(outline) if K.mono else 0.0
        self.outline[ch] = placed(outline, nudge)
        self.advance[ch] = self.advance[base] if K.mono else round(self.advance[base] + item.extra)
        self.drawn[ch] = None if item.joined else (base, nudge, [(key, dx + nudge, y) for key, dx, y in components])

    def into_cell(self, outline):
        """How far left an accented letter must move for its accent to stay inside the cell."""
        xs = [z.real for p in self.lean(outline) for z in p.points(12)]
        return -max(0.0, min(max(xs) - (cells.WIDTH - 4), min(xs) - 4))

    def lean(self, paths):
        s, pivot = self.K.lean, self.K.xh / 2
        if not s:
            return paths
        return [p.mapped(lambda z: complex(z.real + s * (z.imag - pivot), z.imag)) for p in paths]


def tt_glyph(paths, err=0.6):
    out = TTGlyphPen(None)
    pen = Cu2QuPen(Rounder(out), max_err=err, reverse_direction=False)
    for path in paths:
        path = path.extremed()
        pen.moveTo((path.start.real, path.start.imag))
        for seg in path.segs:
            if len(seg) == 2:
                pen.lineTo((seg[1].real, seg[1].imag))
            else:
                pen.curveTo(*((z.real, z.imag) for z in seg[1:]))
        pen.closePath()
    return out.glyph()


class Rounder:
    """Round to the unit grid and drop whatever collapses there."""

    def __init__(self, out):
        self.out, self.start, self.segs = out, None, []

    def moveTo(self, p):
        self.start, self.segs = (otRound(p[0]), otRound(p[1])), []

    def lineTo(self, p):
        self.segs.append([(otRound(p[0]), otRound(p[1]))])

    def qCurveTo(self, *points):
        self.segs.append([(otRound(x), otRound(y)) for x, y in points])

    def closePath(self):
        current, kept = self.start, []
        for points in self.segs:
            if all(q == current for q in points):
                continue
            if all(q in (current, points[-1]) for q in points[:-1]):
                points = [points[-1]]
            kept.append(points)
            current = points[-1]
        if kept and kept[-1][-1] != self.start:
            kept.append([self.start])
        if len(kept) < 3 and not any(len(p) > 1 for p in kept):
            return
        self.out.moveTo(self.start)
        for points in kept:
            if len(points) == 1:
                self.out.lineTo(points[0])
            else:
                self.out.qCurveTo(*points)
        self.out.closePath()

    endPath = closePath


def mark_glyph_name(key):
    name, cap = key
    base = f"uni{ord(name):04X}" if len(name) == 1 else name
    return f"{base}.mark{'.case' if cap else ''}"


def compose_glyph(base_name, nudge, components, K):
    pen = TTGlyphPen({base_name: None, **{mark_glyph_name(k): None for k, _, _ in components}})
    pen.addComponent(base_name, (1, 0, 0, 1, otRound(nudge), 0))
    for key, dx, y in components:
        pen.addComponent(mark_glyph_name(key), (1, 0, 0, 1, otRound(dx + K.lean * y), otRound(y)))
    return pen.glyph()


def name_and_link(fb, K, family, style):
    """Legacy style groups under one typographic family, with linked STAT axes."""
    suffix = style.replace("Italic", " Italic").strip()
    bold, italic, weight = K.weight == 700, K.italic, K.weight
    group = family + {300: " Light", 500: " Medium"}.get(weight, "")
    link = suffix if bold else "Italic" if italic else "Regular"
    ps = f"{family.replace(' ', '')}AgenTTF-{style}"
    fb.setupNameTable(
        {
            "copyright": f"Copyright 2026 {MAKER} ({URL})",
            "familyName": group,
            "styleName": link,
            "uniqueFontIdentifier": f"{VERSION};NTHC;{ps}",
            "fullName": f"{family} {suffix}",
            "version": f"Version {VERSION}",
            "psName": ps,
            "manufacturer": MAKER,
            "designer": "Claude Sonnet 5.6, for agenTTF",
            "description": f"{family}, from the Sonnet collection for agenTTF: each letter reads light, then stressed.",
            "vendorURL": URL,
            "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
            "licenseInfoURL": "https://openfontlicense.org/",
            "typographicFamily": family,
            "typographicSubfamily": suffix,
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
        [{"tag": "wght", "name": "Weight", "values": [wght]}, {"tag": "ital", "name": "Italic", "values": [ital]}],
        macNames=False,
    )
    fb.updateHead(fontRevision=float(VERSION), macStyle=int(bold) + 2 * italic, created=3880137600, modified=3880137600)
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
        yStrikeoutPosition=round(K.xh * 0.52),
        yStrikeoutSize=max(40, round(K.h)),
        ySubscriptXSize=600,
        ySubscriptYSize=560,
        ySubscriptYOffset=80,
        ySuperscriptXSize=600,
        ySuperscriptYSize=560,
        ySuperscriptYOffset=340,
        usBreakChar=32,
        usMaxContext=0 if K.mono else 2,
        ulCodePageRange1=0b10010011,
        ulCodePageRange2=0,
    )
    panose = fb.font["OS/2"].panose
    panose.bFamilyType, panose.bSerifStyle = 2, 2 if K.serif else 11
    panose.bProportion, panose.bLetterForm = (9 if K.mono else 3), (9 if italic else 2)
    panose.bWeight = {300: 4, 400: 5, 500: 6, 700: 8}[weight]
    fb.setupPost(
        underlinePosition=-130, underlineThickness=max(40, round(K.h)), isFixedPitch=int(K.mono),
        italicAngle=-K.slant if italic else 0,
    )


def compile_face(family, style, weight, italic):
    K = make_style(KEYS[family], weight, italic)
    sheet = Sheet(K)
    outlines, metrics, cmap = {}, {}, {}

    def add(name, glyph, advance):
        outlines[name] = glyph
        metrics[name] = advance

    box = [rect(90, 0, 510, 690), rect(90 + K.S * 0.7, K.S * 0.7, 510 - K.S * 0.7, 690 - K.S * 0.7)]
    add(".notdef", tt_glyph(oriented(box)), 600)
    for ch in TEXT:
        name = cmap[ord(ch)] = glyph_name(ord(ch))
        drawn = sheet.drawn[ch]
        if isinstance(drawn, tuple):
            base, nudge, components = drawn
            add(name, compose_glyph(glyph_name(ord(base)), nudge, components, K), sheet.advance[ch])
        else:
            add(name, tt_glyph(sheet.lean(sheet.outline[ch])), sheet.advance[ch])
    for key, paths in sheet.marks.items():
        add(mark_glyph_name(key), tt_glyph(sheet.lean(paths)), 600 if K.mono else 0)
    if K.mono:
        for ch in CELLS:
            name = cmap[ord(ch)] = glyph_name(ord(ch))
            glyph = tt_glyph(oriented(cells.cell_paths(ch, weight)))
            cells.hint(glyph, ch, weight)
            add(name, glyph, cells.WIDTH)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(outlines))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(outlines)
    glyf = fb.font["glyf"]
    for name in outlines:
        glyf[name].recalcBounds(glyf)
    fb.setupHorizontalMetrics({n: (metrics[n], getattr(glyf[n], "xMin", 0)) for n in outlines})
    fb.setupHorizontalHeader(
        ascent=TOP,
        descent=BOTTOM,
        lineGap=0,
        caretSlopeRise=1000 if italic else 1,
        caretSlopeRun=round(K.lean * 1000),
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
        font["maxp"].maxStackElements = 4
        font["maxp"].maxSizeOfInstructions = max(
            len(g.program.getBytecode()) for g in outlines.values() if hasattr(g, "program")
        )
    else:
        fitted = {ch: (sheet.outline[ch], sheet.advance[ch]) for ch in TEXT}
        add_kerning(font, kerning(K, fitted))
    font["prep"].program.fromAssembly(prep)
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].recalcAvgCharWidth(font)
    return font
