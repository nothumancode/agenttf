"""Capitals. Deep cuts where two bowls meet, a swept leg on R and a blade across Q."""

from .pen import box, cut, diagonal, flip, join, path, turn


def round_cap(d, ch):
    w = d.width(636, 494, 477, 646)
    h, s, t = d.cap, d.s * 1.035, d.h
    over = d.overshoot
    p = cut(d.bowl(0, -over, w, h + over), d.bowl(s, t - over, w - s, h - t + over, inner=True))
    if ch == "Q":
        tail = path(
            (w * 0.46, h * 0.238),
            (w * 0.46 + s * 0.65, h * 0.262),
            (w - s * 0.46, -10, w, -38, w + 18, -40),
            (w + s * 0.1, -130),
            (w * 0.86, -130, w * 0.62, -25, w * 0.46, h * 0.238),
        )
        return join(p, tail)
    return p


def lobes(d, ch):
    """One continuous spine in B, D, P and R. The inside corners rise in a narrow point."""
    h, s, t = d.cap, d.s, d.h
    w = d.width(
        *{"B": (529, 464, 464, 516), "D": (592, 484, 465, 583), "P": (501, 451, 462, 487), "R": (522, 462, 467, 497)}[
            ch
        ]
    )
    p = d.stem(0, 0, h, top=False, cap=True)
    if d.serif:
        p = join(p, turn(d.foot(0, s, right=False), s, h))
    if ch == "D":
        a = w * (0.52 if d.display else 0.34)
        b = h * (0.44 if d.italic else 0.5)
        outline = path(
            (0, 0), (0, h), (a, h), (w, h, w, b + (h - b) * 0.54, w, b), (w, b * 0.36, w - (w - a) * 0.17, 0, a, 0)
        )
        if not d.display:
            outline = path(
                (0, 0), (0, h), (a, h), (w * 0.79, h, w, h * 0.844, w, b), (w, h * 0.155, w * 0.76, 0, a, 0)
            )
        inner = path(
            (s, t),
            (s, h - t),
            (s + (w - 2 * s) * 0.19, h - t),
            (w - s * 1.20, h - t, w - s * 1.02, b + (h - t - b) * 0.53, w - s * 1.02, b),
            (w - s * 1.02, b - (b - t) * 0.74, w - s * 1.32, t, s, t),
        )
        return cut(join(p, outline), inner)

    mid = h * (0.509 if d.italic else 0.518) if ch == "B" else h * 0.417
    r = w - (w * 0.051 if ch == "B" else 0)
    a = max(w * 0.49, s * 1.10)
    b = (h + mid) / 2
    c = d.choose(0.584, 0.718, 0.668, 0.568)
    waist = s + (w - s) * d.choose(0.44, 0.27, 0.46, 0.394)
    upper = path(
        (0, mid),
        (0, h),
        (a, h),
        (a + c * (r - a), h, r, b + c * (h - b), r, b),
        (r, b - c * (b - mid), r - (r - waist) * 0.18, mid + (h - mid) * (0.082 if d.serif else 0.052), waist, mid),
    )
    if ch == "B":
        outer = path(
            (0, 0),
            (0, mid),
            (waist, mid),
            (w - (w - waist) * 0.166, mid * 0.93, w, mid * 0.8, w, mid * 0.51),
            (w, mid * 0.186, w - (w - a) * 0.21, 0, a, 0),
        )
        upper = join(upper, outer)
    else:
        m = mid - t * 0.47
        b = (h + m) * 0.5
        upper = path(
            (0, m),
            (0, h),
            (a, h),
            (a + c * (w - a), h, w, b + c * (h - b), w, b),
            (w, b - c * (b - m), w - (w - a) * 0.256, m, a * 0.9, m),
        )
    bottom = mid - (t * 0.53 if ch == "B" else t * 0.47)
    top = mid + (t * 0.46 if ch == "B" else t * 0.47)
    j = r - s * 0.97
    m = (h - t + top) / 2
    q = (j - s) * (0.13 if d.display else 0.27)
    top_eye = path(
        (s, top),
        (s, h - t),
        (s + q, h - t),
        (j - q * 0.41, h - t, j, m + (h - t - m) * 0.54, j, m),
        (j, top + q * 0.5, j - (j - s) * 0.31, top, s, top),
    )
    p = cut(join(p, upper), top_eye)
    if ch == "B":
        j, m = w - s, (bottom + t) / 2
        eye = path(
            (s, t),
            (s, bottom),
            (j - (j - s) * 0.28, bottom, j, m + (bottom - m) * 0.71, j, m),
            (j, t + (m - t) * 0.24, j - q, t, s + q * 0.65, t),
        )
        p = cut(p, eye)
    if ch == "R":
        end = w + (12 if not d.mono else 4)
        a = end - min(s * 1.09, w * 0.366)
        start = s + (w - s) * 0.038
        leg = path(
            (start, bottom + t * 0.22),
            (w * 0.64, bottom + t * 0.41),
            (a + s * 0.19, bottom * 0.824, end - s * 0.38, bottom * 0.24, end, 0),
            (a, 0),
            (a - (a - start) * 0.589, bottom * 0.43, a - (a - start) * 0.45, bottom, start, bottom),
        )
        if d.serif:
            leg = join(leg, d.foot(a, s * 1.075, left=False).transform(skewX=-0.528))
        p = join(p, leg)
    return p


