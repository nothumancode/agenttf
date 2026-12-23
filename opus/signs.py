"""Punctuation, signs, currency and the letters built from other letters."""

from math import cos, radians, sin

from outline import (Drop, Node, Oval, Shape, at, bearing, corner, join, path, phrase, polar, poly, rect, turned)
from parts import (FLAT, OPEN, POINT, ROUND, Glyph, back, bowl, dot, drop_r, fine_end, line_x, open_round, slab, stem,
                   wedge)

GLYPHS = {}


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def draw(P, ch):
    """Another character of the same face, on its own origin."""
    import capitals
    import cursive
    import figures
    import lower
    for table in ((cursive.GLYPHS,) if P.italic else ()) + (lower.GLYPHS, capitals.GLYPHS, figures.GLYPHS, GLYPHS):
        if ch in table:
            return table[ch](P)
    raise KeyError(ch)


def lone(shape, sb=(1.0, 1.0), **kw):
    x0, _, x1, _ = shape.bounds
    return Glyph(shape, x0, x1, sb, **kw)


@glyph(" ")
def space(P):
    w = P.cell if P.mono else {"opus": 236, "serif": 232, "sans": 248}[P.kind] + .1 * P.grow
    return Glyph(Shape(), 0, w, (0, 0), width=round(w))


def line_cross(a, b, c, d):
    """Where the line through a and b meets the line through c and d."""
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    p, q = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return (p * (x3 - x4) - (x1 - x2) * q) / den, (p * (y3 - y4) - (y1 - y2) * q) / den


# ---------------------------------------------------------------- points and quotes

def point_r(P):
    return P.dot * (1.02 if not P.mono else 1.12)


def comma_at(P, x, y, r=None):
    """A struck point whose right side runs on into a tail; turned, it opens a quotation."""
    r = point_r(P) if r is None else r
    lean = 24 if P.drops else 20
    ux, uy = polar(lean)
    # the right end of the point, where its edge climbs at lean + 90
    qx, qy = x + 1.1 * r * ux, y + 1.1 * r * uy
    if P.drops:
        tail = path(corner(x - r * .62, y - r * 2.25, None, 40), corner(qx, qy, lean + 90, None), corner(x, y),
                    corner(x + r * .14, y - r * .55, 262, None), corner(x - r * .90, y - r * 2.0, 222, None))
    else:
        tail = path(corner(x - r * .30, y - r * 2.1, None, 50), corner(qx, qy, lean + 90, None), corner(x, y),
                    corner(x + r * .06, y - r * .6), corner(x - r * .98, y - r * 1.94, 236, None))
    return dot(P, x, y, r) | tail


@glyph(".")
def period(P):
    return lone(dot(P, 0, point_r(P) * .87 - 2, point_r(P)))


@glyph(",")
def comma(P):
    return lone(comma_at(P, 0, point_r(P) * .87 - 2), (.8, 1.0))


@glyph(":")
def colon(P):
    r = point_r(P)
    y = r * .87 - 2
    return lone(dot(P, 0, y, r) | dot(P, 0, P.xh - y - 6, r))


@glyph(";")
def semicolon(P):
    r = point_r(P)
    y = r * .87 - 2
    return lone(comma_at(P, 0, y) | dot(P, 0, P.xh - y - 6, r), (.8, 1.0))


@glyph("…")
def ellipsis(P):
    r = point_r(P) * (.82 if P.mono else 1)
    step = 190 if P.mono else 2 * r + 100
    y = r * .87 - 2
    return lone(join(*(dot(P, k * step, y, r) for k in range(3))), (1.0, 1.0))


@glyph("·")
def middot(P):
    return lone(dot(P, 0, P.xh * .54, point_r(P)))


@glyph("•")
def bullet(P):
    return lone(dot(P, 0, P.xh * .54, 84 + .5 * P.S))


def quote_y(P, r):
    return (P.asc if P.drops else P.cap + 30) - r * .9


@glyph("’")
def quoteright(P, r=None):
    r = point_r(P) * .94 if r is None else r
    return lone(comma_at(P, 0, quote_y(P, r), r), (.7, .7))


@glyph("‘")
def quoteleft(P):
    r = point_r(P) * .94
    ink = comma_at(P, 0, quote_y(P, r), r)
    _, y0, _, y1 = ink.bounds
    return lone(ink.turn(0, (y0 + y1) / 2), (.7, .7))


@glyph("‚")
def quotesinglbase(P):
    r = point_r(P) * .94
    return lone(comma_at(P, 0, r * .87 - 2, r), (.7, .7))


def double(shape, P):
    x0, _, x1, _ = shape.bounds
    return shape | shape.move(x1 - x0 + 34 + .1 * P.S)


@glyph("”")
def quotedblright(P):
    return lone(double(quoteright(P).shape, P), (.7, .7))


@glyph("“")
def quotedblleft(P):
    return lone(double(quoteleft(P).shape, P), (.7, .7))


@glyph("„")
def quotedblbase(P):
    return lone(double(quotesinglbase(P).shape, P), (.7, .7))


def nail(P, x, top, length, w0, w1):
    """A stroke that hangs straight and thins as it falls."""
    if P.drops:
        return path(at(x - w0 / 2, top - w0 * .42, 270), corner(x - w1 / 2, top - length), corner(x + w1 / 2, top - length),
                    at(x + w0 / 2, top - w0 * .42, 90), at(x, top, 180))
    return poly((x - w1 / 2, top - length), (x + w1 / 2, top - length), (x + w0 / 2, top), (x - w0 / 2, top))


def quote_w(P):
    return P.S * (.98 if P.drops else .92) + (8 if P.mono else 4)


@glyph("'")
def quotesingle(P):
    top = P.asc if P.drops else P.cap + 30
    return lone(nail(P, 0, top, .40 * P.xh, quote_w(P), quote_w(P) * (.34 if P.drops else .7)), (.9, .9))


@glyph('"')
def quotedbl(P):
    w = quote_w(P)
    one = quotesingle(P).shape
    return lone(one | one.move(w + 62 + .1 * P.S), (.9, .9))


@glyph("′")
def prime(P):
    top = P.asc if P.drops else P.cap + 30
    w = quote_w(P)
    return lone(nail(P, 0, top, .40 * P.xh, w, w * (.34 if P.drops else .66)).slant(.30, top), (.9, .9))


