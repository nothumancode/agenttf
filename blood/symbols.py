"""Arrows and signs for diagnostics, mathematics, shortcuts and technical text."""

from math import cos, pi, sin

from .lower import lower
from .pen import bar, box, cut, diagonal, fit, flip, join, move, oval, path, turn
from .signs import AXIS, operators, rule
from .upper import upper


def arrow(d, ch):
    t = rule(d) * 0.802
    a = 312 if not d.mono else 264
    y = AXIS
    dual = ch in "⇐⇒⇔"
    height = 205 if dual else 189
    f = t * 1.388
    end = path(
        (a - height, height - t * 0.584),
        (a - height + t * 0.587, height),
        (a, t * 0.436),
        (a, -t * 0.436),
        (a - height + t * 0.587, -height),
        (a - height, -height + t * 0.584),
        (a - f, 0),
    )
    if dual:
        end = path(
            (a - height, height + 32),
            (a, t * 0.434),
            (a, -t * 0.434),
            (a - height, -height - 32),
            (a - height, -height + f - 26),
            (a - f * 0.68, 0),
            (a - height, height - f + 26),
        )
        shafts = join(box(-a, t * 0.39, a - 1.065 * t, t * 1.212), box(-a, -t * 1.212, a - 1.065 * t, -t * 0.39))
    else:
        shafts = box(-a, -t * 0.5, a - t, t * 0.5)
    if ch in "↔↕⇔":
        half = join(cut(shafts, box(-a - 10, -260, -1, 260)), end)
        p = join(half, flip(half, 0))
    else:
        p = join(end, shafts)
    if ch in "↩↵":
        stem = box(-a, -t * 0.5, -a + t, 306)
        if ch == "↩":
            stem = cut(oval(-a, -t * 0.5, 34, 308), oval(-a + t, t * 0.5, 34 - t, 308 - t))
            stem = cut(stem, box(-118, -99, 75, 350))
            stem = join(stem, box(-118, 308 - t, 21, 308))
            p = cut(p, box(-a - 1, -222, -118, 211))
        return move(flip(join(p, stem), 0), 0, y - 65)
    if ch == "↦":
        p = join(p, box(-a, -176, -a + t, 176))
    if ch == "⇥":
        p = join(p, box(a + 39, -207, a + 39 + t, 207))
    if ch == "⇧":
        return cut(
            path((-132, 28), (-132, 312), (-314, 312), (0, 664), (314, 312), (132, 312), (132, 28)),
            path(
                (t - 132, 28 + t),
                (t - 132, 312 + t),
                (2.2 * t - 314, 312 + t),
                (0, 664 - t * 1.52),
                (314 - 2.2 * t, 312 + t),
                (132 - t, 312 + t),
                (132 - t, 28 + t),
            ),
        )
    if ch in "←⇐":
        p = flip(p, 0)
    angle = {"↗": 1, "↑": 2, "↕": 2, "↖": 3, "↙": 5, "↓": 6, "↘": 7}.get(ch, 0) * pi / 4
    c, s = cos(angle), sin(angle)
    return p.transform(c, s, -s, c, 0, y)


def command(t):
    s = t * 0.863
    knot = box(-148, -148, 148, 148)
    p = cut(knot, box(-148 + s, -148 + s, 148 - s, 148 - s))
    for i in range(4):
        ring = cut(oval(148 - s, 148 - s, 310, 310, 0.689), oval(148, 148, 310 - s, 310 - s, 0.633))
        p = join(
            p,
            ring,
            box(148 - s, 0, 209, 148).transform(scaleY=s / 148, translateY=148 - s),
            box(148 - s, 148 - s, 148, 211),
        )
        p = p.transform(0, 1, -1, 0)
    return move(p, y=338)


