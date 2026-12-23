"""The capitals of all four voices, upright and (slanted by the face) italic."""

from outline import (Drop, Node, Oval, Shape, at, bearing, corner, join, path, phrase, polar, poly, rect, turned)
from parts import (FLAT, OPEN, POINT, ROUND, Glyph, arch, back, bracket, crotch, cut_end, dot, drop_r, fine_end, hook, line_x, open_round,
                   slur, stem, wedge)

GLYPHS = {}

# body widths at Regular
WIDTHS = {
    #        A    B    C    D    E    F    G    H    J    K    L    M    N    O    P    R    S    T    U    V    W    X    Y    Z
    "opus": (640, 520, 640, 640, 470, 448, 680, 600, 330, 588, 452, 760, 624, 704, 500, 560, 448, 560, 588, 624, 900, 612, 588, 540),
    "serif": (640, 530, 620, 640, 490, 468, 660, 600, 330, 600, 468, 760, 624, 680, 506, 580, 440, 570, 590, 630, 910, 620, 600, 540),
    "sans": (620, 520, 616, 622, 456, 440, 650, 570, 340, 560, 434, 700, 590, 688, 500, 530, 470, 540, 570, 600, 860, 590, 570, 520),
    "mono": (524, 446, 456, 452, 420, 412, 468, 446, 380, 460, 410, 480, 446, 476, 444, 466, 446, 480, 450, 510, 548, 500, 510, 440),
}


def width(P, ch):
    base = WIDTHS[P.kind]["ABCDEFGHJKLMNOPRSTUVWXYZ".index(ch)]
    if P.mono:
        return base
    grow = {"M": 1.2, "W": 1.5, "H": .9, "N": .9, "U": .8, "K": .9, "X": .9, "J": .7, "S": .6, "O": .55, "C": .45, "G": .6}
    return (base + grow.get(ch, .75) * (P.C - P.capbase)) * (.965 if P.italic else 1.0)


