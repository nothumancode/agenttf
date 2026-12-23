"""Proportions and weights. `T` is the stressed stem, `t` the unstressed one: a letter reads
light then heavy. A stem that stands alone takes the measure between them. `h` and `hb` are
the top and bottom hairlines."""

from dataclasses import dataclass

from .geom import shear

WEIGHTS = {
    "display": {300: (89, 52, 39, 43), 400: (108, 58, 42, 48), 500: (128, 68, 48, 54), 700: (164, 86, 58, 66)},
    "sans": {300: (74, 63, 61, 64), 400: (86, 73, 68, 71), 500: (104, 88, 80, 84), 700: (132, 110, 96, 102)},
    "serif": {300: (74, 53, 36, 40), 400: (86, 61, 39, 43), 500: (101, 72, 45, 49), 700: (130, 91, 55, 59)},
    "mono": {300: (70, 60, 58, 60), 400: (82, 71, 66, 68), 500: (97, 85, 76, 80), 700: (120, 104, 90, 94)},
}
METRICS = {
    "display": dict(xh=500, cap=700, asc=752, desc=-230, ov=12, slant=10.0, k=0.56),
    "sans": dict(xh=522, cap=704, asc=750, desc=-214, ov=11, slant=9.0, k=0.57),
    "serif": dict(xh=474, cap=682, asc=742, desc=-232, ov=12, slant=11.0, k=0.55),
    "mono": dict(xh=528, cap=700, asc=750, desc=-206, ov=10, slant=9.0, k=0.58),
}


@dataclass(frozen=True)
class Style:
    family: str
    weight: int
    italic: bool
    T: float
    t: float
    h: float
    hb: float
    xh: float
    cap: float
    asc: float
    desc: float
    ov: float
    slant: float
    k: float

    def _by(self, **values):
        return values[self.family]

    @property
    def mono(self):
        return self.family == "mono"

    @property
    def serif(self):
        return self.family == "serif"

    @property
    def sans(self):
        return self.family == "sans"

    @property
    def display(self):
        return self.family == "display"

    @property
    def S(self):
        """A lone stem: one beat on its own, midway between the light and the stressed stroke."""
        return (self.t + self.T) / 2 * self._by(display=1.02, serif=1.02, sans=1.0, mono=1.0)

    @property
    def join(self):
        """The least ink allowed where a shoulder or bowl springs from a stem. The display
        family is for titles and takes it down to a hairline; the text families keep it sturdy."""
        return self._by(display=max(self.h * 0.24, 10), serif=max(self.h * 0.78, 29), sans=self.T * 0.50, mono=self.T * 0.50)

    @property
    def join_out(self):
        """How high on the stem, as a share of the x-height, a shoulder leaves it."""
        return self._by(display=0.690, serif=0.825, sans=0.825, mono=0.825)

    @property
    def bowl_out(self):
        """Where a bowl leaves its stem at the top, and at the bottom."""
        return self._by(display=0.740, serif=0.820, sans=0.820, mono=0.820)

    @property
    def bowl_low(self):
        return self._by(display=0.190, serif=0.150, sans=0.150, mono=0.150)

    @property
    def cut(self):
        """Height of a vertically cut terminal: the end of a stroke takes the stress."""
        return self._by(display=self.T * 0.68, serif=self.T * 0.66, sans=self.h * 1.04, mono=self.h * 1.0)

    @property
    def lean(self):
        return shear(self.slant) if self.italic else 0.0

    def w(self, regular, bold=None):
        """A dimension given for Regular and Bold, interpolated along the stressed stem."""
        if bold is None:
            return regular
        t0, t1 = WEIGHTS[self.family][400][0], WEIGHTS[self.family][700][0]
        return regular + (bold - regular) * (self.T - t0) / (t1 - t0)


def style(family, weight, italic=False):
    T, t, h, hb = WEIGHTS[family][weight]
    return Style(family=family, weight=weight, italic=italic, T=T, t=t, h=h, hb=hb, **METRICS[family])
