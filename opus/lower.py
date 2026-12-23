"""The upright lowercase of all four voices."""

from math import cos, hypot, radians, sin, tan

from outline import (Drop, Node, Oval, Shape, at, bearing, corner, join, path, phrase, polar, poly, rect, turned)
from parts import (FLAT, OPEN, POINT, ROUND, Glyph, arch, back, bowl, bracket, cut_end, dot, drop_r, feet, fine_end, hook, line_x, open_round, slab,
                   stem, tail, under)

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


# ---------------------------------------------------------------- rounds

@glyph("o")
def o(P):
    outer, hole = P.ring(0, P.ow, -P.ov, P.xh + P.ov)
    return Glyph(outer.shape - hole.shape, 0, P.ow, (ROUND, ROUND))


@glyph("c")
def c(P):
    r = P.ow * (.98 if not P.mono else 1.0)
    w = r * (.87 if P.drops else .885)
    y0, y1 = -P.ov, P.xh + P.ov
    if P.drops:
        k = drop_r(P)
        up = Drop(w - k - 1, y1 - .225 * P.xh, k)
        low = (w + 2, None)
    else:
        up, low = (w, P.H * 1.12), (w, P.H * 1.02)
    return Glyph(open_round(P, r, y0, y1, up, low), 0, w, (ROUND, OPEN))


@glyph("e")
def e(P):
    r = P.ow * (.985 if not P.mono else 1.0)
    h = P.H * (1.0 if P.drops else .96)
    bar = P.xh * (.5 if P.drops else .485) - h * .3
    return Glyph(eye(P, r, bar, h, 0), 0, r, (ROUND, ROUND * .9))


def eye(P, r, bar, h, lean):
    """e: a whole ring with a bar h thick whose underside crosses the middle at bar, opened below it."""
    y0, y1 = -P.ov, P.xh + P.ov
    outer, hole = P.ring(0, r, y0, y1)
    k = tan(radians(lean))

    def under_(x):
        return bar + (x - r / 2) * k
    up = path(corner(-900, under_(-900) + h / cos(radians(lean))), corner(1900, under_(1900) + h / cos(radians(lean))), corner(1900, 1900),
              corner(-900, 1900))
    lo, hi = 1.0, 3.0
    for _ in range(50):
        u = (lo + hi) / 2
        x, y = hole.point(u)
        lo, hi = (u, hi) if y > under_(x) else (lo, u)
    inner = hole.arc(3, u)
    if P.drops:
        low = outer.where(x=r * .885, near=3.5)
        d, a, b = fine_end(P, outer, low)
        end = [*outer.arc(3, low)[1:-1], outer.arc(3, low)[-1].but(out=None), corner(*b, None, d + 183)]
        bottom = outer.arc(3, low)[0].but(hi=outer.node(0).hi)
    else:
        rise = P.LEVEL * (y1 - y0) * 1.04
        end = [corner(r * .93, y0 + rise, P.FALL, None), corner(r * .93, y0 + rise + P.H * 1.02, None, 180 + P.FALL)]
        bottom = outer.node(0).but(ho=None)
    side = outer.where(y=under_(r), near=.5 if under_(r) > outer.cy else 3.5)
    first = outer.arc(side if side < 1 else side - 4, 1)
    body = path(first[0].but(into=None), *first[1:-1], outer.node(180).but(hi=first[-1].hi), outer.node(270), bottom, *end, inner[0].but(hi=None),
                *inner[1:-1], inner[-1].but(out=None))
    return body - (hole.shape & up)


# ---------------------------------------------------------------- stems with bowls

def bowl_w(P):
    return P.ow - .02 * P.S


@glyph("p")
def p(P):
    w = bowl_w(P)
    ink = stem(P, 0, P.desc, P.xh, head="l", foot=feet(P)) | bowl(P, 0, w, -P.ov, P.xh + P.ov, "l")
    return Glyph(ink, 0, w, (FLAT, ROUND))