def open_round(d, w, h, s, t, *, lower=False, g=False):
    over = d.overshoot
    top = d.choose(0.60, 0.69, 0.68, 0.56)
    low = d.choose(0.56, 0.67, 0.62, 0.55)
    thick = s * (0.97 if lower else 1)
    end = t * (0.95 if d.serif else 0.29 if d.display else 0.43)
    y, x = h * 0.49, w * (0.527 if not d.italic else 0.483)
    mouth = h * (0.68 if lower else 0.695)
    if d.display:
        mouth = min(h - t - 28, h * 0.625)
    p = path(
        (w - thick * 0.937, mouth),
        (w, mouth + end),
        (w - 0.027 * w, h * 0.93, w * 0.79, h + over, x, h + over),
        (x - x * top, h + over, 0, y + (h + over - y) * top, 0, y),
        (0, y - (y + over) * low, x - x * low, -over, x, -over),
        (w * 0.795, -over, w * 0.958, h * 0.102, w, h - mouth - end),
        (w - thick * 0.912, h - mouth),
        (w - thick - w * 0.029, t + h * 0.038, x + w * 0.148, t - over, x, t - over),
        (x - (x - s) * low, t - over, s, y - (y + over - t) * low, s, y),
        (s, y + (h + over - y - t) * top, x - (x - s) * top, h + over - t, x, h + over - t),
        (x + w * 0.15, h + over - t, w - thick - w * 0.016, h - t - h * 0.01, w - thick * 0.937, mouth),
    )
    if d.serif:
        tip = path((w - s * 0.8, h * 0.757), (w - 23, h), (w, h), (w, mouth + 2), (w - 35, mouth))
        p = join(p, tip)
    if g:
        p = cut(p, box(x, -over - 1, w + 1, h * 0.481))
        lower_arc = path(
            (x, -over),
            (w * 0.86, -over, w, h * 0.174, w, h * 0.322),
            (w, h * 0.478),
            (w * 0.478 + d.cut, h * 0.478),
            (w * 0.478, h * 0.478 - t * 0.848),
            (w - s * 0.92, h * 0.478 - t * 0.848),
            (w - s * 0.92, h * 0.266),
            (w - s * 0.92, t + 32, w * 0.68, t - over, x, t - over),
        )
        p = join(p, lower_arc)
    return p


