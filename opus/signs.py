"""Figures, punctuation and signs for Opus Mono, Sans and Serif."""

from math import cos, pi, radians, sin

from kit import Glyph
from pen import C, Nib, Skel, Stroke, cut, ellipse, union
from strokes import Tk, term

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def rot180(path, cx, cy):
    return path.transform(-1, 0, 0, -1, 2 * cx, 2 * cy)


def scaled(path, s, dx=0.0, dy=0.0, sy=None):
    return path.transform(s, 0, 0, s if sy is None else sy, dx, dy)


def thin_nib(P, f=0.62, h=0.9):
    return Nib(P.S * f + 8, P.H * h, P.angle, P.press, -P.slant)


def tab(P):
    """The figure width: tabular in Sans and Mono, a base for proportional Serif figures."""
    if P.mono:
        return P.cell - 2 * (P.sb_mono * 0.9)
    return (540 if P.sans else 500) + P.grow * 0.6


def fig_glyph(P, parts, left, right, sb=(0.6, 0.6), anchor=None):
    """Sans figures share one advance; Serif ones keep their own fit."""
    if P.sans:
        adv = round(tab(P) + 2 * P.U * 0.62)
        return Glyph(parts, left, right, (0, 0), width=adv)
    return Glyph(parts, left, right, sb, anchor=anchor)


def fw(P, base):
    """Width of a figure body."""
    if P.mono:
        return tab(P) * base / 520
    if P.sans:
        return base * 0.98 + P.grow * 0.7
    return base * 0.94 + P.grow * 0.7


# ---------------------------------------------------------------- figures

@glyph("0")
def zero(P):
    k = Tk(P)
    F = P.fig
    w = fw(P, 470)
    parts = [k.bowl(w / 2, F / 2, w / 2, F + P.ov, -P.ov, k=0.6 if not P.serif else 0.58, nib=P.fignib)]
    if P.mono:
        r = 0.34 * P.S + 30
        parts.append(ellipse((w / 2, F / 2), r * 0.82, r * 1.08, rotate=-P.angle - 14))
    return fig_glyph(P, parts, 0, w, (0.66, 0.66))


@glyph("1")
def one(P):
    k = Tk(P)
    S = P.S * 1.04
    F = P.fig
    w = fw(P, 470)
    x = w * 0.56 if not P.serif else S / 2 + 100
    nib = P.fignib
    stem = k.stem(x, F + P.ov * 0.5, 0, S)
    sk = Skel(x - S * 0.1, F + P.ov * 0.5 - 4)
    sk.to(x - S / 2 - (150 if not P.serif else 120), F * 0.76, 210, 214, 0.6, 0.6)
    flag = Stroke(sk, nib, start=None, end=term(P, "bottom"), width=P.H * 1.15 + P.grow * 0.3 + (6 if P.mono else 0))
    ink = cut(union([stem, flag]), C(x + S / 2, F + P.ov * 0.5), 0, C(x, 0))
    parts = [ink]
    left, right = x - S / 2 - 150, x + S / 2
    if P.serif:
        parts.append(k.foot(x, S, L=k.serif_len() * 1.4, R=k.serif_len() * 1.4))
        right = x + S / 2 + k.serif_len() * 1.4
        left = min(left, x - S / 2 - k.serif_len() * 1.4)
    if P.mono:
        L = 150 + P.grow * 0.2
        parts.append(k.rect(x - S / 2 - L, 0, x + S / 2 + L, k.slab_h() * 1.05))
        left, right = 0, w
    if P.sans:
        left, right = 0, w
    return fig_glyph(P, parts, left, right, (0.9, 0.9))


@glyph("2")
def two(P):
    k = Tk(P)
    nib = P.fignib
    F = P.fig
    w = fw(P, 450)
    wt, wr = nib.width(0), nib.width(-1.5708)
    b = P.H * (1.1 if not P.serif else 1.3) + P.grow * 0.2
    sk = Skel(w * 0.06 + 8, F * 0.78)
    sk.to(w * 0.48, F + P.ov - wt / 2, 60, 0, 0.62, 0.62)
    sk.to(w - wr / 2 - 4, F * 0.7, 0, -90, 0.6, 0.6)
    sk.to(w * 0.1, b * 0.6, -90 - 40, -136, 0.55, 0.42)
    sk.line(w * 0.06, b * 0.2)
    st = Stroke(sk, nib, start=term(P, "hood"), mod=k.swell(start=0.5) if P.serif else None)
    base = k.rect(0, 0, w + 2, b)
    parts = [cut(union([st, base]), (0, 0), 0, (0, F))]
    if P.serif:
        parts.append(k.rect(w + 2 - (P.H * 1.25 + 6), 0, w + 2, b + 0.3 * P.S + 30))
    return fig_glyph(P, parts, 0, w + 2, (0.6, 0.6))


