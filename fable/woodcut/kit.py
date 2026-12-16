"""One style's proportions and the primitives every letter is built from."""

from cmath import phase
from math import degrees, radians, sin, tan

from .geom import C, cross, direction, unit
from .pen import Sk, Stroke, halfplane, minus, oval, poly, rect, shape, union

FAMILY = {
    "display": {
        "stem": {300: 72, 400: 88, 500: 112, 700: 152},
        "thin": {300: 0.76, 400: 0.72, 500: 0.66, 700: 0.58},
        "xh": 500,
        "cap": 700,
        "asc": 744,
        "desc": -226,
        "ov": 12,
        "slant": 11.0,
        "stress": 0.0,
        "power": 1.3,
        "flare": 0.13,
        "soft": 0.085,
        "knife": 0.20,
        "mouth": 0.24,
        "capw": 1.06,
        "cn": 0.60,
        "co": 0.70,
        "shrink": 0.9,
        "branch": 0.50,
        "sq": 0.61,
        "rise": 12.0,
        "tail": 0.34,
        "base": 62,
        "depth": 0.30,
    },
    "sans": {
        "stem": {300: 66, 400: 82, 500: 98, 700: 130},
        "thin": {300: 0.90, 400: 0.87, 500: 0.84, 700: 0.78},
        "xh": 522,
        "cap": 700,
        "asc": 744,
        "desc": -216,
        "ov": 11,
        "slant": 9.0,
        "stress": 0.0,
        "power": 1.2,
        "flare": 0.0,
        "soft": 0.05,
        "knife": 0.15,
        "mouth": 0.2,
        "capw": 1.05,
        "cn": 0.525,
        "co": 0.635,
        "shrink": 0.75,
        "branch": 0.37,
        "sq": 0.60,
        "rise": 0.0,
        "tail": 0.0,
        "base": 62,
        "depth": 0.28,
    },
    "serif": {
        "stem": {300: 66, 400: 82, 500: 98, 700: 132},
        "thin": {300: 0.50, 400: 0.46, 500: 0.43, 700: 0.38},
        "xh": 478,
        "cap": 680,
        "asc": 736,
        "desc": -232,
        "ov": 11,
        "slant": 10.0,
        "stress": 9.0,
        "power": 1.5,
        "flare": 0.0,
        "soft": 0.05,
        "knife": 0.14,
        "mouth": 0.18,
        "capw": 1.08,
        "cn": 0.57,
        "co": 0.66,
        "shrink": 0.75,
        "branch": 0.38,
        "sq": 0.575,
        "rise": 0.0,
        "tail": 0.8,
        "base": 58,
        "depth": 0.28,
    },
    "mono": {
        "stem": {300: 65, 400: 79, 500: 94, 700: 116},
        "thin": {300: 0.90, 400: 0.87, 500: 0.84, 700: 0.78},
        "xh": 530,
        "cap": 700,
        "asc": 744,
        "desc": -216,
        "ov": 10,
        "slant": 10.0,
        "stress": 0.0,
        "power": 1.2,
        "flare": 0.0,
        "soft": 0.0,
        "knife": 0.15,
        "mouth": 0.2,
        "capw": 1.0,
        "cn": 0.505,
        "co": 0.56,
        "shrink": 1.6,
        "branch": 0.37,
        "sq": 0.62,
        "rise": 0.0,
        "tail": 0.0,
        "base": 60,
        "depth": 0.28,
    },
}


