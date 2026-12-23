"""Roman lowercase. Read each letter left to right: a light stroke, then the stressed one."""

from .geom import P, lerp, unit
from .ops import combine
from .path import Path, ellipse
from .shapes import (
    Glyph,
    beaked,
    beat,
    bowl,
    bowl_on_stem,
    cross_strokes,
    crown,
    diag_foot,
    diag_head,
    diag_start,
    diagonal,
    ess,
    flip,
    foot,
    from_beak,
    head,
    line_through,
    landing,
    meet,
    mirror,
    outer_spring,
    serif_size,
    shoulder,
    single,
    to_beak,
    uncrown,
    vertex,
    x_on,
    y_on,
)

LOWER = {}


def glyph(ch):
    def keep(fn):
        LOWER[ch] = fn
        return fn

    return keep


def width(K, regular, bold, mono):
    return mono if K.mono else K.w(regular, bold)


def counter(K):
    if K.mono:
        return 424 - K.t - K.T
    if K.sans:
        return K.w(262, 232)
    if K.serif:
        return K.w(254, 228)
    return K.w(266, 236)


def round_width(K):
    if K.mono:
        return K.w(470, 484)
    if K.serif:
        return K.w(446, 484)
    if K.sans:
        return K.w(476, 512)
    return K.w(470, 506)


def n_width(K):
    return K.t + counter(K) + K.T


def b_width(K):
    return K.t + counter(K) * width(K, 1.05, 1.05, 1.03) + K.T


def tittle_y(K):
    gap = K.w(132, 150) if not K.sans else K.w(124, 146)
    return K.xh + gap


def tittle(K, cx, cy=None):
    r = max(K.S * (0.62 if not K.display else 0.64), 36 + K.S * 0.16)
    cy = tittle_y(K) if cy is None else cy
    return ellipse(cx, cy, r, r * 1.02)


# ------------------------------------------------------------------------------ bowls on stems


def a_shape(K, w):
    t, T, h = K.t, K.T, K.h
    top = K.xh
    y1 = top + K.ov
    bar = top * 0.575
    cut = K.cut
    ax = w * 0.045
    ay = top * (0.895 if not K.sans else 0.87)
    p = Path(ax, ay)
    uncrown(p, P(w * 0.52, y1), 0.55, 0.22, 0.6)
    p.hv(w, top * 0.64, K.k + 0.04)
    foot(K, p, w, w - T, left=False, right=K.serif)
    p.line(w - T, top * 0.09)
    p.arc(P(w * 0.42, -K.ov), unit(P(-0.64, -0.77)), P(-1, 0), 0.6)
    p.hv(0, top * 0.25, K.k + 0.02)
    p.vh(w * 0.52, bar + h * 0.55, K.k + 0.02)
    p.line(w - T, bar + h * 0.55)
    p.line(w - T, max(top * 0.66, bar + h * 0.55 + 2))
    p.vh(w * 0.48, y1 - h, K.k + 0.02)
    if beaked(K, lower=True):
        to_beak(p, ax, ay, cut * 0.92, 1, 0.5)
    else:
        crown(p, P(ax, ay - cut), 0.5, 0.2, 0.45)
    p.close()
    q = Path(w - T, bar - h * 0.5)
    q.arc(P(t, top * 0.245), unit(P(-1, -0.02)), P(0, -1), 0.6)
    q.vh(w * 0.44, -K.ov + K.hb, K.k + 0.02)
    q.arc(P(w - T, top * 0.175), P(1, 0), unit(P(0.62, 0.79)), 0.6)
    q.close()
    return [p, q]


@glyph("a")
def a(K):
    w = width(K, 394, 440, 418)
    return Glyph(a_shape(K, w), "r", "S")


@glyph("b")
def b(K):
    t = K.t
    W = b_width(K)
    top = K.xh
    join, low = top * K.bowl_out, top * K.bowl_low
    outline, counter_ = bowl_on_stem(K, t, W - t, K.T, join, low)
    p = Path(0, 0)
    head(K, p, 0, t, K.asc, left=True)
    p.line(t, join)
    outline(p)
    p.line(t, 0)
    p.line(0, 0)
    p.close()
    return Glyph([p, counter_], "S", "R")