@glyph("b")
def b(P):
    w = bowl_w(P)
    ink = stem(P, 0, 0, P.asc, head="l") | bowl(P, 0, w, -P.ov, P.xh + P.ov, "l")
    return Glyph(ink, 0, w, (FLAT, ROUND))


@glyph("d")
def d(P):
    w = bowl_w(P)
    ink = stem(P, w - P.S, 0, P.asc, head="l", foot="r") | bowl(P, 0, w, -P.ov, P.xh + P.ov, "r")
    return Glyph(ink, 0, w, (ROUND, FLAT))


@glyph("q")
def q(P):
    w = bowl_w(P)
    ink = stem(P, w - P.S, P.desc, P.xh, foot=feet(P)) | bowl(P, 0, w, -P.ov, P.xh + P.ov, "r")
    return Glyph(ink, 0, w, (ROUND, FLAT))


@glyph("g")
def g(P):
    if P.serif:
        return g_serif(P)
    w = bowl_w(P)
    ink = join(rect(w - P.S, 0, w, P.xh), tail(P, w - P.S, P.xh * .3, w * .055, P.desc - P.ov * .4),
               bowl(P, 0, w, -P.ov, P.xh + P.ov, "r"))
    return Glyph(ink, 0, w, (ROUND, FLAT))


def g_serif(P):
    """Two whole notes joined by a slur, with a struck ear."""
    w = P.ow * .93
    q = P.heavier(.9, .95)
    top, bot = .30 * P.xh, P.desc - 2
    outer, hole = q.ring(.04 * w, .80 * w, top, P.xh + P.ov)
    low, loop = q.ring(0, .93 * w, bot, .10 * P.xh, q.R * .92, q.R * .92, P.H * .95, P.turn * .8)
    neck = phrase((.24 * w, top + .1 * P.xh, 262, P.H), (.12 * w, .20 * P.xh, 270, P.R * .62),
                  (.40 * w, .068 * P.xh, 0, P.T * 1.5), (.72 * w, -.030 * P.xh, 334, P.T * 1.1))
    k = drop_r(P, .86)
    ear = phrase((.60 * w, P.xh * .93, 40, P.H), (min(.80 * w, w - 2.7 * k), P.xh + P.ov - P.T * .5, 0, P.H),
                 end=Drop(w - k, P.xh * .955, k * .95, 1.0))
    ink = join(outer.shape - hole.shape, low.shape - loop.shape, (neck - loop.shape) - hole.shape, ear - hole.shape)
    return Glyph(ink, 0, .93 * w, (ROUND * .8, OPEN * .6), anchor=.42 * w)


# ---------------------------------------------------------------- arches

@glyph("n")
def n(P):
    ink = stem(P, 0, 0, P.xh, head="l", foot=feet(P)) | arch(P, 0, P.nw, P.xh) | under(P, P.nw)
    return Glyph(ink, 0, P.nw, (FLAT, FLAT))


@glyph("h")
def h(P):
    ink = stem(P, 0, 0, P.asc, head="l", foot=feet(P)) | arch(P, 0, P.nw, P.xh) | under(P, P.nw)
    return Glyph(ink, 0, P.nw, (FLAT, FLAT))


@glyph("m")
def m(P):
    if P.mono:
        q = P.heavier(.84 - .0016 * P.grow, .9)
        w = 262 + q.S / 2
        q.nw = w
        ink = stem(q, 0, 0, P.xh) | arch(q, 0, w, P.xh, depth=.42, base=.4 * P.xh) | under(q, w)
        ink = ink | arch(q, w - q.S, 2 * w - q.S, P.xh, depth=.42, base=.4 * P.xh) | under(q, 2 * w - q.S)
        return Glyph(ink, 0, 2 * w - q.S, (FLAT, FLAT))
    w = P.nw * .94
    ink = join(stem(P, 0, 0, P.xh, head="l", foot=feet(P)), arch(P, 0, w, P.xh), under(P, w),
               arch(P, w - P.S, 2 * w - P.S, P.xh), under(P, 2 * w - P.S))
    return Glyph(ink, 0, 2 * w - P.S, (FLAT, FLAT))


