"""Draw one style: every glyph finished (worn, then cut) and fitted."""

import unicodedata

from . import glyph, marks
from .fit import Profile
from .geom import incise, soften, tidy
from .kit import Kit
from .pen import contours_of, minus, path_of, union

MONO_ADVANCE = 600
NEUTRAL = set("*+−-=±×÷<>¬~^←↑→↓|¦_—–≠≤≥≈∞%‰")


class Drawn:
    def __init__(self, advance, contours, top=None, profile=None, bottom=None):
        self.advance, self.contours, self.top, self.profile, self.bottom = advance, contours, top, profile, bottom

    def moved(self, dx):
        return [[tuple(z + dx for z in seg) for seg in c] for c in self.contours]


def finish(K, g):
    """Join the parts, wear the convex corners, then cut the concave ones."""
    ink = union(g.parts)
    for cutter in g.cut:
        ink = minus(ink, cutter)
    contours = tidy(contours_of(ink))
    if g.raw:
        return contours
    if g.soft and K.soft:
        contours = soften(contours, K.soft, skip=g.sharp)
    if g.knife and K.knife:
        contours = incise(contours, K.knife, K.mouth, least=115)
    return clean(contours)


def clean(contours):
    """Discard minute loops from the joins, not legitimate counters or punctuation."""
    return [c for c in tidy(contours, 0.3) if path_of([c]).area >= 500]


def zone_of(K, ch, g):
    if isinstance(g.zone, tuple):
        return g.zone
    kind = g.zone
    if kind is None:
        cat = unicodedata.category(ch)
        kind = "x" if cat == "Ll" else "cap" if cat in ("Lu", "Nd") else "own"
    if kind == "x":
        return (0, K.xh)
    if kind in ("cap", "fig"):
        return (0, K.cap)
    return None


