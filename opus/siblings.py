"""Draw, space and assemble the practical voices: Opus Mono, Opus Sans and Opus Serif."""

import pathops

import accents
import pen
from pen import Stroke, union
from voices import Voice

UPRIGHT_ONLY = set("+−=±×÷<>¬~^←↑→↓|¦_")
SPACE_CHARS = {" ", "\xa0"}


def ink_of(g):
    parts = [p.outline() if isinstance(p, Stroke) else p for p in g.parts]
    return pen.clean(union(parts)) if parts else pathops.Path()


def strip(y0, y1, x0=-2000, x1=4000):
    return pen._polygon([complex(x0, y0), complex(x1, y0), complex(x1, y1), complex(x0, y1)])


def ink_right(ink, y0, y1):
    return pathops.op(ink, strip(y0, y1), pathops.PathOp.INTERSECTION).bounds[2]


def ink_left(ink, y0, y1):
    return pathops.op(ink, strip(y0, y1), pathops.PathOp.INTERSECTION).bounds[0]


def lift_clear(base, mk, gap):
    """Raise a mark until it keeps at least gap units of white from its letter."""
    for _ in range(40):
        probe = mk.transform(1, 0, 0, 1, 0, -gap)
        if pathops.op(base, probe, pathops.PathOp.INTERSECTION).area == 0:
            return mk
        mk = mk.transform(1, 0, 0, 1, 0, 4)
    return mk


def tables():
    import capitals
    import extras
    import letters
    import signs
    return {**letters.GLYPHS, **capitals.GLYPHS, **signs.GLYPHS, **extras.GLYPHS}


def fit_cell(ink, cell, ch):
    """Mono: ink that would leave the cell is centred, and if it is still too wide (a slanted M,
    Æ or ď), narrowed about its centre just enough to keep a margin from its neighbours."""
    margin = 0 if ch in "_—" else 8
    x0, _, x1, _ = ink.bounds
    if x0 >= 0 and x1 <= cell:
        return ink, 1.0, 0.0
    if x1 - x0 <= cell - 2 * margin:
        offset = round((cell - x1 - x0) / 2)
        return ink.transform(1, 0, 0, 1, offset, 0), 1.0, offset
    scale = (cell - 2 * margin) / (x1 - x0)
    offset = margin - scale * x0
    return ink.transform(scale, 0, 0, 1, offset, 0), scale, offset


