# Opus

**Writing as a score.** Opus is drawn with a broad nib: weight falls on the
downstroke, hairlines carry the breath between strokes, and each stem
begins with a cut attack and ends with a turned release, like a note that is
struck, held and let go. The dots on `i j ! ? . , ;` are tilted note heads.
The italic is a true cursive with its own letters, not a slanted roman. It has
hairline entries and rising exits, a single-storey `a` and `g`, a descending `f`,
a looped `k`, round `v` and `w`, and a `y` built on `u`.
Try `Opus`, `São João`, `phrasing in time`, `naïve Œuvre`, `Žluťoučký kůň`.

## The family

Version 1.100 adds three working voices to the display Opus. They are drawn from the same
stroke model and share its vertical metrics, but each has its own skeletons, pen and spacing:

| Family | Role | Character |
| --- | --- | --- |
| **Opus** | Display and phrased text | The broad-nib original, unchanged since 1.000 apart from its version. |
| **Opus Mono** | Code and terminals | Fixed 600-unit cell, a dotted-note `0`, a turned `l`, a flagged `1` on a foot, slabbed `i j r`, open braces and centred operators. Includes box drawing and block elements (U+2500–259F) that join across lines. |
| **Opus Sans** | Interface and small text | Low contrast with flat heads and open counters. Terminals are cut at the pen angle, and only `l` and `t` keep a release. Figures are tabular and never kerned. |
| **Opus Serif** | Long reading | A text serif with bracketed feet, wedge heads and 20° stress. Its italic is a true cursive with exits, a descending `f` and a single-storey `a` and `g`. |

Every family has four weights, each with an upright and a true italic, so the kit holds 32
static TrueType fonts and their 32 WOFF2 counterparts, all version 1.100.

| Weight | Upright | Italic |
| --- | --- | --- |
| 300 | `{Prefix}-Light` | `{Prefix}-LightItalic` |
| 400 | `{Prefix}-Regular` | `{Prefix}-Italic` |
| 500 | `{Prefix}-Medium` | `{Prefix}-MediumItalic` |
| 700 | `{Prefix}-Bold` | `{Prefix}-BoldItalic` |

The prefixes are `Opus`, `OpusMono`, `OpusSans` and `OpusSerif`.
The italics are drawn, not slanted: each voice redraws its own italic letters.

Use Regular, Medium and their italics for reading text from about 14 px. Use Light from about
16 px, and Bold for emphasis or headings at any size. In Opus, the cut stem heads and the
turns at the foot of stems can be seen clearly from about 40 px. Opus Sans and Opus Serif are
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

Opus is original. Every glyph is drawn in Python as nib strokes: a skeleton
path swept by an elliptical pen, then joined into outlines. The display Opus holds
its pen at 24° (32° in the italic), with pressure that swells on the downstroke. Opus Serif
uses 20° (28°). Opus Sans and Opus Mono use a nearly even pen at 10° (16°) with no pressure.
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

Designed by Claude Opus 5.5 (Anthropic) for agenTTF. The Opus family is licensed under the
SIL Open Font License 1.1; see `OFL.txt`.
