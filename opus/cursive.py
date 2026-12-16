"""Italic forms for Opus Mono, Sans and Serif.

Every italic is drawn upright with its own letters and slanted with its own nib before the
strokes are expanded. The Serif italic is a true cursive: single-storey a and g, a descending
f, exits on a d i l m n u and entries in place of head serifs. Sans keeps its quiet roman
build and only gains the single-storey a, lower shoulders and small releases on a d i l t u.
Mono takes the cursive letters that stay clear in a cell.
"""

from kit import Glyph
from letters import arch, body, cup, left_bowl, right_bowl
from pen import C, Skel, Stroke, cut, union
from strokes import Tk, term

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def exit_reach(P):
    if P.mono:
        return 0.5 * P.S + 70
    return 0.5 * P.S + (52 if P.sans else 64)


def exit_rise(P):
    return (0.1 if P.sans else 0.15) * P.xh


def istem(k, x, top, bottom=0.0, head=None, foot="exit", w=None, reach=None):
    """An italic stem: the voice's head or a cut entry, and a release at the foot."""
    P = k.P
    w = w or P.S
    head = head or ("wedge" if P.serif else "flat")
    if foot == "exit":
        ink = k.release(x, top + 120, w=w, reach=reach or exit_reach(P), rise=exit_rise(P),
                        knee=0.14 * P.xh + w * 0.42)
        ink = ink.outline()
    else:
        ink = k.stem(x, top + 120, bottom, w)
    if head == "wedge":
        wedge, (pt_, a) = k.wedge(x, top, w, L=0.24 * w + 18, depth=0.4 * w + 18, angle=P.angle - 4)
        return cut(union([ink, wedge]), pt_, a, C(x, bottom))
    if head == "slab":
        ink = cut(ink, C(x, top), 0, C(x, bottom))
        return union([ink, k.half(x, top, w)])
    return cut(ink, C(x, top), 0, C(x, bottom))


def i_arch(k, x0, x1, foot):
    """An italic shoulder: it springs lower and, in Serif and Mono, leaves with a release."""
    P = k.P
    if foot != "exit":
        return arch(k, x0, x1, branch=0.56 if P.sans else 0.52)
    nib = P.nib
    wt = nib.width(0)
    xm = x0 + (x1 - x0) * 0.54
    sk = Skel(x0 + P.S * 0.14, P.xh * 0.5)
    sk.to(xm, P.xh + P.ov * 0.6 - wt / 2, 70, 0, 0.64, 0.6)
    sk.to(x1, P.xh * 0.56, 0, -90, 0.6, 0.7)
    knee = 0.14 * P.xh + P.S * 0.42
    sk.line(x1, knee)
    hb = nib.width(0) / 2
    sk.to(x1 + P.S * 0.5 + 24, -P.ov * 0.8 + hb, -90, 0, 0.62, 0.62)
    sk.to(x1 + P.S * 0.5 + exit_reach(P), exit_rise(P), 0, 34, 0.55, 0.5)
    thin = 0.62 if P.serif else 0.5
    return Stroke(sk, nib, end=("cut", 90 + P.angle), mod=k.taper(start=thin, length=P.xh * 0.28))


def foot_kind(P):
    return "flat" if P.sans else "exit"


@glyph("n")
def n(P):
    k = Tk(P)
    S, c = P.S, P.c
    if P.mono:
        c -= 34
    x0, x1 = S / 2, S * 1.5 + c
    f = foot_kind(P)
    parts = [istem(k, x0, P.xh, 0, foot="flat"), i_arch(k, x0, x1, f)]
    right = 2 * S + c + (exit_reach(P) - 10 if f == "exit" else 0)
    return Glyph(parts, 0, right, (1.0, 0.2 if f == "exit" else 0.92))


@glyph("h")
def h(P):
    k = Tk(P)
    S, c = P.S, P.c
    if P.mono:
        c -= 34
    x0, x1 = S / 2, S * 1.5 + c
    f = foot_kind(P)
    parts = [istem(k, x0, P.asc, 0, foot="flat"), i_arch(k, x0, x1, f)]
    right = 2 * S + c + (exit_reach(P) - 10 if f == "exit" else 0)
    return Glyph(parts, 0, right, (1.0, 0.2 if f == "exit" else 0.92))