@glyph("u")
def u(P):
    w = P.nw
    body = stem(P, 0, 0, P.xh, head="l", foot="r") | arch(P, 0, w, P.xh) | under(P, w, "r")
    return Glyph(body.turn(w / 2, P.xh / 2), 0, w, (FLAT, FLAT))


@glyph("r")
def r(P):
    S = P.S
    w = {"opus": 302, "serif": 304, "sans": 286, "mono": 400}[P.kind] + (0 if P.mono else 1.2 if P.grow > 0 else .55) * P.grow
    x = 70 if P.mono else 0
    ink = stem(P, x, 0, P.xh, head="l", foot="LR" if P.serif else "r")
    y1 = P.xh + P.ov
    if P.mono:
        ink = ink | slab(P, x - 70, x + S + 96, 0) | slab(P, x - 70, x + S / 2, P.xh, True)
    if P.drops:
        k = drop_r(P)
        near = w - 2 * k
        cx = x + S + (near - x - S) * .60
        body = path(corner(x + .3 * S, P.xh * .4), corner(x + S, P.xh * .4), at(x + S, P.xh * .66, 90),
                    at(cx, y1 - P.H * 1.15, 0), *_fall(Drop(w - k, y1 - .2 * P.xh, k)),
                    at(cx + k * .55, y1, 180), at(x + .3 * S, P.xh * .5, 270))
    else:
        t = P.H * 1.22
        body = path(corner(x + .3 * S, P.xh * .4), corner(x + S, P.xh * .4), at(x + S, P.xh * .56, 90),
                    corner(w, y1 - t - .012 * P.xh, 4), corner(w, y1 - .012 * P.xh, None, 172),
                    at(x + S + (w - x - S) * .72, y1, 180), at(x + .3 * S, P.xh * .5, 270))
    return Glyph(ink | body, 0, w, (FLAT if not P.mono else .5, OPEN * (.3 if P.drops else .5)), anchor=(x + w) / 2 - 8)


def _fall(drop):
    """A stroke falls into a drop on its right and comes back over it."""
    o = drop.oval
    return o.node(270).but(hi=None), o.node(0), o.node(90).but(ho=None)


# ---------------------------------------------------------------- a, s and the hooks

@glyph("a")
def a(P):
    S = P.S
    w = P.ow * (.86 if not P.mono else .92)
    y1 = P.xh + P.ov
    outer, hole = P.ring(.02 * w, w, y1 - P.xh * .92, y1, P.R, S, P.H)
    low = .3 * P.xh
    hr, ht = hole.node(90), hole.node(180)
    head = [corner(w - S, low), corner(w, low), outer.node(90).but(hi=None), outer.node(180).but(ho=None)]
    if P.drops:
        k = drop_r(P, .96)
        o_ = Oval.mid(.05 * w + k, y1 - .225 * P.xh, k, k * 1.1, -.24)
        head += [o_.node(270).but(hi=None), o_.node(0), o_.node(90).but(ho=None)]
    else:
        x, y, t = .07 * w, y1 - P.LEVEL * 1.1 * P.xh, P.H * 1.08
        head += [corner(x, y, 180 + P.FALL, None), corner(x, y - t, None, P.FALL)]
    head += [back(ht).but(hi=None), back(hr).but(ho=None)]
    more = max(P.grow, 0)
    top = P.xh * ((.60 if P.drops else .585) + .0005 * more)
    ink = path(*head) | stem(P, w - S, 0, P.xh * .5, foot="r")
    ink = ink | bowl(P, 0, w, -P.ov, top, "r", R=P.R * (.97 - .0014 * more), thin=P.H * (1.0 if P.drops else .94), notch=.08 * P.xh)
    return Glyph(ink, 0, w, (ROUND * .9, FLAT * .96))


