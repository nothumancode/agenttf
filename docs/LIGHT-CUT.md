# Codex · Light and Light Italic

## 2.401 · Screen weight

Only the 300s change drawing. Before the existing screen cuts,
[light.py](../src/codex_fonts/light.py) increases vertical and horizontal
pressure separately on the hinted Light and Light Italic masters. Serif
keeps finer horizontals. Short flats at the shoulders move as a unit;
the middle leg of Mono `m` and repeated diagonals get less ink than
ordinary stems. Point numbering, hint programs, advances, layout tables
and the terminal cell graphics are unchanged from 2.400.

Across the upright `H` below the crossbar, the stems go from 60 to 68
units in Mono and Sans (Regular 84) and from 61 to 70 in Serif
(Regular 86). Check `H0O1  rn/m  São João  coffee() != 0x1f;` in both
slants at 12–18 px. The public tests rebuild the prior screen cut from
the pinned masters and compare native grayscale coverage against the new
Light and unchanged Regular of the same slant.

## 2.400 · Original Light masters

The six new files in each format use the **complete** Light and Light
Italic masters from [the pinned IBM Plex archives](../sources.lock.json).
These are not offsets of Regular or sloped copies. The italic angles in
Mono, Sans and Serif are −9°, −11° and −14°. The original 18 desktop
faces match the [v2.3.0 kit](https://github.com/nothumancode/agenttf/releases/download/v2.3.0/Codex-Fonts.zip)
table for table except for versioning in `head` and `name`.

## Mono at terminal sizes

The lighter strokes leave room to lengthen the free-standing zero mark
to 244 units. The middle stroke of `m` lifts 68 units; the top corner of
`r` retreats 28. In `W` the two Light masters have **16 points**, not
the other weights’ 18. The outer tips move in six units and the inner
tips two, leaving 100 units between capitals and 78 between upright
lowercase `w`s. The cursive lowercase `w` keeps its own shape.

Both Light sources have the [15 ppem exception](SCREEN-FIT.md) on
**cap height**, control value 32, not on the lowercase. With native
hinting at 14 / 15 / 16 px, `H0O1` goes from 10 / 9 / 11 rows to
10 / 10 / 11, while `pqy` stays at 7 / 8 / 8 above the baseline.

In XTerm at 15 px, `┬` and `┴` sat one pixel above `─`. The outline
ends matched; the hints did not. The Lights now fit the arms of `┬┴┼`
with the same TrueType function as the straight rule, preserving the
horizontal positioning of the stem. Check the joins at 11–20 px, not
only at even sizes. This correction is confined to the new Lights;
the existing styles retain their original fitting.

Printable cells stay at 600 units. All 1,049 encoded characters remain,
including 32 zero-advance entries; `q` followed by U+0323 shapes to
advances of 600 and 0. Do not substitute the private icon edition when
checking text metrics.

## Controls and prose

The Light `e` and `œ` have very different curve handles near the same
terminal. Moving each tip by half a handle would take about twice as much
from `e`. Each base and its integrated relatives instead share a pair of
measured displacements: `c ç` and `e ę æ œ`. In Sans, empty parentheses
gain 72 units in Light and 64 in Light Italic, leaving 80 and 81 units
of clearance respectively. Ordinary `(12 files)` is unchanged.

Serif keeps text figures by default, lining figures via `lnum` and the
fraction, numerator and denominator features. In Light Italic, source
kerning before `j` varies by opening delimiter. Extra room after `(` and
`[` brings the advances to the family’s italic setting; `{j` needs no
change. Compare `(fig. 4) [from] (just)` with kerning on and off.

## Check a build

Run `mise run check-public` or `mise run check` for both editions. The
public tests compare each style with its matching master and webfont,
including 895 Sans and 930 Serif code points per style. For the shell,
follow the [72 dpi XTerm recipe](SCREEN-FIT.md#check-the-fit) with
`-fa 'Codex Mono:style=Light'` and `-fa 'Codex Mono:style=Light Italic'`.
Try `┌────┬────┐` over `│0O1l│rn m│` and `└────┴────┘`. In a browser,
compare `Refresh() · Açores, Cœur, Ægir` and the Serif examples above
at every size from 12 to 16 px with synthesis disabled.

In typographic menus all eight styles share a family. Four-style menus
pair Light and Light Italic as Regular and Italic under the family name
plus “Light” (“Lig” in the private build, to stay within 31 characters).
Only the 400 weight links to
Bold. These are static fonts, not a variable axis. The terminal and
browser proofs use Linux; other rasterizers and line heights may differ.
