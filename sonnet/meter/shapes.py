"""Building blocks shared by every letter: bowls, stem ends, shoulders, terminals, crossings
and the S. A block only ever adds points to the outline being drawn."""

from dataclasses import dataclass
from math import cos

from .geom import P, flatten, intersect, lerp, polar, unit
from .path import Path

JOIN_OUT = 0.825
BOWL_OUT = 0.820
BOWL_LOW = 0.150


@dataclass
class Glyph:
    paths: list
    l: object = "S"
    r: object = "S"
    advance: float = None
    anchor: float = None


# ------------------------------------------------------------------------------ one stroke


def single(K):
    """The width of the side of a letter that has only one. Like a lone stem it takes a beat
    between the light and the stressed stroke, or it looks a weight lighter than its neighbours."""
    return K.t + (K.S - K.t) * 0.85


def beat(K):
    """The cut at the foot of a one-sided letter, where its stress falls."""
    return K.cut * (1.20 if K.display or K.serif else 1.08)


# ------------------------------------------------------------------------------ stem ends


def serif_size(K):
    """Thickness, bracket height and the two lengths of a foot serif. The right one is longer:
    short then long, like the letters."""
    if K.serif:
        return max(K.h * 0.98, 41), K.h * 1.7, K.w(56, 64), K.w(72, 82)
    return K.h, 0.0, K.w(50, 52), K.w(56, 60)


def head(K, p, x0, x1, y, left=False, right=False, force=False, slope=None):
    """From the left edge of a stem (current x = x0) over its top to the right edge."""
    if not (K.serif or force) or not (left or right):
        p.line(x0, y)
        p.line(x1, y)
        return p
    sh, br, sl, sr = serif_size(K)
    rise = (K.w(20, 24) if K.serif else 0.0) if slope is None else slope
    if left:
        length = sl * 1.2
        p.line(x0, y - rise - sh - br)
        if br:
            p.curve(
                P(x0, y - rise - sh - br * 0.35),
                P(x0 - length * 0.45, y - rise - sh),
                P(x0 - length, y - rise - sh),
            )
        else:
            p.line(x0 - length, y - rise - sh)
        p.line(x0 - length, y - rise)
    else:
        p.line(x0, y)
    if right:
        p.line(x1 + sr, y)
        p.line(x1 + sr, y - sh)
        if br:
            p.curve(P(x1 + sr * 0.45, y - sh), P(x1, y - sh - br * 0.35), P(x1, y - sh - br))
        else:
            p.line(x1, y - sh)
    else:
        p.line(x1, y)
    return p


def foot(K, p, x1, x0, y=0.0, left=True, right=True, force=False):
    """From the right edge of a stem (current x = x1) under its foot to the left edge."""
    if not (K.serif or force) or not (left or right):
        p.line(x1, y)
        p.line(x0, y)
        return p
    sh, br, sl, sr = serif_size(K)
    if right:
        p.line(x1, y + sh + br)
        if br:
            p.curve(P(x1, y + sh + br * 0.35), P(x1 + sr * 0.45, y + sh), P(x1 + sr, y + sh))
        else:
            p.line(x1 + sr, y + sh)
        p.line(x1 + sr, y)
    else:
        p.line(x1, y)
    if left:
        p.line(x0 - sl, y)
        p.line(x0 - sl, y + sh)
        if br:
            p.curve(P(x0 - sl * 0.45, y + sh), P(x0, y + sh + br * 0.35), P(x0, y + sh + br))
        else:
            p.line(x0, y + sh)
    else:
        p.line(x0, y)
    return p


def diag_reach(K):
    """How far from the baseline or the head a slanting stroke leaves off for its serif."""
    sh, br, _, _ = serif_size(K)
    return sh + br * 0.7


def diag_start(K, line, y, at_head=True):
    """Where an outline that begins on a slanting stroke's edge starts, clear of its serif."""
    if K.serif:
        y = y - diag_reach(K) if at_head else y + diag_reach(K)
    return Path(x_on(line, y), y)


