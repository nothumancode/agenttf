"""Which drawing stands for which character in an upright or an italic cut."""

import unicodedata

from .extra import EXTRA
from .figures import FIGURES
from .italic import ITALIC
from .lower import LOWER
from .marks import SPACING_GLYPHS, compose
from .punct import PUNCT
from .signs import SIGNS
from .upper import UPPER

ROMAN = {**LOWER, **UPPER, **FIGURES, **PUNCT, **EXTRA, **SIGNS, **SPACING_GLYPHS}


def table(K):
    return {**ROMAN, **ITALIC} if K.italic else ROMAN


def base_of(K, ch):
    """The character whose drawing `ch` is assembled from, or None if it is drawn whole."""
    if ch in table(K):
        return None
    parts = unicodedata.normalize("NFD", ch)
    if len(parts) < 2:
        raise KeyError(f"no drawing for {ch!r} U+{ord(ch):04X}")
    return parts[0]


def draw(K, ch):
    """A Glyph for a drawn character, or a Composite for an accented one."""
    t = table(K)
    return t[ch](K) if ch in t else compose(K, ch, t)
