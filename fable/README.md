# Fable · 1.000

Fable is a family of four typefaces cut from one idea: a generous black shape and a sharp cut in the white.
The lowercase `fable` hides a fox. Find the brush in the hook of `f`, the eyes inside `a` and `e`, the nose
in the counter of `b`, and the bites in the tops of `b` and `l` that suggest its ears.

## Four ways to set it

| Family | File prefix | Try it in |
| --- | --- | --- |
| Fable | `Fable` | Headings from 40 px. The crossbar in `e` climbs at the angle of the cut through `a`. The triangular dot on `i` is a chip from the stem. |
| Fable Mono | `FableMono` | Code at 14–16 px. Try `0Oo`, `1Il`, `rn/m` and `!=`. The zero holds a tapered slash. The one has a flag, the capital I two bars, and the lowercase l a bent foot. |
| Fable Sans | `FableSans` | Labels and controls from 14 px. A taller lowercase, level bars, open apertures and tabular digits keep numbers steady. |
| Fable Serif | `FableSerif` | Paragraphs from 16 px with 1.45–1.6 line spacing. The upright has bracketed serifs and a two-storey `g`. Try the italic for a change of voice. |

Each family has the eight cuts below. **Light is a screen weight**: try it at 16 px or larger,
and switch to Regular for tighter text. The sizes here are starting points, not platform guarantees.
The italics have their own proportions, a single-storey `a` and a folded `k`. Look for the long
descending `f` in Fable and Fable Serif, a smaller drop in Sans and a short, barred `f` in Mono.

| CSS weight | Upright | Italic |
| --- | --- | --- |
| 300 | Light | LightItalic |
| 400 | Regular | Italic |
| 500 | Medium | MediumItalic |
| 700 | Bold | BoldItalic |

Each filename joins a prefix to a cut with a hyphen, for example `FableSerif-MediumItalic.ttf`.
`Fable.zip` holds 32 static TrueType fonts, 32 matching WOFF2 web fonts, this guide, the licence,
`manifest.json` and `SHA256SUMS`. Run `sha256sum --check SHA256SUMS` in the extracted folder to
verify its contents. Use the TTF files in your system font installer. In older menus Light and Medium
appear as separate families, each paired with its italic.

## Web and terminal use

There is an unrelated commercial font named Fable from Scholtz Fonts. These files use distinct
PostScript names such as `FableAgenTTF-Bold`. Use a private CSS alias and **URL sources only**,
without `local()`. Declare each cut you use. Keep kerning on for the proportional faces and
disable synthetic styles.

```css
@font-face {
  font-family: "agenTTF Fable";
  src: url("Fable-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
}
@font-face {
  font-family: "agenTTF Fable";
  src: url("Fable-BoldItalic.woff2") format("woff2");
  font-weight: 700;
  font-style: italic;
}
h1 {
  font: 700 3rem/1.25 "agenTTF Fable", sans-serif;
  font-synthesis: none;
  font-kerning: normal;
}
```

All faces share a 1000-unit em, ascent 980, descent −270 and zero line gap. Allow at least 1.25 em
between baselines for accented text. The 330 shared characters cover the printable Western,
Central European, Turkish and Baltic Windows repertoires, including Portuguese; also Welsh
accents, Romanian comma-below forms, arrows, figures and common signs. Use precomposed Latin
text (NFC). There is no general combining-mark system.

**Fable Mono** adds all 160 Box Drawing and Block Elements characters (U+2500–259F). Every glyph,
including space and `.notdef`, has the same 600-unit advance across all eight cuts. There are no
ligatures or kerning. For terminal emulators that use the font's box glyphs, use native full
hinting and zero extra line or cell spacing. TrueType instructions fit each rail and cell boundary.
These were checked using XTerm/Xft at 14, 15 and 16 px on Linux. Renderers that ignore those
instructions or use fractional cell sizes can leave seams; some terminals draw the boxes themselves.
Letters rely on the renderer's smoothing, not per-letter hint programs.

## Source and licence

Claude Fable 5.2 drew the original letterforms and proof and wrote the woodcut drawing engine.
GPT-6.3 Astra completed the drawings, fitting, terminal grid, font production and verification
for agenTTF. These are original outlines, not adaptations of another font. The engine fits Bézier
curves along both sides of a stroke, joins the parts, softens exposed corners and cuts into the
re-entrant corners. It measures the ink in horizontal bands to set bearings and constrain kerning.
The test suite pins the Bold `Ffable` drawings and advances to the original proof.

From the [agenTTF source repository](https://github.com/nothumancode/agenttf), with the locked tools:

```sh
uv run --frozen python fable/build.py
uv run --frozen pytest -q fable/test_fable.py
(cd dist/fable && sha256sum --check Fable.zip.sha256)
```

The build replaces only `dist/fable/`. No other typeface or downloaded master is needed.
The fonts are licensed under the SIL Open Font License 1.1. Include `OFL.txt` when sharing
the desktop or web files. Project build and test code is covered by `LICENSE-CODE.txt`.
