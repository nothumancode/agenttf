"""The italics. The lowercase is drawn again as a running hand: a single-storey a, an f that
falls below the line, a looped k, and stems that leave with a turned stroke cut upright. The
slant is applied to these drawings, never to the upright ones; capitals and figures are sloped
with the rest."""

from .extra import EXTRA
from .geom import P
from .lower import LOWER, counter, descender_hook, j_reach, tittle, width
from .ops import combine
from .path import Path, poly, rect
from .shapes import Glyph, crown, foot, landing, outer_spring, shoulder, uncrown

ITALIC = {}



def glyph(ch):
    def keep(fn):
        ITALIC[ch] = fn
        return fn

    return keep


def low_spring(K):
    """A running hand leaves the stem lower than an upright one."""
    return K.join_out - (0.06 if K.display else 0.035)


def cursive(K):
    """Display and Serif take an entry stroke; Sans and Mono start their stems square."""
    return K.display or K.serif


def inner(K):
    c = counter(K)
    return c if K.mono else c * 0.93


def span(K):
    return K.t + inner(K) + K.T


def terminal(K):
    return K.cut * (0.86 if not K.sans else 0.96)


def nib(K):
    """The upright cut that begins and ends a running stroke: a hairline, never a knob."""
    return max(K.h * (0.70 if cursive(K) else 0.84), 26)


def reach(K):
    """How far an exit stroke travels past its stem."""
    if K.mono:
        return 66
    return {"display": 104, "serif": 92, "sans": 62}[K.family] + (K.T - 100) * 0.20


# ------------------------------------------------------------------------------ the way in and the way out


def entry_out(K, long=1.0):
    """How far an entry stroke reaches left of its stem."""
    return (76 if K.display else 66) * long + (K.T - 100) * 0.10 if cursive(K) else 0.0


def entry(K, p, x0, x1, y, long=1.0):
    """The one way in. From the left edge of a stem (current x = x0): a stroke that starts at a
    hairline cut and climbs into a sloped head, hollow underneath."""
    if not cursive(K):
        p.line(x0, y)
        p.line(x1, y)
        return p
    out = entry_out(K, long)
    e = nib(K)
    low = y - K.xh * 0.25
    join = y - K.xh * 0.15
    w = x1 - x0
    rise = y - low - e
    p.line(x0, join)
    p.curve(P(x0 - out * 0.22, join - (join - low) * 0.62), P(x0 - out * 0.62, low + 1), P(x0 - out, low))
    p.line(x0 - out, low + e)
    p.curve(P(x0 - out * 0.45, low + e + rise * 0.34), P(x0 + w * 0.14, y + K.ov * 0.6), P(x0 + w * 0.66, y + K.ov))
    p.curve(P(x0 + w * 0.89, y + K.ov), P(x1, y + 3), P(x1, y - 20))
    return p


def way_out(K, x1, y, run):
    """The points of the one way out: the tip, where each edge of the turn lies lowest, and the
    handles of the two edges as they run to the tip. Display and Serif lift into a hairline
    cut; Sans and Mono end level, in one short turn cut as deep as their upright t."""
    run = reach(K) if run is None else run
    over = P(x1 + run * (0.48 if cursive(K) else 0.50), y + K.hb - K.ov)
    if cursive(K):
        e = nib(K)
        top = y + K.xh * 0.17
        under = P(x1 + run * 0.26, y - K.ov)
        tip_hi, tip_lo = P(x1 + run, top), P(x1 + run, top - e)
        above = P(x1 + run * 0.72, over.imag), P(x1 + run - max(run * 0.14, e * 0.34), top - e * 0.45)
        below = P(x1 + run * 0.80, y + (top - e - y) * 0.32), P(x1 + run * 0.60, under.imag)
    else:
        under = P(x1 + run * 0.40, y - K.ov)
        tip_hi, tip_lo = P(x1 + run, over.imag - run * 0.07), P(x1 + run, under.imag)
        span = tip_hi.real - over.real
        above = P(over.real + span * 0.55, over.imag), P(tip_hi.real - span * 0.18, tip_hi.imag + (over.imag - tip_hi.imag) * 0.5)
        below = P(tip_lo.real - run * 0.20, under.imag), P(under.real + run * 0.20, under.imag)
    return tip_hi, tip_lo, over, under, above, below


