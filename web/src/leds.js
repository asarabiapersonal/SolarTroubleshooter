/* LED decoders (mirror leds_view.py). Flash timing is CSS keyframes at the manual's on/off times:
   flash 500/1600 ms, slow 500/2000, fast 500/500 (SCA Table 4-1 / SC Table 5-1); blink/flicker illustrative. */

const PERIOD = { flash: 2100, slow: 2500, fast: 1000, blink: 1000, flicker: 240 };
const STATE_LABEL = { on: "On", off: "Off", flash: "Flash", slow: "Slow flash", fast: "Fast flash", blink: "Blinking", flicker: "Flicker", green: "Green", red: "Red" };
// a bi-colour LED lists its colour states in `colors` (state -> colour); those states show solid in that colour
const ledLook = (l, state) => (l.colors && l.colors[state] ? [l.colors[state], "on"] : [l.color, state]);
const LED_HEX = { green: "#2BD46B", red: "#FF3B3B", blue: "#3BA3FF", yellow: "#FFC233" };
const SE_COLS = ["green", "blue", "red"];
const SE_LINKS = { "Isolation or RCD problem": "/flow/se-iso", "Grid error": "/flow/se-grid", "Pairing failed": "/flow/se-opt" };
const GATEWAY = [
  { id: "app", label: "App Connect", color: "blue", states: { off: "BLE hardware error", blink: "No active connection", on: "Phone connected" } },
  { id: "rs485", label: "RS485 Device", color: "green", states: { off: "Found nothing", on: "Some devices found" } },
  { id: "ip", label: "IP Acknowledge", color: "green", states: { off: "Unable to connect to LAN router or 4G base station",
    blink: "Connected to router / base station, not yet to the target server", on: "Connected to the target server" } },
];

function ledDot(color, state, size) {
  const hex = LED_HEX[color];
  const st = { "--c": hex, "--g": alpha(hex, 0.67), "--s": (size || 18) + "px" };
  if (PERIOD[state]) st["--d"] = -(Date.now() % PERIOD[state]) + "ms"; // keep every LED in phase with the wall clock across redraws
  return h("span", { class: "led " + state, style: st, role: "img", "aria-label": `${color} LED ${STATE_LABEL[state] || state}` });
}
function stateSel(label, states, cur, onchange, order) {
  const keys = (order || Object.keys(states)).filter((k) => k in states);
  return h("div", { class: "col g8" }, label, seg(keys.map((k) => [k, STATE_LABEL[k]]), cur, onchange, { full: true }), h("div", { class: "st" }, states[cur]));
}
function verdictBox(kind, head, detail, link, extra) {
  const body = [tx(detail, 14)];
  if (extra) body.push(extra);
  if (link) body.push(h("div", null, tbtn(link.startsWith("/flow") ? "Open guide" : "Go to lookup", "arrow_forward", () => goRoute(link))));
  return callout(kind, head, h("div", { class: "col g8" }, body));
}

