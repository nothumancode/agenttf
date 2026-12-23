"""Letters built from others: ligatures, barred and crossed letters, eszett, eth and thorn."""

from outline import Drop, Oval, Shape, at, bearing, corner, join, path, polar, poly, rect
from parts import (FLAT, OPEN, POINT, ROUND, Glyph, arch, back, bowl, drop_r, feet, hook, line_x, slab, stem, tail, wedge)
from signs import draw

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def crossed(P, g, x0, x1, y, t=None):
    """A letter with a level bar through its stem."""
    t = P.H * (1.0 if P.drops else .92) if t is None else t
    return Glyph(g.shape | rect(x0, y - t / 2, x1, y + t / 2), g.left, g.right, g.sb, g.anchor, low=g.low)


@glyph("đ")
def dcroat(P):
    g = draw(P, "d")
    x = g.right - P.S
    return crossed(P, g, x - .20 * P.xh, g.right + .11 * P.xh, P.xh + (P.asc - P.xh) * .50)


@glyph("ĐÐ")
def Eth(P):
    g = draw(P, "D")
    y = P.cap * .52
    t = P.H * (1.06 if P.drops else 1.0)
    return Glyph(g.shape | rect(-.09 * P.cap, y - t / 2, P.C + .17 * P.cap, y + t / 2), g.left, g.right, (FLAT * .8, ROUND), g.anchor)


@glyph("ł")
def lslash(P):
    g = draw(P, "l")
    x = g.anchor if (P.mono or P.sans) else P.S / 2
    y = P.asc * .50
    k = .165 * P.xh + P.S * .5
    t = P.H * (1.35 if P.drops else 1.12)
    return Glyph(g.shape | poly((x - k, y - k * .62 - t / 2), (x + k, y + k * .62 - t / 2), (x + k, y + k * .62 + t / 2), (x - k, y - k * .62 + t / 2)),
                 g.left, g.right, (g.sb[0] * 1.2, g.sb[1] * 1.15), g.anchor)


@glyph("Ł")
def Lslash(P):
    g = draw(P, "L")
    y = P.cap * .47
    t = P.H * (1.35 if P.drops else 1.12)
    x0, x1 = -.13 * P.cap, P.C + .22 * P.cap
    s = .60
    m = (x0 + x1) / 2
    return Glyph(g.shape | poly((x0, y + (x0 - m) * s - t / 2), (x1, y + (x1 - m) * s - t / 2), (x1, y + (x1 - m) * s + t / 2),
                                (x0, y + (x0 - m) * s + t / 2)), g.left, g.right, (FLAT * 1.1, OPEN), g.anchor)


def slashed(P, g, h, t, over):
    x0, x1 = g.left, g.right
    w = x1 - x0
    a, b = (x0 + w * .10, -over), (x1 - w * .10, h + over)
    bar = poly(a, (a[0] + t, a[1]), (b[0], b[1]), (b[0] - t, b[1]))
    return bar


@glyph("ø")
def oslash(P):
    g = draw(P, "o")
    bar = slashed(P, g, P.xh, P.H * (1.35 if P.drops else 1.05), .085 * P.xh)
    return Glyph(g.shape | bar, g.left, g.right, g.sb)


@glyph("Ø")
def Oslash(P):
    g = draw(P, "O")
    bar = slashed(P, g, P.cap, P.H * (1.4 if P.drops else 1.08), .065 * P.cap)
    return Glyph(g.shape | bar, g.left, g.right, g.sb)


@glyph("Þ")
def Thorn(P):
    from capitals import lobe, bar, cap_stem, width
    w = width(P, "P")
    y0, y1 = .185 * P.cap, .80 * P.cap
    ink = cap_stem(P, 0) | (lobe(P, P.C, y0, w, y1, P.RC * .97, bar(P)) & rect(P.C * .5, 0, 3000, 2000))
    return Glyph(ink, 0, w, (FLAT, ROUND * .9))


@glyph("þ")
def thorn(P):
    w = P.ow - .02 * P.S
    ink = stem(P, 0, P.desc, P.asc, head="l", foot=feet(P)) | bowl(P, 0, w, -P.ov, P.xh + P.ov, "l")
    return Glyph(ink, 0, w, (FLAT, ROUND))