@glyph("″")
def second(P):
    one = prime(P).shape
    return lone(one | one.move(quote_w(P) + 62 + .1 * P.S), (.9, .9))


# ---------------------------------------------------------------- exclamation and question

@glyph("!")
def exclam(P):
    r = point_r(P)
    y = r * .87 - 2
    top = P.cap + (P.ov if P.drops else 0)
    w = P.C * (1.08 if P.drops else 1.0)
    low = y + r * .9 + 60
    return lone(nail(P, 0, top, top - low, w, w * (.36 if P.drops else .72)) | dot(P, 0, y, r), (1.1, 1.1))


@glyph("¡")
def exclamdown(P):
    ink = exclam(P).shape
    return lone(ink.turn(0, P.xh / 2 + 4) if not P.mono else ink.turn(0, P.xh / 2 + 4), (1.1, 1.1))


@glyph("?")
def question(P):
    S, R, t = P.S, P.R * 1.02, P.H * 1.08
    w = {"opus": 356, "serif": 356, "sans": 372, "mono": 410}[P.kind] + .5 * P.grow * (0 if P.mono else 1)
    y1 = P.cap + P.ov
    r = point_r(P)
    base = r * .87 - 2
    foot = base + r * .9 + (54 if P.drops else 62)
    xm = w * .47
    if P.drops:
        k = drop_r(P)
        o = Oval.mid(k, y1 - .20 * P.cap, k, k * 1.1, -.24)
        head = [o.node(270).but(hi=None), o.node(0), o.node(90).but(ho=None)]
        v0, v1 = t * .95, t * .95
        ink = path(corner(xm + v1 / 2, foot), at(xm + v0 * .62, foot + .10 * P.cap, 88), at(w, y1 - .265 * P.cap, 90),
                   at(w * .49, y1, 180), *head, at(w * .45, y1 - t, 0), at(w - R, y1 - .285 * P.cap, 270),
                   at(xm - v0 * .45, foot + .09 * P.cap, 268), corner(xm - v1 / 2, foot))
    else:
        c = t * 1.1
        ink = path(corner(xm + S / 2, foot), corner(xm + S / 2, foot + .06 * P.cap, None, 90), at(w, y1 - .27 * P.cap, 90),
                   at(w * .49, y1, 180), corner(.02 * w, y1 - .115 * P.cap, 206, None), corner(.02 * w, y1 - .115 * P.cap - c, None, 28),
                   at(w * .48, y1 - t * 1.02, 0), at(w - R, y1 - .285 * P.cap, 270), corner(xm - S / 2, foot + .08 * P.cap, 270, None),
                   corner(xm - S / 2, foot))
    return lone(ink | dot(P, xm, base, r), (ROUND, ROUND))


@glyph("¿")
def questiondown(P):
    ink = question(P).shape
    x0, _, x1, _ = ink.bounds
    return lone(ink.turn((x0 + x1) / 2, P.xh / 2 + 4), (ROUND, ROUND))


# ---------------------------------------------------------------- lines

def line_w(P):
    """The weight of dashes, brackets and mathematical signs."""
    return {"opus": .46, "serif": .50, "sans": .84, "mono": .84}[P.kind] * P.S + {"opus": 8, "serif": 8, "sans": 0, "mono": 0}[P.kind]


def math_y(P):
    return P.xh * .5 if not P.mono else P.cap * .47


def dash(P, w):
    t = line_w(P) * (1.12 if P.drops else 1.0)
    y = P.xh * .49 if not P.mono else math_y(P)
    return rect(0, y - t / 2, w, y + t / 2)


@glyph("-\xad")
def hyphen(P):
    return lone(dash(P, {"opus": 210, "serif": 210, "sans": 232, "mono": 400}[P.kind]), (.8, .8))


@glyph("–")
def endash(P):
    return lone(dash(P, 440 if not P.mono else 500), (.7, .7))


@glyph("—")
def emdash(P):
    if P.mono:
        return Glyph(dash(P, 600), 0, 600, (0, 0), width=600)
    return lone(dash(P, 840), (.5, .5))


@glyph("_")
def underscore(P):
    t = line_w(P)
    w = P.cell if P.mono else 500
    return Glyph(rect(0, -110 - t, w, -110), 0, w, (0, 0), width=w)


@glyph("|")
def bar(P):
    t = line_w(P) * (1.05 if P.drops else .96)
    return lone(rect(0, P.desc, t, P.asc + 10), (1.3, 1.3))


@glyph("¦")
def brokenbar(P):
    t = line_w(P) * (1.05 if P.drops else .96)
    mid = (P.desc + P.asc + 10) / 2
    return lone(rect(0, P.desc, t, mid - 60) | rect(0, mid + 60, t, P.asc + 10), (1.3, 1.3))


@glyph("/")
def slash(P):
    w = 360 if not P.mono else 440
    t = line_w(P) * 1.08
    return lone(poly((0, P.desc * .45), (t, P.desc * .45), (w, P.asc + 10), (w - t, P.asc + 10)), (.3, .3))


@glyph("\\")
def backslash(P):
    w = 360 if not P.mono else 440
    t = line_w(P) * 1.08
    return lone(poly((w - t, P.desc * .45), (w, P.desc * .45), (t, P.asc + 10), (0, P.asc + 10)), (.3, .3))


# ---------------------------------------------------------------- brackets

def fence(P):
    return P.desc * .82, P.asc + 12


@glyph("(")
def parenleft(P):
    y0, y1 = fence(P)
    h = y1 - y0
    w = {"opus": 172, "serif": 172, "sans": 176, "mono": 210}[P.kind]
    heavy = P.S * (.98 if P.drops else .92)
    tip = P.H * (.62 if P.drops else .98)
    # a slur stood on end: heaviest below the middle on the left
    lean = .06 * h if P.drops else 0
    ink = path(corner(w, y0, 0, None) if False else corner(w, y1), at(0, (y0 + y1) / 2 - lean * .2, 270), corner(w, y0, None, None),
               corner(w - tip * .1, y0) if False else corner(w + tip * .72, y0 + tip * .70),
               at(heavy, (y0 + y1) / 2 - lean * .2 + lean * 0, 90), corner(w + tip * .72, y1 - tip * .70))
    ink = _paren(w, y0, y1, heavy, tip, lean)
    return lone(ink, (.9, .5))


