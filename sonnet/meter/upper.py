"""Capitals. The same beat at cap height: the first stroke light, the second stressed; arms end
in a cut that thickens."""

from .geom import P, unit
from .path import Path
from .shapes import (
    Glyph,
    beat,
    bowl,
    cross_strokes,
    crown,
    diagonal,
    ess,
    foot,
    head,
    line_through,
    meet,
    serif_size,
    single,
    uncrown,
    vertex,
    x_on,
    y_on,
)

UPPER = {}

# regular, bold, mono
WIDTHS = {
    "A": (600, 636, 540), "B": (486, 530, 462), "C": (566, 604, 486), "D": (600, 636, 494),
    "E": (428, 456, 420), "F": (412, 440, 410), "G": (608, 648, 504), "H": (580, 620, 472),
    "J": (262, 300, 330), "K": (542, 586, 508), "L": (418, 446, 420), "M": (712, 772, 524),
    "N": (598, 648, 478), "O": (640, 676, 504), "P": (466, 512, 456), "Q": (640, 676, 504),
    "R": (520, 570, 490), "S": (440, 488, 442), "T": (532, 562, 512), "U": (556, 606, 478),
    "V": (584, 620, 540), "W": (868, 940, 564), "X": (536, 590, 520), "Y": (536, 580, 540),
    "Z": (508, 540, 480),
}


def glyph(ch):
    def keep(fn):
        UPPER[ch] = fn
        return fn

    return keep


def capw(K, ch):
    regular, bold, mono = WIDTHS[ch]
    if K.mono:
        return mono
    return K.w(regular, bold) * (1.02 if K.serif else 1.0)


def heavy(K):
    return K.T * 1.05


def light(K):
    return K.t * 1.10


def lone(K):
    return K.S * 1.05


def beak(K, h):
    if K.display:
        return max(h, K.cut * 1.30)
    return max(h, K.cut * 1.50) if K.serif else h


def arm_top(K, p, x, y, h):
    """Run right along the top of an arm, cut its end, and come back along its underside."""
    b = beak(K, h)
    p.line(x, y)
    if b > h * 1.1:
        p.line(x, y - b)
        p.curve(P(x - b * 0.18, y - b * 0.60), P(x - b * 0.44, y - h), P(x - b * 0.92, y - h))
    else:
        p.line(x, y - h)


def arm_bottom(K, p, x, y0, hb):
    """Run right along the upper side of a bottom arm, cut its end and reach the baseline."""
    b = beak(K, hb)
    if b > hb * 1.1:
        p.line(x - b * 0.92, y0 + hb)
        p.curve(P(x - b * 0.44, y0 + hb), P(x - b * 0.18, y0 + b * 0.60), P(x, y0 + b))
    else:
        p.line(x, y0 + hb)
    p.line(x, y0)


def diag_foot(K, p, right, left, y=0.0):
    """Foot serif under a slanting stroke: arrive down `right`, leave up `left`."""
    if not K.serif:
        p.line(x_on(right, y), y)
        p.line(x_on(left, y), y)
        return
    sh, br, sl, sr = serif_size(K)
    p.line(x_on(right, y + sh), y + sh)
    p.line(x_on(right, y + sh) + sr * 0.8, y + sh)
    p.line(x_on(right, y + sh) + sr * 0.8, y)
    p.line(x_on(left, y + sh) - sl * 0.9, y)
    p.line(x_on(left, y + sh) - sl * 0.9, y + sh)
    p.line(x_on(left, y + sh), y + sh)


def diag_head(K, p, left, right, y):
    """Head serif over a slanting stroke: arrive up `left`, leave down `right`."""
    if not K.serif:
        p.line(x_on(left, y), y)
        p.line(x_on(right, y), y)
        return
    sh, br, sl, sr = serif_size(K)
    p.line(x_on(left, y - sh), y - sh)
    p.line(x_on(left, y - sh) - sl * 0.8, y - sh)
    p.line(x_on(left, y - sh) - sl * 0.8, y)
    p.line(x_on(right, y - sh) + sr * 0.8, y)
    p.line(x_on(right, y - sh) + sr * 0.8, y - sh)
    p.line(x_on(right, y - sh), y - sh)


