"""What the italics draw differently. Entries and exits come from the kit; here are the
letters that change their construction: the one-storey a, the long f, and in Fable Italic
the bowls with a cut top, so a d g q all carry the eye."""

from math import radians, tan

from .geom import C
from .glyph import G, italic
from .lower import bowl, tailpen
from .pen import Sk


def eyebowl(K, xs, span, y1=None):
    """A bowl hung on the left of the stem at xs, its top one straight rising cut."""
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    y1 = xh if y1 is None else y1
    slope = tan(radians(K.rise))
    xl = xs - span
    run = span * 0.26
    y_join = y1 - H * 0.52
    sk = Sk(xs, y_join, 180).line(xs - run, y_join - run * slope)
    sk.dir = C(-1, -slope) / abs(C(-1, -slope))
    sk.to(xl + S / 2, y1 * 0.45, -90, t0=1.0, t1=1.0).to(xl + span * 0.50, -ov + H / 2, 0, k=K.sq)
    sk.to(xs, y1 * 0.27, 62, t1=1.1)
    return K.stroke(sk, K.pen(thin0=(0.94, xh * 0.3), thin1=(0.5, xh * 0.34)))


@italic("a")
def _a(K, ch):
    S, xh = K.S, K.xh
    span = K.co * 0.98 + S * 1.5
    xs = span - S / 2
    stem = K.vstem(xs, 0, xh, "x" if not (K.serif or K.mono) else None, "r")
    if K.serif or K.mono:
        stem = K.way_out(xs, xh)
    if K.display:
        return G(stem, eyebowl(K, xs, span - S / 2))
    return G(stem, bowl(K, xs, 0, 0, xh, -1))


@italic("d", "q", "g")
def _d(K, ch):
    from .glyph import ROMAN

    if not K.display:
        return ROMAN[ch](K, ch)
    S, H, xh, ov = K.S, K.H, K.xh, K.ov
    span = K.co * 0.98 + S * 1.5
    xs = span - S / 2
    eye = eyebowl(K, xs, span - S / 2)
    if ch == "d":
        return G(K.vstem(xs, 0, K.asc, "asc", "r"), eye)
    if ch == "q":
        return G(K.stem(xs, K.desc, xh, S), eye)
    depth = K.desc
    sk = Sk(xs, xh).line(xs, depth + xh * 0.36).to(xs - span * 0.44, depth - ov + H / 2, 180, k=K.sq)
    sk.to(S * 0.42, depth + xh * 0.19, 132, t1=1.05)
    tail = K.stroke(sk, tailpen(K, False, reach=xh * 0.3, side=1), end=("tip", 22))
    return G(tail, eye)


@italic("f")
def _f(K, ch):
    from .glyph import ROMAN

    if K.mono:
        return ROMAN["f"](K, "f")
    _S, H, xh, ov = K.S, K.H, K.xh, K.ov
    x0 = 0.0
    reach = xh * 0.50
    slope = tan(radians(K.rise * 0.85))
    depth = K.desc * 0.92
    if K.sans:
        sk = Sk(reach, K.asc - xh * 0.105, 126).to(reach * 0.54, K.asc + ov - H / 2, 180)
        sk.to(0, K.asc - xh * 0.38, -90, k=K.sq).line(0, 8)
        sk.to(-xh * 0.18, depth * 0.85, -145, t0=1.18, t1=1.15)
        return G(K.stroke(sk, K.pen(thin1=(0.75, xh * 0.24))), K.bar(-xh * 0.24, xh * 0.38, xh - H / 2))
    sk = Sk(x0 + reach, K.asc - xh * 0.15, 112).to(x0 + reach * 0.50, K.asc + ov - H / 2, 180, t0=0.9)
    sk.to(x0, K.asc - xh * 0.36, -90, k=K.sq).line(x0, depth + xh * 0.36)
    sk.to(x0 - xh * 0.25, depth - ov + H / 2, 180, k=K.sq).to(x0 - xh * 0.50, depth + xh * 0.12, 136, t1=1.0)
    tail = K.tail if K.display else K.tail * 0.9
    stem = K.stroke(
        sk,
        K.pen(flare0=(tail, xh * 0.3, -1), flare1=(tail * 0.8, xh * 0.26, 1)),
        start=("tip", 22 if K.display else 6),
        end=("tip", 22 if K.display else 6),
    )
    xa, xb = x0 - xh * 0.25, x0 + xh * 0.38
    bar = K.bar(xa, xb, xh - H * 0.5 + (xa - x0) * slope, H * 0.98, rise=(xb - xa) * slope)
    return G(stem, bar)


@italic("k")
def _k(K, ch):
    """Fold the upper arm around a wedge of white. Leave the kick straight in the fixed cell."""
    s, h = K.S, K.xh
    w = K.cn + 1.42 * s
    stem = K.vstem(0, 0, K.asc, "asc", "base")
    sk = Sk(s * 0.12, h * 0.42, 65).to(w * 0.62, h + K.ov - K.H / 2, 0, t0=1.3)
    sk.to(w - s * 0.56, h * 0.77, -90, k=0.61).to(s * 0.23, h * 0.38, 192, t0=1.02, t1=1.2)
    arm = K.stroke(sk, K.pen(S=s * 0.88, H=K.H * 0.84, thin0=(0.66, h * 0.2)))
    leg = K.diag(w * 0.42, h * 0.46, w - s * 0.42, 0, s * 0.89)
    return G(stem, arm, leg)
