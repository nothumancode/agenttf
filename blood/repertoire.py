"""Precomposed Latin and common signs for source code, diagnostics and command lines."""

_text = set("ŴŵŶŷȘșȚț˚ẀẁẂẃẄẅỲỳ′″−ȷ∞≈≠≤≥")
_text.update("←↑→↓↔↕↖↗↘↙↩↵⇐⇒⇔⇧⇥↦∅∑∏∫√∧∨∩∪∈∉⊕⊗≡≔⋅⟨⟩⌘✓✗●○■□▲▼◆◇λπΔΩẞ")
_text.update(map(chr, range(0x0100, 0x0180)))  # Latin Extended-A
_text.update("ƑΛΠδωΜμ")
for codepage in ("cp1250", "cp1252", "cp1254", "cp1257"):
    _text.update(bytes(range(32, 256)).decode(codepage, errors="ignore"))
TEXT = tuple(sorted(_text - {"\xad", "\x7f"}))
CELLS = tuple(map(chr, range(0x2500, 0x25A0)))
