import re
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from build import build


STYLES = {
    "Light": (300, "normal"), "LightItalic": (300, "italic"),
    "Regular": (400, "normal"), "Italic": (400, "italic"),
    "Medium": (500, "normal"), "MediumItalic": (500, "italic"),
    "Bold": (700, "normal"), "BoldItalic": (700, "italic"),
}


class PublicShowcaseTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.public = Path(self.temp.name) / "public"
        self.astra = Path(self.temp.name) / "astra"
        self.output = Path(self.temp.name) / "showcase"
        self.astra.mkdir()
        with ZipFile(self.astra / "Astra.zip", "w") as archive:
            files = {"OFL.txt": b"astra notice", "README.md": b"Astra"}
            for cut in ("", "Sans", "Mono"):
                for style in STYLES:
                    suffix = (cut + ("" if style == "Regular" else style)).encode()
                    files[f"Astra{cut}-{style}.woff2"] = b"wOF2astra" + suffix
                    files[f"Astra{cut}-{style}.ttf"] = b"\x00\x01\x00\x00astra" + suffix
            files["SHA256SUMS"] = "".join(
                f"{sha256(data).hexdigest()}  {name}\n" for name, data in files.items()
            ).encode()
            for name, data in files.items():
                archive.writestr(name, data)
                (self.astra / name).write_bytes(data)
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

    def asset_url(self, path):
        return f"{path}?v={sha256((self.output / path).read_bytes()).hexdigest()[:16]}"

    def test_only_requested_public_files_and_notice_are_staged(self):
        (self.public / "ttf/private.ttf").write_bytes(b"private")
        (self.public / "web/private.woff2").write_bytes(b"private")
        self.output.mkdir()
        (self.output / "stale.zip").touch()
        build(self.public, self.astra, self.output)
        self.assertFalse((self.output / "stale.zip").exists())
        self.assertEqual(len(list((self.output / "fonts").glob("Codex*"))), 24)
        self.assertEqual(len(list((self.output / "fonts").iterdir())), 48)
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
        build(self.public, self.astra, self.output)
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

    def test_complete_style_roster_and_default(self):
        build(self.public, self.astra, self.output)
        css = (self.output / "fonts.css").read_text()
        html = (self.output / "index.html").read_text()
        self.assertEqual(css.count("@font-face"), 48)
        self.assertEqual(html.count("data-slant="), 8)
        self.assertIn('value="Regular" data-weight="400" data-slant="normal" selected', html)
        for style, (weight, slant) in STYLES.items():
            self.assertIn(f'value="{style}" data-weight="{weight}" data-slant="{slant}"', html)
            for family in ("Astra", "Astra Sans", "Astra Mono", "Codex Mono", "Codex Sans", "Codex Serif"):
                filename = f"{family.replace(' ', '')}-{style}.woff2"
                url = self.asset_url(f"fonts/{filename}")
                self.assertIn(f'font-family: "{family}"; src: url("{url}") format("woff2"); '
                              f'font-style: {slant}; font-weight: {weight};', css)
                source = self.astra if family.startswith("Astra") else self.public / "web"
                self.assertEqual((self.output / "fonts" / filename).read_bytes(), (source / filename).read_bytes())

    def test_unmatched_astra_screen_cut_is_not_staged(self):
        for file in ("AstraSans-Regular.ttf", "AstraMono-Regular.woff2", "Astra-Light.ttf", "AstraSans-BoldItalic.woff2"):
            with self.subTest(file=file):
                original = (self.astra / file).read_bytes()
                (self.astra / file).write_bytes(original + b"stale")
                with self.assertRaisesRegex(ValueError, file):
                    build(self.public, self.astra, self.output)
                self.assertFalse(self.output.exists())
                (self.astra / file).write_bytes(original)

    def test_stale_astra_checksums_are_rejected(self):
        with ZipFile(self.astra / "Astra.zip", "w") as archive:
            for path in self.astra.iterdir():
                if path.suffix != ".zip":
                    archive.writestr(path.name, b"stale" if path.name == "SHA256SUMS" else path.read_bytes())
        with self.assertRaisesRegex(ValueError, "checksum"):
            build(self.public, self.astra, self.output)
        self.assertFalse(self.output.exists())

    def test_render_assets_use_the_staged_bytes_as_cache_keys(self):
        build(self.public, self.astra, self.output)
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
        self.assertTrue(preloads)
        self.assertTrue(set(preloads).issubset(urls))

        before = self.asset_url("fonts.css")
        (self.public / "web/CodexSans-Regular.woff2").write_bytes(b"wOF2updated")
        build(self.public, self.astra, self.output)
        updated = (self.output / "index.html").read_text()
        self.assertNotIn(before, updated)
        self.assertIn(self.asset_url("fonts.css"), updated)
        self.assertIn(self.asset_url("fonts/CodexSans-Regular.woff2"), updated)

    def test_mixed_astra_builds_do_not_replace_a_good_stage(self):
        build(self.public, self.astra, self.output)
        (self.astra / "Astra-Regular.woff2").write_bytes(b"wOF2other")
        with self.assertRaisesRegex(ValueError, "Astra-Regular"):
            build(self.public, self.astra, self.output)
        self.assertEqual((self.output / "fonts/Astra-Regular.woff2").read_bytes(), b"wOF2astra")

    def test_unexpected_archive_member_is_not_staged(self):
        with ZipFile(self.astra / "Astra.zip", "a") as archive:
            archive.writestr("private.ttf", b"private")
        with self.assertRaisesRegex(ValueError, "Unexpected contents"):
            build(self.public, self.astra, self.output)
        self.assertFalse(self.output.exists())

    def test_mislabeled_woff2_does_not_replace_a_good_stage(self):
        self.output.mkdir()
        (self.output / "index.html").write_text("last good build")
        (self.public / "web/CodexSerif-Italic.woff2").write_bytes(b"\x00\x01\x00\x00")
        with self.assertRaisesRegex(ValueError, "CodexSerif-Italic"):
            build(self.public, self.astra, self.output)
        self.assertEqual((self.output / "index.html").read_text(), "last good build")


if __name__ == "__main__":
    unittest.main()