def curve_s(d, w, h, s, t):
    """A slanted spine joining two opposing hooks, terminals cut into the approach."""
    z = d.overshoot
    l, r = w * 0.022, w * 0.973
    t = min(t, h * 0.184)
    s = min(s, w * 0.332)
    tip = min(t * 0.35, h * 0.046)
    a, b = h * 0.711, h * 0.287
    mid = h * (0.5 if d.italic else 0.51)
    edge = s * 0.89
    waist = min(s * 0.96, h * 0.211)
    # Divide each side of the spine at its inflection. The handles on either
    # side of this point share a tangent, also in the smaller lowercase.
    slope = 0.045 * h
    top, bot = mid + waist * 0.5, mid - waist * 0.5
    u, v = (h + z - t + top) * 0.5, (t - z + bot) * 0.5
    p = path(
        (r, a + tip),
        (r - 0.038 * w, h * 0.934, w * 0.78, h + z, w * 0.494, h + z),
        (w * 0.20, h + z, l, h * 0.898, l, h * 0.724),
        (l, bot + (h * 0.724 - bot) * 0.32, w * 0.308, bot + slope, w * 0.49, bot),
        (w * 0.672, bot - slope, w - s, v + (bot - v) * 0.48, w - s, v),
        (w - s, (t - z) + 0.285 * (v - t + z), w * 0.633, t - z, w * 0.493, t - z),
        (w * 0.296, t - z, edge + w * 0.016, t - z + (b - t + z) * 0.37, edge, b),
        (0, b - tip),
        (w * 0.03, h * 0.075, w * 0.219, -z, w * 0.494, -z),
        (w * 0.805, -z, w, h * 0.10, w, h * 0.282),
        (w, top - (top - h * 0.282) * 0.29, w * 0.710, top - slope, w * 0.53, top),
        (w * 0.35, top + slope, l + s, u - (u - top) * 0.48, l + s, u),
        (l + s, h + z - t - (h + z - t - u) * 0.334, w * 0.35, h + z - t, w * 0.497, h + z - t),
        (w * 0.688, h + z - t, r - edge - w * 0.017, a + (h + z - t - a) * 0.72, r - edge, a),
    )
    if d.serif:
        wedge = path((r, a), (r, h), (r - 19, h), (r - s * 0.78, h * 0.823), (r - s * 0.54, a + 7))
        p = join(p, wedge, turn(wedge, r, h))
    return p


def vee(d, ch, w, h, s, t):
    if ch.lower() == "w":
        light = t * (1.04 if d.serif else 1)
        a = min(s * 1.03, w * 0.201)
        b = min(light, w * 0.172)
        m = w * 0.508
        y = h * (0.88 if d.italic else 0.946)
        p = path(
            (0, h),
            (a, h),
            (w * 0.27 + a * 0.12, h * 0.28),
            (m - b * 0.41, y),
            (m + a * 0.41, y),
            (w * 0.765, h * 0.28),
            (w - b, h),
            (w, h),
            (w * 0.749 + b * 0.55, 0),
            (w * 0.749 - a * 0.5, 0),
            (m, h * 0.596),
            (w * 0.24 + b * 0.57, 0),
            (w * 0.24 - a * 0.50, 0),
        )
    else:
        a, b = min(s * 1.09, w * 0.374), min((t if d.serif else s) * 1.04, w * 0.353)
        x = (w + (a - b) * 0.73) * 0.5
        f = min(s * 0.55, w * 0.17)
        y = h * (0.182 if d.serif else 0.138) + s * 0.13
        p = path((0, h), (a, h), (x, y), (w - b, h), (w, h), (x + f, 0), (x - f, 0))
    if d.serif:
        p = join(p, turn(d.foot(0, a), a, h), turn(d.foot(0, b), w, h))
    return p


def x_letter(d, w, h, s, t):
    a = min(s * 1.214, w * 0.353)
    b = min(t * 1.3 if d.serif else s * 1.148, w * 0.324)
    p = join(diagonal(w - a / 2, a / 2, a, 0, h), diagonal(b / 2, w - b / 2, b, 0, h))
    if d.serif:
        p = join(p, d.foot(0, b), d.foot(w - a, a), turn(d.foot(0, a), a, h), turn(d.foot(0, b), w, h))
    return p


