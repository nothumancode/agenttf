"""Italic Opus: a true cursive drawn upright, then slanted with its own nib and spacing.

The italic keeps the roman's phrasing but lets it run: a hairline upbeat enters each
stem, the stems are cut by the nib, and almost every baseline stroke leaves with a
rising release into the next letter.
"""

from math import radians, tan

from kit import Glyph, Kit
from pen import C, Skel, Stroke, cut, union
from roman import bowl_o, counter

SCALE = 1.0
SPACE = 0.84
GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def ic(P):
    return counter(P) * 0.9


def reach(P):
    return 0.4 * P.S + 86


def istem(k, x, top, bottom, head="entry", foot="exit", w=None, rise=None, tail=None):
    """An italic stem: a hairline upbeat into a nib-cut head, a release at the foot."""
    P = k.P
    w = w or P.S
    nib = P.nib
    parts = []
    sk = Skel(x, top + 120)
    if foot == "exit":
        r = tail or reach(P)
        rise = rise if rise is not None else 0.2 * P.xh
        knee = bottom + 0.24 * P.xh + w * 0.2
        sk.line(x, knee)
        sk.to(x + w * 0.5 + 34, bottom - P.ov * 0.7 + nib.width(0) / 2, -90, 0, 0.62, 0.62)
        sk.to(x + w * 0.5 + r, bottom + rise, 0, 58, 0.55, 0.45)
        st = Stroke(sk, nib, end=("cut", 148), mod=k.taper(end=0.24, length=P.S * 0.6 + 50))
    elif foot == "flat":
        sk.line(x, bottom)
        st = Stroke(sk, nib, end=("cut", 0), width=lambda d, a0, a1: w)
    else:
        sk.line(x, bottom)
        st = Stroke(sk, nib, width=lambda d, a0, a1: w)
    parts.append(st)
    if head == "entry":
        sk = Skel(x - w / 2 - 70, top - 0.26 * P.xh)
        sk.to(x - w / 2 + w * 0.3, top - w * 0.2, 36, 58, 0.6)
        parts.append(Stroke(sk, nib, width=lambda d, a0, a1: P.H * (0.75 + 0.35 * min(1, a0 / 60)), end=("cut", P.angle)))
    ink = union(parts)
    if head in ("entry", "cut"):
        slope = tan(radians(P.angle))
        ink = cut(ink, (x + w / 2, top + 6), P.angle, (x, top - 200))
    return ink


def i_arch(k, x0, x1, branch=0.5, foot="exit"):
    """The italic shoulder springs low from the stem and falls as the next downstroke."""
    P = k.P
    nib = P.nib
    wt = nib.width(0)
    xm = x0 + (x1 - x0) * 0.56
    sk = Skel(x0 + P.S * 0.12, P.xh * branch)
    sk.to(xm, P.xh + P.ov * 0.6 - wt / 2, 70, 0, 0.62, 0.56)
    sk.to(x1, P.xh * 0.6, 0, -90, 0.58, 0.68)
    if foot == "exit":
        r = reach(P)
        knee = 0.24 * P.xh + P.S * 0.2
        sk.line(x1, knee)
        sk.to(x1 + P.S * 0.5 + 34, -P.ov * 0.7 + nib.width(0) / 2, -90, 0, 0.62, 0.62)
        sk.to(x1 + P.S * 0.5 + r, 0.2 * P.xh, 0, 58, 0.55, 0.45)
        return Stroke(sk, nib, end=("cut", 148), mod=k.taper(end=0.24, length=P.S * 0.6 + 50))
    sk.line(x1, 0)
    return Stroke(sk, nib, end=("cut", 0))


@glyph("n")
def n(P):
    k = Kit(P)
    S = P.S
    c = ic(P)
    x0, x1 = S / 2, S * 1.5 + c
    return Glyph([istem(k, x0, P.xh, 0, foot="flat"), i_arch(k, x0, x1)], 0, x1 + S / 2 + reach(P), (1.0, 0.1),
                 anchor=(x0 + x1) / 2)