def _paren(w, y0, y1, heavy, tip, lean):
    mid = (y0 + y1) / 2
    a = 52
    nx, ny = polar(a)
    p0, p1 = (w, y1), (w, y0)
    return path(corner(p0[0], p0[1], None, 180 + a - 4), at(0, mid + lean, 270), corner(p1[0], p1[1], 360 - a + 4, None),
                corner(p1[0] + ny * tip, p1[1] + nx * tip, None, 180 - a - 6), at(heavy, mid - lean, 90),
                corner(p0[0] + ny * tip, p0[1] - nx * tip, a + 6, None))


@glyph(")")
def parenright(P):
    ink = parenleft(P).shape
    x0, _, x1, _ = ink.bounds
    y0, y1 = fence(P)
    return lone(ink.turn((x0 + x1) / 2, (y0 + y1) / 2), (.5, .9))


@glyph("[")
def bracketleft(P):
    y0, y1 = fence(P)
    v = P.S * (.76 if P.drops else .84)
    t = P.H * (1.0 if P.drops else .96)
    w = 168 if not P.mono else 210
    return lone(join(rect(0, y0, v, y1), rect(0, y1 - t, w, y1), rect(0, y0, w, y0 + t)), (1.1, .5))


@glyph("]")
def bracketright(P):
    ink = bracketleft(P).shape
    y0, y1 = fence(P)
    x1 = ink.bounds[2]
    return lone(ink.turn(x1 / 2, (y0 + y1) / 2), (.5, 1.1))


@glyph("{")
def braceleft(P):
    y0, y1 = fence(P)
    mid = (y0 + y1) / 2
    v = P.S * (.80 if P.drops else .84)
    t = P.H * (.92 if P.drops else .94)
    w = 218 if not P.mono else 270
    x = w * .36
    r = (w - x) * .92
    nib = .052 * (y1 - y0) if P.drops else t * .72
    top = [corner(w, y1 - t), corner(w, y1), at(x + r * .9, y1, 180), at(x, y1 - r * 1.05, 270), at(x, mid + r * .95, 270)]
    if P.drops:
        half = [corner(0, mid + t * .32, 200, None)]
        inner = [corner(0, mid - t * .32, None, 340)]
    else:
        half = [corner(0, mid + t / 2, 180, None)]
        inner = [corner(0, mid - t / 2, None, 0)]
    low = [at(x, mid - r * .95, 270), at(x, y0 + r * 1.05, 270), at(x + r * .9, y0, 0), corner(w, y0), corner(w, y0 + t),
           at(x + v + (r - v) * .74, y0 + t, 180), at(x + v, y0 + r * 1.05, 90), at(x + v, mid - r * .80, 90)]
    crook = [corner(x * .98 if P.drops else x + t * .2, mid, 158 if P.drops else 150, 22 if P.drops else 30)]
    up = [at(x + v, mid + r * .80, 90), at(x + v, y1 - r * 1.05, 90), at(x + v + (r - v) * .74, y1 - t, 0)]
    return lone(path(*top, *half, *inner, *low, *crook, *up), (.5, .5))


@glyph("}")
def braceright(P):
    ink = braceleft(P).shape
    y0, y1 = fence(P)
    x1 = ink.bounds[2]
    return lone(ink.turn(x1 / 2, (y0 + y1) / 2), (.5, .5))


def angle_quote(P, x, h, w, y):
    """A chevron pointing left: fine above, heavy below, as the whole note has it."""
    heavy, fine = (P.S * .98, P.H * 1.35) if P.drops else (P.S * .96, P.S * .94)
    top, tip, bot = (x + w, y + h), (x, y), (x + w, y - h)
    up = poly((x, y), (top[0] - fine * 0, top[1]), (top[0] + fine * 1.1, top[1]), (x + fine * 1.25, y))
    c = h / w
    a, b = (x + w, y + h), (x + w + fine * 1.15, y + h)
    e, d = (x + w, y - h), (x + w + heavy * 1.15, y - h)
    inner = line_cross(b, (b[0] - w, y), d, (d[0] - w, y)) if abs(fine - heavy) > 1 else (x + fine * 1.15, y)
    if P.drops:
        up = poly((x, y), a, b, (b[0] - w, y))
        dn = poly((x, y), e, d, (d[0] - w, y))
        trim = poly((x, y), a, (a[0] + 900, a[1]), (e[0] + 900, e[1]), e)
        return (up | dn) & trim
    return poly((x, y), e, d, inner, b, a)


@glyph("‹")
def guilsinglleft(P):
    w = 128 if not P.mono else 190
    return lone(angle_quote(P, 0, .36 * P.xh, w, P.xh * .49), (.7, .6))


@glyph("›")
def guilsinglright(P):
    ink = guilsinglleft(P).shape
    x0, _, x1, _ = ink.bounds
    return lone(ink.turn((x0 + x1) / 2, P.xh * .49), (.6, .7))


@glyph("«")
def guillemotleft(P):
    q = P.heavier(.84) if P.mono else P
    one = angle_quote(q, 0, .36 * P.xh, 128 if not P.mono else 150, P.xh * .49)
    x0, _, x1, _ = one.bounds
    return lone(one | one.move(x1 - x0 - (30 if not P.mono else 20) + .1 * P.S), (.7, .6))


@glyph("»")
def guillemotright(P):
    ink = guillemotleft(P).shape
    x0, _, x1, _ = ink.bounds
    return lone(ink.turn((x0 + x1) / 2, P.xh * .49), (.6, .7))


# ---------------------------------------------------------------- stars and daggers

def ray(P, cx, cy, a, length, w0, w1):
    """A ray of the asterisk: fine at the centre, round at the end."""
    ux, uy = polar(a)
    nx, ny = -uy, ux
    tip = (cx + ux * (length - w1 / 2), cy + uy * (length - w1 / 2))
    return path(corner(cx - nx * w0 / 2, cy - ny * w0 / 2), at(tip[0] - nx * w1 / 2, tip[1] - ny * w1 / 2, a),
                at(cx + ux * length, cy + uy * length, a + 90), at(tip[0] + nx * w1 / 2, tip[1] + ny * w1 / 2, a + 180),
                corner(cx + nx * w0 / 2, cy + ny * w0 / 2))