def leave(K, p, x1, x0, y=0.0, run=None, back=0.28):
    """Moving down the right edge of a stem at x1: the stem turns along the line, thins, and
    ends at a hairline cut. It returns to the left edge x0 at `back` of the x-height."""
    tip_hi, tip_lo, over, under, above, below = way_out(K, x1, y, run)
    if p.cur.imag > y + K.xh * 0.25:
        p.line(x1, y + K.xh * 0.24)
    p.vh(over.real, over.imag, K.k + 0.02)
    p.curve(above[0], above[1], tip_hi)
    p.line(tip_lo)
    p.curve(below[0], below[1], under)
    p.hv(x0, y + K.xh * back, K.k + 0.03)
    return p


def leave_back(K, p, x0, x1, y=0.0, run=None):
    """The same way out, reached down the left edge x0 and left up the right edge x1."""
    tip_hi, tip_lo, over, under, above, below = way_out(K, x1, y, run)
    if p.cur.imag > y + K.xh * 0.28:
        p.line(x0, y + K.xh * 0.28)
    p.vh(under.real, under.imag, K.k + 0.03)
    p.curve(below[1], below[0], tip_lo)
    p.line(tip_hi)
    p.curve(above[1], above[0], over)
    p.hv(x1, y + K.xh * 0.24, K.k + 0.02)
    return p


# ------------------------------------------------------------------------------ lone stems


def stem_up(K, height, run=None, hooked=True):
    """A lone stem with an entry at the x-height (or a plain ascender) and a turned exit."""
    T = K.S
    p = Path(0, K.xh * 0.3)
    if height <= K.xh:
        entry(K, p, 0, T, height)
    else:
        p.line(0, height)
        p.line(T, height)
    if hooked:
        leave(K, p, T, 0, run=run)
    else:
        foot(K, p, T, 0, left=False, right=False)
    return p.close()


@glyph("i")
def i(K):
    T = K.S
    p = stem_up(K, K.xh, run=reach(K) * (1.5 if K.mono else 1.0))
    return Glyph([p, tittle(K, T / 2)], "i" if cursive(K) else "S", "r", anchor=T / 2)


@glyph("\u0131")
def dotlessi(K):
    g = i(K)
    return Glyph(g.paths[:1], g.l, g.r, anchor=g.anchor)


@glyph("l")
def l(K):
    T = K.S
    p = stem_up(K, K.asc, run=reach(K) * (1.7 if K.mono else 1.0))
    return Glyph([p], "S", "r", anchor=T / 2)


@glyph("j")
def j(K):
    T = K.S
    p = Path(0, K.desc * 0.24)
    entry(K, p, 0, T, K.xh)
    descender_hook(K, p, T, 0, reach=j_reach(K))
    p.close()
    left = ("i", -entry_out(K)) if cursive(K) else ("S", None)
    return Glyph([p, tittle(K, T / 2)], left, "S", anchor=T / 2)


@glyph("\u0237")
def dotlessj(K):
    g = j(K)
    return Glyph(g.paths[:1], g.l, g.r, anchor=g.anchor)


# ------------------------------------------------------------------------------ arches


def arched(K, height):
    t, T, c = K.t, K.T, inner(K)
    W = t + c + T
    p = Path(0, 0)
    if height > K.xh:
        p.line(0, height)
        p.line(t, height)
    else:
        entry(K, p, 0, t, height)
    shoulder(
        K, p, t, W, W - T, t + (W - t) * 0.57, t + c * 0.62, spring=low_spring(K),
        end=lambda K, p, x1, x0: leave(K, p, x1, x0),
    )
    foot(K, p, t, 0, left=False, right=False)
    p.close()
    return p, W


