"""Stage the static showcase using only the unpatched public font build."""

import argparse
import json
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
from blood.styles import FAMILIES as BLOOD, STYLES as BLOOD_STYLES
from codex_fonts.release import EPOCH, FAMILY_NAMES, FONT_VERSION, STYLES, style_label, write_archive
from fable.styles import FAMILIES as FABLE, STYLES as FABLE_STYLES
from opus.styles import FAMILIES as OPUS, STYLES as OPUS_STYLES
from sonnet.styles import FAMILIES as SONNET, STYLES as SONNET_STYLES


CODEX = tuple(f"Codex {family}" for family in FAMILY_NAMES)
COLLECTIONS = ("Astra", "Codex", "Opus", "Fable", "Sonnet", "Blood")


def stem(family, style):
    return f"{family.replace(' ', '')}-{style}"


def family_key(family):
    return family.removeprefix("Codex ").lower().replace(" ", "-")


def route_preloads() -> str:
    return json.dumps({
        "#blood": ["fonts/Blood-Bold.woff2", "fonts/BloodMono-Regular.woff2", "fonts/BloodSans-Regular.woff2"],
        "#codex": ["fonts/CodexMono-Bold.woff2"],
        "#opus": [f"fonts/{stem('Opus', style)}.woff2" for style, _, italic in OPUS_STYLES if not italic],
        "#tester": [f"fonts/{stem('Astra', style)}.woff2" for style, _, italic in ASTRA_STYLES
                    if not italic and style != "Regular"],
        "#fable": ["fonts/Fable-Bold.woff2"],
        "#sonnet": ["fonts/Sonnet-Medium.woff2", "fonts/SonnetSerif-Regular.woff2"],
    })


def version_assets(stage: Path, text: str) -> str:
    def version(match: re.Match) -> str:
        path = match[1]
        digest = sha256((stage / path).read_bytes()).hexdigest()[:16]
        return f'"{path}?v={digest}'

    return re.sub(r'"([\w./-]+\.(?:css|js|svg|woff2|wasm|blood))(?=["#])', version, text)


def stage_kit(folder: Path, stage: Path, name: str, families: tuple[str, ...], *, manifest=False) -> None:
    kit = folder / f"{name}.zip"
    files = {"OFL.txt": b""}
    if manifest:
        files["manifest.json"] = b""
    if name == "Blood":
        # TrueType Collection v1 with one entry for each family and style.
        count = len(families) * len(STYLES)
        files["Blood.ttc"] = b"ttcf\x00\x01\x00\x00" + count.to_bytes(4, "big")
    for family in families:
        for style in STYLES:
            files[f"{stem(family, style)}.woff2"] = b"wOF2"
            files[f"{stem(family, style)}.ttf"] = b"\x00\x01\x00\x00"
    with ZipFile(kit) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or set(names) != {*files, "README.md", "SHA256SUMS"}:
            raise ValueError(f"Unexpected contents in {kit}")
        digests = {}
        for file, magic in files.items():
            data = (folder / file).read_bytes()
            if not data or not data.startswith(magic) or data != archive.read(file):
                raise ValueError(f"Invalid or mismatched {name} file: {file}")
            digests[file] = sha256(data).hexdigest()
        cuts = [digest for file, digest in digests.items() if file.endswith((".ttf", ".woff2"))]
        if len(set(cuts)) != len(cuts):
            raise ValueError(f"Duplicate font files in {kit}")
        digests["README.md"] = sha256(archive.read("README.md")).hexdigest()
        expected = [f"{digest}  {file}" for file, digest in digests.items()]
        if sorted(archive.read("SHA256SUMS").decode().splitlines()) != sorted(expected):
            raise ValueError(f"Invalid {name} checksum manifest")
    if name == "Blood":
        shutil.copyfile(folder / "Blood.ttc", stage / "Blood.ttc")
    shutil.copyfile(kit, stage / kit.name)
    shutil.copyfile(folder / "OFL.txt", stage / f"{name}-OFL.txt")


def kit_version(folder: Path, name: str, roster: tuple[str, ...]) -> str:
    metadata = json.loads((folder / "manifest.json").read_bytes())
    if (metadata.get("family") != name or metadata.get("license") != "OFL-1.1"
            or not re.fullmatch(r"\d+\.\d{3}", metadata.get("version", ""))):
        raise ValueError(f"Unexpected {name} metadata")
    families = [(row["family"], row["key"]) for row in metadata.get("families", [])]
    if sorted(families) != sorted((family, family_key(family)) for family in roster):
        raise ValueError(f"Unexpected families in {name} manifest")
    cuts = [
        (row["family"], row["key"], row["style"], row["weight"], row["italic"], row["ttf"], row["woff2"],
         row["postscript"], row["css"]["font-weight"], row["css"]["font-style"])
        for row in metadata.get("styles", [])
    ]
    expected = [
        (family, family_key(family), style, weight, slant == "italic", f"{stem(family, style)}.ttf",
         f"{stem(family, style)}.woff2", f"{family.replace(' ', '')}AgenTTF-{style}", weight, slant)
        for family in roster for style, (weight, slant) in STYLES.items()
    ]
    if sorted(cuts) != sorted(expected):
        raise ValueError(f"Unexpected styles in {name} manifest")
    if name == "Blood":
        collection = metadata.get("collection", {})
        if (collection.get("file") != "Blood.ttc"
                or sorted(collection.get("faces", [])) != sorted(row[5] for row in expected)):
            raise ValueError("Unexpected collection in Blood manifest")
    return metadata["version"]


