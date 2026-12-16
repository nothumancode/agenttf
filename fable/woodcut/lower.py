"""The upright lowercase of all four families. One skeleton each; the family decides the
stroke, the heads and feet, how deep the knife goes and whether there are ears and eyes."""

from math import radians, tan

from .geom import C
from .glyph import G, roman
from .pen import Sk, both, minus, poly, rect, shape, union


def feet(K):
    """Foot and head serifs belong to the upright Serif; its italic has entries and exits."""
    return K.serif and not K.italic


def tailpen(K, start=True, reach=None, side=0, **kw):
    """A stroke that swells into its free end: the brush tail."""
    reach = reach or K.xh * 0.34
    if K.tail:
        kw["flare0" if start else "flare1"] = (K.tail, reach, side)
    return K.pen(**kw)


def arch(K, x0, x1, top=None, y0=0.0, br=None, flare=True, S=None, out=False):
    """Out of the left stem at the branch, over, and down the right stem to y0.
    With `out`, an italic's last stem leaves by its exit."""
    S = S or K.S
    H, xh = K.H, K.xh
    top = xh if top is None else top
    br = K.branch if br is None else br
    span = x1 - x0
    sk = Sk(x0 + S * 0.10, top - br * xh, 72 if br > 0.45 else 84)
    sk.to(x0 + span * (0.56 if span > xh * 0.5 else 0.6), top + K.ov - H / 2, 0, t0=1.05)
    sk.to(x1, top - xh * 0.40, -90, k=K.sq)
    thin = (0.55 if K.display else 0.5, br * xh * 0.9)
    if out and K.exit == "curve":
        reach = xh * (0.30 if K.serif else 0.27) + S * 0.2
        sk.line(x1, xh * 0.24).to(x1 + reach * 0.52, -K.ov + H * 0.5, 0, k=0.62).to(x1 + reach, xh * 0.15, 50, t1=1.0)
        return K.stroke(sk, K.pen(S=S, thin0=thin, thin1=(0.7, xh * 0.2)), end=90)
    sk.line(x1, y0)
    ink = K.stroke(sk, K.pen(S=S, thin0=thin, flare1=(K.flare, xh * 0.3) if flare and K.flare else None))
    if out and K.exit == "wedge":
        ink = union([ink, K.wedge(x1, S)])
    return ink


def bowl(K, xs, xe, y0, y1, side=1):
    """A bowl hung on the stem at xs, bulging to xe on the given side."""
    S, H, ov = K.S, K.H, K.ov
    h = y1 - y0
    deep = K.branch > 0.45

    def X(x):
        return xs + side * x

    def A(a):
        return a if side > 0 else 180 - a

    span = abs(xe - xs)
    mid = span * 0.5 + S * 0.05
    sk = Sk(X(S * 0.12), y1 - (0.47 if deep else 0.40) * h, A(70 if deep else 85))
    sk.to(X(mid), y1 + ov - H / 2, A(0), t0=1.1)
    sk.to(X(span - S / 2), y0 + h * 0.49, -90, k=K.sq)
    sk.to(X(mid - S * 0.08), y0 - ov + H / 2, A(180), k=K.sq)
    sk.to(X(S * 0.1), y0 + (0.30 if deep else 0.34) * h, A(118 if deep else 105), t1=1.05)
    thin = (0.55, 0.56) if deep else (0.52, 0.56)
    return K.stroke(sk, K.pen(thin0=(thin[0], h * 0.42), thin1=(thin[1], h * 0.34)))


def ring(K, cx, w, y0, y1, S=None, H=None, sq=None):
    """A closed bowl: o, O, 0."""
    S = S or K.S
    H = H or K.H
    sq = sq or K.sq
    rx = (w - S) / 2
    yt, yb, ym = y1 + K.ov - H / 2, y0 - K.ov + H / 2, (y0 + y1) / 2
    sk = (
        Sk(cx, yt, 180).to(cx - rx, ym, -90, k=sq).to(cx, yb, 0, k=sq).to(cx + rx, ym, 90, k=sq).to(cx, yt, 180, k=sq)
    )
    return K.stroke(sk, K.pen(S=S, H=H), closed=True)


