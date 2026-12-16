"""Lowercase for Opus Mono, Sans and Serif: one construction per letter, finished per voice.

Mono letters are drawn on a body that the face centres in its 600-unit cell; Sans and
Serif letters carry side-bearing factors like Opus.
"""

from math import atan2, degrees

from kit import Glyph
from pen import C, Skel, Stroke, cut, union
from strokes import Tk, term

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def body(P):
    """Width of n: the module every lowercase width is measured against."""
    return 2 * P.S + P.c


def feet(k, xs, w=None, cap=False, sides=None):
    """Serif feet under stems at xs (Serif voice only)."""
    P = k.P
    if not P.serif:
        return []
    sides = sides or [(True, True)] * len(xs)
    return [k.foot(x, w, left=l, right=r, cap=cap) for x, (l, r) in zip(xs, sides)]


def arch(k, x0, x1, top=None, branch=None, bottom=0.0, w=None):
    """The shoulder of n, h and m: it leaves the stem thin and lands as the next stem."""
    P = k.P
    top = top or P.xh
    branch = branch or (0.6 if P.serif else 0.68)
    nib = P.nib
    wt = nib.width(0)
    xm = x0 + (x1 - x0) * (0.5 if P.serif else 0.54)
    sk = Skel(x0 + P.S * 0.12, top * branch)
    sk.to(xm, top + P.ov * 0.6 - wt / 2, 66 if P.serif else 72, 0, 0.66, 0.62)
    sk.to(x1, top * 0.58, 0, -90, 0.62, 0.72)
    sk.line(x1, bottom)
    thin = 0.62 if P.serif else 0.5
    return Stroke(sk, nib, start=None, end=("cut", 0), mod=k.taper(start=thin, length=P.xh * 0.28))


def cup(k, x0, x1, top=None, join=None):
    """The bowl of u: a stem that rounds into the right stem from below."""
    P = k.P
    top = top or P.xh
    join = join or (0.36 if P.serif else 0.3)
    nib = P.nib
    wb = nib.width(0)
    xm = x0 + (x1 - x0) * (0.5 if P.serif else 0.46)
    sk = Skel(x0, top)
    sk.line(x0, top * 0.42)
    sk.to(xm, -P.ov * 0.6 + wb / 2, -90, 0, 0.62, 0.66)
    sk.to(x1 - P.S * 0.12, top * join, 0, 72 if not P.serif else 66, 0.62, 0.66)
    thin = 0.62 if P.serif else 0.5
    return Stroke(sk, nib, start=None, end=None, mod=k.taper(end=thin, length=P.xh * 0.26))


def right_bowl(k, x0, xr, top=None, bottom=None, top_join=None, bottom_join=None):
    """The bowl of b and p, leaving the stem at the top and returning at the foot."""
    P = k.P
    top = P.xh if top is None else top
    bottom = 0 if bottom is None else bottom
    nib = P.nib
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    h = top - bottom
    tj = top_join or (0.62 if P.serif else 0.7)
    bj = bottom_join or (0.18 if P.serif else 0.14)
    xm = x0 + (xr - x0) * 0.5
    sk = Skel(x0 + P.S * 0.12, bottom + h * tj)
    sk.to(xm + 4, top + P.ov - wt / 2, 62 if not P.serif else 56, 0, 0.64, 0.62)
    sk.to(xr - wr / 2, bottom + h * 0.48, 0, -90, 0.6, 0.6)
    sk.to(xm, bottom - P.ov + wb / 2, -90, 180, 0.6, 0.62)
    sk.to(x0 + P.S * 0.12, bottom + h * bj, 180, 128, 0.6, 0.6)
    thin = 0.6 if P.serif else 0.46
    return Stroke(sk, nib, mod=k.taper(start=thin, end=thin, length=P.xh * 0.2))


def left_bowl(k, xl, x1, top=None, bottom=None, top_join=None, bottom_join=None):
    """The bowl of d and q."""
    P = k.P
    top = P.xh if top is None else top
    bottom = 0 if bottom is None else bottom
    nib = P.nib
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    h = top - bottom
    tj = top_join or (0.7 if P.serif else 0.76)
    bj = bottom_join or (0.2 if P.serif else 0.24)
    xm = xl + (x1 - xl) * 0.52
    sk = Skel(x1 - P.S * 0.12, bottom + h * tj)
    sk.to(xm, top + P.ov - wt / 2, 116 if not P.serif else 124, 180, 0.62, 0.62)
    sk.to(xl + wl / 2, bottom + h * 0.5, 180, -90, 0.6, 0.6)
    sk.to(xm + 6, bottom - P.ov + wb / 2, -90, 0, 0.6, 0.62)
    sk.to(x1 - P.S * 0.12, bottom + h * bj, 0, 56 if not P.serif else 50, 0.6, 0.6)
    thin = 0.6 if P.serif else 0.46
    return Stroke(sk, nib, mod=k.taper(start=thin, end=thin, length=P.xh * 0.2))


