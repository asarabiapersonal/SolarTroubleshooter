"""Render every fault (quick + detailed) and every guide step at phone, tablet and PC sizes.
Flags Flutter error boxes (solid grey render failures) and saves a contact sheet per size."""
import asyncio, json, os, sys
from collections import deque
from PIL import Image
from playwright.async_api import async_playwright

BASE = "http://localhost:8560"
pack = json.load(open("src/data/pack.json"))
routes = []
for f in pack["faults"]:
    routes += [f"/fault/{f['id']}?mode=quick", f"/fault/{f['id']}?mode=detailed"]
for fl in pack["flows"]:
    paths = {fl["start"]: [fl["start"]]}
    q = deque([fl["start"]])
    while q:
        n = q.popleft()
        for o in fl["nodes"][n]["options"]:
            if o["to"] not in paths:
                paths[o["to"]] = paths[n] + [o["to"]]
                q.append(o["to"])
    for nid, pth in paths.items():
        routes.append(f"/flow/{fl['id']}?mode=detailed&p={'.'.join(pth)}")
# SAMPLE=n keeps every n-th fault / guide-step route (alternating light and dark) for a faster pass
_n = int(os.environ.get("SAMPLE", "1"))
if _n > 1:
    routes = [r + ("&theme=dark" if k % 2 else "") for k, r in enumerate(routes[::_n])]
for a in pack.get("articles", []):
    routes += [f"/article/{a['id']}", f"/article/{a['id']}?theme=dark"]
for t in ["lookup", "guides", "leds", "ref&sec=specs", "ref&sec=commission", "ref&sec=install", "ref&sec=comms", "ref&sec=info", "settings"]:
    routes += [f"/?tab={t}", f"/?tab={t}&theme=dark&mode=detailed"]
# Strings tab: every inverter class × connection style, every module class, both themes
for i in range(9):   # inverter classes in src/cps/pv_presets.py
    for conn in ("fused", "ybranch", "combiner"):
        routes.append(f"/?strings=1&tab=strings&view=size&inv={i}&conn={conn}" + ("&theme=dark" if (i + len(conn)) % 2 else ""))
for mi in range(6):
    routes += [f"/?strings=1&tab=strings&view=size&mod={mi}", f"/?strings=1&tab=strings&view=size&mod={mi}&conn=combiner&theme=dark&mode=detailed"]
for i in (0, 6, 8):   # performance check view
    routes += [f"/?strings=1&tab=strings&view=perf&inv={i}", f"/?strings=1&tab=strings&view=perf&inv={i}&theme=dark&mode=detailed"]
# performance check with an imported monitoring file (tests/run_web.sh sets CPS_TEST_MONFILE)
routes += ["/?strings=1&tab=strings&view=perf&mon=1", "/?strings=1&tab=strings&view=perf&mon=1&inv=8&theme=dark&mode=detailed"]
# temperature units: manual text in °F (default) and °C, Strings site temperatures, Settings
for u in ("F", "C"):
    routes += [f"/fault/sca-tempover?mode=quick&units={u}", f"/fault/sca-tempover?mode=detailed&units={u}&theme=dark",
               f"/?tab=ref&sec=specs&units={u}", f"/?strings=1&tab=strings&view=size&units={u}", f"/?tab=settings&units={u}"]
for m in ["brand:cps", "brand:se", "brand:sol", "brand:tigo", "brand:aps", "brand:ae"]:
    routes += [f"/?tab=lookup&model={m}", f"/?tab=leds&model={m}", f"/?tab=guides&model={m}&theme=dark"]
# 3D tab and each model's elevation screen
routes += ["/?tab=models3d", "/?tab=models3d&theme=dark&model=brand:se"]
for m in pack.get("models3d", {}).get("models", []):
    routes += [f"/m3d/{m['id']}", f"/m3d/{m['id']}?theme=dark"]

# FILTER=a,b keeps only routes containing one of the substrings (quick targeted passes)
if os.environ.get("FILTER"):
    routes = [r for r in routes if any(f in r for f in os.environ["FILTER"].split(","))]

SIZES = [tuple(map(int, s.split("x"))) for s in (sys.argv[1] if len(sys.argv) > 1 else "412x915,1280x800").split(",")]


def rendered(path):
    """The Flet loader is a plain white page; the app paints its ambient background and panels.
    So: rendered once most of the frame is no longer pure white and the frame isn't flat."""
    im = Image.open(path).convert("RGB").resize((100, 100))
    px = list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
    white = sum(1 for c in px if c == (255, 255, 255))
    return white < 0.6 * len(px) and len(set(px)) > 50


def grey_ratio(path):
    im = Image.open(path).convert("RGB").resize((200, 200))
    px = list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
    return sum(1 for c in px if c == (196, 196, 196)) / len(px)


async def worker(b, queue, bad):
    while True:
        try:
            r, (w, h), i = queue.get_nowait()
        except asyncio.QueueEmpty:
            return
        pg = await b.new_page(viewport={"width": w, "height": h})
        try:
            try:
                await pg.goto(BASE + r)
            except Exception:  # server restarting / overloaded: record and move on
                bad.append((r, w, h, "navigation failed"))
                continue
            path = f"/tmp/sweep/{w}x{h}_{i:03d}.png"
            ok, streak = False, 0
            for _ in range(60):  # wait until the app (not the loader) is painted twice in a row
                await pg.wait_for_timeout(450)
                try:
                    await pg.screenshot(path=path, timeout=90000)
                except Exception:  # software GL can be slow under load; just try again
                    streak = 0
                    continue
                streak = streak + 1 if rendered(path) else 0
                if streak >= 2:
                    ok = True
                    break
            if not ok:
                bad.append((r, w, h, "never rendered"))
            g = grey_ratio(path)
            if g > 0.02:
                bad.append((r, w, h, round(g, 3)))
        finally:
            await pg.close()


async def main():
    os.makedirs("/tmp/sweep", exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                    args=["--use-gl=swiftshader", "--enable-webgl"])
        queue = asyncio.Queue()
        for s in SIZES:
            lo, _, hi = os.environ.get("RANGE", "0:99999").partition(":")
            for i, r in enumerate(routes):
                if not int(lo) <= i < int(hi):
                    continue
                if os.environ.get("SKIP_EXISTING") and os.path.exists(f"/tmp/sweep/{s[0]}x{s[1]}_{i:03d}.png"):
                    continue
                queue.put_nowait((r, s, i))
        bad = []
        await asyncio.gather(*[worker(b, queue, bad) for _ in range(int(os.environ.get('CONC', '2')))])
        await b.close()
    print(f"rendered {len(routes)} routes x {len(SIZES)} sizes")
    print("render failures:", bad or "none")
    with open("/tmp/sweep/routes.txt", "w") as fh:
        fh.write("\n".join(f"{i:03d} {r}" for i, r in enumerate(routes)))

asyncio.run(main())
