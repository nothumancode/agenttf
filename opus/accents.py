"""Accents for Opus Mono, Sans and Serif, and how they sit on their letters."""

import unicodedata
from math import radians, tan

from pen import Skel, Stroke, cut, ellipse, minus, union
from strokes import Tk

MARKS = {}


def mark(code):
    def register(fn):
        MARKS[code] = fn
        return fn
    return register


def mark_w(P):
    """The stroke weight of a mark: lighter than a stem, heavier in Mono for small sizes."""
    return P.S * (0.74 if P.mono else 0.68 if P.sans else 0.62) + (14 if P.mono else 10)


def slanted(P, a, b, w0, w1, start=("cut", 0), end="round"):
    sk = Skel(*a)
    sk.line(*b)
    length = abs(complex(*b) - complex(*a))
    return Stroke(sk, P.nib, width=lambda d, a0, a1: w0 + (w1 - w0) * min(1.0, a0 / length), start=start, end=end)


def acute_ink(P, base, cap, dx=0.0):
    h = (142 if not cap else 112) + (8 if P.mono else 0)
    w = mark_w(P)
    if P.serif:
        return union([slanted(P, (dx - 44, base + 2), (dx + 50, base + h), w * 0.42, w * 1.24, start=("cut", 0))])
    ink = slanted(P, (dx - 40, base), (dx + 44, base + h), w * 0.8, w * 1.08, start=("cut", 0), end=("cut", 90 + 64))
    return union([ink])


@mark(0x0301)
def acute(P, base, cap=False):
    return acute_ink(P, base, cap)


@mark(0x0300)
def grave(P, base, cap=False):
    ink = acute_ink(P, base, cap)
    return ink.transform(-1, 0, 0, 1, 0, 0) if P.slant == 0 else _mirror(P, ink)


def _mirror(P, ink):
    t = tan(radians(P.slant))
    pivot = P.xh / 2
    return ink.transform(1, 0, -t, 1, t * pivot, 0).transform(-1, 0, 0, 1, 0, 0).transform(1, 0, t, 1, -t * pivot, 0)


@mark(0x030B)
def hungarumlaut(P, base, cap=False):
    gap = 58 + max(P.grow, 0) * 0.6 + min(P.grow, 0) * 0.25
    return union([acute_ink(P, base, cap, -gap), acute_ink(P, base, cap, gap)])


def chevron_mark(P, base, cap, up=True):
    h = (128 if not cap else 100) + (6 if P.mono else 0)
    wid = (126 if not cap else 132) + P.grow * 0.2
    w = mark_w(P)
    thick, thin = (w * 1.0, w * 0.86) if not P.serif else (w * 1.1, w * 0.52)
    k = Tk(P)
    if up:
        a = k.line((-wid, base), (0, base + h), thin, start=("cut", 0))
        b = k.line((0, base + h), (wid, base), thick, end=("cut", 0))
        ink = union([a, b, ellipse((0, base + h - thin * 0.3), thin * 0.52)])
        return cut(cut(ink, (0, base + h + 2), 0, (0, base)), (0, base), 0, (0, base + h))
    a = k.line((-wid, base + h), (0, base), thick, start=("cut", 0))
    b = k.line((0, base), (wid, base + h), thin, end=("cut", 0))
    ink = union([a, b, ellipse((0, base + thin * 0.3), thin * 0.52)])
    return cut(cut(ink, (0, base - 2), 0, (0, base + h)), (0, base + h), 0, (0, base))


@mark(0x0302)
def circumflex(P, base, cap=False):
    return chevron_mark(P, base, cap, True)


@mark(0x030C)
def caron(P, base, cap=False):
    return chevron_mark(P, base, cap, False)


def mdot(P, x, y, scale=1.0):
    return Tk(P).dot(x, y, scale=scale * (1.02 if P.mono else 0.94))


def mdot_r(P, scale=1.0):
    return Tk(P).dot_r(scale * (1.02 if P.mono else 0.94))


@mark(0x0308)
def dieresis(P, base, cap=False):
    rx, ry = mdot_r(P)
    gap = rx + (62 if not P.mono else 66) + P.grow * 0.3
    return union([mdot(P, -gap, base + ry), mdot(P, gap, base + ry)])


@mark(0x0307)
def dotaccent(P, base, cap=False):
    rx, ry = mdot_r(P)
    return union([mdot(P, 0, base + ry)])