@glyph("n")
def n(K):
    p, W = arched(K, K.xh)
    return Glyph([p], "i" if cursive(K) else "S", "r", anchor=W * 0.52)


@glyph("h")
def h_(K):
    p, W = arched(K, K.asc)
    return Glyph([p], "S", "r", anchor=W * 0.50)


@glyph("m")
def m(K):
    t, T, mid = K.t, K.T, K.S
    if K.mono:
        t, T, mid = t * 0.90, T * 0.86, mid * 0.84
        W = K.w(496, 524)
        c = (W - t - mid - T) / 2
    else:
        c = inner(K) * 0.82
        W = t + c * 2 + mid + T
    top = K.xh
    x1 = t + c
    x2 = x1 + mid
    x3 = x2 + c
    yt = top + K.ov
    yo = top * low_spring(K)
    yc = top * (low_spring(K) - 0.045)
    a_apex, a_in = t + (x2 - t) * 0.57, t + c * 0.62
    b_apex, b_in = x2 + (W - x2) * 0.57, x2 + c * 0.62
    ya, ka = landing(K, t, a_in, yt - K.h, yo, a_apex)
    yb, kb = landing(K, x2, b_in, yt - K.h, yc, b_apex)
    p = Path(0, 0)
    entry(K, p, 0, t, top, 0.9)
    p.line(t, yo)
    p.curve(*outer_spring(K, t, yo, a_apex, yt)[1:])
    p.hv(x2, yc, K.k)
    p.curve(*outer_spring(K, x2, yc, b_apex, yt)[1:])
    p.hv(W, top * 0.60, K.k + 0.02)
    leave(K, p, W, x3, run=reach(K) * (0.6 if K.mono else 1.0))
    p.line(x3, top * 0.60)
    p.vh(b_in, yt - K.h, K.k)
    p.hv(x2, yb, kb)
    foot(K, p, x2, x1, left=False, right=False)
    p.line(x1, top * 0.60)
    p.vh(a_in, yt - K.h, K.k)
    p.hv(t, ya, ka)
    foot(K, p, t, 0, left=False, right=False)
    p.close()
    return Glyph([p], "i" if cursive(K) else "S", "r", anchor=W * 0.52)


@glyph("u")
def u(K):
    t, T, c = K.t, K.T, inner(K)
    W = t + c + T
    top = K.xh
    xs = W - T
    y_in = top * 0.30
    apex_in = t + c * 0.48
    p = Path(0, top * 0.36)
    entry(K, p, 0, t, top)
    p.line(t, top * 0.36)
    p.vh(apex_in, -K.ov + K.hb, K.k + 0.02)
    p.curve(P(apex_in + (xs - apex_in) * 0.62, -K.ov + K.hb), P(xs, y_in * 0.75), P(xs, y_in + 30))
    p.line(xs, top)
    p.line(W, top)
    leave(K, p, W, xs, back=0.15)
    p.curve(P(xs - c * 0.16, top * 0.02), P(xs - c * 0.40, -K.ov), P(apex_in - 10, -K.ov))
    p.hv(0, top * 0.36, K.k + 0.02)
    p.close()
    return Glyph([p], "i" if cursive(K) else "S", "r", anchor=W * 0.48)


@glyph("\u00b5")
def micro(K):
    g = u(K)
    stem_ = rect(0, K.desc, K.t, K.xh * 0.40)
    return Glyph(combine([g.paths, [stem_]]), "S", "r", anchor=g.anchor)


