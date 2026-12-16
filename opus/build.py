"""Build the Opus family: Opus, Opus Mono, Opus Sans and Opus Serif, eight static styles each,
desktop TTF and web WOFF2, and the single Opus.zip kit."""

import hashlib
import json
import shutil
import sys
import unicodedata
import zipfile
from math import radians, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pathops
from fontTools import agl
from fontTools.misc.roundTools import otRound
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program

import common
import italic
import marks
import pen
import roman
from fit import boxed
from kern import features
from params import Params
from pen import ExtremaPen, Stroke, union
from styles import FAMILIES, STYLES

OUT = HERE.parent / "dist" / "opus"
VERSION = "1.100"
PS_FAMILY = "OpusAgenTTF"
TOP, BOTTOM = 982, -277
SPECS = {
    "Opus": dict(key="opus", role="display", ps="OpusAgenTTF", prefix="Opus", kind=None,
                 description="Opus: an original phrased text and display typeface, drawn for agenTTF."),
    "Opus Mono": dict(key="opus-mono", role="mono", ps="OpusMonoAgenTTF", prefix="OpusMono", kind="mono",
                      description="Opus Mono: the fixed-width coding voice of the original Opus family, drawn for agenTTF."),
    "Opus Sans": dict(key="opus-sans", role="sans", ps="OpusSansAgenTTF", prefix="OpusSans", kind="sans",
                      description="Opus Sans: the quiet interface voice of the original Opus family, drawn for agenTTF."),
    "Opus Serif": dict(key="opus-serif", role="serif", ps="OpusSerifAgenTTF", prefix="OpusSerif", kind="serif",
                       description="Opus Serif: the reading voice of the original Opus family, drawn for agenTTF."),
}
COPYRIGHT = "Copyright 2026 The Opus Project Authors (https://github.com/nothumancode/agenttf)"
NAMES = {
    "copyright": COPYRIGHT,
    "version": f"Version {VERSION}",
    "manufacturer": "The Opus Project Authors",
    "designer": "Claude Opus 5.5 (Anthropic), for agenTTF",
    "vendorURL": "https://github.com/nothumancode/agenttf",
    "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
    "licenseInfoURL": "https://openfontlicense.org/",
}
UPRIGHT_ONLY = set("+−=±×÷<>¬~^←↑→↓|¦_")


def ink_of(g):
    parts = [p.outline() if isinstance(p, Stroke) else p for p in g.parts]
    return pen.clean(union(parts)) if parts else pathops.Path()


def strip(y0, y1, x0=-2000, x1=4000):
    return pen._polygon([complex(x0, y0), complex(x1, y0), complex(x1, y1), complex(x0, y1)])


def ink_right(ink, y0, y1):
    part = pathops.op(ink, strip(y0, y1), pathops.PathOp.INTERSECTION)
    return part.bounds[2]


def ink_left(ink, y0, y1):
    part = pathops.op(ink, strip(y0, y1), pathops.PathOp.INTERSECTION)
    return part.bounds[0]


def lift_clear(base, mk, gap):
    """Raise a mark until it keeps at least `gap` units of white from its letter."""
    for _ in range(40):
        probe = mk.transform(1, 0, 0, 1, 0, -gap)
        if pathops.op(base, probe, pathops.PathOp.INTERSECTION).area == 0:
            return mk
        mk = mk.transform(1, 0, 0, 1, 0, 4)
    return mk


def repertoire():
    """Every character Opus encodes."""
    chars = set(map(chr, range(0x20, 0x7F)))
    chars |= set(bytes(range(0xA0, 0x100)).decode("latin-1")) - {"\xad"}
    chars |= set("ĀāĂăĆćČčĒēĚěĞğĪīİıŁłŃńŇňŌōŒœŔŕŘřŚśŞşŠšŪūŸŹźŻżŽžƒˆˇ˘˙˚˜–—‘’‚“”„†‡•…‰′″‹›€™←↑→↓−")
    chars |= set(marks.EXTRA) | set("˛˝")
    return sorted(chars)