@glyph("s")
def s(P):
    w = {"opus": 346, "serif": 340, "sans": 372, "mono": 420}[P.kind] + (1.4 if P.grow > 0 else .5) * P.grow * (0 if P.mono else 1)
    return Glyph(ess(P, w, -P.ov, P.xh + P.ov, P.S * (.98 - .0012 * max(P.grow, 0)) if P.drops else P.R, P.T), 0, w, (ROUND * 1.1, ROUND * 1.05))


def ess(P, w, y0, y1, R, t, lean=None, cap=False):
    """A slur laid over itself: fine at top and bottom, swelling through the turn. One edge is
    drawn; the other is the same edge turned half a revolution."""
    h = y1 - y0
    cx, cy = w / 2, (y0 + y1) / 2
    lean = (-35 if P.drops else -25) if lean is None else lean
    side = R * (.92 if P.drops else .99)
    spine = R * (1.08 if P.drops else 1.0)
    nx, ny = polar(lean + 90)
    out, inn = .260 * h, (.212 if P.drops else .235) * h
    if P.drops and R > .27 * w:
        # a heavy spine runs from turn to turn as one curve
        edge = [at(cx - .01 * w, y1, 180, 1.03), at(0, y1 - .285 * h, 270, ho=.245 * h), at(w - R * .87, y0 + .214 * h, 270, hi=.135 * h)]
    else:
        # the inside of the turn keeps moving: long handles into the extreme, short ones out of it
        edge = [at(cx - .01 * w, y1, 180, 1.03), at(0, y1 - out, 270, 1.0, ho=.115 * h),
                at(cx - nx * spine / 2, cy - ny * spine / 2, lean, 1.0, hi=.27 * w, ho=(.165 if P.drops else .19) * w),
                at(w - side, y0 + inn, 270, hi=(.088 if P.drops else .09) * h)]
    if P.drops:
        k = (.28 if cap else .31) * R + 12
        o_ = Oval.mid(k + .015 * w, y0 + .21 * h, k, k * 1.1, -.24)
        edge += [at(cx - .03 * w, y0 + t, 180), o_.node(90).but(hi=None), o_.node(180), o_.node(270).but(ho=None)]
        return path(*edge, *turned(edge, cx, cy))
    e, rise = t * 1.14, .08 * h
    edge += [at(cx - .02 * w, y0 + t, 180), corner(.04 * w, y0 + rise + e, 160, None), corner(.04 * w, y0 + rise, None, 340)]
    return path(*edge, *turned(edge, cx, cy))


@glyph("t")
def t(P):
    S = P.S
    w = {"opus": 300, "serif": 304, "sans": 306, "mono": 430}[P.kind] + .8 * P.grow * (0 if P.mono else 1)
    x = {"opus": 66, "serif": 66, "sans": 72, "mono": 110}[P.kind]
    top = P.xh * 1.235
    head = [corner(x + S, top), corner(x, top - (.42 * S if P.drops else 0))]
    body = path(*hook(P, x, 0, w - x - S), *head)
    bar = rect(0, P.xh - (P.H if P.drops else P.H * .98), w * (.93 if P.drops else .97), P.xh)
    return Glyph(body | bar, 0, w, (OPEN * .7, OPEN * .7), anchor=x + S / 2)


