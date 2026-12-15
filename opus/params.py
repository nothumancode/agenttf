"""Opus parameters: the four weights, upright and italic, from one set of rules."""

from dataclasses import dataclass, field
from math import radians, tan

from pen import Nib

WEIGHTS = {
    300: dict(stem=70, hair=32, cap=76),
    400: dict(stem=86, hair=36, cap=94),
    500: dict(stem=102, hair=40, cap=111),
    700: dict(stem=134, hair=47, cap=145),
}


@dataclass
class Params:
    weight: int
    italic: bool
    S: float = 0
    H: float = 0
    SC: float = 0
    xh: float = 500
    cap: float = 690
    asc: float = 752
    desc: float = -240
    ov: float = 11
    angle: float = 24
    press: float = 0.04
    slant: float = 0
    nib: Nib = None
    capnib: Nib = None
    U: float = 0

    def __post_init__(self):
        w = WEIGHTS[self.weight]
        self.S, self.H, self.SC = w["stem"], w["hair"], w["cap"]
        if self.italic:
            self.S *= 0.95
            self.SC *= 0.96
            self.angle = 32
            self.press = 0.12
            self.slant = 9
        self.fig = round(self.cap * 0.965)
        self.axis = round(self.xh * 0.5 + 66)
        sl = -self.slant
        self.nib = Nib(self.S, self.H, self.angle, self.press, sl)
        self.fignib = Nib(self.S * 1.04, self.H * 1.02, self.angle, self.press, sl)
        self.capnib = Nib(self.SC, self.H * 1.04, self.angle, self.press, sl)
        self.U = 56 + (86 - self.S) * 0.12
        self.grow = self.S - 86

    def heavier(self, f):
        """A copy whose strokes are f times heavier (for figures drawn small)."""
        from copy import copy
        q = copy(self)
        q.S, q.H, q.SC = self.S * f, self.H * f, self.SC * f
        sl = -q.slant
        q.nib = Nib(q.S, q.H, q.angle, q.press, sl)
        q.capnib = Nib(q.SC, q.H * 1.04, q.angle, q.press, sl)
        q.fignib = Nib(q.S * 1.04, q.H * 1.02, q.angle, q.press, sl)
        return q

    @property
    def tan(self):
        return tan(radians(self.slant))
