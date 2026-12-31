"""Accents, composites and the remaining characters of the four Latin code pages."""

from unicodedata import normalize

from pathops import Path

from .figures import digit
from .lower import double_a, lower
from .pen import bar, box, cut, diagonal, fit, flip, join, move, oval, path, turn
from .signs import comma, rule, sign, wave
from .symbols import symbol
from .upper import upper

STANDALONE = dict(
    zip("´¨¯¸ˆˇ˘˙˚˛˜˝", "\u0301\u0308\u0304\u0327\u0302\u030c\u0306\u0307\u030a\u0328\u0303\u030b", strict=True)
)


def mark(d, code, cap):
    t = rule(d) * 0.872
    h = 140 if cap else 153
    if code in "\u0300\u0301\u030b":
        stroke = diagonal(-65, 49, t * 0.81, 0, h, t * 1.39)
        if code == "\u030b":
            return join(move(stroke, -79), move(stroke, 79))
        return stroke if code == "\u0301" else flip(stroke, 0)
    if code == "\u0304":
        return box(-149, 0, 149, t * 0.912)
    if code in "\u0302\u030c":
        w = 148 + d.s * 0.122
        p = path(
            (-w, 0),
            (-t * 0.661, h),
            (t * 0.661, h),
            (w, 0),
            (w - t * 1.319, 0),
            (0, h - t * 1.063),
            (-w + t * 1.319, 0),
        )
        return p if code == "\u0302" else turn(p, 0, h)
    if code == "\u0303":
        return wave(372, 0, t * 0.823)
    if code == "\u0306":
        p = path(
            (-162, h), (-143, -52, 143, -52, 162, h), (162 - t, h), (138 - t, t - 24, t - 138, t - 24, t - 162, h)
        )
        return p
    if code == "\u030a":
        t = t * 0.594
        return cut(oval(-98, 0, 98, 188), oval(t - 98, t, 98 - t, 188 - t))
    if code == "\u0307":
        return d.dot(0, 0, t * 0.861 + 41)
    if code == "\u0308":
        x = 76 + t * 0.29
        return join(d.dot(-x, 0, t + 26), d.dot(x, 0, t + 26))
    if code == "\u0327":
        return path(
            (0, 25),
            (-48, -81),
            (46, -74, 73, -154, -58, -148),
            (-74, -141),
            (-91, -185),
            (75, -236, 152, -61, t * 0.231, -48),
            (t * 0.909, 25),
        )
    if code == "\u0328":
        return path(
            (-11, 44),
            (-162 - t * 0.481, -111, -88, -189 - t * 0.315, 53, -159 - t * 0.312),
            (49, -124),
            (-71 + t * 0.353, -142, -59 + t * 0.318, -67, 53, 12),
            (53, 44),
        )
    if code == "\u0326":
        return fit(comma(d), -t * 0.698, -157, t * 0.794, 0)
    raise KeyError(code)


def accent(d, ch, base):
    key, code = normalize("NFD", ch)
    l, b, r, t = base.bounds
    x = (l + r) / 2
    if ch in "ĢĶķĻļŅņŖŗ":
        code = "\u0326"
    if code == "\u0338":
        return join(base, diagonal(x - 140, x + 140, rule(d), b - 74, t + 74))
    if ch == "ģ":
        hook = turn(mark(d, "\u0326", False), 0, 0)
        return join(base, move(hook, x, t + 51))
    cap = key.isupper()
    p = mark(d, code, cap)
    a, low, c, high = p.bounds
    if code == "\u0326":
        return join(base, move(p, x, b - 33))
    if code == "\u0328":
        x = x if key in "Ii" else r - min((r - l) * 0.227, d.s * 0.455)
        if key == "e":
            x = l + (r - l) * 0.647
        if key == "U":
            x = l + (r - l) * 0.68
        return join(base, move(p, x - 20, b - 10))
    if code == "\u0327":
        if key in "Tt":
            x = l + (r - l) * 0.46
        return join(base, move(p, x, b - 9))
    y = t + (42 if cap else 59)
    if key in "IJil" and not d.mono and c - a > 201:
        p = p.transform(scaleX=0.804)
    if key in "ij" and not d.mono:
        x = d.s * 0.48
    if key == "L":
        x = d.s * 0.635
    if key in "nr":
        x = l + (r - l) * 0.578
    height = min(1, (968 - y) / (high - low))
    return join(base, p.transform(scaleY=height, translateX=x - (a + c) * 0.5, translateY=y - low * height))


