"""Interaction tests for the web build (Chromium via Playwright).

    python web/tests/interact_web.py

1. file:// single file: search, filters, fault -> guide -> answers -> back stack, LEDs, Strings, settings persistence,
   data-pack update from an https-like CORS host (served locally), Escape key.
2. pwa/ folder over http: service worker installs, then the page reloads and works with the network OFF.
"""
from __future__ import annotations

import asyncio
import functools
import http.server
import json
import re
import sys
import threading
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "web" / "dist"
FAILS = []
PACK = json.loads((ROOT / "src" / "data" / "pack.json").read_text(encoding="utf-8"))
NF = len(PACK["faults"])
GL_ARGS = ["--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--ignore-gpu-blocklist"]   # WebGL in headless Chromium


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


class CORSHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


def serve(directory: Path, port: int, cors=False):
    h = functools.partial(CORSHandler if cors else http.server.SimpleHTTPRequestHandler, directory=str(directory))
    if not cors:
        h.func.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


async def text(pg, sel):
    return (await pg.locator(sel).first.inner_text()).strip()


async def file_tests(browser):
    print("single file (file://)")
    ctx = await browser.new_context(viewport={"width": 390, "height": 844})
    pg = await ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    url = (DIST / "Inverter-Troubleshooter.html").as_uri()
    await pg.goto(url)

    # search
    await pg.fill(".search input", "isolation")
    await pg.wait_for_timeout(100)
    n = await pg.locator(".fcard").count()
    first = await text(pg, ".fcard .code")
    check(0 < n < 40, f"search 'isolation' narrows results ({n} cards, first {first})")
    await pg.click(".search .clear")
    check(await pg.locator(".fcard").count() == NF, f"clear restores all {NF} codes")

    # brand filter
    await pg.click(".mchip:has-text('Solectria')")
    check(await pg.locator(".bhead").count() == 1 and "Solectria" in await text(pg, ".bhead h2"), "Solectria chip shows one brand section")
    await pg.click(".mchip:has-text('All')")

    # type filter
    await pg.click(".chip:has-text('Protection')")
    types = await pg.locator(".fcard .tags > .pill:first-child").all_inner_texts()
    check(bool(types) and set(types) == {"PROTECTION"}, f"type chip filters to Protection ({len(types)} cards)")
    await pg.click(".chip:has-text('All types')")

    # fault -> start guide -> answer -> back stack
    await pg.fill(".search input", "PROTECT0090")
    await pg.wait_for_timeout(80)
    await pg.locator(".fcard").first.click()
    check("#/fault/" in pg.url, "card opens the fault screen")
    code = await text(pg, ".appbar .t")
    has_guide = await pg.locator("button:has-text('Start guide')").count()
    if has_guide:
        await pg.click("button:has-text('Start guide')")
        check("#/flow/" in pg.url, f"Start guide opens the guide ({code})")
        q1 = await text(pg, ".step .q")
        btn = pg.locator(".step .opt, .step .btn.primary").first
        await btn.click()
        q2 = await text(pg, ".step .q")
        check(q1 != q2, "answering moves to the next step")
        check("STEP 2" in await text(pg, ".step"), "step counter advances")
        await pg.click("button:has-text('Previous step')")
        check(await text(pg, ".step .q") == q1, "Previous step returns to step 1")
        await pg.click(".appbar button[aria-label='Back']")
        check("#/fault/" in pg.url, "Back from guide returns to the fault")
    await pg.click(".appbar button[aria-label='Back']")
    check(await pg.locator(".hdr").count() == 1 and "#/fault/" not in pg.url, "Back from fault returns home")
    check(await pg.locator(".search input").input_value() == "PROTECT0090", "search text kept after returning")

    # Escape key on a detail screen
    await pg.locator(".fcard").first.click()
    await pg.keyboard.press("Escape")
    check("#/fault/" not in pg.url, "Escape closes the detail screen")

    # deep link straight to a detail (no in-app history) -> Back goes to parent
    await pg.goto(url + "#/flow/sol-off")
    await pg.click(".appbar button[aria-label='Back']")
    await pg.wait_for_timeout(50)
    check(await pg.locator(".hdr").count() == 1, "Back on a deep-linked guide lands on the home screen")

    # LEDs
    await pg.click(".bnav .nav-i:has-text('LEDs')")
    panel = pg.locator(".card:has(.sect:has-text('Inverter LED panel'))")
    await panel.locator(".selgrid > div:nth-child(4) .seg button:has-text('Fast flash')").click()
    check("Protective action" in await panel.locator(".callout .ct").inner_text(), "FAULT fast flash -> 'Protective action'")
    cls = await panel.locator(".ledlist .led").nth(3).get_attribute("class")
    check(cls and "fast" in cls, "faceplate FAULT LED animates at the fast rate")
    await panel.locator(".selgrid > div:nth-child(1) .seg button:has-text('Off')").click()
    check("No control power" in await panel.locator(".callout .ct").inner_text(), "POWER off -> 'No control power'")
    await panel.locator(".callout button:has-text('Open guide')").click()
    check("#/flow/no-power" in pg.url, "verdict link opens the no-power guide")
    await pg.go_back()

    # Strings: hidden until switched on in Settings
    # 3D models
    await pg.click(".bnav .nav-i:has-text('3D')")
    check(await pg.locator(".m3card").count() == len(PACK["models3d"]["models"]), f"3D tab lists {len(PACK['models3d']['models'])} models")
    await pg.click(".m3card:has-text('SCA36/50/60')")
    await pg.wait_for_timeout(600)
    check("#/m3d/cps-sca60" in pg.url and await pg.locator(".v3d canvas").count() == 1, "model card opens the 3D viewer (WebGL canvas)")
    px = await pg.evaluate("() => { const c = document.querySelector('.v3c'); return [c.width, c.height]; }")
    check(px[0] > 200 and px[1] > 200, f"canvas sized to the viewer ({px[0]}x{px[1]})")
    check(await pg.locator(".v3lbl:visible").count() == 3, "three dimension labels shown")
    await pg.click("label.v3opt:has-text('Shade cover')")
    await pg.click("details.exp summary:has-text('Parts list')")
    check(await pg.locator("details.exp .mchip").filter(has_text=re.compile("^Shade cover$")).count() == 1, "Shade cover option adds the cover to the parts list")
    await pg.locator("details.exp .mchip").filter(has_text=re.compile("^DC switch$")).click()
    check(await pg.locator("details.exp[open]").count() == 1, "parts list stays open after picking a part")
    check("left side of the wire-box" in await pg.locator(".card:has(.sect:has-text('DC switch'))").first.inner_text(), "part chip shows the part's details")
    sel = await pg.evaluate("() => S.v3 && S.v3.sel")
    check(sel == "DC switch", f"part chip highlights the part in 3D ({sel})")
    await pg.click(".v3bar .seg button:has-text('Front')")
    check(await pg.evaluate("() => S.v3.view") == "front", "Front view preset")
    await pg.click("label.v3opt:has-text('SR-60')")
    rot = await pg.evaluate("() => S.v3.piv.rotation.x")
    check(abs(rot + 1.309) < 0.01, f"SR-60 option tilts the inverter to 15° from horizontal (rot {rot:.3f})")
    check(await pg.locator(".callout:has-text('shade cover is required')").count() == 0, "no shade warning while the cover is on")
    await pg.click("label.v3opt:has-text('Shade cover')")
    check(await pg.locator(".callout:has-text('shade cover is required')").count() == 1, "tilted without the cover warns that it's required")
    await pg.click(".appbar button[aria-label='Back']")
    check(await pg.evaluate("() => S.v3 === null"), "leaving the viewer frees the WebGL context")
    await pg.goto(url + "#/?tab=lookup&model=all&q=")
    # new brand + bi-colour LED
    await pg.click(".mchip:has-text('AlsoEnergy')")
    check(await pg.locator(".bhead").count() == 1 and "AlsoEnergy" in await text(pg, ".bhead h2"), "AlsoEnergy chip shows its brand section")
    check(await pg.locator(".fcard").count() == sum(1 for f in PACK["faults"] if "aews" in f["models"]), "AlsoEnergy symptoms listed")
    await pg.click(".mchip:has-text('All')")
    await pg.goto(url + "#/?tab=leds&model=sca25")
    panel = pg.locator(".card:has(.sect:has-text('SCA25KTL-DO-R'))")
    await panel.locator(".seg button:has-text('Red')").click()
    check("Grid not checked yet" in await panel.locator(".callout .ct").inner_text(), "25 kW RSD red -> 'Grid not checked yet'")
    col = await panel.locator(".lcell").nth(3).locator(".led").evaluate("(e) => getComputedStyle(e).getPropertyValue('--c').trim()")
    check(col.upper() == "#FF3B3B", f"bi-colour RSD LED turns red ({col})")
    await pg.goto(url + "#/?tab=lookup&model=all")

    check(await pg.locator(".bnav .nav-i:has-text('Strings')").count() == 0, "Strings tab hidden by default")
    await pg.click(".bnav .nav-i:has-text('Settings')")
    check(await pg.locator(".card:has-text('Features in testing')").count() == 1, "Settings lists 'Features in testing'")
    await pg.click(".card:has-text('Features in testing') .switch")
    check(await pg.locator(".bnav .nav-i:has-text('Strings')").count() == 1, "switching it on adds the Strings tab")
    await pg.click(".bnav .nav-i:has-text('Strings')")
    check(await pg.locator(".callout:has-text('In testing')").count() == 1, "Strings tab shows the in-testing banner")
    v0 = await pg.locator(".mppts .card").first.locator(".stepper .v").first.inner_text()
    await pg.locator(".mppts .card").first.locator("button[aria-label='More: Modules / string']").click()
    v1 = await pg.locator(".mppts .card").first.locator(".stepper .v").first.inner_text()
    check(int(v1) == int(v0) + 1, f"modules/string stepper {v0} -> {v1}")
    await pg.select_option("select >> nth=0", "0")
    check("14 kW" in await pg.locator(".card:has(.sect:has-text('Inverter class'))").inner_text(), "inverter dropdown switches class")
    check(await pg.locator(".mppts .card").count() == 2, "2-MPPT class shows two MPPT cards")
    w0 = await pg.evaluate("document.querySelector('.diag svg').getBoundingClientRect().width")
    await pg.click("button[aria-label='Zoom in']")
    w1 = await pg.evaluate("document.querySelector('.diag svg').getBoundingClientRect().width")
    check(w1 > w0 * 1.2, f"zoom in enlarges the diagram ({w0:.0f} -> {w1:.0f} px)")
    await pg.click("button[aria-label='Fit to width']")
    await pg.click(".seg button:has-text('Combiner')")
    check("COMBINER" in await pg.inner_html(".diag svg"), "Combiner mode draws combiner boxes")
    lbl = await pg.locator(".field:has(label:has-text('Record low')) label").inner_text()
    check(lbl == "Record low (°F)", f"site temperatures default to °F ({lbl})")
    check(await pg.locator(".field:has(label:has-text('Record low')) input").input_value() == "-4", "default record low shows as -4 °F (-20 °C)")
    await pg.fill(".field:has(label:has-text('Record low')) input", "-22")
    await pg.locator(".field:has(label:has-text('Record low')) input").press("Enter")
    await pg.wait_for_timeout(50)
    check("at -22 °F" in await pg.locator(".tiles").inner_text(), "record-low °F entry updates the Voc tile")
    check("@ -22 °F" in await pg.inner_html(".diag svg"), "diagram labels use °F")
    await pg.click(".bnav .nav-i:has-text('Settings')")
    await pg.click(".seg button:has-text('°C')")
    await pg.click(".bnav .nav-i:has-text('Strings')")
    check(await pg.locator(".field:has(label:has-text('Record low')) input").input_value() == "-30", "switching to °C shows -22 °F as -30 °C")
    check("at -30 °C" in await pg.locator(".tiles").inner_text(), "tiles follow °C")
    await pg.click(".callout button:has-text('Hide the Strings tab')")
    check(await pg.locator(".bnav .nav-i:has-text('Strings')").count() == 0 and await pg.locator(".nav-i.on").first.inner_text() == "Settings",
          "'Hide the Strings tab' removes it and returns to Settings")

    # manual temperatures: °F with the original °C in brackets
    await pg.goto(url + "#/fault/sca-tempover?mode=quick&units=F")
    body = await pg.locator(".page").first.inner_text()
    check("-22 to +140 °F (-30 to +60 °C)" in body, "manual range shows °F with the °C original")
    await pg.goto(url + "#/fault/sca-tempover?mode=quick&units=C")
    body = await pg.locator(".page").first.inner_text()
    check("°F" not in body and "-30 to +60 °C" in body, "°C setting shows the manual text unchanged")
    await pg.goto(url + "#/?units=F")

    # settings persist across reload
    await pg.click(".bnav .nav-i:has-text('Settings')")
    await pg.click(".seg button:has-text('Dark')")
    check(await pg.evaluate("document.documentElement.dataset.theme") == "dark", "Dark theme applies")
    await pg.click(".hdr .seg button:has-text('Detailed')")
    await pg.reload()
    check(await pg.evaluate("document.documentElement.dataset.theme") == "dark", "theme survives a reload (localStorage on file://)")
    check(await pg.evaluate("settings.mode") == "detailed", "detail level survives a reload")
    check(await pg.locator(".nav-i.on").first.inner_text() == "Settings", "last tab survives a reload")

    # data-pack update from a CORS host
    pack = json.loads((ROOT / "src" / "data" / "pack.json").read_text(encoding="utf-8"))
    upd = ROOT / "web" / "tests" / "_upd"
    upd.mkdir(exist_ok=True)
    pack["version"] = "2099.1.1-1"
    (upd / "pack.json").write_text(json.dumps(pack), encoding="utf-8")
    srv = serve(upd, 8771, cors=True)
    await pg.fill(".field:has(label:has-text('Update URL')) input", "http://127.0.0.1:8771/pack.json")
    await pg.click("button:has-text('Check for update')")
    await pg.wait_for_timeout(800)
    check("2099.1.1-1" in await pg.inner_text(".hdr .sub"), "update installs a newer pack (header shows v2099.1.1-1)")
    await pg.click("button:has-text('Check for update')")
    await pg.wait_for_timeout(500)
    check("Already up to date" in await pg.inner_text("#toast"), "second check reports up to date")
    await pg.reload()
    check("2099.1.1-1" in await pg.inner_text(".hdr .sub"), "downloaded pack is used after reload")
    await pg.click("button:has-text('Use bundled pack')")
    check(pack["version"] not in await pg.inner_text(".hdr .sub"), "'Use bundled pack' reverts")
    srv.shutdown()
    (upd / "pack.json").unlink()
    upd.rmdir()
    # Strings -> Performance check -> import a monitoring export (every supported format)
    import subprocess
    import tempfile
    sys.path.insert(0, str(ROOT / "tools"))
    import check_monimport_js as CM
    fx = Path(tempfile.mkdtemp())
    for k, v in CM.build(fx).items():
        (fx / k).write_bytes(v)
    (fx / "bad.csv").write_bytes(b"hello,world\n1,2\n")
    await pg.set_viewport_size({"width": 360, "height": 800})
    await pg.goto(url + "#/?strings=1&tab=strings&view=perf&inv=8")
    await pg.wait_for_timeout(300)
    for name in ("plain.csv", "euro.csv", "utf16.tsv", "portal.xls", "book.xlsx", "book97.xls"):
        await pg.set_input_files("input[type=file]", str(fx / name))
        await pg.wait_for_timeout(400)
        card = await text(pg, ".card:has-text('Monitoring data')")
        nrow = await pg.locator(".mrow").count()
        vals = await pg.locator(".editgrid input").evaluate_all("els => els.map(e => e.value)")
        sw = await pg.evaluate("document.documentElement.scrollWidth")
        check("129 readings" in card and nrow > 20 and "POA irradiance" in card and vals[7] != "" and sw <= 361,
              f"import {name}: {nrow} rows shown, readings filled ({vals[7]} V), no sideways page scroll")
    first = await pg.locator(".mrow").nth(3).inner_text()
    await pg.locator(".mrow").nth(3).click()
    await pg.wait_for_timeout(200)
    check(await pg.locator(".mrow.sel").inner_text() == first, "tapping a row loads that reading")
    await pg.locator("select").last.select_option(index=1)
    await pg.wait_for_timeout(200)
    day = await pg.locator("select").last.evaluate("s => s.options[s.selectedIndex].text")
    check(day == "2026-11-16" and await pg.locator(".mrow.sel").count() == 0 and await pg.locator(".mrow").count() > 20,
          f"the Day picker switches the table to another day ({day})")
    check(await pg.locator(".card:has-text('MPPT comparison') .chk").count() >= 2, "MPPT comparison lines shown")
    await pg.set_input_files("input[type=file]", str(fx / "bad.csv"))
    await pg.wait_for_timeout(300)
    check("No DC voltage" in await text(pg, ".card:has-text('Monitoring data')"), "a file without DC columns shows a clear error")
    del subprocess

    check(not errs, f"no page errors ({errs[:2]})")
    await ctx.close()


