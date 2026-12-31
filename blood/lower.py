"""The lowercase. A steep entry, a small pool inside each bowl and a rising exit."""

from .pen import box, cut, drop, flip, join, move, oval, path, turn
from .upper import curve_s, kay, open_round, vee, x_letter


def exit_stroke(d, x, s, reach, top, *, long=False):
    """An unbroken right stem which turns back up as it leaves the line."""
    t = min(d.h * 0.87, top * 0.37)
    y = min(top * 0.76, t + 61)
    r = x + s + reach
    bend = x + s + reach * 0.39
    rise = min(34, reach * (0.224 if long else 0.362))
    return path(
        (x, top),
        (x, y),
        (x, y * 0.281, x + s * 0.278, -10, bend, -10),
        (bend + reach * 0.26, -10, r, rise * 0.75, r + 4, rise),
        (r - reach * 0.121, t + rise),
        (r - reach * 0.302, t, bend + reach * 0.18, t - 9, bend, t - 9),
        (x + s, t - 9, x + s, t + 24, x + s, y),
        (x + s, top),
    )


def loop(d, ch, w, s, t):
    """b, p, d, q, the descending g, and the single-storey italic a."""
    h, z = d.x, d.overshoot
    left = ch in "bp"
    cap = d.asc if ch in "bd" else h
    base = d.desc if ch in "pq" else 0
    cx = w * 0.56 + (w * 0.04 if d.display else 0)
    y = h * 0.485
    shoulder = h * (0.74 if d.italic else 0.828)
    # Keep the lower join broad enough for the pointed Sans italic counter.
    heel = h * (0.215 if d.italic and d.family != "Blood Sans" else 0.173)
    rim = path(
        (s * 0.561, h * 0.473),
        (s * 0.653, shoulder - 37),
        (s, shoulder),
        (s + (cx - s) * 0.387, h * 0.958, cx - (cx - s) * 0.371, h + z, cx, h + z),
        (w - (w - cx) * 0.345, h + z, w, h * 0.827, w, y),
        (w, h * 0.173, w - (w - cx) * 0.347, -z, cx, -z),
        (cx - (cx - s) * 0.407, -z, s + (cx - s) * 0.392, h * 0.05, s, heel),
        (s * 0.57, heel + 35),
    )
    if not left:
        rim = flip(rim, w)
    x = 0 if left else w - s
    if ch == "g":
        stem = path((x, h - d.cut), (w, h), (w, 5), (x, 5))
    elif d.italic and ch in "ad":
        stem = join(
            exit_stroke(d, x, s, 62 if d.mono else 77, cap * 0.68),
            d.stem(x, h * 0.46, cap, s, bottom=False, top=ch != "a" or not d.serif),
        )
    elif ch == "b" and not d.italic:
        stem = path((0, 0), (0, cap - d.cut), (s, cap), (s, h * 0.149), (s * 0.78, 0))
        if d.serif:
            stem = join(stem, d.stem(0, h * 0.55, cap, s, bottom=False))
    elif ch == "b":
        stem = path(
            (0, h * 0.342),
            (0, cap - d.cut * 1.38),
            (s, cap),
            (s, h * 0.456),
            (cx, h * 0.339),
            (cx, -z),
            (cx * 0.288, -z, 0, h * 0.112, 0, h * 0.342),
        )
    elif d.italic and ch in "pq":
        # A forward flick on q answers the cut-back descender of p.
        tail = path(
            (0, cap - d.cut * 1.37),
            (s, cap),
            (s, 14),
            (s, -76, s - 18, base + 19, -53, base),
            (-78, base + t * 0.756),
            (1, -96, 0, -73, 0, 14),
        )
        stem = tail if ch == "p" else flip(tail, w)
    elif ch in "dq" and d.serif:
        stem = join(d.stem(x, base, cap, s, bottom=False, top=ch == "d"), d.foot(x, s, base, left=ch == "q"))
    else:
        stem = d.stem(x, base, cap, s)
    # The point moves towards the stem on one side, away on the other.
    dx = (w - 2 * s) * 0.053
    inner = drop(
        s * 0.935,
        t - z,
        w - s * 0.982,
        h + z - t,
        (0.564 if d.italic else 0.377) if left else (0.407 if d.italic else 0.58),
        min(0.988, d.pressure + 0.164 * d.italic),
    )
    if not left:
        inner = move(inner, dx * 0.46)
    p = cut(join(stem, rim), inner)
    if ch == "g":
        b = d.desc - z
        tail = path(
            (w - s, 64),
            (w, 64),
            (w, 23),
            (w, b * 0.73, w * 0.859, b, w * 0.431, b),
            (w * 0.245, b, w * 0.133, b + 25, w * 0.048, b + 69),
            (w * 0.048 + t * 0.51, b + t + 51),
            (w * 0.196, b + t + 27, w * 0.282, b + t, w * 0.431, b + t),
            (w - s - 20, b + t, w - s, b * 0.33, w - s, 26),
        )
        p = join(p, tail)
    return p