def mono_box(P, width=None):
    """A mono body of the given width (default: n), centred by the face."""
    w = body(P) if width is None else width
    return w


@glyph("n")
def n(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0, x1 = S / 2, S * 1.5 + c
    parts = [k.head(x0, P.xh, 0), arch(k, x0, x1)]
    parts += feet(k, [x0, x1])
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, 2 * S + c + L, (1.0, 0.92))


@glyph("h")
def h(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0, x1 = S / 2, S * 1.5 + c
    parts = [k.head(x0, P.asc, 0), arch(k, x0, x1)]
    parts += feet(k, [x0, x1])
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, 2 * S + c + L, (1.0, 0.92))


@glyph("m")
def m(P):
    k = Tk(P)
    if P.mono:
        S = P.S * 0.86
        W = P.cell - 2 * (P.sb_mono * 0.42)
        c = (W - 3 * S) / 2
    else:
        S, c = P.S, P.c * 0.86
    x0, x1, x2 = S / 2, S * 1.5 + c, S * 2.5 + 2 * c
    Q = P if not P.mono else P.heavier(1.0)
    if P.mono:
        Q.S = S
        Q.nibs()
    kq = Tk(Q)
    parts = [kq.head(x0, P.xh, 0, w=S), arch(kq, x0, x1), arch(kq, x1, x2)]
    parts += feet(k, [x0, x1, x2])
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, 3 * S + 2 * c + L, (1.0, 0.92))


@glyph("u")
def u(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0, x1 = S / 2, S * 1.5 + c
    parts = [cup(k, x0, x1), k.head(x1, P.xh, 0)]
    if P.serif:
        wedge, (pt_, a) = k.wedge(x0, P.xh)
        parts[0] = cut(union([parts[0], wedge, k.stem(x0, P.xh + 120, P.xh * 0.5)]), pt_, a, C(x0, 0))
        parts.append(k.foot(x1, left=False))
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, 2 * S + c + L, (0.92, 1.0))


@glyph("o")
def o(P):
    k = Tk(P)
    S, c = P.S, P.c
    w = 2 * S + c + (22 if P.serif else 30)
    if P.mono:
        w = body(P) + 8
    sq = 0.6 if not P.serif else 0.57
    return Glyph([k.bowl(w / 2, P.xh / 2, w / 2, P.xh + P.ov, -P.ov, k=sq)], 0, w, (0.74, 0.74))


@glyph("b")
def b(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    xr = 2 * S + c + (14 if not P.mono else 8)
    parts = [k.head(x0, P.asc, 0), right_bowl(k, x0, xr)]
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, xr, (1.0, 0.74))


@glyph("p")
def p(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    xr = 2 * S + c + (14 if not P.mono else 8)
    parts = [k.head(x0, P.xh, P.desc), right_bowl(k, x0, xr)]
    if P.serif:
        parts.append(k.foot(x0, y=P.desc))
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, xr, (1.0, 0.74))


@glyph("d")
def d(P):
    k = Tk(P)
    S, c = P.S, P.c
    x1 = S * 1.5 + c + (14 if not P.mono else 8)
    parts = [left_bowl(k, 0, x1), k.head(x1, P.asc, 0)]
    R = 0
    if P.serif:
        parts.append(k.foot(x1, left=False))
        R = k.serif_len()
    return Glyph(parts, 0, x1 + S / 2 + R, (0.74, 1.0), anchor=(x1 + S / 2) / 2)


@glyph("q")
def q(P):
    k = Tk(P)
    S, c = P.S, P.c
    x1 = S * 1.5 + c + (14 if not P.mono else 8)
    parts = [left_bowl(k, 0, x1), k.stem(x1, P.xh + P.ov * 0.5, P.desc)]
    R = 0
    if P.serif:
        parts.append(k.foot(x1, y=P.desc))
        R = k.serif_len()
    return Glyph(parts, -0.0, x1 + S / 2 + R, (0.74, 1.0), anchor=(x1 + S / 2) / 2)


