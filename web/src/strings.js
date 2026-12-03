/* Strings tab (mirror strings_view.py): size PV strings for a 2-/3-MPPT string inverter and draw the wiring as SVG. */

const STATUS = { ok: "#16A34A", warn: "#D97706", fail: "#DC2626", info: "#64748B" };
const STATUS_ICON = { ok: "check_circle", warn: "warning_amber", fail: "cancel", info: "info" };
const CONN_SHORT = { fused: "Fused / string", ybranch: "Y-branch", combiner: "Combiner" };
const EDIT_FIELDS = [["pmax", "Pmax (W)"], ["voc", "Voc (V)"], ["vmp", "Vmp (V)"], ["isc", "Isc (A)"], ["imp", "Imp (A)"],
  ["b_voc", "βVoc (%/°C)"], ["g_pmax", "γPmax (%/°C)"], ["a_isc", "αIsc (%/°C)"], ["noct", "NOCT (°C)"], ["v_sys", "Max system V"], ["fuse", "Max series fuse (A)"]];
const INVS = PRESETS.inverters, MODS = PRESETS.modules, CONNS = PRESETS.connections;

function svState() {
  if (!S.sv) S.sv = { inv: INVS.findIndex((x) => x.ac_kw === 60), mod: MODS.findIndex((x) => x.pmax === 550), mode: "fused",
    t_min: -20, t_high: 35, roof: false, ratio: 1.25, plan: null, edit: {}, zoom: null, view: "size",
    pc: Object.assign({}, PV.PERF_COND), pm: { mppt: [], ac: null } };
  return S.sv;
}
function stringsQuery(q) { // deep links / tests: ?tab=strings&inv=6&mod=1&conn=ybranch
  const st = svState();
  if (/^\d+$/.test(q.inv || "") && +q.inv < INVS.length) { st.inv = +q.inv; st.plan = null; }
  if (/^\d+$/.test(q.mod || "") && +q.mod < MODS.length) { st.mod = +q.mod; st.plan = null; st.edit = {}; }
  if (q.conn in CONN_SHORT) { st.mode = q.conn; st.plan = null; }
  if (q.view === "perf" || q.view === "size") st.view = q.view;
}
// site temperatures are kept in °C (the math and the datasheets use °C) and shown in the chosen unit
const tVal = (c) => (useF() ? Number(fNum(C2F(c))) : c);
const tFmt = (c, whole) => (useF() ? `${whole ? Math.round(C2F(c)) : fNum(C2F(c))} °F` : `${whole ? PV.fx(c, 0) : PV.g(c)} °C`);
const tUnit = () => (useF() ? "°F" : "°C");
const svModule = (st) => Object.assign({}, MODS[st.mod], st.edit);
const svSite = (st) => ({ t_min: st.t_min, t_high: st.t_high, roof_extra: st.roof ? 10 : 0 });

