# agenTTF

Six collections share one stage, navigation and editable proof. The dark side is
[Astra](../astra/README.md), with the original display face, Sans and Mono.
The light side is Codex, with
terminal, interface and reading proofs. [Opus](../opus/README.md) follows
with a silent crescendo, a quartet score, a ticket and a short reading.
[Fable](../fable/README.md) brings the cuts of a woodblock to four
families. [Sonnet](../sonnet/README.md) sets a
line of verse to beat and a poem heard on the stairs.
[Blood](../blood/README.md) threads a pulse through four cuts of the same word.
The tester keeps your
text, style and any explicit size across all 22 families. Each family has four weights
(300, 400, 500 and 700) in upright and italic. **Compare weights** sets
your text at 16 px (40 px for the Astra, Fable, Sonnet and Blood display faces), with
shorter default samples on narrow screens. Choose a row to change weight
without changing slant, or choose any of the eight styles in the menu.
When a new face is ready, the old text rises and the new setting settles in
its place. The editable field keeps its focus and selection. Typing, focusing
the field or changing the size finishes the transition immediately.

## Cloudflare Worker

[agenttf.nothuman.work](https://agenttf.nothuman.work/) serves the gallery at
`/` using Workers Static Assets. From the repository root, each of these
[mise](https://mise.jdx.dev/) tasks builds all six public collections.

```sh
mise run site:build      # self-contained build/showcase/ with local downloads
mise run worker:build    # build/worker/ with verified release redirects
mise run worker:preview  # local Wrangler at http://127.0.0.1:8787/
mise run worker:check    # site tests, signed-out release verification and Wrangler dry run
```

The preview and checks need no account credentials. Only the Wrangler tasks
require Node and Wrangler; mise installs their pinned versions. Restart the
preview after source edits. The local preview uses the self-contained build, so
a new collection can be tested before its release is tagged.

The Worker serves only the public page, artwork, scripts, notices, `cells.txt`
the Blood source and pulse module, the verified Blood.ttc desktop
collection, and the 176 real WOFF2s. HTML revalidates and uses `no-transform` to prevent
automatic script injection. Content-keyed fonts cache for a week, scripts,
styles and SVGs for a day. Missing paths are 404s, not a fallback to the page.

ZIP and checksum paths redirect to a **pinned** GitHub Release, including
`Codex-typefaces.zip` → `Codex-Fonts.zip`. There is no second copy in R2.
The [stager](../worker/stage.py) checks the local ZIP hashes and the webfonts
against those kits. Update [release.json](../worker/release.json) only from
a verified public release. `worker:check` compares the six remote
ZIPs and their checksum files with the pins. The Worker serves
`Blood.ttc` directly from the verified contents of `Blood.zip` after
checking that the self-contained copy is identical.

**Production only:** verify the account and the `agenttf` Worker’s exact
[Custom Domain](../worker/wrangler.jsonc) before publishing. Provide
`CLOUDFLARE_ACCOUNT_ID` and a scoped `CLOUDFLARE_API_TOKEN` in the environment
(Worker edit, zone read and Workers Routes write for `nothuman.work`). Run
`mise run worker:deploy` to rebuild, check and deploy explicitly. Neither
CI nor this task publishes GitHub Pages or creates a release. `workers.dev`
and preview URLs stay disabled. To roll back, open **Workers & Pages →
agenttf → Deployments**, select the last verified version and choose
**Rollback**. Check `/`, `/#blood`, `/#tester` and the download targets again.

## Self-contained build and GitHub Pages

From the repository root with [mise](https://mise.jdx.dev/):

```sh
mise install
mise run public
mise exec -- uv run --frozen python astra/build.py
mise exec -- uv run --frozen python opus/build.py
mise exec -- uv run --frozen python fable/build.py
mise exec -- uv run --frozen python sonnet/build.py
mise exec -- uv run --frozen python blood/build.py
python3 site/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/showcase
```

Open `http://127.0.0.1:8000/`. Edit `site/src/` and rerun `python3 site/build.py`
to restage. The stage script uses only the Python standard library. To use
builds from another checkout, use `--public /path/to/dist/public`,
`--astra /path/to/dist/astra`, `--opus /path/to/dist/opus`,
`--fable /path/to/dist/fable`, `--sonnet /path/to/dist/sonnet` or
`--blood /path/to/dist/blood`. All six builds are required.

For this build serve only **`build/showcase/`**, never the repository, `dist/web/`, patched
font directories or the private Nerd proof sheets in `specimen/`. All URLs
are relative, including those in `fonts.css`. The page needs no network
services, JS packages or dynamic server. For a subpath preview, copy the
staged directory to `build/preview/agenttf/` and serve `build/preview/`.

The builder adds a content hash (`?v=…`) to CSS, script, image and webfont
references, including preloads. Publish the complete stage together. A new
HTML response then requests matching assets even if the previous site is
still in the browser cache. The HTML itself can remain cached until Pages’
normal expiry. Download URLs and file names do not change.

## The stage

The header stays in place while a collection takes over the artwork,
controls and specimens. Scroll normally to read the proofs, edit type and
download the kits. A collection link always returns to the artwork; a link
to a proof opens that collection at the requested fragment. Back and Forward
restore the collection even when visiting the shared tester or downloads.

`stage.js` samples the outgoing and incoming lettering once at low resolution.
Two signed distance fields describe how far the ink or paper extends on
either side of each edge. A curved pressure wave joins the two fields and
prints a series of contours around that moving edge. The live instruments
remain underneath, clipped to the same advancing edge. A new selection
starts from the last printed field, visible strips, ink and paper, not a
fresh copy of the last destination. The canvas has a fixed pixel budget
and stops at rest. There are no frame-by-frame canvas reads or external
graphics libraries.

The print keeps the distance fields of the last four collections used,
reused only if the canvas size, polarity and freshly sampled pixels match. During a regular
sweep only the moving band needs shading. On interruption the exact field
and paper are reconstructed once from the last submitted wave. Narrow
screens blend the masthead against the same clipped strips locally, except
when the moving fox paints through it.

Reduced motion, forced colors and unavailable canvas skip the print.
Without scripting, browsers supporting `:has()` select the collection
using the fragment alone; older browsers retain the static document.

| Public download | Webfonts in the page | Notice |
| --- | --- | --- |
| `Astra.zip` from `dist/astra/` | Astra, Astra Sans and Astra Mono × eight styles | `Astra-OFL.txt` |
| `Codex-typefaces.zip`, identical to `Codex-Fonts.zip` in a matching release | Mono, Sans and Serif × eight styles | `OFL.txt` |
| `Opus.zip` from `dist/opus/` | Opus, Opus Mono, Opus Sans and Opus Serif × eight styles | `Opus-OFL.txt` |
| `Fable.zip` from `dist/fable/` | Fable, Mono, Sans and Serif × eight styles | `Fable-OFL.txt` |
| `Sonnet.zip` from `dist/sonnet/` | Sonnet, Mono, Sans and Serif × eight styles | `Sonnet-OFL.txt` |
| `Blood.zip` from `dist/blood/` | Blood, Mono, Sans and Serif × eight styles | `Blood-OFL.txt` |

The stage checks file lists, manifests, 152 pairs of fonts and licenses
against the Astra, Opus, Fable, Sonnet and Blood ZIPs before replacing the previous
build. It checks the Opus, Fable, Sonnet and Blood manifests against the family and
style roster and stages the verified `Fable.zip.sha256`,
`Sonnet.zip.sha256` and `Blood.zip.sha256` next to their kits.
Codex uses the standalone archive writer. Every family must supply all
eight styles in both formats. The tester menu and CSS share the same roster.
Only staged URLs are used, never `local()`: unrelated music and script
fonts also use the names Opus, Fable and Sonnet. No private fonts are inputs.

## Loading type

Two preloads put the Astra wordmark and Codex Sans navigation first.
On a direct `#opus` visit, the four title cuts get their own preloads;
on `#codex`, Mono Bold gets one for the signal.
On `#tester`, the three remaining upright Astra weights get priority;
on `#fable`, it’s Fable Bold; on `#sonnet`, Sonnet Medium for the title and
Sonnet Serif Regular for the verse. A direct visit to `#blood` prioritizes
Blood Bold, Blood Mono Regular and Blood Sans Regular. The tester opens on
Blood or the requested Blood proof. All use the same keyed URLs as the stylesheet.
The tester starts its selection and comparison weights, then six workers
share the `@font-face` entries in `document.fonts`. They count in-flight
faces first so the opening view gets the bandwidth. This warms all 176
WOFF2s without simultaneously preloading every style.
The ordinary script at the end of the body
waits for the stylesheets: in WebKit a deferred script can run before
the faces are registered.

A collection selection requests its title cuts directly and holds the
last instrument until they arrive. Tester selections also bypass the
queue. The editor and each comparison row keep the last ready face
until their own replacement loads. Only the latest selection can apply.
On failure the tester reports the unavailable style. Without the CSS
Font Loading API it uses normal browser font loading. Missing glyphs
still follow the browser's fallback rules.

## The specimens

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
neighbor’s position at zero opacity. Reduced motion skips the entrances
and transitions; switches and direct controls still work.

Opus starts in four weights: Light O, Regular p, Medium u and Bold s.
Tap the name or activate the button with Enter or Space. Each letter passes
through the four real cuts as the staff bends, then the original phrase
returns. The transition runs along the turn of the letters, from the upper
right, where weight gathers, to the lower left. Each letter’s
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

In `#fable`, activate **Find the fox** or drag across the word. The f
turns as an impression travels across the paper. The openings in a and e
meet, the notches in b and l lift into ears, and the space inside b becomes
the nose. Grab the impression to interrupt or reverse it. Enter or Space
plays it; Escape restores the word. Reduced motion switches between the
two stills.

The impression uses the downloaded Fable Bold itself. Canvas sets the
whole word with normal kerning. The windows in `fox.js` are measured in
1,000 units per em, inside the black strokes around each opening. Inking
the glyph and keeping only the uncovered paper gives the five shapes.
If those glyphs change, recheck the windows against the new outlines.

Below the word, one story runs through the three working families.
**Fable Mono** lines up the times and counts in the orchard log. In
**Fable Sans**, expand each sighting at the east gate. **Fable Serif**
sets the story and gives Mouse the last word in italic.

In `#sonnet`, tap the word or the verse to beat the metre. S, o, n, n and e
each have a light stroke and a heavy one, ten in all, so every stroke lands
with one syllable of Shakespeare’s line; the single stroke of the t lands with
the question mark. Tap again while it plays to land the next heavy beat, and
the line takes its time from your taps. Drag across the word or the verse to
move the beat either way. The arrow keys move one beat, Enter or Space plays
on, and Escape restores the word. Reduced motion switches between the finished
word and a still of its light and heavy strokes.

The strokes are the downloaded Sonnet Medium, clipped. The outlines in
`metre.js` are measured in 1,000 units per em from the start of the word. If
those glyphs or their spacing change, recheck them. Strokes and syllables
change colour, not opacity: a translucent layer can shift the charcoal around
it by one level.

Below the word, **Sonnet Mono** sets stress marks over the first two lines of
a poem, which stay in place only in a fixed width. **Sonnet Sans** sets the
house rules beside the stairs; its stair light turns the three specimens from
dark to light. **Sonnet Serif** sets the whole poem, “Third floor, left.”

### Blood

Open [#blood](https://agenttf.nothuman.work/#blood) and choose Display, Mono,
Sans or Serif. Each headline uses the actual Bold webfont. Two canvases carry
the red strands behind the word and in front of it. They change sides in the
lower bowl of B, in the open space above the foot of L and inside O, O and D.
The browser measures the start of each letter and finds the centre of
the second contour in B, O and D. These openings guide the thread as the
lettering changes width. Keep the lower bowl second when editing B.

On a change of face the letters move from B to D over 640 ms. Each stroke
and counter follows the matching quadratic curves in the next face. The
thread moves with the counters. Select another face mid-change to continue
from the current curves. The final frame returns to live text. Reduced motion
or forced colors make both the headline and tester switch immediately.

[The outline exporter](blood_outlines.py) reads the four released Bold TTFs.
It subdivides the curves at corresponding points and pairs the extra serifs
with collapsed curves in the other three designs. The ordinary site build
inlines the resulting [table](blood-outlines.json) into the versioned script.
After editing and rebuilding the Bold drawings, regenerate the table and run
the checks from the repository root.

```sh
uv run --frozen python site/blood_outlines.py > site/blood-outlines.json
uv run --frozen pytest -q blood/test_blood.py
python3 site/build.py
```

Click the word or the pause button to hold the current frame. Drag the word
left or right to set the rate. The slider and buttons under Blood Sans accept
40–180 beats a minute. With reduced motion the same controls move between stills.
The animation stops offscreen, in background tabs and when another collection
takes the stage. After twelve consecutive slow frames, the two canvases
draw a lighter set of strands at a lower resolution. The live text and the
vector outlines keep their full resolution. Resizing the stage restores the
original drawing budget. The heading and proofs also work with scripting off.

Blood Mono sets the interval function from [pulse.blood](src/pulse/pulse.blood).
Its companion function sets the shape of each wave. The browser runs both
from `pulse.wasm`, falling back to the same arithmetic in JavaScript where
WebAssembly cannot run. The small, self-contained module is checked in so
ordinary gallery builds need only Python. To rebuild it with Blood 0.0.28,
Clang 19 and wasm-ld 19, copy the two sources to a clean build directory.

```sh
mkdir -p build/pulse
cp site/src/pulse/*.blood build/pulse/
(cd build/pulse && blood check && blood test && blood lint &&
  blood build --target wasm32-unknown --release --emit cdylib --opt z -o pulse.wasm)
cmp build/pulse/pulse.wasm site/src/pulse/pulse.wasm
```

The [MIT notice](src/pulse/LICENSE.txt) accompanies the Blood runtime.

## Checks

With `build/showcase/` served on port 8000 as above and Chrome or Chromium
installed, run [Bombadil](https://antithesishq.github.io/bombadil/) from a
second terminal. It generates local clicks, rapid redirects and Back/Forward
trips, checking selection, controls, settling and browser errors.

```sh
out=$(mktemp -d)
mise run bombadil browser test --headless --height 1200 --time-limit 1m --exit-on-violation \
  --output-path "$out/stage.bin" --coverage-symbols "$out/blocks.jsonl" \
  http://127.0.0.1:8000/ site/stage.bombadil.js
mise run bombadil trace "$out/stage.bin" --json > "$out/states.jsonl"
```

Match `metadata.state.branches` in the JSON trace to IDs in `blocks.jsonl`.
Bombadil records choices instead of a numeric seed. Prefix its printed
`--reproduce` command with `mise run` to replay; divergent actions stop replay.
Use the separate stage clock check below for exact 850 ms and 555 ms
boundaries. Neither a controlled clock nor a property run measures the
display frame rate; profile the uninstrumented gallery on the target phone.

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
Open `http://127.0.0.1:8001/site/test_fox.html` to check the five Fable
openings, blink, interruption, keyboard operation and static reveal.
Open `http://127.0.0.1:8001/site/test_metre.html` to check the ten Sonnet
strokes and syllables, tapping in time, keyboard operation, the static still
and the stair light.
Open `http://127.0.0.1:8001/site/test_pulse.html` to exercise both canvases,
the Blood clock, rate boundaries, pause, reduced motion, all four headline shapes
and reversals during a change.
Open `http://127.0.0.1:8001/site/test_stage.html` for fragment routing,
history, tester retention, tablet control spacing, redirection and cleanup.

Check the page at narrow portrait, short landscape and desktop sizes.
Drag the eclipse and its slider in both directions. Release over the Try
Astra link, then re-grab the artwork or slider mid-return. Hold an arrow
key, then release it. Follow each collection’s tester link and switch
through all 176 faces with custom text. Check the actual font in the
textarea's rendered text run and all four weight previews, not just the CSS family.
Check that the Blood download and the collection inside its ZIP both
match `dist/blood/Blood.ttc`. Download all six ZIPs, compare them to
their build outputs and verify
`sha256sum --check SHA256SUMS` in each extracted directory.
