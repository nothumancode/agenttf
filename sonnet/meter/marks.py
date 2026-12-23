"""Accents. The two-stroke marks keep the beat of the letters, light then stressed. Marks that
sit above or below a letter are placed on it as components; a cedilla or an ogonek grows out of
its letter, so the two are merged into one outline."""

import unicodedata

from .geom import P
from .ops import combine
from .path import Path, ellipse, poly, rect
from .punct import comma_shape, dot_radius, quote_comma, wave
from .shapes import Glyph

MARKS = {}

GRAVE, ACUTE, CIRCUMFLEX, TILDE, MACRON, BREVE, DOT, DIAERESIS, RING, DOUBLE_ACUTE, CARON = (
    "\u0300", "\u0301", "\u0302", "\u0303", "\u0304", "\u0306", "\u0307", "\u0308", "\u030a", "\u030b", "\u030c",
)
COMMA_BELOW, CEDILLA, OGONEK = "\u0326", "\u0327", "\u0328"
TURNED_COMMA, APOSTROPHE = "turnedcomma", "caronalt"


def mark(name):
    def keep(fn):
        MARKS[name] = fn
        return fn

    return keep


def tall(cap):
    return 140 if cap else 164


def shifted(paths, dx, dy=0.0):
    return [p.mapped(lambda z: complex(z.real + dx, z.imag + dy)) for p in paths]


def slanted_wedge(K, H, direction):
    """Narrow at the foot, broad at the head."""
    broad, narrow = K.S * 1.08, max(K.h * 0.78, K.S * 0.46)
    run = 92
    half = run / 2
    pts = [(-half - narrow / 2, 0), (half - broad / 2, H), (half + broad / 2, H), (-half + narrow / 2, 0)]
    if direction < 0:
        pts = [(-x, y) for x, y in reversed(pts)]
    return poly(*pts)


@mark(ACUTE)
def acute(K, cap):
    return [slanted_wedge(K, tall(cap), 1)]


@mark(GRAVE)
def grave(K, cap):
    return [slanted_wedge(K, tall(cap), -1)]


@mark(DOUBLE_ACUTE)
def double_acute(K, cap):
    w = slanted_wedge(K, tall(cap), 1)
    gap = K.w(62, 76)
    return shifted([w], -gap) + shifted([slanted_wedge(K, tall(cap), 1)], gap)


def chevron(K, cap):
    H = tall(cap) * 0.92
    light, stress = max(K.h, K.t * 0.86), K.T * 0.86
    half = (146 if not K.mono else 140) + (K.T - 100) * 0.35
    drop = H * 0.50
    return poly(
        (-half, 0), (-light * 0.60, H), (stress * 0.60, H), (half, 0), (half - stress * 1.04, 0), (-4, H - drop), (-half + light * 1.08, 0)
    )


@mark(CIRCUMFLEX)
def circumflex(K, cap):
    return [chevron(K, cap)]


@mark(CARON)
def caron(K, cap):
    H = tall(cap) * 0.92
    light, stress = max(K.h, K.t * 0.86), K.T * 0.86
    half = (146 if not K.mono else 140) + (K.T - 100) * 0.35
    drop = H * 0.50
    return [
        poly(
            (-half, H), (-half + light * 1.08, H), (-4, drop), (half - stress * 1.04, H), (half, H), (stress * 0.60, 0), (-light * 0.60, 0)
        )
    ]


@mark(BREVE)
def breve(K, cap):
    H = tall(cap) * 0.82
    light, stress = max(K.h * 0.9, K.t * 0.80), K.T * 0.80
    low = max(K.hb * 0.92, 34)
    half = 138 + (K.T - 100) * 0.3
    p = Path(-half, H)
    p.vh(0, 0, 0.60).hv(half, H, 0.60)
    p.line(half - stress, H)
    p.vh((light - stress) / 2, low, 0.60).hv(-half + light, H, 0.60)
    p.close()
    return [p]


@mark(MACRON)
def macron(K, cap):
    h = max(K.h * 1.02, 40)
    half = 138 + (K.T - 100) * 0.4
    y = tall(cap) * 0.25
    return [rect(-half, y, half, y + h)]


@mark(TILDE)
def tilde(K, cap):
    w = max(K.h * 1.10, 42)
    W = 292 + (K.T - 100) * 0.6
    p = wave(K, W, 0, 40, w)
    x0, y0, x1, y1 = p.bounds()
    return [p.mapped(lambda z: complex(z.real - (x0 + x1) / 2, z.imag - y0 + tall(cap) * 0.08))]


def small_dot(K):
    return dot_radius(K) * 0.96


@mark(DOT)
def dot_above(K, cap):
    r = small_dot(K)
    y = tall(cap) * 0.16
    return [ellipse(0, y + r, r, r * 1.02)]


@mark(DIAERESIS)
def diaeresis(K, cap):
    r = small_dot(K) * 0.93
    gap = max(r + 30, K.w(82, 96))
    y = tall(cap) * 0.16
    return [ellipse(-gap, y + r, r, r * 1.02), ellipse(gap, y + r, r, r * 1.02)]


