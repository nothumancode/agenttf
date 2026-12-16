"""Box Drawing (U+2500–257F) and Block Elements (U+2580–259F) for Opus Mono.

Rails run through the full 982/−277 line of a 600-unit cell, so they meet the rails of the
cells around them. A short TrueType program rounds the cell's outer edges to the pixel grid:
top up, bottom down and the right edge to the advance, which keeps hinted rails continuous.
"""

from unicodedata import name

import pathops
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib.tables.ttProgram import Program

from pen import _polygon

CELL = 600
TOP, BOTTOM = 982, -277
X, Y = CELL // 2, 352
WEIGHTS = {"LIGHT": "light", "HEAVY": "heavy", "DOUBLE": "double", "SINGLE": "light"}


def rect(x0, y0, x1, y1):
    return _polygon([complex(x0, y0), complex(x1, y0), complex(x1, y1), complex(x0, y1)])


def join(*paths):
    out = pathops.Path()
    for p in paths:
        out = pathops.op(out, p, pathops.PathOp.UNION)
    return out


def flip(path, sx=1, sy=1):
    """Mirror about the cell centre. The centre line sits one unit off the line's middle, so a
    vertical mirror swaps the top and bottom edges outright to keep rails on the cell edges."""
    def move(point):
        x, y = point
        x = 2 * X - x if sx < 0 else x
        if sy < 0:
            y = BOTTOM if y == TOP else TOP if y == BOTTOM else 2 * Y - y
        return x, y

    recording = RecordingPen()
    path.draw(recording)
    out = pathops.Path()
    pen = out.getPen()
    for op, points in recording.value:
        getattr(pen, op)(*map(move, points))
    return out


