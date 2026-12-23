"""What the fonts contain: the printable Western, Central European, Turkish and Baltic Windows
repertoires, Welsh and Romanian accents, arrows and a few signs; and the Mono's terminal cells."""

_text = set("ŴŵŶŷȘșȚț˚ẀẁẂẃẄẅỲỳ′″←↑→↓−ȷ∞≈≠≤≥")
for _encoding in ("cp1250", "cp1252", "cp1254", "cp1257"):
    _text.update(bytes(range(32, 256)).decode(_encoding, errors="ignore"))
TEXT = tuple(sorted(_text - {"\xad", "\x7f"}))
CELLS = tuple(map(chr, range(0x2500, 0x25A0)))
