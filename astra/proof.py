"""Render an install proof and a web specimen, verifying the actual browser face."""

import json
import sys
from base64 import b64encode
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "dist" / "astra"
OUT = ROOT / "build" / "astra-proof"


def native():
    assert features.check("raqm"), "Use a Pillow build with RAQM for kerning"
    sheet = Image.new("RGB", (1600, 1660), "#f7f6f2")
    pen = ImageDraw.Draw(sheet)

    def line(text, size, baseline, x=76):
        face = ImageFont.truetype(FONTS / "Astra-Regular.ttf", size, layout_engine=ImageFont.Layout.RAQM)
        assert face.getname() == ("Astra", "Regular")
        assert pen.textbbox((x, baseline), text, font=face, anchor="ls")[2] < 1550
        pen.text((x, baseline), text, font=face, anchor="ls", fill="#171717")

    line("Astra Regular", 31, 77)
    line("1.000   /   TrueType", 27, 77, 1240)
    for y in (112, 491, 1194):
        pen.line((80, y, 1520, y), fill="#868686")
    line("ASTRA", 370, 429)
    line("ABCDEFGHIJKLM", 136, 648)
    line("NOPQRSTUVWXYZ", 136, 784)
    line("abcdefghijklm", 131, 944)
    line("nopqrstuvwxyz", 131, 1092)
    line("0123456789", 136, 1347)
    line("*!?&@", 126, 1347, 1105)
    line("AVATAR   NORTE   agenTTF", 73, 1479)
    line("Estação, órbita, céu.   “Às três da manhã.”", 54, 1574)
    sheet.save(OUT / "native.png")


def browser(chromium):
    data = (FONTS / "Astra-Regular.woff2").read_bytes()
    html = """<!doctype html>
    <meta charset="utf-8">
    <title>Astra Regular</title>
    <style>
      @font-face { font-family: Astra; src: url(data:font/woff2;base64,FONT) format("woff2"); }
      body { margin: 0; background: #111; color: #fafafa; font: 400 30px/1 Astra; font-kerning: normal; }
      main { padding: 60px 76px; }
      div { display: flex; justify-content: space-between; align-items: baseline; white-space: nowrap; }
      h1 { font: inherit; font-size: 467px; margin: 68px -8px 0; }
      hr { border: none; border-top: 1px solid #777; margin: 38px 0; }
      .caps { font-size: 263px; margin: 0 -3px; }
      .detail { font-size: 153px; margin: 50px 0 75px; }
      .phrase { font-size: 121px; margin: 36px 0 60px; }
      footer { color: #cacaca; font-size: 42px; }
    </style>
    <main>
      <div><span>agenTTF</span><span>Regular   /   400</span></div>
      <hr>
      <h1>Astra</h1>
      <div class="caps">COSMOS</div>
      <div class="detail"><span>Perihelion</span><span>O0Q*</span></div>
      <hr>
      <div class="phrase" lang="pt">Onde começa o céu?</div>
      <footer><div><span>Vega</span><span>18h 36m 56s</span><span>+38° 47′ 01″</span></div></footer>
    </main>""".replace("FONT", b64encode(data).decode())
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=chromium)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.set_content(html)
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.documentElement.scrollWidth") == 1440
        client = page.context.new_cdp_session(page)
        client.send("DOM.enable")
        client.send("CSS.enable")
        root = client.send("DOM.getDocument")["root"]["nodeId"]
        nodes = client.send("DOM.querySelectorAll", {"nodeId": root, "selector": "h1, span, .caps, .phrase"})
        evidence = {}
        for node in nodes["nodeIds"]:
            text = client.send("DOM.getOuterHTML", {"nodeId": node})["outerHTML"]
            fonts = client.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
            assert len(fonts) == 1 and fonts[0]["isCustomFont"], (text, fonts)
            assert fonts[0]["postScriptName"] == "Astra-Regular", (text, fonts)
            evidence[text] = fonts[0]
        assert len(evidence) == 10
        page.screenshot(path=OUT / "web.png", full_page=True)
        report = {"chromium": browser.version, "runs": evidence}
        (OUT / "faces.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        browser.close()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    native()
    browser(sys.argv[1])
    print(OUT)
