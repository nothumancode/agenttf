"""Currency, reference marks, fractions and the other signs a text font is expected to carry.
Small figures and letters are drawn again with heavier strokes and then reduced, so they keep
the colour of the text around them."""

from dataclasses import replace

from .figures import FIGURES
from .geom import P, polar
from .lower import LOWER, width
from .ops import combine
from .path import Path, ellipse, poly, rect
from .punct import math_axis, math_h
from .shapes import Glyph, crown, ess, uncrown
from .upper import UPPER, capw, heavy, light, lone

SIGNS = {}


def sign(ch):
    def keep(fn):
        SIGNS[ch] = fn
        return fn

    return keep


def heavier(K, factor):
    return replace(K, T=K.T * factor, t=K.t * factor, h=K.h * factor * 1.04, hb=K.hb * factor * 1.04)


def reduced(K, table, ch, scale, factor, baseline=0.0):
    """A glyph drawn with heavier strokes, scaled about the origin and set on `baseline`."""
    g = table[ch](heavier(K, factor))
    paths = [p.mapped(lambda z: complex(z.real * scale, z.imag * scale + baseline)) for p in g.paths]
    x0 = min(p.bounds()[0] for p in paths)
    return [p.mapped(lambda z, x0=x0: complex(z.real - x0, z.imag)) for p in paths]


def span_of(paths):
    boxes = [p.bounds() for p in paths]
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


def shifted(paths, dx, dy=0.0):
    return [p.mapped(lambda z: complex(z.real + dx, z.imag + dy)) for p in paths]


# ------------------------------------------------------------------------------ small letters and figures


def superior(K, ch, table=FIGURES):
    scale = 0.60
    factor = 1.28 if K.weight < 600 else 1.16
    if ch == "a":
        factor = {300: 1.2, 400: 1.18, 500: 1.1, 700: 1.0}[K.weight]
    return reduced(K, table, ch, scale, factor, K.cap - K.cap * scale + 6)


@sign("\u00b9")
def sup1(K):
    return Glyph(superior(K, "1"), "q", "q")


@sign("\u00b2")
def sup2(K):
    return Glyph(superior(K, "2"), "q", "q")


@sign("\u00b3")
def sup3(K):
    return Glyph(superior(K, "3"), "q", "q")


@sign("\u00aa")
def ordfeminine(K):
    return Glyph(superior(K, "a", LOWER), "q", "q")


@sign("\u00ba")
def ordmasculine(K):
    return Glyph(superior(K, "o", LOWER), "q", "q")


def fraction(K, num, den):
    scale = 0.57 if not K.mono else 0.50
    factor = (1.30 if K.weight < 600 else 1.14) * (1.0 if not K.mono else 0.96)
    top = reduced(K, FIGURES, num, scale, factor, K.cap - K.cap * scale)
    bottom = reduced(K, FIGURES, den, scale, factor, 0.0)
    nx0, _, nx1, _ = span_of(top)
    dx0, _, dx1, _ = span_of(bottom)
    w = K.S * 0.66
    if K.mono:
        # stacked corners of the cell
        bar_ = poly((420, K.cap + 40), (420 + w, K.cap + 40), (180, -40), (180 - w, -40))
        return Glyph(shifted(top, 30) + shifted(bottom, 570 - dx1) + [bar_], 0, 0, advance=600)
    run = K.cap * 0.50
    start = nx1 - run * 0.20
    bar_ = poly((start + run, K.cap), (start + run + w, K.cap), (start + w, 0), (start, 0))
    return Glyph(top + [bar_] + shifted(bottom, start + run * 0.62 + w), "p", "p")


@sign("\u00bc")
def quarter(K):
    return fraction(K, "1", "4")


@sign("\u00bd")
def half(K):
    return fraction(K, "1", "2")


@sign("\u00be")
def threequarters(K):
    return fraction(K, "3", "4")


@sign("%")
def percent(K):
    t, T = K.t * 0.82, K.T * 0.82
    cap = K.cap
    rx = 104 if K.mono else K.w(116, 130)
    ry = cap * 0.215
    h = K.h * 0.9

    def ring(x, y):
        outer = ellipse(x + rx, y, rx, ry, K.k)
        inner = ellipse(x + (t + 2 * rx - T) / 2, y, (2 * rx - T - t) / 2, ry - h, K.k + 0.02)
        return [outer, inner]

    W = 540 if K.mono else K.w(660, 736)
    w = K.S * 0.70
    bar_ = poly((W - rx * 1.55, cap), (W - rx * 1.55 + w, cap), (rx * 1.55, 0), (rx * 1.55 - w, 0))
    paths = ring(0, cap - ry) + [bar_] + ring(W - 2 * rx, ry)
    return Glyph(paths, "p", "p")