@glyph("p")
def p_(K):
    t = K.t
    W = b_width(K)
    top = K.xh
    join, low = top * K.bowl_out, top * K.bowl_low * 1.2
    outline, counter_ = bowl_on_stem(K, t, W - t, K.T, join, low)
    p = Path(0, K.desc)
    head(K, p, 0, t, top, left=True)
    p.line(t, join)
    outline(p)
    foot(K, p, t, 0, K.desc)
    p.close()
    return Glyph([p, counter_], "S", "R")


def head_right(K, p, x1, x0, y):
    """Come up the right edge of a stem to its head and cross leftward to the left edge."""
    if not K.serif:
        p.line(x1, y)
        p.line(x0, y)
        return
    sh, br, sl, _ = serif_size(K)
    rise, length = K.w(20, 24), sl * 1.2
    p.line(x1, y)
    p.line(x0 - length, y - rise)
    p.line(x0 - length, y - rise - sh)
    p.curve(P(x0 - length * 0.45, y - rise - sh), P(x0, y - rise - sh - br * 0.35), P(x0, y - rise - sh - br))


@glyph("d")
def d(K):
    t, T = K.t, K.T
    W = b_width(K)
    top = K.xh
    xs = W - T
    join, low = top * K.bowl_out, top * K.bowl_low
    outline, counter_ = bowl_on_stem(K, xs, xs, t, join, low, right=True)
    p = Path(W, 0)
    head_right(K, p, W, xs, K.asc)
    p.line(xs, join)
    outline(p)
    if K.serif:
        sh, br, _, sr = serif_size(K)
        p.line(xs, 0)
        p.line(W + sr * 0.86, 0)
        p.line(W + sr * 0.86, sh)
        p.curve(P(W + sr * 0.4, sh), P(W, sh + br * 0.35), P(W, sh + br))
    else:
        p.line(xs, 0)
    p.close()
    return Glyph([p, counter_], "R", "S")


@glyph("q")
def q_(K):
    t, T = K.t, K.T
    W = b_width(K)
    top, desc = K.xh, K.desc
    xs = W - T
    join, low = top * K.bowl_out, top * K.bowl_low * 1.2
    outline, counter_ = bowl_on_stem(K, xs, xs, t, join, low, right=True)
    p = Path(W, desc)
    p.line(W, top)
    p.line(xs, top)
    p.line(xs, join)
    outline(p)
    if K.serif:
        sh, br, sl, sr = serif_size(K)
        p.line(xs, desc + sh + br)
        p.curve(P(xs, desc + sh + br * 0.35), P(xs - sl * 0.45, desc + sh), P(xs - sl, desc + sh))
        p.line(xs - sl, desc)
        p.line(W + sr, desc)
        p.line(W + sr, desc + sh)
        p.curve(P(W + sr * 0.45, desc + sh), P(W, desc + sh + br * 0.35), P(W, desc + sh + br))
    else:
        p.line(xs, desc)
    p.close()
    return Glyph([p, counter_], "R", "S")


# ------------------------------------------------------------------------------ arches


@glyph("n")
def n(K):
    t, T, c = K.t, K.T, counter(K)
    W = n_width(K)
    p = Path(0, 0)
    head(K, p, 0, t, K.xh, left=True)
    shoulder(K, p, t, W, W - T, t + (W - t) * 0.55, t + c * 0.59)
    foot(K, p, t, 0)
    p.close()
    return Glyph([p], "S", "S")


@glyph("h")
def h_(K):
    t, T, c = K.t, K.T, counter(K)
    W = n_width(K)
    p = Path(0, 0)
    head(K, p, 0, t, K.asc, left=True)
    shoulder(K, p, t, W, W - T, t + (W - t) * 0.55, t + c * 0.59)
    foot(K, p, t, 0)
    p.close()
    return Glyph([p], "S", "S")


def m_parts(K):
    t, T = K.t, K.T
    mid = K.S
    if K.mono:
        t, T, mid = t * 0.90, T * 0.86, mid * 0.84
        W = K.w(528, 548)
        c = (W - t - mid - T) / 2
    else:
        c = counter(K) * 0.84
        W = t + c * 2 + mid + T
    return t, T, mid, c, W


