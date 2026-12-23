"""Punctuation, signs and symbols. Paired marks scan light then heavy in the display and serif
families: an opening bracket is the light beat, its close the stressed one."""

from math import cos, radians, sin

from .geom import P, polar, unit
from .ops import clip, combine, subtract
from .path import Path, ellipse, poly, rect
from .shapes import Glyph, bowl, crown, ess, foot, head, uncrown

PUNCT = {}


def punct(ch):
    def keep(fn):
        PUNCT[ch] = fn
        return fn

    return keep


def dot_radius(K):
    return K.S * (0.64 if K.display else 0.62) * (1.06 if K.mono else 1.0)


def dot(K, x, y, r=None):
    r = dot_radius(K) if r is None else r
    return ellipse(x + r, y, r, r * 1.02)


def bar_h(K):
    return K.h if not K.mono else K.h * 1.0


def math_axis(K):
    return K.cap * 0.45 if not K.mono else K.cap * 0.44


def paired(K, side):
    """Stroke weight of the opening (0) and closing (1) mark of a pair."""
    if K.display or K.serif:
        return K.t * 1.12 if side == 0 else K.S * 1.06
    return K.S * 0.94


@punct(" ")
def space(K):
    return Glyph([], "S", "S", advance=600 if K.mono else K.w(232, 240) * (1.04 if K.serif else 1.0))


@punct("\u00a0")
def nbsp(K):
    return space(K)


# ------------------------------------------------------------------------------ points and stops


@punct(".")
def period(K):
    r = dot_radius(K)
    return Glyph([dot(K, 0, r - K.ov * 0.4)], "p", "p")


def comma_shape(K, x, base, r=None, tail=1.0):
    """A round head with a tail that falls to the left and is cut."""
    r = dot_radius(K) * 1.02 if r is None else r
    cy = base + r - K.ov * 0.4
    p = Path(x, cy)
    p.vh(x + r, cy + r * 1.02, K.k)
    p.hv(x + 2 * r, cy, K.k)
    end = P(x + r * 0.34, base - r * 1.55 * tail)
    p.curve(P(x + 2 * r, cy - r * 1.15 * tail), P(x + r * 1.35, base - r * 1.15 * tail), end)
    p.line(end.real - r * 0.14, end.imag + r * 0.40)
    p.curve(P(x + r * 0.78, base - r * 0.72 * tail), P(x + r * 1.20, base - r * 0.30), P(x + r * 1.22, cy - r * 0.82))
    p.curve(P(x + r * 0.92, cy - r * 1.06), P(x, cy - r * 0.74), P(x, cy))
    return p.close()


def stop_comma(K):
    """The comma that ends a clause: its tail is longer than a quotation mark's, so it never
    reads as a full stop at text sizes."""
    tail = {"display": 1.16, "serif": 1.16, "sans": 1.24, "mono": 1.55}[K.family]
    return comma_shape(K, 0, 0, dot_radius(K) * 1.06, tail)


@punct(",")
def comma(K):
    return Glyph([stop_comma(K)], "p", "p")


@punct(":")
def colon(K):
    r = dot_radius(K)
    return Glyph([dot(K, 0, r - K.ov * 0.4), dot(K, 0, K.xh - r + K.ov * 0.4)], "p", "p")


@punct(";")
def semicolon(K):
    r = dot_radius(K)
    return Glyph([stop_comma(K), dot(K, 0, K.xh - r + K.ov * 0.4)], "p", "p")


@punct("\u2026")
def ellipsis(K):
    r = dot_radius(K)
    step = 190 if K.mono else r * 2 + K.w(96, 84)
    if K.mono:
        r = r * 0.78
    return Glyph([dot(K, i * step, r - K.ov * 0.4, r) for i in range(3)], "p", "p")


@punct("\u00b7")
def middot(K):
    return Glyph([dot(K, 0, math_axis(K))], "p", "p")


@punct("\u2022")
def bullet(K):
    r = K.w(108, 128)
    return Glyph([ellipse(r, math_axis(K), r, r)], "m", "m")