@glyph("m")
def m(P):
    from copy import copy
    f = foot_kind(P)
    if P.mono:
        q = copy(P)
        q.S = P.S * 0.84
        q.nibs()
        S = q.S
        W = P.cell - 2 * 14 - (exit_reach(q) - 30)
        c = (W - 3 * S) / 2
    else:
        q = P
        S, c = P.S, P.c * 0.86
    kq = Tk(q)
    x0, x1, x2 = S / 2, S * 1.5 + c, S * 2.5 + 2 * c
    parts = [istem(kq, x0, P.xh, 0, foot="flat", w=S), arch(kq, x0, x1, branch=0.52 if not P.sans else 0.56),
             i_arch(kq, x1, x2, f)]
    right = 3 * S + 2 * c + (exit_reach(q) - 10 if f == "exit" else 0)
    return Glyph(parts, 0, right, (1.0, 0.2 if f == "exit" else 0.92))


@glyph("u")
def u(P):
    k = Tk(P)
    S, c = P.S, P.c
    if P.mono:
        c -= 40
    x0, x1 = S / 2, S * 1.5 + c
    left = cup(k, x0, x1)
    if P.serif:
        wedge, (pt_, a) = k.wedge(x0, P.xh, S, L=0.24 * S + 18, depth=0.4 * S + 18, angle=P.angle - 4)
        left = cut(union([left, wedge, k.stem(x0, P.xh + 120, P.xh * 0.5)]), pt_, a, C(x0, 0))
    parts = [left, istem(k, x1, P.xh, 0, foot="exit")]
    return Glyph(parts, 0, 2 * S + c + exit_reach(P) - 10, (0.92, 0.2), anchor=(x0 + x1) / 2)


@glyph("i")
def i(P):
    k = Tk(P)
    S = P.S
    rx, ry = k.dot_r()
    dot_y = P.xh + max(0.26 * P.xh, ry + 70 + P.grow * 0.2)
    x = S / 2
    head = "slab" if P.mono else None
    parts = [istem(k, x, P.xh, 0, head=head), k.dot(x + (6 if P.mono else 0), dot_y)]
    if P.mono:
        L = k.serif_len()
        parts[0] = istem(k, x, P.xh, 0, head="flat", reach=0.5 * S + 120)
        parts.append(k.half(x, P.xh, S, L=L * 1.1))
        return Glyph(parts, x - S / 2 - L * 1.1, x + S / 2 + 120, anchor=x)
    return Glyph(parts, 0, S + exit_reach(P) - 10, (1.0, 0.2), anchor=x)


@glyph("ı")
def dotlessi(P):
    k = Tk(P)
    S = P.S
    x = S / 2
    if P.mono:
        L = k.serif_len()
        parts = [istem(k, x, P.xh, 0, head="flat", reach=0.5 * S + 120), k.half(x, P.xh, S, L=L * 1.1)]
        return Glyph(parts, x - S / 2 - L * 1.1, x + S / 2 + 120, anchor=x)
    return Glyph([istem(k, x, P.xh, 0)], 0, S + exit_reach(P) - 10, (1.0, 0.2), anchor=x)


@glyph("l")
def l(P):
    k = Tk(P)
    S = P.S
    x = S / 2
    if P.mono:
        L = k.serif_len()
        parts = [istem(k, x, P.asc, 0, head="flat", reach=0.5 * S + 150), k.half(x, P.asc, S, L=L * 1.2)]
        return Glyph(parts, x - S / 2 - L * 1.2, x + S / 2 + 150, anchor=x + 30)
    return Glyph([istem(k, x, P.asc, 0)], 0, S + exit_reach(P) - 10, (1.0, 0.2), anchor=x + 8)