@glyph("m")
def m(K):
    t, T, mid, c, W = m_parts(K)
    top = K.xh
    x1 = t + c
    x2 = x1 + mid
    x3 = x2 + c
    yt = top + K.ov
    yo = top * K.join_out
    yc = top * K.join_out * 0.985
    a_apex, a_in = t + (x2 - t) * 0.55, t + c * 0.59
    b_apex, b_in = x2 + (W - x2) * 0.55, x2 + c * 0.59
    ya, ka = landing(K, t, a_in, yt - K.h, yo, a_apex)
    yb, kb = landing(K, x2, b_in, yt - K.h, yc, b_apex)
    p = Path(0, 0)
    head(K, p, 0, t, top, left=True)
    p.line(t, yo)
    p.curve(*outer_spring(K, t, yo, a_apex, yt)[1:])
    p.hv(x2, yc, K.k)
    p.curve(*outer_spring(K, x2, yc, b_apex, yt)[1:])
    p.hv(W, top * 0.60, K.k + 0.02)
    foot(K, p, W, x3)
    p.line(x3, top * 0.60)
    p.vh(b_in, yt - K.h, K.k)
    p.hv(x2, yb, kb)
    foot(K, p, x2, x1)
    p.line(x1, top * 0.60)
    p.vh(a_in, yt - K.h, K.k)
    p.hv(t, ya, ka)
    foot(K, p, t, 0)
    p.close()
    return Glyph([p], "S", "S")


@glyph("u")
def u(K):
    t, T = K.t, K.T
    W = n_width(K)
    top = K.xh
    xs = W - T
    apex = t + (xs - t) * 0.47
    # the arch of n turned over: it springs from the stressed stem and runs into the light one
    far = 2 * xs - apex
    low = -top * (1 - K.join_out)
    out = mirror(flip(outer_spring(K, xs, low, far, K.ov)), xs)
    low_y, ki = landing(K, xs, far - 6, top + K.ov - K.hb, top * K.join_out, far)
    yi = top - low_y
    apex_in = 2 * xs - (far - 6)
    p = Path(0, top * 0.42)
    head_u(K, p, 0, t, top)
    p.line(t, top * 0.42)
    p.vh(apex_in, -K.ov + K.hb, K.k)
    p.hv(xs, yi, ki)
    head_u(K, p, xs, W, top)
    foot(K, p, W, xs, left=False, right=K.serif)
    p.line(xs, out[0].imag)
    p.curve(*out[1:])
    p.hv(0, top * 0.42, K.k + 0.02)
    p.close()
    return Glyph([p], "S", "S")


def head_u(K, p, x0, x1, y):
    if not K.serif:
        p.line(x0, y)
        p.line(x1, y)
        return
    head(K, p, x0, x1, y, left=True)


# ------------------------------------------------------------------------------ rounds


@glyph("o")
def o(K):
    w = round_width(K)
    return Glyph(bowl(K, 0, w, -K.ov, K.xh + K.ov, K.t * 1.02, K.T * 1.02, K.h, K.hb), "R", "R")


@glyph("c")
def c(K):
    t, h, hb = single(K), K.h, K.hb
    w = width(K, 392, 430, 414) * (1.02 if K.sans else 1.0) + (0 if K.mono else (t - K.t) * 0.5)
    top, y0, y1 = K.xh, -K.ov, K.xh + K.ov
    cy = (y0 + y1) / 2
    cx = w * 0.55
    cut = K.cut
    ax, ay = w - 6, top * (0.90 if not K.sans else 0.87)
    p = Path(ax, ay)
    uncrown(p, P(cx, y1), 0.55, 0.2, 0.55)
    p.hv(0, cy, K.k)
    p.vh(cx + 4, y0, K.k)
    bx, by = w, top * (0.115 if not K.sans else 0.135)
    crown(p, P(bx, by), 0.55, 0.2, 0.55)
    p.line(bx, by + beat(K))
    uncrown(p, P(cx + 4, y0 + hb), 0.55, 0.2, 0.55)
    p.hv(t, cy, K.k + 0.02)
    p.vh(cx - 2, y1 - h, K.k + 0.02)
    if beaked(K, lower=True):
        to_beak(p, ax, ay, cut, 1, 0.5)
    else:
        crown(p, P(ax, ay - cut), 0.5, 0.2, 0.5)
    p.close()
    return Glyph([p], "R", "r")


