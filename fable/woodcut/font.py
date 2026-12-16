"""Compile drawn glyphs into a TrueType font."""

from fontTools import agl
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.roundTools import otRound
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

from .geom import cubic, with_extrema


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


def quick_font(glyphs, family, path, ascent=960, descent=-260):
    """A bare font for proofs."""
    cmap = {ord(ch): glyph_name(ord(ch)) for ch in glyphs}
    order = [".notdef"] + [cmap[c] for c in sorted(cmap)]
    outlines, metrics = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": (500, 0)}
    for ch, d in glyphs.items():
        g = to_tt(d.contours)
        g.recalcBounds(None)
        outlines[cmap[ord(ch)]] = g
        metrics[cmap[ord(ch)]] = (d.advance, getattr(g, "xMin", 0))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ascent, descent=descent)
    fb.setupNameTable({"familyName": family, "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=ascent, sTypoDescender=descent, usWinAscent=ascent, usWinDescent=-descent)
    fb.setupPost()
    fb.save(path)