class Face:
    """Draws, spaces and assembles one style."""

    def __init__(self, weight, italic_):
        self.P = Params(weight, italic_)
        self.italic = italic_
        self.table = {**roman.GLYPHS, **common.GLYPHS}
        if italic_:
            self.table.update(italic.GLYPHS)
        self.glyphs = {}
        self.anchors = {}

    def affine(self, on=True):
        if self.italic and on:
            pen.set_affine(italic.SCALE, self.P.tan, self.P.xh / 2)
        else:
            pen.set_affine()

    def ref_shift(self, ch, y):
        if not self.italic or ch in UPRIGHT_ONLY:
            return 0.0
        return self.P.tan * (y - self.P.xh / 2)

    def base(self, ch):
        P = self.P
        self.affine(ch not in UPRIGHT_ONLY)
        try:
            g = self.table[ch](P)
            ink = ink_of(g)
        finally:
            pen.set_affine()
        if g.width is not None:
            if g.sb == (0, 0) and g.parts:
                left, _, right, _ = ink.bounds
                shift = round((g.width - (right - left)) / 2 - left)
                ink = ink.transform(1, 0, 0, 1, shift, 0)
                self.anchors[ch] = g.width / 2
            return g.width, ink
        scale = italic.SCALE if self.italic and ch not in UPRIGHT_ONLY else 1.0
        tall = ch.isupper() or ch.isdigit()
        y = P.cap / 2 if tall else P.xh / 2
        left = g.left * scale + self.ref_shift(ch, y)
        right = g.right * scale + self.ref_shift(ch, y)
        U = P.U * (italic.SPACE if self.italic else 1.0)
        shift = round(g.sb[0] * U - left)
        advance = round(right + shift + g.sb[1] * U)
        anchor = g.anchor if g.anchor is not None else (g.left + g.right) / 2
        self.anchors[ch] = anchor * scale + shift
        return advance, ink.transform(1, 0, 0, 1, shift, 0)

    def mark(self, code, y, cap=False):
        self.affine()
        try:
            return marks.MARKS[code](self.P, y, cap)
        finally:
            pen.set_affine()

    def composite(self, ch):
        P = self.P
        base, codes = marks.decompose(ch)
        if base == "i" and any(c in marks.ABOVE for c in codes):
            base = "ı"
        adv, ink = self.glyphs[base]
        x = self.anchors[base]
        cap = base.isupper()
        parts = [ink]
        for code in codes:
            if code in (0x030C,) and base in "dlLt":
                top = {"d": P.asc, "l": P.asc, "L": P.cap, "t": P.xh + 0.21 * P.xh}[base]
                edge = ink_right(ink, top - 70, top) if base == "t" else ink_right(ink, top - 150, top - 40)
                self.affine()
                try:
                    mk = marks.apostrophe_caron(P, 0, top)
                finally:
                    pen.set_affine()
                left = ink_left(mk, top - 150, top + 40)
                mk = mk.transform(1, 0, 0, 1, round(edge + 34 + P.grow * 0.2 - left), 0)
                parts.append(lift_clear(ink, mk, 30))
                continue
            if code == 0x0327 and base in "GKLNgklnr":
                code = 0x0326
            if code in marks.ABOVE:
                if base == "g" and code == 0x0326:
                    pass
                tall = base in "bdhklł"
                top = P.cap if cap else (P.asc if tall else P.xh)
                gap = 58 if cap else (40 if tall else 0.19 * P.xh)
                mk = self.mark(code, top + gap, cap or tall)
                mk = lift_clear(ink, mk.transform(1, 0, 0, 1, round(x), 0), 34 if cap else 30)
                mk = mk.transform(1, 0, 0, 1, -round(x), 0)
            elif code == 0x0328:
                left, right = ink_left(ink, -4, 36), ink_right(ink, -4, 36)
                stroke = P.SC if cap else P.S
                attach = left + 0.62 * (right - left) if base == "E" else right - stroke * 0.5
                mk = self.mark(code, 0)
                mk = mk.transform(1, 0, 0, 1, attach - x, 0)
            elif code == 0x0326 and base == "g":
                mk = self.mark(0x0326, 0)
                mk = mk.transform(-1, 0, 0, -1, 0, P.xh + 0.19 * P.xh + 40 + 0)
            else:
                mk = self.mark(code, 0)
            parts.append(mk.transform(1, 0, 0, 1, round(x), 0))
        return adv, pen.clean(union(parts))

    def spacing_mark(self, ch):
        code = marks.SPACING[ch]
        P = self.P
        y = P.xh + 0.19 * P.xh if code in marks.ABOVE else 0
        mk = self.mark(code, y)
        left, _, right, _ = mk.bounds
        sb = P.U * 0.7
        advance = round(right - left + 2 * sb)
        return advance, mk.transform(1, 0, 0, 1, round(sb - left), 0)

    def draw(self, chars):
        bases = [c for c in chars if marks.decompose(c) is None or c in self.table]
        for ch in bases + ["ı"]:
            if ch in marks.SPACING and ch not in self.table:
                self.glyphs[ch] = self.spacing_mark(ch)
            elif ch == "\xa0":
                continue
            else:
                self.glyphs[ch] = self.base(ch)
        self.glyphs["\xa0"] = self.glyphs[" "]
        for ch in chars:
            if ch not in self.glyphs:
                self.glyphs[ch] = self.composite(ch)
        return self.glyphs