def vee(K, x0, x1, yt, yb, tl, tr, flat=None):
    """Two diagonals meeting at an apex (at yb; above yt for A), drawn as one outline so the
    crotch is a clean cut. tl, tr are the strokes' thicknesses; returns the shape, the inner
    apex and the x of the outer one."""
    h = abs(yt - yb)
    flat = K.S * 0.42 if flat is None else flat
    xm = (x0 + x1) / 2 + (tl - tr) * 0.25
    left, right = C(xm - flat / 2, yb) - C(x0, yt), C(xm + flat / 2, yb) - C(x1, yt)
    hl, hr = tl * abs(left) / h, tr * abs(right) / h
    a, b = C(x0 + hl, yt), C(x1 - hr, yt)
    den = left.real * right.imag - left.imag * right.real
    t = ((b - a).real * right.imag - (b - a).imag * right.real) / den
    apex = a + left * t
    return K.lean(poly([C(x0, yt), a, apex, b, C(x1, yt), C(xm + flat / 2, yb), C(xm - flat / 2, yb)])), apex, xm


def tittle(K, x, y=None, w=None):
    """The dot. In the display face it is the chip cut from the stem below it."""
    S = w or K.S
    y = K.xh + K.xh * 0.34 if y is None else y
    if K.display:
        half, h = S * 0.74, S * 0.86
        return K.lean(
            shape(
                [
                    C(x - half, y + h / 2),
                    ("c", C(x - half * 0.3, y + h * 0.56), C(x + half * 0.3, y + h * 0.56), C(x + half, y + h / 2)),
                    C(x, y - h / 2),
                ]
            )
        )
    r = S * (0.60 if K.serif else 0.58)
    return K.lean(
        shape(
            [
                C(x + r, y),
                ("c", C(x + r, y + r * 0.62), C(x + r * 0.62, y + r), C(x, y + r)),
                ("c", C(x - r * 0.62, y + r), C(x - r, y + r * 0.62), C(x - r, y)),
                ("c", C(x - r, y - r * 0.62), C(x - r * 0.62, y - r), C(x, y - r)),
                ("c", C(x + r * 0.62, y - r), C(x + r, y - r * 0.62), C(x + r, y)),
            ]
        )
    )


def bitten(K, x, top, w=None):
    """An x-height stem top that has lost its chip (display i and j)."""
    w = w or K.S
    b = w * (1 + K.flare) / 2 + 30
    d = w * 0.26
    return K.lean(
        poly(
            [
                C(x - b, top + 30 * d / b),
                C(x, top - d),
                C(x + b, top + 30 * d / b),
                C(x + b, top + 90),
                C(x - b, top + 90),
            ]
        )
    )


@roman("n", "h", "m")
def _n(K, ch):
    S, xh = K.S, K.xh
    cn = K.cn * (0.84 if ch == "m" else 1.0)
    if K.mono and ch == "m":
        cn = (K.cn + 2 * S + 78 - 3 * S * 0.88) / 2
    Sm = S * 0.88 if (K.mono and ch == "m") else S
    x0, x1 = 0.0, cn + Sm
    top = K.asc if ch == "h" else xh
    parts = [K.vstem(x0, 0, top, "asc" if ch == "h" else "x", "base", Sm), arch(K, x0, x1, S=Sm, out=ch != "m")]
    if feet(K):
        parts.append(K.foot(x1, 0))
    if ch == "m":
        x2 = x1 + cn + Sm
        parts.append(arch(K, x1, x2, S=Sm, out=True))
        if feet(K):
            parts.append(K.foot(x2, 0))
    return G(*parts)


