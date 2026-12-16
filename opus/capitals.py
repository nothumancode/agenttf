"""Capitals for Opus Mono, Sans and Serif."""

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


# body widths at Regular (outer ink, before serifs), per voice
WIDTH = {
    "sans": dict(H=572, E=460, F=440, L=428, T=540, O=704, C=610, G=650, D=630, B=540, P=520, R=548, U=600,
                 V=614, W=880, A=640, X=590, Y=586, Z=540, N=610, M=736, K=566, J=380, S=510, Q=704),
    "serif": dict(H=560, E=470, F=448, L=440, T=540, O=690, C=596, G=650, D=630, B=530, P=510, R=548, U=590,
                  V=604, W=870, A=626, X=580, Y=580, Z=530, N=600, M=716, K=560, J=380, S=494, Q=690),
    "mono": dict(H=452, E=420, F=414, L=414, T=480, O=470, C=456, G=466, D=456, B=446, P=444, R=460, U=452,
                 V=510, W=548, A=520, X=496, Y=512, Z=448, N=452, M=520, K=476, J=410, S=452, Q=470),
}


def W(P, ch, grow=0.9):
    w = WIDTH[P.kind][ch]
    if P.mono:
        return w + P.grow * 0.15
    return w + P.grow * grow


def bar_h(P):
    return P.H * (1.06 if not P.serif else 1.22) + P.grow * (0.1 if P.serif else 0.0)


def cut_box(ink, top, bottom):
    return cut(cut(ink, (0, top), 0, (0, bottom)), (0, bottom), 0, (0, top))


def sl(k, cap=True):
    """Serif length for capitals."""
    return k.serif_len(cap)


def stem_serifs(k, x, top=None, bottom=0.0, head=True, foot=True, L=None, R=None, w=None):
    """A capital stem; in the Serif voice it stands on a foot and carries a head serif."""
    P = k.P
    top = P.cap if top is None else top
    w = w or P.SC
    parts = [k.stem(x, top, bottom, w)]
    if P.serif:
        if foot:
            parts.append(k.foot(x, w, cap=True, y=bottom, L=L, R=R))
        if head:
            parts.append(k.foot(x, w, cap=True, y=top, top=True, L=L, R=R))
    return parts


def arm_spur(k, x, y, down=True, size=1.0):
    """The vertical serif at the end of a capital arm (Serif voice)."""
    P = k.P
    h = (0.34 * P.SC + 44) * size
    t = P.H * 1.25 + 4
    if down:
        return shape_spur(k, x, y, -h, t)
    return shape_spur(k, x, y, h, t)


def shape_spur(k, x, y, h, t, flip=False):
    """A vertical serif of height h (negative hangs down) whose outer face stands at x."""
    from pen import shape
    s = 1 if h > 0 else -1
    f = -1 if flip else 1
    return shape([(x, y - s * 2), (x, y + h), (x - f * t * 0.85, y + h * 0.82),
                  ("c", (x - f * t * 1.1, y + h * 0.45), (x - f * t * 2.2, y + s * 4), (x - f * t * 3.4, y + s * 1)),
                  (x - f * t * 3.4, y - s * 2)])


def arm(k, x0, x1, y, h, hang="down"):
    """A horizontal arm: hanging below y, standing above y, or centred on y."""
    if hang == "down":
        return k.rect(x0, y - h, x1, y)
    if hang == "up":
        return k.rect(x0, y, x1, y + h)
    return k.rect(x0, y - h / 2, x1, y + h / 2)


@glyph("H")
def H(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "H")
    x0, x1 = SC / 2, w - SC / 2
    parts = stem_serifs(k, x0) + stem_serifs(k, x1)
    parts.append(arm(k, x0, x1, P.cap * (0.5 if not P.serif else 0.52), bar_h(P), "mid"))
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + L, (1.0, 1.0))


@glyph("I")
def I(P):
    k = Tk(P)
    SC = P.SC
    if P.mono:
        w = 0.5 * P.cell - 10 + P.grow * 0.3
        h = bar_h(P)
        parts = [k.stem(0, P.cap, 0, SC), k.rect(-w / 2, P.cap - h, w / 2, P.cap), k.rect(-w / 2, 0, w / 2, h)]
        return Glyph(parts, -w / 2, w / 2)
    parts = stem_serifs(k, SC / 2)
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, SC + L, (1.0, 1.0))


