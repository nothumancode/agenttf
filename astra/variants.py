"""Stroke contrast, optical widths and the cursive drawings for Astra's static cuts."""

from math import ceil, radians, tan
from unicodedata import normalize

import pathops

from draw import accents, box, join, move, path
from terminal import CELL

ANGLE = {"": 11, "Sans": 10, "Mono": 8}
PRESSURE = {
    "": {300: (-14, -4.5), 400: (0, 0), 500: (13, 6), 700: (33, 13)},
    "Sans": {300: (-10, -7), 400: (0, 0), 500: (10, 8), 700: (26, 19)},
    "Mono": {300: (-8.5, -6.5), 400: (0, 0), 500: (9, 7), 700: (23, 17)},
}


def slope(cut):
    return tan(radians(ANGLE[cut]))


def cursive(cut):
    """A closed script a, returning f, looped k, and upturned i and l exits."""
    if not cut:
        a = path("""M434 438 Q476 506 558 520 V161 Q558 48 622 76 L626 37
            Q585 -11 521 -11 Q449 -11 434 80 Q366 -12 246 -12
            C109 -12 36 90 36 235 C36 407 137 520 290 520 Q383 520 434 438 Z
            M434 268 Q434 468 319 468 Q163 468 163 239 Q163 49 281 49
            Q434 49 434 268 Z""")
        f = path("""M69 -165 Q143 -148 143 6 V459 H53 L78 508 H143 V531
            Q143 751 355 751 Q414 751 451 726 L414 626 Q389 699 344 699
            Q266 699 266 567 V508 H422 L374 459 H266 V13 Q266 -194 66 -215 Z""")
        entry = "M66 508 Q120 512 190 537"
        exit = "V139 Q190 41 302 104 L311 65 Q245 -12 169 -12 Q66 -12 66 124 Z"
        k = path("""M54 0 V716 L178 752 V332 Q285 520 423 520 Q550 520 550 418
            Q550 313 345 266 C407 243 432 34 566 78 L569 32
            Q524 -11 454 -11 Q323 -11 272 222 L178 184 V0 Z
            M190 242 Q429 307 429 408 Q429 456 385 456 Q293 456 190 242 Z""")
        return {
            "a": (665, a), "f": (468, f), "k": (600, k),
            "ı": (342, path(entry + exit)), "l": (342, path("M66 721 L190 752" + exit)),
        }
    a = path("""M419 466 L515 536 V157 Q515 69 578 91 V16 Q538 -9 493 -9
        Q429 -9 415 76 Q363 -11 247 -11 C113 -11 43 96 43 247
        C43 429 138 536 287 536 Q372 536 419 466 Z
        M419 268 Q419 459 300 459 Q140 459 140 249 Q140 68 273 68
        Q419 68 419 268 Z""")
    f = path("""M71 -139 Q149 -128 149 17 V450 H47 L74 525 H149 V553
        Q149 751 345 751 Q399 751 434 731 L406 649 Q383 673 335 673
        Q244 673 244 562 V525 H409 L365 450 H244 V7 Q244 -201 69 -216 Z""")
    k = path("""M65 0 V716 L160 751 V322 Q268 536 406 536 Q527 536 527 426
        Q527 310 333 251 C389 228 409 44 540 90 L545 16 Q501 -9 459 -9
        Q340 -9 258 205 L160 168 V0 Z
        M176 244 Q434 325 434 412 Q434 459 389 459 Q287 459 176 244 Z""")
    exit = "V157 Q170 35 283 108 L303 39 Q246 -10 181 -10 Q75 -10 75 135 Z"
    if cut == "Mono":
        return {
            "a": (CELL, a), "k": (CELL, move(k, 10)),
            "f": (CELL, path("""M87 -134 Q231 -150 231 13 V449 H76 L101 525 H231 V551
                Q231 751 439 751 Q515 751 565 726 L534 645 Q495 672 446 672
                Q325 672 325 551 V525 H541 L500 449 H325 V4 Q325 -216 87 -216 Z""")),
            "ı": (CELL, path("""M123 449 V525 H368 V174 Q368 41 525 104 L545 29
                Q477 -11 411 -11 Q274 -11 274 159 V449 Z""")),
            "l": (CELL, path("""M102 663 V740 H331 V205 Q331 27 521 121 L546 39
                Q468 -9 392 -9 Q237 -9 237 192 V663 Z""")),
        }
    return {
        "a": (612, a), "f": (475, f), "k": (580, k),
        "ı": (337, path("M75 502 L170 536" + exit)),
        "l": (337, path("M75 716 L170 751" + exit)),
    }


