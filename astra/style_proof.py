"""Render the eight styles and compare Sans Regular to the v2.3.0 webfont."""

import json
import sys
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

from styles import FAMILIES, STYLES


ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "dist" / "astra"
OUT = ROOT / "build" / "astra-proof"


def face(family, weight, italic, data):
    return f"""@font-face {{ font-family: '{family}'; font-weight: {weight};
        font-style: {'italic' if italic else 'normal'};
        src: url(data:font/woff2;base64,{b64encode(data).decode()}) format('woff2'); }}"""


def sheet(browser, name, width, rules, content):
    page = browser.new_page(viewport={"width": width, "height": 300})
    page.set_content(f"""<!doctype html><meta charset="utf-8"><style>{rules}
        * {{ box-sizing: border-box; font: inherit; color: inherit; }}
        body {{ margin: 0; background: #f9f9f9; color: #121212; font: 16px/1.4 'Astra Sans';
                font-synthesis: none; font-kerning: normal; }}
        header {{ display: flex; justify-content: space-between; align-items: baseline; }}
        section {{ display: grid; grid-template-columns: 1fr 1fr; }}
        article {{ padding: 32px 44px; }}
        .night {{ color: #fafafa; background: #121212; color-scheme: dark; }}
        .label {{ font: 500 14px/1.3 'Astra Mono'; }}
        </style>{content}""")
    page.evaluate("document.fonts.ready")
    client = page.context.new_cdp_session(page)
    client.send("DOM.enable")
    client.send("CSS.enable")
    root = client.send("DOM.getDocument")["root"]["nodeId"]
    ids = client.send("DOM.querySelectorAll", {"nodeId": root, "selector": "[data-face]"})["nodeIds"]
    expected = page.locator("[data-face]").evaluate_all("els => els.map(e => e.dataset.face)")
    runs = []
    for node, postscript in zip(ids, expected, strict=True):
        fonts = client.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
        assert len(fonts) == 1 and fonts[0]["isCustomFont"] and fonts[0]["postScriptName"] == postscript, fonts
        runs.append(fonts[0])
    assert runs and page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=OUT / f"{name}.png", full_page=True)
    page.close()
    return runs


def ladder(browser):
    css = """main { padding: 34px 52px 28px; }
        .row { display: grid; grid-template-columns: 200px 1fr 1fr 1fr;
            align-items: baseline; white-space: nowrap; }
        .row:first-child { font-size: 24px; padding-bottom: 24px; }
        .row + .row { font-size: 57px; line-height: 1.58; }
        .row:nth-child(even) { border-top: 1px solid #888; }
        .row:not(:first-child) .label { color: #666; }"""
    rows = ['<div class="row"><span class="label">agenTTF  /  24</span>' +
            "".join(f"<span>{family}</span>" for family in FAMILIES) + "</div>"]
    for style, weight, italic in STYLES:
        row = f'<div class="row"><span class="label">{weight}  {style.replace("Italic", " Italic")}</span>'
        for family in FAMILIES:
            ps = family.replace(" ", "") + "-" + style
            css += face(family, weight, italic, (FONTS / f"{ps}.woff2").read_bytes())
            font = f"{'italic' if italic else 'normal'} {weight} 57px/1.58 '{family}'"
            row += f'<span data-face="{ps}" style="font:{font}">Astra 0Oo</span>'
        rows.append(row + "</div>")
    runs = sheet(browser, "styles", 1450, css, "<main>" + "".join(rows) + "</main>")
    assert len(runs) == 24
    return css, runs


def compare(browser, css, archive):
    assert sha256(archive.read_bytes()).hexdigest() == "0df654c4bbb48476c2a75fb7b681a9d389b4b621f1ad823413649f07e631e70b"
    with ZipFile(archive) as kit:
        css += face("Former Sans", 400, False, kit.read("AstraSans-Regular.woff2"))
    css += """article + article { border-left: 1px solid #888; }
        header { border-bottom: 1px solid #888; padding-bottom: 18px; }
        .detail { font-size: 144px; line-height: 1.45; }
        .line { margin: 10px 0; white-space: nowrap; }"""
    columns, inverse = [], []
    for family, label in (("Former Sans", "Before  /  1.000"), ("Astra Sans", "After  /  1.100")):
        lines = "".join(
            f'<div class="line" data-face="AstraSans-Regular" style="font-size:{size}px">{text}</div>'
            for size, text in [(18, "O próximo voo para São João sai às oito."),
                               (16, "Coordenadas do Porto  •  opções de voo  •  olho"),
                               (14, "O sol voltou ao horizonte.  0O o0  Ó Ò Ô Õ Ö  ó ò ô õ ö"),
                               (12, "Observatório do Pico  /  00:06  /  Hoje o céu está limpo.")])
        columns.append(f"""<article><header class="label"><span>Astra Sans   400</span>{label}</header>
            <div style="font-family:'{family}'"><div data-face="AstraSans-Regular" class="detail">Oo 0Q</div>
            {lines}</div></article>""")
        inverse.append(f"""<article class="night" style="font-family:'{family}'">{lines}</article>""")
    return sheet(browser, "rounds", 1120, css, "<section>" + "".join(columns + inverse) + "</section>")


def controls(browser, css):
    css += """h1 { font-size: 32px; font-weight: 500; margin: 32px 0 8px; }
        p { line-height: 1.55; margin: 0 0 24px; }
        small { font-size: 13px; font-style: italic; }
        label { font-weight: 500; font-size: 14px; display: block; }
        input, select, button { border: 1px solid #888; border-radius: 4px; background: transparent;
            display: block; font-size: 15px; padding: 10px 12px; width: 100%; margin: 6px 0 18px; }
        button { width: auto; font-weight: 700; background:#161616; color:white; margin:0; }
        .night button { background: #fafafa; color:#161616; }
        header:first-child { border-bottom: 1px solid #888; padding-bottom: 18px; font-size: 12px; }"""
    panel = """<header><span data-face="AstraSans-Regular">Observatório do Pico</span> 12 / 08</header>
        <h1 data-face="AstraSans-Medium">O próximo voo</h1>
        <p data-face="AstraSans-Regular">O céu de São João ficou limpo pouco depois das oito.
        Do alto do Pico, o grupo viu a Lua nascer sobre o oceano.</p>
        <label data-face="AstraSans-Medium">Coordenadas</label><input value="38° 28′ N, 28° 24′ O">
        <label data-face="AstraSans-Medium">Observação</label><select><option>Lua a olho nu</option></select>
        <header><small data-face="AstraSans-Italic">Guardado às 21:04</small>
        <button data-face="AstraSans-Bold">Ver opções</button></header>"""
    return sheet(browser, "screen", 1040, css, f'<section><article>{panel}</article><article class="night">{panel}</article></section>')


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=sys.argv[1])
        css, styles = ladder(browser)
        report = {"chromium": browser.version, "styles": styles, "screen": controls(browser, css)}
        if len(sys.argv) > 2:
            report["rounds"] = compare(browser, css, Path(sys.argv[2]))
        browser.close()
    (OUT / "styles.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(OUT)
