"""Printable Western, Central European, Turkish and Baltic characters, plus signs and Welsh."""

CODE_PAGES = ("cp1252", "cp1250", "cp1254", "cp1257")
TEXT = sorted(
    set("ŴŵŶŷȘșȚț˚ẀẁẂẃẄẅỲỳ′″←↑→↓−ȷ∞≈≠≤≥").union(
        *(bytes(range(32, 256)).decode(codec, "ignore") for codec in CODE_PAGES)
    )
    - {"\x7f", "\xad"}
)
CELLS = tuple(map(chr, range(0x2500, 0x25A0)))