def double_a(d, w, s, t):
    h, z = d.x, d.overshoot
    y = h * 0.583
    lip = h * 0.882 - min(t, h * 0.195) * 0.956
    t = min(t, h * 0.201)
    s = min(s, w * 0.37)
    x = w - s
    p = path(
        (x, h * 0.13),
        (x + s * 0.113, 0),
        (w, 0),
        (w, h * 0.615),
        (w, h * 0.894, w * 0.824, h + z, w * 0.492, h + z),
        (w * 0.31, h + z, w * 0.159, h * 0.97, w * 0.073, h * 0.892),
        (w * 0.064 + t * 0.528, lip),
        (w * 0.232, lip + (h + z - t - lip) * 0.64, w * 0.349, h + z - t, w * 0.471, h + z - t),
        (x - (x - w * 0.471) * 0.27, h + z - t, x, h * 0.754, x, y),
        (w * 0.359, y - 15, 0, y * 0.88, 0, h * 0.274),
        (0, h * 0.083, w * 0.148, -z, w * 0.365, -z),
        (w * 0.546, -z, x - 0.076 * w, h * 0.03, x, h * 0.13),
    )
    inner = path(
        (x, y - t * 0.841),
        (x, h * 0.186, x - (x - s) * 0.192, t * 0.9 - z, w * 0.43, t * 0.9 - z),
        (s + (w * 0.43 - s) * 0.32, t * 0.9 - z, s, h * 0.17, s, h * 0.279),
        (s, h * 0.393, s + (x - s) * 0.242, y - t, x, y - t * 0.841),
    )
    if d.serif:
        p = join(p, d.foot(x, s, left=False))
    return cut(p, inner)


def cursive_g(d, w, s, t):
    """The upright Serif g has a small eye, a narrow link and a second, wider loop."""
    h, z = d.x, d.overshoot
    r = w * 0.83
    y = h * 0.291
    b = d.desc - z
    eye = cut(
        oval(w * 0.042, y, r, h + z),
        drop(w * 0.042 + s * 0.941, y + t * 0.947, r - s * 0.924, h + z - t * 0.92, 0.406, 0.353),
    )
    ear = path(
        (w * 0.61, h * 0.867),
        (w * 0.7, h, w * 0.84, h + z + 12, w * 0.988, h + z + 16),
        (w * 0.945, h + z - t * 1.52),
        (w * 0.84, h + z - t * 1.31, w * 0.764, h * 0.864, w * 0.67, h * 0.827),
    )
    down = h * 0.018
    link = path(
        (w * 0.302, y + 18),
        (w * 0.025, y - 12, w * 0.025, down + 6, w * 0.207, down - 19),
        (w * 0.392, down + 24),
        (w * 0.102, down + 24, w * 0.224, y - t * 0.67, w * 0.375, y + 8),
    )
    body = path(
        (w * 0.362, down + t * 0.63),
        (w * 0.638, down + t * 0.63),
        (w * 0.896, down + t * 0.63, w, -19, w, b * 0.426),
        (w, b * 0.847, w * 0.76, b, w * 0.436, b),
        (w * 0.164, b, 0, b * 0.784, 0, b * 0.551),
        (0, b * 0.172, w * 0.19, down + t * 0.63, w * 0.362, down + t * 0.63),
    )
    well = oval(s * 0.813, b + t * 0.815, w - s * 0.812, down - t * 0.693)
    return cut(join(eye, ear, link, body), well)


