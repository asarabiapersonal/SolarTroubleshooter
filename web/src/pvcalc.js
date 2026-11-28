/* PV string sizing math - line-for-line port of src/cps/pvcalc.py (cross-checked against it by tools/check_pvcalc_js.py).
  Voc(T) = Voc_stc·(1 + βVoc·(T−25))            NEC 690.7(A)(1) temperature-coefficient method
  Vmp(T) = Vmp_stc·(1 + βVmp·(T−25))            βVmp ≈ γPmax − αIsc
  T_cell,hot = T_amb,high + (NOCT−20)·1000/800 + roof allowance
  Max circuit current = 1.25·Isc·strings       NEC 690.8(A)(1)
  String OCPD ≥ 1.56·Isc, ≤ module max series fuse; fuses required when (strings−1)·1.25·Isc > module fuse   NEC 690.9 */
const PV = (() => {
  const FUSE_SIZES = [5, 6, 8, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50, 60];
  const ORDER = { fail: 3, warn: 2, ok: 1, info: 0 };
  // Python-compatible number formatting: f"{x:.Nf}" rounds exact binary ties to even (174.25 -> "174.2"); JS toFixed
  // rounds them up. toFixed(N+60) gives the exact decimal expansion of the double, so ties can be detected exactly.
  function fx(x, d) {
    const exact = Math.abs(x).toFixed(Math.min(100, d + 60));
    const dot = exact.indexOf(".");
    if (/^50*$/.test(exact.slice(dot + 1 + d))) {
      const head = exact.slice(0, dot + 1 + d), digits = head.replace(".", "");
      const step = Math.pow(10, -d), t = Number(head);
      const v = (+digits[digits.length - 1]) % 2 === 0 ? t : t + step;
      return (x < 0 ? "-" : "") + v.toFixed(d);
    }
    return x.toFixed(d);
  }
  const c0 = (x) => { const s = fx(x, 0); const neg = s.startsWith("-"); const t = neg ? s.slice(1) : s; return (neg ? "-" : "") + t.replace(/\B(?=(\d{3})+(?!\d))/g, ","); };
  const g = (x) => (x === null || x === undefined ? "-" : String(Number(Number(x).toPrecision(6))));
  const pyRound = (x) => Number(fx(x, 0));      // Python round(x): half to even
  const round2 = (x) => Number(fx(x, 2));       // Python round(x, 2)
  function fsum(xs) {                           // CPython >= 3.12 sum(): Neumaier-compensated
    let s = 0, c = 0;
    for (const x of xs) { const t = s + x; c += Math.abs(s) >= Math.abs(x) ? (s - t) + x : (x - t) + s; s = t; }
    return c && isFinite(c) ? s + c : s;
  }

  const bVmp = (m) => m.g_pmax - m.a_isc;
  const tCellHot = (site, m) => site.t_high + (m.noct - 20) * 1000 / 800 + site.roof_extra;
  const tCellColdSun = (site, m) => site.t_min + (m.noct - 20) * 1000 / 800;
  const vocAt = (m, t) => m.voc * (1 + m.b_voc / 100 * (t - 25));
  const vmpAt = (m, t) => m.vmp * (1 + bVmp(m) / 100 * (t - 25));
  function nextFuse(a) { for (const f of FUSE_SIZES) if (f >= a - 1e-9) return f; return Math.ceil(a / 5) * 5; }
  // Python: max(statuses, key=order, default="ok") -> highest-ranked status; "ok" when there are no checks
  const statusOf = (r) => (r.checks.length ? r.checks.map((c) => c.status).reduce((a, b) => (ORDER[b] > ORDER[a] ? b : a)) : "ok");

  function stringLimits(m, inv, site) {
    const vLim = Math.min(inv.vdc_max, m.v_sys);
    const nMaxVoc = Math.floor(vLim / vocAt(m, site.t_min) + 1e-9);
    const nMaxOp = Math.floor(inv.v_op[1] / vmpAt(m, tCellColdSun(site, m)) + 1e-9);
    const nMinFull = Math.ceil(inv.v_full[0] / vmpAt(m, tCellHot(site, m)) - 1e-9);
    const nMinOp = Math.ceil(inv.v_op[0] / vmpAt(m, tCellHot(site, m)) - 1e-9);
    return { n_max: Math.max(0, Math.min(nMaxVoc, nMaxOp)), n_max_voc: nMaxVoc, n_min_full: nMinFull, n_min_op: nMinOp };
  }

  function evaluate(m, inv, site, mppts, mode) {
    mode = mode || "fused";
    const tHot = tCellHot(site, m), tCold = tCellColdSun(site, m);
    const vocC = vocAt(m, site.t_min), vmpH = vmpAt(m, tHot), vmpC = vmpAt(m, tCold);
    const results = [];
    mppts.forEach(([n, s], i) => {
      const r = { idx: i + 1, n, strings: s, voc_cold: n * vocC, vmp_stc: n * m.vmp, vmp_hot: n * vmpH, vmp_cold: n * vmpC,
        imp: s * m.imp, isc: s * m.isc, i_max: 1.25 * s * m.isc, p_kw: n * s * m.pmax / 1000, inputs_used: 0,
        fuse_string: null, fuse_input: null, fuses_required: false, checks: [] };
      const C = (key, label, value, limit, st, why) => r.checks.push({ key, label, value, limit, status: st, why: why || "" });
      if (n === 0 || s === 0) { C("empty", "MPPT unused", "-", "-", "info", "No strings on this MPPT."); r.status = statusOf(r); results.push(r); return; }
      const vLim = Math.min(inv.vdc_max, m.v_sys);
      C("voc", "String Voc at record low", `${c0(r.voc_cold)} V`, `≤ ${c0(vLim)} V`, r.voc_cold <= vLim ? "ok" : "fail",
        `${n} × ${fx(vocC, 2)} V at ${fx(site.t_min, 0)} °C. Over the limit can destroy the inverter (NEC 690.7).`);
      const st = r.vmp_hot < inv.v_op[0] ? "fail" : r.vmp_hot < inv.v_full[0] ? "warn" : "ok";
      C("vmp_hot", "String Vmp on a hot day", `${c0(r.vmp_hot)} V`, `≥ ${c0(inv.v_full[0])} V full power`, st,
        `Cell ≈ ${fx(tHot, 0)} °C. Below the full-power window the inverter derates; below ${fx(inv.v_op[0], 0)} V it stops tracking.`);
      C("vmp_cold", "String Vmp on a cold, sunny day", `${c0(r.vmp_cold)} V`, `≤ ${c0(inv.v_full[1])} V full power`,
        r.vmp_cold <= inv.v_full[1] ? "ok" : r.vmp_cold <= inv.v_op[1] ? "warn" : "fail",
        `Cell ≈ ${fx(tCold, 0)} °C. Above the full-power window the MPPT still works but output may be limited.`);
      if (inv.imp_max) C("imp", "MPPT operating current", `${fx(r.imp, 1)} A`, `≤ ${g(inv.imp_max)} A`, r.imp <= inv.imp_max ? "ok" : "warn",
        "Above the limit the inverter current-limits (clips) this MPPT - no damage, lost energy.");
      if (inv.isc_max) {
        const x = inv.isc_rule === "x1.25", cmp = r.isc * (x ? 1.25 : 1);
        C("isc", `MPPT short-circuit current (${x ? "1.25 × Σ Isc" : "Σ Isc"})`, `${fx(cmp, 1)} A`, `≤ ${g(inv.isc_max)} A`, cmp <= inv.isc_max ? "ok" : "fail", "Hard limit from the inverter datasheet.");
      }
      const backfeed = (s - 1) * 1.25 * m.isc;
      r.fuses_required = backfeed > m.fuse;
      r.fuse_string = nextFuse(1.56 * m.isc);
      if (mode === "fused") {
        r.inputs_used = s;
        C("inputs", "Fused inputs used", `${s}`, `≤ ${inv.inputs}`, s <= inv.inputs ? "ok" : "fail", "One string per fuse holder in the wire box.");
        const lim = inv.fuse_max ? Math.min(m.fuse, inv.fuse_max) : m.fuse;
        C("fuse", "String fuse (≥ 1.56 × Isc)", `${r.fuse_string} A`, `≤ ${g(lim)} A (${inv.fuse_max ? "module / wire box" : "module"})`, r.fuse_string <= lim ? "ok" : "fail",
          `1.56 × ${fx(m.isc, 2)} A = ${fx(1.56 * m.isc, 1)} A (NEC 690.9(B)); never above the module's max series fuse.`);
      } else if (mode === "ybranch") {
        r.inputs_used = Math.ceil(s / 2);
        C("inputs", "Inputs used (2 strings per Y)", `${r.inputs_used}`, `≤ ${inv.inputs}`, r.inputs_used <= inv.inputs ? "ok" : "fail", "Each Y-connector joins two strings into one input.");
        r.fuse_input = nextFuse(1.56 * 2 * m.isc);
        if (inv.fuse_max) C("fuse_in", "Input fuse for a Y pair (≥ 1.56 × 2 × Isc)", `${r.fuse_input} A`, `≤ ${g(inv.fuse_max)} A wire box max`, r.fuse_input <= inv.fuse_max ? "ok" : "fail",
          "If the pair needs a bigger fuse than the wire box accepts, Y-branching isn't allowed on this inverter.");
        else C("fuse_in", "Input fuse for a Y pair (≥ 1.56 × 2 × Isc)", `${r.fuse_input} A`, "wire-box max not in source", "warn", "Confirm the wire box accepts this fuse size before Y-branching.");
        if (r.fuses_required) C("yfuse", "In-line fuse in each Y leg", `${r.fuse_string} A`, `≤ ${g(m.fuse)} A module`, r.fuse_string <= m.fuse ? "ok" : "fail",
          `With ${s} strings in parallel, a faulted string can be back-fed ${fx(backfeed, 1)} A - more than the ${g(m.fuse)} A module fuse rating - so each string needs its own fuse (fused Y / in-line fuse).`);
      } else {
        r.inputs_used = 1;
        C("fuse", "Combiner string fuse (≥ 1.56 × Isc)", `${r.fuse_string} A`, `≤ ${g(m.fuse)} A module`, r.fuse_string <= m.fuse ? "ok" : "fail", "One fuse per string in the combiner (NEC 690.9).");
        C("feeder", "Combiner output (max circuit current)", `${fx(r.i_max, 1)} A`, "size conductor ≥ 1.56 × Σ Isc", "info",
          `Feeder ampacity ≥ ${fx(1.25 * r.i_max, 1)} A before derating; lands on a fuse-bypass terminal (one input per MPPT).`);
      }
      if (inv.pv_mppt_kw) C("p_mppt", "PV power on this MPPT", `${fx(r.p_kw, 1)} kW`, `≤ ${g(inv.pv_mppt_kw)} kW`, r.p_kw <= inv.pv_mppt_kw + 1e-9 ? "ok" : "fail", "Datasheet max PV per MPPT.");
      r.status = statusOf(r);
      results.push(r);
    });
    const used = results.filter((r) => r.n && r.strings);
    const pDc = fsum(results.map((r) => r.p_kw));
    const summ = { p_dc_kw: pDc, dc_ac: inv.ac_kw ? pDc / inv.ac_kw : 0, modules: results.reduce((a, r) => a + r.n * r.strings, 0),
      strings: used.reduce((a, r) => a + r.strings, 0), t_cell_hot: tHot, voc_cold_mod: vocC, vmp_hot_mod: vmpH, vmp_cold_mod: vmpC,
      limits: stringLimits(m, inv, site), checks: [] };
    const T = (key, label, value, limit, st, why) => summ.checks.push({ key, label, value, limit, status: st, why });
    if (inv.pv_total_kw) T("p_total", "Total PV (DC, STC)", `${fx(pDc, 1)} kW`, `≤ ${g(inv.pv_total_kw)} kW`, pDc <= inv.pv_total_kw + 1e-9 ? "ok" : "fail", "Datasheet max PV power.");
    const rr = summ.dc_ac;
    T("dcac", "DC/AC ratio", fx(rr, 2), "typ. 1.15-1.35", rr >= 1.0 && rr <= 1.4 ? "ok" : rr < 1.0 ? "info" : "warn", "Above ~1.3 expect midday clipping; below 1.0 the inverter is oversized.");
    if (used.length && new Set(used.map((r) => r.n)).size > 1) T("mix", "String lengths differ between MPPTs", "yes", "allowed", "info", "Fine - each MPPT tracks its own voltage. Strings on the SAME MPPT must match.");
    return [results, summ];
  }

  function planFor(m, inv, n, wantKw, mode) {
    const perString = n * m.pmax / 1000;
    let c = 1e6;
    if (mode === "fused") c = inv.inputs; else if (mode === "ybranch") c = inv.inputs * 2;
    if (inv.isc_max) c = Math.min(c, Math.trunc(inv.isc_max / (m.isc * (inv.isc_rule === "x1.25" ? 1.25 : 1)) + 1e-9));
    if (inv.imp_max) c = Math.min(c, Math.max(1, Math.trunc(inv.imp_max * 1.05 / m.imp + 1e-9)));
    if (inv.pv_mppt_kw) c = Math.min(c, Math.trunc(inv.pv_mppt_kw / perString + 1e-9));
    c = Math.max(0, c);
    const want = Math.max(1, pyRound(wantKw / perString));
    const out = [];
    let left = Math.min(want, c * inv.mppts);
    for (let k = 0; k < inv.mppts; k++) {
      const share = Math.min(left ? Math.ceil(left / (inv.mppts - k)) : 0, c);
      out.push([share ? n : 0, share]);
      left -= share;
    }
    return out;
  }
  const lt = (a, b) => { for (let i = 0; i < a.length; i++) { if (a[i] < b[i]) return true; if (a[i] > b[i]) return false; } return false; };
  function autoSize(m, inv, site, ratio, mode) {
    ratio = ratio === undefined ? 1.25 : ratio; mode = mode || "fused";
    const lim = stringLimits(m, inv, site);
    const empty = Array.from({ length: inv.mppts }, () => [0, 0]);
    if (lim.n_max <= 0) return empty;
    let want = inv.ac_kw * ratio;
    if (inv.pv_total_kw) want = Math.min(want, inv.pv_total_kw);
    let best = null, bestScore = null;
    for (let n = lim.n_max; n >= Math.max(lim.n_min_full, 1); n--) {
      const plan = planFor(m, inv, n, want, mode);
      const [res, summ] = evaluate(m, inv, site, plan, mode);
      const fails = res.reduce((a, r) => a + r.checks.filter((c) => c.status === "fail").length, 0) + summ.checks.filter((c) => c.status === "fail").length;
      const warns = res.reduce((a, r) => a + r.checks.filter((c) => c.status === "warn").length, 0);
      const score = [fails, round2(Math.abs(summ.p_dc_kw - want) / Math.max(want, 1e-9)), warns, -n];
      if (bestScore === null || lt(score, bestScore)) { best = plan; bestScore = score; }
    }
    return best || empty;
  }
  return { FUSE_SIZES, nextFuse, vocAt, vmpAt, bVmp, tCellHot, tCellColdSun, stringLimits, evaluate, autoSize, fx, c0, g };
})();
