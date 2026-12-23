"""Lining figures. Each one starts light and ends stressed; open ends are cut upright."""

from .geom import P, unit
from .path import Path
from .shapes import Glyph, beaked, bowl, crown, foot, from_beak, line_through, serif_size, to_beak, uncrown, y_on
from .upper import arm_bottom, arm_top, beak

FIGURES = {}


def figure(ch):
    def keep(fn):
        FIGURES[ch] = fn
        return fn

    return keep


def fw(K, regular=476, bold=512):
    """Width of a figure's ink. Mono figures share the cell."""
    return 452 if K.mono else K.w(regular, bold)


def thin(K):
    return K.t * 1.10


def fat(K):
    return K.T * 1.02


def cap(K):
    return K.cap


@figure("0")
def zero(K):
    W = fw(K, 458, 496) * (0.93 if K.mono else 1.0)
    paths = bowl(K, 0, W, -K.ov, cap(K) + K.ov, thin(K), fat(K), K.h, K.hb, k_out=K.k + 0.03, k_in=K.k + 0.04, tilt=0)
    if K.mono:
        # an upright stroke inside: light above, stressed below, so 0 never reads as O
        cx = (thin(K) + W - fat(K)) / 2
        y, a, b = cap(K) / 2, K.t * 0.34, K.T * 0.50
        rise, fall = cap(K) * 0.17, cap(K) * 0.17
        mark = Path(cx - a, y + rise).line(cx + a, y + rise).line(cx + b, y - fall).line(cx - b, y - fall).close()
        paths.append(mark)
    return Glyph(paths, "R", "R")


@figure("1")
def one(K):
    S = K.S * 1.06
    top = cap(K)
    flag = K.w(174, 180) if K.sans else K.w(150, 156)
    x0 = flag
    x1 = x0 + S
    cut = K.h * 1.1
    drop = top * 0.195
    p = Path(x0, 0)
    p.line(x0, top - drop * 0.62)
    p.line(0, top - drop)
    p.line(0, top - drop + cut)
    p.line(x0 + S * 0.42, top)
    p.line(x1, top)
    if K.sans:
        # tabular figures leave the 1 a wide space; a foot, short then long, fills it
        short, long_ = K.w(140, 146), K.w(160, 168)
        p.line(x1, K.hb).line(x1 + long_, K.hb).line(x1 + long_, 0).line(x0 - short, 0).line(x0 - short, K.hb).line(x0, K.hb)
    else:
        foot(K, p, x1, x0, force=K.mono)
    p.close()
    return Glyph([p], "D", "S")


@figure("2")
def two(K):
    W, top = fw(K), cap(K)
    T, h, hb = fat(K), K.h, K.hb
    cut = K.cut
    a = P(W * 0.04, top * 0.79)
    E = P(W - 6, top * 0.725)
    dw = T * 1.14
    p = Path(a.real, a.imag)
    uncrown(p, P(W * 0.49, top + K.ov), 0.55, 0.2, 0.55)
    p.hv(E.real, E.imag, K.k + 0.03)
    p.curve(P(E.real, top * 0.55), P(W * 0.62, top * 0.40), P(dw, hb))
    arm_bottom(K, p, W, 0, hb)
    p.line(0, 0)
    p.line(0, hb * 0.6)
    p.curve(P(W * 0.34, top * 0.34), P(W - 6 - T, top * 0.55), P(W - 6 - T, E.imag))
    p.vh(W * 0.47, top + K.ov - h, K.k + 0.02)
    if beaked(K):
        to_beak(p, a.real, a.imag, cut * 0.9, 1)
    else:
        crown(p, P(a.real, a.imag - cut), 0.55, 0.2, 0.55)
    p.close()
    return Glyph([p], "r", "r")