@glyph("i")
def i(P):
    k = Tk(P)
    S = P.S
    rx, ry = k.dot_r()
    dot_y = P.xh + max(0.26 * P.xh, ry + 70 + P.grow * 0.2)
    if P.mono:
        x = 0
        L = k.serif_len()
        parts = [k.stem(x, P.xh, 0), k.half(x, P.xh, L=L * 1.15), k.foot(x, L=L * 1.4, R=L * 1.4, left=True, right=True)]
        parts.append(k.dot(x - S * 0.1, dot_y))
        return Glyph(parts, -S / 2 - L * 1.4, S / 2 + L * 1.4, anchor=0)
    x = S / 2
    parts = [k.head(x, P.xh, 0), k.dot(x - (S * 0.12 if P.serif else 0), dot_y)]
    parts += feet(k, [x])
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, S + L, (1.0, 1.0), anchor=x)


@glyph("ı")
def dotlessi(P):
    k = Tk(P)
    S = P.S
    if P.mono:
        L = k.serif_len()
        parts = [k.stem(0, P.xh, 0), k.half(0, P.xh, L=L * 1.15), k.foot(0, L=L * 1.4, R=L * 1.4)]
        return Glyph(parts, -S / 2 - L * 1.4, S / 2 + L * 1.4, anchor=0)
    x = S / 2
    parts = [k.head(x, P.xh, 0)] + feet(k, [x])
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, S + L, (1.0, 1.0), anchor=x)


@glyph("j")
def j(P):
    k = Tk(P)
    S = P.S
    nib = P.nib
    rx, ry = k.dot_r()
    dot_y = P.xh + max(0.26 * P.xh, ry + 70 + P.grow * 0.2)
    x = S / 2 + (150 if P.mono else 96 if P.serif else 80)
    wb = nib.width(0)
    sk = Skel(x, P.xh)
    sk.line(x, P.desc + 160)
    sk.to(x - 80, P.desc - P.ov * 0.5 + wb / 2, -90, 180, 0.62, 0.6)
    tail_x = x - (230 if P.mono else 190)
    sk.to(tail_x, P.desc + (40 if P.serif else 54), 180, 160 if P.serif else 166, 0.6, 0.6)
    end_cut = term(P, "tail")
    mod = k.swell(end=0.45) if P.serif else None
    hook = Stroke(sk, nib, start=None, end=end_cut, mod=mod)
    parts = [hook, k.dot(x - (S * 0.12 if P.serif else 0), dot_y)]
    if P.serif:
        wedge, (pt_, a) = k.wedge(x, P.xh)
        parts[0] = cut(union([hook, wedge, k.stem(x, P.xh + 120, P.xh - 200)]), pt_, a, C(x, 0))
    if P.mono:
        L = k.serif_len()
        parts.append(k.half(x, P.xh, L=L * 1.3))
        return Glyph(parts, tail_x - 20, x + S / 2, anchor=x)
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, x - S / 2 - L, x + S / 2, (1.0, 1.0), anchor=x)


@glyph("l")
def l(P):
    k = Tk(P)
    S = P.S
    if P.mono:
        L = k.serif_len()
        x = -30
        st = k.release(x, P.asc, reach=0.5 * S + 150, rise=0.1 * P.xh, knee=0.14 * P.xh + S * 0.5)
        parts = [st, k.half(x, P.asc, L=L * 1.25)]
        return Glyph(parts, x - S / 2 - L * 1.25, x + S / 2 + 150, anchor=x + 40)
    x = S / 2
    if P.serif:
        parts = [k.head(x, P.asc, 0)] + feet(k, [x])
        L = k.serif_len()
        return Glyph(parts, -L, S + L, (1.0, 1.0), anchor=x)
    reach = 0.5 * S + 56
    parts = [k.release(x, P.asc, reach=reach, rise=0.09 * P.xh)]
    return Glyph(parts, 0, S + reach - 8, (1.0, 0.18), anchor=x + 8)