class Sibling:
    """One style of one voice."""

    def __init__(self, kind, weight, italic):
        self.P = Voice(kind, weight, italic)
        self.italic = italic
        self.table = tables()
        if italic:
            import cursive
            self.table.update(cursive.GLYPHS)
        self.glyphs = {}
        self.anchors = {}

    def affine(self, on=True):
        if self.italic and on:
            pen.set_affine(1.0, self.P.tan, self.P.xh / 2)
        else:
            pen.set_affine()

    def ref_shift(self, ch, y):
        if not self.italic or ch in UPRIGHT_ONLY:
            return 0.0
        return self.P.tan * (y - self.P.xh / 2)

    def base(self, ch):
        P = self.P
        self.affine(ch not in UPRIGHT_ONLY)
        try:
            g = self.table[ch](P)
            ink = ink_of(g)
        finally:
            pen.set_affine()
        tall = ch.isupper() or ch.isdigit()
        y = P.cap / 2 if tall else P.xh / 2
        if P.mono:
            if not g.parts:
                self.anchors[ch] = P.cell / 2
                return P.cell, ink
            if ch.isalpha():
                mid = (g.left + g.right) / 2 + self.ref_shift(ch, y)
            else:
                mid = (ink.bounds[0] + ink.bounds[2]) / 2
            shift = round(P.cell / 2 - mid)
            x0, _, x1, _ = ink.bounds
            if x1 - x0 <= P.cell:
                shift = min(max(shift, -round(x0)), round(P.cell - x1))
            anchor = g.anchor if g.anchor is not None else (g.left + g.right) / 2
            ink, scale, offset = fit_cell(ink.transform(1, 0, 0, 1, shift, 0), P.cell, ch)
            self.anchors[ch] = (anchor + shift) * scale + offset
            return P.cell, ink
        if g.width is not None and g.sb == (0, 0):
            if g.parts:
                left, right = g.left + self.ref_shift(ch, y), g.right + self.ref_shift(ch, y)
                shift = round((g.width - (right - left)) / 2 - left)
                x0, _, x1, _ = ink.bounds
                room = 12
                if x0 + shift < room:
                    shift = round(room - x0)
                elif x1 + shift > g.width - room:
                    shift = round(g.width - room - x1)
                ink = ink.transform(1, 0, 0, 1, shift, 0)
                self.anchors[ch] = (g.left + g.right) / 2 + shift
            else:
                self.anchors[ch] = g.width / 2
            return round(g.width), ink
        left = g.left + self.ref_shift(ch, y)
        right = g.right + self.ref_shift(ch, y)
        shift = round(g.sb[0] * P.U - left)
        advance = round(right + shift + g.sb[1] * P.U)
        anchor = g.anchor if g.anchor is not None else (g.left + g.right) / 2
        self.anchors[ch] = anchor + shift
        return advance, ink.transform(1, 0, 0, 1, shift, 0)

    def mark(self, code, y, cap=False):
        self.affine()
        try:
            return accents.MARKS[code](self.P, y, cap)
        finally:
            pen.set_affine()

    def composite(self, ch):
        P = self.P
        base, codes = accents.decompose(ch)
        if base == "i" and any(c in accents.ABOVE for c in codes):
            base = "ı"
        adv, ink = self.glyphs[base]
        x = self.anchors[base]
        cap = base.isupper()
        parts = [ink]
        for code in codes:
            if code == 0x030C and base in "dlLt":
                top = {"d": P.asc, "l": P.asc, "L": P.cap, "t": P.xh + 0.22 * P.xh}[base]
                if base == "t":
                    edge = ink_right(ink, top - 70, top + 20)
                else:
                    edge = ink_right(ink, top - 150, top - 40)
                self.affine()
                try:
                    mk = accents.apostrophe_caron(P, 0, top)
                finally:
                    pen.set_affine()
                left = mk.bounds[0]
                gap = (30 if not P.mono else 20) + P.grow * 0.2
                mk = mk.transform(1, 0, 0, 1, round(edge + gap - left), 0)
                parts.append(lift_clear(ink, mk, 30))
                continue
            if code == 0x0327 and base in "GKLNgklnr":
                code = 0x0326
            if code in accents.ABOVE:
                tall = base in "bdhklł"
                top = P.cap if cap else (P.asc if tall else P.xh)
                gap = 56 if cap else (40 if tall else 0.17 * P.xh + 8)
                mk = self.mark(code, top + gap, cap or tall)
                mk = lift_clear(ink, mk.transform(1, 0, 0, 1, round(x), 0), 34 if cap else 30)
                mk = mk.transform(1, 0, 0, 1, -round(x), 0)
            elif code == 0x0328:
                left, right = ink_left(ink, -4, 36), ink_right(ink, -4, 36)
                stroke = P.SC if cap else P.S
                attach = left + 0.62 * (right - left) if base == "E" else right - stroke * 0.5
                mk = self.mark(code, 0)
                mk = mk.transform(1, 0, 0, 1, attach - x, 0)
            elif code == 0x0326 and base == "g":
                mk = self.mark(0x0326, 0)
                mk = mk.transform(-1, 0, 0, -1, 0, P.xh + 0.17 * P.xh + 8)
            else:
                mk = self.mark(code, 0)
            parts.append(mk.transform(1, 0, 0, 1, round(x), 0))
        ink = pen.clean(union(parts))
        if P.mono:
            ink = fit_cell(ink, P.cell, ch)[0]
        return adv, ink

    def spacing_mark(self, ch):
        code = accents.SPACING[ch]
        P = self.P
        y = P.xh + 0.17 * P.xh + 8 if code in accents.ABOVE else 0
        mk = self.mark(code, y)
        left, _, right, _ = mk.bounds
        if P.mono:
            return P.cell, mk.transform(1, 0, 0, 1, round(P.cell / 2 - (left + right) / 2), 0)
        sb = P.U * 0.7
        advance = round(right - left + 2 * sb)
        return advance, mk.transform(1, 0, 0, 1, round(sb - left), 0)

    def draw(self, chars, strict=True):
        bases = [c for c in chars if accents.decompose(c) is None or c in self.table]
        for ch in bases + ["ı"]:
            if ch in accents.SPACING and ch not in self.table:
                self.glyphs[ch] = self.spacing_mark(ch)
            elif ch == "\xa0":
                continue
            elif ch in self.table:
                self.glyphs[ch] = self.base(ch)
            elif strict:
                raise KeyError(ch)
        if " " in self.glyphs:
            self.glyphs["\xa0"] = self.glyphs[" "]
        for ch in chars:
            if ch not in self.glyphs:
                dec = accents.decompose(ch)
                if dec and dec[0] in self.glyphs:
                    self.glyphs[ch] = self.composite(ch)
                elif strict:
                    raise KeyError(ch)
        return self.glyphs


TABULAR = {"sans": "0123456789"}


def pairs(kind, italic):
    """Designed kerning for Sans and Serif: the Opus pair list, scaled to each voice's fit."""
    import kern
    rows = kern.italic_pairs() if italic else kern.upright_pairs()
    f = {"sans": 0.8, "serif": 0.95}[kind]
    return [(a, b, round(v * f)) for a, b, v in rows]