def symbol(d, ch):
    if 0x2190 <= ord(ch) <= 0x21FF:
        return arrow(d, ch)
    t, s, h = rule(d), d.s, d.cap
    y = AXIS
    if ch in "●○⊕⊗∅":
        p = oval(-275, y - 275, 275, y + 275)
        if ch == "●":
            return fit(p, -192 - t * 0.625, y - 192 - t * 0.625, 192 + t * 0.625, y + 192 + t * 0.625)
        t *= 0.828
        p = cut(p, oval(-275 + t, y - 275 + t, 275 - t, y + 275 - t))
        if ch == "∅":
            return join(p, bar(-246, 58, 246, 551, t))
        if ch in "⊕⊗":
            q = operators(d, "+" if ch == "⊕" else "×")
            w = 275 - t - 34 if ch == "⊕" else (275 - t - 36) * 0.707
            return join(p, fit(q, -w, y - w, w, y + w))
        return p
    if ch in "■□":
        p = box(-229, 79, 229, 537)
        if ch == "■":
            return box(-172 - t * 0.692, 136 - t * 0.692, 172 + t * 0.692, 480 + t * 0.692)
        return cut(p, box(-229 + t, 79 + t, 229 - t, 537 - t))
    if ch in "◆◇":
        return symbol(d, "■" if ch == "◆" else "□").transform(0.638, 0.638, -0.638, 0.638, 196, 114)
    if ch in "▲▼":
        p = path((0, 488 + t * 0.79), (191 + t * 0.65, 125 - t * 0.52), (-191 - t * 0.65, 125 - t * 0.52))
        return p if ch == "▲" else turn(p, 0, 636)
    if ch == "✓":
        return path(
            (0, 333),
            (t * 0.67, 333 + t * 0.592),
            (210, 159 + t * 0.44),
            (526, 624),
            (526 + t * 0.69, 624 - t * 0.497),
            (222, 66),
            (182, 66),
        )
    if ch == "✗":
        return join(bar(2, 583, 408, 31, t * 1.346), bar(408, 583, 2, 31, t * 1.346))
    if ch == "⌘":
        return command(t)
    if ch in "∧∨":
        p = path((0, 37), (219, 593), (219 + t, 593), (438 + t, 37), (429, 37), (219 + t * 0.497, 462), (t + 9, 37))
        return p if ch == "∧" else turn(p, 438 + t, 630)
    if ch in "∩∪":
        p = fit(upper(d, "U"), 0, 20, 481, 601)
        return p if ch == "∪" else turn(p, 481, 621)
    if ch in "∈∉":
        ring = cut(oval(0, 29, 577, 583), oval(t, 29 + t, 577 - t, 583 - t))
        p = cut(ring, box(284, 0, 601, 628))
        p = join(
            p, *(box(281 if k else 10, y + k - t / 2, 502, y + k + t / 2) for k in (-276 + t / 2, 0, 278 - t / 2))
        )
        if ch == "∉":
            p = join(p, diagonal(137, 406, t, -37, 667))
        return p
    if ch == "∏":
        return join(box(0, h - t, 588, h), box(58, -68, 58 + s, h), box(530 - s, -68, 530, h))
    if ch == "∑":
        return path(
            (0, h),
            (511, h),
            (511, h - t),
            (s * 1.22, h - t),
            (339, 320),
            (s * 1.275, 1),
            (525, 1),
            (525, 1 - t),
            (0, 1 - t),
            (0, -6),
            (339 - t * 1.28, 316),
            (0, h - t * 0.932),
        )
    if ch == "√":
        return path(
            (0, 263),
            (t + 34, 311),
            (241, 122),
            (453, 779),
            (453 + t * 1.034, 779),
            (288, 0),
            (192, 0),
            (66, 197),
            (0, 173),
        )
    if ch == "∫":
        return path(
            (409, 769),
            (187, 822, 155, 718, 131, 270),
            (121, 17, 93, -85, 0, -72),
            (-5, -132),
            (180, -171, 196, -103, 131 + t, 288),
            (247 + t, 713, 247 + t, 711, 403, 709),
        )
    if ch in "©®":
        p = cut(oval(0, -9, h + 22, h + 9), oval(t * 0.72, t * 0.72 - 9, h + 22 - t * 0.72, h + 9 - t * 0.72))
        q = upper(d, "C" if ch == "©" else "R")
        return join(p, fit(q, h * 0.287, h * 0.211, h * 0.77, h * 0.801))
    if ch == "™":
        return join(fit(upper(d, "T"), 0, h * 0.527, 328, h), fit(upper(d, "M"), 364, h * 0.527, 756, h))
    if ch == "°":
        t = min(95, t * 0.883)
        return cut(oval(0, h - 261, 278, h + 17), oval(t, h - 261 + t, 278 - t, h + 17 - t))
    if ch == "¶":
        return join(
            oval(0, 251, 208 + t, h),
            box(164, -86, 164 + t, h),
            box(154, h - t, 393 + t, h),
            box(393, -86, 393 + t, h),
        )
    if ch == "§":
        arc = fit(upper(d, "S"), 0, 143, 444, h + 32)
        lower_arc = turn(arc, 444, h - 94)
        return join(arc, lower_arc)
    if ch == "Λ":
        return turn(upper(d, "V"), 0, h)
    if ch == "Μ":
        return upper(d, "M")
    if ch == "Π":
        w = d.width(561, 481, 466, 546)
        return join(d.stem(0, 0, h, cap=True), box(0, h - d.h, w, h), d.stem(w - s, 0, h, cap=True))
    if ch == "δ":
        p = lower(d, "o")
        w = p.bounds[2]
        return join(
            p,
            path(
                (w, d.x * 0.494),
                (w, d.x * 1.071, s * 1.43, d.x + 56, s * 1.43, d.asc - t),
                (w * 0.86, d.asc - t),
                (w * 0.897, d.asc),
                (w * 0.182, d.asc),
                (w * 0.011, d.x + 25, w - s, d.x, w - s, d.x * 0.465),
            ),
        )
    if ch == "ω":
        w = d.width(595, 584, 511, 581)
        t = min(s * 0.927, w * 0.189)
        a = w * 0.312
        b = d.h * 0.935
        p = path(
            (w * 0.158, d.x),
            (0, d.x * 0.743, 0, d.x * 0.523),
            (0, d.x * 0.192, a * 0.242, -9, a, -9),
            (a * 1.72, -9, w * 0.5 + t * 0.5, d.x * 0.274),
            (w * 0.5 + t * 0.5, d.x * 0.576),
            (w * 0.5 - t * 0.5, d.x * 0.576),
            (w * 0.5 - t * 0.5, d.x * 0.31),
            (w * 0.5 - t * 0.5, b + 15, a, b - 9),
            (t, b - 9, t, d.x * 0.489),
            (t, d.x * 0.76, w * 0.159 + t * 0.894, d.x),
        )
        return join(p, flip(p, w))
    if ch == "Δ":
        return cut(
            path((0, 0), (243, h), (243 + t, h), (486 + t, 0)),
            path((t * 1.39, t), (243 + t / 2, h - 2 * t), (486 - t * 0.39, t)),
        )
    if ch == "Ω":
        w = 605
        p = fit(upper(d, "O"), 0, 0, w, h + 11)
        p = cut(p, box(w * 0.308, -2, w * 0.692, t + 62))
        return join(p, box(0, 0, w * 0.308, t), box(w * 0.692, 0, w, t))
    if ch == "π":
        return join(
            box(0, d.x - t, 530, d.x), diagonal(79 + t / 2, 119 + t / 2, t, 0, d.x), box(443 - s, 0, 443, d.x)
        )
    if ch == "λ":
        return join(diagonal(486 - s * 0.5, 111, s * 1.03, 0, h + 6), diagonal(s * 0.5, 258, t * 1.21, 0, d.x))
    raise KeyError(ch)