@glyph("a")
def a(P):
    k = Tk(P)
    S, c = P.S, P.c
    x1 = S * 1.5 + c * (0.96 if not P.mono else 1.0)
    if P.mono:
        x1 = body(P) - S / 2 - exit_reach(P) + 40
    bowl = left_bowl(k, 0, x1, top_join=0.8, bottom_join=0.26)
    stem = istem(k, x1, P.xh + P.ov * 0.5, 0, head="flat", foot="exit")
    return Glyph([bowl, stem], 0, x1 + S / 2 + exit_reach(P) - 10, (0.74, 0.2), anchor=x1 / 2 + 10)


@glyph("d")
def d(P):
    k = Tk(P)
    S, c = P.S, P.c
    x1 = S * 1.5 + c * (0.96 if not P.mono else 1.0)
    if P.mono:
        x1 = body(P) - S / 2 - exit_reach(P) + 40
    bowl = left_bowl(k, 0, x1, top_join=0.8, bottom_join=0.26)
    stem = istem(k, x1, P.asc, 0, foot="exit")
    return Glyph([bowl, stem], 0, x1 + S / 2 + exit_reach(P) - 10, (0.74, 0.2), anchor=x1 / 2 + 10)


@glyph("q")
def q(P):
    k = Tk(P)
    S, c = P.S, P.c
    x1 = S * 1.5 + c * (0.96 if not P.mono else 1.0) + 6
    if P.mono:
        x1 = body(P) - S / 2
    bowl = left_bowl(k, 0, x1, top_join=0.8, bottom_join=0.26)
    stem = k.stem(x1, P.xh + P.ov * 0.5, P.desc)
    parts = [bowl, stem]
    R = 0
    if P.serif:
        parts.append(k.foot(x1, y=P.desc, L=k.serif_len() * 0.6))
        R = k.serif_len()
    return Glyph(parts, 0, x1 + S / 2 + R, (0.74, 1.0), anchor=x1 / 2 + 10)


@glyph("g")
def g(P):
    k = Tk(P)
    S, c = P.S, P.c
    nib = P.nib
    x1 = S * 1.5 + c * (0.96 if not P.mono else 1.0) + 6
    if P.mono:
        x1 = body(P) - S / 2
    bowl = left_bowl(k, 0, x1, top_join=0.8, bottom_join=0.26)
    wb = nib.width(0)
    sk = Skel(x1, P.xh + P.ov * 0.5)
    sk.line(x1, P.desc * 0.32)
    sk.to(x1 - S * 0.5 - (x1 - S / 2) * 0.44, P.desc - P.ov + wb / 2, -90, 180, 0.62, 0.62)
    sk.to(S * 0.2, P.desc * 0.6, 180, 150, 0.6, 0.6)
    tail = Stroke(sk, nib, start=None, end=term(P, "tail"), mod=k.swell(end=0.4) if P.serif else None)
    return Glyph([bowl, tail], 0, x1 + S / 2, (0.74, 1.0), anchor=x1 / 2 + 10)


@glyph("f")
def f(P):
    """Serif and Mono: a descending f; Sans keeps its roman f."""
    import letters
    if P.sans:
        return letters.f(P)
    k = Tk(P)
    S = P.S * 0.96
    nib = P.nib
    wt = nib.width(3.14159)
    x = S / 2 + (120 if P.serif else 0)
    bar_h = P.H * (1.04 if not P.serif else 1.3)
    hook = 130 if P.serif else 150
    tail = 150 if P.serif else 150
    sk = Skel(x + S / 2 + hook, P.asc - 60)
    sk.to(x + S * 0.5 + 14, P.asc + P.ov - wt / 2, 150, 180, 0.62, 0.62)
    sk.to(x, P.asc - 180, 180, -90, 0.56, 0.6)
    sk.line(x, P.desc + 160)
    sk.to(x - 70, P.desc - P.ov + nib.width(0) / 2, -90, 180, 0.62, 0.62)
    sk.to(x - tail, P.desc + 50, 180, 160, 0.6, 0.6)
    stem = Stroke(sk, nib, start=term(P, "top"), end=term(P, "tail"),
                  mod=k.both(k.swell(start=0.4), k.swell(end=0.4)) if P.serif else None)
    left, right = x - S / 2 - (70 if P.serif else 140), x + S / 2 + (92 if P.serif else 150)
    bar = k.hbar(left, right, P.xh - bar_h / 2, bar_h)
    if P.mono:
        return Glyph([stem, bar], left, right, anchor=x + 20)
    return Glyph([stem, bar], left, right, (0.2, 0.06), anchor=x + 20)