@sign("\u2030")
def perthousand(K):
    t, T = K.t * 0.74, K.T * 0.72
    cap = K.cap
    rx = 74 if K.mono else K.w(100, 112)
    ry = cap * 0.20
    h = K.h * 0.82

    def ring(x, y):
        outer = ellipse(x + rx, y, rx, ry, K.k)
        inner = ellipse(x + (t + 2 * rx - T) / 2, y, max(16, (2 * rx - T - t) / 2), ry - h, K.k + 0.02)
        return [outer, inner]

    w = K.S * (0.52 if K.mono else 0.62)
    W = 564 if K.mono else K.w(890, 990)
    lower_step = rx * 2 + (16 if K.mono else 34)
    first = W - 2 * rx - lower_step
    bar_ = poly((first - rx * 0.4, cap), (first - rx * 0.4 + w, cap), (rx * 1.6, 0), (rx * 1.6 - w, 0))
    paths = ring(0, cap - ry) + [bar_] + ring(first, ry) + ring(W - 2 * rx, ry)
    return Glyph(paths, "p", "p")


@sign("\u2122")
def trademark(K):
    scale = 0.48
    a = reduced(K, UPPER, "T", scale, 1.52 if K.weight < 600 else 1.3, K.cap * (1 - scale))
    b = reduced(K, UPPER, "M", scale, 1.45 if K.weight < 600 else 1.2, K.cap * (1 - scale))
    if K.mono:
        squeeze = lambda paths, k: [p.mapped(lambda z: complex(z.real * k, z.imag)) for p in paths]
        a, b = squeeze(a, 0.92), squeeze(b, 0.92)
    _, _, ax1, _ = span_of(a)
    return Glyph(a + shifted(b, ax1 + (22 if K.mono else 46)), "q", "q")


# ------------------------------------------------------------------------------ signs built on letters


def through(x, y0, y1, w):
    return rect(x - w / 2, y0, x + w / 2, y1)


@sign("$")
def dollar(K):
    W = capw(K, "S")
    g = ess(K, 0, W, -K.ov, K.cap + K.ov, light(K) * 1.02, heavy(K) * 0.92, lone(K) * 0.96, K.h, K.hb, K.cut * 0.94)
    w = K.S * 0.62
    cx = W * 0.515
    top = through(cx, K.cap - K.h * 0.5, K.cap + 100, w)
    bottom = through(cx - 8, -96, K.h * 0.5, w)
    return Glyph(combine([[g], [top], [bottom]]), "r", "r")


@sign("\u00a2")
def cent(K):
    g = LOWER["c"](K)
    W = width(K, 392, 430, 414)
    w = K.S * 0.62
    cx = W * 0.56
    top = through(cx, K.xh - K.h * 0.5, K.xh + 112, w)
    bottom = through(cx, -112, K.h * 0.5, w)
    return Glyph(combine([g.paths, [top], [bottom]]), "R", "r")


@sign("\u00a3")
def sterling(K):
    W = 450 if K.mono else K.w(486, 530)
    T, h, hb = K.T * 0.98, K.h, K.hb * 1.12
    cap = K.cap
    cut = K.cut
    x0 = W * 0.15
    x1 = x0 + T
    a = P(W * 0.93, cap * 0.845)
    p = Path(a.real, a.imag)
    uncrown(p, P(x1 + (W - x1) * 0.36, cap + K.ov), 0.55, 0.2, 0.55)
    p.curve(P(x0 + W * 0.08, cap + K.ov), P(x0, cap * 0.84), P(x0, cap * 0.66))
    p.curve(P(x0, cap * 0.50), P(x0 + W * 0.06, cap * 0.40), P(x0 + W * 0.06, cap * 0.28))
    p.curve(P(x0 + W * 0.06, cap * 0.17), P(x0 - W * 0.02, cap * 0.08), P(x0 - W * 0.10, 0))
    p.line(W, 0)
    b = max(hb, cut * 0.86)
    p.line(W, b)
    p.curve(P(W - b * 0.18, b * 0.60), P(W - b * 0.44, hb), P(W - b * 0.95, hb))
    p.line(x1 - W * 0.02, hb)
    p.curve(P(x1 + W * 0.01, hb + cap * 0.05), P(x1 + W * 0.06, cap * 0.19), P(x1 + W * 0.06, cap * 0.29))
    p.curve(P(x1 + W * 0.06, cap * 0.42), P(x1, cap * 0.52), P(x1, cap * 0.68))
    p.curve(P(x1, cap * 0.86), P(x1 + (W - x1) * 0.22, cap + K.ov - h), P(x1 + (W - x1) * 0.40, cap + K.ov - h))
    crown(p, P(a.real, a.imag - cut), 0.5, 0.2, 0.5)
    p.close()
    bar_ = rect(0, cap * 0.40, W * 0.70, cap * 0.40 + h)
    return Glyph(combine([[p], [bar_]]), "r", "r")