def two_points(a, b):
    return line_through(P(*a), P(*b))


@glyph("A")
def A(K):
    W, cap, h = capw(K, "A"), K.cap, K.h
    lt, rt = light(K) * 1.06, heavy(K) * 1.01
    a0 = W * 0.5 - rt * 0.40
    a1 = a0 + rt * 0.58
    ol, il = two_points((0, 0), (a0, cap)), two_points((lt, 0), (a0 + lt, cap))
    orr, ir = two_points((W, 0), (a1, cap)), two_points((W - rt, 0), (a1 - rt, cap))
    yb = cap * 0.235
    p = Path(0, 0)
    if K.serif:
        sh = serif_size(K)[0]
        p = Path(x_on(ol, sh), sh)
    p.line(a0, cap)
    p.line(a1, cap)
    diag_foot(K, p, orr, ir)
    p.line(x_on(ir, yb), yb)
    p.line(x_on(il, yb), yb)
    diag_foot(K, p, il, ol)
    p.close()
    apex = meet(il, ir)
    q = Path(x_on(il, yb + h), yb + h)
    q.line(*apex)
    q.line(x_on(ir, yb + h), yb + h)
    q.close()
    return Glyph([p, q], "D", "D")


def b_stem_head(K, p, x1, y):
    head(K, p, 0, x1, y, left=True)


@glyph("B")
def B(K):
    W, cap = capw(K, "B"), K.cap
    t, T, h, hb = light(K), heavy(K), K.h, K.hb
    ym = cap * 0.522
    Wu = W * 0.915
    yu, yl = (cap + ym) / 2, ym / 2
    xu = t + (Wu - t) * 0.44
    xl = t + (W - t) * 0.44
    xw = t + (W - t) * 0.70
    p = Path(0, 0)
    head(K, p, 0, xu, cap, left=True)
    p.hv(Wu, yu, K.k + 0.03)
    p.arc(P(xw, ym), P(0, -1), unit(P(-1, -0.42)), 0.62)
    p.arc(P(W, yl), unit(P(1, -0.42)), P(0, -1), 0.62)
    p.vh(xl, 0, K.k + 0.03)
    foot(K, p, xl, 0, left=True, right=False)
    p.close()
    u = Path(t, ym + h * 0.5)
    u.line(t, cap - h).line(xu - 8, cap - h).hv(Wu - T * 0.96, yu, K.k + 0.03).vh(xu - 8, ym + h * 0.5, K.k + 0.03)
    u.close()
    d = Path(t, hb)
    d.line(t, ym - h * 0.5).line(xl - 8, ym - h * 0.5).hv(W - T, yl, K.k + 0.03).vh(xl - 8, hb, K.k + 0.03)
    d.close()
    return Glyph([p, u, d], "S", "r")


def c_shape(K, W, top_scale=1.0):
    t, T, h, hb = single(K) * 1.04, heavy(K), K.h, K.hb
    cap, y0, y1 = K.cap, -K.ov, K.cap + K.ov
    cy = (y0 + y1) / 2
    cx = W * 0.56
    cut = K.cut * 1.06
    ax, ay = W - 8, cap * (0.885 if not K.sans else 0.86)
    bx, by = W, cap * (0.12 if not K.sans else 0.14)
    return t, T, h, hb, cap, y0, y1, cy, cx, cut, ax, ay, bx, by