@glyph("r")
def r_(K):
    t, h = K.S * 0.97, K.h
    top = K.xh
    w = t + width(K, 206, 228, 250)
    cut = K.cut * 0.94 if not K.sans else K.cut * 1.02
    y1 = top + K.ov
    ay = top * 0.93
    apex = t + (w - t) * 0.66
    yo = top * (low_spring(K) if cursive(K) else 0.70)
    apex_in = apex - 8
    yi, ki = landing(K, t, apex_in, y1 - h, yo, apex)
    p = Path(0, 0)
    entry(K, p, 0, t, top)
    p.line(t, yo)
    p.curve(*outer_spring(K, t, yo, apex, y1)[1:])
    crown(p, P(w, ay), 0.55, 0.2, 0.55)
    p.line(w, ay - cut)
    uncrown(p, P(apex_in, y1 - h), 0.55, 0.3, 0.45)
    p.hv(t, yi, ki)
    foot(K, p, t, 0, left=K.mono, right=K.mono, force=K.mono)
    p.close()
    return Glyph([p], "i" if cursive(K) else "S", "D", anchor=w * 0.46)


@glyph("t")
def t_(K):
    T, h = K.S, K.h
    s_ = width(K, 58, 70, 76)
    right = width(K, 100, 106, 132)
    top = K.xh
    asc = top + K.w(146, 156)
    x0, x1 = s_, s_ + T
    p = Path(x0, top - h)
    p.line(0, top - h).line(0, top).line(x0, top)
    p.line(x0, asc - T * 0.70)
    p.curve(P(x0 + T * 0.1, asc - T * 0.30), P(x1 - T * 0.15, asc - 6), P(x1, asc + 14))
    p.line(x1, top)
    p.line(x1 + right, top)
    p.line(x1 + right, top - h)
    p.line(x1, top - h)
    leave(K, p, x1, x0, run=right + 6)
    p.close()
    return Glyph([p], "D", "D", anchor=x0 + T / 2)


# ------------------------------------------------------------------------------ bowls


def italic_bowl(K, W, right_stem, height, depth=None):
    """A bowl closed on one side by a stem. With `right_stem` the stem runs from the head down
    into an exit; the bowl joins it high and low."""
    t, T, h, hb = K.t, K.T, K.h, K.hb
    top = K.xh
    xs = W - T
    y1, y0 = top + K.ov, -K.ov
    yo, yi = top * 0.80, top * 0.150
    cx = xs * 0.50
    p = Path(W, height)
    p.line(xs, height)
    p.line(xs, yo)
    p.curve(P(xs - (xs - cx) * 0.26, yo + (y1 - yo) * 0.66), P(cx + (xs - cx) * 0.50, y1), P(cx, y1))
    p.hv(0, top * 0.46, K.k + 0.01)
    p.vh(cx - 8, y0, K.k + 0.01)
    p.curve(P(cx + (xs - cx) * 0.52, y0), P(xs - (xs - cx) * 0.14, yi * 0.30), P(xs, yi))
    leave_back(K, p, xs, W)
    p.close()
    q = Path(t, top * 0.46)
    q.vh(cx + 2, y1 - h, K.k + 0.02)
    q.curve(P(cx + (xs - cx) * 0.66, y1 - h), P(xs, top * 0.74), P(xs, top * 0.52))
    q.line(xs, top * 0.34)
    q.curve(P(xs, top * 0.17), P(cx + (xs - cx) * 0.55, y0 + hb), P(cx - 6, y0 + hb))
    q.hv(t, top * 0.46, K.k + 0.02)
    q.close()
    return [p, q]


@glyph("a")
def a(K):
    W = width(K, 420, 466, 418)
    return Glyph(italic_bowl(K, W, True, K.xh), "R", "r", anchor=W * 0.48)


@glyph("d")
def d(K):
    W = width(K, 430, 478, 424)
    return Glyph(italic_bowl(K, W, True, K.asc), "R", "r", anchor=W * 0.46)