def diag_foot(K, p, right, left, y=0.0):
    """Under a slanting stroke: arrive down `right`, leave up `left`."""
    if not K.serif:
        p.line(x_on(right, y), y)
        p.line(x_on(left, y), y)
        return
    sh, _, sl, sr = serif_size(K)
    top, up = y + sh, y + diag_reach(K)
    at_r, at_l = x_on(right, top), x_on(left, top)
    tip_r, tip_l = at_r + sr * 0.78, at_l - sl * 0.82
    p.line(x_on(right, up), up)
    p.curve(P(x_on(right, top + (up - top) * 0.35), top + (up - top) * 0.35), P(at_r + (tip_r - at_r) * 0.45, top), P(tip_r, top))
    p.line(tip_r, y)
    p.line(tip_l, y)
    p.line(tip_l, top)
    p.curve(P(at_l + (tip_l - at_l) * 0.45, top), P(x_on(left, top + (up - top) * 0.35), top + (up - top) * 0.35), P(x_on(left, up), up))


def diag_head(K, p, left, right, y):
    """Over a slanting stroke: arrive up `left`, leave down `right`."""
    if not K.serif:
        p.line(x_on(left, y), y)
        p.line(x_on(right, y), y)
        return
    sh, _, sl, sr = serif_size(K)
    bot, down = y - sh, y - diag_reach(K)
    at_l, at_r = x_on(left, bot), x_on(right, bot)
    tip_l, tip_r = at_l - sl * 0.74, at_r + sr * 0.74
    p.line(x_on(left, down), down)
    p.curve(P(x_on(left, bot - (bot - down) * 0.35), bot - (bot - down) * 0.35), P(at_l + (tip_l - at_l) * 0.45, bot), P(tip_l, bot))
    p.line(tip_l, y)
    p.line(tip_r, y)
    p.line(tip_r, bot)
    p.curve(P(at_r + (tip_r - at_r) * 0.45, bot), P(x_on(right, bot - (bot - down) * 0.35), bot - (bot - down) * 0.35), P(x_on(right, down), down))


def stem(K, x0, x1, y0, y1, top=(False, False), bottom=(False, False)):
    p = Path(x0, y0)
    head(K, p, x0, x1, y1, *top)
    foot(K, p, x1, x0, y0, *bottom)
    return p.close()


# ------------------------------------------------------------------------------ terminals


def crown(p, end, flat=0.55, run=0.16, rise=0.5):
    """From a level apex into a cut terminal: one curve that keeps turning until the cut."""
    a = p.cur
    dx, dy = end.real - a.real, end.imag - a.imag
    return p.curve(P(a.real + dx * flat, a.imag), P(end.real - dx * run, end.imag - dy * rise), end)


def uncrown(p, apex, flat=0.55, run=0.16, rise=0.5):
    """The reverse: leave a terminal and arrive level at the apex."""
    a = p.cur
    dx, dy = apex.real - a.real, apex.imag - a.imag
    return p.curve(P(a.real + dx * run, a.imag + dy * rise), P(apex.real - dx * flat, apex.imag), apex)


def beaked(K, lower=False):
    """The Serif ends its open curves in a beak; its italic lowercase keeps the pen's plain cut."""
    return K.serif and not (lower and K.italic)


def beak_point(x, y, cut, hang):
    """The point of a beak: the upright cut at x, whose outer corner is (x, y), carried well
    past its usual depth. `hang` is 1 for a beak that hangs down and -1 for one that stands up."""
    return P(x, y - hang * cut * 1.5)


def beak_handle(apex, point, hang):
    """The handle before a beak's point. The inner edge meets the upright cut at a fixed angle,
    so the point stays a point and never thins to a needle."""
    side = 1 if point.real > apex.real else -1
    return point - unit(P(side * 0.46, -hang)) * abs(point - apex) * 0.34