@glyph("C")
def C(K):
    W = capw(K, "C") + (0 if K.mono else (single(K) * 1.04 - light(K)) * 0.6)
    t, T, h, hb, cap, y0, y1, cy, cx, cut, ax, ay, bx, by = c_shape(K, W)
    p = Path(ax, ay)
    uncrown(p, P(cx, y1), 0.55, 0.2, 0.55)
    p.hv(0, cy, K.k)
    p.vh(cx + 6, y0, K.k)
    crown(p, P(bx, by), 0.55, 0.2, 0.55)
    p.line(bx, by + beat(K) * 1.06)
    uncrown(p, P(cx + 6, y0 + hb), 0.55, 0.2, 0.55)
    p.hv(t, cy, K.k + 0.02)
    p.vh(cx - 4, y1 - h, K.k + 0.02)
    crown(p, P(ax, ay - cut), 0.5, 0.2, 0.5)
    p.close()
    return Glyph([p], "R", "r")


@glyph("G")
def G(K):
    W = capw(K, "G") + (0 if K.mono else (single(K) * 1.04 - light(K)) * 0.6)
    t, T, h, hb, cap, y0, y1, cy, cx, cut, ax, ay, bx, by = c_shape(K, W)
    bar = cap * 0.42
    T = T * 0.99
    p = Path(ax, ay)
    uncrown(p, P(cx, y1), 0.55, 0.2, 0.55)
    p.hv(0, cy, K.k)
    p.vh(cx + 6, y0, K.k)
    p.arc(P(W, cap * 0.13), P(1, 0), unit(P(0.85, 0.53)), 0.6)
    p.line(W, bar)
    p.line(W - T - K.w(96, 100), bar)
    p.line(W - T - K.w(96, 100), bar - h)
    p.line(W - T, bar - h)
    p.line(W - T, cap * 0.155)
    p.arc(P(cx + 6, y0 + hb), unit(P(-0.85, -0.5)), P(-1, 0), 0.6)
    p.hv(t, cy, K.k + 0.02)
    p.vh(cx - 4, y1 - h, K.k + 0.02)
    crown(p, P(ax, ay - cut), 0.5, 0.2, 0.5)
    p.close()
    return Glyph([p], "R", "S")


@glyph("D")
def D(K):
    W, cap = capw(K, "D"), K.cap
    t, T, h, hb = light(K), heavy(K), K.h, K.hb
    xm = t + (W - t) * 0.42
    cy = cap / 2
    p = Path(0, 0)
    head(K, p, 0, xm, cap, left=True)
    p.hv(W, cy, K.k + 0.03)
    p.vh(xm, 0, K.k + 0.03)
    foot(K, p, xm, 0, left=True, right=False)
    p.close()
    q = Path(t, hb)
    q.line(t, cap - h).line(xm - 10, cap - h).hv(W - T, cy, K.k + 0.04).vh(xm - 10, hb, K.k + 0.04)
    q.close()
    return Glyph([p, q], "S", "R")


@glyph("E")
def E(K):
    W, cap, h, hb = capw(K, "E"), K.cap, K.h, K.hb
    S = lone(K)
    mid = cap * 0.515
    p = Path(0, 0)
    head(K, p, 0, S, cap, left=True)
    arm_top(K, p, W - 4, cap, h)
    p.line(S, cap - h)
    p.line(S, mid + h / 2)
    p.line(W * 0.90, mid + h / 2)
    p.line(W * 0.90, mid - h / 2)
    p.line(S, mid - h / 2)
    p.line(S, hb)
    arm_bottom(K, p, W + 4, 0, hb)
    foot(K, p, W + 4, 0, left=True, right=False)
    p.close()
    return Glyph([p], "S", "r")


@glyph("F")
def F(K):
    W, cap, h = capw(K, "F"), K.cap, K.h
    S = lone(K)
    mid = cap * 0.47
    p = Path(0, 0)
    head(K, p, 0, S, cap, left=True)
    arm_top(K, p, W, cap, h)
    p.line(S, cap - h)
    p.line(S, mid + h / 2)
    p.line(W * 0.90, mid + h / 2)
    p.line(W * 0.90, mid - h / 2)
    p.line(S, mid - h / 2)
    foot(K, p, S, 0)
    p.close()
    return Glyph([p], "S", "D")


