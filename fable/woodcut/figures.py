"""Figures: lining, on the capital height. Tabular in Sans and Mono."""

from .geom import C
from .glyph import G, roman
from .lower import ring
from .pen import Sk, both, poly, rect


def fig_meta(K):
    """Sans figures share one advance; Mono has its cell; Fable and Serif fit each figure."""
    if K.sans:
        return {"adv": round(K.figw + 2 * K.base * 0.86)}
    return {}


def zero(K):
    S, H, cap = K.SC * 0.98, K.HC, K.cap
    w = K.figw * (1.0 if not K.mono else 1.04)
    parts = [ring(K, w / 2, w, 0, cap, S=S, H=H, sq=0.60)]
    if K.mono:
        # the chip: a blade from upper right to a point at lower left
        a, b = C(w * 0.5 + (w - 2 * S) * 0.155, cap * 0.69), C(w * 0.5 - (w - 2 * S) * 0.215, cap * 0.29)
        n = (b - a) * 1j / abs(b - a) * min(S * 0.59, 49)
        parts.append(K.lean(poly([a + n, a - n, b])))
    return G(*parts, **fig_meta(K))


def one(K):
    S, H, cap = K.SC, K.HC, K.cap
    w = K.figw
    x = w * (0.56 if not K.mono else 0.52)
    parts = [K.stem(x, 0, cap, S) if K.display else K.stem(x, 0, cap, S, 0, 0)]
    t = S * 0.78 if not K.serif else H * 1.3
    flag = K.diag(x - w * (0.46 if not K.mono else 0.50), cap * 0.70, x - S * 0.1, cap + t * 0.2, t)
    flag = both(flag, K.lean(rect(-400, 0, x + S * 0.4, cap)))
    parts.append(flag)
    if K.serif:
        parts.append(K.foot(x, 0, None, None, S))
    if K.mono:
        parts.append(K.slabs(x, 0, S * 0.5 + 138, S * 0.5 + 138))
    return G(*parts, **fig_meta(K))


def two(K):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = K.figw
    sk = Sk(w * 0.10 + S * 0.2, cap * 0.775, 62).to(w * 0.50, cap + ov - H / 2, 0, t0=0.95)
    sk.to(w - S * 0.54, cap * 0.715, -90, k=0.60).to(S * 0.42, H * 0.86, 222, t0=0.85, t1=1.5)
    tail = (K.tail, cap * 0.24, 1) if K.tail else None
    ink = K.stroke(
        sk,
        K.pen(S=S * 0.98, H=H, flare0=tail),
        start=("tip", 20) if K.display else (("tip", 6) if K.serif else None),
        end=0,
    )
    base = K.bar(S * 0.06, w, H / 2, H)
    parts = [ink, base]
    if K.serif:
        parts.append(K.lean(poly([C(w, 0), C(w, H * 2.5), C(w - H * 0.9, H * 0.9)])))
    return G(*parts, **fig_meta(K))


def three(K):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = K.figw
    ym = cap * 0.525
    tail = (K.tail, cap * 0.22) if K.tail else None
    top = Sk(w * 0.12 + S * 0.1, cap * 0.80, 56).to(w * 0.48, cap + ov - H / 2, 0, t0=0.95)
    top.to(w - S * 0.5 - w * 0.05, cap * 0.755, -90, k=0.60).to(w * 0.40, ym, 180, k=0.62)
    a = K.stroke(
        top,
        K.pen(S=S * 0.94, H=H, flare0=tail + (1,) if tail else None),
        start=("tip", 20) if K.display else (("tip", 6) if K.serif else None),
    )
    bot = Sk(w * 0.40, ym, 0).to(w - S * 0.5, cap * 0.265, -90, k=0.62).to(w * 0.46, -ov + H / 2, 180, k=0.60)
    bot.to(w * 0.05 + S * 0.1, cap * 0.21, 128, t1=1.0)
    b = K.stroke(
        bot,
        K.pen(S=S, H=H, flare1=tail + (1,) if tail else None),
        end=("tip", 20) if K.display else (("tip", 6) if K.serif else None),
    )
    return G(a, b, **fig_meta(K))


def four(K):
    S, H, cap = K.SC, K.HC, K.cap
    w = K.figw * 1.06
    xs = w * 0.72
    yb = cap * 0.245
    t = S * 0.86 if not K.serif else H * 1.25
    diag_ = K.diag(S * 0.1 + t * 0.5, yb, xs - S * 0.2, cap, t)
    diag_ = both(diag_, K.lean(rect(-200, yb, xs + S / 2, cap)))
    stem = K.stem(xs, 0, cap, S) if K.display else K.stem(xs, 0, cap, S, 0, 0)
    parts = [diag_, stem, K.bar(S * 0.06, w, yb + H / 2, H)]
    if K.serif:
        parts.append(K.foot(xs, 0, K.serif_l * 0.7, K.serif_l * 0.7, S))
    return G(*parts, **fig_meta(K))


