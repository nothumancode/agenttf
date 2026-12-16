"""Shapes and strokes. A stroke is a skeleton swept by a width that depends on its
direction and on how far it is from either end; its sides are fitted, not flattened."""

import itertools
from cmath import phase
from math import cos, degrees, radians, sin

import pathops
from pathops import Path, PathOp

from .geom import (
    EPS,
    C,
    cross,
    cubic,
    direction,
    dot,
    fit,
    hobby,
    length,
    point,
    quarter,
    split,
    tangent,
    unit,
)

BIG = 4000.0


def path_of(contours):
    """Contours of complex segments as a filled path."""
    out = Path()
    for contour in contours:
        if not contour:
            continue
        start = contour[0][0]
        out.moveTo(start.real, start.imag)
        for seg in contour:
            if len(seg) == 2:
                out.lineTo(seg[1].real, seg[1].imag)
            else:
                _, b, c, d = cubic(seg)
                out.cubicTo(b.real, b.imag, c.real, c.imag, d.real, d.imag)
        out.close()
    return out


def contours_of(path):
    """A path as contours of complex segments (lines and cubics), without zero-length pieces."""
    out, cur, last, start = [], [], None, None
    for verb, pts in path.segments:
        pts = [complex(*p) for p in pts]
        if verb == "moveTo":
            cur, last, start = [], pts[0], pts[0]
        elif verb == "lineTo":
            if abs(pts[0] - last) > 0.01:
                cur.append((last, pts[0]))
                last = pts[0]
        elif verb == "curveTo":
            cur.append((last, *pts))
            last = pts[-1]
        elif verb == "qCurveTo":
            for q, p in _quads(last, pts):
                cur.append(cubic((last, q, p)))
                last = p
        elif verb in ("closePath", "endPath"):
            if cur and abs(last - start) > 0.01:
                cur.append((last, start))
            if len(cur) > 1:
                out.append(cur)
            cur = []
    return out


def _quads(start, pts):
    offs, end = pts[:-1], pts[-1]
    for i, q in enumerate(offs):
        yield q, (q + offs[i + 1]) / 2 if i + 1 < len(offs) else end


def union(parts):
    """Join shapes one by one: Skia's OpBuilder would flatten a part that already has a hole."""
    out = None
    for p in parts:
        if p is None:
            continue
        if out is None:
            out = Path()
            out.addPath(p)
            out.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
        else:
            out = pathops.op(out, p, PathOp.UNION, fix_winding=True, keep_starting_points=False, clockwise=True)
    return out if out is not None else Path()


def minus(a, b):
    return pathops.op(a, b, PathOp.DIFFERENCE, fix_winding=True, keep_starting_points=False, clockwise=True)


def both(a, b):
    return pathops.op(a, b, PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False, clockwise=True)


def poly(points):
    out = Path()
    first = points[0]
    out.moveTo(first.real, first.imag)
    for p in points[1:]:
        out.lineTo(p.real, p.imag)
    out.close()
    return out


def shape(nodes):
    """A closed outline from points and ('c', handle, handle, point) curves."""
    out = Path()
    first = nodes[0]
    out.moveTo(first.real, first.imag)
    for node in nodes[1:]:
        if isinstance(node, tuple):
            _, b, c, d = node
            out.cubicTo(b.real, b.imag, c.real, c.imag, d.real, d.imag)
        else:
            out.lineTo(node.real, node.imag)
    out.close()
    return out


def rect(x0, y0, x1, y1):
    return poly([C(x0, y0), C(x1, y0), C(x1, y1), C(x0, y1)])


def halfplane(p, deg, keep):
    """Everything on the side of the line through p (running at `deg`) that holds `keep`."""
    a = direction(deg)
    n = a * 1j
    if dot(keep - p, n) < 0:
        n = -n
    return poly([p - a * BIG, p + a * BIG, p + a * BIG + n * BIG, p - a * BIG + n * BIG])


def oval(cx, cy, rx, ry, k=0.5523, turn=0.0):
    """A superellipse; k above 0.5523 squares it."""
    pts = [
        C(rx, 0),
        ("c", C(rx, ry * k), C(rx * k, ry), C(0, ry)),
        ("c", C(-rx * k, ry), C(-rx, ry * k), C(-rx, 0)),
        ("c", C(-rx, -ry * k), C(-rx * k, -ry), C(0, -ry)),
        ("c", C(rx * k, -ry), C(rx, -ry * k), C(rx, 0)),
    ]
    spin = direction(turn)
    centre = C(cx, cy)

    def place(z):
        return centre + z * spin

    return shape([place(n) if not isinstance(n, tuple) else ("c", *(place(z) for z in n[1:])) for n in pts])