@glyph("H")
def H(K):
    W, cap, h = capw(K, "H"), K.cap, K.h
    t, T = light(K), heavy(K)
    bar = cap * 0.52
    p = Path(0, 0)
    head(K, p, 0, t, cap, left=True, right=True)
    p.line(t, bar + h / 2)
    p.line(W - T, bar + h / 2)
    head(K, p, W - T, W, cap, left=True, right=True)
    foot(K, p, W, W - T)
    p.line(W - T, bar - h / 2)
    p.line(t, bar - h / 2)
    foot(K, p, t, 0)
    p.close()
    return Glyph([p], "S", "S")


@glyph("I")
def I(K):
    cap, S = K.cap, lone(K)
    if K.mono:
        W, h, hb = 360, K.h, K.hb
        a, b = (W - S) / 2, (W + S) / 2
        p = Path(0, 0)
        p.line(0, hb).line(a, hb).line(a, cap - h).line(0, cap - h).line(0, cap).line(W, cap)
        p.line(W, cap - h).line(b, cap - h).line(b, hb).line(W, hb).line(W, 0)
        p.close()
        return Glyph([p], "S", "S")
    p = Path(0, 0)
    head(K, p, 0, S, cap, left=True, right=True)
    foot(K, p, S, 0)
    p.close()
    return Glyph([p], "S", "S")


@glyph("J")
def J(K):
    W, cap = capw(K, "J"), K.cap
    S = lone(K)
    hb = K.hb
    cut = K.cut
    x0, x1 = W - S, W
    xm = x0 * 0.48 + 6
    p = Path(x0, cap * 0.255)
    head(K, p, x0, x1, cap, left=True, right=True)
    p.line(x1, cap * 0.245)
    p.vh(xm, -K.ov, K.k + 0.02)
    crown(p, P(-K.w(10, 14), cap * 0.105), 0.55, 0.2, 0.55)
    p.line(-K.w(10, 14), cap * 0.105 + cut)
    uncrown(p, P(xm - 4, hb - K.ov), 0.55, 0.2, 0.55)
    p.hv(x0, cap * 0.255, K.k + 0.03)
    p.close()
    return Glyph([p], "D", "S")


@glyph("K")
def K_(K):
    W, cap = capw(K, "K"), K.cap
    t = light(K)
    thin, fat = light(K) * 1.02, heavy(K) * 1.0
    low = cap * 0.29
    high = low + thin * 1.40
    tip = (W - fat * 0.28 - thin, W - fat * 0.28)
    lower = two_points((t, low), (tip[1], cap))
    root = t + (tip[1] - t) * 0.27
    leg_left = two_points((root, y_on(lower, root)), (W - fat, 0))
    split = root + fat * 0.98
    leg_right = two_points((split, y_on(lower, split)), (W, 0))
    p = Path(0, 0)
    head(K, p, 0, t, cap, left=True, right=True)
    p.line(t, high)
    diag_head(K, p, two_points((t, high), (tip[0], cap)), lower, cap)
    p.line(*meet(lower, leg_right))
    diag_foot(K, p, leg_right, leg_left)
    p.line(*meet(leg_left, lower))
    p.line(t, low)
    foot(K, p, t, 0)
    p.close()
    return Glyph([p], "S", "D")


@glyph("L")
def L(K):
    W, cap, hb = capw(K, "L"), K.cap, K.hb
    S = lone(K)
    p = Path(0, 0)
    head(K, p, 0, S, cap, left=True, right=True)
    p.line(S, hb)
    arm_bottom(K, p, W, 0, hb)
    foot(K, p, W, 0, left=True, right=False)
    p.close()
    return Glyph([p], "S", "D")


