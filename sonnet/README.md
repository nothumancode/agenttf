# Sonnet · 1.000

A sonnet is measured in iambs: a light beat, then a stressed one. Sonnet is drawn the same way.
Read a letter from left to right and the first stroke is light and the next is full. It is plainest
in the two `n`s of `sonnet`, and it runs through `m`, `h`, `u`, the bowls, the rounds, the capitals
and the figures. Letters with a single stem (`i l t r f j`) take one even beat between the two,
and so do the one-sided `c`, `C` and `G`, with the stress settling at the foot.
Where a curve ends, it is cut upright, as in `S`, `e`, `s`, `2` and `5`.

The italics are drawn again as a running hand: a one-storey `a`, a looped `k`, a falling `f` and
stems that leave with a turned stroke. Sonnet and Sonnet Serif also lead into a letter with a
hairline. Capitals and figures are sloped with them.

## Four ways to set it

| Family | File prefix | Try it in |
| --- | --- | --- |
| Sonnet | `Sonnet` | Titles, pull quotes and short passages at about 20 px and up. The strongest contrast; below that its fine joins fade, so use Sonnet Sans or Sonnet Serif. |
| Sonnet Mono | `SonnetMono` | Code and terminals at 14–16 px. The contrast is eased; zero carries one dot, and `0 O o`, `1 l I` and `rn m` stay apart. |
| Sonnet Sans | `SonnetSans` | Labels and controls from 12 px. Gentle contrast, tabular figures, and a turned `l` that never reads as `I`. |
| Sonnet Serif | `SonnetSerif` | Long reading from 15 px at 1.45–1.6 line spacing. A shorter lowercase, bracketed serifs, beaks on open curves and a two-storey upright `g`. |

Each family has eight drawn cuts. Light is a screen weight: at 12–13 px prefer Regular.

| CSS weight | Upright | Italic |
| --- | --- | --- |
| 300 | Light | LightItalic |
| 400 | Regular | Italic |
| 500 | Medium | MediumItalic |
| 700 | Bold | BoldItalic |

A file name is the prefix and the cut joined by a hyphen, such as `SonnetSerif-MediumItalic.ttf`.
`Sonnet.zip` holds 32 TrueType fonts, the same 32 as WOFF2, this guide, the licence,
`manifest.json` and `SHA256SUMS`. In the extracted folder, `sha256sum --check SHA256SUMS` verifies
them. Install the TTF files. In older font menus Light and Medium appear as their own families,
each paired with its italic.

## Web use

Other, unrelated typefaces are also called Sonnet. These files carry their own PostScript names,
such as `SonnetAgenTTF-Bold`. On the web, give them a private family name and load them by URL only,
without `local()`. Declare each cut you use and keep synthetic styles off.

```css
@font-face {
  font-family: "agenTTF Sonnet";
  src: url("Sonnet-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
}
@font-face {
  font-family: "agenTTF Sonnet";
  src: url("Sonnet-Italic.woff2") format("woff2");
  font-weight: 400;
  font-style: italic;
}
h1 {
  font: 400 3rem/1.25 "agenTTF Sonnet", serif;
  font-synthesis: none;
  font-kerning: normal;
}
```

All faces share a 1000-unit em, ascent 980, descent −270 and no line gap. The 330 characters cover
the Western, Central European, Turkish and Baltic Windows code pages, Portuguese included, with
Welsh accents, Romanian comma-below letters, arrows, figures and common signs. Set precomposed
(NFC) Latin text; there is no general combining-mark system.

## Terminals

Sonnet Mono has one 600-unit cell for every glyph in all eight cuts, with no ligatures or kerning.
It adds the 160 box-drawing and block characters (U+2500–259F), hinted so that rails and blocks
meet. They were checked with FreeType from 11 to 24 px and in XTerm on Linux at 11 and 12 pt.
Use zero extra line or cell spacing. A renderer that ignores the instructions, or places cells on
fractions of a pixel, can leave seams, and some terminals draw box characters themselves.

## Source and licence

Claude Sonnet 5.6 drew the letterforms and wrote the drawing code in `sonnet/meter/`. The outlines
are original, not adapted from another font. Build with
`uv run --frozen python sonnet/build.py`, then check with
`uv run --frozen pytest -q sonnet/test_sonnet.py`.

Licensed under the SIL Open Font License, Version 1.1 (`OFL.txt`).