def bisector(a, b):
    """Outward normal at a node, limiting extra ink in sharp joins."""
    a = a / abs(a)
    b = b / abs(b)
    return 1j * (a + b) / max(.73, 1 + (a.conjugate() * b).real)


def relief(char, cut, node, dx, dy, normal):
    """Pull terminals away from the stem as the counters get tighter."""
    x, y = node.real, node.imag
    nx, ny = normal.real, normal.imag
    if dx > 0:
        if char == "A" and 70 < y < 260:
            nx = .78 if x < 275 else -.78
        if char in "EF" and 200 < x < 290 and 280 < y < 410:
            nx = .78
        if char == "e" and 170 <= x <= 255 and 220 <= y <= 300:
            nx = .73
        if char == "a" and (x, y) in ((398, 518), (377, 536), (411, 536)):
            nx = -.87
        if char == "ð" and x < 260 and 480 < y < 550:
            ny += 2.3
        if char == "ß" and 225 < x < 280 and y < 125:
            nx = .54
        if not cut:
            if char in "BHPR" and 259 <= x <= 261:
                nx = .64
            if char in "Kk" and (x, y) in ((245, 338), (210, 254)):
                nx = .89
    if not cut and dx < 0:
        if (char == "A" and x < 350) or (char in "VvYy" and x >= 350) or char in "MNWXwx":
            nx *= .56
    if cut != "Sans" and char in "OoQ":
        width = CELL if cut or char == "o" else 826
        height = (525 if cut else 508) if char == "o" else 700
        sign = 1 if y > height / 2 else -1
        if abs(y - height / 2) > height * .31 and abs(x - width / 2) < 148:
            nx = -sign * .38
            ny = -sign if abs(y - height / 2) < height * .49 else sign * .7
    return complex(dx * nx, dy * ny)


def weight_contour(contour, pen, dx, dy, char, cut):
    segments = list(contour)
    start = complex(*segments[0][1][0])
    curves = [[complex(*p) for p in points] for _, points in segments[1:-1]]
    if curves[-1][-1] != start:
        curves.append([start])
    nodes = [c[-1] for c in curves]
    offsets = []
    for i, node in enumerate(nodes):
        prev = curves[i][-2] if len(curves[i]) > 1 else nodes[i - 1]
        following = curves[(i + 1) % len(curves)][0]
        normal = bisector(node - prev, following - node)
        offsets.append(relief(char, cut, node, dx, dy, normal))

    def xy(p):
        return (p.real, p.imag)

    pen.moveTo(xy(start + offsets[-1]))
    for i, curve in enumerate(curves):
        p, q = nodes[i - 1], nodes[i]
        a, b = offsets[i - 1], offsets[i]
        if len(curve) == 1:
            pen.lineTo(xy(q + b))
        elif len(curve) == 2:
            control = curve[0]
            u, v = control - p, control - q
            cross = (u.conjugate() * v).imag
            if abs(cross) < .001:
                shift = (a + b) / 2
            else:
                shift = a + u * ((b - a).conjugate() * v).imag / cross
                if abs(shift) > 2 * max(abs(dx), abs(dy)):
                    shift = (a + b) / 2
            pen.qCurveTo(xy(control + shift), xy(q + b))
        else:
            u, v = curve[0] - p, curve[1] - q
            length = abs(b - a) * (.38 if dx >= 0 else -.38)
            if not contour.clockwise:
                length = -length
            pen.curveTo(xy(curve[0] + a + u / abs(u) * length),
                        xy(curve[1] + b + v / abs(v) * length), xy(q + b))
    pen.closePath()


def contrast(char, ink, dx, dy, cut):
    """Hold baselines and overshoots; protect small counters and floating bars."""
    if char in "@æœ‰%©®™¼½¾¹²³ð":
        dx, dy = dx * .43, dy * .49
    if char in "mMWw#&$":
        dx, dy = dx * .76, dy * .81
    if char in "’‘‚„“”'\"«»′″":
        dx, dy = dx * .43, dy * .57
    ink.simplify(clockwise=True)
    weighted = pathops.Path()
    pen = weighted.getPen()
    for part in ink.contours:
        small = part.bounds[3] - part.bounds[1] < 216
        if char == "0" and small and dx < 0:
            weighted.addPath(part)
            continue
        if char == "®" and part.bounds[0] > 150:
            part = move(part, 310 * .09, 350 * .09, .91, .91)
        px, py = (dx * .43, dy * .66) if small and char not in "AEF" else (dx, dy)
        weight_contour(part, pen, px, py, char, cut)
    _, low, _, high = ink.bounds
    _, bottom, _, top = weighted.bounds
    if high - low > 360:
        scale = (high - low) / (top - bottom)
        weighted = move(weighted, y=low - bottom * scale, sy=scale)
    return weighted


