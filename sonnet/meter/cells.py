"""Sonnet Mono's box drawing and block elements. Every line meets the cell edge at the same
place in every cell, corners turn on the family's own curve, and hint instructions pin the
rails and the cell boundaries to whole pixels."""

from math import hypot
from unicodedata import name

from fontTools.ttLib.tables.ttProgram import Program

from .ops import combine
from .path import Path, poly, rect

TOP, BOTTOM = 980, -270
WIDTH, HEIGHT = 600, TOP - BOTTOM
MID_X, MID_Y = WIDTH // 2, (TOP + BOTTOM) // 2
LIGHT = {300: 30, 400: 38, 500: 44, 700: 52}
ARMS = {"RIGHT": "r", "LEFT": "l", "UP": "u", "DOWN": "d", "HORIZONTAL": "lr", "VERTICAL": "ud"}
OPPOSITE = {"l": "r", "r": "l", "u": "d", "d": "u"}


def weights(weight):
    light = LIGHT[weight]
    double = min(light, 38)
    return {"LIGHT": light, "SINGLE": light, "HEAVY": light + 46, "DOUBLE": double}, double + 78


def arms_of(description):
    found, kind = {}, "LIGHT"
    for clause in description.split(" AND "):
        words = clause.split()
        kind = next((w for w in words if w in ("LIGHT", "SINGLE", "HEAVY", "DOUBLE")), kind)
        for word in words:
            for arm in ARMS.get(word, ""):
                found[arm] = kind
    return found


def junction(arms, weight):
    half, offset = weights(weight)
    shapes = []
    for arm, kind in arms.items():
        across = "ud" if arm in "lr" else "lr"
        present = [a for a in across if a in arms]
        through = OPPOSITE[arm] in arms
        t = half[kind]
        for lane in (-1, 1) if kind == "DOUBLE" else (0,):
            start = 0
            if present:
                doubled = [a for a in present if arms[a] == "DOUBLE"]
                thick = max(half[arms[a]] for a in present)
                if doubled:
                    d = half["DOUBLE"]
                    if kind == "DOUBLE":
                        side = ("u" if lane > 0 else "d") if arm in "lr" else ("r" if lane > 0 else "l")
                        if side in arms:
                            start = offset - d
                        elif not through:
                            start = -offset - d
                    elif not through:
                        start = offset - d if len(present) == 2 else -offset - d
                elif not through:
                    start = -thick
            end = MID_X if arm in "lr" else HEIGHT // 2
            a, b = (start, end) if arm in "ru" else (-end, -start)
            centre = lane * offset
            lo, hi = centre - t, centre + t
            shapes.append(rect(MID_X + a, MID_Y + lo, MID_X + b, MID_Y + hi) if arm in "lr"
                          else rect(MID_X + lo, MID_Y + a, MID_X + hi, MID_Y + b))
    return combine([[s] for s in shapes])


def rounded(description, weight):
    """A corner on a curve, its two ends straight where they meet the neighbouring cells."""
    t = weights(weight)[0]["LIGHT"]
    r, k = 210, 0.60
    p = Path(MID_X - t, BOTTOM)
    p.line(MID_X - t, MID_Y - r)
    p.curve(complex(MID_X - t, MID_Y - r + k * (r + t)), complex(MID_X + r - k * (r + t), MID_Y + t), complex(MID_X + r, MID_Y + t))
    p.line(WIDTH, MID_Y + t).line(WIDTH, MID_Y - t).line(MID_X + r, MID_Y - t)
    p.curve(complex(MID_X + r - k * (r - t), MID_Y - t), complex(MID_X + t, MID_Y - r + k * (r - t)), complex(MID_X + t, MID_Y - r))
    p.line(MID_X + t, BOTTOM)
    p.close()
    mirror_x = "LEFT" in description
    mirror_y = "UP" in description
    return [p.mapped(lambda z: complex(WIDTH - z.real if mirror_x else z.real, 2 * MID_Y - z.imag if mirror_y else z.imag))]


def diagonal(char, weight):
    t = weights(weight)[0]["LIGHT"]
    dx = round(t * hypot(WIDTH, HEIGHT) / HEIGHT)
    up = poly((0, BOTTOM), (dx, BOTTOM), (WIDTH, TOP - 0), (WIDTH - dx, TOP))
    down = poly((WIDTH - dx, BOTTOM), (WIDTH, BOTTOM), (dx, TOP), (0, TOP))
    if char == "\u2571":
        return [up]
    if char == "\u2572":
        return [down]
    return combine([[up], [down]])