@glyph("*")
def asterisk(P):
    y = (P.asc if not P.mono else P.cap) - 150 if not P.mono else math_y(P) + 10
    r = 158 if not P.mono else 200
    n = 5 if not P.mono else 6
    w = P.S * (.80 if P.drops else .78)
    ink = join(*(ray(P, 0, y, 90 + 360 * k / n, r, w * (.30 if P.drops else .84), w) for k in range(n)))
    return lone(ink, (.8, .8))


@glyph("†")
def dagger(P):
    y1, y0 = P.asc + 6, P.desc * .7
    w = P.S * (.96 if P.drops else .92)
    c = y1 - .235 * (y1 - y0)
    ink = path(at(-w / 2, y1 - w * .5, 270), corner(-w * .16, c), corner(-w * .30, c - 6), corner(-w * (.14 if P.drops else .4), y0),
               corner(w * (.14 if P.drops else .4), y0), corner(w * .30, c - 6), corner(w * .16, c), at(w / 2, y1 - w * .5, 90),
               at(0, y1, 180)) if P.drops else rect(-w / 2, y0, w / 2, y1)
    arms_ = _arms(P, c, 168, w)
    return lone(ink | arms_, (.7, .7))


def _arms(P, y, half, w):
    if not P.drops:
        return rect(-half, y - P.H / 2, half, y + P.H / 2)
    h = w * .82
    one = path(corner(0, y - P.H * .4), corner(half - h * .7, y - P.H * .42, None, 0), at(half, y, 90),
               corner(half - h * .7, y + P.H * .42, 180, None), corner(0, y + P.H * .4))
    one = path(corner(0, y - P.H * .36), at(half - h * .55, y - h * .42, 0), at(half, y, 90), at(half - h * .55, y + h * .42, 180),
               corner(0, y + P.H * .36))
    return one | one.mirror(0)


@glyph("‡")
def daggerdbl(P):
    y1, y0 = P.asc + 6, P.desc * .7
    w = P.S * (.96 if P.drops else .92)
    mid = (y0 + y1) / 2
    d = .225 * (y1 - y0)
    if P.drops:
        half = path(corner(-w * .13, mid), corner(w * .13, mid), corner(w * .16, y1 - d), at(w / 2, y1 - w * .5, 90), at(0, y1, 180),
                    at(-w / 2, y1 - w * .5, 270), corner(-w * .16, y1 - d))
        post = join(half, half.flip(mid), rect(-w * .13, mid - 20, w * .13, mid + 20))
    else:
        post = rect(-w / 2, y0, w / 2, y1)
    return lone(join(post, _arms(P, y1 - d, 160, w), _arms(P, y0 + d, 160, w)), (.7, .7))


# ---------------------------------------------------------------- mathematics

def sum_w(P):
    return 460 if not P.mono else 490


@glyph("+")
def plus(P, y=None):
    t, w = line_w(P), sum_w(P)
    y = math_y(P) if y is None else y
    return Glyph(rect(0, y - t / 2, w, y + t / 2) | rect(w / 2 - t / 2, y - w / 2, w / 2 + t / 2, y + w / 2), 0, w, (.9, .9))


@glyph("−")
def minus(P):
    t, w, y = line_w(P), sum_w(P), math_y(P)
    return Glyph(rect(0, y - t / 2, w, y + t / 2), 0, w, (.9, .9))


@glyph("=")
def equal(P):
    t, w, y = line_w(P), sum_w(P), math_y(P)
    g = 74 + t * .5
    return Glyph(rect(0, y + g - t / 2, w, y + g + t / 2) | rect(0, y - g - t / 2, w, y - g + t / 2), 0, w, (.9, .9))


@glyph("±")
def plusminus(P):
    t, w, y = line_w(P), sum_w(P), math_y(P) + 50
    k = w * .43
    ink = join(rect(0, y - t / 2, w, y + t / 2), rect(w / 2 - t / 2, y - k, w / 2 + t / 2, y + k), rect(0, y - k - 62 - t, w, y - k - 62))
    return Glyph(ink, 0, w, (.9, .9))


@glyph("×")
def multiply(P):
    t, y = line_w(P), math_y(P)
    r = 236
    one = rect(-r, y - t / 2, r, y + t / 2)
    return lone(one.rotate(45, 0, y) | one.rotate(-45, 0, y), (1.0, 1.0))


@glyph("÷")
def divide(P):
    t, w, y = line_w(P), sum_w(P), math_y(P)
    r = point_r(P) * .94
    return Glyph(join(rect(0, y - t / 2, w, y + t / 2), dot(P, w / 2, y + 160, r), dot(P, w / 2, y - 160, r)), 0, w, (.9, .9))


@glyph("<")
def less(P):
    t, w, y = line_w(P), sum_w(P) * .96, math_y(P)
    h, v = 218, t * 1.10
    a, b = (w, y + h - v), (w, y + h)
    p = (0, y + v * .52)
    slope = (b[1] - p[1]) / w
    x_in = (y - (a[1] - slope * w)) / slope
    return Glyph(poly((0, y - v * .52), (w, y - h), (w, y - h + v), (x_in, y), a, b, p), 0, w, (.9, .9))


@glyph(">")
def greater(P):
    g = less(P)
    return Glyph(g.shape.turn(g.right / 2, math_y(P)), 0, g.right, (.9, .9))


@glyph("¬")
def logicalnot(P):
    t, w, y = line_w(P), sum_w(P), math_y(P)
    return Glyph(rect(0, y - t / 2, w, y + t / 2) | rect(w - t, y - 170, w, y + t / 2), 0, w, (.9, .9))


@glyph("~")
def asciitilde(P):
    w, y = sum_w(P), math_y(P)
    return Glyph(wave(P, w, y, 62, line_w(P)), 0, w, (.9, .9))


