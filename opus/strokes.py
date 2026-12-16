"""Drawing vocabulary for the practical voices: stems, arches, bowls, serifs and releases.

Shapes go through the pen's affine (the italic slant) like every Opus stroke, so the
italic is drawn, never sheared afterwards.
"""

from math import atan2, radians, sin, tan

import pathops

from pen import C, Skel, Stroke, cut, ellipse, polygon, shape, union


def term(P, where):
    """How a terminal is cut. Sans and Mono lean their faces a little off vertical, opening
    toward the counter (the pen angle, quietly); Serif cuts near vertical into a small beak."""
    if P.serif:
        return ("cut", {"top": 92, "bottom": 102, "tail": 98, "hood": 100}[where])
    lean = 8 + P.angle * 0.6
    return ("cut", {"top": 90 - lean, "bottom": 90 + lean, "tail": 90 + lean, "hood": 90 + 2 * lean}[where])


def upright(path):
    """Undo the italic shear so a measurement is taken in drawing space."""
    import pen
    if pen.AFFINE is None:
        return path
    s, k, p = pen.AFFINE
    return path.transform(1 / s, 0, -k / s, 1, k * p / s, 0)


def raw_rect(x0, y0, x1, y1):
    path = pathops.Path()
    pen_ = path.getPen()
    pen_.moveTo((x0, y0))
    pen_.lineTo((x1, y0))
    pen_.lineTo((x1, y1))
    pen_.lineTo((x0, y1))
    pen_.closePath()
    return path


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


