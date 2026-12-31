"""Prepare compatible quadratics for the five-letter specimen from the four Bold TTFs.

Run with the font project's dependencies after changing the drawings. Keep this
small table in the site tree so the regular gallery build needs only Python.
"""

import json
from fractions import Fraction
from pathlib import Path

from fontTools.misc.bezierTools import splitQuadraticAtT
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

SITE = Path(__file__).resolve().parent
FAMILIES = ("Blood", "Blood Mono", "Blood Sans", "Blood Serif")


def contours(font, char):
    pen = RecordingPen()
    font.getGlyphSet()[char].draw(pen)
    paths = []
    for op, points in pen.value:
        if op == "moveTo":
            paths.append([points])
        elif op != "closePath":
            paths[-1].append(points)
    # Mark the same corners in all four cuts. In the three unbracketed
    # designs the short curves at the ends of a stem start at zero length.
    outer = paths[0]
    if char in "BD" and len(outer[2]) == 1:
        outer[1:1] = [outer[0], outer[0]]
    if char == "L" and len(outer) == 6:
        foot, left, right, knee, toe, tip = outer
        paths[0] = [foot] * 3 + [left] * 3 + [right] * 3 + [knee] + [toe] * 3 + [tip]
    return paths


def segments(start, points):
    """One group per side or arc between corresponding corners."""
    if len(points) == 1:
        end = points[0]
        mid = tuple((a + b) / 2 for a, b in zip(start, end, strict=True))
        return [(start, mid, end)]
    result = []
    for control, end in decomposeQuadraticSegment(points):
        result.append((start, control, end))
        start = end
    return result


def match(paths):
    # Split each master's Béziers at the union of the original knots.
    # Subdivision keeps the actual curves, including the point inside each O.
    output = [list(path[0][0]) for path in paths]
    for group in zip(*(path[1:] for path in paths), strict=True):
        arcs = [segments(row[-2:], points) for row, points in zip(output, group, strict=True)]
        knots = sorted({Fraction(i, len(arc)) for arc in arcs for i in range(1, len(arc))})
        for row, arc in zip(output, arcs, strict=True):
            for i, curve in enumerate(arc):
                local = [float(t - i) for k in knots if i < (t := k * len(arc)) < i + 1]
                for _, control, end in splitQuadraticAtT(*curve, *local):
                    row.extend((*control, *end))
    return [[round(n) if n == round(n) else round(n, 3) for n in row] for row in output]


def masters():
    drawings = {}
    for family in FAMILIES:
        name = family.replace(" ", "") + "-Bold.ttf"
        with TTFont(SITE.parent / "dist" / "blood" / name) as font:
            assert font["head"].unitsPerEm == 1000
            drawings[family] = {char: contours(font, char) for char in "BLOD"}
    result = {family: {c: [] for c in "BLOD"} for family in drawings}
    for char in "BLOD":
        for group in zip(*(row[char] for row in drawings.values()), strict=True):
            for row, coords in zip(result.values(), match(group), strict=True):
                row[char].append(coords)
    return result


if __name__ == "__main__":
    print(json.dumps(masters(), separators=(",", ":")))