def wedge_stroke(K, x0, y_top, y_bot, w_top, w_bot):
    """A tapering upright stroke, broad above."""
    cx = x0 + w_top / 2
    return poly((cx - w_top / 2, y_top), (cx + w_top / 2, y_top), (cx + w_bot / 2, y_bot), (cx - w_bot / 2, y_bot))


@punct("!")
def exclam(K):
    r = dot_radius(K)
    w = K.S * 1.16
    x = 0
    stroke = wedge_stroke(K, x, K.cap, K.cap * 0.27, w, w * 0.45)
    d = dot(K, x + w / 2 - r, r - K.ov * 0.4)
    return Glyph([stroke, d], "p", "p")


@punct("\u00a1")
def exclamdown(K):
    g = exclam(K)
    lo, hi = -K.cap * 0.30, K.cap * 0.70
    return Glyph([p.mapped(lambda z: complex(z.real, K.xh - z.imag)) for p in g.paths], "p", "p")


def question_shape(K):
    W = K.w(388, 424) if not K.mono else 400
    t, T, h = K.t * 1.1, K.T, K.h
    cap = K.cap
    cut = K.cut
    a = P(W * 0.02, cap * 0.79)
    xm = W * 0.47
    sw = K.S * 1.0
    p = Path(a.real, a.imag)
    uncrown(p, P(W * 0.49, cap + K.ov), 0.55, 0.2, 0.55)
    p.hv(W, cap * 0.745, K.k + 0.03)
    p.curve(P(W, cap * 0.57), P(xm + sw / 2, cap * 0.52), P(xm + sw / 2, cap * 0.36))
    p.line(xm + sw / 2, cap * 0.245)
    p.line(xm - sw * 0.28, cap * 0.245)
    p.line(xm - sw * 0.28, cap * 0.34)
    p.curve(P(xm - sw * 0.28, cap * 0.53), P(W - T, cap * 0.57), P(W - T, cap * 0.745))
    p.vh(W * 0.47, cap + K.ov - h, K.k + 0.02)
    crown(p, P(a.real, a.imag - cut), 0.55, 0.2, 0.55)
    p.close()
    r = dot_radius(K)
    return p, dot(K, xm - r + sw * 0.1, r - K.ov * 0.4), W


@punct("?")
def question(K):
    hook, d, W = question_shape(K)
    return Glyph([hook, d], "r", "r")


@punct("\u00bf")
def questiondown(K):
    hook, d, W = question_shape(K)
    turn = lambda z: complex(W - z.real, K.xh - z.imag)
    return Glyph([hook.mapped(turn), d.mapped(turn)], "r", "r")


# ------------------------------------------------------------------------------ quotes


def tick(K, x, top, w_top, w_bot, length, lean=0.0):
    return poly(
        (x + lean, top),
        (x + lean + w_top, top),
        (x + w_top * 0.5 + w_bot * 0.5, top - length),
        (x + w_top * 0.5 - w_bot * 0.5, top - length),
    )


@punct("'")
def quotesingle(K):
    w = K.S * 0.96
    return Glyph([tick(K, 0, K.cap + 20, w, w * 0.52, K.cap * 0.33)], "q", "q")


@punct('"')
def quotedbl(K):
    first, second = (paired(K, 0), paired(K, 1)) if (K.display or K.serif) else (K.S * 0.92, K.S * 0.92)
    gap = K.w(86, 72) if not K.mono else 84
    a = tick(K, 0, K.cap + 20, first, first * 0.55, K.cap * 0.32)
    b = tick(K, first + gap, K.cap + 20, second, second * 0.55, K.cap * 0.32)
    return Glyph([a, b], "q", "q")


def quote_comma(K, x, base, turned=False, r=None):
    r = dot_radius(K) * 0.98 if r is None else r
    shape = comma_shape(K, 0, 0, r, 1.0)
    x0, y0, x1, y1 = shape.bounds()
    if turned:
        return shape.mapped(lambda z: complex(x + (x1 - z.real), base + (y1 - z.imag)))
    return shape.mapped(lambda z: complex(x + z.real - x0, base + z.imag - y0))