@sign("\u00a5")
def yen(K):
    g = UPPER["Y"](K)
    W = capw(K, "Y")
    h = K.h * 0.94
    bars = [rect(W * 0.17, y - h / 2, W * 0.83, y + h / 2) for y in (K.cap * 0.375, K.cap * 0.215)]
    return Glyph(combine([g.paths, [bars[0]], [bars[1]]]), "D", "D")


@sign("\u20ac")
def euro(K):
    g = UPPER["C"](K)
    W = capw(K, "C")
    h = K.h * 0.96
    x0 = -K.w(64, 70)

    def bar_(y, reach):
        return poly((x0 + 20, y + h / 2), (reach, y + h / 2), (reach - 28, y - h / 2), (x0 - 8, y - h / 2))

    paths = combine([g.paths, [bar_(K.cap * 0.575, W * 0.66)], [bar_(K.cap * 0.385, W * 0.62)]])
    return Glyph(paths, "D", "r")


@sign("\u00a4")
def currency(K):
    r = 138 if K.mono else K.w(150, 160)
    cy = math_axis(K)
    w = math_h(K)
    ring = [ellipse(r, cy, r, r, K.k), ellipse(r, cy, r - w * 1.02, r - w * 1.02, K.k)]
    spikes = []
    for angle in (45, 135, 225, 315):
        d = polar(angle)
        side = d * 1j * w * 0.5
        a, b = P(r, cy) + d * (r - w * 0.5), P(r, cy) + d * (r + 78)
        spikes.append(poly(*((z.real, z.imag) for z in (a + side, b + side, b - side, a - side))))
    return Glyph(combine([ring] + [[s] for s in spikes]), "m", "m")


@sign("#")
def numbersign(K):
    W = 470 if K.mono else K.w(506, 546)
    cap = K.cap
    w = K.S * 0.74
    h = K.h * 1.02
    run = cap * math_run(K)
    xs = (W * 0.23, W * 0.62)
    stems = [poly((x + run, cap), (x + run + w, cap), (x + w, 0), (x, 0)) for x in xs]
    xs_off = run * 0.5
    bars = [
        rect(xs_off * 0.9, y - h / 2, W + xs_off * 0.1, y + h / 2) for y in (cap * 0.665,)
    ] + [rect(0, y - h / 2, W - xs_off * 0.6, y + h / 2) for y in (cap * 0.325,)]
    return Glyph(combine([[s] for s in stems] + [[b] for b in bars]), "p", "p")


def math_run(K):
    return 0.13 if not K.italic else 0.02