@glyph("m")
def m(P):
    k = Kit(P)
    S = P.S
    c = ic(P) * 0.84
    x0, x1, x2 = S / 2, S * 1.5 + c, S * 2.5 + 2 * c
    return Glyph([istem(k, x0, P.xh, 0, foot="flat"), i_arch(k, x0, x1, foot="flat"), i_arch(k, x1, x2, 0.52)],
                 0, x2 + S / 2 + reach(P), (1.0, 0.1), anchor=x1)


@glyph("h")
def h(P):
    k = Kit(P)
    S = P.S
    c = ic(P)
    x0, x1 = S / 2, S * 1.5 + c
    return Glyph([istem(k, x0, P.asc, 0, head="cut", foot="flat"), i_arch(k, x0, x1)], 0, x1 + S / 2 + reach(P),
                 (1.0, 0.1), anchor=(x0 + x1) / 2)


@glyph("i")
def i(P):
    k = Kit(P)
    S = P.S
    x0 = S / 2
    return Glyph([istem(k, x0, P.xh, 0), k.dot(x0 + 8, P.xh + 0.32 * P.xh)], 0, S + reach(P), (1.0, 0.1), anchor=x0)


@glyph("ı")
def dotlessi(P):
    k = Kit(P)
    S = P.S
    return Glyph([istem(k, S / 2, P.xh, 0)], 0, S + reach(P), (1.0, 0.1), anchor=S / 2)


@glyph("l")
def l(P):
    k = Kit(P)
    S = P.S
    return Glyph([istem(k, S / 2, P.asc, 0, head="cut")], 0, S + reach(P), (1.0, 0.1), anchor=S / 2)