@glyph("\u0111")
def dcroat(K):
    g = d(K)
    W = width(K, 430, 478, 424)
    y = K.xh + (K.asc - K.xh) * 0.50
    bar = rect(W - K.T - 96, y - K.h / 2, W + 52, y + K.h / 2)
    return Glyph(combine([g.paths, [bar]]), g.l, g.r, anchor=g.anchor)


@glyph("b")
def b(K):
    t, T, h, hb = K.t, K.T, K.h, K.hb
    W = span(K) * 1.02
    top = K.xh
    y1, y0 = top + K.ov, -K.ov
    cx = t + (W - t) * 0.46
    join = top * 0.77
    p = Path(0, top * 0.30)
    p.line(0, K.asc)
    p.line(t, K.asc)
    p.line(t, join)
    p.curve(*outer_spring(K, t, join, cx, y1)[1:])
    p.hv(W, top * 0.50, K.k + 0.02)
    p.vh(W * 0.47, y0, K.k + 0.02)
    p.hv(0, top * 0.30, K.k + 0.04)
    p.close()
    q = Path(t, top * 0.42)
    q.line(t, top * 0.54)
    q.vh(cx - 4, y1 - h, K.k + 0.02)
    q.hv(W - T, top * 0.50, K.k + 0.02)
    q.vh(W * 0.48, y0 + hb, K.k + 0.02)
    q.curve(P(t + (W * 0.48 - t) * 0.42, y0 + hb), P(t, top * 0.20), P(t, top * 0.42))
    q.close()
    return Glyph([p, q], "S", "R", anchor=W * 0.5)


@glyph("e")
def e(K):
    """The eye is closed by a stroke that climbs, as a pen would leave it."""
    w = width(K, 408, 446, 440)
    t, T, h = K.t, K.T, K.h
    top, y0, y1 = K.xh, -K.ov, K.xh + K.ov
    low_l, low_r = top * 0.385, top * 0.545
    rise = h * 1.04
    cx = w * 0.55
    cut = terminal(K)
    bx, by = w - 6, top * 0.16
    p = Path(w, low_r)
    p.line(w, top * 0.62)
    p.vh(cx, y1, K.k + 0.02)
    p.hv(0, top * 0.45, K.k)
    p.vh(cx + 2, y0, K.k)
    crown(p, P(bx, by), 0.55, 0.2, 0.55)
    p.line(bx, by + cut)
    uncrown(p, P(cx - 2, y0 + K.hb), 0.55, 0.2, 0.55)
    p.hv(t, low_l, K.k)
    p.close()
    q = Path(t * 1.04, low_l + rise)
    q.curve(P(t * 1.3, top * 0.78), P(cx - w * 0.22, y1 - h), P(cx - 12, y1 - h))
    q.curve(P(cx + w * 0.17, y1 - h), P(w - T, top * 0.80), P(w - T, low_r + rise * 0.86))
    q.close()
    return Glyph([p, q], "R", "r", anchor=w * 0.52)


@glyph("f")
def f(K):
    """Down through the line: hooked at both ends in the text and display italics with serifs,
    cut square below in the Sans and Mono."""
    T, h = K.S, K.h
    s = width(K, 150, 156, 190)
    top, asc, desc = K.xh, K.asc, K.desc
    x0, x1 = s, s + T
    over = width(K, 112, 112, 130)
    cut = K.cut * 0.9
    tip = x1 + over
    cross = width(K, 98, 100, 116)
    left = width(K, 84, 90, 100)
    ex = x0 - width(K, 140, 146, 150)
    p = Path(x0, top - h)
    p.line(x0 - left, top - h)
    p.line(x0 - left, top)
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
    if cursive(K):
        p.line(x1, desc + 140)
        p.vh(x0 - (x0 - ex) * 0.34, desc - K.ov, K.k + 0.05)
        crown(p, P(ex, desc + 34), 0.55, 0.2, 0.55)
        p.line(ex, desc + 34 + cut)
        uncrown(p, P(x0 - (x0 - ex) * 0.40, desc - K.ov + h * 1.12), 0.55, 0.2, 0.55)
        p.hv(x0, desc + 166, K.k + 0.02)
    else:
        p.line(x1, desc)
        p.line(x0, desc + T * 0.45)
    p.close()
    return Glyph([p], ("D", x0 - left), ("D", x1 + cross), anchor=x0 + T / 2)