def wave(P, w, y, rise, t):
    """A tilde that swells through its middle and turns onto itself."""
    thick = t * (1.3 if P.drops else 1.05)
    fine = t * (.72 if P.drops else 1.0)
    nx, ny = polar(-24 + 90)
    k = thick / 2
    half = [corner(0, y - rise * .9 - fine * .1, None, 66), at(w * .27, y + rise + fine * .25 - fine, 0) if False else
            at(w * .28, y + rise * .82 - fine * .55, 0), at(w * .5 - nx * k, y - ny * k, -24), at(w * .73, y - rise * .82 - fine * .45, 0),
            corner(w, y + rise * .9 - fine * .4, 60, None)]
    return path(*half, *turned(half, w / 2, y))


@glyph("^")
def asciicircum(P):
    t = line_w(P)
    w, y1 = 420 if not P.mono else 450, P.cap + 10
    h = 290
    v = t * 1.18
    m = w / 2
    inner = line_cross((v, y1 - h), (m - v * .42 + v, y1), (w - v, y1 - h), (m + v * .42 - v, y1))
    return Glyph(poly((0, y1 - h), (v, y1 - h), inner, (w - v, y1 - h), (w, y1 - h), (m + v * .42, y1), (m - v * .42, y1)), 0, w, (.8, .8))


def arrow(P, a):
    """An arrow whose head is a pair of slurs."""
    t = line_w(P)
    L = 700 if not P.mono else 520
    y = math_y(P)
    h = 176 if not P.mono else 170
    k = h * 1.02
    if P.drops:
        barb = path(corner(L, y), corner(L - k, y + h + t * .3, 128, None), corner(L - k - t * .55, y + h - t * .2, None, 312),
                    corner(L - t * 1.7, y, 332, None))
    else:
        barb = poly((L, y), (L - k, y + h + t * .35), (L - k - t * .72, y + h - t * .36), (L - t * 1.42, y))
    head = barb | barb.flip(y)
    ink = head | rect(0, y - t / 2, L - t * 1.0, y + t / 2)
    if a in (90, 270):
        ink = ink.rotate(a, L / 2, y)
    elif a == 180:
        ink = ink.turn(L / 2, y)
    return ink


for _ch, _a in (("→", 0), ("↑", 90), ("←", 180), ("↓", 270)):
    GLYPHS[_ch] = (lambda a: lambda P: lone(arrow(P, a), (.8, .8)))(_a)


# ---------------------------------------------------------------- currency

def fig_pens(P):
    return P.S * 1.02, P.R * 1.0, P.H * 1.06


@glyph("$")
def dollar(P):
    from lower import ess
    w = {"opus": 392, "serif": 392, "sans": 424, "mono": 440}[P.kind] + .55 * P.grow * (0 if P.mono else 1)
    F = P.fig
    ink = ess(P, w, -P.ov, F + P.ov, P.R * .98, P.H * 1.16, cap=True)
    v = P.H * (1.0 if P.drops else .94)
    x = w * .5
    d = .105 * F
    if P.drops:
        ink = ink | rect(x - v / 2, -d, x + v / 2, F + d)
    else:
        ink = join(ink, rect(x - v / 2, -d, x + v / 2, 0), rect(x - v / 2, F, x + v / 2, F + d))
    return figure(P, ink, w)


def figure(P, ink, w, sb=(ROUND, ROUND)):
    if P.sans:
        cell = 566 + .62 * P.grow
        return Glyph(ink.move((cell - w) / 2, 0), 0, cell, (0, 0), width=cell)
    return Glyph(ink, 0, w, sb)


@glyph("¢")
def cent(P):
    c = draw_roman(P, "c")
    s = .90
    ink = c.shape.scale(s, .92).move(0, P.fig * .5 - P.xh * .46)
    w = c.right * s
    v = P.H * (1.0 if P.drops else .94)
    x = w * .54
    y0, y1 = ink.bounds[1], ink.bounds[3]
    d = .11 * P.fig
    ink = join(ink, rect(x - v / 2, y0 - d, x + v / 2, y0 + 20), rect(x - v / 2, y1 - 20, x + v / 2, y1 + d))
    return figure(P, ink, w)


def draw_roman(P, ch):
    import capitals
    import lower
    return (lower.GLYPHS | capitals.GLYPHS)[ch](P)


@glyph("£")
def sterling(P):
    S, R, t = fig_pens(P)
    F = P.fig
    w = {"opus": 430, "serif": 432, "sans": 440, "mono": 460}[P.kind] + .6 * P.grow * (0 if P.mono else 1)
    x = w * .20
    y1 = F + P.ov
    knee = F * .70
    base = t * 1.04
    if P.drops:
        k = drop_r(P)
        o = Oval.mid(w * .93 - k, y1 - .195 * F, k, k * 1.1, -.24)
        head = [o.node(270).but(hi=None), o.node(0), o.node(90).but(ho=None)]
        crest = w * .60
    else:
        c = t * 1.12
        head = [corner(w * .93, y1 - .10 * F - c, 336, None), corner(w * .93, y1 - .10 * F, None, 153)]
        crest = w * .60
    post = path(at(crest, y1, 180), at(x, knee, 270), corner(x, F * .3, 270, None), corner(0, base * .6, 236, None) if P.drops else
                corner(.03 * w, base * .8, 232, None), corner(0 if P.drops else .03 * w, 0), corner(S * 1.4, 0), corner(x + S * .82, base, None, 62),
                at(x + S, F * .32, 90), at(x + S, knee - .02 * F, 90), at(crest - w * .02, y1 - t * 1.06, 0), *head)
    foot = wedge(P, 0, w * .97, 0, base, 1, .13 * F) if P.drops else rect(.03 * w, 0, w * .96, base)
    bar_ = rect(.02 * w, F * .455, w * .70, F * .455 + t * .98)
    return figure(P, join(post, foot, bar_), w)


@glyph("¥")
def yen(P):
    from capitals import Y
    g = Y(P)
    s = P.fig / P.cap
    k = .84 if not P.mono else .96
    ink = g.shape.scale(k, s)
    w = g.right * k
    t = P.H * (.98 if P.drops else .84)
    y = P.fig * .30
    gap = t + 44 + .15 * P.H
    ink = join(ink, rect(w * .14, y - t / 2, w * .86, y + t / 2), rect(w * .14, y - gap - t / 2, w * .86, y - gap + t / 2))
    return figure(P, ink, w, (OPEN, OPEN))


