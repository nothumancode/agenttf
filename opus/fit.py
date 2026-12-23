"""Fitting: every glyph keeps its ink inside its advance, and kerning restores the drawn fit.

The box makes a style boundary (roman next to italic, where no kerning applies) safe. Kerning
then gives the overhangs back pair by pair, never closer than CLEARANCE units of white.
"""

import unicodedata
from math import ceil, floor, inf, sqrt

from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import RecordingPen

CLEARANCE = 20
MARGIN = 4
GIVE_BACK = 13
STEP = 8
LO, HI = -440, 1240
BANDS = (HI - LO) // STEP


def given_back(grown):
    """How much of each box kerning gives back: all of a lowercase letter's overhang (and J's
    tail), and for other glyphs only what an accent adds beyond the bare letter."""
    out = {}
    for ch, sides in grown.items():
        base = unicodedata.normalize("NFD", ch)[0]
        if base.islower() or base in "ßƒJ":
            keep = (0, 0)
        elif base != ch and base in grown:
            keep = grown[base]
        else:
            keep = sides
        out[ch] = tuple(v - k if v - k >= GIVE_BACK else 0 for v, k in zip(sides, keep))
    return out


def boxed(glyphs):
    """Widen each glyph so its ink sits within [0, advance]; return the widening per side."""
    out, grown = {}, {}
    for ch, (adv, ink) in glyphs.items():
        if not ink.bounds or ink.bounds == (0, 0, 0, 0):
            out[ch] = (adv, ink)
            grown[ch] = (0, 0)
            continue
        x0, _, x1, _ = ink.bounds
        # half a unit of room, so rounding the points to the grid cannot carry ink over the edge
        dl = max(0, ceil(.5 - x0))
        dr = max(0, ceil(x1 + .5 - adv))
        out[ch] = (adv + dl + dr, ink.transform(1, 0, 0, 1, dl, 0) if dl else ink)
        grown[ch] = (dl, dr)
    return out, grown


def _polylines(ink):
    rec = RecordingPen()
    ink.draw(rec)
    lines, cur, p0 = [], [], None
    for op, args in rec.value:
        if op == "moveTo":
            cur = [args[0]]
            p0 = args[0]
        elif op == "lineTo":
            cur.append(args[0])
            p0 = args[0]
        elif op == "curveTo":
            a, b, c = args
            for i in range(1, 9):
                t = i / 8
                m = 1 - t
                cur.append((m ** 3 * p0[0] + 3 * m * m * t * a[0] + 3 * m * t * t * b[0] + t ** 3 * c[0],
                            m ** 3 * p0[1] + 3 * m * m * t * a[1] + 3 * m * t * t * b[1] + t ** 3 * c[1]))
            p0 = c
        elif op == "qCurveTo":
            for a, c in decomposeQuadraticSegment(args):
                for i in range(1, 7):
                    t = i / 6
                    m = 1 - t
                    cur.append((m * m * p0[0] + 2 * m * t * a[0] + t * t * c[0],
                                m * m * p0[1] + 2 * m * t * a[1] + t * t * c[1]))
                p0 = c
        elif op in ("closePath", "endPath"):
            if cur:
                lines.append(cur + [cur[0]])
            cur = []
    return lines


def profile(ink):
    """Leftmost and rightmost ink in each horizontal band."""
    left, right = [inf] * BANDS, [-inf] * BANDS
    for line in _polylines(ink):
        for (xa, ya), (xb, yb) in zip(line, line[1:]):
            if ya > yb:
                xa, ya, xb, yb = xb, yb, xa, ya
            i0 = max(0, floor((ya - LO) / STEP))
            i1 = min(BANDS - 1, floor((yb - LO) / STEP))
            for i in range(i0, i1 + 1):
                y0, y1 = LO + i * STEP, LO + (i + 1) * STEP
                if yb - ya < 1e-9:
                    xs = (xa, xb)
                else:
                    ta, tb = max(0.0, (y0 - ya) / (yb - ya)), min(1.0, (y1 - ya) / (yb - ya))
                    xs = (xa + (xb - xa) * ta, xa + (xb - xa) * tb)
                lo_, hi_ = min(xs), max(xs)
                if lo_ < left[i]:
                    left[i] = lo_
                if hi_ > right[i]:
                    right[i] = hi_
    return left, right


def dilate(right, radius):
    """The right profile pushed out by a disc: the reach of `radius` units of white."""
    reach = []
    for k in range(ceil(radius / STEP) + 2):
        dy = max(0, (k - 1) * STEP)
        if dy <= radius:
            reach.append((k, sqrt(radius * radius - dy * dy)))
    out = [-inf] * BANDS
    for i, x in enumerate(right):
        if x == -inf:
            continue
        for k, dx in reach:
            for j in (i - k, i + k):
                if 0 <= j < BANDS and x + dx > out[j]:
                    out[j] = x + dx
    return out


class Fitter:
    def __init__(self, glyphs, clearance=CLEARANCE + MARGIN):
        self.adv = {ch: adv for ch, (adv, _) in glyphs.items()}
        self.left, self.reach, self.span = {}, {}, {}
        for ch, (adv, ink) in glyphs.items():
            if ch.isspace() or not ink.bounds or ink.bounds == (0, 0, 0, 0):
                continue
            left, right = profile(ink)
            self.left[ch] = [(i, x) for i, x in enumerate(left) if x < inf]
            self.reach[ch] = dilate(right, clearance)
            x0, _, x1, _ = ink.bounds
            self.span[ch] = (x0, x1 + clearance)

    def floor(self, a, b):
        """The smallest kern that keeps b clear of a."""
        reach, adv = self.reach[a], self.adv[a]
        need = -inf
        for i, x in self.left[b]:
            r = reach[i]
            if r - x > need:
                need = r - x
        return need - adv

    def bound(self, a, b):
        return self.span[a][1] - self.span[b][0] - self.adv[a]
