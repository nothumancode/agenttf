"""Stage only public gallery assets; keep install kits on the matching GitHub Release."""

import argparse
import json
import shutil
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build"
SITE = BUILD / "showcase"
OUTPUT = BUILD / "worker"
RELEASE = json.loads((HERE / "release.json").read_text())
DOWNLOADS = f"https://github.com/nothumancode/agenttf/releases/download/{RELEASE['tag']}/"
KITS = {"Astra.zip", "Codex-Fonts.zip", "Opus.zip", "Fable.zip", "Sonnet.zip", "Blood.zip"}
PUBLIC = (
    "index.html", "fonts.css", "screen.css", "mark.svg", "codex.svg", "cells.txt",
    "controls.js", "crescendo.js", "eclipse.js", "fox.js", "matrix.js", "metre.js", "pulse.js", "stage.js",
    "pulse/pulse.blood", "pulse/package.blood", "pulse/pulse.wasm", "pulse/LICENSE.txt",
    "OFL.txt", "Astra-OFL.txt", "Fable-OFL.txt", "Opus-OFL.txt", "Sonnet-OFL.txt", "Blood-OFL.txt",
    "LICENSE-CODE.txt",
)


def require_all_kits():
    if set(RELEASE["archives"]) != KITS:
        raise ValueError("The Worker needs all six public release kits. Use build/showcase for unreleased collections.")


def check_release():
    require_all_kits()
    for name, digest in RELEASE["archives"].items():
        with urlopen(DOWNLOADS + name, timeout=30) as response:
            if sha256(response.read()).hexdigest() != digest:
                raise ValueError(f"GitHub archive differs from the approved kit: {name}")
        with urlopen(DOWNLOADS + name + ".sha256", timeout=30) as response:
            if response.read() != f"{digest}  {name}\n".encode():
                raise ValueError(f"Unexpected GitHub checksum for {name}")
        print(f"{name} and checksum verified")


def stage():
    require_all_kits()
    with TemporaryDirectory(dir=BUILD) as temp:
        assets = Path(temp) / "public"
        (assets / "fonts").mkdir(parents=True)
        for name in PUBLIC:
            (assets / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SITE / name, assets / name)
        redirects = []
        for name, digest in RELEASE["archives"].items():
            alias = "Codex-typefaces.zip" if name == "Codex-Fonts.zip" else name
            archive = SITE / alias
            if sha256(archive.read_bytes()).hexdigest() != digest:
                raise ValueError(f"{alias} differs from {RELEASE['tag']}. Check the release before deploying.")
            with ZipFile(archive) as kit:
                if name == "Blood.zip":
                    data = kit.read("Blood.ttc")
                    if (SITE / "Blood.ttc").read_bytes() != data:
                        raise ValueError("Blood.ttc differs from the verified Blood.zip")
                    (assets / "Blood.ttc").write_bytes(data)
                for member in kit.namelist():
                    if member.endswith(".woff2"):
                        path = Path("fonts") / Path(member).name
                        if (SITE / path).read_bytes() != kit.read(member):
                            raise ValueError(f"Webfont differs from {alias}: {path}")
                        shutil.copyfile(SITE / path, assets / path)
            for source in dict.fromkeys((name, alias)):
                for suffix in ("", ".sha256"):
                    redirects.append(f"/{source}{suffix} {DOWNLOADS}{name}{suffix} 302\n")
        (assets / "_redirects").write_text("".join(redirects), encoding="utf-8")
        shutil.copyfile(HERE / "_headers", assets / "_headers")
        if OUTPUT.exists():
            shutil.rmtree(OUTPUT)
        assets.rename(OUTPUT)
    print(f"Staged build/worker/ with GitHub downloads from {RELEASE['tag']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-release", action="store_true", help="Verify the remote ZIPs and checksum files")
    if parser.parse_args().check_release:
        check_release()
    else:
        stage()
