"""Fable Mono's terminal grid. Doubled lines turn in pairs, never as solid crosses."""

from math import hypot
from unicodedata import name

from fontTools.ttLib.tables.ttProgram import Program

from .face import MONO_ADVANCE
from .geom import C
from .pen import both, contours_of, poly, rect, shape, union
from .repertoire import CELLS

TOP, BOTTOM = 980, -270
X, Y = MONO_ADVANCE // 2, (TOP + BOTTOM) // 2
HALF = (TOP - BOTTOM) // 2
SIZES = {300: 30, 400: 36, 500: 42, 700: 50}
DIRECTIONS = {"RIGHT": "r", "LEFT": "l", "UP": "u", "DOWN": "d", "HORIZONTAL": "lr", "VERTICAL": "ud"}


def blocks():
    """Partition one cell into eighths and quadrants using the same boundary on either side."""
    out = {}
    for n, char in enumerate("▁▂▃▄▅▆▇█", 1):
        out[char] = rect(0, BOTTOM, 2 * X, BOTTOM + round(n * HALF / 4))
    for n, char in enumerate("▏▎▍▌▋▊▉", 1):
        out[char] = rect(0, BOTTOM, n * X / 4, TOP)
    out["▕"] = rect(X * 7 / 4, BOTTOM, 2 * X, TOP)
    out["▔"] = rect(0, TOP - round(HALF / 4), 2 * X, TOP)
    for char in "▀▐▖▗▘▙▚▛▜▝▞▟":
        quadrants = {"▀": ["UPPER LEFT", "UPPER RIGHT"], "▐": ["UPPER RIGHT", "LOWER RIGHT"]}
        parts = []
        for quadrant in quadrants.get(char, name(char).removeprefix("QUADRANT ").split(" AND ")):
            top, side = quadrant.split()
            x, y = (X if side == "RIGHT" else 0), (Y if top == "UPPER" else BOTTOM)
            parts.append(rect(x, y, x + X, y + HALF))
        out[char] = union(parts)
    for level, char in enumerate("░▒▓", 1):
        out[char] = union(
            [
                rect(i * X / 2, BOTTOM + round(j * HALF / 4), (i + 1) * X / 2, BOTTOM + round((j + 1) * HALF / 4))
                for j in range(8)
                for i in range(4)
                if ((0, 2), (3, 1))[j % 2][i % 2] < level
            ]
        )
    return out


class Grid:
    def __init__(self, weight):
        self.light = SIZES[weight]
        self.heavy = self.light + 45
        self.double = min(self.light + 1, 39)
        self.offset = 75 + self.double
        self.bands = [(0, self.light), (0, self.heavy), (-self.offset, self.double), (self.offset, self.double)]

    def junction(self, desc):
        kinds = {"SINGLE": self.light, "LIGHT": self.light, "HEAVY": self.heavy, "DOUBLE": self.double}
        arms = {}
        default = desc.split()[0]
        for term in desc.split(" AND "):
            words = term.split()
            kind = next((word for word in words if word in kinds), default)
            for word in words:
                for arm in DIRECTIONS.get(word, ""):
                    arms[arm] = kind
        parts = []
        for arm, kind in arms.items():
            horizontal = arm in "lr"
            perp = "du" if horizontal else "lr"
            sign = 1 if arm in "ru" else -1
            weight = kinds[kind]
            across = [a for a in perp if a in arms]
            opposite = {"r": "l", "l": "r", "u": "d", "d": "u"}[arm] in arms
            for lane in (-1, 1) if kind == "DOUBLE" else (0,):
                centre = lane * self.offset
                start = 0
                if across:
                    other = across[0] if len(across) == 1 else perp[lane > 0]
                    outward = lane and perp[lane > 0] not in arms
                    if not outward or not opposite:
                        t = kinds[arms[other]]
                        if arms[other] == "DOUBLE":
                            near = opposite or not outward if lane else len(across) == 2 and not opposite
                            start = (self.offset if near else -self.offset) - t
                        else:
                            start = -t
                a, b = sorted((sign * start, sign * (X if horizontal else HALF)))
                lo, hi = centre - weight, centre + weight
                parts.append(rect(a, lo, b, hi) if horizontal else rect(lo, a, hi, b))
        return union(parts)

    def line(self, char):
        """Use local coordinates about the exact centre, so mirrored elbows meet on every edge."""
        desc = name(char).removeprefix("BOX DRAWINGS ")
        t = self.light
        if "DASH" in desc:
            n = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[desc.split()[1]]
            t = self.heavy if "HEAVY" in desc else t
            span = X if "HORIZONTAL" in desc else HALF
            pieces = []
            for i in range(n):
                a, b = (round((i + k) * 2 * span / n) - span for k in (0.16, 0.84))
                pieces.append(rect(a, -t, b, t) if span == X else rect(-t, a, t, b))
            ink = union(pieces)
        elif "ARC" in desc:
            r = 158
            ink = shape(
                [
                    C(-t, -HALF),
                    C(-t, -r),
                    ("c", C(-t, -r + 0.62 * (r + t)), C(r - 0.62 * (r + t), t), C(r, t)),
                    C(X, t),
                    C(X, -t),
                    C(r, -t),
                    ("c", C(r - 0.62 * (r - t), -t), C(t, -r + 0.62 * (r - t)), C(t, -r)),
                    C(t, -HALF),
                ]
            ).transform(scaleX=-1 if "LEFT" in desc else 1, scaleY=-1 if "UP" in desc else 1)
        elif "DIAGONAL" in desc:
            dx = t * hypot(X, HALF) / HALF
            up = both(
                rect(-X, -HALF, X, HALF),
                poly([C(-X - dx, -HALF), C(-X + dx, -HALF), C(X + dx, HALF), C(X - dx, HALF)]),
            )
            down = up.transform(scaleX=-1)
            ink = {"╱": up, "╲": down, "╳": union([up, down])}[char]
        else:
            ink = self.junction(desc)
        return ink.transform(translateX=X, translateY=Y)

    def outlines(self):
        fills = blocks()
        for char in CELLS:
            path = fills[char] if char in fills else self.line(char)
            path.simplify(clockwise=True, keep_starting_points=False)
            yield char, contours_of(path)

    def hint(self, glyph, char):
        """Round bounds out in y and to the advance in x. Fit each axis's rails as whole stems."""
        code = []
        for axis, centre, edges in ((0, Y, (BOTTOM, TOP)), (1, X, (2 * X,))):
            coords = {}
            for i, point in enumerate(glyph.coordinates):
                coords.setdefault(point[1 - axis], []).append(i)
            code += [f"SVTCA[{axis}]", "RTG[]" if axis else "RUTG[]"]
            for edge in edges:
                for idx in coords.get(edge, []):
                    code.extend([f"PUSHB[] {idx}", "MDAP[1]"])
            code.append("RTG[]")
            if char >= "▀":
                for idx in coords.get(centre, []):
                    code.extend([f"PUSHB[] {idx}", "MDAP[1]"])
                continue
            for offset, t in self.bands:
                low, high = (coords.get(centre + offset + delta) for delta in (-t, t))
                if low and high:
                    code.extend([f"PUSHB[] {low[0]}", "MDAP[1]"])
                    for idx in low[1:]:
                        code.extend([f"PUSHB[] {idx}", "MDRP[00000]"])
                    for idx in high:
                        code.extend([f"PUSHB[] {idx}", "MDRP[01100]"])
        glyph.program = Program()
        glyph.program.fromAssembly(code)
