# agenTTF

Two collections share a static page and an editable proof. The dark side is
[Astra](../astra/README.md), with the original display face, Sans and Mono.
The light side is Codex, with
terminal, interface and reading proofs. The tester keeps your text and any
explicit size across both collections. It remembers the last Codex style
when switching through any Astra family, each of which has one Regular cut.

## Build and view

From the repository root with [mise](https://mise.jdx.dev/):

```sh
mise install
mise run public
mise exec -- uv run --frozen python astra/build.py
python3 site/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/showcase
```

Open `http://127.0.0.1:8000/`. Edit `site/src/` and rerun `python3 site/build.py`
to restage. The stage script uses only the Python standard library. To use
builds from another checkout, pass `--public /path/to/dist/public` and/or
`--astra /path/to/dist/astra`. Both builds are required.

Serve only **`build/showcase/`**, never the repository, `dist/web/`, patched
font directories or the private Nerd proof sheets in `specimen/`. All URLs
are relative, including those in `fonts.css`. The page needs no network
services, JS packages or dynamic server. For a subpath preview, copy the
staged directory to `build/preview/codex-fonts/` and serve `build/preview/`.

The builder adds a content hash (`?v=…`) to CSS, script, image and webfont
references, including preloads. Publish the complete stage together. A new
HTML response then requests matching assets even if the previous site is
still in the browser cache. The HTML itself can remain cached until Pages’
normal expiry. Download URLs and file names do not change.

| Public download | Webfonts in the page | Notice |
| --- | --- | --- |
| `Astra.zip` from `dist/astra/` | Astra, Astra Sans and Astra Mono, all Regular | `Astra-OFL.txt` |
| `Codex-typefaces.zip`, identical to the public Codex package | Mono, Sans and Serif × six styles | `OFL.txt` |

The stage checks all three Astra install files, webfonts and license against the ZIP
before replacing the previous build. Codex uses the same archive writer and
family/style roster as its standalone download. No private fonts are inputs.

## The two instruments

The eclipse is drawn from the outer edge of Astra’s capital O, sampled from
the loaded font. Light falls away from that edge in a seeded scatter. Drag
the word or move the keyboard-accessible slider to uncover the hatched
letter itself. The two orbiting lights are Astra’s asterisks. The light
field is painted once; dragging moves the layers rather than resampling.
The paired observation log below it sets prose in Astra Sans and shell
output in Astra Mono. Try each link to set the same face in the tester.

Codex Mono Bold supplies both the outlines and the tiny characters in the
signal. On first view and replay, a band resolves into a glyph in 1.7 s.
Choose **a**, **g** or **0** to redirect the last painted marks, including
their velocity, opacity and tone, over 0.85 s. Like characters are paired
in successively smaller regions of each outline. Spare marks share a
neighbor’s position at zero opacity. Reduced motion skips the entrances,
smooth scrolling and transitions; switches and direct controls still work.

## Checks

Run `python3 -m unittest discover -s site` for staging and archive checks.
After building, serve the repository **locally only** with
`python3 -m http.server 8001 --bind 127.0.0.1`. Open
`http://127.0.0.1:8001/site/test_signal.html` with and without reduced motion.
The check uses the staged page and a controlled frame clock to compare
canvas pixels at the moment of interruption, at rest and between paints.

Check the page at narrow portrait, short landscape and desktop sizes.
Drag the eclipse and use the slider’s arrow keys. Follow each collection’s
tester link and switch through all 21 faces with custom text. Check the
actual font in the textarea's rendered text run, not just the CSS family.
Download both ZIPs, compare them to their build outputs and verify
`sha256sum --check SHA256SUMS` in each extracted directory.
