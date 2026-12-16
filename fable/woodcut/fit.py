"""Fitting: side bearings from the white each side of a letter actually shows, and kerning
from the white two letters share. Both read the finished outlines."""

from .geom import flatten

STEP = 10


class Profile:
    """Leftmost and rightmost ink on scanlines every STEP units, in upright coordinates."""

    def __init__(self, contours, shear=0.0, pivot=0.0):
        self.left, self.right = {}, {}
        for a, b in flatten(contours):
            if shear:
                a = complex(a.real - shear * (a.imag - pivot), a.imag)
                b = complex(b.real - shear * (b.imag - pivot), b.imag)
            y0, y1 = sorted((a.imag, b.imag))
            k = int(-(-y0 // STEP))
            while k * STEP <= y1:
                y = k * STEP
                x = a.real if abs(b.imag - a.imag) < 1e-9 else a.real + (b.real - a.real) * (y - a.imag) / (b.imag - a.imag)
                if k not in self.left or x < self.left[k]:
                    self.left[k] = x
                if k not in self.right or x > self.right[k]:
                    self.right[k] = x
                if abs(b.imag - a.imag) < 1e-9:
                    x2 = b.real
                    self.left[k] = min(self.left[k], x2)
                    self.right[k] = max(self.right[k], x2)
                k += 1
        self.rows = sorted(self.left)
        self.xmin = min(self.left.values(), default=0.0)
        self.xmax = max(self.right.values(), default=0.0)

    def band(self, y0, y1):
        return [k for k in range(int(-(-y0 // STEP)), int(y1 // STEP) + 1)]

    def bearing_offsets(self, y0, y1, depth):
        """How far the ink edge stands back from the extreme of each side inside the band, on
        average, never counting more than `depth`: the white a neighbour would see."""
        rows = self.band(y0, y1)
        inside = [k for k in rows if k in self.left]
        if not inside:
            return None
        lo = min(self.left[k] for k in inside)
        hi = max(self.right[k] for k in inside)
        l = sum(min(depth, self.left[k] - lo) if k in self.left else depth for k in rows) / len(rows)
        r = sum(min(depth, hi - self.right[k]) if k in self.right else depth for k in rows) / len(rows)
        return lo, hi, l, r
