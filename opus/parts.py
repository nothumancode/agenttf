"""What Opus letters share: turned stems, arches, bowls, struck drops and drawn-out ends.

One rule governs them. Weight gathers at the upper right and lower left, where the hole of a whole
note leaves the most ink, and thins at the upper left and lower right. So rounds carry a turned hole,
strokes that end at the upper right or lower left end in a drop, strokes that end at the other two
corners draw out to a fine point, and stems put their spurs at the upper left and lower right. Turn
an Opus letter half a revolution and its parts land where they were.
"""

from math import copysign, cos, hypot, radians, sin, tan

from outline import (Drop, Node, Oval, Shape, at, bearing, corner, join, path, phrase, polar, poly, rect, turned, wrap)


class Glyph:
    """A drawing on its own origin: body edges for spacing, side bearings in units of P.U, and the
    x that accents centre on."""

    def __init__(self, shape, left, right, sb=(1.0, 1.0), anchor=None, width=None, low=None):
        self.shape, self.left, self.right, self.sb = shape, left, right, sb
        self.anchor = (left + right) / 2 if anchor is None else anchor
        self.width, self.low = width, low


# side bearings, in units of P.U
FLAT, ROUND, OPEN, POINT = 1.0, .56, .34, .14


def stem(P, x, y0, y1, w=None, head="", foot="", spur=None, lean=30):
    """A vertical from y0 to y1 with its left edge at x. head and foot name the sides that carry a
    spur: "l", "r", or a capital for the short one of a turned pair."""
    w = P.S if w is None else w
    full = P.spur if spur is None else spur
    e, tip = x + w, P.tip

    def size(code, side):
        k = full if side in code else full * .5 if side.upper() in code else 0
        return k, P.rise * (.4 + .6 * k / full) if k else 0

    nodes = []
    k, up = size(foot, "l")
    nodes += [at(x, y0 + up, 270), corner(x - k, y0 + tip, 180 + lean), corner(x - k, y0)] if k else [corner(x, y0)]
    k, up = size(foot, "r")
    nodes += [corner(e + k, y0), corner(e + k, y0 + tip, None, 180 - lean), at(e, y0 + up, 90)] if k else [corner(e, y0)]
    k, up = size(head, "r")
    nodes += [at(e, y1 - up, 90), corner(e + k, y1 - tip, lean), corner(e + k, y1)] if k else [corner(e, y1)]
    k, up = size(head, "l")
    nodes += [corner(x - k, y1), corner(x - k, y1 - tip, None, 360 - lean), at(x, y1 - up, 270)] if k else [corner(x, y1)]
    return path(*nodes)


def bracket(P, p, edge, k, up, home=False):
    """The spur of an Opus Serif diagonal at p, where the stroke's edge leaves its flat end in the
    direction edge: k units out (left if negative), up 1 at a foot and -1 at a head. A stroke that
    leans over its spur gives it that much more length, so the white under it stays open. Both
    handles point at the crossing of the spur's line and the edge, so the curve bends once. Nodes
    run from the flat into the stroke, or the other way home."""
    (x, y), (vx, vy) = p, polar(edge)
    if not k:
        return [corner(x, y)]
    k += copysign(P.tip * max(0, copysign(vx, vx * k) / abs(vy)), k)
    tx, ty = x + k, y + up * P.tip
    out = 180 - 18 * up if k > 0 else 18 * up
    dx, dy = polar(out)
    den = dx * vy - dy * vx
    a = ((x - tx) * vy - (y - ty) * vx) / den
    reach_ = ((x - tx) * dy - (y - ty) * dx) / den + .45 * a
    lx, ly = x + vx * reach_, y + vy * reach_
    if home:
        return [at(lx, ly, edge + 180), corner(tx, ty, out + 180, None), corner(tx, y)]
    return [corner(tx, y), corner(tx, ty, None, out), at(lx, ly, edge)]


def feet(P):
    """The foot of a lowercase stem: one drawn-out spur, or a turned pair in Opus Serif."""
    return "Lr" if P.serif else "r"