@glyph("M")
def M(K):
    W, cap = capw(K, "M"), K.cap
    t, T = light(K) * 0.98, heavy(K) * 0.98
    d = T * 1.02
    dt = t * 1.06
    if K.mono:
        d, dt = T * 0.92, t * 0.96
    vx = W * 0.47 - d * 0.5
    l1, r1 = two_points((0, cap), (vx, 0)), two_points((d, cap), (vx + d, 0))
    l2 = two_points((vx + d - dt, 0), (W - T, cap))
    r2 = two_points((vx + d, 0), (W - T + dt, cap))
    p = Path(0, 0)
    head(K, p, 0, d, cap, left=True)
    p.line(*meet(r1, l2))
    p.line(W - T, cap)
    head(K, p, W - T, W, cap, left=False, right=True)
    foot(K, p, W, W - T)
    p.line(W - T, y_on(r2, W - T))
    p.line(vx + d, 0)
    p.line(vx, 0)
    p.line(t, y_on(l1, t))
    foot(K, p, t, 0)
    p.close()
    return Glyph([p], "S", "S")


@glyph("N")
def N(K):
    W, cap = capw(K, "N"), K.cap
    t = light(K) * 0.98
    d = heavy(K) * 1.02
    if K.mono:
        d = heavy(K) * 0.92
    lower = two_points((0, cap), (W - d, 0))
    upper = two_points((d, cap), (W, 0))
    p = Path(0, 0)
    head(K, p, 0, d, cap, left=True)
    p.line(W - t, y_on(upper, W - t))
    head(K, p, W - t, W, cap, left=True, right=True)
    p.line(W, 0)
    p.line(W - d, 0)
    p.line(t, y_on(lower, t))
    foot(K, p, t, 0)
    p.close()
    return Glyph([p], "S", "S")


@glyph("O")
def O(K):
    W = capw(K, "O")
    return Glyph(bowl(K, 0, W, -K.ov, K.cap + K.ov, light(K), heavy(K), K.h, K.hb, k_out=K.k, k_in=K.k + 0.02), "R", "R")


@glyph("Q")
def Q(K):
    W, cap = capw(K, "Q"), K.cap
    t, T, h, hb = light(K), heavy(K), K.h, K.hb
    y0, y1 = -K.ov, cap + K.ov
    cy, cx = (y0 + y1) / 2, W / 2
    drop = K.w(134, 150) if not K.mono else 140
    end = P(W + K.w(6, 10) - (26 if K.mono else 0), y0 - drop * 0.82)
    p = Path(0, cy)
    p.vh(cx, y1, K.k).hv(W, cy, K.k)
    p.vh(cx + W * 0.10, y0 + 6, K.k)
    p.arc(P(end.real, end.imag + T * 0.56), unit(P(0.62, -0.78)), P(1, -0.06), 0.56)
    p.line(end.real, end.imag)
    p.arc(P(cx - W * 0.10, y0 + 8), unit(P(-1, 0.20)), unit(P(-0.62, 0.78)), 0.56)
    p.hv(0, cy, K.k)
    p.close()
    il, ir, it, ib = t, W - T, y1 - h, y0 + hb
    icx, icy = (il + ir) / 2, (it + ib) / 2
    d = (y1 - y0) * 0.026
    ex = (ir - il) * 0.022
    q = Path(il, icy + d)
    q.vh(icx - ex, it, K.k + 0.02).hv(ir, icy - d, K.k + 0.02).vh(icx + ex, ib, K.k + 0.02).hv(il, icy + d, K.k + 0.02)
    q.close()
    return Glyph([p, q], "R", "r")


def p_like(K, W, ym):
    t, T, h = light(K), heavy(K), K.h
    cap = K.cap
    xm = t + (W - t) * 0.46
    yu = (cap + ym - h / 2) / 2
    q = Path(t, ym + h / 2)
    q.line(t, cap - h).line(xm - 10, cap - h).hv(W - T, yu, K.k + 0.04).vh(xm - 10, ym + h / 2, K.k + 0.04)
    q.close()
    return t, T, h, cap, xm, yu, q


