# Blood 1.101

A family of four original typefaces for agenTTF, inspired by the
[Blood programming language](https://blood-lang.org/). Look inside the two
O’s in **BLOOD**. The drop in each letter reappears in ink above the i, in
the colon and inside zero. The diagonal on the L cuts across the ends of
the E, the head of the t and the open strokes of c and e.

## Install all 32 styles

Open **Blood.ttc** once. This TrueType Collection contains all four families,
each in Light, Regular, Medium and Bold with matching italics.

- **macOS** — double-click `Blood.ttc` and choose **Install** in Font Book.
- **Windows** — right-click `Blood.ttc` and choose **Install**. You may need
  **Show more options** first.
- **Linux** — copy `Blood.ttc` to `~/.local/share/fonts/` and run `fc-cache -f`.

Restart any open apps that list fonts. For code choose **Blood Mono**.
Older menus may list Light and Medium separately, each with its italic.

**Upgrading from 1.000** — disable or remove your individual Blood fonts
before installing the collection. Keeping both copies active can make an
app choose an older face. If an app only accepts individual files, keep
using the TTFs instead and replace just `Blood-*.ttf` and `BloodSans-*.ttf`.

**Upgrading from 1.100** — replace the previous collection, or update just
the Blood Sans files if you use individual fonts. Version 1.101 strengthens
the join between the bowl and stem of italic letters such as a, d and q.
It keeps the same drop shape, widths and kerning.

Since 1.100, Display has more space inside and between letters. Allow
about 10% more room for labels and check line breaks in headlines.
Blood Sans has a sharper drop with its original widths and kerning.
Blood Mono and Blood Serif retain their 1.000 files. Family names and
PostScript names are unchanged.

## Choose a face

| Family | File prefix | Suggested use |
| --- | --- | --- |
| Blood Mono | `BloodMono` | Editors and terminals at 14–18 px. A flagged 1, barred I, turning l, and separate drop inside 0. |
| Blood Sans | `BloodSans` | Interfaces and documentation from 13 px. The figures line up when a value changes. |
| Blood | `Blood` | Headlines and short labels from 18 px. The deepest cuts and the narrowest tips. Try Bold in capitals. |
| Blood Serif | `BloodSerif` | Reading from 18 px. Flared feet and a two-storey g. Italic opens its lower loop. |

Each family has eight static cuts. The italic has a one-storey a, a loop in
the k, a descending f and curved exits on p and q. Regular is a good first
choice at smaller sizes, particularly on a low-density display.

| Weight | Upright file suffix | Italic file suffix |
| --- | --- | --- |
| 300 | Light | LightItalic |
| 400 | Regular | Italic |
| 500 | Medium | MediumItalic |
| 700 | Bold | BoldItalic |

## In an editor

All eight Mono cuts give every glyph a 600-unit advance in a 1,000-unit em.
There are no contextual substitutions, ligatures or kerning in Mono. Two
characters in `->`, `=>` or `!=` always take two cells. The terminal graphics
stay upright even in italics. Try these lines at your usual size.

```text
┌───────────┬───────────┐
│ 0O 1Il|   │ rn m vv w │
│ {} () []  │ <> <= >=  │
└───────────┴───────────┘
pub fn interval(rate: u32) -> u32 {
    if rate == 0 { return 0 }
    60_000 / rate
}
```

Use zero extra cell spacing for continuous box drawing. Some terminals
draw their own boxes, and fractional cell positions can leave seams even
with the supplied TrueType instructions.

## Web

Serve the WOFF2s alongside the OFL notice. Load by URL and give each cut its
own weight and style. This example sets normal text in Sans and code in
Mono with the drawn italic for annotations.

```css
@font-face {
  font-family: "Blood Sans";
  src: url("BloodSans-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Blood Mono";
  src: url("BloodMono-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Blood Mono";
  src: url("BloodMono-Italic.woff2") format("woff2");
  font-weight: 400;
  font-style: italic;
  font-display: swap;
}
body { font: 1rem/1.5 "Blood Sans", sans-serif; font-synthesis: none; }
code, pre { font: 0.9375rem/1.5 "Blood Mono", monospace; }
code .comment { font-style: italic; }
```

## Coverage

The 424 characters in each face cover printable ASCII, Latin-1 text, all of
Latin Extended-A, Romanian comma-below letters, Welsh accents, capital sharp S,
arrows, punctuation and selected mathematical symbols. Use precomposed Latin
(NFC). There is no general combining-mark or full Greek alphabet support.
Blood Mono has 584 characters including all 160 box-drawing and block elements
(U+2500–U+259F). All cuts share an ascent of 980 and descent of −270 with
zero line gap.

## Build and verify

The drawings live in [blood/](https://github.com/nothumancode/agenttf/tree/main/blood).
They use no downloaded master fonts. From the repository root run

```sh
uv run --frozen python blood/build.py
uv run --frozen pytest -q blood/test_blood.py
(cd dist/blood && sha256sum --check Blood.zip.sha256)
```

The archive includes `Blood.ttc`, 32 TTFs, the matching 32 WOFF2s, this guide,
`OFL.txt`, `manifest.json` and `SHA256SUMS`. Run `sha256sum --check SHA256SUMS`
in the extracted folder to verify the contents. The manifest maps family
names and CSS settings to filenames. Its `collection.faces` list gives the
TTF at each zero-based index in the collection.

The fonts are released under the SIL Open Font License 1.1. The Python
source is covered by the repository’s MIT licence. Blood is an independent
agenTTF design.
