"""Letters beyond A to Z. Where a bar or slash has to cross a letter it is merged into the
outline; everything else is drawn as one shape like the rest of the alphabet."""

from .geom import P, unit
from .lower import LOWER, a_shape, b_width, counter, round_width, width
from .ops import combine
from .path import Path, poly, rect
from .shapes import BOWL_LOW, BOWL_OUT, Glyph, bowl, bowl_on_stem, crown, foot, head, serif_size, uncrown
from .upper import UPPER, arm_bottom, arm_top, capw, heavy, light, lone, two_points, x_on, y_on

EXTRA = {}


def glyph(ch):
    def keep(fn):
        EXTRA[ch] = fn
        return fn

    return keep


def slash_stroke(x0, y0, x1, y1, w):
    """A straight stroke between two points, cut level at both ends."""
    return poly((x0 - w / 2, y0), (x1 - w / 2, y1), (x1 + w / 2, y1), (x0 + w / 2, y0))


@glyph("\u0131")
def dotlessi(K):
    g = LOWER["i"](K)
    return Glyph(g.paths[:1], g.l, g.r)


@glyph("\u0237")
def dotlessj(K):
    g = LOWER["j"](K)
    return Glyph(g.paths[:1], g.l, g.r)


@glyph("\u00df")
def germandbls(K):
    """A light stem that turns over into two stressed bellies."""
    t, T, h, hb = K.t * 1.04, K.T * 0.96, K.h, K.hb
    W = 444 if K.mono else K.w(468, 516)
    asc, xh = K.asc, K.xh
    cut = K.cut * 0.9
    waist = asc * 0.545
    Wu = W * 0.90
    yu = asc * 0.765
    yl = xh * 0.54
    xm = t + (Wu - t) * 0.46
    xb = t + (W - t) * 0.40
    ex = t + (W - t) * 0.10
    ey = xh * 0.085
    p = Path(0, 0)
    head(K, p, 0, 0, 0)
    p.line(0, asc * 0.70)
    p.curve(P(0, asc * 0.92), P(xm * 0.50, asc + K.ov), P(xm + 6, asc + K.ov))
    p.hv(Wu, yu, K.k + 0.04)
    p.curve(P(Wu, asc * 0.665), P(Wu * 0.88, asc * 0.605), P(Wu * 0.77, waist + h * 0.35))
    p.curve(P(W * 0.92, waist - h * 0.45), P(W, xh * 0.86), P(W, yl))
    p.curve(P(W, yl * 0.42), P(W * 0.83, -K.ov), P(xb + 16, -K.ov))
    crown(p, P(ex, ey), 0.55, 0.2, 0.55)
    p.line(ex, ey + cut)
    uncrown(p, P(xb + 6, -K.ov + hb), 0.55, 0.2, 0.55)
    p.curve(P(W - T * 1.3, -K.ov + hb), P(W - T, yl * 0.45), P(W - T, yl))
    p.curve(P(W - T, xh * 0.80), P(W * 0.68, waist - h * 1.05), P(xm - 4, waist - h * 0.55))
    p.line(xm - 4, waist + h * 0.45)
    p.curve(P(Wu - T * 0.96, waist + h * 1.3), P(Wu - T * 0.92, yu - 70), P(Wu - T * 0.92, yu))
    p.vh(xm - 6, asc + K.ov - h, K.k + 0.02)
    p.curve(P(t + (xm - t) * 0.34, asc + K.ov - h), P(t, asc * 0.87), P(t, asc * 0.70))
    foot(K, p, t, 0, right=False)
    p.close()
    return Glyph([p], "S", "r")


@glyph("\u00fe")
def thorn(K):
    t = K.t
    W = b_width(K)
    top = K.xh
    join, low = top * BOWL_OUT, top * BOWL_LOW * 1.2
    outline, counter_ = bowl_on_stem(K, t, W - t, K.T, join, low)
    p = Path(0, K.desc)
    head(K, p, 0, t, K.asc, left=True)
    p.line(t, join)
    outline(p)
    foot(K, p, t, 0, K.desc)
    p.close()
    return Glyph([p, counter_], "S", "R")