def quote_bounds(K):
    s = comma_shape(K, 0, 0, dot_radius(K) * 0.98)
    x0, y0, x1, y1 = s.bounds()
    return x1 - x0, y1 - y0


@punct("\u2019")
def quoteright(K):
    w, hgt = quote_bounds(K)
    return Glyph([quote_comma(K, 0, K.cap + 24 - hgt)], "q", "q")


@punct("\u2018")
def quoteleft(K):
    w, hgt = quote_bounds(K)
    return Glyph([quote_comma(K, 0, K.cap + 24 - hgt, turned=True)], "q", "q")


@punct("\u201a")
def quotesinglbase(K):
    return Glyph([comma_shape(K, 0, 0)], "q", "q")


def double(K, turned, base):
    w, hgt = quote_bounds(K)
    gap = K.w(54, 46)
    return [quote_comma(K, 0, base, turned), quote_comma(K, w + gap, base, turned)]


@punct("\u201d")
def quotedblright(K):
    w, hgt = quote_bounds(K)
    return Glyph(double(K, False, K.cap + 24 - hgt), "q", "q")


@punct("\u201c")
def quotedblleft(K):
    w, hgt = quote_bounds(K)
    return Glyph(double(K, True, K.cap + 24 - hgt), "q", "q")


@punct("\u201e")
def quotedblbase(K):
    s = comma_shape(K, 0, 0)
    x0, y0, x1, y1 = s.bounds()
    return Glyph([quote_comma(K, 0, y0), quote_comma(K, x1 - x0 + K.w(54, 46), y0)], "q", "q")


@punct("\u2032")
def prime(K):
    w = K.S * 0.9
    return Glyph([tick(K, 0, K.cap + 20, w, w * 0.4, K.cap * 0.33, lean=w * 0.55)], "q", "q")


@punct("\u2033")
def dprime(K):
    w = K.S * 0.82
    a = tick(K, 0, K.cap + 20, w, w * 0.4, K.cap * 0.33, lean=w * 0.55)
    b = tick(K, w + K.w(88, 84), K.cap + 20, w, w * 0.4, K.cap * 0.33, lean=w * 0.55)
    return Glyph([a, b], "q", "q")


def chevron(K, x, cy, rx, ry, w, to_left=True):
    """A pointed bracket: tip at the left when `to_left`."""
    if to_left:
        return poly(
            (x + rx, cy + ry), (x + rx + w, cy + ry), (x + w * 1.08, cy), (x + rx + w, cy - ry), (x + rx, cy - ry), (x, cy)
        )
    return poly(
        (x, cy + ry), (x + w, cy + ry), (x + rx + w, cy), (x + w, cy - ry), (x, cy - ry), (x + rx - w * 0.08, cy)
    )


def guillemet(K, count, to_left):
    cy = K.xh * 0.52
    rx = K.w(130, 138) if not K.mono else 130
    ry = K.xh * 0.33
    weights = [paired(K, 0), paired(K, 1)] if (K.display or K.serif) else [K.S * 0.86, K.S * 0.86]
    if count == 1:
        weights = [K.S * 0.95]
    x, out = 0, []
    for w in weights:
        out.append(chevron(K, x, cy, rx, ry, w * 0.95, to_left))
        x += rx * (0.72 if K.mono else 0.80) + w
    return out


@punct("\u00ab")
def guillemotleft(K):
    return Glyph(guillemet(K, 2, True), "m", "m")


@punct("\u00bb")
def guillemotright(K):
    return Glyph(guillemet(K, 2, False), "m", "m")


@punct("\u2039")
def guilsinglleft(K):
    return Glyph(guillemet(K, 1, True), "m", "m")


@punct("\u203a")
def guilsinglright(K):
    return Glyph(guillemet(K, 1, False), "m", "m")


# ------------------------------------------------------------------------------ dashes and lines


def dash(K, length, y):
    h = bar_h(K)
    return rect(0, y - h / 2, length, y + h / 2)


@punct("-")
def hyphen(K):
    return Glyph([dash(K, K.w(250, 270) if not K.mono else 320, K.xh * 0.50)], "p", "p")