@sign("&")
def ampersand(K):
    t, T, h, hb = light(K), K.T, K.h, K.hb
    cap = K.cap
    W = 510 if K.mono else K.w(600, 660)
    if K.mono:
        t, T = t * 0.92, T * 0.88
    xu = W * 0.385
    leg = T * 1.20
    # the leg: a straight stressed diagonal from the upper loop to the foot
    top_l, top_r = P(W * 0.215, cap * 0.660), P(W * 0.215 + leg * 0.90, cap * 0.705)
    foot_r, foot_l = P(W * 0.985, 0), P(W * 0.985 - leg, 0)
    d_l = foot_l - top_l
    on_l = lambda y: top_l + d_l * ((y - top_l.imag) / d_l.imag)
    d_r = foot_r - top_r
    on_r = lambda y: top_r + d_r * ((y - top_r.imag) / d_r.imag)

    join_low = on_l(cap * 0.105)
    a_in = on_r(cap * 0.215)
    tip = P(W * 0.985, cap * 0.475)

    p = Path(foot_r.real, 0)
    p.line(foot_l.real, 0)
    p.line(join_low.real, join_low.imag)
    p.curve(P(W * 0.56, cap * 0.02), P(W * 0.47, -K.ov), P(W * 0.355, -K.ov))
    p.hv(0, cap * 0.245, K.k + 0.03)
    p.curve(P(0, cap * 0.39), P(W * 0.08, cap * 0.47), P(W * 0.215, cap * 0.545))
    p.curve(P(W * 0.13, cap * 0.64), P(W * 0.095, cap * 0.71), P(W * 0.095, cap * 0.80))
    p.vh(xu, cap + K.ov, K.k + 0.03)
    p.hv(W * 0.665, cap * 0.805, K.k + 0.03)
    p.curve(P(W * 0.665, cap * 0.685), P(W * 0.56, cap * 0.61), P(W * 0.425, cap * 0.535))
    p.line(a_in.real, a_in.imag)
    p.curve(P(a_in.real + W * 0.07, cap * 0.29), P(tip.real - W * 0.035, cap * 0.38), P(tip.real - W * 0.035, cap * 0.475))
    p.line(tip.real + W * 0.035, cap * 0.475)
    near = on_r(cap * 0.135)
    p.curve(P(tip.real + W * 0.035, cap * 0.32), P(near.real + W * 0.085, cap * 0.21), P(near.real, near.imag))
    p.line(foot_r.real, 0)
    p.close()

    lo = Path(t * 1.02, cap * 0.245)
    meet_l = on_l(cap * 0.205)
    crotch = on_l(cap * 0.47)
    left, floor = t * 1.02, -K.ov + hb
    bx = max(W * 0.355, left + (meet_l.real - left) * 0.5)
    lo.vh(bx, floor, K.k + 0.02)
    lo.curve(P(bx + (meet_l.real - bx) * 0.55, floor), P(meet_l.real - (meet_l.real - bx) * 0.12, floor + (meet_l.imag - floor) * 0.45), meet_l)
    lo.line(crotch.real, crotch.imag)
    lo.curve(P(max(W * 0.15, left + (crotch.real - left) * 0.3), cap * 0.44), P(left, cap * 0.37), P(left, cap * 0.245))
    lo.close()

    il, ir = W * 0.095 + t * 0.96, W * 0.665 - T * 0.86
    up = Path(il, cap * 0.80)
    up.vh(xu + 4, cap + K.ov - h, K.k + 0.03)
    up.hv(ir, cap * 0.805, K.k + 0.03)
    low_pt = on_r(cap * 0.625)
    start = P(max(low_pt.real - leg * 0.55, il + 20), cap * 0.635)
    up.curve(P(ir, cap * 0.73), P(start.real + (ir - start.real) * 0.55, cap * 0.68), start)
    up.curve(P(il + (start.real - il) * 0.30, cap * 0.69), P(il, cap * 0.73), P(il, cap * 0.80))
    up.close()
    return Glyph([p, lo, up], "r", "D")


@sign("*")
def asterisk(K):
    r = 150 if K.mono else K.w(156, 172)
    cx, cy = r, K.cap - r * 0.93
    tip, root = K.S * 0.86, K.S * 0.36
    arms = []
    for angle in (90, 162, 234, 306, 18):
        d = polar(angle)
        side = d * 1j
        c = P(cx, cy)
        pts = (c - d * root * 0.4 + side * root / 2, c + d * r + side * tip / 2, c + d * r - side * tip / 2, c - d * root * 0.4 - side * root / 2)
        arms.append([poly(*((z.real, z.imag) for z in pts))])
    return Glyph(combine(arms), "q", "q")


