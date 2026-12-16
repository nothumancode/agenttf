"""Fitting: side bearings from the white each side of a letter actually shows, and kerning
from the white two letters share. Both read the finished outlines."""

from collections import defaultdict
from math import ceil
from unicodedata import normalize

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

from .geom import flatten
from .pen import path_of

STEP = 10


class Profile:
    """Leftmost and rightmost ink on scanlines every STEP units, in upright coordinates."""

    def __init__(self, contours, shear=0.0, pivot=0.0):
        self.left, self.right = {}, {}
        for a, b in flatten(contours):
            if shear:
                a = complex(a.real - shear * (a.imag - pivot), a.imag)
                b = complex(b.real - shear * (b.imag - pivot), b.imag)
            y0, y1 = sorted((a.imag, b.imag))
            k = int(-(-y0 // STEP))
            while k * STEP <= y1:
                y = k * STEP
                x = (
                    a.real
                    if abs(b.imag - a.imag) < 1e-9
                    else a.real + (b.real - a.real) * (y - a.imag) / (b.imag - a.imag)
                )
                if k not in self.left or x < self.left[k]:
                    self.left[k] = x
                if k not in self.right or x > self.right[k]:
                    self.right[k] = x
                if abs(b.imag - a.imag) < 1e-9:
                    x2 = b.real
                    self.left[k] = min(self.left[k], x2)
                    self.right[k] = max(self.right[k], x2)
                k += 1
        self.rows = sorted(self.left)
        self.xmin = min(self.left.values(), default=0.0)
        self.xmax = max(self.right.values(), default=0.0)

    def band(self, y0, y1):
        return [k for k in range(int(-(-y0 // STEP)), int(y1 // STEP) + 1)]

    def bearing_offsets(self, y0, y1, depth):
        """How far the ink edge stands back from the extreme of each side inside the band, on
        average, never counting more than `depth`: the white a neighbour would see."""
        rows = self.band(y0, y1)
        inside = [k for k in rows if k in self.left]
        if not inside:
            return None
        lo = min(self.left[k] for k in inside)
        hi = max(self.right[k] for k in inside)
        l = sum(min(depth, self.left[k] - lo) if k in self.left else depth for k in rows) / len(rows)
        r = sum(min(depth, hi - self.right[k]) if k in self.right else depth for k in rows) / len(rows)
        return lo, hi, l, r


def stretch(d, scale, dx):
    d.contours = [[tuple(complex(z.real * scale + dx, z.imag) for z in seg) for seg in c] for c in d.contours]


def fit_cell(d, ch, advance, margin):
    """Reserve ink-free edges even where an italic flag or a wide ligature reaches beyond the cell."""
    lo, _, hi, _ = path_of(d.contours).bounds
    scale = min(1, (advance - 2 * margin) / (hi - lo))
    if scale < 1 or ch in "*/\\|¦+−-=±×÷<>¬~^←↑→↓_—–≠≤≥≈∞%‰":
        shift = (advance - (lo + hi) * scale) / 2
    else:
        shift = min(max(margin - lo, 0), advance - margin - hi)
    stretch(d, scale, shift)
    d.advance = advance


def fit_text(K, glyphs):
    """Keep line starts, style breaks and unkerned text safe; remember what to reclaim in GPOS."""
    growth = {}
    natural = {}
    for ch in sorted(glyphs, key=lambda c: len(normalize("NFD", c))):
        d = glyphs[ch]
        if not d.contours:
            continue
        if K.mono:
            fit_cell(d, ch, 600, 0 if ch in "_—" else (24 if ch.isalpha() else 12))
            continue
        if ch in "+−<=>±×÷≈≠≤≥¬":
            fit_cell(d, ch, round(K.figw + 116), 30)
            continue
        if K.sans and ch in "0123456789":
            fit_cell(d, ch, round(K.figw + 116), 24)
            continue
        base = normalize("NFD", ch)[0]
        if base in ".:,;…·•!?¡¿‘’‚“”„'\"′″":
            margin = 55
        elif not base.isalpha():
            margin = 36
        elif K.display and not K.italic and base in "Ffable":
            margin = 4
        elif K.serif and not K.italic:
            margin = 23
        else:
            margin = 32 if base not in "ATVWXYvwxy" else 20
        source = "ı" if base == "i" and ch not in "iį" else base
        ink = path_of(d.contours)
        bounds = ink.bounds
        if ch != source:
            ideal_l, ideal_r = natural[source]
        else:
            unslanted = (
                ink.transform(skewX=-K.shear, translateX=K.shear * K.pivot) if (K.italic and ch.isalpha()) else ink
            )
            x0, _, x1, _ = unslanted.bounds
            if base == "f":
                x1 = min(x1, d.hi + 15)
                if K.italic:
                    x0 = max(x0, d.lo - 12)
            if base in "jȷ":
                x0 = max(x0, d.lo - 14)
            start, end = min(0, x0 - margin), max(d.advance, x1 + margin)
            if base == "f" and not K.display and not K.italic:
                end = x1 + 14
            if K.italic and base.isalpha():
                start, end = min(d.lo - K.base, x0 - margin), max(d.hi + K.base * 0.62, x1 + margin)
            ideal_l, ideal_r = natural[ch] = round(-start), round(end)
        pad = 3 if K.display and not K.italic and base in "Ffable" else 14
        shift = max(ideal_l, ceil(pad - bounds[0]))
        advance = max(ideal_r, ceil(bounds[2] + pad))
        growth[ch] = shift - ideal_l, advance - ideal_r
        d.contours = d.moved(shift)
        d.advance = advance + shift
    return growth


def edges(d):
    """Envelopes in twenty-unit bands. Compare with the bands above and below as well."""
    left, right = {}, {}
    for a, b in flatten(d.contours, 16):
        y0, y1 = sorted((a.imag, b.imag))
        for k in range(int(y0 // 20), int(y1 // 20) + 1):
            if y1 == y0:
                x0, x1 = sorted((a.real, b.real))
            else:
                slope = (b.real - a.real) / (b.imag - a.imag)
                x0, x1 = sorted(a.real + slope * (y - a.imag) for y in (max(k * 20, y0), min(k * 20 + 20, y1)))
            left[k] = min(left.get(k, 5000), x0)
            for row in (k - 1, k, k + 1):
                right[row] = min(right.get(row, 5000), d.advance - x1)
    return left, right


def add_kerning(font, glyphs, growth):
    """Group equal rows and columns of the optical kerning matrix, including accented exceptions."""
    cmap = font.getBestCmap()
    letters = sorted(growth)
    light = font["OS/2"].usWeightClass < 500
    styles = [
        ("A", "VWY", 92),
        ("VWY", "A", 94),
        ("A", "TU", 50),
        ("T", "A", 60),
        ("A", "COQG", 26),
        ("L", "TUVWY", 85),
        ("P", "A", 43),
        ("F", "A", 30),
        ("T", "aeocdgqrsuwy", 80),
        ("VWY", "aeocdgqsu", 53),
        ("F", "eocdgq", 37),
        ("KX", "COQGaoec", 23),
        ("LT", "’”", 54),
        ("TVWYFP", ".,", 88),
        ("vrwy", ".,", 44),
        ("r", "aoec", 18),
        ("oec", "vwxy", 16),
        ("vwy", "oaec", 17),
        ("A", "vwy", 26),
        ("VY", "O", 35),
    ]
    pairs = {(a, b): amount for aa, bb, amount in styles for a in aa for b in bb}
    profiles = {c: edges(glyphs[c]) for c in letters}
    roots = {c: normalize("NFD", c)[0] for c in letters}
    lefts = {c: min(profiles[c][0].values()) for c in letters}
    rights = {c: min(profiles[c][1].values()) for c in letters}
    matrix = []
    for a in letters:
        row = []
        right = profiles[a][1]
        for b in letters:
            reduce = pairs.get((roots[a], roots[b]), 0) + growth[a][1] + growth[b][0]
            if rights[a] + lefts[b] - reduce < 26:
                left = profiles[b][0]
                gap = min((x + left[k] for k, x in right.items() if k in left), default=5000)
                reduce = min(reduce, int(gap) - (30 if light else 26))
            row.append(-reduce)
        matrix.append(tuple(row))

    def classes(rows):
        groups = defaultdict(list)
        for i, row in enumerate(rows):
            if any(row):
                groups[row].append(i)
        return groups.values()

    def names(ids):
        return " ".join(cmap[ord(letters[i])] for i in ids)

    rows, cols = list(classes(matrix)), list(classes(zip(*matrix, strict=True)))
    lines = [f"@L{i} = [{names(ids)}];" for i, ids in enumerate(rows)]
    lines.extend(f"@R{i} = [{names(ids)}];" for i, ids in enumerate(cols))
    lines.append("feature kern {")
    for i, row in enumerate(rows):
        for j, col in enumerate(cols):
            value = matrix[row[0]][col[0]]
            if value:
                lines.append(f"pos @L{i} @R{j} {value};")
    lines.append("} kern;")
    addOpenTypeFeaturesFromString(font, "\n".join(lines))
