"""The four Opus voices: one set of proportions and pressures per family, weight and slant."""

from copy import copy
from math import radians, sin, cos, sqrt, tan

from outline import Oval, Shape, at, corner, join, path, poly, rect

CELL = 600
SLANT = 9

# lowercase stem, capital stem, thinnest stroke
STEMS = {
    "opus": {300: (69, 74, 28), 400: (88, 95, 33), 500: (106, 115, 39), 700: (140, 152, 49)},
    "serif": {300: (68, 74, 33), 400: (86, 94, 39), 500: (103, 112, 45), 700: (136, 148, 55)},
    "sans": {300: (68, 72, 52), 400: (86, 91, 64), 500: (103, 109, 76), 700: (137, 145, 98)},
    "mono": {300: (66, 68, 53), 400: (84, 87, 66), 500: (100, 104, 78), 700: (130, 134, 98)},
}

METRICS = {
    "opus": dict(xh=500, cap=690, asc=745, desc=-232, ov=11, turn=.45, sq=1.0, ow=470, nw=430, U=62),
    "serif": dict(xh=495, cap=680, asc=735, desc=-230, ov=11, turn=.36, sq=1.02, ow=466, nw=440, U=58),
    "sans": dict(xh=530, cap=700, asc=750, desc=-215, ov=10, turn=.30, sq=1.05, ow=490, nw=440, U=66),
    "mono": dict(xh=530, cap=690, asc=750, desc=-215, ov=10, turn=.28, sq=1.07, ow=470, nw=440, U=60),
}


class Voice:
    def __init__(self, kind, weight, italic=False):
        self.kind, self.weight, self.italic = kind, weight, italic
        self.__dict__.update(METRICS[kind])
        self.S, self.C, self.H = STEMS[kind][weight]
        self.base = STEMS[kind][400][0]
        if italic:
            self.base *= .95
            self.S, self.C = self.S * .95, self.C * .96
            self.ow, self.nw = self.ow * .93, self.nw * {"opus": .92, "serif": .92, "sans": .95, "mono": .98}[kind]
            self.turn = {"opus": .62, "serif": .52, "sans": .42, "mono": .40}[kind]
        self.grow = self.S - self.base
        self.opus, self.serif, self.sans, self.mono = (kind == k for k in ("opus", "serif", "sans", "mono"))
        self.drops = self.opus or self.serif
        self.cell = CELL
        self.slope = SLANT if italic else 0
        if not self.mono:
            self.ow += .6 * self.grow
            self.nw += (1.05 if italic and self.drops else .85) * self.grow
        self.R = self.S * (.98 if self.drops else 1.0)
        self.RC = self.C * (1.08 if self.opus else 1.04 if self.serif else 1.02)
        self.T = self.H * (1.12 if self.drops else 1.0)
        self.fig = round(self.cap * (.965 if self.drops else 1.0))
        self.U *= 1 - .0014 * self.grow
        if self.opus:
            self.tip, self.spur, self.rise = 7 + .06 * self.S, .30 * self.S + 6, .23 * self.xh
        elif self.serif:
            self.tip, self.spur, self.rise = 14 + .1 * self.S, .42 * self.S + 20, .16 * self.xh
        else:
            self.tip = self.spur = self.rise = 0
        self.capbase = STEMS[kind][400][1] * (.96 if italic else 1)
        self.caphead, self.capfoot = {"opus": ("l", "r"), "serif": ("lR", "Lr")}.get(kind, ("", ""))
        self.soft = {"opus": .30, "serif": .26}.get(kind, 0)
        self.notch = self.xh * (.095 if self.drops else .085)
        self.dot = .56 * self.S + {"opus": 9, "serif": 9, "sans": 7, "mono": 11}[kind]
        self.end = {"opus": 11 + .06 * self.S, "serif": 16 + .1 * self.S}.get(kind, .84 * self.S)

        # cursive stems: how far they reach out at the foot and in at the head, and what follows them
        self.enter = self.drops
        self.exit = {"opus": 78, "serif": 76, "sans": 66, "mono": 84}[kind] + .22 * self.S
        self.lead = {"opus": 74, "serif": 72, "sans": 60, "mono": 60}[kind] + .20 * self.S
        self.after = 1.3 if self.drops else 1.0
        self.before = 1.12 if self.drops else 1.0

    @property
    def tan(self):
        return tan(radians(self.slope))

    def heavier(self, f, h=None):
        q = copy(self)
        for key in ("S", "C", "R", "RC"):
            setattr(q, key, getattr(self, key) * f)
        for key in ("H", "T"):
            setattr(q, key, getattr(self, key) * (h or f))
        return q

    # ------------------------------------------------------------------ rounds

    def ring(self, l, r, y0, y1, left=None, right=None, thin=None, turn=None, sq=None):
        """A steady oval and the turned hole inside it, set so the finest part is thin units."""
        left = self.R if left is None else left
        right = left if right is None else right
        thin = self.H if thin is None else thin
        turn = self.turn if turn is None else turn
        outer = Oval(l, y0, r, y1, 0, self.sq if sq is None else sq)
        lo, hi = 0.0, (y1 - y0) * .45
        for _ in range(24):
            t = (lo + hi) / 2
            hole = Oval(l + left, y0 + t, r - right, y1 - t, turn)
            if clearance(outer, hole) < thin:
                lo = t
            else:
                hi = t
        return outer, Oval(l + left, y0 + hi, r - right, y1 - hi, turn, 1 + (self.sq - 1) * .8)


def clearance(outer, hole):
    """The least distance between two concentric-ish ovals, across the fine diagonal."""
    best = 1e9
    for step in range(0, 19):
        a = radians(90 + 5 * step)
        c, s = cos(a), sin(a)
        for sign in (1, -1):
            def far(o):
                k = o.rx ** 2 * c * c + o.ry ** 2 * s * s - 2 * o.turn * o.rx * o.ry * s * c
                return sign * (o.cx * c + o.cy * s) + sqrt(max(k, 0))
            best = min(best, far(outer) - far(hole))
    return best