@sign("@")
def at(K):
    t, T, h = K.t * 0.86, K.T * 0.80, K.h * 0.90
    cap = K.cap
    W = 540 if K.mono else K.w(792, 846)
    y0, y1 = -150, cap - 6
    cy = (y0 + y1) / 2
    ring_t = t * 0.80 if K.mono else t
    ring_T = T * 0.70 if K.mono else T * 0.84
    iw = W * (0.40 if K.mono else 0.355)
    ix0 = W * (0.245 if K.mono else 0.285)
    stem_w = K.S * (0.66 if K.mono else 0.80)
    ix1 = ix0 + iw
    iy0, iy1 = cy - cap * 0.215, cy + cap * 0.215
    # the inner letter
    bowl_outer = Path(ix0, cy)
    apex = ix0 + iw * 0.46
    bowl_outer.vh(apex, iy1, K.k).curve(P(apex + (ix1 - stem_w - apex) * 0.6, iy1), P(ix1 - stem_w, iy1 - 30), P(ix1 - stem_w, iy1 - 30))
    bowl_outer.line(ix1 - stem_w, iy1).line(ix1, iy1)
    bowl_outer.line(ix1, iy0 + 70)
    # the stem turns out into the ring, which runs round and ends in a cut
    out = W - ring_T
    bowl_outer.curve(P(ix1, iy0 + 20), P(ix1 + (W - ix1) * 0.16, iy0 + h * 0.9), P(ix1 + (W - ix1) * 0.36, iy0 + h * 0.9))
    bowl_outer.curve(P(out - (out - ix1) * 0.14, iy0 + h * 0.9), P(out, cy - cap * 0.11), P(out, cy + cap * 0.04))
    bowl_outer.curve(P(out, y1 - cap * 0.19), P(W * 0.76, y1 - h), P(W * 0.515, y1 - h))
    bowl_outer.curve(P(W * 0.25, y1 - h), P(ring_t, y1 - cap * 0.23), P(ring_t, cy))
    bowl_outer.curve(P(ring_t, y0 + cap * 0.23), P(W * 0.27, y0 + h), P(W * 0.54, y0 + h))
    bowl_outer.curve(P(W * 0.66, y0 + h), P(W * 0.74, y0 + h * 1.4), P(W * 0.80, y0 + cap * 0.07))
    bowl_outer.line(W * 0.80, y0 + cap * 0.07 - h * 1.04)
    bowl_outer.curve(P(W * 0.73, y0 + 12), P(W * 0.64, y0), P(W * 0.53, y0))
    bowl_outer.curve(P(W * 0.22, y0), P(0, y0 + cap * 0.24), P(0, cy))
    bowl_outer.curve(P(0, y1 - cap * 0.23), P(W * 0.22, y1), P(W * 0.515, y1))
    bowl_outer.curve(P(W * 0.80, y1), P(W, y1 - cap * 0.21), P(W, cy + cap * 0.04))
    bowl_outer.curve(P(W, cy - cap * 0.18), P(W - (W - ix1) * 0.38, iy0), P(ix1 + (W - ix1) * 0.34, iy0))
    bowl_outer.curve(P(ix1 - stem_w * 0.30, iy0), P(ix1 - stem_w, iy0 + 20), P(ix1 - stem_w, iy0 + 46))
    bowl_outer.curve(P(ix1 - stem_w - iw * 0.08, iy0 + 20), P(ix0 + iw * 0.56, iy0), P(ix0 + iw * 0.44, iy0))
    bowl_outer.hv(ix0, cy, K.k)
    bowl_outer.close()
    counter_ = ellipse((ix0 + t + ix1 - stem_w) / 2, cy, (ix1 - stem_w - ix0 - t) / 2, (iy1 - iy0) / 2 - h, K.k + 0.02)
    return Glyph([bowl_outer, counter_], "p", "p")


