"""Spacing and kerning, both read from the finished upright outlines.

Each side of a letter is named for the shape it shows its neighbour: a straight stem, a round,
an open side or a diagonal. Straight and round sides are measured between the baseline and the
x-height, so a serif does not push its stem away. Kerning is a short table of the classic
pairs, followed by a check that no two glyphs come closer than a hairline's width."""

from math import ceil
from unicodedata import normalize

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

SIDES = {
    "display": {"S": 68, "R": 40, "r": 50, "D": 20},
    "sans": {"S": 66, "R": 40, "r": 48, "D": 18},
    "serif": {"S": 82, "R": 40, "r": 50, "D": 20},
    "mono": {"S": 60, "R": 36, "r": 46, "D": 20},
}
COMMON = {"p": 56, "q": 44, "m": 50, "b": 56, "i": 30}
BY_WEIGHT = {300: 1.10, 400: 1.0, 500: 0.95, 700: 0.86}
RUNNING = {300: 4, 400: 6, 500: 9, 700: 12}
ROW = 20
CELL = 600


def bounds_of(paths):
    boxes = [p.bounds() for p in paths]
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


def segments(paths, steps=12):
    for p in paths:
        pts = p.points(steps)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            yield a, b


def profile(paths):
    """Leftmost and rightmost ink in each horizontal band ROW units tall."""
    left, right = {}, {}
    for a, b in segments(paths):
        lo, hi = sorted((a.imag, b.imag))
        for k in range(int(lo // ROW), int(hi // ROW) + 1):
            if hi - lo < 1e-9:
                xs = (a.real, b.real)
            else:
                slope = (b.real - a.real) / (b.imag - a.imag)
                xs = tuple(a.real + slope * (y - a.imag) for y in (max(k * ROW, lo), min(k * ROW + ROW, hi)))
            x0, x1 = min(xs), max(xs)
            if k not in left or x0 < left[k]:
                left[k] = x0
            if k not in right or x1 > right[k]:
                right[k] = x1
    return left, right


def body(paths, top):
    """Extremes between a fifth and four fifths of `top`."""
    left, right = profile(paths)
    rows = range(int(top * 0.22 // ROW), int(top * 0.78 // ROW) + 1)
    xs0 = [left[k] for k in rows if k in left]
    xs1 = [right[k] for k in rows if k in right]
    if not xs0:
        x0, _, x1, _ = bounds_of(paths)
        return x0, x1
    return min(xs0), max(xs1)


def fit(K, ch, paths, l, r, advance=None):
    """How far to move a drawing right, and how wide its glyph is. Returns (shift, advance,
    scale): `scale` is below one only where a glyph has to be narrowed to stay in its cell.

    A side given as (shape, x) is measured from x, or from the body of the letter when x is None,
    and the ink is free to hang past it: a tail or a hood shares its neighbour's space, and
    kerning holds it off anything it would reach."""
    if not paths:
        return 0.0, advance, 1.0
    x0, _, x1, _ = bounds_of(paths)
    if K.mono:
        return fit_cell(K, ch, paths)
    if advance is not None:
        return float(l if not isinstance(l, str) else 0), advance, 1.0
    top = K.cap if (ch.isupper() or ch.isdigit()) else K.xh
    near, far = body(paths, top)
    sides = {**COMMON, **SIDES[K.family]}
    weight = BY_WEIGHT[K.weight]

    running = RUNNING[K.weight] if K.display and K.italic else 0
    least = (12 if K.serif else 14) - running
    if running:
        sides["i"] -= running / weight

    def bearing(spec, ink, body_edge, sign):
        """Where this side of the glyph's box falls."""
        if isinstance(spec, tuple):
            shape, edge = spec
            return (body_edge if edge is None else edge) + sign * sides[shape] * weight
        if not isinstance(spec, str):
            return ink + sign * max(spec, least)
        edge = body_edge if spec in "SRr" else ink
        side = edge + sign * sides[spec] * weight
        clear = ink + sign * (8 if spec == "D" else least)
        return max(side, clear) if sign > 0 else min(side, clear)

    origin = bearing(l, x0, near, -1)
    end = bearing(r, x1, far, 1)
    if K.sans and ch in "0123456789":
        width = K.w(560, 604)
        return (width - (x1 - x0)) / 2 - x0, round(width), 1.0
    return -origin, round(end - origin), 1.0


FILLS_CELL = "_\u2014"


def fit_cell(K, ch, paths):
    """Centre the slanted ink in the cell, narrowing it first if it would not clear the edges."""
    lean = K.lean
    pivot = K.xh / 2
    pts = [p for path in paths for p in path.points(12)]
    margin = 0 if ch in FILLS_CELL else (22 if ch.isalpha() else 14)
    scale = 1.0
    for _ in range(6):
        xs = [p.real * scale + lean * (p.imag - pivot) for p in pts]
        wide = max(xs) - min(xs)
        if wide <= CELL - 2 * margin + 0.1:
            break
        scale *= (CELL - 2 * margin) / wide
    centre = (max(xs) + min(xs)) / 2
    return CELL / 2 - centre, CELL, scale


# ------------------------------------------------------------------------------ kerning

PAIRS = (
    ("A", "VWY", -88), ("VWY", "A", -88), ("A", "T", -78), ("T", "A", -78), ("A", "U", -28),
    ("A", "CGOQ", -24), ("CGOQ", "A", -20), ("A", "vwy", -34), ("vwy", "A", -20),
    ("A", "\u2019\u201d'\"", -80), ("\u2018\u201c'\"", "A", -72),
    ("L", "TVWY", -88), ("L", "\u2019\u201d'\"", -100), ("L", "vwy", -34), ("L", "U", -18),
    ("T", "acdegmnopqrsuvwxyz\u00e6\u0153\u00f8", -74), ("T", "COGQ", -22),
    ("T", ".,\u2026", -86), ("T", "-\u2013\u2014", -60), ("T", ":;", -36),
    ("VY", "aeocdgqs\u00e6\u0153\u00f8", -66), ("VY", "nmruxz", -40), ("VY", "OCGQ", -28),
    ("W", "aeocdgqs\u00e6\u0153\u00f8", -40), ("OCGQ", "VWY", -24), ("DO", "XYTVWA", -20),
    ("VWY", ".,\u2026", -96), ("VWY", "-\u2013\u2014", -46), ("VWY", ":;", -30),
    ("P", ".,\u2026", -108), ("P", "A", -56), ("P", "aeo", -20),
    ("F", ".,\u2026", -90), ("F", "A", -48), ("F", "aeo", -22),
    ("KXk", "COGQ", -28), ("KXk", "eocdq", -22), ("R", "TVWY", -18),
    ("r", ".,\u2026", -66), ("r", "aocdeq", -16), ("v w y", ".,\u2026", -58), ("vwy", "aocdeq", -12),
    ("aocdeq", "vwy", -12), ("7", ".,\u2026", -86), ("7", "4", -30), ("\u2018\u201c", "aocdegqs", -26),
    ("f", ".,\u2026", -28), (".,\u2026", "\u2019\u201d", -60), (".,\u2026", "TVWY", -80),
    ("-\u2013\u2014", "TVWY", -54),
)


def base_letter(ch):
    return normalize("NFD", ch)[0]


def kerning(K, glyphs):
    """`glyphs` maps a character to (paths placed in their advance, advance). Returns a mapping
    from pairs of characters to adjustments."""
    scale = BY_WEIGHT[K.weight] ** 0.5 * (0.9 if K.serif else 1.0)
    table = {}
    for firsts, seconds, amount in PAIRS:
        for a in firsts.replace(" ", ""):
            for b in seconds.replace(" ", ""):
                table[a, b] = round(amount * scale)
    inked = [c for c in glyphs if glyphs[c][0]]
    profiles = {c: profile(glyphs[c][0]) for c in inked}
    edges = {}
    for c in inked:
        left, right = profiles[c]
        advance = glyphs[c][1]
        near = dict(left)
        far = {k: advance - x for k, x in right.items()}
        wide_left, wide_right = {}, {}
        for k in near:
            wide_left[k] = min(near.get(j, 1e9) for j in (k - 1, k, k + 1))
        for k in far:
            for j in (k - 1, k, k + 1):
                wide_right[j] = min(wide_right.get(j, 1e9), far[k])
        edges[c] = wide_left, wide_right, min(near.values()), min(far.values())
    least = {300: 30, 400: 28, 500: 26, 700: 22}[K.weight]
    out = {}
    for a in inked:
        _, right, _, side_a = edges[a]
        root_a = base_letter(a)
        for b in inked:
            left, _, side_b, _ = edges[b]
            value = table.get((root_a, base_letter(b)), 0)
            if side_a + side_b + value < least:
                gap = min((x + left[k] for k, x in right.items() if k in left), default=None)
                if gap is not None and gap + value < least:
                    value = ceil((least - gap) / 4) * 4
            if value:
                out[a, b] = value
    return out


def add_kerning(font, pairs):
    """Write the pairs as classes of glyphs that kern identically."""
    cmap = font.getBestCmap()
    lefts = sorted({a for a, _ in pairs})
    rights = sorted({b for _, b in pairs})
    rows = {a: tuple(pairs.get((a, b), 0) for b in rights) for a in lefts}
    left_classes = {}
    for a, row in rows.items():
        left_classes.setdefault(row, []).append(a)
    keys = list(left_classes)
    right_classes = {}
    for j, b in enumerate(rights):
        right_classes.setdefault(tuple(row[j] for row in keys), []).append(b)

    def names(chars):
        return " ".join(cmap[ord(c)] for c in chars)

    lines = [f"@L{i} = [{names(left_classes[row])}];" for i, row in enumerate(keys)]
    columns = list(right_classes.items())
    lines += [f"@R{j} = [{names(chars)}];" for j, (_, chars) in enumerate(columns)]
    lines.append("feature kern {")
    for i in range(len(keys)):
        for j, (column, _) in enumerate(columns):
            if column[i]:
                lines.append(f"pos @L{i} @R{j} {column[i]};")
        if i % 24 == 23 and i != len(keys) - 1:
            lines.append("subtable;")
    lines.append("} kern;")
    addOpenTypeFeaturesFromString(font, "\n".join(lines))