@glyph("3")
def three(P):
    k = Tk(P)
    nib = P.fignib
    F = P.fig
    w = fw(P, 440)
    wt, wr = nib.width(0), nib.width(-1.5708)
    ym = F * 0.55
    sk = Skel(w * 0.06 + 10, F * 0.8)
    sk.to(w * 0.48, F + P.ov - wt / 2, 58, 0, 0.62, 0.62)
    sk.to(w * 0.92 - wr / 2, F * 0.78, 0, -90, 0.62, 0.6)
    sk.to(w * 0.38, ym, -90, 184, 0.62, 0.5)
    top = Stroke(sk, nib, start=term(P, "hood"), end=("cut", 90), mod=k.swell(start=0.5) if P.serif else None)
    sk = Skel(w * 0.38, ym)
    sk.to(w - wr / 2, F * 0.28, 0, -90, 0.6, 0.6)
    sk.to(w * 0.46, -P.ov + nib.width(0) / 2, -90, 180, 0.62, 0.62)
    sk.to(w * 0.02, F * 0.17, 180, 154, 0.6, 0.6)
    low = Stroke(sk, nib, end=term(P, "tail"), mod=k.swell(end=0.4) if P.serif else None)
    return fig_glyph(P, [top, low], 0, w, (0.6, 0.66))


@glyph("4")
def four(P):
    k = Tk(P)
    S = P.S * 1.02
    F = P.fig
    w = fw(P, 490)
    b = P.H * (1.1 if not P.serif else 1.3) + P.grow * 0.2
    xs = w - S / 2 - w * 0.13
    yb = F * 0.27
    stem = k.stem(xs, F + P.ov * 0.3, 0, S)
    thin = P.H * 1.25 + P.grow * 0.3 if P.serif else S * 0.86
    diag = k.slab((xs + S / 2 - thin * 0.6, F + P.ov * 0.3), (thin * 0.5 + 6, yb), thin)
    diag = cut(diag, (0, yb), 0, (0, F))
    bar = k.rect(6, yb - b / 2, w, yb + b / 2)
    bar = k.rect(0, yb - b * 0.5, w, yb + b * 0.5)
    ink = cut(union([stem, diag, bar]), (0, F + P.ov * 0.3), 0, (0, 0))
    parts = [ink]
    if P.serif:
        parts.append(k.foot(xs, S, L=k.serif_len() * 1.1, R=k.serif_len() * 1.1))
    return fig_glyph(P, parts, 0, w, (0.4, 0.5))


@glyph("5")
def five(P):
    k = Tk(P)
    nib = P.fignib
    F = P.fig
    w = fw(P, 444)
    S = P.S * 1.02
    b = P.H * (1.1 if not P.serif else 1.3) + P.grow * 0.2
    wr = nib.width(-1.5708)
    xl = w * 0.1 + S * 0.4
    bar = k.rect(xl - S * 0.42, F - b, w * 0.92, F)
    post = k.slab((xl, F), (xl - 10, F * 0.54), S * 0.86)
    sk = Skel(xl - 6, F * 0.5)
    sk.to(w * 0.5, F * 0.63 - nib.width(0) / 2, 44, 0, 0.6, 0.62)
    sk.to(w - wr / 2, F * 0.32, 0, -90, 0.62, 0.62)
    sk.to(w * 0.44, -P.ov + nib.width(0) / 2, -90, 180, 0.62, 0.62)
    sk.to(w * 0.02, F * 0.16, 180, 154, 0.6, 0.6)
    bowl = Stroke(sk, nib, end=term(P, "tail"), mod=k.both(k.taper(start=0.3, length=80), k.swell(end=0.4) if P.serif else None))
    parts = [bar, post, bowl]
    if P.serif:
        parts.append(k.rect(w * 0.92 - (P.H * 1.25 + 6), F - b - 0.24 * P.S - 26, w * 0.92, F))
    return fig_glyph(P, parts, 0, w, (0.6, 0.6))