@glyph("P")
def P_(K):
    W = capw(K, "P")
    ym = K.cap * 0.47
    t, T, h, cap, xm, yu, q = p_like(K, W, ym)
    p = Path(0, 0)
    head(K, p, 0, xm, cap, left=True)
    p.hv(W, yu, K.k + 0.04)
    p.vh(xm, ym - h / 2, K.k + 0.04)
    p.line(t, ym - h / 2)
    foot(K, p, t, 0)
    p.close()
    return Glyph([p, q], "S", "r")


@glyph("R")
def R(K):
    W = capw(K, "R")
    ym = K.cap * 0.49
    Wb = W * 0.93
    t, T, h, cap, xm, yu, q = p_like(K, Wb, ym)
    leg = heavy(K) * 1.05
    xr = xm + leg * 0.36
    y = ym - h / 2
    left = two_points((xr - leg * 0.96, y), (W - leg, 0))
    right = two_points((xr, y), (W, 0))
    p = Path(0, 0)
    head(K, p, 0, xm, cap, left=True)
    p.hv(Wb, yu, K.k + 0.04)
    p.vh(xr, y, K.k + 0.04)
    diag_foot(K, p, right, left)
    p.line(x_on(left, y), y)
    p.line(t, y)
    foot(K, p, t, 0)
    p.close()
    return Glyph([p, q], "S", "D")


@glyph("S")
def S(K):
    W = capw(K, "S")
    return Glyph(
        [ess(K, 0, W, -K.ov, K.cap + K.ov, light(K) * 1.04, heavy(K) * 0.96, lone(K) * 1.0, K.h, K.hb, K.cut * 0.98)],
        "r",
        "r",
    )


@glyph("T")
def T(K):
    W, cap, h = capw(K, "T"), K.cap, K.h
    S = lone(K)
    b = beak(K, h)
    xs = (W - S) / 2
    p = Path(xs, 0)
    p.line(xs, cap - h)
    if b > h * 1.1:
        p.line(b * 0.92, cap - h)
        p.curve(P(b * 0.44, cap - h), P(b * 0.18, cap - b * 0.60), P(0, cap - b))
    else:
        p.line(0, cap - h)
    p.line(0, cap)
    arm_top(K, p, W, cap, h)
    p.line(xs + S, cap - h)
    foot(K, p, xs + S, xs)
    p.close()
    return Glyph([p], "D", "D")


@glyph("U")
def U(K):
    W, cap = capw(K, "U"), K.cap
    t, T, hb = light(K), heavy(K), K.hb
    yc = cap * 0.34
    cx = W * 0.49
    p = Path(0, yc)
    head(K, p, 0, t, cap, left=True, right=True)
    p.line(t, yc)
    p.vh(cx - 6, -K.ov + hb, K.k + 0.03)
    p.hv(W - T, yc, K.k + 0.03)
    head(K, p, W - T, W, cap, left=True, right=True)
    p.line(W, yc)
    p.vh(cx, -K.ov, K.k + 0.03)
    p.hv(0, yc, K.k + 0.03)
    p.close()
    return Glyph([p], "S", "S")


def v_shape(K, p, W, top, thin, fat, bottom=None):
    """Two strokes meeting on the baseline: the light one first."""
    b0 = (W - fat) * 0.5 - thin * 0.12
    b1 = b0 + fat * 1.04
    ol, il = two_points((0, top), (b0, 0)), two_points((thin, top), (b0 + thin, 0))
    orr, ir = two_points((W, top), (b1, 0)), two_points((W - fat, top), (b1 - fat, 0))
    path = Path(0, top)
    if K.serif:
        sh = serif_size(K)[0]
        path = Path(x_on(ol, top - sh), top - sh)
    diag_head(K, path, ol, il, top)
    path.line(*meet(il, ir))
    diag_head(K, path, ir, orr, top)
    path.line(b1, 0)
    path.line(b0, 0)
    return path.close()