def e_shape(d, w, s, t):
    h, z = d.x, d.overshoot
    x = w * 0.504
    y = h * 0.491
    t = min(t, h * (0.166 if d.italic else 0.187))
    band = t * 0.883
    a = y - band * (0.956 if d.italic else 0.53)
    b = a + (t * 1.039 if d.italic else 0)
    mouth = h * 0.248
    k = 0.68 if d.display else 0.572
    body = path(
        (s, a),
        (w, b),
        (w, b + band * 0.57),
        (w, y + (h - y) * k, x + (w - x) * k, h + z, x, h + z),
        (x - x * k, h + z, 0, y + (h - y) * k, 0, y),
        (0, y - y * k, x - x * k, -z, x, -z),
        (w * 0.766, -z, w * 0.896, h * 0.085, w * 0.986, h * 0.18),
        (w * 0.973 - s * 0.816, mouth + t * 0.104),
        (w * 0.737, t + 21, w * 0.636, t - z, x, t - z),
        (s + (x - s) * 0.351, t - z, s + 7, t + (a - t) * 0.358, s, a),
    )
    c = b + band
    apex = x - w * 0.048 * d.italic
    counter = path(
        (s, a + band),
        (w - s * 0.93, c),
        (w - s * 0.972, c + (h + z - t - c) * k, apex + (w * 0.862 - apex) * 0.328, h + z - t, apex, h + z - t),
        (s + (apex - s) * 0.433, h + z - t, s + 8, h - t - (h - t - a - band) * 0.429, s, a + band),
    )
    return cut(body, counter)


def arch(d, w, s, t, final=True):
    """One shoulder of n, h or m. The inside turns earlier to leave ink at the join."""
    h, z = d.x, d.overshoot
    y = h * 0.589
    # The nib travels further to the right on the top of the outside.
    a = s + (w - s) * (0.505 if d.italic else 0.441)
    b = s + (w - 2 * s) * (0.574 if d.italic else 0.521)
    c = h + z
    slope = h * 0.735 if d.italic else h * 0.772
    p = path(
        (s * 0.55, y),
        (s, slope),
        (s + (a - s) * 0.351, h * 0.938, a - (a - s) * 0.535, c, a, c),
        (a + (w - a) * 0.688, c, w, y + (c - y) * 0.668, w, y),
        (w - s, y),
        (w - s, y + (c - t - y) * 0.728, b + (w - s - b) * 0.639, c - t, b, c - t),
        (s + (b - s) * 0.416, c - t, s, y + (c - t - y) * 0.324, s, h * 0.41),
        (s * 0.55, h * 0.39),
    )
    if d.italic and final:
        return join(p, exit_stroke(d, w - s, s, 64 if d.mono else 78, y))
    return join(p, d.stem(w - s, 0, y, s, top=False))