def dashes(description, weight):
    half = weights(weight)[0]
    count = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[description.split()[1]]
    t = half["HEAVY"] if description.startswith("HEAVY") else half["LIGHT"]
    flat = "HORIZONTAL" in description
    span = WIDTH if flat else HEIGHT
    out = []
    for i in range(count):
        a, b = round((i + 0.17) * span / count), round((i + 0.83) * span / count)
        out.append(rect(a, MID_Y - t, b, MID_Y + t) if flat else rect(MID_X - t, BOTTOM + a, MID_X + t, BOTTOM + b))
    return out


def box(char, weight):
    description = name(char).removeprefix("BOX DRAWINGS ")
    if "DASH" in description:
        return dashes(description, weight)
    if "ARC" in description:
        return rounded(description, weight)
    if "DIAGONAL" in description:
        return diagonal(char, weight)
    return junction(arms_of(description), weight)


def eighth_y(n):
    return BOTTOM + round(n * HEIGHT / 8)


def eighth_x(n):
    return round(n * WIDTH / 8)


def block(char):
    code = ord(char)
    if code == 0x2580:
        return [rect(0, MID_Y, WIDTH, TOP)]
    if 0x2581 <= code <= 0x2588:
        return [rect(0, BOTTOM, WIDTH, eighth_y(code - 0x2580))]
    if 0x2589 <= code <= 0x258F:
        return [rect(0, BOTTOM, eighth_x(0x2590 - code), TOP)]
    if code == 0x2590:
        return [rect(MID_X, BOTTOM, WIDTH, TOP)]
    if 0x2591 <= code <= 0x2593:
        level = code - 0x2590
        order = ((0, 2), (3, 1))
        cells = [
            rect(i * WIDTH // 4, eighth_y(j), (i + 1) * WIDTH // 4, eighth_y(j + 1))
            for j in range(8)
            for i in range(4)
            if order[j % 2][i % 2] < level
        ]
        return combine([[c] for c in cells])
    if code == 0x2594:
        return [rect(0, eighth_y(7), WIDTH, TOP)]
    if code == 0x2595:
        return [rect(eighth_x(7), BOTTOM, WIDTH, TOP)]
    corners = {
        "UPPER LEFT": rect(0, MID_Y, MID_X, TOP),
        "UPPER RIGHT": rect(MID_X, MID_Y, WIDTH, TOP),
        "LOWER LEFT": rect(0, BOTTOM, MID_X, MID_Y),
        "LOWER RIGHT": rect(MID_X, BOTTOM, WIDTH, MID_Y),
    }
    parts = [corners[q] for q in name(char).removeprefix("QUADRANT ").split(" AND ")]
    return combine([[p] for p in parts]) if len(parts) > 1 else parts


def cell_paths(char, weight):
    return box(char, weight) if char < "\u2580" else block(char)


def hint(glyph, char, weight):
    """Round the cell's edges outwards onto the pixel grid and each rail as a whole stem."""
    half, offset = weights(weight)
    code = []
    for axis, centre, edges in ((0, MID_Y, (BOTTOM, TOP)), (1, MID_X, (0, WIDTH))):
        at = {}
        for i, point in enumerate(glyph.coordinates):
            at.setdefault(point[1 - axis], []).append(i)
        code += [f"SVTCA[{axis}]", "RTG[]" if axis else "RUTG[]"]
        for edge in edges:
            for i in at.get(edge, []):
                code += [f"PUSHB[] {i}", "MDAP[1]"]
        code.append("RTG[]")
        if char >= "\u2580":
            for i in at.get(centre, []):
                code += [f"PUSHB[] {i}", "MDAP[1]"]
            continue
        rails = [(0, half["LIGHT"]), (0, half["HEAVY"]), (-offset, half["DOUBLE"]), (offset, half["DOUBLE"])]
        for shift, t in rails:
            low, high = at.get(centre + shift - t), at.get(centre + shift + t)
            if low and high:
                code += [f"PUSHB[] {low[0]}", "MDAP[1]"]
                for i in low[1:]:
                    code += [f"PUSHB[] {i}", "MDRP[00000]"]
                for i in high:
                    code += [f"PUSHB[] {i}", "MDRP[01100]"]
    glyph.program = Program()
    glyph.program.fromAssembly(code)
