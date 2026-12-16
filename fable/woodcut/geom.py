"""Curve geometry for Fable: Bezier segments as tuples of complex points, Hobby splines,
least-squares offset fitting, and the two contour passes that give Fable its voice:
`soften` wears every convex corner of the black round, `incise` drives a knife into
every concave one."""

import itertools
from cmath import phase, rect
from math import cos, radians, sin, sqrt, tan

EPS = 1e-9


def C(x, y=0.0):
    return complex(x, y)


def unit(z):
    n = abs(z)
    return z / n if n > EPS else 0j


def direction(deg):
    return rect(1.0, radians(deg))


def dot(a, b):
    return a.real * b.real + a.imag * b.imag


def cross(a, b):
    return a.real * b.imag - a.imag * b.real


def cubic(seg):
    """Any segment as a cubic."""
    if len(seg) == 4:
        return seg
    if len(seg) == 2:
        a, b = seg
        return (a, a + (b - a) / 3, a + (b - a) * 2 / 3, b)
    a, q, b = seg
    return (a, a + (q - a) * 2 / 3, b + (q - b) * 2 / 3, b)


def point(seg, t):
    if len(seg) == 2:
        return seg[0] + (seg[1] - seg[0]) * t
    a, b, c, d = cubic(seg)
    m = 1 - t
    return m * m * m * a + 3 * m * m * t * b + 3 * m * t * t * c + t * t * t * d


def deriv(seg, t):
    if len(seg) == 2:
        return seg[1] - seg[0]
    a, b, c, d = cubic(seg)
    m = 1 - t
    return 3 * m * m * (b - a) + 6 * m * t * (c - b) + 3 * t * t * (d - c)


def tangent(seg, t):
    """Unit tangent, robust where a handle has zero length."""
    v = deriv(seg, t)
    if abs(v) > 1e-6:
        return unit(v)
    h = 1e-3 if t < 0.5 else -1e-3
    return unit((point(seg, t + h) - point(seg, t)) / h)


def split(seg, t):
    if len(seg) == 2:
        m = seg[0] + (seg[1] - seg[0]) * t
        return (seg[0], m), (m, seg[1])
    a, b, c, d = cubic(seg)
    ab, bc, cd = a + (b - a) * t, b + (c - b) * t, c + (d - c) * t
    abc, bcd = ab + (bc - ab) * t, bc + (cd - bc) * t
    m = abc + (bcd - abc) * t
    return (a, ab, abc, m), (m, bcd, cd, d)


def part(seg, t0, t1):
    if t0 > 0:
        seg = split(seg, t0)[1]
        t1 = (t1 - t0) / (1 - t0) if t0 < 1 else 1
    if t1 < 1:
        seg = split(seg, t1)[0]
    return seg


def length(seg, n=24):
    if len(seg) == 2:
        return abs(seg[1] - seg[0])
    total, last = 0.0, seg[0]
    for i in range(1, n + 1):
        p = point(seg, i / n)
        total += abs(p - last)
        last = p
    return total


def t_at(seg, dist, n=48):
    """Parameter at arc length `dist` from the start."""
    if len(seg) == 2:
        full = abs(seg[1] - seg[0])
        return min(1.0, dist / full) if full > EPS else 1.0
    total, last = 0.0, seg[0]
    for i in range(1, n + 1):
        p = point(seg, i / n)
        step = abs(p - last)
        if total + step >= dist:
            return (i - 1 + (dist - total) / step) / n if step > EPS else i / n
        total += step
        last = p
    return 1.0


def flip(seg):
    return tuple(reversed(seg))


def hobby(p0, d0, p3, d1, t0=1.0, t1=1.0):
    """John Hobby's spline between two points with given unit directions."""
    chord = p3 - p0
    span = abs(chord)
    if span < EPS:
        return (p0, p0, p3, p3)
    theta, phi = phase(d0 / chord), phase(chord / d1)
    st, ct, sf, cf = sin(theta), cos(theta), sin(phi), cos(phi)
    alpha = sqrt(2) * (st - sf / 16) * (sf - st / 16) * (ct - cf)
    c = (3 - sqrt(5)) / 2
    rho = (2 + alpha) / (1 + (1 - c) * ct + c * cf)
    sigma = (2 - alpha) / (1 + (1 - c) * cf + c * ct)
    rho, sigma = min(max(rho, 0.3), 4.0), min(max(sigma, 0.3), 4.0)
    return (p0, p0 + d0 * span * rho / (3 * t0), p3 - d1 * span * sigma / (3 * t1), p3)


def quarter(p0, d0, p3, d1, k=0.5523):
    """A quarter turn between perpendicular directions; k above 0.5523 squares the arc."""
    chord = p3 - p0
    return (p0, p0 + d0 * abs(dot(chord, d0)) * k, p3 - d1 * abs(dot(chord, d1)) * k, p3)


