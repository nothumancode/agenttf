"""Punctuation, delimiters, operators and signs. The operators share one baseline and thickness."""

from math import cos, pi, sin

from .pen import bar, box, cut, diagonal, drop, fit, flip, join, move, oval, path, turn
from .upper import upper

AXIS = 305


def rule(d):
    return (64, 81, 97, 114)[d.index] if d.display else 0.56 * d.h + 0.24 * d.s + 10


def repeat(shape, copies, pitch):
    return join(*(move(shape, i * pitch) for i in range(copies)))


def comma(d):
    s = d.s * 0.771 + 36
    return path(
        (s * 0.41, 0),
        (s * 0.056, -2, 0, s * 0.236, 0, s * 0.486),
        (0, s * 0.824, s * 0.33, s, s * 0.55, s),
        (s * 0.912, s, s * 1.058, s * 0.694, s * 1.058, s * 0.346),
        (s * 1.058, -33, s * 0.832, -99, s * 0.176, -149),
        (-3, -107),
        (s * 0.371, -58, s * 0.45, -19, s * 0.41, 0),
    )


def wave(w, y, t):
    return path(
        (0, y - t * 0.798),
        (0, y + t * 0.443),
        (w * 0.135, y + 1.368 * t, w * 0.287, y + 1.647 * t, w * 0.527, y + t * 0.56),
        (w * 0.745, y - 0.32 * t, w * 0.822, y - 0.45 * t, w, y + t * 0.86),
        (w, y - t * 0.481),
        (w * 0.799, y - 1.598 * t, w * 0.648, y - 1.448 * t, w * 0.469, y - t * 0.535),
        (w * 0.244, y + t * 0.474, w * 0.171, y + t * 0.323, 0, y - t * 0.798),
    )


def delimiter(d, ch):
    t = rule(d)
    a, b = AXIS + 468, AXIS - 468
    if ch in "[]":
        w = 151 + t
        p = join(box(0, b, t, a), box(0, b, w, b + t * 0.938), box(0, a - t * 0.938, w, a))
    elif ch in "()":
        w = 186 + t
        p = path(
            (w, a),
            (w * 0.558, a - 132, t, AXIS + 165, t, AXIS),
            (t, AXIS - 165, w * 0.558, b + 132, w, b),
            (w - t * 1.226, b),
            (w * 0.161, b + 149, 0, AXIS - 157, 0, AXIS),
            (0, AXIS + 157, w * 0.161, a - 149, w - t * 1.226, a),
        )
    elif ch in "⟨⟩":
        w = 208 + t
        p = path(
            (w, a),
            (t * 1.13, AXIS),
            (w, b),
            (w - t * 1.107, b),
            (0, AXIS - t * 0.377),
            (0, AXIS + t * 0.377),
            (w - t * 1.107, a),
        )
    else:
        w = 256 + t
        x = w * 0.383
        y = AXIS
        p = path(
            (w, a),
            (w, a - t * 0.926),
            (x + t * 1.267, a - t * 0.926, x + t, a - t - 26, x + t, a - 193),
            (x + t, y + 167),
            (x + t, y + 76, x + t * 0.751, y + 32, x * 0.611, y),
            (x + t * 0.751, y - 32, x + t, y - 76, x + t, y - 167),
            (x + t, b + 193),
            (x + t, b + t + 26, x + t * 1.267, b + t * 0.926, w, b + t * 0.926),
            (w, b),
            (x + 17, b, x, b + 73, x, b + 189),
            (x, y - 179),
            (x, y - t * 0.842, x - 25, y - t * 0.5, 0, y - t * 0.5),
            (0, y + t * 0.5),
            (x - 25, y + t * 0.5, x, y + t * 0.842, x, y + 179),
            (x, a - 189),
            (x, a - 73, x + 17, a, w, a),
        )
    return flip(p, w) if ch in ")]}⟩" else p


def question(d):
    s, t = d.s * 0.98, d.h * 0.954
    w, h = d.width(420, 408, 391, 411), d.cap
    s = min(s, w * 0.366)
    a = w * 0.487
    b = 200 if not d.display else 266
    l, r = a - s * 0.462, a + s * 0.361
    p = path(
        (0, h * 0.739),
        (w * 0.038, h * 0.913, w * 0.222, h + 9, w * 0.51, h + 9),
        (w * 0.819, h + 9, w, h * 0.888, w, h * 0.716),
        (w, h * 0.514, r, h * 0.51, r, b + 27),
        (r, b),
        (l, b),
        (l, b + 45),
        (l, h * 0.561, w - s, h * 0.546, w - s, h * 0.731),
        (w - s, h * 0.864, w * 0.598, h + 9 - t, w * 0.493, h + 9 - t),
        (w * 0.328, h + 9 - t, s * 1.04, h * 0.802, s * 0.92, h * 0.7),
    )
    return join(p, d.dot((l + r) * 0.5, -4, min(s * 0.869 + 41, b * 0.626)))


