"""The capitals. The display face is the plain block: flared stems and wedge arms that
thicken into one knife cut."""

from .geom import C
from .glyph import G, roman
from .lower import ring, vee
from .pen import Sk, both, poly, rect, shape, union

PROP = {
    "H": 0.74,
    "O": 1.02,
    "E": 0.56,
    "F": 0.54,
    "L": 0.53,
    "T": 0.76,
    "B": 0.61,
    "P": 0.58,
    "R": 0.64,
    "D": 0.77,
    "C": 0.86,
    "G": 0.90,
    "S": 0.60,
    "U": 0.72,
    "J": 0.42,
    "A": 0.86,
    "V": 0.84,
    "W": 1.22,
    "M": 0.96,
    "N": 0.78,
    "K": 0.70,
    "X": 0.76,
    "Y": 0.78,
    "Z": 0.70,
}
MONO = {
    "H": 432,
    "O": 462,
    "E": 392,
    "F": 384,
    "L": 384,
    "T": 464,
    "B": 424,
    "P": 414,
    "R": 436,
    "D": 442,
    "C": 442,
    "G": 452,
    "S": 412,
    "U": 432,
    "J": 380,
    "A": 494,
    "V": 486,
    "W": 524,
    "M": 504,
    "N": 432,
    "K": 456,
    "X": 474,
    "Y": 486,
    "Z": 402,
}
FAMILY_WIDTH = {"display": 1.0, "sans": 0.955, "serif": 0.99}


def width(K, key):
    """Outer ink width of a capital."""
    more = K.SC - K.SC / K.grow
    if K.mono:
        return MONO[key] + 0.3 * more
    wide = 1.7 if key in "MW" else 1.0
    return PROP[key] * K.cap * FAMILY_WIDTH.get(K.family, 1.0) + wide * 0.9 * more


def cstem(K, x, y0=0.0, y1=None, head=True, foot=True, w=None):
    """A capital stem: flared in the display face, serifed in the Serif."""
    y1 = K.cap if y1 is None else y1
    w = K.SC if w is None else w
    if K.display:
        return K.stem(x, y0, y1, w)
    parts = [K.stem(x, y0, y1, w, 0, 0)]
    if K.serif:
        if head:
            parts.append(K.foot(x, y1, None, None, w, up=True))
        if foot:
            parts.append(K.foot(x, y0, None, None, w))
    return union(parts)


def arm(K, x0, x1, y, kind, h=None):
    """A horizontal arm from x0 to x1. kind: 'top' and 'bot' give y as the outer edge, 'mid' as the centre."""
    h = K.HC if h is None else h
    S, cap = K.SC, K.cap
    span = x1 - x0
    if K.display:
        if kind == "mid":
            return K.lean(
                shape(
                    [
                        C(x0, y + h * 0.48),
                        (
                            "c",
                            C(x0 + span * 0.4, y + h * 0.48),
                            C(x1 - span * 0.3, y + h * 0.50),
                            C(x1 + S * 0.03, y + h * 0.68),
                        ),
                        C(x1 - S * 0.03, y - h * 0.68),
                        (
                            "c",
                            C(x1 - span * 0.3, y - h * 0.50),
                            C(x0 + span * 0.4, y - h * 0.48),
                            C(x0, y - h * 0.48),
                        ),
                    ]
                )
            )
        d = -1 if kind == "top" else 1
        return K.lean(
            shape(
                [
                    C(x0, y),
                    C(x1 + S * 0.06, y),
                    C(x1 - S * 0.02, y + d * h * 1.34),
                    ("c", C(x1 - span * 0.3, y + d * h * 1.02), C(x0 + span * 0.42, y + d * h), C(x0, y + d * h)),
                ]
            )
        )
    if kind == "mid":
        bar = rect(x0, y - h / 2, x1, y + h / 2)
    elif kind == "top":
        bar = rect(x0, y - h, x1, y)
    else:
        bar = rect(x0, y, x1, y + h)
    if not K.serif:
        return K.lean(bar)
    # the Serif's beak: a vertical cut end, bracketed back into the arm
    if kind == "mid":
        bl, bw = cap * 0.105, S * 0.62
        beak = shape(
            [
                C(x1, y + bl),
                C(x1, y - bl),
                ("c", C(x1 - bw * 0.2, y - h * 0.9), C(x1 - bw * 0.6, y - h / 2), C(x1 - bw, y - h / 2)),
                C(x1 - bw, y + h / 2),
                ("c", C(x1 - bw * 0.6, y + h / 2), C(x1 - bw * 0.2, y + h * 0.9), C(x1, y + bl)),
            ]
        )
    else:
        d = -1 if kind == "top" else 1
        bl, bw = cap * (0.235 if kind == "top" else 0.27), S * 0.95
        beak = shape(
            [
                C(x1 + S * 0.04, y),
                C(x1 + S * 0.04, y + d * bl),
                C(x1 + S * 0.04 - S * 0.16, y + d * bl),
                ("c", C(x1 - S * 0.20, y + d * h * 1.5), C(x1 - bw * 0.62, y + d * h), C(x1 - bw, y + d * h)),
                C(x1 - bw, y),
            ]
        )
    return K.lean(union([bar, beak]))


