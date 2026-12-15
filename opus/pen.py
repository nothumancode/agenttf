"""The Opus pen: skeleton strokes expanded by a broad elliptical nib, then joined.

Every glyph is drawn as centre lines (cubic Bezier skeletons). A stroke's width
comes from the direction it travels, like a broad nib held at a fixed angle,
with extra pressure on downstrokes. Ends are cut, turned or rounded explicitly.
Offsets are fitted back to cubics, merged with Skia PathOps and checked.
"""

from math import atan2, cos, hypot, pi, radians, sin, sqrt, tan

import pathops
from fontTools.misc.bezierTools import splitCubicAtT


AFFINE = None


def set_affine(scale=1.0, shear=0.0, pivot=0.0):
    """Draw everything that follows through x' = scale*x + shear*(y - pivot): the italic."""
    global AFFINE
    AFFINE = None if (scale == 1.0 and shear == 0.0) else (scale, shear, pivot)


def T(z):
    if AFFINE is None:
        return z
    s, k, p = AFFINE
    return complex(s * z.real + k * (z.imag - p), z.imag)


def TA(angle):
    """Transform a direction given in degrees."""
    if AFFINE is None:
        return angle
    s, k, _ = AFFINE
    d = polar(angle)
    v = complex(s * d.real + k * d.imag, d.imag)
    from math import degrees
    return degrees(atan2(v.imag, v.real))


def C(x, y=None):
    if y is None:
        return complex(*x) if isinstance(x, tuple) else complex(x)
    return complex(x, y)


def dot(a, b):
    return a.real * b.real + a.imag * b.imag


def unit(z):
    return z / abs(z)


def polar(deg):
    return complex(cos(radians(deg)), sin(radians(deg)))


class Bez:
    __slots__ = ("p0", "p1", "p2", "p3")

    def __init__(self, p0, p1, p2, p3):
        self.p0, self.p1, self.p2, self.p3 = p0, p1, p2, p3

    def at(self, t):
        m = 1 - t
        return m * m * m * self.p0 + 3 * m * m * t * self.p1 + 3 * m * t * t * self.p2 + t * t * t * self.p3

    def d(self, t):
        m = 1 - t
        v = 3 * (m * m * (self.p1 - self.p0) + 2 * m * t * (self.p2 - self.p1) + t * t * (self.p3 - self.p2))
        if abs(v) < 1e-7:
            v = self.at(min(1, t + 1e-3)) - self.at(max(0, t - 1e-3))
        return v

    def map(self, f):
        return Bez(f(self.p0), f(self.p1), f(self.p2), f(self.p3))

    def length(self, n=24):
        pts = [self.at(i / n) for i in range(n + 1)]
        return sum(abs(b - a) for a, b in zip(pts, pts[1:]))

    def reverse(self):
        return Bez(self.p3, self.p2, self.p1, self.p0)


class Skel:
    """A pen path for centre lines. Angles are degrees of travel direction.
    Points and angles pass through the current AFFINE (the italic slant)."""

    def __init__(self, x, y=None):
        self.segs = []
        self.cur = T(C(x, y))
        self.start = self.cur

    def line(self, x, y=None):
        p = T(C(x, y))
        a = self.cur
        self.segs.append(Bez(a, a + (p - a) / 3, a + 2 * (p - a) / 3, p))
        self.cur = p
        return self

    def curve(self, c1, c2, p):
        self.segs.append(Bez(self.cur, T(C(c1)), T(C(c2)), T(C(p))))
        self.cur = T(C(p))
        return self

    def to(self, x, y, out, into, k=0.55, k2=None):
        """Curve to (x, y) leaving at angle out and arriving travelling at angle into."""
        p0, p1 = self.cur, T(C(x, y))
        d0, d1 = polar(TA(out)), polar(TA(into))
        k2 = k if k2 is None else k2
        det = d0.real * d1.imag - d0.imag * d1.real
        chord = p1 - p0
        s = r = None
        if abs(det) > 1e-6:
            s = (chord.real * d1.imag - chord.imag * d1.real) / det
            r = (d0.real * chord.imag - d0.imag * chord.real) / det
        if s is None or s <= 1e-6 or r <= 1e-6 or s > 4 * abs(chord) or r > 4 * abs(chord):
            s = r = abs(chord) * 0.6
        self.segs.append(Bez(p0, p0 + k * s * d0, p1 - k2 * r * d1, p1))
        self.cur = p1
        return self


