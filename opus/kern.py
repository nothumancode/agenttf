"""Spacing pairs for Opus, written per letter and applied to every accented form."""

import unicodedata
from math import ceil

from fit import Fitter, given_back

ROUNDS = "CGOQØŒ"
LOW = "acdegoqæøœ"


def upright_pairs():
    return [
        ("A", "VW", -60), ("A", "Y", -70), ("A", "T", -62), ("VW", "A", -60), ("Y", "A", -72), ("T", "A", -60),
        ("A", ROUNDS, -18), ("A", "U", -12), ("A", "vwy", -34), ("A", "’”'\"", -60), ("‘“'\"", "A", -56),
        ("L", "T", -70), ("L", "VW", -58), ("L", "Y", -72), ("L", "’”'\"", -70), ("L", "vwy", -30),
        ("L", ROUNDS, -18), ("Ł", "TVWY", -50),
        ("DOØQ", "AÆ", -20), ("DOØQ", "TVWX", -18), ("DOØQ", "Y", -26),
        ("KX", ROUNDS, -24), ("K", "vwy", -20), ("KX", LOW, -12),
        ("P", "AÆ", -50), ("P", ".,…", -80), ("F", "AÆ", -40), ("F", ".,…", -60),
        ("T", ROUNDS, -18), ("V", ROUNDS, -14), ("W", ROUNDS, -10), ("Y", ROUNDS, -24),
        ("TVWY", ".,…", -70), ("TY", "-–—", -40), ("VW", "-–—", -26),
        ("T", LOW + "s", -64), ("T", "mnpruvwxyz", -50), ("V", LOW + "s", -40), ("W", LOW + "s", -30),
        ("Y", LOW + "s", -60), ("VW", "mnpru", -24), ("Y", "mnpru", -40), ("F", LOW, -24),
        ("R", "TVWY", -18), ("R", ROUNDS, -6),
        ("r", ".,…", -48), ("vwy", ".,…", -40), ("vwy", LOW, -8), ("f", ".,…", -26),
        ("f", "’”'\")]}?!", 60), ("f", "f", -6),
        ("’", "s", -24), ("’", LOW, -30), ("‘“", ROUNDS, -10),
        ("1", "1", 20), ("7", "4", -30), ("7", ".,", -60), ("4", "7", -14),
        ("(", "jJ", 40), ("[", "j", 30),
    ]


# characters each voice never kerns
TABULAR = {"sans": "0123456789"}


def pairs(kind, italic):
    """The drawn pairs, scaled to each voice's fit."""
    f = {"opus": 1.0, "serif": .95, "sans": .8}[kind]
    return [(a, b, round(v * f)) for a, b, v in upright_pairs() + ([("f", "f", -10)] if italic else [])]


def designed(chars, rows):
    """The drawn pairs, applied to every accented form of their letters."""
    groups = {}
    for ch in chars:
        groups.setdefault(unicodedata.normalize("NFD", ch)[0], []).append(ch)
    out = {}
    for left, right, value in rows:
        for a in (c for base in left for c in groups.get(base, [])):
            for b in (c for base in right for c in groups.get(base, [])):
                out[a, b] = value
    return out


def features(cmap, glyphs, grown, rows, fixed=""):
    """kern: give back what the box took (two class lookups), then the drawn pairs with every
    pair held at least fit.CLEARANCE units apart (one glyph-pair lookup). Characters in fixed
    (tabular figures) are never kerned, on either side."""
    fitter = Fitter(glyphs)
    name = {chr(code): glyph for code, glyph in cmap.items()}
    grown = {ch: sides for ch, sides in given_back(grown).items() if ch not in fixed}
    drawn = designed(glyphs, rows)
    inked = [ch for ch in glyphs if ch in fitter.left and ch not in fixed]
    pairs = {}
    for a in inked:
        for b in inked:
            given = drawn.get((a, b), 0)
            total = given - grown[a][1] - grown[b][0]
            if total < fitter.bound(a, b):
                need = fitter.floor(a, b)
                if need > total:
                    given += ceil(need - total)
            if given:
                pairs[a, b] = given
    # a tail that hangs back under a word space gives half of it back
    for ch, (left, _) in grown.items():
        if left:
            for space in " \xa0":
                pairs[space, ch] = round(left * .5)
    everything = " ".join(name[ch] for ch in sorted(glyphs) if ch not in fixed)
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", f"@ALL = [{everything}];"]
    for side, index in (("right", 1), ("left", 0)):
        by = {}
        for ch, sides in sorted(grown.items()):
            if sides[index]:
                by.setdefault(sides[index], []).append(name[ch])
        lines.append(f"lookup fit_{side} {{")
        for value, names in sorted(by.items()):
            cls = "[" + " ".join(names) + "]"
            lines.append(f"  pos {cls} @ALL {-value};" if side == "right" else f"  pos @ALL {cls} {-value};")
        lines.append(f"}} fit_{side};")
    lines.append("lookup fit_pairs {")
    for (a, b), value in sorted(pairs.items()):
        lines.append(f"  pos {name[a]} {name[b]} {value};")
    lines.append("} fit_pairs;")
    lines.append("feature kern { lookup fit_right; lookup fit_left; lookup fit_pairs; } kern;")
    return "\n".join(lines), pairs
