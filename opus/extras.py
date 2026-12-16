"""Letters built from other letters, and the remaining signs, for Opus Mono, Sans and Serif."""

from math import cos, radians, sin

import capitals
import letters
import signs
from kit import Glyph
from pen import AFFINE, C, Nib, Skel, Stroke, cut, ellipse, minus, polygon, union
from strokes import Tk, term

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def drawn(fn, P):
    g = fn(P)
    parts = [p.outline() if isinstance(p, Stroke) else p for p in g.parts]
    return union(parts), g


def shift(path, dx, dy=0.0):
    return path.transform(1, 0, 0, 1, dx, dy)


def scaled(path, s, dx=0.0, dy=0.0, sy=None):
    return path.transform(s, 0, 0, s if sy is None else sy, dx, dy)


def slash_bar(k, x0, y0, x1, y1, h):
    return k.line((x0, y0), (x1, y1), h, start=("cut", 90), end=("cut", 90))


def bar_w(P):
    return P.H * (1.06 if not P.serif else 1.22) + P.grow * 0.1


def mono_fit(P, ink, g, target=None):
    """Squeeze a wide drawing into the Mono cell by redrawing it on a narrower module."""
    return ink, g


# ---------------------------------------------------------------- lowercase

@glyph("ø")
def oslash(P):
    k = Tk(P)
    ink, g = drawn(letters.o, P)
    w = g.right
    h = bar_w(P) * 0.96
    bar = slash_bar(k, w * 0.04, -P.ov - 40, w * 0.96, P.xh + P.ov + 40, h)
    return Glyph([ink, bar], 0, w, g.sb)


@glyph("Ø")
def Oslash(P):
    k = Tk(P)
    ink, g = drawn(capitals.O, P)
    w = g.right
    h = bar_w(P)
    bar = slash_bar(k, w * 0.06, -P.ov - 50, w * 0.94, P.cap + P.ov + 50, h)
    return Glyph([ink, bar], 0, w, g.sb)


@glyph("ł")
def lslash(P):
    k = Tk(P)
    ink, g = drawn(letters.l, P)
    x = g.anchor if g.anchor is not None else P.S / 2
    if P.mono:
        x = -30
    elif not P.serif:
        x = P.S / 2
    h = bar_w(P)
    y = P.asc * 0.52
    r = 118 + P.grow * 0.3 if not P.mono else 150
    bar = slash_bar(k, x - r, y - r * 0.44, x + r, y + r * 0.44, h)
    return Glyph([ink, bar], min(g.left, x - r), max(g.right, x + r), g.sb, anchor=g.anchor)


@glyph("Ł")
def Lslash(P):
    k = Tk(P)
    ink, g = drawn(capitals.L_, P)
    x = P.SC / 2
    h = bar_w(P)
    y = P.cap * 0.48
    r = 122 + P.grow * 0.3
    bar = slash_bar(k, x - r, y - r * 0.44, x + r, y + r * 0.44, h)
    return Glyph([ink, bar], min(g.left, x - r), g.right, g.sb)


@glyph("đ")
def dcroat(P):
    k = Tk(P)
    ink, g = drawn(letters.d, P)
    S, c = P.S, P.c
    x1 = S * 1.5 + c + (14 if not P.mono else 8)
    h = bar_w(P)
    y = P.xh + (P.asc - P.xh) * 0.45
    bar = k.hbar(x1 - S / 2 - 110, x1 + S / 2 + 60, y, h)
    return Glyph([ink, bar], g.left, max(g.right, x1 + S / 2 + 60), g.sb, anchor=g.anchor)


@glyph("ÐĐ")
def Eth(P):
    k = Tk(P)
    ink, g = drawn(capitals.D, P)
    h = bar_w(P)
    x = P.SC / 2
    bar = k.hbar(x - P.SC / 2 - 70, x + P.SC / 2 + 120, P.cap * 0.5, h)
    return Glyph([ink, bar], min(g.left, x - P.SC / 2 - 70), g.right, g.sb)