@glyph("V")
def V(K):
    W = capw(K, "V")
    return Glyph([v_shape(K, None, W, K.cap, light(K) * 1.04, heavy(K) * 0.98)], "D", "D")


@glyph("W")
def W_(K):
    W, top = capw(K, "W"), K.cap
    thin, fat = light(K) * 0.96, heavy(K) * 0.90
    if K.mono:
        thin, fat = light(K) * 0.82, heavy(K) * 0.80
    s1 = (0, thin, W * 0.248, W * 0.248 + thin)
    s2 = (W * 0.5 - fat * 0.62, W * 0.5 + fat * 0.38, W * 0.248, W * 0.248 + max(fat, thin + 6))
    s3 = (W * 0.5 - thin * 0.62, W * 0.5 + thin * 0.38, W * 0.728, W * 0.728 + thin)
    s4 = (W - fat, W, W * 0.728, W * 0.728 + max(fat, thin + 6))
    a, b, c, d = (diagonal(s[0], s[1], top, s[2], s[3], 0) for s in (s1, s2, s3, s4))
    apex_l = min(s2[0], s3[0])
    apex_r = max(s2[1], s3[1])
    p = Path(0, top)
    if K.serif:
        sh = serif_size(K)[0]
        p = Path(x_on(a[0], top - sh), top - sh)
    diag_head(K, p, a[0], a[1], top)
    p.line(*meet(a[1], b[0]))
    p.line(apex_l, top)
    p.line(apex_r, top)
    p.line(*meet(c[1], d[0]))
    diag_head(K, p, d[0], d[1], top)
    vertex(p, c, d, s3[2:], s4[2:])
    p.line(*meet(b[1], c[0]))
    vertex(p, a, b, s1[2:], s2[2:])
    p.close()
    return Glyph([p], "D", "D")


@glyph("X")
def X(K):
    W = capw(K, "X")
    thin, fat = light(K) * 1.04, heavy(K) * 0.98
    a = (W * 0.025, W * 0.025 + thin, W - thin * 1.06, W - 4)
    b = (W - fat - W * 0.02, W - W * 0.02, 0, fat)
    return Glyph([cross_strokes(a, b, 0, K.cap)], "D", "D")


@glyph("Y")
def Y(K):
    W, cap = capw(K, "Y"), K.cap
    S = lone(K)
    thin, fat = light(K) * 1.04, heavy(K) * 0.98
    xs = (W - S) / 2
    yj = cap * 0.455
    ol, il = two_points((0, cap), (xs, yj)), two_points((thin, cap), (xs + thin, yj))
    orr, ir = two_points((W, cap), (xs + S, yj)), two_points((W - fat, cap), (xs + S - fat, yj))
    p = Path(xs, 0)
    p.line(xs, yj)
    diag_head(K, p, ol, il, cap)
    p.line(*meet(il, ir))
    diag_head(K, p, ir, orr, cap)
    p.line(xs + S, yj)
    foot(K, p, xs + S, xs)
    p.close()
    return Glyph([p], "D", "D")


@glyph("Z")
def Z(K):
    W, cap, h, hb = capw(K, "Z"), K.cap, K.h, K.hb
    fat = heavy(K) * 1.17
    b = beak(K, h)
    p = Path(14, cap)
    p.line(W - 8, cap)
    p.line(fat, hb)
    arm_bottom(K, p, W + 2, 0, hb)
    p.line(0, 0)
    p.line(W - 8 - fat, cap - h)
    if b > h * 1.1:
        p.line(14 + b * 0.92, cap - h)
        p.curve(P(14 + b * 0.44, cap - h), P(14 + b * 0.18, cap - b * 0.60), P(14, cap - b))
    else:
        p.line(14, cap - h)
    p.close()
    return Glyph([p], "r", "r")