@glyph("e")
def e(K):
    w = width(K, 432, 466, 442)
    t, T, h = K.t, K.T, K.h
    top, y0, y1 = K.xh, -K.ov, K.xh + K.ov
    bar_lo = top * 0.485
    bar_hi = bar_lo + h * 1.04
    cx = w * 0.53
    cy = (y0 + y1) / 2
    cut = K.cut * 0.8 if not K.sans else K.cut
    bx, by = w - 8, top * (0.14 if not K.sans else 0.15)
    p = Path(w, bar_lo)
    p.line(w, cy + 6)
    p.vh(cx, y1, K.k + 0.02)
    p.hv(0, cy, K.k)
    p.vh(cx + 4, y0, K.k)
    crown(p, P(bx, by), 0.55, 0.2, 0.55)
    p.line(bx, by + cut)
    uncrown(p, P(cx - 2, y0 + K.hb), 0.55, 0.2, 0.55)
    p.hv(t, bar_lo, K.k)
    p.close()
    q = Path(t, bar_hi)
    q.vh(cx - 18, y1 - h, K.k + 0.02)
    q.hv(w - T, bar_hi, K.k + 0.05)
    q.close()
    return Glyph([p, q], "R", "r")


# ------------------------------------------------------------------------------ lone stems


@glyph("f")
def f(K):
    T, h = K.S, K.h
    s = width(K, 52, 62, 70)
    top, asc = K.xh, K.asc
    x0, x1 = s, s + T
    over = width(K, 134, 126, 150)
    cut = K.cut * 0.86
    tip = x1 + over
    cross = width(K, 100, 100, 118)
    p = Path(x0, 0)
    p.line(x0, top - h)
    p.line(0, top - h)
    p.line(0, top)
    p.line(x0, top)
    p.line(x0, asc - 140)
    p.vh(x1 + over * 0.25, asc + K.ov, K.k + 0.05)
    crown(p, P(tip, asc - 28), 0.55, 0.24, 0.5)
    if beaked(K, lower=True):
        from_beak(p, tip, asc - 28, cut, 1, P(x1 + over * 0.22, asc + K.ov - h * 1.12))
    else:
        p.line(tip, asc - 30 - cut)
        uncrown(p, P(x1 + over * 0.22, asc + K.ov - h * 1.12), 0.52, 0.3, 0.26)
    p.hv(x1, asc - 166, K.k + 0.02)
    p.line(x1, top)
    p.line(x1 + cross, top)
    p.line(x1 + cross, top - h)
    p.line(x1, top - h)
    foot(K, p, x1, x0)
    p.close()
    return Glyph([p], "D", ("D", x1 + cross))


def descender_hook(K, p, x1, x0, depth=None, reach=None):
    """From the foot of a stressed stem (moving down its right edge at x1) curl left into a cut
    terminal, then return up the left edge at x0."""
    depth = K.desc if depth is None else depth
    cut = K.cut * 0.86
    reach = width(K, 190, 198, 190) if reach is None else reach
    weight = x1 - x0
    ex = x0 - reach
    p.line(x1, depth * 0.24)
    p.vh(x0 - weight * 0.30, depth - K.ov * 0.5, K.k + 0.02)
    crown(p, P(ex, depth * 0.70), 0.55, 0.2, 0.55)
    p.line(ex, depth * 0.70 + cut)
    uncrown(p, P(x0 - reach * 0.34, depth + K.hb), 0.55, 0.2, 0.55)
    p.hv(x0, depth * 0.24, K.k + 0.02)


def two_storey_g(K):
    """The Serif's own g: a small bowl with an ear, a neck, and a loop below the line."""
    t, T, h, hb = K.t, K.T, K.h, K.hb
    xh, ov = K.xh, K.ov
    x0, bw = 26, K.w(362, 398)
    x1 = x0 + bw
    y0, y1 = xh * 0.29, xh + ov
    cut = K.cut * 0.9
    upper = bowl(K, x0, x1, y0, y1, t, T * 0.94, h, h * 1.04)
    ear = Path(x0 + bw * 0.60, y1 - 2)
    ear.curve(P(x0 + bw * 0.80, y1 + 2), P(x1 - 10, y1 + 8), P(x1 + 38, y1))
    ear.line(x1 + 38, y1 - cut)
    ear.curve(P(x1 + 22, y1 - cut * 0.62), P(x1 - 4, y1 - h * 1.5), P(x1 - bw * 0.22, y1 - h * 1.7))
    ear.close()
    waist = h * 1.12
    neck = Path(x0 + bw * 0.17, y0 + 30)
    neck.curve(P(x0 - 8, y0 - 22), P(x0 - 6, 22), P(x0 + bw * 0.34, 4))
    neck.line(x0 + bw * 0.52, 4 + h)
    neck.curve(P(x0 + waist * 1.3, 24 + h), P(x0 - 8 + waist, y0 - 20), P(x0 + bw * 0.17 + waist, y0 + 26))
    neck.close()
    low = bowl(
        K, 0, K.w(428, 470), K.desc - ov * 0.5, 4 + h, T * 0.58, T * 0.80, h, hb * 1.12, tilt=0,
        k_out=K.k + 0.07, k_in=K.k + 0.09, apex=0.52,
    )
    return Glyph(combine([upper, [ear], [neck], low]), "R", "r", anchor=x0 + bw * 0.5)


