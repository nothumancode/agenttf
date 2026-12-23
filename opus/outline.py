"""Outlines for Opus: closed contours drawn node by node, the way a designer sets them.

A node is a point with the direction the curve travels through it. Between two nodes the curve is
one cubic whose handles run along those directions; their lengths come from the angle turned, so a
quarter turn is a true ellipse quadrant and a tension above 1 squares it. A letter is a few of these
shapes joined or cut with booleans, so it has only the points its form needs. Contours run
anticlockwise around ink, in units of 1/1000 em with y up.
"""

from math import asin, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan

import pathops
from fontTools.pens.recordingPen import RecordingPen

UNION, CUT, KEEP = pathops.PathOp.UNION, pathops.PathOp.DIFFERENCE, pathops.PathOp.INTERSECTION


def polar(deg):
    return cos(radians(deg)), sin(radians(deg))


def bearing(p, q):
    return degrees(atan2(q[1] - p[1], q[0] - p[0]))


def wrap(deg):
    return (deg + 180) % 360 - 180


class Node:
    """x, y, the directions into and out of the point (None on a straight side), the tension of the
    curve that leaves it, and optional fixed handle lengths before and after."""

    __slots__ = ("x", "y", "into", "out", "s", "hi", "ho")

    def __init__(self, x, y, into=None, out=None, s=1.0, hi=None, ho=None):
        self.x, self.y, self.into, self.out, self.s, self.hi, self.ho = x, y, into, out, s, hi, ho

    def turned(self, cx, cy):
        def half(a):
            return None if a is None else a + 180
        return Node(2 * cx - self.x, 2 * cy - self.y, half(self.into), half(self.out), self.s, self.hi, self.ho)

    def but(self, **changes):
        node = Node(self.x, self.y, self.into, self.out, self.s, self.hi, self.ho)
        for key, value in changes.items():
            setattr(node, key, value)
        return node


def at(x, y, d, s=1.0, hi=None, ho=None):
    """A smooth node travelling in direction d."""
    return Node(x, y, d, d, s, hi, ho)


def corner(x, y, into=None, out=None, s=1.0, hi=None, ho=None):
    """A corner. If only one end of a segment has a direction, the other follows an even arc."""
    return Node(x, y, into, out, s, hi, ho)


def turned(nodes, cx, cy):
    """The same nodes turned half a revolution about (cx, cy), in the same order."""
    return [n.turned(cx, cy) for n in nodes]


