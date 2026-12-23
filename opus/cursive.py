"""The italic lowercase: its own cursive letters, drawn upright here and slanted by the face.

A cursive stem enters by a fine hook at the upper left and leaves by the same hook turned, at the
lower right. So n turned is u, x and f land on themselves, and drops keep to the upper right and
lower left.
"""

from math import sin, radians

from outline import (Drop, Node, Oval, Shape, at, bearing, corner, join, path, phrase, polar, poly, rect, turned)
from parts import (FLAT, OPEN, POINT, ROUND, Glyph, arch, back, bowl, cut_end, dot, drop_r, feet, hook, slab, stem, tail)
from lower import dotted, ess, eye, zed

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
        head = ""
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
                notch=P.xh * low, land=.32 * P.xh, base=.31 * P.xh)


@glyph("n")
def n(P):
    w = P.nw
    ink = join(cstem(P, 0, 0, P.xh, enter=P.enter), spring(P, 0, w, P.xh), cstem(P, w - P.S, 0, P.xh * .32, leave=True))
    return Glyph(ink, 0, w, (P.before, P.after), low=0)


@glyph("h")
def h(P):
    w = P.nw
    ink = join(cstem(P, 0, 0, P.asc, enter=P.enter), spring(P, 0, w, P.xh), cstem(P, w - P.S, 0, P.xh * .32, leave=True))
    return Glyph(ink, 0, w, (P.before, P.after))


@glyph("m")
def m(P):
    if P.mono:
        q = P.heavier(.84 - .0016 * P.grow, .9)
        w = 254 + q.S / 2
    else:
        q, w = P, P.nw * .93
    b = 2 * w - q.S
    ink = join(cstem(q, 0, 0, P.xh, enter=P.enter), spring(q, 0, w, P.xh), rect(w - q.S, 0, w, P.xh * .32),
               spring(q, w - q.S, b, P.xh), cstem(q, b - q.S, 0, P.xh * .32, leave=True, reach=40 if P.mono else None))
    return Glyph(ink, 0, b, (P.before, P.after))


@glyph("u")
def u(P):
    w = P.nw
    body = join(cstem(P, 0, 0, P.xh, enter=True), spring(P, 0, w, P.xh),
                cstem(P, w - P.S, 0, P.xh * .32, leave=P.enter, reach=P.lead))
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
    ink = cstem(P, 0, 0, P.asc, enter=P.enter, leave=True)
    return Glyph(ink, 0, P.S, (P.before, P.after))


@glyph("ȷ")
def j_base(P):
    S = P.S
    end = {"opus": -166, "serif": -160, "sans": -108, "mono": -230}[P.kind] - (.8 if P.grow > 0 else .3) * P.grow * (0 if P.mono else 1)
    ink = cstem(P, 0, P.xh * .3, P.xh, enter=P.enter) | tail(P, 0, P.xh * .4, end, P.desc - P.ov * .4)
    if P.mono:
        ink = ink | slab(P, -160, S / 2, P.xh, True)
        return Glyph(ink, end, S, (1, 1), anchor=S / 2 - 8)
    return Glyph(ink, 0, S, (FLAT, FLAT), anchor=S / 2)


GLYPHS["j"] = lambda P: dotted(P, j_base(P))


def cbowl_w(P):
    """Bowls beside a leaning stem are set a little wider, so their holes match the o."""
    return P.ow - .02 * P.S + (14 if not P.mono else 0)


@glyph("b")
def b(P):
    w = cbowl_w(P)
    ink = cstem(P, 0, 0, P.asc, enter=P.enter) | bowl(P, 0, w, -P.ov, P.xh + P.ov, "l")
    return Glyph(ink, 0, w, (P.before, ROUND))


@glyph("q")
def q(P):
    w = cbowl_w(P)
    ink = stem(P, w - P.S, P.desc, P.xh, foot=feet(P)) | bowl(P, 0, w, -P.ov, P.xh + P.ov, "r")
    return Glyph(ink, 0, w, (ROUND, FLAT))


@glyph("a")
def a(P):
    w = cbowl_w(P)
    ink = join(bowl(P, 0, w, -P.ov, P.xh + P.ov, "r"), rect(w - P.S, P.xh * .3, w, P.xh),
               cstem(P, w - P.S, 0, P.xh * .5, leave=True))
    return Glyph(ink, 0, w, (ROUND, P.after))