def ampersand(d):
    w = d.width(634, 538, 545, 641)
    s, t, h, z = min(w * 0.223, d.s), min(d.h, 123), d.cap, d.overshoot
    # The broad diagonal crosses one calligraphic stroke at the waist.
    x = w * 0.397
    y = h * 0.75
    head = path(
        (x, h + z),
        (w * 0.594, h + z, w * 0.692, h * 0.903, w * 0.692, y),
        (w * 0.692, h * 0.478, t, h * 0.457, t, h * 0.258),
        (t, h * 0.09, w * 0.243, t - z, x, t - z),
        (w * 0.663, t - z, w * 0.745, h * 0.313, w - t * 0.59, h * 0.474),
        (w + 4, h * 0.466),
        (w * 0.875, h * 0.111, w * 0.7, -z, x, -z),
        (w * 0.164, -z, 0, h * 0.106, 0, h * 0.252),
        (0, h * 0.541, w * 0.692 - t, h * 0.53, w * 0.692 - t, y),
        (w * 0.692 - t, h - t * 0.65, w * 0.48, h + z - t * 0.866, x, h + z - t * 0.866),
    )
    tail = path(
        (x, h + z),
        (w * 0.231, h + z, w * 0.082, h * 0.913, w * 0.082, y),
        (w * 0.082, h * 0.592, w * 0.212, h * 0.483, w - s * 1.19, 0),
        (w + 4, 0),
        (w * 0.466, h * 0.449, w * 0.082 + s * 0.921, h * 0.596, w * 0.082 + s * 0.921, y),
        (w * 0.082 + s * 0.921, h - t * 0.704, w * 0.352, h + z - t * 0.866, x, h + z - t * 0.866),
    )
    return join(head, tail)


def at_sign(d):
    w = d.width(832, 689, 642, 811)
    t = min(rule(d) * 0.716, w * (0.076 + d.index * 0.007))
    y, h = 295, d.cap + 4
    k = w * 0.763 - t
    n = k - w * 0.41
    ring = path(
        (w * 0.808, -30),
        (w * 0.756, -79, w * 0.616, -120, w * 0.464, -120),
        (w * 0.15, -120, 0, 58, 0, y),
        (0, 558, w * 0.207, h, w * 0.528, h),
        (w * 0.83, h, w, h - 143, w, y + 47),
        (w, 137, w * 0.91, 91, w * 0.772, 91),
        (k + 18, 91, k, 150, k, 185),
        (k, 501),
        (k + t, 501),
        (k + t, 211),
        (k + t, 166, k + t + 6, 91 + t, w * 0.791, 91 + t),
        (w * 0.9, 91 + t, w - t, 207, w - t, y + 46),
        (w - t, h - 191, w * 0.778, h - t, w * 0.528, h - t),
        (w * 0.261, h - t, t, 527, t, y),
        (t, 83, w * 0.212, -120 + t, w * 0.473, -120 + t),
        (w * 0.659, -120 + t, w * 0.748, 17, w * 0.78, 32),
    )
    bowl = cut(oval(n, 98, k + t * 0.535, 517, 0.589), drop(n + t * 1.08, 98 + t, k, 517 - t, 0.6, 0.38))
    return join(ring, bowl)