def six_parts(P, w, flip=False):
    k = Tk(P)
    nib = P.fignib
    F = P.fig

    def m(x, y):
        return (w - x, F - y) if flip else (x, y)

    def a(angle):
        return angle + 180 if flip else angle

    wl, wr = nib.width(-1.5708), nib.width(1.5708)
    sk = Skel(*m(w * 0.86, F * 0.92))
    sk.to(*m(w * 0.54, F + P.ov - nib.width(0) / 2), a(156), a(180), 0.62, 0.62)
    sk.to(*m(wl / 2, F * 0.46), a(180), a(-90), 0.58, 0.6)
    sk.to(*m(w * 0.52, -P.ov + nib.width(0) / 2), a(-90), a(0), 0.62, 0.62)
    sk.to(*m(w - wr / 2, F * 0.31), a(0), a(90), 0.62, 0.62)
    sk.to(*m(w * 0.52, F * 0.61 - nib.width(0) / 2), a(90), a(180), 0.62, 0.62)
    sk.to(*m(wl / 2 + 6, F * 0.32), a(180), a(-112), 0.6, 0.5)
    return Stroke(sk, nib, start=term(P, "top"), mod=k.both(k.taper(end=0.35, length=70), k.swell(start=0.4) if P.serif else None))


@glyph("6")
def six(P):
    w = fw(P, 460)
    return fig_glyph(P, [six_parts(P, w)], 0, w, (0.66, 0.6))


@glyph("9")
def nine(P):
    w = fw(P, 460)
    return fig_glyph(P, [six_parts(P, w, flip=True)], 0, w, (0.6, 0.66))


@glyph("7")
def seven(P):
    k = Tk(P)
    F = P.fig
    S = P.S
    w = fw(P, 444)
    b = P.H * (1.1 if not P.serif else 1.3) + P.grow * 0.2
    bar = k.rect(0, F - b, w, F)
    sk = Skel(w - S * 0.36, F - b * 0.5)
    sk.to(w * 0.3, 0, -108, -98, 0.62, 0.62)
    diag = Stroke(sk, P.fignib, start=None, end=("cut", 0), width=S * (0.98 if not P.serif else 1.0))
    ink = cut(cut(union([bar, diag]), (0, F), 0, (0, 0)), (0, 0), 0, (0, F))
    parts = [ink]
    if P.serif:
        parts.append(k.rect(0, F - b - 0.26 * P.S - 30, P.H * 1.25 + 6, F))
    return fig_glyph(P, parts, 0, w, (0.5, 0.4))


@glyph("8")
def eight(P):
    k = Tk(P)
    nib = P.fignib
    F = P.fig
    w = fw(P, 470)
    mid = F * 0.54
    hw = nib.width(0) * 0.5
    top = k.bowl(w / 2, (F + P.ov + mid - hw * 0.4) / 2, w * 0.43, F + P.ov, mid - hw * 0.4, k=0.6, nib=nib)
    low = k.bowl(w / 2, (mid + hw * 0.4 - P.ov) / 2, w / 2, mid + hw * 0.4, -P.ov, k=0.6, nib=nib)
    return fig_glyph(P, [top, low], 0, w, (0.64, 0.64))


# ---------------------------------------------------------------- points

def dot_r(P, scale=1.0):
    return Tk(P).dot_r(scale * (1.12 if P.mono else 1.0))


def point(P, x, y, scale=1.0):
    return Tk(P).dot(x, y, scale=scale * (1.12 if P.mono else 1.0))


def punct(P, parts, left, right, sb=(0.9, 0.9)):
    return Glyph(parts, left, right, sb)


@glyph(".")
def period(P):
    rx, ry = dot_r(P)
    return punct(P, [point(P, 0, ry + 2)], -rx, rx)


def comma_shape(P, x, y, scale=1.0):
    """A point with a tail that leaves at the pen angle."""
    rx, ry = dot_r(P, scale)
    head = point(P, x, y, scale)
    sk = Skel(x + rx * 0.4, y + ry * 0.1)
    sk.to(x + rx * 0.1, y - ry * 1.6, -86, -112, 0.6, 0.6)
    sk.to(x - rx * 0.9, y - ry * 3.3, -112, -136, 0.6, 0.6)
    base = rx * (1.3 if not P.serif else 1.42)
    tail = Stroke(sk, P.nib, width=lambda d, a0, a1: base * max(0.24, 1 - a0 / (rx * 4.4)), end=("cut", 90 + 40))
    return union([head, tail])


@glyph(",")
def comma(P):
    rx, ry = dot_r(P)
    return punct(P, [comma_shape(P, 0, ry + 2)], -rx, rx, (0.8, 0.9))


@glyph(":")
def colon(P):
    rx, ry = dot_r(P)
    return punct(P, [point(P, 0, ry + 2), point(P, 0, P.xh - ry)], -rx, rx)


@glyph(";")
def semicolon(P):
    rx, ry = dot_r(P)
    return punct(P, [comma_shape(P, 0, ry + 2), point(P, 0, P.xh - ry)], -rx, rx, (0.8, 0.9))