@glyph("ð")
def eth(P):
    """A whole note with a stroke that leans back over it, crossed."""
    w = P.ow * .98
    top = P.xh * .93
    outer, hole = P.ring(0, w, -P.ov, top)
    R, y1 = P.R, P.asc + P.ov * .5
    x = w * .30
    tip = P.end if P.drops else P.H
    back_ = path(outer.node(90).but(into=None, hi=None), corner(x, y1, 158, None), corner(x + tip * .2, y1 - tip * (1.6 if P.drops else 1.06), None, 340),
                 at(w - R, outer.cy + .02 * P.xh, 270), corner(w - R, outer.cy - 5), corner(w, outer.cy - 5))
    ring_ = outer.shape - hole.shape
    ink = (back_ - hole.shape) | ring_
    t = P.H * (1.0 if P.drops else .9)
    cx, cy = w * .575, P.xh + (P.asc - P.xh) * .47
    k = .17 * P.xh
    bar = rect(cx - k, cy - t / 2, cx + k, cy + t / 2).rotate(26, cx, cy)
    return Glyph(ink | bar, 0, w, (ROUND, ROUND))


@glyph("ß")
def germandbls(P):
    """A tall arch that turns into two bowls and closes on a drop."""
    S, R, t = P.S, P.R, P.H * 1.06
    w = {"opus": 456, "serif": 462, "sans": 470, "mono": 480}[P.kind] + (1.3 if P.grow > 0 else .8) * P.grow * (0 if P.mono else 1)
    y1 = P.asc + P.ov
    wt = w * .90
    waist = P.xh * (.86 if P.drops else .84)
    xin = S + (w - S) * .34
    crest = (S + wt) / 2 - .02 * w
    left = stem(P, 0, 0, P.xh * .9, foot=("r" if P.opus else "Lr") if P.drops and not P.italic else "")
    if P.italic and P.drops:
        left = rect(0, 0, S, P.xh * .9)
    up_r = (y1 + waist) / 2
    upper = path(corner(0, P.xh * .8), corner(S, P.xh * .8), at(S, y1 - .30 * P.xh, 90), at(crest - .02 * w, y1 - t, 0),
                 at(wt - R * .88, up_r - .02 * P.xh, 270), at(xin, waist, 180, ho=None), corner(xin, waist - t), at(xin + 10, waist - t, 0),
                 at(wt, up_r, 90), at(crest, y1, 180), at(0, y1 - .33 * P.xh, 270))
    upper = path(corner(0, P.xh * .8), corner(S, P.xh * .8), at(S, y1 - .30 * P.xh, 90), at(crest - .02 * w, y1 - t, 0),
                 at(wt - R * .88, up_r - .02 * P.xh, 270), corner(xin, waist, 190, None), corner(xin, waist - t, None, 0),
                 at(wt, up_r, 90), at(crest, y1, 180), at(0, y1 - .33 * P.xh, 270))
    y0 = -P.ov
    low_r = (waist + y0) / 2 - .01 * P.xh
    if P.drops:
        k = drop_r(P, .92)
        q = Oval.mid(S + (w - S) * .16 + k, y0 + .165 * P.xh, k, k * 1.1, -.24)
        end = [q.node(90).but(hi=None), q.node(180), q.node(270).but(ho=None)]
        bx = S + (w - S) * .55
    else:
        x_, c = S + (w - S) * .20, t * 1.02
        end = [corner(x_, y0 + .035 * P.xh + c, 168, None), corner(x_, y0 + .035 * P.xh, None, 350)]
        bx = S + (w - S) * .52
    lower = path(at(bx, y0, 0), at(w, low_r, 90), corner(xin, waist, 172, None), corner(xin, waist - t, None, 0),
                 at(w - R, low_r - .03 * P.xh, 270), at(bx - 4, y0 + t, 180), *end)
    return Glyph(join(left, upper, lower), 0, w, (FLAT, ROUND))


# ---------------------------------------------------------------- ae and oe

@glyph("œ")
def oe(P):
    if P.mono:
        q = P.heavier(.80 - .001 * P.grow, .86)
        q.ow = 322 + q.S / 2
        a, e = draw(q, "o"), draw(q, "e")
        return Glyph(a.shape | (e.shape.move(552 - e.right, 0) - Shape()), 0, 552)
    a, e = draw(P, "o"), draw(P, "e")
    x = a.right - P.R * .96
    hole = P.ring(0, a.right, -P.ov, P.xh + P.ov)[1]
    e_hole = P.ring(0, e.right, -P.ov, P.xh + P.ov)[1]
    ink = (a.shape - e_hole.shape.move(x)) | (e.shape.move(x) - hole.shape)
    return Glyph(ink, 0, x + e.right, (ROUND, ROUND * .9))


