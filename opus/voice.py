"""The four Opus voices: one set of proportions and pressures per family, weight and slant."""

from copy import copy
from math import radians, sin, cos, sqrt, tan

from outline import Oval, Shape, at, corner, join, path, poly, rect

CELL = 600
SLANT = 8

# lowercase stem, capital stem, thinnest stroke
STEMS = {
    "opus": {300: (69, 74, 28), 400: (88, 95, 33), 500: (106, 115, 39), 700: (140, 152, 49)},
    "serif": {300: (68, 74, 33), 400: (86, 94, 39), 500: (103, 112, 45), 700: (136, 148, 55)},
    "sans": {300: (68, 72, 52), 400: (86, 91, 64), 500: (103, 109, 76), 700: (137, 145, 98)},
    "mono": {300: (66, 68, 53), 400: (84, 87, 66), 500: (100, 104, 78), 700: (130, 134, 98)},
}

METRICS = {
    "opus": dict(xh=500, cap=690, asc=745, desc=-232, ov=11, sq=1.0, ow=470, nw=430, U=62),
    "serif": dict(xh=495, cap=680, asc=735, desc=-230, ov=11, sq=1.02, ow=466, nw=440, U=70),
    "sans": dict(xh=530, cap=700, asc=750, desc=-215, ov=10, sq=1.05, ow=490, nw=440, U=66),
    "mono": dict(xh=530, cap=690, asc=750, desc=-215, ov=10, sq=1.07, ow=470, nw=440, U=60),
}

# How far the hole turns, set so that it leans thirty degrees to the left on the page in every cut
# and a little more in Bold: upright, then italic, for Light, Regular, Medium and Bold.
TURNS = {
    "opus": ((.36, .45, .46, .50), (.24, .33, .34, .37)),
    "serif": ((.30, .36, .38, .42), (.20, .27, .29, .32)),
    "sans": ((.26, .30, .32, .34), (.08, .12, .15, .19)),
    "mono": ((.24, .28, .30, .32), (.08, .12, .15, .20)),
}