@glyph("…")
def ellipsis(P):
    rx, ry = dot_r(P)
    if P.mono:
        gap = (P.cell - 2 * rx - 80) / 2
        gap = min(gap, 190)
        return Glyph([point(P, i * gap, ry + 2) for i in range(3)], -rx, 2 * gap + rx)
    gap = rx * 2 + P.U * 1.3
    return Glyph([point(P, i * gap, ry + 2) for i in range(3)], -rx, 2 * gap + rx, (0.9, 0.9))


def tapered(P, x, top, bottom, w_top, w_bot):
    sk = Skel(x, top + 30)
    sk.line(x, bottom)
    L = top + 30 - bottom
    st = Stroke(sk, P.nib, width=lambda d, a0, a1: w_top + (w_bot - w_top) * min(1.0, a0 / L))
    return cut(st.outline(), (0, top), 0, (0, bottom - 100))


@glyph("!")
def exclam(P):
    rx, ry = dot_r(P)
    S = P.S
    stem = tapered(P, 0, P.cap, P.cap * 0.3, S * (1.04 if not P.serif else 1.1), S * (0.72 if not P.serif else 0.5))
    return punct(P, [stem, point(P, 0, ry + 2)], -max(rx, S * 0.55), max(rx, S * 0.55))


@glyph("¡")
def exclamdown(P):
    g = exclam(P)
    ink = union(g.parts)
    x0, y0, x1, y1 = ink.bounds
    ink = rot180(ink, 0, (P.xh + 4 + y0) / 2)
    return punct(P, [ink], g.left, g.right)


@glyph("?")
def question(P):
    k = Tk(P)
    nib = P.nib
    rx, ry = dot_r(P)
    w = (360 if not P.serif else 340) + P.grow * 0.8
    if P.mono:
        w = 400 + P.grow * 0.2
    xs = w * 0.46
    sk = Skel(w * 0.04, P.cap * 0.76)
    sk.to(w * 0.48, P.cap + P.ov - nib.width(0) / 2, 64, 0, 0.62, 0.62)
    sk.to(w - nib.width(-1.57) / 2, P.cap * 0.72, 0, -90, 0.62, 0.62)
    sk.to(xs, P.cap * 0.42, -90, -110, 0.6, 0.5)
    sk.line(xs - 4, P.cap * 0.29)
    st = Stroke(sk, nib, start=term(P, "hood"), end=("cut", 0),
                mod=k.both(k.taper(end=0.25, length=140), k.swell(start=0.5) if P.serif else None))
    return Glyph([st, point(P, xs - 4, ry + 2)], 0, w, (0.6, 0.66))


@glyph("¿")
def questiondown(P):
    g = question(P)
    ink = union(g.parts)
    x0, y0, x1, y1 = ink.bounds
    ink = rot180(ink, (g.left + g.right) / 2, (P.xh + 4 + y0) / 2)
    return Glyph([ink], g.left, g.right, (0.66, 0.6))


# ---------------------------------------------------------------- quotes

def quote_y(P):
    return P.cap - dot_r(P, 0.9)[1] - (0 if not P.serif else 6)


def turned(P, ink, x, y):
    return rot180(ink, x, y)


@glyph("’")
def quoteright(P):
    rx, ry = dot_r(P, 0.9)
    return punct(P, [comma_shape(P, 0, quote_y(P), 0.9)], -rx, rx, (0.7, 0.7))


@glyph("‘")
def quoteleft(P):
    rx, ry = dot_r(P, 0.9)
    y = quote_y(P)
    ink = rot180(comma_shape(P, 0, 0, 0.9), 0, 0).transform(1, 0, 0, 1, 0, y - ry * 2.3)
    return punct(P, [ink], -rx, rx, (0.7, 0.7))


@glyph("‚")
def quotesinglbase(P):
    rx, ry = dot_r(P, 0.9)
    return punct(P, [comma_shape(P, 0, ry + 2, 0.9)], -rx, rx, (0.7, 0.7))


def pair_gap(P):
    rx, _ = dot_r(P, 0.9)
    return 2 * rx + (P.U * 0.7 if not P.mono else 50)


@glyph("”")
def quotedblright(P):
    rx, ry = dot_r(P, 0.9)
    g = pair_gap(P)
    y = quote_y(P)
    return punct(P, [comma_shape(P, 0, y, 0.9), comma_shape(P, g, y, 0.9)], -rx, g + rx, (0.7, 0.7))


@glyph("“")
def quotedblleft(P):
    rx, ry = dot_r(P, 0.9)
    g = pair_gap(P)
    y = quote_y(P)
    one = rot180(comma_shape(P, 0, 0, 0.9), 0, 0).transform(1, 0, 0, 1, 0, y - ry * 2.3)
    return punct(P, [one, one.transform(1, 0, 0, 1, g, 0)], -rx, g + rx, (0.7, 0.7))