class Face:
    def __init__(self, family, weight, italic):
        self.K = Kit(family, weight, italic)
        self.upright = Kit(family, weight, False) if italic else self.K
        self.table = dict(glyph.ROMAN)
        if italic:
            self.table.update(glyph.ITALIC)
        self.glyphs = {}

    def base(self, ch):
        K = self.upright if ch in NEUTRAL or self.K.mono and ch in "()[]{}" else self.K
        g = self.table[ch](K, ch)
        contours = finish(K, g)
        if ch in "Ss":
            y = K.cap if ch == "S" else K.xh
            lo, hi = path_of(contours).bounds[1::2]
            factor = (y + 2 * K.ov) / (hi - lo)
            contours = contours_of(path_of(contours).transform(scaleY=factor, translateY=-K.ov - lo * factor))
        prof = Profile(contours, K.shear, K.pivot)
        zone = zone_of(K, ch, g)
        if zone is None:
            ys = [k * 10 for k in prof.rows] or [0]
            zone = (max(min(ys), K.desc), min(max(ys), K.asc))
        if not prof.rows:
            return Drawn(g.adv or 250, contours)
        measured = prof.bearing_offsets(zone[0], zone[1], K.depth * K.xh)
        if measured is None:
            measured = prof.bearing_offsets(prof.rows[0] * 10, prof.rows[-1] * 10, K.depth * K.xh)
        lo, hi, l, r = measured
        cap = zone[1] > K.xh + 1
        base = K.base * (1.16 if cap else 1.0)
        xs = [z.real for c in contours for seg in c for z in seg]
        xmin, xmax = min(xs), max(xs)
        if K.mono or g.adv is not None:
            adv = MONO_ADVANCE if K.mono else g.adv
            if g.lsb is not None:
                shift = g.lsb - xmin
            else:
                # optical centring: the same white on both sides, as the proportional fit would leave
                shift = (adv - (hi - lo) + (r - l)) / 2 - lo
            if K.mono:
                room = 6
                shift = max(shift, room - xmin)
                shift = min(shift, adv - room - xmax) if xmax - xmin <= adv - 2 * room else (adv - (xmin + xmax)) / 2
        else:
            shift = base * g.sb[0] - l - lo
            adv = hi + shift + base * g.sb[1] - r
            if not K.italic:
                if xmin + shift < 4:
                    extra = 4 - (xmin + shift)
                    shift += extra
                    adv += extra
                adv = max(adv, xmax + shift + 4)
        shift, adv = round(shift), round(adv)
        top = None if g.top is None else g.top + shift
        d = Drawn(adv, contours, top, prof, None if g.bottom is None else g.bottom + shift)
        d.contours = d.moved(shift)
        d.shift, d.zone, d.lo, d.hi = shift, zone, lo + shift, hi + shift
        return d

    def band_centre(self, d, y0, y1):
        """Middle of the ink between two heights, in the leaned outline."""
        rows = [k for k in d.profile.band(y0, y1) if k in d.profile.left]
        if not rows:
            return None
        K = self.K
        lo = min(d.profile.left[k] + K.shear * (k * 10 - K.pivot) for k in rows)
        hi = max(d.profile.right[k] + K.shear * (k * 10 - K.pivot) for k in rows)
        return (lo + hi) / 2 + d.shift, lo + d.shift, hi + d.shift

    def composite(self, ch):
        K = self.K
        base, codes = marks.decompose(ch)
        if base in "ij" and any(c in marks.ABOVE for c in codes):
            base = {"i": "ı", "j": "ȷ"}[base]
        if base not in self.glyphs:
            self.glyphs[base] = self.base(base)
        d = self.glyphs[base]
        cap = base.isupper()
        tall = base in "bdhklł"
        top = K.cap if cap else K.asc if tall else K.xh
        gap = K.xh * (0.135 if not cap else 0.102)
        parts = [path_of(d.contours)]
        for code in codes:
            if code == 0x030C and base in "dlLt":
                edge_top = {"d": K.asc, "l": K.asc, "L": K.cap, "t": K.xh * 1.27}[base]
                band = self.band_centre(d, edge_top - K.xh * 0.22, edge_top)
                x = band[2] + K.S * 0.34 - K.shear * (edge_top - K.pivot)
                parts.append(marks.apostrophe(K, x, edge_top + (K.xh * 0.02 if base != "t" else K.xh * 0.14)))
                continue
            if code == 0x0327 and base in "GKLNRgklnrSsTt" and ch not in "ŞşŢţ":
                code = 0x0326
            if code == 0x0326 and base == "g":
                band = self.band_centre(d, K.xh * 0.75, K.xh)
                mk = marks.commaturned(_Raised(K, K.xh + gap))
                parts.append(mk.transform(1, 0, 0, 1, band[0] - K.shear * (K.xh - K.pivot), 0))
                continue
            if code in marks.ABOVE:
                if d.top is not None:
                    x = d.top + K.shear * (top - K.pivot)
                else:
                    x = self.band_centre(d, top - (K.cap if cap else K.xh) * 0.22, top)[0]
                x -= K.shear * (top - K.pivot)
                # the mark is drawn about x = 0, lifted, then leaned with the letter
                mk = marks.MARKS[code](_Raised(K, top + gap), cap or tall)
                parts.append(mk.transform(1, 0, 0, 1, x, 0))
            else:
                lo = self.band_centre(d, -6, K.xh * 0.08)
                if code == 0x0328:
                    x = lo[2] - K.S * 0.42
                    if base in "eE":
                        x = lo[1] + (lo[2] - lo[1]) * 0.66
                    elif base in "uU":
                        x = (
                            lo[1]
                            + (lo[2] - lo[1]) * (0.5 if base == "U" else 1.0)
                            - (K.S * 0.42 if base == "u" else 0)
                        )
                else:
                    x = lo[0]
                x += K.shear * K.pivot
                mk = marks.MARKS[code](_Raised(K, 0), cap)
                parts.append(mk.transform(1, 0, 0, 1, x, 0))
        ink = union(parts)
        contours = clean(contours_of(ink))
        out = Drawn(d.advance, contours, d.top, Profile(contours, K.shear, K.pivot))
        out.shift, out.zone, out.lo, out.hi = 0, d.zone, d.lo, d.hi
        return out

    def spacing_mark(self, ch):
        K = self.K
        code = marks.SPACING[ch]
        y = K.xh + K.xh * 0.115 if code in marks.ABOVE else 0
        mk = marks.MARKS[code](_Raised(K, y), False)
        contours = clean(contours_of(union([mk])))
        xs = [z.real for c in contours for seg in c for z in seg]
        if K.mono:
            adv = MONO_ADVANCE
            shift = (adv - (min(xs) + max(xs))) / 2
        else:
            sb = K.base * 0.7
            shift = sb - min(xs)
            adv = max(xs) + shift + sb
        d = Drawn(round(adv), contours, None, None)
        d.contours = d.moved(round(shift))
        d.profile = Profile(d.contours, K.shear, K.pivot)
        d.shift, d.zone, d.lo, d.hi = 0, None, min(xs) + shift, max(xs) + shift
        return d

    def draw(self, chars):
        K = self.K
        for ch in chars:
            if ch in (" ", "\xa0"):
                self.glyphs[ch] = Drawn(
                    MONO_ADVANCE if K.mono else round(K.xh * (0.5 if not K.display else 0.46)), []
                )
            elif ch in self.table:
                if ch not in self.glyphs:
                    self.glyphs[ch] = self.base(ch)
            elif ch in marks.SPACING:
                self.glyphs[ch] = self.spacing_mark(ch)
        for ch in chars:
            if ch not in self.glyphs and marks.decompose(ch):
                self.glyphs[ch] = self.composite(ch)
        return {ch: self.glyphs[ch] for ch in chars if ch in self.glyphs}


class _Raised:
    """A view of the kit whose shapes are lifted by dy before they lean, so a mark is sheared
    at the height where it will sit."""

    def __init__(self, K, dy):
        self.__dict__.update(K.__dict__)
        self._K, self._dy = K, dy
        self.pivot = K.pivot - dy

    def __getattr__(self, name):
        return getattr(self._K, name)

    def lean(self, shape_):
        K = self._K
        shape_ = shape_.transform(1, 0, 0, 1, 0, self._dy)
        return K.lean(shape_)

    def stroke(self, sk, width=None, start=None, end=None, closed=False):
        from .pen import Stroke

        K = self._K
        segs = [tuple(z + complex(0, self._dy) for z in seg) for seg in sk.segs]
        return Stroke(segs, width or K.pen(), start, end, closed, K.shear, K.pivot).outline()
