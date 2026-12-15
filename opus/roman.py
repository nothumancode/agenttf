"""Upright Opus: the roman lowercase and capitals."""

from math import radians, tan

import pathops

from kit import Glyph, Kit, letter
from pen import C, Skel, Stroke, cut, ellipse, union

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def counter(P, base=252):
    return base - P.grow * 0.45


def arch(k, P, x0, x1, top=None, branch=0.64, foot="flat", w=None):
    """The shoulder of n, m and h: a slur leaving the stem and landing as a stem."""
    top = top or P.xh
    w = w or P.S
    nib = P.nib
    wt = nib.width(0)
    xm = x0 + (x1 - x0) * 0.52
    sk = Skel(x0 + w * 0.08, top * branch)
    sk.to(xm, top + P.ov * 0.7 - wt / 2, 64, 0, 0.66, 0.6)
    sk.to(x1, top * 0.56, 0, -90, 0.6, 0.7)
    sk.line(x1, 0)
    mod = k.flare(end=True)
    return Stroke(sk, nib, start=None, end=("cut", 0), mod=mod)


@glyph("n")
def n(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    x0, x1 = S / 2, S * 1.5 + c
    return Glyph([k.stem(x0, P.xh, 0), arch(k, P, x0, x1)], 0, 2 * S + c, (1.0, 0.94))


@glyph("h")
def h(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    x0, x1 = S / 2, S * 1.5 + c
    return Glyph([k.stem(x0, P.asc, 0), arch(k, P, x0, x1)], 0, 2 * S + c, (1.0, 0.94))


@glyph("m")
def m(P):
    k = Kit(P)
    S = P.S
    c = counter(P) * 0.84
    x0, x1, x2 = S / 2, S * 1.5 + c, S * 2.5 + 2 * c
    return Glyph([k.stem(x0, P.xh, 0), arch(k, P, x0, x1), arch(k, P, x1, x2, branch=0.66)],
                 0, 3 * S + 2 * c, (1.0, 0.94))


@glyph("r")
def r(P):
    k = Kit(P)
    S = P.S
    x0 = S / 2
    c = counter(P)
    sk = Skel(x0 + S * 0.08, P.xh * 0.6)
    wt = P.nib.width(0)
    sk.to(x0 + S * 0.5 + c * 0.42, P.xh + P.ov * 0.6 - wt / 2, 62, 0, 0.62, 0.62)
    sk.to(x0 + S * 0.5 + c * 0.78, P.xh * 0.93, 0, -32, 0.6)
    arm = Stroke(sk, P.nib, end=("cut", 70))
    return Glyph([k.stem(x0, P.xh, 0), arm], 0, S + c * 0.78 + 4, (1.0, 0.25))


def bowl_o(P, cx, cy, half_w, top, bottom, k=0.57, nib=None):
    nib = nib or P.nib
    wl, wr, wt, wb = nib.width(-1.5708), nib.width(1.5708), nib.width(3.14159), nib.width(0)
    sk = Skel(cx, top - wt / 2)
    sk.to(cx - half_w + wl / 2, cy, 180, -90, k)
    sk.to(cx, bottom + wb / 2, -90, 0, k)
    sk.to(cx + half_w - wr / 2, cy, 0, 90, k)
    sk.to(cx, top - wt / 2, 90, 180, k)
    return Stroke(sk, nib, closed=True)


@glyph("o")
def o(P):
    S = P.S
    c = counter(P)
    w = 2 * S + c + 26
    st = bowl_o(P, w / 2, P.xh / 2, w / 2, P.xh + P.ov, -P.ov)
    return Glyph([st], 0, w, (0.74, 0.74))


@glyph("p")
def p(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    x0 = S / 2
    xr = 2 * S + c + 12
    nib = P.nib
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    xm = x0 + (xr - x0) * 0.5
    sk = Skel(x0 + S * 0.1, P.xh * 0.58)
    sk.to(xm, P.xh + P.ov - wt / 2, 50, 0, 0.62, 0.6)
    sk.to(xr - wr / 2, P.xh * 0.47, 0, -90, 0.6)
    sk.to(xm - 10, -P.ov + wb / 2, -90, 180, 0.6)
    sk.to(x0 + S * 0.1, P.xh * 0.12, 180, 135, 0.55)
    return Glyph([k.stem(x0, P.xh, P.desc), Stroke(sk, nib)], 0, xr, (1.0, 0.74))


@glyph("b")
def b(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    x0 = S / 2
    xr = 2 * S + c + 12
    nib = P.nib
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    xm = x0 + (xr - x0) * 0.5
    sk = Skel(x0 + S * 0.1, P.xh * 0.6)
    sk.to(xm, P.xh + P.ov - wt / 2, 60, 0, 0.62, 0.6)
    sk.to(xr - wr / 2, P.xh * 0.45, 0, -90, 0.6)
    sk.to(xm - 6, -P.ov + wb / 2, -90, 180, 0.6)
    sk.to(x0 + S * 0.1, P.xh * 0.1, 180, 150, 0.5)
    return Glyph([k.stem(x0, P.asc, 0, foot="flat", flare=0.0), Stroke(sk, nib)], 0, xr, (1.0, 0.74))


def left_bowl(P, xl, x1, top_join=0.66, bottom_join=0.2):
    nib = P.nib
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    xm = xl + (x1 - xl) * 0.5
    sk = Skel(x1 - P.S * 0.1, P.xh * top_join)
    sk.to(xm + 6, P.xh + P.ov - wt / 2, 118, 180, 0.6, 0.62)
    sk.to(xl + wl / 2, P.xh * 0.5, 180, -90, 0.6)
    sk.to(xm + 10, -P.ov + wb / 2, -90, 0, 0.6)
    sk.to(x1 - P.S * 0.1, P.xh * bottom_join, 0, 50, 0.5)
    return Stroke(sk, nib)


@glyph("d")
def d(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    x1 = S + c + 12 + S / 2
    return Glyph([left_bowl(P, 0, x1), k.stem(x1, P.asc, 0, foot="turn")], 0, x1 + S / 2 + k.turn_reach(), (0.74, 0.12),
                 anchor=x1 / 2 + 10)


@glyph("q")
def q(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    x1 = S + c + 12 + S / 2
    return Glyph([left_bowl(P, 0, x1, 0.7, 0.16), k.stem(x1, P.xh + P.ov * 0.4, P.desc, head="flat")],
                 0, x1 + S / 2, (0.74, 1.0))


@glyph("u")
def u(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    x0, x1 = S / 2, S * 1.5 + c
    nib = P.nib
    wb = nib.width(0)
    xm = x0 + (x1 - x0) * 0.5
    sk = Skel(x0, P.xh + 90)
    sk.line(x0, P.xh * 0.42)
    sk.to(xm - 4, -P.ov * 0.7 + wb / 2, -90, 0, 0.62, 0.62)
    sk.to(x1 - S * 0.08, P.xh * 0.4, 0, 66, 0.62, 0.6)
    left = Stroke(sk, nib)
    wedge, line = k.attack(x0, P.xh)
    left = cut(union([left, wedge]), line[0], line[1], C(x0, 0))
    return Glyph([left, k.stem(x1, P.xh, 0, foot="turn")], 0, x1 + S / 2 + k.turn_reach(), (0.94, 0.12),
                 anchor=(x0 + x1) / 2)


@glyph("i")
def i(P):
    k = Kit(P)
    S = P.S
    x0 = S / 2
    return Glyph([k.stem(x0, P.xh, 0, foot="turn"), k.dot(x0 + 2, P.xh + 0.32 * P.xh)], 0, S + k.turn_reach(), (1.0, 0.12),
                 anchor=x0)


@glyph("ı")
def dotlessi(P):
    k = Kit(P)
    S = P.S
    x0 = S / 2
    return Glyph([k.stem(x0, P.xh, 0, foot="turn")], 0, S + k.turn_reach(), (1.0, 0.12), anchor=x0)


@glyph("l")
def l(P):
    k = Kit(P)
    S = P.S
    x0 = S / 2
    return Glyph([k.stem(x0, P.asc, 0, foot="turn")], 0, S + k.turn_reach(), (1.0, 0.12), anchor=x0)


@glyph("t")
def t(P):
    k = Kit(P)
    S = P.S * 0.96
    x0 = S / 2 + 30
    turn = {"reach": 0.5 * S + 84}
    stem = k.stem(x0, P.xh + 0.21 * P.xh, 0, head=("cut", P.angle + 6), foot="turn", w=S, turn=turn)
    bar_h = P.H * 1.08
    sk = Skel(x0 - S / 2 - 50, P.xh - bar_h / 2)
    sk.line(x0 + S / 2 + 118, P.xh - bar_h / 2)
    bar = Stroke(sk, P.nib, start=("cut", 64), end=("cut", 90), width=bar_h)
    return Glyph([stem, bar], x0 - S / 2 - 50, x0 + S / 2 + k.turn_reach(S, turn), (0.3, 0.1), anchor=x0 + 20)


@glyph("a")
def a(P, tail=True):
    k = Kit(P)
    S = P.S
    c = counter(P) * 0.86
    x1 = S + c + S / 2
    nib = P.nib
    wt = nib.width(0)
    xm = (x1 + S * 0.3) / 2
    sk = Skel(S * 0.34, P.xh * 0.75)
    sk.to(xm, P.xh + P.ov - wt / 2, 30, 0, 0.62, 0.62)
    sk.to(x1, P.xh * 0.6, 0, -90, 0.62, 0.7)
    reach = k.turn_reach()
    knee = 0.2 * P.xh + S * 0.3
    if tail:
        sk.line(x1, knee)
        sk.to(x1 + S * 0.5 + 30, -P.ov * 0.7 + nib.width(0) / 2, -90, 0, 0.6, 0.62)
        sk.to(x1 + S * 0.5 + reach, 0.12 * P.xh, 0, 42, 0.55, 0.5)
        hood = Stroke(sk, nib, start=("cut", 100), end=("cut", P.angle + 90), mod=k.beak())
    else:
        sk.line(x1, 0)
        hood = Stroke(sk, nib, start=("cut", 100), end=("cut", 0), mod=k.both(k.beak(), k.flare(end=True, amount=0.07, length=P.xh * 0.3)))
    wl, wb = nib.width(-1.5708), nib.width(0)
    bx = S * 0.04
    sk = Skel(x1, P.xh * 0.55)
    sk.to(bx + wl / 2, P.xh * 0.24, 194, -90, 0.6, 0.62)
    sk.to((bx + x1) / 2 - 6, -P.ov + wb / 2, -90, 0, 0.62)
    sk.to(x1 - S * 0.12, P.xh * 0.2, 0, 64, 0.55)
    bowl = Stroke(sk, nib)
    if not tail:
        return Glyph([hood, bowl], bx, x1 + S / 2, (0.8, 0.94), anchor=(bx + x1) / 2 + 10)
    return Glyph([hood, bowl], bx, x1 + S / 2 + reach, (0.8, 0.12), anchor=(bx + x1) / 2 + 10)


@glyph("e")
def e(P):
    S = P.S
    c = counter(P)
    w = 2 * S + c + 10
    nib = P.nib
    wt, wl, wb, wr = nib.width(3.14159), nib.width(-1.5708), nib.width(0), nib.width(1.5708)
    bar_h = P.H * 1.1
    yb = P.xh * 0.54
    cx = w / 2
    sk = Skel(w - wr / 2, yb)
    sk.to(cx, P.xh + P.ov - wt / 2, 90, 180, 0.6)
    sk.to(wl / 2, P.xh * 0.5, 180, -90, 0.58)
    sk.to(cx + 8, -P.ov + wb / 2, -90, 0, 0.6)
    sk.to(w - 14, P.xh * 0.2, 0, 40, 0.55)
    bowl = Stroke(sk, nib, start=None, end=("cut", P.angle + 90))
    sk = Skel(wl / 2, yb)
    sk.line(w - wr / 2, yb)
    bar = Stroke(sk, nib, width=bar_h * 2)
    bar = cut(bar.outline(), (0, yb), 0, (0, yb + 50))
    return Glyph([bowl, bar], 0, w, (0.74, 0.62))


@glyph("c")
def c_(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    w = 2 * S + c - 4
    nib = P.nib
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    cx = w / 2 + 6
    sk = Skel(w - 8, P.xh * 0.79)
    sk.to(cx, P.xh + P.ov - wt / 2, 150, 180, 0.62)
    sk.to(wl / 2, P.xh * 0.5, 180, -90, 0.58)
    sk.to(cx + 4, -P.ov + wb / 2, -90, 0, 0.6)
    sk.to(w - 14, P.xh * 0.2, 0, 40, 0.55)
    bowl = Stroke(sk, nib, start=("cut", 96), end=("cut", P.angle + 90), mod=k.beak())
    return Glyph([bowl], 0, w, (0.74, 0.46))


@glyph("s")
def s(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    w = S * 2 + counter(P) * 0.4 + 22
    wt, wb, wv = nib.width(3.14159), nib.width(0), nib.width(-1.5708)
    cx = w / 2
    sk = Skel(w - 12, P.xh * 0.8)
    sk.to(cx + 4, P.xh + P.ov - wt / 2, 152, 180, 0.62)
    sk.to(wv / 2 + 6, P.xh * 0.74, 180, -90, 0.6, 0.62)
    sk.to(cx, P.xh * 0.5, -90, -24, 0.6, 0.62)
    sk.to(w - wv / 2 - 4, P.xh * 0.25, -24, -90, 0.62, 0.6)
    sk.to(cx - 6, -P.ov + wb / 2, -90, 180, 0.62)
    sk.to(10, P.xh * 0.2, 180, 160, 0.62)
    st = Stroke(sk, nib, start=("cut", 96), end=("cut", 96), mod=k.both(k.beak(amount=0.45), k.beak(False, amount=0.45)))
    return Glyph([st], 0, w, (0.66, 0.62))



def diagonal(P, a, b, w, start=("cut", 0), end=("cut", 0), mod=None):
    sk = Skel(*a)
    sk.line(*b)
    return Stroke(sk, P.nib, start=start, end=end, width=w if not callable(w) else w, mod=mod)


def slab(P, edge_top, edge_bottom, ytop, ybot, w, side="left", ext=60):
    """A straight stroke given one of its edges: (edge_top at ytop) to (edge_bottom at ybot)."""
    from math import atan2, sin
    dx, dy = edge_top - edge_bottom, ytop - ybot
    half = (w / 2) / abs(sin(atan2(dy, dx)))
    off = half if side == "left" else -half
    slope = dx / dy
    top = (edge_top + off + slope * ext, ytop + ext)
    bot = (edge_bottom + off - slope * ext, ybot - ext)
    sk = Skel(*top)
    sk.line(*bot)
    return Stroke(sk, P.nib, width=w)


def vee(P, xl, xr, apex, top, bottom, thick, thin, flat=None):
    """Two diagonals meeting low: the heavy downstroke and the light return."""
    flat = 8 if flat is None else flat
    a = slab(P, xl, apex - flat / 2, top, bottom, thick, "left")
    b = slab(P, xr, apex + flat / 2, top, bottom, thin, "right")
    ink = union([a, b])
    return cut(cut(ink, (0, top), 0, (0, bottom)), (0, bottom), 0, (0, top))


@glyph("v")
def v(P):
    S = P.S
    w = S * 2 + counter(P) * 0.92 + 10
    thick, thin = S * 1.04, P.H * 1.18 + P.grow * 0.25
    return Glyph([vee(P, 0, w, w * 0.53, P.xh, -P.ov * 0.6, thick, thin)], 0, w, (0.18, 0.18))


@glyph("w")
def w_(P):
    S = P.S
    half = S * 1.7 + counter(P) * 0.62
    w = half * 2 - S * 0.5
    thick, thin = S * 1.0, P.H * 1.15 + P.grow * 0.25
    left = vee(P, 0, half, half * 0.52, P.xh, -P.ov * 0.6, thick, thin)
    right = vee(P, w - half, w, w - half + half * 0.52, P.xh, -P.ov * 0.6, thick, thin)
    return Glyph([left, right], 0, w, (0.18, 0.18))


@glyph("y")
def y(P):
    k = Kit(P)
    S = P.S
    w = S * 2 + counter(P) * 0.92 + 10
    thick, thin = S * 1.04, P.H * 1.2 + P.grow * 0.3
    ax = w * 0.5
    top = P.xh
    a = diagonal(P, (thick / 2, top), (ax + thick * 0.2, -40), thick)
    a = cut(cut(a.outline(), (0, top), 0, (0, 0)), (0, 0), 0, (0, top))
    dx = (ax - (w - thin / 2)) / (top - 0)
    sk = Skel(w - thin / 2, top + 60)
    yb = P.desc * 0.52
    xb = (w - thin / 2) + dx * (top - yb) * 1.0
    sk.line(xb, yb)
    wb = P.nib.width(0)
    sk.to(xb - 70, P.desc - P.ov * 0.4 + wb / 2, -90 + 22, 180, 0.62)
    sk.to(xb - 200, P.desc + 36, 180, 166, 0.6)
    tail = Stroke(sk, P.nib, start=("cut", 0, (0, top)), end=("cut", 96), mod=k.beak(start=False),
                  width=lambda d, a, b: thin if a < (top - yb) * 1.02 else None)
    tail = Stroke(sk, P.nib, start=("cut", 0, (0, top)), end=("cut", 96), mod=k.beak(start=False))
    return Glyph([a, tail], 0, w, (0.18, 0.18))


@glyph("x")
def x(P):
    S = P.S
    w = S * 2 + counter(P) * 0.86
    thick, thin = S * 1.04, P.H * 1.2 + P.grow * 0.3
    a = diagonal(P, (thick / 2 - 4, P.xh + 40), (w - thick / 2 + 4, -40), thick)
    b = diagonal(P, (w - thin / 2 - 10, P.xh + 40), (thin / 2 + 10, -40), thin)
    ink = union([a, b])
    ink = cut(cut(ink, (0, P.xh), 0, (0, 0)), (0, 0), 0, (0, P.xh))
    return Glyph([ink], 0, w, (0.22, 0.22))


@glyph("z")
def z(P):
    S = P.S
    w = S * 1.5 + counter(P) * 0.82
    bar = P.H * 1.25 + P.grow * 0.3
    diag = S * 0.98
    t = diagonal(P, (6, P.xh - bar / 2), (w, P.xh - bar / 2), bar, start=("cut", 64), end=None)
    btm = diagonal(P, (0, bar / 2), (w - 4, bar / 2), bar, start=None, end=("cut", 64))
    d = diagonal(P, (w - diag * 0.5, P.xh - bar), (diag * 0.5, bar), diag, start=None, end=None)
    ink = union([t, btm, d])
    ink = cut(cut(ink, (0, P.xh), 0, (0, 0)), (0, 0), 0, (0, P.xh))
    return Glyph([ink], 0, w, (0.5, 0.5))


@glyph("k")
def k_(P):
    k = Kit(P)
    S = P.S
    x0 = S / 2
    c = counter(P)
    thin, thick = P.H * 1.2 + P.grow * 0.3, S * 1.02
    xr = S + c * 0.86
    arm = diagonal(P, (xr - thin * 0.3, P.xh + 40), (S * 0.5, P.xh * 0.22), thin, start=None, end=None)
    arm = cut(arm.outline(), (0, P.xh), 0, (0, 0))
    leg = diagonal(P, (S + c * 0.16, P.xh * 0.5), (xr + thick * 0.15, -40), thick, start=None, end=None)
    leg = cut(leg.outline(), (0, 0), 0, (0, P.xh))
    return Glyph([k.stem(x0, P.asc, 0), arm, leg], 0, xr + thick * 0.4, (1.0, 0.2))


@glyph("f")
def f(P):
    k = Kit(P)
    S = P.S * 0.98
    x0 = S / 2 + 50
    nib = P.nib
    wt = nib.width(3.14159)
    sk = Skel(x0 + S / 2 + 128, P.asc - 50)
    sk.to(x0 + S * 0.5 + 10, P.asc + P.ov - wt / 2, 158, 180, 0.62)
    sk.to(x0, P.asc - 170, 180, -90, 0.56, 0.6)
    sk.line(x0, 0)
    stem = Stroke(sk, nib, start=("cut", 96), end=("cut", 0), mod=k.both(k.beak(), k.flare(end=True, amount=0.07, length=P.xh * 0.3)))
    bar_h = P.H * 1.08
    sk = Skel(x0 - S / 2 - 56, P.xh - bar_h / 2)
    sk.line(x0 + S / 2 + 104, P.xh - bar_h / 2)
    bar = Stroke(sk, P.nib, start=("cut", 64), end=("cut", 90), width=bar_h)
    return Glyph([stem, bar], x0 - S / 2 - 56, x0 + S / 2 + 104, (0.3, 0.1))


@glyph("j")
def j(P):
    k = Kit(P)
    S = P.S
    x0 = S / 2 + 120
    nib = P.nib
    wb = nib.width(0)
    sk = Skel(x0, P.xh + 90)
    sk.line(x0, P.desc + 150)
    sk.to(x0 - 70, P.desc - P.ov * 0.5 + wb / 2, -90, 180, 0.62)
    sk.to(x0 - 190, P.desc + 40, 180, 164, 0.6)
    st = Stroke(sk, nib, end=("cut", 96), mod=k.beak(start=False))
    wedge, line = k.attack(x0, P.xh)
    ink = cut(union([st, wedge]), line[0], line[1], C(x0, 0))
    return Glyph([ink, k.dot(x0 + 2, P.xh + 0.32 * P.xh)], x0 - S / 2, x0 + S / 2, (1.0, 0.94))


@glyph("g")
def g(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    c = counter(P)
    bw = S * 2 + c * 0.66
    wt, wb, wv = nib.width(0), nib.width(0), nib.width(-1.5708)
    top, low = P.xh + P.ov, P.xh * 0.25
    bowl = bowl_o(P, bw / 2 + 8, (top + low) / 2, bw / 2, top, low, k=0.6)
    ear_y = P.xh - wt * 0.5 - 6
    sk = Skel(bw * 0.62, ear_y - 10)
    sk.to(bw + 66, ear_y + 4, 8, 0, 0.5)
    ear = Stroke(sk, nib, start=None, end=("cut", 70), width=P.H * 1.3 + P.grow * 0.25)
    W = bw + 44
    sk = Skel(bw * 0.34, low + 30)
    sk.to(bw * 0.46, P.xh * 0.06, -110, 0, 0.6, 0.5)
    sk.to(W - wv / 2 + 4, P.desc * 0.42, 0, -90, 0.62)
    sk.to(W * 0.48, P.desc - P.ov + wb / 2, -90, 180, 0.62)
    sk.to(wv / 2 - 6, P.desc * 0.48, 180, 90, 0.6)
    sk.to(W * 0.36, P.xh * 0.04, 90, 6, 0.62, 0.5)
    loop = Stroke(sk, nib)
    return Glyph([bowl, ear, loop], 0, max(W, bw + 66), (0.7, 0.2))


@glyph(" ")
def space(P):
    return Glyph([], 0, 0, (0, 0), width=round(P.xh * 0.5 + P.grow * 0.3))


# Capitals

def cap_stem(k, P, x, top=None, bottom=0, w=None, flare=0.1):
    top = P.cap if top is None else top
    return k.stem(x, top, bottom, head="flat", foot="flat", w=w or P.SC, flare=flare)


def arm(k, P, x0, x1, y, w, hang="down", spur=False, start_cut=None):
    """A horizontal arm hanging down from y (or standing up from y, or centred on y), cut square
    at x1 where an optional spur follows the direction of the hang."""
    if hang == "mid":
        y, hang = y + w / 2, "down"
    sk = Skel(x0, y)
    sk.line(x1, y)
    ink = Stroke(sk, P.capnib, width=w * 2, start=start_cut, end=("cut", 90)).outline()
    down = hang == "down"
    ink = cut(ink, (0, y), 0, (0, y - 100 if down else y + 100))
    if spur:
        edge = y - w if down else y + w
        ink = union([ink, k.spur(x1, edge, down, 0.3 * P.SC + 34, 0.5 * P.SC + 30, right=x1 > x0)])
    return ink


def cap_bar(P):
    return P.H * 1.22 + P.grow * 0.3


@glyph("H")
def H(P):
    k = Kit(P)
    SC = P.SC
    c = P.cap * 0.62 + P.grow * 0.2
    x1 = SC * 1.5 + c
    b = cap_bar(P)
    bar = arm(k, P, SC / 2, x1, P.cap * 0.52, b, hang="mid")
    return Glyph([cap_stem(k, P, SC / 2), cap_stem(k, P, x1), bar], 0, x1 + SC / 2, (1.0, 1.0))


@glyph("I")
def I(P):
    k = Kit(P)
    return Glyph([cap_stem(k, P, P.SC / 2)], 0, P.SC, (1.0, 1.0))


@glyph("E")
def E(P):
    k = Kit(P)
    SC = P.SC
    b = cap_bar(P)
    w = P.cap * 0.56 + P.grow * 0.4
    parts = [cap_stem(k, P, SC / 2, flare=0.0)]
    parts.append(arm(k, P, SC / 2, w, P.cap, b, "down", True))
    parts.append(arm(k, P, SC / 2, w * 0.86, P.cap * 0.52, b, "mid"))
    parts.append(arm(k, P, SC / 2, w + 10, 0, b, "up", True))
    return Glyph(parts, 0, w, (1.0, 0.4))


@glyph("F")
def F(P):
    k = Kit(P)
    SC = P.SC
    b = cap_bar(P)
    w = P.cap * 0.54 + P.grow * 0.4
    parts = [k.stem(SC / 2, P.cap, 0, head=None, foot="flat", w=SC, flare=0.1)]
    parts.append(arm(k, P, SC / 2, w, P.cap, b, "down", True))
    parts.append(arm(k, P, SC / 2, w * 0.84, P.cap * 0.5, b, "mid"))
    ink = cut(union(parts), (0, P.cap), 0, (0, 0))
    return Glyph([ink], 0, w, (1.0, 0.3))


@glyph("L")
def L(P):
    k = Kit(P)
    SC = P.SC
    b = cap_bar(P)
    w = P.cap * 0.55 + P.grow * 0.4
    parts = [k.stem(SC / 2, P.cap, 0, head="flat", foot=None, w=SC, flare=0.1)]
    parts.append(arm(k, P, SC / 2 - 2, w, 0, b, "up", True))
    return Glyph(parts, 0, w, (1.0, 0.24))


@glyph("T")
def T(P):
    k = Kit(P)
    SC = P.SC
    b = cap_bar(P)
    w = P.cap * 0.84 + P.grow * 0.5
    x = w / 2
    parts = [k.stem(x, P.cap, 0, head=None, foot="flat", w=SC, flare=0.1)]
    parts.append(arm(k, P, x, w, P.cap, b, "down", True))
    parts.append(arm(k, P, x, 0, P.cap, b, "down", True))
    ink = cut(union(parts), (0, P.cap), 0, (0, 0))
    return Glyph([ink], 0, w, (0.3, 0.3))


def whole_note(P, w):
    """The lead glyph's bowl: a full outer oval around a counter turned to the pen angle,
    like the hole of an engraved whole note. Hairlines at eleven and five o'clock."""
    from math import cos, sin
    top, bottom = P.cap + P.ov * 1.2, -P.ov * 1.2
    rx, ry = w / 2, (top - bottom) / 2
    centre = (w / 2, (top + bottom) / 2)

    def reach(deg):
        t = radians(deg)
        return 1 / ((cos(t) / rx) ** 2 + (sin(t) / ry) ** 2) ** 0.5

    tilt = P.angle
    thin, thick = P.H * 1.3 + 8, P.SC * 1.22
    a = reach(90 + tilt) - thin
    b = reach(tilt) - thick
    outer = ellipse(centre, rx, ry, k=0.57)
    inner = ellipse(centre, b, a, rotate=tilt, k=0.56)
    return pathops.op(outer, inner, pathops.PathOp.DIFFERENCE)


@glyph("O")
def O(P):
    w = P.cap * 1.04 + P.grow * 0.7
    return Glyph([whole_note(P, w)], 0, w, (0.76, 0.76))


@glyph("Q")
def Q(P):
    k = Kit(P)
    w = P.cap * 1.04 + P.grow * 0.7
    st = whole_note(P, w)
    sk = Skel(w * 0.42, P.cap * 0.06)
    sk.to(w * 0.66, -P.cap * 0.07, -38, -6, 0.62)
    sk.to(w * 1.02, -P.cap * 0.1, -6, 14, 0.6)
    tail = Stroke(sk, P.capnib, start=None, end=("cut", 104), mod=k.taper(end=0.2, length=120))
    return Glyph([st, tail], 0, w, (0.76, 0.5))


@glyph("C")
def C_(P):
    k = Kit(P)
    nib = P.capnib
    w = P.cap * 0.9 + P.grow * 0.6
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    cx = w / 2 + 14
    sk = Skel(w - 6, P.cap * 0.8)
    sk.to(cx, P.cap + P.ov - wt / 2, 150, 180, 0.62)
    sk.to(wl / 2, P.cap * 0.5, 180, -90, 0.58)
    sk.to(cx + 6, -P.ov + wb / 2, -90, 0, 0.6)
    sk.to(w - 8, P.cap * 0.18, 0, 38, 0.55)
    st = Stroke(sk, nib, start=("cut", 94), end=("cut", P.angle + 90), mod=k.beak(amount=0.55))
    return Glyph([st], 0, w, (0.76, 0.4))


@glyph("G")
def G(P):
    k = Kit(P)
    nib = P.capnib
    SC = P.SC
    w = P.cap * 0.96 + P.grow * 0.6
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    cx = w / 2 + 10
    sk = Skel(w - 10, P.cap * 0.8)
    sk.to(cx, P.cap + P.ov - wt / 2, 150, 180, 0.62)
    sk.to(wl / 2, P.cap * 0.5, 180, -90, 0.58)
    sk.to(cx + 2, -P.ov + wb / 2, -90, 0, 0.6)
    sk.to(w - SC * 0.5, P.cap * 0.2, 0, 90, 0.62, 0.5)
    sk.line(w - SC * 0.5, P.cap * 0.44)
    st = Stroke(sk, nib, start=("cut", 94), end=("cut", 0), mod=k.beak(amount=0.55))
    bar = arm(k, P, w - SC * 1.1 - 70, w - SC * 0.5, P.cap * 0.44, cap_bar(P), "down",
              start_cut=("cut", 64))
    return Glyph([st, bar], 0, w, (0.76, 0.9))


@glyph("D")
def D(P):
    k = Kit(P)
    nib = P.capnib
    SC = P.SC
    w = P.cap * 0.98 + P.grow * 0.6
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    x0 = SC / 2
    sk = Skel(x0, P.cap - wt / 2 + P.ov * 0.2)
    sk.line(w * 0.46, P.cap - wt / 2 + P.ov * 0.2)
    sk.to(w - wr / 2, P.cap * 0.5, 0, -90, 0.58)
    sk.to(w * 0.46, -P.ov * 0.2 + wb / 2, -90, 180, 0.58)
    sk.line(x0, -P.ov * 0.2 + wb / 2)
    bowl = Stroke(sk, nib)
    ink = union([cap_stem(k, P, x0, flare=0.0), bowl])
    ink = cut(cut(ink, (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
    return Glyph([ink], 0, w, (1.0, 0.76))


@glyph("B")
def B(P):
    k = Kit(P)
    nib = P.capnib
    SC = P.SC
    w = P.cap * 0.68 + P.grow * 0.5
    x0 = SC / 2
    wt, wr = nib.width(0), nib.width(-1.5708)
    ym = P.cap * 0.54
    hb = P.H * 1.25 + P.grow * 0.3
    sk = Skel(x0, P.cap - wt / 2)
    sk.line(w * 0.5, P.cap - wt / 2)
    sk.to(w * 0.9 - wr / 2, (P.cap + ym) / 2, 0, -90, 0.58)
    sk.to(w * 0.5, ym, -90, 180, 0.58)
    sk.line(x0, ym)
    upper = Stroke(sk, nib)
    sk = Skel(x0, ym)
    sk.line(w * 0.52, ym)
    sk.to(w - wr / 2, ym / 2, 0, -90, 0.58)
    sk.to(w * 0.5, wb / 2 if (wb := nib.width(3.14159)) else 0, -90, 180, 0.58)
    sk.line(x0, wb / 2)
    lower = Stroke(sk, nib)
    ink = union([cap_stem(k, P, x0, flare=0.0), upper, lower])
    ink = cut(cut(ink, (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
    return Glyph([ink], 0, w, (1.0, 0.7))


@glyph("P")
def P_(P):
    k = Kit(P)
    SC = P.SC
    x0 = SC / 2
    nib = P.capnib
    xr = SC + P.cap * 0.58 + P.grow * 0.3
    wt, wr = nib.width(0), nib.width(-1.5708)
    yb = P.cap * 0.43
    sk = Skel(x0, P.cap - wt / 2)
    sk.line(xr - P.cap * 0.26, P.cap - wt / 2)
    sk.to(xr - wr / 2, (P.cap + yb) / 2 + 6, 0, -90, 0.6)
    sk.to(xr - P.cap * 0.28, yb, -90, 180, 0.6)
    sk.line(x0, yb)
    bowl = Stroke(sk, nib)
    ink = union([k.stem(x0, P.cap, 0, head=None, foot="flat", w=SC, flare=0.1), bowl])
    ink = cut(ink, (0, P.cap), 0, (0, 0))
    return Glyph([ink], 0, xr, (1.0, 0.72))


@glyph("R")
def R(P):
    k = Kit(P)
    SC = P.SC
    x0 = SC / 2
    nib = P.capnib
    xr = SC + P.cap * 0.54 + P.grow * 0.3
    wt, wr = nib.width(0), nib.width(-1.5708)
    yb = P.cap * 0.45
    sk = Skel(x0, P.cap - wt / 2)
    sk.line(xr - P.cap * 0.26, P.cap - wt / 2)
    sk.to(xr - wr / 2, (P.cap + yb) / 2 + 6, 0, -90, 0.6)
    sk.to(xr - P.cap * 0.28, yb, -90, 180, 0.6)
    sk.line(x0, yb)
    bowl = Stroke(sk, nib)
    leg_w = SC * 1.0
    sk = Skel(xr - P.cap * 0.3, yb + 10)
    sk.to(xr - leg_w * 0.2, P.cap * 0.14, -62, -68, 0.5)
    sk.to(xr + 40, -P.ov * 0.6 + nib.width(0) / 2, -68, 0, 0.62, 0.6)
    sk.to(xr + 118, P.cap * 0.1, 0, 40, 0.55, 0.5)
    leg = Stroke(sk, nib, end=("cut", P.angle + 90))
    ink = union([k.stem(x0, P.cap, 0, head=None, foot="flat", w=SC, flare=0.1), bowl])
    ink = cut(ink, (0, P.cap), 0, (0, 0))
    return Glyph([ink, leg], 0, xr + 118, (1.0, 0.1))


@glyph("U")
def U(P):
    k = Kit(P)
    SC = P.SC
    w = P.cap * 0.9 + P.grow * 0.8
    thin = SC * 0.52
    x0, x1 = SC / 2, w - thin / 2
    nib = P.capnib
    wb = nib.width(0)
    sk = Skel(x0, P.cap + 60)
    sk.line(x0, P.cap * 0.36)
    sk.to((x0 + x1) / 2 + 6, -P.ov + wb / 2, -90, 0, 0.62)
    sk.to(x1, P.cap * 0.44, 0, 90, 0.6)
    st = Stroke(sk, nib, start=("cut", 0, (x0, P.cap)), mod=k.both(
        k.flare(start=True, end=False, amount=0.1, length=P.cap * 0.3), k.taper(end=0.46, length=P.cap * 0.3)))
    right = k.stem(x1, P.cap, P.cap * 0.36, head="flat", foot=None, w=thin, flare=0.1)
    return Glyph([st, right], 0, w, (1.0, 0.92))


@glyph("V")
def V(P):
    SC = P.SC
    w = P.cap * 0.94 + P.grow * 0.6
    thick, thin = SC * 1.04, SC * 0.48
    return Glyph([vee(P, 0, w, w * 0.52, P.cap, -P.ov, thick, thin, flat=6)], 0, w, (0.16, 0.16))


@glyph("W")
def W(P):
    SC = P.SC
    half = P.cap * 0.8 + P.grow * 0.4
    w = half * 2 - SC * 0.6
    thick, thin = SC * 1.0, SC * 0.46
    left = vee(P, 0, half, half * 0.52, P.cap, -P.ov, thick, thin, flat=6)
    right = vee(P, w - half, w, w - half + half * 0.52, P.cap, -P.ov, thick, thin, flat=6)
    return Glyph([left, right], 0, w, (0.16, 0.16))


@glyph("A")
def A(P):
    SC = P.SC
    w = P.cap * 0.98 + P.grow * 0.6
    thick, thin = SC * 1.04, SC * 0.46
    ax, top = w * 0.49, P.cap + P.ov
    a = slab(P, ax - 5, 0, top, 0, thin, "left")
    b = slab(P, ax + 5, w, top, 0, thick, "right")
    b_ = cap_bar(P)
    sk = Skel(w * 0.16, P.cap * 0.31)
    sk.line(w * 0.84, P.cap * 0.31)
    bar = Stroke(sk, P.capnib, width=b_)
    ink = union([a, b, bar])
    ink = cut(cut(ink, (0, 0), 0, (0, P.cap)), (0, top), 0, (0, 0))
    return Glyph([ink], 0, w, (0.16, 0.16), anchor=ax)


@glyph("X")
def X(P):
    SC = P.SC
    w = P.cap * 0.86 + P.grow * 0.6
    thick, thin = SC * 1.04, SC * 0.46
    a = diagonal(P, (thick / 2 - 2, P.cap + 40), (w - thick / 2 + 2, -40), thick)
    b = diagonal(P, (w - thin / 2 - 12, P.cap + 40), (thin / 2 + 12, -40), thin)
    ink = union([a, b])
    ink = cut(cut(ink, (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
    return Glyph([ink], 0, w, (0.2, 0.2))


@glyph("Y")
def Y(P):
    k = Kit(P)
    SC = P.SC
    w = P.cap * 0.88 + P.grow * 0.6
    thick, thin = SC * 1.04, SC * 0.46
    ym = P.cap * 0.42
    a = diagonal(P, (thick / 2 - 2, P.cap + 40), (w / 2 + thick * 0.16, ym - 30), thick)
    b = diagonal(P, (w - thin / 2 - 6, P.cap + 40), (w / 2 - thick * 0.1, ym - 30), thin)
    ink = union([a, b, k.stem(w / 2, ym + 20, 0, head=None, foot="flat", w=SC, flare=0.1)])
    ink = cut(ink, (0, P.cap), 0, (0, 0))
    return Glyph([ink], 0, w, (0.16, 0.16))


@glyph("Z")
def Z(P):
    k = Kit(P)
    SC = P.SC
    w = P.cap * 0.78 + P.grow * 0.5
    b = cap_bar(P)
    diag = SC * 1.0
    t = arm(k, P, 14, w - 4, P.cap, b, "down", start_cut=("cut", 64))
    btm = arm(k, P, 4, w + 6, 0, b, "up", True)
    d = diagonal(P, (w - diag * 0.55, P.cap - b), (diag * 0.55, b), diag, start=None, end=None)
    ink = union([t, btm, d])
    ink = cut(cut(ink, (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
    return Glyph([ink], 0, w + 6, (0.4, 0.4))


@glyph("N")
def N(P):
    k = Kit(P)
    SC = P.SC
    w = P.cap * 0.96 + P.grow * 0.6
    thin = SC * 0.5
    x0, x1 = thin / 2, w - thin / 2
    d = diagonal(P, (x0 - thin * 0.3, P.cap + 4), (x1 + thin * 0.3, -P.ov - 4), SC * 1.02, start=None, end=None)
    ink = union([k.stem(x0, P.cap, 0, head=None, foot="flat", w=thin, flare=0.14),
                 k.stem(x1, P.cap, 0, head="flat", foot=None, w=thin, flare=0.14), d])
    ink = cut(cut(ink, (0, P.cap + 2), 0, (0, 0)), (0, -P.ov), 0, (0, P.cap))
    return Glyph([ink], 0, w, (1.0, 1.0))


@glyph("M")
def M(P):
    k = Kit(P)
    SC = P.SC
    w = P.cap * 1.16 + P.grow * 0.9
    thin = SC * 0.5
    x0, x1 = thin / 2 + 10, w - SC / 2
    vx = w * 0.5
    d1 = diagonal(P, (x0 - thin * 0.3, P.cap + 4), (vx + 12, -P.ov - 4), SC * 1.0, start=None, end=None)
    d2 = diagonal(P, (x1 - SC * 0.3, P.cap + 4), (vx - 8, -P.ov - 4), thin, start=None, end=None)
    ink = union([k.stem(x0, P.cap, 0, head=None, foot="flat", w=thin, flare=0.14),
                 k.stem(x1, P.cap, 0, head=None, foot="flat", w=SC, flare=0.1), d1, d2])
    ink = cut(cut(ink, (0, P.cap + 2), 0, (0, 0)), (0, -P.ov), 0, (0, P.cap))
    return Glyph([ink], 0, w, (1.0, 1.0))


@glyph("K")
def K(P):
    k = Kit(P)
    SC = P.SC
    x0 = SC / 2
    w = P.cap * 0.82 + P.grow * 0.5
    thin, thick = SC * 0.48, SC * 1.02
    a = diagonal(P, (w - thin * 0.4, P.cap + 40), (SC * 0.6, P.cap * 0.3), thin, start=None, end=None)
    a = cut(a.outline(), (0, P.cap), 0, (0, 0))
    leg = diagonal(P, (SC + P.cap * 0.1, P.cap * 0.52), (w + thick * 0.1, -40), thick, start=None, end=None)
    leg = cut(leg.outline(), (0, 0), 0, (0, P.cap))
    return Glyph([cap_stem(k, P, x0), a, leg], 0, w + thick * 0.3, (1.0, 0.16))


@glyph("J")
def J(P):
    k = Kit(P)
    SC = P.SC
    x0 = SC / 2 + 150
    nib = P.capnib
    wb = nib.width(0)
    sk = Skel(x0, P.cap + 60)
    sk.line(x0, P.cap * 0.05)
    sk.to(x0 - 90, P.desc * 0.45 + wb / 2, -90, 180, 0.62)
    sk.to(x0 - 220, P.desc * 0.3, 180, 160, 0.6)
    st = Stroke(sk, nib, start=("cut", 0, (x0, P.cap)), end=("cut", 96), mod=k.both(k.beak(start=False),
                k.flare(start=True, end=False, amount=0.1, length=P.cap * 0.3)))
    return Glyph([st], x0 - SC / 2, x0 + SC / 2, (1.0, 1.0))


@glyph("S")
def S_(P):
    k = Kit(P)
    nib = P.capnib
    w = P.cap * 0.68 + P.grow * 0.6
    wt, wb, wv = nib.width(3.14159), nib.width(0), nib.width(-1.5708)
    cx = w / 2
    sk = Skel(w - 10, P.cap * 0.8)
    sk.to(cx + 4, P.cap + P.ov - wt / 2, 164, 180, 0.62)
    sk.to(wv / 2 + 6, P.cap * 0.74, 180, -90, 0.6, 0.62)
    sk.to(cx, P.cap * 0.5, -90, -24, 0.6, 0.62)
    sk.to(w - wv / 2 - 4, P.cap * 0.25, -24, -90, 0.62, 0.6)
    sk.to(cx - 6, -P.ov + wb / 2, -90, 180, 0.62)
    sk.to(10, P.cap * 0.2, 180, 160, 0.62)
    st = Stroke(sk, nib, start=("cut", 96), end=("cut", 96), mod=k.both(k.beak(amount=0.45), k.beak(False, amount=0.45)))
    return Glyph([st], 0, w, (0.66, 0.62))


# Letters built from letters

def bar_across(P, x0, x1, y, h=None, tilt=0):
    h = h or (P.H * 1.25 + P.grow * 0.3)
    sk = Skel(x0, y - tilt)
    sk.line(x1, y + tilt)
    return Stroke(sk, P.nib, width=h, start=("cut", 90), end=("cut", 90))


@glyph("ø")
def oslash(P):
    g = letter(P, "o")
    w = g.right
    s = bar_across(P, -20, w + 20, P.xh / 2, P.H * 1.1 + P.grow * 0.3, tilt=P.xh * 0.62)
    return Glyph(g.parts + [s], 0, w, g.sb)


@glyph("Ø")
def Oslash(P):
    g = O(P)
    w = g.right
    s = bar_across(P, -10, w + 10, P.cap / 2, P.H * 1.2 + P.grow * 0.3, tilt=P.cap * 0.6)
    return Glyph(g.parts + [s], 0, w, g.sb)


@glyph("ł")
def lslash(P):
    g = letter(P, "l")
    x0 = P.S / 2
    s = bar_across(P, x0 - 120, x0 + 120, P.asc * 0.55, None, tilt=56)
    return Glyph(g.parts + [s], -70, g.right, g.sb, anchor=x0)


@glyph("Ł")
def Lslash(P):
    g = L(P)
    x0 = P.SC / 2
    s = bar_across(P, x0 - 110, x0 + 150, P.cap * 0.46, None, tilt=60)
    return Glyph(g.parts + [s], -50, g.right, g.sb)


@glyph("đ")
def dcroat(P):
    g = letter(P, "d")
    S = P.S
    x1 = g.right - S / 2 - (P.S * 0.4 + 86 if P.italic else 0.5 * S + 74)
    s = bar_across(P, x1 - S / 2 - 90, x1 + S / 2 + 50, P.asc * 0.84)
    return Glyph(g.parts + [s], g.left, g.right, g.sb, anchor=g.anchor)


@glyph("ÐĐ")
def Eth(P):
    g = D(P)
    s = bar_across(P, -46, P.SC + 110, P.cap * 0.5)
    return Glyph(g.parts + [s], -30, g.right, g.sb)


@glyph("þ")
def thorn(P):
    k = Kit(P)
    g = letter(P, "p")
    S = P.S
    if P.italic:
        import italic
        stem = italic.istem(k, S / 2, P.asc, P.desc, head="cut", foot="flat")
    else:
        stem = k.stem(S / 2, P.asc, P.desc)
    return Glyph([g.parts[1], stem], 0, g.right, g.sb)


@glyph("Þ")
def Thorn(P):
    k = Kit(P)
    SC = P.SC
    x0 = SC / 2
    nib = P.capnib
    xr = SC + P.cap * 0.56 + P.grow * 0.3
    wt, wr = nib.width(0), nib.width(-1.5708)
    yt, yb = P.cap * 0.8, P.cap * 0.22
    sk = Skel(x0, yt - wt / 2)
    sk.line(xr - P.cap * 0.26, yt - wt / 2)
    sk.to(xr - wr / 2, (yt + yb) / 2, 0, -90, 0.6)
    sk.to(xr - P.cap * 0.28, yb + wt / 2, -90, 180, 0.6)
    sk.line(x0, yb + wt / 2)
    return Glyph([cap_stem(k, P, x0), Stroke(sk, nib)], 0, xr, (1.0, 0.72))


@glyph("µ")
def mu(P):
    k = Kit(P)
    g = letter(P, "u")
    S = P.S
    stem = k.stem(S / 2, P.xh, P.desc, head="attack" if not P.italic else "flat")
    return Glyph(g.parts + [stem], g.left, g.right, g.sb)


@glyph("ß")
def germandbls(P):
    k = Kit(P)
    S = P.S
    nib = P.nib
    x0 = S / 2
    wt, wr = nib.width(0), nib.width(-1.5708)
    w = S * 2 + counter(P) * 0.9
    sk = Skel(x0, 0)
    sk.line(x0, P.asc - 190)
    sk.to(x0 + w * 0.36, P.asc + P.ov - wt / 2, 90, 0, 0.62)
    sk.to(w * 0.86 - wr / 2, P.asc - 150, 0, -90, 0.62)
    sk.to(w * 0.42, P.xh * 0.74, -90, 196, 0.62, 0.5)
    first = Stroke(sk, nib, start=("cut", 0), end=None, mod=k.flare(start=True, end=False, amount=0.07, length=P.xh * 0.3))
    sk = Skel(w * 0.42, P.xh * 0.74)
    sk.to(w - wr / 2, P.xh * 0.3, -10, -90, 0.62)
    sk.to(w * 0.56, -P.ov + nib.width(0) / 2, -90, 180, 0.62)
    sk.to(max(w * 0.3, S + 46), P.xh * 0.12, 180, 150, 0.6)
    second = Stroke(sk, nib, end=("cut", 96), mod=k.beak(start=False, amount=0.4))
    return Glyph([first, second], 0, w, (1.0, 0.66))


@glyph("æ")
def ae(P):
    ga = a(P, tail=False) if not P.italic else letter(P, "a", tail=False)
    ge = letter(P, "e")
    S = P.S
    shift = ga.right - S * 1.05
    parts = list(ga.parts) + [p.outline().transform(1, 0, 0, 1, shift, 0) if isinstance(p, Stroke) else p.transform(1, 0, 0, 1, shift, 0) for p in ge.parts]
    return Glyph(parts, ga.left, ge.right + shift, (ga.sb[0], ge.sb[1]))


@glyph("œ")
def oe(P):
    go = letter(P, "o")
    ge = letter(P, "e")
    S = P.S
    shift = go.right - S * 1.1
    parts = list(go.parts) + [p.outline().transform(1, 0, 0, 1, shift, 0) if isinstance(p, Stroke) else p.transform(1, 0, 0, 1, shift, 0) for p in ge.parts]
    return Glyph(parts, 0, ge.right + shift, (go.sb[0], ge.sb[1]))


@glyph("Æ")
def AE(P):
    k = Kit(P)
    SC = P.SC
    b = cap_bar(P)
    xs = P.cap * 0.42 + SC * 0.6
    w = xs + P.cap * 0.48 + P.grow * 0.4
    thin = SC * 0.46
    diag = slab(P, xs - SC / 2 - 2, 0, P.cap, 0, thin, "left")
    diag = cut(cut(diag.outline(), (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
    stem = k.stem(xs, P.cap, 0, head=None, foot=None, w=SC)
    stem = cut(cut(stem, (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
    parts = [diag, stem, arm(k, P, xs - SC * 0.6, w, P.cap, b, "down", True),
             arm(k, P, xs, w * 0.96, P.cap * 0.52, b, "mid"), arm(k, P, xs - SC / 2, w + 8, 0, b, "up", True),
             bar_across(P, xs * 0.2, xs, P.cap * 0.31, b)]
    return Glyph(parts, 0, w + 8, (0.16, 0.4))


@glyph("Œ")
def OE(P):
    k = Kit(P)
    SC = P.SC
    nib = P.capnib
    b = cap_bar(P)
    xs = P.cap * 0.62 + P.grow * 0.5
    w = xs + P.cap * 0.46
    wl = nib.width(-1.5708)
    sk = Skel(xs, P.cap - nib.width(0) / 2 + P.ov * 0.2)
    sk.to(xs * 0.5, P.cap + P.ov - nib.width(0) / 2, 180, 180, 0.5)
    sk.to(wl / 2, P.cap * 0.5, 180, -90, 0.58)
    sk.to(xs * 0.52, -P.ov + nib.width(0) / 2, -90, 0, 0.58)
    sk.to(xs, -P.ov * 0.2 + nib.width(0) / 2, 0, 0, 0.5)
    bowl = Stroke(sk, nib)
    stem = k.stem(xs + SC / 2 - 10, P.cap, 0, head=None, foot=None, w=SC)
    ink = union([bowl, stem, arm(k, P, xs, w, P.cap, b, "down", True), arm(k, P, xs, w * 0.95, P.cap * 0.52, b, "mid"),
                 arm(k, P, xs, w + 8, 0, b, "up", True)])
    ink = cut(cut(ink, (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
    return Glyph([ink], 0, w + 8, (0.76, 0.4))


@glyph("ð")
def eth(P):
    k = Kit(P)
    S = P.S
    c = counter(P)
    w = 2 * S + c + 20
    nib = P.nib
    top = P.xh * 0.94
    bowl = bowl_o(P, w / 2, top / 2, w / 2, top + P.ov, -P.ov)
    wr = nib.width(1.5708)
    sk = Skel(w - wr / 2, top * 0.48)
    sk.to(w * 0.6, P.asc * 0.82, 90, 128, 0.62)
    sk.to(w * 0.18, P.asc + P.ov - 30, 128, 160, 0.6)
    stroke = Stroke(sk, nib, end=("cut", 70), mod=k.taper(end=0.3, length=120))
    s = bar_across(P, w * 0.26, w * 0.86, P.asc * 0.74, None, tilt=28)
    return Glyph([bowl, stroke, s], 0, w, (0.74, 0.74))