function diagnose(s) {
  if (s.power === "off") return ["caution", "No control power", "Display and LEDs are dark: PV is below the start-up threshold (normal at night) or not reaching the inverter. Check PV voltage and polarity.", "/flow/no-power"];
  if (s.fault === "on") return ["danger", "Fault (internal)", "Read the code: Main menu → History Record → Current Error, then look it up.", "/?tab=lookup&q=fault"];
  if (s.fault === "fast") return ["danger", "Protective action", "The inverter has tripped on a protection. Read the code on the LCD and look it up.", "/?tab=lookup"];
  if (s.grid === "flash") return ["caution", "Grid fault", "Grid voltage or frequency is outside the window. Check the utility side and AC terminations.", "/flow/grid"];
  if (s.fault === "slow") return ["caution", "Alarm active", "Inverter may still run. Read the alarm code (fans, sensors, SPD, comms) and look it up.", "/?tab=lookup"];
  if (s.run === "flash") return ["info", "Running - derated", "Feeding the grid at reduced power. Derate causes: low grid voltage, MPPT voltage out of range, or excessive temperature.", null];
  if (s.run === "off") return ["info", "Not grid-tied", "Powered but not generating: standby (PV below start-up conditions), counting down the reconnect delay (default 300 s), or switched OFF from the keypad.", null];
  if (s.grid === "off") return ["caution", "Unusual combination", "GRID off while RUN is on is not a listed state - re-check the LEDs.", null];
  return ["ok", "Normal operation", "Grid-tied and generating, grid normal, no faults.", null];
}
const seMatch = (row, st) => SE_COLS.every((c, i) => row[i + 1] === "*" || row[i + 1] === st[c]);
function seDecode(t, st, mode) {
  if (mode === "p2s") {
    for (const row of t.error_type) if (seMatch(row, st))
      return [row[0] === "Arc detected" ? "danger" : "caution", "Error type: " + row[0], "Read the exact code in SetApp (Status) and look it up.", SE_LINKS[row[0]] || "/?tab=lookup&q=solaredge"];
    for (const row of t.production) if (seMatch(row, st)) return ["ok", "Production: " + row[0], "No error - LEDs show output for 5 s after pressing P.", null];
    return ["caution", "Combination not in the published tables", "Re-check the LEDs during the 5 s after releasing P.", null];
  }
  const n = t.normal;
  for (const row of n.slice(3, 5)) if (seMatch(row, st))
    return ["info", row[0], row[0].includes("Pairing") ? "Wait for it to finish." : "Inverter is rebooting or applying settings.", null];
  if (st.red !== "off") return ["danger", "Error present", "Move the switch to P for 2 s and release, then read the error-type pattern (set the mode above to 'After P for 2 s').", null];
  for (const row of n.slice(0, 3)) if (seMatch(row, st)) {
    const detail = { "Producing": "Normal operation.",
      "AC connected, not producing": "Also shown when optimizers aren't paired or the switch is OFF (safe DC). Check the switch position and pairing.",
      "Night mode / wake-up": "Normal at dawn/dusk; during wake-up after a restart." }[row[0]];
    return [row[0] === "Producing" ? "ok" : "info", row[0], detail, row[0].startsWith("AC connected") ? "/flow/se-opt" : null];
  }
  return ["caution", "No green indication", "Check AC power to the inverter and the P/1/0 switch position (exact 'no AC' pattern isn't in the sources used).", st.blue === "off" ? "/flow/se-comm" : null];
}

