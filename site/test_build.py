import json
import re
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from build import OPUS_STYLES, build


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
}


class PublicShowcaseTest(unittest.TestCase):
    def write_kit(self, folder, collection, files):
        checksums = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in files.items())
        with ZipFile(folder / f"{collection}.zip", "w") as archive:
            for name, data in {**files, "SHA256SUMS": checksums.encode()}.items():
                archive.writestr(name, data)
                (folder / name).write_bytes(data)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.public = Path(self.temp.name) / "public"
        self.astra = Path(self.temp.name) / "astra"
        self.opus = Path(self.temp.name) / "opus"
        self.output = Path(self.temp.name) / "showcase"
        for folder, collection, cuts in [
            (self.astra, "Astra", ("", "Sans", "Mono")),
            (self.opus, "Opus", ("", "Mono", "Sans", "Serif")),
        ]:
            folder.mkdir()
            prefix = collection.lower().encode()
            files = {"OFL.txt": prefix + b" notice", "README.md": collection.encode()}
            for cut in cuts:
                for style in STYLES:
                    suffix = (cut + ("" if style == "Regular" else style)).encode()
                    files[f"{collection}{cut}-{style}.woff2"] = b"wOF2" + prefix + suffix
                    files[f"{collection}{cut}-{style}.ttf"] = b"\x00\x01\x00\x00" + prefix + suffix
            if collection == "Opus":
                families = [{"key": k, "family": f} for k, f in FAMILIES.items() if k.startswith("opus")]
                styles = []
                for row in families:
                    for style, (weight, slant) in STYLES.items():
                        stem = f"{row['family'].replace(' ', '')}-{style}"
                        styles.append({**row, "style": style, "weight": weight, "italic": slant == "italic",
                                       "ttf": f"{stem}.ttf", "woff2": f"{stem}.woff2"})
                files["manifest.json"] = json.dumps({
                    "family": "Opus", "version": "1.100", "license": "OFL-1.1", "families": families, "styles": styles,
                }).encode()
                self.opus_files = files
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
        build(self.public, self.astra, self.opus, self.output)

    def asset_url(self, path):
        return f"{path}?v={sha256((self.output / path).read_bytes()).hexdigest()[:16]}"

    def test_only_requested_public_files_and_notice_are_staged(self):
        (self.public / "ttf/private.ttf").write_bytes(b"private")
        (self.public / "web/private.woff2").write_bytes(b"private")
        self.output.mkdir()
        (self.output / "stale.zip").touch()
        self.build()
        self.assertFalse((self.output / "stale.zip").exists())
        self.assertEqual(len(list((self.output / "fonts").glob("Codex*"))), 24)
        self.assertEqual(len(list((self.output / "fonts").glob("Opus*"))), 32)
        self.assertEqual(len(list((self.output / "fonts").iterdir())), 80)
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
        self.assertIn("1.100 · 32 TTFs + 32 WOFF2s", html)
        self.assertIn("Ten families · 80 styles", html)
        self.assertIn('content="Try all 80 ', html)
        self.assertNotIn("local(", (self.output / "fonts.css").read_text())
        for current in ("astra", "codex", "opus"):
            nav = re.search(f'aria-label="Collections from {current.title()}"(.*?)</nav>', html, re.S)[1]
            self.assertEqual(re.findall(r'href="#(.*?)"', nav), ["astra", "codex", "opus"])
            self.assertEqual(nav.count("aria-current"), 1)
            self.assertIn(f'href="#{current}" aria-current="location"', nav)

    def test_complete_style_roster_and_default(self):
        self.build()
        css = (self.output / "fonts.css").read_text()
        html = (self.output / "index.html").read_text()
        self.assertEqual(css.count("@font-face"), 80)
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
                source = {"Astra": self.astra, "Codex": self.public / "web", "Opus": self.opus}[family.split()[0]]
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
        title = re.search(r'if \(location.hash === "#opus"\) \{\s+for \(const href of (\[.*?\])\)', html)
        self.assertIsNotNone(title)
        title_fonts = json.loads(title[1])
        self.assertCountEqual(title_fonts, [
            self.asset_url(f"fonts/Opus-{style}.woff2") for style in ("Light", "Regular", "Medium", "Bold")
        ])
        self.assertTrue(set(title_fonts).issubset(urls))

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


if __name__ == "__main__":
    unittest.main()