@glyph("t")
def t(P):
    k = Tk(P)
    S = P.S * 0.98
    top = P.xh + (0.2 if P.serif else 0.24) * P.xh
    bar_h = P.H * (1.04 if not P.serif else 1.3)
    if P.mono:
        x = -40
        st = k.release(x, top, w=S, reach=0.5 * S + 150, rise=0.1 * P.xh, knee=0.14 * P.xh + S * 0.5)
        bar = k.hbar(x - S / 2 - 150, x + S / 2 + 150, P.xh - bar_h / 2, bar_h)
        ink = union([st, bar])
        ink = cut(ink, C(x + S / 2, top), 0, C(x, 0))
        return Glyph([ink], x - S / 2 - 150, x + S / 2 + 150, anchor=x + 20)
    x = S / 2 + (68 if P.serif else 62)
    reach = 0.5 * S + (80 if P.serif else 70)
    st = k.release(x, top + 100, w=S, reach=reach, rise=0.1 * P.xh)
    left = x - S / 2 - (66 if P.serif else 62)
    right = x + S / 2 + (104 if P.serif else 92)
    bar = k.hbar(left, right, P.xh - bar_h / 2, bar_h)
    ink = union([st, bar])
    a = (P.angle + 24) if P.serif else 0
    ink = cut(ink, C(x + S / 2, top), a, C(x, 0))
    return Glyph([ink], left, max(right, x + S / 2 + reach - 6), (0.32, 0.16), anchor=x + 14)


@glyph("f")
def f(P):
    k = Tk(P)
    S = P.S * 0.98
    nib = P.nib
    wt = nib.width(3.14159)
    bar_h = P.H * (1.04 if not P.serif else 1.3)
    top = P.asc + (0 if not P.serif else 6)
    if P.mono:
        x = -20
        hook_r = x + S / 2 + 190
        left, right = x - S / 2 - 150, x + S / 2 + 170
    else:
        x = S / 2 + (52 if P.serif else 44)
        hook_r = x + S / 2 + (150 if P.serif else 128)
        left = x - S / 2 - (64 if P.serif else 58)
        right = x + S / 2 + (108 if P.serif else 98)
    sk = Skel(hook_r, top - (64 if P.serif else 54))
    sk.to(x + S * 0.5 + 18, top + P.ov - wt / 2, 150, 180, 0.62, 0.62)
    sk.to(x, top - 190, 180, -90, 0.56, 0.6)
    sk.line(x, 0)
    tcut = term(P, "top")
    stem = Stroke(sk, nib, start=tcut, end=("cut", 0), mod=k.swell(start=0.5) if P.serif else None)
    bar = k.hbar(left, right, P.xh - bar_h / 2, bar_h)
    parts = [stem, bar]
    if P.serif:
        parts.append(k.foot(x, w=S, R=k.serif_len() * 1.1))
        left = min(left, x - S / 2 - k.serif_len())
    if P.mono:
        parts.append(k.foot(x, w=S, L=k.serif_len() * 1.3, R=k.serif_len() * 1.3))
        return Glyph(parts, left, right, anchor=x + 30)
    return Glyph(parts, left, right, (0.3, 0.08), anchor=x + 20)


@glyph("r")
def r(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    nib = P.nib
    wt = nib.width(0)
    reach = c * (0.74 if P.serif else 0.72)
    if P.mono:
        reach = c * 0.92
        x0 = S / 2 + 20
    sk = Skel(x0 + S * 0.12, P.xh * (0.6 if P.serif else 0.66))
    sk.to(x0 + S * 0.5 + reach * 0.5, P.xh + P.ov * 0.6 - wt / 2, 64 if P.serif else 70, 0, 0.62, 0.62)
    sk.to(x0 + S * 0.5 + reach, P.xh - (60 if P.serif else 72), 0, -40 if P.serif else -30, 0.58, 0.5)
    end = term(P, "top")
    mod = k.both(k.taper(start=0.5, length=P.xh * 0.26), k.swell(end=0.55) if P.serif else None)
    arm = Stroke(sk, nib, end=end, mod=mod)
    parts = [k.head(x0, P.xh, 0), arm]
    if P.serif:
        parts.append(k.foot(x0, R=k.serif_len() * 1.25))
    if P.mono:
        L = k.serif_len()
        parts.append(k.half(x0, P.xh, L=L * 1.0))
        parts.append(k.foot(x0, L=L * 1.25, R=L * 1.6))
        return Glyph(parts, x0 - S / 2 - L * 1.25, x0 + S / 2 + reach + 10, anchor=x0 + 40)
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, x0 + S / 2 + reach, (1.0, 0.24))


