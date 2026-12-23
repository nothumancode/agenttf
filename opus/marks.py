"""Accents for all four voices, and how letters come apart into a base and its marks.

Each mark is drawn upright, centred on x = 0, with its lowest point at y (the marks below hang from
the baseline). cap=True draws the flatter form for capitals.
"""

import unicodedata

from outline import Oval, at, corner, path, poly, rect
from parts import dot
from signs import comma_at, line_cross, line_w, point_r, ray, wave

MARKS = {}


def mark(code):
    def register(fn):
        MARKS[code] = fn
        return fn
    return register


def pens(P):
    """Heavy and fine strokes of the marks: lighter than a stem, heavier in Mono for small sizes."""
    if P.drops:
        return P.S * .70 + 8, P.H * .72 + 6
    return P.S * .70 + (14 if P.mono else 11), P.S * .62 + (12 if P.mono else 9)


def tall(P, cap, h=150):
    return h * (.80 if cap else 1.0)


def struck(P, x, y, h, lean, heavy, fine):
    """An acute: fine where it leaves the letter, struck at its upper end."""
    if P.drops:
        length = (h * h + lean * lean) ** .5
        from outline import bearing
        return ray(P, x - lean / 2, y + fine * .3, bearing((0, 0), (lean, h)), length, fine, heavy)
    a, b = x - lean / 2, x + lean / 2
    lo, hi = heavy * .80, heavy * 1.16
    return poly((a - lo / 2, y), (a + lo / 2, y), (b + hi / 2, y + h), (b - hi / 2, y + h))


@mark(0x0301)
def acute(P, y, cap=False):
    heavy, fine = pens(P)
    return struck(P, 6, y, tall(P, cap), 96, heavy * 1.06, fine)


@mark(0x0300)
def grave(P, y, cap=False):
    heavy, fine = pens(P)
    return struck(P, 6, y, tall(P, cap), 96, heavy * 1.06, fine).mirror(0)


@mark(0x030B)
def hungarumlaut(P, y, cap=False):
    heavy, fine = pens(P)
    gap = 60 + .42 * P.S * (.8 if P.mono else 1)
    h = tall(P, cap, 146)
    return struck(P, -gap + 8, y, h, 70, heavy * .94, fine) | struck(P, gap + 8, y, h, 70, heavy * .94, fine)


def peak(P, y, h, wide, left, right):
    """A chevron pointing up, with a cut point: left and right are its strokes' horizontal widths."""
    flat = .55 * min(left, right) if P.drops else .62 * right
    a, b = -flat / 2, flat / 2
    inner = line_cross((-wide + left, y), (a + left, y + h), (wide - right, y), (b - right, y + h))
    return poly((-wide, y), (-wide + left, y), inner, (wide - right, y), (wide, y), (b, y + h), (a, y + h))


@mark(0x0302)
def circumflex(P, y, cap=False):
    heavy, fine = pens(P)
    wide = 118 + .25 * P.S
    if P.drops:
        return peak(P, y, tall(P, cap, 134), wide, fine * 1.25, heavy * 1.22)
    return peak(P, y, tall(P, cap, 134), wide, heavy * 1.18, heavy * 1.18)


@mark(0x030C)
def caron(P, y, cap=False):
    h = tall(P, cap, 134)
    return circumflex(P, y, cap).turn(0, y + h / 2)


@mark(0x0308)
def dieresis(P, y, cap=False):
    r = P.dot * (.92 if not P.mono else .96)
    gap = r + 40 + .16 * P.S
    return dot(P, -gap, y + r * .9, r) | dot(P, gap, y + r * .9, r)


@mark(0x0307)
def dotaccent(P, y, cap=False):
    r = P.dot
    return dot(P, 0, y + r * .9, r)


@mark(0x030A)
def ring(P, y, cap=False):
    heavy, fine = pens(P)
    r = (70 if not cap else 64) + .16 * P.S
    side, lid = min(heavy * .74, r * .46), min(fine * (.95 if P.drops else .80), r * .42)
    cy = y + r * .96
    return Oval.mid(0, cy, r, r * .96).shape - Oval.mid(0, cy, r - side, r * .96 - lid, P.turn * .8).shape