@glyph("k")
def k(K):
    t = K.t
    top = K.xh
    W = width(K, 414, 456, 432)
    h = K.h
    leg = K.T * 0.94
    loop_w = max(K.T * 0.76, t)
    y1 = top + K.ov
    lx = W * 0.83
    foot_x = W + leg * 0.06
    waist = top * 0.47
    p = Path(0, 0)
    p.line(0, K.asc)
    p.line(t, K.asc)
    p.line(t, top * 0.66)
    p.curve(P(t + (W - t) * 0.16, top * 0.90), P(t + (W - t) * 0.34, y1), P(W * 0.60, y1))
    p.hv(lx, top * 0.77, K.k + 0.02)
    p.curve(P(lx, top * 0.63), P(W * 0.69, top * 0.54), P(W * 0.50, waist + h * 0.40))
    p.curve(P(W * 0.78, waist * 0.98), P(foot_x, top * 0.38), P(foot_x, top * 0.22))
    leave(K, p, foot_x, foot_x - leg, run=reach(K) * 0.66, back=0.22)
    p.curve(P(foot_x - leg, waist * 0.80), P(W * 0.45, waist - h * 0.55), P(t, waist - h * 0.55))
    foot(K, p, t, 0, left=False, right=False)
    p.close()
    q = Path(t, top * 0.45)
    q.line(t, top * 0.50)
    inner_x = lx - loop_w
    crest = t + (inner_x - t) * 0.74
    q.curve(P(t + (crest - t) * 0.14, top * 0.74), P(t + (crest - t) * 0.64, y1 - h), P(crest, y1 - h))
    q.hv(inner_x, top * 0.78, K.k + 0.02)
    q.curve(P(inner_x, top * 0.63), P(t + (inner_x - t) * 0.66, top * 0.45), P(t, top * 0.45))
    q.close()
    return Glyph([p, q], "S", "D", anchor=W * 0.5)


@glyph("p")
def p_(K):
    t, T, h, hb = K.t, K.T, K.h, K.hb
    W = span(K) * 1.02
    top = K.xh
    y1, y0 = top + K.ov, -K.ov
    cx = t + (W - t) * 0.46
    join, low = top * (0.76 if cursive(K) else 0.69), top * 0.17
    p = Path(0, K.desc)
    if cursive(K):
        entry(K, p, 0, t, top)
    else:
        p.line(0, top + 40)
        p.line(t, top + 78)
    p.line(t, join)
    p.curve(*outer_spring(K, t, join, cx, y1)[1:])
    p.hv(W, top * 0.50, K.k + 0.02)
    p.vh(cx + 4, y0, K.k + 0.02)
    p.curve(P(cx - (cx - t) * 0.45, y0), P(t + (cx - t) * 0.20, low * 0.40), P(t, low))
    foot(K, p, t, 0, y=K.desc, left=cursive(K), right=cursive(K))
    p.close()
    q = Path(t, top * 0.34)
    if cursive(K):
        q.line(t, top * 0.54)
        q.vh(cx - 4, y1 - h, K.k + 0.02)
    else:
        y, k = landing(K, t, cx - 4, y1 - h, join, cx)
        q.line(t, y)
        q.curve(P(t, y + (y1 - h - y) * k), P(cx - 4 - (cx - 4 - t) * k, y1 - h), P(cx - 4, y1 - h))
    q.hv(W - T, top * 0.50, K.k + 0.02)
    q.vh(cx - 8, y0 + hb, K.k + 0.02)
    q.curve(P(t + (cx - t) * 0.40, y0 + hb), P(t, top * 0.16), P(t, top * 0.34))
    q.close()
    return Glyph([p, q], "i" if cursive(K) else "S", "R", anchor=W * 0.5)


