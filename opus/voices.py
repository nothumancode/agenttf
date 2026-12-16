"""The three practical Opus voices: Mono, Sans and Serif, each from one set of rules.

Opus speaks with a broad nib. The siblings keep three of its ideas and use them with
restraint: the counter turned to the pen angle, the pen-cut terminal and the turned
release at the foot. Each voice sets its own contrast, proportions and finishing.
"""

from copy import copy
from dataclasses import dataclass
from math import radians, tan

from pen import Nib

KINDS = ("mono", "sans", "serif")
CELL = 600
SLANT = 9

# lowercase stem, capital stem, thinnest stroke for each weight
STEMS = {
    "mono": {300: (68, 70, 56), 400: (84, 87, 68), 500: (100, 104, 80), 700: (128, 133, 100)},
    "sans": {300: (70, 74, 60), 400: (86, 92, 72), 500: (102, 109, 84), 700: (134, 143, 106)},
    "serif": {300: (72, 78, 33), 400: (88, 96, 37), 500: (104, 113, 41), 700: (136, 148, 49)},
}

METRICS = {
    "mono": dict(xh=530, cap=690, asc=750, desc=-230, ov=10),
    "sans": dict(xh=530, cap=700, asc=750, desc=-220, ov=10),
    "serif": dict(xh=490, cap=680, asc=740, desc=-240, ov=12),
}

# nib angle upright / italic, pressure upright / italic
PEN = {
    "mono": (10, 16, 0.0, 0.0),
    "sans": (10, 16, 0.0, 0.0),
    "serif": (20, 28, 0.03, 0.08),
}

# the n counter at Regular, and how much of each added unit of stem it gives up
COUNTER = {"mono": None, "sans": 262, "serif": 236}
UNIT = {"mono": 0, "sans": 64, "serif": 54}


@dataclass
class Voice:
    kind: str
    weight: int
    italic: bool

    def __post_init__(self):
        S, SC, H = STEMS[self.kind][self.weight]
        if self.italic:
            S, SC = S * 0.96, SC * 0.96
        self.S, self.SC, self.H = S, SC, H
        for key, value in METRICS[self.kind].items():
            setattr(self, key, value)
        up, it, press_up, press_it = PEN[self.kind]
        self.angle = it if self.italic else up
        self.press = press_it if self.italic else press_up
        self.slant = SLANT if self.italic else 0
        self.mono = self.kind == "mono"
        self.sans = self.kind == "sans"
        self.serif = self.kind == "serif"
        self.base = STEMS[self.kind][400][0]
        self.grow = S - self.base * (0.96 if self.italic else 1.0)
        self.fig = round(self.cap * (0.96 if self.serif else 1.0))
        self.axis = round(self.xh / 2 + (64 if self.serif else 44))
        self.cell = CELL
        self.U = UNIT[self.kind] * (1 - 0.0016 * self.grow) * (0.9 if self.italic else 1.0)
        self.nibs()

    def nibs(self):
        sl = -self.slant
        self.nib = Nib(self.S, self.H, self.angle, self.press, sl)
        self.capnib = Nib(self.SC, self.H * 1.06, self.angle, self.press, sl)
        self.fignib = Nib(self.S * 1.03, self.H * 1.03, self.angle, self.press, sl)

    @property
    def tan(self):
        return tan(radians(self.slant))

    @property
    def c(self):
        """The counter of n."""
        if self.mono:
            return self.cell - 2 * self.sb_mono - 2 * self.S
        return COUNTER[self.kind] - self.grow * 0.42 - (14 if self.italic else 0)

    @property
    def sb_mono(self):
        return 74 - self.grow * 0.22

    def heavier(self, f):
        q = copy(self)
        q.S, q.SC, q.H = self.S * f, self.SC * f, self.H * f
        q.nibs()
        return q