class Voice:
    # a cut end in Opus Sans and Opus Mono: how far it falls from the top of its round, and at what slope
    LEVEL, FALL = .115, 30

    def __init__(self, kind, weight, italic=False):
        self.kind, self.weight, self.italic = kind, weight, italic
        self.__dict__.update(METRICS[kind])
        self.S, self.C, self.H = STEMS[kind][weight]
        self.base = STEMS[kind][400][0]
        if italic:
            self.base *= .95
            self.S, self.C = self.S * .95, self.C * .96
            self.ow, self.nw = self.ow * .93, self.nw * {"opus": .92, "serif": .92, "sans": .95, "mono": .98}[kind]
        self.grow = self.S - self.base
        self.opus, self.serif, self.sans, self.mono = (kind == k for k in ("opus", "serif", "sans", "mono"))
        self.drops = self.opus or self.serif
        self.cell = CELL
        self.slope = SLANT if italic else 0
        more = max(self.grow, 0)
        if not self.mono:
            # a heavier cut grows wider, so its holes stay open
            self.ow += (.6 * self.grow if self.grow < 0 else (1.75 if self.drops else 1.2) * self.grow)
            self.nw += (.85 * self.grow if self.grow < 0 else (1.6 if self.drops else 1.2) * self.grow)
        # and its rounds put on weight along the turn before they put it on all round
        self.R = self.S * (.98 - .0016 * more if self.drops else 1.0 - .0008 * more)
        self.RC = self.C * ((1.08 if self.opus else 1.04) - .0018 * more if self.drops else 1.02 - .0008 * more)
        # the lean alone parts an italic's hole from its outside, so the plain families let it run finer
        self.fine = .80 if italic and not self.drops else 1.0
        self.most = {"opus": 2.4, "serif": 1.55, "sans": 1.36, "mono": 1.29}[kind]
        self.turn = TURNS[kind][italic][(300, 400, 500, 700).index(weight)]
        if italic:
            self.R, self.RC = self.R * .92, self.RC * .94
        self.T = self.H * (1.12 if self.drops else 1.0)
        self.fig = round(self.cap * (.965 if self.drops else 1.0))
        if not self.serif:
            self.U *= 1 - .0014 * self.grow
        if self.opus:
            self.tip, self.spur, self.rise = 7 + .06 * self.S, .30 * self.S + 6, .23 * self.xh
        elif self.serif:
            self.tip, self.spur, self.rise = 14 + .1 * self.S, .42 * self.S + 20, .16 * self.xh
        else:
            self.tip = self.spur = self.rise = 0
        # how much of a diagonal's end is its spur
        self.crop = self.rise * (1.6 if self.serif else 1)
        self.capbase = STEMS[kind][400][1] * (.96 if italic else 1)
        self.caphead, self.capfoot = {"opus": ("l", "r"), "serif": ("lR", "Lr")}.get(kind, ("", ""))
        self.soft = {"opus": .30, "serif": .26}.get(kind, 0)
        self.notch = self.xh * (.095 if self.drops else .085)
        self.join = 1.0 if self.drops else .80 - .0022 * max(self.grow, 0)
        self.dot = .56 * self.S + {"opus": 9, "serif": 9, "sans": 7, "mono": 11}[kind]
        self.end = {"opus": 11 + .06 * self.S, "serif": 16 + .1 * self.S}.get(kind, .84 * self.S)

        # cursive stems: how far they reach out at the foot and in at the head, and what follows them
        self.enter = self.drops
        self.exit = {"opus": 70, "serif": 68, "sans": 76, "mono": 84}[kind] + .22 * self.S
        self.lead = {"opus": 58, "serif": 56, "sans": 60, "mono": 60}[kind] + .20 * self.S
        self.after = 1.3 if self.drops else 1 + .006 * more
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

    def ring(self, l, r, y0, y1, left=None, right=None, thin=None, turn=None, sq=None, join=None, most=None):
        """A steady oval and the turned hole inside it, set so the finest part is thin units. join
        names the side ("l" or "r") that runs into a stem, where only the join itself is measured.
        The hole turns, and stands still in the italic, only as far as the heavy side stays within
        most times the side weight."""
        left = self.R if left is None else left
        right = left if right is None else right
        thin = (self.H if thin is None else thin) * self.fine
        turn = self.turn if turn is None else turn
        most = (self.most if most is None else most) * max(left, right)
        outer = Oval(l, y0, r, y1, 0, self.sq if sq is None else sq)
        still = 1.0
        while True:
            fit = self._fit(outer, left, right, thin, turn, join, still)
            if still < .1 or heft(outer, fit, join) <= most:
                return outer, fit
            if turn > .06:
                turn -= .02
            else:
                still -= .1 if self.slope else 1

    def _fit(self, outer, left, right, thin, turn, join, still):
        l, r, y0, y1 = outer.l, outer.r, outer.b, outer.t
        lo, hi = 0.0, (y1 - y0) * .45
        for _ in range(24):
            t = (lo + hi) / 2
            hole = self.hole(l + left, y0 + t, r - right, y1 - t, turn, join=join, still=still)
            sides = [k for side, k in (("l", hole.l - l), ("r", r - hole.r)) if side != join]
            if clearance(outer, hole, join, self.join) < min(thin, .96 * min(sides)):
                lo = t
            else:
                hi = t
        return self.hole(l + left, y0 + hi, r - right, y1 - hi, turn, 1 + (self.sq - 1) * .8, join, still)

    def hole(self, l, b, r, t, turn, s=1.0, join=None, still=1.0):
        """A turned hole for the box l, b, r, t. An italic leans its outsides and leaves its holes
        alone: the hole is leaned back here by as much as the finished letter will lean, or by the
        share still of it. On the side of a join it still stops at the stem."""
        if not self.slope:
            return Oval(l, b, r, t, turn, s)
        k, rx, ry = self.tan * still, (r - l) / 2, (t - b) / 2

        def leaned(x):
            return sqrt(x * x + 2 * k * turn * x * ry + (k * ry) ** 2)
        if join:
            for _ in range(12):
                rx += ((r - l) - leaned(rx) - rx) / 2
        wide = leaned(rx)
        cx = l + wide if join == "l" else r - wide if join == "r" else (l + r) / 2
        return Oval(cx - wide, b, cx + wide, t, min(.9, (turn * rx + k * ry) / wide), s)


def far(o, c, s):
    """How far an oval reaches from the origin in the direction (c, s)."""
    f = o.rx ** 2 * c * c + o.ry ** 2 * s * s - 2 * o.turn * o.rx * o.ry * s * c
    return o.cx * c + o.cy * s + sqrt(max(f, 0))


def heft(outer, hole, join=None):
    """The most ink between the two ovals, across the heavy diagonal."""
    most = 0
    for step in range(2, 17):
        c, s = cos(radians(5 * step)), sin(radians(5 * step))
        for sign, side in ((1, "r"), (-1, "l")):
            if side != join:
                most = max(most, far(outer, sign * c, sign * s) - far(hole, sign * c, sign * s))
    return most


def clearance(outer, hole, join=None, ease=1.0):
    """The least distance between two concentric-ish ovals, across the fine diagonal. On a side that
    joins a stem it stops where the stem begins, and a share (ease) of the thickness is enough."""
    best = 1e9
    for step in range(0, 19):
        a = radians(90 + 5 * step)
        c, s = cos(a), sin(a)
        for sign in (1, -1):
            k = 1.0
            if join == ("l" if sign == 1 else "r"):
                if step > 6:
                    continue
                k = 1 / ease if step else 1.0
            best = min(best, (far(outer, sign * c, sign * s) - far(hole, sign * c, sign * s)) * k)
    return best