@glyph("a")
def a(P):
    k = Tk(P)
    S, c = P.S, P.c
    nib = P.nib
    wt, wl, wb = nib.width(0), nib.width(-1.5708), nib.width(0)
    x1 = S + c * (0.86 if not P.mono else 0.96) + S / 2
    if P.mono:
        x1 = body(P) - S / 2 - 4
    # the hood
    hx = S * 0.36 + (4 if P.serif else 0)
    sk = Skel(hx, P.xh * (0.76 if P.serif else 0.8))
    xm = (x1 + hx) / 2 - 4
    sk.to(xm, P.xh + P.ov - wt / 2, 58 if P.serif else 52, 0, 0.62, 0.62)
    sk.to(x1, P.xh * 0.58, 0, -90, 0.62, 0.7)
    sk.line(x1, 0)
    hood = Stroke(sk, nib, start=term(P, "hood"), end=("cut", 0), mod=k.swell(start=0.7, length=P.S * 0.9 + 30) if P.serif else None)
    parts = [hood]
    # the bowl
    bx = 0
    top_join = P.xh * (0.58 if P.serif else 0.57)
    sk = Skel(x1, top_join)
    sk.to(bx + wl / 2, P.xh * 0.25, 188, -90, 0.62, 0.6)
    sk.to((bx + x1) / 2 - 10, -P.ov + wb / 2, -90, 0, 0.62, 0.62)
    sk.to(x1 - S * 0.12, P.xh * 0.18, 0, 62, 0.55, 0.55)
    bowl = Stroke(sk, nib, mod=k.taper(start=0.12, end=0.5, length=P.xh * 0.2))
    parts.append(bowl)
    R = 0
    if P.serif:
        parts.append(k.foot(x1, left=False, R=k.serif_len() * 0.9))
        R = k.serif_len() * 0.9
    return Glyph(parts, bx, x1 + S / 2 + R, (0.72, 1.0 if not P.serif else 0.9), anchor=(bx + x1) / 2 + 10)


def round_open(k, w, top, terminal_top=True, bar=None):
    """The open round of c and e: a top terminal (or the bar of e), the left side, a bottom terminal."""
    P = k.P
    nib = P.nib
    wt, wl, wb, wr = nib.width(3.14159), nib.width(-1.5708), nib.width(0), nib.width(1.5708)
    cx = w / 2 + 4
    if terminal_top:
        sk = Skel(w - (12 if P.serif else 10), top * (0.8 if P.serif else 0.8))
        sk.to(cx, top + P.ov - wt / 2, 126 if P.serif else 136, 180, 0.6, 0.62)
    else:
        sk = Skel(w - wr / 2, bar)
        sk.to(cx - 2, top + P.ov - wt / 2, 90, 180, 0.6, 0.6)
    sk.to(wl / 2, top * 0.5, 180, -90, 0.58, 0.58)
    sk.to(cx + 8, -P.ov + wb / 2, -90, 0, 0.6, 0.6)
    sk.to(w - (10 if P.serif else 12), top * (0.18 if P.serif else 0.17), 0, 30 if P.serif else 28, 0.55, 0.55)
    return sk


@glyph("e")
def e(P):
    k = Tk(P)
    S, c = P.S, P.c
    nib = P.nib
    w = 2 * S + c + (16 if not P.mono else 0)
    if P.mono:
        w = body(P) + 4
    wl, wr = nib.width(-1.5708), nib.width(1.5708)
    bar_h = P.H * (1.0 if not P.serif else 1.16)
    yb = P.xh * (0.52 if not P.serif else 0.56)
    sk = round_open(k, w, P.xh, terminal_top=False, bar=yb + bar_h * 0.2)
    bowl = Stroke(sk, nib, start=None, end=term(P, "bottom"), mod=k.taper(end=0.12) if P.serif else None)
    bar = k.rect(wl * 0.4, yb - bar_h / 2, w - wr * 0.6, yb + bar_h / 2)
    return Glyph([bowl, bar], 0, w, (0.74, 0.62))


@glyph("c")
def c_(P):
    k = Tk(P)
    S, c = P.S, P.c
    nib = P.nib
    w = 2 * S + c - (2 if not P.mono else 0)
    if P.mono:
        w = body(P) - 6
    sk = round_open(k, w, P.xh)
    bowl = Stroke(sk, nib, start=term(P, "top"), end=term(P, "bottom"), mod=k.swell(start=0.25) if P.serif else None)
    parts = [bowl]
    if P.serif:
        parts.append(k.beak_drop(w - 12 + 2, P.xh * 0.8, nib, right=True))
    return Glyph(parts, 0, w, (0.74, 0.52))


