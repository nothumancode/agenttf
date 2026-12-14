"""Compare the public cuts at equal ppem and inspect small WOFF2 text in Chromium."""

import json
import sys
from base64 import b64encode

from PIL import Image, ImageDraw, ImageFont, features
from playwright.sync_api import sync_playwright

from proof import FONTS, OUT, ROOT


def comparison():
    assert features.check("raqm")
    faces = [
        ("Astra", "Display"), ("Astra Sans", "Interface"), ("Astra Mono", "Terminal"),
        ("Codex Sans", "Interface"), ("Codex Mono", "Terminal"),
    ]
    sheet = Image.new("RGB", (1600, 1500), "#101010")
    pen = ImageDraw.Draw(sheet)
    pen.rectangle((0, 900, 1600, 1500), fill="#f6f5f2")
    label = ImageFont.truetype(FONTS / "AstraSans-Regular.ttf", 28)
    for index, (family, use) in enumerate(faces):
        y = 300 * index
        astra = family.startswith("Astra")
        source = FONTS if astra else ROOT / "dist/public/ttf"
        file = source / (family.replace(" ", "") + "-Regular.ttf")
        color, muted, line = ("#fafafa", "#ccc", "#666") if astra else ("#121212", "#555", "#aaa")
        if index not in (0, 3):
            pen.line((65, y, 1535, y), fill=line)
        pen.text((65, y + 52), family, muted, label, anchor="ls")
        pen.text((1535, y + 52), use + "   /   Regular", muted, label, anchor="rs")
        for size, baseline, runs in (
            (122, 184, ("Astra", "COSMOS", "O0Q*")),
            (49, 254, ("Perihelion", "Onde começa o céu?", "1Il|  rn/m")),
        ):
            face = ImageFont.truetype(file, size, layout_engine=ImageFont.Layout.RAQM)
            assert face.getname() == (family, "Regular")
            for x, end, text in zip((65, 533, 1176), (520, 1160, 1550), runs, strict=True):
                assert pen.textbbox((x, 0), text, font=face, anchor="ls")[2] < end
                pen.text((x, y + baseline), text, color, face, anchor="ls")
    sheet.save(OUT / "comparison.png")


def interface(chromium):
    data = b64encode((FONTS / "AstraSans-Regular.woff2").read_bytes()).decode()
    panel = """<section>
        <header><span>Astra Sans</span><small>Regular / 400</small></header>
        <h1>Observation log</h1>
        <p>On the road to São João I saw a star just above the ridge.
        By the time I found my glasses, the clouds had rolled in.</p>
        <label>Location<input value="São João, Portugal"></label>
        <div><label>Object<select><option>Vega (Lyra)</option></select></label>
        <label>Time<input value="03:14:09 UTC"></label></div>
        <footer><small>Last edited at 03:17</small><button>Save observation</button></footer>
    </section>"""
    style = """@font-face { font-family: "Astra Sans"; src: url(data:font/woff2;base64,FONT) format("woff2"); }
        * { box-sizing: border-box; font: inherit; }
        body { margin: 0; display: flex; font: 400 16px/1.55 "Astra Sans"; font-synthesis: none; }
        section { width: 50%; padding: 32px 42px 42px; color: #151515; background: #f6f5f2; }
        section + section { color-scheme: dark; background: #111; color: #fafafa; }
        header, footer, div { display: flex; justify-content: space-between; gap: 20px; align-items: center; }
        header { border-bottom: 1px solid #888; padding-bottom: 18px; }
        small { font-size: 12px; }
        h1 { margin: 30px 0 12px; font-size: 30px; line-height: 1.15; }
        p { margin: 0 0 28px; }
        label { font-size: 14px; display: block; flex: 1; min-width: 0; }
        input, select, button { color: inherit; background: transparent; border: 1px solid #888;
            border-radius: 4px; padding: 10px 12px; font-size: 15px; height: 44px; }
        input, select { display: block; width: 100%; margin: 5px 0 16px; }
        button { background: #171717; color: #fff; border: none; }
        section + section button { background: #eee; color: #111; }
        footer { margin-top: 14px; }"""
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=chromium)
        page = browser.new_page(viewport={"width": 1040, "height": 500})
        page.set_content(f'<!doctype html><meta charset="utf-8"><style>{style.replace("FONT", data)}</style>' + 2 * panel)
        page.evaluate("document.fonts.ready")
        client = page.context.new_cdp_session(page)
        client.send("DOM.enable")
        client.send("CSS.enable")
        root = client.send("DOM.getDocument")["root"]["nodeId"]
        nodes = client.send("DOM.querySelectorAll", {"nodeId": root, "selector": "h1,p,small,label,button,span"})
        runs = []
        for node in nodes["nodeIds"]:
            fonts = client.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
            assert len(fonts) == 1 and fonts[0]["isCustomFont"] and fonts[0]["postScriptName"] == "AstraSans-Regular"
            runs.append(fonts[0])
        assert len(runs) == 18
        page.screenshot(path=OUT / "interface.png", full_page=True)
        (OUT / "interface.json").write_text(json.dumps({"chromium": browser.version, "runs": runs}, indent=2) + "\n")
        browser.close()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    comparison()
    interface(sys.argv[1])
    print(OUT)