def joined_letters(d, ch):
    cap = ch.isupper()
    h = d.cap if cap else d.x
    z = d.overshoot
    if ch in "Œœ":
        left = upper(d, "O") if cap else lower(d, "o")
        right = upper(d, "E") if cap else lower(d, "e")
        dx = left.bounds[2] - d.s * 0.604
        if cap and d.serif:
            right = cut(right, box(-150, -1, 0, h + 1))
        return join(left, move(right, dx))
    if ch == "Æ":
        w = d.width(382, 358, 359, 398)
        t = min(d.h if d.serif else d.s, w * 0.361)
        a = path((0, 0), (w - t * 0.662, h), (w + 6, h), (w + 6, h - t * 1.12), (t * 1.126, 0))
        e = upper(d, "E")
        if d.serif:
            e = cut(e, box(-123, -4, 0, h + 11))
        return join(a, box(w * 0.224 + t * 0.422, h * 0.219, w + 8, h * 0.219 + d.h), move(e, w))
    if ch == "æ":
        s = d.s * 0.96
        w = d.width(425, 432, 422, 418)
        left = double_a(d, w, s, d.h * 0.926)
        x = w - min(s, w * 0.37)
        left = cut(left, box(x - 3, -100, w + 100, h * 0.213))
        return join(left, move(lower(d, "e"), x))
    if ch in "Øø":
        p = upper(d, "O") if cap else lower(d, "o")
        w = p.bounds[2]
        return join(p, diagonal(w * 0.079, w * 0.924, rule(d) * 1.043, -z - 38, h + z + 38))
    if ch in "ÐĐđ":
        p = upper(d, "D") if cap else lower(d, "d")
        x = d.s * 0.527 if cap else p.bounds[2] - d.s * 0.5
        y = h * 0.5 if cap else (d.asc + d.x) * 0.503
        t = rule(d) * 0.862
        w = t * 0.54 + (113 if cap else 91)
        return join(p, box(x - w, y - t * 0.5, x + w, y + t * 0.5))
    if ch in "Łł":
        p = upper(d, "L") if cap else lower(d, "l")
        x, y = d.s * 0.503, d.cap * 0.512
        return join(p, bar(x - 169, y - 83, x + 169, y + 83, rule(d)))
    if ch in "Þþ":
        p = upper(d, "P") if cap else lower(d, "p")
        if cap:
            p = move(p, y=-h * 0.17)
        return join(
            cut(p, box(-210, -210, 255, 35)) if cap else p,
            d.stem(0, 0 if cap else d.desc, d.cap if cap else d.asc, cap=cap),
        )
    if ch in "ßẞ":
        s = min(d.s, 156)
        t = d.h
        w = d.width(482, 465, 473, 506) + 51 * cap
        h = (d.cap if cap else d.asc) + z
        m, y = h * 0.525, h * 0.746
        p = path(
            (0, 0),
            (0, y),
            (0, h * 0.937, w * 0.18, h, w * 0.431, h),
            (w * 0.684, h, w * 0.87, h * 0.912, w * 0.87, y),
            (w * 0.87, h * 0.635, w * 0.809, m + 64, w * 0.641, m + 33),
            (w * 0.865, m - 4, w, h * 0.408, w, h * 0.273),
            (w, h * 0.05, w * 0.807, -z, w * 0.382, -z),
            (max(s + 51, w * 0.382), t - z),
            (w - s * 0.956, t - z, w - s * 0.956, 172, w - s * 0.956, h * 0.258),
            (w - s * 0.956, h * 0.414, w * 0.672, m - t * 0.5, max(s + 41, w * 0.378), m - t * 0.5),
            (max(s + 41, w * 0.378), m + t * 0.46),
            (w * 0.716, m + t * 0.46, w * 0.87 - s * 0.937, y - 21, w * 0.87 - s * 0.937, y),
            (w * 0.87 - s * 0.937, h - t, s, h - t, s, y),
            (s, 0),
        )
        return join(p, d.foot(0, s, right=False)) if d.serif else p
    if ch == "ð":
        p = lower(d, "o")
        w = p.bounds[2]
        return join(
            p,
            path(
                (w, h * 0.465),
                (w, h * 0.951, w * 0.741, 687, 114, 775),
                (68, 775 - rule(d)),
                (w * 0.521, 591, w - d.s, h * 0.871, w - d.s, h * 0.482),
            ),
            bar(161, 620, 384, 782, rule(d) * 0.763),
        )
    if ch in "µμ":
        return join(lower(d, "u"), box(0, d.desc, d.s * 0.897, h * 0.492))
    if ch == "ƒ":
        p = lower(d, "f")
        if d.italic:
            return move(p, 0, 4)
        s, t = d.s * (0.914 if d.display else 0.966), d.h
        a = (d.width(315, 352, 407, 331) - s) * (0.465 if d.mono else 0.412)
        return join(p, path((a, 41), (a, -96, 0, -186 + t), (-12, -191), (a + s, -204, a + s, 57)))
    if ch in "ĦħŦŧ":
        c = {"Ħ": "H", "ħ": "h", "Ŧ": "T", "ŧ": "t"}[ch]
        p = draw_base(d, c)
        w = p.bounds[2]
        y = {"Ħ": h * 0.794, "ħ": (d.x + d.asc) * 0.5, "Ŧ": h * 0.463, "ŧ": h * 0.493}[ch]
        if ch == "ħ":
            l, r = -100, d.s + 107
        elif ch == "Ħ":
            l, r = -88, w + 88
        else:
            l, r = w * 0.17, w * 0.838
        t = rule(d) * 0.425
        return join(p, box(l, y - t, r, y + t))
    if ch in "Ĳĳ":
        a = draw_base(d, "I" if cap else "i")
        b = draw_base(d, "J" if cap else "j")
        return join(a, move(b, a.bounds[2] - b.bounds[0] + 86))
    if ch == "ĸ":
        return fit(upper(d, "K"), 0, 0, d.width(415, 405, 431, 418), h)
    if ch in "Ŀŀ":
        p = draw_base(d, "L" if cap else "l")
        r = min(d.s * 0.435 + 26, 89)
        x = d.s + 141
        return join(p, oval(x - r, 332 - r, x + r, 332 + r))
    if ch == "ŉ":
        p = lower(d, "n")
        return join(p, move(sign(d, "’"), p.bounds[0] - d.s - 114, 0))
    if ch in "Ŋŋ":
        p = draw_base(d, "N" if cap else "n")
        r = p.bounds[2] - (d.s * 0.26 + 39 if d.serif and not d.italic else 0)
        w = min(d.s, (p.bounds[2] - p.bounds[0]) * 0.245)
        b = d.desc
        return join(
            p,
            path(
                (r - w, 82),
                (r, 82),
                (r, -34),
                (r, b * 0.871, r - w, b, r - w - 120, b),
                (r - w - 112, b + d.h * 0.91),
                (r - w + 3, b + d.h * 0.91, r - w, -53, r - w, 82),
            ),
        )
    if ch == "ſ":
        p = lower(d, "f")
        x = (d.width(315, 352, 407, 331) - d.s * (0.914 if d.display else 0.966)) * (0.465 if d.mono else 0.412)
        return cut(p, box(x + d.s * (0.914 if d.display else 0.966), h - d.h - 15, 550, h + 5))
    if ch == "Ƒ":
        p = upper(d, "F")
        return join(
            p, path((0, 32), (0, -64, -32, d.desc + d.h, -126, d.desc + d.h), (-127, d.desc), (d.s, d.desc, d.s, 32))
        )
    raise KeyError(ch)