def shoulder(d, ch, w, s, t):
    h = d.x
    if ch == "u":
        # The bowl is deliberately flatter on the baseline than an inverted n.
        x = w * 0.411
        z = d.overshoot
        p = path(
            (0, h - d.cut),
            (s, h),
            (s, h * 0.38),
            (s, t + 17, s + (x - s) * 0.33, t - z, x, t - z),
            (w - s - (w - s - x) * 0.27, t - z, w - s, h * 0.234, w - s, h * 0.527),
            (w - s * 0.68, h * 0.514),
            (w - s * 0.667, h * 0.28),
            (w - s, h * 0.209),
            (w - s - 0.117 * w, h * 0.073, w * 0.618, -z, x, -z),
            (w * 0.113, -z, 0, h * 0.107, 0, h * 0.39),
        )
        if d.serif:
            p = join(p, d.stem(0, h * 0.465, h, s, bottom=False))
        if d.italic:
            if d.serif:
                p = p.transform(skewX=-0.109, translateX=0.035 * h)
            return join(
                p,
                exit_stroke(d, w - s, s, 111 if d.serif else 66, h * 0.67),
                d.stem(w - s, h * 0.436, h, s, bottom=False, top=not d.serif),
            )
        if d.serif:
            return join(p, box(w - s, 0, w, h), d.foot(w - s, s, left=False))
        return join(p, d.stem(w - s, 0, h, s))
    if ch != "m":
        return join(d.stem(0, 0, d.asc if ch == "h" else h, s), arch(d, w, s, t))
    s = min(s * 0.956, w * 0.201)
    width = (w + s) * 0.5
    return join(d.stem(0, 0, h, s), arch(d, width, s, t * 0.95, False), move(arch(d, width, s, t * 0.95), width - s))


def r_shape(d, w, s, t):
    h, z = d.x, d.overshoot
    top = w * 0.83
    inner = h + z - max(t * 1.07, s * 0.832)
    p = path(
        (s, h * 0.771),
        (s + (top - s) * 0.239, h * 0.964, top - (top - s) * 0.421, h + z, top, h + z),
        (w * 0.988, h + z, w, h - 2),
        (w - d.cut * 0.62, inner - 15),
        (top, inner),
        (s + (top - s) * 0.148, inner, s, h * 0.581, s, h * 0.317),
        (s * 0.64, h * 0.405),
    )
    stem = d.stem(0, 0, h, s)
    if d.italic:
        stem = join(stem, path((-67, h - t * 0.25), (s, h), (s, h - t), (-53, h - t * 1.16)))
        p = join(p, drop(w - s, inner - t * 0.278, w + 24, h + z, 0.612, 0.72))
    elif d.mono:
        stem = join(stem, box(-67, 0, s + 134, t * 0.913))
    if d.serif and not d.italic:
        p = join(p, drop(w - s * 0.931, inner - 18, w + 6, h + z, 0.69, 0.817))
    elif d.serif:
        stem = d.stem(0, 0, h, s, bottom=False)
        p = join(p, drop(w - s * 0.961, inner - t * 0.857, w + 14, h + z - 2, 0.662, 0.66))
    return join(stem, p)


def dotted(d, ch, s, t):
    h = d.x if ch != "l" else d.asc
    if ch in "jȷ":
        b = d.desc - 8
        w = d.choose(98, 86, 228, 109)
        body = path(
            (0, h - d.cut),
            (s, h),
            (s, b * 0.245),
            (s, b * 0.768, s * 0.413, b, -w * 0.499, b),
            (-w * 0.728, b, -w, b + t * 0.217),
            (-w + 12, b + t * 1.086),
            (-w * 0.67, b + t * 0.962, -w * 0.502, b + t * 0.962),
            (-w * 0.121, b + t * 0.962, 0, b + t * 1.20, 0, 3),
        )
        if d.mono:
            body = join(body, box(-203, h - t * 0.964, s, h))
        elif d.serif:
            body = join(body, d.stem(0, 0, h, s, bottom=False))
    elif (ch == "l" and not d.serif) or d.italic:
        end = d.choose(103, 80, 164, 81) * (1 if ch == "l" else 0.655)
        if d.italic and ch == "l":
            end += 61
        body = join(exit_stroke(d, 0, s, end, h * 0.614, long=True), d.stem(0, h * 0.46, h, s, bottom=False))
        if d.mono:
            body = join(body, box(-97 if d.italic else -160, h - t * 0.933, s, h))
    else:
        body = d.stem(0, 0, h, s)
        if d.mono:
            body = join(body, box(-159, h - t * 0.926, s, h), box(-157, 0, s + 155, t * 0.926))
    if ch == "l" and d.italic and not d.mono:
        body = join(body, path((-44, h - t * 0.615), (s, h), (s, h - 66), (0, h - 91), (-45, h - 77)))
    if ch in "ij":
        size = min(s * 0.838 + 41, 170)
        body = join(body, d.dot(s / 2, h + 60, size))
    return body