@punct("\u2013")
def endash(K):
    return Glyph([dash(K, 500, K.xh * 0.52)], 0 if K.mono else 40, 0 if K.mono else 40)


@punct("\u2014")
def emdash(K):
    if K.mono:
        return Glyph([dash(K, 600, K.xh * 0.52)], 0, 0, advance=600)
    return Glyph([dash(K, 900, K.xh * 0.52)], 40, 40)


@punct("_")
def underscore(K):
    h = bar_h(K)
    if K.mono:
        return Glyph([rect(0, -150 - h, 600, -150)], 0, 0, advance=600)
    return Glyph([rect(0, -150 - h, 500, -150)], 0, 0)


def span(K):
    return K.cap + 88, -138


@punct("|")
def bar(K):
    w = K.S * 0.92
    return Glyph([rect(0, -200 if not K.mono else -190, w, K.asc + 36)], "m", "m")


@punct("\u00a6")
def brokenbar(K):
    w = K.S * 0.92
    mid = K.cap * 0.42
    return Glyph([rect(0, -190, w, mid - 66), rect(0, mid + 66, w, K.asc + 36)], "m", "m")


def slant_bar(K, x, w, run, y0, y1):
    return poly((x + run, y1), (x + run + w, y1), (x + w, y0), (x, y0))


@punct("/")
def slash(K):
    hi, lo = span(K)
    w = K.S * 0.9
    run = 330 if not K.mono else 360
    return Glyph([slant_bar(K, 0, w, run, lo, hi)], "p", "p")


@punct("\\")
def backslash(K):
    hi, lo = span(K)
    w = K.S * 0.9
    run = 330 if not K.mono else 360
    return Glyph([poly((0, hi), (w, hi), (run + w, lo), (run, lo))], "p", "p")


# ------------------------------------------------------------------------------ brackets


def paren_shape(K, w, side):
    """A crescent: heavy at the middle, cut at both ends."""
    hi, lo = span(K)
    mid = (hi + lo) / 2
    bulge = K.w(150, 164) if not K.mono else 172
    end = max(K.h * 1.05, w * 0.42)
    p = Path(bulge, hi)
    p.curve(P(bulge * 0.34, hi - (hi - mid) * 0.42), P(0, mid + (hi - mid) * 0.46), P(0, mid))
    p.curve(P(0, mid - (mid - lo) * 0.46), P(bulge * 0.34, lo + (mid - lo) * 0.42), P(bulge, lo))
    p.line(bulge + end, lo)
    p.curve(
        P(bulge * 0.34 + end + w * 0.22, lo + (mid - lo) * 0.42),
        P(w, mid - (mid - lo) * 0.46),
        P(w, mid),
    )
    p.curve(P(w, mid + (hi - mid) * 0.46), P(bulge * 0.34 + end + w * 0.22, hi - (hi - mid) * 0.42), P(bulge + end, hi))
    p.close()
    if side:
        x0, _, x1, _ = p.bounds()
        p = p.mapped(lambda z: complex(x1 - z.real, z.imag))
    return p


@punct("(")
def parenleft(K):
    return Glyph([paren_shape(K, paired(K, 0), False)], "b", "i")


@punct(")")
def parenright(K):
    return Glyph([paren_shape(K, paired(K, 1), True)], "i", "b")


def square_shape(K, w, side):
    hi, lo = span(K)
    reach = K.w(108, 120) if not K.mono else 140
    h = max(K.h, w * 0.55) if not (K.display or K.serif) else K.h
    W = w + reach
    p = Path(0, lo)
    p.line(0, hi).line(W, hi).line(W, hi - h).line(w, hi - h).line(w, lo + h).line(W, lo + h).line(W, lo)
    p.close()
    if side:
        p = p.mapped(lambda z: complex(W - z.real, z.imag))
    return p


@punct("[")
def bracketleft(K):
    return Glyph([square_shape(K, paired(K, 0), False)], "b", "i")


@punct("]")
def bracketright(K):
    return Glyph([square_shape(K, paired(K, 1), True)], "i", "b")