@glyph("f")
def f(P):
    S = P.S
    w = {"opus": 326, "serif": 326, "sans": 306, "mono": 440}[P.kind] + (1.2 if P.grow > 0 else .75) * P.grow * (0 if P.mono else 1)
    x = {"opus": 64, "serif": 64, "sans": 70, "mono": 128}[P.kind]
    y1 = P.asc + P.ov
    ink = stem(P, x, 0, P.xh, foot="LR" if P.serif else "r")
    knee = y1 - .33 * P.xh
    cx = x + S + (w - x - S) * .40
    if P.drops:
        k = drop_r(P)
        near = w - 2 * k
        cx = x + S + (near - x - S) * .60
        hook = path(corner(x, P.xh * .8), corner(x + S, P.xh * .8), at(x + S, knee, 90), at(cx, y1 - P.H * 1.15, 0),
                    *_fall(Drop(w - k, y1 - .2 * P.xh, k)), at(cx + k * .55, y1, 180), at(x, knee - .04 * P.xh, 270))
    else:
        t_ = P.H * 1.1
        hook = path(corner(x, P.xh * .8), corner(x + S, P.xh * .8), at(x + S, knee, 90), at(cx + 30, y1 - t_, 0),
                    *cut_end((cx + 34, y1), w, y1 - .022 * P.xh, t_, True),
                    at(cx + 34, y1, 180), at(x, knee - .02 * P.xh, 270))
    bar = rect(0, P.xh - (P.H if P.drops else P.H * .98), w * (.88 if P.drops else .95), P.xh)
    return Glyph(ink | hook | bar, 0, w, (OPEN * .7, -.1 if not P.mono else 0), anchor=x + S / 2 + 20)


@glyph("ıi")
def i(P, dotted=False):
    S = P.S
    if P.mono:
        x = 170
        ink = stem(P, x, 0, P.xh) | slab(P, 0, x + S / 2, P.xh, True) | slab(P, x + S / 2, x + S + 170, 0)
        return Glyph(ink, 0, 2 * x + S, (1, 1), anchor=x + S / 2 - 14)
    return Glyph(stem(P, 0, 0, P.xh, head="l", foot="LR" if P.serif else "r"), 0, S, (FLAT, FLAT),
                 anchor=S / 2 - (6 if P.drops else 0))


def dotted(P, base, y=None):
    y = P.xh + (.325 * P.xh if P.drops else .30 * P.xh) if y is None else y
    return Glyph(base.shape | dot(P, base.anchor, y), base.left, base.right, base.sb, base.anchor)


GLYPHS["i"] = lambda P: dotted(P, i(P))


@glyph("ȷ")
def j_base(P):
    S = P.S
    end = {"opus": -152, "serif": -146, "sans": -96, "mono": -230}[P.kind] - (.8 if P.grow > 0 else .3) * P.grow * (0 if P.mono else 1)
    ink = stem(P, 0, P.xh * .2, P.xh, head="l") | tail(P, 0, P.xh * .4, end, P.desc - P.ov * .4)
    if P.mono:
        ink = ink | slab(P, -170, S / 2, P.xh, True)
        return Glyph(ink, end, S, (1, 1), anchor=S / 2 - 14)
    return Glyph(ink, 0, S, (FLAT, FLAT), anchor=S / 2 - (6 if P.drops else 0))


GLYPHS["j"] = lambda P: dotted(P, j_base(P))


@glyph("l")
def l(P):
    S = P.S
    if P.opus or P.serif:
        return Glyph(stem(P, 0, 0, P.asc, head="l", foot="LR" if P.serif else "r"), 0, S, (FLAT, FLAT))
    w = S + (108 if P.sans else 250)
    x = 0 if P.sans else 150
    knee, b0, e_ = .2 * P.xh + .3 * S, P.T * 1.04, P.H * 1.06
    cx = x + S + (w - S) * .42
    lift = .01 * P.xh
    ink = path(at(x, knee, 270), at(cx, -P.ov * .6, 0), corner(x + w, lift, 7, None), corner(x + w, lift + e_, None, 187),
               at(cx + 8, b0 - P.ov * .6, 180), at(x + S, knee, 90), corner(x + S, P.asc), corner(x, P.asc))
    if P.mono:
        ink = ink | slab(P, 0, x + S / 2, P.asc, True)
    return Glyph(ink, 0, x + w, (FLAT, OPEN * .5), anchor=x + S / 2)


