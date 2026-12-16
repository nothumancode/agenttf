"""Punctuation, signs and the letters outside the alphabet."""

from .figures import FIG
from .geom import C, direction
from .glyph import ROMAN, G, roman
from .lower import bowl, ring, vee
from .pen import Sk, both, minus, oval, poly, rect, shape, union
from .upper import arm, capring, cbowl, cstem, width


def R(K):
    """Radius of the full stop."""
    return K.S * (0.66 if K.display else 0.62 if not K.mono else 0.72)


def rdot(K, x, y, r=None):
    r = r or R(K)
    return K.lean(oval(x, y, r, r, 0.60 if K.display else 0.5523))


def comma(K, x, top=None, r=None):
    """A head with a tail cut to a point: the chip that every cut leaves."""
    r = r or R(K)
    top = 2 * r if top is None else top
    drop = K.xh * 0.25 + r * 0.3
    if K.display:
        head = poly(
            [
                C(x - r, top),
                C(x + r, top),
                C(x + r, top - r * 1.2),
                C(x - r * 0.8, top - 2 * r - drop * 0.9),
                C(x - r * 0.2, top - r * 1.75),
                C(x - r, top - r * 1.75),
            ]
        )
        return K.lean(head)
    head = oval(x, top - r, r, r)
    tail = poly(
        [
            C(x - r * 0.3, top - 2 * r + r * 0.18),
            C(x + r * 0.98, top - r * 1.2),
            C(x + r * 0.5, top - 2 * r - drop * 0.45),
            C(x - r * 0.85, top - 2 * r - drop * 0.9),
        ]
    )
    return K.lean(union([head, tail]))


def turned(K, x, top, r=None):
    """An opening quote: the comma turned half round."""
    r = r or R(K)
    drop = K.xh * 0.25 + r * 0.3
    up = _U(K)
    c = comma(up, 0, 0, r)
    c = c.transform(-1, 0, 0, -1, x, top - 2 * r - drop * 0.9)
    return K.lean(c)


class _U:
    """The kit drawing upright (for parts that are turned before they lean)."""

    def __init__(self, K):
        self.__dict__.update(K.__dict__)
        self._K = K

    def __getattr__(self, name):
        return getattr(self._K, name)

    def lean(self, s):
        return s


@roman(".", ",", ":", ";", "…", "·", "•")
def _stops(K, ch):
    r = R(K)
    y = r - K.ov * 0.3
    if ch == ".":
        return G(rdot(K, 0, y), zone=(0, K.xh), sb=(0.9, 0.9))
    if ch == ",":
        return G(comma(K, 0), zone=(0, K.xh), sb=(0.9, 0.9))
    hi = K.xh - r - K.xh * 0.04
    if ch == ":":
        return G(rdot(K, 0, y), rdot(K, 0, hi), zone=(0, K.xh), sb=(1.0, 1.0))
    if ch == ";":
        return G(comma(K, 0), rdot(K, 0, hi), zone=(0, K.xh), sb=(1.0, 1.0))
    if ch == "…":
        step = (2 * r + K.base * 1.5) if not K.mono else 190
        rr = r if not K.mono else r * 0.74
        return G(*[rdot(K, i * step, rr - K.ov * 0.3, rr) for i in range(3)], zone=(0, K.xh), sb=(0.9, 0.9))
    if ch == "·":
        return G(rdot(K, 0, K.xh * 0.5 if not K.mono else K.axis), zone=(0, K.xh), sb=(1.0, 1.0))
    rr = r * 1.42
    return G(rdot(K, 0, K.xh * 0.52 if not K.mono else K.axis, rr), zone=(0, K.xh), sb=(1.0, 1.0))


@roman("'", '"', "‘", "’", "“", "”", "‚", "„", "′", "″")
def _quotes(K, ch):
    r = R(K) * 0.94
    top = K.cap + K.cap * 0.03
    gap = 2 * r + K.S * 0.5 + K.xh * 0.03
    if ch in "'\"′″":
        h = K.cap * (0.30 if ch in "'\"" else 0.34)
        t = K.S * (1.0 if not K.mono else 1.1)
        lean_ = 0.0 if ch in "'\"" else h * 0.42

        def tick(x):
            return K.lean(
                poly(
                    [
                        C(x - t * 0.5 + lean_ * 0.5, top),
                        C(x + t * 0.5 + lean_ * 0.5, top),
                        C(x + t * 0.20 - lean_ * 0.5, top - h),
                        C(x - t * 0.20 - lean_ * 0.5, top - h),
                    ]
                )
            )

        step = t * 1.0 + K.xh * 0.12
        parts = [tick(0)] if ch in "'′" else [tick(0), tick(step)]
        return G(*parts, zone=(K.cap * 0.6, K.cap), sb=(0.8, 0.8))
    if ch in "‚„":
        parts = [comma(K, 0, None, r)] if ch == "‚" else [comma(K, 0, None, r), comma(K, gap, None, r)]
        return G(*parts, zone=(0, K.xh), sb=(0.9, 0.9))
    make = comma if ch in "’”" else turned
    parts = [make(K, 0, top, r)] if ch in "‘’" else [make(K, 0, top, r), make(K, gap, top, r)]
    return G(*parts, zone=(K.cap * 0.55, K.cap), sb=(0.75, 0.75))


