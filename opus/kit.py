"""The shared drawing vocabulary: stems with an attack and a release, arches, bowls."""

from dataclasses import dataclass, field
from math import atan2, cos, radians, sin, tan

import pathops

from pen import C, Skel, Stroke, cut, ellipse, halfplane, polar, shape, union


@dataclass
class Glyph:
    parts: list
    left: float
    right: float
    sb: tuple = (1.0, 1.0)
    width: float = None
    anchor: float = None


def letter(P, ch, **kw):
    """The current style's drawing of a letter: the cursive one in the italic."""
    import roman
    if P.italic:
        import italic
        if ch in italic.GLYPHS:
            return italic.GLYPHS[ch](P, **kw)
    return roman.GLYPHS[ch](P, **kw)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


class Kit:
    def __init__(self, P):
        self.P = P

    def flare(self, start=False, end=True, amount=None, length=None):
        P = self.P
        amount = 0.11 if amount is None else amount
        L = length or P.xh * 0.42

        def mod(d0, d1):
            v = 1.0
            if start and d0 < L:
                v += amount * (1 - d0 / L) ** 2
            if end and d1 < L:
                v += amount * (1 - d1 / L) ** 2
            return v
        return mod

    def taper(self, start=0.0, end=0.0, length=None, base=None):
        L = length or self.P.xh * 0.3

        def mod(d0, d1):
            v = 1.0
            if start and d0 < L:
                v *= 1 - start * (1 - smooth(d0 / L))
            if end and d1 < L:
                v *= 1 - end * (1 - smooth(d1 / L))
            return v
        return mod

    def attack(self, x, top, w=None, depth=None, spur=None, angle=None):
        """The head of a stem: a sharp spur on the left, cut at the pen angle."""
        P = self.P
        w = w or P.S
        sp = spur if spur is not None else 0.36 * w + 8
        a = angle if angle is not None else P.angle
        xl = x - w / 2
        tip = C(xl - sp, top + 5)
        D = depth or (0.9 * w + 30)
        slope = tan(radians(a))
        right = C(x + w, tip.imag - (x + w - tip.real) * slope)
        wedge = shape([
            (tip.real, tip.imag), (right.real, right.imag), (x + w / 2 - 1, top - D * 1.2), (xl + 2, top - D),
            ("c", (xl - sp * 0.12, top - D * 0.42), (tip.real + sp * 0.36, tip.imag - D * 0.16), (tip.real, tip.imag)),
        ])
        return wedge, (tip, -a)

    def spur(self, x, edge, down, length, base, lean=0.0, right=True):
        """A wedge hanging from the end of an arm, cut square at x."""
        d = -1 if down else 1
        s = 1 if right else -1
        tip = (x + s * lean, edge + d * length)
        inner = (x - s * base, edge)
        return shape([
            (x, edge - d * 3), (tip[0], tip[1]),
            ("c", (x - s * base * 0.18, edge + d * length * 0.42), (x - s * base * 0.58, edge + d * 2), inner),
            (inner[0], edge - d * 3),
        ])

    def turn_reach(self, w=None, turn=None):
        t = turn or {}
        w = w or self.P.S
        return t.get("reach", 0.5 * w + 74)

    def stem(self, x, top, bottom, head="attack", foot="flat", w=None, flare=None, turn=None, nib=None):
        """A vertical stroke centred on x. Head: attack, flat, ('cut', angle) or None.
        Foot: flat (slightly flared), turn (the release) or None."""
        P = self.P
        nib = nib or P.nib
        w = w or P.S
        f = 0.07 if flare is None else flare
        parts = []
        cuts = []
        y0 = top + (90 if head else 0)
        sk = Skel(x, y0)
        if foot == "turn":
            t = turn or {}
            reach = self.turn_reach(w, t)
            rise = t.get("rise", 0.12 * P.xh)
            low = bottom - P.ov * 0.7
            hb = nib.width(0) / 2
            knee = bottom + t.get("knee", 0.2 * P.xh + w * 0.3)
            bx = x + w * 0.5 + 30
            sk.line(x, knee)
            sk.to(bx, low + hb, -90, 0, 0.6, 0.62)
            sk.to(x + w * 0.5 + reach, bottom + rise, 0, t.get("exit", 42), 0.55, 0.5)
            end = ("cut", t.get("cut", P.angle + 90))
            mod = self.flare(start=True, end=False, amount=f) if head == "flat" else None
            st = Stroke(sk, nib, start=None, end=end, mod=mod)
        else:
            sk.line(x, bottom)
            mod = self.flare(start=head == "flat", end=foot == "flat", amount=f, length=P.xh * 0.3)
            st = Stroke(sk, nib, start=None, end=("cut", 0) if foot == "flat" else None, mod=mod,
                        width=lambda d, a, b: w)
        parts.append(st)
        if head == "attack":
            wedge, line = self.attack(x, top, w)
            parts.append(wedge)
            cuts.append(line)
        elif head == "flat":
            cuts.append((C(x, top), 0))
        elif isinstance(head, tuple) and head[0] == "cut":
            cuts.append((C(x, top), head[1]))
        ink = union(parts)
        for point, angle in cuts:
            ink = cut(ink, point, angle, C(x, top - 300))
        return ink

    def beak(self, start=True, amount=0.62, length=None):
        """A terminal under pressure: the stroke swells into its cut, like an accent."""
        L = length or (self.P.S * 0.55 + 34)

        def mod(d0, d1):
            d = d0 if start else d1
            return 1 + amount * (1 - d / L) ** 2 if d < L else 1.0
        return mod

    def both(self, *mods):
        def mod(d0, d1):
            v = 1.0
            for m in mods:
                v *= m(d0, d1)
            return v
        return mod

    def dot(self, x, y, r=None):
        """A tittle like a struck note head: an oval tilted to the pen angle."""
        P = self.P
        r = r or (0.62 * P.S + 22)
        return ellipse((x, y), r * 0.6, r * 0.5, rotate=P.angle + 4)