@roman("u")
def _u(K, ch):
    S, H, xh = K.S, K.H, K.xh
    x0, x1 = 0.0, K.cn + S
    br = K.branch
    sk = Sk(x0, xh).line(x0, xh * 0.40).to(x0 + (x1 - x0) * 0.44, -K.ov + H / 2, 0, k=K.sq)
    sk.to(x1 - S * 0.10, br * xh, 80 if br > 0.45 else 84, t1=1.05)
    parts = [
        K.stroke(
            sk,
            K.pen(thin1=(0.42 if K.display else 0.5, br * xh * 0.9), flare0=(K.flare, xh * 0.3) if K.flare else None),
        ),
        K.vstem(x1, 0, xh, "x", "r"),
    ]
    if feet(K):
        parts.append(K.foot(x0, xh, None, 0, up=True))
    elif K.italic:
        cutter, flag = K.entry(x0, xh)
        if cutter is not None:
            parts[0] = union([minus(parts[0], cutter), flag])
    return G(*parts)


@roman("r")
def _r(K, ch):
    S, H, xh = K.S, K.H, K.xh
    x0 = 0.0
    reach = K.cn * (0.74 if not K.mono else 1.02)
    br = K.branch
    sk = Sk(x0 + S * 0.10, xh - br * xh, 80 if br > 0.45 else 84)
    if K.serif or K.mono:
        sk.to(x0 + reach * 0.62, xh + K.ov - H / 2, 0, t0=1.05).to(x0 + reach + S * 0.22, xh * 0.80, -72, t1=0.9)
        arm = K.stroke(
            sk,
            K.pen(thin0=(0.5, br * xh * 0.9), flare1=(0.34 if K.mono else K.tail * 0.62, xh * 0.3, 1)),
            end=0 if K.serif else 10,
        )
    else:
        sk.to(x0 + reach + S * 0.3, xh + K.ov - H / 2 - xh * 0.035, -16, t0=1.05, t1=1.1)
        arm = K.stroke(
            sk,
            tailpen(K, False, side=1, thin0=(0.42 if K.display else 0.5, br * xh * 0.9)),
            end=("tip", 20) if K.display else None,
        )
    if K.mono:
        stem = union(
            [
                K.stem(x0, 0, xh, S, 0, 0),
                K.slabs(x0, 0, S * 0.5 + 104, S * 0.5 + 124),
                K.slabs(x0, xh, S * 0.5 + 92, 0, up=True),
            ]
        )
    else:
        stem = K.vstem(x0, 0, xh, "x", "base")
    return G(stem, arm)


@roman("i", "ı", "j", "ȷ")
def _i(K, ch):
    S, H, xh = K.S, K.H, K.xh
    x0 = 0.0
    parts, cut = [], []
    if ch in "iı":
        if K.mono and not K.italic:
            parts += [
                K.stem(x0, 0, xh, S, 0, 0),
                K.slabs(x0, xh, S * 0.5 + 118, 0, up=True),
                K.slabs(x0, 0, S * 0.5 + 150, S * 0.5 + 150),
            ]
        else:
            parts.append(K.vstem(x0, 0, xh, "x", "r" if K.italic else "base"))
    else:
        depth = K.desc
        hook = xh * (0.34 if not K.mono else 0.50)
        sk = Sk(x0, xh).line(x0, depth + hook * 0.9).to(x0 - hook * 0.62, depth - K.ov + H / 2, 180, k=K.sq)
        sk.to(x0 - hook * 1.22, depth + xh * 0.07, 148, t1=1.1)
        parts.append(
            K.stroke(sk, K.pen(flare1=(min(0.22, K.tail), xh * 0.26, 1)), end=("tip", 22) if K.display else None)
        )
        if feet(K):
            parts.append(K.foot(x0, xh, None, 0, up=True))
        elif K.italic:
            cutter, flag = K.entry(x0, xh)
            if cutter is not None:
                parts[-1] = union([minus(parts[-1], cutter), flag])
        if K.mono and not K.italic:
            parts.append(K.slabs(x0, xh, S * 0.5 + 126, 0, up=True))
    if K.display:
        cut.append(bitten(K, x0, xh))
    if ch in "ij":
        parts.append(tittle(K, x0 - (S * 0.2 if K.mono else 0)))
    return G(*parts, cut=cut, top=x0)