def brace_shape(K, w, side):
    hi, lo = span(K)
    mid = (hi + lo) / 2
    w = w * 0.92
    reach = K.w(112, 122) if not K.mono else 130
    nib = K.w(78, 86) if not K.mono else 96
    xs = nib
    W = xs + w + reach
    h = K.h
    r = (hi - mid) * 0.34
    p = Path(W, hi)
    p.curve(P(xs + w * 0.2, hi), P(xs, hi - r * 0.4), P(xs, hi - r * 1.2))
    p.line(xs, mid + r * 0.9)
    p.curve(P(xs, mid + r * 0.3), P(xs * 0.6, mid + h * 0.5), P(0, mid + h * 0.5))
    p.line(0, mid - h * 0.5)
    p.curve(P(xs * 0.6, mid - h * 0.5), P(xs, mid - r * 0.3), P(xs, mid - r * 0.9))
    p.line(xs, lo + r * 1.2)
    p.curve(P(xs, lo + r * 0.4), P(xs + w * 0.2, lo), P(W, lo))
    p.line(W, lo + h)
    p.curve(P(xs + w + reach * 0.25, lo + h), P(xs + w, lo + h + r * 0.2), P(xs + w, lo + r * 1.1))
    p.line(xs + w, mid - r * 0.8)
    p.curve(P(xs + w, mid - r * 0.3), P(xs + w * 0.66, mid - h * 0.30), P(xs + w * 0.30, mid))
    p.curve(P(xs + w * 0.66, mid + h * 0.30), P(xs + w, mid + r * 0.3), P(xs + w, mid + r * 0.8))
    p.line(xs + w, hi - r * 1.1)
    p.curve(P(xs + w, hi - h - r * 0.2), P(xs + w + reach * 0.25, hi - h), P(W, hi - h))
    p.close()
    if side:
        p = p.mapped(lambda z: complex(W - z.real, z.imag))
    return p


@punct("{")
def braceleft(K):
    return Glyph([brace_shape(K, paired(K, 0), False)], "b", "i")


@punct("}")
def braceright(K):
    return Glyph([brace_shape(K, paired(K, 1), True)], "i", "b")


# ------------------------------------------------------------------------------ mathematics


def math_w(K):
    return 440 if K.mono else K.w(430, 456)


def math_h(K):
    return K.h * 1.08 if not K.mono else K.h


def plus_shape(K, cx, cy, arm, h):
    a = h / 2
    return poly(
        (cx - a, cy + arm), (cx + a, cy + arm), (cx + a, cy + a), (cx + arm, cy + a), (cx + arm, cy - a),
        (cx + a, cy - a), (cx + a, cy - arm), (cx - a, cy - arm), (cx - a, cy - a), (cx - arm, cy - a),
        (cx - arm, cy + a), (cx - a, cy + a),
    )


@punct("+")
def plus(K):
    W = math_w(K)
    return Glyph([plus_shape(K, W / 2, math_axis(K), W / 2, math_h(K))], "m", "m")


@punct("\u2212")
def minus(K):
    W = math_w(K)
    cy, h = math_axis(K), math_h(K)
    return Glyph([rect(0, cy - h / 2, W, cy + h / 2)], "m", "m")


@punct("\u00b1")
def plusminus(K):
    W = math_w(K)
    cy, h = math_axis(K) + 62, math_h(K)
    return Glyph([plus_shape(K, W / 2, cy, W * 0.42, h), rect(0, cy - W * 0.42 - 112, W, cy - W * 0.42 - 112 + h)], "m", "m")


@punct("\u00d7")
def multiply(K):
    W = math_w(K) * 0.86
    cy, h = math_axis(K), math_h(K) * 0.96
    cx = W / 2
    plus_ = plus_shape(K, 0, 0, W * 0.60, h)
    c, s = cos(radians(45)), sin(radians(45))
    return Glyph([plus_.mapped(lambda z: complex(cx + z.real * c - z.imag * s, cy + z.real * s + z.imag * c))], "m", "m")


