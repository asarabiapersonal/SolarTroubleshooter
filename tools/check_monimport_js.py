"""Check the monitoring-file importer.

1. Builds test exports in every supported format (CSV, semicolon/decimal-comma CSV, UTF-16 TSV, HTML ".xls",
   .xlsx with a hidden first sheet, Excel 97-2003 .xls with a string table big enough to need CONTINUE records).
2. Checks src/cps/monimport.py reads the .xlsx / .xls cells exactly as openpyxl / xlrd do (if installed).
3. Runs web/src/monimport.js on the same files in node and compares every result with the Python one.

    python tools/check_monimport_js.py [extra files...]
"""
from __future__ import annotations

import datetime as dt
import json
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cps import monimport as M  # noqa: E402

PLANS = [[(18, 4), (18, 4), (18, 4)], [(20, 2), (18, 3), (0, 0), (16, 1)], [(10, 1)]]


def sample_rows(rnd):
    head = ["Timestamp", "Inverter 1: PV1 Voltage (V)", "Inverter 1: PV1 Current (A)", "Inverter 1: PV2 Voltage (V)",
            "Inverter 1: PV2 Current (A)", "Inverter 1: AC Power (kW)", "Inverter 2: MPPT 1 Voltage", "Inverter 2: MPPT 1 Current",
            "Inverter 2: MPPT 2 Voltage", "Inverter 2: MPPT 2 Current", "Inverter 2: Active Power (W)", "Weather: POA Irradiance (W/m²)",
            "Weather: Ambient Temperature (°F)", "Weather: Back of Module Temp (°F)", "Notes"]
    rows = []
    t0 = dt.datetime(2026, 11, 15, 6, 0)
    for k in range(24 * 3 * 4):
        t = t0 + dt.timedelta(minutes=15 * k)
        h = t.hour + t.minute / 60
        sun = max(0.0, math.sin((h - 6.5) / 11 * math.pi)) if 6.5 < h < 17.5 else 0.0
        g = round(950 * sun * (0.8 + 0.2 * rnd.random()), 1)
        row = [t]
        for inv in range(2):
            p = 0.0
            for m in range(2):
                v = round(680 - 40 * sun + rnd.uniform(-5, 5), 3) if sun else None
                i = round(9.5 * 3 * sun * (0.55 if (inv, m) == (1, 1) else 1) + rnd.uniform(0, 0.2), 3) if sun else None
                row += [v, i]
                p += (v or 0) * (i or 0)
            row.append(round(p * 0.98 / 1000, 3) if inv == 0 else round(p * 0.98, 1))
        row += [g if sun else 0, round(40 + 20 * sun, 1), round(45 + 60 * sun, 1) if sun else None,
                ("ünïcode note " if k % 7 == 0 else "note ") + "x" * (k % 40) + str(k)]
        rows.append(row)
    return head, rows


def build(tmp: Path):
    rnd = random.Random(11)
    head, rows = sample_rows(rnd)
    files = {}

    def txt(v, dec=False):
        if v is None:
            return ""
        if isinstance(v, dt.datetime):
            return v.strftime("%m-%d-%Y %H:%M:%S")
        s = str(v)
        return s.replace(".", ",") if dec and isinstance(v, float) else s

    def q(s):
        return '"' + s.replace('"', '""') + '"' if any(ch in s for ch in ',";\n') else s
    files["plain.csv"] = ("\r\n".join(",".join(q(txt(c)) for c in r) for r in [head] + rows) + "\r\n").encode()
    files["euro.csv"] = ("\n".join(";".join(q(txt(c, True)) for c in r) for r in [head] + rows)).encode("utf-8-sig")
    files["utf16.tsv"] = b"\xff\xfe" + ("\n".join("\t".join(txt(c) for c in r) for r in [head] + rows)).encode("utf-16-le")
    html = "<html><body><table>" + "".join("<tr>" + "".join(f"<td>{txt(c).replace('&', '&amp;').replace('<', '&lt;')}</td>" for c in r) + "</tr>"
                                            for r in [head] + rows) + "</table></body></html>"
    files["portal.xls"] = ("\n" + html).encode()
    try:
        import openpyxl
        wb = openpyxl.Workbook()
        ws0 = wb.active
        ws0.title = "Hidden"
        ws0["A1"] = "not this one"
        ws0.sheet_state = "hidden"
        ws = wb.create_sheet("Data")
        ws.append(["Report: inverter export"])
        ws.append([])
        ws.append(head)
        for r in rows:
            ws.append(r)
        p = tmp / "book.xlsx"
        wb.save(p)
        files["book.xlsx"] = p.read_bytes()
    except ImportError:
        print("openpyxl not installed - skipping .xlsx")
    try:
        import xlwt
        wb = xlwt.Workbook(encoding="utf-8")
        ws = wb.add_sheet("Data")
        dfmt = xlwt.easyxf(num_format_str="mm/dd/yyyy hh:mm")
        for c, h in enumerate(head):
            ws.write(0, c, h)
        for r, row in enumerate(rows, 1):
            for c, v in enumerate(row):
                if v is None:
                    continue
                if isinstance(v, dt.datetime):
                    ws.write(r, c, v, dfmt)
                elif c in (2, 4) and isinstance(v, float) and r % 3 == 0:
                    ws.write(r, c, xlwt.Formula(f"{v}*1"))
                else:
                    ws.write(r, c, v)
        ws2 = wb.add_sheet("Second")
        ws2.write(0, 0, "ignored")
        p = tmp / "book97.xls"
        wb.save(p)
        files["book97.xls"] = p.read_bytes()
    except ImportError:
        print("xlwt not installed - skipping .xls")
    return files