class Nib:
    """An elliptical broad nib, long along its angle and thin across it.
    A stroke travelling along the angle is a hairline; across it, the full stem."""

    def __init__(self, stem, hair, angle, press=0.0, slant=0.0):
        self.angle = radians(angle)
        self.press = press
        self.b = hair / 2
        down = -pi / 2 + radians(slant)
        rel = down - self.angle
        half = stem / (1 + press) / 2
        self.a = sqrt(max(half ** 2 - (self.b * cos(rel)) ** 2, 1.0) / sin(rel) ** 2)
        self.rot = complex(cos(self.angle), sin(self.angle))

    def pressure(self, direction):
        return 1 + self.press * max(0.0, -sin(direction))

    def width(self, direction):
        rel = direction - self.angle
        return 2 * sqrt((self.a * sin(rel)) ** 2 + (self.b * cos(rel)) ** 2) * self.pressure(direction)

    def contact(self, direction, side):
        """Offset from the centre line to the edge of the ink, for one side of the stroke."""
        normal = side * 1j * complex(cos(direction), sin(direction))
        local = normal / self.rot
        nx, ny = local.real, local.imag
        den = sqrt((self.a * nx) ** 2 + (self.b * ny) ** 2)
        p = complex(self.a ** 2 * nx, self.b ** 2 * ny) / den
        return p * self.rot * self.pressure(direction)


def _polygon(points):
    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo(pt(points[0]))
    for p in points[1:]:
        pen.lineTo(pt(p))
    pen.closePath()
    return path


def _halfplane(point, angle, keep, big=6000.0):
    u = polar(angle)
    v = 1j * u
    side = 1 if dot(keep - point, v) >= 0 else -1
    a, b = point - u * big, point + u * big
    c, d = b + side * v * big, a + side * v * big
    return _polygon([a, b, c, d])


def _ellipse(center, rx, ry=None, rotate=0.0, k=0.5523):
    ry = rx if ry is None else ry
    rot = polar(rotate)
    c = center

    def f(x, y):
        return c + complex(x, y) * rot

    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo(pt(f(rx, 0)))
    pen.curveTo(pt(f(rx, k * ry)), pt(f(k * rx, ry)), pt(f(0, ry)))
    pen.curveTo(pt(f(-k * rx, ry)), pt(f(-rx, k * ry)), pt(f(-rx, 0)))
    pen.curveTo(pt(f(-rx, -k * ry)), pt(f(-k * rx, -ry)), pt(f(0, -ry)))
    pen.curveTo(pt(f(k * rx, -ry)), pt(f(rx, -k * ry)), pt(f(rx, 0)))
    pen.closePath()
    return path


def affine_path(path):
    if AFFINE is None:
        return path
    s, k, p = AFFINE
    return path.transform(s, 0, k, 1, -k * p, 0)


def halfplane(point, angle, keep, big=6000.0):
    return _halfplane(T(C(point)), TA(angle), T(C(keep)), big)


def polygon(points):
    return _polygon([T(C(p)) for p in points])


def pt(z):
    return (z.real, z.imag)


def ellipse(center, rx, ry=None, rotate=0.0, k=0.5523):
    """An ellipse drawn upright, then slanted with everything else."""
    path = _ellipse(C(center), rx, ry, rotate, k)
    return affine_path(path)