class Tk:
    def __init__(self, P):
        self.P = P

    # ------------------------------------------------------------------ modifiers

    def taper(self, start=0.0, end=0.0, length=None, lend=None):
        L0 = length or self.P.xh * 0.3
        L1 = lend or L0

        def mod(d0, d1):
            v = 1.0
            if start and d0 < L0:
                v *= 1 - start * (1 - smooth(d0 / L0))
            if end and d1 < L1:
                v *= 1 - end * (1 - smooth(d1 / L1))
            return v
        return mod

    def swell(self, start=0.0, end=0.0, length=None):
        """A terminal under a little pressure: the stroke widens into its cut."""
        L = length or (self.P.S * 0.6 + 30)

        def mod(d0, d1):
            v = 1.0
            if start and d0 < L:
                v *= 1 + start * (1 - d0 / L) ** 2
            if end and d1 < L:
                v *= 1 + end * (1 - d1 / L) ** 2
            return v
        return mod

    def both(self, *mods):
        mods = [m for m in mods if m]

        def mod(d0, d1):
            v = 1.0
            for m in mods:
                v *= m(d0, d1)
            return v
        return mod

    # ------------------------------------------------------------------ straight strokes

    def rect(self, x0, y0, x1, y1):
        return polygon([C(x0, y0), C(x1, y0), C(x1, y1), C(x0, y1)])

    def stem(self, x, top, bottom, w=None):
        w = self.P.S if w is None else w
        return self.rect(x - w / 2, bottom, x + w / 2, top)

    def hbar(self, x0, x1, y, h):
        """A horizontal bar centred on y."""
        return self.rect(min(x0, x1), y - h / 2, max(x0, x1), y + h / 2)

    def slab(self, a, b, w):
        """A straight stroke from a to b with perpendicular thickness w and horizontal ends."""
        (xa, ya), (xb, yb) = a, b
        ang = atan2(yb - ya, xb - xa)
        s = abs(sin(ang))
        if s < 0.2:
            raise ValueError("slab too flat")
        hw = w / s / 2
        return polygon([C(xa - hw, ya), C(xa + hw, ya), C(xb + hw, yb), C(xb - hw, yb)])

    def line(self, a, b, w, start=None, end=None, mod=None):
        sk = Skel(*a)
        sk.line(*b)
        return Stroke(sk, self.P.nib, start=start, end=end, width=w, mod=mod)

    # ------------------------------------------------------------------ curves

    def bowl(self, cx, cy, half_w, top, bottom, k=0.57, nib=None, sq=None):
        """A closed oval whose outer edge touches the given box."""
        nib = nib or self.P.nib
        wl, wr, wt, wb = nib.width(-1.5708), nib.width(1.5708), nib.width(3.14159), nib.width(0)
        ky = k if sq is None else sq
        sk = Skel(cx, top - wt / 2)
        sk.to(cx - half_w + wl / 2, cy, 180, -90, k, ky)
        sk.to(cx, bottom + wb / 2, -90, 0, ky, k)
        sk.to(cx + half_w - wr / 2, cy, 0, 90, k, ky)
        sk.to(cx, top - wt / 2, 90, 180, ky, k)
        return Stroke(sk, nib, closed=True)

    def dot(self, x, y, r=None, scale=1.0):
        """The Opus note head, quieted: a slightly oval point turned to the pen angle."""
        P = self.P
        r = (r or (0.56 * P.S + 30)) * scale
        tilt = 24 if not P.mono else 18
        squash = 0.86 if P.serif else 0.9
        return ellipse((x, y), r * 0.58, r * 0.58 * squash, rotate=tilt)

    def dot_r(self, scale=1.0):
        P = self.P
        r = (0.56 * P.S + 30) * scale
        return r * 0.58, r * 0.58 * (0.86 if P.serif else 0.9)

    # ------------------------------------------------------------------ serifs and heads

    def serif_len(self, cap=False):
        P = self.P
        w = P.SC if cap else P.S
        if P.serif:
            return 0.34 * w + (36 if cap else 28)
        return 0.36 * w + 64

    def foot(self, x, w=None, left=True, right=True, y=0.0, h=None, cap=False, L=None, R=None, top=False):
        """A bracketed slab under (or over, with top=True) a stem centred on x."""
        P = self.P
        w = w or (P.SC if cap else P.S)
        h = h or self.slab_h(cap)
        L = self.serif_len(cap) if L is None else L
        R = self.serif_len(cap) if R is None else R
        br = (min(h * 1.5, 34) if P.serif else 0)
        s = -1 if top else 1
        xl, xr = x - w / 2, x + w / 2
        pts = []
        if left:
            pts += [(xl, y + s * (h + br * 1.4))]
            if br:
                pts += [("c", (xl, y + s * (h + br * 0.5)), (xl - br * 0.5, y + s * h), (xl - br * 1.4, y + s * h))]
            pts += [(xl - L, y + s * (h * 0.96)), (xl - L, y)]
        else:
            pts += [(xl, y + s * (h + br)), (xl, y)]
        if right:
            pts += [(xr + R, y), (xr + R, y + s * (h * 0.96))]
            if br:
                pts += [(xr + br * 1.4, y + s * h), ("c", (xr + br * 0.5, y + s * h), (xr, y + s * (h + br * 0.5)), (xr, y + s * (h + br * 1.4)))]
            else:
                pts += [(xr, y + s * h)]
        else:
            pts += [(xr, y), (xr, y + s * (h + br))]
        return shape(pts)

    def slab_h(self, cap=False):
        P = self.P
        if P.serif:
            return P.H * (1.12 if cap else 1.06) + 4
        return P.H * 0.98

    def wedge(self, x, top, w=None, L=None, depth=None, angle=None):
        """The serif head of a lowercase stem: a wedge to the left, its top cut at the pen angle.
        Returns the wedge and the cut (point, angle) for the stem."""
        P = self.P
        w = w or P.S
        L = L if L is not None else 0.3 * w + 24
        a = P.angle - 6 if angle is None else angle
        sl = tan(radians(a))
        xl, xr = x - w / 2, x + w / 2
        y_r = top + 6
        y_t = y_r - (w + L) * sl
        D = depth or (0.46 * w + 22)
        wedge = shape([
            (xl - L, y_t), (xr, y_r + 30), (xr, y_t - D), (xl, y_t - D - 6),
            ("c", (xl - L * 0.1, y_t - D * 0.4), (xl - L * 0.55, y_t - D * 0.1), (xl - L, y_t - 1)),
        ])
        return wedge, (C(xr, y_r), a)

    def half(self, x, top, w=None, L=None, h=None, right=False):
        """The mono head: a flat slab to one side of a stem top."""
        P = self.P
        w = w or P.S
        h = h or self.slab_h()
        L = L if L is not None else self.serif_len()
        xl, xr = x - w / 2, x + w / 2
        if right:
            return self.rect(xl, top - h, xr + L, top)
        return self.rect(xl - L, top - h, xr, top)

    def head(self, x, top, bottom, w=None, kind=None):
        """A lowercase stem from top to bottom, with the voice's head: a pen-cut wedge (Serif),
        a flat cut (Sans, Mono) or a slab (mono 'slab')."""
        P = self.P
        w = w or P.S
        kind = kind or ("wedge" if P.serif else "flat")
        if kind == "wedge":
            wedge, (pt_, a) = self.wedge(x, top, w)
            ink = union([self.stem(x, top + 120, bottom, w), wedge])
            return cut(ink, pt_, a, C(x, bottom))
        if kind == "slab":
            return union([self.stem(x, top, bottom, w), self.half(x, top, w)])
        return self.stem(x, top, bottom, w)

    def beak_drop(self, x, y, nib=None, right=True, size=1.0, up=False, reach=None):
        """Serif voice: a hairline vertical serif at a round terminal whose cut face stands at x."""
        P = self.P
        t = P.H * 1.25 + 6
        h = (0.4 * P.S + 52) * size if reach is None else reach
        f = 1 if right else -1
        if up:
            return self.rect(x, y - 30, x + f * t, y + h) if not right else self.rect(x - t, y - 30, x, y + h)
        return self.rect(x - f * t, y - h, x, y + 30) if right else self.rect(x, y - h, x + t, y + 30)

    def beak_on(self, ink, right=True, top=None, drop=None, t=None):
        """Serif voice: a hairline vertical serif hung from the cut face of a round terminal,
        measured from the drawn ink so it meets the face at every weight and slant."""
        P = self.P
        top = P.xh if top is None else top
        t = (P.H * 1.1 + 4) if t is None else t
        drop = P.H * 0.3 if drop is None else drop
        up = upright(ink.outline() if isinstance(ink, Stroke) else ink)
        half = raw_rect(-2000, top * 0.55, 4000, top + 400) if right else raw_rect(-2000, -400, 4000, top * 0.45)
        half = pathops.op(up, half, pathops.PathOp.INTERSECTION)
        x0, _, x1, _ = half.bounds
        box = raw_rect(x1 - 4, -400, x1 + 1, top + 400) if right else raw_rect(x0 - 1, -400, x0 + 4, top + 400)
        face = pathops.op(half, box, pathops.PathOp.INTERSECTION)
        _, fy0, _, fy1 = face.bounds
        mid = (fy0 + fy1) / 2
        if right:
            return self.rect(x1 - t, fy0 - drop, x1, mid)
        return self.rect(x0, mid, x0 + t, fy1 + drop)

    def hwidth(self, a, b, w):
        """Horizontal width of a slab of thickness w from a to b."""
        ang = atan2(b[1] - a[1], b[0] - a[0])
        return w / abs(sin(ang))

    # ------------------------------------------------------------------ the release

    def release(self, x, top, w=None, reach=None, rise=None, knee=None, cut_angle=None, taper=0.0, low=None):
        """A stem that turns out at the foot and rises a little: the Opus release, restrained."""
        P = self.P
        w = w or P.S
        nib = P.nib
        reach = reach if reach is not None else 0.5 * w + (62 if P.sans else 70)
        rise = rise if rise is not None else (0.1 if P.sans else 0.12) * P.xh
        knee = knee if knee is not None else 0.16 * P.xh + w * 0.42
        hb = nib.width(0) / 2
        bottom = -P.ov * 0.8 if low is None else low
        sk = Skel(x, top)
        sk.line(x, knee)
        bx = x + w * 0.5 + 24
        sk.to(bx, bottom + hb, -90, 0, 0.62, 0.62)
        sk.to(x + w * 0.5 + reach, rise, 0, 34, 0.55, 0.5)
        ca = cut_angle if cut_angle is not None else 90 + P.angle
        return Stroke(sk, nib, start=None, end=("cut", ca),
                      mod=self.taper(end=taper, length=60) if taper else None, width=None)
