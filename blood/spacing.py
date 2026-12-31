"""Sidebearings, italic fitting, and kern pairs limited by the actual space between outlines."""

from math import ceil
from unicodedata import normalize

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.basePen import BasePen

from .pen import move
from .terminal import CELL


def sides(d, ch):
    # Stems, round sides, short tips, and diagonals require different amounts of paper.
    # Keep a visible seam between adjacent Display bowls, even in Bold.
    delta = (2, 0, -1, -2)[d.index] if d.display else (4, 0, -3, -6)[d.index]
    stem = d.choose(76, 47, 0, 32) + delta
    curved = d.choose(48, 41, 0, 43) + delta
    end = 29 + delta
    angled = d.choose(16, 25, 0, 19) + delta * 0.5
    normal = d.choose(58, 40, 0, 43) + delta
    if not ch.isalpha() or ch in "λπΩΔ":
        if ch in ".,;:":
            return (normal + 9, normal + 9)
        if ch in "„“”‘’‚’'\"":
            return (normal, normal)
        if ch in "()[]{}":
            return (normal + 6, normal + 6)
        if ch in "_":
            return (12, 12)
        return normal, normal
    if ch in "oOQCGcseSØø":
        return (curved, curved if ch not in "Q" else end)
    if ch in "AVWXYTvwxy":
        return angled, angled
    if ch in "tTf":
        return end, end
    if ch in "iıjlȷ":
        if d.serif:
            return (stem, stem)
        if ch in "jȷ":
            return (end, stem)
        if ch == "l":
            return (stem, end)
        return normal, end if d.italic else normal
    if ch == "I":
        return normal, normal
    if ch in "zZ":
        return curved, curved
    if ch in "uabdgqpJ":
        left = stem if ch in "ubp" else curved
        right = curved if ch in "bp" else stem
        if d.italic and ch in "adu":
            right = end
        return left, right
    if ch in "BPDRÆŒÞ":
        return stem, curved if ch != "R" else end
    if ch in "EFKLRkr" or d.italic and ch in "nhm":
        return stem, end
    return stem, stem


def fit_outline(d, ch, outline, base):
    """Space the plain letter before adding accents. Preserve letter widths under accents."""
    if ch.isspace():
        return outline, CELL if d.mono else d.choose(260, 225, 600, 243)
    lean = d.lean
    plain = normalize("NFD", ch)[0]
    if ch in "—_":
        lean = 0
    pivot = d.x / 2
    if d.mono:
        limit = 0 if ch in "_—" else 24 if ch.isalpha() else 17
        scale = 1
        for _ in range(5):
            result = outline.transform(scaleX=scale, skewX=lean)
            l, _, r, _ = result.bounds
            if r - l < CELL - 2 * limit + 0.5:
                break
            scale *= (CELL - 2 * limit) / (r - l)
        x = base.transform(scaleX=scale, skewX=lean).bounds
        shift = min(CELL - limit - r, max(limit - l, (CELL - x[0] - x[2]) / 2))
        return move(result, shift), CELL
    x0, _, x1, _ = base.bounds
    left, right = sides(d, plain)
    width = round(x1 - x0 + left + right)
    if plain in "0123456789":
        width = round(d.width(589, 545, 600, 563))
        left = (width - (x1 - x0)) / 2
    if ch in "+<=>¬±×÷∈∉−≈≔≠≡≤≥":
        width = d.choose(616, 590, CELL, 599)
        left = (width - (x1 - x0)) / 2
    if ch != plain:
        # An accent on a narrow i can be wider than the base letter. Make
        # room here instead of shifting a neighbouring column of numbers.
        a, _, b, _ = outline.bounds
        extra = max(0, ceil(end_margin(d) - left + x0 - a))
        left += extra
        width = max(width + extra, ceil(left - x0 + b + end_margin(d)))
    shape = outline.transform(skewX=lean, translateX=left - x0 - lean * pivot)
    return shape, width


def end_margin(d):
    return 24 if d.display else 28