def glyph(chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


def cap_stem(P, x, y0=0, y1=None, w=None, head=None, foot=None):
    head = P.caphead if head is None else head
    foot = P.capfoot if foot is None else foot
    return stem(P, x, y0, P.cap if y1 is None else y1, P.C if w is None else w, head, foot)


def bar(P):
    """The thickness of a capital's level strokes."""
    return P.H * (1.06 if P.drops else 1.02)


def counter(P, x0, y0, x1, y1, outer=None, soft=None):
    """The hole of D, B, P and R: square at the upper left, turned on the right, and eased at the
    lower left, where Opus carries its weight. It turns only as far as leaves a sound stroke
    between it and the outer oval."""
    w, h = x1 - x0, y1 - y0
    soft = P.soft * min(w, h) if soft is None else soft
    rx = min(w * (.60 if P.drops else .56), h * .62)
    turn = P.turn
    while True:
        o = Oval(x1 - 2 * rx, y0, x1, y1, turn, P.sq)
        if outer is None or turn < .06 or _apart(outer, o) >= P.H * .98:
            break
        turn -= .02
    r, t, b = o.node(90), o.node(180), o.node(0)
    nodes = [corner(x0, y1)]
    nodes += [at(x0, y0 + soft * 1.15, 270), at(x0 + soft, y0, 0)] if soft else [corner(x0, y0)]
    left = x0 + soft
    b = b if b.x > left + 4 else b.but(x=left + 4)
    t = t if t.x > x0 + 4 else t.but(x=x0 + 4)
    return path(*nodes, b.but(hi=None), r, t.but(ho=None))


def _apart(outer, hole):
    """The least distance between the right halves of two ovals."""
    edge = [outer.point(3 + k / 24 if k < 24 else k / 24 - 1) for k in range(49) if k / 24 != 2]
    inner = [hole.point(3 + k / 12 if k < 12 else k / 12 - 1) for k in range(25) if k / 12 != 2]
    return min(((a - c) ** 2 + (b - d) ** 2) ** .5 for a, b in edge for c, d in inner)


def lobe(P, x0, y0, x1, y1, R, t):
    """A steady D-shaped body on a stem that ends at x0, with its turned counter."""
    ry = (y1 - y0) / 2
    rx = min(x1 - x0, ry * (1.0 if P.drops else .96))
    o = Oval(x1 - 2 * rx, y0, x1, y1, 0, P.sq)
    body = path(corner(0, y0), o.node(0).but(hi=None), o.node(90), o.node(180).but(ho=None), corner(0, y1))
    return body - counter(P, x0, y0 + t, x1 - R, y1 - t, o)


def beside(P, ink, y=0):
    """The stem of a letter whose round covers its right side above y: spurs only where it is free."""
    return cap_stem(P, 0) - rect(P.C, y, 900, 2000) | ink


@glyph("O")
def O(P):
    w = width(P, "O")
    outer, hole = P.ring(0, w, -P.ov, P.cap + P.ov, P.RC, thin=P.H * 1.04)
    return Glyph(outer.shape - hole.shape, 0, w, (ROUND, ROUND))


@glyph("Q")
def Q(P):
    w = width(P, "O")
    outer, hole = P.ring(0, w, -P.ov, P.cap + P.ov, P.RC, thin=P.H * 1.04)
    if P.mono:
        tail = path(corner(.46 * w, .20 * P.cap), corner(.46 * w + P.C * .98, .20 * P.cap), corner(w + 10, -.10 * P.cap),
                    corner(w + 10 - P.C * 1.1, -.10 * P.cap))
    elif P.sans:
        tail = path(corner(.55 * w, .19 * P.cap), corner(.55 * w + P.C * 1.1, .19 * P.cap), corner(w * 1.0, -.035 * P.cap),
                    corner(w * 1.0 - P.C * 1.24, -.035 * P.cap))
    else:
        low = -.185 * P.cap
        tip, thick = P.end * 1.1, P.RC * .46 + 10
        tail = path(corner(w * .37, 4, None, 328), at(w * .80, low, 0), corner(w * 1.07, low + .085 * P.cap, 32, None),
                    corner(w * 1.07 - tip * .5, low + .085 * P.cap + tip * .9, None, 206),
                    at(w * .80, low + thick, 180), corner(w * .50, 4, 146, None))
    return Glyph((outer.shape | tail) - hole.shape, 0, w, (ROUND, ROUND), low=0)


@glyph("C")
def C(P):
    w = width(P, "C")
    r = w * (1.06 if P.drops else 1.075)
    y0, y1 = -P.ov, P.cap + P.ov
    if P.drops:
        k = drop_r(P, 1.12)
        up, low = Drop(w - k - 2, y1 - .20 * P.cap, k), (w + 2, None)
    else:
        up, low = (w, P.H * 1.14), (w, P.H * 1.04)
    return Glyph(open_round(P, r, y0, y1, up, low, P.RC, P.H * 1.04), 0, w, (ROUND, OPEN))


@glyph("G")
def G(P):
    w = width(P, "G")
    r = w * (1.03 if P.drops else 1.05)
    y0, y1 = -P.ov, P.cap + P.ov
    v = P.C * (1 - .0022 * max(P.grow, 0))
    x = w - v
    top = .40 * P.cap if P.drops else .46 * P.cap
    if P.drops:
        k = drop_r(P, 1.12)
        up = Drop(w * .97 - k, y1 - .20 * P.cap, k)
        ink = open_round(P, r, y0, y1, up, (w - P.C * .45, P.H * 1.2), P.RC, P.H * 1.04)
        ink = ink | stem(P, x, 0, top, v, "lR" if P.serif else "l")
    else:
        ink = open_round(P, r, y0, y1, (w * .955, P.H * 1.14), (w - P.C * .45, P.H * 1.1), P.RC, P.H * 1.04)
        ink = ink | rect(x, .10 * P.cap, w, top) | rect(w * .56, top - P.H, w, top)
        ink = ink - path(corner(w, -100), corner(w + 200, -100), corner(w + 200, top), corner(w, top))
    return Glyph(ink, 0, w, (ROUND, FLAT * .9))


@glyph("D")
def D(P):
    w = width(P, "D")
    return Glyph(beside(P, lobe(P, P.C, 0, w, P.cap, P.RC, bar(P)), -9), 0, w, (FLAT, ROUND))


@glyph("B")
def B(P):
    w = width(P, "B")
    t = bar(P)
    mid = P.cap * .525
    R = P.RC * .96
    ink = lobe(P, P.C, mid - t / 2, w * .92, P.cap, R, t) | lobe(P, P.C, 0, w, mid + t / 2, R, t)
    return Glyph(beside(P, ink, -9), 0, w, (FLAT, ROUND))


@glyph("P")
def P_(P):
    w = width(P, "P")
    y = .43 * P.cap
    return Glyph(beside(P, lobe(P, P.C, y, w, P.cap, P.RC * .97, bar(P)), y), 0, w, (FLAT, ROUND * .9))


@glyph("R")
def R(P):
    w = width(P, "R")
    mid = .45 * P.cap
    wt = w * (.89 if not P.mono else .95)
    t = bar(P)
    bowl = beside(P, lobe(P, P.C, mid, wt, P.cap, P.RC * .97, t), mid)
    S = P.C * 1.1
    x0 = P.C + (wt - P.C) * .30
    if P.drops:
        # the leg swells out of the bowl and leaves like a cursive stem
        x1 = w - S * .88
        foot = hook(P, x1, 0, P.exit * .95, w=S, turned_=True)
        leg = path(corner(x0, mid + t * .5), at(x1, .20 * P.cap, 285), *foot[1:5], at(x1 + S, .20 * P.cap, 105),
                   corner(x0 + S * 1.15, mid + t * .5))
        return Glyph(bowl | leg, 0, w, (FLAT, FLAT * .8))
    leg = poly((w - S, 0), (w, 0), (x0 + S * 1.06, mid + t * .5), (x0, mid + t * .5))
    return Glyph(bowl | leg, 0, w, (FLAT, POINT))


def arms(P, w, *levels):
    """Level strokes out of a stem: (y, length, end) with end -1 for a wedge down, 1 up, 0 plain."""
    t = bar(P)
    parts = []
    for y, x1, end, size in levels:
        parts.append(wedge(P, P.C * .5, x1, y, t, end, size) if P.drops and end else rect(P.C * .5, y, x1, y + t))
    return join(*parts)


def ease(P, x, y, w, h):
    """The filled inner corner at the lower left of E, F and L."""
    if not P.soft:
        return Shape()
    k = P.soft * min(w, h)
    return path(corner(x - 2, y - 2), corner(x + k, y - 2), corner(x + k, y, None, 180), corner(x, y + k * 1.15, 90, None),
                corner(x - 2, y + k * 1.15))


@glyph("E")
def E(P):
    w = width(P, "E")
    t = bar(P)
    mid = P.cap * .52 - t / 2
    k = .16 * P.cap
    ink = join(cap_stem(P, 0, head="l" if P.drops else "", foot="L" if P.serif else ""),
               arms(P, w, (P.cap - t, w * .97, -1, k), (mid, w * .80, 0, 0), (0, w, 1, k * 1.2)),
               ease(P, P.C, t, w - P.C, mid))
    return Glyph(ink, 0, w, (FLAT, OPEN))


@glyph("F")
def F(P):
    w = width(P, "F")
    t = bar(P)
    mid = P.cap * .49 - t / 2
    ink = join(cap_stem(P, 0, head="l" if P.drops else ""),
               arms(P, w, (P.cap - t, w, -1, .17 * P.cap), (mid, w * .82, 0, 0)))
    return Glyph(ink, 0, w, (FLAT, OPEN))


@glyph("L")
def L(P):
    w = width(P, "L")
    t = bar(P)
    ink = join(cap_stem(P, 0, foot="L" if P.serif else ""), arms(P, w, (0, w, 1, .19 * P.cap)),
               ease(P, P.C, t, (w - P.C) * 1.3, P.cap))
    return Glyph(ink, 0, w, (FLAT, OPEN), anchor=w * .5)


@glyph("H")
def H(P):
    w = width(P, "H")
    t = bar(P)
    y = P.cap * .515 - t / 2
    ink = join(cap_stem(P, 0), cap_stem(P, w - P.C), rect(P.C * .5, y, w - P.C * .5, y + t))
    return Glyph(ink, 0, w, (FLAT, FLAT))


@glyph("I")
def I(P):
    if P.mono:
        w = 372
        t = P.H * 1.04
        return Glyph(join(cap_stem(P, w / 2 - P.C / 2), rect(0, 0, w, t), rect(0, P.cap - t, w, P.cap)), 0, w)
    return Glyph(cap_stem(P, 0), 0, P.C, (FLAT * 1.05, FLAT * 1.05))


@glyph("J")
def J(P):
    w = width(P, "J")
    C_ = P.C
    x = w - C_
    y0 = -P.ov
    if P.drops:
        k = drop_r(P, 1.1)
        t = P.T * 1.15
        ink = phrase((x + C_ / 2, P.cap * .5, 270, C_), (x + C_ / 2, .30 * P.cap, 270, C_), (w * .46, y0 + t / 2, 180, t),
                     end=Drop(k, y0 + .165 * P.cap, k))
    else:
        t = P.H * 1.05
        knee = .32 * P.cap
        ink = path(corner(w, P.cap * .5), corner(x, P.cap * .5), at(x, knee, 270), at(w * .42, y0 + t, 180),
                   *cut_end((w * .42, y0), 0, y0 + .06 * P.cap, t, True),
                   at(w * .44, y0, 0), at(w, knee, 90))
    ink = ink | cap_stem(P, x, P.cap * .45, foot="")
    if P.mono:
        ink = ink | rect(w * .24, P.cap - P.H * 1.02, w - C_ * .5, P.cap)
    return Glyph(ink, 0, w, (OPEN, FLAT), anchor=x + C_ / 2)


def legs(P):
    """Horizontal widths of the full and fine diagonals of a capital."""
    return (P.C * 1.13, P.H * 1.48) if P.drops else (P.C * 1.08, P.C * .99)


def line_at(p, d, dist):
    x, y = polar(d)
    return p[0] + x * dist, p[1] + y * dist


def full_stroke(P, x0, x1, h, S, head=True, foot=True, k=None, y0=0):
    """A full diagonal from the upper left (left edge x0) to the lower right (right edge x1), with the
    spurs of a stem where asked."""
    k = P.spur if k is None else k
    a, b = (x0, h), (x1 - S, y0)
    c, d = (x0 + S, h), (x1, y0)
    slope = bearing(a, b)
    lift = P.rise * .8
    nodes = [corner(*b)]
    if foot and P.serif:
        nodes += bracket(P, d, slope + 180, k, 1)
    elif foot and P.drops:
        nodes += [corner(d[0] + k, y0), corner(d[0] + k, y0 + P.tip, None, 150), at(line_x(c, d, y0 + lift), y0 + lift, slope + 180)]
    else:
        nodes += [corner(*d)]
    nodes += [corner(*c)]
    if head and P.serif:
        nodes += bracket(P, a, slope, -k, -1)
    elif head and P.drops:
        nodes += [corner(a[0] - k, h), corner(a[0] - k, h - P.tip, None, 330), at(line_x(a, b, h - lift), h - lift, slope)]
    else:
        nodes += [corner(*a)]
    return path(*nodes)


def fine_stroke(P, x0, x1, h, t, head="", foot="", y0=0, k=None):
    """A fine diagonal from the lower left (left edge x0) to the upper right (right edge x1)."""
    a, b, c, d = (x0, y0), (x0 + t, y0), (x1, h), (x1 - t, h)
    ink = poly(a, b, c, d)
    if P.serif:
        k = P.spur * .85 if k is None else k
        slope = bearing(a, d)
        for code, (left, right), up, leaves in ((foot, (a, b), 1, slope), (head, (d, c), -1, slope + 180)):
            if not code:
                continue
            kl, kr = k * ("l" in code or .6 * ("L" in code)), k * ("r" in code or .6 * ("R" in code))
            nodes = [bracket(P, left, leaves, -kl, up, home=up == 1), bracket(P, right, leaves, kr, up, home=up == -1)]
            nodes = nodes[0] + nodes[1] if up == 1 else nodes[1] + nodes[0]
            nodes += [corner(*line_at(left, leaves, P.crop)), corner(*line_at(right, leaves, P.crop))][::-up]
            ink = ink | path(*nodes)
    return ink


@glyph("V")
def V(P):
    w = width(P, "V")
    S, t = legs(P)
    return Glyph(chevron(P, 0, w, P.cap, S, t), 0, w, (POINT, POINT))


def chevron(P, x0, x1, h, S, t, head=True, fine_head="lR", flat=None):
    """V: a full stroke and a fine one closing on a cut foot, as two strokes trimmed to one point."""
    w = x1 - x0
    flat = (.28 * S + 6 if P.drops else .66 * S) if flat is None else flat
    m = x0 + w * .505
    al, ar = m - flat / 2, m + flat / 2
    full = poly((x0, h), (al, 0), (al + S, 0), (x0 + S, h))
    fine = poly((x1 - t, h), (ar - t, 0), (ar, 0), (x1, h))
    left = poly((x0 - 900, h), (al, 0), (al, -50), (x1 + 900, -50), (x1 + 900, h + 1), (x0 - 900, h + 1))
    right_edge = poly((ar, 0), (x1, h), (x1, h + 1), (x0 - 900, h + 1), (x0 - 900, 0))
    left_edge = poly((al, 0), (x1 + 900, 0), (x1 + 900, h + 1), (x0, h + 1), (x0, h))
    ink = (full & right_edge) | (fine & left_edge)
    if P.drops and head:
        d = full_stroke(P, x0, al + S, h, S, foot=False)
        ink = ink | (d & rect(-900, h - P.crop, x0 + S, h))
    if P.serif:
        ink = ink | (fine_stroke(P, ar - t, x1, h, t, head=fine_head) & rect(x0 + S * .8, h * .6, 3000, h))
        ink = ink | (fine_stroke(P, x0 + S - t, x0 + S, h, t, head="R") & rect(x0 + S * .5, h, x0 + S * .5, h))
    return ink


@glyph("W")
def W(P):
    w = width(P, "W")
    S, t = legs(P)
    if P.mono:
        S, t = S * (.80 - .0010 * P.grow), t * (.76 - .0010 * P.grow)
    one = (w + (t if P.drops else S * .95)) / 2
    step = w - one
    flat = None if P.drops else .7 * S
    ink = chevron(P, 0, one, P.cap, S, t, fine_head="", flat=flat) | chevron(P, step, w, P.cap, S, t, head=False, flat=flat)
    return Glyph(ink, 0, w, (POINT, POINT))


@glyph("A")
def A(P):
    w = width(P, "A")
    S, t = legs(P)
    h = P.cap + (P.ov * .5 if P.drops else 0)
    tb = bar(P)
    if P.drops:
        apex = w * .455
        full = full_stroke(P, apex - S * .42, w, h, S, head=True, foot=True, k=P.spur * (.6 if P.opus else .5))
        # the fine leg runs into the full stroke below its spur
        top = h * (.93 if P.opus else .90)
        meet = line_x((apex - S * .42 + S * .5, h), (w - S * .5, 0), top)
        fine = poly((0, 0), (t, 0), (meet + t * .5, top), (meet - t * .5, top))
        left = [(0, 0), (meet - t * .5, top)]
        side = poly((apex + S, h), (w, 0), (-900, 0), (-900, h))
        ink = join(full, fine)
        if P.serif:
            ink = ink | (fine_stroke(P, 0, meet + t * .5, top, t, foot="Lr") & rect(-300, 0, 900, P.crop))
    else:
        flat = .74 * S
        m = w * .5
        ink = poly((0, 0), (t, 0), line_cross((t, 0), (m - flat / 2 + t, h), (w - S, 0), (m + flat / 2 - S, h)), (w - S, 0), (w, 0),
                   (m + flat / 2, h), (m - flat / 2, h))
        left = [(0, 0), (m - flat / 2, h)]
    y = P.cap * (.265 if P.drops else .235)
    xl = line_x(*left, y) + t * .4
    xr = line_x((w - S * .5, 0), (w * .5, h), y)
    ink = ink | rect(xl, y, xr, y + tb)
    return Glyph(ink, 0, w, (POINT, POINT), anchor=w * (.47 if P.drops else .5))


def line_cross(a, b, c, d):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    p, q = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return (p * (x3 - x4) - (x1 - x2) * q) / den, (p * (y3 - y4) - (y1 - y2) * q) / den


@glyph("X")
def X(P):
    w = width(P, "X")
    S, t = legs(P)
    S, t = S * 1.03, t * 1.05
    full = full_stroke(P, 0, w, P.cap, S)
    fine = fine_stroke(P, .035 * w, .965 * w, P.cap, t, "Lr", "Lr")
    return Glyph(full | fine, 0, w, (POINT, POINT))


@glyph("Y")
def Y(P):
    w = width(P, "Y")
    S, t = legs(P)
    C_ = P.C
    m = w * .5
    fork = P.cap * .44
    if P.drops:
        # the full arm turns into the stem and the fine one lands on it; their inner edges meet in one crotch
        a, b = m - C_ / 2, m + C_ / 2
        yl, yr = fork * .90, fork * .98
        inner = line_cross((S, P.cap), (a + S, yl), (w - t, P.cap), (b - t, yr))
        ink = poly((a, 0), (b, 0), (b, yr), (w, P.cap), (w - t, P.cap), inner, (S, P.cap), (0, P.cap), (a, yl))
        ink = ink | (full_stroke(P, 0, a + S, P.cap, S, foot=False, y0=yl) & rect(-300, P.cap - P.crop, S, P.cap))
        ink = ink | cap_stem(P, a, 0, fork * .8, head="")
        if P.serif:
            ink = ink | (fine_stroke(P, b - t, w, P.cap, t, head="lR", y0=yr) & rect(0, P.cap - P.crop, 3000, P.cap))
    else:
        ink = join(rect(m - C_ / 2, 0, m + C_ / 2, fork * .9),
                   path(corner(m - C_ / 2, fork * .8), corner(m + C_ / 2, fork * .8), corner(m + C_ / 2, fork * .92),
                        corner(w, P.cap), corner(w - S, P.cap), corner(m, fork * 1.28), corner(S, P.cap), corner(0, P.cap),
                        corner(m - C_ / 2, fork * .92)))
    return Glyph(ink, 0, w, (POINT, POINT))


@glyph("T")
def T(P):
    w = width(P, "T")
    t = bar(P)
    x = w / 2 - P.C / 2
    ink = cap_stem(P, x, head="")
    if P.drops:
        k = .17 * P.cap
        half = wedge(P, w * .5, w, P.cap - t, t, -1, k)
        ink = ink | half | half.mirror(w / 2)
    else:
        ink = ink | rect(0, P.cap - t, w, P.cap)
    return Glyph(ink, 0, w, (OPEN * .6, OPEN * .6))


@glyph("Z")
def Z(P):
    from lower import zed
    w = width(P, "Z")
    S = P.C * 1.14
    return Glyph(zed(P, w, P.cap, S, bar(P), .13), 0, w, (ROUND * .7, ROUND * .7))


@glyph("N")
def N(P):
    w = width(P, "N")
    S, t = legs(P)
    if P.drops:
        v = t * .96
        ink = join(rect(0, 0, v, P.cap), rect(w - v, 0, w, P.cap),
                   poly((0, P.cap), (w - S * 1.1, 0), (w, 0), (w, S * .1), (S * 1.1, P.cap)))
        ink = ink | (full_stroke(P, 0, w * 1.6, P.cap, S, foot=False) & rect(-300, P.cap - P.crop, v * .5, P.cap))
        if P.serif:
            ink = ink | (stem(P, 0, 0, P.cap, v, "", "Lr") & rect(-300, 0, 900, P.crop)) \
                | (stem(P, w - v, 0, P.cap, v, "lR", "") & rect(0, P.cap - P.crop, 3000, P.cap))
    else:
        v = P.C * (.96 if not P.mono else .92)
        S = S * (1.0 if not P.mono else .95)
        ink = poly((0, 0), (v, 0), (v, P.cap - (P.cap) * (v) / (w - S) * .0 - P.cap * .30 * 0 - _drop_at(v, S, w, P.cap)), (w - S, 0), (w, 0),
                   (w, P.cap), (w - v, P.cap), (w - v, _drop_at(v, S, w, P.cap)), (S, P.cap), (0, P.cap))
    return Glyph(ink, 0, w, (FLAT, FLAT))


def _drop_at(v, S, w, h):
    """How far below its top corner N's diagonal leaves the inner edge of the stem."""
    return h * v / (w - S)


@glyph("M")
def M(P):
    w = width(P, "M")
    S, t = legs(P)
    h = P.cap
    if P.drops:
        v = t * .96
        foot = w * .485
        ink = join(rect(0, 0, v, h), cap_stem(P, w - P.C, head=""))
        full = poly((0, h), (foot - S * .5, 0), (foot + S * .5, 0), (S * 1.02, h))
        fine = poly((foot + S * .5 - t, 0), (foot + S * .5, 0), (w - P.C + t, h), (w - P.C, h))
        cut = poly((foot + S * .5, 0), (w - P.C + t, h), (-900, h), (-900, 0))
        ink = ink | (full & cut) | fine
        ink = ink | (full_stroke(P, 0, w, h, S, foot=False) & rect(-300, h - P.crop, v * .5, h))
        if P.serif:
            ink = ink | (stem(P, 0, 0, h, v, "", "Lr") & rect(-300, 0, 900, P.crop)) | cap_stem(P, w - P.C, head="R")
    else:
        v = P.C * (.96 if not P.mono else .88)
        S = P.C * (1.12 if not P.mono else .92)
        low = 0 if not P.mono else h * .30
        m, flat = w / 2, S * .62
        a, b = m - flat / 2, m + flat / 2
        def at_x(p, q, x):
            return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])
        inner = line_cross((S, h), (a + S, low), (w - S, h), (b - S, low))
        ink = poly((0, 0), (v, 0), (v, at_x((0, h), (a, low), v)), (a, low), (b, low), (w - v, at_x((0, h), (a, low), v)),
                   (w - v, 0), (w, 0), (w, h), (w - S, h), inner, (S, h), (0, h))
    return Glyph(ink, 0, w, (FLAT, FLAT))