def drawn(char, glyphs, cut, weight, italic):
    """Assemble intersecting strokes after weighting the component outlines."""
    dx, dy = PRESSURE[cut][weight]

    def component(base):
        ink = glyphs[base][1]
        pressure = dx + 3 if italic and cut != "Mono" and base in "OoQØø0" else dx
        return contrast(base, ink, pressure, dy, cut) if pressure else ink

    if char in "Øø" and cut != "Sans":
        if cut:
            slash = "M62 -34 L479 734 H556 L139 -34 Z" if char == "Ø" else "M51 -38 L498 563 H569 L122 -38 Z"
        else:
            slash = "M85 -40 L668 745 H746 L163 -40 Z" if char == "Ø" else "M45 -43 L515 556 H580 L110 -43 Z"
        bar = contrast("/", path(slash), dx * .42, dy * .42, cut)
        return join(component("O" if char == "Ø" else "o"), bar)
    if char == "€" and cut == "Mono":
        return join(move(component("C"), 48, sx=.92),
                    box(31, 390 - dy * .52, 418, 454 + dy * .52),
                    box(31, 250 - dy * .52, 381, 314 + dy * .52))
    if char == "m" and cut == "Mono" and weight == 700:
        return path("""M29 0 V525 H125 L140 452 Q175 536 239 536
            Q323 536 350 444 Q391 536 462 536 Q591 536 591 351
            V0 H475 V337 Q475 440 433 440 Q363 440 363 289 V0
            H257 V337 Q257 440 215 440 Q145 440 145 289 V0 Z""")
    if char in "ªº":
        base = "a" if char == "ª" else "o"
        center = glyphs[char][0] / 2
        scale = min(.56, 345 / glyphs[base][0])
        letter = move(component(base), center - glyphs[base][0] * scale / 2, 406, scale, .56)
        return join(letter, box(center - 148, 293 - dy * .45, center + 148, 348 + dy * .45))
    return component(char)


def fit(char, cut, width, ink, weight, italic):
    """Optical sidebearings and slant around the apparent middle of a line."""
    mono = cut == "Mono"
    dx, dy = PRESSURE[cut][weight]
    if char == "_":
        return width, box(0, -153, width, (-89 if cut else -100) + dy * 1.65)
    if italic:
        shear = slope(cut) if char not in "←→↑↓−+±=÷×¬" else 0
        scale = 1 if mono else .957
        ink = ink.transform(scale, 0, shear, 1, -shear * 300, 0)
        width = round(width * scale)
    left, bottom, right, _ = ink.bounds
    if mono:
        margin = 47 if bottom < -30 else 24
        if char == "O":
            margin = 26
        scale = min(1, (CELL - 2 * margin) / (right - left))
        shift = max(margin - left * scale, min((1 - scale) * CELL / 2, CELL - margin - right * scale))
        return CELL, move(ink, x=shift, sx=scale)
    space = round(dx * .69)
    limit = (24 if cut else 14) * (2 if bottom < -30 else 1)
    offset = max(space, ceil(limit - left))
    if italic and char in "fjgy":
        limit = 24 if cut else 14
    if not cut and char in "([{":
        limit = 54
    if not cut and italic and char == "9":
        limit = 24
    width = max(width + space, ceil(right + limit)) + offset
    return width, move(ink, offset)


def vary(glyphs, cut, weight, italic):
    if italic:
        glyphs.update(cursive(cut))
        width, stem = glyphs["ı"]
        dot = max(glyphs["i"][1].contours, key=lambda part: part.bounds[1])
        glyphs["i"] = width, join(stem, dot)
    result = {}
    for char, (width, ink) in glyphs.items():
        if char.isspace() or ord(char) >= 0x2500:
            result[char] = width, ink
        elif len(normalize("NFD", char)) == 1:
            ink = drawn(char, glyphs, cut, weight, italic)
            result[char] = fit(char, cut, width, ink, weight, italic)

    def position(base, width, mark, center, y):
        dx, dy = PRESSURE[cut][weight]
        if dx:
            mark = contrast("mark", mark, dx * .38, dy * .46, cut)
        shear = slope(cut) * .65 if italic else 0
        if base and italic:
            center += shear * (y - 300)
        left, _, right, _ = mark.bounds
        limit = 24 if cut else 14
        size = min(1, (width - limit * 2) / (right - left + 165 * shear))
        mark = mark.transform(size, 0, shear * size, 1, 0, y)
        left, _, right, _ = mark.bounds
        return move(mark, max(limit - left, min(center, width - limit - right)))

    accents(result, cell=CELL if cut == "Mono" else None, position=position)
    return result