@glyph("E")
def E(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "E")
    h = bar_h(P)
    x0 = SC / 2
    parts = stem_serifs(k, x0, R=0) if P.serif else [k.stem(x0, P.cap, 0, SC)]
    parts += [arm(k, x0, w, P.cap, h), arm(k, x0, w * 0.9, P.cap * 0.52, h * 0.98, "mid"), arm(k, x0, w + (8 if P.serif else 6), 0, h, "up")]
    if P.serif:
        parts += [shape_spur(k, w, P.cap - h, -(0.3 * SC + 40), P.H * 1.1 + 4),
                  shape_spur(k, w + 8, h, 0.34 * SC + 48, P.H * 1.1 + 4),
                  shape_spur(k, w * 0.9, P.cap * 0.52 - h / 2, -36, P.H * 0.9),
                  shape_spur(k, w * 0.9, P.cap * 0.52 + h / 2, 36, P.H * 0.9)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + 8, (1.0, 0.36))


@glyph("F")
def F(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "F")
    h = bar_h(P)
    x0 = SC / 2
    parts = stem_serifs(k, x0, R=None) if P.serif else [k.stem(x0, P.cap, 0, SC)]
    if P.serif:
        parts = [k.stem(x0, P.cap, 0, SC), k.foot(x0, SC, cap=True, R=sl(k) * 1.2), k.foot(x0, SC, cap=True, y=P.cap, top=True, R=0)]
    parts += [arm(k, x0, w, P.cap, h), arm(k, x0, w * 0.88, P.cap * 0.5, h * 0.98, "mid")]
    if P.serif:
        parts += [shape_spur(k, w, P.cap - h, -(0.3 * SC + 40), P.H * 1.1 + 4),
                  shape_spur(k, w * 0.88, P.cap * 0.5 - h / 2, -36, P.H * 0.9),
                  shape_spur(k, w * 0.88, P.cap * 0.5 + h / 2, 36, P.H * 0.9)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w, (1.0, 0.26))


@glyph("L")
def L_(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "L")
    h = bar_h(P)
    x0 = SC / 2
    parts = [k.stem(x0, P.cap, 0, SC), arm(k, x0, w, 0, h, "up")]
    if P.serif:
        parts += [k.foot(x0, SC, cap=True, y=P.cap, top=True), k.foot(x0, SC, cap=True, R=0),
                  shape_spur(k, w, h, 0.36 * SC + 52, P.H * 1.1 + 4)]
    if P.mono:
        parts = [k.stem(x0, P.cap, 0, SC), arm(k, x0, w, 0, h, "up")]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w, (1.0, 0.2))


@glyph("T")
def T_(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "T")
    h = bar_h(P)
    x = w / 2
    parts = [k.stem(x, P.cap, 0, SC), arm(k, 0, w, P.cap, h)]
    if P.serif:
        parts += [k.foot(x, SC, cap=True),
                  shape_spur(k, w, P.cap - h, -(0.3 * SC + 46), P.H * 1.1 + 4),
                  shape_spur(k, 0, P.cap - h, -(0.3 * SC + 46), P.H * 1.1 + 4, flip=True)]
    return Glyph(parts, 0, w, (0.3, 0.3), anchor=x)


def mirror_x(path, cx):
    from pen import AFFINE
    if AFFINE is None:
        return path.transform(-1, 0, 0, 1, 2 * cx, 0)
    s, kk, p = AFFINE
    # undo the slant, mirror, slant again
    return path.transform(1, 0, -kk, 1, kk * p, 0).transform(-1, 0, 0, 1, 2 * cx, 0).transform(1, 0, kk, 1, -kk * p, 0)


def round_box(k, w, top=None, bottom=None, nib=None):
    P = k.P
    top = P.cap + P.ov if top is None else top
    bottom = -P.ov if bottom is None else bottom
    return k.bowl(w / 2, (top + bottom) / 2, w / 2, top, bottom, k=0.6 if not P.serif else 0.57, nib=nib or P.capnib)