@figure("3")
def three(K):
    W, top = fw(K, 466, 504), cap(K)
    T, h, hb = fat(K), K.h, K.hb
    cut = K.cut
    mid = top * 0.525
    Wu = W * 0.93
    yu, yl = top * 0.755, top * 0.265
    a = P(W * 0.055, top * 0.86)
    b = P(W * 0.02, top * 0.13)
    p = Path(a.real, a.imag)
    uncrown(p, P(W * 0.48, top + K.ov), 0.55, 0.2, 0.55)
    p.hv(Wu, yu, K.k + 0.03)
    p.arc(P(W * 0.64, mid + 4), P(0, -1), unit(P(-1, -0.34)), 0.62)
    p.arc(P(W, yl), unit(P(1, -0.30)), P(0, -1), 0.62)
    p.vh(W * 0.47, -K.ov, K.k + 0.03)
    crown(p, b, 0.55, 0.2, 0.55)
    if beaked(K):
        from_beak(p, b.real, b.imag, cut * 0.9, -1, P(W * 0.46, -K.ov + hb))
    else:
        p.line(b.real, b.imag + cut)
        uncrown(p, P(W * 0.46, -K.ov + hb), 0.55, 0.2, 0.55)
    p.hv(W - T, yl, K.k + 0.03)
    p.vh(W * 0.44, mid - h * 0.5, K.k + 0.03)
    p.line(W * 0.27, mid - h * 0.5)
    p.line(W * 0.27, mid + h * 0.5)
    p.line(W * 0.44, mid + h * 0.5)
    p.hv(Wu - T * 0.96, yu, K.k + 0.03)
    p.vh(W * 0.47, top + K.ov - h, K.k + 0.02)
    if beaked(K):
        to_beak(p, a.real, a.imag, cut * 0.9, 1)
    else:
        crown(p, P(a.real, a.imag - cut), 0.55, 0.2, 0.55)
    p.close()
    return Glyph([p], "r", "r")


@figure("4")
def four(K):
    W, top = fw(K, 496, 540), cap(K)
    h = K.h
    S = K.S * 1.06
    xs = W - S - W * 0.15
    yb = top * 0.235
    dw = thin(K) * 1.25
    inner = line_through(P(dw, yb + h), P(xs + S - dw * 0.55 + dw * 0.0, top))
    apex_l = P(xs + S - dw * 1.36, top)
    inner = line_through(P(dw, yb + h), P(apex_l.real + dw, top))
    p = Path(xs, 0)
    p.line(xs, yb)
    p.line(0, yb)
    p.line(0, yb + h)
    p.line(apex_l.real, top)
    p.line(xs + S, top)
    p.line(xs + S, yb + h)
    p.line(W, yb + h)
    p.line(W, yb)
    p.line(xs + S, yb)
    sh, br, _, _ = serif_size(K)
    roomy = sh + br < yb - 8
    foot(K, p, xs + S, xs, left=roomy, right=roomy)
    p.close()
    q = Path(dw * 1.04, yb + h)
    q.line(xs, y_on(inner, xs))
    q.line(xs, yb + h)
    q.close()
    return Glyph([p, q], "D", "D")


@figure("5")
def five(K):
    W, top = fw(K, 468, 506), cap(K)
    t, T, h, hb = thin(K), fat(K), K.h, K.hb
    cut = K.cut
    x0 = W * 0.07
    join = top * 0.565
    y_bowl = top * 0.61
    b = P(W * 0.02, top * 0.125)
    p = Path(x0, top)
    arm_top(K, p, W * 0.90, top, h)
    p.line(x0 + t, top - h)
    p.line(x0 + t, y_bowl - h * 0.2)
    p.arc(P(W * 0.52, y_bowl), unit(P(1, 0.55)), P(1, 0), 0.55)
    p.hv(W, y_bowl * 0.5, K.k + 0.03)
    p.vh(W * 0.47, -K.ov, K.k + 0.03)
    crown(p, b, 0.55, 0.2, 0.55)
    if beaked(K):
        from_beak(p, b.real, b.imag, cut * 0.9, -1, P(W * 0.46, -K.ov + hb))
    else:
        p.line(b.real, b.imag + cut)
        uncrown(p, P(W * 0.46, -K.ov + hb), 0.55, 0.2, 0.55)
    p.hv(W - T, y_bowl * 0.5, K.k + 0.03)
    p.vh(W * 0.47, y_bowl - h, K.k + 0.03)
    p.arc(P(x0, join - h * 0.55), P(-1, 0), unit(P(-1, -0.60)), 0.55)
    p.close()
    return Glyph([p], "r", "r")


