"""Lining figures. In Opus Sans and Opus Mono they share one width; 9 is 6 turned."""

from outline import Drop, Oval, Shape, at, bearing, corner, join, path, phrase, polar, poly, rect
from parts import FLAT, OPEN, POINT, ROUND, Glyph, back, drop_r, line_x, slab, stem, wedge

GLYPHS = {}

WIDTHS = {
    "opus": dict(zip("0234567890", (478, 404, 396, 458, 396, 440, 412, 432, 440, 478))),
    "serif": dict(zip("0234567890", (470, 410, 400, 460, 400, 444, 416, 440, 444, 470))),
    "sans": dict(zip("0234567890", (470, 424, 420, 480, 424, 450, 430, 456, 450, 470))),
    "mono": dict(zip("0234567890", (460, 440, 436, 480, 436, 452, 444, 460, 452, 460))),
}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def width(P, ch):
    return WIDTHS[P.kind][ch] + (0 if P.mono else .62 * P.grow)


def pens(P):
    """Stem, round and fine weights of the figures."""
    return P.S * 1.04, P.R * 1.03, P.H * (1.06 if P.drops else 1.0)


def set_figure(P, shape, w, sb=(ROUND, ROUND)):
    """Sans figures sit on one advance; the others keep their own."""
    if P.sans:
        cell = 566 + .62 * P.grow
        return Glyph(shape.move((cell - w) / 2, 0), 0, cell, (0, 0), width=cell)
    return Glyph(shape, 0, w, sb)


@glyph("0")
def zero(P):
    w = width(P, "0")
    S, R, t = pens(P)
    outer, hole = P.ring(0, w, -P.ov, P.fig + P.ov, R, R, t)
    ink = outer.shape - hole.shape
    if P.mono:
        ink = ink | Oval.mid(w / 2, P.fig / 2, 26 + .30 * P.S, 62 + .34 * P.S, .34).shape
    return set_figure(P, ink, w)


@glyph("1")
def one(P):
    S, _, t = pens(P)
    F = P.fig
    if P.drops:
        out = .40 * S + 66
        x = out
        tip = P.end
        ink = stem(P, x, 0, F * .7, S, "", "lr", P.spur * (1.05 if P.opus else 1.0))
        ink = ink | path(corner(x, F * .6), corner(x + S, F * .6), corner(x + S, F), corner(x + S * .62, F, None, 236),
                         corner(0, F * .80 + tip, 202, None), corner(tip * .35, F * .80), corner(x, F * .862, 40, None))
        return Glyph(ink, 0, x + S, (ROUND, FLAT))
    out = 122 if P.sans else 132
    x = out if P.sans else out + 26
    rise = t * 1.16
    ink = rect(x, 0, x + S, F) | poly((x + S * .5, F), (x + S * .5, F - rise * 1.5), (x - out, F * .775), (x - out, F * .775 + rise),
                                      (x, F))
    if P.mono:
        ink = ink | slab(P, 0, 2 * x + S, 0)
        return Glyph(ink, 0, 2 * x + S)
    return set_figure(P, ink, x + S + out * .55)


@glyph("2")
def two(P):
    w = width(P, "2")
    S, R, t = pens(P)
    F = P.fig
    y1 = F + P.ov
    base = t * (1.0 if P.drops else 1.04)
    heavy = R * (.98 if P.drops else 1.0)
    neck = S * (.80 if P.drops else 1.06)
    nodes = [corner(0, 0)]
    if P.drops:
        k = .15 * F + .3 * t
        nodes += [corner(w, 0), corner(w + .02 * w, base + k), corner(w + .02 * w - P.tip, base + k, None, 256), at(w - k * .95, base, 180)]
    else:
        nodes += [corner(w, 0), corner(w, base)]
    nodes += [corner(neck * 1.28, base, None, 38), at(w * .985, F * .705, 90), at(w * .50, y1, 180)]
    inner_top = at(w * (.44 if P.drops else .47), y1 - t * 1.1, 0)
    if P.drops:
        k = drop_r(P)
        o = Oval.mid(k + .02 * w, y1 - .20 * F, k, k * 1.1, -.24)
        nodes += [o.node(270).but(hi=None), o.node(0), o.node(90).but(ho=None), inner_top]
    else:
        cut = t * 1.14
        nodes += [corner(.035 * w, y1 - .115 * F, 208, None), corner(.035 * w, y1 - .115 * F - cut, None, 30), inner_top]
    nodes += [at(w * .985 - heavy, F * .69, 270), corner(0, base * .72, 224, None)]
    return set_figure(P, path(*nodes), w)