KERN = (
    ("A", "TVWY", -85),
    ("TVWY", "A", -84),
    ("A", "CGOQ", -25),
    ("CGOQ", "A", -24),
    ("A", "U", -32),
    ("A", "vwy", -34),
    ("vw", "A", -26),
    ("A", "’”'\"", -78),
    ("‘“'\"", "A", -69),
    ("L", "TVWY", -96),
    ("L", "vwy", -52),
    ("L", "U", -18),
    ("L", "’”'\"", -100),
    ("L", "OQCG", -37),
    ("L", "oec", -12),
    ("T", "acdegmnopqrsuvwxyzæœø", -73),
    ("T", "COGQ", -24),
    ("T", ".,…", -94),
    ("T", "-–—", -60),
    ("T", ":;", -40),
    ("VY", "aeocdgqsæœø", -64),
    ("VY", "mnpruxz", -32),
    ("VYW", "OCGQ", -24),
    ("W", "aeocdgqsæœø", -40),
    ("OD", "TVWXY", -23),
    ("VWY", ".,…", -89),
    ("VWY", "-–—", -48),
    ("VWY", ":;", -33),
    ("F", ".,…", -80),
    ("F", "A", -50),
    ("F", "aeo", -22),
    ("P", ".,…", -89),
    ("P", "A", -54),
    ("P", "aoe", -19),
    ("KXk", "COGQ", -28),
    ("KXk", "eocdq", -20),
    ("R", "TVWY", -18),
    ("r", ".,…", -69),
    ("r", "aocdeq", -12),
    ("vwy", ".,…", -56),
    ("vwy", "aocdeq", -12),
    ("aocdeq", "vwy", -12),
    ("‘“", "aocdegqs", -22),
    ("f", ".,…", -36),
    (".,…", "’”", -62),
    (".,…", "TVWY", -83),
    ("-–—", "TVWY", -56),
)


class Edges(BasePen):
    """Conservative horizontal envelopes, sampled after conversion to TrueType curves."""

    step = 14

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.l = {}
        self.r = {}

    def _moveTo(self, point):
        self.start = self.point = point

    def _lineTo(self, point):
        a, b = self.point
        x, y = point
        self.point = point
        if b > y:
            a, b, x, y = x, y, a, b
        step = self.step
        for k in range(int(b // step), int(y // step) + 1):
            if y == b:
                u, v = a, x
            else:
                slope = (x - a) / (y - b)
                u = a + slope * (max(k * step, b) - b)
                v = a + slope * (min((k + 1) * step, y) - b)
            self.l[k] = min(u, v, self.l.get(k, 1e6))
            self.r[k] = max(u, v, self.r.get(k, -1e6))

    def _qCurveToOne(self, control, end):
        a, b = self.point
        u, v = control
        x, y = end
        for t in (0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1):
            f = 1 - t
            self._lineTo((a * f * f + 2 * u * t * f + x * t * t, b * f * f + 2 * v * t * f + y * t * t))

    def _closePath(self):
        self._lineTo(self.start)


def kerning(d, font):
    """Catch collisions, including italic overhang and letters with high marks."""
    table = {
        (l, r): round(k * (0.85 if d.serif else 0.79 if d.display else 1))
        for left, right, k in KERN
        for l in left
        for r in right
    }
    glyphs = font.getGlyphSet()
    names = {chr(cp): name for cp, name in font.getBestCmap().items() if not chr(cp).isspace()}
    bases = {c: normalize("NFD", c)[0] for c in names}
    edges = {}
    for ch, name in names.items():
        pen = Edges(glyphs)
        glyphs[name].draw(pen)
        advance = glyphs[name].width
        right = {
            j: advance - max(pen.r.get(k, -1e6) for k in (j - 1, j, j + 1))
            for j in range(min(pen.r) - 1, max(pen.r) + 2)
        }
        edges[ch] = (pen.l, right, min(pen.l.values()), min(right.values()))
    pairs = {}
    gap = end_margin(d)
    for a in names:
        _, right, _, far = edges[a]
        for b in names:
            left, _, near, _ = edges[b]
            value = table.get((bases[a], bases[b]), 0)
            if far + near + value < gap:
                space = min((x + right[k] for k, x in left.items() if k in right), default=1e5)
                if value + space < gap:
                    value = 4 * ceil((gap - space) / 4)
            if value:
                pairs[a, b] = value
    return pairs


def apply_kerning(d, font):
    pairs = kerning(d, font)
    # Group identical rows and columns into class pairs, including any shared
    # accent variants which need the same correction.
    cmap = font.getBestCmap()
    a = sorted({l for l, _ in pairs})
    b = sorted({r for _, r in pairs})
    left, right = {}, {}
    for ch in a:
        left.setdefault(tuple(pairs.get((ch, r), 0) for r in b), []).append(cmap[ord(ch)])
    for i, ch in enumerate(b):
        right.setdefault(tuple(row[i] for row in left), []).append(cmap[ord(ch)])
    lines = [
        f"@{side}{i} = [{' '.join(group)}];"
        for side, groups in (("L", left), ("R", right))
        for i, group in enumerate(groups.values())
    ]
    lines += ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "feature kern {"]
    for i in range(len(left)):
        for j, column in enumerate(right):
            if column[i]:
                lines.append(f"pos @L{i} @R{j} {column[i]};")
        if (i + 1) % 30 == 0 and i + 1 < len(left):
            lines.append("subtable;")
    lines.append("} kern;")
    addOpenTypeFeaturesFromString(font, "\n".join(lines))
