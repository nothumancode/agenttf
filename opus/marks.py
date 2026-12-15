"""Accents and the letters built from other letters."""

import unicodedata

from kit import Kit
from pen import Skel, Stroke, cut, ellipse, union
from roman import bowl_o

MARKS = {}


def mark(code):
    def register(fn):
        MARKS[code] = fn
        return fn
    return register


def taper_stroke(P, a, b, w0, w1, start=None, end="round"):
    sk = Skel(*a)
    sk.line(*b)
    length = abs(complex(*b) - complex(*a))
    return Stroke(sk, P.nib, width=lambda d, a0, a1: w0 + (w1 - w0) * min(1.0, a0 / length), start=start, end=end)


def dotr(P, scale=0.86):
    r = (0.62 * P.S + 24) * scale
    return r * 0.6, r * 0.5


def dot(P, x, y, scale=0.86):
    rx, ry = dotr(P, scale)
    return ellipse((x, y), rx, ry, rotate=P.angle + 6)


# Each mark is drawn centred on x = 0 with its lowest point near y = base.
# cap=True draws the flatter capital form.

@mark(0x0301)
def acute(P, base, cap=False):
    h = 150 if not cap else 118
    return union([taper_stroke(P, (-46, base + 4), (52, base + h), P.S * 0.36 + 6, P.S * 0.84 + 8,
                               start=("cut", P.angle + 4))])


@mark(0x0300)
def grave(P, base, cap=False):
    h = 150 if not cap else 118
    return union([taper_stroke(P, (46, base + 4), (-52, base + h), P.S * 0.36 + 6, P.S * 0.84 + 8,
                               start=("cut", -P.angle - 4))])


@mark(0x030B)
def hungarumlaut(P, base, cap=False):
    h = 150 if not cap else 118
    parts = []
    for dx in (-66, 66):
        parts.append(taper_stroke(P, (dx - 34, base + 4), (dx + 40, base + h), P.S * 0.32 + 6, P.S * 0.72 + 6,
                                  start=("cut", P.angle + 4)))
    return union(parts)


def chevron_mark(P, base, cap, up=True):
    h = 132 if not cap else 104
    w = 128 if not cap else 132
    thick, thin = P.S * 0.66 + 8, P.S * 0.36 + 6
    if up:
        a = Stroke(Skel(-w, base).line(0, base + h), P.nib, width=thin, start=("cut", 0))
        b = Stroke(Skel(0, base + h).line(w, base), P.nib, width=thick, end=("cut", 0))
        ink = union([a, b, ellipse((0, base + h - thin * 0.3), thin * 0.55)])
        return cut(ink, (0, base + h + 4), 0, (0, base))
    a = Stroke(Skel(-w, base + h).line(0, base), P.nib, width=thick, start=("cut", 0))
    b = Stroke(Skel(0, base).line(w, base + h), P.nib, width=thin, end=("cut", 0))
    ink = union([a, b, ellipse((0, base + thin * 0.3), thin * 0.55)])
    return cut(ink, (0, base - 4), 0, (0, base + h))


@mark(0x0302)
def circumflex(P, base, cap=False):
    return chevron_mark(P, base, cap, True)


@mark(0x030C)
def caron(P, base, cap=False):
    return chevron_mark(P, base, cap, False)


@mark(0x0308)
def dieresis(P, base, cap=False):
    rx, ry = dotr(P)
    gap = rx + 52 + P.grow * 0.3
    return union([dot(P, -gap, base + ry), dot(P, gap, base + ry)])


@mark(0x0307)
def dotaccent(P, base, cap=False):
    rx, ry = dotr(P)
    return union([dot(P, 0, base + ry)])


@mark(0x030A)
def ring(P, base, cap=False):
    r = 74 if not cap else 70
    nib = P.nib.__class__(P.S * 0.5 + 6, P.H * 0.9, P.angle, P.press)
    top = base + 2 * r if not cap else base + 2 * r - 10
    return union([bowl_o(P, 0, (base + top) / 2, r, top, base, k=0.56, nib=nib)])


@mark(0x0303)
def tilde(P, base, cap=False):
    w = 150
    h = 70 if not cap else 56
    sk = Skel(-w, base + 6)
    sk.to(-w / 2, base + h, 60, 0, 0.62)
    sk.to(w / 2, base + 6, 0, 0, 0.5)
    sk.to(w, base + h, 0, 60, 0.62)
    return union([Stroke(sk, P.nib, width=P.S * 0.46 + 10, start=("cut", 100), end=("cut", 100))])


@mark(0x0304)
def macron(P, base, cap=False):
    w = 140
    h = P.S * 0.44 + 10
    sk = Skel(-w, base + h / 2)
    sk.line(w, base + h / 2)
    return union([Stroke(sk, P.nib, width=h, start=("cut", 70), end=("cut", 70))])


@mark(0x0306)
def breve(P, base, cap=False):
    w = 118
    h = 110 if not cap else 90
    sk = Skel(-w, base + h)
    sk.to(0, base + (P.H * 0.9 + P.S * 0.4) / 2, -80, 0, 0.6)
    sk.to(w, base + h, 0, 80, 0.6)
    return union([Stroke(sk, P.nib, start=("cut", 0), end=("cut", 0),
                         width=lambda d, a0, a1: P.H * 0.9 + P.S * 0.36 * min(1, a0 / 90, a1 / 90))])


@mark(0x0327)
def cedilla(P, base, cap=False):
    k = Kit(P)
    sk = Skel(10, base + 40)
    sk.line(22, base - 62)
    sk.to(60, base - 140, -20, -90, 0.7)
    sk.to(-70, base - 210, -90, 196, 0.6)
    return union([Stroke(sk, P.nib, start=None, end=("cut", 100), mod=k.taper(end=0.3, length=80))])


@mark(0x0328)
def ogonek(P, base, cap=False):
    k = Kit(P)
    sk = Skel(0, base + 50)
    sk.to(-56, base - 110, -110, -80, 0.6)
    sk.to(60, base - 214, -80, 4, 0.6)
    return union([Stroke(sk, P.nib, start=None, end=("cut", 100), mod=k.taper(end=0.4, length=110))])


@mark(0x0326)
def commaaccent(P, base, cap=False):
    from common import comma_shape, note_r
    rx, ry = note_r(P, 0.8)
    return comma_shape(P, 0, base - ry - 70, 0.8)


def apostrophe_caron(P, x, top):
    from common import comma_shape, note_r
    rx, ry = note_r(P, 0.78)
    return comma_shape(P, x, top - ry, 0.78)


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
