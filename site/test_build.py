import json
import re
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from build import BLOOD_STYLES, FABLE_STYLES, OPUS_STYLES, SONNET_STYLES, build


STYLES = {
    "Light": (300, "normal"), "LightItalic": (300, "italic"),
    "Regular": (400, "normal"), "Italic": (400, "italic"),
    "Medium": (500, "normal"), "MediumItalic": (500, "italic"),
    "Bold": (700, "normal"), "BoldItalic": (700, "italic"),
}
FAMILIES = {
    "astra": "Astra", "astra-sans": "Astra Sans", "astra-mono": "Astra Mono",
    "mono": "Codex Mono", "sans": "Codex Sans", "serif": "Codex Serif",
    "opus": "Opus", "opus-mono": "Opus Mono", "opus-sans": "Opus Sans", "opus-serif": "Opus Serif",
    "fable": "Fable", "fable-mono": "Fable Mono", "fable-sans": "Fable Sans", "fable-serif": "Fable Serif",
    "sonnet": "Sonnet", "sonnet-mono": "Sonnet Mono", "sonnet-sans": "Sonnet Sans", "sonnet-serif": "Sonnet Serif",
    "blood": "Blood", "blood-mono": "Blood Mono", "blood-sans": "Blood Sans", "blood-serif": "Blood Serif",
}