async def pwa_tests(browser):
    print("hosted site (built with --site, served under /SolarTroubleshooter/ like GitHub Pages, then offline)")
    import shutil, subprocess, tempfile
    tmp = Path(tempfile.mkdtemp())
    site = tmp / "SolarTroubleshooter"
    subprocess.run([sys.executable, str(ROOT / "tools" / "build_web.py"), "--site", str(site)], check=True, capture_output=True)
    srv = serve(tmp, 8772, cors=True)
    base = "http://127.0.0.1:8772/SolarTroubleshooter/"
    ctx = await browser.new_context(viewport={"width": 390, "height": 844}, service_workers="allow", accept_downloads=True)
    pg = await ctx.new_page()
    await pg.goto(base)
    ok = await pg.evaluate("""async () => { const r = await navigator.serviceWorker.ready; return !!r.active; }""")
    check(ok, "service worker installed and active")
    man = await pg.evaluate("fetch('manifest.webmanifest').then(r => r.json())")
    check(man.get("display") == "standalone" and len(man.get("icons", [])) >= 2, "manifest: standalone with icons")
    check(await pg.locator(".callout:has-text('Use it offline in the field')").count() == 1, "install banner shows on the hosted site")
    await pg.click(".callout button[aria-label='Dismiss']")
    await pg.reload()
    check(await pg.locator(".callout:has-text('Use it offline in the field')").count() == 0, "dismissed banner stays hidden after reload")
    await pg.click(".bnav .nav-i:has-text('Settings')")
    async with pg.expect_download() as dl:
        await pg.click("a:has-text('Offline file (.html)')")
    got = Path(await (await dl.value).path()).read_text(encoding="utf-8")
    check("const USE_SW=false" in got and "manifest.webmanifest" not in got, "'Offline file' downloads the single-file build (not the cached app page)")
    async with pg.expect_download() as dl:
        await pg.click("a:has-text('Everything (.zip)')")
    check(Path(await (await dl.value).path()).read_bytes()[:2] == b"PK", "'Everything' downloads the zip")
    url_in = await pg.locator(".field:has(label:has-text('Update URL')) input").input_value()
    check(url_in == "https://asarabiapersonal.github.io/SolarTroubleshooter/pack.json", "update URL defaults to the GitHub Pages feed")
    pack = json.loads((site / "pack.json").read_text(encoding="utf-8"))
    pack["version"] = "2099.2.2-1"
    (site / "pack.json").write_text(json.dumps(pack), encoding="utf-8")
    await pg.fill(".field:has(label:has-text('Update URL')) input", base + "pack.json")
    await pg.click("button:has-text('Check for update')")
    await pg.wait_for_timeout(800)
    check("2099.2.2-1" in await pg.inner_text(".hdr .sub"), "update check reaches the network through the service worker (new pack.json seen)")
    srv.shutdown()
    await ctx.set_offline(True)
    await pg.goto(base)
    await pg.wait_for_timeout(300)
    await pg.click(".bnav .nav-i:has-text('Lookup')")
    check(await pg.locator(".fcard").count() == NF, f"reload with the network OFF still shows all {NF} codes")
    await pg.goto(base + "index.html#/flow/safe-shutdown")
    check(await pg.locator(".step").count() == 1, "offline navigation to a guide works (served from cache)")
    await ctx.close()
    shutil.rmtree(tmp)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=GL_ARGS)
        await file_tests(b)
        await pwa_tests(b)
        await b.close()
    print(f"\n{'ALL PASSED' if not FAILS else str(len(FAILS)) + ' FAILED'}")
    raise SystemExit(1 if FAILS else 0)


if __name__ == "__main__":
    asyncio.run(main())