def fit_cubic(f, t0, t1, tol, depth=0):
    """Fit cubics to the point function f on [t0, t1] with fixed end tangents."""
    n = 14
    ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    pts = [f(t) for t in ts]
    h = (t1 - t0) * 1e-3
    q0, q3 = pts[0], pts[-1]
    d0 = f(t0 + h) - q0
    d1 = q3 - f(t1 - h)
    chord = abs(q3 - q0)
    if chord < 1e-6:
        return []
    if abs(d0) < 1e-9 or abs(d1) < 1e-9:
        return [Bez(q0, q0 + (q3 - q0) / 3, q0 + 2 * (q3 - q0) / 3, q3)]
    T0, T1 = unit(d0), unit(d1)
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + abs(b - a))
    us = [a / acc[-1] for a in acc] if acc[-1] > 0 else [i / n for i in range(n + 1)]
    best = None
    for _ in range(4):
        a11 = a12 = a22 = r1 = r2 = 0.0
        for u, p in zip(us, pts):
            m = 1 - u
            b0, b1, b2, b3 = m * m * m, 3 * m * m * u, 3 * m * u * u, u * u * u
            A1, A2 = T0 * b1, -T1 * b2
            r = p - (q0 * (b0 + b1) + q3 * (b2 + b3))
            a11 += dot(A1, A1)
            a12 += dot(A1, A2)
            a22 += dot(A2, A2)
            r1 += dot(A1, r)
            r2 += dot(A2, r)
        det = a11 * a22 - a12 * a12
        alpha = beta = chord / 3
        if abs(det) > 1e-9:
            alpha = (r1 * a22 - r2 * a12) / det
            beta = (a11 * r2 - a12 * r1) / det
        if alpha < chord * 0.02 or beta < chord * 0.02 or alpha > chord * 2 or beta > chord * 2:
            alpha = beta = chord / 3
        bez = Bez(q0, q0 + alpha * T0, q3 - beta * T1, q3)
        new = []
        err = 0.0
        for u, p in zip(us, pts):
            for _ in range(2):
                d = bez.d(u)
                m = 1 - u
                dd = 6 * (m * (bez.p2 - 2 * bez.p1 + bez.p0) + u * (bez.p3 - 2 * bez.p2 + bez.p1))
                diff = bez.at(u) - p
                num = dot(diff, d)
                den = dot(d, d) + dot(diff, dd)
                if abs(den) > 1e-9:
                    u = min(1.0, max(0.0, u - num / den))
            new.append(u)
            err = max(err, abs(bez.at(u) - p))
        us = new
        if best is None or err < best[0]:
            best = (err, bez)
        if err < tol:
            break
    err, bez = best
    if err > tol and depth < 6:
        tm = (t0 + t1) / 2
        return fit_cubic(f, t0, tm, tol, depth + 1) + fit_cubic(f, tm, t1, tol, depth + 1)
    return [bez]


def _intersect(a, b, c, d):
    """Parameters (u, v) where segment ab meets segment cd, or None."""
    r, s = b - a, d - c
    den = r.real * s.imag - r.imag * s.real
    if abs(den) < 1e-12:
        return None
    q = c - a
    u = (q.real * s.imag - q.imag * s.real) / den
    v = (q.real * r.imag - q.imag * r.real) / den
    if 0 <= u <= 1 and 0 <= v <= 1:
        return u, v
    return None


def _kept(funcs, tangents, n=40, window=48):
    """Sample one edge, cut out the swallowtails of tight inner curves.
    Returns a list of (index, t0, t1) pieces to fit, in order."""
    samples = []
    for k, f in enumerate(funcs):
        last = k == len(funcs) - 1
        for i in range(n + (1 if last else 0)):
            t = i / n
            samples.append((k, t, f(t), tangents[k](t)))
    spans = []
    for i in range(len(samples) - 1):
        k, t, p, _ = samples[i]
        k2, t2, _, _ = samples[i + 1]
        spans.append((k, t, 1.0 if k2 != k else t2))
    pts = [s[2] for s in samples]
    back = [dot(pts[i + 1] - pts[i], samples[i][3]) < 0 for i in range(len(pts) - 1)]
    removals = []
    i = 0
    while i < len(back):
        if not back[i]:
            i += 1
            continue
        a = i
        while i < len(back) and back[i]:
            i += 1
        b = i
        found = None
        for x in range(a, max(-1, a - window), -1):
            for y in range(b - 1, min(len(pts) - 1, b + window)):
                if y <= x + 1:
                    continue
                hit = _intersect(pts[x], pts[x + 1], pts[y], pts[y + 1])
                if hit:
                    found = (x, hit[0], y, hit[1])
                    break
            if found:
                break
        if found:
            x, u, y, v = found
            kx, tx0, tx1 = spans[x]
            ky, ty0, ty1 = spans[y]
            removals.append(((kx, tx0 + u * (tx1 - tx0)), (ky, ty0 + v * (ty1 - ty0))))
            i = max(i, y + 1)
    pieces = []
    cur = (0, 0.0)
    for (k1, t1), (k2, t2) in removals:
        if (k1, t1) < cur:
            continue
        for k in range(cur[0], k1 + 1):
            ta = cur[1] if k == cur[0] else 0.0
            tb = t1 if k == k1 else 1.0
            if tb - ta > 1e-6:
                pieces.append((k, ta, tb))
        cur = (k2, t2)
    for k in range(cur[0], len(funcs)):
        ta = cur[1] if k == cur[0] else 0.0
        if 1.0 - ta > 1e-6:
            pieces.append((k, ta, 1.0))
    return pieces


