"""The italic lowercase: its own cursive letters, drawn upright here and slanted by the face.

A cursive stem enters by a fine hook at the upper left and leaves by the same hook turned, at the
lower right. So n turned is u, x and f land on themselves, and drops keep to the upper right and
lower left.
"""

from math import sin, radians

from outline import (Drop, Node, Oval, Shape, at, bearing, corner, join, path, phrase, polar, poly, rect, turned)
from parts import (FLAT, OPEN, POINT, ROUND, Glyph, arch, back, bowl, dot, drop_r, feet, fine_end, hook, slab, stem, tail)
from lower import dotted, ess, zed

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def cstem(P, x, y0, y1, enter=False, leave=False, head="", foot="", w=None, reach=None, lead=None):
    """A cursive stem: hooks at the upper left and lower right where asked."""
    w = P.S if w is None else w
    base = hook(P, x, y0, reach, w=w) if leave else [corner(x, y0), corner(x + w, y0)]
    if enter:
        top = turned(hook(P, x, y0, P.lead if lead is None else lead, w=w), x + w / 2, (y0 + y1) / 2)
    else:
        top = [corner(x + w, y1), corner(x, y1)]
    ink = path(*base, *top)
    if head or foot:
        ink = ink | stem(P, x, y0 if foot else (y0 + y1) / 2, y1 if head else (y0 + y1) / 2, w, head, foot)
    return ink


def spring(P, x0, x1, top, w=None, thin=None):
    """A cursive arch: it leaves the stem low and fine."""
    w = P.S if w is None else w
    low = (.19 if P.drops else .15) - .0009 * P.grow
    return arch(P, x0, x1, top, w, depth=.6, thin=P.H * .86 if thin is None else thin, turn=P.turn * .55,
                notch=P.xh * low, land=.32 * P.xh, base=.26 * P.xh)


@glyph("n")
def n(P):
    w = P.nw
    ink = join(cstem(P, 0, 0, P.xh, enter=P.enter), spring(P, 0, w, P.xh), cstem(P, w - P.S, 0, P.xh * .3, leave=True))
    return Glyph(ink, 0, w, (P.before, P.after), low=0)


@glyph("h")
def h(P):
    w = P.nw
    ink = join(stem(P, 0, 0, P.asc, head="l"), spring(P, 0, w, P.xh), cstem(P, w - P.S, 0, P.xh * .3, leave=True))
    return Glyph(ink, 0, w, (P.before, P.after))


@glyph("m")
def m(P):
    if P.mono:
        q = P.heavier(.84 - .0016 * P.grow, .9)
        w = 254 + q.S / 2
    else:
        q, w = P, P.nw * .93
    b = 2 * w - q.S
    ink = join(cstem(q, 0, 0, P.xh, enter=P.enter), spring(q, 0, w, P.xh), rect(w - q.S, 0, w, P.xh * .3),
               spring(q, w - q.S, b, P.xh), cstem(q, b - q.S, 0, P.xh * .3, leave=True, reach=40 if P.mono else None))
    return Glyph(ink, 0, b, (P.before, P.after))


@glyph("u")
def u(P):
    w = P.nw
    body = join(cstem(P, 0, 0, P.xh, enter=True), spring(P, 0, w, P.xh),
                cstem(P, w - P.S, 0, P.xh * .3, leave=P.enter, reach=P.lead))
    return Glyph(body.turn(w / 2, P.xh / 2), 0, w, (P.before, P.after))


@glyph("ıi")
def i(P):
    if P.mono:
        S, x = P.S, 150
        ink = cstem(P, x, 0, P.xh, leave=True, reach=150) | slab(P, 0, x + S / 2, P.xh, True)
        return Glyph(ink, 0, 2 * x + S, (1, 1), anchor=x + S / 2 - 8)
    return Glyph(cstem(P, 0, 0, P.xh, enter=P.enter, leave=True), 0, P.S, (P.before, P.after), anchor=P.S / 2)


GLYPHS["i"] = lambda P: dotted(P, i(P))


@glyph("l")
def l(P):
    if P.mono:
        S, x = P.S, 150
        ink = cstem(P, x, 0, P.asc, leave=True, reach=170) | slab(P, 0, x + S / 2, P.asc, True)
        return Glyph(ink, 0, 2 * x + S + 10, (1, 1), anchor=x + S / 2)
    ink = cstem(P, 0, 0, P.asc * .5, leave=True) | stem(P, 0, P.asc * .4, P.asc, head="l")
    return Glyph(ink, 0, P.S, (P.before, P.after))