def ascender(d, ch, s, t):
    h, z = d.x, d.overshoot
    w = d.width(315, 352, 407, 331)
    a = (w - s) * (0.465 if d.mono else 0.412)
    if ch == "t":
        cap = h + min((d.asc - h) * 0.742, 151)
        stem = path((a, h * 0.457), (a, cap - d.cut * 1.46), (a + s, cap), (a + s, h * 0.457))
        body = join(stem, exit_stroke(d, a, s, w - a - s, h * 0.561, long=True))
    else:
        cap = d.asc + z
        r = a + s
        t = min(t, (cap - h) * 0.57)
        y = h + t * 0.113
        m = r + (w - r) * 0.581
        body = path(
            (a, y),
            (a, cap - (cap - y) * 0.31, a + (m - a) * 0.298, cap, m, cap),
            (w * 0.956, cap, w + 14, cap - t * 0.28),
            (w - min((w - r) * 0.18, d.cut * 0.36), cap - t * 1.07),
            (m + (w - m) * 0.556, cap - t, m, cap - t),
            (r + 14, cap - t, r, y + 0.482 * (cap - y - t), r, y),
        )
        if d.italic:
            body = join(
                body,
                path(
                    (a, y + 4),
                    (a, 8),
                    (a, d.desc * 0.479, a - 32, d.desc * 0.651, a - 101, d.desc + t),
                    (a - 126, d.desc + 20),
                    (a + 6, d.desc - 17, r, d.desc * 0.419, r, 37),
                    (r, y + 4),
                ),
            )
        else:
            body = join(body, d.stem(a, 0, y + 4, s, top=False))
    return join(body, path((0, h - t), (0, h), (w, h), (w - d.cut, h - t)))


def italic_v(d, w, s, t):
    h = d.x
    a = min(w * 0.42, s * 1.07)
    x = w * 0.501
    return path(
        (0, h - d.cut * 0.88),
        (a, h),
        (x + a * 0.045, h * 0.218),
        (w * 0.817, h * 0.558, w - t * 0.72, h * 0.803, w - t * 1.146, h - 4),
        (w - t * 0.182, h + 9),
        (w + t * 0.39, h * 0.644, w * 0.82, h * 0.381, x + s * 0.39, 0),
        (x - s * 0.59, 0),
    )