def glyph_name(code):
    return agl.UV2AGL.get(code, f"uni{code:04X}")


def to_tt(ink):
    ink = pathops.Path(ink)
    ink.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    tt = TTGlyphPen(None)
    ink.draw(ExtremaPen(Cu2QuPen(SkipDegenerate(tt), max_err=0.4)))
    return tt.glyph()


class SkipDegenerate:
    """Round to the unit grid and drop what collapses there: segments of no length and
    one-unit back-and-forth spikes."""

    def __init__(self, out):
        self.out = out
        self.start = None
        self.segs = []

    def moveTo(self, p):
        self.start = otRound(p[0]), otRound(p[1])
        self.segs = []

    def lineTo(self, p):
        self.segs.append([(otRound(p[0]), otRound(p[1]))])

    def qCurveTo(self, *pts):
        self.segs.append([(otRound(x), otRound(y)) for x, y in pts])

    def _flush(self):
        segs, start = self.segs, self.start
        changed = True
        while changed and segs:
            changed = False
            cur, kept = start, []
            for pts in segs:
                if all(q == cur for q in pts):
                    changed = True
                    continue
                if all(q == pts[-1] for q in pts[:-1]):
                    pts = [pts[-1]]
                kept.append((cur, pts))
                cur = pts[-1]
            segs = [pts for _, pts in kept]
            for i in range(1, len(kept)):
                (a, first), (b, second) = kept[i - 1], kept[i]
                small = max(abs(q[0] - a[0]) + abs(q[1] - a[1]) for q in first + second) <= 3
                if second[-1] == a and small:
                    del segs[i - 1:i + 1]
                    changed = True
                    break
        if len(segs) < 2:
            return
        self.out.moveTo(start)
        for pts in segs:
            if len(pts) == 1:
                self.out.lineTo(pts[0])
            else:
                self.out.qCurveTo(*pts)
        self.out.closePath()

    def closePath(self):
        self._flush()

    def endPath(self):
        self._flush()


def drawn_styles():
    """Each Opus style's glyphs, boxed, with how much the box widened each side."""
    chars = repertoire()
    out = {}
    for style, weight, it in STYLES:
        out[style] = boxed(Face(weight, it).draw(chars))
    return out


def drawn_voice(kind):
    """Each style of one practical voice. Mono keeps its cells and is never boxed or kerned."""
    import cells
    import siblings
    chars = repertoire()
    out = {}
    for style, weight, it in STYLES:
        glyphs = siblings.Sibling(kind, weight, it).draw(chars)
        if kind == "mono":
            glyphs.update(cells.draw(weight, it))
            out[style] = (glyphs, {ch: (0, 0) for ch in glyphs})
        else:
            out[style] = boxed(glyphs)
    return out


def vertical_metrics(all_glyphs):
    top = bottom = 0
    for glyphs, _ in all_glyphs.values():
        for _, ink in glyphs.values():
            if ink.bounds:
                top = max(top, ink.bounds[3])
                bottom = min(bottom, ink.bounds[1])
    return int(top) + 12, int(bottom) - 12


def notdef_glyph(width):
    notdef = pathops.Path()
    x0, x1 = (60, 440) if width == 500 else (110, 490)
    for rect in ((x0, 0, x1, 690), (x0 + 50, 50, x1 - 50, 640)):
        sub = pen._polygon([complex(rect[0], rect[1]), complex(rect[2], rect[1]), complex(rect[2], rect[3]),
                            complex(rect[0], rect[3])])
        notdef = pathops.op(notdef, sub, pathops.PathOp.XOR)
    return notdef