@glyph("q")
def q_(K):
    t, T, h, hb = K.t, K.T, K.h, K.hb
    W = span(K) * 1.02
    top = K.xh
    xs = W - T
    y1, y0 = top + K.ov, -K.ov
    cx = xs * 0.52
    yo = top * 0.80
    run = reach(K) * 0.62
    p = Path(W, top)
    p.line(xs, top)
    p.line(xs, yo)
    p.curve(P(xs - (xs - cx) * 0.26, yo + (y1 - yo) * 0.66), P(cx + (xs - cx) * 0.50, y1), P(cx, y1))
    p.hv(0, top * 0.46, K.k + 0.01)
    p.vh(cx - 8, y0, K.k + 0.01)
    p.curve(P(cx + (xs - cx) * 0.52, y0), P(xs - (xs - cx) * 0.14, top * 0.05), P(xs, top * 0.15))
    leave_back(K, p, xs, W, y=K.desc, run=run)
    p.close()
    q = Path(t, top * 0.46)
    q.vh(cx + 2, y1 - h, K.k + 0.02)
    q.curve(P(cx + (xs - cx) * 0.66, y1 - h), P(xs, top * 0.74), P(xs, top * 0.52))
    q.line(xs, top * 0.34)
    q.curve(P(xs, top * 0.17), P(cx + (xs - cx) * 0.55, y0 + hb), P(cx - 6, y0 + hb))
    q.hv(t, top * 0.46, K.k + 0.02)
    q.close()
    return Glyph([p, q], "R", ("S", W), anchor=xs * 0.5)


def right_arm(p, W, T, top):
    """The last stroke of v and w: up the right side, leaning in a little, and level at the top."""
    p.curve(P(W - T, top * 0.66), P(W - T * 1.04, top * 0.84), P(W - T * 1.14, top))
    p.line(W - T * 0.14, top)
    p.curve(P(W - T * 0.03, top * 0.84), P(W, top * 0.66), P(W, top * 0.46))


@glyph("v")
def v(K):
    t, T, hb = K.t * 1.04, K.T * 0.98, K.hb
    top = K.xh
    W = width(K, 414, 454, 452)
    cx = W * 0.47
    p = Path(0, top * 0.40)
    entry(K, p, 0, t, top)
    p.line(t, top * 0.40)
    p.vh(cx - 2, -K.ov + hb, K.k + 0.02)
    p.hv(W - T, top * 0.44, K.k + 0.02)
    right_arm(p, W, T, top)
    p.vh(cx + 4, -K.ov, K.k + 0.02)
    p.hv(0, top * 0.40, K.k + 0.02)
    p.close()
    return Glyph([p], "i" if cursive(K) else "S", "r", anchor=W * 0.49)


@glyph("w")
def w_(K):
    t, T, hb = K.t * 0.98, K.T * 0.94, K.hb
    top = K.xh
    W = width(K, 628, 690, 540)
    if K.mono:
        t, T = t * 0.90, T * 0.88
    mid = K.S * (0.92 if not K.mono else 0.80)
    m0 = W * 0.49 - mid / 2
    m1 = m0 + mid
    c1 = (t + m0) / 2
    c2 = (m1 + W - T) / 2
    p = Path(0, top * 0.40)
    entry(K, p, 0, t, top, 0.9)
    p.line(t, top * 0.40)
    p.vh(c1, -K.ov + hb, K.k + 0.02)
    p.hv(m0, top * 0.40, K.k + 0.02)
    p.line(m0, top)
    p.line(m1, top)
    p.line(m1, top * 0.40)
    p.vh(c2, -K.ov + hb, K.k + 0.02)
    p.hv(W - T, top * 0.44, K.k + 0.02)
    right_arm(p, W, T, top)
    p.vh(c2 + 6, -K.ov, K.k + 0.03)
    p.curve(P(c2 - (c2 - m1) * 0.55, -K.ov), P(m1 - 10, top * 0.06), P(m0 + mid * 0.5, top * 0.17))
    p.curve(P(m0 + 6, top * 0.06), P(c1 + (m0 - c1) * 0.55, -K.ov), P(c1, -K.ov))
    p.hv(0, top * 0.40, K.k + 0.02)
    p.close()
    return Glyph([p], "i" if cursive(K) else "S", "r", anchor=W * 0.49)


