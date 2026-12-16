"""Accents. Each is a chip: a straight-sided wedge with one sharp end, drawn about x = 0
with its foot on y = 0 (marks above) or hanging from y = 0 (marks below)."""

import unicodedata

from .geom import C
from .pen import Sk, minus, oval, poly, union

ABOVE = {0x0300, 0x0301, 0x0302, 0x0303, 0x0304, 0x0306, 0x0307, 0x0308, 0x030A, 0x030B, 0x030C}
BELOW = {0x0327, 0x0328, 0x0326}
SPACING = {
    "`": 0x0300,
    "´": 0x0301,
    "ˆ": 0x0302,
    "˜": 0x0303,
    "¯": 0x0304,
    "˘": 0x0306,
    "˙": 0x0307,
    "¨": 0x0308,
    "˚": 0x030A,
    "˝": 0x030B,
    "ˇ": 0x030C,
    "¸": 0x0327,
    "˛": 0x0328,
}


def decompose(ch):
    """Base letter and combining marks of a precomposed character, or None."""
    d = unicodedata.decomposition(ch)
    if not d or d.startswith("<"):
        return None
    codes = [int(c, 16) for c in d.split()]
    base, rest = chr(codes[0]), codes[1:]
    deeper = decompose(base)
    if deeper:
        base, more = deeper
        rest = more + rest
    if not all(c in ABOVE or c in BELOW for c in rest):
        return None
    return base, rest


def dims(K, cap):
    f = 0.84 if cap else 1.0
    return K.xh * 0.275 * f, K.S * (0.92 if cap else 0.86)


def wedge(K, cap, lean):
    """Acute (lean +1) or grave (lean -1): thick at the top, a point at the foot."""
    h, t = dims(K, cap)
    reach = h * (0.62 if not cap else 0.9)
    top = C(lean * reach * 0.62, h)
    foot = C(-lean * reach * 0.38, 0)
    half = t * 0.58
    return K.lean(
        poly(
            [
                foot,
                top + C(lean * half * 0.2 - half, 0) if lean > 0 else top + C(-half, 0),
                top + C(half, 0) if lean > 0 else top + C(half - lean * half * 0.2, 0),
            ]
        )
    )


def acute(K, cap=False):
    return wedge(K, cap, 1)


def grave(K, cap=False):
    return wedge(K, cap, -1)


def chevron(K, cap, up):
    h, t = dims(K, cap)
    h *= 0.86
    w = K.xh * (0.22 if not cap else 0.25) + t * 0.3
    th = min(t * 0.75, h * 0.70)
    run = abs(C(w, h))
    hw, drop = th * run / h, th * run / w
    pts = [C(-w, 0), C(0, h), C(w, 0), C(w - hw, 0), C(0, h - drop), C(-w + hw, 0)]
    if not up:
        pts = [C(z.real, h - z.imag) for z in reversed(pts)]
    return K.lean(poly(pts))


def circumflex(K, cap=False):
    return chevron(K, cap, True)


def caron(K, cap=False):
    return chevron(K, cap, False)


def tilde(K, cap=False):
    h, t = dims(K, cap)
    w = K.xh * 0.27 + t * 0.25
    lo, hi = h * 0.26, h * 0.72
    sk = (
        Sk(-w, lo, 62)
        .to(-w * 0.46, hi, 0, t0=0.9)
        .to(w * 0.46, lo + h * 0.04, 0, t0=1.1, t1=1.1)
        .to(w, hi + h * 0.02, 62, t1=0.9)
    )
    return K.stroke(sk, K.pen(S=t * 0.74, even=True, thin0=(0.6, h * 0.5), thin1=(0.6, h * 0.5)))


def dot(K, cap, x=0.0):
    h, t = dims(K, cap)
    r = t * 0.62
    return K.lean(oval(x, r + h * 0.08, r, r, 0.58))


def dotaccent(K, cap=False):
    return dot(K, cap)


def dieresis(K, cap=False):
    _h, t = dims(K, cap)
    gap = t * 0.62 + K.xh * 0.105
    return union([dot(K, cap, -gap), dot(K, cap, gap)])


def macron(K, cap=False):
    h, t = dims(K, cap)
    w = K.xh * 0.27 + t * 0.2
    y = h * 0.42
    return K.lean(poly([C(-w, y - t * 0.36), C(w, y - t * 0.36), C(w, y + t * 0.36), C(-w, y + t * 0.36)]))


def breve(K, cap=False):
    h, t = dims(K, cap)
    w = K.xh * 0.235 + t * 0.2
    top = h * 0.86
    sk = Sk(-w, top, -80).to(0, h * 0.12 + t * 0.2, 0, t0=0.9).to(w, top, 80, t1=0.9)
    return K.stroke(sk, K.pen(S=t * 0.62, H=t * 0.8, even=False, thin0=(0.8, h), thin1=(0.8, h)), start=0, end=0)


def ring(K, cap=False):
    h, t = dims(K, cap)
    r = K.xh * 0.150 + t * 0.26
    th = t * 0.60
    y = r + h * 0.02
    return minus(K.lean(oval(0, y, r, r)), K.lean(oval(0, y, r - th, r - th)))


def hungarumlaut(K, cap=False):
    _h, t = dims(K, cap)
    one = wedge(K, cap, 1)
    gap = t * 0.62 + K.xh * 0.06
    return union([one.transform(1, 0, 0, 1, -gap, 0), one.transform(1, 0, 0, 1, gap, 0)])


def cedilla(K, cap=False):
    t = K.S * 0.56
    d = K.xh * 0.2
    sk = Sk(d * 0.10, t * 0.3, -104).line(d * 0.02, -d * 0.22).to(d * 0.46, -d * 0.60, -90, d0=-18, t0=0.9)
    sk.to(-d * 0.1, -d * 1.02, 180, k=0.6).to(-d * 0.62, -d * 0.86, 152)
    return K.stroke(sk, K.pen(S=t, even=True, thin1=(0.7, d * 0.6)))


def ogonek(K, cap=False):
    t = K.S * 0.58
    d = K.xh * 0.21
    sk = (
        Sk(0, t * 0.4, 236)
        .to(-d * 0.52, -d * 0.52, -90, t0=1.0)
        .to(d * 0.02, -d * 0.98, 0, k=0.6)
        .to(d * 0.5, -d * 0.86, 28)
    )
    return K.stroke(sk, K.pen(S=t, even=True, thin1=(0.7, d * 0.6)))


def commabelow(K, cap=False):
    t = K.S * 0.86
    h = K.xh * 0.25
    top = -K.xh * 0.09
    return K.lean(poly([C(-t * 0.42, top), C(t * 0.56, top), C(-t * 0.36, top - h)]))


def commaturned(K, cap=False):
    """The turned comma above g (ģ)."""
    t = K.S * 0.86
    h = K.xh * 0.25
    return K.lean(poly([C(t * 0.42, h), C(-t * 0.56, h), C(t * 0.36, 0)]))


def apostrophe(K, x, top):
    """The caron of ď ť ľ Ľ: a chip beside the ascender."""
    t = K.S * 0.84
    h = K.xh * 0.30
    return K.lean(poly([C(x, top), C(x + t, top), C(x + t * 0.18, top - h)]))


MARKS = {
    0x0300: grave,
    0x0301: acute,
    0x0302: circumflex,
    0x0303: tilde,
    0x0304: macron,
    0x0306: breve,
    0x0307: dotaccent,
    0x0308: dieresis,
    0x030A: ring,
    0x030B: hungarumlaut,
    0x030C: caron,
    0x0327: cedilla,
    0x0328: ogonek,
    0x0326: commabelow,
}