@roman("!", "¡", "?", "¿")
def _bang(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    r = R(K)
    flip = ch in "¡¿"
    if ch in "!¡":
        gap = r * 2 + cap * 0.085
        body = poly([C(-S * 0.56, cap), C(S * 0.56, cap), C(S * 0.26, gap), C(-S * 0.26, gap)])
        ink = union([body, oval(0, r - K.ov * 0.3, r, r, 0.60 if K.display else 0.5523)])
        w0 = 0.0
    else:
        w = K.figw * 0.86
        w0 = w / 2
        sk = Sk(S * 0.36, cap * 0.76, 104).to(w * 0.48, cap + K.ov - H / 2, 0, t0=0.9)
        sk.to(w - S * 0.5, cap * 0.745, -90, k=0.60).to(w * 0.50, cap * 0.40, 250, t0=1.0, t1=1.2)
        sk.line(w * 0.50 - 2, r * 2 + cap * 0.10)
        tail = (K.tail, cap * 0.2, -1) if K.tail else None
        hook = K.stroke(sk, K.pen(S=S * 0.96, H=H, flare0=tail), start=("tip", 20) if K.display else None, end=0)
        hook = hook.transform(1, 0, -K.shear, 1, K.shear * K.pivot, 0)
        ink = union([hook, oval(w * 0.50, r - K.ov * 0.3, r, r, 0.60 if K.display else 0.5523)])
    if flip:
        ink = ink.transform(-1, 0, 0, -1, w0 * 2, K.xh)
    return G(K.lean(ink), zone=(0, K.xh), sb=(1.0, 1.0))


@roman("(", ")", "[", "]", "{", "}")
def _brackets(K, ch):
    S, H, cap = K.S, K.H, K.cap
    top, bot = cap + cap * 0.085, -cap * 0.215
    mid = (top + bot) / 2
    mirror = ch in ")]}"
    up = _U(K)
    if ch in "()":
        w = cap * (0.30 if not K.mono else 0.36)
        sk = Sk(w, top, 228).to(S * 0.5, mid, -90, t0=0.9, t1=1.0).to(w, bot, -48, t0=1.0, t1=0.9)
        ink = up.stroke(sk, K.pen(S=S * 0.96, H=H * 0.84), start=0, end=0)
    elif ch in "[]":
        w = cap * (0.27 if not K.mono else 0.36)
        t = H * (0.9 if not K.serif else 1.0)
        ink = union([rect(0, bot, S * 0.92, top), rect(0, top - t, w, top), rect(0, bot, w, bot + t)])
    else:
        w = cap * (0.34 if not K.mono else 0.44)
        xs = w * 0.50
        r = cap * 0.13

        def half(sign):
            end = top if sign > 0 else bot
            sk = Sk(S * 0.06, mid, 0).to(xs, mid + sign * r * 1.25, 90 * sign, k=0.62).line(xs, end - sign * r * 1.15)
            sk.to(w, end - sign * H * 0.42, 0, k=0.62)
            return up.stroke(sk, K.pen(S=S * 0.90, H=H * 0.86))

        ink = union([half(1), half(-1)])
    if mirror:
        ink = ink.transform(-1, 0, 0, 1, w, 0)
    return G(K.lean(ink), zone=(0, cap), sb=(0.85, 0.75) if not mirror else (0.75, 0.85), soft=ch not in "[]")


@roman("/", "\\", "|", "¦")
def _slashes(K, ch):
    S, cap = K.S, K.cap
    top, bot = cap + cap * 0.085, -cap * 0.215
    if ch in "|¦":
        t = S * (0.92 if not K.mono else 1.0)
        if ch == "|":
            return G(K.lean(rect(-t / 2, bot, t / 2, top)), zone=(0, cap), soft=False)
        mid = (top + bot) / 2
        g = cap * 0.07
        return G(
            K.lean(rect(-t / 2, bot, t / 2, mid - g)),
            K.lean(rect(-t / 2, mid + g, t / 2, top)),
            zone=(0, cap),
            soft=False,
        )
    w = cap * (0.44 if not K.mono else 0.56)
    ink = K.diag(0, bot, w, top, S * 0.92) if ch == "/" else K.diag(0, top, w, bot, S * 0.92)
    return G(ink, zone=(0, cap), sb=(0.5, 0.5))


@roman("-", "–", "—", "_", "−", "+", "=", "±", "×", "÷", "<", ">", "¬", "~", "^", "≠", "≤", "≥", "≈", "∞")
def _dashes(K, ch):
    _S, H, cap, xh = K.S, K.H, K.cap, K.xh
    t = H * (0.96 if not K.serif else 1.12)
    ax = K.axis
    mw = K.figw * 0.98 if not K.mono else 440
    opts = {"zone": (0, cap), "sb": (0.9, 0.9), "soft": False, "knife": False}
    if K.sans:
        opts["adv"] = round(K.figw + 2 * K.base * 0.86)
    if ch == "-":
        w = xh * 0.56 if not K.mono else mw
        y = xh * 0.5 + K.ov if not K.mono else ax
        return G(K.lean(rect(0, y - t / 2, w, y + t / 2)), zone=(0, xh), sb=(0.85, 0.85), soft=False)
    if ch in "–—":
        w = (500 if ch == "–" else 880) if not K.mono else (520 if ch == "–" else 600)
        y = xh * 0.5 + K.ov if not K.mono else ax
        g = G(
            K.lean(rect(0, y - t / 2, w, y + t / 2)),
            zone=(0, xh),
            sb=(0.4, 0.4) if ch == "–" else (0.0, 0.0),
            soft=False,
        )
        if ch == "—" and not K.mono:
            g.adv, g.lsb = w, 0
        return g
    if ch == "_":
        w = 500 if not K.mono else 600
        g = G(K.lean(rect(0, -cap * 0.17 - t * 0.5, w, -cap * 0.17 + t * 0.5)), zone=(0, xh), soft=False, knife=False)
        g.adv, g.lsb = w, 0
        return g
    bar = lambda y, x0=0.0, x1=None: K.lean(rect(x0, y - t / 2, mw if x1 is None else x1, y + t / 2))
    if ch == "−":
        return G(bar(ax), **opts)
    if ch == "+":
        return G(bar(ax), K.lean(rect(mw / 2 - t / 2, ax - mw / 2, mw / 2 + t / 2, ax + mw / 2)), **opts)
    gap = cap * 0.115 + t * 0.5
    if ch == "=":
        return G(bar(ax + gap), bar(ax - gap), **opts)
    if ch == "≠":
        slash = K.diag(mw * 0.30, ax - gap * 2.7, mw * 0.70, ax + gap * 2.7, t * 0.95)
        return G(bar(ax + gap), bar(ax - gap), slash, **opts)
    if ch == "≈":

        def wave(y):
            sk = (
                Sk(0, y - t * 0.5, 58)
                .to(mw * 0.27, y + t * 0.62, 0, t0=0.9)
                .to(mw * 0.73, y - t * 0.62, 0, t0=1.1, t1=1.1)
            )
            sk.to(mw, y + t * 0.5, 58, t1=0.9)
            return K.stroke(sk, K.pen(S=t * 0.94, even=True))

        return G(wave(ax + gap), wave(ax - gap), **{**opts, "soft": True})
    if ch == "±":
        up = ax + cap * 0.10
        return G(
            bar(up),
            K.lean(rect(mw / 2 - t / 2, up - mw * 0.40, mw / 2 + t / 2, up + mw * 0.40)),
            bar(ax - mw * 0.5 + t * 0.2),
            **opts,
        )
    if ch == "×":
        d = mw * 0.40
        cx = mw / 2
        a = K.lean(
            poly(
                [
                    C(cx - d - t * 0.36, ax - d + t * 0.36),
                    C(cx - d + t * 0.36, ax - d - t * 0.36),
                    C(cx + d + t * 0.36, ax + d - t * 0.36),
                    C(cx + d - t * 0.36, ax + d + t * 0.36),
                ]
            )
        )
        b = K.lean(
            poly(
                [
                    C(cx - d - t * 0.36, ax + d - t * 0.36),
                    C(cx - d + t * 0.36, ax + d + t * 0.36),
                    C(cx + d + t * 0.36, ax - d + t * 0.36),
                    C(cx + d - t * 0.36, ax - d - t * 0.36),
                ]
            )
        )
        return G(a, b, **opts)
    if ch == "÷":
        r = R(K) * 0.9
        return G(
            bar(ax),
            rdot(K, mw / 2, ax + gap + r * 1.1, r),
            rdot(K, mw / 2, ax - gap - r * 1.1, r),
            **{**opts, "soft": True},
        )
    if ch in "<>≤≥":
        d = mw * (0.40 if ch in "<>" else 0.34)
        lift = 0 if ch in "<>" else cap * 0.085
        tt = t * 1.02
        run = abs(C(mw, d))
        hw = tt * run / d
        pts = [
            C(mw, ax + d + lift),
            C(0, ax + lift),
            C(mw, ax - d + lift),
            C(mw, ax - d + lift + tt * run / mw),
            C(hw, ax + lift),
            C(mw, ax + d + lift - tt * run / mw),
        ]
        if ch in ">≥":
            pts = [C(mw - z.real, z.imag) for z in reversed(pts)]
        parts = [K.lean(poly(pts))]
        if ch in "≤≥":
            parts.append(bar(ax - d - cap * 0.075))
        return G(*parts, **opts)
    if ch == "¬":
        return G(bar(ax), K.lean(rect(mw - t, ax - cap * 0.2, mw, ax)), **opts)
    if ch == "~":
        sk = (
            Sk(0, ax - t * 0.9, 60)
            .to(mw * 0.27, ax + t * 0.85, 0, t0=0.9)
            .to(mw * 0.73, ax - t * 0.85, 0, t0=1.1, t1=1.1)
        )
        sk.to(mw, ax + t * 0.9, 60, t1=0.9)
        return G(K.stroke(sk, K.pen(S=t * 1.02, even=True)), **{**opts, "soft": True})
    if ch == "^":
        w, h = mw * 0.44, cap * 0.36
        tt = t * 1.0
        run = abs(C(w, h))
        hw, drop = tt * run / h, tt * run / w
        y0 = cap - h
        return G(
            K.lean(
                poly(
                    [
                        C(mw / 2 - w, y0),
                        C(mw / 2, cap),
                        C(mw / 2 + w, y0),
                        C(mw / 2 + w - hw, y0),
                        C(mw / 2, cap - drop),
                        C(mw / 2 - w + hw, y0),
                    ]
                )
            ),
            **opts,
        )
    # infinity
    w = mw * (1.5 if not K.mono else 1.16)
    r = cap * 0.17
    sk = (
        Sk(w / 2, ax, 48)
        .to(w * 0.78, ax + r, 0, t0=1.0)
        .to(w - t * 0.5, ax, -90, k=0.6)
        .to(w * 0.78, ax - r, 180, k=0.6)
    )
    sk.to(w / 2, ax, 132).to(w * 0.22, ax + r, 180).to(t * 0.5, ax, -90, k=0.6).to(w * 0.22, ax - r, 0, k=0.6).to(
        w / 2, ax, 48
    )
    o = dict(opts)
    o.pop("adv", None)
    o["soft"] = True
    return G(K.stroke(sk, K.pen(S=t * 1.02, even=True)), **o)


@roman("*", "#", "%", "‰", "°", "†", "‡")
def _signs(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    if ch == "*":
        # five chips about a centre
        r = cap * (0.215 if not K.mono else 0.25)
        cy = cap - r * 0.98 if not K.mono else K.axis + cap * 0.02
        t = S * (0.92 if not K.mono else 1.0)
        arms = []
        for i in range(5):
            a = direction(90 + i * 72)
            n = a * 1j
            arms.append(
                poly(
                    [
                        C(0, cy) + a * r + n * t * 0.52,
                        C(0, cy) + a * r - n * t * 0.52,
                        C(0, cy) - a * r * 0.12 - n * t * 0.16,
                        C(0, cy) - a * r * 0.12 + n * t * 0.16,
                    ]
                )
            )
        return G(K.lean(union(arms)), zone=(cap * 0.4, cap), sb=(0.7, 0.7), knife=False)
    if ch == "#":
        w = K.figw * 1.06 if not K.mono else 470
        t, tb = S * 0.80, H * 0.92
        top, bot = cap, 0
        lean_ = cap * 0.09
        v = [K.line(w * x - lean_ / 2, bot, w * x + lean_ / 2, top, t) for x in (0.32, 0.70)]
        hbars = [K.lean(rect(0, y - tb / 2, w, y + tb / 2)) for y in (cap * 0.33, cap * 0.67)]
        return G(*v, *hbars, zone=(0, cap), knife=False)
    if ch in "%‰":
        d = cap * (0.44 if not K.mono else 0.40)
        t, th = S * 0.74, H * 0.80
        w = d * 2 + cap * 0.14 if not K.mono else 520

        def zero(cx, y0):
            return ring(K, cx, d * (1.0 if not K.mono else 0.56), y0, y0 + d, S=t, H=th, sq=0.58)

        if K.mono:

            def counter(x, y, rx):
                thickness = 24 + 0.245 * S
                return minus(oval(x, y, rx, 115, 0.60), oval(x, y, rx - thickness, 115 - thickness, 0.60))

            if ch == "%":
                parts = [counter(109, cap - 115, 109), counter(411, 115, 109), K.diag(47, 0, 473, cap, t * 0.9)]
            else:
                parts = [
                    counter(86, cap - 115, 86),
                    counter(257, 115, 86),
                    counter(457, 115, 86),
                    K.diag(0, 0, 361, cap, t * 0.78),
                ]
            return G(*parts, zone=(0, cap), knife=False)
        parts = [zero(d / 2, cap - d), zero(w - d / 2, 0), K.diag(w * 0.24, 0, w * 0.76, cap, t * 0.92)]
        if ch == "‰":
            parts.append(zero(w + d * 0.5 + cap * 0.05, 0))
        return G(*parts, zone=(0, cap), knife=False)
    if ch == "°":
        d = cap * 0.36
        return G(
            ring(K, d / 2, d, cap - d, cap, S=S * 0.66, H=H * 0.74, sq=0.5523), zone=(cap * 0.5, cap), sb=(0.7, 0.7)
        )
    t = S * 0.9
    top, bot = cap + cap * 0.03, -cap * 0.2
    wb = cap * 0.19 + t * 0.5
    stem_ = poly([C(-t * 0.5, top), C(t * 0.5, top), C(t * 0.26, bot), C(-t * 0.26, bot)])
    bars = [rect(-wb, cap * 0.66 - H * 0.5, wb, cap * 0.66 + H * 0.5)]
    if ch == "‡":
        stem_ = rect(-t * 0.42, bot, t * 0.42, top)
        bars.append(rect(-wb, cap * 0.16 - H * 0.5, wb, cap * 0.16 + H * 0.5))
    return G(K.lean(union([stem_, *bars])), zone=(0, cap), knife=False)


@roman("&")
def _amp(K, ch):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = (500 if K.mono else cap * 0.90) + (S - K.SC / K.grow) * 0.6
    h = cap
    sk = Sk(w - S * 0.3, 0, 132).to(w * 0.20, h * 0.795, 92, t0=1.9, t1=0.9).to(w * 0.385, h + ov - H / 2, 0, k=0.6)
    sk.to(w * 0.57, h * 0.815, -90, k=0.6).to(S * 0.52, h * 0.265, -92, t0=1.1, t1=1.2).to(
        w * 0.40, -ov + H / 2, 0, k=0.6
    )
    sk.to(w * 0.875, h * 0.47, 64, t0=1.0, t1=1.3)
    return G(K.stroke(sk, K.pen(S=S * 0.94, H=H)), zone=(0, cap), knife=False)


@roman("@")
def _at(K, ch):
    S, H, cap = K.SC, K.HC, K.cap
    w = cap * 1.24 if not K.mono else 528
    top, bot = cap * 0.94, -cap * 0.20
    cx, cy = w / 2, (top + bot) / 2
    rx, ry = w / 2, (top - bot) / 2
    t, th = S * (0.66 if not K.mono else 0.72), H * (0.72 if not K.mono else 0.76)
    ri_x, ri_y = rx * (0.40 if not K.mono else 0.34), ry * 0.40
    xi = cx + ri_x + t * 0.1
    inner = ring(K, cx - t * 0.2, 2 * ri_x + t * 0.6, cy - ri_y, cy + ri_y, S=t, H=th, sq=0.58)
    sk = (
        Sk(xi, cy + ri_y, -90)
        .line(xi, cy - ri_y * 0.62)
        .to(xi + (cx + rx - t / 2 - xi) * 0.5, cy - ri_y - th * 0.2, 0, k=0.6)
    )
    sk.to(cx + rx - t / 2, cy + ry * 0.10, 90, k=0.6).to(cx, cy + ry - th / 2, 180, k=0.60).to(
        cx - rx + t / 2, cy, -90, k=0.60
    )
    sk.to(cx, cy - ry + th / 2, 0, k=0.60).to(cx + rx * 0.70, cy - ry * 0.74, 34, t1=1.0)
    return G(inner, K.stroke(sk, K.pen(S=t, H=th)), zone=(0, cap), knife=False)


@roman("$", "¢", "£", "¥", "€", "¤", "ƒ")
def _money(K, ch):
    S, H, cap, xh, ov = K.SC, K.HC, K.cap, K.xh, K.ov
    opts = {"zone": (0, cap)}
    if K.sans:
        opts["adv"] = round(K.figw + 2 * K.base * 0.86)
    if ch == "$":
        g = ROMAN["S"](K, "S")
        w = width(K, "S")
        t = S * 0.74
        bar = [
            K.lean(rect(w / 2 - t / 2, cap - H * 0.5, w / 2 + t / 2, cap + cap * 0.105)),
            K.lean(rect(w / 2 - t / 2, -cap * 0.105, w / 2 + t / 2, H * 0.5)),
        ]
        return G(*g.parts, *bar, **opts)
    if ch == "¢":
        g = ROMAN["c"](K, "c")
        w = K.co * (0.96 if not K.mono else 1.06) + K.S * 1.72
        t = K.S * 0.74
        x = w * 0.52
        bar = [
            K.lean(rect(x - t / 2, xh - K.H * 0.5, x + t / 2, xh + cap * 0.11)),
            K.lean(rect(x - t / 2, -cap * 0.11, x + t / 2, K.H * 0.5)),
        ]
        return G(*g.parts, *bar, **{**opts, "zone": (0, xh)})
    if ch == "£":
        w = K.figw * 1.08
        xs = w * 0.36
        sk = (
            Sk(w * 0.92, cap * 0.80, 126)
            .to(w * 0.63, cap + ov - H / 2, 180, t0=0.9)
            .to(xs, cap * 0.70, -90, k=0.6)
            .line(xs, H * 0.5)
        )
        tail = (K.tail, cap * 0.2, -1) if K.tail else None
        hook = K.stroke(sk, K.pen(S=S * 0.96, H=H, flare0=tail), start=("tip", 20) if K.display else None)
        return G(hook, K.bar(0, w, H / 2, H), K.bar(w * 0.04, w * 0.74, cap * 0.44, H * 0.94), **opts)
    if ch == "¥":
        w = width(K, "Y") * (0.94 if not K.mono else 1.0)
        yj = cap * 0.44
        tl = tr = S * 0.9
        ink, _apex, xm = vee(K, 0, w, cap, yj - S * 0.3, tl, tr, S * 0.9)
        stem_ = K.stem(xm, 0, yj, S, 0, 0)
        bw = w * 0.36
        return G(
            ink,
            stem_,
            K.bar(xm - bw, xm + bw, cap * 0.40, H * 0.9),
            K.bar(xm - bw, xm + bw, cap * 0.215, H * 0.9),
            **opts,
            knife=False,
        )
    if ch == "€":
        w = K.figw * 1.14 if not K.mono else 470
        cx = w * 0.56
        yt, yb = cap + ov - H / 2, -ov + H / 2
        sk = (
            Sk(w - S * 0.3, cap * 0.80, 136)
            .to(cx + S * 0.1, yt, 180, t0=0.95)
            .to(w * 0.12 + S * 0.5, cap * 0.5, -90, k=0.6)
        )
        sk.to(cx + S * 0.14, yb, 0, k=0.6).to(w - S * 0.22, cap * 0.20, 46)
        c = K.stroke(
            sk,
            K.pen(S=S * 0.98, H=H),
            start=("tip", 22) if K.display else (90 if K.mono else None),
            end=("tip", 20) if K.display else (90 if K.mono else None),
        )
        bars = [K.bar(0, w * 0.68, cap * 0.585, H * 0.86), K.bar(0, w * 0.62, cap * 0.415, H * 0.86)]
        return G(c, *bars, **opts)
    if ch == "¤":
        d = cap * 0.50
        cy = cap * 0.46
        t = S * 0.78
        o = ring(K, d / 2 + cap * 0.1, d, cy - d / 2, cy + d / 2, S=t, H=H * 0.9, sq=0.5523)
        cx = d / 2 + cap * 0.1
        ticks = []
        for a in (45, 135, 225, 315):
            u = direction(a)
            n = u * 1j * t * 0.42
            p0, p1 = C(cx, cy) + u * (d * 0.44), C(cx, cy) + u * (d * 0.80)
            ticks.append(K.lean(poly([p0 + n, p0 - n, p1 - n, p1 + n])))
        return G(o, *ticks, **opts, knife=False)
    # florin
    s, h = K.S, K.H
    x0 = xh * 0.46
    sk = Sk(x0 + xh * 0.56, K.asc - xh * 0.13, 118).to(x0 + xh * 0.30, K.asc + ov - h / 2, 180, t0=0.9)
    sk.to(x0, K.asc - xh * 0.34, -90, k=0.6).line(x0, K.desc + xh * 0.30)
    sk.to(x0 - xh * 0.30, K.desc - ov + h / 2, 180, k=0.6).to(x0 - xh * 0.54, K.desc + xh * 0.10, 122)
    hook = K.stroke(sk, K.pen(S=s, H=h)).transform(skewX=0.1, translateX=-0.05 * xh)
    return G(hook, K.bar(x0 - xh * 0.30, x0 + xh * 0.38, xh - h * 0.5, h), zone=(0, xh))


@roman("§", "¶", "©", "®", "™", "ª", "º", "¹", "²", "³", "¼", "½", "¾", "µ")
def _marks(K, ch):
    S, H, cap, xh, _ov = K.SC, K.HC, K.cap, K.xh, K.ov
    if ch == "§":
        w = K.figw * 0.92
        t, th = S * 0.86, H * 0.9
        top, bot = cap + cap * 0.02, -cap * 0.20
        hh = top - bot
        cx = w / 2
        a = (
            Sk(w - S * 0.42, top - hh * 0.115, 122)
            .to(cx, top - th / 2, 180, t0=0.9)
            .to(t * 0.56, top - hh * 0.165, -90, k=0.58)
        )
        a.to(cx, top - hh * 0.345, -22, t0=0.9, t1=1.0).to(w - t * 0.52, bot + hh * 0.40, -90, t0=1.0, t1=0.9).to(
            cx, bot + hh * 0.285, 180, k=0.58
        )
        b = (
            Sk(S * 0.42, bot + hh * 0.115, -58)
            .to(cx, bot + th / 2, 0, t0=0.9)
            .to(w - t * 0.56, bot + hh * 0.165, 90, k=0.58)
        )
        b.to(cx, bot + hh * 0.345, 158, t0=0.9, t1=1.0).to(t * 0.52, top - hh * 0.40, 90, t0=1.0, t1=0.9).to(
            cx, top - hh * 0.285, 0, k=0.58
        )
        pen_ = K.pen(S=t, even=True, thin0=(th / t, hh * 0.2))
        return G(K.stroke(a, pen_), K.stroke(b, pen_), zone=(0, cap), knife=False)
    if ch == "¶":
        w = cap * 0.62 if not K.mono else 420
        t = S * 0.72
        top, bot = cap, -cap * 0.18
        x1, x2 = w * 0.56, w - t / 2
        ym = cap * 0.40
        r = (top - ym) / 2
        belly = shape(
            [
                C(x1, top),
                ("c", C(x1 - r * 0.75, top), C(x1 - r * 1.2, top - r * 0.5), C(x1 - r * 1.2, top - r)),
                ("c", C(x1 - r * 1.2, ym + r * 0.5), C(x1 - r * 0.75, ym), C(x1, ym)),
            ]
        )
        return G(
            K.lean(
                union(
                    [
                        belly,
                        rect(x1 - t / 2, bot, x1 + t / 2, top),
                        rect(x2 - t / 2, bot, x2 + t / 2, top),
                        rect(x1, top - H * 0.9, x2, top),
                    ]
                )
            ),
            zone=(0, cap),
            knife=False,
        )
    if ch in "©®":
        d = cap * 1.04 if not K.mono else 540
        t = S * 0.50
        k = K.small(0.46 if not K.mono else 0.36, 0.50 if not K.mono else 0.44)
        y0, y1 = (0.0, cap) if not K.mono else (cap * 0.5 - d * 0.5, cap * 0.5 + d * 0.5)
        o = ring(K, d / 2, d, y0, y1, S=t, H=t * 0.94, sq=0.5523)
        g = ROMAN["C" if ch == "©" else "R"](k, "C" if ch == "©" else "R")
        inner = union(g.parts)
        b = inner.bounds
        dx = d / 2 - (b[0] + b[2]) / 2 + K.shear * (cap / 2 - K.pivot)
        dy = (y0 + y1) / 2 - (b[1] + b[3]) / 2
        return G(o, inner.transform(1, 0, 0, 1, dx, dy), zone=(0, cap), knife=False)
    if ch == "™":
        k = K.small(0.44 if not K.mono else 0.36, 0.52 if not K.mono else 0.46)
        tg, mg = ROMAN["T"](k, "T"), ROMAN["M"](k, "M")
        t_ink, m_ink = union(tg.parts), union(mg.parts)
        tb = t_ink.bounds
        mb = m_ink.bounds
        lift = cap - k.cap
        gap = cap * 0.045
        return G(
            t_ink.transform(1, 0, 0, 1, -tb[0], lift),
            m_ink.transform(1, 0, 0, 1, tb[2] - tb[0] + gap - mb[0], lift),
            zone=(cap * 0.5, cap),
            sb=(0.7, 0.7),
            knife=False,
        )
    if ch in "ªº":
        k = K.small(0.64, 0.74)
        g = ROMAN["a" if ch == "ª" else "o"](k, "a" if ch == "ª" else "o")
        ink = union(g.parts)
        return G(ink.transform(1, 0, 0, 1, 0, cap - k.xh - k.ov), zone=(cap * 0.5, cap), sb=(0.7, 0.7), knife=False)
    if ch in "¹²³":
        k = K.small(0.60, 0.72)
        g = FIG[{"¹": "1", "²": "2", "³": "3"}[ch]](k)
        ink = union(g.parts)
        return G(ink.transform(1, 0, 0, 1, 0, cap - k.cap), zone=(cap * 0.4, cap), sb=(0.7, 0.7), knife=False)
    if ch in "¼½¾":
        k = K.small(0.49 if not K.mono else 0.43, 0.50 if not K.mono else 0.45)
        num = union(FIG[{"¼": "1", "½": "1", "¾": "3"}[ch]](k).parts)
        den = union(FIG[{"¼": "4", "½": "2", "¾": "4"}[ch]](k).parts)
        nb, db = num.bounds, den.bounds
        width = cap * (0.85 if not K.mono else 0.78)
        bar = K.diag(width * 0.24, -cap * 0.02, width * 0.76, cap * 1.02, K.H * 0.62)
        num_x = width * 0.19 - (nb[0] + nb[2]) / 2 + K.shear * cap * 0.25
        den_x = width * 0.81 - (db[0] + db[2]) / 2 - K.shear * cap * 0.25
        return G(
            num.transform(translateX=num_x, translateY=cap - k.cap),
            den.transform(translateX=den_x),
            bar,
            zone=(0, cap),
            knife=False,
        )
    # micro
    s, _h = K.S, K.H
    g = ROMAN["u"](K, "u")
    return G(*g.parts, K.stem(0, K.desc, xh * 0.3, s, 0, 0), zone=(0, xh))


@roman("←", "↑", "→", "↓", "‹", "›", "«", "»")
def _arrows(K, ch):
    S, H, cap, xh = K.S, K.H, K.cap, K.xh
    t = H * (0.96 if not K.serif else 1.12)
    ax = K.axis
    if ch in "‹›«»":
        h = xh * 0.30
        w = xh * 0.27
        y = xh * 0.5
        tt = S * 0.84
        run = abs(C(w, h))
        hw = tt * run / h

        def one(x):
            pts = [
                C(x + w, y + h),
                C(x + w + hw, y + h),
                C(x + hw, y),
                C(x + w + hw, y - h),
                C(x + w, y - h),
                C(x, y),
            ]
            if ch in "›»":
                pts = [C(2 * x + w + hw - z.real, z.imag) for z in reversed(pts)]
            return K.lean(poly(pts))

        parts = [one(0)] if ch in "‹›" else [one(0), one(w + hw * 0.5 + xh * 0.10)]
        return G(*parts, zone=(0, xh), sb=(0.8, 0.8), knife=False)
    L = cap * 0.86 if not K.mono else 500
    hd = cap * 0.22
    tt = t * 1.02
    run = abs(C(hd, hd))
    shaft = rect(tt * 0.6, -tt / 2, L, tt / 2)
    head = poly(
        [
            C(hd + tt * 0.75, hd),
            C(0, 0),
            C(hd + tt * 0.75, -hd),
            C(hd + tt * 0.75, -hd + tt * 1.5),
            C(tt * 2.0, 0),
            C(hd + tt * 0.75, hd - tt * 1.5),
        ]
    )
    arrow = union([shaft, head])
    if ch == "→":
        arrow = arrow.transform(-1, 0, 0, 1, L, 0)
    if ch in "←→":
        return G(K.lean(arrow.transform(1, 0, 0, 1, 0, ax)), zone=(0, cap), sb=(0.8, 0.8), knife=False, soft=False)
    Lv = cap * 0.92
    v = union(
        [
            rect(-tt / 2, tt * 0.6, tt / 2, Lv),
            poly(
                [
                    C(hd, hd + tt * 0.75),
                    C(0, 0),
                    C(-hd, hd + tt * 0.75),
                    C(-hd + tt * 1.5, hd + tt * 0.75),
                    C(0, tt * 2.0),
                    C(hd - tt * 1.5, hd + tt * 0.75),
                ]
            ),
        ]
    )
    if ch == "↑":
        v = v.transform(1, 0, 0, -1, 0, Lv)
    return G(K.lean(v.transform(1, 0, 0, 1, 0, ax - Lv / 2)), zone=(0, cap), sb=(0.8, 0.8), knife=False, soft=False)


@roman("ß", "æ", "œ", "ø", "ð", "þ", "đ", "ł", "Æ", "Œ", "Ø", "Ð", "Đ", "Þ", "Ł")
def _letters(K, ch):
    S, H, cap, xh, ov = K.S, K.H, K.cap, K.xh, K.ov
    if ch == "ß":
        x0 = 0.0
        w = K.cn * 1.04 + S * 1.5 if not K.mono else K.cn + S * 2 + 30
        xm = w * 0.50
        sk = Sk(x0, 0).line(x0, K.asc - xh * 0.34).to(xm - S * 0.1, K.asc + ov - H / 2, 0, k=K.sq)
        sk.to(w - S * 0.5 - w * 0.10, K.asc - xh * 0.27, -90, k=K.sq).to(
            xm + S * 0.05, xh * 0.86, 200, t0=1.0, t1=1.0
        )
        top = K.stroke(sk, K.pen(flare0=(K.flare, xh * 0.3) if K.flare else None))
        lo = Sk(xm, xh * 0.86, 0).to(w - S * 0.5, xh * 0.42, -90, k=K.sq).to(xm + S * 0.1, -ov + H / 2, 180, k=K.sq)
        lo.to(x0 + S * 1.0, xh * 0.10, 152)
        parts = [top, K.stroke(lo, K.pen())]
        if K.serif:
            parts.append(K.foot(x0, 0, None, 0))
        return G(*parts)
    if ch in "æœ":
        left = ROMAN["a" if ch == "æ" else "o"](K, "a" if ch == "æ" else "o")
        right = ROMAN["e"](K, "e")
        a = union(left.parts)
        e = union(right.parts)
        ab = a.bounds
        shift = ab[2] - S * (0.96 if ch == "æ" else 0.86)
        if K.mono:
            a = a.transform(0.74, 0, 0, 1, 0, 0)
            e = e.transform(0.74, 0, 0, 1, 0, 0)
            shift = a.bounds[2] - S * 0.8
        return G(a, e.transform(translateX=shift), knife=not K.mono)
    if ch in "øØ":
        g = ROMAN["o" if ch == "ø" else "O"](K, "o")
        ink = union(g.parts)
        b = ink.bounds
        top = xh if ch == "ø" else cap
        t = (K.H if ch == "ø" else K.HC) * 0.9
        w = b[2] - b[0] - K.shear * top
        slash = K.diag(w * 0.14, -top * 0.085, w * 0.86, top * 1.085, t)
        return G(ink, slash, knife=False)
    if ch == "ð":
        w = K.co * 1.0 + 2 * S
        o = ring(K, w / 2, w, 0, xh * 0.98)
        sk = Sk(w - S * 0.5, xh * 0.5, 90).to(w * 0.30, K.asc - xh * 0.02, 148, t0=1.0, t1=1.2)
        arc = K.stroke(sk, K.pen(), end=0)
        cross = K.diag(w * 0.30, K.asc - xh * 0.36, w * 0.80, K.asc - xh * 0.10, H * 0.86)
        return G(o, arc, cross, knife=False)
    if ch == "þ":
        span = K.co * 0.98 + S * 1.5
        stem_ = K.vstem(0, K.desc, K.asc, "asc", "base")
        if K.serif:
            stem_ = union([K.stem(0, K.desc, K.asc, S, 0, 0), K.foot(0, K.asc, None, 0, up=True), K.foot(0, K.desc)])
        return G(stem_, bowl(K, 0, span - S / 2, 0, xh, 1))
    if ch == "đ":
        g = ROMAN["d"](K, "d")
        span = K.co * 0.98 + S * 1.5
        xs = span - S / 2
        y = K.asc - (K.asc - xh) * 0.42
        return G(*g.parts, K.bar(xs - S * 1.25, xs + S * (1.0 if not K.mono else 0.56), y, H * 0.86), cut=g.cut)
    if ch == "ł":
        g = ROMAN["l"](K, "l")
        y = K.asc * 0.52
        d = S * (0.95 if not K.mono else 1.2)
        slash = K.lean(
            poly(
                [
                    C(-d - S * 0.3, y - d * 0.66 - H * 0.42),
                    C(-d - S * 0.3, y - d * 0.66 + H * 0.42),
                    C(d + S * 0.3, y + d * 0.66 + H * 0.42),
                    C(d + S * 0.3, y + d * 0.66 - H * 0.42),
                ]
            )
        )
        return G(*g.parts, slash, cut=g.cut, knife=False)
    S, H = K.SC, K.HC
    if ch == "Ł":
        g = ROMAN["L"](K, "L")
        y = cap * 0.50
        d = S * 1.0
        x0 = S / 2
        slash = K.lean(
            poly(
                [
                    C(x0 - d - S * 0.3, y - d * 0.6 - H * 0.42),
                    C(x0 - d - S * 0.3, y - d * 0.6 + H * 0.42),
                    C(x0 + d + S * 0.5, y + d * 0.6 + H * 0.42),
                    C(x0 + d + S * 0.5, y + d * 0.6 - H * 0.42),
                ]
            )
        )
        return G(*g.parts, slash, knife=False)
    if ch in "ÐĐ":
        g = ROMAN["D"](K, "D")
        x0 = S / 2
        return G(*g.parts, K.bar(x0 - S * 1.0, x0 + S * 1.25, cap * 0.515, H * 0.9))
    if ch == "Þ":
        w = width(K, "P")
        x0 = S / 2
        return G(cstem(K, x0), cbowl(K, x0, w, cap * 0.20, cap * 0.80, 0.28))
    if ch == "Œ":
        wo = width(K, "O")
        we = width(K, "E")
        o = capring(K, wo / 2, wo)
        o = both(o, K.lean(rect(-50, -100, wo * 0.56, cap + 100)))
        x0 = wo * 0.56
        if K.mono:
            wo, we = 300, 300
            o = capring(K, wo * 0.9, wo * 1.8)
            o = both(o, K.lean(rect(-50, -100, wo * 0.9, cap + 100)))
            x0 = wo * 0.9
        e_parts = [
            K.stem(x0, 0, cap, S, 0, 0),
            arm(K, x0, x0 + we - S / 2, cap, "top"),
            arm(K, x0, x0 + we - S / 2 - cap * 0.075, cap * 0.52, "mid", H * 0.96),
            arm(K, x0, x0 + we - S / 2 + cap * 0.02, 0, "bot"),
        ]
        return G(o, *e_parts, knife=False)
    # AE
    wa = width(K, "A") * (0.62 if not K.mono else 0.60)
    we = width(K, "E") * (1.0 if not K.mono else 0.62)
    x0 = wa
    t = K.HC * 1.25 if K.serif else S * (0.70 if K.mono else 0.9)
    leg = K.diag(t * 0.5, 0, x0 - S * 0.1, cap, t)
    leg = both(leg, K.lean(rect(-200, 0, x0, cap)))
    parts = [
        leg,
        K.stem(x0, 0, cap, S, 0, 0),
        arm(K, x0, x0 + we - S / 2, cap, "top"),
        arm(K, x0, x0 + we - S / 2 - cap * 0.075, cap * 0.52, "mid", H * 0.96),
        arm(K, x0, x0 + we - S / 2 + cap * 0.02, 0, "bot"),
        K.bar(wa * 0.30, x0, cap * 0.27 + H / 2, H * 0.96),
    ]
    if K.serif:
        parts.append(K.foot(t * 0.6, 0, K.serif_l * 0.8, K.serif_l * 0.8, t * 1.1))
    return G(*parts, top=x0 + we * 0.2, knife=False)