// ------------------------------------------------------------------ SVG wiring diagram
function wiringSvg(m, inv, plan, mode, res, st) {
  const MW = 18, MH = 28, GAP = 5, ROW = 48, HEAD = 26, GGAP = 18;
  const used = plan.filter(([, s]) => s).map(([n]) => n);
  const nmax = Math.max(...(used.length ? used : [1]));
  const x0 = 40, arrW = Math.max(nmax * (MW + GAP) - GAP, 330), routeW = mode === "combiner" ? 170 : 120;
  const invX = x0 + arrW + routeW, invW = 300, acW = 130, W = invX + invW + acW, top = 62;
  const groups = [];
  let y = top;
  plan.forEach(([n, s], k) => { const gh = HEAD + Math.max(s, 1) * ROW; groups.push([k, n, s, y, gh]); y += gh + GGAP; });
  const H = y + 34;
  const ink = S.dark ? "#E6EDF5" : "#0F1B2D", muted = S.dark ? "#9AABBF" : "#53637A";
  const pos = "#E5484D", neg = S.dark ? "#E2E8F0" : "#1F2937", link = "#94A3B8", modFill = "#1D3557", cell = "#4A6FA5", frame = "#B8C7D9", dc = "#F59E0B", acC = "#8B5CF6";
  const out = [];
  const n1 = (v) => Math.round(v * 100) / 100;
  const line = (x1, y1, x2, y2, c, w) => out.push(`<line x1="${n1(x1)}" y1="${n1(y1)}" x2="${n1(x2)}" y2="${n1(y2)}" stroke="${c}" stroke-width="${w || 2}" stroke-linecap="round"/>`);
  const rect = (x, yy, w, hh, fill, stroke, sw, r) => out.push(`<rect x="${n1(x)}" y="${n1(yy)}" width="${n1(w)}" height="${n1(hh)}" rx="${r || 0}" fill="${fill || "none"}"${stroke ? ` stroke="${stroke}" stroke-width="${sw || 1}"` : ""}/>`);
  const dot = (x, yy, c, r) => out.push(`<circle cx="${n1(x)}" cy="${n1(yy)}" r="${r || 3.2}" fill="${c}"/>`);
  const text = (x, yy, v, size, c, bold) => out.push(`<text x="${n1(x)}" y="${n1(yy + size * 0.93)}" font-size="${size}" fill="${c || ink}" font-weight="${bold ? 700 : 500}">${esc(v)}</text>`);
  const fuse = (x, yy) => { rect(x - 7, yy - 3.5, 14, 7, S.dark ? "#0F172A" : "#FFFFFF", pos, 1.2, 2); line(x - 4, yy, x + 4, yy, pos, 1.2); };
  const parts = inv.name.split(" · "), acV = parts.length >= 3 ? parts[2] : "";
  text(x0 - 6, 10, `${inv.short}  ·  ${m.name}`, 13, ink, true);
  text(x0 - 6, 30, { fused: "Each string to its own fused input", ybranch: "Two strings per input through Y-connectors", combiner: "External combiner per MPPT, one feeder to a fuse-bypass input" }[mode], 11, muted);
  rect(invX, top - 30, invW, H - top - 4, S.dark ? "rgba(255,255,255,.10)" : "rgba(255,255,255,.55)", S.dark ? "rgba(255,255,255,.12)" : "#94A3B8", 1.4, 16);
  text(invX + 16, top - 23, "STRING INVERTER", 10, muted, true);
  const dcacX = invX + invW - 64, dcacY = (top + H - 34) / 2 - 24, blkX = invX + 20, blkW = invW - 120;
  const vLim = Math.min(inv.vdc_max, m.v_sys);

  for (const [k, n, s, gy, gh] of groups) {
    const r = res[k], col = s ? STATUS[r.status] : STATUS.info;
    const hdr = s ? `MPPT ${k + 1}  ·  ${s} string${s !== 1 ? "s" : ""} × ${n} modules  ·  ${PV.fx(r.p_kw, 1)} kW` : `MPPT ${k + 1}  ·  unused`;
    text(x0 - 6, gy + 2, hdr, 11.5, r.status === "fail" || r.status === "warn" ? col : ink, true);
    const rows = [];
    for (let j = 0; j < s; j++) {
      const ry = gy + HEAD + j * ROW, my = ry + 2;
      for (let i = 0; i < n; i++) {
        const mx = x0 + i * (MW + GAP);
        rect(mx, my, MW, MH, modFill, frame, 0.8, 2);
        line(mx + MW / 2, my + 2, mx + MW / 2, my + MH - 2, cell, 0.7);
        line(mx + 2, my + MH / 3, mx + MW - 2, my + MH / 3, cell, 0.7);
        line(mx + 2, my + 2 * MH / 3, mx + MW - 2, my + 2 * MH / 3, cell, 0.7);
        if (i < n - 1) line(mx + MW, my + MH / 2, mx + MW + GAP, my + MH / 2, link, 1.6);
      }
      const xEnd = x0 + n * (MW + GAP) - GAP, py = my + MH / 2, ny = ry + ROW - 10;
      line(x0, py, x0 - 12, py, neg, 2); line(x0 - 12, py, x0 - 12, ny, neg, 2);
      text(xEnd + 4, py - 15, "+", 11, pos, true);
      text(x0 - 26, py - 8, "−", 13, neg, true);
      text(x0 + 4, ny - 1, `S${j + 1}  Voc ${PV.c0(r.voc_cold)} V @ ${tFmt(st.t_min)}`, 9, r.voc_cold > vLim ? STATUS.fail : muted);
      rows.push([xEnd, py, ny]);
    }
    const mid = gy + HEAD + Math.max(s, 1) * ROW / 2;
    const terms = [];
    if (mode === "fused") {
      for (const [xEnd, py, ny] of rows) { line(xEnd, py, blkX, py, pos, 2); line(x0 - 12, ny, blkX, ny, neg, 2); terms.push([py, ny, "fuse"]); }
    } else if (mode === "ybranch") {
      const xn = x0 + arrW + routeW * 0.55;
      for (let q = 0; q < s; q += 2) {
        const pair = rows.slice(q, q + 2);
        if (pair.length === 1) { const [xEnd, py, ny] = pair[0]; line(xEnd, py, blkX, py, pos, 2); line(x0 - 12, ny, blkX, ny, neg, 2); terms.push([py, ny, "fuse"]); continue; }
        const yp = (pair[0][1] + pair[1][1]) / 2, yn = (pair[0][2] + pair[1][2]) / 2 + 6;
        for (const [xEnd, py, ny] of pair) {
          line(xEnd, py, xn - 22, py, pos, 2); line(xn - 22, py, xn, yp, pos, 2);
          if (r.fuses_required) fuse(xn - 44, py);
          line(x0 - 12, ny, xn - 10, ny, neg, 2); line(xn - 10, ny, xn + 12, yn, neg, 2);
        }
        dot(xn, yp, pos); dot(xn + 12, yn, neg);
        text(xn - 6, yp - 18, "Y", 10, muted, true);
        if (r.fuses_required && q === 0) text(xn - 70, pair[0][1] - 27, "in-line fuses", 8.5, muted);
        line(xn, yp, blkX, yp, pos, 2.6); line(xn + 12, yn, blkX, yn, neg, 2.6);
        terms.push([yp, yn, "fuse"]);
      }
    } else {
      const cx = x0 + arrW + 30, cw = 86, y1 = gy + HEAD - 6, y2 = gy + gh - 4;
      rect(cx, y1, cw, y2 - y1, S.dark ? "rgba(255,255,255,.12)" : "rgba(255,255,255,.65)", "#94A3B8", 1.2, 8);
      text(cx + 6, y1 + 3, "COMBINER", 8.5, muted, true);
      const busP = cx + cw - 26, busN = cx + cw - 12;
      for (const [xEnd, py, ny] of rows) { line(xEnd, py, busP, py, pos, 2); fuse(cx + 22, py); line(x0 - 12, ny, busN, ny, neg, 2); dot(busP, py, pos, 2.6); dot(busN, ny, neg, 2.6); }
      if (rows.length) {
        line(busP, rows[0][1], busP, rows[rows.length - 1][1], pos, 3); line(busN, rows[0][2], busN, rows[rows.length - 1][2], neg, 3);
        const fp = mid - 7, fn = mid + 7;
        line(busP, fp, blkX, fp, pos, 3.6); line(busN, fn, blkX, fn, neg, 3.6);
        text(cx + cw + 6, fp - 16, `${PV.fx(r.i_max, 0)} A max`, 9, muted);
        terms.push([fp, fn, "bypass"]);
      }
    }
    const by1 = gy + 2, by2 = gy + gh - 4;
    rect(blkX, by1, blkW, by2 - by1, alpha(col, 0.16), col, 1.6, 10);
    const tX = blkX + 26;
    text(tX, by1 + 6, `MPPT ${k + 1}`, 12, s ? col : muted, true);
    if (s) {
      const fz = { fused: `${r.fuse_string} A string fuses`, ybranch: `${r.fuse_input} A input fuses`, combiner: "fuse-bypass input" }[mode];
      const lines = [[`Vmp ${PV.c0(r.vmp_hot)}-${PV.c0(r.vmp_cold)} V`, ink], [`Imp ${PV.fx(r.imp, 1)} A · ${PV.fx(r.p_kw, 1)} kW`, ink], [`Inputs ${r.inputs_used} of ${inv.inputs}`, muted], [fz, muted]];
      const room = Math.floor((by2 - by1 - 24) / 13);
      lines.slice(0, Math.max(2, room)).forEach(([t, c], i) => text(tX, by1 + 22 + i * 13, t, i < 2 ? 9.5 : 9, c));
    }
    for (const [yp, yn, kind] of terms) {
      if (kind === "fuse") fuse(blkX + 9, yp); else rect(blkX + 3, yp - 4, 10, 8, pos, null, 0, 2);
      rect(blkX + 3, yn - 4, 10, 8, neg, null, 0, 2);
    }
    line(blkX + blkW, (by1 + by2) / 2, dcacX - 6, dcacY + 24, dc, 2.2);
  }
  rect(dcacX - 6, dcacY, 52, 48, alpha(dc, 0.2), dc, 1.6, 8);
  line(dcacX - 2, dcacY + 44, dcacX + 42, dcacY + 4, dc, 1.2);
  text(dcacX, dcacY + 4, "DC", 10, ink, true);
  text(dcacX + 22, dcacY + 28, "AC", 10, ink, true);
  ["L1", "L2", "L3"].forEach((ph, i) => { const yy = dcacY + 12 + i * 12; line(dcacX + 46, yy, W - 46, yy, acC, 2); text(W - 42, yy - 7, ph, 9, muted, true); });
  text(dcacX + 52, dcacY + 52, `${PV.g(inv.ac_kw)} kW AC`, 11, ink, true);
  text(dcacX + 52, dcacY + 66, `${acV} 3Φ to grid`, 9.5, muted);
  const ly = H - 24;
  [[pos, "+ home-run"], [neg, "− home-run"], [link, "series link"], [dc, "DC bus"], [acC, "AC output"]].forEach(([c, lab], i) => {
    const lx = x0 + i * 120; line(lx, ly + 6, lx + 22, ly + 6, c, 3); text(lx + 28, ly, lab, 10, muted);
  });
  return { W, H, svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" font-family="${esc("-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif")}" role="img" aria-label="Wiring diagram">${out.join("")}</svg>` };
}
function diagramBox(d, st) { // returns [zoom buttons, scroll box]
  const box = h("div", { class: "diag", style: { "--dbg": S.dark ? "rgba(255,255,255,.04)" : "rgba(255,255,255,.35)" } });
  const holder = h("div", { html: d.svg });
  const svg = holder.firstChild;
  const size = () => {
    if (st.zoom) { svg.style.width = d.W * st.zoom + "px"; svg.style.minWidth = svg.style.maxWidth = ""; }
    else { svg.style.width = "100%"; svg.style.minWidth = d.W * 0.55 + "px"; svg.style.maxWidth = d.W * 1.15 + "px"; }
  };
  const cur = () => st.zoom || svg.getBoundingClientRect().width / d.W;
  const zb = (ic, title, fn) => h("button", { type: "button", title, "aria-label": title, onclick: fn }, icon(ic, 20));
  const z = h("div", { class: "zoom" }, zb("zoom_out", "Zoom out", () => { st.zoom = Math.max(0.4, cur() / 1.25); size(); }),
    zb("zoom_in", "Zoom in", () => { st.zoom = Math.min(4, cur() * 1.25); size(); }), zb("fit_screen", "Fit to width", () => { st.zoom = null; size(); }));
  size();
  box.append(svg);
  return [z, box];
}

// ------------------------------------------------------------------ tab
function numField(label, value, onset, cls) {
  return h("div", { class: "field" + (cls ? " " + cls : "") }, h("label", null, label),
    h("input", { class: "input", type: "text", inputmode: "decimal", value: PV.g(value), style: { padding: "10px 12px" },
      onchange: (e) => { const v = parseFloat(String(e.target.value).replace(",", ".")); if (!isFinite(v)) { toast(`${label}: enter a number`); e.target.value = PV.g(value); return; } onset(v); },
      onkeydown: (e) => { if (e.key === "Enter") e.target.blur(); } }));
}
function stepper(label, value, onchange, lo, hi) {
  return h("div", { class: "row" }, h("span", { class: "grow muted", style: { fontSize: "13px" } }, label),
    h("div", { class: "stepper" },
      h("button", { type: "button", "aria-label": `Fewer: ${label}`, disabled: value - 1 < lo, onclick: () => onchange(value - 1) }, icon("remove", 18)),
      h("span", { class: "v" }, value),
      h("button", { type: "button", "aria-label": `More: ${label}`, disabled: value + 1 > hi, onclick: () => onchange(value + 1) }, icon("add", 18))));
}
function stringsTab() {
  const st = svState();
  const inv = INVS[st.inv], m = svModule(st), site = svSite(st), mode = st.mode;
  if (!st.plan || st.plan.length !== inv.mppts) st.plan = PV.autoSize(m, inv, site, st.ratio, mode);
  const plan = st.plan;
  const [res, summ] = PV.evaluate(m, inv, site, plan, mode);
  const set = (kw, replan) => { Object.assign(st, kw); if (replan) st.plan = null; render(); };
  const setPlan = (k, n, s) => {
    const pl = plan.map((x) => x.slice());
    pl[k] = [n !== undefined ? n : pl[k][0], s !== undefined ? s : pl[k][1]];
    if (pl[k][1] && !pl[k][0]) pl[k][0] = Math.max(summ.limits.n_max, 1);
    st.plan = pl; render();
  };
  const select = (label, items, value, onchange) => h("div", { class: "field" }, h("label", null, label),
    h("select", { class: "input", onchange: (e) => onchange(+e.target.value) }, items.map((x, i) => h("option", { value: String(i), selected: i === value }, x.name))));
  const ratioLbl = h("span", { class: "muted", style: { fontSize: "13px", whiteSpace: "nowrap" } }, `Target DC/AC ${st.ratio.toFixed(2)}`);
  const slider = h("input", { type: "range", min: "1", max: "1.5", step: "0.05", value: String(st.ratio), "aria-label": "Target DC/AC ratio",
    oninput: (e) => { ratioLbl.textContent = `Target DC/AC ${(+e.target.value).toFixed(2)}`; }, onchange: (e) => { st.ratio = Math.round(+e.target.value * 100) / 100; } });
  const roof = h("label", { class: "row", style: { gap: "10px", cursor: "pointer", fontSize: "14px" } },
    h("span", { class: "switch" }, h("input", { type: "checkbox", checked: st.roof, onchange: (e) => set({ roof: e.target.checked }) }), h("span")), `Close roof mount (+${useF() ? "18 °F" : "10 °C"} cell)`);
  const controls = card(h("div", { class: "col g12" },
    sectionTitle("Inverter, modules and site", "tune"),
    h("div", { class: "ctl" }, select("Inverter class", INVS, st.inv, (v) => set({ inv: v }, true)), select("Module class", MODS, st.mod, (v) => set({ mod: v, edit: {} }, true))),
    h("div", { class: "hscroll" }, seg(CONNS.map((c) => [c[0], CONN_SHORT[c[0]]]), mode, (v) => set({ mode: v }, true))),
    tx(CONNS.find((c) => c[0] === mode)[2], 12, { color: "var(--muted)" }),
    h("div", { class: "row wrap", style: { gap: "12px 16px", alignItems: "flex-end" } }, numField(`Record low (${tUnit()})`, tVal(st.t_min), (v) => set({ t_min: useF() ? F2C(v) : v }), "tf"),
      numField(`Design high (${tUnit()})`, tVal(st.t_high), (v) => set({ t_high: useF() ? F2C(v) : v }), "tf"),
      h("div", { style: { paddingBottom: "8px" } }, roof)),
    h("div", { class: "row wrap", style: { gap: "10px 16px" } }, h("div", { class: "row grow", style: { gap: "10px", minWidth: "240px" } }, ratioLbl, slider),
      button("Auto-size", () => set({}, true), { icon: "auto_fix_high", small: true }))), { padding: 18 });

  const lim = summ.limits;
  const mcards = plan.map(([n, s], k) => { const r = res[k], col = s ? STATUS[r.status] : STATUS.info;
    return card(h("div", { class: "col g8" },
      h("div", { class: "row" }, chipDot(col, 10), tx(`MPPT ${k + 1}`, 15, { weight: 700, cls: "grow" }), tx(s ? `${PV.fx(r.p_kw, 1)} kW` : "unused", 13, { color: "var(--muted)", mono: true })),
      stepper("Modules / string", n, (v) => setPlan(k, v, undefined), 1, 60), stepper("Strings", s, (v) => setPlan(k, undefined, v), 0, 30),
      tx(s ? `Vmp ${PV.c0(r.vmp_hot)}-${PV.c0(r.vmp_cold)} V · Imp ${PV.fx(r.imp, 1)} A · Voc max ${PV.c0(r.voc_cold)} V` : "No strings on this MPPT", 12, { color: "var(--muted)" })), { padding: 14 }); });

  const dcac = summ.checks.find((c) => c.key === "dcac");
  const rcol = { ok: STATUS.ok, warn: STATUS.warn, fail: STATUS.fail, info: null };
  const tile = (k, v, s, c) => h("div", { class: "tile" }, h("div", { class: "k" }, k), h("div", { class: "v", style: { color: c || null } }, v), s ? h("div", { class: "s" }, s) : null);
  const tiles = h("div", { class: "tiles" },
    tile("DC power", `${PV.fx(summ.p_dc_kw, 1)} kW`, `${summ.modules} modules`), tile("DC / AC", PV.fx(summ.dc_ac, 2), `${PV.g(inv.ac_kw)} kW AC`, rcol[dcac.status]),
    tile("Strings", `${summ.strings}`, CONN_SHORT[mode]), tile("String length", `${lim.n_min_full}-${lim.n_max}`, "modules (hot - cold limits)"),
    tile("Voc / module", `${PV.fx(summ.voc_cold_mod, 1)} V`, `at ${tFmt(st.t_min)}`), tile("Vmp / module", `${PV.fx(summ.vmp_hot_mod, 1)} V`, `hot cell ${tFmt(summ.t_cell_hot, true)}`));

  const d = wiringSvg(m, inv, plan, mode, res, st);
  const [zoomBtns, diagBox] = diagramBox(d, st);
  const diagram = card(h("div", { class: "col g10" }, h("div", { class: "row wrap", style: { justifyContent: "space-between" } },
    h("div", { class: "col g2" }, sectionTitle("Wiring diagram", "schema"), tx("Zoom with the buttons · scroll / swipe to pan", 11, { color: "var(--muted)" })), zoomBtns), diagBox));

  const checkRow = (c) => { const color = STATUS[c.status];
    return h("div", { class: "chk" }, icon(STATUS_ICON[c.status], 18, color), h("div", { class: "col g2 grow" }, h("div", { class: "k" }, c.label),
      settings.mode === "detailed" || c.status === "fail" || c.status === "warn" ? h("div", { class: "d" }, tempText(c.why)) : null),
    h("div", { class: "v" }, h("div", { style: { color: c.status === "fail" || c.status === "warn" ? color : null } }, c.value), h("div", { class: "muted", style: { fontWeight: 500, fontFamily: "var(--sans)", fontSize: "12px" } }, c.limit))); };
  const checkKids = [sectionTitle("Checks", "fact_check"), h("div", null, summ.checks.map(checkRow))];
  for (const r of res) if (r.strings) checkKids.push(tx(`MPPT ${r.idx}`, 12, { weight: 700, color: "var(--muted)" }), h("div", null, r.checks.map(checkRow)));
  const checks = card(h("div", { class: "col g8" }, checkKids), { padding: 18 });

  const f = (v, u) => (v === null || v === undefined ? "-" : PV.g(v) + (u || ""));
  const specRows = (rows) => h("div", null, rows.map(([a, b], i) => h("div", { class: "specrow" + (i % 2 ? " z" : ""), style: { padding: "6px 10px", gridTemplateColumns: "1fr auto" } },
    h("div", { class: "k", style: { fontWeight: 500 } }, a), h("div", { class: "v mono", style: { fontSize: "13px", textAlign: "right" } }, b))));
  const invRows = [["MPPTs × inputs", `${inv.mppts} × ${inv.inputs}`], ["Max DC voltage", f(inv.vdc_max, " V")], ["MPPT operating range", `${PV.g(inv.v_op[0])}-${PV.g(inv.v_op[1])} V`],
    ["Full-power MPPT window", `${PV.g(inv.v_full[0])}-${PV.g(inv.v_full[1])} V`], ["Start-up voltage", f(inv.v_start, " V")], ["Max operating current / MPPT", f(inv.imp_max, " A")],
    ["Max PV Isc / MPPT", f(inv.isc_max, " A") + (inv.isc_rule === "x1.25" && inv.isc_max ? " (×1.25)" : "")], ["Max PV per MPPT / total", `${f(inv.pv_mppt_kw)} / ${f(inv.pv_total_kw)} kW`],
    ["Wire-box fuse max", f(inv.fuse_max, " A")], ["AC rating", `${PV.g(inv.ac_kw)} kW`]];
  const invCard = card(h("div", { class: "col g8" }, sectionTitle("Inverter class", "electrical_services"), tx(inv.name, 15, { weight: 700 }), specRows(invRows),
    inv.ac_note ? tx(inv.ac_note, 12, { color: "var(--muted)" }) : null,
    tx(`Source: ${inv.src}. '-' = not published there; that check is skipped.`, 11.5, { color: "var(--muted)", italic: true })), { padding: 18 });
  const modCard = card(h("div", { class: "col g8" }, sectionTitle("Module", "solar_power"), tx(m.name + (Object.keys(st.edit).length ? "  (edited)" : ""), 15, { weight: 700 }),
    tx(m.note, 12, { color: "var(--muted)" }),
    h("div", { class: "editgrid" }, EDIT_FIELDS.map(([key, lab]) => numField(lab, m[key], (v) => set({ edit: Object.assign({}, st.edit, { [key]: v }) })))),
    h("div", { class: "row wrap", style: { justifyContent: "space-between" } }, tx(`βVmp used ≈ γPmax − αIsc = ${PV.fx(PV.bVmp(m), 3)} %/°C`, 12, { color: "var(--muted)" }),
      tbtn("Reset to class values", "restart_alt", () => set({ edit: {} }))),
    tx("Class values are typical datasheet numbers - type in your module's datasheet values for a real design." + (useF() ? " Module fields stay in datasheet units (°C, %/°C)." : ""), 11.5, { color: "var(--muted)", italic: true })), { padding: 18 });

  const allc = res.flatMap((r) => r.checks).concat(summ.checks);
  const fails = allc.filter((c) => c.status === "fail"), warns = allc.filter((c) => c.status === "warn");
  let verdict;
  if (fails.length) verdict = callout("danger", `${fails.length} limit${fails.length !== 1 ? "s" : ""} exceeded`, "See the red checks - fix these before building.");
  else if (warns.length) verdict = callout("caution", `Within hard limits - ${warns.length} warning${warns.length !== 1 ? "s" : ""}`,
    "Nothing exceeds a hard limit; amber items cost energy (clipping / derating). " + [...new Set(warns.map((c) => c.label))].sort().join("; ") + ".");
  else verdict = callout("ok", "Within inverter and module limits", "Voltage, current, fusing and power checks pass for the temperatures entered.");
  const method = callout("info", "How it's calculated", "Voc at the record low (NEC 690.7 temperature-coefficient method) · Vmp hot with cell temp = high ambient + (NOCT − 20) × 1.25 · max circuit current 1.25 × Isc (690.8) · string fuses ≥ 1.56 × Isc and required when back-feed (strings − 1) × 1.25 × Isc exceeds the module fuse rating (690.9). Design aid only - confirm with the datasheets, the code edition you work under and the AHJ.");
  const testing = callout("caution", "In testing - check every result", h("div", { class: "col g8" },
    tx("This sizing tool hasn't been field-tested yet. Confirm string lengths, currents and fusing against the module and inverter datasheets, the NEC edition you work under and the AHJ.", 14),
    h("div", null, tbtn("Hide the Strings tab", "close", () => { setSetting("strings_on", false); toast("Strings tab hidden - turn it back on in Settings"); }))));
  const viewSeg = h("div", { class: "hscroll" }, seg([["size", "String sizing", "tune"], ["perf", "Performance check", "speed"]], st.view || "size",
    (v) => { st.view = v; render(); }));
  if (st.view === "perf") return page([testing, viewSeg, controls, h("div", { class: "mppts n" + plan.length }, mcards), diagram, ...perfSection(st, m, inv, plan), modCard]);
  return page([testing, viewSeg, controls, h("div", { class: "mppts n" + plan.length }, mcards), verdict, tiles, diagram, checks, h("div", { class: "grid two", style: { "--min": "440px" } }, invCard, modCard), method]);
}

// ------------------------------------------------------------------ performance check (expected vs field readings)
function optField(label, value, onset, cls) { // empty = not measured
  return h("div", { class: "field" + (cls ? " " + cls : "") }, h("label", null, label),
    h("input", { class: "input", type: "text", inputmode: "decimal", value: value === null || value === undefined ? "" : PV.g(value), placeholder: "-",
      style: { padding: "10px 12px" },
      onchange: (e) => { const t = String(e.target.value).trim().replace(",", ".");
        if (!t) { onset(null); return; }
        const v = parseFloat(t); if (!isFinite(v)) { toast(`${label}: enter a number or leave it empty`); e.target.value = ""; return; } onset(v); },
      onkeydown: (e) => { if (e.key === "Enter") e.target.blur(); } }));
}
function perfSection(st, m, inv, plan) {
  const c = st.pc, pm = st.pm;
  while (pm.mppt.length < plan.length) pm.mppt.push({});
  const out = PV.perfCompare(m, inv, plan, c, { mppt: pm.mppt.slice(0, plan.length), ac: pm.ac });
  const e = out.exp;
  const setC = (kw) => { Object.assign(c, kw); render(); };
  const setM = (k, key, v) => { pm.mppt[k] = Object.assign({}, pm.mppt[k], { [key]: v }); render(); };
  const tcFrom = c.t_mod !== null && c.t_mod !== undefined ? "module" : "ambient";
  const fl = (lab, key, cls) => numField(lab, c[key], (v) => setC({ [key]: v }), cls);
  const cond = card(h("div", { class: "col g12" },
    sectionTitle("Conditions right now", "light_mode"),
    tx("Read irradiance with a meter in the plane of the array (or the site's POA sensor) at the same time as the electrical readings.", 12, { color: "var(--muted)" }),
    h("div", { class: "row wrap", style: { gap: "12px 16px", alignItems: "flex-end" } },
      numField("Irradiance POA (W/m²)", c.g, (v) => setC({ g: Math.max(0, v) }), "tf"),
      numField(`Ambient (${tUnit()})`, tVal(c.t_amb), (v) => setC({ t_amb: useF() ? F2C(v) : v }), "tf"),
      optField(`Module back temp (${tUnit()})`, c.t_mod === null || c.t_mod === undefined ? null : tVal(c.t_mod), (v) => setC({ t_mod: v === null ? null : useF() ? F2C(v) : v }), "tf")),
    tx(tcFrom === "module" ? `Cell temperature ${tFmt(e.t_cell)} from the module back temperature (+3 °C at 1000 W/m²).`
      : `Cell temperature ${tFmt(e.t_cell)} estimated from ambient and NOCT - enter a module back temperature for a better number.`, 12, { color: "var(--muted)" }),
    sectionTitle("Losses and age", "tune"),
    h("div", { class: "editgrid" }, fl("Soiling (%)", "soil"), fl("Mismatch (%)", "mism"), fl("DC wiring (%)", "wire"), fl("Shading / other (%)", "other"),
      fl("System age (years)", "years"), fl("Degradation (%/yr)", "degr"), fl("Inverter efficiency (%)", "eta")),
    h("div", null, tbtn("Reset conditions", "restart_alt", () => { st.pc = Object.assign({}, PV.PERF_COND); render(); }))), { padding: 18 });

  const tile = (k, v, s2, col) => h("div", { class: "tile" }, h("div", { class: "k" }, k), h("div", { class: "v", style: { color: col || null } }, v), s2 ? h("div", { class: "s" }, s2) : null);
  const tiles = h("div", { class: "tiles" },
    tile("Cell temp", tFmt(e.t_cell), tcFrom === "module" ? "from module temp" : "from ambient"),
    tile("Expected DC", `${PV.fx(e.p_dc_kw, 1)} kW`, `${PV.fx(e.p_stc_kw, 1)} kW at STC`),
    tile("Expected AC", `${PV.fx(e.p_ac_kw, 1)} kW`, e.ac_clipped ? "at the AC rating (clipping)" : `${PV.g(inv.ac_kw)} kW rating`, e.ac_clipped ? STATUS.warn : null),
    tile("Expected PR", `${PV.fx(e.pr * 100, 0)} %`, "AC ÷ (STC × G/1000)"),
    tile("Voc / module", `${PV.fx(e.voc_m, 1)} V`, "at these conditions"), tile("Imp / module", `${PV.fx(e.imp_m, 2)} A`, "after soiling"));
  const head = (cols) => h("div", { class: "pfrow head" }, cols.map((x) => h("div", null, x)));
  const used = e.mppt.filter((r) => r.n && r.strings);
  const expTable = card(h("div", { class: "col g10" }, sectionTitle("Ideal values at these conditions", "speed"),
    h("div", { class: "pftable hscroll" }, head(["MPPT", "String Voc", "Operating V", "Operating I", "String Isc", "DC power"]),
      used.map((r) => h("div", { class: "pfrow" }, h("div", null, `MPPT ${r.idx}`, h("span", { class: "muted" }, ` · ${r.strings} × ${r.n}`)),
        h("div", null, `${PV.cf(r.voc, 0)} V`), h("div", null, `${PV.cf(r.vmp, 0)} V`), h("div", { style: { color: r.clipped ? STATUS.warn : null } }, `${PV.fx(r.imp, 1)} A${r.clipped ? " (limit)" : ""}`),
        h("div", null, `${PV.fx(r.isc_str, 2)} A`), h("div", null, `${PV.fx(r.p_kw, 2)} kW`)))),
    tx("String Voc / Isc are for ONE string tested on its own (disconnected). Operating V / I are what the inverter shows for the MPPT while producing.", 11.5, { color: "var(--muted)", italic: true })), { padding: 18 });

  const mcardsF = plan.map(([n, s], k) => { if (!(n && s)) return null; const x = pm.mppt[k] || {};
    return card(h("div", { class: "col g8" }, tx(`MPPT ${k + 1} readings`, 14, { weight: 700 }),
      h("div", { class: "editgrid" }, optField("Operating V", x.v, (v) => setM(k, "v", v)), optField("Operating I (A)", x.i, (v) => setM(k, "i", v)),
        optField("One string Voc (V)", x.voc, (v) => setM(k, "voc", v)), optField("One string Isc (A)", x.isc, (v) => setM(k, "isc", v)))), { padding: 14 }); }).filter(Boolean);
  const fieldCard = card(h("div", { class: "col g12" }, sectionTitle("Field readings", "straighten"),
    tx("Type in what you measure - leave anything you didn't measure empty.", 12, { color: "var(--muted)" }),
    h("div", { class: "mppts n" + Math.max(1, mcardsF.length) }, mcardsF),
    h("div", { class: "row wrap", style: { gap: "12px 16px", alignItems: "flex-end" } }, optField("Inverter AC output (kW)", pm.ac, (v) => { pm.ac = v; render(); }, "tf"),
      h("div", { style: { paddingBottom: "6px" } }, tbtn("Clear readings", "restart_alt", () => { st.pm = { mppt: [], ac: null }; render(); })))), { padding: 18 });

  const rowEl = (c2) => { const col = STATUS[c2.status];
    return h("div", { class: "chk" }, icon(STATUS_ICON[c2.status], 18, col), h("div", { class: "col g2 grow" }, h("div", { class: "k" }, c2.label), h("div", { class: "d" }, tempText(c2.why))),
      h("div", { class: "v" }, h("div", { style: { color: c2.status !== "ok" ? col : null } }, `${c2.meas} · ${PV.fx(c2.ratio * 100, 0)} %`),
        h("div", { class: "muted", style: { fontWeight: 500, fontFamily: "var(--sans)", fontSize: "12px" } }, `expected ${c2.exp}`))); };
  const kids = [sectionTitle("Measured vs expected", "fact_check")];
  for (const r of out.rows) if (r.checks.length) kids.push(tx(`MPPT ${r.idx}`, 12, { weight: 700, color: "var(--muted)" }), h("div", null, r.checks.map(rowEl)));
  if (out.total.length) kids.push(tx("System", 12, { weight: 700, color: "var(--muted)" }), h("div", null, out.total.map(rowEl)));
  if (kids.length === 1) kids.push(tx("Enter field readings above to compare them with the ideal values.", 13, { color: "var(--muted)" }));
  const results = card(h("div", { class: "col g8" }, kids), { padding: 18 });
  const allc = out.rows.flatMap((r) => r.checks).concat(out.total);
  const nf = allc.filter((x) => x.status === "fail").length, nw = allc.filter((x) => x.status === "warn").length;
  const verdict = !allc.length ? null : nf ? callout("danger", `${nf} reading${nf !== 1 ? "s" : ""} well below expected`, "See the red lines - each says what usually causes it.")
    : nw ? callout("caution", `${nw} reading${nw !== 1 ? "s" : ""} slightly off`, "Within about 5-15 % - recheck conditions (irradiance, cell temperature) before chasing a fault.")
      : callout("ok", "Readings match the expected values", "The array is performing as expected for these conditions.");
  const finds = out.findings.filter((f) => f.status !== "fail").map((f) => callout(f.status === "warn" ? "caution" : "info", f.status === "warn" ? "Check the conditions" : "Note", tempText(f.text)));
  const method = callout("info", "How it's calculated", "Cell temp = ambient + (NOCT − 20) × G/800, or module back temp + 3 °C × G/1000 · current scales with G/1000, αIsc and soiling · voltage with βVoc / βVmp and ≈ 2 % per halving of irradiance · operating current also drops by mismatch, shading and age; voltage by DC wiring loss · the MPPT current limit and the AC rating clip the result. Expect ±5 % from meter accuracy and irradiance sensor placement alone.");
  return [cond, tiles, expTable, monCard(st, plan), fieldCard, verdict, ...finds, results, method].filter(Boolean);
}

// ------------------------------------------------------------------ monitoring-file import (MON in monimport.js)
const MON_MAX_BYTES = 60 * 1024 * 1024;
function monSetDev(mon, d) {
  mon.dev = d;
  mon.recs = MON.records(mon.rows, mon.det, d, mon.dc);
  mon.sel = MON.peakIndex(mon.recs);
  mon.day = mon.sel >= 0 ? mon.recs[mon.sel].day : null;
}
function monLoad(st, plan, k) { // copy one imported reading into the Performance check readings and conditions
  const mon = st.mon, r = mon.recs[k];
  if (!r) return;
  const a = MON.applyRec(r, plan.length);
  while (st.pm.mppt.length < plan.length) st.pm.mppt.push({});
  a.mppt.forEach((x, j) => { st.pm.mppt[j] = Object.assign({}, st.pm.mppt[j], { v: x.v, i: x.i }); });
  if (mon.det.devices[mon.dev].ac !== null) st.pm.ac = a.ac;
  if (a.g !== null) st.pc.g = Math.max(0, a.g);
  if (a.t_amb !== null) st.pc.t_amb = a.t_amb;
  if (a.t_mod !== null) st.pc.t_mod = a.t_mod;
  mon.sel = k;
}
async function monImport(st, plan, f) {
  if (f.size > MON_MAX_BYTES) { st.mon = { name: f.name, err: "The file is larger than 60 MB - export a shorter date range." }; render(); return; }
  st.mon = { name: f.name, busy: true }; render();
  try {
    const t = await MON.readTable(new Uint8Array(await f.arrayBuffer()));
    const det = MON.detect(t.rows);
    const mon = { name: f.name, kind: t.kind, rows: t.rows, dc: t.dc, det };
    monSetDev(mon, 0);
    if (!mon.recs.length) throw new Error("The DC columns were found but every row is empty or zero.");
    st.mon = mon;
    monLoad(st, plan, mon.sel);
  } catch (e) { st.mon = { name: f.name, err: e && e.message ? e.message : String(e) }; }
  render();
}
function monCard(st, plan) {
  const mon = st.mon;
  const input = h("input", { type: "file", accept: ".csv,.txt,.tsv,.xls,.xlsx,.htm,.html", style: { display: "none" }, "aria-label": "Monitoring file",
    onchange: (e) => { const f = e.target.files && e.target.files[0]; if (f) monImport(st, plan, f); } });
  const btns = h("div", { class: "row wrap", style: { gap: "8px" } }, input, tbtn(mon && !mon.err ? "Import another file" : "Import file", "system_update_alt", () => input.click()),
    mon ? tbtn("Remove", "close", () => { st.mon = null; render(); }) : null);
  const kids = [sectionTitle("Monitoring data", "system_update_alt"),
    tx("Import an export from the monitoring portal (.csv, Excel .xlsx or .xls). The app finds each MPPT's DC voltage and current - and AC power, irradiance and temperatures if the file has them - and fills the readings below from the time you pick.", 12, { color: "var(--muted)" }),
    btns];
  if (mon && mon.busy) kids.push(tx(`Reading ${mon.name}…`, 13, { color: "var(--muted)" }));
  else if (mon && mon.err) kids.push(callout("danger", `Couldn't use ${mon.name}`, mon.err));
  else if (mon) {
    const det = mon.det, dev = det.devices[mon.dev], recs = mon.recs, nm = plan.length;
    const found = [`DC V / A for ${dev.n} MPPT${dev.n !== 1 ? "s" : ""}`];
    if (dev.ac !== null) found.push("AC power");
    if (det.g !== null) found.push(det.g_kind === "poa" ? "POA irradiance" : "horizontal irradiance (GHI)");
    if (det.ta !== null) found.push("ambient temp");
    if (det.tm !== null) found.push("module temp");
    kids.push(tx(`${mon.name} · ${recs.length} readings · found ${found.join(", ")}`, 13, { weight: 600 }));
    if (dev.n !== nm) kids.push(callout("caution", `The file has ${dev.n} MPPT${dev.n !== 1 ? "s" : ""}, the layout above has ${nm}`, "Pick the matching inverter and strings above so each MPPT lines up with the right column."));
    if (det.g === null) kids.push(callout("info", "No irradiance in the file", "Type the POA irradiance for the time you load into Conditions above - the expected values depend on it. The MPPT-to-MPPT comparison below works without it."));
    else if (det.g_kind === "ghi") kids.push(callout("caution", "Irradiance is horizontal (GHI), not plane-of-array", "GHI reads low in winter and high in summer compared with the tilted array - correct the irradiance value in Conditions if you know the POA."));
    const sel = (label, items, value, onchange) => h("div", { class: "field" }, h("label", null, label),
      h("select", { class: "input", onchange: (e) => onchange(+e.target.value) }, items.map((x, i) => h("option", { value: String(i), selected: i === value }, x))));
    const days = [...new Set(recs.map((r) => r.day))];
    const pickers = h("div", { class: "row wrap", style: { gap: "12px 16px", alignItems: "flex-end" } },
      det.devices.length > 1 ? sel("Device", det.devices.map((d) => d.name), mon.dev, (d) => { monSetDev(mon, d); monLoad(st, plan, mon.sel); render(); }) : null,
      days.length > 1 ? sel("Day", days, Math.max(0, days.indexOf(mon.day)), (d) => { mon.day = days[d]; render(); }) : null,
      h("div", { style: { paddingBottom: "6px" } }, tbtn("Load peak hour", "bolt", () => { monLoad(st, plan, MON.peakIndex(recs)); mon.day = recs[mon.sel].day; render(); })));
    kids.push(pickers);
    const cmp = MON.compare(recs, plan);
    const extra = [det.g !== null ? "W/m²" : null, dev.ac !== null ? "AC kW" : null].filter(Boolean);
    const cols = `minmax(64px, .8fr) repeat(${dev.n}, minmax(92px, 1fr)) minmax(64px, .8fr)` + extra.map(() => " minmax(64px, .8fr)").join("");
    const minW = 64 + dev.n * 92 + 64 * (1 + extra.length) + 8 * (dev.n + 1 + extra.length) + 20;
    const rowSt = { gridTemplateColumns: cols, minWidth: `${minW}px` };
    const timeOf = (r) => (r.t.startsWith(r.day) ? r.t.slice(r.day.length).trim() : r.t) || r.t;
    const headRow = h("div", { class: "pfrow head", style: rowSt }, h("div", null, "Time"), [...Array(dev.n)].map((_, k) => h("div", null, `MPPT ${k + 1}`)),
      h("div", null, "DC kW"), extra.map((x) => h("div", null, x)));
    const body = [];
    recs.forEach((r, j) => {
      if (r.day !== mon.day) return;
      const cr = cmp.rows[j];
      const cells = [...Array(dev.n)].map((_, k) => {
        const c = cr && k < cr.cells.length ? cr.cells[k] : null;
        const ci = c && c.si && c.si !== "ok" ? STATUS[c.si] : null, cv = c && c.sv && c.sv !== "ok" ? STATUS[c.sv] : null;
        return h("div", { class: "mcell" }, h("span", { style: { color: cv } }, r.v[k] === null ? "–" : `${PV.cf(r.v[k], 0)} V`),
          h("span", { style: { color: ci } }, r.i[k] === null ? "–" : `${PV.fx(r.i[k], 1)} A`));
      });
      body.push(h("button", { type: "button", class: "pfrow mrow" + (j === mon.sel ? " sel" : ""), style: rowSt, "aria-pressed": j === mon.sel ? "true" : "false",
        onclick: () => { monLoad(st, plan, j); render(); } },
        h("div", null, timeOf(r)), cells, h("div", null, PV.fx(r.p_kw, 1)),
        det.g !== null ? h("div", null, r.g === null ? "–" : PV.fx(r.g, 0)) : null, dev.ac !== null ? h("div", null, r.ac === null ? "–" : PV.fx(r.ac, 1)) : null));
    });
    kids.push(h("div", { class: "pftable hscroll" }, headRow, body));
    const cur = recs[mon.sel];
    kids.push(tx(cur ? `Loaded into the readings: ${cur.t}. Tap another row to load it.` : "Tap a row to load it into the readings.", 12, { color: "var(--muted)" }));
    kids.push(tx("Amber / red numbers: that MPPT's current per string (or voltage per module) is low compared with the other MPPTs at the same time.", 11.5, { color: "var(--muted)", italic: true }));
    if (nm >= 2) {
      const lines = cmp.summ.map((s) => { const t = MON.summText(s), col = s.status ? STATUS[s.status] : STATUS.info;
        return h("div", { class: "chk" }, icon(s.status ? STATUS_ICON[s.status] : "info", 18, col), h("div", { class: "col g2 grow" }, h("div", { class: "k" }, t.title), h("div", { class: "d" }, t.body))); });
      kids.push(sectionTitle(`MPPT comparison - all ${cmp.lit} daylight readings`, "fact_check"),
        tx(`Per-string current uses the layout above: ${plan.map(([n, s2], k) => `MPPT ${k + 1} = ${s2} string${s2 !== 1 ? "s" : ""} × ${n}`).join(" · ")}. If that doesn't match the site, fix the strings first.`, 12, { weight: 600 }),
        h("div", null, lines),
        tx("Compares each MPPT with the others at the same moment, so clouds and season cancel out. Only meaningful when the MPPTs share the same tilt and direction and the string counts above match the site.", 11.5, { color: "var(--muted)", italic: true }));
    }
  }
  return card(h("div", { class: "col g10" }, kids), { padding: 18 });
}
