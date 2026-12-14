"""Box Drawing and Block Elements in a 620 × 1160 Astra Mono cell."""

from unicodedata import name

from fontTools.ttLib.tables.ttProgram import Program

from draw import box, join, move, path


CELL = 620
TOP, BOTTOM = 930, -230
X, Y = CELL // 2, (TOP + BOTTOM) // 2
LIGHT, HEAVY = 38, 76


def fit_cell(glyph):
    """Round outer ends to Xft's integer ascent, descent and cell width."""
    program = []
    for axis, edges, rounding in ((0, (BOTTOM, TOP), "RUTG"), (1, (CELL,), "RTG")):
        indices = [i for i, (x, y) in enumerate(glyph.coordinates) if (y, x)[axis] in edges]
        if indices:
            program.extend((f"SVTCA[{axis}]", f"{rounding}[]"))
            for i in indices:
                program.extend((f"PUSHW[] {i}", "MDAP[1]"))
    if program:
        glyph.program = Program()
        glyph.program.fromAssembly(program)


def single(description):
    words = description.replace("VERTICAL", "UP DOWN").replace("HORIZONTAL", "LEFT RIGHT")
    arms = {}
    for part in words.split(" AND "):
        weight = HEAVY if "HEAVY" in part or ("LIGHT" not in part and words.startswith("HEAVY")) else LIGHT
        for direction in part.split():
            if direction in {"LEFT", "RIGHT", "UP", "DOWN"}:
                arms[direction] = weight
    dx = max(arms.get("UP", 0), arms.get("DOWN", 0))
    dy = max(arms.get("LEFT", 0), arms.get("RIGHT", 0))
    pieces = []
    for direction, w in arms.items():
        pieces.append({
            "RIGHT": (X - dx, Y - w, CELL, Y + w),
            "LEFT": (0, Y - w, X + dx, Y + w),
            "UP": (X - w, Y - dy, X + w, TOP),
            "DOWN": (X - w, BOTTOM, X + w, Y + dy),
        }[direction])
    return join(*(box(*piece) for piece in pieces))


def dashed(description):
    count = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[description.split()[1]]
    w = HEAVY if description.startswith("HEAVY") else LIGHT
    horizontal = "HORIZONTAL" in description
    step = (CELL if horizontal else TOP - BOTTOM) / count
    pieces = []
    for i in range(count):
        a, b = step * (i + .15), step * (i + .85)
        pieces.append(box(a, Y - w, b, Y + w) if horizontal
                      else box(X - w, BOTTOM + a, X + w, BOTTOM + b))
    return join(*pieces)