def six_shape(K, W, left, right):
    top = cap(K)
    h, hb = K.h, K.hb
    cut = K.cut
    a = P(W * 0.93, top * 0.855)
    yb = top * 0.305
    y_bowl = top * 0.610
    xm = W * 0.53
    p = Path(a.real, a.imag)
    uncrown(p, P(W * 0.58, top + K.ov), 0.55, 0.2, 0.55)
    p.curve(P(W * 0.20, top + K.ov), P(0, top * 0.73), P(0, top * 0.38))
    p.curve(P(0, top * 0.12), P(W * 0.22, -K.ov), P(xm, -K.ov))
    p.hv(W, yb, K.k + 0.04)
    p.vh(xm + 6, y_bowl, K.k + 0.04)
    p.arc(P(left - 2, top * 0.50), P(-1, -0.04), unit(P(-0.9, -0.66)), 0.55)
    p.curve(P(left, top * 0.78), P(W * 0.33, top + K.ov - h), P(W * 0.58, top + K.ov - h))
    if beaked(K):
        to_beak(p, a.real, a.imag, cut * 0.9, 1)
    else:
        crown(p, P(a.real, a.imag - cut), 0.55, 0.2, 0.55)
    p.close()
    il, ir, it, ib = left, W - right, y_bowl - h, -K.ov + hb
    icx = (il + ir) / 2
    icy = (it + ib) / 2
    q = Path(il, icy)
    q.vh(icx, it, K.k + 0.03).hv(ir, icy, K.k + 0.03).vh(icx, ib, K.k + 0.03).hv(il, icy, K.k + 0.03)
    q.close()
    return [p, q]


@figure("6")
def six(K):
    W = fw(K, 478, 518)
    return Glyph(six_shape(K, W, thin(K), fat(K)), "R", "r")


@figure("9")
def nine(K):
    W = fw(K, 478, 518)
    paths = six_shape(K, W, fat(K), thin(K))
    turned = [p.mapped(lambda z, W=W: complex(W - z.real, cap(K) - z.imag)) for p in paths]
    return Glyph(turned, "r", "R")


@figure("7")
def seven(K):
    W, top = fw(K, 446, 482), cap(K)
    h = K.h
    T = fat(K) * 1.04
    b = beak(K, h)
    xb = W * 0.19
    p = Path(14, top)
    p.line(W, top)
    p.line(W, top - h * 0.45)
    p.curve(P(W * 0.66, top * 0.63), P(xb + T + W * 0.04, top * 0.34), P(xb + T, 0))
    p.line(xb, 0)
    p.curve(P(xb, top * 0.34), P(W * 0.40, top * 0.66), P(W - T * 0.96, top - h))
    if b > h * 1.1:
        p.line(14 + b * 0.92, top - h)
        p.curve(P(14 + b * 0.44, top - h), P(14 + b * 0.18, top - b * 0.60), P(14, top - b))
    else:
        p.line(14, top - h)
    p.close()
    return Glyph([p], "D", "D")


@figure("8")
def eight(K):
    W, top = fw(K, 468, 506), cap(K)
    t, T, h, hb = thin(K), fat(K), K.h, K.hb
    ym = top * 0.53
    Wu0, Wu1 = W * 0.045, W * 0.95
    yu, yl = (top + ym) / 2, ym / 2
    cx = W * 0.50
    p = Path(cx, top + K.ov)
    p.hv(Wu1, yu + 4, K.k + 0.03)
    p.arc(P(W * 0.79, ym), P(0, -1), unit(P(-1, -0.52)), 0.60)
    p.arc(P(W, yl), unit(P(1, -0.52)), P(0, -1), 0.60)
    p.vh(cx, -K.ov, K.k + 0.03)
    p.hv(0, yl, K.k + 0.03)
    p.arc(P(W * 0.21, ym), P(0, 1), unit(P(1, 0.52)), 0.60)
    p.arc(P(Wu0, yu + 4), unit(P(-1, 0.52)), P(0, 1), 0.60)
    p.vh(cx, top + K.ov, K.k + 0.03)
    p.close()

    def oval(x0, x1, y0, y1):
        ix, iy = (x0 + x1) / 2, (y0 + y1) / 2
        q = Path(x0, iy)
        q.vh(ix, y1, K.k + 0.03).hv(x1, iy, K.k + 0.03).vh(ix, y0, K.k + 0.03).hv(x0, iy, K.k + 0.03)
        return q.close()

    upper_ = oval(Wu0 + t, Wu1 - T * 0.94, ym + h * 0.52, top + K.ov - h)
    lower_ = oval(t, W - T, -K.ov + hb, ym - h * 0.52)
    return Glyph([p, upper_, lower_], "r", "r")