@punct("\u00f7")
def divide(K):
    W = math_w(K)
    cy, h = math_axis(K), math_h(K)
    r = dot_radius(K) * 0.9
    return Glyph(
        [rect(0, cy - h / 2, W, cy + h / 2), dot(K, W / 2 - r, cy + 130, r), dot(K, W / 2 - r, cy - 130, r)], "m", "m"
    )


def equals_bars(K, cy, W, gap=128):
    h = math_h(K)
    return [rect(0, cy + gap / 2, W, cy + gap / 2 + h), rect(0, cy - gap / 2 - h, W, cy - gap / 2)]


@punct("=")
def equal(K):
    return Glyph(equals_bars(K, math_axis(K), math_w(K)), "m", "m")


@punct("\u2260")
def notequal(K):
    W = math_w(K)
    cy = math_axis(K)
    bars = equals_bars(K, cy, W)
    h = math_h(K)
    stroke = poly((W * 0.62, cy + 230), (W * 0.62 + h * 1.15, cy + 230), (W * 0.38, cy - 230), (W * 0.38 - h * 1.15, cy - 230))
    return Glyph(combine([[bars[0]], [bars[1]], [stroke]]), "m", "m")


def angle_shape(K, W, cy, ry, w, to_left):
    if to_left:
        return poly((W, cy + ry), (W, cy + ry - w * 1.04), (w * 2.0, cy), (W, cy - ry + w * 1.04), (W, cy - ry), (0, cy - w * 0.5), (0, cy + w * 0.5))
    return poly((0, cy + ry), (W, cy + w * 0.5), (W, cy - w * 0.5), (0, cy - ry), (0, cy - ry + w * 1.04), (W - w * 2.0, cy), (0, cy + ry - w * 1.04))


@punct("<")
def less(K):
    return Glyph([angle_shape(K, math_w(K), math_axis(K), 208, math_h(K), True)], "m", "m")


@punct(">")
def greater(K):
    return Glyph([angle_shape(K, math_w(K), math_axis(K), 208, math_h(K), False)], "m", "m")


@punct("\u2264")
def lessequal(K):
    W, cy, h = math_w(K), math_axis(K) + 70, math_h(K)
    return Glyph([angle_shape(K, W, cy, 180, h, True), rect(0, cy - 180 - 100 - h, W, cy - 180 - 100)], "m", "m")


@punct("\u2265")
def greaterequal(K):
    W, cy, h = math_w(K), math_axis(K) + 70, math_h(K)
    return Glyph([angle_shape(K, W, cy, 180, h, False), rect(0, cy - 180 - 100 - h, W, cy - 180 - 100)], "m", "m")


def wave(K, W, cy, amp, w):
    """One turn of a wave: light on the way in, heavier on the way out."""
    a, b = w * 0.82, w * 1.18
    p = Path(0, cy - amp * 0.55)
    p.curve(P(W * 0.10, cy + amp * 1.0), P(W * 0.32, cy + amp * 1.15), P(W * 0.52, cy + amp * 0.18))
    p.curve(P(W * 0.66, cy - amp * 0.48), P(W * 0.82, cy - amp * 0.30), P(W, cy + amp * 0.55))
    p.line(W, cy + amp * 0.55 - b * 1.05)
    p.curve(P(W * 0.88, cy - amp * 0.95 - b * 0.9), P(W * 0.68, cy - amp * 1.25 - b * 0.8), P(W * 0.48, cy - amp * 0.18 - (a + b) * 0.5))
    p.curve(P(W * 0.34, cy + amp * 0.5 - a), P(W * 0.18, cy + amp * 0.36 - a), P(0, cy - amp * 0.55 - a * 1.05))
    return p.close()


@punct("~")
def asciitilde(K):
    W = math_w(K)
    return Glyph([wave(K, W, math_axis(K) + math_h(K) / 2, 52, math_h(K))], "m", "m")


@punct("\u2248")
def approxequal(K):
    W = math_w(K)
    cy, h = math_axis(K), math_h(K)
    return Glyph([wave(K, W, cy + 96, 44, h), wave(K, W, cy - 62, 44, h)], "m", "m")


