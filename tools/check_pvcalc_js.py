"""Cross-check web/src/pvcalc.js against src/cps/pvcalc.py (the unit-tested reference).

Runs every inverter class x module class x connection mode x several site temperatures through auto_size and
evaluate in both languages, plus extra hand-picked and pseudo-random plans, and compares every number, check
status and display string.   python tools/check_pvcalc_js.py
"""
from __future__ import annotations

import dataclasses
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from cps.pv_presets import INVERTERS, MODULES  # noqa: E402
from cps.pvcalc import Site, auto_size, evaluate  # noqa: E402
from build_web import presets  # noqa: E402

SITES = [(-20, 35, False), (-35, 40, True), (-5, 30, False), (-40, 45, True), (0, 25, False)]
MODES = ["fused", "ybranch", "combiner"]
RATIOS = [1.0, 1.25, 1.5]


def cases():
    rnd = random.Random(7)
    out = []
    for i, inv in enumerate(INVERTERS):
        for j, _ in enumerate(MODULES):
            for (tmin, thigh, roof) in SITES:
                for mode in MODES:
                    for ratio in RATIOS:
                        out.append({"inv": i, "mod": j, "t_min": tmin, "t_high": thigh, "roof": roof, "mode": mode,
                                    "ratio": ratio, "plan": None})
                    plan = [(rnd.randint(1, 40), rnd.randint(0, 12)) for _ in range(inv.mppts)]
                    out.append({"inv": i, "mod": j, "t_min": tmin, "t_high": thigh, "roof": roof, "mode": mode,
                                "ratio": 1.25, "plan": plan})
    return out


def py_run(c):
    inv, m = INVERTERS[c["inv"]], MODULES[c["mod"]]
    site = Site(c["t_min"], c["t_high"], 10.0 if c["roof"] else 0.0)
    plan = [tuple(x) for x in c["plan"]] if c["plan"] else auto_size(m, inv, site, c["ratio"], c["mode"])
    res, summ = evaluate(m, inv, site, plan, c["mode"])
    return {"plan": [list(x) for x in plan],
            "res": [{k: getattr(r, k) for k in ("voc_cold", "vmp_hot", "vmp_cold", "imp", "isc", "i_max", "p_kw", "inputs_used",
                                                 "fuse_string", "fuse_input", "fuses_required")} | {"status": r.status,
                    "checks": [dataclasses.asdict(x) for x in r.checks]} for r in res],
            "summ": {k: summ[k] for k in ("p_dc_kw", "dc_ac", "modules", "strings", "t_cell_hot", "voc_cold_mod", "vmp_hot_mod",
                                          "vmp_cold_mod", "limits")} | {"checks": [dataclasses.asdict(x) for x in summ["checks"]]}}


JS_DRIVER = r"""
const cases = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));
const out = cases.map((c) => {
  const inv = PRESETS.inverters[c.inv], m = PRESETS.modules[c.mod];
  const site = { t_min: c.t_min, t_high: c.t_high, roof_extra: c.roof ? 10 : 0 };
  const plan = c.plan || PV.autoSize(m, inv, site, c.ratio, c.mode);
  const [res, summ] = PV.evaluate(m, inv, site, plan, c.mode);
  const pick = (o, ks) => Object.fromEntries(ks.map((k) => [k, o[k]]));
  return { plan, res: res.map((r) => Object.assign(pick(r, ["voc_cold","vmp_hot","vmp_cold","imp","isc","i_max","p_kw","inputs_used","fuse_string","fuse_input","fuses_required"]),
             { status: r.status, checks: r.checks })),
           summ: Object.assign(pick(summ, ["p_dc_kw","dc_ac","modules","strings","t_cell_hot","voc_cold_mod","vmp_hot_mod","vmp_cold_mod","limits"]), { checks: summ.checks }) };
});
process.stdout.write(JSON.stringify(out));
"""


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return [f"{path}: keys {sorted(set(a) ^ set(b))}"]
        return [d for k in a for d in diff(a[k], b[k], f"{path}.{k}")]
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            return [f"{path}: len {len(a)} != {len(b)}"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in diff(x, y, f"{path}[{i}]")]
    if isinstance(a, bool) or isinstance(b, bool):
        return [] if a == b else [f"{path}: {a!r} != {b!r}"]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return [] if abs(a - b) <= 1e-9 * max(1, abs(a)) else [f"{path}: {a!r} != {b!r}"]
    return [] if a == b else [f"{path}: {a!r} != {b!r}"]