def crotch(x0, x1, edge, y0, y1, top, depth, least=.1, most=.8):
    """How far a round's near side sits into a stem (as a share of the stem x0..edge) for the two to
    part depth units below top, so the notch between them stays open in every weight."""
    lo, hi = least, most
    for _ in range(20):
        k = (lo + hi) / 2
        l = x0 + k * (edge - x0)
        rx, ry = (x1 - l) / 2, (y1 - y0) / 2
        y = (y0 + y1) / 2 + ry * max(0, 1 - ((edge - (l + x1) / 2) / rx) ** 2) ** .5
        lo, hi = (k, hi) if top - y < depth else (lo, k)
    return hi


def bowl(P, x0, x1, y0, y1, stem_side, w=None, R=None, thin=None, turn=None, notch=None):
    """A whole ring leaning on a stem that fills x0..x0+w (stem_side "l") or x1-w..x1 ("r")."""
    w = P.S if w is None else w
    R = P.R if R is None else R
    k = crotch(0, x1 - x0, w, y0, y1, y1 - P.ov, P.notch if notch is None else notch)
    if stem_side == "l":
        outer, hole = P.ring(x0 + k * w, x1, y0, y1, w - k * w + 2, R, thin, turn, join="l")
    else:
        outer, hole = P.ring(x0, x1 - k * w, y0, y1, R, w - k * w + 2, thin, turn, join="r")
    return outer.shape - hole.shape


def arch(P, x0, x1, top, w=None, depth=.5, base=None, thin=None, turn=None, notch=None, land=0):
    """The shoulder of n: springs fine from the stem at x0, comes over steady outside and turned
    inside, and lands on the stem whose right edge is x1. base is where its legs stop; land keeps the
    last of the curve above the foot. notch is how far below the top it parts from the stem."""
    w = P.S if w is None else w
    y1 = top + P.ov
    y0 = y1 - 2 * depth * top
    k = crotch(x0, x1, x0 + w, y0, y1, top, P.notch if notch is None else notch)
    outer, hole = P.ring(x0 + k * w, x1, y0, y1, (1 - k) * w, w, P.H if thin is None else thin, turn, join="l")
    r, t, l = outer.node(90), outer.node(180), outer.node(270)
    hr, ht, hl = hole.node(90), hole.node(180), hole.node(270)
    r, hr = (n if n.y >= land else n.but(y=land, ho=n.ho - land + n.y) for n in (r, hr))
    low = min(r.y, hr.y) - 20 if base is None else base
    return path(
        corner(x1 - w, low), corner(x1, low), at(x1, r.y, 90, ho=r.ho), t, at(l.x, l.y, 270, hi=l.hi),
        corner(l.x, l.y - 12), corner(x0 + w, l.y - 12), at(x0 + w, hl.y, 90, ho=hl.hi),
        at(ht.x, ht.y, 0, hi=ht.ho, ho=ht.hi), at(x1 - w, hr.y, 270, hi=hr.ho))


def dot(P, x, y, r=None):
    """A struck dot, tilted like a note head."""
    r = P.dot if r is None else r
    lean = 24 if P.drops else 20
    return Oval.mid(0, 0, r * 1.1, r * .87).shape.rotate(lean).move(x, y)


def drop_r(P, k=1.0):
    return k * (.30 * P.R + 13)


def fine_end(P, outer, u, w=None, spread=10, cut=None):
    """Where an oval's edge stops in a drawn-out end: its corner and the corner across the stroke,
    for a stroke travelling anticlockwise."""
    w = P.end if w is None else w
    x, y = outer.point(u)
    ahead = outer.point(u - 1e-4)
    d = bearing(ahead, (x, y))
    nx, ny = polar(d + 90 if cut is None else cut)
    if cut is not None:
        w = w / abs(sin(radians(cut - d)))
    return d, (x, y), (x + nx * w, y + ny * w)


