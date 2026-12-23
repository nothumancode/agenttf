"""Points are complex numbers. A contour is a start point and a list of line or cubic segments."""

from math import atan2, cos, pi, radians, sin, sqrt, tan


def P(x, y):
    return complex(x, y)


def lerp(a, b, t):
    return a + (b - a) * t


def cross(a, b):
    return a.real * b.imag - a.imag * b.real


def dot(a, b):
    return a.real * b.real + a.imag * b.imag


def unit(z):
    n = abs(z)
    return z / n if n > 1e-9 else 0j


def polar(deg, r=1.0):
    return complex(cos(radians(deg)), sin(radians(deg))) * r


def intersect(p, d, q, e):
    """Where the line through p with direction d meets the line through q with direction e."""
    den = cross(d, e)
    if abs(den) < 1e-9:
        raise ValueError(f"parallel lines {p} {d} {q} {e}")
    return p + d * (cross(q - p, e) / den)


def point_at(seg, t):
    if len(seg) == 2:
        return lerp(seg[0], seg[1], t)
    a, b, c, d = seg
    m = 1 - t
    return m * m * m * a + 3 * m * m * t * b + 3 * m * t * t * c + t * t * t * d


def split(seg, t):
    if len(seg) == 2:
        m = lerp(seg[0], seg[1], t)
        return (seg[0], m), (m, seg[1])
    a, b, c, d = seg
    ab, bc, cd = lerp(a, b, t), lerp(b, c, t), lerp(c, d, t)
    abc, bcd = lerp(ab, bc, t), lerp(bc, cd, t)
    m = lerp(abc, bcd, t)
    return (a, ab, abc, m), (m, bcd, cd, d)


def roots(a, b, c):
    """Real roots of a*t^2 + b*t + c strictly inside (0, 1)."""
    if abs(a) < 1e-9:
        found = [] if abs(b) < 1e-9 else [-c / b]
    else:
        disc = b * b - 4 * a * c
        found = [] if disc < 0 else [(-b - sqrt(disc)) / (2 * a), (-b + sqrt(disc)) / (2 * a)]
    return [t for t in found if 0.02 < t < 0.98]


def extrema(seg):
    """Parameters where a cubic is horizontal or vertical."""
    if len(seg) == 2:
        return []
    a, b, c, d = seg
    out = []
    for part in (lambda z: z.real, lambda z: z.imag):
        p0, p1, p2, p3 = part(a), part(b), part(c), part(d)
        qa = -p0 + 3 * p1 - 3 * p2 + p3
        qb = 2 * (p0 - 2 * p1 + p2)
        qc = p1 - p0
        for t in roots(qa, qb, qc):
            value = part(point_at(seg, t))
            if min(abs(value - p0), abs(value - p3)) > 1.0:
                out.append(t)
    return sorted(out)


def at_extrema(seg):
    """Split a cubic so that every horizontal or vertical extreme is an on-curve point."""
    cuts, pieces, done = extrema(seg), [], 0.0
    rest = seg
    for t in cuts:
        local = (t - done) / (1 - done)
        if not 0.02 < local < 0.98:
            continue
        first, rest = split(rest, local)
        pieces.append(first)
        done = t
    pieces.append(rest)
    return pieces


def flatten(seg, steps=16):
    if len(seg) == 2:
        return [seg[0], seg[1]]
    return [point_at(seg, i / steps) for i in range(steps + 1)]


def tangent_in(seg):
    """Unit direction of travel leaving the start of a segment."""
    for p in seg[1:]:
        if abs(p - seg[0]) > 1e-6:
            return unit(p - seg[0])
    return 0j


def tangent_out(seg):
    """Unit direction of travel arriving at the end of a segment."""
    for p in reversed(seg[:-1]):
        if abs(seg[-1] - p) > 1e-6:
            return unit(seg[-1] - p)
    return 0j


def turn(a, b):
    """Signed angle in degrees from direction a to direction b."""
    return atan2(cross(a, b), dot(a, b)) * 180 / pi


def shear(angle):
    return tan(radians(angle))