@glyph("y")
def y(K):
    t, T, c = K.t, K.T, inner(K)
    W = t + c + T
    top = K.xh
    xs = W - T
    y_in = top * 0.30
    apex_in = t + c * 0.48
    p = Path(0, top * 0.36)
    entry(K, p, 0, t, top)
    p.line(t, top * 0.36)
    p.vh(apex_in, -K.ov + K.hb, K.k + 0.02)
    p.curve(P(apex_in + (xs - apex_in) * 0.62, -K.ov + K.hb), P(xs, y_in * 0.75), P(xs, y_in + 30))
    p.line(xs, top)
    p.line(W, top)
    descender_hook(K, p, W, xs)
    p.line(xs, top * 0.14)
    p.curve(P(xs - c * 0.16, top * 0.02), P(xs - c * 0.40, -K.ov), P(apex_in - 10, -K.ov))
    p.hv(0, top * 0.36, K.k + 0.02)
    p.close()
    return Glyph([p], "i" if cursive(K) else "S", "S", anchor=W * 0.48)


@glyph("z")
def z(K):
    """The foot of the z runs on into a small turned cut."""
    if not cursive(K):
        g = LOWER["z"](K)
        return Glyph(g.paths, g.l, g.r)
    heavy = K.T * 0.97
    h, hb = K.h, K.hb
    top = K.xh
    W = width(K, 376, 416, 420)
    cut = heavy * 1.14
    beak = K.cut * 0.8
    p = Path(14, top)
    p.line(W - 10, top)
    p.line(cut, hb)
    p.line(W * 0.66, hb)
    p.curve(P(W * 0.86, hb), P(W * 0.95, hb + 34), P(W * 0.98, hb + 66))
    p.line(W + 26, hb + 66)
    p.curve(P(W + 24, hb * 0.20), P(W * 0.90, -K.ov), P(W * 0.68, -K.ov))
    p.curve(P(W * 0.56, -K.ov), P(W * 0.48, 0), P(W * 0.36, 0))
    p.line(0, 0)
    p.line(W - 10 - cut, top - h)
    p.line(14 + beak, top - h)
    p.curve(P(14 + beak * 0.45, top - h), P(14 + beak * 0.12, top - h - beak * 0.45), P(14, top - h - beak * 0.82))
    p.close()
    return Glyph([p], "r", "r")


# ------------------------------------------------------------------------------ the rounds, narrowed


def narrowed(source, factor=0.94):
    def draw(K):
        g = source(K)
        f = 1.0 if K.mono else factor
        paths = [p.mapped(lambda z: complex(z.real * f, z.imag)) for p in g.paths]
        return Glyph(paths, g.l, g.r)

    return draw


for _ch in "ocsgx":
    ITALIC[_ch] = narrowed(LOWER[_ch])
ITALIC["\u00f8"] = narrowed(EXTRA["\u00f8"])


@glyph("\u0142")
def lslash(K):
    g = l(K)
    mid = K.S / 2
    reach_ = K.S * 0.5 + 74
    y = K.asc * 0.47
    bar = poly(
        (mid - reach_, y - 56), (mid - reach_, y - 56 + K.h * 1.08), (mid + reach_, y + 56 + K.h * 1.08), (mid + reach_, y + 56)
    )
    return Glyph(combine([g.paths, [bar]]), "D", "r", anchor=g.anchor)
