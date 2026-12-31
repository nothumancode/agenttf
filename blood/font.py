"""Produce a static TrueType face from the drawings."""

from unicodedata import normalize

from fontTools import agl
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.filterPen import FilterPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program

from . import terminal
from .design import Design
from .latin import accent, draw_base
from .pen import box, cut, diagonal, move
from .repertoire import CELLS, TEXT
from .signs import rule
from .spacing import apply_kerning, fit_outline
from .styles import FAMILY_VERSIONS
from .terminal import BOTTOM, CELL, TOP

HOME = "https://github.com/nothumancode/agenttf"
MAKER = "The Blood Project Authors"
COPYRIGHT = f"Copyright 2026 {MAKER} ({HOME})"


class GridPen(FilterPen):
    """Collapse zero-length segments introduced by rounding intersections to font units."""

    def moveTo(self, pt):
        self.point = tuple(map(otRound, pt))
        self._outPen.moveTo(self.point)

    def lineTo(self, pt):
        end = tuple(map(otRound, pt))
        if end != self.point:
            self._outPen.lineTo(end)
            self.point = end

    def qCurveTo(self, *points):
        nodes = [tuple(map(otRound, pt)) for pt in points]
        if all(q in (self.point, nodes[-1]) for q in nodes[:-1]):
            self.lineTo(nodes[-1])
        else:
            self._outPen.qCurveTo(*nodes)
            self.point = nodes[-1]


def quadratic(shape):
    shape.simplify(clockwise=True)
    pen = TTGlyphPen(None)
    shape.draw(Cu2QuPen(GridPen(pen), max_err=0.5))
    return pen.glyph()


SIDE_CARONS = "Ľľďť"


def add_side_carons(d, glyphs, advances, cmap):
    """Fit a short, separately drawn caron alongside the ascender, including in Mono."""
    t = rule(d)
    y = d.x + 56
    stroke = diagonal(0, 38, t * 0.578, 0, d.asc - y + 8, t * 0.934)
    stroke = stroke.transform(skewX=d.lean)
    mark = quadratic(move(stroke, -stroke.bounds[0]))
    span = max(x for x, _ in mark.coordinates)
    glyphs["caron.alt"] = mark
    advances["caron.alt"] = CELL if d.mono else 0
    for ch in SIDE_CARONS:
        code = ord(ch)
        name = cmap[code] = agl.UV2AGL.get(code, f"uni{code:04X}")
        base = cmap[ord(normalize("NFD", ch)[0])]
        points = glyphs[base].coordinates
        left = min(x for x, _ in points)
        ascender = max(x for x, u in points if u > d.x + 1)
        gap = 41 if d.mono else 54
        scale, dx = 1, 0
        if d.mono:
            scale = min(1, (CELL - 52 - gap - span) / (ascender - left))
            dx = min(0, round(CELL - 26 - span - gap - scale * ascender))
        pen = TTGlyphPen(glyphs)
        x = round(scale * ascender + dx) + gap
        pen.addComponent(base, (scale, 0, 0, 1, dx, 0))
        pen.addComponent("caron.alt", (1, 0, 0, 1, x, y))
        glyphs[name] = pen.glyph()
        advances[name] = CELL if d.mono else max(advances[base], x + span + 34 - round(d.lean * (y - d.x / 2)))


def draw_set(d):
    plain = {c: draw_base(d, c) for c in TEXT if len(normalize("NFD", c)) == 1}
    for ch in TEXT:
        if ch in SIDE_CARONS:
            continue
        parts = normalize("NFD", ch)
        if len(parts) == 1:
            shape = plain[ch]
        else:
            base = plain[{"i": "ı", "j": "ȷ"}.get(parts[0], parts[0]) if ch != "į" else "i"]
            shape = accent(d, ch, base)
        placed, advance = fit_outline(d, ch, shape, plain[parts[0]])
        yield ch, quadratic(placed), advance
    if d.mono:
        for ch in CELLS:
            g = quadratic(terminal.drawing(d, ch))
            terminal.hint(d, ch, g)
            yield ch, g, CELL