def main():
    cs = cases()
    py = [py_run(c) for c in cs]
    js_src = (f"const PRESETS = {json.dumps(presets())};\n" + (ROOT / "web" / "src" / "pvcalc.js").read_text(encoding="utf-8")
              + JS_DRIVER)
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "cases.json").write_text(json.dumps(cs))
        (Path(td) / "run.js").write_text(js_src, encoding="utf-8")
        js = json.loads(subprocess.run(["node", str(Path(td) / "run.js"), str(Path(td) / "cases.json")],
                                       capture_output=True, text=True, check=True).stdout)
    bad = 0
    for c, a, b in zip(cs, py, js):
        d = diff(a, b)
        if d:
            bad += 1
            if bad <= 8:
                print("MISMATCH", c, d[:5])
    print(f"{len(cs)} cases compared ({len(cs) - bad} identical, {bad} differ)")

    # °C -> °F text conversion: web/src/core.js tempText vs src/cps/data.py temp_text on the whole pack + edge cases
    from cps.data import localize_temps
    pack = json.loads((ROOT / "src" / "data" / "pack.json").read_text(encoding="utf-8"))
    extra = ["-30 to +60 °C", "T ±2 °C", "±0.5 °C", "−5 °C", "+0 °C", "-0.4 °C", "12.25 °C", "-17.8 °C", "1 to 2 °C",
             "a 20–30 °C b", "%/°C", "45°C", "-40 °C to 85 °C", "0.05 °C", "-0.05 °C"]
    core = (ROOT / "web" / "src" / "core.js").read_text(encoding="utf-8")
    conv = core[core.index("const C2F"):core.index("// ------------------------------------------------------------------ data pack")]
    js_src = ("var settings = { temp_unit: 'F' };\n" + conv +
              "const d = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));"
              "process.stdout.write(JSON.stringify(localizeTemps(d)));")
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "in.json").write_text(json.dumps({"pack": pack, "extra": extra}), encoding="utf-8")
        (Path(td) / "conv.js").write_text(js_src, encoding="utf-8")
        js_out = json.loads(subprocess.run(["node", str(Path(td) / "conv.js"), str(Path(td) / "in.json")],
                                           capture_output=True, text=True, check=True).stdout)
    py_out = localize_temps({"pack": pack, "extra": extra})
    d = diff(py_out, js_out)
    for x in d[:8]:
        print("UNITS MISMATCH", x)
    n = sum(1 for _ in json.dumps(pack, ensure_ascii=False).split("°C")) - 1 + len(extra)
    print(f"°C -> °F text: {n} temperatures compared, {'identical' if not d else f'{len(d)} differ'}")

    # 3D flat views: web/src/model3d.js m3Prims vs src/cps/model3d_view.py elevation_items (fallback + Flet app)
    from cps.model3d_view import elevation_items
    combos = []
    for m in pack.get("models3d", {}).get("models", []):
        for o in ({"dims": True, **{x["id"]: x["default"] for x in m["options"]}}, {"dims": True, **{x["id"]: True for x in m["options"]}},
                  {"dims": True, **{x["id"]: False for x in m["options"]}}):
            for v in ("front", "left"):
                combos.append((m, v, o))
    js_src = ((ROOT / "web" / "src" / "model3d.js").read_text(encoding="utf-8") +
              "\nconst C = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));"
              "process.stdout.write(JSON.stringify(C.map(([m, v, o]) => m3Prims(m, v, o).map((it) => [it.k, it.p.name, it.u ?? 0, it.y ?? 0, it.w ?? 0, it.h ?? 0,"
              " it.pts || null]))));")
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "in.json").write_text(json.dumps(combos), encoding="utf-8")
        (Path(td) / "m3.js").write_text(js_src, encoding="utf-8")
        js_m3 = json.loads(subprocess.run(["node", str(Path(td) / "m3.js"), str(Path(td) / "in.json")],
                                          capture_output=True, text=True, check=True).stdout)
    py_m3 = [[[i["k"], i["name"], i.get("u", 0), i.get("y", 0), i.get("w", 0), i.get("h", 0), [list(q) for q in i["pts"]] if "pts" in i else None]
              for i in elevation_items(m, v, o)] for m, v, o in combos]
    d3 = diff(py_m3, js_m3)
    for x in d3[:8]:
        print("3D VIEW MISMATCH", x)
    print(f"3D flat views: {len(combos)} views, {sum(len(v) for v in py_m3)} shapes compared, {'identical' if not d3 else f'{len(d3)} differ'}")
    # field performance check: perf_compare (pvcalc.py) vs PV.perfCompare (pvcalc.js)
    from cps.pvcalc import PERF_COND, perf_compare
    rnd = random.Random(11)
    pcs = []
    for _ in range(1500):
        i, j = rnd.randrange(len(INVERTERS)), rnd.randrange(len(MODULES))
        inv = INVERTERS[i]
        plan = [(rnd.randint(0, 30), rnd.randint(0, 8)) for _ in range(inv.mppts)]
        cond = dict(PERF_COND, g=rnd.choice([0, 80, 150, 450, 800, 950, 1000, 1100]), t_amb=rnd.uniform(-15, 40),
                    t_mod=rnd.choice([None, None, rnd.uniform(0, 70)]), soil=rnd.choice([0, 2, 5]), mism=rnd.choice([0, 2]),
                    wire=rnd.choice([0, 1.5, 3]), other=rnd.choice([0, 3]), years=rnd.choice([0, 5, 12]), degr=rnd.choice([0.5, 0.8]),
                    eta=rnd.choice([97, 98, 98.5]))
        def mv(x):
            return None if rnd.random() < 0.3 else round(x * rnd.uniform(0.6, 1.2), 1)
        meas = {"mppt": [{"v": mv(500), "i": mv(40), "voc": mv(700), "isc": mv(12)} for _ in plan], "ac": mv(inv.ac_kw * 0.8)}
        pcs.append({"inv": i, "mod": j, "plan": plan, "cond": cond, "meas": meas})
    py_p = [perf_compare(MODULES[c["mod"]], INVERTERS[c["inv"]], [tuple(x) for x in c["plan"]], c["cond"], c["meas"]) for c in pcs]
    js_src = (f"const PRESETS = {json.dumps(presets())};\n" + (ROOT / "web" / "src" / "pvcalc.js").read_text(encoding="utf-8") +
              "\nconst P = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));"
              "process.stdout.write(JSON.stringify(P.map((c) => PV.perfCompare(PRESETS.modules[c.mod], PRESETS.inverters[c.inv], c.plan, c.cond, c.meas))));")
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "in.json").write_text(json.dumps(pcs), encoding="utf-8")
        (Path(td) / "pf.js").write_text(js_src, encoding="utf-8")
        js_p = json.loads(subprocess.run(["node", str(Path(td) / "pf.js"), str(Path(td) / "in.json")],
                                         capture_output=True, text=True, check=True).stdout)
    dp = diff(json.loads(json.dumps(py_p)), js_p)
    for x in dp[:8]:
        print("PERF MISMATCH", x)
    print(f"Performance check: {len(pcs)} cases, {'identical' if not dp else f'{len(dp)} differ'}")
    sys.exit(1 if bad or d or d3 or dp else 0)


if __name__ == "__main__":
    main()