@glyph("d")
def d(P):
    w = cbowl_w(P)
    ink = join(bowl(P, 0, w, -P.ov, P.xh + P.ov, "r"), cstem(P, w - P.S, P.xh * .3, P.asc, enter=P.enter),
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
    w = x + {"opus": 296, "serif": 298, "sans": 280, "mono": 350}[P.kind] + (0 if P.mono else 1.1 if P.grow > 0 else .55) * P.grow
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
        t, crest = P.H * 1.18, x + S + (w - x - S) * .74
        body = path(corner(x + .3 * S, P.xh * .3), corner(x + S, P.xh * .3), at(x + S, P.xh * .5, 90),
                    corner(w, y1 - t - .014 * P.xh, 4, None), cut_end((crest, y1), w, y1 - .014 * P.xh, t, True)[1],
                    at(crest, y1, 180), at(x + .4 * S, P.xh * .42, 270))
    return Glyph(ink | body, 0, w, (FLAT if not P.mono else .5, OPEN * (.3 if P.drops else .5)), anchor=(x + w) / 2 - 8)


@glyph("f")
def f(P):
    """An integral sign with a bar: it turns onto itself."""
    S = P.S
    end = {"opus": 154, "serif": 150, "sans": 116, "mono": 176}[P.kind] + (.7 if P.grow > 0 else .35) * P.grow * (0 if P.mono else 1)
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
    h_ = P.H * (.98 if P.drops else .94)
    return Glyph(eye(P, r_, P.xh * .485 - h_ * .5, h_, 14 if P.drops else 8), 0, r_, (ROUND, ROUND * .8))


@glyph("k")
def k(P):
    """A stem, a fine arm that rises to the upper right as the slur of x does, and the leg of x: the
    white between stem and arm is open at the top, where h is closed."""
    S, h_ = P.S, P.xh
    w = {"opus": 404, "serif": 408, "sans": 408, "mono": 440}[P.kind] + (1.45 if P.grow > 0 else .75) * P.grow * (0 if P.mono else 1)
    st = cstem(P, 0, 0, P.asc, enter=P.enter)
    x0, y0 = S * .7, .40 * h_
    if P.drops:
        t, k_, y1 = P.H * 1.5, drop_r(P), h_ + P.ov
        o_ = Oval.mid(w * .97 - k_, y1 - .17 * h_, k_, k_ * 1.1, -.24)
        crest = o_.l - k_ * .34
        rise = bearing((x0, y0), (crest, y1))
        mx, my = polar(rise + 90)
        arm = path(at(crest + k_ * .12, y1, 180), corner(x0 + mx * t / 2, y0 + my * t / 2, rise + 184, None),
                   corner(x0 - mx * t / 2, y0 - my * t / 2, None, rise + 4), at(crest, y1 - P.H * 1.2, 0),
                   o_.node(270).but(hi=None), o_.node(0), o_.node(90).but(ho=None))
    else:
        t, y1 = S * .98, h_
        crest = w * .97 - t
        low = y0 - .3 * S * (y1 - y0) / (crest - x0)
        arm = poly((x0 - t * .5 - .3 * S, low), (x0 + t * .5 - .3 * S, low), (crest + t, y1), (crest, y1)) & rect(S * .5, 0, 2000, 2000)

    def along(share):
        return x0 + (crest - x0) * share, y0 + (y1 - y0) * share
    bx, by = along(.38 - (.0012 if P.drops else .0016) * max(0, P.grow))
    dx, dy = polar(FALLS - 90)
    ax, ay = bx + S * .98 * dx, by + S * .98 * dy
    if P.drops:
        out, tip = P.exit * .5, P.end
        nx, ny = polar(142)
        foot = [at(w * .86, -P.ov, 0), corner(w + out, .13 * h_, 52, None), corner(w + out + nx * tip, .13 * h_ + ny * tip, None, 224),
                at(w * .90, -P.ov + P.T * 1.1, 180)]
    else:
        _, under_, cut, top, inner, _ = hook(P, w - S, 0, P.exit * .8)
        foot = [under_.but(x=w * .90), cut, top, inner.but(x=max(inner.x, w * .96))]
    leg = path(corner(ax, ay, None, bearing((ax, ay), (foot[0].x, foot[0].y)) - 10), *foot, corner(bx, by, FALLS - 184, None))
    return Glyph(join(st, arm, leg), 0, w, (P.before, ROUND if P.drops else .75))


FALLS = 306


def cvee(P, w, head=True):
    """v: a full stroke down to a cut foot, then a round that climbs fine, fills out at the upper
    right and closes to a point, as the ring of the o does."""
    S, h_ = P.S, P.xh
    flat = .24 * S + 6
    foot = w * .37 - flat / 2
    R, t = P.R * 1.02, P.H * 1.15
    y1 = h_ + P.ov
    entry = turned(hook(P, 0, 0, P.lead, w=S), S / 2, h_ / 2)[1:5] if head else [corner(S, h_), corner(0, h_)]
    crook = (foot + S * .66, .18 * h_ + t * .3)
    inside = y1 - t * 1.32
    tip = (w * .50, inside - .035 * h_ + P.end * .9)
    return path(corner(foot, 0, 306, None), corner(foot + flat, 0, None, 34), at(w, h_ * .60, 90), at(w * .74, y1, 180),
                corner(*tip, 212, None), corner(tip[0] + P.end * .5, tip[1] - P.end * .9, None, 24), at(w * .70, inside, 0),
                at(w - R, h_ * .64, 270), corner(*crook, 218, None), at(S, h_ * .52, 90), *entry, at(0, h_ * .60, 270))


@glyph("v")
def v(P):
    if not P.drops:
        from lower import v as roman_v
        return roman_v(P)
    w = {"opus": 402, "serif": 408}[P.kind] + 1.2 * P.grow
    return Glyph(cvee(P, w), 0, w, (P.before, ROUND))


@glyph("w")
def w_(P):
    if not P.drops:
        from lower import w_ as roman_w
        return roman_w(P)
    w = {"opus": 392, "serif": 398}[P.kind] + 1.15 * P.grow
    S, h_ = P.S, P.xh
    step = w * .93 - S * .5
    flat = .24 * S + 6
    foot = w * .37 - flat / 2
    entry = turned(hook(P, 0, 0, P.lead, w=S), S / 2, h_ / 2)[1:5]
    t = P.H * 1.15
    crook = (foot + S * .66, .18 * h_ + t * .3)
    left = path(corner(foot, 0, 306, None), corner(foot + flat, 0, None, 34), corner(step + S * .4, h_ * .72, 74, None),
                corner(step + S * .4 - t, h_ * .72, None, 254), corner(*crook, 218, None), at(S, h_ * .52, 90), *entry, at(0, h_ * .60, 270))
    return Glyph(left | cvee(P, w, head=False).move(step, 0), 0, step + w, (P.before, ROUND))


@glyph("y")
def y(P):
    w = P.nw
    body = join(rect(0, 0, P.S, P.xh), spring(P, 0, w, P.xh),
                cstem(P, w - P.S, 0, P.xh * .32, leave=P.enter, reach=P.lead)).turn(w / 2, P.xh / 2)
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
    y1, y0 = h_ + P.ov, -P.ov
    o_ = Oval.mid(w + out * .5 - k, y1 - .19 * h_, k, k * 1.1, -.24)
    crest = o_.l - k * .34
    rise = bearing((cx, cy), (crest, y1)) + 9
    mx, my = polar(rise + 90)
    # the fine stroke is one slur through the middle, from drop to drop
    slur = [at(crest + k * .12, y1, 180), at(cx + mx * t / 2, cy + my * t / 2, rise + 180), at(2 * cx - crest, y0 + P.H * 1.2, 180)]
    slur += [n.turned(cx, cy) for n in (o_.node(270).but(hi=None), o_.node(0), o_.node(90).but(ho=None))]
    return Glyph(full | path(*slur, *turned(slur, cx, cy)), 0, w, (ROUND, ROUND))


@glyph("z")
def z(P):
    w = {"opus": 360, "serif": 366, "sans": 380, "mono": 430}[P.kind] + .6 * P.grow * (0 if P.mono else 1)
    return Glyph(zed(P, w, P.xh, P.S * 1.12 if P.drops else P.S * 1.1, P.H * 1.12 if P.drops else P.H), 0, w,
                 (ROUND * .8, ROUND * .8))
