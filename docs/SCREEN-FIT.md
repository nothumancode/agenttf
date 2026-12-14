# Codex 2.201 · Screen fit

Compared with the [public 2.200 ZIP](https://github.com/nothumancode/codex-fonts/releases/download/v2.2.0/Codex-Fonts.zip)
(`e211557067029cd691d7d541e9f28515b1b28d37daad0a470013c2872c0b7e0d`).
The six styles per family, repertoire, glyph advances, line metrics and
OpenType features are unchanged. This is a fit revision, not a new weight.

![Native XTerm captures at 14, 15 and 16 px, enlarged without smoothing](screen-fit.png)

## Mono

At 14 / 15 / 16 pixels per em, `H0O1` went **10 / 9 / 11** ink rows in
Regular, Italic, Medium, Medium Italic and Bold Italic. The dip also
affected other capitals, their accents and the lining figures. Upright
Bold was different: its caps were already correct, but the top of `p`
in `proxy` sat one row below `o`. Its fitted `pqy` reached **7 / 7 / 8**
rows above the baseline rather than **7 / 8 / 8**.

The masters contain a −1 pixel `DELTAC1` at 15 ppem on the cap control
value (698 units), or on the x-height (516) in Bold. In `prep` we verify
the exception and counter it with the matching +1 pixel delta. This keeps
the source program and the glyph hints intact. All six now give **10 / 10 /
11** for `H0O1` and **7 / 8 / 8** for `pqy`. Accents such as `ÉÔ` sit
one row closer but remain separate in the proof. Unhinted text needs no
such correction.

Repeated `w` and `W` could form a continuous dark patch in hostnames.
In Bold, the ends of two upright `w`s had **14 units** between them.
A first trial opened that to 118 but made the outer strokes too thin.
The final cut leaves **66**, tapering the tips without moving the feet
or the centre. Across weights 400 / 500 / 700 the outer corners move in
12 / 18 / 26 units. The cursive lowercase `w` has a different construction
and stays as drawn. `Ŵ Ẅ Ẃ Ẁ` and their lowercase counterparts follow
their bases. This eases the join; it doesn't guarantee a white pixel
between every pair on a rounded terminal grid.

## Proportional pairs

- **Sans:** `run()` could end in an oval. The opposing tips in `()` had
  −103 units of clearance in Bold Italic and −10 in Regular. The six
  styles now leave 80–81 units. Ordinary `(12 files)` is unchanged.
- **Serif:** the returning stroke of italic `f` crossed the bottom of `(`
  in `(fig. 4)` even when `fi` became a ligature. Add 120 units after `(`
  and 100 after `[` or `{` before this hook, including `fi fl ſ ß`.
  The related `j` and its accents have their own offsets because existing
  kerning differs by weight. Upright prose and the figure settings stay
  put. Widening everyday joins such as `fk` made holes in words like
  *Kafka*; that trial was rejected.

These are added GPOS `kern` pairs, not tracking, new glyphs or wider
sidebearings. In apps with kerning disabled they have no effect. With it
enabled, affected lines can wrap differently. Faint joins can persist at
small sizes, particularly `[f` in Bold Italic.

## Check the fit

Run `mise run check-public` and `mise exec -- python tools/package_public.py`.
Use `mise run check` for both editions with the local Docker patcher.
Run `python3 site/build.py` and compare the staged `Codex-typefaces.zip`
with `build/Codex-Fonts-2.201.zip`. Do not distribute the icon builds.

For the shell proof, use separate Fontconfig directories for the two
extracted `ttf/` trees. In a 72 dpi Xvfb display, run XTerm with
`-u8 -fa 'Codex Mono:style=Regular' -fs 15 -report-fonts`. Check the
selected file and pixel size, full hinting, no auto-hinter or synthetic
bold. Repeat at 11–20 px in each style on light and dark backgrounds.
Use `grep -n '^H' hosts` on these rows:

```text
# zone    host
H0O1  www.example.org   # proxy
HÉÔ7  WWW-01   # build.py  nœud
```

FreeType comparisons across all 7,182 Mono glyphs found no pixel changes
outside `W`, upright `w` and their accents at the sampled sizes other
than 15 ppem (8–22, 24, 28, 31, 32, 41, 47, 50, 64). At 15 ppem the
non-redrawn glyphs matched a separate control with just the offending
delta removed. Check `refresh()` at 14–16 px and `(fig. 4) [from] (just)`
in 18 px italic with kerning on and off. The Linux Xft, FreeType and
Chromium checks don't establish results on CoreText or DirectWrite.
