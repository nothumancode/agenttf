"""One style of one voice: every character drawn, slanted, spaced and assembled with its accents."""

import capitals
import cursive
import figures
import letters
import lower
import marks
import signs
from outline import Shape, join
from voice import Voice

# capitals stand a little further apart than the lowercase, by family
CAPITAL_FIT = {"serif": 1.30, "sans": 1.10}
UPRIGHT_ONLY = set("+−=±×÷<>¬~^←↑→↓|¦_")


def repertoire():
    """Every character Opus encodes."""
    chars = set(map(chr, range(0x20, 0x7F)))
    chars |= set(bytes(range(0xA0, 0x100)).decode("latin-1")) - {"\xad"}
    chars |= set("ĀāĂăĆćČčĒēĚěĞğĪīİıŁłŃńŇňŌōŒœŔŕŘřŚśŞşŠšŪūŸŹźŻżŽžƒˆˇ˘˙˚˜–—‘’‚“”„†‡•…‰′″‹›€™←↑→↓−")
    chars |= set(marks.EXTRA) | set("˛˝")
    return sorted(chars)


def lift_clear(base, mark, gap):
    """Raise a mark until it keeps at least gap units of white from its letter."""
    for _ in range(40):
        if not base & mark.move(0, -gap):
            break
        mark = mark.move(0, 4)
    return mark


def fit_cell(ink, cell, ch):
    """Mono: ink that would leave the cell is centred, and if it is still too wide (a slanted M,
    Æ or ď), narrowed about its centre just enough to keep a margin from its neighbours."""
    margin = 0 if ch in "_—" else 8
    x0, _, x1, _ = ink.bounds
    if x0 >= 0 and x1 <= cell:
        return ink, 1.0, 0.0
    if x1 - x0 <= cell - 2 * margin:
        offset = round((cell - x1 - x0) / 2)
        return ink.move(offset), 1.0, offset
    scale = (cell - 2 * margin) / (x1 - x0)
    offset = margin - scale * x0
    return ink.scale(scale, 1).move(offset), scale, offset


