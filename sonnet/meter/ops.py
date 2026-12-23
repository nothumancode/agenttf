"""The few places where two straight parts must cross (bars through letters, currency signs,
accents joined to a base) are merged into one outline."""

import pathops

from .path import Path, rect
from .geom import P


def to_skia(paths):
    skia = pathops.Path()
    pen = skia.getPen()
    for c in paths:
        pen.moveTo((c.start.real, c.start.imag))
        for seg in c.segs:
            if len(seg) == 2:
                pen.lineTo((seg[1].real, seg[1].imag))
            else:
                pen.curveTo(*((z.real, z.imag) for z in seg[1:]))
        pen.closePath()
    return skia


def from_skia(skia):
    out, current = [], None
    for verb, pts in skia.segments:
        if verb == "moveTo":
            current = Path(*pts[0])
        elif verb == "lineTo":
            current.line(*pts[0])
        elif verb == "curveTo":
            a, b, c = (P(*p) for p in pts)
            current.curve(a, b, c)
        elif verb == "qCurveTo":
            points = [P(*p) for p in pts]
            for i, control in enumerate(points[:-1]):
                end = points[-1] if i == len(points) - 2 else (control + points[i + 1]) / 2
                start = current.cur
                current.curve(start + (control - start) * 2 / 3, end + (control - end) * 2 / 3, end)
        elif verb in ("closePath", "endPath"):
            current.close()
            if len(current.segs) > 1:
                out.append(current)
    return out


def combine(groups):
    """Union of several shapes, each a list of contours whose holes are given by nesting."""
    skia = [to_skia(oriented_group(g)) for g in groups]
    result = skia[0]
    for other in skia[1:]:
        result = pathops.op(result, other, pathops.PathOp.UNION)
    result = pathops.op(result, pathops.Path(), pathops.PathOp.UNION)
    return from_skia(result)


def clip(paths, x0=-4000, y0=-4000, x1=4000, y1=4000):
    """Keep only the ink inside a rectangle."""
    result = pathops.op(
        to_skia(oriented_group(paths)), to_skia([rect(x0, y0, x1, y1)]), pathops.PathOp.INTERSECTION
    )
    return from_skia(result)


def subtract(paths, holes):
    result = pathops.op(to_skia(oriented_group(paths)), to_skia(oriented_group(holes)), pathops.PathOp.DIFFERENCE)
    return from_skia(result)


def oriented_group(paths):
    from .path import oriented

    return oriented([p for p in paths])