function cpsPanel() {
  const L = PK.leds, s = S.led;
  const [kind, head, detail, link] = diagnose(s);
  const face = h("div", { class: "face dark" },
    h("div", { class: "row", style: { gap: "20px" } },
      h("div", { class: "ledlist" }, L.leds.map((l) => h("div", { class: "row" }, ledDot(l.color, s[l.id]), l.label))),
      h("div", { class: "lcd" }, h("div", { class: "a" }, head.toUpperCase()), h("div", { class: "b" }, "Chint Power System"))),
    h("div", { class: "keys" }, ["ESC", "▲", "▼", "ENT"].map((k) => h("span", null, k))));
  const sels = L.leds.map((l) => stateSel(h("div", { class: "lb" }, l.label), l.states, s[l.id], (v) => { s[l.id] = v; render(); }, ["off", "on", "flash", "slow", "fast"]));
  return card(h("div", { class: "col g16" },
    sectionTitle("Inverter LED panel", "lightbulb"),
    tx("Set each LED to match what you see. Flash timing below matches the manual exactly.", 13, { color: "var(--muted)" }),
    h("div", { class: "ledgrid" }, face, verdictBox(kind, head, detail, link)),
    h("div", { class: "selgrid" }, sels),
    tx(L.derate_note, 12, { color: "var(--muted)", italic: true }),
    citeBox(`${PK.cite(L.src.sca)}   |   ${PK.cite(L.src.sc)}`)), { padding: 20 });
}
function gatewayPanel() {
  const g = S.gw;
  const rows = GATEWAY.map((x) => stateSel(h("div", { class: "row lb", style: { gap: "10px" } }, ledDot(x.color, g[x.id], 16), x.label), x.states, g[x.id],
    (v) => { g[x.id] = v; render(); }, ["off", "blink", "on"]));
  return card(h("div", { class: "col" }, sectionTitle("FlexOM gateway LEDs", "router"), h("div", { class: "selgrid three" }, rows),
    h("div", null, tbtn("Monitoring / RS485 guide", "arrow_forward", () => goRoute("/flow/rs485"))),
    citeBox(PK.cite({ doc: "flexom", sec: "5 LED Indicators", table: "§5 LED Indicators", page: 39 }))), { padding: 20 });
}
function sePanel() {
  const t = PK.leds.se, st = S.seLed, mode = S.seMode;
  const names = { green: ["Green", "Power / production"], blue: ["Blue", "Communication"], red: ["Red", "Error"] };
  const [kind, head, detail, link] = seDecode(t, st, mode);
  const pos = mode === "p2s" ? "P" : "1";
  const face = h("div", { class: "face light", style: { "--lg": "26px" } }, h("div", { class: "fl" }, "SolarEdge (SetApp)"),
    h("div", { class: "lrow" }, SE_COLS.map((c) => h("div", { class: "lcell" }, ledDot(c, st[c], 22), names[c][0]))),
    h("div", { class: "sw" }, ["P", "1", "0"].map((x) => h("span", { class: x === pos ? "on" : null }, x))));
  const extra = mode === "normal" && st.red === "off" ? tx("Blue: " + (st.blue === "on" ? "communicating with the monitoring platform (S_OK)." : "not communicating - check Monitoring Communication."), 13, { color: "var(--muted)" }) : null;
  const sels = SE_COLS.map((c) => h("div", { class: "col g8" }, h("div", { class: "lb" }, `${names[c][0]} - ${names[c][1]}`),
    seg(["off", "on", "blink", "flicker"].map((k) => [k, STATE_LABEL[k]]), st[c], (v) => { st[c] = v; render(); }, { full: true })));
  return card(h("div", { class: "col g16" },
    sectionTitle("SolarEdge inverter LEDs", "lightbulb"),
    tx("Pick what the LEDs are doing. After an error, move the switch to P for 2 s and release - the LEDs then show the error type (or the production level) for 5 s.", 13, { color: "var(--muted)" }),
    h("div", { class: "hscroll" }, seg([["normal", "Switch ON (normal)"], ["p2s", "After P for 2 s"]], mode, (v) => { S.seMode = v; render(); })),
    h("div", { class: "ledgrid se" }, face, verdictBox(kind, head, detail, link, extra)),
    h("div", { class: "selgrid lg3" }, sels),
    bullets(t.notes, 13),
    tx("Blink / flicker speeds in this animation are illustrative - SolarEdge doesn't publish rates.", 12, { color: "var(--muted)", italic: true }),
    citeBox(`${PK.cite(t.src)}   |   ${PK.cite({ doc: "se_syn", sec: "LED indications", page: null })}`)), { padding: 20 });
}
function decodePanel(pn, st) {
  for (const r of pn.rules) if (Object.entries(r.when).every(([k, v]) => v.includes(st[k]))) return r;
  return pn.rules[pn.rules.length - 1];
}
function rulePanel(pn) {
  const st = S.panel[pn.id] || (S.panel[pn.id] = Object.assign({}, pn.default));
  const r = decodePanel(pn, st);
  const face = h("div", { class: "face light", style: { "--lg": pn.leds.length > 3 ? "22px" : "30px" } }, h("div", { class: "fl" }, pn.face),
    h("div", { class: "lrow" }, pn.leds.map((l) => h("div", { class: "lcell" }, ledDot(...ledLook(l, st[l.id]), 22), l.label))));
  const sels = pn.leds.map((l) => stateSel(h("div", { class: "lb" }, l.label), l.states, st[l.id], (v) => { st[l.id] = v; render(); }));
  return card(h("div", { class: "col g16" },
    sectionTitle(pn.title, "lightbulb"), tx("Set each LED to match what you see.", 13, { color: "var(--muted)" }),
    h("div", { class: "ledgrid" }, face, verdictBox(r.kind, r.head, r.detail, r.link || null)),
    h("div", { class: "selgrid" }, sels),
    (pn.notes || []).map((n) => tx(n, 12, { color: "var(--muted)", italic: true })),
    citeBox(PK.cite(pn.src))), { padding: 20 });
}
function ledsTab() {
  const by = { cps: [], se: [] };
  if (matchSel(["sca", "sc", "sca2328"])) by.cps.push(cpsPanel());
  if (matchSel(["se1", "se3", "sesyn"]) && PK.leds.se) by.se.push(sePanel());
  if (matchSel(["flexom"])) by.cps.push(gatewayPanel());
  for (const pn of PK.leds.panels || []) if (matchSel(pn.models)) (by[pn.brand] = by[pn.brand] || []).push(rulePanel(pn));
  const groups = BRANDS.filter((b) => by[b[0]] && by[b[0]].length).map((b) => [b[0], by[b[0]]]);
  const out = [brandJump(groups, "panels")];
  groups.forEach(([b, bl], i) => { out.push(brandHeader(b, null, { first: i === 0 })); out.push(...bl); });
  if (!groups.length) out.push(callout("info", "No LED panels for this filter", "Pick another manufacturer or 'All'."));
  return page(out.filter(Boolean), 1100);
}