# ---------------------------------------------------------------- diagonals

def vee(P, w, h, S, t, flat=None, head=True):
    """v as one contour: a full stroke down and a fine one up, meeting in a cut point."""
    flat = (.30 * S + 6 if P.drops else .72 * S) if flat is None else flat
    m = w * (.505 if P.drops else .5)
    al, ar = m - flat / 2, m + flat / 2
    # each stroke keeps its horizontal width from top to foot
    inner = _cross((S, h), (S + al, 0), (w - t, h), (ar - t, 0))
    nodes = [corner(al, 0), corner(ar, 0)]
    if P.serif:
        nodes += _cap_right(P, (w, h), (ar, 0), P.spur * .8) + _cap_left(P, (w - t, h), (ar - t, 0), P.spur * .7)[::-1]
    else:
        nodes += [corner(w, h), corner(w - t, h)]
    nodes += [corner(*inner)]
    if P.serif:
        nodes += _cap_right(P, (S, h), (S + al, 0), P.spur * .7) + _cap_left(P, (0, h), (al, 0), P.spur * .9)[::-1]
    elif P.opus and head:
        nodes += [corner(S, h)] + _cap_left(P, (0, h), (al, 0), P.spur * .8)[::-1]
    else:
        nodes += [corner(S, h), corner(0, h)]
    return path(*nodes)


def _cross(a, b, c, d):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    p, q_ = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return (p * (x3 - x4) - (x1 - x2) * q_) / den, (p * (y3 - y4) - (y1 - y2) * q_) / den


def _along(top, foot, drop):
    k = drop / (top[1] - foot[1])
    return top[0] + (foot[0] - top[0]) * k, top[1] - drop


def _cap_left(P, top, foot, k):
    """Spur on the left of a diagonal's head, listed from the flat top round to the stroke."""
    d = bearing(top, foot)
    if P.serif:
        return bracket(P, top, d, -k, -1)[::-1]
    x, y = _along(top, foot, P.rise * .8)
    return [at(x, y, d), corner(top[0] - k, top[1] - P.tip, None, 330), corner(top[0] - k, top[1])]


def _cap_right(P, top, foot, k):
    d = bearing(foot, top)
    if P.serif:
        return bracket(P, top, d + 180, k, -1, home=True)
    x, y = _along(top, foot, P.rise * .8)
    return [at(x, y, d), corner(top[0] + k, top[1] - P.tip, 30, None), corner(top[0] + k, top[1])]


def diag_w(P):
    """Horizontal widths of the full and fine diagonals."""
    return (P.S * 1.15, P.H * 1.45) if P.drops else (P.S * 1.08, P.S * .98)


@glyph("v")
def v(P):
    w = {"opus": 434, "serif": 440, "sans": 450, "mono": 480}[P.kind] + .7 * P.grow * (0 if P.mono else 1)
    S, t_ = diag_w(P)
    return Glyph(vee(P, w, P.xh, S, t_), 0, w, (POINT, POINT))


@glyph("w")
def w_(P):
    S, t_ = diag_w(P)
    if P.mono:
        S, t_ = S * (.86 - .0014 * P.grow), t_ * (.82 - .0014 * P.grow)
    one = {"opus": 372, "serif": 380, "sans": 368, "mono": 292}[P.kind] + .72 * P.grow * (0 if P.mono else 1)
    if P.mono:
        one = 272 + S / 2
    step = one - (t_ if P.drops else (S + t_) / 2)
    flat = None if P.drops else .74 * S
    q = P
    left = vee(q, one, P.xh, S, t_, flat)
    if P.serif:
        q = _plain(P)
        left = vee(P, one, P.xh, S, t_, flat) & rect(-500, -50, one, 2000)
    right = vee(q, one, P.xh, S, t_, flat, head=False).move(step, 0)
    if P.serif:
        right = right | (vee(P, one, P.xh, S, t_, flat).move(step, 0) & rect(step + one - t_ * 1.5, -50, 3000, 2000))
    return Glyph(left | right, 0, one + step, (POINT, POINT))