@glyph("ȷ")
def j_base(P):
    S = P.S
    end = {"opus": -166, "serif": -160, "sans": -108, "mono": -230}[P.kind] - .3 * P.grow
    ink = cstem(P, 0, P.xh * .3, P.xh, enter=P.enter) | tail(P, 0, P.xh * .4, end, P.desc - P.ov * .4)
    if P.mono:
        ink = ink | slab(P, -160, S / 2, P.xh, True)
        return Glyph(ink, end, S, (1, 1), anchor=S / 2 - 8)
    return Glyph(ink, 0, S, (FLAT, FLAT), anchor=S / 2)


GLYPHS["j"] = lambda P: dotted(P, j_base(P))


def cbowl_w(P):
    return P.ow - .02 * P.S


@glyph("a")
def a(P):
    w = cbowl_w(P)
    ink = join(bowl(P, 0, w, -P.ov, P.xh + P.ov, "r"), rect(w - P.S, P.xh * .3, w, P.xh),
               cstem(P, w - P.S, 0, P.xh * .5, leave=True))
    return Glyph(ink, 0, w, (ROUND, P.after))


@glyph("d")
def d(P):
    w = cbowl_w(P)
    ink = join(bowl(P, 0, w, -P.ov, P.xh + P.ov, "r"), stem(P, w - P.S, P.xh * .3, P.asc, head="l"),
               cstem(P, w - P.S, 0, P.xh * .5, leave=True))
    return Glyph(ink, 0, w, (ROUND, P.after))


@glyph("p")
def p(P):
    w = cbowl_w(P)
    ink = join(cstem(P, 0, P.desc * .3, P.xh, enter=P.enter), stem(P, 0, P.desc, 60, foot="r" if P.drops else ""),
               bowl(P, 0, w, -P.ov, P.xh + P.ov, "l"))
    return Glyph(ink, 0, w, (P.before, ROUND))


@glyph("r")
def r(P):
    S = P.S
    x = 74 if P.mono else 0
    w = x + {"opus": 296, "serif": 298, "sans": 280, "mono": 350}[P.kind] + .55 * P.grow
    ink = cstem(P, x, 0, P.xh, enter=P.enter)
    if P.mono:
        ink = ink | slab(P, 0, x + S / 2, P.xh, True)
    y1 = P.xh + P.ov
    if P.drops:
        k = drop_r(P)
        near = w - 2 * k
        cx = x + S + (near - x - S) * .66
        o_ = Oval.mid(w - k, y1 - .19 * P.xh, k, k * 1.1, -.24)
        body = path(corner(x + .4 * S, P.xh * .3), corner(x + S, P.xh * .3), at(x + S, P.xh * .52, 90),
                    at(cx, y1 - P.H * 1.15, 0), o_.node(270).but(hi=None), o_.node(0), o_.node(90).but(ho=None),
                    at(cx + k * .6, y1, 180), at(x + .45 * S, P.xh * .40, 270))
    else:
        t = P.H * 1.18
        body = path(corner(x + .3 * S, P.xh * .3), corner(x + S, P.xh * .3), at(x + S, P.xh * .5, 90),
                    corner(w, y1 - t - .014 * P.xh, 4, None), corner(w, y1 - .014 * P.xh, None, 172),
                    at(x + S + (w - x - S) * .74, y1, 180), at(x + .4 * S, P.xh * .42, 270))
    return Glyph(ink | body, 0, w, (FLAT if not P.mono else .5, OPEN * (.3 if P.drops else .5)), anchor=(x + w) / 2 - 8)


@glyph("f")
def f(P):
    """An integral sign with a bar: it turns onto itself."""
    S = P.S
    end = {"opus": 154, "serif": 150, "sans": 116, "mono": 176}[P.kind] + .35 * P.grow * (0 if P.mono else 1)
    y1, y0 = P.asc + P.ov, P.desc - P.ov * .4
    mid = (y0 + y1) / 2
    lower = tail(P, 0, mid + 20, -end, y0)
    ink = lower | lower.turn(S / 2, mid)
    out = end * .66 if not P.mono else end * .9
    bar = rect(-out + 30, P.xh - (P.H if P.drops else P.H * .98), S + out, P.xh)
    return Glyph(ink | bar, -out + 30, S + end * .8, (.1, -.3 if not P.mono else 0), anchor=S / 2 + 20)