def fit(points, t_start, t_end):
    """Least-squares cubic through sampled points with fixed end directions (after Schneider).
    Returns the cubic and its largest deviation."""
    p0, p3 = points[0], points[-1]
    chord = abs(p3 - p0)
    if chord < EPS:
        return (p0, p0, p3, p3), 0.0
    back = -t_end
    us = [0.0]
    for a, b in itertools.pairwise(points):
        us.append(us[-1] + abs(b - a))
    total = us[-1] or 1.0
    us = [u / total for u in us]
    best = None
    for _ in range(4):
        c00 = c01 = c11 = x0 = x1 = 0.0
        for u, p in zip(us, points):
            m = 1 - u
            b0, b1, b2, b3 = m * m * m, 3 * m * m * u, 3 * m * u * u, u * u * u
            a1, a2 = t_start * b1, back * b2
            c00 += dot(a1, a1)
            c01 += dot(a1, a2)
            c11 += dot(a2, a2)
            rest = p - (p0 * (b0 + b1) + p3 * (b2 + b3))
            x0 += dot(a1, rest)
            x1 += dot(a2, rest)
        det = c00 * c11 - c01 * c01
        if abs(det) > 1e-12:
            h1, h2 = (x0 * c11 - x1 * c01) / det, (c00 * x1 - c01 * x0) / det
        else:
            h1 = h2 = chord / 3
        if h1 < chord * 1e-3 or h2 < chord * 1e-3:
            h1 = h2 = chord / 3
        seg = (p0, p0 + t_start * h1, p3 + back * h2, p3)
        worst, fresh = 0.0, []
        for u, p in zip(us, points):
            q = point(seg, u)
            worst = max(worst, abs(q - p))
            d1 = deriv(seg, u)
            a, b, c, d = seg
            m = 1 - u
            d2 = 6 * m * (c - 2 * b + a) + 6 * u * (d - 2 * c + b)
            den = dot(d1, d1) + dot(q - p, d2)
            fresh.append(min(1.0, max(0.0, u - dot(q - p, d1) / den)) if abs(den) > 1e-9 else u)
        if best is None or worst < best[1]:
            best = (seg, worst)
        fresh[0], fresh[-1] = 0.0, 1.0
        us = fresh
    return best


def extrema(seg):
    """Parameters where a cubic turns in x or y."""
    if len(seg) == 2:
        return []
    a, b, c, d = seg
    out = []
    for f in (lambda z: z.real, lambda z: z.imag):
        p0, p1, p2, p3 = f(a), f(b), f(c), f(d)
        qa, qb, qc = -p0 + 3 * p1 - 3 * p2 + p3, 2 * (p0 - 2 * p1 + p2), p1 - p0
        if abs(qa) < 1e-9:
            if abs(qb) > 1e-9:
                out.append(-qc / qb)
        else:
            disc = qb * qb - 4 * qa * qc
            if disc >= 0:
                r = sqrt(disc)
                out += [(-qb + r) / (2 * qa), (-qb - r) / (2 * qa)]
    return sorted(t for t in out if 0.02 < t < 0.98)


def with_extrema(seg):
    ts = extrema(seg)
    if not ts:
        return [seg]
    out, last = [], 0.0
    for t in ts:
        if t - last < 0.02:
            continue
        out.append(part(seg, last, t))
        last = t
    out.append(part(seg, last, 1.0))
    return out


def hit(origin, ray, seg, n=12):
    """Nearest distance along a ray to a segment, flattening curves."""
    best = None
    steps = 1 if len(seg) == 2 else n
    a = point(seg, 0)
    for i in range(1, steps + 1):
        b = point(seg, i / steps)
        e = b - a
        den = cross(ray, e)
        if abs(den) > 1e-9:
            t = cross(a - origin, e) / den
            u = cross(a - origin, ray) / den
            if t > 1e-6 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best):
                best = t
        a = b
    return best


def _corner(prev, nxt):
    t_in, t_out = tangent(prev, 1.0), tangent(nxt, 0.0)
    return t_in, t_out, phase(t_out / t_in) if abs(t_in) and abs(t_out) else 0.0