def handles(p0, p1, a0, a1, s=1.0):
    """Handle lengths for the cubic leaving p0 at angle a0 and arriving at p1 at angle a1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    chord = hypot(dx, dy)
    (ax, ay), (bx, by) = polar(a0), polar(a1)
    det = ax * by - ay * bx
    if abs(det) > 1e-6:
        u = (dx * by - dy * bx) / det
        v = (ax * dy - ay * dx) / det
        turn = abs(wrap(a1 - a0))
        if u > 1e-6 and v > 1e-6 and turn < 150 and max(u, v) < 3.2 * chord:
            t = radians(turn)
            ratio = min(0.96, 4 / 3 * tan(t / 4) / tan(t / 2) * s)
            return u * ratio, v * ratio
    base = bearing(p0, p1)
    th, ph = radians(a0 - base), radians(base - a1)
    st, sp, ct, cp = sin(th), sin(ph), cos(th), cos(ph)
    alpha = sqrt(2) * (st - sp / 16) * (sp - st / 16) * (ct - cp)
    c1, c2 = (sqrt(5) - 1) / 2, (3 - sqrt(5)) / 2
    lead, trail = max(1 + c1 * ct + c2 * cp, 0.2), max(1 + c1 * cp + c2 * ct, 0.2)
    first, last = (2 + alpha) / lead / 3, (2 - alpha) / trail / 3
    return min(max(first, 0.05), 1.2) * chord * s, min(max(last, 0.05), 1.2) * chord * s


def draw(pen, nodes):
    """Draw a closed contour through nodes."""
    first = prev = nodes[0]
    pen.moveTo((first.x, first.y))
    for node in [*nodes[1:], first]:
        p0, p1 = (prev.x, prev.y), (node.x, node.y)
        if hypot(p1[0] - p0[0], p1[1] - p0[1]) < 1e-6:
            prev = node
            continue
        a0, a1, base = prev.out, node.into, bearing(p0, p1)
        if a0 is None and a1 is None:
            straight = True
        else:
            a0 = 2 * base - a1 if a0 is None else a0
            a1 = 2 * base - a0 if a1 is None else a1
            straight = abs(wrap(a0 - base)) < 0.3 and abs(wrap(a1 - base)) < 0.3
        if straight:
            if node is not first:
                pen.lineTo(p1)
        else:
            h0, h1 = handles(p0, p1, a0, a1, prev.s)
            h0 = h0 if prev.ho is None else prev.ho
            h1 = h1 if node.hi is None else node.hi
            (ax, ay), (bx, by) = polar(a0), polar(a1)
            pen.curveTo((p0[0] + ax * h0, p0[1] + ay * h0), (p1[0] - bx * h1, p1[1] - by * h1), p1)
        prev = node
    pen.closePath()


class Shape:
    """An outline that joins with |, cuts with - and keeps the overlap with &."""

    __slots__ = ("path",)

    def __init__(self, path=None):
        self.path = pathops.Path() if path is None else path

    def __or__(self, other):
        return Shape(pathops.op(self.path, other.path, UNION, fix_winding=True))

    def __sub__(self, other):
        return Shape(pathops.op(self.path, other.path, CUT, fix_winding=True))

    def __and__(self, other):
        return Shape(pathops.op(self.path, other.path, KEEP, fix_winding=True))

    def __bool__(self):
        return next(iter(self.path), None) is not None

    def _map(self, *matrix):
        return Shape(self.path.transform(*matrix))

    def move(self, dx=0, dy=0):
        return self._map(1, 0, 0, 1, dx, dy)

    def scale(self, sx, sy=None, ox=0, oy=0):
        sy = sx if sy is None else sy
        return self._map(sx, 0, 0, sy, ox - sx * ox, oy - sy * oy)

    def turn(self, cx, cy):
        """Turned half a revolution about (cx, cy)."""
        return self._map(-1, 0, 0, -1, 2 * cx, 2 * cy)

    def mirror(self, cx):
        return self._map(-1, 0, 0, 1, 2 * cx, 0)

    def flip(self, cy):
        return self._map(1, 0, 0, -1, 0, 2 * cy)

    def slant(self, t, pivot=0):
        return self._map(1, 0, t, 1, -t * pivot, 0)

    def rotate(self, deg, cx=0, cy=0):
        c, s = polar(deg)
        return self._map(c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy)

    def tidy(self, least=3.0, speck=150):
        """The same shape without the crumbs booleans leave: a side shorter than least closes up,
        its neighbours meeting in its place, and a contour smaller than speck is dropped."""
        out = pathops.Path()
        pen = out.getPen()
        for sides in contours(self):
            while len(sides) > 2:
                k = min(range(len(sides)), key=lambda i: length(sides[i]))
                if length(sides[k]) >= least:
                    break
                (a, b), after = (sides[k][0], sides[k][-1]), sides[(k + 1) % len(sides)]
                before = sides[k - 1]
                # the longer neighbour keeps its end, so the curve that shows most is not disturbed
                if length(before) >= length(after):
                    dx, dy, near = a[0] - b[0], a[1] - b[1], after
                    near[0] = a
                    if len(near) == 4:
                        near[1] = (near[1][0] + dx, near[1][1] + dy)
                else:
                    dx, dy, near = b[0] - a[0], b[1] - a[1], before
                    near[-1] = b
                    if len(near) == 4:
                        near[2] = (near[2][0] + dx, near[2][1] + dy)
                del sides[k]
            if len(sides) < 2 or abs(area(sides)) < speck:
                continue
            pen.moveTo(sides[0][0])
            for i, side in enumerate(sides):
                if len(side) == 4:
                    pen.curveTo(*side[1:])
                elif i < len(sides) - 1:
                    pen.lineTo(side[1])
            pen.closePath()
        return Shape(out)

    @property
    def bounds(self):
        return self.path.bounds if self else (0, 0, 0, 0)

    @property
    def area(self):
        return abs(self.path.area)

    def span(self, y0, y1):
        """Leftmost and rightmost ink between two heights, or None."""
        part = self & rect(-3000, y0, 5000, y1)
        return (part.bounds[0], part.bounds[2]) if part else None


def contours(shape):
    """The closed contours of a shape, each a list of sides: [p, q] or [p, handle, handle, q]."""
    pen = RecordingPen()
    shape.path.draw(pen)
    out, sides, here = [], [], None
    for op, points in pen.value:
        if op == "moveTo":
            sides, here = [], points[0]
        elif op in ("lineTo", "curveTo"):
            if hypot(points[-1][0] - here[0], points[-1][1] - here[1]) > 1e-6:
                sides.append([here, *points])
            here = points[-1]
        elif op == "closePath":
            if sides:
                first = sides[0][0]
                if hypot(first[0] - here[0], first[1] - here[1]) > 1e-6:
                    sides.append([here, first])
                out.append(sides)
        else:
            raise ValueError(op)
    return out


def spot(side, t):
    """The point at t on a side."""
    points = side
    while len(points) > 1:
        points = [((1 - t) * p[0] + t * q[0], (1 - t) * p[1] + t * q[1]) for p, q in zip(points, points[1:])]
    return points[0]


def length(side):
    if len(side) == 2:
        return hypot(side[1][0] - side[0][0], side[1][1] - side[0][1])
    points = [spot(side, k / 8) for k in range(9)]
    return sum(hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(points, points[1:]))


def area(sides):
    """The signed area a contour encloses, measured on eight chords to a curve."""
    points = [spot(side, k / 8) for side in sides for k in (range(8) if len(side) == 4 else (0,))]
    return sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(points, points[1:] + points[:1])) / 2


def join(*shapes):
    out = Shape()
    for shape in shapes:
        if shape:
            out = out | shape
    return out


def path(*nodes):
    p = pathops.Path()
    draw(p.getPen(), list(nodes))
    p.simplify(fix_winding=True)
    return Shape(p)


def poly(*points):
    return path(*(corner(x, y) for x, y in points))


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


class Oval:
    """An oval that fills the box l, b, r, t. turn leans it inside that box: at 0 it stands upright;
    as it grows, its top moves left and its bottom right, like the hole of an engraved whole note.
    s squares it."""

    def __init__(self, l, b, r, t, turn=0.0, s=1.0):
        self.l, self.b, self.r, self.t, self.turn, self.s = l, b, r, t, turn, s
        self.cx, self.cy, rx, ry = (l + r) / 2, (b + t) / 2, (r - l) / 2, (t - b) / 2
        self.rx, self.ry = rx, ry
        lean = asin(turn)
        wide = min(4 / 3 * tan((pi / 2 + lean) / 4) * cos(lean) * s, 0.98 * (1 + turn))
        near = min(4 / 3 * tan((pi / 2 - lean) / 4) * cos(lean) * s, 0.98 * (1 - turn))
        cx, cy = self.cx, self.cy
        right, top = (r, cy - turn * ry), (cx - turn * rx, t)
        left, bottom = (l, cy + turn * ry), (cx + turn * rx, b)
        self.quads = [
            (right, (r, right[1] + wide * ry), (top[0] + wide * rx, t), top),
            (top, (top[0] - near * rx, t), (l, left[1] + near * ry), left),
            (left, (l, left[1] - wide * ry), (bottom[0] - wide * rx, b), bottom),
            (bottom, (bottom[0] + near * rx, b), (r, right[1] - near * ry), right),
        ]

    @classmethod
    def mid(cls, cx, cy, rx, ry, turn=0.0, s=1.0):
        return cls(cx - rx, cy - ry, cx + rx, cy + ry, turn, s)

    @property
    def shape(self):
        return path(*self.arc(0, 4)[:-1])

    def point(self, u):
        a, b, c, d = self.quads[int(u) % 4]
        t = u - int(u)
        m = 1 - t
        return tuple(m ** 3 * a[i] + 3 * m * m * t * b[i] + 3 * m * t * t * c[i] + t ** 3 * d[i] for i in (0, 1))

    def where(self, x=None, y=None, near=0.0):
        """The parameter (0 right, 1 top, 2 left, 3 bottom) where the oval crosses x or y, on the
        quadrant that holds near."""
        i, target = (0, x) if y is None else (1, y)
        lo, hi = int(near // 1), int(near // 1) + 1
        f0 = self.point(lo + 1e-9)[i] - target
        a, b = lo + 1e-9, hi - 1e-9
        for _ in range(50):
            m = (a + b) / 2
            if (self.point(m)[i] - target) * f0 > 0:
                a = m
            else:
                b = m
        return (a + b) / 2

    def arc(self, u0, u1):
        """Nodes from u0 to u1, anticlockwise if u1 > u0, through every extreme between them."""
        if u1 < u0:
            nodes = self.arc(u1, u0)
            return [n.turned(n.x / 1, n.y / 1).but(x=n.x, y=n.y, hi=n.ho, ho=n.hi) for n in reversed(nodes)]
        stops = [u0] + [k for k in range(int(u0 // 1) + 1, int(-(-u1 // 1))) if u0 + 1e-6 < k < u1 - 1e-6] + [u1]
        nodes = []
        prev_h = None
        for a, b in zip(stops, stops[1:]):
            base = int((a + 1e-9) // 1)
            p = _sub(self.quads[base % 4], a - base, b - base)
            d0, d1 = bearing(p[0], p[1]), bearing(p[2], p[3])
            h0, h1 = hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]), hypot(p[3][0] - p[2][0], p[3][1] - p[2][1])
            if nodes:
                nodes[-1] = nodes[-1].but(out=nodes[-1].into, ho=h0)
            else:
                nodes.append(at(*p[0], d0, ho=h0))
            nodes.append(at(*p[3], d1, hi=h1))
        return nodes

    def node(self, d):
        """The extreme whose anticlockwise direction is d: 90 right, 180 top, 270 left, 0 bottom."""
        k = {90: 0, 180: 1, 270: 2, 0: 3}[d % 360]
        q, before = self.quads[k], self.quads[k - 1]
        return at(*q[0], d, hi=hypot(q[0][0] - before[2][0], q[0][1] - before[2][1]),
                  ho=hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]))


def _sub(cubic, t0, t1):
    """The part of a cubic between t0 and t1."""
    def split(c, t):
        m = 1 - t
        def mix(p, q):
            return (m * p[0] + t * q[0], m * p[1] + t * q[1])
        a, b, c_, d = c
        ab, bc, cd = mix(a, b), mix(b, c_), mix(c_, d)
        abc, bcd = mix(ab, bc), mix(bc, cd)
        mid = mix(abc, bcd)
        return (a, ab, abc, mid), (mid, bcd, cd, d)
    if t1 < 1 - 1e-9:
        cubic = split(cubic, t1)[0]
        t0 = t0 / t1
    if t0 > 1e-9:
        cubic = split(cubic, t0)[1]
    return cubic


def reach(shape, y0, y1, side):
    span = shape.span(y0, y1)
    return span[side] if span else None


class Drop:
    """The struck head of a phrase: an oval that the stroke grows out of."""

    def __init__(self, x, y, r, tall=1.1, turn=-0.24):
        self.oval = Oval.mid(x, y, r, r * tall, turn)


def _edges(points):
    """The two edges of a stroke, as (x, y, direction, tension) rows: right edge, then left."""
    right, left = [], []
    for pt in points:
        x, y, d, w = pt[:4]
        t = pt[4] if len(pt) > 4 else 1.0
        nx, ny = polar(d + 90)
        right.append((x - nx * w / 2, y - ny * w / 2, d, t))
        left.append((x + nx * w / 2, y + ny * w / 2, d, t))
    return right, left


def phrase(*points, start=None, end=None):
    """One stroke, swelling and tapering through (x, y, direction, width[, tension]) points, with
    each edge drawn as its own curve. start and end finish it: None cuts it square, a number cuts it
    at that absolute angle, and a Drop grows a struck head from the last point."""
    right, left = _edges(points)
    last = len(points) - 1

    def finish(row, index, cap, side):
        x, y, d, t = row
        if isinstance(cap, (int, float)):
            lean = max(-3, min(3, 1 / tan(radians(cap - d)) if abs(wrap(cap - d) % 180) > 1e-6 else 0))
            k = side * points[index][3] / 2 * lean
            ux, uy = polar(d)
            x, y = x + ux * k, y + uy * k
        return x, y, d, t

    nodes = []
    for i, row in enumerate(right):
        cap = start if i == 0 else end if i == last else None
        x, y, d, t = finish(row, i, cap, -1)
        smooth = 0 < i < last or isinstance(cap, Drop)
        nodes.append(at(x, y, d, t) if smooth else corner(x, y, None, d, t) if i == 0 else corner(x, y, d, None))
    if isinstance(end, Drop):
        nodes += _drop(points[last][2], points[last], end)
    for i in range(last, -1, -1):
        cap = start if i == 0 else end if i == last else None
        x, y, d, _ = finish(left[i], i, cap, 1)
        t = left[i - 1][3] if i else 1.0
        smooth = 0 < i < last or isinstance(cap, Drop)
        nodes.append(at(x, y, d + 180, t) if smooth else
                     corner(x, y, None, d + 180, t) if i == last else corner(x, y, d + 180, None))
    if isinstance(start, Drop):
        nodes += _drop(points[0][2] + 180, points[0], start)
    return path(*nodes)


def _drop(e, point, drop):
    """The three extremes that carry a stroke travelling at e round its drop and back."""
    dx, dy = drop.oval.cx - point[0], drop.oval.cy - point[1]
    ux, uy = polar(e)
    left = ux * dy - uy * dx > 0
    turns = (90, 180, 270) if left else (-90, 0, 90)
    e = round(e / 90) * 90
    nodes = [drop.oval.node(e + k) for k in turns]
    return [nodes[0].but(hi=None), nodes[1], nodes[2].but(ho=None)]