@glyph("€")
def euro(P):
    S, R, t = fig_pens(P)
    F = P.fig
    w = {"opus": 460, "serif": 460, "sans": 470, "mono": 470}[P.kind] + .5 * P.grow * (0 if P.mono else 1)
    l = w * .13
    y0, y1 = -P.ov, F + P.ov
    r = w * (1.03 if P.drops else 1.05)
    if P.drops:
        k = drop_r(P)
        ink = open_round(P, r, y0, y1, Drop(w * .98 - k, y1 - .20 * F, k), (w, None), R, t, l=l)
    else:
        ink = open_round(P, r, y0, y1, (w * .97, P.H * 1.16), (w * .97, P.H * 1.10), R, t, l=l)
    h = t * .92
    gap = .062 * F + h / 2
    ink = join(ink, rect(0, F * .5 + gap - h / 2, w * .72, F * .5 + gap + h / 2), rect(0, F * .5 - gap - h / 2, w * .66, F * .5 - gap + h / 2))
    return figure(P, ink, w)


@glyph("ƒ")
def florin(P):
    from parts import tail
    S = P.S
    end = {"opus": 154, "serif": 150, "sans": 116, "mono": 140}[P.kind] + .35 * P.grow * (0 if P.mono else 1)
    y1, y0 = P.fig + P.ov, P.desc * .72
    mid = (y0 + y1) / 2
    lower_ = tail(P, 0, mid + 20, -end, y0)
    ink = lower_ | lower_.turn(S / 2, mid)
    ink = ink.slant(.17, mid)
    t = P.H
    ink = ink | rect(-96, P.xh * .72, S + 116, P.xh * .72 + t)
    x0, _, x1, _ = ink.bounds
    return figure(P, ink.move(-x0, 0), x1 - x0)


@glyph("¤")
def currency(P):
    r = 172
    y = P.fig * .5
    t = P.S * (.72 if P.drops else .80)
    f = P.H * (1.1 if P.drops else .9)
    outer = Oval.mid(0, y, r, r)
    ring = outer.shape - Oval.mid(0, y, r - t, r - f * 1.05, P.turn * .55).shape
    legs = [rect(r - 12, y - f / 2, r + 92, y + f / 2).rotate(45 + 90 * k, 0, y) for k in range(4)]
    return lone(join(ring, *legs), (.8, .8))


# ---------------------------------------------------------------- signs

@glyph("§")
def section(P):
    from lower import ess
    w = {"opus": 330, "serif": 334, "sans": 350, "mono": 380}[P.kind] + .5 * P.grow * (0 if P.mono else 1)
    y0, y1 = P.desc * .60, P.cap + P.ov
    h = y1 - y0
    q = P.heavier(.86, .95)
    s = ess(q, w, 0, h * .60, q.R, q.H * 1.1)
    return Glyph(join(s.move(0, y0 + h * .40), s.move(0, y0)), 0, w, (ROUND, ROUND)) if False else Glyph(_section(P, w, y0, y1), 0, w,
                                                                                                        (ROUND, ROUND))


def _section(P, w, y0, y1):
    """Two slurs that share a turned hole."""
    h = y1 - y0
    cx, cy = w / 2, (y0 + y1) / 2
    R, t = P.R * .84, P.H * 1.02
    top = cy + .235 * h
    lean = -30
    nx, ny = polar(lean + 90)
    k = .30 * R + 11
    ring_ = Oval(0, cy - .245 * h, w, cy + .245 * h, .30 if P.drops else .22, 1.0)
    hole = Oval(R, cy - .245 * h + t * 1.5, w - R, cy + .245 * h - t * 1.5, .46 if P.drops else .34, 1.0)
    mid = ring_.shape - hole.shape
    # the upper hook leaves the ring on its left and closes at the upper right
    hx = .10 * w
    if P.drops:
        o = Oval.mid(w * .93 - k, y1 - .115 * h, k, k * 1.1, -.24)
        head = [o.node(270).but(hi=None), o.node(0), o.node(90).but(ho=None)]
    else:
        c = t * 1.1
        head = [corner(w * .90, y1 - .062 * h - c, 334, None), corner(w * .90, y1 - .062 * h, None, 153)]
    side = R * 1.0
    arc = path(at(w * .50, y1, 180), at(hx, y1 - .155 * h, 270), corner(w * .42, cy + .215 * h, 326, None),
               corner(w * .70, cy + .225 * h), at(hx + side, y1 - .150 * h, 90), at(w * .49, y1 - t * 1.05, 0), *head)
    arc = arc - hole.shape
    return join(mid, arc, arc.turn(cx, cy))


@glyph("¶")
def paragraph(P):
    v = P.S * (.80 if P.drops else .82)
    gap = 60 + .3 * P.S
    y1, y0 = P.asc * .94, P.desc * .55
    w = 210 + v * 2 + gap
    a, b = w - v, w - 2 * v - gap
    bowl_ = Oval(0, y1 - .52 * (y1 - y0), 2 * b, y1, 0, P.sq)
    head = path(corner(w, y1 - P.H), corner(w, y1), bowl_.node(180).but(hi=None), bowl_.node(270), bowl_.node(0).but(ho=None),
                corner(b + v, bowl_.b), corner(b + v, y1 - P.H))
    return Glyph(join(head, rect(b, y0, b + v, y1), rect(a, y0, a + v, y1)), 0, w, (ROUND, .9))