def doubles():
    h = box(0, Y - LIGHT, CELL, Y + LIGHT)
    v = box(X - LIGHT, BOTTOM, X + LIGHT, TOP)
    hh = join(box(0, Y + 40, CELL, Y + 104), box(0, Y - 104, CELL, Y - 40))
    vv = join(box(X + 40, BOTTOM, X + 104, TOP), box(X - 104, BOTTOM, X - 40, TOP))

    def elbow(horizontal, vertical):
        if horizontal and vertical:
            return join(box(X - 104, BOTTOM, X - 40, Y + 104), box(X - 104, Y + 40, CELL, Y + 104),
                        box(X + 40, BOTTOM, X + 104, Y - 40), box(X + 40, Y - 104, CELL, Y - 40))
        if horizontal:
            return join(box(X - LIGHT, BOTTOM, X + LIGHT, Y + 104),
                        box(X, Y + 40, CELL, Y + 104), box(X, Y - 104, CELL, Y - 40))
        return join(box(X - 104, Y - LIGHT, CELL, Y + LIGHT),
                    box(X - 104, BOTTOM, X - 40, Y), box(X + 40, BOTTOM, X + 104, Y))

    def reflect(ink, sx=1, sy=1):
        return move(ink, X * (1 - sx), Y * (1 - sy), sx, sy)

    corner = join(box(X + 40, Y - 104, CELL, Y - 40), box(X + 40, BOTTOM, X + 104, Y - 40))
    right = join(corner, reflect(corner, sy=-1))
    down = join(corner, reflect(corner, sx=-1))
    result = {"═": hh, "║": vv, "╪": join(hh, v), "╫": join(h, vv), "╬": join(right, reflect(right, sx=-1))}
    for chars, sx, sy in (("╒╓╔", 1, 1), ("╕╖╗", -1, 1), ("╘╙╚", 1, -1), ("╛╜╝", -1, -1)):
        for char, spec in zip(chars, ((True, False), (False, True), (True, True)), strict=True):
            result[char] = reflect(elbow(*spec), sx, sy)
    side = [
        join(v, box(X, Y + 40, CELL, Y + 104), box(X, Y - 104, CELL, Y - 40)),
        join(vv, box(X + 40, Y - LIGHT, CELL, Y + LIGHT)),
        join(right, box(X - 104, BOTTOM, X - 40, TOP)),
    ]
    base = [
        join(h, box(X - 104, BOTTOM, X - 40, Y), box(X + 40, BOTTOM, X + 104, Y)),
        join(hh, box(X - LIGHT, BOTTOM, X + LIGHT, Y - 40)),
        join(down, box(0, Y + 40, CELL, Y + 104)),
    ]
    for s in (1, -1):
        result.update(zip("╞╟╠" if s == 1 else "╡╢╣", (reflect(p, sx=s) for p in side), strict=True))
        result.update(zip("╥╤╦" if s == 1 else "╨╧╩", (reflect(p, sy=s) for p in base), strict=True))
    return result


def blocks():
    height = TOP - BOTTOM
    result = {"▀": box(0, Y, CELL, TOP), "▐": box(X, BOTTOM, CELL, TOP),
              "▔": box(0, TOP - height / 8, CELL, TOP), "▕": box(CELL * 7 / 8, BOTTOM, CELL, TOP)}
    for i, char in enumerate("▁▂▃▄▅▆▇█", 1):
        result[char] = box(0, BOTTOM, CELL, BOTTOM + height * i / 8)
    for i, char in enumerate("▏▎▍▌▋▊▉", 1):
        result[char] = box(0, BOTTOM, CELL * i / 8, TOP)
    for intensity, char in enumerate("░▒▓", 1):
        result[char] = join(*(box(i * CELL / 8, BOTTOM + j * height / 16,
                                  (i + 1) * CELL / 8, BOTTOM + (j + 1) * height / 16)
                              for i in range(8) for j in range(16) if (i + j * 2) % 4 < intensity))
    for char in "▖▗▘▙▚▛▜▝▞▟":
        quadrants = []
        for part in name(char).split(" AND "):
            left = 0 if "LEFT" in part else X
            bottom = BOTTOM if "LOWER" in part else Y
            quadrants.append(box(left, bottom, left + X, bottom + height / 2))
        result[char] = join(*quadrants)
    return result


def draw_terminal():
    result = blocks() | doubles()
    arc = path("M272 -230 V130 Q272 388 530 388 H620 V312 H530 Q348 312 348 130 V-230 Z")
    for char, sx, sy in (("╭", 1, 1), ("╮", -1, 1), ("╯", -1, -1), ("╰", 1, -1)):
        result[char] = move(arc, X * (1 - sx), Y * (1 - sy), sx, sy)
    diagonal = path("M0 -230 V-150 L577 930 H620 V850 L43 -230 Z")
    opposite = move(diagonal, CELL, sx=-1)
    result.update({"╱": diagonal, "╲": opposite, "╳": join(diagonal, opposite)})
    for char in map(chr, range(0x2500, 0x2580)):
        if char not in result:
            description = name(char).removeprefix("BOX DRAWINGS ")
            result[char] = dashed(description) if "DASH" in description else single(description)
    return {char: (CELL, ink) for char, ink in result.items()}