@glyph("r")
def r(P):
    import letters
    if P.sans:
        return letters.r(P)
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    nib = P.nib
    wt = nib.width(0)
    reach = c * (0.7 if P.serif else 0.86)
    sk = Skel(x0 + S * 0.12, P.xh * 0.56)
    sk.to(x0 + S * 0.5 + reach * 0.48, P.xh + P.ov * 0.6 - wt / 2, 70, 0, 0.62, 0.62)
    sk.to(x0 + S * 0.5 + reach, P.xh - 70, 0, -34, 0.58, 0.5)
    arm = Stroke(sk, nib, end=term(P, "top"),
                 mod=k.both(k.taper(start=0.5, length=P.xh * 0.26), k.swell(end=0.45) if P.serif else None))
    parts = [istem(k, x0, P.xh, 0, foot="flat"), arm]
    if P.mono:
        L = k.serif_len()
        parts.append(k.foot(x0, L=L * 1.1, R=L * 1.3))
        return Glyph(parts, x0 - S / 2 - L * 1.1, x0 + S / 2 + reach + 10, anchor=x0 + 40)
    if P.serif:
        parts.append(k.foot(x0, L=k.serif_len() * 0.5, R=k.serif_len() * 0.9))
    return Glyph(parts, 0, x0 + S / 2 + reach, (1.0, 0.24))


@glyph("p")
def p(P):
    import letters
    if not P.serif:
        return letters.p(P)
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    xr = 2 * S + c + 14
    parts = [istem(k, x0, P.xh, P.desc, foot="flat"), right_bowl(k, x0, xr), k.foot(x0, y=P.desc)]
    return Glyph(parts, -k.serif_len(), xr, (1.0, 0.74))


@glyph("b")
def b(P):
    import letters
    if not P.serif:
        return letters.b(P)
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    xr = 2 * S + c + 14
    return Glyph([istem(k, x0, P.asc, 0, foot="flat"), right_bowl(k, x0, xr)], 0, xr, (1.0, 0.74))


@glyph("k")
def k_(P):
    """Serif italic k: a hairline arm and a leg that leaves with the italic exit."""
    import letters
    from math import atan2, degrees
    if not P.serif:
        return letters.k_(P)
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    nib = P.nib
    thin = P.H * 1.3 + P.grow * 0.25
    xr = S + c * 0.96 + 8
    join_y = P.xh * 0.3
    arm = k.slab((xr - thin * 0.5, P.xh), (x0 + S * 0.3, join_y - 30), thin)
    arm = cut(cut(arm, C(0, P.xh), 0, C(0, 0)), C(x0, 0), 90, C(x0 + 100, 0))
    sx = x0 + S * 0.5 + (xr - x0) * 0.2
    sy = join_y + (P.xh - join_y) * 0.36
    knee = 0.14 * P.xh + S * 0.3
    lx = xr - S * 0.62
    ang = degrees(atan2(knee - sy, lx - sx))
    hb = nib.width(0) / 2
    sk = Skel(sx, sy)
    sk.line(lx, knee)
    sk.to(lx + S * 0.5 + 20, -P.ov * 0.8 + hb, ang, 0, 0.62, 0.62)
    sk.to(lx + S * 0.5 + exit_reach(P), exit_rise(P), 0, 34, 0.55, 0.5)
    leg = Stroke(sk, nib, start=None, end=("cut", 90 + P.angle))
    L = k.serif_len()
    parts = [istem(k, x0, P.asc, 0, foot="flat"), arm, leg,
             k.foot(xr - thin * 0.5, w=thin, y=P.xh, top=True, L=L * 0.5, R=L * 0.7)]
    return Glyph(parts, 0, lx + S * 0.5 + exit_reach(P) - 10, (1.0, 0.2))