@glyph("„")
def quotedblbase(P):
    rx, ry = dot_r(P, 0.9)
    g = pair_gap(P)
    return punct(P, [comma_shape(P, 0, ry + 2, 0.9), comma_shape(P, g, ry + 2, 0.9)], -rx, g + rx, (0.7, 0.7))


def straight_mark(P, x, w):
    return tapered(P, x, P.cap + (0 if not P.serif else 6), P.cap * 0.66, w, w * (0.62 if not P.mono else 0.7))


@glyph("'")
def quotesingle(P):
    w = P.S * 0.92 + 12
    return punct(P, [straight_mark(P, 0, w)], -w / 2, w / 2)


@glyph('"')
def quotedbl(P):
    w = P.S * 0.92 + 12
    g = w + (P.U * 0.9 if not P.mono else 70)
    return punct(P, [straight_mark(P, 0, w), straight_mark(P, g, w)], -w / 2, g + w / 2)


def prime_ink(P, x):
    w = P.S * 0.9 + 6
    sk = Skel(x + 46, P.cap + 30)
    sk.line(x - 40, P.cap * 0.6)
    L = P.cap * 0.44
    st = Stroke(sk, P.nib, width=lambda d, a0, a1: w * (1 - 0.5 * min(1.0, a0 / L)))
    return cut(st.outline(), (0, P.cap), 0, (0, 0))


@glyph("′")
def prime(P):
    return punct(P, [prime_ink(P, 0)], -60, 60, (0.6, 0.6))


@glyph("″")
def primedbl(P):
    g = P.S * 0.9 + 80 if not P.mono else 150
    return punct(P, [prime_ink(P, 0), prime_ink(P, g)], -60, g + 60, (0.6, 0.6))


# ---------------------------------------------------------------- dashes and lines

def dash_y(P):
    return P.axis - (6 if P.serif else 0)


@glyph("-")
def hyphen(P):
    k = Tk(P)
    h = P.S * (0.66 if not P.serif else 0.6) + 10
    w = (230 if not P.serif else 220) + P.grow * 0.5
    if P.mono:
        w = 330 + P.grow * 0.2
    return Glyph([k.hbar(0, w, dash_y(P), h)], 0, w, (0.5, 0.5))


@glyph("–")
def endash(P):
    k = Tk(P)
    h = P.S * 0.58 + 10
    w = 500 if not P.mono else P.cell - 60
    return Glyph([k.hbar(0, w, dash_y(P), h)], 0, w, (0.12, 0.12))


@glyph("—")
def emdash(P):
    k = Tk(P)
    h = P.S * 0.58 + 10
    if P.mono:
        return Glyph([k.hbar(0, P.cell, dash_y(P), h)], 0, P.cell)
    w = 1000 - P.U * 0.3
    return Glyph([k.hbar(0, w, dash_y(P), h)], 0, w, (0.15, 0.15))


@glyph("−")
def minus(P):
    k = Tk(P)
    h = math_h(P)
    w = math_w(P)
    return Glyph([k.hbar(0, w, P.axis, h)], 0, w, (0.5, 0.5))


@glyph("_")
def underscore(P):
    k = Tk(P)
    h = P.S * 0.58 + 10
    w = 500 if not P.mono else P.cell
    y = P.desc * 0.5
    return Glyph([k.rect(0, y - h / 2, w, y + h / 2)], 0, w, (0, 0)) if not P.mono else Glyph([k.rect(0, y - h / 2, w, y + h / 2)], 0, w)


def bracket_span(P):
    if P.mono:
        return P.asc + 20, P.desc + 44
    return P.cap + (78 if not P.serif else 74), P.desc + (52 if not P.serif else 48)


def paren_ink(P):
    top, bot = bracket_span(P)
    w = (156 if not P.mono else 190) + P.grow * 0.5
    mid = (top + bot) / 2
    sk = Skel(w, top)
    sk.to(P.S * 0.48, mid, -116, -90, 0.6, 0.6)
    sk.to(w, bot, -90, -64, 0.6, 0.6)
    thick = P.S * (0.96 if not P.serif else 0.98)
    thin = P.H * (1.0 if not P.serif else 1.2) if P.serif else P.S * 0.8
    st = Stroke(sk, P.nib, start=("cut", 90 + 14), end=("cut", 90 - 14),
                width=lambda d, a0, a1: thin + (thick - thin) * sin(pi * min(1, a0 / (a0 + a1 + 1e-9))) ** 0.8)
    return st.outline(), w, mid


@glyph("(")
def parenleft(P):
    ink, w, mid = paren_ink(P)
    return Glyph([ink], 0, w, (0.9, 0.5))


