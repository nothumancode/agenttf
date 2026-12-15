"""Figures, punctuation and signs, shared by the upright and (slanted) italic."""

from math import cos, radians, sin

import pathops

from kit import Glyph, Kit
from pen import C, Skel, Stroke, cut, ellipse, polygon, shape, union
from roman import arm, bowl_o, counter, slab

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def rot180(path, cx, cy):
    return path.transform(-1, 0, 0, -1, 2 * cx, 2 * cy)


def fig_w(P, base):
    return base + P.grow * 0.9


# ---------------------------------------------------------------- figures

@glyph("0")
def zero(P):
    w = fig_w(P, 452)
    F = P.fig
    st = bowl_o(P, w / 2, F / 2, w / 2, F + P.ov, -P.ov, k=0.6, nib=P.fignib)
    return Glyph([st], 0, w, (0.7, 0.7))


@glyph("1")
def one(P):
    k = Kit(P)
    S = P.S * 1.04
    F = P.fig
    x = S / 2 + 96
    stem = k.stem(x, F, 0, head=None, foot="flat", w=S, flare=0.08)
    sk = Skel(x - S / 2 - 118, F * 0.76)
    sk.to(x + S * 0.2, F + P.ov * 0.4, 38, 44, 0.5)
    flag = Stroke(sk, P.fignib, start=("cut", 100), mod=k.beak(amount=0.3))
    ink = union([stem, flag])
    ink = cut(ink, (x + S / 2, F + P.ov * 0.4), 0, (x, 0))
    return Glyph([ink], 0, x + S / 2, (0.9, 1.0))


@glyph("2")
def two(P):
    k = Kit(P)
    nib = P.fignib
    F = P.fig
    w = fig_w(P, 420)
    wt, wr = nib.width(0), nib.width(-1.5708)
    b = P.H * 1.25 + P.grow * 0.3
    sk = Skel(w * 0.08, F * 0.74)
    sk.to(w * 0.48, F + P.ov - wt / 2, 70, 0, 0.62)
    sk.to(w - wr / 2 - 6, F * 0.7, 0, -90, 0.6)
    sk.to(w * 0.16, b * 0.9, -90, -132, 0.66, 0.5)
    sk.line(w * 0.08, b * 0.2)
    st = Stroke(sk, nib, start=("cut", 104), mod=k.beak(amount=0.35))
    base = arm(k, P, 0, w + 4, 0, b, "up", True)
    return Glyph([st, base], 0, w + 4, (0.7, 0.6))