def stage_checksum(folder: Path, stage: Path, name: str) -> None:
    checksum = f"{sha256((stage / f'{name}.zip').read_bytes()).hexdigest()}  {name}.zip\n"
    if (folder / f"{name}.zip.sha256").read_bytes() != checksum.encode():
        raise ValueError(f"Invalid {name}.zip.sha256")
    shutil.copyfile(folder / f"{name}.zip.sha256", stage / f"{name}.zip.sha256")


def build(public: Path, astra: Path, opus: Path, fable: Path, sonnet: Path, blood: Path, output: Path) -> None:
    for name, families in (("Opus", OPUS), ("Fable", FABLE), ("Sonnet", SONNET), ("Blood", BLOOD)):
        if families != (name, f"{name} Mono", f"{name} Sans", f"{name} Serif"):
            raise ValueError(f"{name} requires its original face plus Mono, Sans and Serif")
    for cuts in (ASTRA_STYLES, OPUS_STYLES, FABLE_STYLES, SONNET_STYLES, BLOOD_STYLES):
        roster = {style: (weight, "italic" if italic else "normal") for style, weight, italic in cuts}
        if len(cuts) != len(STYLES) or roster != STYLES:
            raise ValueError("The type tester requires identical Astra, Codex, Opus, Fable, Sonnet and Blood styles")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / "site"
        shutil.copytree(SITE / "src", stage)
        (stage / "fonts").mkdir()
        notice = (public / "licenses" / "IBM-Plex-OFL-1.1.txt").read_bytes()
        (stage / "OFL.txt").write_bytes(notice)
        shutil.copyfile(ROOT / "LICENSE-CODE.txt", stage / "LICENSE-CODE.txt")
        write_archive(public, stage / "Codex-typefaces.zip", int(os.environ.get("SOURCE_DATE_EPOCH", EPOCH)))
        stage_kit(astra, stage, "Astra", ASTRA)
        stage_kit(opus, stage, "Opus", OPUS, manifest=True)
        stage_kit(fable, stage, "Fable", FABLE, manifest=True)
        stage_kit(sonnet, stage, "Sonnet", SONNET, manifest=True)
        stage_kit(blood, stage, "Blood", BLOOD, manifest=True)
        stage_checksum(blood, stage, "Blood")
        stage_checksum(fable, stage, "Fable")
        stage_checksum(sonnet, stage, "Sonnet")
        rules = []
        families = (dict.fromkeys(ASTRA, astra) | dict.fromkeys(CODEX, public / "web")
                    | dict.fromkeys(OPUS, opus) | dict.fromkeys(FABLE, fable)
                    | dict.fromkeys(SONNET, sonnet) | dict.fromkeys(BLOOD, blood))
        for family, folder in families.items():
            for style, (weight, slant) in STYLES.items():
                filename = f"{stem(family, style)}.woff2"
                shutil.copyfile(folder / filename, stage / "fonts" / filename)
                rules.append(
                    f'@font-face {{ font-family: "{family}"; '
                    f'src: url("fonts/{filename}") format("woff2"); '
                    f'font-style: {slant}; font-weight: {weight}; font-display: block; }}'
                )
        family_options = "".join(
            f'<option value="{family_key(family)}">{family}</option>'
            for family in families
        )
        style_options = "".join(
            f'<option value="{style}" data-weight="{weight}" data-slant="{slant}"'
            f'{" selected" if style == "Regular" else ""}>{style_label(style)}</option>'
            for style, (weight, slant) in STYLES.items()
        )
        css = version_assets(stage, "\n".join(rules) + "\n")
        (stage / "fonts.css").write_text(css, encoding="utf-8")
        # Inline the compatible Bold contours before versioning the script.
        pulse = stage / "pulse.js"
        outlines = (SITE / "blood-outlines.json").read_text(encoding="utf-8").strip()
        pulse.write_text(pulse.read_text(encoding="utf-8").replace("{/* Blood outlines */}", outlines), encoding="utf-8")
        index = stage / "index.html"
        html = index.read_text(encoding="utf-8")
        links = [f'<a href="#{name.lower()}">{name}</a>' for name in COLLECTIONS]
        html = html.replace("<!-- collections -->", "\n      ".join(links))
        html = html.replace("<!-- family options -->", family_options)
        html = html.replace("<!-- style options -->", style_options)
        html = html.replace("<!-- family count -->", str(len(families)))
        html = html.replace("<!-- style count -->", str(len(rules)))
        html = html.replace("{/* route preloads */}", route_preloads())
        html = html.replace("<!-- codex version -->", FONT_VERSION)
        html = html.replace("<!-- opus version -->", kit_version(opus, "Opus", OPUS))
        html = html.replace("<!-- fable version -->", kit_version(fable, "Fable", FABLE))
        html = html.replace("<!-- sonnet version -->", kit_version(sonnet, "Sonnet", SONNET))
        html = html.replace("<!-- blood version -->", kit_version(blood, "Blood", BLOOD))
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
    parser.add_argument("--opus", type=Path, default=ROOT / "dist/opus",
                        help="dist/opus from the Opus build (default: this checkout)")
    parser.add_argument("--fable", type=Path, default=ROOT / "dist/fable",
                        help="dist/fable from the Fable build (default: this checkout)")
    parser.add_argument("--sonnet", type=Path, default=ROOT / "dist/sonnet",
                        help="dist/sonnet from the Sonnet build (default: this checkout)")
    parser.add_argument("--blood", type=Path, default=ROOT / "dist/blood",
                        help="dist/blood from the Blood build (default: this checkout)")
    args = parser.parse_args()
    try:
        build(args.public, args.astra, args.opus, args.fable, args.sonnet, args.blood, ROOT / "build/showcase")
    except FileNotFoundError as error:
        parser.exit(1, f"Missing {error.filename}. Build all six public kits first (see site/README.md).\n")
    print("Staged build/showcase/ — serve this directory, not the repository or dist/.")