@glyph("g")
def g(K):
    if K.serif and not K.italic:
        return two_storey_g(K)
    t, T = K.t, K.T
    W = b_width(K)
    top, desc = K.xh, K.desc
    xs = W - T
    join, low = top * K.bowl_out, top * K.bowl_low
    outline, counter_ = bowl_on_stem(K, xs, xs, t, join, low, right=True)
    cut = K.cut * 0.86
    reach = width(K, 190, 198, 190)
    ex = xs - reach
    p = Path(W, top)
    p.line(xs, top)
    p.line(xs, join)
    outline(p)
    p.line(xs, desc * 0.24)
    p.vh(xs - reach * 0.34, desc + K.hb, K.k + 0.02)
    crown(p, P(ex, desc * 0.70 + cut), 0.55, 0.2, 0.55)
    p.line(ex, desc * 0.70)
    uncrown(p, P(xs - T * 0.30, desc - K.ov * 0.5), 0.55, 0.2, 0.55)
    p.hv(W, desc * 0.24, K.k + 0.02)
    p.close()
    return Glyph([p, counter_], "R", "S")


@glyph("i")
def i(K):
    T = K.S
    p = Path(0, 0)
    head(K, p, 0, T, K.xh, left=True, force=K.mono)
    foot(K, p, T, 0, force=K.mono)
    p.close()
    return Glyph([p, tittle(K, T / 2)], "S", "S")


@glyph("j")
def j(K):
    T = K.S
    top = K.xh
    p = Path(0, K.desc * 0.24)
    head(K, p, 0, T, top, left=True, force=K.mono)
    descender_hook(K, p, T, 0, reach=j_reach(K))
    p.close()
    return Glyph([p, tittle(K, T / 2)], ("S", None), "S")


def j_reach(K):
    """The tail of j is shorter than g's: most of it hangs under the letter before."""
    return width(K, 134, 148, 190)


@glyph("l")
def l(K):
    T = K.S
    p = Path(0, 0)
    head(K, p, 0, T, K.asc, left=True, force=K.mono)
    if K.mono or K.sans:
        # a turned foot keeps l apart from I, 1 and |
        top = K.xh
        reach = 150 if K.mono else 92 + (T - 80) * 0.2
        p.line(T, top * 0.24)
        p.vh(T + reach * 0.45, K.hb - K.ov, K.k + 0.03)
        ex = T + reach
        crown(p, P(ex, top * 0.13), 0.55, 0.2, 0.55)
        p.line(ex, top * 0.13 - K.cut)
        uncrown(p, P(T + reach * 0.34, -K.ov), 0.55, 0.2, 0.55)
        p.hv(0, top * 0.30, K.k + 0.03)
    else:
        foot(K, p, T, 0)
    p.close()
    return Glyph([p], "S", "r" if K.sans else "S")


@glyph("t")
def t_(K):
    T, h = K.S, K.h
    s = width(K, 62, 74, 80)
    right = width(K, 110, 114, 140)
    top = K.xh
    asc = top + K.w(130, 142)
    x0, x1 = s, s + T
    cut = K.cut * 0.62 if not K.sans else K.cut * 0.9
    ex = x1 + right + 18
    p = Path(x0, top - h)
    p.line(0, top - h).line(0, top).line(x0, top)
    p.line(x0, asc - T * 0.38)
    p.line(x1, asc)
    p.line(x1, top)
    p.line(x1 + right, top)
    p.line(x1 + right, top - h)
    p.line(x1, top - h)
    p.line(x1, top * 0.24)
    p.vh(x1 + (ex - x1) * 0.52, K.hb - K.ov, K.k + 0.02)
    crown(p, P(ex, top * 0.115), 0.55, 0.2, 0.55)
    p.line(ex, top * 0.115 - cut)
    uncrown(p, P(x1 + (ex - x1) * 0.40, -K.ov), 0.55, 0.2, 0.55)
    p.hv(x0, top * 0.28, K.k + 0.03)
    p.close()
    return Glyph([p], "D", "D")