@glyph("3")
def three(P):
    k = Kit(P)
    nib = P.fignib
    F = P.fig
    w = fig_w(P, 404)
    wt, wr = nib.width(0), nib.width(-1.5708)
    ym = F * 0.56
    sk = Skel(w * 0.08, F * 0.79)
    sk.to(w * 0.47, F + P.ov - wt / 2, 66, 0, 0.62)
    sk.to(w * 0.9 - wr / 2, F * 0.78, 0, -90, 0.62)
    sk.to(w * 0.4, ym, -90, 186, 0.62, 0.5)
    top = Stroke(sk, nib, start=("cut", 104), end=("cut", 84), mod=k.both(k.beak(amount=0.3), k.taper(end=0.25, length=60)))
    sk = Skel(w * 0.36, ym + 6)
    sk.to(w - wr / 2, F * 0.28, -8, -90, 0.62, 0.6)
    sk.to(w * 0.46, -P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(0, F * 0.18, 180, 152, 0.6)
    low = Stroke(sk, nib, end=("cut", 96), mod=k.beak(start=False, amount=0.45))
    return Glyph([top, low], 0, w, (0.6, 0.66))


@glyph("4")
def four(P):
    k = Kit(P)
    S = P.S * 1.04
    F = P.fig
    w = fig_w(P, 456)
    b = P.H * 1.25 + P.grow * 0.3
    xs = w - S / 2 - 60
    yb = F * 0.29
    stem = k.stem(xs, F, 0, head=None, foot="flat", w=S, flare=0.08)
    diag = slab(P, xs - S / 2 + 4, 0, F + 8, yb - 20, P.H * 1.35 + P.grow * 0.3, "left")
    diag = cut(diag.outline(), (0, yb - b / 2), 0, (0, F))
    bar = arm(k, P, 6, w, yb, b, "mid")
    ink = cut(union([stem, diag, bar]), (0, F), 0, (0, 0))
    return Glyph([ink], 0, w, (0.4, 0.5))


@glyph("5")
def five(P):
    k = Kit(P)
    nib = P.fignib
    F = P.fig
    w = fig_w(P, 404)
    S = P.S * 1.04
    b = P.H * 1.25 + P.grow * 0.3
    wr = nib.width(-1.5708)
    xl = w * 0.12 + S * 0.3
    bar = arm(k, P, xl - S * 0.3, w * 0.92, F, b, "down", start_cut=("cut", 90))
    sk = Skel(xl, F)
    sk.line(xl - 8, F * 0.55)
    post = Stroke(sk, nib, width=S * 0.8)
    sk = Skel(xl - 4, F * 0.5)
    sk.to(w * 0.5, F * 0.62 - nib.width(0) / 2, 50, 0, 0.6)
    sk.to(w - wr / 2, F * 0.31, 0, -90, 0.62)
    sk.to(w * 0.44, -P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(0, F * 0.17, 180, 152, 0.6)
    bowl = Stroke(sk, nib, end=("cut", 96), mod=k.beak(start=False, amount=0.45))
    return Glyph([bar, post, bowl], 0, w, (0.66, 0.6))


def six_parts(P, w, flip=False):
    k = Kit(P)
    nib = P.fignib
    F = P.fig

    def m(x, y):
        return (w - x, F - y) if flip else (x, y)

    def a(angle):
        return angle + 180 if flip else angle

    wl, wr = nib.width(-1.5708), nib.width(1.5708)
    sk = Skel(*m(w * 0.92, F * 0.86))
    sk.to(*m(w * 0.56, F + P.ov - nib.width(0) / 2), a(150), a(180), 0.62)
    sk.to(*m(wl / 2, F * 0.44), a(180), a(-90), 0.58, 0.6)
    sk.to(*m(w * 0.52, -P.ov + nib.width(0) / 2), a(-90), a(0), 0.62)
    sk.to(*m(w - wr / 2, F * 0.3), a(0), a(90), 0.62)
    sk.to(*m(w * 0.5, F * 0.6 - nib.width(0) / 2), a(90), a(180), 0.62)
    sk.to(*m(wl / 2 + 14, F * 0.3), a(180), a(-110), 0.6, 0.5)
    return Stroke(sk, nib, start=("cut", 96), mod=k.beak(amount=0.45))


@glyph("6")
def six(P):
    w = fig_w(P, 430)
    return Glyph([six_parts(P, w)], 0, w, (0.7, 0.62))


@glyph("9")
def nine(P):
    w = fig_w(P, 430)
    return Glyph([six_parts(P, w, flip=True)], 0, w, (0.62, 0.7))


@glyph("7")
def seven(P):
    k = Kit(P)
    F = P.fig
    S = P.S
    w = fig_w(P, 410)
    b = P.H * 1.25 + P.grow * 0.3
    bar = arm(k, P, w, 4, F, b, "down", True)
    sk = Skel(w - S * 0.3, F - b)
    sk.to(w * 0.34, 0, -112, -100, 0.62)
    diag = Stroke(sk, P.fignib, start=None, end=("cut", 0), width=lambda d, a0, a1: S * (0.78 + 0.22 * min(1, a0 / 200)))
    ink = cut(union([bar, diag]), (0, F), 0, (0, 0))
    return Glyph([ink], 0, w, (0.5, 0.4))


@glyph("8")
def eight(P):
    nib = P.fignib
    F = P.fig
    w = fig_w(P, 440)
    top = bowl_o(P, w / 2, F * 0.765, w * 0.4, F + P.ov, F * 0.5, k=0.58, nib=nib)
    low = bowl_o(P, w / 2, F * 0.27, w / 2, F * 0.56, -P.ov, k=0.58, nib=nib)
    return Glyph([top, low], 0, w, (0.66, 0.66))


# ---------------------------------------------------------------- punctuation

def note(P, x, y, scale=1.0):
    """The point of Opus: a struck note head, tilted to the pen."""
    r = (0.62 * P.S + 24) * scale
    return ellipse((x, y), r * 0.6, r * 0.5, rotate=P.angle + 6)


def note_r(P, scale=1.0):
    r = (0.62 * P.S + 24) * scale
    return r * 0.6, r * 0.5


@glyph(".")
def period(P):
    rx, ry = note_r(P)
    return Glyph([note(P, rx, ry + 2)], 0, 2 * rx, (0.9, 0.9))


def comma_shape(P, x, y, scale=1.0):
    k = Kit(P)
    rx, ry = note_r(P, scale)
    head = note(P, x, y, scale)
    sk = Skel(x + rx * 0.35, y + ry * 0.2)
    sk.to(x + rx * 0.2, y - ry * 1.4, -80, -110, 0.6)
    sk.to(x - rx * 1.0, y - ry * 3.6 * scale ** 0.2, -110, -150, 0.6)
    tail = Stroke(sk, P.nib, width=lambda d, a0, a1: (rx * 1.35) * max(0.18, 1 - a0 / (rx * 4.2)))
    return union([head, tail])


@glyph(",")
def comma(P):
    rx, ry = note_r(P)
    return Glyph([comma_shape(P, rx + 10, ry + 2)], 0, 2 * rx + 10, (0.8, 0.9))


@glyph(":")
def colon(P):
    rx, ry = note_r(P)
    return Glyph([note(P, rx, ry + 2), note(P, rx, P.xh - ry)], 0, 2 * rx, (1.0, 1.0))


@glyph(";")
def semicolon(P):
    rx, ry = note_r(P)
    return Glyph([comma_shape(P, rx + 10, ry + 2), note(P, rx + 10, P.xh - ry)], 0, 2 * rx + 10, (0.9, 1.0))


@glyph("…")
def ellipsis(P):
    rx, ry = note_r(P)
    gap = rx * 2 + P.U * 1.3
    return Glyph([note(P, rx + i * gap, ry + 2) for i in range(3)], 0, 2 * rx + 2 * gap, (0.9, 0.9))


@glyph("!")
def exclam(P):
    rx, ry = note_r(P)
    x = rx + 6
    sk = Skel(x, P.cap + 30)
    sk.line(x - 4, P.cap * 0.3)
    S = P.S
    stem = Stroke(sk, P.nib, width=lambda d, a0, a1: S * (1.1 - 0.5 * a0 / (P.cap * 0.72)))
    stem = cut(stem.outline(), (0, P.cap), 0, (0, 0))
    return Glyph([stem, note(P, x - 4, ry + 2)], 0, 2 * x, (0.9, 0.9))


@glyph("¡")
def exclamdown(P):
    g = exclam(P)
    rx, ry = note_r(P)
    x = rx + 6
    ink = union(g.parts)
    ink = rot180(ink, x, (P.xh + 4 + ink.bounds[1]) / 2)
    return Glyph([ink], 0, 2 * x, (0.9, 0.9))


@glyph("?")
def question(P):
    k = Kit(P)
    nib = P.nib
    rx, ry = note_r(P)
    w = 330 + P.grow * 0.8
    xs = w * 0.44
    sk = Skel(w * 0.02, P.cap * 0.76)
    sk.to(w * 0.46, P.cap + P.ov - nib.width(0) / 2, 64, 0, 0.62)
    sk.to(w - nib.width(-1.57) / 2, P.cap * 0.72, 0, -90, 0.62)
    sk.to(xs, P.cap * 0.42, -90, -110, 0.62, 0.5)
    sk.line(xs - 4, P.cap * 0.27)
    st = Stroke(sk, nib, start=("cut", 104), end=("cut", 0), mod=k.beak(amount=0.4),
                width=lambda d, a0, a1: None if a1 > 150 else P.S * (0.62 + 0.3 * a1 / 150))
    st = Stroke(sk, nib, start=("cut", 104), end=("cut", 0), mod=k.both(k.beak(amount=0.4), k.taper(end=0.4, length=140)))
    return Glyph([st, note(P, xs - 4, ry + 2)], 0, w, (0.6, 0.66))


@glyph("¿")
def questiondown(P):
    g = question(P)
    w = 330 + P.grow * 0.8
    ink = union(g.parts)
    ink = rot180(ink, w / 2, (P.xh + 4 + ink.bounds[1]) / 2)
    return Glyph([ink], 0, w, (0.66, 0.6))


def quote_mark(P, x, y, scale=0.86):
    return comma_shape(P, x, y, scale)


@glyph("’")
def quoteright(P):
    rx, ry = note_r(P, 0.86)
    y = P.cap - ry
    return Glyph([quote_mark(P, rx + 10, y)], 0, 2 * rx + 10, (0.8, 0.8))


@glyph("‘")
def quoteleft(P):
    rx, ry = note_r(P, 0.86)
    ink = rot180(quote_mark(P, rx + 10, ry), (2 * rx + 10) / 2, (P.cap + P.cap * 0.62) / 2 * 0 + ry * 0)
    ink = rot180(quote_mark(P, rx, 0), (2 * rx + 10) / 2, 0).transform(1, 0, 0, 1, 0, P.cap - ry * 2.0)
    return Glyph([ink], 0, 2 * rx + 10, (0.8, 0.8))


@glyph("‚")
def quotesinglbase(P):
    rx, ry = note_r(P, 0.86)
    return Glyph([quote_mark(P, rx + 10, ry + 2)], 0, 2 * rx + 10, (0.8, 0.8))


@glyph("”")
def quotedblright(P):
    rx, ry = note_r(P, 0.86)
    gap = 2 * rx + P.U * 0.7
    y = P.cap - ry
    return Glyph([quote_mark(P, rx + 10, y), quote_mark(P, rx + 10 + gap, y)], 0, 2 * rx + 10 + gap, (0.8, 0.8))


@glyph("“")
def quotedblleft(P):
    rx, ry = note_r(P, 0.86)
    gap = 2 * rx + P.U * 0.7
    one = rot180(quote_mark(P, rx, 0), (2 * rx + 10) / 2, 0).transform(1, 0, 0, 1, 0, P.cap - ry * 2.0)
    two = one.transform(1, 0, 0, 1, gap, 0)
    return Glyph([one, two], 0, 2 * rx + 10 + gap, (0.8, 0.8))


@glyph("„")
def quotedblbase(P):
    rx, ry = note_r(P, 0.86)
    gap = 2 * rx + P.U * 0.7
    return Glyph([quote_mark(P, rx + 10, ry + 2), quote_mark(P, rx + 10 + gap, ry + 2)], 0, 2 * rx + 10 + gap, (0.8, 0.8))


def wedge_mark(P, x, top, length, w_top):
    sk = Skel(x, top + 20)
    sk.line(x - 2, top - length)
    st = Stroke(sk, P.nib, width=lambda d, a0, a1: w_top * (1 - 0.55 * min(1.0, a0 / (length + 20))))
    return cut(st.outline(), (0, top), 0, (0, 0))


@glyph("'")
def quotesingle(P):
    w = P.S * 0.9 + 10
    return Glyph([wedge_mark(P, w / 2, P.cap, P.cap * 0.32, w)], 0, w, (0.9, 0.9))


@glyph('"')
def quotedbl(P):
    w = P.S * 0.9 + 10
    gap = w + P.U * 0.9
    return Glyph([wedge_mark(P, w / 2, P.cap, P.cap * 0.32, w), wedge_mark(P, w / 2 + gap, P.cap, P.cap * 0.32, w)],
                 0, w + gap, (0.9, 0.9))


@glyph("′")
def prime(P):
    w = P.S * 0.86
    sk = Skel(w * 0.5 + 70, P.cap + 20)
    sk.line(w * 0.5 - 20, P.cap * 0.62)
    st = Stroke(sk, P.nib, width=lambda d, a0, a1: w * (1 - 0.5 * min(1.0, a0 / (P.cap * 0.4))))
    return Glyph([cut(st.outline(), (0, P.cap), 0, (0, 0))], 0, w + 70, (0.6, 0.6))


@glyph("″")
def primedbl(P):
    g = prime(P)
    ink = union(g.parts)
    w = P.S * 0.86 + 70
    return Glyph([ink, ink.transform(1, 0, 0, 1, w * 0.86, 0)], 0, w * 1.86, (0.6, 0.6))


def dash(P, x0, x1, y, h, angle=70):
    sk = Skel(x0, y)
    sk.line(x1, y)
    return Stroke(sk, P.nib, width=h, start=("cut", angle), end=("cut", angle))


@glyph("-")
def hyphen(P):
    h = P.S * 0.6 + 12
    w = 210 + P.grow * 0.5
    return Glyph([dash(P, 0, w, P.xh * 0.47, h)], 0, w, (0.55, 0.55))


@glyph("–")
def endash(P):
    h = P.S * 0.5 + 10
    w = 500
    return Glyph([dash(P, 0, w, P.xh * 0.47, h)], 0, w, (0.1, 0.1))


@glyph("—")
def emdash(P):
    h = P.S * 0.5 + 10
    w = 1000 - P.U * 0.3
    return Glyph([dash(P, 0, w, P.xh * 0.47, h)], 0, w, (0.15, 0.15))


@glyph("_")
def underscore(P):
    h = P.S * 0.5 + 10
    w = 500
    return Glyph([pathops_box(0, P.desc * 0.55 - h / 2, w, P.desc * 0.55 + h / 2)], 0, w, (0, 0))


def pathops_box(x0, y0, x1, y1):
    return polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def paren(P, flip=False):
    top, bot = P.cap + 70, P.desc + 50
    w = 150 + P.grow * 0.5
    mid = (top + bot) / 2
    sk = Skel(w, top)
    sk.to(0 + P.S * 0.45, mid, -118, -90, 0.6)
    sk.to(w, bot, -90, -62, 0.6)
    st = Stroke(sk, P.nib, start=("cut", 104), end=("cut", 76),
                width=lambda d, a0, a1: P.H * 1.15 + (P.S * 0.98 - P.H * 1.15) * sin(3.14159 * min(1, a0 / (a0 + a1))) ** 0.8)
    ink = st.outline()
    if flip:
        ink = rot180(ink, w / 2, mid)
    return ink, w


@glyph("(")
def parenleft(P):
    ink, w = paren(P)
    return Glyph([ink], 0, w, (0.9, 0.2))


@glyph(")")
def parenright(P):
    ink, w = paren(P, flip=True)
    return Glyph([ink], 0, w, (0.2, 0.9))


def bracket(P, flip=False):
    k = Kit(P)
    top, bot = P.cap + 70, P.desc + 50
    S = P.S * 0.9
    b = P.H * 1.25 + P.grow * 0.3
    w = S + 110
    stem = polygon([(0, bot), (S, bot), (S, top), (0, top)])
    t = arm(k, P, 0, w, top, b, "down")
    btm = arm(k, P, 0, w, bot, b, "up")
    ink = union([stem, t, btm])
    if flip:
        ink = rot180(ink, w / 2, (top + bot) / 2)
    return ink, w


@glyph("[")
def bracketleft(P):
    ink, w = bracket(P)
    return Glyph([ink], 0, w, (1.0, 0.3))


@glyph("]")
def bracketright(P):
    ink, w = bracket(P, True)
    return Glyph([ink], 0, w, (0.3, 1.0))


def brace(P, flip=False):
    top, bot = P.cap + 70, P.desc + 50
    mid = (top + bot) / 2
    w = 200 + P.grow * 0.5
    xm = w * 0.48
    parts = []
    for sign in (1, -1):
        y0 = mid + sign * (top - mid)
        sk = Skel(w, y0)
        sk.to(xm, y0 - sign * 90, 180, -90 * sign, 0.6)
        sk.line(xm, mid + sign * 80)
        sk.to(0, mid, -90 * sign, 180, 0.6)
        parts.append(Stroke(sk, P.nib, start=("cut", 90), width=lambda d, a0, a1: P.H * 1.2 + (P.S * 0.82 - P.H * 1.2) * min(1, a0 / 110, max(0.0, (a1 - 10) / 120))))
    ink = union(parts)
    if flip:
        ink = rot180(ink, w / 2, mid)
    return ink, w


@glyph("{")
def braceleft(P):
    ink, w = brace(P)
    return Glyph([ink], 0, w, (0.6, 0.3))


@glyph("}")
def braceright(P):
    ink, w = brace(P, True)
    return Glyph([ink], 0, w, (0.3, 0.6))


@glyph("/")
def slash(P):
    w = 330 + P.grow * 0.4
    s = slab(P, w, 0, P.cap + 60, P.desc + 60, P.S * 0.62 + 10, "right")
    ink = cut(cut(s.outline(), (0, P.cap + 60), 0, (0, 0)), (0, P.desc + 60), 0, (0, 0))
    return Glyph([ink], 0, w, (0.1, 0.1))


@glyph("\\")
def backslash(P):
    w = 330 + P.grow * 0.4
    s = slab(P, 0, w, P.cap + 60, P.desc + 60, P.S * 0.62 + 10, "left")
    ink = cut(cut(s.outline(), (0, P.cap + 60), 0, (0, 0)), (0, P.desc + 60), 0, (0, 0))
    return Glyph([ink], 0, w, (0.1, 0.1))


@glyph("|")
def bar(P):
    w = P.S * 0.62 + 6
    return Glyph([pathops_box(0, P.desc + 20, w, P.cap + 90)], 0, w, (1.4, 1.4))


@glyph("¦")
def brokenbar(P):
    w = P.S * 0.62 + 6
    mid = (P.cap + 90 + P.desc + 20) / 2
    return Glyph([pathops_box(0, P.desc + 20, w, mid - 60), pathops_box(0, mid + 60, w, P.cap + 90)], 0, w, (1.4, 1.4))


def chevron(P, x0, x1, ytop, ytip, ybot, thick, thin):
    a = slab(P, x1, x0, ytop, ytip, thin, "right" if x1 > x0 else "left", ext=0)
    b = slab(P, x0, x1, ytip, ybot, thick, "left" if x1 > x0 else "right", ext=0)
    a = Stroke(Skel(x1, ytop).line(x0, ytip), P.nib, width=thin, start=("cut", 0), end=None)
    b = Stroke(Skel(x0, ytip).line(x1, ybot), P.nib, width=thick, start=None, end=("cut", 0))
    return union([a, b, ellipse((x0, ytip), thin * 0.5)])


def guil(P, single, left):
    S = P.S
    thick, thin = S * 0.8, S * 0.5
    w = 180 + P.grow * 0.5
    ytop, ybot = P.xh * 0.82, P.xh * 0.08
    tip = (ytop + ybot) / 2
    x0, x1 = (0, w) if left else (w, 0)
    one = chevron(P, x0 + (thin / 2 if left else -thin / 2), x1, ytop, tip, ybot, thick, thin)
    parts = [one]
    total = w
    if not single:
        shift = w * 0.78 + P.U * 0.2
        parts.append(one.transform(1, 0, 0, 1, shift, 0))
        total = w + shift
    return Glyph(parts, 0, total, (0.5, 0.5))


@glyph("‹")
def guilsinglleft(P):
    return guil(P, True, True)


@glyph("›")
def guilsinglright(P):
    return guil(P, True, False)


@glyph("«")
def guillemotleft(P):
    return guil(P, False, True)


@glyph("»")
def guillemotright(P):
    return guil(P, False, False)


def tear(P, x, y, angle, length, w0, w1=None):
    """A tapered arm leaving (x, y) in direction angle."""
    w1 = w0 * 0.42 if w1 is None else w1
    end = (x + length * cos(radians(angle)), y + length * sin(radians(angle)))
    sk = Skel(x, y)
    sk.line(*end)
    return Stroke(sk, P.nib, width=lambda d, a0, a1: w1 + (w0 - w1) * min(1.0, a0 / length), end="round")


@glyph("*")
def asterisk(P):
    S = P.S
    w = 360 + P.grow
    cx, cy = w / 2, P.cap - 150
    arms = [tear(P, cx, cy, 90 + 72 * i, 150, S * 0.74, S * 0.3) for i in range(5)]
    return Glyph(arms, 0, w, (0.4, 0.4))


@glyph("†")
def dagger(P):
    S = P.S
    w = 420 + P.grow
    cx = w / 2
    stem = Stroke(Skel(cx, P.cap + 20).line(cx, P.desc + 40), P.nib,
                  width=lambda d, a0, a1: S * (1.0 - 0.55 * min(1.0, a0 / (P.cap - P.desc))), start=("cut", 0))
    armw = P.H * 1.6 + P.grow * 0.3
    arms = [tear(P, cx, P.cap * 0.66, 0, w * 0.5 - 10, armw, armw * 0.6), tear(P, cx, P.cap * 0.66, 180, w * 0.5 - 10, armw, armw * 0.6)]
    ink = cut(union([stem] + arms), (0, P.cap), 0, (0, 0))
    return Glyph([ink], 0, w, (0.4, 0.4))


@glyph("‡")
def daggerdbl(P):
    S = P.S
    w = 420 + P.grow
    cx = w / 2
    stem = Stroke(Skel(cx, P.cap + 20).line(cx, P.desc + 20), P.nib, width=S * 0.78, start=("cut", 0), end=("cut", 0))
    armw = P.H * 1.6 + P.grow * 0.3
    parts = [stem]
    for y in (P.cap * 0.68, P.desc * 0.2 + 40):
        parts += [tear(P, cx, y, 0, w * 0.5 - 10, armw, armw * 0.6), tear(P, cx, y, 180, w * 0.5 - 10, armw, armw * 0.6)]
    ink = cut(cut(union(parts), (0, P.cap), 0, (0, 0)), (0, P.desc + 40), 0, (0, P.cap))
    return Glyph([ink], 0, w, (0.4, 0.4))


@glyph("•")
def bullet(P):
    rx, ry = note_r(P, 1.5)
    return Glyph([note(P, rx, P.axis, 1.5)], 0, 2 * rx, (1.0, 1.0))


@glyph("·")
def periodcentered(P):
    rx, ry = note_r(P)
    return Glyph([note(P, rx, P.xh * 0.52)], 0, 2 * rx, (0.9, 0.9))


@glyph("°")
def degree(P):
    r = 92 + P.grow * 0.3
    st = bowl_o(P, r, P.cap - r, r, P.cap, P.cap - 2 * r, k=0.56, nib=P.nib.__class__(P.S * 0.56, P.H * 0.9, P.angle, P.press))
    return Glyph([st], 0, 2 * r, (0.5, 0.5))


# ---------------------------------------------------------------- signs

def math_w(P):
    return P.S * 0.5 + P.H * 0.46 + 4


def hbar(x0, x1, y, h):
    return pathops_box(x0, y - h / 2, x1, y + h / 2)


MATH = 560


@glyph("+")
def plus(P):
    h = math_w(P)
    w, r = MATH, 210
    cx, cy = w / 2, P.axis
    ink = union([hbar(cx - r, cx + r, cy, h), pathops_box(cx - h / 2, cy - r, cx + h / 2, cy + r)])
    return Glyph([ink], 0, w, (0, 0), width=w)


@glyph("−")
def minus(P):
    h = math_w(P)
    w, r = MATH, 210
    return Glyph([hbar(w / 2 - r, w / 2 + r, P.axis, h)], 0, w, (0, 0), width=w)


@glyph("=")
def equal(P):
    h = math_w(P)
    w, r = MATH, 210
    g = 66 + h / 2
    return Glyph([hbar(w / 2 - r, w / 2 + r, P.axis + g, h), hbar(w / 2 - r, w / 2 + r, P.axis - g, h)], 0, w, (0, 0), width=w)


@glyph("±")
def plusminus(P):
    h = math_w(P)
    w, r = MATH, 210
    cy = P.axis + 50
    ink = union([hbar(w / 2 - r, w / 2 + r, cy, h), pathops_box(w / 2 - h / 2, cy - 180, w / 2 + h / 2, cy + 180),
                 hbar(w / 2 - r, w / 2 + r, cy - 250, h)])
    return Glyph([ink], 0, w, (0, 0), width=w)


@glyph("×")
def multiply(P):
    h = math_w(P)
    w, r = MATH, 160
    cx, cy = w / 2, P.axis
    a = Stroke(Skel(cx - r, cy - r).line(cx + r, cy + r), P.nib, width=h)
    b = Stroke(Skel(cx - r, cy + r).line(cx + r, cy - r), P.nib, width=h)
    return Glyph([a, b], 0, w, (0, 0), width=w)


@glyph("÷")
def divide(P):
    h = math_w(P)
    w, r = MATH, 210
    rx, ry = note_r(P, 0.8)
    return Glyph([hbar(w / 2 - r, w / 2 + r, P.axis, h), note(P, w / 2, P.axis + 150, 0.8), note(P, w / 2, P.axis - 150, 0.8)],
                 0, w, (0, 0), width=w)


@glyph("<")
def less(P):
    h = math_w(P)
    w, r = MATH, 200
    cx, cy = w / 2, P.axis
    a = Stroke(Skel(cx + r, cy + r * 0.86).line(cx - r, cy), P.nib, width=h, start=("cut", 90))
    b = Stroke(Skel(cx - r, cy).line(cx + r, cy - r * 0.86), P.nib, width=h, end=("cut", 90))
    return Glyph([a, b, ellipse((cx - r, cy), h / 2)], 0, w, (0, 0), width=w)


@glyph(">")
def greater(P):
    h = math_w(P)
    w, r = MATH, 200
    cx, cy = w / 2, P.axis
    a = Stroke(Skel(cx - r, cy + r * 0.86).line(cx + r, cy), P.nib, width=h, start=("cut", 90))
    b = Stroke(Skel(cx + r, cy).line(cx - r, cy - r * 0.86), P.nib, width=h, end=("cut", 90))
    return Glyph([a, b, ellipse((cx + r, cy), h / 2)], 0, w, (0, 0), width=w)


@glyph("¬")
def logicalnot(P):
    h = math_w(P)
    w, r = MATH, 210
    cy = P.axis + 40
    ink = union([hbar(w / 2 - r, w / 2 + r, cy, h), pathops_box(w / 2 + r - h, cy - 150, w / 2 + r, cy)])
    return Glyph([ink], 0, w, (0, 0), width=w)


@glyph("~")
def asciitilde(P):
    h = math_w(P) * 1.1
    w, r = MATH, 200
    cy = P.axis
    sk = Skel(w / 2 - r, cy - 30)
    sk.to(w / 2 - r / 2, cy + 40, 60, 0, 0.6)
    sk.to(w / 2 + r / 2, cy - 40, 0, 0, 0.5)
    sk.to(w / 2 + r, cy + 30, 0, 60, 0.6)
    st = Stroke(sk, P.nib, width=h, start=("cut", 90), end=("cut", 90))
    return Glyph([st], 0, w, (0, 0), width=w)


@glyph("^")
def asciicircum(P):
    h = math_w(P)
    w, r = MATH, 180
    cx, top = w / 2, P.cap
    a = Stroke(Skel(cx - r, top - 300).line(cx, top), P.nib, width=h, start=("cut", 0))
    b = Stroke(Skel(cx, top).line(cx + r, top - 300), P.nib, width=h, end=("cut", 0))
    ink = cut(union([a, b, ellipse((cx, top - h * 0.6), h * 0.5)]), (0, top), 0, (0, 0))
    return Glyph([ink], 0, w, (0, 0), width=w)


def arrow(P, angle):
    h = math_w(P)
    w = 880
    cx, cy = w / 2, P.axis
    r = 340
    d = complex(cos(radians(angle)), sin(radians(angle)))
    tip = complex(cx, cy) + d * r
    tail = complex(cx, cy) - d * r
    shaft = Stroke(Skel(tail.real, tail.imag).line((tip - d * h).real, (tip - d * h).imag), P.nib, width=h)
    heads = []
    for side in (1, -1):
        back = tip - d * 190 + 1j * d * side * 160
        heads.append(Stroke(Skel(back.real, back.imag).line(tip.real, tip.imag), P.nib, width=h))
    return Glyph([shaft, *heads, ellipse((tip.real - d.real * h * 0.4, tip.imag - d.imag * h * 0.4), h * 0.62)], 0, w, (0, 0), width=w)


@glyph("→")
def arrowright(P):
    return arrow(P, 0)


@glyph("←")
def arrowleft(P):
    return arrow(P, 180)


@glyph("↑")
def arrowup(P):
    return arrow(P, 90)


@glyph("↓")
def arrowdown(P):
    return arrow(P, -90)


# ---------------------------------------------------------------- currency and signs

def scaled(path, s, dx=0.0, dy=0.0):
    return path.transform(s, 0, 0, s, dx, dy)


def letter_ink(fn, P):
    g = fn(P)
    return union(g.parts), g


@glyph("$")
def dollar(P):
    import roman
    ink, g = letter_ink(roman.S_, P.heavier(0.92))
    f = P.fig / P.cap
    ink = scaled(ink, f * 0.96, 0, P.fig * 0.02)
    w = g.right * f * 0.96
    h = P.H * 1.25 + P.grow * 0.3
    line = pathops_box(w / 2 - h / 2, -90, w / 2 + h / 2, P.fig + 80)
    return Glyph([ink, line], 0, w, (0.6, 0.6))


@glyph("¢")
def cent(P):
    from kit import letter
    g = letter(P, "c")
    ink = union(g.parts)
    w = g.right
    h = P.H * 1.25 + P.grow * 0.3
    line = pathops_box(w / 2 + 6 - h / 2, -90, w / 2 + 6 + h / 2, P.xh + 90)
    return Glyph([ink, line], 0, w, (0.74, 0.46))


@glyph("£")
def sterling(P):
    k = Kit(P)
    nib = P.fignib
    F = P.fig
    S = P.S * 1.02
    w = fig_w(P, 440)
    b = P.H * 1.25 + P.grow * 0.3
    xs = w * 0.3
    sk = Skel(w * 0.9, F * 0.78)
    sk.to(w * 0.58, F + P.ov - nib.width(0) / 2, 120, 180, 0.62)
    sk.to(xs, F * 0.72, 180, -90, 0.6)
    sk.line(xs, F * 0.3)
    sk.to(xs - 56, b * 0.45, -90, -120, 0.6)
    hook = Stroke(sk, nib, start=("cut", 96), mod=k.beak(amount=0.35), width=None)
    base = arm(k, P, 0, w, 0, b, "up", True)
    cross = arm(k, P, w * 0.04, w * 0.66, F * 0.46, b, "mid")
    return Glyph([hook, base, cross], 0, w, (0.5, 0.4))


@glyph("¥")
def yen(P):
    import roman
    ink, g = letter_ink(roman.Y, P)
    f = P.fig / P.cap
    ink = scaled(ink, f, 0, 0)
    w = g.right * f
    b = P.H * 1.25 + P.grow * 0.3
    bars = [arm(Kit(P), P, w * 0.16, w * 0.84, P.fig * 0.36, b, "mid"), arm(Kit(P), P, w * 0.16, w * 0.84, P.fig * 0.2, b, "mid")]
    return Glyph([ink] + bars, 0, w, (0.2, 0.2))


@glyph("€")
def euro(P):
    import roman
    ink, g = letter_ink(roman.C_, P.heavier(0.94))
    f = P.fig / P.cap
    ink = scaled(ink, f, 70, 0)
    w = g.right * f + 70
    b = P.H * 1.25 + P.grow * 0.3
    bars = [arm(Kit(P), P, 0, w * 0.66, P.fig * 0.58, b, "mid", start_cut=("cut", 64)),
            arm(Kit(P), P, 0, w * 0.6, P.fig * 0.4, b, "mid", start_cut=("cut", 64))]
    return Glyph([ink] + bars, 0, w, (0.3, 0.4))


@glyph("¤")
def currency(P):
    r = 160 + P.grow * 0.3
    cx, cy = r + 70, P.axis
    nib = P.nib.__class__(P.S * 0.62 + 8, P.H, P.angle, P.press)
    ring = bowl_o(P, cx, cy, r, cy + r, cy - r, k=0.56, nib=nib)
    h = P.S * 0.5 + 8
    ticks = []
    for ang in (45, 135, 225, 315):
        d = complex(cos(radians(ang)), sin(radians(ang)))
        a, b = complex(cx, cy) + d * (r - 20), complex(cx, cy) + d * (r + 80)
        ticks.append(Stroke(Skel(a.real, a.imag).line(b.real, b.imag), P.nib, width=h))
    return Glyph([ring] + ticks, 0, 2 * cx, (0.3, 0.3))


@glyph("§")
def section(P):
    """Two interlocked s-curves turned about one centre; their inner halves make the middle loop."""
    k = Kit(P)
    nib = P.nib
    S = P.S * 0.92
    wt, wv = nib.width(3.14159), nib.width(-1.5708)
    w = 2 * S + counter(P) * 0.6 + 40
    top, bottom = P.cap + P.ov, -0.16 * P.cap
    cx, cy = w / 2, (top + bottom) / 2
    ry = (top - bottom) * 0.205
    sk = Skel(w - 14, top - 0.13 * (top - bottom))
    sk.to(cx + 4, top - wt / 2, 152, 180, 0.62)
    sk.to(wv / 2 + 8, top - 0.2 * (top - bottom), 180, -90, 0.6, 0.62)
    sk.to(cx + 6, cy + ry - wt / 2, -90, -10, 0.56, 0.62)
    sk.to(w - wv / 2 - 6, cy, -10, -90, 0.62, 0.62)
    sk.to(cx, cy - ry + wt / 2, -90, 180, 0.62)
    sk.to(wv / 2 + 14, cy - ry * 0.2, 180, 96, 0.62)
    upper = Stroke(sk, nib, start=("cut", 96), end=None, mod=k.beak(amount=0.45)).outline()
    lower = upper.transform(-1, 0, 0, -1, 2 * cx, 2 * cy)
    return Glyph([upper, lower], 0, w, (0.6, 0.6))


@glyph("¶")
def paragraph(P):
    S = P.S * 0.9
    w = 470 + P.grow
    x1, x2 = w * 0.55, w - S / 2
    bowl = ellipse((w * 0.32, P.cap * 0.7), w * 0.32, P.cap * 0.3)
    stems = [pathops_box(x1 - S / 2, P.desc + 40, x1 + S / 2, P.cap), pathops_box(x2 - S / 2, P.desc + 40, x2 + S / 2, P.cap)]
    top = pathops_box(w * 0.3, P.cap - P.H * 1.3, w, P.cap)
    return Glyph([bowl, top] + stems, 0, w, (0.5, 1.0))


@glyph("@")
def at(P):
    import roman
    S = P.S
    nib = P.nib
    w = 860 + P.grow * 1.6
    cx, cy = w / 2, P.cap * 0.42
    R = w / 2
    ga = roman.o(P)
    ow = ga.right
    inner_x = cx - ow * 0.42
    inner = union(roman.o(P).parts).transform(0.8, 0, 0, 0.8, inner_x, cy - P.xh * 0.4)
    xs = inner_x + ow * 0.8 - S * 0.2
    stem = Stroke(Skel(xs, P.xh * 0.8 + cy - P.xh * 0.4 + 10).line(xs, cy - P.xh * 0.4 + 40), nib, width=S * 0.9,
                  start=("cut", 0))
    sk = Skel(xs, cy - P.xh * 0.4 + 60)
    sk.to(xs + 50, cy - P.xh * 0.4 - 6 + nib.width(0) / 2, -90, 0, 0.6)
    sk.to(w - nib.width(1.57) / 2, cy + 20, 0, 90, 0.62)
    sk.to(cx, cy + R - nib.width(0) / 2, 90, 180, 0.6)
    sk.to(nib.width(-1.57) / 2, cy, 180, -90, 0.58)
    sk.to(cx + 10, cy - R + nib.width(0) / 2, -90, 0, 0.58)
    sk.to(w * 0.86, cy - R * 0.7, 0, 40, 0.6)
    ring = Stroke(sk, nib, end=("cut", P.angle + 90))
    return Glyph([inner, stem, ring], 0, w, (0.5, 0.5))


@glyph("&")
def ampersand(P):
    k = Kit(P)
    nib = P.nib
    S = P.S
    w = 640 + P.grow * 1.2
    cap = P.cap
    wv = nib.width(-1.5708)
    sk = Skel(w * 0.56, cap * 0.82)
    sk.to(w * 0.38, cap + P.ov - nib.width(0) / 2, 112, 180, 0.62)
    sk.to(w * 0.17, cap * 0.8, 180, -90, 0.6)
    sk.to(w * 0.38, cap * 0.5, -90, -48, 0.6, 0.5)
    sk.line(w * 0.86, 0 - 20)
    upper = Stroke(sk, nib, start=None, end=("cut", 0, (0, 0)))
    upper = cut(upper.outline(), (0, 0), 0, (0, cap))
    sk = Skel(w * 0.56, cap * 0.82)
    sk.to(w * 0.4, cap * 0.58, -100, -150, 0.6)
    sk.to(wv / 2, cap * 0.24, -150, -90, 0.6)
    sk.to(w * 0.34, -P.ov + nib.width(0) / 2, -90, 0, 0.6)
    sk.to(w * 0.7, cap * 0.22, 0, 52, 0.6)
    sk.line(w * 0.8, cap * 0.4)
    lower = Stroke(sk, nib, end=("cut", 0))
    flag = Stroke(Skel(w * 0.72, cap * 0.4 + 12).line(w, cap * 0.4 + 12), nib, width=P.H * 1.3 + P.grow * 0.3, end=("cut", 70))
    return Glyph([upper, lower, flag], 0, w, (0.6, 0.2))


@glyph("#")
def numbersign(P):
    h = math_w(P)
    w = 600
    parts = []
    for x in (w * 0.36, w * 0.66):
        parts.append(Stroke(Skel(x - 40, 0).line(x + 40, P.fig), P.nib, width=h, start=("cut", 0), end=("cut", 0)))
    for y in (P.fig * 0.32, P.fig * 0.66):
        parts.append(hbar(w * 0.08, w * 0.94, y, h))
    return Glyph(parts, 0, w, (0.3, 0.3))


def small_ring(P, cx, cy, rx, ry):
    nib = P.nib.__class__(P.S * 0.66 + 6, P.H * 0.95, P.angle, P.press)
    return bowl_o(P, cx, cy, rx, cy + ry, cy - ry, k=0.58, nib=nib)


@glyph("%")
def percent(P):
    w = 700 + P.grow
    rx, ry = 120, 160
    F = P.fig
    a = small_ring(P, rx + 10, F - ry, rx, ry)
    b = small_ring(P, w - rx - 10, ry, rx, ry)
    s = slab(P, w * 0.82, w * 0.18, F + 10, -10, P.H * 1.3 + P.grow * 0.3, "right")
    s = cut(cut(s.outline(), (0, F + 10), 0, (0, 0)), (0, -10), 0, (0, F))
    return Glyph([a, b, s], 0, w, (0.4, 0.4))


@glyph("‰")
def perthousand(P):
    g = percent(P)
    w = 700 + P.grow
    rx, ry = 120, 160
    c = small_ring(P, w + rx + 30, ry, rx, ry)
    return Glyph(g.parts + [c], 0, w + 2 * rx + 40, (0.4, 0.4))


def superior(P, fn, x=0.0, y=None, s=0.6):
    """A figure drawn a little heavier, then set small."""
    q = P.heavier(1.22)
    g = fn(q)
    ink = union(g.parts)
    y = P.cap - P.fig * s if y is None else y
    lsb = g.sb[0] * P.U * 0.5
    ink = scaled(ink, s, x + lsb * s - g.left * s, y)
    return ink, (g.right - g.left) * s + lsb * s


SUPS = {"¹": "1", "²": "2", "³": "3"}


def make_sup(ch):
    def fn(P):
        ink, w = superior(P, GLYPHS[SUPS[ch]])
        return Glyph([ink], 0, w, (0.3, 0.3))
    return fn


for _c in SUPS:
    GLYPHS[_c] = make_sup(_c)


def fraction(num, den):
    def fn(P):
        a, wa = superior(P, GLYPHS[num], 0)
        x = wa + 40
        bar = slab(P, x + 210, x - 20, P.cap, 0, P.H * 1.3 + P.grow * 0.3, "right")
        bar = cut(cut(bar.outline(), (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
        b, wb = superior(P, GLYPHS[den], x + 130, 0)
        return Glyph([a, bar, b], 0, x + 130 + wb, (0.3, 0.3))
    return fn


GLYPHS["¼"] = fraction("1", "4")
GLYPHS["½"] = fraction("1", "2")
GLYPHS["¾"] = fraction("3", "4")


def ordinal(ch):
    def fn(P):
        from kit import letter
        q = P.heavier(1.2)
        g = letter(q, ch)
        ink = union(g.parts)
        s = 0.62
        left = g.left
        ink = scaled(ink, s, -left * s + 10, P.cap - P.xh * s)
        w = (g.right - left) * s + 20
        bar = hbar(0, w, P.cap - P.xh * s - 70, P.H * 1.1 + P.grow * 0.25)
        return Glyph([ink, bar], 0, w, (0.4, 0.4))
    return fn


GLYPHS["ª"] = ordinal("a")
GLYPHS["º"] = ordinal("o")


def circled(letter_fn, P):
    import roman
    R = 360 + P.grow
    cx, cy = R + 10, P.cap / 2
    nib = P.nib.__class__(P.S * 0.62 + 6, P.H * 0.9, P.angle, P.press)
    ring = bowl_o(P, cx, cy, R, cy + R, cy - R, k=0.56, nib=nib)
    q = P.heavier(1.1)
    g = letter_fn(q)
    ink = union(g.parts)
    s = 0.5
    x0, y0, x1, y1 = ink.bounds
    ink = scaled(ink, s, cx - (x0 + x1) / 2 * s, cy - P.cap / 2 * s)
    return [ring, ink], 2 * cx


@glyph("©")
def copyright(P):
    import roman
    parts, w = circled(roman.C_, P)
    return Glyph(parts, 0, w, (0.4, 0.4))


@glyph("®")
def registered(P):
    import roman
    parts, w = circled(roman.R, P)
    return Glyph(parts, 0, w, (0.4, 0.4))


@glyph("™")
def trademark(P):
    import roman
    q = P.heavier(1.25)
    s = 0.5
    parts = []
    x = 0
    for fn in (roman.T, roman.M):
        g = fn(q)
        ink = union(g.parts)
        x0 = ink.bounds[0]
        parts.append(scaled(ink, s, x - x0 * s, P.cap - P.cap * s))
        x += (ink.bounds[2] - x0) * s + 30
    return Glyph(parts, 0, x - 30, (0.4, 0.4))


@glyph("ƒ")
def florin(P):
    k = Kit(P)
    S = P.S * 0.98
    x0 = S / 2 + 140
    nib = P.nib
    wt = nib.width(3.14159)
    sk = Skel(x0 + S / 2 + 120, P.asc - 50)
    sk.to(x0 + S * 0.5 + 10, P.asc + P.ov - wt / 2, 158, 180, 0.62)
    sk.to(x0, P.asc - 170, 180, -90, 0.56, 0.6)
    sk.line(x0, P.desc + 160)
    sk.to(x0 - 80, P.desc - P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(x0 - 200, P.desc + 50, 180, 164, 0.6)
    stem = Stroke(sk, nib, start=("cut", 96), end=("cut", 96), mod=k.both(k.beak(), k.beak(start=False)))
    bar_h = P.H * 1.08
    sk = Skel(x0 - S / 2 - 70, P.xh - bar_h / 2)
    sk.line(x0 + S / 2 + 90, P.xh - bar_h / 2)
    bar = Stroke(sk, P.nib, start=("cut", 64), end=("cut", 90), width=bar_h)
    return Glyph([stem, bar], x0 - S / 2 - 70, x0 + S / 2 + 90, (0.3, 0.1))
