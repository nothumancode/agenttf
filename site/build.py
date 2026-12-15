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
sys.path.insert(0, str(ROOT / "src"))
from codex_fonts.release import EPOCH, FAMILY_NAMES, FONT_VERSION, STYLES, style_label, write_archive


ASTRA = {"Astra": "Astra-Regular", "Astra Sans": "AstraSans-Regular", "Astra Mono": "AstraMono-Regular"}


def version_assets(stage: Path, text: str) -> str:
    def version(match: re.Match) -> str:
        path = match[1]
        digest = sha256((stage / path).read_bytes()).hexdigest()[:16]
        return f'"{path}?v={digest}'

    return re.sub(r'"([\w./-]+\.(?:css|js|svg|woff2))(?=["#])', version, text)


def stage_astra(astra: Path, stage: Path) -> None:
    files = {"OFL.txt": b""}
    for stem in ASTRA.values():
        files[f"{stem}.woff2"] = b"wOF2"
        files[f"{stem}.ttf"] = b"\x00\x01\x00\x00"
    with ZipFile(astra / "Astra.zip") as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or set(names) != {*files, "README.md", "SHA256SUMS"}:
            raise ValueError(f"Unexpected contents in {astra / 'Astra.zip'}")
        for name, magic in files.items():
            data = (astra / name).read_bytes()
            if not data or not data.startswith(magic) or data != archive.read(name):
                raise ValueError(f"Invalid or mismatched Astra file: {name}")
    shutil.copyfile(astra / "Astra.zip", stage / "Astra.zip")
    shutil.copyfile(astra / "OFL.txt", stage / "Astra-OFL.txt")
    for stem in ASTRA.values():
        shutil.copyfile(astra / f"{stem}.woff2", stage / "fonts" / f"{stem}.woff2")


def build(public: Path, astra: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / "site"
        shutil.copytree(SITE / "src", stage)
        (stage / "fonts").mkdir()
        notice = (public / "licenses" / "IBM-Plex-OFL-1.1.txt").read_bytes()
        (stage / "OFL.txt").write_bytes(notice)
        shutil.copyfile(ROOT / "LICENSE-CODE.txt", stage / "LICENSE-CODE.txt")
        rules = [
            f'@font-face {{ font-family: "{family}"; src: url("fonts/{stem}.woff2") format("woff2"); '
            'font-style: normal; font-weight: 400; font-display: swap; }'
            for family, stem in ASTRA.items()
        ]
        write_archive(public, stage / "Codex-typefaces.zip", int(os.environ.get("SOURCE_DATE_EPOCH", EPOCH)))
        stage_astra(astra, stage)
        for family in FAMILY_NAMES:
            for style, (weight, slant) in STYLES.items():
                stem = f"Codex{family}-{style}"
                shutil.copyfile(public / "web" / f"{stem}.woff2", stage / "fonts" / f"{stem}.woff2")
                rules.append(
                    f'@font-face {{ font-family: "Codex {family}"; '
                    f'src: url("fonts/{stem}.woff2") format("woff2"); '
                    f'font-style: {slant}; font-weight: {weight}; font-display: swap; }}'
                )
        options = "".join(
            f'<option value="{style}" data-weight="{weight}" data-slant="{slant}">{style_label(style)}</option>'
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