@glyph("\u00de")
def Thorn(K):
    W, cap, h = capw(K, "P"), K.cap, K.h
    t, T = light(K), heavy(K)
    y_hi, y_lo = cap * (0.76 if K.serif else 0.80), max(cap * 0.20, K.h * 2.6 + 6 if K.serif else 0)
    xm = t + (W - t) * 0.46
    ym = (y_hi + y_lo) / 2
    p = Path(0, 0)
    head(K, p, 0, t, cap, left=True, right=True)
    p.line(t, y_hi)
    p.line(xm, y_hi)
    p.hv(W, ym, K.k + 0.04)
    p.vh(xm, y_lo, K.k + 0.04)
    p.line(t, y_lo)
    foot(K, p, t, 0)
    p.close()
    q = Path(t, y_lo + h)
    q.line(t, y_hi - h).line(xm - 10, y_hi - h).hv(W - T, ym, K.k + 0.04).vh(xm - 10, y_lo + h, K.k + 0.04)
    q.close()
    return Glyph([p, q], "S", "r")


@glyph("\u00f0")
def eth(K):
    """An o whose stressed side runs on up and turns back, with a bar across it."""
    w = round_width(K)
    t, T, h, hb = K.t * 1.02, K.T * 1.02, K.h, K.hb
    xh, asc = K.xh, K.asc
    cy = xh * 0.50
    cx = w * 0.49
    cut = K.cut * 0.9
    ex, ey = w * 0.20, asc * 0.955
    p = Path(0, cy)
    p.vh(cx, xh + K.ov * 0.6, K.k)
    p.curve(P(cx + w * 0.16, xh + K.ov * 0.6), P(w - T * 0.90, xh * 0.93), P(w - T * 0.96, xh * 0.90))
    p.curve(P(w - T * 1.20, asc * 0.83), P(w * 0.46, asc * 0.93), P(ex, ey - cut))
    p.line(ex, ey)
    p.curve(P(w * 0.62, asc * 1.04), P(w, xh * 1.14), P(w, cy))
    p.vh(cx, -K.ov, K.k)
    p.hv(0, cy, K.k)
    p.close()
    il, ir, it, ib = t, w - T, xh + K.ov - h * 1.05, -K.ov + hb
    icx, icy = (il + ir) / 2, (it + ib) / 2
    q = Path(il, icy)
    q.vh(icx, it, K.k + 0.02).hv(ir, icy, K.k + 0.02).vh(icx, ib, K.k + 0.02).hv(il, icy, K.k + 0.02)
    q.close()
    bar = slash_stroke(w * 0.34, asc * 0.775, w * 0.80, asc * 0.945, h * 1.5)
    return Glyph(combine([[p, q], [bar]]), "R", "R")


def crossed(K, glyph_, bars, l=None, r=None):
    paths = combine([glyph_.paths] + [[b] for b in bars])
    return Glyph(paths, glyph_.l if l is None else l, glyph_.r if r is None else r)


@glyph("\u0111")
def dcroat(K):
    g = LOWER["d"](K)
    W = b_width(K)
    y = K.xh + (K.asc - K.xh) * 0.50
    bar = rect(W - K.T - 96, y - K.h / 2, W + 52, y + K.h / 2)
    return crossed(K, g, [bar])


@glyph("\u00d0")
def Eth(K):
    g = UPPER["D"](K)
    y = K.cap * 0.50
    bar = rect(-K.w(64, 70), y - K.h / 2, light(K) + K.w(150, 160), y + K.h / 2)
    return crossed(K, g, [bar], "D")


@glyph("\u0110")
def Dcroat(K):
    return Eth(K)


@glyph("\u00f8")
def oslash(K):
    w = round_width(K)
    g = LOWER["o"](K)
    bar = slash_stroke(w * 0.10, -K.ov - 52, w * 0.90, K.xh + K.ov + 52, K.h * 1.12)
    return crossed(K, g, [bar])


@glyph("\u00d8")
def Oslash(K):
    w = capw(K, "O")
    g = UPPER["O"](K)
    bar = slash_stroke(w * 0.11, -K.ov - 54, w * 0.89, K.cap + K.ov + 54, K.h * 1.18)
    return crossed(K, g, [bar])