def cut_end(crest, x, y, t, inner_first=False):
    """A level cut in Opus Sans and Opus Mono: the two corners at x where a stroke t thick stops after
    leaving its crest. The angle comes from the arc itself, so the curve never kinks on its way."""
    level = 0 if x > crest[0] else 180
    lean = 1.55 * wrap(bearing(crest, (x, y)) - level)
    d = level + lean
    c = t / cos(radians(lean)) * (-1 if y < crest[1] else 1)
    ends = [(x, y), (x, y + c)]
    if inner_first:
        ends.reverse()
    return [corner(*ends[0], d, None), corner(*ends[1], None, d + 180)]


def back(node):
    """The same node travelled the other way."""
    return Node(node.x, node.y, node.into + 180, node.out + 180, node.s, node.ho, node.hi)


def slab(P, x0, x1, y, head=False):
    """A flat slab of Opus Mono on the baseline or hanging from the top line y."""
    t = P.H * 1.04
    return rect(x0, y - t, x1, y) if head else rect(x0, y, x1, y + t)


def under(P, x1, foot=None, lean=0.0, top=None):
    """The lower part of a stem whose right edge is x1, down to its foot."""
    top = P.xh * .5 if top is None else top
    ink = stem(P, x1 - P.S, 0, top, foot=feet(P) if foot is None else foot)
    return ink.slant(lean) if lean else ink


def line_x(p, q, y):
    return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])


def tail(P, x, y, end, bottom, w=None):
    """A stem that falls from (x, y) and turns back to the lower left, ending at x = end."""
    w = P.S if w is None else w
    t = P.T * (1.1 if P.drops else 1.0)
    mid = end + (x + w - end) * (.52 if P.drops else .5)
    knee = bottom + (.34 if P.drops else .36) * P.xh
    if P.drops:
        k = drop_r(P)
        return phrase((x + w / 2, y, 270, w), (x + w / 2, knee, 270, w), (mid, bottom + t / 2, 180, t),
                      end=Drop(end + k, bottom + .2 * P.xh, k))
    rise = min(P.LEVEL * P.xh, .26 * (mid - end))
    inner = min(mid + .02 * w, x - .42 * w)
    return path(at(x + w, knee, 270), at(mid, bottom, 180), *cut_end((mid, bottom), end, bottom + rise, t), at(inner, bottom + t, 0),
                at(x, knee + .02 * P.xh, 90), corner(x, y), corner(x + w, y))


def hook(P, edge, y0, reach=None, w=None, turned_=False):
    """The exit of a stem whose left edge is at edge and whose foot is at y0: nodes from its left
    side, under, out to a fine tip and back up its right side."""
    w = P.S if w is None else w
    reach = P.exit if reach is None else reach
    if P.drops and P.italic and not turned_:
        # the spur of the upright, drawn out and lifted: the stem stands on the line and leaves it once
        rise, d, tip = .11 * P.xh, 40, P.tip
        nx, ny = polar(d + 90)
        x1 = edge + w + reach * .92
        return [corner(edge, y0 + 1), corner(edge, y0, None, 0), corner(x1, y0 + rise, d, None),
                corner(x1 + nx * tip, y0 + rise + ny * tip, None, 204), at(edge + w, y0 + .30 * P.xh, 90), corner(edge + w, y0 + .31 * P.xh)]
    if P.drops:
        rise, d, tip = .13 * P.xh, 54, P.end
        nx, ny = polar(d + 90)
        x1 = edge + w + reach
        knee = .27 * P.xh
        return [at(edge, y0 + knee, 270), at(edge + w + reach * .16, y0 - P.ov, 0), corner(x1, y0 + rise, d, None),
                corner(x1 + nx * tip, y0 + rise + ny * tip, None, d + 172),
                at(edge + w + reach * .40, y0 - P.ov + P.T * 1.1, 180), at(edge + w, y0 + knee * 1.02, 90)]
    # Opus Sans and Opus Mono turn once and run out level to a square cut
    t, x1, y = P.H * 1.06, edge + w + reach, y0 - P.ov * .4
    outer, inner = .2 * P.xh + .36 * w, .10 * P.xh + .06 * w
    return [at(edge, y0 + outer, 270), at(edge + min(.70 * (w + reach), 1.25 * outer), y, 0), corner(x1, y, 0, None),
            corner(x1, y + t, None, 180), at(edge + w + min(.62 * reach, 1.25 * inner), y + t, 180),
            at(edge + w, y + t + inner, 90)]