@sign("\u00a7")
def section(K):
    """Two turns of an S sharing the loop between them: light above, stressed below."""
    W = 372 if K.mono else K.w(392, 444)
    t, T = min(K.t, 70) * 1.02, min(K.T * 0.90, 122)
    h, hb = K.h * 0.90, K.hb * 0.90
    spine = min(K.S * 0.80, K.h * 1.45)
    y0, y1 = K.desc * 0.62, K.cap + K.ov
    H, cy = y1 - y0, (y0 + y1) / 2
    cut = K.cut * 0.80
    yu, yl = y1 - H * 0.150, y0 + H * 0.150
    gap = H * 0.052
    spine_hi, spine_lo = cy + gap + spine, cy - gap - spine
    left, right = W * 0.065, W * 0.935
    p = Path(right, y1 - H * 0.066)
    uncrown(p, P(W * 0.51, y1), 0.55, 0.2, 0.55)
    p.hv(left, yu, K.k + 0.02)
    p.curve(P(left, yu - H * 0.072), P(W * 0.14, cy + H * 0.205), P(W * 0.25, cy + H * 0.178))
    p.curve(P(W * 0.09, cy + H * 0.145), P(0, cy + H * 0.085), P(0, cy + H * 0.015))
    p.curve(P(0, cy - H * 0.085), P(W * 0.17, spine_lo + H * 0.028), P(W * 0.44, spine_lo))
    p.curve(P(W * 0.72, spine_lo - H * 0.030), P(right - T, yl + H * 0.085), P(right - T, yl))
    p.vh(W * 0.49, y0 + hb, K.k + 0.02)
    crown(p, P(left, y0 + H * 0.066 + cut), 0.55, 0.2, 0.55)
    p.line(left, y0 + H * 0.066)
    uncrown(p, P(W * 0.49, y0), 0.55, 0.2, 0.55)
    p.hv(right, yl, K.k + 0.02)
    p.curve(P(right, yl + H * 0.072), P(W * 0.86, cy - H * 0.205), P(W * 0.75, cy - H * 0.178))
    p.curve(P(W * 0.91, cy - H * 0.145), P(W, cy - H * 0.085), P(W, cy - H * 0.015))
    p.curve(P(W, cy + H * 0.085), P(W * 0.83, spine_hi - H * 0.028), P(W * 0.56, spine_hi))
    p.curve(P(W * 0.28, spine_hi + H * 0.030), P(left + t, yu - H * 0.085), P(left + t, yu))
    p.vh(W * 0.51, y1 - h, K.k + 0.02)
    crown(p, P(right, y1 - H * 0.066 - cut), 0.55, 0.2, 0.55)
    p.close()
    cw = W - T - t
    at = lambda f: t + cw * f
    q = Path(t, cy + H * 0.008)
    q.curve(P(t, cy + gap), P(at(0.12), cy + gap * 1.30), P(at(0.38), cy + gap * 1.05))
    q.curve(P(at(0.72), cy + gap * 0.60), P(W - T, cy + H * 0.035), P(W - T, cy - H * 0.008))
    q.curve(P(W - T, cy - gap), P(at(0.88), cy - gap * 1.30), P(at(0.62), cy - gap * 1.05))
    q.curve(P(at(0.28), cy - gap * 0.60), P(t, cy - H * 0.035), P(t, cy + H * 0.008))
    q.close()
    return Glyph([p, q], "r", "r")


@sign("\u00a9")
def copyright_(K):
    return ringed(K, "C", 0.56)


@sign("\u00ae")
def registered(K):
    return ringed(K, "R", 0.56)


def ringed(K, ch, scale):
    r = 270 if K.mono else 372
    cy = K.cap / 2
    w = K.h * (0.82 if not K.mono else 0.9) if not K.sans else K.h * 0.80
    w = max(w, 34)
    ring = [ellipse(r, cy, r, r, K.k), ellipse(r, cy, r - w, r - w, K.k)]
    inner_scale = scale * r / 372
    letter = reduced(K, UPPER, ch, inner_scale, (1.20 if K.weight < 600 else 1.0) * (1.0 if not K.mono else 1.1))
    x0, y0, x1, y1 = span_of(letter)
    letter = shifted(letter, r - (x1 - x0) / 2, cy - (y1 + y0) / 2)
    return Glyph(ring + letter, "p", "p")


def dagger_shape(K, double=False):
    W = 330 if K.mono else K.w(336, 372)
    S = K.S * 0.96
    cap = K.cap
    h = K.h * 1.06
    lo, hi = -150, cap + 36
    cx = W / 2
    if double:
        stem = poly((cx - S * 0.36, hi), (cx + S * 0.36, hi), (cx + S * 0.36, lo), (cx - S * 0.36, lo))
        bars = [rect(0, y - h / 2, W, y + h / 2) for y in (cap * 0.76, cap * 0.14)]
    else:
        stem = poly((cx - S / 2, hi), (cx + S / 2, hi), (cx + S * 0.22, lo), (cx - S * 0.22, lo))
        bars = [rect(0, cap * 0.64 - h / 2, W, cap * 0.64 + h / 2)]
    return combine([[stem]] + [[b] for b in bars])


@sign("\u2020")
def dagger(K):
    return Glyph(dagger_shape(K), "p", "p")


@sign("\u2021")
def daggerdbl(K):
    return Glyph(dagger_shape(K, True), "p", "p")


@sign("\u00b6")
def paragraph(K):
    W = 468 if K.mono else K.w(486, 540)
    cap, desc = K.cap, K.desc * 0.72
    S = K.S * 0.86
    h = K.h
    x1 = W * 0.50
    x3 = W - S
    mid = cap * 0.70
    p = Path(x1, desc)
    p.line(x1, cap * 0.40)
    p.hv(0, mid, K.k + 0.03)
    p.vh(x1, cap, K.k + 0.03)
    p.line(W + 6, cap).line(W + 6, cap - h).line(W, cap - h).line(W, desc).line(x3, desc).line(x3, cap - h)
    p.line(x1 + S, cap - h).line(x1 + S, desc)
    p.close()
    return Glyph([p], "p", "p")
