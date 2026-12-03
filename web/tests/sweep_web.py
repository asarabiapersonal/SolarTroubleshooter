"""Layout audit for the single-file web build: every screen, every fault, every guide step, every article,
every Strings preset and LED state, at phone / tablet / desktop widths in light and dark.

Per screen it checks: no horizontal page overflow, no text clipped by an overflow:hidden box (except intentional
1-3 line ellipsis), no overlapping siblings, no JS errors. Screenshots a sample for visual review.

    python web/tests/sweep_web.py            # full run
    SHOTS=0 python web/tests/sweep_web.py    # checks only
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from collections import defaultdict, deque
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / "web" / "dist" / "Inverter-Troubleshooter.html"
OUT = Path(os.environ.get("OUT", "/tmp/websweep"))
SHOTS = os.environ.get("SHOTS", "1") != "0"
SIZES = [(360, 760, "p360"), (390, 844, "p390"), (768, 1024, "t768"), (1024, 768, "t1024"), (1280, 860, "d1280")]
THEMES = ["light", "dark"]

AUDIT_JS = r"""
() => {
  const issues = [];
  const vw = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > vw + 1) issues.push(`page scrolls sideways: ${document.documentElement.scrollWidth}px > ${vw}px`);
  const name = (el) => el.tagName.toLowerCase() + (el.className && typeof el.className === "string" ? "." + el.className.trim().split(/\s+/).join(".") : "") + (el.textContent ? ` "${el.textContent.trim().slice(0, 40)}"` : "");
  const scrollerOK = (el) => el.closest(".hscroll, .diag, .side") !== null;
  const hiddenTree = (el) => { const d = el.closest("details"); return d && !d.open && !el.closest("summary"); };
  const clampOK = (el) => el.closest(".clamp1, .clamp2, .clamp3") !== null;
  const els = [...document.querySelectorAll("#app *")].filter((el) => !el.closest("svg") && !hiddenTree(el) && !/^(INPUT|SELECT|TEXTAREA|OPTION)$/.test(el.tagName));   // fields scroll their own text
  const vis = new Map();
  for (const el of els) { const cs = getComputedStyle(el); vis.set(el, cs); }
  const shown = (el) => { const cs = vis.get(el); return cs && cs.display !== "none" && cs.visibility !== "hidden" && el.getClientRects().length > 0; };
  for (const el of els) {
    if (!shown(el)) continue;
    const cs = vis.get(el);
    // text cut off by its own overflow:hidden box
    if ((cs.overflowX === "hidden" || cs.overflowX === "clip") && el.scrollWidth > el.clientWidth + 1 && cs.textOverflow !== "ellipsis" && !clampOK(el) && !scrollerOK(el))
      issues.push(`clipped sideways (${el.scrollWidth}>${el.clientWidth}): ${name(el)}`);
    if ((cs.overflowY === "hidden" || cs.overflowY === "clip") && el.scrollHeight > el.clientHeight + 1 && !clampOK(el) && !scrollerOK(el))
      issues.push(`clipped vertically (${el.scrollHeight}>${el.clientHeight}): ${name(el)}`);
    // leaf text spilling outside the nearest clipping ancestor
    if (el.children.length === 0 && el.textContent.trim() && !clampOK(el) && !scrollerOK(el) && cs.textOverflow !== "ellipsis") {
      const rg = document.createRange(); rg.selectNodeContents(el);
      const r = rg.getBoundingClientRect();          // the text itself, not its box (text can overflow a box)
      if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 1 && cs.overflowX === "visible") issues.push(`text wider than its box (${el.scrollWidth}>${el.clientWidth}): ${name(el)}`);
      let a = el.parentElement;
      while (a && a.id !== "app") { const s = vis.get(a); if (s && (s.overflowX !== "visible" || s.overflowY !== "visible")) break; a = a.parentElement; }
      if (a && a.id !== "app") {
        const ar = a.getBoundingClientRect();
        if (r.right > ar.right + 1.5 || r.left < ar.left - 1.5 || r.bottom > ar.bottom + 1.5 || r.top < ar.top - 1.5) issues.push(`spills out of ${name(a).slice(0, 40)}: ${name(el)}`);
      }
      if (r.right > vw + 1 || r.left < -1) issues.push(`off-screen: ${name(el)}`);
    }
  }
  // overlapping siblings (normal flow only)
  for (const p of els) {
    if (!shown(p) || scrollerOK(p)) continue;
    const kids = [...p.children].filter((k) => { const s = vis.get(k); return s && shown(k) && s.position !== "absolute" && s.position !== "fixed" && s.float === "none" && k.tagName !== "svg"; });
    if (kids.length < 2) continue;
    const rs = kids.map((k) => k.getBoundingClientRect());
    for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) {
      const a = rs[i], b = rs[j];
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), hh = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (w > 1.5 && hh > 1.5 && a.width > 0 && b.width > 0) issues.push(`overlap ${w.toFixed(0)}x${hh.toFixed(0)}: ${name(kids[i]).slice(0, 50)} / ${name(kids[j]).slice(0, 50)}`);
    }
  }
  return [...new Set(issues)];
}
"""


def flow_paths(pack):
    """Shortest path from the start to every node of every guide."""
    out = []
    for fl in pack["flows"]:
        nodes, start = fl["nodes"], fl["start"]
        prev, q = {start: None}, deque([start])
        while q:
            n = q.popleft()
            for o in nodes[n].get("options", []):
                if o["to"] not in prev:
                    prev[o["to"]] = n
                    q.append(o["to"])
        for nid in nodes:
            if nid not in prev:
                continue
            path, x = [], nid
            while x is not None:
                path.append(x)
                x = prev[x]
            out.append((f"flow-{fl['id']}-{nid}", f"#/flow/{fl['id']}?p={'.'.join(reversed(path))}"))
    return out


def routes(pack):
    r = []
    brands = ["all"] + [f"brand:{b}" for b in ("cps", "se", "sol", "tigo", "aps", "ae")]
    for b in brands:
        for mode in ("quick", "detailed"):
            for tab in ("lookup", "guides", "leds", "models3d", "settings"):
                r.append((f"{tab}-{b}-{mode}", f"#/?tab={tab}&model={b}&mode={mode}"))
            for sec in ("specs", "commission", "install", "comms", "info"):
                r.append((f"ref-{sec}-{b}-{mode}", f"#/?tab=ref&sec={sec}&model={b}&mode={mode}"))
    for t in ("warning", "alarm", "protection", "fault", "led", "gateway"):
        r.append((f"lookup-type-{t}", f"#/?tab=lookup&model=all&type={t}&mode=quick"))
    for q in ("90", "fan", "isolation", "zzzz-no-match", "Critical 7"):
        r.append((f"lookup-q-{q}", f"#/?tab=lookup&model=all&q={q}"))
    for f in pack["faults"]:
        for mode in ("quick", "detailed"):
            r.append((f"fault-{f['id']}-{mode}", f"#/fault/{f['id']}?mode={mode}"))
    r += flow_paths(pack)
    for a in pack.get("articles", []):
        r.append((f"article-{a['id']}", f"#/article/{a['id']}"))
    for m in pack.get("models3d", {}).get("models", []):
        r.append((f"m3d-{m['id']}", f"#/m3d/{m['id']}"))
    for pn in pack["leds"]["panels"]:   # every state of every rule-based LED panel
        for led in pn["leds"]:
            for st in led["states"]:
                r.append((f"panel-{pn['id']}-{led['id']}-{st}", f"#/?tab=leds&model={pn['models'][0]}&panel={pn['id']}:{led['id']}:{st}"))
    for i in range(9):   # inverter classes in src/cps/pv_presets.py
        for j in range(6):
            for c in ("fused", "ybranch", "combiner"):
                r.append((f"strings-{i}-{j}-{c}", f"#/?strings=1&tab=strings&view=size&inv={i}&mod={j}&conn={c}&mode=detailed"))
    for i in (0, 3, 6, 8):   # performance check view
        for j in (1, 6):
            r.append((f"strings-perf-{i}-{j}", f"#/?strings=1&tab=strings&view=perf&inv={i}&mod={j}&mode=detailed"))
    for pw in ("on", "off"):
        for run in ("on", "off", "flash"):
            for grid in ("on", "off", "flash"):
                for fault in ("off", "on", "slow", "fast"):
                    r.append((f"leds-cps-{pw}{run}{grid}{fault}", f"#/?tab=leds&model=brand:cps&leds=power:{pw},run:{run},grid:{grid},fault:{fault}"))
    # temperature-bearing screens in both units (kept last: the unit setting sticks for the rest of a batch)
    temp_faults = [f["id"] for f in pack["faults"] if "°C" in json.dumps(f, ensure_ascii=False)]
    for unit in ("F", "C"):
        for fid in temp_faults:
            r.append((f"units{unit}-fault-{fid}", f"#/fault/{fid}?mode=detailed&units={unit}"))
        r.append((f"units{unit}-specs", f"#/?tab=ref&sec=specs&model=all&mode=quick&units={unit}"))
        r.append((f"units{unit}-strings", f"#/?strings=1&tab=strings&view=size&inv=6&mod=1&conn=fused&mode=detailed&units={unit}"))
        r.append((f"units{unit}-settings", f"#/?tab=settings&units={unit}"))
    return r


async def worker(browser, jobs, results, shots):
    while jobs:
        w, hgt, tag, theme, batch = jobs.pop()
        ctx = await browser.new_context(viewport={"width": w, "height": hgt}, device_scale_factor=1)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto(HTML.as_uri())
        await pg.evaluate(f"() => {{ settings.theme = {theme!r}; render(); }}")
        for name, route in batch:
            await pg.evaluate("(r) => { location.hash = r; }", route)
            await pg.wait_for_timeout(15)
            await pg.evaluate("() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))")
            issues = await pg.evaluate(AUDIT_JS)
            if errs:
                issues += [f"JS: {e}" for e in errs]
                errs.clear()
            key = f"{tag}-{theme}"
            results[name][key] = issues
            if SHOTS and (name in shots) and (tag, theme) in (("p390", "light"), ("d1280", "dark"), ("t768", "light")):
                await pg.screenshot(path=str(OUT / f"{key}-{name}.png"), full_page=True)
        await ctx.close()


async def main():
    pack = json.loads((ROOT / "src" / "data" / "pack.json").read_text(encoding="utf-8"))
    rs = routes(pack)
    OUT.mkdir(parents=True, exist_ok=True)
    shots = {n for n, _ in rs if n.split("-")[0] in ("lookup", "guides", "settings", "article", "strings", "leds", "models3d") and (
        n.endswith("all-quick") or n.endswith("all-detailed") or n.startswith("article") or n in (
            "strings-7-1-fused", "strings-7-1-ybranch", "strings-0-5-combiner", "strings-4-4-fused", "leds-cps-onflashoffslow",
            "leds-all-quick", "lookup-q-zzzz-no-match"))}
    shots |= {n for n, _ in rs if n.startswith("units") or n.startswith("m3d-") or n.startswith("models3d-")}
    shots |= {n for n, _ in rs if n.startswith("ref-") and n.endswith("-all-quick")}
    shots |= {"fault-" + pack["faults"][i]["id"] + "-detailed" for i in (0, 40, 80, 121)}
    shots |= {n for n, _ in rs if n.startswith("flow-safe-shutdown-") or n.startswith("flow-sol-iso-")}
    jobs = []
    chunk = 120
    for w, hgt, tag in SIZES:
        for theme in THEMES:
            for i in range(0, len(rs), chunk):
                jobs.append((w, hgt, tag, theme, rs[i:i + chunk]))
    results = defaultdict(dict)
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--ignore-gpu-blocklist"])
        await asyncio.gather(*[worker(browser, jobs, results, shots) for _ in range(6)])
        await browser.close()
    bad = {n: {k: v for k, v in d.items() if v} for n, d in results.items()}
    bad = {n: d for n, d in bad.items() if d}
    total = sum(len(d) for d in results.values())
    print(f"{len(rs)} screens x {len(SIZES)} widths x {len(THEMES)} themes = {total} renders; {len(bad)} screens with issues")
    by_issue = defaultdict(list)
    for n, d in bad.items():
        for k, iss in d.items():
            for i in iss:
                by_issue[i].append(f"{n}@{k}")
    for i, where in sorted(by_issue.items(), key=lambda x: -len(x[1]))[:40]:
        print(f"  [{len(where)}x] {i}\n        e.g. {', '.join(where[:3])}")
    (OUT / "report.json").write_text(json.dumps(bad, indent=1))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