@punct("\u00ac")
def logicalnot(K):
    W = math_w(K)
    cy, h = math_axis(K) + 40, math_h(K)
    return Glyph([poly((0, cy + h / 2), (W, cy + h / 2), (W, cy - 150), (W - h, cy - 150), (W - h, cy - h / 2), (0, cy - h / 2))], "m", "m")


@punct("^")
def asciicircum(K):
    W = math_w(K) * 0.94
    top, low = K.cap + 8, K.cap - 270
    w = math_h(K) * 1.2
    return Glyph([poly((W / 2 - w * 0.35, top), (W / 2 + w * 0.45, top), (W, low), (W - w, low), (W / 2 + w * 0.02, top - w * 1.6), (w, low), (0, low))], "m", "m")


@punct("\u221e")
def infinity(K):
    cy = math_axis(K)
    rx, ry = (146 if K.mono else 172), (124 if K.mono else 140)
    t, T, h = K.t * 0.95, K.S * 1.04, K.h
    W = rx * 4 if not K.mono else 540
    rx = W / 4
    mid = W / 2
    cross = h * 0.6
    outer = Path(0, cy)
    outer.vh(rx, cy + ry, K.k)
    outer.curve(P(rx * 1.5, cy + ry), P(mid - 24, cy + cross), P(mid, cy + cross))
    outer.curve(P(mid + 24, cy + cross), P(W - rx * 1.5, cy + ry), P(W - rx, cy + ry))
    outer.hv(W, cy, K.k).vh(W - rx, cy - ry, K.k)
    outer.curve(P(W - rx * 1.5, cy - ry), P(mid + 24, cy - cross), P(mid, cy - cross))
    outer.curve(P(mid - 24, cy - cross), P(rx * 1.5, cy - ry), P(rx, cy - ry))
    outer.hv(0, cy, K.k)
    outer.close()
    left = ellipse((t + mid - T * 0.5) / 2, cy, (mid - T * 0.5 - t) / 2, ry - h, K.k)
    right = ellipse((mid + t * 0.5 + W - T) / 2, cy, (W - T - mid - t * 0.5) / 2, ry - h, K.k)
    return Glyph([outer, left, right], "m", "m")


def arrow_shape(K, length, h, head_w, head_h):
    cy = math_axis(K)
    return poly(
        (0, cy + h / 2), (length - head_w, cy + h / 2), (length - head_w - 26, cy + head_h), (length - head_w + h * 0.6, cy + head_h),
        (length, cy + h * 0.14), (length, cy - h * 0.14), (length - head_w + h * 0.6, cy - head_h), (length - head_w - 26, cy - head_h),
        (length - head_w, cy - h / 2), (0, cy - h / 2),
    )


def arrow(K, direction):
    length = 512 if K.mono else 640
    h = math_h(K) * 1.04
    base = arrow_shape(K, length, h, 130, 150)
    cy = math_axis(K)
    if direction == "right":
        return base
    if direction == "left":
        return base.mapped(lambda z: complex(length - z.real, z.imag))
    v_len = 620
    base = arrow_shape(K, v_len, h, 130, 150)
    mid = length / 2 if K.mono else 200
    low = cy - v_len / 2
    if direction == "up":
        return base.mapped(lambda z: complex(mid - (z.imag - cy), low + z.real))
    return base.mapped(lambda z: complex(mid + (z.imag - cy), low + v_len - z.real))


@punct("\u2192")
def arrowright(K):
    return Glyph([arrow(K, "right")], "m", "m")


@punct("\u2190")
def arrowleft(K):
    return Glyph([arrow(K, "left")], "m", "m")


@punct("\u2191")
def arrowup(K):
    return Glyph([arrow(K, "up")], "m", "m")


@punct("\u2193")
def arrowdown(K):
    return Glyph([arrow(K, "down")], "m", "m")


@punct("\u00b0")
def degree(K):
    r = 108
    w = max(K.h * 0.9, K.S * 0.62)
    cy = K.cap - r + 6
    return Glyph([ellipse(r, cy, r, r), ellipse(r, cy, r - w, r - w * 0.96)], "q", "q")