def to_beak(p, x, y, cut, hang, flat=0.55):
    """Along the arm's inner edge from its apex and down to the point of a beak."""
    apex, point = p.cur, beak_point(x, y, cut, hang)
    first = P(apex.real + (point.real - apex.real) * flat, apex.imag)
    return p.curve(first, beak_handle(apex, point, hang), point)


def from_beak(p, x, y, cut, hang, apex, flat=0.55):
    """From the outer corner down to the point of a beak and back along the arm to its apex."""
    point = beak_point(x, y, cut, hang)
    p.line(point)
    last = P(apex.real + (point.real - apex.real) * flat, apex.imag)
    return p.curve(beak_handle(apex, point, hang), last, apex)


# ------------------------------------------------------------------------------ joins


def spring_angle(K):
    """Degrees from level at which an outline leaves a stem."""
    return {"display": 65.0, "serif": 63.0, "sans": 58.0, "mono": 56.0}[K.family]


def corner_curve(a, b, corner, ka=0.60, kb=0.56):
    return (a, lerp(a, corner, ka), lerp(b, corner, kb), b)


def outer_spring(K, t, yo, apex, yt, angle=None):
    """The outline of a shoulder or bowl leaving a stem at (t, yo) and arriving level at apex."""
    d = polar(spring_angle(K) if angle is None else angle)
    reach = min((yt - yo) / d.imag * d.real, (apex - t) * 0.74)
    return corner_curve(P(t, yo), P(apex, yt), P(t + reach, yt))


def landing(K, t, apex, yt, yo, top_apex=None):
    """Where a round counter should meet its stem upright, and how full its shoulder may be:
    as high and as full as it can while the ink under the outline springing at `yo` never
    thins below the family's join, out to the apex."""
    outline = flatten(outer_spring(K, t, yo, apex + 8 if top_apex is None else top_apex, yt + K.h), 56)
    least = min(K.join, K.h * 0.96)

    def height(x):
        for a, b in zip(outline, outline[1:]):
            if a.real <= x <= b.real:
                return a.imag + (b.imag - a.imag) * (x - a.real) / max(1e-9, b.real - a.real)
        return outline[-1].imag

    best = None
    choices = sorted(
        ((drop * 2.6 + step, step, drop) for step in range(8) for drop in range(5)), key=lambda c: c[0]
    )
    for _, step, drop in choices:
        k = K.k + 0.02 - drop * 0.036
        y = K.xh * (0.58 - step * 0.026)
        counter = flatten((P(apex, yt), P(apex - (apex - t) * k, yt), P(t, y + (yt - y) * k), P(t, y)), 56)
        room = min(abs(a - b) for a in outline for b in counter)
        if best is None or room > best[0]:
            best = room, y, k
        if room >= least and all(b.imag < height(b.real) for b in counter[1:-1]):
            return y, k
    return best[1], best[2]


def mirror(seg, about):
    return [P(2 * about - z.real, z.imag) for z in seg]


def flip(seg):
    return [P(z.real, -z.imag) for z in seg]


def shoulder(K, p, t, W, xi, apex, apex_in, top=None, serifs=True, spring=JOIN_OUT, end=None):
    """The turn from a light stem at `t` over to the stressed stem spanning `xi` to `W`.
    Ends at the foot of the light stem's right edge."""
    top = K.xh if top is None else top
    yt = top + K.ov
    yo = top * spring
    yi, ki = landing(K, t, apex_in, yt - K.h, yo, apex)
    p.line(t, yo)
    p.curve(*outer_spring(K, t, yo, apex, yt)[1:])
    p.hv(W, top * 0.60, K.k + 0.02)
    if end:
        end(K, p, W, xi)
    else:
        foot(K, p, W, xi, left=serifs, right=serifs)
    p.line(xi, top * 0.60)
    p.vh(apex_in, yt - K.h, K.k)
    p.hv(t, yi, ki)
    return p


# ------------------------------------------------------------------------------ bowls


