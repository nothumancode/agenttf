"""U+2500–259F. Terminal graphics occupy a full, unslanted cell, even in italic."""

from collections import defaultdict
from unicodedata import name

from fontTools.ttLib.tables.ttProgram import Program

from .pen import box, clip, diagonal, flip, join, move, path

CELL = 600
TOP, BOTTOM = 980, -270
HEIGHT = TOP - BOTTOM
X, Y = CELL // 2, (TOP + BOTTOM) // 2
SIDES = {"HORIZONTAL": "LR", "VERTICAL": "UD", "LEFT": "L", "RIGHT": "R", "UP": "U", "DOWN": "D"}
KINDS = ("LIGHT", "SINGLE", "HEAVY", "DOUBLE")


def measures(d):
    half = (30, 38, 45, 54)[d.index]
    return {"LIGHT": half, "SINGLE": half, "HEAVY": half + 44, "DOUBLE": min(38, half)}, min(38, half) + 78


def junction(title, sizes, step):
    # Work around the cross, deciding how far to continue each rail when it
    # meets a double line. A double elbow leaves the lane between them open.
    arms = {}
    weight = "LIGHT"
    for clause in title.split(" AND "):
        words = clause.split()
        weight = next((word for word in words if word in KINDS), weight)
        for word in words:
            for side in SIDES.get(word, ""):
                arms[side] = weight
    parts = []
    for a, b, c, e in ("LRDU", "RLDU", "UDLR", "DULR"):
        if a not in arms:
            continue
        half = sizes[arms[a]]
        lanes = (-step, step) if arms[a] == "DOUBLE" else (0,)
        across = [arms[k] for k in (c, e) if k in arms]
        for lane in lanes:
            start = 0
            if "DOUBLE" in across:
                if lane:
                    # The inside rail turns early, the outer rail reaches all the way.
                    if (c if lane < 0 else e) in arms:
                        start = step - half
                    elif b not in arms:
                        start = -step - half
                elif b not in arms:
                    start = step - sizes["DOUBLE"] if len(across) == 2 else -step - sizes["DOUBLE"]
            elif across and b not in arms:
                start = -max(sizes[k] for k in across)
            reach = X if a in "LR" else HEIGHT // 2
            lo, hi = (start, reach) if a in "RU" else (-reach, -start)
            p, q = lane - half, lane + half
            parts.append(box(lo, p, hi, q) if a in "LR" else box(p, lo, q, hi))
    return move(join(*parts), X, Y)


def block(code):
    def rect(a, b, c, e):
        return box(
            round(CELL * a / 8), BOTTOM + round(HEIGHT * b / 8), round(CELL * c / 8), BOTTOM + round(HEIGHT * e / 8)
        )

    if code == 0:
        return rect(0, 4, 8, 8)
    if code <= 8:
        return rect(0, 0, 8, code)
    if code <= 15:
        return rect(0, 0, 16 - code, 8)
    if code == 16:
        return rect(4, 0, 8, 8)
    if code <= 19:
        shade = ((0, 2), (3, 1))
        return join(
            *(rect(2 * i, j, 2 * i + 2, j + 1) for i in range(4) for j in range(8) if shade[j % 2][i % 2] < code - 16)
        )
    if code == 20:
        return rect(0, 7, 8, 8)
    if code == 21:
        return rect(7, 0, 8, 8)
    parts = []
    for part in name(chr(code + 0x2580)).removeprefix("QUADRANT ").split(" AND "):
        x, y = 4 * ("RIGHT" in part), 4 * ("UPPER" in part)
        parts.append(rect(x, y, x + 4, y + 4))
    return join(*parts)


def drawing(d, ch):
    n = ord(ch)
    if n >= 0x2580:
        return block(n - 0x2580)
    sizes, step = measures(d)
    title = name(ch).removeprefix("BOX DRAWINGS ")
    if "DASH" in title:
        weight, count = title.split()[:2]
        k, half = ("DOUBLE", "TRIPLE", "QUADRUPLE").index(count) + 2, sizes[weight]
        horizontal = "HORIZONTAL" in title
        length = CELL if horizontal else HEIGHT
        dashes = []
        for i in range(k):
            l = round((i + 0.154) * length / k)
            r = round((i + 0.846) * length / k)
            dashes.append(
                box(l, Y - half, r, Y + half) if horizontal else box(X - half, BOTTOM + l, X + half, BOTTOM + r)
            )
        return join(*dashes)
    t = sizes["LIGHT"]
    if "DIAGONAL" in title:
        p = clip(diagonal(0, CELL, 2.21 * t, BOTTOM, TOP), box(0, BOTTOM, CELL, TOP))
        if n == 0x2573:
            return join(p, flip(p, CELL))
        return p if n == 0x2571 else flip(p, CELL)
    if "ARC" in title:
        p = path(
            (-t, -HEIGHT / 2),
            (-t, -192),
            (-t, -39, 40, t, 192, t),
            (X, t),
            (X, -t),
            (192, -t),
            (76, -t, t, -77, t, -192),
            (t, -HEIGHT / 2),
        )
        return p.transform(-1 if "LEFT" in title else 1, 0, 0, -1 if "UP" in title else 1, X, Y)
    return junction(title, sizes, step)


def hint(d, ch, glyph):
    """Align edges to pixels and give a shared rail the same width in every neighbour."""
    sizes, step = measures(d)
    rails = [(0, sizes["LIGHT"]), (0, sizes["HEAVY"]), (step, sizes["DOUBLE"]), (-step, sizes["DOUBLE"])]
    ops = []
    for axis, mid, length in ((1, X, CELL), (0, Y, HEIGHT)):
        points = defaultdict(list)
        for i, coordinate in enumerate(glyph.coordinates):
            points[coordinate[1 - axis] - mid].append(i)
        ops += [f"SVTCA[{axis}]", "RTG[]" if axis else "RUTG[]"]
        for i in points[-length // 2] + points[length // 2]:
            ops += [f"PUSHB[] {i}", "MDAP[1]"]
        ops.append("RTG[]")
        if ord(ch) >= 0x2580:
            for i in points[0]:
                ops += [f"PUSHB[] {i}", "MDAP[1]"]
        else:
            for start, radius in rails:
                lo = points[start - radius]
                hi = points[start + radius]
                if not lo or not hi:
                    continue
                ops += [f"PUSHB[] {lo[0]}", "MDAP[1]"]
                for i in lo[1:]:
                    ops += [f"PUSHB[] {i}", "MDRP[00000]"]
                for i in hi:
                    ops += [f"PUSHB[] {i}", "MDRP[01100]"]
    glyph.program = Program()
    glyph.program.fromAssembly(ops)
