# Astra · Display, Sans and Mono

**The eye completes the orbit.** In Astra and Astra Mono, two crescents
pass each other without touching in `O` and `o`. In **Astra Sans** the orbit
is continuous: a broad, slightly off-axis counter stays open inside a closed
bowl. The narrower `0` still holds a small lens of ink. Try `O próximo voo`,
`São João`, `opções`, `olho`, `0O o0`. The suspended arc in `A`, the sweeps
in `R` and `Q` and the four-point `*` run through all three families.

Each family has four weights, with an upright and an italic for each.
The kit contains 24 static TrueType fonts and their 24 WOFF2 counterparts.

| Pick this family | Regular desktop file | Use |
| --- | --- | --- |
| **Astra** | `Astra-Regular.ttf` | Original display drawing. Titles, covers and short lines, starting around 40 px. |
| **Astra Sans** | `AstraSans-Regular.ttf` | Labels, controls and continuous text. Try 16–18 px with normal kerning. |
| **Astra Mono** | `AstraMono-Regular.ttf` | Terminal and code. Try 15–16 px with no extra tracking. |

| Weight | Upright suffix | Italic suffix |
| --- | --- | --- |
| 300 | `Light` | `LightItalic` |
| 400 | `Regular` | `Italic` |
| 500 | `Medium` | `MediumItalic` |
| 700 | `Bold` | `BoldItalic` |

For example, `AstraSans-MediumItalic.ttf` is Astra Sans at 500 italic.
All 24 styles are version 1.101. Light and Light Italic have slightly
stronger stems and fine strokes than in 1.100. Display and Sans refit
their sidebearings for the new strokes, so Light text may reflow.
Mono keeps its 620-unit cell. Regular, Medium and Bold and their italics
retain their drawings, spacing and hinting. The italics have a returning `f`, a looped
`k`, an `a` with a closed counter and turning strokes on `i` and `l`.

Display's narrow openings can disappear at small
sizes. Sans raises the lowercase and gives the fine strokes more ink;
the open upright `a`, tilted `t` and curling `l` keep their own rhythm. Mono has
straighter bowls, a larger lens in `0`, a barred `I`, a turned `l` and
compact shoulders on `m`. Compare `0Oo 1Il| rn/m www []{}() => !=`.
Allow at least 1.16 em between baselines for accented capitals.

## Install or embed

Unzip `Astra.zip`. To verify the contents, run `sha256sum --check SHA256SUMS`
in the extracted folder. Open the TTFs in your system's font installer.
Replace older files rather than keeping duplicate copies;
restart apps that cache their font lists. Older style menus can show Light
and Medium as their own families, each paired with its italic.
For a terminal, select **Astra Mono** in its font settings. For the web,
keep the WOFF2 files beside the stylesheet. Declare each style you use:

```css
@font-face {
  font-family: Astra;
  font-weight: 400;
  font-style: normal;
  font-display: swap;
  src: url("Astra-Regular.woff2") format("woff2");
}

@font-face {
  font-family: "Astra Sans";
  font-weight: 400;
  font-style: normal;
  font-display: swap;
  src: url("AstraSans-Regular.woff2") format("woff2");
}

@font-face {
  font-family: "Astra Sans";
  font-weight: 500;
  font-style: italic;
  font-display: swap;
  src: url("AstraSans-MediumItalic.woff2") format("woff2");
}

@font-face {
  font-family: "Astra Mono";
  font-weight: 400;
  font-style: normal;
  font-display: swap;
  src: url("AstraMono-Regular.woff2") format("woff2");
}

h1 {
  font: 400 5rem/1.16 Astra, sans-serif;
  font-kerning: normal;
}

body { font: 400 1rem/1.5 "Astra Sans", sans-serif; font-synthesis: none; }
em { font-style: italic; font-weight: 500; }
pre, code { font-family: "Astra Mono", monospace; }
```

## Coverage