def lobes(P, w, wt, F, mid):
    """The two bowls of 3."""
    S, R, t = pens(P)
    y1, y0 = F + P.ov, -P.ov
    xl = w * .30
    a, b = mid - t / 2, mid + t / 2
    up, low = (y1 + a) / 2, (y0 + b) / 2
    lean = P.turn * .30
    hu, hl = (y1 - a) / 2, (b - y0) / 2
    Ru, Rl = R * .93, R * .99
    head = [at(wt * .50, y1, 180)]
    tail = []
    if P.drops:
        k = drop_r(P)
        o = Oval.mid(k + .035 * w, y1 - .195 * F, k, k * 1.1, -.24)
        head += [o.node(270).but(hi=None), o.node(0), o.node(90).but(ho=None)]
        q = Oval.mid(k + .0 * w, y0 + .205 * F, k, k * 1.1, -.24)
        tail = [q.node(90).but(hi=None), q.node(180), q.node(270).but(ho=None)]
    else:
        c = t * 1.12
        head += [corner(.06 * w, y1 - .10 * F, 206, None), corner(.06 * w, y1 - .10 * F - c, None, 28)]
        tail = [corner(.0 * w, y0 + .115 * F + c, 154, None), corner(.0 * w, y0 + .115 * F, None, 332)]
    top = path(corner(xl, a), at(wt * .5, a, 0), at(wt, up, 90), *head, at(wt * (.50 - lean), y1 - t * 1.08, 0),
               at(wt - Ru, up - lean * hu, 270), at(wt * (.46 + lean), b, 180), corner(xl, b))
    bottom = path(at(w * .50, y0, 0), at(w, low, 90), at(w * .5, b, 180), corner(xl, b), corner(xl, a),
                  at(w * (.48 - lean * .6), a, 0), at(w - Rl, low - lean * hl, 270), at(w * (.47 + lean * .4), y0 + t * 1.08, 180), *tail)
    return top | bottom


@glyph("3")
def three(P):
    w = width(P, "3")
    return set_figure(P, lobes(P, w, w * .93, P.fig, P.fig * .54), w)


@glyph("4")
def four(P):
    w = width(P, "4")
    S, _, t = pens(P)
    F = P.fig
    y = F * (.225 if P.drops else .20)
    x = w * .79 - S
    fine = t * 1.3 if P.drops else S * .98
    top = x + S - (S * .92 if P.drops else S)
    # the outer edge of the diagonal runs from the bar's left end to the top of the stem
    a, b = (0, y + t * .8), (top - (0 if P.drops else S * .22), F)
    outer = [(x, y), (x, 0), (x + S, 0), (x + S, y), (w, y), (w, y + t), (x + S, y + t), (x + S, F), b, a, (0, y)]
    shift = fine
    c, d = (a[0] + shift, a[1]), (b[0] + shift, b[1])
    y_in = min(F - 1, a[1] + (x - c[0]) * (d[1] - c[1]) / (d[0] - c[0]))
    hole = poly((line_x(c, d, y + t), y + t), (x, y + t), (x, y_in))
    ink = poly(*outer) - hole
    if P.drops:
        ink = ink | (stem(P, x, 0, F * .4, S, "", "r" if P.opus else "lr", P.spur * .9) & rect(-99, -9, 2000, y))
    return set_figure(P, ink, w, (OPEN * .8, OPEN))


