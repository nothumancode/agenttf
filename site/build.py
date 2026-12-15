"""Stage the static showcase using only the unpatched public font build."""

import argparse
import os
import re
import shutil
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from astra.styles import FAMILIES as ASTRA, STYLES as ASTRA_STYLES
from codex_fonts.release import EPOCH, FAMILY_NAMES, FONT_VERSION, STYLES, style_label, write_archive


CODEX = tuple(f"Codex {family}" for family in FAMILY_NAMES)


def stem(family, style):
    return f"{family.replace(' ', '')}-{style}"


def version_assets(stage: Path, text: str) -> str:
    def version(match: re.Match) -> str:
        path = match[1]
        digest = sha256((stage / path).read_bytes()).hexdigest()[:16]
        return f'"{path}?v={digest}'

    return re.sub(r'"([\w./-]+\.(?:css|js|svg|woff2))(?=["#])', version, text)


def stage_astra(astra: Path, stage: Path) -> None:
    files = {"OFL.txt": b""}
    for family in ASTRA:
        for style, _, _ in ASTRA_STYLES:
            files[f"{stem(family, style)}.woff2"] = b"wOF2"
            files[f"{stem(family, style)}.ttf"] = b"\x00\x01\x00\x00"
    with ZipFile(astra / "Astra.zip") as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or set(names) != {*files, "README.md", "SHA256SUMS"}:
            raise ValueError(f"Unexpected contents in {astra / 'Astra.zip'}")
        for name, magic in files.items():
            data = (astra / name).read_bytes()
            if not data or not data.startswith(magic) or data != archive.read(name):
                raise ValueError(f"Invalid or mismatched Astra file: {name}")
        expected = [f"{sha256(archive.read(name)).hexdigest()}  {name}" for name in (*files, "README.md")]
        if sorted(archive.read("SHA256SUMS").decode().splitlines()) != sorted(expected):
            raise ValueError("Invalid Astra checksum manifest")
    shutil.copyfile(astra / "Astra.zip", stage / "Astra.zip")
    shutil.copyfile(astra / "OFL.txt", stage / "Astra-OFL.txt")


def build(public: Path, astra: Path, output: Path) -> None:
    if {style: (weight, "italic" if italic else "normal") for style, weight, italic in ASTRA_STYLES} != STYLES:
        raise ValueError("The type tester requires identical Astra and Codex styles")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / "site"
        shutil.copytree(SITE / "src", stage)
        (stage / "fonts").mkdir()
        notice = (public / "licenses" / "IBM-Plex-OFL-1.1.txt").read_bytes()
        (stage / "OFL.txt").write_bytes(notice)
        shutil.copyfile(ROOT / "LICENSE-CODE.txt", stage / "LICENSE-CODE.txt")
        write_archive(public, stage / "Codex-typefaces.zip", int(os.environ.get("SOURCE_DATE_EPOCH", EPOCH)))
        stage_astra(astra, stage)
        rules = []
        for family in (*ASTRA, *CODEX):
            folder = astra if family in ASTRA else public / "web"
            for style, (weight, slant) in STYLES.items():
                filename = f"{stem(family, style)}.woff2"
                shutil.copyfile(folder / filename, stage / "fonts" / filename)
                rules.append(
                    f'@font-face {{ font-family: "{family}"; '
                    f'src: url("fonts/{filename}") format("woff2"); '
                    f'font-style: {slant}; font-weight: {weight}; font-display: swap; }}'
                )
        options = "".join(
            f'<option value="{style}" data-weight="{weight}" data-slant="{slant}"'
            f'{" selected" if style == "Regular" else ""}>{style_label(style)}</option>'
            for style, (weight, slant) in STYLES.items()
        )
        css = version_assets(stage, "\n".join(rules) + "\n")
        (stage / "fonts.css").write_text(css, encoding="utf-8")
        index = stage / "index.html"
        html = index.read_text(encoding="utf-8").replace("<!-- style options -->", options)
        html = html.replace("<!-- codex version -->", FONT_VERSION)
        index.write_text(version_assets(stage, html), encoding="utf-8")
        if output.exists():
            shutil.rmtree(output)
        stage.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", type=Path, default=ROOT / "dist/public",
                        help="dist/public from a canonical public build (default: this checkout)")
    parser.add_argument("--astra", type=Path, default=ROOT / "dist/astra",
                        help="dist/astra from the Astra build (default: this checkout)")
    args = parser.parse_args()
    try:
        build(args.public, args.astra, ROOT / "build/showcase")
    except FileNotFoundError as error:
        parser.exit(1, f"Missing {error.filename}. Run 'mise run public' and 'uv run --frozen python astra/build.py' first.\n")
    print("Staged build/showcase/ — serve this directory, not the repository or dist/.")