@glyph("\u0142")
def lslash(K):
    g = LOWER["l"](K)
    S = K.S
    mid = S / 2
    y = K.asc * 0.47
    reach = S * 0.5 + 74
    bar = poly(
        (mid - reach, y - 56), (mid - reach, y - 56 + K.h * 1.08), (mid + reach, y + 56 + K.h * 1.08), (mid + reach, y + 56)
    )
    shift = 0 if K.mono else 0
    return crossed(K, g, [bar], "D", "D" if not K.mono else "S")


@glyph("\u0141")
def Lslash(K):
    g = UPPER["L"](K)
    S = lone(K)
    mid = S / 2
    y = K.cap * 0.47
    reach = S * 0.5 + 82
    bar = poly(
        (mid - reach, y - 66), (mid - reach, y - 66 + K.h * 1.1), (mid + reach, y + 66 + K.h * 1.1), (mid + reach, y + 66)
    )
    return crossed(K, g, [bar], "D")


# ------------------------------------------------------------------------------ ligatures


def e_counter(K, x0, x1, y_apex, bar_hi, T, lean=18):
    cx = x0 + (x1 - x0) * 0.50
    q = Path(x0, bar_hi)
    q.vh(cx - lean * 0.5, y_apex, K.k + 0.02)
    q.hv(x1 - T, bar_hi, K.k + 0.05)
    return q.close()


@glyph("\u00e6")
def ae(K):
    t, T, h, hb = K.t, K.T, K.h, K.hb
    S = K.S * 0.98
    xh = K.xh
    y1, y0 = xh + K.ov, -K.ov
    wa = 300 if K.mono else K.w(352, 396)
    we = 286 if K.mono else K.w(380, 412)
    T_e = T * 0.96
    if K.mono:
        t, T, S, T_e = t * 0.84, T * 0.84, S * 0.82, T * 0.82
        h, hb = h * 0.9, hb * 0.9
    xm = wa - S
    W = xm + S + we - (0 if K.mono else 40)
    bar_lo = xh * 0.485
    bar_hi = bar_lo + h * 1.04
    bar_a = xh * 0.55
    cut = K.cut * 0.86
    ax, ay = wa * 0.05, xh * 0.88
    ex = xm + (W - xm) * 0.54
    bx, by = W - 8, xh * 0.15
    mid = xm + S * 0.5
    p = Path(W, bar_lo)
    p.line(W, xh * 0.52)
    p.vh(ex, y1, K.k + 0.02)
    p.curve(P(ex - (ex - mid) * 0.52, y1), P(mid + 6, xh * 0.94), P(mid, xh * 0.84))
    p.curve(P(mid - 8, xh * 0.94), P(wa * 0.74, y1), P(wa * 0.51, y1))
    crown(p, P(ax, ay), 0.55, 0.2, 0.55)
    p.line(ax, ay - cut)
    uncrown(p, P(wa * 0.50, y1 - h), 0.55, 0.2, 0.55)
    p.hv(xm, xh * 0.66, K.k + 0.02)
    p.line(xm, bar_a + h * 0.5)
    p.line(wa * 0.50, bar_a + h * 0.5)
    p.hv(0, xh * 0.25, K.k + 0.02)
    p.vh(wa * 0.44, y0, K.k + 0.02)
    p.curve(P(wa * 0.66, y0), P(mid - 10, xh * 0.04), P(mid, xh * 0.14))
    p.curve(P(mid + 12, xh * 0.03), P(mid + (ex - mid) * 0.46, y0), P(ex, y0))
    crown(p, P(bx, by), 0.55, 0.2, 0.55)
    p.line(bx, by + cut)
    uncrown(p, P(ex - 2, y0 + hb), 0.55, 0.2, 0.55)
    p.hv(xm + S, bar_lo, K.k)
    p.close()
    bowl_ = Path(xm, bar_a - h * 0.5)
    bowl_.arc(P(t, xh * 0.245), unit(P(-1, -0.02)), P(0, -1), 0.6)
    bowl_.vh(wa * 0.43, y0 + hb, K.k + 0.02)
    bowl_.arc(P(xm, xh * 0.20), P(1, 0), unit(P(0.70, 0.71)), 0.55)
    bowl_.close()
    return Glyph([p, bowl_, e_counter(K, xm + S, W, y1 - h, bar_hi, T_e)], "r", "r")