@glyph("þ")
def thorn(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0 = S / 2
    xr = 2 * S + c + (14 if not P.mono else 8)
    parts = [k.head(x0, P.asc, P.desc), letters.right_bowl(k, x0, xr)]
    L = 0
    if P.serif:
        parts.append(k.foot(x0, y=P.desc))
        L = k.serif_len()
    return Glyph(parts, -L, xr, (1.0, 0.74))


@glyph("Þ")
def Thorn(P):
    k = Tk(P)
    SC = P.SC
    w = capitals.W(P, "P")
    x0 = SC / 2
    top, bottom = P.cap * 0.8, P.cap * 0.22
    parts = [capitals.lobe(k, x0, w, top, bottom)] + capitals.stem_serifs(k, x0) if P.serif else [capitals.lobe(k, x0, w, top, bottom), k.stem(x0, P.cap, 0, SC)]
    L = k.serif_len(True) if P.serif else 0
    return Glyph(parts, -L, w, (1.0, 0.66))


@glyph("µ")
def mu(P):
    k = Tk(P)
    S, c = P.S, P.c
    x0, x1 = S / 2, S * 1.5 + c
    parts = [letters.cup(k, x0, x1), k.head(x1, P.xh, 0), k.stem(x0, P.xh, P.desc)]
    if P.serif:
        wedge, (pt_, a) = k.wedge(x0, P.xh)
        parts.append(cut(union([wedge, k.stem(x0, P.xh + 120, P.xh - 100)]), pt_, a, C(x0, 0)))
        parts.append(k.foot(x1, left=False))
    L = k.serif_len() if P.serif else 0
    return Glyph(parts, -L, 2 * S + c + L, (0.92, 1.0))


@glyph("ð")
def eth(P):
    k = Tk(P)
    nib = P.nib
    S, c = P.S, P.c
    w = 2 * S + c + (24 if not P.mono else 0)
    if P.mono:
        w = letters.body(P) + 8
    top = P.xh * 0.94
    bowl = k.bowl(w / 2, top / 2, w / 2, top + P.ov, -P.ov, k=0.6 if not P.serif else 0.57)
    sk = Skel(w - nib.width(-1.57) / 2, top * 0.5)
    sk.to(w * 0.6, P.asc - 20, 90, 140, 0.6, 0.6)
    sk.to(w * 0.18, P.asc + P.ov - 10, 140, 172, 0.6, 0.6)
    arm = Stroke(sk, nib, start=None, end=term(P, "tail"), mod=k.taper(end=0.25, length=80))
    h = bar_w(P) * 0.96
    low = max(P.asc * 0.7, top + P.ov + h * 0.5 + 26)
    cross = slash_bar(k, w * 0.28, low, w * 0.84, low + P.asc * 0.2, h)
    return Glyph([bowl, arm, cross], 0, w, (0.74, 0.7))


@glyph("ß")
def germandbls(P):
    k = Tk(P)
    nib = P.nib
    S, c = P.S, P.c
    x0 = S / 2
    w = 2 * S + c * (0.86 if not P.mono else 1.0) + 20
    if P.mono:
        w = letters.body(P) + 10
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    sk = Skel(x0, 0)
    sk.line(x0, P.asc * 0.62)
    sk.to(w * 0.48, P.asc + P.ov - wt / 2, 90, 0, 0.62, 0.62)
    sk.to(w * 0.86 - wr / 2, P.asc * 0.74, 0, -90, 0.6, 0.6)
    sk.to(w * 0.46, P.xh * 0.86, -90, 200, 0.6, 0.6)
    sk.to(w - wr / 2, P.xh * 0.34, -30, -90, 0.6, 0.6)
    sk.to(w * 0.5, -P.ov + wb / 2, -90, 180, 0.62, 0.62)
    sk.to(w * (0.3 if P.serif else 0.28), P.xh * (0.2 if P.serif else 0.1), 180, 150, 0.6, 0.6)
    body = Stroke(sk, nib, start=("cut", 0), end=term(P, "tail"))
    body = union([body, ellipse((w * 0.46 + S * 0.1, P.xh * 0.86), S * 0.42), k.rect(x0 - S / 2, 0, x0 + S / 2, P.xh * 0.4)])
    gap = 40 + max(P.grow, 0) * 0.4
    edge = x0 + S * 0.5 + 2
    body = minus(body, polygon([(edge, -200), (edge + gap, -200), (edge + gap, P.xh * 0.4), (edge, P.xh * 0.4)]))
    parts = [body]
    L = 0
    if P.serif:
        parts.append(k.foot(x0, R=k.serif_len() * 0.8))
        L = k.serif_len()
    return Glyph(parts, -L, w, (1.0, 0.62))


def mono_pair(P, first, second, s=0.6, overlap=0.72):
    """Mono ligatures (æ, œ) set two letters on a narrowed module: the letters are drawn with
    stems s times heavier, then narrowed by s, so stems keep their weight."""
    from copy import copy
    q = copy(P)
    q.S = P.S / s * 0.9
    q.nibs()
    a_ink, ga = drawn(first, q)
    b_ink, gb = drawn(second, q)
    a_ink = scaled(a_ink, s, -ga.left * s, 0, 1.0)
    b_ink = scaled(b_ink, s, -gb.left * s, 0, 1.0)
    wa = (ga.right - ga.left) * s
    off = wa - P.S * overlap
    return Glyph([a_ink, shift(b_ink, off)], 0, off + (gb.right - gb.left) * s)


@glyph("æ")
def ae(P):
    if P.mono:
        return mono_pair(P, letters.a, letters.e)
    a_ink, ga = drawn(letters.a, P)
    e_ink, ge = drawn(letters.e, P)
    S = P.S
    x1 = S + P.c * 0.86 + S / 2
    e_ink = shift(e_ink, x1 - S * 0.5 - 6)
    a_ink = cut(a_ink, (x1 + S / 2 + 2, 0), 90, (0, 0)) if P.serif else a_ink
    return Glyph([a_ink, e_ink], 0, x1 - S * 0.5 - 6 + ge.right, (0.72, 0.62))


@glyph("œ")
def oe(P):
    if P.mono:
        return mono_pair(P, letters.o, letters.e, overlap=1.0)
    o_ink, go = drawn(letters.o, P)
    e_ink, ge = drawn(letters.e, P)
    off = go.right - P.S * 1.1
    return Glyph([o_ink, shift(e_ink, off)], 0, off + ge.right, (0.74, 0.62))


@glyph("Æ")
def AE(P):
    k = Tk(P)
    SC = P.SC
    h = capitals.bar_h(P)
    w = (840 if not P.serif else 830) + P.grow * 1.2
    if P.mono:
        w = 540 + P.grow * 0.2
    xm = w * 0.5
    thick = SC * (1.0 if not P.mono else 0.8)
    stem_w = SC * (1.0 if not P.mono else 0.8)
    a = k.slab((xm - stem_w * 0.5, P.cap), (thick * 0.5 if not P.serif else P.H * 1.4, 0), thick if not P.serif else P.H * 1.5 + P.grow * 0.3)
    a = capitals.cut_box(a, P.cap, 0)
    stem = k.stem(xm, P.cap, 0, stem_w)
    bar = k.rect(w * 0.2, P.cap * 0.3, xm, P.cap * 0.3 + h)
    arms = [k.rect(xm - stem_w * 0.5, P.cap - h, w, P.cap), k.rect(xm, P.cap * 0.52 - h / 2, w * 0.92, P.cap * 0.52 + h / 2),
            k.rect(xm, 0, w + 6, h)]
    parts = [a, stem, bar] + arms
    if P.serif:
        L = k.serif_len(True)
        parts += [k.foot(P.H * 0.7, P.H * 1.5, cap=True, L=L, R=L * 0.6), k.foot(xm, stem_w, cap=True, R=0),
                  capitals.shape_spur(k, w, P.cap - h, -(0.3 * SC + 40), P.H * 1.1 + 4),
                  capitals.shape_spur(k, w + 6, h, 0.34 * SC + 48, P.H * 1.1 + 4)]
    return Glyph(parts, 0, w + 6, (0.1, 0.36))


@glyph("Œ")
def OE(P):
    k = Tk(P)
    SC = P.SC
    h = capitals.bar_h(P)
    w = (980 if not P.serif else 960) + P.grow * 1.2
    if P.mono:
        w = 540 + P.grow * 0.2
    xm = w * (0.56 if not P.mono else 0.56)
    stem_w = SC * (0.96 if not P.mono else 0.76)
    nib = P.capnib if not P.mono else Nib(P.SC * 0.8, P.H * 0.9, P.angle, P.press, -P.slant)
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    sk = Skel(xm, P.cap - wt / 2)
    sk.to(wl / 2, P.cap / 2, 180, -90, 0.62, 0.62)
    sk.to(xm, wb / 2, -90, 0, 0.62, 0.62)
    bowl = Stroke(sk, nib, start=("cut", 90), end=("cut", 90))
    parts = [bowl, k.stem(xm, P.cap, 0, stem_w), k.rect(xm, P.cap - h, w, P.cap),
             k.rect(xm, P.cap * 0.52 - h / 2, w * 0.92, P.cap * 0.52 + h / 2), k.rect(xm, 0, w + 6, h)]
    if P.serif:
        parts += [capitals.shape_spur(k, w, P.cap - h, -(0.3 * SC + 40), P.H * 1.1 + 4),
                  capitals.shape_spur(k, w + 6, h, 0.34 * SC + 48, P.H * 1.1 + 4)]
    return Glyph(parts, 0, w + 6, (0.74, 0.36))


@glyph("ƒ")
def florin(P):
    k = Tk(P)
    S = P.S * 0.98
    nib = P.nib
    wt = nib.width(3.14159)
    x = S / 2 + 130 if not P.mono else 0
    bar_h = P.H * (1.04 if not P.serif else 1.3)
    sk = Skel(x + S / 2 + 120, P.asc - 54)
    sk.to(x + S * 0.5 + 12, P.asc + P.ov - wt / 2, 150, 180, 0.62, 0.62)
    sk.to(x, P.asc - 190, 180, -90, 0.56, 0.6)
    sk.line(x, P.desc + 170)
    sk.to(x - 80, P.desc - P.ov + nib.width(0) / 2, -90, 180, 0.62, 0.62)
    sk.to(x - 190, P.desc + 50, 180, 164, 0.6, 0.6)
    stem = Stroke(sk, nib, start=term(P, "top"), end=term(P, "tail"))
    bar = k.hbar(x - S / 2 - 80, x + S / 2 + 90, P.xh - bar_h / 2, bar_h)
    return Glyph([stem, bar], x - S / 2 - 80, x + S / 2 + 90, (0.3, 0.1))


# ---------------------------------------------------------------- currency and signs

def fig_scale(P):
    return P.fig / P.cap


@glyph("$")
def dollar(P):
    k = Tk(P)
    q = P.heavier(0.92)
    ink, g = drawn(capitals.S_, q)
    f = fig_scale(P) * 0.94
    ink = scaled(ink, f, 0, P.fig * 0.03)
    w = g.right * f
    h = P.H * 1.1 + P.grow * 0.2
    line = k.rect(w / 2 - h / 2, -100, w / 2 + h / 2, P.fig + 90)
    return signs.fig_glyph(P, [ink, line], 0, w, (0.6, 0.6))


@glyph("¢")
def cent(P):
    k = Tk(P)
    ink, g = drawn(letters.c_, P)
    w = g.right
    h = P.H * 1.1 + P.grow * 0.2
    line = k.rect(w / 2 + 8 - h / 2, -100, w / 2 + 8 + h / 2, P.xh + 100)
    return signs.fig_glyph(P, [ink, line], 0, w, (0.74, 0.46))


@glyph("£")
def sterling(P):
    k = Tk(P)
    nib = P.fignib
    F = P.fig
    w = signs.fw(P, 470)
    b = P.H * (1.1 if not P.serif else 1.3) + P.grow * 0.2
    xs = w * 0.32
    sk = Skel(w * 0.92, F * 0.8)
    sk.to(w * 0.6, F + P.ov - nib.width(0) / 2, 130, 180, 0.62, 0.62)
    sk.to(xs, F * 0.7, 180, -90, 0.6, 0.6)
    sk.line(xs, F * 0.3)
    sk.to(xs - 60, b * 0.6, -90, -124, 0.6, 0.5)
    hook = Stroke(sk, nib, start=term(P, "top"))
    base = k.rect(0, 0, w, b)
    cross = k.rect(w * 0.06, F * 0.44 - b / 2, w * 0.66, F * 0.44 + b / 2)
    return signs.fig_glyph(P, [cut(union([hook, base]), (0, 0), 0, (0, F)), cross], 0, w, (0.5, 0.4))


@glyph("¥")
def yen(P):
    k = Tk(P)
    ink, g = drawn(capitals.Y, P)
    f = fig_scale(P)
    w0 = capitals.W(P, "Y")
    sc = min(1.0, signs.tab(P) / w0) if (P.mono or P.sans) else 1.0
    ink = scaled(ink, f * sc, 0, 0, f)
    w = w0 * f * sc
    b = P.H * 1.05 + P.grow * 0.2
    bars = [k.hbar(w * 0.18, w * 0.82, P.fig * 0.36, b), k.hbar(w * 0.18, w * 0.82, P.fig * 0.2, b)]
    return signs.fig_glyph(P, [ink] + bars, 0, w, (0.2, 0.2))


@glyph("€")
def euro(P):
    k = Tk(P)
    q = P.heavier(0.94)
    ink, g = drawn(capitals.C_, q)
    f = fig_scale(P)
    w0 = capitals.W(P, "C")
    sc = min(1.0, (signs.tab(P) - 70) / w0) if (P.mono or P.sans) else 1.0
    ink = scaled(ink, f * sc, 70, 0, f)
    w = w0 * f * sc + 70
    b = P.H * 1.05 + P.grow * 0.2
    bars = [k.rect(0, P.fig * 0.58 - b / 2, w * 0.68, P.fig * 0.58 + b / 2),
            k.rect(0, P.fig * 0.4 - b / 2, w * 0.62, P.fig * 0.4 + b / 2)]
    return signs.fig_glyph(P, [ink] + bars, 0, w, (0.3, 0.4))


@glyph("¤")
def currency(P):
    k = Tk(P)
    r = 150 + P.grow * 0.3
    cx, cy = r + 70, P.axis
    nib = Nib(P.S * 0.66 + 8, P.H * 0.95, P.angle, P.press, -P.slant)
    ring = k.bowl(cx, cy, r, cy + r, cy - r, k=0.57, nib=nib)
    h = P.S * 0.56 + 8
    ticks = []
    for ang in (45, 135, 225, 315):
        d = complex(cos(radians(ang)), sin(radians(ang)))
        a, b = complex(cx, cy) + d * (r - 20), complex(cx, cy) + d * (r + 74)
        ticks.append(k.line((a.real, a.imag), (b.real, b.imag), h))
    return Glyph([ring] + ticks, 0, 2 * cx, (0.3, 0.3))


@glyph("§")
def section(P):
    nib = P.nib
    S = P.S * 0.94
    wt, wv = nib.width(3.14159), nib.width(-1.5708)
    w = 2 * S + P.c * 0.56 + 50
    if P.mono:
        w = letters.body(P) - 30
    top, bottom = P.cap + P.ov, -0.14 * P.cap
    cx, cy = w / 2, (top + bottom) / 2
    ry = (top - bottom) * 0.205
    sk = Skel(w - 16, top - 0.13 * (top - bottom))
    sk.to(cx + 4, top - wt / 2, 136, 180, 0.62, 0.62)
    sk.to(wv / 2 + 8, top - 0.2 * (top - bottom), 180, -90, 0.6, 0.62)
    sk.to(cx + 6, cy + ry - wt / 2, -90, -10, 0.56, 0.62)
    sk.to(w - wv / 2 - 6, cy, -10, -90, 0.62, 0.62)
    sk.to(cx, cy - ry + wt / 2, -90, 180, 0.62, 0.62)
    sk.to(wv / 2 + 14, cy - ry * 0.2, 180, 96, 0.62, 0.62)
    upper = Stroke(sk, nib, start=term(P, "top"), end=None).outline()
    if AFFINE is None:
        lower = upper.transform(-1, 0, 0, -1, 2 * cx, 2 * cy)
    else:
        s_, kk, p = AFFINE
        lower = upper.transform(1, 0, -kk, 1, kk * p, 0).transform(-1, 0, 0, -1, 2 * cx, 2 * cy).transform(1, 0, kk, 1, -kk * p, 0)
    return Glyph([upper, lower], 0, w, (0.6, 0.6))


@glyph("¶")
def paragraph(P):
    k = Tk(P)
    S = P.S * 0.9
    w = 470 + P.grow if not P.mono else 440
    x1, x2 = w * 0.56, w - S / 2
    bowl = ellipse((w * 0.32, P.cap * 0.7), w * 0.32, P.cap * 0.3)
    stems = [k.rect(x1 - S / 2, P.desc + 40, x1 + S / 2, P.cap), k.rect(x2 - S / 2, P.desc + 40, x2 + S / 2, P.cap)]
    top = k.rect(w * 0.3, P.cap - P.H * 1.2, w, P.cap)
    return Glyph([bowl, top] + stems, 0, w, (0.5, 1.0))


def oval_ring(cx, cy, rx, ry, side, top):
    """A small closed oval cut from two ellipses, safe where a pen sweep would fold."""
    return minus(ellipse((cx, cy), rx, ry), ellipse((cx, cy), rx - side, ry - top))


def mono_at(P):
    """A tall ring around a small single-storey a, kept open so it survives 12 px."""
    k = Tk(P)
    S = P.S
    t = S * 0.74 + 6
    nib = Nib(t, P.H * 0.86, P.angle, P.press, -P.slant)
    w = P.cell - 2 * (34 - P.grow * 0.08)
    cx, cy = w / 2, P.cap * 0.36
    Ry = P.cap * 0.6
    wl, wr, wt, wb = nib.width(-1.5708), nib.width(1.5708), nib.width(3.14159), nib.width(0)
    ry = P.xh * 0.34
    rx = w * 0.2
    bx = cx - 16
    inner = oval_ring(bx, cy, rx, ry, t * 0.9, max(P.H * 0.86, t * 0.62))
    xs = bx + rx - t * 0.42
    stem = k.rect(xs - t * 0.5, cy - ry + 20, xs + t * 0.5, cy + ry + 6)
    sk = Skel(xs, cy - ry + 70)
    sk.to(xs + 56, cy - ry + wb / 2, -90, 0, 0.6, 0.6)
    sk.to(w - wr / 2, cy + 40, 0, 90, 0.6, 0.62)
    sk.to(cx, cy + Ry - wt / 2, 90, 180, 0.6, 0.6)
    sk.to(wl / 2, cy, 180, -90, 0.58, 0.58)
    sk.to(cx + 10, cy - Ry + wb / 2, -90, 0, 0.58, 0.58)
    sk.to(w * 0.86, cy - Ry * 0.78, 0, 36, 0.6, 0.6)
    ring = Stroke(sk, nib, end=term(P, "bottom"))
    return Glyph([inner, stem, ring], 0, w, (0.5, 0.5))


@glyph("@")
def at(P):
    if P.mono:
        return mono_at(P)
    k = Tk(P)
    nib = P.nib
    S = P.S
    w = (860 if not P.mono else P.cell - 50) + P.grow * (1.4 if not P.mono else 0.1)
    cy = P.cap * 0.4
    R = w / 2
    cx = w / 2
    ink_o, go = drawn(letters.o, P)
    ow = go.right
    s = 0.86 if not P.mono else 0.74
    inner_x = cx - ow * s * 0.56
    base_y = cy - P.xh * s * 0.5
    inner = scaled(ink_o, s, inner_x, base_y, s)
    xs = inner_x + ow * s - S * 0.4
    stem = k.rect(xs - S * 0.45, base_y + 30, xs + S * 0.45, base_y + P.xh * s + 10)
    sk = Skel(xs, base_y + 60)
    sk.to(xs + 60, base_y - 4 + nib.width(0) / 2, -90, 0, 0.6, 0.6)
    sk.to(w - nib.width(1.57) / 2, cy + 30, 0, 90, 0.62, 0.62)
    sk.to(cx, cy + R * 0.98 - nib.width(0) / 2, 90, 180, 0.6, 0.6)
    sk.to(nib.width(-1.57) / 2, cy, 180, -90, 0.58, 0.58)
    sk.to(cx + 10, cy - R * 0.98 + nib.width(0) / 2, -90, 0, 0.58, 0.58)
    sk.to(w * 0.84, cy - R * 0.72, 0, 40, 0.6, 0.6)
    ring = Stroke(sk, nib, end=term(P, "bottom"))
    return Glyph([inner, stem, ring], 0, w, (0.5, 0.5))


@glyph("&")
def ampersand(P):
    """One continuous stroke: the tail, the lower bowl, the crossing, the upper loop, the leg."""
    nib = P.nib
    w = (660 if not P.mono else 520) + P.grow * (1.1 if not P.mono else 0.2)
    cap = P.cap
    wv = nib.width(-1.5708)
    wb = nib.width(0)
    sk = Skel(w * 0.82, cap * 0.44)
    sk.line(w * 0.72, cap * 0.24)
    sk.to(w * 0.36, -P.ov + wb / 2, 232, 180, 0.6, 0.6)
    sk.to(wv / 2, cap * 0.24, 180, 90, 0.6, 0.6)
    sk.to(w * 0.42, cap * 0.58, 90, 30, 0.6, 0.6)
    sk.to(w * 0.58, cap * 0.8, 30, 96, 0.6, 0.6)
    sk.to(w * 0.4, cap + P.ov - nib.width(0) / 2, 96, 180, 0.62, 0.62)
    sk.to(w * 0.18, cap * 0.8, 180, -90, 0.6, 0.6)
    sk.to(w * 0.38, cap * 0.5, -90, -48, 0.6, 0.5)
    sk.line(w * 0.9, -20)
    ink = Stroke(sk, nib, start=("cut", 0), end=("cut", 0, (0, 0)))
    ink = cut(ink.outline(), (0, 0), 0, (0, cap))
    return Glyph([ink], 0, w, (0.6, 0.2))


@glyph("#")
def numbersign(P):
    k = Tk(P)
    h = signs.math_h(P)
    w = (600 if not P.mono else P.cell - 60) + P.grow * 0.3
    top = P.fig
    parts = []
    for x in (w * 0.36, w * 0.66):
        parts.append(k.line((x - 44, 0), (x + 44, top), h, start=("cut", 0), end=("cut", 0)))
    for y in (top * 0.32, top * 0.66):
        parts.append(k.hbar(w * 0.06, w * 0.96, y, h))
    return Glyph(parts, 0, w, (0.3, 0.3))


def small_ring(P, cx, cy, rx, ry, thin=1.0):
    k = Tk(P)
    nib = Nib((P.S * 0.7 + 6) * thin, P.H * 0.95 if not P.serif else P.H * 1.1, P.angle, P.press, -P.slant)
    return k.bowl(cx, cy, rx, cy + ry, cy - ry, k=0.58, nib=nib)


@glyph("%")
def percent(P):
    k = Tk(P)
    w = (720 if not P.mono else P.cell - 40) + P.grow * (1.0 if not P.mono else 0.1)
    rx, ry = (122, 158) if not P.mono else (104, 150)
    F = P.fig
    if P.mono:
        side = min(P.S * 0.66, rx * 0.4)
        top = max(P.H * 0.86, side * 0.72)
        a = oval_ring(rx + 6, F - ry, rx, ry, side, top)
        b = oval_ring(w - rx - 6, ry, rx, ry, side, top)
    else:
        a = small_ring(P, rx + 6, F - ry, rx, ry)
        b = small_ring(P, w - rx - 6, ry, rx, ry)
    t = P.H * 1.25 + P.grow * 0.3 if P.serif else P.S * 0.8
    s = k.slab((w * 0.2, -10), (w * 0.8, F + 10), t)
    s = cut(cut(s, (0, F + 10), 0, (0, 0)), (0, -10), 0, (0, F))
    return Glyph([a, b, s], 0, w, (0.4, 0.4))


@glyph("‰")
def perthousand(P):
    k = Tk(P)
    if P.mono:
        w = P.cell - 24
        rx, ry = 80, 124
        rb = 70
        F = P.fig
        side = min(P.S * 0.6, rb * 0.4)
        top = max(P.H * 0.8, side * 0.7)
        a = oval_ring(rx + 4, F - ry, rx, ry, side, top)
        b = oval_ring(w - 3 * rb - 14, ry, rb, ry, side, top)
        c = oval_ring(w - rb - 2, ry, rb, ry, side, top)
        t = P.S * 0.62
        s = cut(cut(k.slab((w * 0.06, -10), (w * 0.5, F + 10), t), (0, F + 10), 0, (0, 0)), (0, -10), 0, (0, F))
        return Glyph([a, b, c, s], 0, w)
    g = percent(P)
    w = 720 + P.grow
    rx, ry = 122, 158
    c = small_ring(P, w + rx + 30, ry, rx, ry)
    return Glyph(g.parts + [c], 0, w + 2 * rx + 36, (0.4, 0.4))


def superior(P, fn, x=0.0, y=None, s=0.6, f=1.24):
    """A figure drawn heavier, then set small."""
    q = P.heavier(f)
    g = fn(q)
    parts = [p.outline() if isinstance(p, Stroke) else p for p in g.parts]
    ink = union(parts)
    y = P.cap - P.fig * s if y is None else y
    x0 = ink.bounds[0]
    ink = scaled(ink, s, x - x0 * s, y)
    return ink, (ink.bounds[2] - ink.bounds[0])


SUPS = {"¹": "1", "²": "2", "³": "3"}


def make_sup(ch):
    def fn(P):
        ink, w = superior(P, signs.GLYPHS[SUPS[ch]])
        return Glyph([ink], 0, w, (0.3, 0.3))
    return fn


for _c in SUPS:
    GLYPHS[_c] = make_sup(_c)


def fraction(num, den):
    def fn(P):
        k = Tk(P)
        s = 0.56 if not P.mono else 0.46
        f = 1.24 if not P.mono else 1.24 - P.grow * 0.005
        a, wa = superior(P, signs.GLYPHS[num], 0, P.cap - P.fig * s, s, f)
        x = wa + (30 if not P.mono else 0)
        t = P.H * 1.25 + P.grow * 0.3 if P.serif else P.S * 0.72
        bar = k.slab((x - 30, 0), (x + 200, P.cap), t)
        bar = cut(cut(bar, (0, P.cap), 0, (0, 0)), (0, 0), 0, (0, P.cap))
        b, wb = superior(P, signs.GLYPHS[den], x + 110, 0, s, f)
        return Glyph([a, bar, b], 0, x + 110 + wb, (0.3, 0.3))
    return fn


GLYPHS["¼"] = fraction("1", "4")
GLYPHS["½"] = fraction("1", "2")
GLYPHS["¾"] = fraction("3", "4")


def ordinal(ch):
    def fn(P):
        k = Tk(P)
        q = P.heavier(1.22)
        g = letters.GLYPHS[ch](q)
        parts = [p.outline() if isinstance(p, Stroke) else p for p in g.parts]
        ink = union(parts)
        s = 0.62
        x0 = ink.bounds[0]
        ink = scaled(ink, s, -x0 * s + 10, P.cap - P.xh * s)
        w = (ink.bounds[2] - ink.bounds[0]) + 20
        line = k.hbar(0, w, P.cap - P.xh * s - 70 - max(P.grow, 0) * 0.6, P.H * 1.1 + P.grow * 0.25)
        return Glyph([ink, line], 0, w, (0.4, 0.4))
    return fn


GLYPHS["ª"] = ordinal("a")
GLYPHS["º"] = ordinal("o")


def circled(fn, P):
    k = Tk(P)
    R = (360 if not P.mono else P.cell / 2 - 30) + P.grow * (1.0 if not P.mono else 0.0)
    cx, cy = R + 10, P.cap / 2
    nib = Nib(P.S * (0.64 if not P.mono else 0.56) + 6, P.H * 0.9, P.angle, P.press, -P.slant)
    ring = k.bowl(cx, cy, R, cy + R, cy - R, k=0.57, nib=nib)
    q = P.heavier(1.1)
    g = fn(q)
    parts = [p.outline() if isinstance(p, Stroke) else p for p in g.parts]
    ink = union(parts)
    s = 0.5 if not P.mono else 0.44
    x0, y0, x1, y1 = ink.bounds
    ink = scaled(ink, s, cx - (x0 + x1) / 2 * s, cy - P.cap / 2 * s)
    return [ring, ink], 2 * cx


@glyph("©")
def copyright(P):
    parts, w = circled(capitals.C_, P)
    return Glyph(parts, 0, w, (0.4, 0.4))


@glyph("®")
def registered(P):
    parts, w = circled(capitals.R, P)
    return Glyph(parts, 0, w, (0.4, 0.4))


@glyph("™")
def trademark(P):
    q = P.heavier(1.28)
    s = 0.5 if not P.mono else 0.44
    parts = []
    x = 0
    for fn in (capitals.T_, capitals.M):
        g = fn(q)
        ink = union([p.outline() if isinstance(p, Stroke) else p for p in g.parts])
        x0 = ink.bounds[0]
        parts.append(scaled(ink, s, x - x0 * s, P.cap - P.cap * s))
        x += (ink.bounds[2] - x0) * s + 30
    return Glyph(parts, 0, x - 30, (0.4, 0.4))