def _plain(P):
    from copy import copy
    q = copy(P)
    q.serif, q.sans = False, True
    return q


@glyph("y")
def y(P):
    w = {"opus": 434, "serif": 440, "sans": 450, "mono": 480}[P.kind] + .7 * P.grow * (0 if P.mono else 1)
    h = P.xh
    S, t_ = diag_w(P)
    flat = .30 * S + 6 if P.drops else .72 * S
    m = w * (.505 if P.drops else .5)
    al, ar = m - flat / 2, m + flat / 2
    bottom = P.desc - P.ov * .4
    slope = bearing((w, h), (ar, 0))
    def right(yy):
        return ar + (w - ar) * yy / h
    low = -.10 * P.xh
    if P.drops:
        k = drop_r(P, .96)
        t0 = P.T * 1.15
        end = -.075 * w
        d_ = Drop(end + k, bottom + .185 * P.xh, k).oval
        bx = end + (ar - end) * .42
        arm = path(corner(w - t_, h), at(right(low) - t_ * 1.2, low, slope), at(bx, bottom + t0, 180),
                   *(back(d_.node(k_)) if False else d_.node(k_) for k_ in ()),
                   d_.node(90).but(hi=None) if False else at(d_.node(90).x, d_.node(90).y, 90, ho=d_.node(90).ho),
                   d_.node(180), d_.node(270).but(ho=None),
                   at(bx - k * .3, bottom, 0), at(right(low) , low, slope + 180), corner(w, h))
    else:
        t0 = P.T
        x0 = .06 * w
        arm = path(corner(w - t_, h), at(right(low) - t_, low, slope), corner(x0 + 20, bottom + t0, 180, None),
                   corner(x0 + 20, bottom, None, 0), at(right(low), low, slope + 180), corner(w, h))
    if P.serif:
        arm = arm | path(*_cap_right(P, (w, h), (ar, 0), P.spur * .8), *_cap_left(P, (w - t_, h), (ar - t_, 0), P.spur * .7)[::-1])
    x0, y0 = al + S, 0
    body = [corner(S, h)] + (_cap_left(P, (0, h), (al, 0), P.spur * .8)[::-1] if P.opus else [corner(0, h)])
    if P.serif:
        body = _cap_right(P, (S, h), (S + al, 0), P.spur * .7) + _cap_left(P, (0, h), (al, 0), P.spur * .9)[::-1]
    e_ = -.35
    leg = path(corner(al + (al) * -e_ * 0 + al * .35, -.35 * h), corner(S + al * 1.35, -.35 * h), *body)
    # the full stroke stops inside the fine one
    side = poly((right(-.4 * h) - t_ * .4, -.4 * h), (right(1.1 * h) - t_ * .4, 1.1 * h), (-900, 1.1 * h), (-900, -.4 * h))
    return Glyph(arm | (leg & side), 0, w, (POINT, POINT), low=0)


def fork(t, run):
    """How high (as a share of its height) the arm of k or K leaves a stem run units from its end, so
    that a stroke t wide meets the stem clear of the foot."""
    return (.09 + t / run) / (1 + t / run)


