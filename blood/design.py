"""Proportions, stroke contrast, and the common cuts at the ends of strokes."""

from dataclasses import dataclass
from math import radians, tan

from .pen import box, drop, flip, join, path, turn

#                  cap, x,   asc, desc, angle,  stem widths,       cross strokes
PROFILES = {
    "Blood": (746, 548, 758, -207, 11, (82, 116, 145, 196), (73, 99, 122, 155)),
    "Blood Mono": (704, 530, 744, -210, 8, (59, 81, 100, 130), (55, 74, 91, 115)),
    "Blood Sans": (716, 530, 750, -214, 9, (59, 83, 103, 137), (54, 75, 92, 121)),
    "Blood Serif": (694, 486, 735, -221, 11, (66, 90, 111, 145), (35, 45, 54, 71)),
}


@dataclass(frozen=True)
class Design:
    family: str
    weight: int
    italic: bool

    @property
    def index(self):
        return (300, 400, 500, 700).index(self.weight)

    @property
    def display(self):
        return self.family == "Blood"

    @property
    def mono(self):
        return self.family == "Blood Mono"

    @property
    def serif(self):
        return self.family == "Blood Serif"

    @property
    def cap(self):
        return PROFILES[self.family][0]

    @property
    def x(self):
        return PROFILES[self.family][1]

    @property
    def asc(self):
        return PROFILES[self.family][2]

    @property
    def desc(self):
        return PROFILES[self.family][3]

    @property
    def angle(self):
        return PROFILES[self.family][4] if self.italic else 0

    @property
    def lean(self):
        return tan(radians(self.angle))

    @property
    def s(self):
        return PROFILES[self.family][5][self.index]

    @property
    def h(self):
        return PROFILES[self.family][6][self.index]

    @property
    def overshoot(self):
        return 9 if self.display else 12

    @property
    def cut(self):
        return min(self.s * 0.48, 77) if self.display else min(self.s * 0.38, 45)

    @property
    def pressure(self):
        return self.choose(0.46, 0.96, 0.19, 0.34)

    def choose(self, sans, display, mono, serif):
        return display if self.display else mono if self.mono else serif if self.serif else sans

    def width(self, sans, display, mono, serif=None):
        """Optical growth around a fixed counter. Mono always has a 600-unit *advance*."""
        if self.mono:
            return mono
        base = self.choose(sans, display, mono, serif or sans)
        expansion = self.choose((-12, 0, 12, 39), (-31, 0, 26, 69), (), (-14, 0, 13, 41))
        width = base + expansion[self.index]
        # Widen the space between the Display strokes before drawing them.
        # Keeping s and h fixed opens the counters without thickening the ink.
        if self.display:
            width *= 1.025
        return round(width * (0.963 if self.italic else 1))

    def dot(self, x, y, size=None):
        w = size or self.s * 0.82 + 43
        h = w * (1.24 if self.display else 1.14)
        return drop(x - w / 2, y, x + w / 2, y + h, 0.56 if self.italic else 0.5, 0.94)

    def foot(self, x, width, y=0, *, left=True, right=True):
        """Short flared slab, with a rising outer edge like the heel of an L."""
        h, length = self.h * 0.76, self.s * 0.26 + 39
        a, b = x - length * left, x + width + length * right
        return path(
            (a, y),
            (a, y + h * 0.78),
            (x, y + h, x, y + h * 2.3),
            (x + width, y + h * 2.3),
            (x + width, y + h, b, y + h * 0.78),
            (b, y),
        )

    def stem(self, x, b, t, width=None, *, top=True, bottom=True, cap=False):
        """A rising cut on ascenders, flat alignment at cap height. Tops are cut deeper in italic."""
        w = width or self.s
        if self.serif:
            p = box(x, b, x + w, t - self.h * 0.51 if top and not cap else t)
            if top:
                if cap:
                    p = join(p, turn(self.foot(x, w), x * 2 + w, t))
                else:
                    l, h = x - self.s * 0.28 - 32, self.h
                    p = join(
                        p,
                        path(
                            (x, t - h * 2.5),
                            (x, t - h * 1.2, l, t - h * 1.16),
                            (l, t - h * 0.46),
                            (x + w, t),
                            (x + w, t - h * 2.5),
                        ),
                    )
            if bottom:
                p = join(p, self.foot(x, w, b))
            return p
        slope = self.cut * (1.24 if self.italic else 1) if top and not cap else 0
        return path((x, b), (x, t - slope), (x + w, t), (x + w, b))

    def arm(self, l, r, y, height, side="top"):
        """Rightward strokes, blade-cut in the grotesks and beaked in the serif."""
        bite = min(self.cut, height * 0.5)
        if self.serif:
            d = height * 1.4 + 12
            p = path(
                (l, y),
                (l, y + height),
                (r, y + height),
                (r + 9, y - d),
                (r - 20, y - d - 4),
                (r - 35, y - 10, r - d * 0.76, y, r - d * 1.36, y),
            )
        else:
            p = path((l, y), (l, y + height), (r, y + height), (r - bite, y))
        if side == "bottom":
            return flip(turn(p, r + l, y * 2 + height), r + l)
        return p

    def bowl(self, l, b, r, t, *, inner=False):
        """The outside turns late at the top left. The inside opens into the reservoir."""
        w, h = r - l, t - b
        if inner:
            tip = self.choose(0.46, 0.52, 0.45, 0.42) - 0.08 * self.italic
            return drop(l, b, r, t, tip, self.pressure + (0.10 if self.italic and not self.display else 0))
        top = self.choose(0.62, 0.76, 0.72, 0.54)
        bottom = self.choose(0.58, 0.72, 0.65, 0.54)
        apex = 0.50 - 0.046 * self.italic
        cx, cy, a = (l + r) / 2, (t + b) / 2, l + apex * w
        return path(
            (a, t),
            (a + w * 0.5 * top, t, r, cy + h * 0.5 * top, r, cy),
            (r, cy - h * 0.5 * bottom, cx + w * 0.5 * bottom, b, cx, b),
            (cx - w * 0.5 * bottom, b, l, cy - h * 0.5 * bottom, l, cy),
            (l, cy + h * 0.5 * top, a - w * 0.5 * top, t, a, t),
        )