@glyph("K")
def K(P):
    from lower import fork
    w = width(P, "K")
    S, t = legs(P)
    h = P.cap
    ax = w * .955
    y0 = h * (.34 if P.drops else max(.32, fork(t, ax - t - P.C)))
    def edge(y):
        return P.C + (ax - t - P.C) * (y - y0) / (h - y0)
    low = y0 - (t + .2 * P.C) * (h - y0) / (ax - t - P.C)
    arm = poly((edge(low), low), (edge(low) + t, low), (ax, h), (ax - t, h)) & rect(P.C * .5, -50, 3000, 3000)
    fx = w + (0 if P.drops else 0)
    hit = h * .53
    slope = (edge(hit) + t * .5 - (fx - S)) / hit
    region = poly((edge(-.2 * h) + t * .5, -.2 * h), (3000, -.2 * h), (3000, 1.3 * h), (edge(1.3 * h) + t * .5, 1.3 * h))
    top = 1.2 * h
    leg = full_stroke(P, fx - S + slope * top, fx, top, S, head=False) & region
    ink = join(cap_stem(P, 0), arm, leg)
    if P.serif:
        ink = ink | (fine_stroke(P, edge(y0), ax, h, t, head="lR", y0=y0) & rect(0, h - P.crop, 3000, h))
    return Glyph(ink, 0, w, (FLAT, POINT))