@glyph("O")
def O(P):
    k = Tk(P)
    w = W(P, "O")
    return Glyph([round_box(k, w)], 0, w, (0.74, 0.74))


@glyph("Q")
def Q(P):
    k = Tk(P)
    w = W(P, "Q")
    o = round_box(k, w)
    if P.mono:
        sk = Skel(w * 0.5, P.cap * 0.08)
        sk.to(w * 0.74, -P.cap * 0.2, -64, -40, 0.6, 0.6)
    else:
        sk = Skel(w * 0.52, P.cap * 0.14)
        sk.to(w * 0.97, -P.cap * 0.17, -44, -18, 0.6, 0.6)
    tail = Stroke(sk, P.capnib, start=None, end=term(P, "top"), width=P.SC * 0.92,
                  mod=k.taper(end=0.2, length=120))
    return Glyph([o, tail], 0, w, (0.74, 0.5 if not P.mono else 0.74))


@glyph("C")
def C_(P):
    k = Tk(P)
    nib = P.capnib
    w = W(P, "C")
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    cx = w / 2 + 12
    sk = Skel(w - (4 if P.serif else 8), P.cap * (0.76 if not P.serif else 0.74))
    sk.to(cx, P.cap + P.ov - wt / 2, 118 if not P.serif else 112, 180, 0.62, 0.62)
    sk.to(wl / 2, P.cap * 0.5, 180, -90, 0.6, 0.6)
    sk.to(cx + 6, -P.ov + wb / 2, -90, 0, 0.62, 0.62)
    sk.to(w - (4 if P.serif else 10), P.cap * (0.2 if not P.serif else 0.2), 0, 40 if not P.serif else 46, 0.56, 0.56)
    start = term(P, "top")
    end = term(P, "bottom")
    st = Stroke(sk, nib, start=start, end=end)
    parts = [st]
    if P.serif:
        parts.append(k.rect(w - (P.H * 1.3 + 4) - 4, P.cap * 0.62, w - 4, P.cap + P.ov * 0.4))
    return Glyph(parts, 0, w, (0.74, 0.42))


@glyph("G")
def G(P):
    k = Tk(P)
    nib = P.capnib
    SC = P.SC
    w = W(P, "G")
    wt, wl, wb = nib.width(3.14159), nib.width(-1.5708), nib.width(0)
    cx = w / 2 + 8
    sk = Skel(w - (4 if P.serif else 10), P.cap * (0.76 if not P.serif else 0.74))
    sk.to(cx, P.cap + P.ov - wt / 2, 118 if not P.serif else 112, 180, 0.62, 0.62)
    sk.to(wl / 2, P.cap * 0.5, 180, -90, 0.6, 0.6)
    sk.to(cx + 10, -P.ov + wb / 2, -90, 0, 0.62, 0.62)
    xs = w - SC / 2 - (2 if not P.mono else 4)
    sk.to(xs, P.cap * 0.14, 0, 70, 0.55, 0.5)
    sk.line(xs, P.cap * 0.42)
    st = Stroke(sk, nib, start=term(P, "top"), end=("cut", 0), width=None)
    h = bar_h(P)
    bar = k.rect(w * (0.52 if not P.mono else 0.48), P.cap * 0.42 - h, xs + SC / 2, P.cap * 0.42)
    parts = [st, bar]
    if P.serif:
        parts.append(k.rect(w - (P.H * 1.3 + 4) - 4, P.cap * 0.62, w - 4, P.cap + P.ov * 0.4))
        parts.append(k.rect(xs + SC / 2 - 2, P.cap * 0.42 - h, xs + SC / 2 + 22, P.cap * 0.42))
    return Glyph(parts, 0, w, (0.74, 0.9))


@glyph("D")
def D(P):
    k = Tk(P)
    nib = P.capnib
    SC = P.SC
    w = W(P, "D")
    x0 = SC / 2
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    xb = w * 0.46
    sk = Skel(x0, P.cap - wt / 2)
    sk.line(xb, P.cap - wt / 2)
    sk.to(w - wr / 2, P.cap * 0.5, 0, -90, 0.6, 0.6)
    sk.to(xb, wb / 2, -90, 180, 0.6, 0.6)
    sk.line(x0, wb / 2)
    st = Stroke(sk, nib, width=None)
    parts = [st] + (stem_serifs(k, x0, R=0) if P.serif else [k.stem(x0, P.cap, 0, SC)])
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w, (1.0, 0.74))