@glyph("æ")
def ae(P):
    if P.mono:
        q = P.heavier(.80 - .001 * P.grow, .86)
        q.ow = 322 + q.S / 2
        q.nw = 300
    else:
        q = P
    e = draw(q, "e")
    a = draw(q, "a")
    if P.italic:
        w = q.ow - .02 * q.S
        ink = bowl(q, 0, w, -q.ov, q.xh + q.ov, "r")
        x = w - q.S * .98
        ink = ink | e.shape.move(x)
        return Glyph(ink, 0, x + e.right, (ROUND, ROUND * .9)) if not P.mono else Glyph(ink, 0, x + e.right)
    x = a.right - q.S * 1.0
    e_hole = q.ring(0, q.ow * (.985 if not q.mono else 1.0), -q.ov, q.xh + q.ov)[1]
    ink = (a.shape & rect(-900, -900, a.right - q.S * .30, 3000)) - e_hole.shape.move(x)
    return Glyph(ink | e.shape.move(x), 0, x + e.right, (ROUND * .9, ROUND * .9)) if not P.mono else Glyph(ink | e.shape.move(x), 0, x + e.right)


@glyph("Æ")
def AE(P):
    from capitals import bar, legs, arms, ease, cap_stem, width
    S, t_ = legs(P)
    t = bar(P)
    we = width(P, "E")
    h = P.cap
    if P.mono:
        q = P.C * .92
        x = 232
        w = 552
        a = poly((0, 0), (q * .98, 0), (x + q, h), (x, h))
        ink = join(rect(x, 0, x + q, h), a, rect(x, h - t, w, h), rect(x, h * .5 - t / 2, w * .95, h * .5 + t / 2), rect(x, 0, w, t),
                   rect(x * .42, h * .235, x + 10, h * .235 + t))
        return Glyph(ink, 0, w)
    C_ = P.C
    x = .47 * h + .2 * C_
    fine = t_ if P.drops else S * .96
    a = poly((0, 0), (fine, 0), (x + C_ * .35 + fine * .5, h), (x + C_ * .35 - fine * .5, h)) & rect(-100, 0, x + C_ * .5, h)
    mid = h * .52 - t / 2
    k = .16 * h
    ink = join(rect(x, 0, x + C_, h), a, arms(P, we, (h - t, we * .95, -1, k), (mid, we * .80, 0, 0), (0, we, 1, k * 1.2)).move(x, 0),
               ease(P, C_, t, we - C_, mid).move(x, 0), rect(line_x((0, 0), (x + C_ * .35, h), h * .27) + 2, h * .27, x + 10, h * .27 + t))
    if P.serif:
        from capitals import fine_stroke
        ink = ink | (fine_stroke(P, 0, x + C_ * .35 + fine * .5, h, fine, foot="Lr") & rect(-300, 0, 900, P.rise))
    return Glyph(ink, 0, x + we, (POINT, OPEN))


@glyph("Œ")
def OE(P):
    from capitals import bar, arms, ease, width
    t = bar(P)
    h = P.cap
    if P.mono:
        q = P.C * .92
        w, x = 552, 270
        outer, hole = P.ring(0, x + q * 1.3, -P.ov, h + P.ov, q, q, P.H)
        ring_ = (outer.shape - hole.shape) & rect(-10, -100, x + q * .6, 2000)
        ink = join(ring_, rect(x, 0, x + q, h), rect(x, h - t, w, h), rect(x, h * .5 - t / 2, w * .95, h * .5 + t / 2), rect(x, 0, w, t))
        return Glyph(ink, 0, w)
    o = draw(P, "O")
    we = width(P, "E")
    x = o.right * .72
    outer, hole = P.ring(0, o.right, -P.ov, h + P.ov, P.RC, thin=P.H * 1.04)
    left = (outer.shape - hole.shape) & rect(-10, -100, x + P.C * .5, 2000)
    k = .16 * h
    mid = h * .52 - t / 2
    ink = join(left, rect(x, 0, x + P.C, h), arms(P, we, (h - t, we * .95, -1, k), (mid, we * .80, 0, 0), (0, we, 1, k * 1.2)).move(x, 0),
               ease(P, P.C, t, we - P.C, mid).move(x, 0))
    return Glyph(ink, 0, x + we, (ROUND, OPEN))