@glyph("u")
def u(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    x0, x1 = S / 2, S * 1.5 + c
    first = istem(k, x0, P.xh, P.xh * 0.4, foot=None)
    sk = Skel(x0, P.xh * 0.46)
    sk.to((x0 + x1) / 2 - 8, -P.ov * 0.7 + nib.width(0) / 2, -90, 0, 0.62, 0.6)
    sk.to(x1 - S * 0.25, P.xh * 0.7, 0, 78, 0.6, 0.6)
    sk.line(x1 - S * 0.12, P.xh + 20)
    bowl = Stroke(sk, nib)
    second = istem(k, x1, P.xh, 0, head="cut")
    return Glyph([first, bowl, second], 0, x1 + S / 2 + reach(P), (0.9, 0.1), anchor=(x0 + x1) / 2)


def bowl_left(k, xl, x1, top, join=0.88):
    """Cursive bowl of a, d, g, q: starts at the stem's head, runs round and back up into it."""
    P = k.P
    nib = P.nib
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    xm = xl + (x1 - xl) * 0.5
    sk = Skel(x1 - P.S * 0.1, top * join)
    sk.to(xm + 10, top + P.ov - wt / 2, 150, 180, 0.62, 0.6)
    sk.to(xl + wl / 2, top * 0.46, 180, -90, 0.6, 0.6)
    sk.to(xm, -P.ov + wb / 2, -90, 0, 0.6, 0.62)
    sk.to(x1 - P.S * 0.2, top * 0.36, 0, 66, 0.6, 0.55)
    return Stroke(sk, nib)


@glyph("a")
def a(P, tail=True):
    k = Kit(P)
    S = P.S
    c = ic(P)
    x1 = S + c + 10 + S / 2
    stem = istem(k, x1, P.xh, 0, head="cut", foot="exit" if tail else "flat")
    if not tail:
        return Glyph([bowl_left(k, 0, x1, P.xh), stem], 0, x1 + S / 2, (0.74, 0.9), anchor=x1 / 2 + 6)
    return Glyph([bowl_left(k, 0, x1, P.xh), stem], 0, x1 + S / 2 + reach(P), (0.74, 0.1), anchor=x1 / 2 + 6)


@glyph("d")
def d(P):
    k = Kit(P)
    S = P.S
    c = ic(P)
    x1 = S + c + 10 + S / 2
    stem = istem(k, x1, P.asc, 0, head="cut")
    return Glyph([bowl_left(k, 0, x1, P.xh, 0.8), stem], 0, x1 + S / 2 + reach(P), (0.74, 0.1), anchor=x1 / 2 + 6)


@glyph("q")
def q(P):
    k = Kit(P)
    S = P.S
    c = ic(P)
    x1 = S + c + 10 + S / 2
    stem = istem(k, x1, P.xh, P.desc, head="cut", foot="flat")
    return Glyph([bowl_left(k, 0, x1, P.xh), stem], 0, x1 + S / 2, (0.74, 0.9), anchor=x1 / 2 + 6)


@glyph("g")
def g(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    x1 = S + c + 10 + S / 2
    sk = Skel(x1, P.xh + 120)
    sk.line(x1, P.desc * 0.45)
    sk.to(x1 - 110, P.desc - P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(x1 - 250, P.desc + 60, 180, 150, 0.6)
    st = Stroke(sk, nib, end=("cut", 100), mod=k.beak(start=False, amount=0.4))
    stem = cut(union([st]), (x1 + S / 2, P.xh + 6), P.angle, (x1, 0))
    return Glyph([bowl_left(k, 0, x1, P.xh), stem], 0, x1 + S / 2, (0.74, 0.9), anchor=x1 / 2 + 6)


@glyph("b")
def b(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    x0 = S / 2
    xr = 2 * S + c + 6
    wt, wr, wb = nib.width(3.14159), nib.width(1.5708), nib.width(0)
    xm = (x0 + xr) / 2 + 10
    sk = Skel(x0, P.asc + 120)
    sk.line(x0, P.xh * 0.36)
    sk.to(xm, -P.ov + wb / 2, -90, 0, 0.6, 0.62)
    sk.to(xr - wr / 2, P.xh * 0.52, 0, 90, 0.62)
    sk.to(xm, P.xh + P.ov - wt / 2, 90, 180, 0.62)
    sk.to(x0 + S * 0.5 + 10, P.xh * 0.7, 180, -120, 0.6, 0.5)
    st = Stroke(sk, nib, mod=k.taper(end=0.3, length=80))
    ink = cut(union([st]), (x0 + S / 2, P.asc + 6), P.angle, (x0, 0))
    return Glyph([ink], 0, xr, (1.0, 0.74))


@glyph("p")
def p(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    x0 = S / 2
    xr = 2 * S + c + 6
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    xm = (x0 + xr) / 2 + 10
    stem = istem(k, x0, P.xh, P.desc, foot="flat")
    sk = Skel(x0 + S * 0.1, P.xh * 0.5)
    sk.to(xm, P.xh + P.ov - wt / 2, 66, 0, 0.62, 0.6)
    sk.to(xr - wr / 2, P.xh * 0.46, 0, -90, 0.62)
    sk.to(xm - 10, -P.ov + wb / 2, -90, 180, 0.62)
    sk.to(x0 + S * 0.3, P.xh * 0.1, 180, 150, 0.55)
    return Glyph([stem, Stroke(sk, nib)], 0, xr, (1.0, 0.74))


@glyph("o")
def o(P):
    S = P.S
    c = ic(P)
    w = 2 * S + c + 20
    st = bowl_o(P, w / 2, P.xh / 2, w / 2, P.xh + P.ov, -P.ov, k=0.6)
    return Glyph([st], 0, w, (0.74, 0.74))


@glyph("c")
def c_(P):
    k = Kit(P)
    S = P.S
    c = ic(P)
    w = 2 * S + c - 10
    nib = P.nib
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    cx = w / 2 + 6
    sk = Skel(w - 4, P.xh * 0.8)
    sk.to(cx, P.xh + P.ov - wt / 2, 150, 180, 0.62)
    sk.to(wl / 2, P.xh * 0.48, 180, -90, 0.6)
    sk.to(cx, -P.ov + wb / 2, -90, 0, 0.62)
    sk.to(w + 10, P.xh * 0.24, 0, 46, 0.55)
    st = Stroke(sk, nib, start=("cut", 96), end=("cut", P.angle + 90), mod=k.beak(amount=0.5))
    return Glyph([st], 0, w, (0.74, 0.4))


@glyph("e")
def e(P):
    k = Kit(P)
    S = P.S
    c = ic(P)
    w = 2 * S + c - 4
    nib = P.nib
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    cx = w / 2 + 4
    sk = Skel(wl * 0.5 + 6, P.xh * 0.38)
    sk.to(w - nib.width(1.57) / 2 - 10, P.xh * 0.64, 30, 84, 0.6, 0.6)
    sk.to(cx + 8, P.xh + P.ov - wt / 2, 84, 180, 0.62)
    sk.to(wl / 2, P.xh * 0.46, 180, -90, 0.6)
    sk.to(cx, -P.ov + wb / 2, -90, 0, 0.62)
    sk.to(w + 10, P.xh * 0.24, 0, 46, 0.55)
    st = Stroke(sk, nib, end=("cut", P.angle + 90))
    return Glyph([st], 0, w, (0.74, 0.4))


@glyph("s")
def s(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    w = S * 2 + counter(P) * 0.34 + 20
    wt, wb, wv = nib.width(3.14159), nib.width(0), nib.width(-1.5708)
    cx = w / 2
    sk = Skel(w - 6, P.xh * 0.8)
    sk.to(cx + 6, P.xh + P.ov - wt / 2, 150, 180, 0.62)
    sk.to(wv / 2 + 4, P.xh * 0.74, 180, -90, 0.6, 0.62)
    sk.to(cx, P.xh * 0.5, -90, -30, 0.6, 0.62)
    sk.to(w - wv / 2 - 4, P.xh * 0.24, -30, -90, 0.62, 0.6)
    sk.to(cx - 8, -P.ov + wb / 2, -90, 180, 0.62)
    sk.to(-24, P.xh * 0.16, 180, 150, 0.62)
    st = Stroke(sk, nib, start=("cut", 96), end=("cut", 100), mod=k.both(k.beak(amount=0.4), k.beak(False, amount=0.3)))
    return Glyph([st], 0, w, (0.66, 0.6))


@glyph("f")
def f(P):
    k = Kit(P)
    S = P.S * 0.98
    nib = P.nib
    x0 = S / 2 + 110
    wt = nib.width(3.14159)
    sk = Skel(x0 + S / 2 + 130, P.asc - 60)
    sk.to(x0 + S * 0.5 + 10, P.asc + P.ov - wt / 2, 150, 180, 0.62)
    sk.to(x0, P.asc - 170, 180, -90, 0.56, 0.6)
    sk.line(x0, P.desc * 0.5)
    sk.to(x0 - 90, P.desc - P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(x0 - 210, P.desc + 60, 180, 150, 0.6)
    stem = Stroke(sk, nib, start=("cut", 96), end=("cut", 100), mod=k.both(k.beak(amount=0.4), k.beak(start=False, amount=0.4)))
    bar_h = P.H * 1.1
    sk = Skel(x0 - S / 2 - 70, P.xh - bar_h / 2)
    sk.line(x0 + S / 2 + 100, P.xh - bar_h / 2)
    bar = Stroke(sk, P.nib, start=("cut", 64), end=("cut", 90), width=bar_h)
    return Glyph([stem, bar], x0 - S / 2 - 40, x0 + S / 2 + 60, (0.2, 0.1))


@glyph("j")
def j(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    x0 = S / 2 + 150
    sk = Skel(x0, P.xh + 120)
    sk.line(x0, P.desc * 0.45)
    sk.to(x0 - 100, P.desc - P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(x0 - 240, P.desc + 60, 180, 150, 0.6)
    st = Stroke(sk, nib, end=("cut", 100), mod=k.beak(start=False, amount=0.4))
    sk = Skel(x0 - S / 2 - 70, P.xh - 0.26 * P.xh)
    sk.to(x0 - S / 2 + S * 0.3, P.xh - S * 0.2, 36, 58, 0.6)
    entry = Stroke(sk, nib, width=lambda d, a0, a1: P.H * (0.75 + 0.35 * min(1, a0 / 60)), end=("cut", P.angle))
    ink = cut(union([st, entry]), (x0 + S / 2, P.xh + 6), P.angle, (x0, 0))
    return Glyph([ink, k.dot(x0 + 8, P.xh + 0.32 * P.xh)], x0 - S / 2 - 70, x0 + S / 2, (0.6, 0.9), anchor=x0)


@glyph("r")
def r(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    x0 = S / 2
    wt = nib.width(0)
    sk = Skel(x0 + S * 0.1, P.xh * 0.5)
    sk.to(x0 + S * 0.5 + c * 0.42, P.xh + P.ov * 0.6 - wt / 2, 68, 0, 0.62, 0.62)
    sk.to(x0 + S * 0.5 + c * 0.74, P.xh * 0.88, 0, -40, 0.6)
    arm = Stroke(sk, nib, end=("cut", 80), mod=k.beak(start=False, amount=0.35))
    return Glyph([istem(k, x0, P.xh, 0, foot="flat"), arm], 0, S + c * 0.74 + 6, (1.0, 0.2))


@glyph("t")
def t(P):
    k = Kit(P)
    S = P.S * 0.96
    x0 = S / 2 + 30
    stem = istem(k, x0, P.xh + 0.2 * P.xh, 0, head="cut", w=S)
    bar_h = P.H * 1.08
    sk = Skel(x0 - S / 2 - 60, P.xh - bar_h / 2)
    sk.line(x0 + S / 2 + 110, P.xh - bar_h / 2)
    bar = Stroke(sk, P.nib, start=("cut", 64), end=("cut", 90), width=bar_h)
    return Glyph([stem, bar], x0 - S / 2 - 60, x0 + S / 2 + reach(P), (0.3, 0.1), anchor=x0 + 20)


@glyph("k")
def k_(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    x0 = S / 2
    stem = istem(k, x0, P.asc, 0, head="cut", foot="flat")
    wt = nib.width(0)
    xr = x0 + S / 2 + c * 0.66 + S * 0.92
    sk = Skel(x0 + S * 0.24, P.xh * 0.5)
    sk.to(x0 + S / 2 + c * 0.42, P.xh + P.ov - wt / 2, 76, 0, 0.62)
    sk.to(xr - nib.width(-1.57) / 2, P.xh * 0.72, 0, -90, 0.62)
    sk.to(x0 + S / 2 + 4, P.xh * 0.4, -90, 184, 0.62, 0.55)
    loop = Stroke(sk, nib, mod=k.taper(end=0.3, length=60))
    sk = Skel(x0 + S / 2 + 50, P.xh * 0.5)
    sk.line(xr - 20, P.xh * 0.2)
    sk.to(xr + 40, -P.ov * 0.7 + nib.width(0) / 2, -64, 0, 0.6)
    sk.to(xr + 110, 0.2 * P.xh, 0, 58, 0.55, 0.45)
    leg = Stroke(sk, nib, end=("cut", 148), mod=k.taper(end=0.24, length=P.S * 0.6 + 50))
    return Glyph([stem, loop, leg], 0, xr + 110, (1.0, 0.1))


@glyph("v")
def v(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    w = 2 * S + c * 0.9
    x0 = S * 0.55
    first = istem(k, x0, P.xh, P.xh * 0.5, foot=None)
    sk = Skel(x0, P.xh * 0.56)
    sk.to(w * 0.5, -P.ov + nib.width(0) / 2, -90, 0, 0.62, 0.6)
    sk.to(w - nib.width(1.57) / 2, P.xh * 0.72, 0, 90, 0.62, 0.6)
    sk.to(w - 60, P.xh + 4, 90, 150, 0.6)
    st = Stroke(sk, nib, end=("cut", 60), mod=k.taper(end=0.3, length=70))
    return Glyph([first, st], 0, w, (0.9, 0.3), anchor=w / 2)


@glyph("w")
def w_(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P) * 0.74
    half = S + c
    w = 2 * half + S * 0.5
    x0 = S * 0.55
    first = istem(k, x0, P.xh, P.xh * 0.5, foot=None)
    sk = Skel(x0, P.xh * 0.56)
    sk.to(x0 + half * 0.5, -P.ov + nib.width(0) / 2, -90, 0, 0.62, 0.6)
    sk.to(x0 + half - 10, P.xh * 0.62, 0, 90, 0.6, 0.6)
    sk.line(x0 + half - 10, P.xh * 0.8)
    one = Stroke(sk, nib)
    sk = Skel(x0 + half, P.xh * 0.84)
    sk.line(x0 + half, P.xh * 0.5)
    sk.to(x0 + half * 1.5, -P.ov + nib.width(0) / 2, -90, 0, 0.62, 0.6)
    sk.to(w - nib.width(1.57) / 2, P.xh * 0.72, 0, 90, 0.62, 0.6)
    sk.to(w - 60, P.xh + 4, 90, 150, 0.6)
    two = Stroke(sk, nib, end=("cut", 60), mod=k.taper(end=0.3, length=70))
    return Glyph([first, one, two], 0, w, (0.9, 0.3), anchor=w / 2)


@glyph("y")
def y(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    x0, x1 = S / 2, S * 1.5 + c
    first = istem(k, x0, P.xh, P.xh * 0.4, foot=None)
    sk = Skel(x0, P.xh * 0.46)
    sk.to((x0 + x1) / 2 - 8, -P.ov * 0.7 + nib.width(0) / 2, -90, 0, 0.62, 0.6)
    sk.to(x1 - S * 0.25, P.xh * 0.7, 0, 78, 0.6, 0.6)
    sk.line(x1 - S * 0.12, P.xh + 20)
    bowl = Stroke(sk, nib)
    sk = Skel(x1, P.xh + 120)
    sk.line(x1, P.desc * 0.45)
    sk.to(x1 - 110, P.desc - P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(x1 - 250, P.desc + 60, 180, 150, 0.6)
    st = Stroke(sk, nib, end=("cut", 100), mod=k.beak(start=False, amount=0.4))
    tail = cut(union([st]), (x1 + S / 2, P.xh + 6), P.angle, (x1, 0))
    return Glyph([first, bowl, tail], 0, x1 + S / 2, (0.9, 0.9), anchor=(x0 + x1) / 2)


@glyph("x")
def x(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = ic(P)
    w = 2 * S + c * 0.8
    sk = Skel(-10, P.xh * 0.82)
    sk.to(w * 0.3, P.xh + P.ov - nib.width(0) / 2, 50, 0, 0.6)
    sk.to(w * 0.5, P.xh * 0.5, -60, -64, 0.5)
    sk.to(w * 0.72, -P.ov + nib.width(0) / 2, -64, 0, 0.6)
    sk.to(w + 30, P.xh * 0.2, 0, 50, 0.6)
    a = Stroke(sk, nib, start=("cut", 100), end=("cut", P.angle + 90), mod=k.taper(start=0.3, end=0.2, length=60))
    sk = Skel(w - 10, P.xh + 10)
    sk.line(10, -10)
    b = Stroke(sk, nib, start=("cut", 0), end=("cut", 0), width=P.H * 1.25 + P.grow * 0.3)
    return Glyph([a, b], 0, w, (0.3, 0.2))


@glyph("z")
def z(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    w = S * 1.5 + counter(P) * 0.74
    bar = P.H * 1.25 + P.grow * 0.3
    sk = Skel(10, P.xh * 0.86)
    sk.to(w * 0.4, P.xh - bar / 2, 40, 0, 0.6)
    sk.line(w - 10, P.xh - bar / 2)
    top = Stroke(sk, nib, width=bar, start=("cut", 90), end=("cut", 90))
    d = Stroke(Skel(w - S * 0.5, P.xh - bar).line(S * 0.4, bar), nib, width=S * 0.96)
    sk = Skel(10, bar / 2)
    sk.line(w * 0.6, bar / 2)
    sk.to(w + 20, P.xh * 0.12, 0, 40, 0.6)
    btm = Stroke(sk, nib, width=bar, end=("cut", P.angle + 90))
    ink = union([top, d, btm])
    ink = cut(cut(ink, (0, P.xh), 0, (0, 0)), (0, -P.ov), 0, (0, P.xh))
    return Glyph([ink], 0, w, (0.4, 0.3))