def spine(k, w, top, inset=None):
    """The s curve: a narrower upper lobe, a spine and a fuller lower lobe."""
    P = k.P
    nib = P.nib
    wt, wb, wv = nib.width(3.14159), nib.width(0), nib.width(-1.5708)
    inset = (w * 0.05) if inset is None else inset
    cx = w / 2
    sk = Skel(w - inset - (10 if P.serif else 12), top * (0.79 if P.serif else 0.8))
    sk.to(cx + 2, top + P.ov - wt / 2, 128 if P.serif else 136, 180, 0.62, 0.62)
    sk.to(inset + wv / 2, top * 0.72, 180, -90, 0.6, 0.6)
    sk.to(cx, top * 0.49, -90, -26, 0.56, 0.56)
    sk.to(w - wv / 2, top * 0.25, -26, -90, 0.56, 0.6)
    sk.to(cx - 6, -P.ov + wb / 2, -90, 180, 0.62, 0.62)
    sk.to(8, top * (0.19 if P.serif else 0.18), 180, 152 if P.serif else 156, 0.6, 0.6)
    return sk


@glyph("s")
def s(P):
    k = Tk(P)
    S, c = P.S, P.c
    nib = P.nib
    w = S * 2 + c * 0.44 + (34 if not P.serif else 26)
    if P.mono:
        w = body(P) - 30
    sk = spine(k, w, P.xh)
    mod = k.both(k.swell(start=0.2), k.swell(end=0.2)) if P.serif else None
    end = ("cut", 90) if P.serif else term(P, "tail")
    st = Stroke(sk, nib, start=term(P, "top"), end=end, mod=mod)
    parts = [st]
    if P.serif:
        parts += [k.beak_on(st, right=True), k.beak_on(st, right=False)]
    return Glyph(parts, 0, w, (0.64, 0.62))


def vee_parts(k, xl, xr, apex, top, bottom, thick, thin):
    """Two diagonals meeting low: the heavy one from the left and the light return."""
    flat = 10 if not k.P.serif else 6
    a = k.slab((xl + thick * 0.5, top), (apex - flat / 2 + thick * 0.1, bottom), thick)
    b = k.slab((xr - thin * 0.5, top), (apex + flat / 2 - thin * 0.1, bottom), thin)
    return [a, b]


def clip_v(ink, top, bottom):
    return cut(cut(ink, (0, top), 0, (0, bottom)), (0, bottom), 0, (0, top))


@glyph("v")
def v(P):
    k = Tk(P)
    S, c = P.S, P.c
    w = S * 2 + c * 0.9 + 16
    if P.mono:
        w = body(P) + 30
    thick = S * (1.02 if not P.serif else 1.04)
    thin = S * 0.86 if not P.serif else P.H * 1.3 + P.grow * 0.25
    ink = union(vee_parts(k, 0, w, w * 0.5, P.xh, -P.ov * 0.4, thick, thin))
    ink = clip_v(ink, P.xh, -P.ov * 0.4)
    parts = [ink]
    left, right = 0, w
    if P.serif and not P.italic:
        L = k.serif_len() * 0.9
        parts += [k.foot(thick * 0.5, w=thick, y=P.xh, top=True, L=L, R=L * 0.6),
                  k.foot(w - thin * 0.5, w=thin, y=P.xh, top=True, L=L * 0.6, R=L)]
        left, right = -L + thick * 0.0, w + L
    return Glyph(parts, left, right, (0.16, 0.16))


@glyph("w")
def w_(P):
    k = Tk(P)
    S, c = P.S, P.c
    if P.mono:
        W = P.cell - 2 * 18
        thick, thin = S * 0.86, S * 0.74
    else:
        W = S * 3.4 + c * 1.24 + 10
        thick = S * (0.98 if not P.serif else 1.0)
        thin = S * 0.82 if not P.serif else P.H * 1.26 + P.grow * 0.25
    half = W * 0.56
    left = vee_parts(k, 0, half, half * 0.5, P.xh, -P.ov * 0.4, thick, thin)
    right = vee_parts(k, W - half, W, W - half * 0.5, P.xh, -P.ov * 0.4, thick, thin)
    ink = clip_v(union(left + right), P.xh, -P.ov * 0.4)
    parts = [ink]
    lft, rgt = 0, W
    if P.serif and not P.italic:
        L = k.serif_len() * 0.85
        parts += [k.foot(thick * 0.5, w=thick, y=P.xh, top=True, L=L, R=L * 0.5),
                  k.foot(W - thin * 0.5, w=thin, y=P.xh, top=True, L=L * 0.5, R=L)]
        lft, rgt = -L, W + L
    return Glyph(parts, lft, rgt, (0.12, 0.12))