@glyph("@")
def at_sign(P):
    w = {"opus": 800, "serif": 800, "sans": 800, "mono": 540}[P.kind] + .4 * P.grow * (0 if P.mono else 1)
    y0, y1 = P.desc * (.72 if not P.mono else .62), P.cap * (1.0 if not P.mono else .98)
    q = P.heavier(.70 if not P.mono else .60, .82 if P.drops else (.74 if not P.mono else .64))
    q.ow = .50 * w if not P.mono else .56 * w
    q.xh = P.xh * (.80 if not P.mono else .72)
    q.notch = q.xh * .08
    t = q.H * 1.05
    outer, hole = q.ring(0, w, y0, y1, q.S * 1.06, q.S * 1.0, t, P.turn * (.55 if P.drops else .4))
    # the letter: a ring and a stem that carries on into the outer oval
    base = (y0 + y1) / 2 - q.xh * .50
    cx = w * (.47 if not P.mono else .45)
    aw = q.ow
    x = cx - aw / 2
    let = bowl(q, x, x + aw, base - q.ov, base + q.xh + q.ov, "r", R=q.S * 1.02)
    sx = x + aw - q.S
    let = let | rect(sx, base + q.xh * .3, sx + q.S, base + q.xh)
    # its tail runs up into the outer oval on the right
    rx = w - q.S
    mid = outer.cy
    tail_ = path(at(sx, base + .24 * q.xh, 270), at((sx + q.S + rx) / 2 + q.S * .25, base - q.ov, 0),
                 at(w, mid, 90, ho=None), corner(w, mid + 30), corner(rx, mid + 30), at(rx, mid - .02 * (y1 - y0), 270),
                 at((sx + q.S + rx) / 2 + q.S * .34, base - q.ov + t, 180), at(sx + q.S, base + .26 * q.xh, 90),
                 corner(sx + q.S, base + .4 * q.xh), corner(sx, base + .4 * q.xh))
    low = outer.where(x=w * .80, near=3.5)
    d, a, b = fine_end(P, outer, low, q.end if P.drops else t, cut=None if P.drops else 90)
    arc = outer.arc(0, low)
    big = path(corner(w, mid - 5) if False else arc[0].but(into=None, hi=None), *arc[1:-1], arc[-1].but(out=None),
               corner(*b, None, d + 180 - (8 if P.drops else 0)), back(hole.node(0)).but(hi=None), back(hole.node(270)),
               back(hole.node(180)), back(hole.node(90)).but(out=None, ho=None), corner(rx, mid - .02 * (y1 - y0)))
    return Glyph(join(big, tail_, let), 0, w, (.8, .8) if not P.mono else (0, 0))


@glyph("&")
def ampersand(P):
    """One phrase: down the full stroke, round a whole turned bowl and out over its own path."""
    w = {"opus": 640, "serif": 640, "sans": 606, "mono": 520}[P.kind] + .8 * P.grow * (0 if P.mono else 1)
    S, R, t = P.C * (1.04 if not P.mono else .92), P.RC * (.96 if not P.mono else .90), P.H * 1.06
    F, y1 = P.cap, P.cap + P.ov
    low = F * .56
    lw = w * (.70 if not P.mono else .76)
    outer, hole = P.ring(0, lw, -P.ov, low, R, S * .8, t, P.turn * .9)
    # the upper loop
    ux, uw = w * (.13 if not P.mono else .14), w * (.40 if not P.mono else .48)
    up, uh = P.ring(ux, ux + uw, F * .50, y1, R * .82, R * .78, t * .95, P.turn * .8)
    # the full stroke, from the loop's left side to the lower right
    x0, x1 = ux + S * .02, w
    foot = S * 1.18
    yb = F * .70
    full = path(corner(x1 - foot, 0), corner(x1, 0), corner(ux + S * 1.05, yb, 122, None) if False else corner(ux + R * .82 + S * .30, yb),
                corner(ux + .02 * w, yb))
    ink = join(outer.shape - hole.shape, up.shape - uh.shape)
    ink = (ink | (full & rect(-90, 0, 3000, F * .72))) - uh.shape
    # the arm that comes up on the right
    ax, ay = w * .97, F * .47
    if P.drops:
        k = drop_r(P, .94)
        o = Oval.mid(ax - k, F * .50 - k, k, k * 1.1, -.24)
        arm = path(corner(w * .60, F * .03), corner(w * .66, F * .0 + 10), at(o.node(90).x, o.node(90).y, 90), corner(ax - t * 1.4, o.cy, None, 262))
        ink = join(ink, arm, o.shape)
    else:
        arm = poly((w * .62, F * .06), (w * .74, F * .06), (ax, ay), (ax - S * .96, ay))
        ink = ink | arm
    return Glyph(ink, 0, w, (ROUND, POINT))


@glyph("#")
def numbersign(P):
    w = 480 if not P.mono else 500
    F = P.fig
    t, v = line_w(P) * .94, line_w(P) * 1.04
    lean = .06 * w
    if P.mono:
        t, v = t * .92, v * .92
    parts = [rect(0 + lean * .0, F * .63, w, F * .63 + t), rect(0, F * .30, w, F * .30 + t)]
    for x in (w * .24, w * .60):
        parts.append(poly((x - lean, 0), (x - lean + v, 0), (x + lean + v, F), (x + lean, F)))
    return Glyph(join(*parts), 0, w, (.7, .7))


def small(P, ch, h, bold=1.0):
    """A figure or letter redrawn at height h with strokes that hold their weight."""
    base = P.fig if ch.isdigit() else P.xh if ch.islower() else P.cap
    s = h / base
    q = P.heavier(min(bold * (.72 + .28 * s) / s * .92, 1.9), min(1.30, .9 / s) if P.drops else min(bold * (.72 + .28 * s) / s * .92, 1.9))
    if P.sans or P.mono:
        q.dot = P.dot
    g = draw(q, ch) if not (P.mono and ch == "0") else _plain_zero(q)
    return g.shape.scale(s), g.left * s, g.right * s


def _plain_zero(P):
    outer, hole = P.ring(0, 440, -P.ov, P.fig + P.ov, P.R, P.R, P.H)
    return Glyph(outer.shape - hole.shape, 0, 440)


def superior(P, ch, h=None, top=None):
    h = P.fig * .60 if h is None else h
    top = P.cap + 6 if top is None else top
    ink, l, r = small(P, ch, h, .80 if not P.mono else .74)
    b = ink.bounds
    return ink.move(-b[0], top - h), b[2] - b[0]


for _ch, _d in (("¹", "1"), ("²", "2"), ("³", "3")):
    GLYPHS[_ch] = (lambda d: lambda P: lone(superior(P, d)[0], (.6, .6)))(_d)