@roman("l")
def _l(K, ch):
    S, H = K.S, K.H
    if K.mono and not K.italic:
        sk = Sk(0, K.asc).line(0, 168).to(143, H / 2, 0, k=0.69).line(216, H / 2)
        return G(K.stroke(sk), K.slabs(0, K.asc, S * 0.5 + 128, 0, up=True))
    parts = [K.vstem(0, 0, K.asc, "asc", "r" if K.italic else "base")]
    if K.sans:
        # the wedge foot: a straight knife spur that tells l from I
        w, h = S * 0.62, S * 0.86
        parts.append(K.lean(poly([C(S / 2 - 1, 0), C(S / 2 + w, 0), C(S / 2 - 1, h)])))
    return G(*parts)


@roman("b", "d", "p", "q")
def _b(K, ch):
    S, xh = K.S, K.xh
    side = 1 if ch in "bp" else -1
    span = K.co * 0.98 + S * 1.5
    xs = 0.0 if side > 0 else span - S / 2
    xe = xs + side * (span - S / 2)
    asc = ch in "bd"
    y0, y1 = (0, K.asc) if asc else (K.desc, xh)
    head = "asc" if asc else "x"
    if feet(K):
        stem = union(
            [
                K.stem(xs, y0, y1, S, 0, 0),
                K.foot(xs, y1, None if (ch != "q") else 0, 0, up=True) if ch != "q" else None,
                K.foot(xs, y0, None, None) if ch in "pq" else (K.foot(xs, y0, 0, None) if ch == "d" else None),
            ]
        )
    else:
        stem = K.vstem(xs, y0, y1, head if ch != "q" else None, "r" if ch == "d" else "base")
    return G(stem, bowl(K, xs, xe, 0, xh, side))


@roman("o")
def _o(K, ch):
    w = K.co * 1.04 + 2 * K.S
    return G(ring(K, w / 2, w, 0, K.xh))


@roman("c")
def _c(K, ch):
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    w = K.co * (0.96 if not K.mono else 1.06) + S * 1.72
    cx = w * 0.52
    yt, yb = xh + ov - H / 2, -ov + H / 2
    if K.serif:
        sk = Sk(w - S * 0.52, xh * 0.70, 100).to(cx + S * 0.05, yt, 180, t0=0.9)
    else:
        sk = Sk(w - S * 0.36, xh * (0.775 if K.display else 0.79), 132 if K.display else 138).to(
            cx + S * 0.05, yt, 180, t0=0.95
        )
    sk.to(S / 2, xh * 0.5, -90, k=K.sq).to(cx + S * 0.12, yb, 0, k=K.sq)
    sk.to(
        w - S * (0.26 if not K.serif else 0.12),
        xh * (0.215 if not K.serif else 0.22),
        46 if not K.serif else 40,
        t1=1.0,
    )
    if K.display:
        ink = K.stroke(
            sk,
            K.pen(flare0=(K.tail, xh * 0.34, -1), flare1=(K.tail * 0.7, xh * 0.3, -1)),
            start=("tip", 24),
            end=("tip", 20),
        )
    elif K.serif:
        ink = K.stroke(sk, K.pen(flare0=(K.tail, xh * 0.30, -1), thin1=(0.86, xh * 0.3)), start=("tip", 6), end=90)
    else:
        ink = K.stroke(sk, K.pen(), start=90 if K.mono else None, end=90 if K.mono else None)
    return G(ink)


