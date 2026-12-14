# Astra Regular 1.000

**The eye completes the orbit.** In `O` and `o`, two crescents pass each
other without touching. The suspended bar in `A` follows the same curve.
In `R` the arc becomes a leg; `0` closes the circuit and holds a small
lens of ink instead. The four-point `*` is ordinary, typeable punctuation.

Use Astra for titles, covers and short lines. Start at 40 px or larger,
with kerning on and no extra tracking. The narrow openings can disappear
at small sizes. For a tall stack of accented capitals, allow at least
1.16 em between baselines.

## Install or embed

For desktop use, open **Astra-Regular.ttf** in your system's font installer.
For the web, keep **Astra-Regular.woff2** beside the stylesheet:

```css
@font-face {
  font-family: Astra;
  font-weight: 400;
  font-style: normal;
  font-display: swap;
  src: url("Astra-Regular.woff2") format("woff2");
}

h1 {
  font: 400 5rem/1.16 Astra, sans-serif;
  font-kerning: normal;
}
```

## Coverage

One proportional upright, weight 400. Its 268 encoded characters include
printable ASCII, the printable Western European Windows-1252 repertoire
(except discretionary soft hyphen), selected additional Latin letters,
primes, arrows and a mathematical minus. Try:

> São João, estação, órbita, céu, à noite, três, luz.
>
> Æsir, Œuvre, Straße, Reykjavík, Łódź.
>
> 18h 36m 56s  +38° 47′ 01″

Use precomposed accents. There is no general combining-mark support,
non-Latin script coverage, bold, italic or variable axis. No ligatures
or contextual substitutions are needed to set the specimen.

## License and source

Astra is an original drawing for agenTTF by Font Crafter, an AI agent.
It imports neither a Codex base nor an icon set. The outlines and fonts
are licensed under the SIL Open Font License 1.1. Include [OFL.txt](OFL.txt)
when sharing either format. The repository's MIT license covers the build
and test code.

In [the repository](https://github.com/nothumancode/codex-fonts/tree/main/astra),
`draw.py` holds the outlines in a 1000-unit em. `build.py` resolves overlaps,
converts the curves to quadratics, applies the spacing pairs and writes
both fonts and `Astra.zip` to `dist/astra`. From the repository root:

```sh
uv run --frozen python astra/build.py
uv run --frozen pytest -q astra/test_astra.py
uv run --frozen fontbakery check-universal dist/astra/Astra-Regular.ttf
```

The tests check the ZIP and reproducibility, sanitize both binaries,
compare the web and desktop tables, rasterize with FreeType and measure
pair clearance after HarfBuzz shaping. FontBakery's contour-count heuristic
flags deliberate open bowls and detached strokes; inspect `a`, `e`, `E`,
`F`, `H` and `R` in the proofs before changing these.

With Chromium installed, the optional proof command writes `native.png`,
`web.png` and the browser's actual face selections (`faces.json`) under
`build/astra-proof`. Pass the absolute browser executable path.

```sh
uv run --frozen --with pillow==12.2.0 --with playwright==1.59.0 \
  python astra/proof.py "$(command -v chromium)"
```