@glyph(")")
def parenright(P):
    ink, w, mid = paren_ink(P)
    return Glyph([rot180(ink, w / 2, mid)], 0, w, (0.5, 0.9))


def bracket_ink(P):
    k = Tk(P)
    top, bot = bracket_span(P)
    S = P.S * 0.96
    w = (166 if not P.mono else 200) + P.grow * 0.5
    h = P.H * (1.08 if not P.serif else 1.3) + P.grow * 0.2
    return union([k.rect(0, bot, S, top), k.rect(0, top - h, w, top), k.rect(0, bot, w, bot + h)]), w, (top + bot) / 2


@glyph("[")
def bracketleft(P):
    ink, w, mid = bracket_ink(P)
    return Glyph([ink], 0, w, (1.0, 0.4))


@glyph("]")
def bracketright(P):
    ink, w, mid = bracket_ink(P)
    return Glyph([rot180(ink, w / 2, mid)], 0, w, (0.4, 1.0))


def brace_ink(P):
    """A brace drawn with the pen: thick in its arms, pinched where it points."""
    top, bot = bracket_span(P)
    mid = (top + bot) / 2
    w = (224 if not P.mono else 260) + P.grow * 0.6
    x = w * 0.5
    nib = P.nib
    sk = Skel(w, top - nib.width(0) * 0.45)
    sk.to(x, top - 150, 180, -90, 0.62, 0.6)
    sk.line(x, mid + 110)
    sk.to(0, mid, -90, 180, 0.62, 0.5)
    upper = Stroke(sk, nib, start=("cut", 90), end=("cut", 90), width=None)
    lower = rot180(upper.outline(), w / 2, mid).transform(-1, 0, 0, 1, w, 0)
    from pen import AFFINE
    if AFFINE is not None:
        s_, kk, p = AFFINE
        lower = upper.outline().transform(1, 0, -kk, 1, kk * p, 0).transform(1, 0, 0, -1, 0, 2 * mid).transform(1, 0, kk, 1, -kk * p, 0)
    else:
        lower = upper.outline().transform(1, 0, 0, -1, 0, 2 * mid)
    return union([upper, lower]), w, mid


@glyph("{")
def braceleft(P):
    ink, w, mid = brace_ink(P)
    return Glyph([ink], 0, w, (0.7, 0.5))


@glyph("}")
def braceright(P):
    ink, w, mid = brace_ink(P)
    return Glyph([rot180(ink, w / 2, mid)], 0, w, (0.5, 0.7))


@glyph("/")
def slash(P):
    k = Tk(P)
    top, bot = bracket_span(P)
    w = (330 if not P.mono else 400) + P.grow * 0.3
    t = P.S * (0.9 if not P.serif else 0.78) + 4
    ink = k.slab((t * 0.6, bot), (w - t * 0.6, top), t)
    return Glyph([cut(cut(ink, (0, top), 0, (0, bot)), (0, bot), 0, (0, top))], 0, w, (0.1, 0.1))


@glyph("\\")
def backslash(P):
    k = Tk(P)
    top, bot = bracket_span(P)
    w = (330 if not P.mono else 400) + P.grow * 0.3
    t = P.S * (0.9 if not P.serif else 0.78) + 4
    ink = k.slab((t * 0.6, top), (w - t * 0.6, bot), t)
    return Glyph([cut(cut(ink, (0, top), 0, (0, bot)), (0, bot), 0, (0, top))], 0, w, (0.1, 0.1))


@glyph("|")
def bar(P):
    k = Tk(P)
    top, bot = P.asc + 60, P.desc - 20
    S = P.S * 0.86
    return Glyph([k.rect(0, bot, S, top)], 0, S, (1.1, 1.1))


@glyph("¦")
def brokenbar(P):
    k = Tk(P)
    top, bot = P.asc + 60, P.desc - 20
    mid = (top + bot) / 2
    S = P.S * 0.86
    return Glyph([k.rect(0, bot, S, mid - 50), k.rect(0, mid + 50, S, top)], 0, S, (1.1, 1.1))


# ---------------------------------------------------------------- angles, stars, math

def guil_ink(P, x0, w, left=True):
    k = Tk(P)
    y = P.xh * 0.48
    hgt = P.xh * 0.3 + 10
    thick = P.S * 0.86
    thin = P.S * 0.66 if not P.serif else P.H * 1.3 + 4
    if left:
        a = k.line((x0 + w, y + hgt), (x0, y), thin, start=("cut", 0), end=None)
        b = k.line((x0, y), (x0 + w, y - hgt), thick, start=None, end=("cut", 0))
    else:
        a = k.line((x0, y + hgt), (x0 + w, y), thin, start=("cut", 0), end=None)
        b = k.line((x0 + w, y), (x0, y - hgt), thick, start=None, end=("cut", 0))
    ink = union([a, b])
    return cut(cut(ink, (0, y + hgt), 0, (0, y)), (0, y - hgt), 0, (0, y))