@roman("e")
def _e(K, ch):
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    w = K.co * (1.0 if not K.mono else 1.04) + S * 1.84
    cx = w / 2
    slope = tan(radians(K.rise))
    yb = xh * (0.47 if K.display else 0.50)
    hb = H * (0.94 if not K.serif else 0.9)
    xr, xl = w - S * 0.5, S * 0.5
    pr = C(xr, yb + (xr - cx) * slope)
    pl = C(xl, yb + (xl - cx) * slope)
    sk = Sk(pr.real, pr.imag - hb * 0.5, 90).line(pr.real, pr.imag + hb * 0.5)
    sk.to(cx + S * 0.02, xh + ov - H / 2, 180, t0=0.95).to(S / 2, xh * 0.5, -90, k=K.sq)
    sk.to(cx + S * 0.10, -ov + H / 2, 0, k=K.sq)
    if K.serif:
        sk.to(w - S * 0.14, xh * 0.20, 40, t1=1.0)
        ink = K.stroke(sk, K.pen(thin1=(0.84, xh * 0.3)), start=K.rise, end=90)
    elif K.display:
        sk.to(w - S * 0.22, xh * 0.20, 52, t1=1.0)
        ink = K.stroke(sk, K.pen(flare1=(K.tail * 0.9, xh * 0.34, -1)), start=K.rise, end=("tip", 26))
    else:
        sk.to(w - S * 0.28, xh * 0.205, 48, t1=1.0)
        ink = K.stroke(sk, K.pen(), start=K.rise, end=90 if K.mono else None)
    edge = w - S * 0.5 * (1 - K.pen()(1j, 0, 1e6) / S) - 0.5
    bar = K.lean(
        poly(
            [
                pl - C(0, hb / 2),
                C(edge, pr.imag + (edge - xr) * slope - hb / 2),
                C(edge, pr.imag + (edge - xr) * slope + hb / 2),
                pl + C(0, hb / 2),
            ]
        )
    )
    return G(ink, bar)


@roman("a")
def _a(K, ch):
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    w = K.cn * (1.0 if not K.mono else 1.1) + S * (1.55 if not K.mono else 1.6)
    xr = w - S / 2
    slope = tan(radians(K.rise if K.display else 6.0))
    top = Sk(w * 0.13, xh * (0.775 if K.display else 0.79), 58 if K.display else 50)
    top.to(w * 0.50, xh + ov - H / 2, 0, t0=0.95).to(xr, xh * 0.64, -90, k=K.sq).line(xr, 0)
    if K.display:
        hook = K.stroke(top, K.pen(flare0=(K.tail, xh * 0.34, 1), flare1=(K.flare, xh * 0.3)), start=("tip", 20))
    elif K.serif:
        hook = K.stroke(top, K.pen(flare0=(K.tail, xh * 0.30, 1)), start=("tip", 6))
    else:
        hook = K.stroke(top, K.pen(), start=80 if K.mono else None)
    xm = xr / 2 - S * 0.12
    y_join = xh * (0.60 if K.display else 0.585)
    run = w * (0.34 if K.display else 0.26)
    sk = Sk(xr, y_join, 180).line(xr - run, y_join - run * slope)
    sk.dir = C(-1, -slope) / abs(C(-1, -slope))
    sk.to(S / 2, xh * 0.275, -90).to(xm + S * 0.06, -ov + H / 2, 0, k=K.sq)
    sk.to(xr, xh * (0.235 if K.display else 0.25), 58 if K.display else 64, t1=1.1)
    belly = K.stroke(sk, K.pen(thin0=(0.92, xh * 0.3), thin1=(0.42 if K.display else 0.5, xh * 0.34)))
    parts = [hook, belly]
    if K.serif:
        parts.append(K.foot(xr, 0, 0, K.serif_l * 0.9))
    return G(*parts)


@roman("s")
def _s(K, ch):
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    w = K.cn * (0.94 if not K.mono else 1.12) + S * 1.5
    cx = w / 2
    yt, yb = xh + ov - H / 2, -ov + H / 2
    ws = S * (0.98 if not K.serif else 1.02)
    ratio = H / ws
    sk = Sk(
        w - S * (0.34 if not K.serif else 0.42), xh * (0.775 if not K.serif else 0.72), 128 if not K.serif else 104
    )
    sk.to(cx + S * 0.04, yt, 180, t0=0.95).to(S * 0.56, xh * 0.735, -90, k=0.56)
    sk.to(cx, xh * 0.505, -24, t0=0.9, t1=1.0).to(w - S * 0.54, xh * 0.275, -90, t0=1.0, t1=0.9)
    sk.to(cx - S * 0.04, yb, 180, k=0.56)
    sk.to(
        S * (0.26 if not K.serif else 0.36),
        xh * (0.215 if not K.serif else 0.275),
        128 if not K.serif else 104,
        t1=0.95,
    )
    tip = (ratio, xh * 0.52)
    if K.display:
        pen_ = K.pen(S=ws, even=True, thin0=tip, thin1=tip)
        ink = K.stroke(sk, pen_, start=("tip", 22), end=("tip", 22))
    elif K.serif:
        pen_ = K.pen(
            S=ws,
            even=True,
            thin0=(ratio * 1.1, xh * 0.5),
            thin1=(ratio * 1.1, xh * 0.5),
            flare0=(K.tail * 0.7, xh * 0.2, -1),
            flare1=(K.tail * 0.7, xh * 0.2, 1),
        )
        ink = K.stroke(sk, pen_, start=("tip", 5), end=("tip", 5))
    else:
        ink = K.stroke(
            sk, K.pen(S=ws, even=True, thin0=tip, thin1=tip), start=90 if K.mono else None, end=90 if K.mono else None
        )
    return G(ink)