def lower(d, ch):
    h, z = d.x, d.overshoot
    s, t = d.s * (0.914 if d.display else 0.966), d.h * 0.938
    w = d.width(476, 421, 453, 459)
    if ch == "o":
        return cut(d.bowl(0, -z, w, h + z), d.bowl(s, t - z, w - s, h + z - t, inner=True))
    if ch == "a" and not d.italic:
        return double_a(d, d.width(430, 417, 423, 411), s, t)
    if ch == "g" and d.serif and not d.italic:
        return cursive_g(d, d.width(472, 0, 0, 491), s, t)
    if ch in "abdpqg":
        return loop(d, ch, w, s, t)
    if ch == "c":
        return open_round(d, d.width(444, 412, 427, 415), h, s, t, lower=True)
    if ch == "s":
        return curve_s(d, d.width(412, 397, 411, 374), h, s, t)
    if ch == "e":
        return e_shape(d, d.width(458, 425, 454, 438), s, t)
    if ch in "nmhu":
        w = d.width(701, 647, 510, 709) if ch == "m" else d.width(433, 419, 440, 437)
        return shoulder(d, ch, w, s, t)
    if ch in "iljıȷ":
        return dotted(d, ch, s, t)
    if ch in "ft":
        return ascender(d, ch, s, t)
    if ch == "r":
        return r_shape(d, d.width(284, 313, 332, 304), s, t)
    if ch == "k":
        w = d.width(433, 429, 442, 430)
        if d.italic:
            s = min(s, w * 0.303)
            t = min(t, h * 0.202)
            k = path(
                (s * 0.75, h * 0.66),
                (s * 1.39, h, w * 0.58, h + z, w * 0.671, h + z),
                (w * 0.922, h + z, w, h * 0.838, w, h * 0.734),
                (w, h * 0.551, w * 0.792, h * 0.443, s, h * 0.367),
                (s, h * 0.367 + t * 0.80),
                (w - s * 1.25, h * 0.532, w - s, h * 0.674, w - s, h * 0.757),
                (w - s, h - t + z, s * 1.78, h + z - t, s, h * 0.542),
            )
            leg = path(
                (w * 0.355, h * 0.462),
                (w * 0.58, h * 0.542),
                (w * 0.803, t + 31, w * 0.787, t * 0.426, w, t * 1.32),
                (w + 8, t * 0.66),
                (w * 0.729, -z - 15, w * 0.675, -z, w * 0.355, h * 0.462),
            )
            return join(d.stem(0, 0, d.asc, s), k, leg)
        return kay(d, w, h, d.asc, s, t)
    if ch in "vw":
        wide = ch == "w"
        w = d.width(693, 642, 528, 663) if wide else d.width(485, 438, 465, 478)
        if d.italic:
            if not wide:
                return italic_v(d, w, s, t)
            a = min(w * 0.192, s * 0.978)
            return path(
                (0, h - d.cut),
                (a, h),
                (w * 0.267, h * 0.282),
                (w * 0.503 - a * 0.565, h - 18),
                (w * 0.496 + a * 0.344, h),
                (w * 0.747, h * 0.279),
                (w - a, h * 0.528, w - a, h * 0.724, w - a * 1.117, h - d.cut),
                (w - 13, h + 8),
                (w + a * 0.446, h * 0.681, w * 0.874, h * 0.231, w * 0.756, 0),
                (w * 0.715 - a * 0.584, 0),
                (w * 0.482, h * 0.597),
                (w * 0.312, 0),
                (w * 0.242 - a * 0.663, 0),
            )
        return vee(d, ch, w, h, s, t)
    if ch == "x":
        return x_letter(d, d.width(469, 427, 460, 458), h, s, t)
    if ch == "y":
        w, b = d.width(486, 452, 472, 462), d.desc - z
        a = s * 1.076
        f = t * 1.17 if d.serif else s * 1.015
        x = w * 0.5 + (a - f) * 0.389
        if d.italic:
            return path(
                (0, h - d.cut),
                (a, h),
                (x, h * 0.251),
                (w * 0.69, h * 0.577, w - f, h * 0.771, w - f * 1.105, h - 7),
                (w - 14, h + z),
                (w + t * 0.58, h * 0.616, w * 0.762, h * 0.452, x + f * 0.477, 36),
                (x - f * 0.316, b * 0.653, w * 0.227, b - 15, 0, b + 4),
                (d.cut * 0.33, b + t * 1.058),
                (w * 0.242, b + t * 0.989, x - s * 0.687, -37, x - s * 0.503, 5),
            )
        p = path(
            (0, h),
            (a, h),
            (x, h * 0.204),
            (w - f, h),
            (w, h),
            (x + f * 0.276, 14),
            (x - f * 0.322, b * 0.71, w * 0.37, b, w * 0.094, b),
            (w * 0.06, b + 8),
            (w * 0.068 + t * 0.24, b + t),
            (w * 0.266, b + t, w * 0.294, b * 0.417, x - f * 0.573, 0),
        )
        if d.serif:
            p = join(p, turn(d.foot(0, a), a, h), turn(d.foot(0, f), w, h))
        return p
    if ch == "z":
        w = d.width(421, 401, 418, 407)
        a = min(s * 1.214, w * 0.441)
        p = path(
            (0, h),
            (w, h),
            (w, h - t * 0.914),
            (a, t),
            (w - d.cut * 0.78, t),
            (w, 0),
            (0, 0),
            (0, t * 0.921),
            (w - a, h - t),
            (d.cut * 0.78, h - t),
        )
        if d.serif:
            p = join(p, d.arm(w * 0.515, w, 0, t, "bottom"))
        return p
    raise KeyError(ch)