def bowl(K, x0, x1, y0, y1, tl, tr, th, tb, tilt=None, k_out=None, k_in=None, apex=0.5):
    """An outline and counter whose weight is light on the left and stressed on the right."""
    k = K.k if k_out is None else k_out
    ki = K.k + 0.02 if k_in is None else k_in
    cx, cy = x0 + (x1 - x0) * apex, (y0 + y1) / 2
    outer = Path(x0, cy)
    outer.vh(cx, y1, k).hv(x1, cy, k).vh(cx, y0, k).hv(x0, cy, k).close()
    il, ir, it, ib = x0 + tl, x1 - tr, y1 - th, y0 + tb
    icx = il + (ir - il) * apex
    icy = (it + ib) / 2
    d = (y1 - y0) * 0.026 if tilt is None else tilt
    ex = (ir - il) * 0.022
    inner = Path(il, icy + d)
    inner.vh(icx - ex, it, ki).hv(ir, icy - d, ki).vh(icx + ex, ib, ki).hv(il, icy + d, ki).close()
    return [outer, inner]


def bowl_on_stem(K, x, extent, far, top_join, bottom_join, right=False):
    """A bowl springing twice from a stem edge at `x`, `extent` wide and `far` thick on the far
    side. Returns a function that draws the outline from the upper spring to the lower one,
    and the round counter, which touches the stem upright at its middle."""
    top = K.xh
    cx = x + extent * 0.48
    out = outer_spring(K, x, top_join, cx, top + K.ov)
    low = flip(outer_spring(K, x, -bottom_join, cx, K.ov))
    w = x + extent
    turn = (lambda pts: mirror(pts, x)) if right else list
    out, low = turn(out), turn(low)
    far_x, far_in = (2 * x - w, 2 * x - w + far) if right else (w, w - far)
    icx = 2 * x - (cx + 12) if right else cx + 12
    yt, yb = top + K.ov - K.h, -K.ov + K.hb
    cy, ki = landing(K, x, cx + 12, yt, top_join, cx)
    cy = min(top * 0.52, max(top * 0.44, cy))

    def outline(p):
        p.curve(*out[1:])
        p.hv(far_x, top * 0.50, K.k + 0.015)
        p.vh(low[3].real, low[3].imag, K.k + 0.015)
        p.curve(low[2], low[1], low[0])

    q = Path(x, cy)
    q.vh(icx, yt, ki)
    q.hv(far_in, top * 0.50, K.k + 0.02)
    q.vh(icx, yb, K.k + 0.02)
    q.hv(x, cy, min(ki + 0.02, K.k + 0.02))
    q.close()
    return outline, q


# ------------------------------------------------------------------------------ crossings


def diagonal(x_top0, x_top1, y_top, x_bot0, x_bot1, y_bot):
    """A straight stroke given by its horizontal cuts: left edge and right edge as lines."""
    left = (P(x_top0, y_top), P(x_bot0, y_bot) - P(x_top0, y_top))
    right = (P(x_top1, y_top), P(x_bot1, y_bot) - P(x_top1, y_top))
    return left, right


def line_through(a, b):
    return (a, b - a)


def meet(a, b):
    z = intersect(a[0], a[1], b[0], b[1])
    return z.real, z.imag


def x_on(line, y):
    p, d = line
    return p.real + d.real * (y - p.imag) / d.imag


def y_on(line, x):
    p, d = line
    return p.imag + d.imag * (x - p.real) / d.real