@mark(RING)
def ring(K, cap):
    r = (90 + max(0.0, K.T - 100) * 0.42) * (0.94 if cap else 1.0)
    w = min(max(K.h * 0.86, min(K.S * 0.56, 58)), r * (0.52 + (K.weight - 400) * 0.0002))
    y = 0
    return [ellipse(0, y + r, r, r), ellipse(0, y + r, r - w, r - w * 0.96)]


@mark(COMMA_BELOW)
def comma_below(K, cap):
    p = comma_shape(K, 0, 0, dot_radius(K) * 0.92, 0.86)
    x0, y0, x1, y1 = p.bounds()
    fit = min(1.0, 200 / (y1 - y0))
    return [p.mapped(lambda z: complex((z.real - (x0 + x1) / 2) * fit, (z.imag - y1) * fit - 62))]


@mark(TURNED_COMMA)
def turned_comma(K, cap):
    p = quote_comma(K, 0, 0, turned=True, r=dot_radius(K) * 0.90)
    x0, y0, x1, y1 = p.bounds()
    return [p.mapped(lambda z: complex(z.real - (x0 + x1) / 2, z.imag - y0 + 6))]


@mark(APOSTROPHE)
def apostrophe_caron(K, cap):
    """The Czech and Slovak caron beside an ascender: a short wedge, drawn from x = 0 down
    from y = 0."""
    w = K.S * (0.66 if K.mono else 0.80)
    return [poly((0, 0), (w, 0), (w * 0.62, -188), (w * 0.02, -188))]


def cedilla_shape(K):
    thick = max(K.h * 1.0, min(K.S * 0.56, 70))
    neck = max(thick * 0.9, 34)
    p = Path(-24, 14)
    p.line(neck - 14, 14)
    p.line(14, -44)
    p.curve(P(74, -38), P(112, -74), P(112, -120))
    p.curve(P(112, -180), P(54, -214), P(-22, -214))
    p.curve(P(-42, -214), P(-58, -211), P(-72, -207))
    p.line(-72, -207 + thick)
    p.curve(P(-10, -214 + thick), P(112 - thick * 1.08, -164), P(112 - thick * 1.08, -126))
    p.curve(P(112 - thick * 1.08, -92), P(20, -78), P(-30, -76))
    p.close()
    return p


def ogonek_shape(K):
    thick = max(K.h * 1.0, min(K.S * 0.58, 72))
    stem_ = max(K.S * 0.82, thick)
    p = Path(-stem_ * 0.30, 26)
    p.line(stem_ * 0.70, 26)
    p.curve(P(stem_ * 0.10, -40), P(-58 + thick, -66), P(-58 + thick, -122))
    p.curve(P(-58 + thick, -162), P(-34 + thick, -174), P(84, -150))
    p.line(84, -150 - thick * 0.96)
    p.curve(P(54, -150 - thick * 0.96 - 22), P(30, -212), P(4, -212))
    p.curve(P(-42, -212), P(-78, -180), P(-78, -126))
    p.curve(P(-78, -62), P(-stem_ * 0.30 - 14, -24), P(-stem_ * 0.30, 26))
    p.close()
    return p


# ------------------------------------------------------------------------------ spacing forms

SPACING = {
    "`": GRAVE,
    "\u00a8": DIAERESIS,
    "\u00af": MACRON,
    "\u00b4": ACUTE,
    "\u00b8": CEDILLA,
    "\u02c6": CIRCUMFLEX,
    "\u02c7": CARON,
    "\u02d8": BREVE,
    "\u02d9": DOT,
    "\u02da": RING,
    "\u02db": OGONEK,
    "\u02dc": TILDE,
    "\u02dd": DOUBLE_ACUTE,
}


def spacing_glyph(ch):
    def draw(K):
        name = SPACING[ch]
        if name == CEDILLA:
            paths = [cedilla_shape(K)]
        elif name == OGONEK:
            paths = [ogonek_shape(K)]
        else:
            paths = shifted(MARKS[name](K, False), 0, K.xh + 70)
        return Glyph(paths, "q", "q")

    return draw


SPACING_GLYPHS = {ch: spacing_glyph(ch) for ch in SPACING}


# ------------------------------------------------------------------------------ composition

# where a mark above sits, as a share of the letter's ink width
TOP = {
    "a": 0.52, "c": 0.57, "e": 0.53, "g": 0.50, "n": 0.51, "o": 0.50, "r": 0.62, "s": 0.51, "u": 0.50,
    "w": 0.50, "y": 0.50, "z": 0.51,
    "A": 0.49, "C": 0.56, "D": 0.47, "E": 0.54, "G": 0.55, "N": 0.50, "O": 0.50, "R": 0.45, "S": 0.51,
    "T": 0.50, "U": 0.50, "W": 0.50, "Y": 0.50, "Z": 0.51,
}
BELOW = {
    "c": 0.56, "C": 0.56, "s": 0.50, "S": 0.51, "g": 0.50, "G": 0.54, "k": 0.52, "K": 0.50, "n": 0.50,
    "N": 0.48, "R": 0.48, "T": 0.50,
}
ON_STEM = {"i", "\u0131", "l", "I", "L"}