@roman("t")
def _t(K, ch):
    S, H, xh = K.S, K.H, K.xh
    x0 = 0.0
    top = xh + xh * (0.27 if not K.mono else 0.30)
    reach = K.cn * (0.66 if not K.mono else 0.98)
    slope = tan(radians(K.rise * 0.85))
    sk = Sk(x0, top + 30).line(x0, xh * 0.34).to(x0 + reach * 0.62, -K.ov + H / 2, 0, k=K.sq)
    sk.to(x0 + reach + S * 0.34, xh * 0.125, 38, t1=1.05)
    if K.display:
        stem = K.stroke(sk, K.pen(flare1=(K.tail * 0.8, xh * 0.3, -1)), end=("tip", 24))
    elif K.serif:
        stem = K.stroke(sk, K.pen(thin1=(0.8, xh * 0.3)), end=90)
    else:
        stem = K.stroke(sk, K.pen(), end=90 if K.mono else None)
    stem = minus(
        stem,
        K.lean(
            poly([C(x0 - S, top + S * 0.16), C(x0 + S, top - S * 0.20), C(x0 + S, top + 90), C(x0 - S, top + 90)])
        ),
    )
    xa = x0 - (xh * 0.24 if not K.mono else S * 0.5 + 132)
    xb = x0 + reach + S * (0.16 if not K.mono else 0.3)
    bar = K.bar(xa, xb, xh - H * 0.5 + (xa - x0) * slope, H * (0.98 if not K.serif else 1.0), rise=(xb - xa) * slope)
    return G(stem, bar)


@roman("f")
def _f(K, ch):
    S, H, xh = K.S, K.H, K.xh
    x0 = 0.0
    reach = xh * (0.52 if K.display else 0.50) if not K.mono else K.cn * 0.98 + S * 0.4
    slope = tan(radians(K.rise * 0.85))
    sk = Sk(x0 + reach, K.asc - xh * (0.15 if not K.serif else 0.16), 112 if not K.serif else 100)
    sk.to(x0 + reach * 0.50, K.asc + K.ov - H / 2, 180, t0=0.9).to(x0, K.asc - xh * 0.36, -90, k=K.sq).line(x0, 0)
    if K.display:
        stem = K.stroke(sk, K.pen(flare0=(K.tail, xh * 0.3, -1), flare1=(K.flare, xh * 0.3)), start=("tip", 22))
    elif K.serif:
        stem = K.stroke(sk, K.pen(flare0=(K.tail, xh * 0.30, -1)), start=("tip", 6))
    else:
        stem = K.stroke(sk, K.pen(), start=90 if K.mono else None)
    xa = x0 - (xh * 0.24 if not K.mono else S * 0.5 + 128)
    xb = x0 + (xh * 0.40 if not K.mono else reach * 0.92)
    bar = K.bar(xa, xb, xh - H * 0.5 + (xa - x0) * slope, H * 0.98, rise=(xb - xa) * slope)
    parts = [stem, bar]
    if feet(K):
        parts.append(K.foot(x0, 0))
    if K.mono:
        parts.append(K.slabs(x0, 0, S * 0.5 + 128, S * 0.5 + 150))
    return G(*parts)