@mark(0x030A)
def ring(P, base, cap=False):
    r = (74 if not cap else 68) + P.grow * 0.3
    w = mark_w(P)
    top = base + 2 * r if not cap else base + 2 * r - 6
    ry = (top - base) / 2
    side = min(w * 0.8, r * 0.42)
    lid = min(P.H * 0.9 if P.serif else side * 0.86, ry * 0.4)
    return minus(ellipse((0, base + ry), r, ry), ellipse((0, base + ry), r - side, ry - lid))


@mark(0x0303)
def tilde(P, base, cap=False):
    w = 150 + P.grow * 0.2
    h = (64 if not cap else 52)
    sk = Skel(-w, base + 8)
    sk.to(-w / 2, base + h, 56, 0, 0.62, 0.62)
    sk.to(w / 2, base + 8, 0, 0, 0.5, 0.5)
    sk.to(w, base + h, 0, 56, 0.62, 0.62)
    t = mark_w(P) * (0.84 if not P.serif else 0.7)
    return union([Stroke(sk, P.nib, width=t, start=("cut", 90), end=("cut", 90))])


@mark(0x0304)
def macron(P, base, cap=False):
    k = Tk(P)
    w = 140 + P.grow * 0.3
    h = mark_w(P) * (0.78 if not P.serif else 0.62)
    return k.rect(-w, base, w, base + h)


@mark(0x0306)
def breve(P, base, cap=False):
    w = 120 + P.grow * 0.2
    h = (106 if not cap else 86)
    t = mark_w(P)
    thin = t * (0.7 if not P.serif else 0.5)
    sk = Skel(-w, base + h)
    sk.to(0, base + thin / 2, -86, 0, 0.6, 0.6)
    sk.to(w, base + h, 0, 86, 0.6, 0.6)
    return union([Stroke(sk, P.nib, start=("cut", 0), end=("cut", 0),
                         width=lambda d, a0, a1: thin + (t * 0.96 - thin) * min(1, a0 / 90, a1 / 90))])


@mark(0x0327)
def cedilla(P, base, cap=False):
    k = Tk(P)
    t = mark_w(P) * (0.86 if not P.serif else 0.8)
    sk = Skel(8, base + 40)
    sk.line(16, base - 60)
    sk.to(60, base - 132, -30, -90, 0.7, 0.6)
    sk.to(-64, base - 200, -90, 196, 0.6, 0.6)
    return union([Stroke(sk, P.nib, start=None, end=("cut", 100), width=t, mod=k.taper(end=0.2, length=70))])


@mark(0x0328)
def ogonek(P, base, cap=False):
    k = Tk(P)
    t = mark_w(P) * (0.92 if not P.serif else 0.86)
    sk = Skel(0, base + 40)
    sk.to(-46, base - 96, -104, -84, 0.6, 0.6)
    sk.to(42, base - 178, -84, 8, 0.6, 0.6)
    return union([Stroke(sk, P.nib, start=None, end=("cut", 100), width=t, mod=k.taper(end=0.4, length=100))])


@mark(0x0326)
def commaaccent(P, base, cap=False):
    from signs import comma_shape, dot_r
    f = 0.7 if P.mono else 0.8
    rx, ry = dot_r(P, f)
    return comma_shape(P, 0, base - ry - 56, f)


def apostrophe_caron(P, x, top):
    from signs import comma_shape, dot_r
    rx, ry = dot_r(P, 0.8)
    return comma_shape(P, x, top - ry, 0.8)


SPACING = {
    "\u00b4": 0x0301, "\u0060": 0x0300, "\u02dd": 0x030B, "\u02c6": 0x0302, "\u02c7": 0x030C, "\u00a8": 0x0308,
    "\u02d9": 0x0307, "\u02da": 0x030A, "\u02dc": 0x0303, "\u00af": 0x0304, "\u02d8": 0x0306, "\u00b8": 0x0327,
    "\u02db": 0x0328,
}

ABOVE = {0x0300, 0x0301, 0x0302, 0x0303, 0x0304, 0x0306, 0x0307, 0x0308, 0x030A, 0x030B, 0x030C}


def decompose(ch):
    nfd = unicodedata.normalize("NFD", ch)
    if len(nfd) < 2:
        return None
    return nfd[0], [ord(m) for m in nfd[1:]]