def operators(d, ch):
    w = d.choose(512, 446, 458, 503)
    y, t = AXIS, rule(d)
    line = box(0, y - t * 0.5, w, y + t * 0.5)
    vertical = box((w - t) / 2, y - w / 2, (w + t) / 2, y + w / 2)
    step = max(89, t * 0.963)
    if ch == "+":
        return join(line, vertical)
    if ch == "±":
        return join(move(line, 0, -195), join(line, vertical).transform(scaleY=0.78, translateY=162))
    if ch in "−-–—":
        width = {"−": w, "-": 400 if d.mono else 309, "–": 493, "—": 600 if d.mono else 913}[ch]
        axis = y if d.mono or ch == "−" else d.x * 0.508
        return box(0, axis - t * 0.5, width, axis + t * 0.5)
    if ch == "×":
        a = w * 0.09
        return join(bar(a, y - w * 0.405, w - a, y + w * 0.405, t), bar(a, y + w * 0.405, w - a, y - w * 0.405, t))
    if ch == "÷":
        return join(line, d.dot(w / 2, y + 101, t + 20), d.dot(w / 2, y - 116 - (t + 20) * 1.06, t + 20))
    if ch in "=≠≡≔":
        if ch == "≡":
            return join(*(move(line, 0, n * step * 1.826) for n in (-1, 0, 1)))
        p = join(move(line, 0, step), move(line, 0, -step))
        if ch == "≠":
            return join(p, diagonal(w * 0.186, w * 0.812, t * 1.12, 35, 575))
        if ch == "≔":
            return join(
                fit(p, 154, y - step - t * 0.5, w + 46, y + step + t * 0.5),
                *(d.dot(39, y + v * step - t * 0.526, t * 1.043) for v in [-1, 1]),
            )
        return p
    if ch in "<>≤≥":
        w -= 43
        a = t * 0.613
        h = 238
        p = path(
            (w, y + h),
            (w, y + h - 2 * a),
            (t * 1.462, y),
            (w, y - h + 2 * a),
            (w, y - h),
            (0, y - a * 0.786),
            (0, y + a * 0.786),
        )
        if ch in "≤≥":
            p = join(move(p, 0, 83), box(0, 16, w, 16 + t))
        return flip(p, w) if ch in ">≥" else p
    if ch in "~≈":
        p = wave(w, y, t)
        return p if ch == "~" else join(move(p, 0, -step), move(p, 0, step))
    if ch == "¬":
        return join(move(line, 0, 60), box(w - t, y - 95, w, y + 60))
    if ch == "∞":
        s = t * 0.876
        w += 100
        h = w * 0.278
        p = path(
            (0, y),
            (0, y + h * 0.68, w * 0.128, y + h, w * 0.23, y + h),
            (w * 0.456, y + h, w * 0.587, y - h + s, w * 0.782, y - h + s),
            (w - s, y - h + s, w - s, y),
            (w, y),
            (w, y - h * 0.672, w * 0.874, y - h, w * 0.774, y - h),
            (w * 0.558, y - h, w * 0.423, y + h - s, w * 0.23, y + h - s),
            (s, y + h - s, s, y),
        )
        return join(p, p.transform(scaleY=-1, translateY=2 * y))
    raise KeyError(ch)