class Stroke:
    """A skeleton expanded by a nib. Caps: None (square to the path), ('cut', angle),
    ('cut', angle, point), 'round'. mod(d0, d1) multiplies the width given the
    distance travelled from the start and remaining to the end."""

    def __init__(self, skel, nib, start=None, end=None, mod=None, width=None, closed=False, ext=None):
        self.segs = list(skel.segs)
        self.nib = nib

        def cap(spec):
            if not isinstance(spec, tuple):
                return spec
            kind, angle, *rest = spec
            return (kind, TA(angle), *[T(C(r)) for r in rest])
        self.start, self.end = cap(start), cap(end)
        self.mod = mod
        self.fixed = width
        self.closed = closed
        self.ext = ext

    def _width(self, direction, d0, d1):
        w = self.fixed(direction, d0, d1) if callable(self.fixed) else (
            self.fixed if self.fixed is not None else self.nib.width(direction))
        if self.mod:
            w *= self.mod(max(0.0, d0), max(0.0, d1))
        return max(w, 1.0)

    def _along(self, from_end, dist, lengths):
        """Skeleton point at a distance from one end (clamped)."""
        order = range(len(self.segs) - 1, -1, -1) if from_end else range(len(self.segs))
        for k in order:
            seg, ln = self.segs[k], lengths[k]
            if dist <= ln or k == (0 if from_end else len(self.segs) - 1):
                t = min(1.0, dist / ln) if ln else 0.0
                return seg.at(1 - t if from_end else t)
            dist -= ln
        return self.segs[0].p0

    def outline(self, tol=0.35):
        segs = self.segs
        lengths = [b.length() for b in segs]
        total = sum(lengths)
        starts = [sum(lengths[:i]) for i in range(len(segs))]
        ext = self.ext
        if ext is None:
            ext = 0 if self.closed else 170
        t_start = unit(segs[0].d(0))
        t_end = unit(segs[-1].d(1))
        w0 = self._width(atan2(t_start.imag, t_start.real), 0, total)
        w1 = self._width(atan2(t_end.imag, t_end.real), total, 0)
        all_segs, meta = [], []
        cut_start = not self.closed and self.start not in (None, "round") and ext
        cut_end = not self.closed and self.end not in (None, "round") and ext
        if cut_start:
            a = segs[0].p0
            b = a - t_start * ext
            all_segs.append(Bez(b, b + (a - b) / 3, b + 2 * (a - b) / 3, a))
            meta.append(("const", w0))
        for b, s0, ln in zip(segs, starts, lengths):
            all_segs.append(b)
            meta.append(("seg", s0, ln))
        if cut_end:
            a = segs[-1].p3
            b = a + t_end * ext
            all_segs.append(Bez(a, a + (b - a) / 3, a + 2 * (b - a) / 3, b))
            meta.append(("const", w1))

        nib_edge = self.fixed is None and self.nib is not None

        def edge(bez, m, sign):
            def f(t):
                d = bez.d(t)
                direction = atan2(d.imag, d.real)
                if m[0] == "const":
                    d0 = 0.0 if m is meta[0] else total
                else:
                    d0 = m[1] + m[2] * t
                if nib_edge:
                    scale = self.mod(max(0.0, d0), max(0.0, total - d0)) if self.mod else 1.0
                    return bez.at(t) + self.nib.contact(direction, sign) * scale
                w = m[1] if m[0] == "const" else self._width(direction, d0, total - d0)
                return bez.at(t) + sign * 1j * unit(d) * w / 2
            return f

        tangents = [lambda t, b=b: unit(b.d(t)) for b in all_segs]
        sides = []
        for sign in (1, -1):
            funcs = [edge(b, m, sign) for b, m in zip(all_segs, meta)]
            curves = []
            for k, ta, tb in _kept(funcs, tangents):
                curves.append(fit_cubic(funcs[k], ta, tb, tol))
            sides.append(curves)

        def emit(pen, pieces, first):
            for piece in pieces:
                for b in piece:
                    if first:
                        pen.moveTo(pt(b.p0))
                        first = False
                    elif abs(b.p0 - emit.cur) > 0.05:
                        pen.lineTo(pt(b.p0))
                    pen.curveTo(pt(b.p1), pt(b.p2), pt(b.p3))
                    emit.cur = b.p3
            return first

        emit.cur = None
        left, right = sides
        right_rev = [[b.reverse() for b in reversed(piece)] for piece in reversed(right)]
        path = pathops.Path()
        pen = path.getPen()
        if self.closed:
            emit(pen, left, True)
            pen.closePath()
            emit(pen, right_rev, True)
            pen.closePath()
            path.simplify(fix_winding=True)
            return path
        emit(pen, left, True)
        emit(pen, right_rev, False)
        pen.closePath()
        path.simplify(fix_winding=True)
        for which, cap in (("start", self.start), ("end", self.end)):
            if cap is None:
                continue
            at_end = which == "end"
            point = segs[-1].p3 if at_end else segs[0].p0
            out = t_end if at_end else -t_start
            w = w1 if at_end else w0
            if cap == "round":
                path = pathops.op(path, _ellipse(point, w / 2), pathops.PathOp.UNION)
                continue
            kind, angle, *rest = cap
            through = rest[0] if rest else point
            line = polar(angle)
            sine = abs(line.real * out.imag - line.imag * out.real)
            back = abs(through - point) + (w / 2 + 6) * abs(dot(line, out)) / max(sine, 0.2) + 8
            keep = self._along(at_end, back + w, lengths)
            side = 1j * out
            span = w * 0.8 + 40
            region = _polygon([point - out * back + side * span, point + out * (ext + w) + side * span,
                               point + out * (ext + w) - side * span, point - out * back - side * span])
            wrong = pathops.op(region, _halfplane(through, angle, keep), pathops.PathOp.DIFFERENCE)
            path = pathops.op(path, wrong, pathops.PathOp.DIFFERENCE)
        return path