@glyph("y")
def y(P):
    k = Tk(P)
    S, c = P.S, P.c
    w = S * 2 + c * 0.9 + 16
    if P.mono:
        w = body(P) + 30
    thick = S * (1.02 if not P.serif else 1.04)
    thin = S * 0.86 if not P.serif else P.H * 1.3 + P.grow * 0.25
    apex = w * (0.5 if not P.serif else 0.48)
    xr = w - thin * 0.5
    xa = apex - thin * 0.1
    slope = (xa - xr) / P.xh
    yb = P.desc * (0.42 if not P.serif else 0.5)
    xb = xr + slope * (P.xh - yb)
    ang = degrees(atan2(yb - P.xh, xb - xr))
    if P.serif:
        a = k.slab((thick * 0.5, P.xh), (apex + thick * 0.1, 0), thick)
        a = clip_v(a, P.xh, -2)
    else:
        run = apex + thick * 0.1 - thick * 0.5
        a = k.slab((thick * 0.5, P.xh), (thick * 0.5 + run * 1.5, -P.xh * 0.5), thick)
        a = clip_v(a, P.xh, P.desc)
        a = cut(a, (xr + thin * 0.5, P.xh), ang, (0, P.xh))
    sk = Skel(xr, P.xh + 80)
    sk.line(xb, yb)
    wb = P.nib.width(0)
    end_x = xb - (150 if not P.mono else 170)
    sk.to(end_x, P.desc + wb * 0.5 + (10 if P.serif else 0), ang, 180, 0.6, 0.62)
    tail = Stroke(sk, P.nib, start=None, end=term(P, "tail"), width=(lambda d, a0, a1: thin) if not P.serif else None,
                  mod=k.both(k.taper(end=0.0)) if not P.serif else k.swell(end=0.5))
    if P.serif:
        tail = Stroke(sk, P.nib, start=None, end=term(P, "tail"), mod=k.swell(end=0.5))
    tail = cut(tail.outline(), (0, P.xh), 0, (0, 0))
    parts = [union([a, tail])]
    left, right = 0, w
    if P.serif and not P.italic:
        L = k.serif_len() * 0.9
        parts += [k.foot(thick * 0.5, w=thick, y=P.xh, top=True, L=L, R=L * 0.6),
                  k.foot(w - thin * 0.5, w=thin, y=P.xh, top=True, L=L * 0.6, R=L)]
        left, right = -L, w + L
    return Glyph(parts, left, right, (0.16, 0.16))


@glyph("x")
def x(P):
    k = Tk(P)
    S, c = P.S, P.c
    w = S * 2 + c * 0.86
    if P.mono:
        w = body(P) + 20
    thick = S * (1.0 if not P.serif else 1.04)
    thin = S * 0.84 if not P.serif else P.H * 1.3 + P.grow * 0.25
    a = k.slab((thick * 0.5 + 2, P.xh), (w - thick * 0.5 - 2, 0), thick)
    b = k.slab((w - thin * 0.5 - 6, P.xh), (thin * 0.5 + 6, 0), thin)
    ink = clip_v(union([a, b]), P.xh, 0)
    parts = [ink]
    left, right = 0, w
    if P.serif and not P.italic:
        L = k.serif_len() * 0.8
        parts += [k.foot(thick * 0.5 + 2, w=thick, y=P.xh, top=True, L=L, R=L * 0.5),
                  k.foot(w - thin * 0.5 - 6, w=thin, y=P.xh, top=True, L=L * 0.5, R=L),
                  k.foot(thin * 0.5 + 6, w=thin, L=L, R=L * 0.5),
                  k.foot(w - thick * 0.5 - 2, w=thick, L=L * 0.5, R=L)]
        left, right = -L, w + L
    return Glyph(parts, left, right, (0.2, 0.2))


@glyph("z")
def z(P):
    k = Tk(P)
    S, c = P.S, P.c
    w = S * 1.5 + c * 0.84
    if P.mono:
        w = body(P) - 20
    bar = P.H * (1.02 if not P.serif else 1.2)
    diag = S * (0.98 if not P.serif else 1.0)
    top = k.rect(10, P.xh - bar, w - 6, P.xh)
    btm = k.rect(0, 0, w, bar)
    d = k.slab((w - diag * 0.55 - 6, P.xh - bar * 0.5), (diag * 0.55, bar * 0.5), diag)
    d = cut(cut(d, (0, 0), 90, (100, 0)), (w, 0), 90, (w - 100, 0))
    ink = clip_v(union([top, btm, d]), P.xh, 0)
    parts = [ink]
    if P.serif:
        parts.append(k.rect(10, P.xh - bar - 40, 10 + bar * 0.9, P.xh))
        parts.append(k.rect(w - bar * 0.9, 0, w, bar + 46))
    return Glyph(parts, 0, w, (0.5, 0.5))