def lobe(k, x0, xr, top, bottom, xb=None):
    """A capital bowl leaving the stem at top and returning at bottom (B, P, R)."""
    P = k.P
    nib = P.capnib
    wt, wr, wb = nib.width(0), nib.width(-1.5708), nib.width(3.14159)
    xb = xb if xb is not None else xr - (top - bottom) * 0.5
    sk = Skel(x0, top - wt / 2)
    sk.line(xb, top - wt / 2)
    sk.to(xr - wr / 2, (top + bottom) / 2, 0, -90, 0.58, 0.6)
    sk.to(xb, bottom + wb / 2, -90, 180, 0.6, 0.58)
    sk.line(x0, bottom + wb / 2)
    return Stroke(sk, nib)


@glyph("B")
def B(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "B")
    x0 = SC / 2
    mid = P.cap * 0.54
    hb = bar_h(P) * 0.94
    upper = lobe(k, x0, w * 0.9, P.cap, mid - hb / 2)
    lower = lobe(k, x0, w, mid + hb / 2, 0)
    parts = [upper, lower] + (stem_serifs(k, x0, R=0) if P.serif else [k.stem(x0, P.cap, 0, SC)])
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w, (1.0, 0.66))


@glyph("P")
def P_(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "P")
    x0 = SC / 2
    bottom = P.cap * 0.44
    parts = [lobe(k, x0, w, P.cap, bottom)]
    if P.serif:
        parts += [k.stem(x0, P.cap, 0, SC), k.foot(x0, SC, cap=True, R=sl(k) * 1.15), k.foot(x0, SC, cap=True, y=P.cap, top=True, R=0)]
    else:
        parts.append(k.stem(x0, P.cap, 0, SC))
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w, (1.0, 0.66))


@glyph("R")
def R(P):
    k = Tk(P)
    SC = P.SC
    w = W(P, "R")
    x0 = SC / 2
    bottom = P.cap * 0.46
    bw = w * 0.92
    parts = [lobe(k, x0, bw, P.cap, bottom)]
    thick = SC * 1.0
    leg = k.slab((bw * 0.5, bottom + 10), (w - thick * 0.5, 0), thick)
    parts.append(cut_box(leg, bottom + 40, 0))
    if P.serif:
        parts += [k.stem(x0, P.cap, 0, SC), k.foot(x0, SC, cap=True), k.foot(x0, SC, cap=True, y=P.cap, top=True, R=0),
                  k.foot(w - thick * 0.45, thick * 0.9, cap=True, L=sl(k) * 0.4, R=sl(k) * 0.7)]
    else:
        parts.append(k.stem(x0, P.cap, 0, SC))
    L = sl(k) if P.serif else 0
    R_ = sl(k) * 0.7 if P.serif else 0
    return Glyph(parts, -L, w + R_, (1.0, 0.24))


@glyph("U")
def U(P):
    k = Tk(P)
    nib = P.capnib
    SC = P.SC
    w = W(P, "U")
    x0, x1 = SC / 2, w - SC * 0.44
    wb = nib.width(0)
    sk = Skel(x0, P.cap)
    sk.line(x0, P.cap * 0.36)
    sk.to(w * 0.5, -P.ov + wb / 2, -90, 0, 0.62, 0.62)
    sk.to(x1, P.cap * 0.36, 0, 90, 0.62, 0.62)
    sk.line(x1, P.cap)
    st = Stroke(sk, nib, start=("cut", 0), end=("cut", 0), width=None)
    parts = [st]
    if P.serif:
        parts += [k.foot(x0, SC, cap=True, y=P.cap, top=True), k.foot(x1, SC * 0.8, cap=True, y=P.cap, top=True)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + L, (0.92, 0.92))


def vee_cap(k, w, thick, thin, top, bottom, apex=None, flat=12):
    apex = w / 2 if apex is None else apex
    a = k.slab((thick * 0.5, top), (apex - flat / 2 + thick * 0.08, bottom), thick)
    b = k.slab((w - thin * 0.5, top), (apex + flat / 2 - thin * 0.08, bottom), thin)
    return cut_box(union([a, b]), top, bottom)


