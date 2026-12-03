"""PV string sizing math for string inverters (pure Python, no UI) - unit-tested in tests/test_pvcalc.py.

Model (per MPPT): `strings` identical series strings of `n` modules each.

  Voc(T) = Voc_stc · (1 + βVoc·(T - 25))            NEC 690.7(A)(1): manufacturer temperature-coefficient method
  Vmp(T) = Vmp_stc · (1 + βVmp·(T - 25))            βVmp ≈ γPmax - αIsc  (P = V·I; Imp tracks Isc)
  T_cell,hot = T_amb,high + (NOCT - 20) · 1000/800 + extra (roof-mount allowance)
  Max circuit current = 1.25 · Isc · strings       NEC 690.8(A)(1)
  String OCPD ≥ 1.56 · Isc (1.25 × 1.25), ≤ module max series fuse     NEC 690.9(B)
  String fuses required when backfeed (strings - 1) · 1.25 · Isc > module max series fuse   NEC 690.9(A)

Temperatures in °C, coefficients in %/°C, voltages in V, currents in A, power in W.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

FUSE_SIZES = (5, 6, 8, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50, 60)


@dataclass
class Module:
    name: str
    pmax: float          # W (STC)
    voc: float           # V
    vmp: float           # V
    isc: float           # A
    imp: float           # A
    b_voc: float         # %/°C (negative)
    g_pmax: float        # %/°C (negative)
    a_isc: float         # %/°C (positive)
    noct: float = 45.0   # °C
    v_sys: float = 1500  # module max system voltage
    fuse: float = 25     # module max series fuse rating, A
    note: str = ""

    @property
    def b_vmp(self) -> float:
        return self.g_pmax - self.a_isc


@dataclass
class Inverter:
    name: str
    short: str
    mppts: int
    ac_kw: float
    vdc_max: float                 # absolute max DC input voltage
    v_op: tuple                    # operating MPPT range (min, max)
    v_full: tuple                  # full-power MPPT window (min, max)
    v_start: float
    imp_max: float | None          # max operating input current per MPPT (A)
    isc_max: float | None          # max PV short-circuit current per MPPT (A)
    isc_rule: str = "stc"          # "stc": compare Σ Isc · "x1.25": compare 1.25 · Σ Isc
    inputs: int = 5                # fused inputs per MPPT
    fuse_max: float = 30           # largest input fuse the wire box accepts (A)
    pv_mppt_kw: float | None = None    # max PV (DC STC) per MPPT
    pv_total_kw: float | None = None   # max PV (DC STC) total
    ac_note: str = ""
    src: str = ""


@dataclass
class Site:
    t_min: float = -20.0     # record / extreme-minimum ambient (°C)
    t_high: float = 35.0     # design high ambient (°C)
    roof_extra: float = 0.0  # extra cell-temperature allowance for close roof mounting (°C)

    def t_cell_hot(self, m: Module) -> float:
        return self.t_high + (m.noct - 20.0) * 1000.0 / 800.0 + self.roof_extra

    def t_cell_cold_sun(self, m: Module) -> float:
        """Cell temperature at full sun on the coldest day (record low + NOCT rise) - for the Vmp-high check.
        Voc still uses the bare record low: at dawn the cells sit at ambient with almost no current."""
        return self.t_min + (m.noct - 20.0) * 1000.0 / 800.0


@dataclass
class Check:
    key: str
    label: str
    value: str
    limit: str
    status: str   # ok | warn | fail | info
    why: str = ""


@dataclass
class MpptResult:
    idx: int
    n: int
    strings: int
    voc_cold: float
    vmp_stc: float
    vmp_hot: float
    vmp_cold: float
    imp: float
    isc: float
    i_max: float
    p_kw: float
    inputs_used: int
    fuse_string: int | None
    fuse_input: int | None
    fuses_required: bool
    checks: list = field(default_factory=list)

    @property
    def status(self) -> str:
        order = {"fail": 3, "warn": 2, "ok": 1, "info": 0}   # an info note never hides a pass
        return max((c.status for c in self.checks), key=lambda s: order[s], default="ok")


def next_fuse(amps: float) -> int:
    for f in FUSE_SIZES:
        if f >= amps - 1e-9:
            return f
    return int(math.ceil(amps / 5.0) * 5)


def voc_at(m: Module, t: float) -> float:
    return m.voc * (1 + m.b_voc / 100.0 * (t - 25.0))


def vmp_at(m: Module, t: float) -> float:
    return m.vmp * (1 + m.b_vmp / 100.0 * (t - 25.0))


def string_limits(m: Module, inv: Inverter, site: Site) -> dict:
    """Longest / shortest string length that respects voltage limits."""
    v_lim = min(inv.vdc_max, m.v_sys)
    n_max_voc = int(math.floor(v_lim / voc_at(m, site.t_min) + 1e-9))
    n_max_op = int(math.floor(inv.v_op[1] / vmp_at(m, site.t_cell_cold_sun(m)) + 1e-9))
    n_min_full = int(math.ceil(inv.v_full[0] / vmp_at(m, site.t_cell_hot(m)) - 1e-9))
    n_min_op = int(math.ceil(inv.v_op[0] / vmp_at(m, site.t_cell_hot(m)) - 1e-9))
    return {"n_max": max(0, min(n_max_voc, n_max_op)), "n_max_voc": n_max_voc,
            "n_min_full": n_min_full, "n_min_op": n_min_op}


def evaluate(m: Module, inv: Inverter, site: Site, mppts: list[tuple[int, int]], mode: str = "fused"):
    """mppts: [(modules per string, strings)] per MPPT. mode: fused | ybranch | combiner.
    Returns (list[MpptResult], summary dict)."""
    t_hot = site.t_cell_hot(m)
    voc_c, vmp_h, vmp_c = voc_at(m, site.t_min), vmp_at(m, t_hot), vmp_at(m, site.t_cell_cold_sun(m))
    results = []
    for k, (n, s) in enumerate(mppts, 1):
        r = MpptResult(idx=k, n=n, strings=s, voc_cold=n * voc_c, vmp_stc=n * m.vmp, vmp_hot=n * vmp_h,
                       vmp_cold=n * vmp_c, imp=s * m.imp, isc=s * m.isc, i_max=1.25 * s * m.isc,
                       p_kw=n * s * m.pmax / 1000.0, inputs_used=0, fuse_string=None, fuse_input=None,
                       fuses_required=False)
        if n == 0 or s == 0:
            r.checks.append(Check("empty", "MPPT unused", "-", "-", "info", "No strings on this MPPT."))
            results.append(r)
            continue
        C = r.checks.append
        # --- voltage
        v_lim = min(inv.vdc_max, m.v_sys)
        C(Check("voc", "String Voc at record low", f"{r.voc_cold:,.0f} V", f"≤ {v_lim:,.0f} V",
                "ok" if r.voc_cold <= v_lim else "fail",
                f"{n} × {voc_c:.2f} V at {site.t_min:.0f} °C. Over the limit can destroy the inverter "
                f"(NEC 690.7)."))
        if r.vmp_hot < inv.v_op[0]:
            st = "fail"
        elif r.vmp_hot < inv.v_full[0]:
            st = "warn"
        else:
            st = "ok"
        C(Check("vmp_hot", "String Vmp on a hot day", f"{r.vmp_hot:,.0f} V",
                f"≥ {inv.v_full[0]:,.0f} V full power", st,
                f"Cell ≈ {t_hot:.0f} °C. Below the full-power window the inverter derates; below "
                f"{inv.v_op[0]:.0f} V it stops tracking."))
        C(Check("vmp_cold", "String Vmp on a cold, sunny day", f"{r.vmp_cold:,.0f} V",
                f"≤ {inv.v_full[1]:,.0f} V full power", "ok" if r.vmp_cold <= inv.v_full[1] else
                ("warn" if r.vmp_cold <= inv.v_op[1] else "fail"),
                f"Cell ≈ {site.t_cell_cold_sun(m):.0f} °C. Above the full-power window the MPPT still works but output may be limited."))
        # --- current
        if inv.imp_max:
            C(Check("imp", "MPPT operating current", f"{r.imp:.1f} A", f"≤ {inv.imp_max:g} A",
                    "ok" if r.imp <= inv.imp_max else "warn",
                    "Above the limit the inverter current-limits (clips) this MPPT - no damage, lost energy."))
        if inv.isc_max:
            isc_cmp = r.isc * (1.25 if inv.isc_rule == "x1.25" else 1.0)
            rule = "1.25 × Σ Isc" if inv.isc_rule == "x1.25" else "Σ Isc"
            C(Check("isc", f"MPPT short-circuit current ({rule})", f"{isc_cmp:.1f} A", f"≤ {inv.isc_max:g} A",
                    "ok" if isc_cmp <= inv.isc_max else "fail", "Hard limit from the inverter datasheet."))
        # --- inputs and fusing
        backfeed = (s - 1) * 1.25 * m.isc
        r.fuses_required = backfeed > m.fuse
        r.fuse_string = next_fuse(1.56 * m.isc)
        if mode == "fused":
            r.inputs_used = s
            C(Check("inputs", "Fused inputs used", f"{s}", f"≤ {inv.inputs}", "ok" if s <= inv.inputs else "fail",
                    "One string per fuse holder in the wire box."))
            lim = min(m.fuse, inv.fuse_max) if inv.fuse_max else m.fuse
            ok = r.fuse_string <= lim
            C(Check("fuse", "String fuse (≥ 1.56 × Isc)", f"{r.fuse_string} A",
                    f"≤ {lim:g} A ({'module / wire box' if inv.fuse_max else 'module'})", "ok" if ok else "fail",
                    f"1.56 × {m.isc:.2f} A = {1.56 * m.isc:.1f} A (NEC 690.9(B)); never above the module's max series fuse."))
        elif mode == "ybranch":
            r.inputs_used = math.ceil(s / 2)
            C(Check("inputs", "Inputs used (2 strings per Y)", f"{r.inputs_used}", f"≤ {inv.inputs}",
                    "ok" if r.inputs_used <= inv.inputs else "fail", "Each Y-connector joins two strings into one input."))
            r.fuse_input = next_fuse(1.56 * 2 * m.isc)
            if inv.fuse_max:
                C(Check("fuse_in", "Input fuse for a Y pair (≥ 1.56 × 2 × Isc)", f"{r.fuse_input} A",
                        f"≤ {inv.fuse_max:g} A wire box max", "ok" if r.fuse_input <= inv.fuse_max else "fail",
                        "If the pair needs a bigger fuse than the wire box accepts, Y-branching isn't allowed on this inverter."))
            else:
                C(Check("fuse_in", "Input fuse for a Y pair (≥ 1.56 × 2 × Isc)", f"{r.fuse_input} A",
                        "wire-box max not in source", "warn",
                        "Confirm the wire box accepts this fuse size before Y-branching."))
            if r.fuses_required:
                C(Check("yfuse", "In-line fuse in each Y leg", f"{r.fuse_string} A", f"≤ {m.fuse:g} A module",
                        "ok" if r.fuse_string <= m.fuse else "fail",
                        f"With {s} strings in parallel, a faulted string can be back-fed {backfeed:.1f} A - more than the "
                        f"{m.fuse:g} A module fuse rating - so each string needs its own fuse (fused Y / in-line fuse)."))
        else:  # combiner
            r.inputs_used = 1
            ok = r.fuse_string <= m.fuse
            C(Check("fuse", "Combiner string fuse (≥ 1.56 × Isc)", f"{r.fuse_string} A", f"≤ {m.fuse:g} A module",
                    "ok" if ok else "fail", "One fuse per string in the combiner (NEC 690.9)."))
            C(Check("feeder", "Combiner output (max circuit current)", f"{r.i_max:.1f} A", "size conductor ≥ 1.56 × Σ Isc",
                    "info", f"Feeder ampacity ≥ {1.25 * r.i_max:.1f} A before derating; lands on a fuse-bypass terminal "
                            "(one input per MPPT)."))
        # --- power
        if inv.pv_mppt_kw:
            C(Check("p_mppt", "PV power on this MPPT", f"{r.p_kw:.1f} kW", f"≤ {inv.pv_mppt_kw:g} kW",
                    "ok" if r.p_kw <= inv.pv_mppt_kw + 1e-9 else "fail", "Datasheet max PV per MPPT."))
        results.append(r)

    used = [r for r in results if r.n and r.strings]
    p_dc = sum(r.p_kw for r in results)
    summary = {
        "p_dc_kw": p_dc, "dc_ac": p_dc / inv.ac_kw if inv.ac_kw else 0.0,
        "modules": sum(r.n * r.strings for r in results), "strings": sum(r.strings for r in used),
        "t_cell_hot": t_hot, "voc_cold_mod": voc_c, "vmp_hot_mod": vmp_h, "vmp_cold_mod": vmp_c,
        "limits": string_limits(m, inv, site),
    }
    tot = []
    if inv.pv_total_kw:
        tot.append(Check("p_total", "Total PV (DC, STC)", f"{p_dc:.1f} kW", f"≤ {inv.pv_total_kw:g} kW",
                         "ok" if p_dc <= inv.pv_total_kw + 1e-9 else "fail", "Datasheet max PV power."))
    r_dcac = summary["dc_ac"]
    tot.append(Check("dcac", "DC/AC ratio", f"{r_dcac:.2f}", "typ. 1.15-1.35",
                     "ok" if 1.0 <= r_dcac <= 1.4 else ("info" if r_dcac < 1.0 else "warn"),
                     "Above ~1.3 expect midday clipping; below 1.0 the inverter is oversized."))
    if used and len({r.n for r in used}) > 1:
        tot.append(Check("mix", "String lengths differ between MPPTs", "yes", "allowed", "info",
                         "Fine - each MPPT tracks its own voltage. Strings on the SAME MPPT must match."))
    summary["checks"] = tot
    return results, summary


def _plan_for(m: Module, inv: Inverter, n: int, want_kw: float, mode: str):
    per_string = n * m.pmax / 1000.0
    c = 10 ** 6
    if mode == "fused":
        c = inv.inputs
    elif mode == "ybranch":
        c = inv.inputs * 2
    if inv.isc_max:
        c = min(c, int(inv.isc_max / (m.isc * (1.25 if inv.isc_rule == "x1.25" else 1.0)) + 1e-9))
    if inv.imp_max:
        c = min(c, max(1, int(inv.imp_max * 1.05 / m.imp + 1e-9)))   # allow ~5 % current clipping
    if inv.pv_mppt_kw:
        c = min(c, int(inv.pv_mppt_kw / per_string + 1e-9))
    c = max(0, c)
    want = max(1, round(want_kw / per_string))
    out, left = [], min(want, c * inv.mppts)
    for k in range(inv.mppts):
        share = min(math.ceil(left / (inv.mppts - k)) if left else 0, c)
        out.append((n if share else 0, share))
        left -= share
    return out


def auto_size(m: Module, inv: Inverter, site: Site, target_ratio: float = 1.25, mode: str = "fused"):
    """Search every legal string length and spread strings over the MPPTs to get closest to
    target_ratio × AC kW without failing a check. Ties go to longer strings (fewer strings, less current)."""
    lim = string_limits(m, inv, site)
    if lim["n_max"] <= 0:
        return [(0, 0)] * inv.mppts
    want_kw = inv.ac_kw * target_ratio
    if inv.pv_total_kw:
        want_kw = min(want_kw, inv.pv_total_kw)
    best, best_score = None, None
    for n in range(lim["n_max"], max(lim["n_min_full"], 1) - 1, -1):
        plan = _plan_for(m, inv, n, want_kw, mode)
        res, summ = evaluate(m, inv, site, plan, mode)
        fails = sum(c.status == "fail" for r in res for c in r.checks) + sum(c.status == "fail" for c in summ["checks"])
        warns = sum(c.status == "warn" for r in res for c in r.checks)
        score = (fails, round(abs(summ["p_dc_kw"] - want_kw) / max(want_kw, 1e-9), 2), warns, -n)
        if best_score is None or score < best_score:
            best, best_score = plan, score
    return best or [(0, 0)] * inv.mppts


# ====================================================================================== field performance check
# Expected operating point of the array at the measured conditions, and a comparison with field readings.
#   T_cell = T_amb + (NOCT - 20)·G/800                (or measured back-of-module temp + 3 °C·G/1000)
#   Isc, Imp scale with G/1000 · (1 + αIsc·(T_cell - 25)) · (1 - soiling)
#   Voc, Vmp scale with (1 + β·(T_cell - 25)) · (1 + 0.03·ln(G/1000))   (low-light voltage drop, ~2 % per halving)
#   Operating V at the inverter = string Vmp · (1 - DC wiring loss); operating I = Σ string Imp · (1 - mismatch)
#   · (1 - other) · (1 - degradation/yr · years); MPPT current is clipped at the inverter's max operating current.
#   AC = min(Σ P_dc · inverter efficiency, AC rating).
PERF_COND = {"g": 1000.0, "t_amb": 25.0, "t_mod": None, "soil": 2.0, "mism": 2.0, "wire": 1.5, "other": 0.0,
             "years": 0.0, "degr": 0.5, "eta": 98.0}


def _k_light(g: float) -> float:
    return 1.0 + 0.03 * math.log(g / 1000.0) if g > 0 else 0.0


def perf_t_cell(m: Module, cond: dict) -> float:
    if cond.get("t_mod") is not None:
        return cond["t_mod"] + 3.0 * cond["g"] / 1000.0
    return cond["t_amb"] + (m.noct - 20.0) * cond["g"] / 800.0


def perf_expected(m: Module, inv: Inverter, mppts, cond: dict) -> dict:
    g = max(0.0, cond["g"])
    tc = perf_t_cell(m, cond)
    dt = tc - 25.0
    kv = _k_light(g)
    kt_i = 1.0 + m.a_isc / 100.0 * dt
    soil = 1.0 - cond["soil"] / 100.0
    voc_m = m.voc * (1.0 + m.b_voc / 100.0 * dt) * kv
    vmp_m = m.vmp * (1.0 + m.b_vmp / 100.0 * dt) * kv
    isc_m = m.isc * g / 1000.0 * kt_i * soil
    imp_m = m.imp * g / 1000.0 * kt_i * soil
    k_i = (1.0 - cond["mism"] / 100.0) * (1.0 - cond["other"] / 100.0) * max(0.0, 1.0 - cond["degr"] / 100.0 * cond["years"])
    k_v = 1.0 - cond["wire"] / 100.0
    rows = []
    for i, (n, s) in enumerate(mppts):
        imp = s * imp_m * k_i if n and s else 0.0
        clipped = bool(inv.imp_max) and imp > inv.imp_max
        if clipped:
            imp = inv.imp_max
        vmp = n * vmp_m * k_v if n and s else 0.0
        rows.append({"idx": i + 1, "n": n, "strings": s, "voc": n * voc_m if s else 0.0, "vmp": vmp, "isc_str": isc_m if n and s else 0.0,
                     "imp": imp, "p_kw": vmp * imp / 1000.0, "clipped": clipped})
    p_dc = math.fsum(r["p_kw"] for r in rows)
    p_ac_raw = p_dc * cond["eta"] / 100.0
    p_ac = min(p_ac_raw, inv.ac_kw)
    p_stc = math.fsum(n * s * m.pmax for n, s in mppts) / 1000.0
    return {"g": g, "t_cell": tc, "kv": kv, "voc_m": voc_m, "vmp_m": vmp_m, "isc_m": isc_m, "imp_m": imp_m,
            "mppt": rows, "p_dc_kw": p_dc, "p_ac_kw": p_ac, "ac_clipped": p_ac_raw > inv.ac_kw + 1e-9, "p_stc_kw": p_stc,
            "pr": p_ac / (p_stc * g / 1000.0) if p_stc and g else 0.0}


def _ratio_status(r: float, ok: float, warn: float) -> str:
    d = abs(r - 1.0)
    return "ok" if d <= ok else "warn" if d <= warn else "fail"


def perf_compare(m: Module, inv: Inverter, mppts, cond: dict, meas: dict) -> dict:
    """meas = {"mppt": [{"v", "i", "voc", "isc"} per MPPT, values or None], "ac": kW or None}."""
    e = perf_expected(m, inv, mppts, cond)
    out_rows, findings = [], []
    p_meas_total, all_p = 0.0, True
    if e["g"] < 200:
        findings.append(("warn", f"Irradiance {e['g']:.0f} W/m² is low - readings below about 200 W/m² (and on cloudy, changing "
                                  "skies) don't compare well. Test near solar noon in steady sun."))
    if e["ac_clipped"]:
        findings.append(("info", "At these conditions the array can make more than the inverter's AC rating, so the inverter moves off the "
                                 "maximum power point (higher voltage, lower current). Low DC current then isn't a fault - compare when the "
                                 "inverter is below full output."))
    for k, r in enumerate(e["mppt"]):
        x = (meas.get("mppt") or [])[k] if k < len(meas.get("mppt") or []) else {}
        x = x or {}
        checks = []

        def add(key, label, mv, ev, unit, st, why):
            checks.append({"key": key, "label": label, "meas": f"{mv:,.1f} {unit}", "exp": f"{ev:,.1f} {unit}",
                           "ratio": mv / ev if ev else 0.0, "status": st, "why": why})

        n, s = r["n"], r["strings"]
        if not (n and s):
            out_rows.append({"idx": r["idx"], "checks": []})
            continue
        v, i, voc, isc = x.get("v"), x.get("i"), x.get("voc"), x.get("isc")
        if v is not None and r["vmp"]:
            rv = v / r["vmp"]
            st = _ratio_status(rv, 0.05, 0.10)
            dm = (r["vmp"] - v) / (e["vmp_m"] or 1)
            why = ("Within 5 % of the expected MPP voltage." if st == "ok" else
                   f"About {dm:.1f} module(s) of voltage missing - look for bypassed / shorted modules, a string with fewer modules, or hot cells." if rv < 1
                   else "Higher than expected - the MPPT may be off its peak (current-limited / clipping) or cells are cooler than entered.")
            add("v", "Operating voltage", v, r["vmp"], "V", st, why)
        if i is not None and r["imp"]:
            ri = i / r["imp"]
            st = "ok" if ri >= 0.95 else "warn" if ri >= 0.85 else "fail"
            lost = round((1.0 - ri) * s)
            if st == "ok":
                why = "Within 5 % of the expected current."
            elif r["clipped"] and ri < 1:
                why = "Expected current is at the inverter's MPPT limit; check that limit before blaming the array."
            elif lost >= 1 and ri < 1:
                why = (f"Matches about {lost} of {s} string(s) not contributing - check string fuses, connectors and Y-branches, "
                       "then soiling or shading.")
            else:
                why = "Low across the board - soiling, partial shading, an irradiance sensor not in the array plane, or degradation."
            add("i", "Operating current", i, r["imp"], "A", st, why)
        if v is not None and i is not None and r["p_kw"]:
            pk = v * i / 1000.0
            p_meas_total += pk
            rp = pk / r["p_kw"]
            st = "ok" if rp >= 0.95 else "warn" if rp >= 0.85 else "fail"
            add("p", "DC power", pk, r["p_kw"], "kW", st,
                f"{rp * 100:.0f} % of expected." + ("" if st == "ok" else " Follow the voltage and current lines above to see which side is short."))
        else:
            all_p = False
        if voc is not None and r["voc"]:
            rv = voc / r["voc"]
            st = _ratio_status(rv, 0.03, 0.06)
            dm = (r["voc"] - voc) / (e["voc_m"] or 1)
            why = ("Within 3 % of the expected string Voc." if st == "ok" else
                   f"About {dm:.1f} module(s) short - a whole module ≈ 1.0, one bypass diode ≈ 0.3. Check the module count and look "
                   "for a shorted bypass diode or damaged module." if rv < 1 else
                   "Above expected - check the module count on this string and that the temperature entered is right (cold cells raise Voc).")
            add("voc", "String Voc (open circuit)", voc, r["voc"], "V", st, why)
        if isc is not None and r["isc_str"]:
            rs = isc / r["isc_str"]
            st = "ok" if rs >= 0.95 else "warn" if rs >= 0.90 else "fail"
            why = ("Within 5 % of the expected string Isc." if st == "ok" else
                   "Low short-circuit current: soiling, shading, a module with failed cells, or an irradiance reading not in the array plane.")
            add("isc", "String Isc (short circuit)", isc, r["isc_str"], "A", st, why)
        out_rows.append({"idx": r["idx"], "checks": checks})
    total = []
    if all_p and p_meas_total and e["p_dc_kw"]:
        rp = p_meas_total / e["p_dc_kw"]
        total.append({"key": "pdc", "label": "Total DC power", "meas": f"{p_meas_total:,.1f} kW", "exp": f"{e['p_dc_kw']:,.1f} kW",
                      "ratio": rp, "status": "ok" if rp >= 0.95 else "warn" if rp >= 0.85 else "fail", "why": f"{rp * 100:.0f} % of expected."})
    ac = meas.get("ac")
    if ac is not None and e["p_ac_kw"]:
        ra = ac / e["p_ac_kw"]
        st = "ok" if ra >= 0.95 else "warn" if ra >= 0.85 else "fail"
        why = f"{ra * 100:.0f} % of expected AC."
        if all_p and p_meas_total:
            eff = ac / p_meas_total
            why += f" Measured conversion AC/DC = {eff * 100:.1f} %" + (" - low: check for derating (temperature), curtailment or a power limit."
                                                                         if eff < 0.94 else ".")
        if e["ac_clipped"]:
            why += " Expected output is at the AC rating (clipping)."
        total.append({"key": "ac", "label": "AC output", "meas": f"{ac:,.1f} kW", "exp": f"{e['p_ac_kw']:,.1f} kW", "ratio": ra, "status": st,
                      "why": why})
        if e["p_stc_kw"] and e["g"]:
            pr = ac / (e["p_stc_kw"] * e["g"] / 1000.0)
            total.append({"key": "pr", "label": "Performance ratio (AC ÷ STC power × G/1000)", "meas": f"{pr * 100:.0f} %",
                          "exp": f"{e['pr'] * 100:.0f} %", "ratio": pr / e["pr"] if e["pr"] else 0.0,
                          "status": "ok" if pr >= e["pr"] * 0.95 else "warn" if pr >= e["pr"] * 0.85 else "fail",
                          "why": "Typical healthy systems run 75-90 % at the inverter output in strong sun; hot cells pull it down."})
    bad = [(r["idx"], c) for r in out_rows for c in r["checks"] if c["status"] == "fail"]
    for idx, c in bad:
        findings.append(("fail", f"MPPT {idx}: {c['label'].lower()} {c['ratio'] * 100:.0f} % of expected. {c['why']}"))
    return {"exp": e, "rows": out_rows, "total": total, "findings": [{"status": s_, "text": t_} for s_, t_ in findings]}