@glyph("k")
def k_(P):
    S = P.S
    w = {"opus": 430, "serif": 440, "sans": 424, "mono": 456}[P.kind] + (1.5 if P.grow > 0 else .8) * P.grow * (0 if P.mono else 1)
    st = stem(P, 0, 0, P.asc, head="l", foot="LR" if P.serif else "")
    D, t_ = diag_w(P)
    if P.drops:
        t_ *= 1.1
    ax = w * (.95 if P.drops else .97)
    y0 = P.xh * (.36 if P.drops else max(.33, fork(t_, ax - t_ - S)))
    def edge(yy):
        return S + (ax - t_ - S) * (yy - y0) / (P.xh - y0)
    foot_y = y0 - (t_ + .2 * S) * (P.xh - y0) / (ax - t_ - S)
    arm = poly((edge(foot_y), foot_y), (edge(foot_y) + t_, foot_y), (ax, P.xh), (ax - t_, P.xh))
    top = P.xh * 1.1
    fx = w + (4 if P.drops else 0)
    hit = P.xh * (.60 if P.drops else .58)
    slope = (edge(hit) + t_ * .5 - (fx - D)) / hit
    leg = poly((fx - D, 0), (fx, 0), (fx + slope * top, top), (fx - D + slope * top, top))
    region = poly((edge(-.2 * P.xh) + t_ * .5, -.2 * P.xh), (2000, -.2 * P.xh), (2000, 1.2 * P.xh), (edge(1.2 * P.xh) + t_ * .5, 1.2 * P.xh))
    ink = join(st, arm & rect(S * .5, -50, 2000, 2000), leg & region)
    if P.serif:
        ink = ink | path(*_cap_right(P, (ax, P.xh), (S + t_, y0), P.spur * .7),
                         *_cap_left(P, (ax - t_, P.xh), (S, y0), P.spur * .7)[::-1])
        ink = ink | under(P, fx, "r", lean=slope)
    return Glyph(ink, 0, w, (FLAT, POINT * .7))


@glyph("x")
def x(P):
    w = {"opus": 430, "serif": 440, "sans": 440, "mono": 480}[P.kind] + .8 * P.grow * (0 if P.mono else 1)
    S, t_ = diag_w(P)
    S, t_ = S * 1.04, t_ * 1.06
    h = P.xh
    a, b_ = 6, w - 6
    full = poly((w - S, 0), (w, 0), (S, h), (0, h))
    fine = poly((a, 0), (a + t_, 0), (b_, h), (b_ - t_, h))
    ink = full | fine
    if P.serif:
        from capitals import fine_stroke, full_stroke
        ink = full_stroke(P, 0, w, h, S, k=P.spur * .85) | fine_stroke(P, a, b_, h, t_, "Lr", "Lr", k=P.spur * .75)
    if P.opus:
        nodes = [corner(S * .9, h)] + _cap_left(P, (0, h), (w - S, 0), P.spur * .8)[::-1]
        ink = ink | path(corner(_along((0, h), (w - S, 0), P.rise * .8)[0] + S * .5, h - P.rise * .8), *nodes)
        ink = ink | path(corner(_along((0, h), (w - S, 0), P.rise * .8)[0] + S * .5, h - P.rise * .8), *nodes).turn(w / 2, h / 2)
    return Glyph(ink, 0, w, (POINT, POINT))


@glyph("z")
def z(P):
    w = {"opus": 384, "serif": 392, "sans": 398, "mono": 440}[P.kind] + .6 * P.grow * (0 if P.mono else 1)
    return Glyph(zed(P, w, P.xh, P.S * 1.12 if P.drops else P.S * 1.1, P.H * 1.12 if P.drops else P.H), 0, w,
                 (ROUND * .8, ROUND * .8))


def zed(P, w, h, S, t, spur=.17):
    """z as one contour, turned about its centre."""
    a, b_ = .02 * w, .98 * w
    def right(yy):
        return w - (w - S) * (h - yy) / h
    half = [corner(0, 0), corner(b_, 0)]
    if P.drops:
        k = spur * h + .3 * t
        half += [corner(b_ + .02 * w, t + k), corner(b_ + .02 * w - P.tip, t + k, None, 256), at(b_ - k * .95, t, 180)]
    else:
        half += [corner(b_, t)]
    half += [corner(right(t), t)]
    return path(*half, *turned(half, w / 2, h / 2))