class Rails:
    def __init__(self, weight):
        stems = {300: 68, 400: 84, 500: 100, 700: 128}
        s = stems[weight]
        self.t = round(s * 0.44)
        self.h = round(s * 0.92)
        self.d = min(self.t, 40)
        self.g = round(self.d * 2.4 + 22)

    def half(self, style):
        return {"light": self.t, "heavy": self.h, "double": self.d}[style]

    # ------------------------------------------------------------------ single and heavy

    def arms(self, arms):
        """Light and heavy arms from the centre to the edges; corners are filled square."""
        vert = max([self.half(arms[d]) for d in ("UP", "DOWN") if d in arms] or [0])
        horz = max([self.half(arms[d]) for d in ("LEFT", "RIGHT") if d in arms] or [0])
        parts = []
        for d, style in arms.items():
            w = self.half(style)
            if d == "RIGHT":
                parts.append(rect(X - vert, Y - w, CELL, Y + w))
            elif d == "LEFT":
                parts.append(rect(0, Y - w, X + vert, Y + w))
            elif d == "UP":
                parts.append(rect(X - w, Y - horz, X + w, TOP))
            else:
                parts.append(rect(X - w, BOTTOM, X + w, Y + horz))
        return join(*parts)

    def dashes(self, count, style, horizontal):
        w = self.half(style)
        span = CELL if horizontal else TOP - BOTTOM
        step = span / count
        parts = []
        for i in range(count):
            a, b = step * i + step * 0.18, step * (i + 1) - step * 0.18
            parts.append(rect(a, Y - w, b, Y + w) if horizontal else rect(X - w, BOTTOM + a, X + w, BOTTOM + b))
        return join(*parts)

    # ------------------------------------------------------------------ double lines

    def doubles(self):
        """Double rails are drawn from their own, lighter half-width d so that two of them and
        their gap fit a narrow Bold cell; single arms keep the light rail's half-width s."""
        t, g, s = self.d, self.g, self.t
        full_h = rect(0, Y - s, CELL, Y + s)
        full_v = rect(X - s, BOTTOM, X + s, TOP)
        hh = join(rect(0, Y + g - t, CELL, Y + g + t), rect(0, Y - g - t, CELL, Y - g + t))
        vv = join(rect(X + g - t, BOTTOM, X + g + t, TOP), rect(X - g - t, BOTTOM, X - g + t, TOP))
        corner = {
            "╒": join(rect(X - s, BOTTOM, X + s, Y + g + t), rect(X - s, Y + g - t, CELL, Y + g + t),
                      rect(X - s, Y - g - t, CELL, Y - g + t)),
            "╓": join(rect(X - g - t, Y - s, CELL, Y + s), rect(X - g - t, BOTTOM, X - g + t, Y + s),
                      rect(X + g - t, BOTTOM, X + g + t, Y + s)),
            "╔": join(rect(X - g - t, Y + g - t, CELL, Y + g + t), rect(X - g - t, BOTTOM, X - g + t, Y + g + t),
                      rect(X + g - t, Y - g - t, CELL, Y - g + t), rect(X + g - t, BOTTOM, X + g + t, Y - g + t)),
        }
        side = {
            "╞": join(full_v, rect(X, Y + g - t, CELL, Y + g + t), rect(X, Y - g - t, CELL, Y - g + t)),
            "╟": join(vv, rect(X + g, Y - s, CELL, Y + s)),
            "╠": join(rect(X - g - t, BOTTOM, X - g + t, TOP),
                      rect(X + g - t, Y + g - t, X + g + t, TOP), rect(X + g - t, Y + g - t, CELL, Y + g + t),
                      rect(X + g - t, BOTTOM, X + g + t, Y - g + t), rect(X + g - t, Y - g - t, CELL, Y - g + t)),
        }
        tee = {
            "╤": join(hh, rect(X - s, BOTTOM, X + s, Y - g)),
            "╥": join(full_h, rect(X - g - t, BOTTOM, X - g + t, Y), rect(X + g - t, BOTTOM, X + g + t, Y)),
            "╦": join(rect(0, Y + g - t, CELL, Y + g + t),
                      rect(0, Y - g - t, X - g + t, Y - g + t), rect(X - g - t, BOTTOM, X - g + t, Y - g + t),
                      rect(X + g - t, Y - g - t, CELL, Y - g + t), rect(X + g - t, BOTTOM, X + g + t, Y - g + t)),
        }
        quarter = join(rect(X + g - t, Y + g - t, CELL, Y + g + t), rect(X + g - t, Y + g - t, X + g + t, TOP))
        out = {"═": hh, "║": vv, "╪": join(hh, full_v), "╫": join(vv, full_h),
               "╬": join(quarter, flip(quarter, -1, 1), flip(quarter, 1, -1), flip(quarter, -1, -1))}
        for (a, b, c), sx, sy in ((("╒", "╓", "╔"), 1, 1), (("╕", "╖", "╗"), -1, 1),
                                  (("╘", "╙", "╚"), 1, -1), (("╛", "╜", "╝"), -1, -1)):
            for src, dst in zip(("╒", "╓", "╔"), (a, b, c)):
                out[dst] = flip(corner[src], sx, sy)
        for src, dst in zip("╞╟╠", "╡╢╣"):
            out[src] = side[src]
            out[dst] = flip(side[src], -1, 1)
        for src, dst in zip("╤╥╦", "╧╨╩"):
            out[src] = tee[src]
            out[dst] = flip(tee[src], 1, -1)
        return out

    # ------------------------------------------------------------------ arcs and diagonals

    def arcs(self):
        t = self.t
        r = 236
        k = 0.5523
        cx, cy = X + r, Y - r
        outer, inner = r + t, r - t
        path = pathops.Path()
        pen = path.getPen()
        pen.moveTo((X - t, BOTTOM))
        pen.lineTo((X - t, cy))
        pen.curveTo((X - t, cy + outer * k), (cx - outer * k, Y + t), (cx, Y + t))
        pen.lineTo((CELL, Y + t))
        pen.lineTo((CELL, Y - t))
        pen.lineTo((cx, Y - t))
        pen.curveTo((cx - inner * k, Y - t), (X + t, cy + inner * k), (X + t, cy))
        pen.lineTo((X + t, BOTTOM))
        pen.closePath()
        return {"╭": path, "╮": flip(path, -1, 1), "╰": flip(path, 1, -1), "╯": flip(path, -1, -1)}

    def diagonals(self):
        t = self.t
        import math
        ang = math.atan2(TOP - BOTTOM, CELL)
        dx = t / math.sin(ang)
        rising = _polygon([complex(-dx, BOTTOM), complex(dx, BOTTOM), complex(CELL + dx, TOP), complex(CELL - dx, TOP)])
        box = rect(0, BOTTOM, CELL, TOP)
        rising = pathops.op(rising, box, pathops.PathOp.INTERSECTION)
        falling = flip(rising, -1, 1)
        return {"╱": rising, "╲": falling, "╳": join(rising, falling)}


def parse(description):
    """Arms and their styles from a Box Drawing character name."""
    words = description.removeprefix("BOX DRAWINGS ")
    arms = {}
    lead = None
    for part in words.split(" AND "):
        tokens = part.split()
        style = next((WEIGHTS[w] for w in tokens if w in WEIGHTS), None)
        if style is None:
            style = lead
        if lead is None:
            lead = style
        for w in tokens:
            dirs = {"HORIZONTAL": ("LEFT", "RIGHT"), "VERTICAL": ("UP", "DOWN")}.get(w, (w,))
            for d in dirs:
                if d in ("LEFT", "RIGHT", "UP", "DOWN"):
                    arms[d] = style
    return arms


