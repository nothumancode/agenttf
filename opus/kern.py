"""Spacing pairs for Opus, written per letter and applied to every accented form."""

import unicodedata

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


def italic_pairs():
    rows = upright_pairs()
    rows += [("f", "f", -10)]
    return rows


def features(cmap, italic):
    groups = {}
    for code, name in cmap.items():
        base = unicodedata.normalize("NFD", chr(code))[0]
        groups.setdefault(base, []).append(name)
    pairs = italic_pairs() if italic else upright_pairs()
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "feature kern {"]
    for left, right, value in pairs:
        a = " ".join(n for ch in left for n in groups.get(ch, []))
        b = " ".join(n for ch in right for n in groups.get(ch, []))
        if a and b:
            lines.append(f"  enum pos [{a}] [{b}] {value};")
    lines.append("} kern;")
    return "\n".join(lines)