def stem_centre(K, ch):
    if ch in ("I", "L"):
        if ch == "I" and K.mono:
            return 180.0
        return K.S * 1.05 / 2
    return K.S / 2


def top_x(K, ch, bounds, anchor=None):
    if anchor is not None:
        return anchor
    if ch in ON_STEM:
        return stem_centre(K, ch)
    x0, _, x1, _ = bounds
    return x0 + (x1 - x0) * TOP.get(ch, 0.5)


def below_x(K, ch, bounds, anchor=None):
    x0, _, x1, _ = bounds
    if anchor is not None:
        return anchor
    if ch in ON_STEM:
        return stem_centre(K, ch)
    if ch == "r":
        return K.t * 0.5 + 16
    if ch == "t":
        return x0 + (x1 - x0) * 0.56
    if ch == "L":
        return x0 + (x1 - x0) * 0.45
    return x0 + (x1 - x0) * BELOW.get(ch, 0.5)


def ogonek_x(K, ch, bounds, anchor=None):
    x = free_ogonek_x(K, ch, bounds, anchor)
    return min(x, bounds[2] - 84) if K.mono and ch == "A" else x


def free_ogonek_x(K, ch, bounds, anchor):
    x0, _, x1, _ = bounds
    if K.italic and ch in ("a", "u", "i"):
        return x1 - 44
    if anchor is not None and ch in ON_STEM:
        return anchor + 8
    if ch == "a":
        return x1 - K.T * 0.55 - (26 if K.serif else 0)
    if ch == "A":
        return x1 - K.T * 0.62 - (30 if K.serif else 0)
    if ch == "e":
        return x0 + (x1 - x0) * 0.62
    if ch == "E":
        return x1 - 92
    if ch == "u":
        return x1 - K.T * 0.50 - (20 if K.serif else 0)
    if ch == "U":
        return x0 + (x1 - x0) * 0.54
    return stem_centre(K, ch) + 8


def ascender_right(K, paths):
    return max(z.real for p in paths for z in p.points(12) if z.imag > K.xh + 60)


class Composite:
    """A letter assembled from a base and marks. `base` is a character; `joined` holds merged
    contours when a mark has to grow out of the letter; `marks` are (name, x, y, capital)."""

    def __init__(self, base):
        self.base = base
        self.joined = None
        self.marks = []
        self.extra = 0.0


def compose(K, ch, table):
    parts = unicodedata.normalize("NFD", ch)
    base, accents = parts[0], parts[1:]
    cap = base.isupper()
    if base == "i" and accents[0] not in (OGONEK,):
        base = "\u0131"
    glyph_ = table[base](K)
    paths = glyph_.paths
    boxes = [p.bounds() for p in paths]
    bounds = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    made = Composite(base)
    at = glyph_.anchor
    for accent in accents:
        if accent == CARON and ch in "\u010f\u013e\u0165\u013d":
            x = ascender_right(K, paths) + (10 if K.mono else 26)
            y = K.asc if ch != "\u013d" else K.cap
            if ch in "\u013e\u013d":
                centre = stem_centre(K, base) if at is None else at
                x = centre + stem_centre(K, base) + (58 if K.serif else 34)
                if K.mono and ch == "\u013d":
                    x = centre + stem_centre(K, base) + 40
            if ch == "\u0165":
                y = K.xh + 214
                x = bounds[0] + (bounds[2] - bounds[0]) * 0.74
            made.marks.append((APOSTROPHE, x, y, False))
            if not K.mono and ch in "\u010f\u013e":
                made.extra = max(0.0, x + K.S * 0.80 - bounds[2])
        elif accent == CEDILLA and ch in "\u0122\u0136\u0137\u013b\u013c\u0145\u0146\u0156\u0157":
            made.marks.append((COMMA_BELOW, below_x(K, base, bounds, at), 0.0, cap))
        elif accent == CEDILLA and ch == "\u0123":
            made.marks.append((TURNED_COMMA, top_x(K, base, bounds, at), K.xh + 62, False))
        elif accent == CEDILLA:
            hook = shifted([cedilla_shape(K)], below_x(K, base, bounds, at) - 8, 0)
            made.joined = combine([paths, hook])
        elif accent == OGONEK:
            hook = shifted([ogonek_shape(K)], ogonek_x(K, base, bounds, at), 0)
            made.joined = combine([made.joined or paths, hook])
        elif accent == COMMA_BELOW:
            made.marks.append((COMMA_BELOW, below_x(K, base, bounds, at), 0.0, cap))
        else:
            tall_base = cap or base in "bdfhkl"
            y = (K.cap + 54) if cap else (K.asc + 46 if tall_base else K.xh + (68 if not K.mono else 72))
            x = top_x(K, base, bounds, at)
            made.marks.append((accent, x, y, cap or tall_base))
    return made