class PublicShowcaseTest(unittest.TestCase):
    def write_kit(self, folder, collection, files):
        checksums = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in files.items())
        with ZipFile(folder / f"{collection}.zip", "w") as archive:
            for name, data in {**files, "SHA256SUMS": checksums.encode()}.items():
                archive.writestr(name, data)
                (folder / name).write_bytes(data)
        if collection in ("Fable", "Sonnet", "Blood"):
            digest = sha256((folder / f"{collection}.zip").read_bytes()).hexdigest()
            (folder / f"{collection}.zip.sha256").write_text(f"{digest}  {collection}.zip\n")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.public = Path(self.temp.name) / "public"
        self.astra = Path(self.temp.name) / "astra"
        self.opus = Path(self.temp.name) / "opus"
        self.fable = Path(self.temp.name) / "fable"
        self.sonnet = Path(self.temp.name) / "sonnet"
        self.blood = Path(self.temp.name) / "blood"
        self.output = Path(self.temp.name) / "showcase"
        for folder, collection, cuts in [
            (self.astra, "Astra", ("", "Sans", "Mono")),
            (self.opus, "Opus", ("", "Mono", "Sans", "Serif")),
            (self.fable, "Fable", ("", "Mono", "Sans", "Serif")),
            (self.sonnet, "Sonnet", ("", "Mono", "Sans", "Serif")),
            (self.blood, "Blood", ("", "Mono", "Sans", "Serif")),
        ]:
            folder.mkdir()
            prefix = collection.lower().encode()
            files = {"OFL.txt": prefix + b" notice", "README.md": collection.encode()}
            for cut in cuts:
                for style in STYLES:
                    suffix = (cut + ("" if style == "Regular" else style)).encode()
                    files[f"{collection}{cut}-{style}.woff2"] = b"wOF2" + prefix + suffix
                    files[f"{collection}{cut}-{style}.ttf"] = b"\x00\x01\x00\x00" + prefix + suffix
            if collection in ("Opus", "Fable", "Sonnet", "Blood"):
                families = [{"key": k, "family": f} for k, f in FAMILIES.items() if f.startswith(collection)]
                styles = []
                for row in families:
                    for style, (weight, slant) in STYLES.items():
                        prefix = row["family"].replace(" ", "")
                        stem = f"{prefix}-{style}"
                        styles.append({**row, "style": style, "weight": weight, "italic": slant == "italic",
                                       "postscript": f"{prefix}AgenTTF-{style}",
                                       "css": {"font-weight": weight, "font-style": slant},
                                       "ttf": f"{stem}.ttf", "woff2": f"{stem}.woff2"})
                metadata = {
                    "family": collection, "version": "2.000" if collection == "Opus" else "1.000",
                    "license": "OFL-1.1", "families": families, "styles": styles,
                }
                if collection == "Blood":
                    files["Blood.ttc"] = b"ttcf\x00\x01\x00\x00" + len(styles).to_bytes(4, "big")
                    metadata["version"] = "1.101"
                    metadata["collection"] = {"file": "Blood.ttc", "faces": [s["ttf"] for s in styles]}
                files["manifest.json"] = json.dumps(metadata).encode()
                if collection == "Opus":
                    self.opus_files = files
                elif collection == "Fable":
                    self.fable_files = files
                elif collection == "Blood":
                    self.blood_files = files
                else:
                    self.sonnet_files = files
            self.write_kit(folder, collection, files)
        (self.public / "ttf").mkdir(parents=True)
        (self.public / "web").mkdir()
        (self.public / "licenses").mkdir()
        (self.public / "licenses/IBM-Plex-OFL-1.1.txt").write_bytes(b"public notice")
        (self.public / "README.txt").write_text("Codex")
        (self.public / "sources.json").write_text("{}")
        for family in ("Mono", "Sans", "Serif"):
            for style in STYLES:
                stem = f"Codex{family}-{style}"
                (self.public / "ttf" / f"{stem}.ttf").write_bytes(b"\x00\x01\x00\x00" + stem.encode())
                (self.public / "web" / f"{stem}.woff2").write_bytes(b"wOF2" + stem.encode())

    def build(self):
        build(self.public, self.astra, self.opus, self.fable, self.sonnet, self.blood, self.output)

    def asset_url(self, path):
        return f"{path}?v={sha256((self.output / path).read_bytes()).hexdigest()[:16]}"

    def test_only_requested_public_files_and_notice_are_staged(self):
        (self.public / "ttf/private.ttf").write_bytes(b"private")
        (self.public / "web/private.woff2").write_bytes(b"private")
        (self.fable / "unreleased.woff2").write_bytes(b"private")
        self.output.mkdir()
        (self.output / "stale.zip").touch()
        self.build()
        self.assertFalse((self.output / "stale.zip").exists())
        self.assertEqual(len(list((self.output / "fonts").glob("Codex*"))), 24)
        self.assertEqual(len(list((self.output / "fonts").glob("Opus*"))), 32)
        self.assertEqual(len(list((self.output / "fonts").glob("Fable*"))), 32)
        self.assertEqual(len(list((self.output / "fonts").glob("Sonnet*"))), 32)
        self.assertEqual(len(list((self.output / "fonts").glob("Blood*"))), 32)
        self.assertEqual(len(list((self.output / "fonts").iterdir())), len(STYLES) * len(FAMILIES))
        self.assertFalse((self.output / "fonts/private.woff2").exists())
        self.assertEqual((self.output / "OFL.txt").read_bytes(), b"public notice")
        with ZipFile(self.output / "Codex-typefaces.zip") as archive:
            self.assertEqual(len(archive.namelist()), 52)
            self.assertFalse(any("private" in name for name in archive.namelist()))
            self.assertEqual(archive.read("licenses/IBM-Plex-OFL-1.1.txt"), b"public notice")
            manifest = archive.read("SHA256SUMS").decode().splitlines()
            checksums = {name: digest for digest, name in (line.split("  ") for line in manifest)}
            self.assertEqual(set(checksums), set(archive.namelist()) - {"SHA256SUMS"})
            for name, checksum in checksums.items():
                self.assertEqual(archive.read(name), (self.public / name).read_bytes())
                self.assertEqual(checksum, sha256(archive.read(name)).hexdigest())
        css = (self.output / "fonts.css").read_text()
        for family in ("Mono", "Sans", "Serif"):
            url = self.asset_url(f"fonts/Codex{family}-MediumItalic.woff2")
            self.assertIn(f'url("{url}") format("woff2"); font-style: italic; font-weight: 500;', css)
        self.assertIn('value="MediumItalic" data-weight="500" data-slant="italic"', (self.output / "index.html").read_text())

    def test_astra_specimen_download_and_notice_match(self):
        (self.astra / "unreleased.woff2").touch()
        self.build()
        self.assertFalse((self.output / "fonts/unreleased.woff2").exists())
        self.assertEqual((self.output / "Astra.zip").read_bytes(), (self.astra / "Astra.zip").read_bytes())
        self.assertEqual((self.output / "Astra-OFL.txt").read_bytes(), b"astra notice")
        for cut in ("", "Sans", "Mono"):
            path = f"fonts/Astra{cut}-Regular.woff2"
            self.assertEqual((self.output / path).read_bytes(), b"wOF2astra" + cut.encode())
            url = self.asset_url(path)
            family = f"Astra {cut}".strip()
            self.assertIn(f'font-family: "{family}"; src: url("{url}") format("woff2"); '
                          'font-style: normal; font-weight: 400;', (self.output / "fonts.css").read_text())
            self.assertIn(f'>{family}</option>', (self.output / "index.html").read_text())

    def test_opus_download_version_and_notice_match(self):
        self.build()
        self.assertEqual((self.output / "Opus.zip").read_bytes(), (self.opus / "Opus.zip").read_bytes())
        self.assertEqual((self.output / "Opus-OFL.txt").read_bytes(), b"opus notice")
        html = (self.output / "index.html").read_text()
        self.assertIn('value="opus">Opus</option>', html)
        self.assertIn('data-family="opus" href="#tester"', html)
        self.assertIn('href="Opus-OFL.txt"', html)
        self.assertEqual(html.count('href="Opus.zip" download'), 2)
        self.assertIn("2.000 · 32 TTFs + 32 WOFF2s", html)
        self.assertNotIn("local(", (self.output / "fonts.css").read_text())

    def test_collection_navigation_and_counts(self):
        self.build()
        html = (self.output / "index.html").read_text()
        self.assertIn(f"{len(FAMILIES)} families · {len(FAMILIES) * len(STYLES)} styles", html)
        self.assertIn(f'content="Try all {len(FAMILIES) * len(STYLES)} ', html)
        self.assertNotIn("<!--", html)
        collections = ["astra", "codex", "opus", "fable", "sonnet", "blood"]
        self.assertEqual(html.count('class="masthead"'), 1)
        self.assertEqual(html.count('class="collections"'), 1)
        nav = re.search(r'<nav aria-label="Collections"(.*?)</nav>', html, re.S)[1]
        self.assertEqual(re.findall(r'href="#(.*?)"', nav), collections)
        self.assertIn(f'src="{self.asset_url("stage.js")}"', html)
        for current in collections:
            self.assertEqual(html.count(f'href="#{current}"'), 1)
            self.assertEqual(html.count(f'id="{current}"'), 1)

    def test_fable_download_version_checksum_and_notice_match(self):
        self.build()
        for name in ("Fable.zip", "Fable.zip.sha256"):
            self.assertEqual((self.output / name).read_bytes(), (self.fable / name).read_bytes())
        self.assertEqual((self.output / "Fable-OFL.txt").read_bytes(), b"fable notice")
        html = (self.output / "index.html").read_text()
        self.assertIn('href="Fable-OFL.txt"', html)
        self.assertEqual(html.count('href="Fable.zip" download'), 2)
        self.assertIn('href="Fable.zip.sha256" download', html)
        self.assertIn("1.000 · 32 TTFs + 32 WOFF2s", html)
        for key in ("fable", "fable-mono", "fable-sans", "fable-serif"):
            self.assertEqual(html.count(f'data-family="{key}"'), 1)
            self.assertIn(f'id="{key}"', html)

    def test_sonnet_download_version_checksum_and_notice_match(self):
        self.build()
        for name in ("Sonnet.zip", "Sonnet.zip.sha256"):
            self.assertEqual((self.output / name).read_bytes(), (self.sonnet / name).read_bytes())
        self.assertEqual((self.output / "Sonnet-OFL.txt").read_bytes(), b"sonnet notice")
        html = (self.output / "index.html").read_text()
        self.assertIn('href="Sonnet-OFL.txt"', html)
        self.assertEqual(html.count('href="Sonnet.zip" download'), 2)
        self.assertIn('href="Sonnet.zip.sha256" download', html)
        self.assertEqual(html.count("1.000 · 32 TTFs + 32 WOFF2s"), 2)
        for key in ("sonnet", "sonnet-mono", "sonnet-sans", "sonnet-serif"):
            self.assertEqual(html.count(f'data-family="{key}"'), 1)
            self.assertIn(f'id="{key}"', html)

    def test_blood_proofs_and_clock_are_self_contained(self):
        self.build()
        html = (self.output / "index.html").read_text()
        for file in ("Blood.ttc", "Blood.zip", "Blood.zip.sha256"):
            self.assertEqual((self.output / file).read_bytes(), (self.blood / file).read_bytes())
        self.assertEqual((self.output / "Blood-OFL.txt").read_bytes(), b"blood notice")
        self.assertIn('href="Blood-OFL.txt"', html)
        self.assertIn("1.101 · Open Blood.ttc to install all 32 styles.", html)
        self.assertEqual(html.count('href="Blood.ttc" download'), 2)
        self.assertIn('href="Blood.zip" download', html)
        self.assertIn('href="Blood.zip.sha256" download', html)
        for key in ("blood", "blood-mono", "blood-sans", "blood-serif"):
            self.assertEqual(html.count(f'data-family="{key}"'), 1)
            self.assertIn(f'id="{key}"', html)
        self.assertIn('href="https://blood-lang.org/"', html)
        pulse = (self.output / "pulse.js").read_text()
        self.assertIn(f'src="{self.asset_url("pulse.js")}"', html)
        self.assertNotIn("{/* Blood outlines */}", pulse)
        masters = json.loads(re.search(r"const masters = (.*);", pulse)[1])
        self.assertEqual(list(masters), ["Blood", "Blood Mono", "Blood Sans", "Blood Serif"])
        for glyph, count in zip("BLOD", (3, 1, 2, 2)):
            groups = [[len(path) for path in face[glyph]] for face in masters.values()]
            self.assertEqual(len(groups[0]), count)
            self.assertTrue(all(group == groups[0] for group in groups))
            self.assertTrue(all(n > 2 and n % 4 == 2 for n in groups[0]))
        self.assertIn(f'data-module="{self.asset_url("pulse/pulse.wasm")}"', html)
        self.assertIn(f'href="{self.asset_url("pulse/pulse.blood")}" download', html)
        self.assertTrue((self.output / "pulse/pulse.wasm").read_bytes().startswith(b"\x00asm"))
        from html import unescape
        source = (self.output / "pulse/pulse.blood").read_text()
        proof = re.search(r'id="blood-mono".*?<code>(.*?)</code>', html, re.S)[1]
        self.assertIn(unescape(re.sub(r"<.*?>", "", proof)), source)

    def test_sonnet_verse_has_ten_syllables_and_marks_line_up(self):
        self.build()
        html = (self.output / "index.html").read_text()
        verse = re.search(r'<p class="verse">(.*?)</p>', html)[1]
        beats = re.findall(r'<span class="(\w+)">', verse)
        self.assertEqual(beats, ["light", "heavy"] * 5 + ["close"])
        self.assertEqual(re.sub(r"<.*?>", "", verse), "Shall I compare thee to a summer’s day?")
        poem = re.findall(r"<span>(.*?)</span>", re.search(r'<div class="poem">(.*?)</div>', html, re.S)[1])
        self.assertEqual(len(poem), 14)
        scan = re.sub(r"<.*?>", "", re.search(r'id="sonnet-mono".*?<pre.*?>(.*?)</pre>', html, re.S)[1]).split("\n")
        for line in poem[:2]:
            marks = scan[scan.index(line) - 1]
            self.assertEqual("".join(marks.split()), "x/" * 5)
            for at, mark in enumerate(marks):
                if mark != " ":
                    self.assertIn(line[at].lower(), "aeiouy")

    def test_complete_style_roster_and_default(self):
        self.build()
        css = (self.output / "fonts.css").read_text()
        html = (self.output / "index.html").read_text()
        self.assertEqual(css.count("@font-face"), len(STYLES) * len(FAMILIES))
        menu = re.search(r'<select id="family">(.*?)</select>', html, re.S)[1]
        self.assertEqual(re.findall(r'<option value="([^"]+)">([^<]+)</option>', menu), list(FAMILIES.items()))
        self.assertCountEqual(re.findall(r'data-family="([^"]+)"', html), FAMILIES)
        screen = (self.output / "screen.css").read_text()
        self.assertIn("font-synthesis: none", screen)
        for key, family in FAMILIES.items():
            self.assertIn(f'--{key}: "{family}"', screen)
        self.assertEqual(html.count("data-slant="), 8)
        self.assertIn('value="Regular" data-weight="400" data-slant="normal" selected', html)
        for style, (weight, slant) in STYLES.items():
            self.assertIn(f'value="{style}" data-weight="{weight}" data-slant="{slant}"', html)
            for family in FAMILIES.values():
                filename = f"{family.replace(' ', '')}-{style}.woff2"
                url = self.asset_url(f"fonts/{filename}")
                self.assertIn(f'font-family: "{family}"; src: url("{url}") format("woff2"); '
                              f'font-style: {slant}; font-weight: {weight};', css)
                source = {"Astra": self.astra, "Codex": self.public / "web", "Opus": self.opus,
                          "Fable": self.fable, "Sonnet": self.sonnet, "Blood": self.blood}[family.split()[0]]
                self.assertEqual((self.output / "fonts" / filename).read_bytes(), (source / filename).read_bytes())

    def test_mismatched_opus_roster_is_not_staged(self):
        with patch("build.OPUS_STYLES", OPUS_STYLES[:-1]):
            with self.assertRaisesRegex(ValueError, "identical"):
                self.build()
        self.assertFalse(self.output.exists())

    def test_original_opus_cannot_stand_in_for_a_missing_family(self):
        families = tuple(family for family in FAMILIES.values() if family.startswith("Opus"))
        for missing in families:
            with self.subTest(missing=missing), patch("build.OPUS", tuple(f for f in families if f != missing)):
                with self.assertRaisesRegex(ValueError, "Mono, Sans and Serif"):
                    self.build()
        self.assertFalse(self.output.exists())

    def test_duplicate_opus_cut_with_valid_checksums_is_not_staged(self):
        self.opus_files["OpusSerif-BoldItalic.woff2"] = self.opus_files["Opus-BoldItalic.woff2"]
        self.write_kit(self.opus, "Opus", self.opus_files)
        with self.assertRaisesRegex(ValueError, "Duplicate font"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_incomplete_or_mislabeled_opus_manifest_is_not_staged(self):
        for field in ("families", "styles"):
            with self.subTest(field=field):
                metadata = json.loads(self.opus_files["manifest.json"])
                if field == "families":
                    metadata[field].pop()
                else:
                    metadata[field][-1]["woff2"] = "Opus-BoldItalic.woff2"
                self.write_kit(self.opus, "Opus", {**self.opus_files, "manifest.json": json.dumps(metadata).encode()})
                with self.assertRaisesRegex(ValueError, field):
                    self.build()
                self.assertFalse(self.output.exists())

    def test_unmatched_astra_screen_cut_is_not_staged(self):
        for file in ("AstraSans-Regular.ttf", "AstraMono-Regular.woff2", "Astra-Light.ttf", "AstraSans-BoldItalic.woff2"):
            with self.subTest(file=file):
                original = (self.astra / file).read_bytes()
                (self.astra / file).write_bytes(original + b"stale")
                with self.assertRaisesRegex(ValueError, file):
                    self.build()
                self.assertFalse(self.output.exists())
                (self.astra / file).write_bytes(original)

    def test_stale_astra_checksums_are_rejected(self):
        with ZipFile(self.astra / "Astra.zip", "w") as archive:
            for path in self.astra.iterdir():
                if path.suffix != ".zip":
                    archive.writestr(path.name, b"stale" if path.name == "SHA256SUMS" else path.read_bytes())
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_render_assets_use_the_staged_bytes_as_cache_keys(self):
        self.build()
        html = (self.output / "index.html").read_text()
        css = (self.output / "fonts.css").read_text()
        for asset in self.output.iterdir():
            if asset.suffix in {".js", ".css", ".svg"}:
                self.assertIn(f'"{self.asset_url(asset.name)}"', html)
        self.assertIn(f'src="{self.asset_url("mark.svg")}#on-dark"', html)
        self.assertIn('href="Astra.zip"', html)
        self.assertIn('href="Codex-typefaces.zip"', html)
        urls = re.findall(r'url\("([^"]+)"\)', css)
        self.assertCountEqual(urls, [self.asset_url(f"fonts/{p.name}") for p in (self.output / "fonts").iterdir()])
        preloads = re.findall(r'rel="preload" href="([^"]+)"', html)
        self.assertEqual(preloads, [self.asset_url(f"fonts/{name}-Regular.woff2") for name in ("Astra", "CodexSans")])
        self.assertTrue(set(preloads).issubset(urls))
        routes = json.loads(re.search(r"const priority = (.*?);", html)[1])
        self.assertIn("for (const href of priority[location.hash] || [])", html)
        self.assertCountEqual(routes["#opus"], [
            self.asset_url(f"fonts/Opus-{style}.woff2") for style in ("Light", "Regular", "Medium", "Bold")
        ])
        self.assertCountEqual(routes["#tester"], [
            self.asset_url(f"fonts/Astra-{style}.woff2") for style in ("Light", "Medium", "Bold")
        ])
        self.assertEqual(routes["#fable"], [self.asset_url("fonts/Fable-Bold.woff2")])
        self.assertEqual(routes["#sonnet"], [
            self.asset_url(f"fonts/{name}.woff2") for name in ("Sonnet-Medium", "SonnetSerif-Regular")
        ])
        self.assertEqual(routes["#blood"], [
            self.asset_url(f"fonts/{name}.woff2")
            for name in ("Blood-Bold", "BloodMono-Regular", "BloodSans-Regular")
        ])
        self.assertEqual(routes["#codex"], [self.asset_url("fonts/CodexMono-Bold.woff2")])
        for fonts in routes.values():
            self.assertTrue(set(fonts).issubset(urls))

        before = self.asset_url("fonts.css")
        (self.public / "web/CodexSans-Regular.woff2").write_bytes(b"wOF2updated")
        self.build()
        updated = (self.output / "index.html").read_text()
        self.assertNotIn(before, updated)
        self.assertIn(self.asset_url("fonts.css"), updated)
        self.assertIn(self.asset_url("fonts/CodexSans-Regular.woff2"), updated)

    def test_mixed_astra_builds_do_not_replace_a_good_stage(self):
        self.build()
        (self.astra / "Astra-Regular.woff2").write_bytes(b"wOF2other")
        with self.assertRaisesRegex(ValueError, "Astra-Regular"):
            self.build()
        self.assertEqual((self.output / "fonts/Astra-Regular.woff2").read_bytes(), b"wOF2astra")

    def test_unexpected_archive_member_is_not_staged(self):
        with ZipFile(self.astra / "Astra.zip", "a") as archive:
            archive.writestr("private.ttf", b"private")
        with self.assertRaisesRegex(ValueError, "Unexpected contents"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_mixed_and_unexpected_opus_files_do_not_replace_a_good_stage(self):
        self.build()
        for file in ("Opus-LightItalic.ttf", "Opus-Medium.woff2", "OpusMono-Regular.ttf",
                     "OpusSans-Italic.woff2", "OpusSerif-BoldItalic.ttf", "OFL.txt", "manifest.json"):
            with self.subTest(file=file):
                original = (self.opus / file).read_bytes()
                (self.opus / file).write_bytes(original + b"stale")
                with self.assertRaisesRegex(ValueError, file):
                    self.build()
                (self.opus / file).write_bytes(original)
        with ZipFile(self.opus / "Opus.zip", "a") as archive:
            archive.writestr("private.ttf", b"private")
        with self.assertRaisesRegex(ValueError, "Unexpected contents"):
            self.build()
        self.assertEqual((self.output / "fonts/Opus-Medium.woff2").read_bytes(), b"wOF2opusMedium")
        self.assertEqual((self.output / "Opus-OFL.txt").read_bytes(), b"opus notice")

    def test_mislabeled_woff2_does_not_replace_a_good_stage(self):
        self.output.mkdir()
        (self.output / "index.html").write_text("last good build")
        (self.public / "web/CodexSerif-Italic.woff2").write_bytes(b"\x00\x01\x00\x00")
        with self.assertRaisesRegex(ValueError, "CodexSerif-Italic"):
            self.build()
        self.assertEqual((self.output / "index.html").read_text(), "last good build")

    def test_fable_requires_four_distinct_families(self):
        families = tuple(family for family in FAMILIES.values() if family.startswith("Fable"))
        for missing in families:
            with self.subTest(missing=missing), patch("build.FABLE", tuple(f for f in families if f != missing)):
                with self.assertRaisesRegex(ValueError, "Mono, Sans and Serif"):
                    self.build()
        self.fable_files["FableSerif-BoldItalic.ttf"] = self.fable_files["Fable-BoldItalic.ttf"]
        self.write_kit(self.fable, "Fable", self.fable_files)
        with self.assertRaisesRegex(ValueError, "Duplicate font"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_sonnet_requires_four_distinct_families_and_all_styles(self):
        families = tuple(family for family in FAMILIES.values() if family.startswith("Sonnet"))
        for missing in families:
            with self.subTest(missing=missing), patch("build.SONNET", tuple(f for f in families if f != missing)):
                with self.assertRaisesRegex(ValueError, "Mono, Sans and Serif"):
                    self.build()
        with patch("build.SONNET_STYLES", SONNET_STYLES[:-1]):
            with self.assertRaisesRegex(ValueError, "identical"):
                self.build()
        metadata = json.loads(self.sonnet_files["manifest.json"])
        metadata["styles"][-1]["postscript"] = "Sonnet-BoldItalic"
        self.write_kit(self.sonnet, "Sonnet", {**self.sonnet_files, "manifest.json": json.dumps(metadata).encode()})
        with self.assertRaisesRegex(ValueError, "Unexpected styles in Sonnet"):
            self.build()
        self.sonnet_files["SonnetSerif-BoldItalic.ttf"] = self.sonnet_files["Sonnet-BoldItalic.ttf"]
        self.write_kit(self.sonnet, "Sonnet", self.sonnet_files)
        with self.assertRaisesRegex(ValueError, "Duplicate font"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_mixed_sonnet_files_do_not_replace_a_good_stage(self):
        self.build()
        original = (self.output / "Sonnet.zip").read_bytes()
        for file in ("Sonnet-Medium.woff2", "SonnetMono-Italic.ttf", "SonnetSerif-Light.woff2",
                     "manifest.json", "OFL.txt", "Sonnet.zip.sha256"):
            with self.subTest(file=file):
                path = self.sonnet / file
                data = path.read_bytes()
                path.write_bytes(data + b"stale")
                with self.assertRaisesRegex(ValueError, file):
                    self.build()
                path.write_bytes(data)
        self.assertEqual((self.output / "Sonnet.zip").read_bytes(), original)

    def test_blood_requires_four_distinct_families_and_all_styles(self):
        families = tuple(family for family in FAMILIES.values() if family.startswith("Blood"))
        for missing in families:
            with self.subTest(missing=missing), patch("build.BLOOD", tuple(f for f in families if f != missing)):
                with self.assertRaisesRegex(ValueError, "Mono, Sans and Serif"):
                    self.build()
        with patch("build.BLOOD_STYLES", BLOOD_STYLES[:-1]):
            with self.assertRaisesRegex(ValueError, "identical"):
                self.build()
        metadata = json.loads(self.blood_files["manifest.json"])
        metadata["styles"][-1]["postscript"] = "Blood-BoldItalic"
        self.write_kit(self.blood, "Blood", {**self.blood_files, "manifest.json": json.dumps(metadata).encode()})
        with self.assertRaisesRegex(ValueError, "Unexpected styles in Blood"):
            self.build()
        self.blood_files["BloodSerif-BoldItalic.ttf"] = self.blood_files["Blood-BoldItalic.ttf"]
        self.write_kit(self.blood, "Blood", self.blood_files)
        with self.assertRaisesRegex(ValueError, "Duplicate font"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_blood_collection_must_include_the_complete_roster(self):
        wrong = b"ttcf\x00\x01\x00\x00" + (31).to_bytes(4, "big")
        self.write_kit(self.blood, "Blood", {**self.blood_files, "Blood.ttc": wrong})
        with self.assertRaisesRegex(ValueError, "Blood.ttc"):
            self.build()
        metadata = json.loads(self.blood_files["manifest.json"])
        metadata["collection"]["faces"].pop()
        self.write_kit(self.blood, "Blood", {**self.blood_files, "manifest.json": json.dumps(metadata).encode()})
        with self.assertRaisesRegex(ValueError, "Unexpected collection"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_mixed_blood_files_do_not_replace_a_good_stage(self):
        self.build()
        original = (self.output / "Blood.zip").read_bytes()
        for file in ("Blood.ttc", "Blood-Medium.woff2", "BloodMono-Italic.ttf", "BloodSerif-Light.woff2",
                     "manifest.json", "OFL.txt", "Blood.zip.sha256"):
            with self.subTest(file=file):
                path = self.blood / file
                data = path.read_bytes()
                path.write_bytes(data + b"stale")
                with self.assertRaisesRegex(ValueError, file):
                    self.build()
                path.write_bytes(data)
        self.assertEqual((self.output / "Blood.zip").read_bytes(), original)

    def test_missing_or_duplicated_fable_styles_are_not_staged(self):
        for cuts in (FABLE_STYLES[:-1], FABLE_STYLES + FABLE_STYLES[-1:]):
            with self.subTest(cuts=cuts), patch("build.FABLE_STYLES", cuts):
                with self.assertRaisesRegex(ValueError, "identical"):
                    self.build()
        self.assertFalse(self.output.exists())

    def test_fable_manifest_must_describe_all_real_cuts(self):
        for damage in (
            lambda m: m["families"].pop(),
            lambda m: m["styles"].pop(),
            lambda m: m["styles"].append(m["styles"][0]),
            lambda m: m["styles"][-1].update(postscript="Fable-BoldItalic"),
            lambda m: m["styles"][8].update(woff2="Fable-Light.woff2"),
            lambda m: m["styles"][11].update(italic=False),
            lambda m: m["styles"][24].update(weight=400),
            lambda m: m["styles"][21]["css"].update({"font-style": "normal"}),
            lambda m: m.update(license="wrong license"),
        ):
            metadata = json.loads(self.fable_files["manifest.json"])
            damage(metadata)
            self.write_kit(self.fable, "Fable", {**self.fable_files, "manifest.json": json.dumps(metadata).encode()})
            with self.assertRaisesRegex(ValueError, "Unexpected"):
                self.build()
            self.assertFalse(self.output.exists())

    def test_mixed_and_unexpected_fable_files_do_not_replace_a_good_stage(self):
        self.build()
        original = (self.output / "Fable.zip").read_bytes()
        for file in ("Fable-Bold.ttf", "FableMono-MediumItalic.woff2", "FableSans-Italic.ttf",
                     "FableSerif-Light.woff2", "manifest.json", "OFL.txt", "Fable.zip.sha256"):
            with self.subTest(file=file):
                path = self.fable / file
                data = path.read_bytes()
                path.write_bytes(data + b"stale")
                with self.assertRaisesRegex(ValueError, file):
                    self.build()
                path.write_bytes(data)
        with ZipFile(self.fable / "Fable.zip", "a") as archive:
            archive.writestr("unreleased.ttf", b"private")
        with self.assertRaisesRegex(ValueError, "Unexpected contents"):
            self.build()
        self.assertEqual((self.output / "Fable.zip").read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
