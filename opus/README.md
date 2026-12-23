# Opus

**Turned, not mirrored.** The outside of every round letter holds still. The space inside
it turns, about thirty degrees to the left, so weight gathers at the upper right and the lower
left the way a phrase swells and falls away. Strokes that end there finish in a struck drop;
the others thin to a fine point or a short spur. Turn `s`, `z` or the italic `x` half way round and it
lands on itself. The dots on `i j ! ? . , ;` lie along
the same line as the weight.
The italic is a true cursive with its own letters, not a slanted roman: a single-storey `a`,
a descending `f`, an open `k` that ends like the `x`, round `v` and `w`, and one hook that enters each stem at the upper
left and leaves it, turned, at the lower right. Its outsides lean 8° while the space inside
keeps its own turn.
Try `Opus`, `São João`, `phrasing in time`, `naïve Œuvre`, `Žluťoučký kůň`.

## The family

Version 2.000 redraws all four families from the first curve. Names, files, character set,
line height and Mono's cell are the same as in 1.100, so it installs over it. Widths and kerning
have changed, so text set in Opus, Opus Sans or Opus Serif will reflow.

| Family | Role | Character |
| --- | --- | --- |
| **Opus** | Display and phrased text | The full turn, with high contrast, struck drops and flared stems. |
| **Opus Mono** | Code and terminals | Fixed 600-unit cell with even strokes and square cuts: a dotted `0`, an `l` that turns at the foot, a flagged `1` on a foot, slabbed `i j r`, open braces and centred operators. Includes box drawing and block elements (U+2500–259F) that join across lines. |
| **Opus Sans** | Interface and small text | A quiet turn at low contrast with open counters. Every end is cut square, with no drops or spurs. Figures are tabular and never kerned, and the `1` stands on a foot. |
| **Opus Serif** | Long reading | The turn at text contrast, on short bracketed feet, with drops on `a c f r s` and a two-storey `g`. The italic keeps that `g` and has a single-storey `a`. |

Every family has four weights, each with an upright and a true italic, so the kit holds 32
static TrueType fonts and their 32 WOFF2 counterparts, all version 2.000.

| Weight | Upright | Italic |
| --- | --- | --- |
| 300 | `{Prefix}-Light` | `{Prefix}-LightItalic` |
| 400 | `{Prefix}-Regular` | `{Prefix}-Italic` |
| 500 | `{Prefix}-Medium` | `{Prefix}-MediumItalic` |
| 700 | `{Prefix}-Bold` | `{Prefix}-BoldItalic` |

The prefixes are `Opus`, `OpusMono`, `OpusSans` and `OpusSerif`.
The italics are drawn, not slanted: each voice redraws its own italic letters.

Use Regular, Medium and their italics for reading text from about 14 px. Use Light from about
16 px, and Bold for emphasis or headings at any size. In Opus, the drops and
spurs can be seen clearly from about 40 px; the turned counters show at any size. Opus Sans and Opus Serif are
built for 12–18 px, and Opus Mono for 13–16 px terminals and editors.

Every family encodes the same 322 text characters. They cover Windows Western and
Central European (cp1252, cp1250), Portuguese, Spanish, French, Nordic, Czech,
Slovak, Polish, Hungarian, Romanian and Turkish, plus figures, currency,
quotes, dashes, arrows and common signs. Opus Mono adds the 160 box-drawing and block
characters. All 32 styles share one line: 982 above and 277 below the baseline with no line
gap, so lines need at least 1.26 em between baselines. Switching family or style mid-line
never moves the baseline.

## Install or embed

Unzip `Opus.zip`. To verify the files, run `sha256sum --check SHA256SUMS` in the
extracted folder. `manifest.json` lists each family with its role, and every style with its
CSS weight and style. Install the TTFs with your system's font installer. Each family installs
under its own name. Older style menus list Light and Medium as separate families, such as
`Opus Sans Light`, each paired with its italic.

For the web, keep the WOFF2 files next to the stylesheet and declare each style
you use. Do not add `local()` sources. A music-notation font also named "Opus"
ships with Avid Sibelius, and `local("Opus")` could pick it up instead. The PostScript
names begin with `OpusAgenTTF-`, `OpusMonoAgenTTF-`, `OpusSansAgenTTF-` and
`OpusSerifAgenTTF-` to stay distinct.

```css
@font-face {
  font-family: "Opus Sans";
  font-weight: 400;
  font-style: normal;
  font-display: swap;
  src: url("OpusSans-Regular.woff2") format("woff2");
}

@font-face {
  font-family: "Opus Sans";
  font-weight: 400;
  font-style: italic;
  font-display: swap;
  src: url("OpusSans-Italic.woff2") format("woff2");
}

body { font-family: "Opus Sans", sans-serif; font-synthesis: none; }
code, pre { font-family: "Opus Mono", monospace; }
```

Declare all eight faces of each family you use so the browser never synthesises a weight or
slant. Keep `font-kerning: normal` for Opus, Opus Sans and Opus Serif, whose fit relies on
their kerning. Opus Mono has no kerning and no ligatures. It sets `isFixedPitch`, so terminals
offer it as a monospaced font. Every glyph, including the space, is exactly one 600-unit
cell in every weight.

## How it is made

Opus is original. Every letter is drawn in Python as whole contours: a few nodes with
directions, joined by curves that pass through them. A round is a steady oval with a turned
oval cut from it, set so its finest part stays at a chosen thickness. One set of parts (stem, arch,
bowl, hook, drop and cut) serves all four voices, each with its own proportions, contrast and turn.
Heavier cuts grow wider so their counters stay open.
Nothing is traced or adapted from another font. Each glyph's ink stays inside its advance, so
a change of style mid-line, where kerning stops, cannot cause a collision. In Opus, Opus Sans and
Opus Serif, kerning restores the drawn fit of overhangs and keeps every pair of characters at
least 20 units apart.

Opus Mono's box-drawing and block glyphs run to the full 982/−277 line and the cell edges.
A short TrueType program rounds those edges to the pixel grid, so rails and blocks tile
without seams wherever the font's own hinting runs: FreeType with `hintfull` or
`hintmedium`, Windows, and monochrome rendering. FreeType's light auto-hinting
(`hintslight`) replaces those instructions, so at some sizes a faint seam can show between
rows. Terminals that draw box characters themselves are unaffected.

```sh
uv run --frozen python opus/build.py         # dist/opus: fonts, Opus.zip, Opus.zip.sha256
uv run --frozen pytest -q opus/test_opus.py  # checks the built files
```

The build is reproducible: building the same sources again gives a byte-identical
`Opus.zip`.

Designed by Claude Opus 5.5 and redrawn by Claude Opus 5.6 (Anthropic) for agenTTF. The Opus family is licensed under the
SIL Open Font License 1.1; see `OFL.txt`.