@glyph("k")
def k_(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    thin = S * 0.88 if not P.serif else P.H * 1.3 + P.grow * 0.25
    thick = S * 1.02
    xr = S + c * (0.92 if not P.serif else 1.04) + (12 if P.serif else 0)
    if P.mono:
        xr = body(P) - 6
    join_y = P.xh * (0.34 if not P.serif else 0.3)
    arm = k.slab((xr - thin * 0.5, P.xh), (x0 + S * 0.3, join_y - 30), thin)
    if P.serif:
        sx = x0 + S * 0.5 + (xr - x0) * 0.2
        leg = k.slab((sx, join_y + (P.xh - join_y) * 0.36), (xr - thick * 0.42, 0), thick * 0.96)
    else:
        leg = k.slab((x0 + S * 0.2, join_y + 60), (xr - thick * 0.42, 0), thick)
    arms = cut(clip_v(union([arm, leg]), P.xh, 0), (x0, 0), 90, (x0 + 100, 0))
    parts = [k.head(x0, P.asc, 0), arms]
    left, right = 0, xr + thick * 0.1
    if P.serif:
        L = k.serif_len()
        parts += [k.foot(x0), k.foot(xr - thin * 0.5, w=thin, y=P.xh, top=True, L=L * 0.7, R=L * 0.8),
                  k.foot(xr - thick * 0.42, w=thick * 0.9, L=L * 0.4, R=L * 0.8)]
        left, right = -L, xr + L * 0.6
    return Glyph(parts, left, right, (1.0, 0.16))


@glyph("g")
def g(P):
    k = Tk(P)
    S, c = P.S, P.c
    nib = P.nib
    if P.serif:
        return g_two(P)
    # single-storey: a d-like bowl on a stem that hooks below
    x1 = S * 1.5 + c + (14 if not P.mono else 8)
    bowl = left_bowl(k, 0, x1, top_join=0.76, bottom_join=0.24)
    wb = nib.width(0)
    sk = Skel(x1, P.xh + P.ov * 0.5)
    sk.line(x1, P.desc * 0.3)
    sk.to(x1 - S * 0.5 - (x1 - S / 2) * 0.42, P.desc - P.ov + wb / 2, -90, 180, 0.62, 0.62)
    sk.to(S * 0.3 + 4, P.desc * (0.62 if not P.mono else 0.62), 180, 150, 0.6, 0.6)
    tail = Stroke(sk, nib, start=None, end=term(P, "tail"))
    return Glyph([bowl, tail], 0, x1 + S / 2, (0.74, 1.0), anchor=(x1 + S / 2) / 2)


def g_two(P):
    """The Serif's two-storey g: a small bowl, an ear and a loop."""
    k = Tk(P)
    S, c = P.S, P.c
    nib = P.nib
    bw = S * 2 + c * 0.62
    top, low = P.xh + P.ov, P.xh * 0.3
    bowl = k.bowl(bw / 2 + 6, (top + low) / 2, bw / 2, top, low, k=0.58)
    wt = nib.width(0)
    sk = Skel(bw * 0.66, P.xh - wt * 0.4)
    sk.to(bw + 70, P.xh + 4, 6, 0, 0.5, 0.5)
    ear = Stroke(sk, nib, start=None, end=("cut", 90), width=P.H * 1.3 + P.grow * 0.3)
    W = bw + 46
    wv = nib.width(-1.5708)
    wb = nib.width(0)
    sk = Skel(bw * 0.3, low + 26)
    sk.to(bw * 0.5, P.xh * 0.09, -110, 0, 0.6, 0.5)
    sk.to(W - wv / 2, P.desc * 0.44, 0, -90, 0.62, 0.62)
    sk.to(W * 0.48, P.desc - P.ov + wb / 2, -90, 180, 0.62, 0.62)
    sk.to(wv / 2 - 4, P.desc * 0.5, 180, 90, 0.6, 0.6)
    sk.to(W * 0.36, P.xh * 0.07, 90, 4, 0.62, 0.5)
    loop = Stroke(sk, nib, mod=k.taper(start=0.4, length=60))
    return Glyph([bowl, ear, loop], 0, max(W, bw + 70), (0.66, 0.2))


@glyph(" ")
def space(P):
    if P.mono:
        return Glyph([], 0, 0, (0, 0), width=P.cell)
    return Glyph([], 0, 0, (0, 0), width=round((0.47 if P.serif else 0.44) * P.xh + 6 + P.grow * 0.3))