@glyph("e")
def e(P):
    r_ = P.ow * .93
    y0, y1 = -P.ov, P.xh + P.ov
    outer, hole = P.ring(0, r_, y0, y1)
    h_ = P.H * (.98 if P.drops else .94)
    lean = 14 if P.drops else 8
    cx, cy = r_ * .5, P.xh * (.485 if P.drops else .48)
    up = rect(-900, h_ / 2, 1900, 1900).rotate(lean).move(cx, cy)
    k = sin(radians(lean)) / (1 - sin(radians(lean)) ** 2) ** .5
    def bar(xx):
        return cy + (xx - cx) * k - h_ / 2 * (1 + k * k) ** .5
    lo, hi = 1.0, 3.0
    for _ in range(50):
        u_ = (lo + hi) / 2
        px, py = hole.point(u_)
        lo, hi = (u_, hi) if py > bar(px) else (lo, u_)
    x, w = (r_ * .88, None) if P.drops else (r_ * .92, P.H * 1.06)
    ue = outer.where(x=x, near=3.5)
    d_, a_, b_ = fine_end(P, outer, ue, P.end if w is None else w, cut=None if w is None else 90)
    ax, ay = a_[0] - b_[0], a_[1] - b_[1]
    q = 80 / (ax * ax + ay * ay) ** .5
    arc = hole.arc(u_, 3)
    gap = path(arc[0].but(into=None), *arc[1:-1], arc[-1].but(ho=None), corner(*b_, d_ + (3 if w is None else 0), None),
               corner(a_[0] + ax * q, a_[1] + ay * q), corner(r_ + 300, a_[1] + ay * q), corner(r_ + 300, bar(r_ + 300)))
    return Glyph(outer.shape - (hole.shape & up) - gap, 0, r_, (ROUND, ROUND * .8))


@glyph("k")
def k(P):
    """A stem, a small closed loop and a leg that leaves like every other stem."""
    S = P.S
    w = {"opus": 408, "serif": 410, "sans": 400, "mono": 430}[P.kind] + .75 * P.grow * (0 if P.mono else 1)
    st = stem(P, 0, 0, P.asc, head="l")
    y1, y0 = P.xh + P.ov, .40 * P.xh
    top = Oval(S * .4, y0 - .02 * P.xh, w * .90, y1, 0, P.sq)
    R = P.R * .82
    hole = Oval(S + 2, y0 + P.H * .9, w * .90 - R, y1 - P.H * 1.25, .35 if P.drops else .2)
    loop = (top.shape - hole.shape) & rect(S * .5, -50, 2000, 2000)
    D = S * 1.02
    x1 = w - D * 1.02
    foot = hook(P, x1, 0, P.exit * .8, w=D)
    (ax, ay), (bx, by) = top.point(2.86), top.point(3.36)
    lift = P.H * .6
    leg = path(corner(ax, ay + lift), at(x1, .22 * P.xh, 276), *foot[1:5], at(x1 + D, .22 * P.xh, 96), corner(bx - lift * .5, by + lift * .7))
    leg = leg - hole.shape
    return Glyph(join(st, loop, leg), 0, w, (P.before, P.after))


def bead(P, w, foot, h_, t):
    """A fine stroke that climbs from the foot (inner corner, outer corner) and closes over a drop at
    the top right, hanging inside it."""
    k = drop_r(P, 1.04)
    o_ = Oval.mid(w - k, h_ + P.ov - k * 1.08, k, k * 1.08, -.24)
    right = o_.node(90)
    (ix, iy), (ox, oy) = foot
    arm = path(corner(ox, oy, None, 46), at(right.x, right.y, 90), corner(right.x - t, right.y, None, 268), corner(ix, iy, 226, None))
    return arm | o_.shape