@glyph("\u0153")
def oe(K):
    t, T, h, hb = K.t, K.T, K.h, K.hb
    S = K.S * 0.98
    xh = K.xh
    y1, y0 = xh + K.ov, -K.ov
    wo = 318 if K.mono else K.w(420, 462)
    we = 290 if K.mono else K.w(380, 412)
    T_e = T * 0.96
    if K.mono:
        t, T, S, T_e = t * 0.84, T * 0.84, S * 0.82, T * 0.82
        h, hb = h * 0.9, hb * 0.9
    xm = wo - S
    W = xm + S + we - (0 if K.mono else 36)
    bar_lo = xh * 0.485
    bar_hi = bar_lo + h * 1.04
    cut = K.cut * 0.86
    ex = xm + (W - xm) * 0.54
    bx, by = W - 8, xh * 0.15
    mid = xm + S * 0.5
    cx = wo * 0.47
    cy = xh * 0.50
    p = Path(W, bar_lo)
    p.line(W, xh * 0.52)
    p.vh(ex, y1, K.k + 0.02)
    p.curve(P(ex - (ex - mid) * 0.52, y1), P(mid + 6, xh * 0.94), P(mid, xh * 0.86))
    p.curve(P(mid - 8, xh * 0.96), P(cx + (mid - cx) * 0.55, y1), P(cx, y1))
    p.hv(0, cy, K.k)
    p.vh(cx, y0, K.k)
    p.curve(P(cx + (mid - cx) * 0.55, y0), P(mid - 8, xh * 0.04), P(mid, xh * 0.14))
    p.curve(P(mid + 8, xh * 0.04), P(mid + (ex - mid) * 0.46, y0), P(ex, y0))
    crown(p, P(bx, by), 0.55, 0.2, 0.55)
    p.line(bx, by + cut)
    uncrown(p, P(ex - 2, y0 + hb), 0.55, 0.2, 0.55)
    p.hv(xm + S, bar_lo, K.k)
    p.close()
    icx = (t + xm) / 2
    o_ = Path(t, cy)
    o_.vh(icx, y1 - h, K.k + 0.02).hv(xm, cy, K.k + 0.02).vh(icx, y0 + hb, K.k + 0.02).hv(t, cy, K.k + 0.02)
    o_.close()
    return Glyph([p, o_, e_counter(K, xm + S, W, y1 - h, bar_hi, T_e)], "R", "r")


@glyph("\u00c6")
def AE(K):
    cap, h, hb = K.cap, K.h, K.hb
    S = lone(K) * (0.86 if K.mono else 1.0)
    W = 560 if K.mono else capw(K, "E") + K.w(372, 392)
    xs = (246 if K.mono else W - capw(K, "E") - 16)
    lt = light(K) * (0.94 if K.mono else 1.04)
    top_x = xs - (20 if K.mono else 26)
    ol = two_points((0, 0), (top_x, cap))
    il = two_points((lt, 0), (top_x + lt, cap))
    mid = cap * 0.515
    yb = cap * 0.25
    p = Path(0, 0)
    if K.serif:
        sh, _, sl, sr = serif_size(K)
        p = Path(x_on(ol, sh), sh)
    p.line(top_x, cap)
    arm_top(K, p, W - 4, cap, h)
    p.line(xs + S, cap - h)
    p.line(xs + S, mid + h / 2)
    p.line(W * 0.94, mid + h / 2)
    p.line(W * 0.94, mid - h / 2)
    p.line(xs + S, mid - h / 2)
    p.line(xs + S, hb)
    arm_bottom(K, p, W + 4, 0, hb)
    p.line(xs, 0)
    p.line(xs, yb)
    p.line(x_on(il, yb), yb)
    if K.serif:
        sh, _, sl, sr = serif_size(K)
        p.line(x_on(il, sh), sh)
        p.line(x_on(il, sh) + sr * 0.8, sh)
        p.line(x_on(il, sh) + sr * 0.8, 0)
        p.line(x_on(ol, sh) - sl * 0.9, 0)
        p.line(x_on(ol, sh) - sl * 0.9, sh)
    else:
        p.line(lt, 0)
    p.close()
    q = Path(x_on(il, yb + h), yb + h)
    q.line(xs, y_on(il, xs))
    q.line(xs, yb + h)
    q.close()
    return Glyph([p, q], "D", "r")