def kay(d, w, h, asc, s, t):
    a = min(s * 1.142, w * 0.401)
    b = min((t if d.serif else s) * 1.3, w * 0.367)
    # Put the join and exit on the very same diagonal, even in a narrow cell.
    slope = (h * 0.672) / (w - s)
    y = h * 0.328
    joint = s + (w - s) * 0.474
    inner = joint - a * 0.744
    p = join(
        d.stem(0, 0, asc, width=s, cap=h == asc),
        path(
            (s, y),
            (s, y + slope * b),
            (w - b, h),
            (w, h),
            (joint, y + (joint - s) * slope),
            (w, 0),
            (w - a, 0),
            (inner, y + (inner - s) * slope),
        ),
    )
    if d.serif:
        leg = d.foot(w - a, a, left=False).transform(skewX=-0.44)
        arm = turn(d.foot(0, b, right=False).transform(skewX=0.74 / slope), w, h)
        p = join(p, leg, arm)
    return p


def upper(d, ch):
    s, t, h, z = d.s, d.h, d.cap, d.overshoot
    if ch in "OQ":
        return round_cap(d, ch)
    if ch in "BDPR":
        return lobes(d, ch)
    if ch in "CG":
        return open_round(d, d.width(590, 471, 463, 581), h, s * 1.03, t, g=ch == "G")
    if ch == "S":
        return curve_s(d, d.width(528, 465, 455, 489), h, s, t)
    if ch == "A":
        w = d.width(644, 484, 521, 649)
        a = t * 1.13 if d.serif else s * 1.01
        b = s * 1.077
        v = (w + (a - b) * 0.84) / 2
        r = min(0.19 * w, s * 0.61)
        inner = h * (0.837 if d.serif else 0.85) - s * 0.56
        y = h * 0.214
        p = path((0, 0), (v - r, h), (v + r, h), (w, 0), (w - b, 0), (v, inner), (a, 0))
        start = a + (v - a) * y / inner
        end = w - b - (w - b - v) * y / inner
        p = join(p, box(start - a * 0.35, y, end + b * 0.35, y + t * 0.89))
        if d.serif:
            p = join(
                p,
                d.foot(0, a).transform(skewX=(v - a) / inner),
                d.foot(w - b, b).transform(skewX=(v - w + b) / inner),
            )
        return p
    if ch == "L":
        w = d.width(449, 358, 396, 429)
        p = d.stem(0, 0, h, bottom=False, cap=not d.display)
        if d.serif:
            p = join(p, d.foot(0, s, right=False))
        return join(p, d.arm(0, w, 0, t, "bottom"))
    if ch in "EF":
        w = d.width(479, 428, 420, 453)
        m = h * 0.518 if ch == "E" else h * 0.477
        p = join(d.stem(0, 0, h, cap=True), d.arm(0, w, h - t, t), d.arm(0, w * 0.895, m - t * 0.50, t * 0.94))
        if ch == "E":
            p = join(p, d.arm(0, w * 1.032, 0, t, "bottom"))
        return p
    if ch == "H":
        w = d.width(554, 487, 463, 565)
        return join(
            d.stem(0, 0, h, cap=True),
            d.stem(w - s, 0, h, cap=True),
            box(s * 0.5, h * 0.511 - t * 0.5, w - s * 0.5, h * 0.511 + t * 0.5),
        )
    if ch == "I":
        if d.serif:
            return d.stem(0, 0, h, cap=True)
        w = d.choose(s + 148, s + 88, 374, 0)
        f = t * (0.84 if not d.mono else 0.94)
        return join(box((w - s) / 2, 0, (w + s) / 2, h), box(0, 0, w, f), box(0, h - f, w, h))
    if ch == "J":
        w, b = d.width(437, 403, 407, 405), h * 0.319
        cx = w * 0.48
        p = path(
            (w - s, h),
            (w, h),
            (w, b),
            (w, h * 0.094, w * 0.82, -z, cx, -z),
            (w * 0.157, -z, w * 0.037, h * 0.108, 0, b - d.cut),
            (s * 0.933, b),
            (s * 0.962, t + 26, w * 0.29, t - z, cx, t - z),
            (w * 0.682, t - z, w - s, t + 21, w - s, b),
        )
        if d.mono:
            return join(p, box(w * 0.186, h - t, w, h))
        return join(p, turn(d.foot(0, s), w, h)) if d.serif else p
    if ch == "K":
        return kay(d, d.width(559, 485, 476, 538), h, h, s, t)
    if ch in "MN":
        w = d.width(686, 594, 511, 652) if ch == "M" else d.width(555, 499, 466, 556)
        a = min(t if d.serif else s * 0.96, w * (0.197 if ch == "M" else 0.278))
        b = min(s, w * 0.205)
        if ch == "N":
            p = join(
                d.stem(0, 0, h, a, cap=True),
                d.stem(w - a, 0, h, a, cap=True),
                diagonal(w - s * 0.55, s * 0.55, s * 1.1, 0, h),
            )
        else:
            f = min(s * 0.40, w * 0.067)
            low = h * (0.158 if d.mono else 0.083)
            p = path(
                (0, 0),
                (0, h),
                (a * 1.2, h),
                (w * 0.512, h * 0.356),
                (w - b * 1.16, h),
                (w, h),
                (w, 0),
                (w - b, 0),
                (w - b, h * 0.672),
                (w * 0.514 + f, low),
                (w * 0.514 - f, low),
                (a, h * 0.672),
                (a, 0),
            )
            if d.serif:
                p = join(
                    p,
                    d.foot(0, a),
                    d.foot(w - b, b),
                    turn(d.foot(0, a, right=False), w, h),
                    turn(d.foot(0, a, left=False), a, h),
                )
        return p
    if ch == "T":
        w = d.width(557, 469, 480, 550)
        p = join(d.stem((w - s) / 2, 0, h, top=False), box(0, h - t, w, h))
        if d.serif:
            a = d.arm(w * 0.43, w, h - t, t)
            p = join(p, a, flip(a, w))
        return p
    if ch == "U":
        w, y = d.width(542, 475, 453, 540), h * 0.383
        r = t * 1.18 if d.serif else s
        p = path(
            (0, h),
            (0, y),
            (0, y * 0.308, w * 0.154, -z, w * 0.5, -z),
            (w * 0.84, -z, w, y * 0.361, w, y),
            (w, h),
            (w - r, h),
            (w - r, y),
            (w - r, t - z + (y - t + z) * 0.328, w - r - (w - s - r) * 0.177, t - z, w * 0.506, t - z),
            (s + (w - s - r) * 0.168, t - z, s, t - z + (y - t + z) * 0.321, s, y),
            (s, h),
        )
        if d.serif:
            p = join(p, turn(d.foot(0, s), s, h), turn(d.foot(0, r), w, h))
        return p
    if ch in "VW":
        w = d.width(641, 489, 510, 642) if ch == "V" else d.width(878, 696, 538, 863)
        return vee(d, ch, w, h, s, t)
    if ch == "X":
        return x_letter(d, d.width(594, 477, 484, 568), h, s, t)
    if ch == "Y":
        w = d.width(615, 489, 502, 592)
        x = w * 0.5
        a, b = s * 1.151, (t if d.serif else s) * 1.121
        p = join(
            d.stem(x - s / 2, 0, h * 0.392, top=False),
            path(
                (0, h),
                (a, h),
                (x + (a - b) * 0.45, h * 0.462 + s * 0.15),
                (w - b, h),
                (w, h),
                (x + s * 0.49, h * 0.364),
                (x - s * 0.492, h * 0.364),
            ),
        )
        if d.serif:
            p = join(p, turn(d.foot(0, a), a, h), turn(d.foot(0, b), w, h))
        return p
    if ch == "Z":
        w = d.width(529, 456, 466, 502)
        a = min(w * 0.48, s * 1.159)
        p = path(
            (0, h),
            (w, h),
            (w, h - t * 0.918),
            (a, t),
            (w - d.cut, t),
            (w, 0),
            (0, 0),
            (0, t * 0.939),
            (w - a, h - t),
            (d.cut, h - t),
        )
        if d.serif:
            p = join(p, flip(d.arm(w * 0.54, w, h - t, t), w), d.arm(w * 0.54, w, 0, t, "bottom"))
        return p
    raise KeyError(ch)