@glyph("r")
def r_(K):
    t, h = K.S * 0.97, K.h
    top = K.xh
    w = t + width(K, 240, 262, 282)
    cut = K.cut * 0.86
    y1 = top + K.ov
    ay = top * 0.94
    apex = t + (w - t) * 0.53
    yo = top * K.join_out
    apex_in = apex - 8
    yi, ki = landing(K, t, apex_in, y1 - h, yo, apex)
    p = Path(0, 0)
    head(K, p, 0, t, top, left=True, force=K.mono)
    p.line(t, yo)
    p.curve(*outer_spring(K, t, yo, apex, y1)[1:])
    crown(p, P(w, ay), 0.55, 0.24, 0.48)
    if beaked(K, lower=True):
        from_beak(p, w, ay, cut, 1, P(apex_in, y1 - h))
    else:
        p.line(w, ay - cut)
        uncrown(p, P(apex_in, y1 - h), 0.52, 0.3, 0.26)
    p.hv(t, yi, ki)
    foot(K, p, t, 0, force=K.mono)
    p.close()
    return Glyph([p], "S", "D")


@glyph("s")
def s(K):
    w = width(K, 340, 398, 392)
    return Glyph(
        [ess(K, 0, w, -K.ov, K.xh + K.ov, K.t * 1.08, K.T * 0.93, K.S * 0.98, K.h, K.hb, K.cut * 0.86, beaked(K, lower=True))],
        "r",
        "r"
    )


# ------------------------------------------------------------------------------ diagonals


def diagonal_widths(K):
    """Horizontal cuts of the light and stressed diagonals."""
    return K.t * 1.10, K.T * 0.97


@glyph("v")
def v(K):
    thin, heavy = diagonal_widths(K)
    W = width(K, 444, 484, 470)
    if K.display or K.sans:
        thin, heavy = thin * 0.95, heavy * 0.91
        W += K.w(14, 26)
    top = K.xh
    b0 = (W - heavy) * 0.5 - thin * 0.12
    b1 = b0 + heavy * 1.08
    left = diagonal(0, thin, top, b0, b0 + thin, 0)
    right = diagonal(W - heavy, W, top, b1 - heavy, b1, 0)
    p = diag_start(K, left[0], top)
    diag_head(K, p, left[0], left[1], top)
    p.line(*meet(left[1], right[0]))
    diag_head(K, p, right[0], right[1], top)
    p.line(b1, 0)
    p.line(b0, 0)
    p.close()
    return Glyph([p], "D", "D")


@glyph("w")
def w_(K):
    thin, heavy = diagonal_widths(K)
    open_w = K.display or K.sans
    thin, heavy = thin * (0.90 if open_w else 0.92), heavy * (0.85 if open_w else 0.90)
    top = K.xh
    W = width(K, 784 if open_w else 696, 890 if open_w else 752, 560)
    s1 = (0, thin, W * 0.245, W * 0.245 + thin)
    s2 = (W * 0.5 - heavy * 0.62, W * 0.5 + heavy * 0.38, W * 0.245, W * 0.245 + max(heavy, thin + 6))
    s3 = (W * 0.5 - thin * 0.62, W * 0.5 + thin * 0.38, W * 0.73, W * 0.73 + thin)
    s4 = (W - heavy, W, W * 0.73, W * 0.73 + max(heavy, thin + 6))
    a, b, c, d = (diagonal(s[0], s[1], top, s[2], s[3], 0) for s in (s1, s2, s3, s4))
    apex_l = min(s2[0], s3[0])
    apex_r = max(s2[1], s3[1])
    p = diag_start(K, a[0], top)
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


@glyph("x")
def x(K):
    thin, heavy = diagonal_widths(K)
    W = width(K, 430, 478, 470)
    top = K.xh
    a = (W * 0.02, W * 0.02 + thin * 1.04, W - thin * 1.04, W)
    b = (W - heavy, W, 0, heavy)
    return Glyph([cross_strokes(a, b, 0, top, None if K.italic else K)], "D", "D")