@glyph("\u0152")
def OE(K):
    cap, h, hb = K.cap, K.h, K.hb
    t, S = light(K), lone(K) * (0.86 if K.mono else 1.0)
    y0, y1 = -K.ov, cap + K.ov
    W = 560 if K.mono else capw(K, "E") + K.w(424, 448)
    xs = 252 if K.mono else W - capw(K, "E") - 16
    xo = xs * 0.86
    cy = cap / 2
    mid = cap * 0.515
    p = Path(0, cy)
    p.vh(xo, y1, K.k)
    p.curve(P(xo + (xs - xo) * 0.5, y1), P(xs - 4, cap), P(xs + 6, cap))
    arm_top(K, p, W - 4, cap, h)
    p.line(xs + S, cap - h)
    p.line(xs + S, mid + h / 2)
    p.line(W * 0.94, mid + h / 2)
    p.line(W * 0.94, mid - h / 2)
    p.line(xs + S, mid - h / 2)
    p.line(xs + S, hb)
    arm_bottom(K, p, W + 4, 0, hb)
    p.line(xs + 6, 0)
    p.curve(P(xs - 4, 0), P(xo + (xs - xo) * 0.5, y0), P(xo, y0))
    p.hv(0, cy, K.k)
    p.close()
    q = Path(t, cy)
    q.vh(xo + 8, cap - h, K.k + 0.02)
    q.line(xs, cap - h)
    q.line(xs, hb)
    q.line(xo + 8, hb)
    q.hv(t, cy, K.k + 0.02)
    q.close()
    return Glyph([p, q], "R", "r")


@glyph("\u0192")
def florin(K):
    T, h = K.S, K.h
    s = width(K, 190, 196, 190)
    top, asc, desc = K.xh, K.asc, K.desc
    x0, x1 = s, s + T
    over = width(K, 114, 110, 130)
    cut = K.cut * 0.9
    tip = x1 + over
    cross = width(K, 100, 100, 118)
    ex = x0 - width(K, 150, 154, 150)
    p = Path(x0, top - h)
    p.line(x0 - cross * 0.8, top - h)
    p.line(x0 - cross * 0.8, top)
    p.line(x0, top)
    p.line(x0, asc - 140)
    p.vh(x1 + over * 0.34, asc + K.ov, K.k + 0.05)
    crown(p, P(tip, asc - 30), 0.55, 0.2, 0.55)
    p.line(tip, asc - 30 - cut)
    uncrown(p, P(x1 + over * 0.40, asc + K.ov - h * 1.12), 0.55, 0.2, 0.55)
    p.hv(x1, asc - 166, K.k + 0.02)
    p.line(x1, top)
    p.line(x1 + cross, top)
    p.line(x1 + cross, top - h)
    p.line(x1, top - h)
    p.line(x1, desc + 140)
    p.vh(x0 - (x0 - ex) * 0.34, desc - K.ov, K.k + 0.05)
    crown(p, P(ex, desc + 34), 0.55, 0.2, 0.55)
    p.line(ex, desc + 34 + cut)
    uncrown(p, P(x0 - (x0 - ex) * 0.40, desc - K.ov + h * 1.12), 0.55, 0.2, 0.55)
    p.hv(x0, desc + 166, K.k + 0.02)
    p.close()
    return Glyph([p], "D", "D")


@glyph("\u00b5")
def micro(K):
    g = LOWER["u"](K)
    t = K.t
    stem = rect(0, K.desc, t, K.xh * 0.46)
    return Glyph(combine([g.paths, [stem]]), "S", "S")