def make_font(style, weight, italic_, glyphs, grown, top, bottom, family="Opus"):
    spec = SPECS[family]
    kind = spec["kind"]
    if kind is None:
        P = Params(weight, italic_)
    else:
        from voices import Voice
        P = Voice(kind, weight, italic_)
    mono = kind == "mono"
    cmap = {ord(ch): glyph_name(ord(ch)) for ch in glyphs}
    names = [".notdef"] + [cmap[code] for code in sorted(cmap)]
    notdef_w = P.cell if mono else 500
    outlines = {".notdef": to_tt(notdef_glyph(notdef_w))}
    metrics = {".notdef": (notdef_w, 60 if not mono else 110)}
    cell_names = set()
    for ch, (advance, ink) in glyphs.items():
        name = cmap[ord(ch)]
        tt = to_tt(ink)
        tt.recalcBounds(None)
        if mono and 0x2500 <= ord(ch) < 0x25A0:
            import cells
            cells.hint(tt, P.cell, weight, rails=ord(ch) < 0x2580)
            cell_names.add(name)
        outlines[name] = tt
        metrics[name] = (advance, getattr(tt, "xMin", 0))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics(metrics)
    caret = {"caretSlopeRise": 1000, "caretSlopeRun": round(P.tan * 1000)} if italic_ else {}
    fb.setupHorizontalHeader(ascent=top, descent=bottom, lineGap=0, **caret)
    typographic = style.replace("Italic", " Italic").strip()
    bold = weight == 700
    legacy = f"{family} {style.removesuffix('Italic')}" if weight in (300, 500) else family
    ps = f"{spec['ps']}-{style}"
    fb.updateHead(fontRevision=float(VERSION), macStyle=int(bold) | (int(italic_) << 1),
                  created=3880051200, modified=3880051200)
    fb.font.recalcTimestamp = False
    fb.setupNameTable({
        **NAMES, "familyName": legacy,
        "styleName": typographic if bold else "Italic" if italic_ else "Regular",
        "typographicFamily": family, "typographicSubfamily": typographic,
        "fullName": f"{family} {typographic}", "psName": ps,
        "uniqueFontIdentifier": f"{VERSION};NTHC;{ps}",
        "description": spec["description"],
    }, mac=False)
    weight_axis = {"name": style.removesuffix("Italic") or "Regular", "value": weight}
    if weight == 400:
        weight_axis.update(flags=2, linkedValue=700)
    slant_axis = ({"name": "Italic", "value": 1} if italic_ else
                  {"name": "Roman", "value": 0, "flags": 2, "linkedValue": 1})
    buildStatTable(fb.font, [
        {"tag": "wght", "name": "Weight", "values": [weight_axis]},
        {"tag": "ital", "name": "Italic", "values": [slant_axis]},
    ], macNames=False)
    selection = 0x80 | (0x20 if bold else 0) | int(italic_)
    if not (bold or italic_):
        selection |= 0x40
    fb.setupOS2(
        version=4, usWeightClass=weight, usWidthClass=5, fsType=0, fsSelection=selection, achVendID="NTHC",
        sTypoAscender=top, sTypoDescender=bottom, sTypoLineGap=0,
        usWinAscent=top, usWinDescent=-bottom, sCapHeight=round(P.cap), sxHeight=round(P.xh),
        yStrikeoutPosition=round(P.xh * 0.5 + 10), yStrikeoutSize=50,
        ySubscriptXSize=650, ySubscriptYSize=600, ySubscriptYOffset=75,
        ySuperscriptXSize=650, ySuperscriptYSize=600, ySuperscriptYOffset=350,
        usDefaultChar=0, usBreakChar=32, usMaxContext=2 if not mono else 0,
    )
    os2 = fb.font["OS/2"]
    pan = os2.panose
    pan.bFamilyType = 2
    pan.bSerifStyle = {None: 13, "mono": 11, "sans": 11, "serif": 2}[kind]
    pan.bWeight = {300: 4, 400: 5, 500: 6, 700: 8}[weight]
    pan.bProportion, pan.bLetterForm = (9 if mono else 3), (9 if italic_ else 2)
    fb.setupPost(underlinePosition=-150, underlineThickness=50, isFixedPitch=int(mono),
                 italicAngle=-P.slant if italic_ else 0)
    fb.setupMaxp()
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromAssembly(["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]"])
    fb.font["prep"] = prep
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x000F}
    fb.font["gasp"] = gasp
    if not mono:
        rows, fixed = None, ""
        if kind is not None:
            import siblings
            rows, fixed = siblings.pairs(kind, italic_), siblings.TABULAR.get(kind, "")
        fea, _ = features(cmap, glyphs, grown, italic_, rows, fixed)
        addOpenTypeFeaturesFromString(fb.font, fea)
    os2.recalcUnicodeRanges(fb.font)
    os2.ulCodePageRange1, os2.ulCodePageRange2 = code_pages(set(glyphs)), 0
    fb.font["maxp"].maxStackElements = 1
    if cell_names:
        prep.program.fromAssembly(["PUSHW[] 511", "SCANCTRL[]", "PUSHB[] 4", "SCANTYPE[]", "PUSHB[] 4 3", "INSTCTRL[]"])
        fb.font["maxp"].maxStackElements = 2
        fb.font["maxp"].maxSizeOfInstructions = max(
            len(outlines[name].program.getBytecode()) for name in cell_names)
    return fb.font