def thin_of(P, f=0.84):
    return P.SC * f if not P.serif else P.H * 1.4 + P.grow * 0.3


@glyph("V")
def V(P):
    k = Tk(P)
    w = W(P, "V")
    thick, thin = P.SC * 1.02, thin_of(P)
    parts = [vee_cap(k, w, thick, thin, P.cap, -P.ov * 0.4)]
    if P.serif:
        L = sl(k)
        parts += [k.foot(thick / 2, thick, cap=True, y=P.cap, top=True, L=L, R=L * 0.6),
                  k.foot(w - thin / 2, thin, cap=True, y=P.cap, top=True, L=L * 0.6, R=L)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + L, (0.1, 0.1))


@glyph("W")
def W_(P):
    k = Tk(P)
    w = W(P, "W")
    if P.mono:
        thick, thin = P.SC * 0.82, P.SC * 0.7
    else:
        thick, thin = P.SC * 0.98, thin_of(P, 0.8)
    half = w * 0.56
    a = vee_cap(k, half, thick, thin, P.cap, -P.ov * 0.4)
    b = vee_cap(k, half, thick, thin, P.cap, -P.ov * 0.4)
    b = b.transform(1, 0, 0, 1, w - half, 0)
    parts = [a, b]
    if P.serif:
        L = sl(k) * 0.9
        parts += [k.foot(thick / 2, thick, cap=True, y=P.cap, top=True, L=L, R=L * 0.5),
                  k.foot(w - thin / 2, thin, cap=True, y=P.cap, top=True, L=L * 0.5, R=L)]
    L = sl(k) * 0.9 if P.serif else 0
    return Glyph(parts, -L, w + L, (0.08, 0.08))


@glyph("A")
def A(P):
    k = Tk(P)
    w = W(P, "A")
    thick, thin = P.SC * 1.02, thin_of(P)
    flat = 16 if not P.serif else 8
    apex = w / 2
    a = k.slab((apex - flat / 2 + thin * 0.08, P.cap + P.ov * 0.4), (thin * 0.5, 0), thin)
    b = k.slab((apex + flat / 2 - thick * 0.08, P.cap + P.ov * 0.4), (w - thick * 0.5, 0), thick)
    ink = cut_box(union([a, b]), P.cap + P.ov * 0.4, 0)
    h = bar_h(P)
    yb = P.cap * (0.28 if not P.serif else 0.3)
    bar = k.rect(w * 0.2, yb, w * 0.8, yb + h * 0.96)
    parts = [ink, cut_inside(k, bar, w, apex, P.cap, thin, thick)]
    if P.serif:
        L = sl(k)
        parts += [k.foot(thin / 2, thin, cap=True, L=L, R=L * 0.6), k.foot(w - thick / 2, thick, cap=True, L=L * 0.6, R=L)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + L, (0.1, 0.1))


def cut_inside(k, bar, w, apex, top, thin, thick):
    """Trim a crossbar to the inside of the two diagonals."""
    import pathops as po
    tri = __import__("pen").polygon([C(apex, top + 40), C(-40, -40 - top * 0.06), C(w + 40, -40 - top * 0.06)])
    return po.op(bar, tri, po.PathOp.INTERSECTION)


@glyph("X")
def X(P):
    k = Tk(P)
    w = W(P, "X")
    thick, thin = P.SC * 1.0, thin_of(P, 0.84)
    a = k.slab((thick * 0.5 + 4, P.cap), (w - thick * 0.5 - 4, 0), thick)
    b = k.slab((w - thin * 0.5 - 10, P.cap), (thin * 0.5 + 10, 0), thin)
    parts = [cut_box(union([a, b]), P.cap, 0)]
    if P.serif:
        L = sl(k) * 0.9
        parts += [k.foot(thick * 0.5 + 4, thick, cap=True, y=P.cap, top=True, L=L, R=L * 0.5),
                  k.foot(w - thin * 0.5 - 10, thin, cap=True, y=P.cap, top=True, L=L * 0.5, R=L),
                  k.foot(thin * 0.5 + 10, thin, cap=True, L=L, R=L * 0.5),
                  k.foot(w - thick * 0.5 - 4, thick, cap=True, L=L * 0.5, R=L)]
    L = sl(k) * 0.9 if P.serif else 0
    return Glyph(parts, -L, w + L, (0.14, 0.14))


