"""Closed Bézier contours in 1000-em, y-up coordinates. Operations return new paths."""

from math import hypot

from pathops import Path, PathOp, op


def path(first, *nodes):
    p = Path()
    p.moveTo(*first)
    for node in nodes:
        if len(node) == 2:
            p.lineTo(*node)
        elif len(node) == 4:
            p.quadTo(*node)
        else:
            p.cubicTo(*node)
    p.close()
    return p


def box(l, b, r, t):
    return path((l, b), (l, t), (r, t), (r, b))


def join(*parts):
    result = parts[0]
    for part in parts[1:]:
        result = op(result, part, PathOp.UNION)
    return result


def cut(shape, *holes):
    for hole in holes:
        shape = op(shape, hole, PathOp.DIFFERENCE)
    return shape


def clip(shape, mask):
    return op(shape, mask, PathOp.INTERSECTION)


def move(shape, x=0, y=0):
    return shape.transform(translateX=x, translateY=y)


def flip(shape, w):
    return shape.transform(scaleX=-1, translateX=w)


def turn(shape, w, h):
    return shape.transform(-1, 0, 0, -1, w, h)


def fit(shape, l, b, r, t):
    x0, y0, x1, y1 = shape.bounds
    sx, sy = (r - l) / (x1 - x0), (t - b) / (y1 - y0)
    return shape.transform(sx, 0, 0, sy, l - x0 * sx, b - y0 * sy)


def bar(x, y, u, v, thickness):
    """A stroke square to its direction."""
    k = 0.5 * thickness / hypot(u - x, v - y)
    dx, dy = k * (v - y), k * (x - u)
    return path((x + dx, y + dy), (x - dx, y - dy), (u - dx, v - dy), (u + dx, v + dy))


def diagonal(base, top, width, b, t, end=None):
    """Horizontal terminals. The positions are the centres of the two cuts."""
    f = width / 2
    g = f if end is None else end / 2
    return path((base - f, b), (top - g, t), (top + g, t), (base + f, b))


def oval(l, b, r, t, k=0.553):
    x, y = (l + r) / 2, (b + t) / 2
    a, c = k * (r - l) / 2, k * (t - b) / 2
    return path(
        (x, t),
        (x + a, t, r, y + c, r, y),
        (r, y - c, x + a, b, x, b),
        (x - a, b, l, y - c, l, y),
        (l, y + c, x - a, t, x, t),
    )


def drop(l, b, r, t, point=0.5, pressure=1):
    """A blunt tip, two taut sides and a round bottom.

    At full pressure the sides are almost straight to the broad lower arc.
    Ease the shoulders out in text sizes, keeping the opening large.
    """
    w, h = r - l, t - b
    x = (l + r) / 2
    a = l + w * point
    y = b + h * (0.5 - 0.185 * pressure)
    k = 0.285 - 0.25 * pressure
    slope = h * pressure * 0.44
    return path(
        (a, t),
        (a + k * w, t, r, y + 0.28 * h - slope * 0.23, r, y),
        (r, y - 0.61 * (y - b), x + 0.28 * w, b, x, b),
        (x - 0.28 * w, b, l, y - 0.61 * (y - b), l, y),
        (l, y + 0.28 * h - slope * 0.23, a - k * w, t, a, t),
    )