def py_result(data, name):
    try:
        t = M.read_table(data, name)
    except ValueError as e:
        return {"err": str(e)}
    out = {"kind": t["kind"], "dc": t["dc"], "nrows": len(t["rows"])}
    try:
        det = M.detect(t["rows"])
    except ValueError as e:
        out["err"] = str(e)
        return out
    out["det"] = det
    out["devs"] = []
    for d in range(len(det["devices"])):
        recs = M.records(t["rows"], det, d, t["dc"])
        k = M.peak_index(recs)
        out["devs"].append({"recs": recs, "peak": k, "cmp": [M.compare(recs, p) for p in PLANS], "txt": [[M.summ_text(x) for x in M.compare(recs, p)["summ"]] for p in PLANS],
                            "apply": M.apply_rec(recs[k], 3) if k >= 0 else None})
    return out


JS = r"""
const MON = require(process.argv[2]);
const fs = require('fs');
const PLANS = JSON.parse(process.argv[3]);
(async () => {
  const out = {};
  for (const f of process.argv.slice(4)) {
    const data = new Uint8Array(fs.readFileSync(f));
    const name = require('path').basename(f);
    let t;
    try { t = await MON.readTable(data); } catch (e) { out[name] = { err: e.message }; continue; }
    const o = { kind: t.kind, dc: t.dc, nrows: t.rows.length };
    let det;
    try { det = MON.detect(t.rows); } catch (e) { o.err = e.message; out[name] = o; continue; }
    o.det = det; o.devs = [];
    for (let d = 0; d < det.devices.length; d++) {
      const recs = MON.records(t.rows, det, d, t.dc); const k = MON.peakIndex(recs);
      o.devs.push({ recs, peak: k, cmp: PLANS.map((p) => MON.compare(recs, p)), txt: PLANS.map((p) => MON.compare(recs, p).summ.map(MON.summText)), apply: k >= 0 ? MON.applyRec(recs[k], 3) : null });
    }
    out[name] = o;
  }
  process.stdout.write(JSON.stringify(out));
})();
"""


def diff(a, b, path="", out=None):
    out = [] if out is None else out
    if len(out) > 10:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b:
                out.append(f"{path}.{k}: missing on one side")
            else:
                diff(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
        for k, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{k}]", out)
    elif isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            out.append(f"{path}: {a!r} vs {b!r}")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if a != b:
            out.append(f"{path}: {a!r} vs {b!r}")
    elif a != b:
        out.append(f"{path}: {a!r} vs {b!r}")
    return out


def check_against_libs(files):
    bad = 0
    if "book.xlsx" in files:
        import io
        import openpyxl
        ws = openpyxl.load_workbook(io.BytesIO(files["book.xlsx"]))["Data"]
        mine = M.read_table(files["book.xlsx"])["rows"]
        for r, row in enumerate(ws.iter_rows(values_only=True)):
            for c, v in enumerate(row):
                m = mine[r][c] if r < len(mine) and c < len(mine[r]) else None
                if isinstance(v, dt.datetime):
                    v = M.excel_date((v - dt.datetime(1899, 12, 30)).total_seconds() / 86400)
                    m = M.excel_date(m) if isinstance(m, float) else m
                if v != m and not (v in (None, "") and m is None):
                    bad += 1
                    if bad < 5:
                        print("xlsx cell", r, c, repr(v), repr(m))
    if "book97.xls" in files:
        import xlrd
        sh = xlrd.open_workbook(file_contents=files["book97.xls"]).sheet_by_index(0)
        mine = M.read_table(files["book97.xls"])["rows"]
        for r in range(sh.nrows):
            for c in range(sh.ncols):
                v = sh.cell_value(r, c)
                m = mine[r][c] if r < len(mine) and c < len(mine[r]) else None
                if v != m and not (v == "" and m is None):
                    bad += 1
                    if bad < 5:
                        print("xls cell", r, c, repr(v), repr(m))
    return bad


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--write-fixture":   # used by tests/run_web.sh
        with tempfile.TemporaryDirectory() as td:
            files = build(Path(td))
        Path(sys.argv[2]).write_bytes(files.get("book97.xls") or files["portal.xls"])
        return
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        files = build(tmp)
        for extra in sys.argv[1:]:
            files[Path(extra).name] = Path(extra).read_bytes()
        paths = []
        for k, v in files.items():
            p = tmp / ("in_" + k)
            p.write_bytes(v)
            paths.append(p)
        try:
            bad = check_against_libs(files)
            print(f"Reader vs openpyxl / xlrd: {'all cells identical' if not bad else f'{bad} cells differ'}")
        except ImportError as e:
            bad = 0
            print("reference libraries missing:", e)
        py = {("in_" + k): json.loads(json.dumps(py_result(v, k))) for k, v in files.items()}
        drv = tmp / "drv.js"
        drv.write_text(JS)
        res = subprocess.run(["node", str(drv), str(ROOT / "web" / "src" / "monimport.js"), json.dumps(PLANS)] + [str(p) for p in paths],
                             capture_output=True, text=True)
        if res.returncode:
            print(res.stderr)
            sys.exit(1)
        js = json.loads(res.stdout)
        nd = 0
        for k in py:
            d = diff(py[k], js.get(k, {}), k)
            o = py[k]
            info = o.get("err") or f"{o['kind']}, {len(o['devs'])} device(s), " + ", ".join(
                f"{len(x['recs'])} readings" for x in o["devs"])
            print(f"  {k[3:]:<14} {info}  ->  {'identical' if not d else 'DIFFERS'}")
            for line in d[:8]:
                print("     ", line)
            nd += len(d)
        print(f"Monitoring import: {len(py)} files, {'identical' if not nd else f'{nd} differences'}")
        sys.exit(1 if nd or bad else 0)


if __name__ == "__main__":
    main()