@glyph("Y")
def Y(P):
    k = Tk(P)
    w = W(P, "Y")
    SC = P.SC
    thick, thin = SC * 1.02, thin_of(P, 0.84)
    x = w / 2
    yj = P.cap * 0.42
    a = k.slab((thick * 0.5, P.cap), (x + thick * 0.02, yj), thick)
    b = k.slab((w - thin * 0.5, P.cap), (x - thin * 0.1, yj - 30), thin)
    arms = cut_box(union([a, b]), P.cap, yj - 120)
    parts = [arms, k.stem(x, yj + 40, 0, SC)]
    if P.serif:
        L = sl(k)
        parts += [k.foot(thick / 2, thick, cap=True, y=P.cap, top=True, L=L, R=L * 0.6),
                  k.foot(w - thin / 2, thin, cap=True, y=P.cap, top=True, L=L * 0.6, R=L),
                  k.foot(x, SC, cap=True)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + L, (0.1, 0.1), anchor=x)


@glyph("Z")
def Z(P):
    k = Tk(P)
    w = W(P, "Z")
    h = bar_h(P)
    d = P.SC * 1.0
    parts = [k.rect(14, P.cap - h, w - 8, P.cap), k.rect(0, 0, w, h)]
    diag = cut_box(k.slab((w - d * 0.5 - 8, P.cap - h * 0.5), (d * 0.5, h * 0.5), d), P.cap, 0)
    diag = cut(cut(diag, (0, 0), 90, (100, 0)), (w, 0), 90, (w - 100, 0))
    parts.append(diag)
    if P.serif:
        parts += [shape_spur(k, 14, P.cap - h, -(0.3 * P.SC + 40), P.H * 1.1 + 4, flip=True),
                  shape_spur(k, w, h, 0.34 * P.SC + 48, P.H * 1.1 + 4)]
    return Glyph(parts, 0, w, (0.4, 0.4))


def mirror_tk(k):
    return k


@glyph("N")
def N(P):
    k = Tk(P)
    w = W(P, "N")
    SC = P.SC
    st = SC * (0.86 if not P.serif else 0.5) if not P.mono else SC * 0.86
    if P.serif:
        st = P.H * 1.4 + P.grow * 0.3
    x0, x1 = st / 2, w - st / 2
    diag = SC * 1.04
    d = k.slab((x0 - st / 2 + diag * 0.5, P.cap), (x1 + st / 2 - diag * 0.5, 0), diag)
    parts = [k.stem(x0, P.cap, 0, st), k.stem(x1, P.cap, 0, st), cut_box(d, P.cap, 0)]
    if P.serif:
        L = sl(k)
        parts += [k.foot(x0, st, cap=True, L=L, R=L), k.foot(x0, st, cap=True, y=P.cap, top=True, L=L, R=0),
                  k.foot(x1, st, cap=True, y=P.cap, top=True, L=L, R=L)]
        parts[1] = k.stem(x1, P.cap, -P.ov * 0.5, st)
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + L, (0.94, 0.94))


@glyph("M")
def M(P):
    k = Tk(P)
    w = W(P, "M")
    SC = P.SC
    st = SC * 0.86 if not P.serif else P.H * 1.4 + P.grow * 0.3
    if P.mono:
        st = SC * 0.8
    x0, x1 = st / 2, w - st / 2
    apex = w / 2
    thick = SC * (1.0 if not P.mono else 0.86)
    thin = SC * 0.8 if not P.serif else st
    a = k.slab((x0 - st / 2 + thick * 0.5, P.cap), (apex - 4 + thick * 0.05, 0), thick)
    b = k.slab((x1 + st / 2 - thin * 0.5, P.cap), (apex + 4 - thin * 0.05, 0), thin)
    ink = cut_box(union([a, b]), P.cap, 0)
    parts = [k.stem(x0, P.cap, 0, st), k.stem(x1, P.cap, 0, st), ink]
    if P.serif:
        L = sl(k)
        parts += [k.foot(x0, st, cap=True, L=L, R=L), k.foot(x1, st, cap=True, L=L, R=L),
                  k.foot(x0, st, cap=True, y=P.cap, top=True, L=L, R=0),
                  k.foot(x1, st, cap=True, y=P.cap, top=True, L=0, R=L)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + L, (0.94, 0.94))