def guil(P, single, left):
    w = 180 + P.grow * 0.4
    gap = (w * 0.84 if not P.mono else w * 0.76) + max(P.grow, 0) * (0.9 if P.italic else 0.5)
    parts = [guil_ink(P, 0, w, left)]
    right = w
    if not single:
        parts.append(guil_ink(P, gap, w, left))
        right = gap + w
    return Glyph(parts, 0, right, (0.5, 0.5))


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


def petal(P, cx, cy, angle, length, w0, w1):
    d = complex(cos(radians(angle)), sin(radians(angle)))
    a = complex(cx, cy) + d * 10
    b = complex(cx, cy) + d * length
    sk = Skel(a.real, a.imag)
    sk.line(b.real, b.imag)
    return Stroke(sk, P.nib, width=lambda dd, a0, a1: w0 + (w1 - w0) * min(1.0, a0 / length), end="round")


@glyph("*")
def asterisk(P):
    cy = P.cap - 150 if not P.mono else P.axis + 120
    R = 150 + P.grow * 0.3
    w0, w1 = P.S * 0.34 + 6, P.S * 0.86 + 6
    parts = [petal(P, 0, cy, 90 + i * 72, R, w0, w1) for i in range(5)]
    return Glyph(parts, -R, R, (0.5, 0.5))


@glyph("†")
def dagger(P):
    k = Tk(P)
    S = P.S * 0.86
    top, bot = P.cap + 30, P.desc + 60
    bar_y = P.cap * 0.68
    w = 220 + P.grow * 0.4
    parts = [tapered(P, 0, top, bot, S * 1.05, S * 0.62), k.hbar(-w / 2, w / 2, bar_y, P.H * 1.1 + 6)]
    return Glyph(parts, -w / 2, w / 2, (0.5, 0.5))


@glyph("‡")
def daggerdbl(P):
    k = Tk(P)
    S = P.S * 0.86
    top, bot = P.cap + 30, P.desc + 60
    w = 220 + P.grow * 0.4
    parts = [k.rect(-S / 2, bot, S / 2, top), k.hbar(-w / 2, w / 2, P.cap * 0.7, P.H * 1.1 + 6),
             k.hbar(-w / 2, w / 2, P.cap * 0.1, P.H * 1.1 + 6)]
    return Glyph(parts, -w / 2, w / 2, (0.5, 0.5))


@glyph("•")
def bullet(P):
    r = 0.6 * P.S + 66
    return Glyph([ellipse((0, P.axis), r, r)], -r, r, (0.7, 0.7))


@glyph("·")
def periodcentered(P):
    rx, ry = dot_r(P)
    return punct(P, [point(P, 0, P.axis)], -rx, rx)


@glyph("°")
def degree(P):
    k = Tk(P)
    r = 116 + P.grow * 0.2
    nib = thin_nib(P, 0.6, 0.85)
    return Glyph([k.bowl(0, P.cap - r, r, P.cap, P.cap - 2 * r, k=0.57, nib=nib)], -r, r, (0.5, 0.5))


def math_w(P):
    return 480 if not P.mono else P.cell - 2 * 70


def math_h(P):
    return P.S * 0.64 + 12 if not P.serif else P.S * 0.5 + 16


@glyph("+")
def plus(P):
    k = Tk(P)
    w, h = math_w(P), math_h(P)
    return Glyph([k.hbar(0, w, P.axis, h), k.rect(w / 2 - h / 2, P.axis - w / 2, w / 2 + h / 2, P.axis + w / 2)],
                 0, w, (0.5, 0.5))


@glyph("=")
def equal(P):
    k = Tk(P)
    w, h = math_w(P), math_h(P)
    g = 0.17 * w + 20
    return Glyph([k.hbar(0, w, P.axis + g, h), k.hbar(0, w, P.axis - g, h)], 0, w, (0.5, 0.5))


@glyph("±")
def plusminus(P):
    k = Tk(P)
    w, h = math_w(P), math_h(P)
    cy = P.axis + 60
    half = w * 0.42
    return Glyph([k.hbar(0, w, cy, h), k.rect(w / 2 - h / 2, cy - half, w / 2 + h / 2, cy + half), k.hbar(0, w, cy - half - h * 0.5 - 50, h)],
                 0, w, (0.5, 0.5))