def blocks():
    h = TOP - BOTTOM
    mid = Y
    out = {"▀": rect(0, mid, CELL, TOP), "▐": rect(X, BOTTOM, CELL, TOP), "▌": rect(0, BOTTOM, X, TOP),
           "▔": rect(0, TOP - round(h / 8), CELL, TOP), "▕": rect(CELL - CELL // 8, BOTTOM, CELL, TOP),
           "█": rect(0, BOTTOM, CELL, TOP), "▄": rect(0, BOTTOM, CELL, mid)}
    for i, ch in enumerate("▁▂▃▅▆▇", 0):
        n = (1, 2, 3, 5, 6, 7)[i]
        out[ch] = rect(0, BOTTOM, CELL, BOTTOM + round(h * n / 8))
    for i, ch in zip((7, 6, 5, 3, 2, 1), "▉▊▋▍▎▏"):
        out[ch] = rect(0, BOTTOM, CELL * i // 8, TOP)
    cols, rows = 4, 8
    cw, rh = CELL / cols, h / rows
    for level, ch in enumerate("░▒▓", 1):
        cells = []
        for i in range(cols):
            for j in range(rows):
                on = {1: i % 2 == 0 and j % 2 == 0, 2: (i + j) % 2 == 0, 3: not (i % 2 == 1 and j % 2 == 1)}[level]
                if on:
                    cells.append(rect(round(i * cw), round(BOTTOM + j * rh), round((i + 1) * cw), round(BOTTOM + (j + 1) * rh)))
        out[ch] = join(*cells)
    quads = {"▖": "LL", "▗": "LR", "▘": "UL", "▝": "UR", "▚": "UL LR", "▞": "UR LL",
             "▙": "UL LL LR", "▛": "UL UR LL", "▜": "UL UR LR", "▟": "UR LL LR"}
    for ch, spec in quads.items():
        parts = []
        for q in spec.split():
            x0, x1 = (0, X) if q[1] == "L" else (X, CELL)
            y0, y1 = (BOTTOM, mid) if q[0] == "L" else (mid, TOP)
            parts.append(rect(x0, y0, x1, y1))
        out[ch] = join(*parts)
    return out


def draw(weight, italic=False):
    """Every Box Drawing and Block Element as (advance, ink). The italic shares the upright cells."""
    rails = Rails(weight)
    out = blocks()
    out.update(rails.doubles())
    out.update(rails.arcs())
    out.update(rails.diagonals())
    for code in range(0x2500, 0x2580):
        ch = chr(code)
        if ch in out:
            continue
        desc = name(ch)
        if "DASH" in desc:
            count = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[desc.split()[3]]
            style = "heavy" if "HEAVY" in desc else "light"
            out[ch] = rails.dashes(count, style, "HORIZONTAL" in desc)
        else:
            out[ch] = rails.arms(parse(desc))
    result = {}
    for ch, ink in out.items():
        ink.simplify(fix_winding=True, keep_starting_points=False)
        result[ch] = (CELL, ink)
    return result


def hint(glyph, cell=CELL, weight=400, rails=True):
    """Round the cell's outer edges (top up, bottom down, right to the advance), then fit each
    rail: its lower edge to the grid and its upper edge a whole number of pixels above, at least
    one. Every glyph fits the same rails the same way, so junctions meet the plain rules."""
    r = Rails(weight)
    spans = [(r.t, 0), (r.h, 0), (r.d, -r.g), (r.d, r.g)]
    program = []
    for axis, edges, rounding, centre in ((0, (BOTTOM, TOP), "RUTG", Y), (1, (cell,), "RTG", X)):
        coords = [(i, (y if axis == 0 else x)) for i, (x, y) in enumerate(glyph.coordinates)]
        steps = []
        outer = [i for i, c in coords if c in edges]
        if outer:
            steps.append(f"{rounding}[]")
            for i in outer:
                steps += [f"PUSHW[] {i}", "MDAP[1]"]
        for half, offset in spans if rails else ():
            low = [i for i, c in coords if c == centre + offset - half]
            high = [i for i, c in coords if c == centre + offset + half]
            if not (low and high):
                continue
            steps += ["RTG[]", f"PUSHW[] {low[0]}", "MDAP[1]"]
            steps += [step for i in low[1:] for step in (f"PUSHW[] {i}", "MDRP[00000]")]
            steps += [step for i in high for step in (f"PUSHW[] {i}", "MDRP[01100]")]
        if steps:
            program += [f"SVTCA[{axis}]", *steps]
    if program:
        glyph.program = Program()
        glyph.program.fromAssembly(program)