class Face:
    def __init__(self, kind, weight, italic):
        self.P = Voice(kind, weight, italic)
        self.italic = italic
        self.table = {**lower.GLYPHS, **capitals.GLYPHS, **figures.GLYPHS, **signs.GLYPHS, **letters.GLYPHS}
        if italic:
            self.table.update(cursive.GLYPHS)
        self.glyphs, self.anchors = {}, {}

    def lean(self, ink, on=True):
        return ink.slant(self.P.tan, self.P.xh / 2) if self.italic and on and ink else ink

    def base(self, ch):
        P = self.P
        g = self.table[ch](P)
        leans = ch not in UPRIGHT_ONLY
        ink = self.lean(g.shape, leans)
        tall = ch.isupper() or ch.isdigit()
        over = P.tan * ((P.cap if tall else P.xh) - P.xh) / 2 if leans else 0
        left, right = g.left + over, g.right + over
        if P.mono:
            return self.in_cell(ch, g, ink, (left + right) / 2)
        if g.width is not None and g.sb == (0, 0):
            shift = round((g.width - (right - left)) / 2 - left)
            if ink:
                x0, _, x1, _ = ink.bounds
                room = 0 if ch in "_—" else 12
                if x0 + shift < room:
                    shift = round(room - x0)
                elif x1 + shift > g.width - room:
                    shift = round(g.width - room - x1)
            self.anchors[ch] = g.anchor + shift
            return round(g.width), ink.move(shift)
        unit = P.U * (CAPITAL_FIT.get(P.kind, 1) if ch.isupper() else 1)
        shift = round(g.sb[0] * unit - left)
        self.anchors[ch] = g.anchor + shift
        return round(right + shift + g.sb[1] * unit), ink.move(shift)

    def in_cell(self, ch, g, ink, middle):
        """Mono: letters sit by their body, signs by their ink."""
        cell = self.P.cell
        if not ink:
            self.anchors[ch] = cell / 2
            return cell, ink
        x0, _, x1, _ = ink.bounds
        shift = round(cell / 2 - (middle if ch.isalpha() else (x0 + x1) / 2))
        if x1 - x0 <= cell:
            shift = min(max(shift, -round(x0)), round(cell - x1))
        ink, scale, offset = fit_cell(ink.move(shift), cell, ch)
        self.anchors[ch] = (g.anchor + shift) * scale + offset
        return cell, ink

    def gap(self, cap, tall):
        """White between a letter and the mark above it."""
        P = self.P
        return (54 if cap else 38 if tall else .165 * P.xh + (0 if P.drops else 6))

    def composite(self, ch):
        P = self.P
        base, codes = marks.decompose(ch)
        if base == "i" and any(c in marks.ABOVE for c in codes):
            base = "ı"
        advance, ink = self.glyphs[base]
        x = round(self.anchors[base])
        cap = base.isupper()
        parts = [ink]
        for code in codes:
            if code == 0x030C and base in "dlLt":
                parts.append(self.beside(base, ink))
                continue
            if code == 0x0327 and base in "GKLNgklnr":
                code = 0x0326
            if code in marks.ABOVE:
                tall = base in "bdhklł"
                top = P.cap if cap else P.asc if tall else P.xh
                mark = self.lean(marks.MARKS[code](P, top + self.gap(cap, tall), cap or tall)).move(x)
                mark = lift_clear(ink, mark, 34 if cap else 30)
            elif code == 0x0328:
                left, right = ink.span(-4, 36)
                stroke = P.C if cap else P.S
                attach = left + .64 * (right - left) if base == "E" else right - stroke * (.62 if P.drops else .5)
                mark = marks.MARKS[code](P, 0).move(attach)
            elif code == 0x0326 and base == "g":
                mark = self.lean(marks.MARKS[code](P, 0).turn(0, 0).move(0, P.xh + 24)).move(x)
                mark = lift_clear(ink, mark, 40)
            else:
                mark = self.lean(marks.MARKS[code](P, 0)).move(x)
            parts.append(mark)
        ink = join(*parts)
        if P.mono:
            ink = fit_cell(ink, P.cell, ch)[0]
        return advance, ink

    def beside(self, base, ink):
        """The caron that stands beside the head of d, l, L and t."""
        P = self.P
        top = {"d": P.asc, "l": P.asc, "L": P.cap, "t": P.xh * 1.26}[base]
        edge = ink.span(top - 150, top - 30) if base != "t" else ink.span(top - 60, top)
        mark = self.lean(marks.apostrophe_caron(P, top, P.xh + 30 if base == "t" else None))
        gap = (30 if not P.mono else 18) + P.grow * .15
        return lift_clear(ink, mark.move(round(edge[1] + gap - mark.bounds[0])), 26)

    def spacing_mark(self, ch):
        P = self.P
        code = marks.SPACING[ch]
        ink = self.lean(marks.MARKS[code](P, P.xh + self.gap(False, False) if code in marks.ABOVE else 0))
        left, _, right, _ = ink.bounds
        if P.mono:
            return P.cell, ink.move(round(P.cell / 2 - (left + right) / 2))
        side = P.U * .7
        return round(right - left + 2 * side), ink.move(round(side - left))

    def draw(self, chars=None):
        chars = repertoire() if chars is None else chars
        for ch in [*chars, "ı"]:
            if ch in marks.SPACING and ch not in self.table:
                self.glyphs[ch] = self.spacing_mark(ch)
            elif ch in self.table:
                self.glyphs[ch] = self.base(ch)
            elif marks.decompose(ch) is None and ch != "\xa0":
                raise KeyError(ch)
        self.glyphs["\xa0"] = self.glyphs[" "]
        for ch in chars:
            if ch not in self.glyphs:
                self.glyphs[ch] = self.composite(ch)
        self.glyphs = {ch: (advance, ink.tidy() if ink else ink) for ch, (advance, ink) in self.glyphs.items()}
        return self.glyphs