@glyph("×")
def multiply(P):
    k = Tk(P)
    w, h = math_w(P), math_h(P)
    r = w * 0.36
    cx, cy = w / 2, P.axis
    a = k.line((cx - r, cy - r), (cx + r, cy + r), h, start=("cut", -45), end=("cut", -45))
    b = k.line((cx - r, cy + r), (cx + r, cy - r), h, start=("cut", 45), end=("cut", 45))
    return Glyph([a, b], 0, w, (0.5, 0.5))


@glyph("÷")
def divide(P):
    k = Tk(P)
    w, h = math_w(P), math_h(P)
    r = 0.4 * P.S + 30
    g = 0.28 * w + 20
    return Glyph([k.hbar(0, w, P.axis, h), ellipse((w / 2, P.axis + g), r, r), ellipse((w / 2, P.axis - g), r, r)], 0, w, (0.5, 0.5))


def angle_ink(P, w, left):
    k = Tk(P)
    h = math_h(P)
    r = w * 0.46
    y = P.axis
    xa, xb = (w, 0) if left else (0, w)
    a = k.line((xa, y + r), (xb, y), h, start=("cut", 0), end=None)
    b = k.line((xb, y), (xa, y - r), h, start=None, end=("cut", 0))
    tip = ellipse((xb, y), h * 0.5, h * 0.5)
    ink = union([a, b, tip])
    return cut(cut(ink, (0, y + r), 0, (0, y)), (0, y - r), 0, (0, y))


@glyph("<")
def less(P):
    w = math_w(P)
    return Glyph([angle_ink(P, w, True)], 0, w, (0.5, 0.5))


@glyph(">")
def greater(P):
    w = math_w(P)
    return Glyph([angle_ink(P, w, False)], 0, w, (0.5, 0.5))


@glyph("¬")
def logicalnot(P):
    k = Tk(P)
    w, h = math_w(P), math_h(P)
    return Glyph([k.hbar(0, w, P.axis + 60, h), k.rect(w - h, P.axis - 110, w, P.axis + 60 + h / 2)], 0, w, (0.5, 0.5))


@glyph("~")
def asciitilde(P):
    w, h = math_w(P), math_h(P)
    a = 60 if not P.mono else 64
    y = P.axis
    sk = Skel(0, y - a * 0.6)
    sk.to(w * 0.27, y + a, 60, 0, 0.6, 0.6)
    sk.to(w * 0.73, y - a, 0, 0, 0.5, 0.5)
    sk.to(w, y + a * 0.6, 0, 60, 0.6, 0.6)
    return Glyph([Stroke(sk, P.nib, width=h * 1.04, start=("cut", 90), end=("cut", 90))], 0, w, (0.5, 0.5))


@glyph("^")
def asciicircum(P):
    k = Tk(P)
    w = math_w(P) * 0.9
    h = math_h(P)
    top = P.cap
    bot = P.cap * 0.5
    a = k.line((0, bot), (w / 2, top), h, start=("cut", 0), end=None)
    b = k.line((w / 2, top), (w, bot), h, start=None, end=("cut", 0))
    ink = union([a, b, ellipse((w / 2, top - h * 0.3), h * 0.55, h * 0.55)])
    return Glyph([cut(ink, (0, top), 0, (0, 0))], 0, w, (0.4, 0.4))


def arrow_ink(P, angle):
    k = Tk(P)
    w = 760 if not P.mono else P.cell - 50
    h = math_h(P)
    head = 210 if not P.mono else 190
    shaft = k.hbar(h * 0.4, w, 0, h)
    a = k.line((head * 0.86, head * 0.86), (0, 0), h, start=("cut", 0), end=None)
    b = k.line((0, 0), (head * 0.86, -head * 0.86), h, start=None, end=("cut", 0))
    tip = ellipse((h * 0.2, 0), h * 0.62, h * 0.62)
    ink = union([shaft, a, b, tip])
    ink = cut(cut(ink, (0, head * 0.86), 0, (0, 0)), (0, -head * 0.86), 0, (0, 0))
    ink = cut(ink, (0, 0), 90, (100, 0))
    t = radians(angle)
    c, s = cos(t), sin(t)
    ink = ink.transform(c, s, -s, c, 0, 0)
    x0, y0, x1, y1 = ink.bounds
    return ink.transform(1, 0, 0, 1, -x0, P.axis - (y0 + y1) / 2), x1 - x0


def arrow(P, angle):
    ink, w = arrow_ink(P, angle)
    return Glyph([ink], 0, w, (0.4, 0.4))


GLYPHS["←"] = lambda P: arrow(P, 0)
GLYPHS["→"] = lambda P: arrow(P, 180)
GLYPHS["↑"] = lambda P: arrow(P, -90)
GLYPHS["↓"] = lambda P: arrow(P, 90)
