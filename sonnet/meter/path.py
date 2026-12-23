"""A contour is drawn point by point, the way a letter is drawn: straight edges, and quarter
curves that leave and arrive along a chosen direction. There are no boolean operations; every
join is part of the outline that makes it."""

from .geom import P, at_extrema, cross, flatten, intersect, lerp, unit

KAPPA = 0.5523


class Path:
    def __init__(self, x, y):
        self.start = self.cur = P(x, y)
        self.segs = []
        self.hole = None

    def line(self, x, y=None):
        end = x if y is None else P(x, y)
        if abs(end - self.cur) > 0.51:
            self.segs.append((self.cur, end))
            self.cur = end
        return self

    def curve(self, c1, c2, end):
        self.segs.append((self.cur, c1, c2, end))
        self.cur = end
        return self

    def vh(self, x, y, k=KAPPA):
        """Quarter curve leaving vertically and arriving horizontally."""
        start, end = self.cur, P(x, y)
        corner = P(start.real, end.imag)
        return self.curve(lerp(start, corner, k), lerp(end, corner, k), end)

    def hv(self, x, y, k=KAPPA):
        """Quarter curve leaving horizontally and arriving vertically."""
        start, end = self.cur, P(x, y)
        corner = P(end.real, start.imag)
        return self.curve(lerp(start, corner, k), lerp(end, corner, k), end)

    def arc(self, end, d0, d1, k=KAPPA):
        """Curve leaving along direction d0 and arriving along direction d1. Falls back to a
        smooth symmetric curve when the two directions cannot meet."""
        start = self.cur
        corner = intersect(start, d0, end, d1)
        return self.curve(lerp(start, corner, k), lerp(end, corner, k), end)

    def sweep(self, end, d0, d1, a=0.4, b=0.4):
        """Curve with handle lengths given as fractions of the chord, along the two directions."""
        start = self.cur
        chord = abs(end - start)
        return self.curve(start + unit(d0) * chord * a, end - unit(d1) * chord * b, end)

    def close(self):
        if abs(self.cur - self.start) > 0.51:
            self.segs.append((self.cur, self.start))
        self.cur = self.start
        self._join_ends()
        return self

    def _join_ends(self):
        """A contour that starts part way along a straight edge would otherwise run down the
        edge and back again; make the two pieces one."""
        if len(self.segs) < 3 or len(self.segs[-1]) != 2 or len(self.segs[0]) != 2:
            return
        last, first = self.segs[-1], self.segs[0]
        u, v = last[1] - last[0], first[1] - first[0]
        if abs(cross(u, v)) < 1e-6 * abs(u) * abs(v):
            self.segs[0] = (last[0], first[1])
            self.segs.pop()
            self.start = self.cur = last[0]

    def points(self, steps=16):
        out = []
        for seg in self.segs:
            out.extend(flatten(seg, steps)[:-1])
        return out

    def area(self):
        pts = self.points()
        return sum(a.real * b.imag - b.real * a.imag for a, b in zip(pts, pts[1:] + pts[:1])) / 2

    def bounds(self):
        pts = self.points()
        xs, ys = [p.real for p in pts], [p.imag for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def mapped(self, fn):
        out = Path(0, 0)
        out.start = fn(self.start)
        out.segs = [tuple(fn(p) for p in seg) for seg in self.segs]
        out.cur = out.start if not out.segs else out.segs[-1][-1]
        out.hole = self.hole
        return out

    def reversed(self):
        out = Path(0, 0)
        out.segs = [tuple(reversed(seg)) for seg in reversed(self.segs)]
        out.start = out.segs[0][0]
        out.cur = out.segs[-1][-1]
        out.hole = self.hole
        return out

    def extremed(self):
        out = self.mapped(lambda p: p)
        out.segs = [piece for seg in out.segs for piece in at_extrema(seg)]
        return out


def rect(x0, y0, x1, y1):
    return Path(x0, y0).line(x0, y1).line(x1, y1).line(x1, y0).close()


def poly(*points):
    path = Path(points[0][0], points[0][1])
    for x, y in points[1:]:
        path.line(x, y)
    return path.close()


def ellipse(cx, cy, rx, ry, k=KAPPA):
    path = Path(cx - rx, cy)
    path.vh(cx, cy + ry, k).hv(cx + rx, cy, k).vh(cx, cy - ry, k).hv(cx - rx, cy, k)
    return path.close()


def inside(point, pts):
    hit, j = False, len(pts) - 1
    for i in range(len(pts)):
        a, b = pts[i], pts[j]
        if (a.imag > point.imag) != (b.imag > point.imag):
            x = a.real + (b.real - a.real) * (point.imag - a.imag) / (b.imag - a.imag)
            if point.real < x:
                hit = not hit
        j = i
    return hit


def oriented(paths):
    """TrueType direction: ink clockwise, counters anticlockwise, decided by nesting depth."""
    polys = [p.points(8) for p in paths]
    out = []
    for i, path in enumerate(paths):
        probe = polys[i][0]
        depth = sum(1 for j, poly_ in enumerate(polys) if j != i and inside(probe, poly_))
        clockwise = path.area() < 0
        want_clockwise = depth % 2 == 0
        item = path if clockwise == want_clockwise else path.reversed()
        item.hole = depth % 2 == 1
        out.append(item)
    return out
