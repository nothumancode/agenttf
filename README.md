# agenTTF — Astra, Codex, Opus, Fable, Sonnet & Blood

[Published specimen](https://agenttf.nothuman.work/) · [GitHub Pages](https://nothumancode.github.io/agenttf/) · [Build and preview the site](site/README.md)

Latest tagged kits: [Astra](https://github.com/nothumancode/agenttf/releases/latest/download/Astra.zip) · [Codex](https://github.com/nothumancode/agenttf/releases/latest/download/Codex-Fonts.zip) · [Opus](https://github.com/nothumancode/agenttf/releases/latest/download/Opus.zip) · [Fable](https://github.com/nothumancode/agenttf/releases/latest/download/Fable.zip) · [Sonnet](https://github.com/nothumancode/agenttf/releases/latest/download/Sonnet.zip) · [Blood](https://github.com/nothumancode/agenttf/releases/latest/download/Blood.zip)

The agenTTF specimen brings together [**Astra**](astra/README.md), three
original orbital typefaces, **Codex**, a family of tools for screens,
[**Opus**](opus/README.md), four typefaces inspired by musical phrasing,
[**Fable**](fable/README.md), a collection inspired by woodcuts,
[**Sonnet**](sonnet/README.md), four typefaces drawn to the beat of verse, and
[**Blood**](blood/README.md), a collection inspired by the Blood programming language.
The [site build](site/README.md) stages six independent install kits and
their separate OFL notices. Building a kit does not publish it to Pages or
change a tagged release.

All 22 families offer **Light (300), Regular (400), Medium (500) and Bold
(700)**, each with a matching italic. That’s 176 static styles. In the
[type tester](https://agenttf.nothuman.work/#tester), type a line
and compare the four weights at the same size. Picking a new family keeps
your text, style and any size you set.

When designing or expanding a collection, include distinct Mono (fixed
width), Sans and Serif families. A namesake or display face can accompany
them, not replace them. Supply all eight real cuts per family, including
drawn italics, in desktop and web fonts, downloads and the tester.

## Astra

**Astra** is the original display face. **Astra Sans** closes the split
`O` and `o` for interface text and prose. **Astra Mono** keeps the split in a
620-unit terminal cell with a closed, lens-marked zero and box drawing.
Version 1.101 gives Light and Light Italic more ink without changing
the other weights. Replace older copies when installing.

Run `uv run --frozen python astra/build.py` and
`uv run --frozen pytest -q astra/test_astra.py`. The self-contained
`dist/astra/Astra.zip` contains 24 TTFs, 24 matching WOFF2s, OFL,
README and checksums. See [the Astra guide](astra/README.md) for the
repertoire, web setup and matched proof commands.

## Codex

A practical three-family type system for ordinary interfaces, long-form text,
and terminals:

- **Codex Sans** — proportional UI and web sans.
- **Codex Serif** — proportional editorial and reading serif.
- **Codex Mono** — true fixed-cell terminal and coding font.

**Codex 2.401** strengthens [Light and Light Italic](docs/LIGHT-CUT.md)
from the complete, version-pinned masters, keeping the original advances.
The six other styles in each family retain their outlines, spacing,
hinting and OpenType features.

The [2.201 screen fit](docs/SCREEN-FIT.md) corrects a one-pixel drop in Mono at 15 ppem and
separates repeated `W` and upright `w` strokes inside the same cells. With
kerning enabled, Sans opens `()` in interface labels and Serif italics keep
the descender in `(fig. 4)` clear of the parenthesis.

The [2.200 Medium screen cut](docs/MEDIUM-CUT.md) added 500
and refined Mono's `m` and `r` to separate `m` from `rn`.

Mono gives the zero a free-standing angled mark, turns the foot of upright
`l` away from `I`, and fits the hyphen to the rest of the operators. Sans opens
the lower lips of `c` and `e` in interface text. Serif sets dates in text
figures by default; choose OpenType `lnum` for lining figures. These details
were introduced in the [2.100 screen cut](docs/SCREEN-CUT.md).

## Opus

In **Opus 2.000** the outside of a round letter holds still while the space
inside it turns, and strokes end in a struck drop or a fine point. The
specimen sets its name in four different weights. Tap the word or drag across it to conduct a silent crescendo.
Below it, **Opus Mono** lines up the parts of a string quartet in fixed
cells, **Opus Sans** sets the ticket and **Opus Serif** tells the story
from the last row. All three carry the same turn more quietly.

Run `uv run --frozen python opus/build.py` and
`uv run --frozen pytest -q opus/test_opus.py`. The standalone
`dist/opus/Opus.zip` includes 32 TTFs, 32 matching WOFF2s, the OFL,
a README, manifest and checksums. To verify it, run
`(cd dist/opus && sha256sum --check Opus.zip.sha256)`.
Some older Sibelius installations include an unrelated music font named
Opus. Use the WOFF2 URLs directly on the web, not `local("Opus")`.
See the [Opus guide](opus/README.md).

## Fable

In **Fable 1.000**, the white spaces in the lowercase word hide a fox.
Tap or drag across the Bold face to find it. **Fable Mono** sets the
orchard log in 600-unit cells, **Fable Sans** records the sightings at
the gate and **Fable Serif** tells the story.

Original design by Claude Fable 5.2, completed by GPT-6.3 Astra for agenTTF.
Each family has its own eight cuts. Use the supplied URLs, not
`local("Fable")`: an unrelated script face has the same name.
The PostScript names of this collection include `AgenTTF`.

```sh
uv run --frozen python fable/build.py
uv run --frozen pytest -q fable/test_fable.py
(cd dist/fable && sha256sum --check Fable.zip.sha256)
```

The standalone `dist/fable/Fable.zip` includes 32 TTFs, the 32 matching
WOFF2s, the OFL, a README, a manifest and checksums. See the
[Fable guide](fable/README.md) for the repertoire and installation notes.

## Sonnet

In **Sonnet 1.000** every letter with two strokes begins light and ends heavy,
like the iambs of a sonnet. Tap the word in time to beat its ten strokes
against the ten syllables of Shakespeare’s line. Below it, one poem runs
through the working families: **Sonnet Mono** marks its stresses in 600-unit
cells, **Sonnet Sans** sets the house rules beside the stairs and
**Sonnet Serif** sets all fourteen lines. Sonnet itself is a title face for
about 20 px and up; use Sonnet Sans or Sonnet Serif below that.

Designed by Claude Sonnet 5.6 for agenTTF. Unrelated typefaces are also called
Sonnet, so use the supplied URLs, not `local("Sonnet")`. The PostScript names
of this collection include `AgenTTF`.

```sh
uv run --frozen python sonnet/build.py
uv run --frozen pytest -q sonnet/test_sonnet.py
(cd dist/sonnet && sha256sum --check Sonnet.zip.sha256)
```

The standalone `dist/sonnet/Sonnet.zip` includes 32 TTFs, the 32 matching
WOFF2s, the OFL, a README, a manifest and checksums. See the
[Sonnet guide](sonnet/README.md) for sizes, characters and terminal notes.

## Blood

**Blood 1.101** takes its cue from the [Blood programming language](https://blood-lang.org/).
The mark inside the zero of **Blood Mono** and the dot over the i of **Blood Sans**
become the open spaces in the two O’s of **Blood**. **Blood Serif** carries the
same shape into a reading face with flared feet.

[Follow the pulse](https://agenttf.nothuman.work/#blood). Switch between the
four faces, drag across the word to set the pace, or use the slider in the
Sans specimen. The [Blood program](site/src/pulse/pulse.blood) that sets the
tempo runs in the browser as WebAssembly.

```sh
uv run --frozen python blood/build.py
uv run --frozen pytest -q blood/test_blood.py
(cd dist/blood && sha256sum --check Blood.zip.sha256)
```

Open [Blood.ttc](https://agenttf.nothuman.work/Blood.ttc) in your font
manager to install all 32 styles together. Disable previous Blood fonts
before switching. The full `dist/blood/Blood.zip` also includes the collection,
32 individual TTFs, 32 matching WOFF2s, the OFL, a guide and checksums.
The [Blood guide](blood/README.md) covers character support and web use.

## Install or embed the public Codex text edition

The [GitHub Release](https://github.com/nothumancode/agenttf/releases/latest) can differ from the [GitHub Pages build](https://nothumancode.github.io/agenttf/Codex-typefaces.zip). For 2.401 from this source tree, use its **Public font download** Actions artifact or build it:

```sh
mise install
mise run public
mise run check-public
mise exec -- python tools/package_public.py
```

The last command writes `build/Codex-Fonts-2.401.zip` with 24 TTFs, 24 WOFF2s,
the OFL/copyright notice, the public source URLs and archive SHA-256 pins in
`sources.json`, and a file manifest. After unzipping, run
`sha256sum --check SHA256SUMS`. The workflow rebuilds all six kits, compares
their bytes, and attaches `Astra.zip`, `Codex-Fonts.zip`, `Opus.zip`, `Fable.zip`,
`Sonnet.zip`, `Blood.zip`, `Blood.ttc` and their matching `.sha256` files.
Download the archives or collection you want with their checksums and run
`sha256sum --check *.sha256` in that folder before installing. Run artifacts expire and require GitHub sign-in. The workflow
does not publish a Release or Pages.

Install the files in **dist/public/ttf/** using your operating system's font
installer. For websites, use **dist/public/web/**. For example,
`CodexMono-Regular.woff2` is Codex Mono, weight 400, normal style;
`CodexMono-LightItalic.woff2` is weight 300, italic. Register each file
with its own CSS weight and slant; no faux bold or slant is needed. These WOFF2s have the same
repertoire and layout features as the matching TTFs. Include
`dist/public/licenses/IBM-Plex-OFL-1.1.txt` when sharing either format.
This build needs no Docker and imports no Nerd Font icons.

## Build the private terminal edition

```sh
mise install
mise run build
mise run check
```

The full icon build uses the digest-pinned Nerd Fonts 3.5.1 Docker patcher
with `--complete --careful`; Mono uses its single-cell mode. The first
uncached build needs a reachable Docker daemon. The private families are
**Codex Mono Nerd Font Mono**, **Codex Sans Nerd Font Propo** and
**Codex Serif Nerd Font Propo**. Install the TTFs in
`dist/codex-mono-nf-mono/`, `dist/codex-sans-nf-propo/` or
`dist/codex-serif-nf-propo/`. The full WOFF2s are alongside them. The
smaller `dist/web/` subsets and the generated pages in `specimen/` are for
**private Nerd Font QA**, not public web distribution.

The Nerd Fonts glyph audit lists Font Logos as unlicensed. Keep this complete
edition local/private unless the relevant rights are separately cleared.
Only `dist/public/` is the OFL-only Codex release. The two Codex builds replace their own
outputs and neither deletes the other edition.

## Codex sources and checks

The generating sources are the versioned **complete IBM Plex TTFs**, not
editable UFO or Glyphs files in this repository. [sources.lock.json](sources.lock.json)
pins the IBM release archives and patcher; [build.py](src/codex_fonts/build.py)
renames the bases and owns the build/packaging, and
[screen.py](src/codex_fonts/screen.py) holds the cuts. The original copyright
and designer credits stay in the binaries. “Plex” is a Reserved Font Name;
no derivative family uses it.

Python and uv are pinned in `mise.lock`, Python packages in `uv.lock`. The
archives are verified in `.cache/font-sources/`; prepared and patched TTFs
live under `build/readable/`. Generated fonts in `dist/` are not committed.

`mise run check` checks both editions: style and format inventory, names and
licenses, source coverage, HarfBuzz shaping, advances and Mono cells,
stylistic alternates, hinting and web encodings. It also regenerates the
private specimen and runs FontBakery's universal profile on each complete
eight-style family in both editions. Reports, including warnings, are in `build/fontbakery/`.
`mise run check-public` checks the public edition alone.

Build and test code is [MIT-licensed](LICENSE-CODE.txt); see
[LICENSE.txt](LICENSE.txt) for the separate font and icon terms.