def open_round(P, r, y0, y1, up, low, R=None, thin=None, turn=None, l=0):
    """c and its relations: the steady oval, open on the right. up and low say how each end
    finishes: a Drop, (x, None) for a drawn-out end, or (x, thickness) for a level cut at x."""
    if turn is None and P.italic and P.drops:
        turn = P.turn * .62
    outer, hole = P.ring(l, r, y0, y1, R, R, thin, turn)
    rise = P.LEVEL * (y1 - y0)
    if isinstance(up, Drop):
        nodes = outer.arc(1, 2)
        head = [up.oval.node(270).but(hi=None), up.oval.node(0), up.oval.node(90).but(ho=None)]
    elif up[1] is None:
        u = outer.where(x=up[0], near=.5)
        d, a, b = fine_end(P, outer, u)
        nodes = outer.arc(u, 2)
        nodes[0] = nodes[0].but(into=None)
        head = [corner(*b, d + 188, None)]
    else:
        x, w = up
        nodes = [corner(x, y1 - rise, None, 180 - P.FALL), outer.node(180).but(hi=None), outer.node(270)]
        head = [corner(x, y1 - rise - w, 360 - P.FALL, None)]
    if low[1] is None:
        u = outer.where(x=low[0], near=3.5)
        d, a, b = fine_end(P, outer, u)
        tail = outer.arc(2, u)
        end = [tail[-1].but(out=None), corner(*b, None, d + 168)]
        tail = tail[:-1]
    elif P.drops:
        x, w = low
        u = outer.where(x=x, near=3.5)
        d, a, b = fine_end(P, outer, u, w, cut=90)
        tail = outer.arc(2, u)
        end = [tail[-1].but(out=None), corner(*b, None, d + 180)]
        tail = tail[:-1]
    else:
        x, w = low
        tail = [outer.node(270), outer.node(0).but(ho=None)]
        end = [corner(x, y0 + rise, P.FALL, None), corner(x, y0 + rise + w, None, 180 + P.FALL)]
    nodes[-1] = tail[0].but(hi=nodes[-1].hi)
    nodes += tail[1:] + end
    nodes += [back(hole.node(0)).but(hi=None), back(hole.node(270)), back(hole.node(180)).but(ho=None)]
    return path(*nodes, *head)


def wedge(P, x0, x1, y, t, end, size):
    """A level fine stroke from x0 to x1 (y to y+t) that ends in a spur: down for end -1, up for 1."""
    tip = P.tip * 1.05
    lean = .035 * size
    if end > 0:
        return path(corner(x0, y), corner(x1, y), corner(x1 + lean, y + t + size), corner(x1 + lean - tip, y + t + size, None, 262),
                    at(x1 - size * .92, y + t, 180), corner(x0, y + t))
    return path(corner(x0, y), at(x1 - size * .92, y, 0), corner(x1 + lean - tip, y - size, 278, None),
                corner(x1 + lean, y - size), corner(x1, y + t), corner(x0, y + t))


def slur(p, q, w, sag, tip):
    """A tie from p to q: fine at both ends and w wide in the middle, sagging by sag of its length."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    span = hypot(dx, dy)
    ux, uy = dx / span, dy / span
    a = bearing(p, q)
    mx, my = (p[0] + q[0]) / 2 + uy * sag * -span * -1, (p[1] + q[1]) / 2 - ux * sag * span * -1
    nx, ny = -uy, ux
    spread = 34 if sag > 0 else -34
    return path(corner(p[0] - nx * tip / 2, p[1] - ny * tip / 2, None, a - 30), at(mx - nx * w / 2, my - ny * w / 2, a),
                corner(q[0] - nx * tip / 2, q[1] - ny * tip / 2, a + 14, None),
                corner(q[0] + nx * tip / 2, q[1] + ny * tip / 2, None, a + 188), at(mx + nx * w / 2, my + ny * w / 2, a + 180),
                corner(p[0] + nx * tip / 2, p[1] + ny * tip / 2, a + 164, None))