@mark(0x0303)
def tilde(P, y, cap=False):
    heavy, fine = pens(P)
    w = 268 + .4 * P.S
    t = heavy * (.80 if P.drops else .86)
    rise = 40 if not cap else 34
    ink = wave(P, w, 0, rise, t)
    return ink.move(-w / 2, y - ink.bounds[1])


@mark(0x0304)
def macron(P, y, cap=False):
    heavy, _ = pens(P)
    w = 128 + .2 * P.S
    return rect(-w, y, w, y + heavy * (.62 if P.drops else .80))


@mark(0x0306)
def breve(P, y, cap=False):
    heavy, fine = pens(P)
    w, h = 112 + .22 * P.S, tall(P, cap, 118)
    t = heavy * (.92 if P.drops else .86)
    end = fine * (1.0 if P.drops else 1.12)
    lean = .10 * w if P.drops else 0
    return path(corner(-w, y + h, None, 274), at(0, y, 0), corner(w, y + h, 86, None), corner(w - end, y + h, None, 266),
                at(lean, y + t, 180), corner(-w + end, y + h, 94, None))


@mark(0x0327)
def cedilla(P, y, cap=False):
    heavy, fine = (stroke * (1 - (.0015 if P.drops else .0042) * max(P.grow, 0)) for stroke in pens(P))
    neck = fine * (1.3 if P.drops else 1.0)
    r = 62 + .10 * P.S + .35 * max(P.grow, 0)
    side = min(heavy * .98, r * .86)
    b = y - 196
    thin = fine * (1.05 if P.drops else .92)
    return path(corner(-neck * .5, y + 8), corner(neck * .5, y + 8), corner(neck * .42, y - 46, None, 356), at(r, y - 118, 270),
                at(-14, b, 180), corner(-r - 14, b + 16, 160, None), corner(-r - 14, b + 16 + thin, None, 340), at(-14, b + thin, 0),
                at(r - side, y - 118, 90), corner(-neck * .52, y - 46 - thin * .8, 176, None))


@mark(0x0328)
def ogonek(P, y, cap=False):
    heavy, fine = pens(P)
    b = y - 190
    thin = fine * (1.05 if P.drops else .95)
    left = -66 - .20 * max(P.grow, 0)
    inner = left + heavy * (.96 - .0016 * max(P.grow, 0))
    end = max(84, inner + 58)
    return path(corner(heavy * .5, y + 20), corner(-heavy * .55, y + 20, None, 226), at(left, y - 104, 270), at(16, b, 0),
                corner(end, b + 20, 24, None), corner(end, b + 20 + thin, None, 204), at(max(26, inner + 8), b + thin, 180),
                at(inner, y - 98, 90), corner(heavy * .5, y + 20, 50, None))


@mark(0x0326)
def commaaccent(P, y, cap=False):
    r = point_r(P) * .84
    return comma_at(P, 6, y - 52 - r * .87, r, 2.5 - .013 * max(P.grow, 0))


def apostrophe_caron(P, top, bar=None):
    """The caron of d, l, L and t: a comma set beside the letter's head. Over the bar of a t it
    stands higher and, where that is not enough, falls less far."""
    r = point_r(P) * .84
    if bar is None:
        return comma_at(P, 0, top - r * .9, r)
    y = min(bar + 3.05 * r, P.asc - r * .9)
    return comma_at(P, 0, y, r, (y - bar) / r)


SPACING = {
    "\u00b4": 0x0301, "\u0060": 0x0300, "\u02dd": 0x030B, "\u02c6": 0x0302, "\u02c7": 0x030C, "\u00a8": 0x0308,
    "\u02d9": 0x0307, "\u02da": 0x030A, "\u02dc": 0x0303, "\u00af": 0x0304, "\u02d8": 0x0306, "\u00b8": 0x0327,
    "\u02db": 0x0328,
}

ABOVE = {0x0300, 0x0301, 0x0302, 0x0303, 0x0304, 0x0306, 0x0307, 0x0308, 0x030A, 0x030B, 0x030C}

EXTRA = "ĄąĘęĎďŤťŮůŐőŰűĐđȘșȚțŢţĹĺĽľĖėĮįŲųĢģĶķĻļŅņŴŵŶŷẀẁẂẃẄẅỲỳ"


def decompose(ch):
    nfd = unicodedata.normalize("NFD", ch)
    if len(nfd) < 2:
        return None
    return nfd[0], [ord(m) for m in nfd[1:]]