def five(K):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = K.figw
    x1 = w * 0.17 + S * 0.3
    yj = cap * 0.575
    neck = K.line(x1, yj - cap * 0.07, x1 + w * 0.03, cap, S * 0.86 if not K.serif else H * 1.3)
    top = K.bar(x1 - S * 0.2, w - w * 0.04, cap - H / 2, H)
    tail = (K.tail, cap * 0.22, 1) if K.tail else None
    sk = Sk(x1 - S * 0.25, yj - cap * 0.09, 48).to(w * 0.50, cap * 0.635 - H / 2, 0, t0=1.0)
    sk.to(w - S * 0.5, cap * 0.31, -90, k=0.62).to(w * 0.46, -ov + H / 2, 180, k=0.60).to(
        w * 0.05 + S * 0.1, cap * 0.20, 130
    )
    bowl = K.stroke(
        sk,
        K.pen(S=S, H=H, thin0=(0.6, cap * 0.2), flare1=tail),
        end=("tip", 20) if K.display else (("tip", 6) if K.serif else None),
    )
    parts = [neck, top, bowl]
    if K.serif:
        parts.append(
            K.lean(poly([C(w * 0.96, cap), C(w * 0.96, cap - H * 2.4), C(w * 0.96 - H * 0.9, cap - H * 0.9)]))
        )
    return G(*parts, **fig_meta(K))


def six(K, flip=False):
    S, H, cap, ov = K.SC, K.HC, K.cap, K.ov
    w = K.figw

    def X(x):
        return w - x if flip else x

    def Y(y):
        return cap - y if flip else y

    def A(a):
        return a + 180 if flip else a

    yt, yb = cap + ov - H / 2, -ov + H / 2
    hb = cap * 0.63
    sk = Sk(X(w * 0.86), Y(cap * 0.845), A(140)).to(X(w * 0.56), Y(yt), A(180), t0=0.95)
    sk.to(X(S * 0.5), Y(cap * 0.40), A(-90), t0=0.9, t1=1.0).to(X(w * 0.5), Y(yb), A(0), k=0.60)
    sk.to(X(w - S * 0.5), Y(hb * 0.5 - cap * 0.01), A(90), k=0.60).to(X(w * 0.5), Y(hb - H / 2), A(180), k=0.60)
    sk.to(X(S * 0.62), Y(cap * 0.36), A(238), t1=1.0)
    tail = (K.tail, cap * 0.2, -1) if K.tail else None
    ink = K.stroke(
        sk,
        K.pen(S=S * 0.98, H=H, flare0=tail, thin1=(0.6, cap * 0.2)),
        start=("tip", 20) if K.display else (("tip", 6) if K.serif else None),
    )
    return G(ink, **fig_meta(K))


def seven(K):
    S, H, cap = K.SC, K.HC, K.cap
    w = K.figw
    t = S * 0.94
    top = K.bar(S * 0.04, w, cap - H / 2, H)
    diag_ = K.diag(w * 0.30 + t * 0.2, 0, w - t * 0.56, cap - H * 0.2, t)
    diag_ = both(diag_, K.lean(rect(-200, 0, w, cap)))
    parts = [top, diag_]
    if K.serif:
        parts.append(
            K.lean(poly([C(S * 0.04, cap), C(S * 0.04, cap - H * 2.5), C(S * 0.04 + H * 0.9, cap - H * 0.9)]))
        )
    return G(*parts, **fig_meta(K))


def eight(K):
    S, H, cap = K.SC, K.HC, K.cap
    w = K.figw
    ym = cap * 0.535
    top = ring(K, w / 2, w * 0.88, ym - H * 0.5, cap, S=S * 0.90, H=H * 0.96, sq=0.59)
    bot = ring(K, w / 2, w, 0, ym + H * 0.5, S=S * 0.98, H=H * 0.96, sq=0.59)
    return G(top, bot, **fig_meta(K))


FIG = {
    "0": zero,
    "1": one,
    "2": two,
    "3": three,
    "4": four,
    "5": five,
    "6": six,
    "7": seven,
    "8": eight,
    "9": lambda K: six(K, True),
}


@roman(*"0123456789")
def _figure(K, ch):
    return FIG[ch](K)
