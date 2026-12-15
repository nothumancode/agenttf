"""Set the pen pressures on the complete hinted 300 masters, before the screen cuts."""


PRESSURE = {
    "mono": ((4.75, 3.75), (4.5, 3.5)),
    "sans": ((4.75, 4), (4.5, 3.75)),
    "serif": ((5, 2.25), (4.5, 2)),
}


def thicken_contour(points, dx, dy):
    """Move the quadratic control polygon, retaining point numbers and short join flats."""
    edges = [p - points[i - 1] for i, p in enumerate(points)]
    normals = [1j * edge / abs(edge) if edge else 0 for edge in edges]
    offsets = []
    for a, b in zip(normals, normals[1:] + normals[:1]):
        normal = (a + b) / max(.75, 1 + (a.conjugate() * b).real)
        offsets.append(complex(normal.real * dx, normal.imag * dy))
    anchors = [i for i, edge in enumerate(edges) if abs(edge) >= 16]
    for i, j in zip(anchors, anchors[1:] + anchors[:1]):
        length = (j - i) % len(points)
        if length < 2:
            continue
        group = [(i + k) % len(points) for k in range(length)]
        delta = sum(offsets[k] for k in group) / len(group)
        if abs((points[group[-1]] - points[i]).imag) <= 3:
            for k, edge in ((i, edges[i]), (group[-1], edges[j])):
                if abs(edge.imag) > 50 and abs(edge.real) < .27 * abs(edge.imag):
                    delta = complex(offsets[k].real, delta.imag)
                    break
        for k in group:
            offsets[k] = delta
    return [p + delta for p, delta in zip(points, offsets)]


def hold_extrema(original, weighted, low, high, pressure):
    if original in (low, high):
        return original
    return weighted + pressure * (1 - 2 * (original - low) / (high - low))


def fit_light(glyph, name, kind, advance, dx, dy):
    """Hold sidebearings and overshoots on text; let narrow stems and dots grow."""
    width = glyph.xMax - glyph.xMin
    height = glyph.yMax - glyph.yMin
    scale = 1
    if name in {"registered", "trademark"} or name.startswith("uni24"):
        scale = .45
    elif 125 < height < 420 or (kind == "mono" and name in {"m", "W", "w"}):
        scale = .75
    dx, dy = dx * scale, dy * scale
    pts = glyph.coordinates
    start = 0
    for end in glyph.endPtsOfContours:
        contour = [complex(x, y) for x, y in pts[start:end + 1]]
        for i, p in enumerate(thicken_contour(contour, dx, dy), start):
            x, y = pts[i]
            xx, yy = p.real, p.imag
            if height > 250 or (height > 110 and glyph.yMin > 550):
                yy = hold_extrema(y, yy, glyph.yMin, glyph.yMax, dy)
            if width > 170:
                xx = hold_extrema(x, xx, glyph.xMin, glyph.xMax, dx)
            if name == "uni02BC":
                xx -= dx
            if name == "dotaccent":
                xx = x
            if advance and len(pts) > 4 and height > 250 and (x < 0 or x > advance):
                xx, yy = x, y
            if name in {"parenleft", "parenright"} and min(y - glyph.yMin, glyph.yMax - y) < 40:
                xx, yy = x, y
            pts[i] = round(xx), round(yy)
        start = end + 1


def draw_light(font, kind):
    pressure = PRESSURE[kind][bool(font["post"].italicAngle)]
    glyf = font["glyf"]
    fixed = {".notdef", "uni200C", "uni200D", "uniEFCC", "uniECE0", "uniFFFD"}
    fixed.update(name for cp, name in font.getBestCmap().items() if 0x2500 <= cp < 0x25A0)
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours > 0 and name not in fixed:
            fit_light(glyph, name, kind, font["hmtx"][name][0], *pressure)
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours:
            glyph.recalcBounds(glyf)
            font["hmtx"][name] = (font["hmtx"][name][0], glyph.xMin)