class Kit:
    def __init__(self, family, weight, italic):
        f = FAMILY[family]
        self.family, self.weight, self.italic = family, weight, italic
        self.S = float(f["stem"][weight])
        self.H = self.S * f["thin"][weight]
        self.SC = self.S * f["capw"]
        self.HC = self.H * (f["capw"] * 0.98)
        self.xh, self.cap, self.asc, self.desc, self.ov = f["xh"], f["cap"], f["asc"], f["desc"], f["ov"]
        self.slant = f["slant"] if italic else 0.0
        self.shear = tan(radians(self.slant))
        self.pivot = self.xh / 2
        self.stress, self.power = radians(f["stress"]), f["power"]
        self.flare = f["flare"]
        self.soft = f["soft"] * self.S
        self.knife, self.mouth = f["knife"] * self.S, f["mouth"] * self.S
        self.display, self.sans, self.serif, self.mono = (family == n for n in ("display", "sans", "serif", "mono"))
        self.grow = self.S / f["stem"][400]
        more = self.S - f["stem"][400]
        self.cn = f["cn"] * self.xh - f["shrink"] * more
        self.co = f["co"] * self.xh - f["shrink"] * more
        self.branch, self.sq, self.rise, self.tail = f["branch"], f["sq"], f["rise"], f["tail"]
        if italic:
            narrow = {"display": 0.93, "sans": 0.94, "serif": 0.88, "mono": 1.0}[family]
            self.cn *= narrow
            self.co *= narrow
            self.branch += {"display": 0.04, "sans": 0.07, "serif": 0.10, "mono": 0.06}[family]
            self.rise += 3.0 if family == "display" else 0.0
        self.base, self.depth = f["base"] - 0.16 * more, f["depth"]
        self.serif_h = 0.24 * self.S + 15
        self.serif_l = 0.23 * self.S + 35
        self.bracket = 0.42 * self.S + 20
        self.slab = self.H * 0.96
        self.scale = 1.0
        self.exit = {"display": "wedge", "sans": None, "serif": "curve", "mono": "curve"}[family] if italic else None
        more_c = self.SC - f["stem"][400] * f["capw"]
        self.figw = {"display": 0.60, "sans": 0.585, "serif": 0.60, "mono": 0.0}[family] * self.cap + 0.5 * more_c
        if family == "mono":
            self.figw = 428 + 0.3 * more_c
        self.axis = self.cap * (0.5 if family != "mono" else 0.47)
        if italic:
            self.S *= 0.96
            self.SC *= 0.96

    # --- placing ---------------------------------------------------------------------------------------------------
    def lean(self, shape_):
        """Shear an upright shape into the italic."""
        if not self.shear:
            return shape_
        return shape_.transform(1, 0, self.shear, 1, -self.shear * self.pivot, 0)

    def pt(self, x, y):
        return C(x + self.shear * (y - self.pivot), y)

    # --- the pen ---------------------------------------------------------------------------------------------------
    def pen(self, S=None, H=None, thin0=None, thin1=None, flare0=None, flare1=None, even=False):
        """A width function. thin0/thin1 = (factor, distance): the stroke starts or ends lighter,
        as where an arch leaves its stem. flare0/flare1 = (amount, distance[, side]): it swells into
        its end; side +1 swells only the left of the direction of travel, -1 only the right."""
        S = self.S if S is None else S
        H = self.H if H is None else H
        shear, stress, power = self.shear, self.stress, self.power

        def width(d, s0, s1):
            du = unit(C(d.real - shear * d.imag, d.imag)) if shear else d
            if even:
                w = S
            else:
                w = H + (S - H) * abs(sin(phase(du) - stress)) ** power
            for spec, s in ((thin0, s0), (thin1, s1)):
                if spec and s < spec[1]:
                    u = s / spec[1]
                    w *= spec[0] + (1 - spec[0]) * u * u * (3 - 2 * u)
            lw = rw = w
            for spec, s in ((flare0, s0), (flare1, s1)):
                if spec and s < spec[1]:
                    u = 1 - s / spec[1]
                    grow = w * spec[0] * u * u
                    side = spec[2] if len(spec) > 2 else 0
                    lw += grow * (2 if side > 0 else 0 if side < 0 else 1)
                    rw += grow * (2 if side < 0 else 0 if side > 0 else 1)
            if shear:
                n = du * 1j
                k = abs(cross(d, C(n.real + shear * n.imag, n.imag)))
                lw, rw = lw * k, rw * k
            return lw if lw == rw else (lw, rw)

        return width

    def stroke(self, sk, width=None, start=None, end=None, closed=False):
        return Stroke(sk, width or self.pen(), start, end, closed, self.shear, self.pivot).outline()

    # --- straight parts --------------------------------------------------------------------------------------------
    def stem(self, x, y0, y1, w=None, f0=None, f1=None):
        """A vertical stem centred on x. f0/f1 flare its bottom and top."""
        w = self.S if w is None else w
        f0 = self.flare if f0 is None else f0
        f1 = self.flare if f1 is None else f1
        if not (f0 or f1):
            return self.lean(rect(x - w / 2, y0, x + w / 2, y1))
        a, b = w * (1 + f0) / 2, w * (1 + f1) / 2
        waist = (w / 2 - (a + b) / 8) / 0.75
        third = (y1 - y0) / 3
        return self.lean(
            shape(
                [
                    C(x - a, y0),
                    C(x + a, y0),
                    ("c", C(x + waist, y0 + third), C(x + waist, y1 - third), C(x + b, y1)),
                    C(x - b, y1),
                    ("c", C(x - waist, y1 - third), C(x - waist, y0 + third), C(x - a, y0)),
                ]
            )
        )

    def bar(self, x0, x1, y, h=None, f0=0.0, f1=0.0, rise=0.0):
        """A horizontal bar centred on y; f0/f1 flare its left and right ends, rise tilts it."""
        h = self.H if h is None else h
        a, b = h * (1 + f0) / 2, h * (1 + f1) / 2
        if not (f0 or f1):
            return self.lean(poly([C(x0, y - a), C(x1, y + rise - b), C(x1, y + rise + b), C(x0, y + a)]))
        waist = (h / 2 - (a + b) / 8) / 0.75
        third = (x1 - x0) / 3
        r3 = rise / 3
        return self.lean(
            shape(
                [
                    C(x0, y - a),
                    ("c", C(x0 + third, y + r3 - waist), C(x1 - third, y + 2 * r3 - waist), C(x1, y + rise - b)),
                    C(x1, y + rise + b),
                    ("c", C(x1 - third, y + 2 * r3 + waist), C(x0 + third, y + r3 + waist), C(x0, y + a)),
                ]
            )
        )

    def line(self, x0, y0, x1, y1, w=None, cut0=0.0, cut1=0.0, f0=0.0, f1=0.0):
        """A straight stroke whose ends are cut along the given angles (0 = horizontal);
        w is its width measured along the cut at the first end's angle."""
        w = self.S if w is None else w
        a0, a1 = direction(cut0), direction(cut1)
        p0, p1 = C(x0, y0), C(x1, y1)
        h0, h1 = w * (1 + f0) / 2, w * (1 + f1) / 2
        return self.lean(poly([p0 - a0 * h0, p0 + a0 * h0, p1 + a1 * h1, p1 - a1 * h1]))

    def plane(self, x, y, deg, kx, ky):
        """A half-plane in upright coordinates, leaned with the letter."""
        p, k = self.pt(x, y), self.pt(kx, ky)
        d = direction(deg)
        d = C(d.real + self.shear * d.imag, d.imag)
        return halfplane(p, degrees(phase(d)), k)

    def dot(self, x, y, r=None):
        r = r or self.S * 0.62
        return self.lean(oval(x, y, r, r, 0.5523))

    # --- stems with their heads and feet -----------------------------------------------------------------------
    def foot(self, x, y, l=None, r=None, w=None, up=False, h=None):
        """A bracketed serif at the end of a stem: under it, or over it when `up`."""
        w = self.S if w is None else w
        l = self.serif_l if l is None else l
        r = self.serif_l if r is None else r
        sh, bh = (self.serif_h if h is None else h), self.bracket
        a, b = x - w / 2, x + w / 2
        pts = [C(a - l, 0), C(b + r, 0)]
        if r:
            pts += [C(b + r, sh), ("c", C(b + r * 0.42, sh), C(b, sh + bh * 0.42), C(b, sh + bh))]
        else:
            pts += [C(b, sh + bh)]
        pts += [C(a, sh + bh)]
        if l:
            pts += [("c", C(a, sh + bh * 0.42), C(a - l * 0.42, sh), C(a - l, sh))]
        out = shape(pts)
        out = out.transform(1, 0, 0, -1 if up else 1, 0, y)
        return self.lean(out)

    def slabs(self, x, y, l, r, up=False, h=None):
        """A plain rectangular slab (Mono)."""
        h = self.slab if h is None else h
        return self.lean(rect(x - l, y - h if up else y, x + r, y if up else y + h))

    def ear(self, x, y1, w=None):
        """The cutter that bites a V out of the top of an ascender: two points, ears."""
        w = self.S if w is None else w
        b = w * (1 + self.flare) / 2 + 30
        d = w * 0.30
        return self.lean(
            poly(
                [
                    C(x - b, y1 + 30 * d / b),
                    C(x, y1 - d),
                    C(x + b, y1 + 30 * d / b),
                    C(x + b, y1 + 90),
                    C(x - b, y1 + 90),
                ]
            )
        )

    def entry(self, x, top, w=None):
        """The italic's way into a stem: the top cut on the rise and a pointed flag (Serif, Mono)."""
        w = self.S if w is None else w
        if not self.italic or not (self.serif or self.mono):
            return None, None
        drop = w * 0.34
        e = w * (0.46 if self.serif else 0.9) + (14 if self.serif else 34)
        cutter = self.lean(
            poly([C(x - w, top - drop * 1.5), C(x + w / 2 + 1, top + 0.5), C(x + w, top + 60), C(x - w, top + 60)])
        )
        y = top - drop
        flag = self.lean(
            poly([C(x - w / 2 + 1, y + drop * 0.1), C(x - w / 2 - e, y - e * 0.60), C(x - w / 2 + 1, y - e * 1.28)])
        )
        return cutter, flag

    def way_out(self, x, top, w=None):
        """A lowercase stem from `top` to the baseline that leaves the way its italic does:
        a turned exit (Serif, Mono), a knife spur (Fable) or nothing (Sans)."""
        w = self.S if w is None else w
        xh = self.xh
        if self.exit == "curve":
            reach = xh * (0.30 if self.serif else 0.27) + w * 0.2
            sk = Sk(x, top).line(x, xh * 0.24).to(x + reach * 0.52, -self.ov + self.H * 0.5, 0, k=0.62)
            sk.to(x + reach, xh * 0.15, 50, t1=1.0)
            return self.stroke(sk, self.pen(S=w, thin1=(0.7, xh * 0.2)), end=90)
        st = self.stem(x, 0, top, w)
        if self.exit == "wedge":
            st = union([st, self.wedge(x, w)])
        return st

    def wedge(self, x, w):
        """Sink the triangular exit into the waist so the knife cut stops outside the stem."""
        return self.lean(poly([C(x, 0), C(x + w * 1.225, 0), C(x + w * 0.39, w * 1.17)]))

    def vstem(self, x, y0, y1, head=None, foot=None, w=None):
        """A stem with the head and foot its family gives it.
        head: 'asc' (ascender), 'x' (x-height stem), 'cap', 'both' or None.
        foot: 'base' (both sides), 'l', 'r' (the way out, in an italic), 'cap' or None."""
        w = self.S if w is None else w
        if self.italic and head in ("asc", "x"):
            if foot == "r" and y0 == 0 and self.exit:
                st = self.way_out(x, y1 + (40 if self.display and head == "asc" else 0), w)
            elif self.display:
                st = self.stem(x, y0, y1 + (40 if head == "asc" else 0), w)
            else:
                st = self.stem(x, y0, y1, w, 0, 0)
            if self.display and head == "asc":
                st = minus(st, self.ear(x, y1, w))
            cutter, flag = self.entry(x, y1, w)
            if cutter is not None:
                st = union([minus(st, cutter), flag])
            return st
        if self.display:
            st = self.stem(x, y0, y1 + (40 if head == "asc" else 0), w)
            if head == "asc":
                st = minus(st, self.ear(x, y1, w))
            return st
        parts = [self.stem(x, y0, y1, w, 0, 0)]
        if self.serif:
            if head in ("asc", "x"):
                parts.append(self.foot(x, y1, None, 0, w, up=True))
            elif head in ("cap", "both"):
                parts.append(self.foot(x, y1, None, None, w, up=True))
            if foot in ("base", "cap"):
                parts.append(self.foot(x, y0, None, None, w))
            elif foot == "l":
                parts.append(self.foot(x, y0, None, 0, w))
            elif foot == "r":
                parts.append(self.foot(x, y0, 0, None, w))
        return union(parts)

    def diag(self, x0, y0, x1, y1, t, f0=0.0, f1=0.0):
        """A diagonal of perpendicular thickness t with horizontal cuts at both ends."""
        run = abs(C(x1 - x0, y1 - y0))
        return self.line(x0, y0, x1, y1, t * run / abs(y1 - y0), 0, 0, f0, f1)

    def small(self, scale, heft=None):
        """The same style drawn smaller and relatively heavier: superiors, fractions, ordinals."""
        from copy import copy

        k = copy(self)
        heft = heft or (scale * 0.5 + 0.44)
        for name in ("xh", "cap", "asc", "desc", "cn", "co", "serif_l", "bracket", "pivot"):
            setattr(k, name, getattr(self, name) * scale)
        for name in ("S", "H", "SC", "HC", "soft", "knife", "mouth", "serif_h", "slab"):
            setattr(k, name, getattr(self, name) * heft)
        k.ov = self.ov * scale
        k.figw = self.figw * scale + (heft - scale) * self.SC
        k.mono = False
        k.base = self.base * scale
        k.scale = scale
        return k