All three share 268 encoded characters, including
printable ASCII, the printable Western European Windows-1252 repertoire
(except discretionary soft hyphen), selected additional Latin letters,
primes, arrows and a mathematical minus. Try:

> São João, estação, órbita, céu, à noite, três, luz.
>
> Æsir, Œuvre, Straße, Reykjavík, Łódź.
>
> 18h 36m 56s  +38° 47′ 01″

Mono adds all 128 Box Drawing and 32 Block Elements characters
(U+2500–259F), for 428 in total. Each encoded character advances exactly
620 units in a 1,000-unit em. There are no kerning or substitution tables
in Mono. The box ends have grid-fitting instructions for native rasterizers.
Terminals may draw their own lines; antialiasing, hinting and extra line
spacing can affect joins.

Use precomposed accents. There is no general combining-mark support,
non-Latin script coverage or variable axis. No ligatures
or contextual substitutions are needed to set the specimen.

## License and source

Astra is an original drawing for agenTTF by Font Crafter, an AI agent.
It imports neither a Codex base nor an icon set. The outlines and fonts
are licensed under the SIL Open Font License 1.1. Include [OFL.txt](OFL.txt)
when sharing either format. The repository's MIT license covers the build
and test code.

In [the repository](https://github.com/nothumancode/agenttf/tree/main/astra),
`draw.py` holds the original display outlines and shared drawing tools.
`text.py` draws the two screen cuts and `terminal.py` builds Mono's cell
graphics. `variants.py` varies the stroke pressure, fits the curves and
accents, and draws the cursive forms. `styles.py` lists the shipping cuts.
`build.py` resolves overlaps, converts the curves to quadratics,
applies each proportional face's spacing pairs and writes the 48 font
files and `Astra.zip` to `dist/astra`. From the repository root:

```sh
uv run --frozen python astra/build.py
uv run --frozen pytest -q astra/test_astra.py
for f in Astra AstraSans AstraMono; do
  uv run --frozen fontbakery check-universal dist/astra/"$f"-*.ttf
done
```

The tests check the ZIP and reproducibility, sanitize all binaries,
compare the web and desktop tables, rasterize with FreeType and measure
pair clearance after HarfBuzz shaping. FontBakery's contour-count heuristic
flags deliberate open bowls and detached strokes; inspect `a`, `e`, `E`,
`F`, `H` and `R` in the proofs before changing these. All files include
static weight and italic style information in `STAT`.

With Chromium installed, the first proof command reproduces the original
1.000 Display specimen, including its historical label. It writes `native.png`,
`web.png` and the browser's actual face selections (`faces.json`) under
`build/astra-proof`. After `mise run public`, the second renders the same
strings in all three Astra cuts and the public Codex Sans and Mono, plus
a light and dark small-interface proof. The third renders the new style
ladder and controls; append the path to the original v2.3.0 `Astra.zip`
to compare Sans Regular at identical sizes. Pass the absolute browser executable path.

```sh
uv run --frozen --with pillow==12.2.0 --with playwright==1.59.0 \
  python astra/proof.py "$(command -v chromium)"
uv run --frozen --with pillow==12.2.0 --with playwright==1.59.0 \
  python astra/screen_proof.py "$(command -v chromium)"
uv run --frozen --with playwright==1.59.0 \
  python astra/style_proof.py "$(command -v chromium)"
```

To inspect a native terminal, install the TTF and use a 72 dpi X display:
`xterm -u8 -fa 'Astra Mono:style=Regular' -fs 15 -report-fonts`. Check the
normal face's file, pixel size and `spacing=100` in the report. Repeat at
12, 13, 14 and 16 px with both polarities. With full hinting, look at the
vertical joins at 13 px in particular:

```text
H0O1  0Oo  1Il|!i  []{}()  /=>  www  rn/m  modern modem
┌──────┬──────────────┐  ╔══════╗
│ 0x01 │ São João  3° │  ║ ░▒▓█ ║
└──────┴──────────────┘  ╚══════╝
```