@roman("k")
def _k(K, ch):
    S, H, xh = K.S, K.H, K.xh
    x0 = 0.0
    w = K.cn * (1.0 if not K.mono else 1.12) + S * 1.3
    ta, tl = (S * 0.86, S * 0.98) if not K.serif else (H * 1.25, S * 1.0)
    yj = xh * 0.40
    arm = K.diag(x0 + S * 0.3, yj - xh * 0.08, w - S * 0.62, xh, ta)
    leg = K.diag(x0 + S * 0.55 + (w - S * 1.1) * 0.30, yj + xh * 0.12, w - S * 0.50, 0, tl)
    arm = both(arm, K.lean(rect(x0, -50, w + 200, xh)))
    parts = [K.vstem(x0, 0, K.asc, "asc", "base"), arm, leg]
    if feet(K):
        parts += [
            K.foot(w - S * 0.50 - S * 0.05, 0, K.serif_l * 0.7, K.serif_l * 0.7, w=S * 1.1),
            K.foot(w - S * 0.62, xh, K.serif_l * 0.75, K.serif_l * 0.75, w=H * 1.4, up=True),
        ]
    return G(*parts)


@roman("v", "w", "y")
def _v(K, ch):
    S, H, xh = K.S, K.H, K.xh
    tl, tr = (S * 0.95, S * 0.86) if not K.serif else (S * 1.0, H * 1.22)
    if ch == "w":
        tl, tr = tl * 0.94, tr * 0.96
        half = K.cn * (0.80 if not K.mono else 0.60) + S * 0.86
        if K.mono:
            tl, tr = tl * 0.86, tr * 0.9
        a, _, _ = vee(K, 0, half, xh, -K.ov * 0.6, tl, tr, S * 0.36)
        shift = half - S * (0.50 if not K.serif else 0.44)
        b, _, _ = vee(K, shift, shift + half, xh, -K.ov * 0.6, tl, tr, S * 0.36)
        parts = [a, b]
        if feet(K):
            parts += [
                K.foot(S * 0.5, xh, K.serif_l * 0.72, K.serif_l * 0.72, up=True),
                K.foot(shift + half - H * 0.6, xh, K.serif_l * 0.7, K.serif_l * 0.7, w=H * 1.2, up=True),
            ]
        return G(*parts)
    w = K.cn * (1.02 if not K.mono else 1.16) + S * 1.52
    if ch == "v":
        ink, _, _ = vee(K, 0, w, xh, -K.ov * 0.6, tl, tr)
        parts = [ink]
    else:
        flat = S * 0.42
        xm = w / 2 + (tl - tr) * 0.25
        ink, _apex, _ = vee(K, 0, w, xh, 0, tl, tr, flat)
        right = C(xm + flat / 2, 0) - C(w, xh)
        right / abs(right)
        hr = tr * abs(right) / xh
        end = C(w, xh) + right * ((xh - K.desc * 0.62) / xh)
        sk = Sk(w - hr / 2, xh).line(end.real - hr / 2, end.imag)
        sk.to(end.real - hr / 2 - xh * 0.34, K.desc + H * 0.5, 184, t0=1.0, t1=1.0)
        tail = K.stroke(
            sk,
            K.pen(S=tr, even=True, flare1=(min(K.tail * 0.4, 0.15), xh * 0.24, 1)),
            start=0,
            end=("tip", 18) if K.display else (90 if K.serif else None),
        )
        parts = [ink, tail]
    if feet(K):
        parts += [
            K.foot(S * 0.52, xh, K.serif_l * 0.72, K.serif_l * 0.72, up=True),
            K.foot(w - H * 0.62, xh, K.serif_l * 0.7, K.serif_l * 0.7, w=H * 1.2, up=True),
        ]
    return G(*parts)