def cvee(P, w):
    """v as one phrase: in by the hook, down the full stroke, and up fine into a drop."""
    S, h_ = P.S, P.xh
    foot = w * .47
    heel, toe, crook = (foot - S * .10, -P.ov * .7), (foot + S * .22, -P.ov * .7), (foot + S * .14, P.H * 1.6)
    entry = turned(hook(P, 0, 0, P.lead, w=S), S / 2, h_ / 2)
    full = path(corner(*heel, 318, None), corner(*toe), corner(*crook), at(S, h_ * .56, 90), *entry[1:5], at(0, h_ * .62, 270))
    return full | bead(P, w, (crook, toe), h_, P.H * 1.3)


@glyph("v")
def v(P):
    if not P.drops:
        from lower import v as roman_v
        return roman_v(P)
    w = {"opus": 392, "serif": 398}[P.kind] + .7 * P.grow
    return Glyph(cvee(P, w), 0, w, (P.before, OPEN))


@glyph("w")
def w_(P):
    if not P.drops:
        from lower import w_ as roman_w
        return roman_w(P)
    w = {"opus": 392, "serif": 398}[P.kind] * .93 + .7 * P.grow
    S, h_ = P.S, P.xh
    foot = w * .47
    heel, toe, crook = (foot - S * .10, -P.ov * .7), (foot + S * .22, -P.ov * .7), (foot + S * .14, P.H * 1.6)
    entry = turned(hook(P, 0, 0, P.lead, w=S), S / 2, h_ / 2)
    step = w - S * .30
    fine = P.H * 1.3
    left = path(corner(*heel, 318, None), corner(*toe), corner(*crook), at(S, h_ * .56, 90), *entry[1:5], at(0, h_ * .62, 270))
    rise = path(corner(*toe, None, 46), corner(step + S * .5, h_ * .84, 82, None), corner(step + S * .5 - fine, h_ * .84, None, 260),
                corner(*crook, 226, None))
    right = path(corner(heel[0], heel[1], 318, None), corner(*toe), corner(*crook), at(S, h_ * .56, 90), corner(S, h_),
                 corner(0, h_), at(0, h_ * .62, 270)) | bead(P, w, (crook, toe), h_, fine)
    return Glyph(join(left, rise, right.move(step, 0)), 0, step + w, (P.before, OPEN))


@glyph("y")
def y(P):
    w = P.nw
    body = join(rect(0, P.xh * .2, P.S, P.xh), spring(P, 0, w, P.xh),
                cstem(P, w - P.S, 0, P.xh * .3, leave=P.enter, reach=P.lead)).turn(w / 2, P.xh / 2)
    ink = body | tail(P, w - P.S, P.xh * .4, w * .04, P.desc - P.ov * .4)
    return Glyph(ink, 0, w, (P.before, FLAT))


@glyph("x")
def x(P):
    if not P.drops:
        from lower import x as roman_x
        return roman_x(P)
    w = {"opus": 396, "serif": 402}[P.kind] + 1.1 * P.grow
    S, h_, t = P.S * 1.08, P.xh, P.H * 1.5
    cx, cy = w / 2, h_ / 2
    out, tip = P.exit * .5, P.end
    nx, ny = polar(142)
    half = [at(cx - S * .55, cy, 292), at(cx + w * .36, -P.ov, 0), corner(w + out, .13 * h_, 52, None),
            corner(w + out + nx * tip, .13 * h_ + ny * tip, None, 224), at(cx + w * .42, -P.ov + P.T * 1.1, 180)]
    full = path(*half, *turned(half, cx, cy))
    k = drop_r(P)
    y1 = h_ + P.ov
    o_ = Oval.mid(w + out * .5 - k, y1 - .19 * h_, k, k * 1.1, -.24)
    crest = o_.l - k * .42
    arm = path(corner(cx + t * .9, cy - t * .3, None, 50), at(crest, y1 - P.H * 1.12, 0), o_.node(270).but(hi=None),
               o_.node(0), o_.node(90).but(ho=None), at(crest + k * .25, y1, 180), corner(cx - t * .7, cy + t * .3, 234, None))
    return Glyph(join(full, arm, arm.turn(cx, cy)), 0, w, (ROUND, ROUND))


@glyph("z")
def z(P):
    w = {"opus": 360, "serif": 366, "sans": 380, "mono": 430}[P.kind] + .6 * P.grow * (0 if P.mono else 1)
    return Glyph(zed(P, w, P.xh, P.S * 1.12 if P.drops else P.S * 1.1, P.H * 1.12 if P.drops else P.H), 0, w,
                 (ROUND * .8, ROUND * .8))
