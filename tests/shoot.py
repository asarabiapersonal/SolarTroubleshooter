"""Screenshot routes of the running web build at several viewport sizes.

usage: python tests/shoot.py OUTDIR "route1" "route2" ... [--sizes 1366x800,800x1280,1280x800]
Requires the app running with CPS_WEB=1 (default port 8560).
"""
import asyncio
import re
import sys

from playwright.async_api import async_playwright

BASE = "http://localhost:8560"


async def main():
    args = sys.argv[1:]
    sizes = "1366x820,800x1280"
    if "--sizes" in args:
        i = args.index("--sizes")
        sizes = args[i + 1]
        del args[i:i + 2]
    wait = 3500
    if "--wait" in args:
        i = args.index("--wait")
        wait = int(args[i + 1])
        del args[i:i + 2]
    out, routes = args[0], args[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                    args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        for sz in sizes.split(","):
            w, h = map(int, sz.split("x"))
            for r in routes:
                pg = await b.new_page(viewport={"width": w, "height": h})
                errs = []
                pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
                await pg.goto(BASE + r)
                await pg.wait_for_timeout(wait)
                name = re.sub(r"[^a-zA-Z0-9]+", "_", r).strip("_") or "home"
                path = f"{out}/{name}_{w}x{h}.png"
                await pg.screenshot(path=path)
                print(path, ("ERR: " + " | ".join(errs[:3])) if errs else "")
                await pg.close()
        await b.close()


asyncio.run(main())
