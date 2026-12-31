"""Lining figures. In particular, the ink inside zero never touches its bowl."""

from .pen import box, cut, drop, join, oval, path, turn


def digit(d, ch):
    w = d.width(478, 432, 443, 457)
    s, t = d.s * 0.994, d.h * 0.967
    h, z = d.cap, d.overshoot
    if ch == "0":
        w += d.choose(18, 39, 10, 8)
        s = min(s * 0.976, w * 0.337)
        dot = min(s * 0.647 + 37, (w - 2 * s) * 0.519)
        mid = h * 0.492
        p = cut(oval(0, -z, w, h + z, 0.695), oval(s, t - z, w - s, h + z - t, 0.651))
        return join(p, drop((w - dot) / 2, mid - dot * 0.65, (w + dot) / 2, mid + dot * 0.86, 0.54, 0.94))
    if ch == "1":
        w = d.width(390, 339, 389, 345)
        a = w * 0.57 - s * 0.5
        b = a + s
        p = path(
            (0, h * 0.814 - t * 0.616), (0, h * 0.855), (a + s * 0.291, h), (b, h), (b, 0), (a, 0), (a, h - s * 0.994)
        )
        return join(p, box(4, 0, w, t * 0.915))
    if ch == "2":
        s = min(s, w * 0.373)
        t = min(t, h * 0.198)
        u = h * 0.706
        knee = t + (h - t) * 0.238
        a = (min(w * 0.95, s * 1.006), t)
        p = path(
            (0, 0),
            (0, t * 0.775),
            (w * 0.127, knee, w - s, h * 0.53, w - s, u),
            (w - s, h - t - (h - t - u) * 0.331, w * 0.629, h + z - t, w * 0.501, h + z - t),
            (w * 0.314, h + z - t, s, h - t - 49, s * 0.96, u - 17),
            (w * 0.006, u + d.cut * 0.611),
            (w * 0.041, h * 0.931, w * 0.234, h + z, w * 0.512, h + z),
            (w * 0.829, h + z, w, h * 0.898, w, u),
            (w, h * 0.475, w * 0.492, knee, *a),
            (w - d.cut * 0.624, t),
            (w, 0),
        )
        return join(p, d.arm(w * 0.611, w, 0, t, "bottom")) if d.serif else p
    if ch == "3":
        x = w * 0.435
        r = w * 0.96
        y = h * 0.518
        s = min(s, w * 0.352)
        t = min(t, h * 0.186)
        m = y + t * 0.456
        n = y - t * 0.452
        u = (m + h + z - t) * 0.5
        v = (n + t - z) * 0.5
        return path(
            (w * 0.022, h * 0.767 + d.cut * 0.50),
            (w * 0.084, h * 0.945, w * 0.282, h + z, w * 0.479, h + z),
            (w * 0.797, h + z, r, h * 0.902, r, h * 0.764),
            (r, h * 0.638, w * 0.823, y + 16, w * 0.693, y + 4),
            (w * 0.925, y - 15, w, h * 0.402, w, h * 0.269),
            (w, h * 0.101, w * 0.826, -z, w * 0.486, -z),
            (w * 0.183, -z, w * 0.03, h * 0.114, 0, h * 0.239 - d.cut * 0.384),
            (s * 0.936, h * 0.263),
            (s * 1.034, t + 13, w * 0.367, t - z, w * 0.481, t - z),
            (w * 0.687, t - z, w - s, v - (v - t + z) * 0.482, w - s, v),
            (w - s, v + (n - v) * 0.692, w * 0.671, n, x, n),
            (w * 0.276, n),
            (w * 0.276, m),
            (x, m),
            (w * 0.614, m, r - s, u - (u - m) * 0.48, r - s, u),
            (r - s, u + (u - m) * 0.723, w * 0.612, h + z - t, w * 0.479, h + z - t),
            (w * 0.293, h + z - t, s * 0.979, u + 12, s * 0.951, u - 11),
        )
    if ch == "4":
        w += 48
        s = min(s, w * 0.286)
        t = min(t, h * 0.17)
        y = h * 0.222
        x = w * 0.845 - s
        p = path(
            (w * 0.386, h),
            (w * 0.386 + t * 1.137, h),
            (t * 1.113, y + t),
            (w, y + t),
            (w, y),
            (0, y),
            (0, y + t * 0.931),
        )
        return join(
            p,
            d.stem(x, 0, min(h * 0.693, y + t + ((x - t * 1.113) / (w * 0.386)) * (h - y - t) * 0.711), s, top=False),
        )
    if ch == "5":
        x = w * 0.498
        y = h * 0.294
        s = min(s, w * 0.347)
        t = min(t, h * 0.18)
        rim = h * 0.612
        l = w * 0.098
        return path(
            (w * 0.933, h),
            (w * 0.925 - d.cut * 0.403, h - t),
            (l + t * 0.947, h - t),
            (l + t * 0.863, h * 0.559),
            (w * 0.394, rim, x, rim),
            (w * 0.835, rim, w, h * 0.47, w, y),
            (w, h * 0.093, w * 0.791, -z, w * 0.482, -z),
            (w * 0.221, -z, w * 0.05, h * 0.07, 0, h * 0.216),
            (s * 0.866, h * 0.25),
            (s * 0.989, t + 14, w * 0.321, t - z, w * 0.474, t - z),
            (w * 0.692, t - z, w - s, y - (y - t + z) * 0.652, w - s, y),
            (w - s, y + (rim - t - y) * 0.659, w * 0.662, rim - t * 0.93, w * 0.457, rim - t * 0.93),
            (w * 0.299, rim - t * 0.93, w * 0.255, h * 0.414, w * 0.216, h * 0.386),
            (w * 0.032, h * 0.421),
            (l, h),
        )
    if ch in "69":
        s = min(s, w * 0.348)
        t = min(t, h * 0.18)
        rim = h * 0.622
        y = h * 0.289
        x = w * 0.52
        p = path(
            (w * 0.974, h * 0.818),
            (w * 0.891, h * 0.962, w * 0.745, h + z, w * 0.565, h + z),
            (w * 0.194, h + z, 0, h * 0.821, 0, h * 0.453),
            (0, h * 0.134, w * 0.161, -z, x, -z),
            (w * 0.808, -z, w, h * 0.114, w, y),
            (w, h * 0.477, w * 0.836, rim, w * 0.558, rim),
            (w * 0.38, rim, s + 16, rim - 34, s * 0.97, h * 0.51),
            (s * 1.066, h * 0.746, w * 0.361, h + z - t, w * 0.567, h + z - t),
            (w * 0.674, h + z - t, w * 0.937 - s * 0.91, h * 0.823, w * 0.969 - s * 0.82, h * 0.755),
        )
        p = cut(p, drop(s * 1.035, t - z, w - s, rim - t * 0.888, 0.47, d.pressure * 0.786))
        return turn(p, w, h) if ch == "9" else p
    if ch == "7":
        t = min(t, h * 0.189)
        p = path(
            (0, h),
            (w, h),
            (w, h - t * 0.905),
            (w * 0.649, h * 0.553, w * 0.485 + s * 0.413, h * 0.229, w * 0.381 + s * 0.488, 0),
            (w * 0.37 - s * 0.576, 0),
            (w * 0.44 - s * 0.424, h * 0.328, w * 0.859 - s, h * 0.711, w - s * 1.153, h - t),
            (0, h - t),
        )
        if d.serif:
            p = join(p, box(0, h - t * 2.385, t * 0.772, h))
        return p
    if ch == "8":
        y = h * 0.52
        s = min(s, w * 0.36)
        t = min(t, h * 0.19)
        waist = min(t * 0.913, h * 0.137)
        p = join(
            oval(0, -z, w, y + waist * 0.381, 0.593), oval(w * 0.039, y - waist * 0.343, w * 0.961, h + z, 0.565)
        )
        return cut(
            p,
            drop(s, t - z, w - s, y - waist * 0.5, 0.463, d.pressure * 0.69),
            drop(s * 1.044, y + waist * 0.5, w - s * 1.044, h + z - t, 0.528, d.pressure * 0.69),
        )
    raise KeyError(ch)