def capring(K, cx, w, y0=0.0, y1=None, sq=None):
    y1 = K.cap if y1 is None else y1
    return ring(K, cx, w, y0, y1, S=K.SC * 1.02, H=K.HC, sq=sq)


@roman("H", "I")
def _H(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    if ch == "I":
        if K.mono:
            return G(K.stem(0, 0, cap, S, 0, 0), K.slabs(0, cap, 160, 160, up=True), K.slabs(0, 0, 160, 160))
        return G(cstem(K, 0))
    w = width(K, "H")
    bar = K.bar(S / 2, w - S / 2, cap * (0.52 if K.display else 0.515), H)
    return G(cstem(K, S / 2), cstem(K, w - S / 2), bar)


@roman("E", "F", "L")
def _E(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    w = width(K, ch)
    x0 = S / 2
    parts = [cstem(K, x0)]
    if ch in "EF":
        parts.append(arm(K, x0, w, cap, "top"))
        parts.append(
            arm(K, x0, w - cap * (0.09 if ch == "F" else 0.075), cap * (0.50 if ch == "F" else 0.52), "mid", H * 0.96)
        )
    if ch in "EL":
        parts.append(arm(K, x0, w + cap * (0.02 if ch == "E" else 0.0), 0, "bot"))
    return G(*parts)


@roman("T")
def _T(K, ch):
    _S, _H, cap = K.SC, K.HC, K.cap
    w = width(K, "T")
    right = arm(K, w / 2, w, cap, "top")
    left = K.lean(arm(_Upright(K), w / 2, w, cap, "top").transform(-1, 0, 0, 1, w, 0))
    return G(cstem(K, w / 2, head=False), left, right)


class _Upright:
    """A view of the kit that draws upright, for parts that are mirrored before they lean."""

    def __init__(self, K):
        self.__dict__.update(K.__dict__)
        self.K = K

    def lean(self, s):
        return s

    def __getattr__(self, name):
        return getattr(self.K, name)


@roman("O", "Q")
def _O(K, ch):
    S, _H, cap = K.SC, K.HC, K.cap
    w = width(K, "O")
    parts = [capring(K, w / 2, w)]
    if ch == "Q":
        t = S * 0.92
        parts.append(K.line(w * 0.56, cap * 0.20, w * 0.93, -cap * 0.15, t * 1.25, 0, 0))
    return G(*parts)


@roman("C", "G")
def _C(K, ch):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = width(K, ch)
    cx = w * 0.53
    yt, yb = cap + ov - H / 2, -ov + H / 2
    if K.serif:
        sk = Sk(w - S * 0.50, cap * 0.725, 100).to(cx + S * 0.1, yt, 180, t0=0.9)
    else:
        sk = Sk(w - S * 0.34, cap * 0.79, 134).to(cx + S * 0.08, yt, 180, t0=0.95)
    sk.to(S * 0.51, cap * 0.5, -90, k=K.sq).to(cx + S * 0.14, yb, 0, k=K.sq)
    pen_args = {"S": S * 1.02, "H": H}
    if ch == "C":
        sk.to(w - S * (0.22 if not K.serif else 0.14), cap * 0.205, 46 if not K.serif else 42)
        if K.display:
            ink = K.stroke(
                sk,
                K.pen(flare0=(K.tail, cap * 0.26, -1), flare1=(K.tail * 0.7, cap * 0.22, -1), **pen_args),
                start=("tip", 24),
                end=("tip", 20),
            )
        elif K.serif:
            ink = K.stroke(
                sk,
                K.pen(flare0=(K.tail, cap * 0.24, -1), thin1=(0.86, cap * 0.22), **pen_args),
                start=("tip", 6),
                end=90,
            )
        else:
            ink = K.stroke(sk, K.pen(**pen_args), start=90 if K.mono else None, end=90 if K.mono else None)
        return G(ink)
    xr = w - S * 0.52
    sk.to(xr, cap * 0.30, 90, k=K.sq).line(xr, cap * 0.47)
    if K.display:
        ink = K.stroke(sk, K.pen(flare0=(K.tail, cap * 0.26, -1), **pen_args), start=("tip", 24))
    elif K.serif:
        ink = K.stroke(sk, K.pen(flare0=(K.tail, cap * 0.24, -1), **pen_args), start=("tip", 6))
    else:
        ink = K.stroke(sk, K.pen(**pen_args), start=90 if K.mono else None)
    bar = K.bar(w * 0.52, xr + S * 0.5, cap * 0.47 - H / 2, H)
    parts = [ink, bar]
    if K.serif:
        parts.append(K.foot(xr, cap * 0.47, K.serif_l * 0.5, K.serif_l * 0.3, S * 1.02, up=True, h=K.serif_h * 0.9))
    return G(*parts)


def cbowl(K, x0, x1, y0, y1, run=0.26, S=None):
    """A capital bowl leaving the stem at x0 square, reaching x1, between y0 and y1 (outer edges)."""
    S = S or K.SC
    H = K.HC
    flat = (x1 - x0) * run
    sk = Sk(x0, y1 - H / 2, 0).line(x0 + flat, y1 - H / 2).to(x1 - S / 2, (y0 + y1) / 2, -90, k=K.sq)
    sk.to(x0 + flat, y0 + H / 2, 180, k=K.sq).line(x0, y0 + H / 2)
    return K.stroke(sk, K.pen(S=S, H=H))


@roman("D", "B", "P", "R")
def _D(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    w = width(K, ch)
    x0 = S / 2
    if ch == "D":
        return G(cstem(K, x0), cbowl(K, x0, w, 0, cap, 0.22, S * 1.02))
    if ch == "B":
        ym = cap * 0.535
        return G(
            cstem(K, x0),
            cbowl(K, x0, w - cap * 0.045, ym - H / 2, cap, 0.30, S * 0.96),
            cbowl(K, x0, w, 0, ym + H / 2, 0.28, S * 1.02),
        )
    ym = cap * (0.455 if ch == "P" else 0.475)
    parts = [cstem(K, x0), cbowl(K, x0, w if ch == "P" else w - cap * 0.03, ym - H / 2, cap, 0.28)]
    if ch == "R":
        t = S * 0.98
        xa, xb = x0 + (w - x0) * 0.42, w - t * 0.56
        leg = K.diag(xa, ym + H * 0.2, xb, 0, t)
        leg = both(leg, K.lean(rect(x0, -50, w + 300, ym)))
        parts.append(leg)
        if K.serif:
            parts.append(K.foot(xb + t * 0.08, 0, K.serif_l * 0.5, K.serif_l * 0.8, t * 1.1))
    return G(*parts)


@roman("S")
def _S(K, ch):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = width(K, "S")
    cx = w / 2
    yt, yb = cap + ov - H / 2, -ov + H / 2
    ws = S * 1.0
    ratio = H / ws
    ser = K.serif
    sk = Sk(w - S * (0.34 if not ser else 0.44), cap * (0.79 if not ser else 0.735), 130 if not ser else 104)
    sk.to(cx + S * 0.04, yt, 180, t0=0.95).to(S * 0.56, cap * 0.745, -90, k=0.56)
    sk.to(cx, cap * 0.515, -27, t0=0.9, t1=1.0).to(w - S * 0.52, cap * 0.27, -90, t0=1.0, t1=0.9)
    sk.to(cx - S * 0.04, yb, 180, k=0.56)
    sk.to(S * (0.24 if not ser else 0.38), cap * (0.205 if not ser else 0.27), 130 if not ser else 104, t1=0.95)
    tip = (ratio, cap * 0.5)
    if K.display:
        ink = K.stroke(sk, K.pen(S=ws, even=True, thin0=tip, thin1=tip), start=("tip", 22), end=("tip", 22))
    elif ser:
        ink = K.stroke(
            sk,
            K.pen(
                S=ws,
                even=True,
                thin0=(ratio * 1.1, cap * 0.5),
                thin1=(ratio * 1.1, cap * 0.5),
                flare0=(K.tail * 0.7, cap * 0.16, -1),
                flare1=(K.tail * 0.7, cap * 0.16, 1),
            ),
            start=("tip", 5),
            end=("tip", 5),
        )
    else:
        ink = K.stroke(
            sk, K.pen(S=ws, even=True, thin0=tip, thin1=tip), start=90 if K.mono else None, end=90 if K.mono else None
        )
    return G(ink)


@roman("U", "J")
def _U(K, ch):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = width(K, ch)
    if ch == "U":
        x0, x1 = S / 2, w - S / 2
        r = cap * 0.36
        sk = Sk(x0, cap).line(x0, r).to(w / 2, -ov + H / 2, 0, k=K.sq).to(x1, r, 90, k=K.sq).line(x1, cap)
        parts = [
            K.stroke(
                sk,
                K.pen(
                    S=S,
                    H=H,
                    flare0=(K.flare, cap * 0.3) if K.flare else None,
                    flare1=(K.flare, cap * 0.3) if K.flare else None,
                ),
            )
        ]
        if K.serif:
            parts += [K.foot(x0, cap, None, None, S, up=True), K.foot(x1, cap, None, None, S, up=True)]
        return G(*parts)
    x1 = w - S / 2
    r = cap * 0.30
    sk = (
        Sk(x1, cap)
        .line(x1, r)
        .to(x1 - (w - S) * 0.52, -ov + H / 2, 180, k=K.sq)
        .to(S * 0.3, cap * 0.17, 138, t1=1.05)
    )
    tail = (K.tail, cap * 0.22, 1) if K.tail else None
    ink = K.stroke(
        sk,
        K.pen(S=S, H=H, flare1=tail, flare0=(K.flare, cap * 0.3) if K.flare else None),
        end=("tip", 22) if K.display else (90 if K.serif or K.mono else None),
    )
    parts = [ink]
    if K.serif:
        parts.append(K.foot(x1, cap, None, None, S, up=True))
    if K.mono:
        parts.append(K.slabs(x1, cap, S * 0.5 + 150, 0, up=True))
    return G(*parts)


def thick_thin(K):
    """Thicknesses of a heavy and a light diagonal."""
    if K.serif:
        return K.SC * 1.02, K.HC * 1.25
    return K.SC * 0.97, K.SC * 0.90


@roman("A", "V")
def _A(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    w = width(K, ch)
    heavy, light = thick_thin(K)
    if ch == "V":
        ink, _, _ = vee(K, 0, w, cap, -K.ov * 0.5, heavy, light, S * 0.40)
        parts = [ink]
        if K.serif:
            parts += [
                K.foot(heavy * 0.56, cap, None, None, heavy, up=True),
                K.foot(w - light * 0.62, cap, K.serif_l * 0.85, K.serif_l * 0.85, light * 1.1, up=True),
            ]
        return G(*parts)
    ink, _apex, xm = vee(K, 0, w, 0, cap + K.ov * 0.5, light, heavy, S * 0.40)
    yb = cap * 0.27
    flat = S * 0.40
    hl = light * abs(C(xm - flat / 2, cap + K.ov * 0.5)) / (cap + K.ov * 0.5)
    hr = heavy * abs(C(w - xm - flat / 2, cap + K.ov * 0.5)) / (cap + K.ov * 0.5)
    u = (yb + H / 2) / (cap + K.ov * 0.5)
    bar = K.bar(hl * 0.5 + (xm - flat / 2) * u, w - hr * 0.5 - (w - xm - flat / 2) * u, yb + H / 2, H * 0.96)
    parts = [ink, bar]
    if K.serif:
        parts += [
            K.foot(light * 0.62, 0, K.serif_l * 0.85, K.serif_l * 0.85, light * 1.1),
            K.foot(w - heavy * 0.56, 0, None, None, heavy),
        ]
    return G(*parts, top=xm)


@roman("W")
def _W(K, ch):
    S, cap = K.SC, K.cap
    w = width(K, "W")
    heavy, light = thick_thin(K)
    heavy, light = heavy * 0.93, light * 0.95
    if K.mono:
        heavy, light = heavy * 0.86, light * 0.88
    overlap = S * (0.56 if not K.serif else 0.48)
    half = (w + overlap) / 2
    a, _, _ = vee(K, 0, half, cap, -K.ov * 0.5, heavy, light, S * 0.36)
    b, _, _ = vee(K, half - overlap, w, cap, -K.ov * 0.5, heavy, light, S * 0.36)
    parts = [a, b]
    if K.serif:
        parts += [
            K.foot(heavy * 0.56, cap, None, None, heavy, up=True),
            K.foot(w - light * 0.62, cap, K.serif_l * 0.8, K.serif_l * 0.8, light * 1.1, up=True),
        ]
    return G(*parts)


@roman("M", "N")
def _M(K, ch):
    S, _H, cap = K.SC, K.HC, K.cap
    w = width(K, ch)
    heavy, light = thick_thin(K)
    if ch == "N":
        st = S * 0.94 if not K.serif else light * 1.05
        t = heavy if K.serif else S * 0.94
        run = abs(C(w - st, cap))
        hw = t * run / cap
        diag = K.lean(poly([C(0, cap), C(hw * 0.92, cap), C(w, 0), C(w - hw * 0.92, 0)]))
        parts = [
            K.stem(st / 2, 0, cap, st, *(() if K.display else (0, 0))),
            K.stem(w - st / 2, 0, cap, st, *(() if K.display else (0, 0))),
            diag,
        ]
        if K.serif:
            parts += [
                K.foot(st / 2, 0, None, None, st),
                K.foot(st / 2, cap, None, 0, st, up=True),
                K.foot(w - st / 2, cap, None, None, st, up=True),
            ]
        return G(*parts)
    sl, sr = (S * 0.92, S * 0.92) if not K.serif else (light * 1.05, heavy * 0.98)
    if K.mono:
        sl = sr = S * 0.86
    tl, tr = (heavy * 0.9, light * 0.92) if K.serif else (S * 0.86, S * 0.86)
    if K.mono:
        tl = tr = S * 0.78
    ink, _, _ = vee(K, sl * 0.12, w - sr * 0.12, cap, cap * (0.0 if not K.mono else 0.22), tl, tr, S * 0.34)
    parts = [
        K.stem(sl / 2, 0, cap, sl, *(() if K.display else (0, 0))),
        K.stem(w - sr / 2, 0, cap, sr, *(() if K.display else (0, 0))),
        ink,
    ]
    if K.serif:
        parts += [
            K.foot(sl / 2, 0, None, None, sl),
            K.foot(w - sr / 2, 0, None, None, sr),
            K.foot(sl / 2, cap, None, 0, sl, up=True),
            K.foot(w - sr / 2, cap, 0, None, sr, up=True),
        ]
    return G(*parts)


@roman("K", "X", "Y", "Z")
def _K(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    w = width(K, ch)
    heavy, light = thick_thin(K)
    sl = K.serif_l * 0.8
    if ch == "K":
        x0 = S / 2
        yj = cap * 0.44
        arm_ = K.diag(x0 + S * 0.2, yj - cap * 0.09, w - light * 0.66, cap, light if K.serif else S * 0.9)
        arm_ = both(arm_, K.lean(rect(x0, -50, w + 300, cap)))
        leg = K.diag(
            x0 + S * 0.4 + (w - S) * 0.24, yj + cap * 0.10, w - heavy * 0.52, 0, heavy if K.serif else S * 0.98
        )
        parts = [cstem(K, x0), arm_, leg]
        if K.serif:
            parts += [
                K.foot(w - light * 0.66, cap, sl, sl, light * 1.1, up=True),
                K.foot(w - heavy * 0.54, 0, sl, sl, heavy * 1.08),
            ]
        return G(*parts)
    if ch == "X":
        a = K.diag(heavy * 0.60, cap, w - heavy * 0.56, 0, heavy if K.serif else S * 0.96)
        b = K.diag(light * 0.56, 0, w - light * 0.64, cap, light if K.serif else S * 0.90)
        parts = [a, b]
        if K.serif:
            parts += [
                K.foot(heavy * 0.60, cap, sl, sl, heavy, up=True),
                K.foot(w - light * 0.64, cap, sl, sl, light * 1.1, up=True),
                K.foot(light * 0.56, 0, sl, sl, light * 1.1),
                K.foot(w - heavy * 0.56, 0, sl, sl, heavy),
            ]
        return G(*parts)
    if ch == "Y":
        yj = cap * 0.40
        tl, tr = (heavy, light) if K.serif else (S * 0.95, S * 0.9)
        ink, _apex, xm = vee(K, 0, w, cap, yj - S * 0.3, tl, tr, S * 0.9)
        stem = cstem(K, xm, 0, yj, head=False)
        parts = [ink, stem]
        if K.serif:
            parts += [
                K.foot(tl * 0.56, cap, sl, sl, tl, up=True),
                K.foot(w - tr * 0.62, cap, sl, sl, tr * 1.1, up=True),
            ]
        return G(*parts, top=xm)
    hb = H * (1.0 if not K.serif else 1.06)
    td = S * 0.98 if not K.serif else heavy
    run = abs(C(w - S * 1.0, cap - hb))
    hw = td * run / (cap - hb)
    diag_ = K.lean(poly([C(0, 0), C(hw, 0), C(w, cap), C(w - hw, cap)]))
    if K.serif:
        top = arm(_Upright(K), -w, -S * 0.05, cap, "top")
        top = top.transform(-1, 0, 0, 1, 0, 0)
        top = K.lean(top)
        return G(top, arm(K, 0, w + cap * 0.02, 0, "bot"), diag_)
    return G(K.bar(S * 0.04, w, cap - hb / 2, hb), K.bar(0, w + S * 0.04, hb / 2, hb), diag_)