def draw_base(d, ch):
    """Construct an unspaced outline without composed diacritics."""
    if ch.isspace():
        return Path()
    if "a" <= ch <= "z" or ch in "ıȷ":
        return lower(d, ch)
    if "A" <= ch <= "Z":
        return upper(d, ch)
    if "0" <= ch <= "9":
        return digit(d, ch)
    if ch in STANDALONE:
        p = mark(d, STANDALONE[ch], False)
        return move(p, 0, 0 if ch in "¸˛" else d.x + 50 - p.bounds[1])
    if ch in "ªº¹²³":
        p = lower(d, "a" if ch == "ª" else "o") if ch in "ªº" else digit(d, str("¹²³".index(ch) + 1))
        return fit(p, 0, d.cap - 343, 283, d.cap)
    if ch in "¼½¾":
        a = fit(digit(d, "3" if ch == "¾" else "1"), 0, d.cap - 314, 232, d.cap)
        b = fit(digit(d, "2" if ch == "½" else "4"), 441, 0, 675, 323)
        return join(a, b, diagonal(112, 559, rule(d) * 0.883, -4, d.cap + 4))
    if ch in "ŒœÆæØøÐĐđŁłÞþßẞðµμƒĦħŦŧĲĳĸĿŀŉŊŋſƑ":
        return joined_letters(d, ch)
    try:
        return sign(d, ch)
    except KeyError:
        return symbol(d, ch)