class Sk:
    """A skeleton: a smooth run of lines and curves, drawn with directions in degrees."""

    def __init__(self, x, y, d=None):
        self.at = C(x, y)
        self.dir = direction(d) if d is not None else None
        self.segs = []

    def line(self, x, y):
        p = C(x, y)
        if abs(p - self.at) > EPS:
            self.segs.append((self.at, p))
            self.dir = unit(p - self.at)
            self.at = p
        return self

    def to(self, x, y, d, d0=None, t0=1.0, t1=1.0, k=None):
        """Curve to (x, y) arriving at angle d. With k, a quarter turn of that squareness."""
        p, d1 = C(x, y), direction(d)
        start = direction(d0) if d0 is not None else self.dir
        seg = quarter(self.at, start, p, d1, k) if k else hobby(self.at, start, p, d1, t0, t1)
        self.segs.append(seg)
        self.at, self.dir = p, d1
        return self

    def ahead(self, dist):
        return self.line(self.at.real + self.dir.real * dist, self.at.imag + self.dir.imag * dist)


def sheared(segs, shear, pivot):
    if not shear:
        return segs
    return [tuple(C(z.real + shear * (z.imag - pivot), z.imag) for z in seg) for seg in segs]


class Stroke:
    """Sweep `width(direction, from_start, to_end)` along a skeleton.
    Ends are square unless `start`/`end` give the angle of a cut through the end point."""

    def __init__(self, sk, width, start=None, end=None, closed=False, shear=0.0, pivot=0.0, tol=0.35):
        segs = sk.segs if isinstance(sk, Sk) else list(sk)
        self.segs = sheared(segs, shear, pivot)
        self.width, self.start, self.end, self.closed, self.tol = width, start, end, closed, tol
        self.shear = shear

    def _cut_angle(self, deg):
        if not self.shear:
            return deg
        d = direction(deg)
        return degrees(phase(C(d.real + self.shear * d.imag, d.imag)))

    def outline(self):
        segs = self.segs
        lens = [length(s) for s in segs]
        total = sum(lens)
        run = []
        cutters = []
        if self.start is not None:
            a = segs[0][0]
            t = tangent(segs[0], 0)
            ext, cutter = self._cut(
                a, -t, self._tip(self.start, -t, self._turn(False), False), self._full(t, 0, total)
            )
            run.append(((a - t * ext, a), -ext, True))
            cutters.append(cutter)
        acc = 0.0
        for seg, ln in zip(segs, lens):
            run.append((seg, acc, False))
            acc += ln
        if self.end is not None:
            b = segs[-1][-1]
            t = tangent(segs[-1], 1)
            ext, cutter = self._cut(b, t, self._tip(self.end, t, self._turn(True), True), self._full(t, total, 0))
            run.append(((b, b + t * ext), total, True))
            cutters.append(cutter)
        pieces = []
        left, right = [], []
        for seg, s0, fixed in run:
            if fixed:
                d = tangent(seg, 0)
                at0, at1 = (0.0, total) if s0 < 0 else (total, 0.0)
                nl = d * 1j * self._half(d, at0, at1, 1)
                nr = d * 1j * self._half(d, at0, at1, -1)
                ls, rs = [(seg[0] + nl, seg[1] + nl)], [(seg[0] - nr, seg[1] - nr)]
            else:
                ls, rs = self._side(seg, s0, total, 1), self._side(seg, s0, total, -1)
            if not ls or not rs:
                continue
            left += ls
            right += rs
            if not self.closed:
                back = [tuple(reversed(x)) for x in reversed(rs)]
                piece = path_of([ls + [(ls[-1][-1], back[0][0])] + back + [(back[-1][-1], ls[0][0])]])
                piece.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
                pieces.append(piece)
        if self.closed:
            left, right = _bridge(left), _bridge(right)
            outer, inner = (left, right) if abs(_area(left)) > abs(_area(right)) else (right, left)
            ink = minus(path_of([outer]), path_of([inner]))
        elif (
            (self.start is None or isinstance(self.start, tuple))
            and self.end is not None
            and len(segs) > 1
            and all(dot(tangent(a, 1), tangent(b, 0)) > 0.9999 for a, b in itertools.pairwise(segs))
        ):
            left, right = _bridge(left), _bridge(right)
            back = [tuple(reversed(s)) for s in reversed(right)]
            ink = path_of([left + [(left[-1][-1], back[0][0])] + back])
            ink.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
        else:
            ink = union(pieces)
        for cutter in cutters:
            ink = minus(ink, cutter)
        return ink

    def _half(self, d, s0, s1, side):
        w = self.width(d, s0, s1)
        if isinstance(w, tuple):
            w = w[0] if side > 0 else w[1]
        return w / 2

    def _full(self, d, s0, s1):
        w = self.width(d, s0, s1)
        return max(w) if isinstance(w, tuple) else w

    def _turn(self, at_end):
        """+1 where the skeleton bends left near that end, -1 where it bends right."""
        seg = self.segs[-1] if at_end else self.segs[0]
        bend = cross(tangent(seg, 0.0), tangent(seg, 1.0))
        if abs(bend) < 1e-3 and len(self.segs) > 1:
            other = self.segs[-2] if at_end else self.segs[1]
            bend = cross(tangent(other, 0.0), tangent(other, 1.0))
        return 1 if bend >= 0 else -1

    def _tip(self, spec, out, turn, at_end):
        """('tip', deg): a cut skewed from square so the outside of the curve runs on to a point."""
        if not isinstance(spec, tuple):
            return self._cut_angle(spec)
        travel = out if at_end else -out
        outer = travel * (-1j if turn > 0 else 1j)
        skew = radians(spec[1])
        return degrees(phase(outer * cos(skew) + out * sin(skew)))

    def _cut(self, p, out, deg, w):
        """How far to run a stroke past its end point p, and the block that trims it back
        along a line at `deg` (already leaned). Only this end is touched."""
        a = direction(deg)
        across = abs(cross(out, a))
        if across < 0.34:
            raise ValueError(f"cut at {deg} runs along its stroke")
        ext = w / 2 * abs(dot(out, a)) / across + 6
        n = a * 1j
        if dot(out, n) < 0:
            n = -n
        half, far = w / 2 / across + 6, ext + w / 2 + 8
        return ext, poly([p - a * half, p + a * half, p + a * half + n * far, p - a * half + n * far])

    def _side(self, seg, s0, total, side, depth=0):
        ln = length(seg)
        if ln < EPS:
            return []
        n = 13

        def at(t, s):
            d = tangent(seg, t)
            return point(seg, t) + side * d * 1j * self._half(d, s, total - s, side)

        pts, s, last = [], s0, seg[0]
        for i in range(n):
            t = i / (n - 1)
            p = point(seg, t)
            s += abs(p - last)
            last = p
            pts.append(at(t, s))
        ln / (s - s0) if s - s0 > EPS else 1.0
        h = 0.004
        t_start = unit(at(h, s0 + ln * h) - at(0.0, s0))
        t_end = unit(at(1.0, s0 + ln) - at(1 - h, s0 + ln * (1 - h)))
        if len(seg) == 2:
            w0 = self._half(tangent(seg, 0), s0, total - s0, side)
            w1 = self._half(tangent(seg, 1), s0 + ln, total - s0 - ln, side)
            wm = self._half(tangent(seg, 0.5), s0 + ln / 2, total - s0 - ln / 2, side)
            if abs(w0 - w1) < 0.02 and abs(wm - w0) < 0.02:
                return [(pts[0], pts[-1])]
        if not abs(t_start) or not abs(t_end):
            return [(pts[0], pts[-1])]
        curve, err = fit(pts, t_start, t_end)
        if err > self.tol and depth < 5:
            a, b = split(seg, 0.5)
            return self._side(a, s0, total, side, depth + 1) + self._side(b, s0 + length(a), total, side, depth + 1)
        return [curve]


def _bridge(side):
    """Close the small gaps left where two skeleton segments meet at a slight angle."""
    out = []
    for seg in side:
        if out and abs(out[-1][-1] - seg[0]) > 0.02:
            out.append((out[-1][-1], seg[0]))
        out.append(seg)
    return out


def _area(contour):
    total = 0.0
    for seg in contour:
        last = seg[0]
        for i in range(1, 9):
            p = point(seg, i / 8)
            total += cross(last, p)
            last = p
    return total / 2