def fraction(P, num, den):
    if P.mono:
        h = P.fig * .47
        a, wa = small(P, num, h, .60)[0], 0
        c, wc = small(P, den, h, .60)[0], 0
        a = a.move(-a.bounds[0], P.cap - h)
        c = c.move(-c.bounds[0], 0)
        wa, wc = a.bounds[2], c.bounds[2]
        t = P.H * .72
        W = 580
        ink = join(a, c.move(W - wc, 0))
        y = P.cap / 2
        return Glyph(ink | rect(40, y - t / 2, W - 40, y + t / 2).rotate(0, W / 2, y), 0, W)
    h = P.fig * .58
    a = small(P, num, h, .80)[0]
    c = small(P, den, h, .80)[0]
    a = a.move(-a.bounds[0], P.cap + 4 - h)
    c = c.move(-c.bounds[0], 0)
    wa, wc = a.bounds[2], c.bounds[2]
    t = P.H * (1.05 if P.drops else .86)
    run = 300
    x = wa + 22
    bar_ = poly((x - run * .36, -8), (x - run * .36 + t * 1.2, -8), (x + run * .64 + t * 1.2, P.cap + 8), (x + run * .64, P.cap + 8))
    gap = 26 + t
    c = c.move(x + run * .28 + gap - 30, 0)
    return lone(join(a.move(-10, 0), bar_, c), (.7, .7))


for _ch, _n, _d in (("½", "1", "2"), ("¼", "1", "4"), ("¾", "3", "4")):
    GLYPHS[_ch] = (lambda n, d: lambda P: fraction(P, n, d))(_n, _d)


def ordinal(P, ch):
    h = P.xh * .66
    ink, l, r = small(P, ch, h, .84)
    b = ink.bounds
    ink = ink.move(-b[0], P.cap - h)
    t = P.H * (.92 if P.drops else .80)
    w = b[2] - b[0]
    return lone(ink | rect(0, P.cap - h - 66 - t, w, P.cap - h - 66), (.6, .6))


GLYPHS["ª"] = lambda P: ordinal(P, "a")
GLYPHS["º"] = lambda P: ordinal(P, "o")


@glyph("°")
def degree(P):
    r = 112 + .14 * P.S
    y = P.cap + 6 - r
    t = P.S * (.62 if P.drops else .66)
    f = P.H * (.95 if P.drops else .82)
    return lone(Oval.mid(0, y, r, r).shape - Oval.mid(0, y, r - t, r - f, P.turn * .5).shape, (.7, .7))


def little_ring(P, cx, cy, rx, ry, k=.78):
    t = min(P.S * k, rx * .62)
    f = min(P.H * (1.0 if P.drops else k * 1.02), ry * .4)
    q = Oval.mid(cx, cy, rx, ry, 0, P.sq)
    return q.shape - Oval.mid(cx, cy, rx - t, ry - f, P.turn * .85).shape


@glyph("%")
def percent(P):
    F = P.fig
    if P.mono:
        w, rx, ry = 548, 118, .225 * F
        t = P.S * .74
        rings = little_ring(P, rx, F - ry, rx, ry, .62) | little_ring(P, w - rx, ry, rx, ry, .62)
        a, b = w * .17, w * .83
    else:
        w = 740 + .8 * P.grow
        rx, ry = 160 + .25 * P.grow, .275 * F
        t = P.H * (1.25 if P.drops else 1.0)
        rings = little_ring(P, rx, F + P.ov - ry, rx, ry) | little_ring(P, w - rx, ry - P.ov, rx, ry)
        a, b = w * .24, w * .76
    return Glyph(rings | poly((a - t / 2, 0), (a + t / 2, 0), (b + t / 2, F), (b - t / 2, F)), 0, w, (ROUND, ROUND))


@glyph("‰")
def perthousand(P):
    F = P.fig
    if P.mono:
        w, rx, ry = 584, 88, .205 * F
        k = .50
        t = P.S * .60
        rings = join(little_ring(P, rx + 14, F - ry, rx + 10, ry, k), little_ring(P, w - rx, ry, rx, ry, k),
                     little_ring(P, w - 3 * rx - 22, ry, rx, ry, k))
        a, b = w * .10, w * .74
        slope_ = poly((a - t / 2, 0), (a + t / 2, 0), (b + t / 2, F), (b - t / 2, F))
        return Glyph(rings | slope_, 0, w, (ROUND, ROUND))
    g = percent(P)
    rx, ry = 160 + .25 * P.grow, .275 * F
    gap = 2 * rx + 40
    return Glyph(g.shape | little_ring(P, g.right + gap - rx, ry - P.ov, rx, ry), 0, g.right + gap, (ROUND, ROUND))


def circled(P, ch):
    r = 374 if not P.mono else 290
    y = P.cap * .5
    t, f = P.S * (.56 if P.drops else .62), P.H * (.98 if P.drops else .74)
    if P.mono:
        t, f = t * .8, f * .84
    ring_ = Oval.mid(0, y, r, r).shape - Oval.mid(0, y, r - t, r - f, P.turn * .4).shape
    h = r * (1.0 if ch == "C" else .94)
    ink, l, rr = small(P, ch, h, .74 if not P.mono else .56)
    b = ink.bounds
    ink = ink.move(-(b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2)
    return lone(ring_ | ink, (.6, .6))


GLYPHS["©"] = lambda P: circled(P, "C")
GLYPHS["®"] = lambda P: circled(P, "R")


@glyph("™")
def trademark(P):
    h = P.cap * (.50 if not P.mono else .40)
    a = small(P, "T", h, .74 if not P.mono else .56)[0]
    b = small(P, "M", h, .74 if not P.mono else .56)[0]
    if P.mono:
        a = a.scale(.94, 1)
        b = b.scale(1.0, 1)
    a = a.move(-a.bounds[0], P.cap - h)
    b = b.move(a.bounds[2] + (44 if not P.mono else 22) - b.bounds[0], P.cap - h)
    return lone(a | b, (.6, .6))


@glyph("µ")
def mu(P):
    if P.italic:
        g = draw(P, "u")
        return Glyph(g.shape | rect(0, P.desc, P.S, P.xh * .4), g.left, g.right, g.sb, g.anchor)
    g = draw(P, "u")
    return Glyph(g.shape | stem(P, 0, P.desc, P.xh * .5, foot="Lr" if P.serif else "r"), g.left, g.right, g.sb, g.anchor)