def soften(contours, radius, least=18.0, most=None, skip=()):
    """Wear every convex corner of the ink round. Contours run clockwise around ink
    (holes anticlockwise), so a convex corner is a right turn."""
    if radius <= 0:
        return contours
    out = []
    for contour in contours:
        n = len(contour)
        lens = [length(s) for s in contour]
        trims = [[0.0, 0.0] for _ in contour]
        turns = []
        for i in range(n):
            j = (i + 1) % n
            _t_in, _t_out, turn = _corner(contour[i], contour[j])
            convex = -radians(179) < turn < -radians(least)
            if convex and any(abs(contour[i][-1] - p) < 1.5 for p in skip):
                convex = False
            turns.append(turn if convex else None)
            if convex:
                r = radius if most is None or -turn < radians(most) else radius * 0.6
                d = r * tan(-turn / 2)
                trims[i][1] = d
                trims[j][0] = d
        new = []
        for i in range(n):
            a, b = trims[i]
            room = lens[i]
            if a + b > room * 0.96:
                scale = room * 0.96 / (a + b)
                trims[i] = [a * scale, b * scale]
        for i in range(n):
            j = (i + 1) % n
            if turns[i] is not None:
                d = min(trims[i][1], trims[j][0])
                trims[i][1] = trims[j][0] = d
        for i in range(n):
            seg = contour[i]
            a, b = trims[i]
            ta = t_at(seg, a) if a > 0 else 0.0
            tb = t_at(seg, lens[i] - b) if b > 0 else 1.0
            piece = part(seg, ta, tb) if (ta > 0 or tb < 1) else seg
            if abs(piece[-1] - piece[0]) > 0.05:
                new.append(piece)
            j = (i + 1) % n
            if turns[i] is not None and trims[i][1] > 0.3:
                nxt = contour[j]
                tn = t_at(nxt, trims[j][0])
                p1, p2 = point(seg, tb), point(nxt, tn)
                d1, d2 = tangent(seg, tb), tangent(nxt, tn)
                theta = abs(phase(d2 / d1))
                reach = abs(p2 - p1)
                h = reach * (4 / 3) * tan(theta / 4) / (2 * sin(theta / 2)) if theta > 1e-3 else reach / 3
                new.append((p1, p1 + d1 * h, p2 - d2 * h, p2))
        out.append(new)
    return out


def incise(contours, depth, mouth, least=35.0, keep=0.36, floor=0.0, skip=()):
    """Drive the knife into every concave corner of the ink: the vertex moves along the
    bisector into the black, leaving a straight-sided cut."""
    if depth <= 0:
        return contours
    every = [s for c in contours for s in c]
    out = []
    for contour in contours:
        n = len(contour)
        lens = [length(s) for s in contour]
        cuts = {}
        for i in range(n):
            j = (i + 1) % n
            t_in, t_out, turn = _corner(contour[i], contour[j])
            if not radians(least) < turn < radians(178):
                continue
            v = contour[i][-1]
            if any(abs(v - p) < 1.5 for p in skip):
                continue
            into = unit(t_in - t_out)
            if not abs(into):
                continue
            room = min((h for h in (hit(v + into * 0.5, into, s) for s in every) if h is not None), default=None)
            sharp = sin(turn / 2)
            d = depth * (0.55 + 0.45 * sharp)
            if room is not None:
                d = min(d, room * keep)
            if d < max(floor, 2.0):
                continue
            m = mouth * (0.5 + 0.5 * sharp)
            if lens[i] < m * 1.5 or lens[j] < m * 1.5:
                continue
            cuts[i] = (v + into * d, m)
        new = []
        for i in range(n):
            seg = contour[i]
            before = cuts.get((i - 1) % n)
            after = cuts.get(i)
            ta = t_at(seg, before[1]) if before else 0.0
            tb = t_at(seg, lens[i] - after[1]) if after else 1.0
            piece = part(seg, ta, tb) if (ta > 0 or tb < 1) else seg
            new.append(piece)
            if after:
                nxt = contour[(i + 1) % n]
                p2 = point(nxt, t_at(nxt, after[1]))
                new.append((piece[-1], after[0]))
                new.append((after[0], p2))
        out.append(new)
    return out


def tidy(contours, least=0.6):
    """Drop the dust booleans leave behind: segments too short to have a direction."""
    out = []
    for contour in contours:
        kept = []
        for seg in contour:
            if abs(seg[-1] - seg[0]) < least and length(seg, 6) < least * 1.5:
                continue
            kept.append(seg)
        if len(kept) < 2:
            continue
        fixed = []
        for i, seg in enumerate(kept):
            prev_end = kept[i - 1][-1]
            if abs(prev_end - seg[0]) > 1e-6:
                seg = (prev_end,) + tuple(seg[1:])
            fixed.append(seg)
        out.append(fixed)
    return out


def flatten(contours, steps=8):
    """Contours as short straight edges."""
    edges = []
    for contour in contours:
        for seg in contour:
            if len(seg) == 2:
                edges.append((seg[0], seg[1]))
            else:
                last = seg[0]
                for i in range(1, steps + 1):
                    p = point(seg, i / steps)
                    edges.append((last, p))
                    last = p
    return edges