def names(builder, d, style):
    # Keep legacy Regular, Italic, Bold, Bold Italic linking, with Light and
    # Medium as their own pairs. Modern menus see the one eight-cut family.
    family, weight, italic = d.family, d.weight, d.italic
    version = FAMILY_VERSIONS[family]
    label = style.replace("Italic", " Italic").strip()
    group = family + {300: " Light", 500: " Medium"}.get(weight, "")
    ps = f"{family.replace(' ', '')}AgenTTF-{style}"
    builder.setupNameTable(
        {
            "copyright": COPYRIGHT,
            "familyName": group,
            "styleName": label if weight == 700 else "Italic" if italic else "Regular",
            "uniqueFontIdentifier": f"{version};NTHC;{ps}",
            "fullName": f"{family} {label}",
            "version": "Version " + version,
            "psName": ps,
            "manufacturer": MAKER,
            "designer": "The Blood Project Authors for agenTTF",
            "description": f"{family} is an original typeface inspired by the Blood programming language.",
            "vendorURL": HOME,
            "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
            "licenseInfoURL": "https://openfontlicense.org/",
            "typographicFamily": family,
            "typographicSubfamily": label,
        },
        mac=False,
    )
    w = {"name": style.removesuffix("Italic") or "Regular", "value": weight}
    i = {"name": "Italic" if italic else "Roman", "value": int(italic)}
    if weight == 400:
        w.update(flags=2, linkedValue=700)
    if not italic:
        i.update(flags=2, linkedValue=1)
    buildStatTable(
        builder.font,
        [
            {"tag": "wght", "name": "Weight", "values": [w]},
            {"tag": "ital", "name": "Italic", "values": [i]},
        ],
        macNames=False,
    )


def metadata(builder, d, style):
    italic, bold = d.italic, d.weight == 700
    names(builder, d, style)
    builder.updateHead(
        fontRevision=float(FAMILY_VERSIONS[d.family]),
        created=3881433600,
        modified=3881433600,
        macStyle=int(bold) + 2 * italic,
    )
    builder.font.recalcTimestamp = False
    builder.setupOS2(
        version=4,
        fsType=0,
        achVendID="NTHC",
        usWeightClass=d.weight,
        fsSelection=128 + int(italic) + 32 * bold + 64 * (not italic and not bold),
        sTypoAscender=TOP,
        sTypoDescender=BOTTOM,
        sTypoLineGap=0,
        usWinAscent=TOP,
        usWinDescent=-BOTTOM,
        sCapHeight=d.cap,
        sxHeight=d.x,
        yStrikeoutPosition=round(d.x * 0.535),
        yStrikeoutSize=max(38, round(d.h * 0.89)),
        ySubscriptXSize=600,
        ySubscriptYSize=610,
        ySubscriptYOffset=120,
        ySuperscriptXSize=600,
        ySuperscriptYSize=610,
        ySuperscriptYOffset=357,
        usBreakChar=32,
        usMaxContext=0 if d.mono else 2,
        ulCodePageRange1=147,
        ulCodePageRange2=0,
    )
    panose = builder.font["OS/2"].panose
    panose.bFamilyType = 2
    panose.bSerifStyle = 2 if d.serif else 11
    panose.bProportion = 9 if d.mono else 6 if d.display else 3
    panose.bWeight = (4, 5, 6, 8)[d.index]
    panose.bLetterForm = 9 if italic else 2
    builder.setupPost(
        italicAngle=-d.angle,
        underlinePosition=-137,
        underlineThickness=d.choose(61, 83, 60, 45),
        isFixedPitch=int(d.mono),
    )


def compile_face(family, style, weight, italic):
    d = Design(family, weight, italic)
    missing = cut(box(88, 0, 512, 692), box(144, 56, 456, 636))
    glyphs, advances, cmap = {".notdef": quadratic(missing)}, {".notdef": CELL}, {}
    for ch, glyph, width in draw_set(d):
        code = ord(ch)
        name = agl.UV2AGL.get(code, f"uni{code:04X}")
        cmap[code] = name
        glyphs[name] = glyph
        advances[name] = width
    add_side_carons(d, glyphs, advances, cmap)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    metrics = {name: (advances[name], getattr(g, "xMin", 0)) for name, g in glyphs.items()}
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(
        ascent=TOP,
        descent=BOTTOM,
        lineGap=0,
        caretSlopeRise=1000 if d.italic else 1,
        caretSlopeRun=round(d.lean * 1000),
    )
    metadata(fb, d, style)
    fb.setupMaxp()
    font = fb.font
    font["gasp"] = newTable("gasp")
    font["gasp"].version = 1
    font["gasp"].gaspRange = {65535: 15}
    font["prep"] = newTable("prep")
    font["prep"].program = Program()
    prep = ["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]"]
    if d.mono:
        prep += ["PUSHB[] 4 3", "INSTCTRL[]"]
        font["maxp"].maxStackElements = 4
        font["maxp"].maxSizeOfInstructions = max(
            len(g.program.getBytecode()) for g in glyphs.values() if hasattr(g, "program")
        )
    else:
        apply_kerning(d, font)
    font["prep"].program.fromAssembly(prep)
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].recalcAvgCharWidth(font)
    return font
