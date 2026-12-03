"""Hand-checked numbers for the string math.  Run:  py -m pytest tests/test_pvcalc.py  (from the project root)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cps.pvcalc import Site, auto_size, evaluate, next_fuse, string_limits, vmp_at, voc_at  # noqa: E402
from cps.pv_presets import INVERTERS, MODULES  # noqa: E402

M550 = next(m for m in MODULES if m.pmax == 550)
INV60 = next(i for i in INVERTERS if i.ac_kw == 60)
INV20 = next(i for i in INVERTERS if i.ac_kw == 20)
SITE = Site(t_min=-20, t_high=35)


def close(a, b, tol=0.01):
    return math.isclose(a, b, abs_tol=tol)


def test_voc_cold():
    # 49.9 V × (1 + 0.27 % × 45 °C) = 49.9 × 1.1215 = 55.963 V
    assert close(voc_at(M550, -20), 55.963, 0.005)


def test_vmp_hot():
    # cell = 35 + (45 - 20) × 1.25 = 66.25 °C ; βVmp = -0.35 - 0.048 = -0.398 %/°C
    t = SITE.t_cell_hot(M550)
    assert close(t, 66.25)
    assert close(vmp_at(M550, t), 41.8 * (1 - 0.00398 * 41.25), 0.001)


def test_string_limits_1000v():
    lim = string_limits(M550, INV60, SITE)
    assert lim["n_max_voc"] == 17          # 17 × 55.96 = 951 V ; 18 × 55.96 = 1007 V
    assert lim["n_min_full"] == 16         # 540 V / 34.94 V = 15.5 → 16


def test_string_limits_600v():
    lim = string_limits(M550, INV20, SITE)
    assert lim["n_max_voc"] == 10          # 10 × 55.96 = 560 V ; 11 → 616 V > 600 V


def test_fuse():
    assert next_fuse(1.56 * 13.94) == 25   # 21.7 A → 25 A
    assert next_fuse(1.56 * 2 * 13.94) == 45


def test_evaluate_60k():
    res, summ = evaluate(M550, INV60, SITE, [(17, 2), (17, 2), (17, 2)], "fused")
    r = res[0]
    assert close(r.voc_cold, 17 * 55.963, 0.1)
    assert close(r.imp, 26.32) and close(r.isc, 27.88)
    assert close(summ["p_dc_kw"], 6 * 17 * 0.55)        # 56.1 kW
    assert all(c.status != "fail" for c in r.checks)
    assert not r.fuses_required                           # 1 × 1.25 × 13.94 = 17.4 A < 25 A


def test_too_long_string_fails():
    res, _ = evaluate(M550, INV60, SITE, [(18, 2), (0, 0), (0, 0)], "fused")
    assert next(c for c in res[0].checks if c.key == "voc").status == "fail"


def test_ybranch_fuse_limit():
    # 2 × 13.94 × 1.56 = 43.5 A → 45 A fuse > 30 A wire-box max → not allowed
    res, _ = evaluate(M550, INV60, SITE, [(17, 4), (0, 0), (0, 0)], "ybranch")
    assert res[0].fuse_input == 45
    assert next(c for c in res[0].checks if c.key == "fuse_in").status == "fail"
    assert res[0].fuses_required                          # 3 × 1.25 × 13.94 = 52 A back-feed > 25 A


def test_auto_size_respects_limits():
    plan = auto_size(M550, INV60, SITE, 1.25, "fused")
    res, summ = evaluate(M550, INV60, SITE, plan, "fused")
    assert all(n == 17 for n, s in plan if s)
    assert summ["p_dc_kw"] <= INV60.pv_total_kw
    assert not any(c.status == "fail" for r in res for c in r.checks)


def test_perf_expected_stc():
    from cps.pvcalc import PERF_COND, perf_expected
    m, inv = MODULES[1], INVERTERS[-1]
    cond = dict(PERF_COND, g=1000, t_amb=0, t_mod=22, soil=0, mism=0, wire=0, other=0, years=0, eta=100)   # cell = 25 °C
    e = perf_expected(m, inv, [(10, 1), (0, 0), (0, 0)], cond)
    assert abs(e["t_cell"] - 25) < 1e-9
    r = e["mppt"][0]
    assert abs(r["voc"] - 10 * m.voc) < 1e-6 and abs(r["vmp"] - 10 * m.vmp) < 1e-6 and abs(r["imp"] - m.imp) < 1e-9


def test_perf_missing_string():
    from cps.pvcalc import PERF_COND, perf_compare, perf_expected
    m, inv = MODULES[1], INVERTERS[-1]
    plan = [(16, 3), (16, 3), (16, 3)]
    cond = dict(PERF_COND, g=700, t_amb=20)
    e = perf_expected(m, inv, plan, cond)
    r = e["mppt"][0]
    out = perf_compare(m, inv, plan, cond, {"mppt": [{"v": r["vmp"], "i": r["imp"] * 2 / 3}], "ac": None})
    chk = {c["key"]: c for c in out["rows"][0]["checks"]}
    assert chk["v"]["status"] == "ok" and chk["i"]["status"] == "fail" and "1 of 3" in chk["i"]["why"]