def y_outline(K, W, thin, heavy, top, bottom_y, p=None):
    """v whose stressed stroke runs on below the baseline and turns into a cut terminal."""
    foot_x = (W - heavy) * 0.5 - thin * 0.20
    right = diagonal(W - heavy, W, top, foot_x - heavy * 0.06, foot_x + heavy * 0.96, 0)
    left = diagonal(0, thin, top, foot_x + heavy * 0.02, foot_x + heavy * 0.02 + thin, 0)
    p = diag_start(K, left[0], top)
    diag_head(K, p, left[0], left[1], top)
    p.line(*meet(left[1], right[0]))
    diag_head(K, p, right[0], right[1], top)
    ya = K.desc * 0.46
    p.line(x_on(right[1], ya), ya)
    cut = K.cut * 0.86
    tip = x_on(right[0], 0) - width(K, 196, 208, 190)
    end = P(tip, K.desc * 0.80)
    p.curve(
        P(x_on(right[1], ya - 70), ya - 70),
        P(x_on(right[1], K.desc + 40) - heavy * 0.35, K.desc - K.ov),
        P(x_on(right[0], K.desc * 0.5) - heavy * 0.2, K.desc - K.ov),
    )
    crown(p, end, 0.55, 0.2, 0.55)
    p.line(tip, K.desc * 0.80 + cut)
    yb = K.desc + K.hb * 1.05
    corner = P(x_on(right[0], yb), yb)
    turn = P(corner.real - 74, yb)
    rise = P(x_on(right[0], yb + 118), yb + 118)
    uncrown(p, turn, 0.45, 0.24, 0.5)
    p.curve(lerp(turn, corner, 0.62), lerp(rise, corner, 0.55), rise)
    p.line(*meet(right[0], left[0]))
    p.close()
    return p


@glyph("y")
def y(K):
    thin, heavy = diagonal_widths(K)
    W = width(K, 444, 484, 470)
    return Glyph([y_outline(K, W, thin, heavy, K.xh, K.desc)], "D", "D")


@glyph("z")
def z(K):
    thin, heavy = diagonal_widths(K)
    h, hb = K.h, K.hb
    top = K.xh
    W = width(K, 392, 432, 420)
    cut = heavy * 1.14
    beak = K.cut * 0.92
    p = Path(14, top)
    p.line(W - 10, top)
    p.line(cut, hb)
    if K.sans or K.mono:
        p.line(W, hb)
    else:
        p.line(W - beak, hb)
        p.curve(P(W - beak * 0.45, hb), P(W - beak * 0.12, hb + beak * 0.45), P(W, hb + beak * 0.82))
    p.line(W, 0)
    p.line(0, 0)
    p.line(W - 10 - cut, top - h)
    if not (K.sans or K.mono):
        p.line(14 + beak, top - h)
        p.curve(P(14 + beak * 0.45, top - h), P(14 + beak * 0.12, top - h - beak * 0.45), P(14, top - h - beak * 0.82))
    else:
        p.line(14, top - h)
    p.close()
    return Glyph([p], "r", "r")


@glyph("k")
def k(K):
    t = K.t
    thin, heavy = diagonal_widths(K)
    top = K.xh
    W = width(K, 430, 476, 452)
    low, high = top * 0.235, top * 0.235 + thin * 1.5
    tip = (W - heavy * 0.32 - thin * 1.04, W - heavy * 0.32)
    lower = line_through(P(t, low), P(tip[1], top))
    root = t + (tip[1] - t) * 0.27
    leg_left = line_through(P(root, y_on(lower, root)), P(W - heavy, 0))
    split = root + heavy * 0.96
    leg_right = line_through(P(split, y_on(lower, split)), P(W, 0))
    p = Path(0, 0)
    head(K, p, 0, t, K.asc, left=True, force=K.mono)
    p.line(t, high)
    diag_head(K, p, line_through(P(t, high), P(tip[0], top)), lower, top)
    p.line(*meet(lower, leg_right))
    diag_foot(K, p, leg_right, leg_left)
    p.line(*meet(leg_left, lower))
    p.line(t, low)
    foot(K, p, t, 0, force=K.mono, right=False)
    p.close()
    return Glyph([p], "S", "D")
