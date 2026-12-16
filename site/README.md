# agenTTF

Three collections share a static page and an editable proof. The dark side is
[Astra](../astra/README.md), with the original display face, Sans and Mono.
The light side is Codex, with
terminal, interface and reading proofs. [Opus](../opus/README.md) follows
with a silent crescendo, a quartet score, a ticket and a short reading.
The tester keeps your text, style and any explicit size across all ten
families. Each family has four weights
(300, 400, 500 and 700) in upright and italic. **Compare weights** sets
your text at 16 px (40 px for Astra display), with shorter default samples
on narrow screens. Choose a row to change weight
without changing slant, or choose any of the eight styles in the menu.

## Build and view

From the repository root with [mise](https://mise.jdx.dev/):

```sh
mise install
mise run public
mise exec -- uv run --frozen python astra/build.py
mise exec -- uv run --frozen python opus/build.py
python3 site/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/showcase
```

Open `http://127.0.0.1:8000/`. Edit `site/src/` and rerun `python3 site/build.py`
to restage. The stage script uses only the Python standard library. To use
builds from another checkout, use `--public /path/to/dist/public`,
`--astra /path/to/dist/astra` or `--opus /path/to/dist/opus`.
All three builds are required.

Serve only **`build/showcase/`**, never the repository, `dist/web/`, patched
font directories or the private Nerd proof sheets in `specimen/`. All URLs
are relative, including those in `fonts.css`. The page needs no network
services, JS packages or dynamic server. For a subpath preview, copy the
staged directory to `build/preview/agenttf/` and serve `build/preview/`.

The builder adds a content hash (`?v=…`) to CSS, script, image and webfont
references, including preloads. Publish the complete stage together. A new
HTML response then requests matching assets even if the previous site is
still in the browser cache. The HTML itself can remain cached until Pages’
normal expiry. Download URLs and file names do not change.

Initial deep links land without a scroll animation so the browser can keep
the fragment aligned as earlier text finds its natural height. Link clicks
then use smooth scrolling unless reduced motion is preferred.

| Public download | Webfonts in the page | Notice |
| --- | --- | --- |
| `Astra.zip` from `dist/astra/` | Astra, Astra Sans and Astra Mono × eight styles | `Astra-OFL.txt` |
| `Codex-typefaces.zip`, identical to `Codex-Fonts.zip` in a matching release | Mono, Sans and Serif × eight styles | `OFL.txt` |
| `Opus.zip` from `dist/opus/` | Opus, Opus Mono, Opus Sans and Opus Serif × eight styles | `Opus-OFL.txt` |

The stage checks the file lists, manifests, all 56 pairs of fonts and
licenses against the Astra and Opus ZIPs before replacing the previous build.
Codex uses the standalone archive writer. Every family must supply all
eight styles in both formats. The tester menu and CSS share the same roster.
Only staged URLs are used, never `local()`: an unrelated music font also
uses the name Opus. No private fonts are inputs.

## Loading type

Two preloads put the Astra wordmark and Codex Sans navigation first.
Only a direct visit to `#opus` also preloads the four upright cuts of the
title before the browser discovers the proofs below it. Their keyed URLs
come from the same roster as the stylesheet.
The tester starts its selection and comparison weights, then six workers
share the `@font-face` entries in `document.fonts`. They count in-flight
faces first so the opening view gets the bandwidth. This warms all 80
WOFF2s (2,508,740 bytes cold) without 80 simultaneous
preloads. The ordinary script at the end of the body
waits for the stylesheets: in WebKit a deferred script can run before
the faces are registered.

A selection loads its exact faces directly, even if they are still in
the queue. The editor and each comparison row keep the last ready face
until their own replacement loads. Only the latest selection can apply.
On failure the tester reports the unavailable style. Without the CSS
Font Loading API it uses normal browser font loading. Missing glyphs
still follow the browser's fallback rules.

## The three instruments

The eclipse is drawn from the outer edge of Astra’s capital O, sampled from
the loaded font. Light falls away from that edge in a seeded scatter. Drag
the word or move the keyboard-accessible slider to uncover the hatched
letter itself. Let go of the artwork, slider or arrow key and the O glides
back to center. Grab either control to interrupt the return. With reduced
motion the O centers immediately. The two orbiting lights are Astra’s
asterisks. The light field is painted once; dragging moves the layers
rather than resampling.
The paired observation log below it sets prose in Astra Sans and shell
output in Astra Mono. Compare the closed O in the Light Astra Sans heading
and body text with the split O and lens-marked zero in the terminal sample.

Codex Mono Bold supplies both the outlines and the tiny characters in the
signal. On first view and replay, a band resolves into a glyph in 1.7 s.
Choose **a**, **g** or **0** to redirect the last painted marks, including
their velocity, opacity and tone, over 0.85 s. Like characters are paired
in successively smaller regions of each outline. Spare marks share a
neighbor’s position at zero opacity. Reduced motion skips the entrances,
smooth scrolling and transitions; switches and direct controls still work.

Opus starts in four weights: Light O, Regular p, Medium u and Bold s.
Tap the name or activate the button with Enter or Space. Each letter passes
through the four real cuts as the staff bends, then the original phrase
returns. The transition follows the upright nib’s 24° cut. Each letter’s
slot accounts for the actual advance of the active drawing. Drag across
the letters to move the beat in either direction.
Vertical touch pans remain available. With reduced motion, each activation
steps to the next static weight instead. The instrument needs only the
four upright Opus faces.

Below the original Opus (`#opus`), open `#quartet` and read down the
columns of **Opus Mono** to follow the notes from the first violin to
the cello and back. **Opus Sans** sets the time, row and seats on a
rehearsal ticket with tabular figures. **Opus Serif** pairs an
upright headline and a Light Italic line with a reading-size paragraph.
Each proof has its own link to the same tester.

## Checks

Run `python3 -m unittest discover -s site` for staging and archive checks.
After building, serve the repository **locally only** with
`python3 -m http.server 8001 --bind 127.0.0.1`. Open
`http://127.0.0.1:8001/site/test_signal.html` and
`http://127.0.0.1:8001/site/test_eclipse.html` with and without reduced motion.
The checks use the staged page and a controlled frame clock to compare
signal pixels and eclipse positions at interruption, at rest and between paints.
Open `http://127.0.0.1:8001/site/test_tester.html` for delayed font loads,
edits and rapid switches, including out-of-order completion.
Open `http://127.0.0.1:8001/site/test_crescendo.html` to check the Opus
cuts at rest, in motion and on interruption with both motion settings.

Check the page at narrow portrait, short landscape and desktop sizes.
Drag the eclipse and its slider in both directions. Release over the Try
Astra link, then re-grab the artwork or slider mid-return. Hold an arrow
key, then release it. Follow each collection’s tester link and switch
through all 80 faces with custom text. Check the actual font in the
textarea's rendered text run, not just the CSS family.
Download all three ZIPs, compare them to their build outputs and verify
`sha256sum --check SHA256SUMS` in each extracted directory.