@glyph("K")
def K(P):
    k = Tk(P)
    w = W(P, "K")
    SC = P.SC
    x0 = SC / 2
    thin, thick = thin_of(P, 0.86), SC * 1.02
    yj = P.cap * 0.36
    arm_ = k.slab((w - thin * 0.5 - 14, P.cap), (x0 + SC * 0.3, yj - 30), thin)
    leg = k.slab((x0 + SC * 0.2, yj + 70), (w - thick * 0.5, 0), thick)
    arms = cut(cut_box(union([arm_, leg]), P.cap, 0), (x0, 0), 90, (x0 + 100, 0))
    parts = [arms] + (stem_serifs(k, x0) if P.serif else [k.stem(x0, P.cap, 0, SC)])
    if P.serif:
        L = sl(k)
        parts += [k.foot(w - thin * 0.5 - 14, thin, cap=True, y=P.cap, top=True, L=L * 0.6, R=L * 0.8),
                  k.foot(w - thick * 0.5, thick * 0.9, cap=True, L=L * 0.4, R=L * 0.7)]
    L = sl(k) if P.serif else 0
    return Glyph(parts, -L, w + (sl(k) * 0.7 if P.serif else 0), (1.0, 0.12))


@glyph("J")
def J(P):
    k = Tk(P)
    nib = P.capnib
    SC = P.SC
    w = W(P, "J")
    x = w - SC / 2
    wb = nib.width(0)
    sk = Skel(x, P.cap)
    sk.line(x, P.cap * 0.3)
    sk.to(w * 0.46, -P.ov + wb / 2, -90, 180, 0.62, 0.62)
    sk.to(w * 0.02, P.cap * 0.16, 180, 130, 0.6, 0.6)
    st = Stroke(sk, nib, start=("cut", 0), end=term(P, "tail"), mod=k.swell(end=0.4) if P.serif else None)
    parts = [st]
    if P.serif:
        L = sl(k)
        parts.append(k.foot(x, SC, cap=True, y=P.cap, top=True, L=L, R=L))
    if P.mono:
        h = bar_h(P)
        parts.append(k.rect(x - SC / 2 - 150, P.cap - h, x + SC / 2, P.cap))
    return Glyph(parts, 0, w + (sl(k) if P.serif else 0), (0.4, 1.0))


@glyph("S")
def S_(P):
    k = Tk(P)
    nib = P.capnib
    w = W(P, "S")
    wt, wb, wv = nib.width(3.14159), nib.width(0), nib.width(-1.5708)
    cx = w / 2
    sk = Skel(w - (8 if P.serif else 14), P.cap * (0.8 if P.serif else 0.8))
    sk.to(cx + 4, P.cap + P.ov - wt / 2, 116, 180, 0.62, 0.62)
    sk.to(wv / 2 + 4, P.cap * 0.74, 180, -90, 0.6, 0.6)
    sk.to(cx, P.cap * 0.52, -90, -16, 0.6, 0.6)
    sk.to(w - wv / 2 - 4, P.cap * 0.25, -16, -90, 0.6, 0.6)
    sk.to(cx - 6, -P.ov + wb / 2, -90, 180, 0.62, 0.62)
    sk.to(8, P.cap * 0.2, 180, 148, 0.6, 0.6)
    st = Stroke(sk, nib, start=term(P, "top"), end=term(P, "tail"))
    parts = [st]
    if P.serif:
        t = P.H * 1.2 + 4
        drop = P.H * 0.5
        parts += [k.beak_on(st, right=True, top=P.cap, t=t, drop=drop),
                  k.beak_on(st, right=False, top=P.cap, t=t, drop=drop)]
    return Glyph(parts, 0, w, (0.6, 0.6))
