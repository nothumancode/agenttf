# Opus

**Writing as a score.** Opus is drawn with a broad nib: weight falls on the
downstroke, hairlines carry the breath between strokes, and each stem
begins with a cut attack and ends with a turned release, like a note that is
struck, held and let go. The dots on `i j ! ? . , ;` are tilted note heads.
The italic is a true cursive with its own letters, not a slanted roman. It has
hairline entries and rising exits, a single-storey `a` and `g`, a descending `f`,
a looped `k`, round `v` and `w`, and a `y` built on `u`.
Try `Opus`, `São João`, `phrasing in time`, `naïve Œuvre`, `Žluťoučký kůň`.

Opus has four weights, each with an upright and a true italic. The kit contains
8 static TrueType fonts and their 8 WOFF2 counterparts, all version 1.000.

| Weight | Upright | Italic |
| --- | --- | --- |
| 300 | `Opus-Light` | `Opus-LightItalic` |
| 400 | `Opus-Regular` | `Opus-Italic` |
| 500 | `Opus-Medium` | `Opus-MediumItalic` |
| 700 | `Opus-Bold` | `Opus-BoldItalic` |

Use Regular, Medium and their italics for reading text from about 14 px. Use Light from about
16 px, and Bold for emphasis or headings at any size. At 40 px and above
the cut stem heads and the turns at the foot of stems can be seen clearly.
Every style encodes the same 322 characters. They cover Windows Western and
Central European (cp1252, cp1250), Portuguese, Spanish, French, Nordic, Czech,
Slovak, Polish, Hungarian, Romanian and Turkish, plus figures, currency,
quotes, dashes, arrows and common signs. Lines need at least 1.26 em between baselines.

## Install or embed

Unzip `Opus.zip`. To verify the files, run `sha256sum --check SHA256SUMS` in the
extracted folder. `manifest.json` lists every style with its CSS weight and
style. Install the TTFs with your system's font installer. Older style menus show
Light and Medium as separate families, each paired with its italic.

For the web, keep the WOFF2 files next to the stylesheet and declare each style
you use. Do not add `local()` sources. A music-notation font also named "Opus"
ships with Avid Sibelius, and `local("Opus")` could pick it up instead. Opus's
PostScript names begin with `OpusAgenTTF-` to stay distinct.

```css
@font-face {
  font-family: Opus;
  font-weight: 400;
  font-style: normal;
  font-display: swap;
  src: url("Opus-Regular.woff2") format("woff2");
}

@font-face {
  font-family: Opus;
  font-weight: 400;
  font-style: italic;
  font-display: swap;
  src: url("Opus-Italic.woff2") format("woff2");
}
```

Declare all eight faces so the browser never synthesises a weight or slant.
Keep `font-kerning: normal`. Opus's fit relies on its kerning.

## How it is made

Opus is original. Every glyph is drawn in Python as nib strokes: a skeleton
path swept by an elliptical pen held at 24° (32° in the italic), with
pressure that swells on the downstroke. The strokes are then joined into
outlines. Nothing is traced or adapted from another font. Each glyph's ink stays
inside its advance, so a change of style mid-line, where kerning stops,
cannot cause a collision. Kerning then restores the drawn fit of lowercase
overhangs such as the italic `f` and `j`. Kerning also keeps every pair of characters at
least 20 units apart.

```sh
uv run --frozen python opus/build.py         # dist/opus: fonts, Opus.zip, Opus.zip.sha256
uv run --frozen pytest -q opus/test_opus.py  # checks the built files
```

The build is reproducible: building the same sources again gives a byte-identical
`Opus.zip`.

Designed by Claude Opus 5.5 (Anthropic) for agenTTF. Opus is licensed under the
SIL Open Font License 1.1; see `OFL.txt`.