def union(parts):
    out = pathops.Path()
    for part in parts:
        if isinstance(part, Stroke):
            part = part.outline()
        out = pathops.op(out, part, pathops.PathOp.UNION)
    return out


def clean(path, minimum=400.0):
    """Drop slivers that unions leave where outlines only graze each other."""
    out = pathops.Path()
    pen = out.getPen()
    for contour in path.contours:
        if abs(contour.area) >= minimum:
            contour.draw(pen)
    out.simplify(fix_winding=True, keep_starting_points=False)
    return out


def cut(path, point, angle, keep):
    """Keep the side of a line (through point at angle) that holds keep."""
    return pathops.op(path, halfplane(point, angle, keep), pathops.PathOp.INTERSECTION)


def minus(a, b):
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE)


def clip_box(path, x0, y0, x1, y1):
    return pathops.op(path, polygon([C(x0, y0), C(x1, y0), C(x1, y1), C(x0, y1)]), pathops.PathOp.INTERSECTION)


def shape(d):
    """Path from a tiny SVG-like list: [(x, y), ('c', c1, c2, p), ...]."""
    def f(p):
        return pt(T(C(p)))

    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo(f(d[0]))
    for item in d[1:]:
        if item[0] == "c":
            pen.curveTo(f(item[1]), f(item[2]), f(item[3]))
        else:
            pen.lineTo(f(item))
    pen.closePath()
    return path


def shear(path, slope, pivot=0.0):
    return path.transform(1, 0, slope, 1, -slope * pivot, 0)


class ExtremaPen:
    """Split cubic segments at horizontal and vertical extrema before quadratic conversion."""

    def __init__(self, out):
        self.out = out
        self.cur = None

    def moveTo(self, p):
        self.cur = p
        self.out.moveTo(p)

    def lineTo(self, p):
        self.cur = p
        self.out.lineTo(p)

    def curveTo(self, *pts):
        if len(pts) != 3:
            raise ValueError("expected a cubic")
        p0 = self.cur
        p1, p2, p3 = pts
        ts = set()
        for i in (0, 1):
            a = -p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]
            b = 2 * (p0[i] - 2 * p1[i] + p2[i])
            c = p1[i] - p0[i]
            if abs(a) < 1e-12:
                if abs(b) > 1e-12:
                    ts.add(-c / b)
            else:
                disc = b * b - 4 * a * c
                if disc >= 0:
                    r = sqrt(disc)
                    ts.update(((-b + r) / (2 * a), (-b - r) / (2 * a)))
        ts = sorted(t for t in ts if 0.03 < t < 0.97)
        pieces = splitCubicAtT(p0, p1, p2, p3, *ts) if ts else [(p0, p1, p2, p3)]
        for piece in pieces:
            self.out.curveTo(piece[1], piece[2], piece[3])
        self.cur = p3

    def qCurveTo(self, *pts):
        self.cur = pts[-1]
        self.out.qCurveTo(*pts)

    def closePath(self):
        self.out.closePath()

    def endPath(self):
        self.out.endPath()