def sign(d, ch):
    t, s, h = rule(d), d.s, d.cap
    y = AXIS
    if ch in "()[]{}⟨⟩":
        return delimiter(d, ch)
    if ch in "+-=−–—±<>≤≥×÷≈≠≡≔~¬∞":
        return operators(d, ch)
    if ch in ".,:;…·•⋅":
        size = min(s * 0.847 + 44, 185)
        dot = d.dot(0, -4, size)
        if ch == ".":
            return dot
        if ch == "…":
            return repeat(dot, 3, size * 1.754)
        if ch == ",":
            return comma(d)
        if ch in ":;":
            upper_dot = d.dot(0, d.x - size * 1.1, size)
            lower_dot = dot if ch == ":" else move(comma(d), -size * 0.47)
            return join(upper_dot, lower_dot)
        if ch == "•":
            return oval(-size, y - size, size, y + size)
        if ch == "⋅":
            return oval(-size * 0.524, y - size * 0.524, size * 0.524, y + size * 0.524)
        return move(dot, 0, d.x * 0.5 - size * 0.56)
    if ch in "?!¿¡":
        if ch in "!?":
            shift = 0
        else:
            shift = h - d.x
        p = (
            question(d)
            if ch in "?¿"
            else join(d.dot(0, -6, s * 0.8 + 40), diagonal(0, 0, s * 0.70, max(211, s * 0.735 + 128), h, s))
        )
        return turn(p, 0, h - shift) if ch in "¡¿" else p
    if ch in "'\"′″`":
        a = min(132, s * 0.743 + 23)
        p = diagonal(0, a * 0.044, a * 0.663, h - 224, h + 25, a)
        if ch in "′″":
            p = diagonal(0, a * 0.975, a * 0.638, h - 211, h + 15, a)
        if ch in '"″':
            return repeat(p, 2, a + 61)
        return p if ch != "`" else diagonal(0, -115, t * 0.933, h - 117, h + 35, t * 1.445)
    if ch in "‘’‚“”„":
        p = comma(d)
        if ch in "‘“":
            p = turn(p, 0, 0)
        a, _, r, q = p.bounds
        p = move(p, -a, 0 if ch in "‚„" else h - q + 18)
        return repeat(p, 2, r - a + 26) if ch in "“”„" else p
    if ch in "‹›«»":
        p = fit(operators(d, "<"), 0, d.x * 0.126, 161 + t * 0.617, d.x * 0.882)
        if ch in "«»":
            p = repeat(p, 2, 143 + t * 0.659)
        return p if ch in "‹«" else flip(p, 0)
    if ch in "/\\":
        p = diagonal(0, 375, t * 1.105, -121, h + 44)
        return p if ch == "/" else flip(p, 375)
    if ch in "|¦":
        p = box(0, -155, t, h + 64)
        return p if ch == "|" else cut(p, box(-1, 223, t + 1, 401))
    if ch == "_":
        return box(0, -125 - t, 600 if d.mono else 511, -125)
    if ch == "#":
        w, lo, hi = 560, 12, h - 13
        t *= 0.882
        return join(
            diagonal(90, 261, t, lo, hi),
            diagonal(302, 473, t, lo, hi),
            box(0, h * 0.354 - t * 0.5, w - 37, h * 0.354 + t * 0.5),
            box(37, h * 0.661 - t * 0.5, w, h * 0.661 + t * 0.5),
        )
    if ch == "^":
        return path(
            (0, h - 296),
            (168, h),
            (168 + t * 1.29, h),
            (336 + t * 1.29, h - 296),
            (336, h - 296),
            (168 + t * 0.645, h - 1.314 * t),
            (t * 1.29, h - 296),
        )
    if ch == "*":
        # Six spokes. The vertical pair share the weight of the plus.
        a = 199 + d.s * 0.142
        return join(
            *(
                bar(-a * cos(n), h - 207 - a * sin(n), a * cos(n), h - 207 + a * sin(n), t * 0.921)
                for n in (pi / 6, pi * 0.5, pi * 5 / 6)
            )
        )
    if ch == "@":
        return at_sign(d)
    if ch == "&":
        return ampersand(d)
    if ch in "†‡":
        p = join(box(-t * 0.53, -106, t * 0.53, h + 47), box(-194, h * 0.685, 194, h * 0.685 + t))
        return join(p, box(-194, 112, 194, 112 + t)) if ch == "‡" else p
    if ch in "%‰":
        a = min(82, t * 0.764)
        w = 305
        ring = cut(oval(0, 0, w, 343), oval(a, a, w - a, 343 - a))
        p = join(move(ring, 0, h - 331), move(ring, 381, -12), diagonal(131, 566, t, -6, h + 6))
        return join(p, move(ring, 722, -12)) if ch == "‰" else p
    if ch in "$¢£¤¥€":
        return currency(d, ch)
    raise KeyError(ch)


def currency(d, ch):
    t, h = rule(d), d.cap
    y = h * 0.5
    if ch == "$":
        p = upper(d, "S")
        c = p.bounds[2] * 0.493
        return join(p, box(c - t * 0.395, -102, c + t * 0.395, h + 93))
    if ch == "¢":
        p = upper(d, "C")
        return join(fit(p, 0, 28, 451, h - 33), diagonal(197, 290, t * 0.583, -38, h + 30))
    if ch == "£":
        s = min(152, d.s)
        w = d.width(476, 421, 444, 478)
        stem = path(
            (w, h * 0.791),
            (w * 0.914, h * 0.926, w * 0.775, h + 9, w * 0.585, h + 9),
            (w * 0.286, h + 9, w * 0.158, h * 0.891, w * 0.158, h * 0.722),
            (w * 0.158, h * 0.416),
            (w * 0.207, t + 14, 0, t),
            (0, 0),
            (w, 0),
            (w, t),
            (s * 0.871, t),
            (s + w * 0.16, t * 1.638, s + w * 0.16, h * 0.288, s + w * 0.16, h * 0.469),
            (s + w * 0.16, h * 0.65),
            (s + w * 0.16, h - t, w * 0.771, h - t, w - s * 0.643, h * 0.711),
        )
        return join(stem, box(0, y - t * 0.52, w * 0.785, y + t * 0.446))
    if ch == "¤":
        p = cut(oval(35, 110, 504, 576), oval(35 + t, 110 + t, 504 - t, 576 - t))
        cross = join(bar(8, 70, 128, 191, t), bar(528, 70, 404, 191, t))
        return join(p, cross, turn(cross, 538, 686))
    if ch == "¥":
        p = upper(d, "Y")
        a = p.bounds[2] / 2
        t = t * 0.759
        return join(p, *(box(a - 206, y, a + 206, y + t) for y in (98, 237)))
    p = upper(d, "C")
    return join(p, *(box(-61, y, p.bounds[2] * 0.611, y + t * 0.613) for y in (h * 0.363, h * 0.551)))