@roman("x")
def _x(K, ch):
    S, H, xh = K.S, K.H, K.xh
    w = K.cn * (1.0 if not K.mono else 1.14) + S * 1.5
    t1, t2 = (S * 0.95, S * 0.88) if not K.serif else (S * 1.0, H * 1.2)
    t1 * abs(C(w - 2 * S * 0.5, xh)) / xh
    a = K.diag(S * 0.56, xh, w - S * 0.50, 0, t1)
    b = K.diag(S * 0.44, 0, w - S * 0.58, xh, t2)
    parts = [a, b]
    if feet(K):
        sl = K.serif_l * 0.62
        parts += [
            K.foot(S * 0.56, xh, sl, sl, up=True),
            K.foot(w - S * 0.58, xh, sl, sl, w=H * 1.2, up=True),
            K.foot(S * 0.44, 0, sl, sl, w=H * 1.2),
            K.foot(w - S * 0.50, 0, sl, sl),
        ]
    return G(*parts)


@roman("z")
def _z(K, ch):
    S, H, xh = K.S, K.H, K.xh
    w = K.cn * (0.92 if not K.mono else 1.1) + S * 1.4
    hb = H * (1.0 if not K.serif else 1.08)
    td = S * 0.96 if not K.serif else S * 1.02
    run = abs(C(w - S * 1.0, xh - hb))
    hw = td * run / (xh - hb)
    diag_ = K.lean(poly([C(0, 0), C(hw, 0), C(w, xh), C(w - hw, xh)]))
    parts = [K.bar(S * 0.06, w, xh - hb / 2, hb), K.bar(0, w + S * 0.04, hb / 2, hb), diag_]
    if K.serif:
        parts += [
            K.lean(poly([C(S * 0.06, xh), C(S * 0.06 + hb * 0.9, xh), C(S * 0.06, xh - hb * 2.3)])),
            K.lean(poly([C(w + S * 0.04, 0), C(w + S * 0.04 - hb * 0.9, 0), C(w + S * 0.04, hb * 2.4)])),
        ]
    return G(*parts)


@roman("g")
def _g(K, ch):
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    if feet(K):
        return _g2(K)
    span = K.co * 0.98 + S * 1.5
    xs = span - S / 2
    depth = K.desc
    sk = Sk(xs, xh).line(xs, depth + xh * 0.36).to(xs - span * 0.44, depth - ov + H / 2, 180, k=K.sq)
    sk.to(S * (0.42 if not K.mono else 0.5), depth + xh * 0.19, 132, t1=1.05)
    tail = K.stroke(
        sk, tailpen(K, False, reach=xh * 0.3, side=1), end=("tip", 22) if K.display else (90 if K.mono else None)
    )
    head = K.vstem(xs, xh * 0.5, xh, "x", None) if not K.display else None
    return G(tail, bowl(K, xs, xs - (span - S / 2), 0, xh, -1), head)


def _g2(K):
    """The two-storey g of the Serif: bowl, link, loop and ear."""
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    w = K.co * 0.90 + 2 * S
    top = ring(K, w / 2, w, xh * 0.33, xh, S=S * 0.96, H=H * 0.92)
    ear = Sk(w * 0.76, xh * 0.86, 30).to(w + S * 0.74, xh + ov * 0.4 - H * 0.2, 6, t0=0.9)
    ear = K.stroke(ear, K.pen(S=H * 1.1, even=True, flare1=(0.75, xh * 0.24)), end=96)
    link = (
        Sk(w * 0.34, xh * 0.38, 228).to(w * 0.20, xh * 0.20, 270, t0=0.9).to(w * 0.44, xh * 0.055, -8, t0=1.0, t1=0.9)
    )
    link = K.stroke(link, K.pen(S=H * 1.02, H=H * 0.9, even=False))
    lw, lx = w * 1.16, w * 0.54
    y0, y1 = K.desc, xh * 0.085
    rx = (lw - S * 0.9) / 2
    yt, yb, ym = y1 - H * 0.42, y0 - ov + H * 0.5, (y0 + y1) / 2 - xh * 0.01
    loop = Sk(lx - rx * 0.62, yt, 0).line(lx + rx * 0.30, yt).to(lx + rx, ym, -90, k=0.62).to(lx, yb, 180, k=0.60)
    loop.to(lx - rx, ym - xh * 0.005, 90, k=0.60).to(lx - rx * 0.62, yt, 20, k=0.50)
    loop = K.stroke(loop, K.pen(S=S * 0.80, H=H * 0.98), closed=True)
    return G(top, ear, link, loop, top=w / 2)
