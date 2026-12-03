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

  // ---------------------------------------------------------------- field performance check (port of perf_* in pvcalc.py)
  const PERF_COND = { g: 1000, t_amb: 25, t_mod: null, soil: 2, mism: 2, wire: 1.5, other: 0, years: 0, degr: 0.5, eta: 98 };
  const cf = (x, d) => { const s = fx(x, d); const neg = s.startsWith("-"); const t = neg ? s.slice(1) : s; const [a, b] = t.split(".");
    return (neg ? "-" : "") + a.replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (b !== undefined ? "." + b : ""); };
  const kLight = (g) => (g > 0 ? 1 + 0.03 * Math.log(g / 1000) : 0);
  const perfTCell = (m, c) => (c.t_mod !== null && c.t_mod !== undefined ? c.t_mod + 3 * c.g / 1000 : c.t_amb + (m.noct - 20) * c.g / 800);
  function perfExpected(m, inv, mppts, c) {
    const g = Math.max(0, c.g), tc = perfTCell(m, c), dt = tc - 25, kv = kLight(g), ktI = 1 + m.a_isc / 100 * dt, soil = 1 - c.soil / 100;
    const vocM = m.voc * (1 + m.b_voc / 100 * dt) * kv, vmpM = m.vmp * (1 + bVmp(m) / 100 * dt) * kv;
    const iscM = m.isc * g / 1000 * ktI * soil, impM = m.imp * g / 1000 * ktI * soil;
    const kI = (1 - c.mism / 100) * (1 - c.other / 100) * Math.max(0, 1 - c.degr / 100 * c.years), kV = 1 - c.wire / 100;
    const rows = mppts.map(([n, s], i) => {
      let imp = n && s ? s * impM * kI : 0;
      const clipped = !!inv.imp_max && imp > inv.imp_max;
      if (clipped) imp = inv.imp_max;
      const vmp = n && s ? n * vmpM * kV : 0;
      return { idx: i + 1, n, strings: s, voc: s ? n * vocM : 0, vmp, isc_str: n && s ? iscM : 0, imp, p_kw: vmp * imp / 1000, clipped };
    });
    const pDc = fsum(rows.map((r) => r.p_kw)), raw = pDc * c.eta / 100, pAc = Math.min(raw, inv.ac_kw);
    const pStc = fsum(mppts.map(([n, s]) => n * s * m.pmax)) / 1000;
    return { g, t_cell: tc, kv, voc_m: vocM, vmp_m: vmpM, isc_m: iscM, imp_m: impM, mppt: rows, p_dc_kw: pDc, p_ac_kw: pAc,
      ac_clipped: raw > inv.ac_kw + 1e-9, p_stc_kw: pStc, pr: pStc && g ? pAc / (pStc * g / 1000) : 0 };
  }
  const ratioStatus = (r, ok, warn) => { const d = Math.abs(r - 1); return d <= ok ? "ok" : d <= warn ? "warn" : "fail"; };
  const nn = (x) => x !== null && x !== undefined;
  function perfCompare(m, inv, mppts, c, meas) {
    const e = perfExpected(m, inv, mppts, c), outRows = [], findings = [];
    let pMeas = 0, allP = true;
    if (e.g < 200) findings.push(["warn", `Irradiance ${fx(e.g, 0)} W/m² is low - readings below about 200 W/m² (and on cloudy, changing skies) don't compare well. Test near solar noon in steady sun.`]);
    if (e.ac_clipped) findings.push(["info", "At these conditions the array can make more than the inverter's AC rating, so the inverter moves off the maximum power point (higher voltage, lower current). Low DC current then isn't a fault - compare when the inverter is below full output."]);
    const mm = meas.mppt || [];
    e.mppt.forEach((r, k) => {
      const x = (k < mm.length ? mm[k] : {}) || {};
      const checks = [];
      const add = (key, label, mv, ev, unit, st, why) => checks.push({ key, label, meas: `${cf(mv, 1)} ${unit}`, exp: `${cf(ev, 1)} ${unit}`, ratio: ev ? mv / ev : 0, status: st, why });
      const n = r.n, s = r.strings;
      if (!(n && s)) { outRows.push({ idx: r.idx, checks: [] }); return; }
      const v = x.v, i = x.i, voc = x.voc, isc = x.isc;
      if (nn(v) && r.vmp) {
        const rv = v / r.vmp, st = ratioStatus(rv, 0.05, 0.10), dm = (r.vmp - v) / (e.vmp_m || 1);
        const why = st === "ok" ? "Within 5 % of the expected MPP voltage." : rv < 1
          ? `About ${fx(dm, 1)} module(s) of voltage missing - look for bypassed / shorted modules, a string with fewer modules, or hot cells.`
          : "Higher than expected - the MPPT may be off its peak (current-limited / clipping) or cells are cooler than entered.";
        add("v", "Operating voltage", v, r.vmp, "V", st, why);
      }
      if (nn(i) && r.imp) {
        const ri = i / r.imp, st = ri >= 0.95 ? "ok" : ri >= 0.85 ? "warn" : "fail", lost = pyRound((1 - ri) * s);
        let why;
        if (st === "ok") why = "Within 5 % of the expected current.";
        else if (r.clipped && ri < 1) why = "Expected current is at the inverter's MPPT limit; check that limit before blaming the array.";
        else if (lost >= 1 && ri < 1) why = `Matches about ${lost} of ${s} string(s) not contributing - check string fuses, connectors and Y-branches, then soiling or shading.`;
        else why = "Low across the board - soiling, partial shading, an irradiance sensor not in the array plane, or degradation.";
        add("i", "Operating current", i, r.imp, "A", st, why);
      }
      if (nn(v) && nn(i) && r.p_kw) {
        const pk = v * i / 1000; pMeas += pk;
        const rp = pk / r.p_kw, st = rp >= 0.95 ? "ok" : rp >= 0.85 ? "warn" : "fail";
        add("p", "DC power", pk, r.p_kw, "kW", st, `${fx(rp * 100, 0)} % of expected.` + (st === "ok" ? "" : " Follow the voltage and current lines above to see which side is short."));
      } else allP = false;
      if (nn(voc) && r.voc) {
        const rv = voc / r.voc, st = ratioStatus(rv, 0.03, 0.06), dm = (r.voc - voc) / (e.voc_m || 1);
        const why = st === "ok" ? "Within 3 % of the expected string Voc." : rv < 1
          ? `About ${fx(dm, 1)} module(s) short - a whole module ≈ 1.0, one bypass diode ≈ 0.3. Check the module count and look for a shorted bypass diode or damaged module.`
          : "Above expected - check the module count on this string and that the temperature entered is right (cold cells raise Voc).";
        add("voc", "String Voc (open circuit)", voc, r.voc, "V", st, why);
      }
      if (nn(isc) && r.isc_str) {
        const rs = isc / r.isc_str, st = rs >= 0.95 ? "ok" : rs >= 0.90 ? "warn" : "fail";
        add("isc", "String Isc (short circuit)", isc, r.isc_str, "A", st, st === "ok" ? "Within 5 % of the expected string Isc."
          : "Low short-circuit current: soiling, shading, a module with failed cells, or an irradiance reading not in the array plane.");
      }
      outRows.push({ idx: r.idx, checks });
    });
    const total = [];
    if (allP && pMeas && e.p_dc_kw) {
      const rp = pMeas / e.p_dc_kw;
      total.push({ key: "pdc", label: "Total DC power", meas: `${cf(pMeas, 1)} kW`, exp: `${cf(e.p_dc_kw, 1)} kW`, ratio: rp,
        status: rp >= 0.95 ? "ok" : rp >= 0.85 ? "warn" : "fail", why: `${fx(rp * 100, 0)} % of expected.` });
    }
    const ac = meas.ac;
    if (nn(ac) && e.p_ac_kw) {
      const ra = ac / e.p_ac_kw, st = ra >= 0.95 ? "ok" : ra >= 0.85 ? "warn" : "fail";
      let why = `${fx(ra * 100, 0)} % of expected AC.`;
      if (allP && pMeas) { const eff = ac / pMeas; why += ` Measured conversion AC/DC = ${fx(eff * 100, 1)} %` + (eff < 0.94 ? " - low: check for derating (temperature), curtailment or a power limit." : "."); }
      if (e.ac_clipped) why += " Expected output is at the AC rating (clipping).";
      total.push({ key: "ac", label: "AC output", meas: `${cf(ac, 1)} kW`, exp: `${cf(e.p_ac_kw, 1)} kW`, ratio: ra, status: st, why });
      if (e.p_stc_kw && e.g) {
        const pr = ac / (e.p_stc_kw * e.g / 1000);
        total.push({ key: "pr", label: "Performance ratio (AC ÷ STC power × G/1000)", meas: `${fx(pr * 100, 0)} %`, exp: `${fx(e.pr * 100, 0)} %`,
          ratio: e.pr ? pr / e.pr : 0, status: pr >= e.pr * 0.95 ? "ok" : pr >= e.pr * 0.85 ? "warn" : "fail",
          why: "Typical healthy systems run 75-90 % at the inverter output in strong sun; hot cells pull it down." });
      }
    }
    for (const r of outRows) for (const c2 of r.checks) if (c2.status === "fail") findings.push(["fail", `MPPT ${r.idx}: ${c2.label.toLowerCase()} ${fx(c2.ratio * 100, 0)} % of expected. ${c2.why}`]);
    return { exp: e, rows: outRows, total, findings: findings.map(([status, text]) => ({ status, text })) };
  }
  return { FUSE_SIZES, nextFuse, vocAt, vmpAt, bVmp, tCellHot, tCellColdSun, stringLimits, evaluate, autoSize, fx, c0, g,
    PERF_COND, perfTCell, perfExpected, perfCompare, cf };
})();