def cross_strokes(a, b, y0, y1, K=None):
    """One outline for two strokes that cross: `a` falls from upper left, `b` rises to upper
    right. Each is (top_left_x, top_right_x, bottom_left_x, bottom_right_x)."""
    al, ar = diagonal(a[0], a[1], y1, a[2], a[3], y0)
    bl, br = diagonal(b[0], b[1], y1, b[2], b[3], y0)
    if K is not None and K.serif:
        p = diag_start(K, al, y1)
        diag_head(K, p, al, ar, y1)
        p.line(*meet(ar, bl))
        diag_head(K, p, bl, br, y1)
        p.line(*meet(br, ar))
        diag_foot(K, p, ar, al, y0)
        p.line(*meet(al, br))
        diag_foot(K, p, br, bl, y0)
        p.line(*meet(bl, al))
        return p.close()
    p = Path(a[0], y1)
    p.line(a[1], y1)
    p.line(*meet(ar, bl))
    p.line(b[0], y1)
    p.line(b[1], y1)
    p.line(*meet(br, ar))
    p.line(a[3], y0)
    p.line(a[2], y0)
    p.line(*meet(al, br))
    p.line(b[3], y0)
    p.line(b[2], y0)
    p.line(*meet(bl, al))
    return p.close()


def vertex(p, down, up, down_foot, up_foot):
    """The flat foot shared by a falling and a rising stroke, reached from the right. Whichever
    stroke reaches further on a side owns that edge down to the baseline."""
    (cl, cr), (dl, dr) = down_foot, up_foot
    if cr > dr + 0.5:
        p.line(*meet(up[1], down[1]))
    p.line(max(cr, dr), 0)
    p.line(min(cl, dl), 0)
    if dl < cl - 0.5:
        p.line(*meet(down[0], up[0]))


# ------------------------------------------------------------------------------ S


def ess(K, x0, x1, y0, y1, top_w, bot_w, spine, h, hb, wedge=None, beak=False):
    """An S: light above, stressed below. Each edge of the spine is one curve from the upper
    extreme to the lower one, so the turn has no seam."""
    w, H = x1 - x0, y1 - y0
    cut = K.cut if wedge is None else wedge
    ul = x0 + w * 0.065
    y_ul = y0 + H * 0.735
    y_lr = y0 + H * 0.268
    D = y_ul - y_lr
    lr_in = x1 - bot_w
    offset = (top_w + bot_w) / 2
    slope = 0.75 * D * 0.70 / (1.5 * (lr_in - ul))
    theta = cos(__import__("math").atan(slope))
    lift = 8 * (spine / theta - offset * slope) / (3 * D)
    lift = max(0.02, min(lift, 0.62))
    long_h, short_h = 0.65 + lift / 4, 0.65 - lift / 4
    top = P(x0 + w * 0.54, y1)
    bottom = P(x0 + w * 0.48, y0)
    top_in = P(x0 + w * 0.54, y1 - h)
    bottom_in = P(x0 + w * 0.48, y0 + hb)
    xa = x1 - w * 0.045
    a = P(xa, y1 - H * 0.068)
    c = P(xa, a.imag - cut * 0.92)
    bx = x0 + w * 0.022
    b = P(bx, y0 + H * 0.078)
    bi = P(bx, b.imag + cut * 0.98)

    p = Path(a.real, a.imag)
    uncrown(p, top, 0.56, 0.18, 0.55)
    p.hv(ul, y_ul, K.k + 0.02)
    p.curve(P(ul, y_ul - long_h * D), P(lr_in, y_lr + short_h * D), P(lr_in, y_lr))
    p.vh(bottom_in.real, bottom_in.imag, K.k + 0.02)
    if beak:
        to_beak(p, b.real, b.imag, cut * 0.98, -1, 0.56)
    else:
        crown(p, bi, 0.56, 0.18, 0.55)
    p.line(b)
    uncrown(p, bottom, 0.56, 0.18, 0.55)
    p.hv(x1, y_lr, K.k + 0.02)
    p.curve(P(x1, y_lr + long_h * D), P(ul + top_w, y_ul - short_h * D), P(ul + top_w, y_ul))
    p.vh(top_in.real, top_in.imag, K.k + 0.02)
    if beak:
        to_beak(p, a.real, a.imag, cut * 0.92, 1, 0.56)
    else:
        crown(p, c, 0.56, 0.18, 0.55)
    return p.close()