def code_pages(chars):
    bits = 0
    for bit, cp in ((0, "cp1252"), (1, "cp1250"), (4, "cp1254"), (7, "cp1257")):
        table = set(bytes(range(0x20, 0x100)).decode(cp, errors="ignore")) - {"\x7f", "\xad"}
        table = {c for c in table if unicodedata.category(c)[0] != "C"}
        if table <= chars:
            bits |= 1 << bit
    return bits


def family_files(family):
    return [f"{SPECS[family]['prefix']}-{style}" for style, _, _ in STYLES]


def build(output=OUT, families=FAMILIES):
    shutil.rmtree(output, ignore_errors=True)
    output.mkdir(parents=True)
    files = []
    manifest = {"family": "Opus", "version": VERSION, "license": "OFL-1.1", "families": [], "styles": []}
    common = None
    for family in families:
        spec = SPECS[family]
        if spec["kind"] is None:
            drawn = drawn_styles()
            top, bottom = vertical_metrics(drawn)
        else:
            drawn = drawn_voice(spec["kind"])
            top, bottom = TOP, BOTTOM
            text = {style: ({ch: g for ch, g in glyphs.items() if ord(ch) < 0x2500}, grown)
                    for style, (glyphs, grown) in drawn.items()}
            reach = vertical_metrics(text)
            if reach[0] > TOP or reach[1] < BOTTOM:
                raise ValueError(f"{family} reaches {reach} outside {TOP}/{BOTTOM}")
        if (top, bottom) != (TOP, BOTTOM):
            raise ValueError(f"{family} vertical metrics {top}/{bottom} differ from {TOP}/{BOTTOM}")
        for style, weight, it in STYLES:
            font = make_font(style, weight, it, *drawn[style], top, bottom, family=family)
            ttf = output / f"{spec['prefix']}-{style}.ttf"
            font.save(ttf)
            web = TTFont(ttf, recalcTimestamp=False)
            web.flavor = "woff2"
            web.save(ttf.with_suffix(".woff2"))
            files.extend((ttf.name, ttf.with_suffix(".woff2").name))
            manifest["styles"].append({
                "family": family, "key": spec["key"], "style": style, "weight": weight, "italic": it,
                "css": {"font-weight": weight, "font-style": "italic" if it else "normal"},
                "postscript": f"{spec['ps']}-{style}", "ttf": ttf.name, "woff2": ttf.with_suffix(".woff2").name,
            })
        chars = set(drawn["Regular"][0])
        common = chars if common is None else common & chars
        entry = {"key": spec["key"], "family": family, "role": spec["role"], "postscript": spec["ps"],
                 "prefix": spec["prefix"], "fixed_pitch": spec["kind"] == "mono", "characters": len(chars)}
        if spec["kind"] == "mono":
            entry["advance"] = 600
        manifest["families"].append(entry)
    manifest["characters"] = len(common)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for name in ("OFL.txt", "README.md"):
        shutil.copyfile(HERE / name, output / name)
    files += ["OFL.txt", "README.md", "manifest.json"]
    sums = "".join(f"{hashlib.sha256((output / n).read_bytes()).hexdigest()}  {n}\n" for n in files)
    (output / "SHA256SUMS").write_text(sums, encoding="utf-8")
    kit = output / "Opus.zip"
    with zipfile.ZipFile(kit, "w") as z:
        for name in [*files, "SHA256SUMS"]:
            entry = zipfile.ZipInfo(name, date_time=(2026, 12, 15, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, (output / name).read_bytes(), zipfile.ZIP_DEFLATED)
    digest = hashlib.sha256(kit.read_bytes()).hexdigest()
    (output / "Opus.zip.sha256").write_text(f"{digest}  Opus.zip\n", encoding="utf-8")
    return output


if __name__ == "__main__":
    build()
    print(f"Built the Opus family ({len(FAMILIES)} families, {len(FAMILIES) * len(STYLES)} styles) in {OUT}")