@glyph("5")
def five(P):
    w = width(P, "5")
    S, R, t = pens(P)
    F = P.fig
    x0 = .085 * w
    v = t * 1.25 if P.drops else S * .98
    y0, top = -P.ov, F * (.625 if P.drops else .635)
    low = (y0 + top) / 2
    lean = P.turn * .30
    hl = (top - y0) / 2
    if P.drops:
        k = drop_r(P)
        q = Oval.mid(k, y0 + .205 * F, k, k * 1.1, -.24)
        tail = [q.node(90).but(hi=None), q.node(180), q.node(270).but(ho=None)]
        flag = path(corner(x0, F - t * 1.05), at(x0 + w * .45, F - t * 1.05, 0), corner(w * .955, F - t * 2.1, 344, None),
                    corner(w * .985, F), corner(x0, F))
    else:
        c = t * 1.12
        tail = [corner(0, y0 + .115 * F + c, 154, None), corner(0, y0 + .115 * F, None, 332)]
        flag = rect(x0, F - t * 1.02, w * .94, F)
    start = F * .47
    bowl = path(at(w * .49, y0, 0), at(w, low, 90), at(w * .56, top, 180), corner(x0 + v * .5, F * .552, 210, None),
                corner(x0 + v * .5, start), corner(x0 + v, start, None, 42), at(w * (.51 - lean * .4), top - t * 1.1, 0),
                at(w - R * .99, low - lean * hl, 270), at(w * (.46 + lean * .4), y0 + t * 1.08, 180), *tail)
    post = rect(x0, start, x0 + v, F)
    ink = join(post, flag, bowl)
    return set_figure(P, ink, w)


@glyph("6")
def six(P):
    w = width(P, "6")
    return set_figure(P, whorl(P, w, P.fig), w)


@glyph("9")
def nine(P):
    w = width(P, "9")
    return set_figure(P, whorl(P, w, P.fig).turn(w / 2, P.fig / 2), w)


def whorl(P, w, F):
    """6: a stroke falling from a drop into a whole turned ring."""
    S, R, t = pens(P)
    y1, y0 = F + P.ov, -P.ov
    top = F * (.625 if P.drops else .635)
    outer, hole = P.ring(0, w, y0, top, R, R, t)
    mid = (y0 + top) / 2
    shoulder = F * .425
    if P.drops:
        k = drop_r(P)
        o = Oval.mid(w * .95 - k, y1 - .195 * F, k, k * 1.1, -.24)
        head = [o.node(270).but(hi=None), o.node(0), o.node(90).but(ho=None)]
        crest = w * .60
        inner = w * .55
    else:
        c = t * 1.12
        head = [corner(w * .925, y1 - .10 * F - c, 336, None), corner(w * .925, y1 - .10 * F, None, 153)]
        crest, inner = w * .585, w * .585
    back_ = path(at(crest, y1, 180), at(0, shoulder, 270), corner(0, mid), corner(R, mid), at(R, shoulder - .02 * F, 90),
                 at(inner, y1 - t * 1.08, 0), *head)
    return (back_ - hole.shape) | (outer.shape - hole.shape)


@glyph("7")
def seven(P):
    w = width(P, "7")
    S, _, t = pens(P)
    F = P.fig
    foot = w * .20
    if P.drops:
        k = .15 * F + .3 * t
        D = S * 1.06
        return set_figure(P, path(
            corner(foot, 0, 262, None), corner(foot + D * 1.02, 0, None, 82), corner(w, F, 60, None), corner(.02 * w, F),
            corner(0, F - t - k), corner(P.tip, F - t - k, None, 76), at(k * .95 + P.tip, F - t, 0),
            corner(w - D * 1.02, F - t, None, 240)), w, (ROUND, OPEN))
    D = S * 1.05
    return set_figure(P, path(corner(foot, 0), corner(foot + D * 1.03, 0), corner(w, F - t * .9), corner(w, F), corner(0, F),
                              corner(0, F - t), corner(w - D * 1.12, F - t)), w, (ROUND, OPEN))


@glyph("8")
def eight(P):
    w = width(P, "8")
    S, R, t = pens(P)
    F = P.fig
    mid = F * .535
    wt = w * .90
    dx = (w - wt) / 2
    k = P.turn * (1.0 if P.drops else .9)
    up, hu = P.ring(dx, w - dx, mid - t * .55, F + P.ov, R * .90, R * .90, t * .96, k)
    low, hl = P.ring(0, w, -P.ov, mid + t * .55, R * .98, R * .98, t * .96, k)
    ink = (up.shape - hu.shape - hl.shape) | (low.shape - hl.shape - hu.shape)
    return set_figure(P, ink, w)