@glyph("U")
def U(P):
    w = width(P, "U")
    if P.drops:
        v = P.H * 1.34
        outer, hole = P.ring(0, w, -P.ov, .86 * P.cap, P.C, v, P.H * 1.04, P.turn * .62)
        cut = rect(-50, -200, w + 50, max(outer.cy, hole.node(270).y))
        l, b, r = outer.node(270), outer.node(0), outer.node(90)
        hl, hb, hr = hole.node(270), hole.node(0), hole.node(90)
        y = P.cap * .6
        ink = path(corner(0, y), l.but(hi=None), b, r.but(ho=None), corner(w, y), corner(w - v, y),
                   back(hr).but(x=w - v, hi=None), back(hb), back(hl).but(x=P.C, ho=None), corner(P.C, y))
        ink = join(ink, cap_stem(P, 0, P.cap * .55, foot=""), stem(P, w - v, P.cap * .55, P.cap, v, "lR" if P.serif else "l"))
        return Glyph(ink, 0, w, (FLAT, FLAT))
    outer, hole = P.ring(0, w, -P.ov, .80 * P.cap, P.C, P.C, P.H * 1.04, P.turn * .8)
    l, b, r = outer.node(270), outer.node(0), outer.node(90)
    hl, hb, hr = hole.node(270), hole.node(0), hole.node(90)
    ink = path(corner(0, P.cap), l.but(hi=None), b, r.but(ho=None), corner(w, P.cap), corner(w - P.C, P.cap),
               back(hr).but(x=w - P.C, hi=None), back(hb), back(hl).but(x=P.C, ho=None), corner(P.C, P.cap))
    return Glyph(ink, 0, w, (FLAT, FLAT))


@glyph("S")
def S_(P):
    from lower import ess
    w = width(P, "S")
    return Glyph(ess(P, w, -P.ov, P.cap + P.ov, P.RC * .98, P.H * 1.14, cap=True), 0, w, (ROUND, ROUND))
