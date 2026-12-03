/* screens: app shell + home tabs (mirror src/cps/app.py and screens.py) */

const TABS = [
  ["lookup", "Lookup", "search"], ["guides", "Guides", "route"], ["leds", "LEDs", "lightbulb"], ["models3d", "3D", "view_in_ar"],
  ["strings", "Strings", "solar_power"], ["ref", "Reference", "menu_book"], ["settings", "Settings", "settings"],
];
const SAFETY = {
  cps: ["/flow/safe-shutdown", "CPS: safe shutdown under a fault", "Record code → OFF → AC → MPPT current < 30 A → DC"],
  se: ["/flow/se-off", "SolarEdge: safe shutdown", "Switch to 0 → VDC < 30 V → DCD OFF → AC OFF"],
  sol: ["/flow/sol-off", "Solectria: safe shutdown", "Record code → OFF → AC → DC → wait 5 min → verify 0 V"],
};
const SAFETY_MODELS = { cps: ["sca", "sc"], se: ["se1", "se3", "sesyn"], sol: ["pvi", "xgi1000", "xgi1500"] };

const visibleTabs = () => TABS.filter((t) => t[0] !== "strings" || settings.strings_on);   // Strings stays hidden until switched on
function setSetting(key, v) {
  settings[key] = v; saveSettings();
  if (key === "theme") applyTheme();
  if (key === "temp_unit") PK = new Pack(PK.raw, PK.source);   // re-render manual text in the new unit
  if (key === "strings_on" && !v && settings.tab === "strings") settings.tab = "settings";
  render();
}
function setTab(t) {
  if (t === settings.tab) return;
  S.scroll["home:" + settings.tab] = window.scrollY;
  settings.tab = t; saveSettings(); render();
  window.scrollTo(0, S.scroll["home:" + t] || 0);
}
const logo = (size) => h("div", { class: "logo", style: { width: size + "px", height: size + "px", borderRadius: size * 0.28 + "px" } }, icon("solar_power", Math.round(size * 0.55)));

function modeToggle() {
  return seg([["quick", "Quick", "bolt"], ["detailed", "Detailed", "menu_book"]], settings.mode, (v) => setSetting("mode", v));
}
function modelChips() {
  const present = new Set(PK.modelList.map((m) => m.brand));
  const sel = currentModel();
  const chip = (v, label) => h("button", { type: "button", class: "mchip" + (sel === v ? " on" : ""), onclick: () => setSetting("model", v) }, label);
  const items = [chip("all", "All"), h("span", { class: "vbar" })];
  for (const b of INVERTER_BRANDS) if (present.has(b)) items.push(chip("brand:" + b, BRAND_SHORT[b]));
  const rsd = RSD_BRANDS.filter((b) => present.has(b));
  if (rsd.length) { items.push(h("span", { class: "vbar" }), h("span", { class: "lbl" }, "RSD")); rsd.forEach((b) => items.push(chip("brand:" + b, BRAND_SHORT[b]))); }
  const mon = MON_BRANDS.filter((b) => present.has(b));
  if (mon.length) { items.push(h("span", { class: "vbar" }), h("span", { class: "lbl" }, "Monitoring")); mon.forEach((b) => items.push(chip("brand:" + b, BRAND_SHORT[b]))); }
  return h("div", { class: "mchips hscroll" }, items);
}
function header() {
  const rows = [h("div", { class: "hdr-top" }, logo(34),
    h("div", { class: "titles grow" }, h("h1", null, "Inverter Troubleshooter"),
      h("div", { class: "sub" }, `Commercial inverters & rapid shutdown · offline field guide · data v${PK.version}`)), modeToggle())];
  if (["lookup", "guides", "ref", "leds"].includes(settings.tab)) rows.push(modelChips());
  return h("header", { class: "hdr" }, h("div", { class: "shell" }, rows));
}
function navItems(cls) {
  return visibleTabs().map(([id, label, ic]) => h("button", { type: "button", class: "nav-i" + (settings.tab === id ? " on" : ""), onclick: () => setTab(id),
    "aria-current": settings.tab === id ? "page" : null }, h("span", { class: "pillbg" }, icon(id === "lookup" && settings.tab === id ? "manage_search" : ic, 24)), h("span", { class: "lb" }, label)));
}
const rail = () => h("nav", { class: "rail", "aria-label": "Sections" }, logo(40), navItems());
const bottomNav = () => h("nav", { class: "bnav", "aria-label": "Sections" }, navItems());

function appBar(title, o) {
  o = o || {};
  return h("header", { class: "appbar" }, h("div", { class: "bar" },
    h("button", { class: "ibtn ink", type: "button", title: "Back", "aria-label": "Back", onclick: back }, icon("arrow_back", 24)),
    h("div", { class: "t" + (o.mono ? " mono" : "") }, title), o.actions || null));
}
const page = (kids, maxw) => h("div", { class: "shell page", style: { "--maxw": (maxw || 1280) + "px" } }, h("div", { class: "col" }, kids));

// ================================================================= LOOKUP
function safetyCard(b) {
  const [route, title, sub] = SAFETY[b];
  return card(h("div", { class: "row", style: { gap: "14px" } }, iconTile("health_and_safety", "#FFFFFF", "#C2410C", 40, 22),
    h("div", { class: "col g2 grow" }, tx(title, 15, { weight: 700 }), tx(sub, 13, { color: "var(--muted)" })), icon("chevron_right", 24, "var(--muted)")),
  { padding: 12, onclick: () => goRoute(route) });
}
function faultCard(f) {
  const tags = [typeBadge(f.type, false, 11), ...modelsShort(f.models).map(modelTag)];
  if (f.flow) tags.push(pill("Guide", PRIMARY(), "var(--primary-12)", "route", 11));
  let alias = f.alias || "";
  if ([norm(f.code), norm(f.title)].includes(norm(alias))) alias = "";
  return card([
    h("div", { class: "col g2" }, h("div", { class: "code mono clamp1" }, f.code), h("div", { class: "alias clamp1" }, alias)),
    h("div", { class: "ttl clamp2", style: { marginTop: "8px" } }, f.title),
    h("div", { class: "tags", style: { marginTop: "8px" } }, tags),
  ], { stripe: typeColor(f.type), padding: 14, onclick: () => openRoute("/fault/" + f.id), cls: "fcard" });
}
function lookupTab() {
  const results = h("div", { class: "col" });
  const count = h("span", { class: "muted", style: { fontSize: "12px" } });
  function refresh() {
    const res = PK.search(S.query, currentModel(), S.type);
    count.textContent = `${res.length} result${res.length !== 1 ? "s" : ""}`;
    const groups = groupByBrand(res);
    const out = [brandJump(groups, "codes")];
    groups.forEach(([b, items], i) => {
      out.push(brandHeader(b, `${items.length} code${items.length !== 1 ? "s" : ""}`, { first: i === 0 }));
      if (SAFETY[b] && matchSel(SAFETY_MODELS[b])) out.push(h("div", { class: "grid two" }, safetyCard(b)));
      out.push(h("div", { class: "grid three" }, items.map(faultCard)));
    });
    if (!res.length) {
      const m = settings.model;
      out.push(callout("info", "Nothing found", PK.models[m] && !PK.models[m].has_faults
        ? "No fault codes are mapped for this model yet - add its manual to the data pack."
        : "No matches. Try a number (e.g. 90), an LCD message, or a symptom like 'fan'."));
      out.push(h("div", { class: "grid two" }, Object.keys(SAFETY).filter((b) => matchSel(SAFETY_MODELS[b])).map(safetyCard)));
    }
    setKids(results, out);
  }
  const input = h("input", { class: "input", type: "search", value: S.query, placeholder: "Code, LCD message or symptom - e.g. 0090, IsolationErr, fan",
    autocomplete: "off", autocapitalize: "off", autocorrect: "off", spellcheck: "false", enterkeyhint: "search", "aria-label": "Search fault codes",
    oninput: (e) => { S.query = e.target.value; refresh(); }, onkeydown: (e) => { if (e.key === "Enter") e.target.blur(); } });
  const search = h("div", { class: "search" }, icon("search", 22), input,
    h("button", { class: "clear", type: "button", title: "Clear", "aria-label": "Clear search", onclick: () => { input.value = ""; S.query = ""; refresh(); input.focus(); } }, icon("close", 18)));
  const present = new Set(PK.faultList.filter((f) => matchSel(f.models)).map((f) => f.type));
  const typeChip = (t) => {
    const on = S.type === t, col = t === "all" ? PRIMARY() : typeColor(t);
    return h("button", { type: "button", class: "chip" + (on ? " on" : ""), style: { "--chon": alpha(col, 0.16), "--chc": col, "--chg": alpha(col, 0.25) },
      onclick: () => { S.type = t; render(); } }, t !== "all" ? chipDot(col, 8) : null, t === "all" ? "All types" : TYPE_LABEL[t]);
  };
  refresh();
  if (matchMedia("(pointer: fine)").matches && !S.query && window.self === window.top) setTimeout(() => input.focus({ preventScroll: true }), 0);   // embedded frames may not steal focus
  return page([installBanner(), search, h("div", { class: "row hscroll" }, [typeChip("all"), ...TYPE_ORDER.filter((t) => present.has(t)).map(typeChip)]),
    h("div", { class: "row", style: { justifyContent: "space-between" } }, sectionTitle("Fault codes & symptoms"), count), results]);
}

// ================================================================= GUIDES
function flowCard(fl, featured, showBrand) {
  const ic = FLOW_ICONS[fl.icon] || "route";
  let icol, tint;
  if (featured) { icol = "#FFFFFF"; tint = "#C2410C"; }
  else if (fl.category === "commission") { icol = "#0E7C66"; tint = alpha("#0E7C66", 0.14); }
  else { icol = PRIMARY(); tint = "var(--primary-12)"; }
  const tags = [showBrand ? brandTag(fl.models) : null, ...modelsShort(fl.models).map(modelTag)];
  return card([
    h("div", { class: "row", style: { gap: "12px" } }, iconTile(ic, icol, tint),
      h("div", { class: "col g2 grow" }, tx(fl.title, 16, { weight: 700, cls: "clamp2" }), tx(PK.cite(fl.src), 12, { color: "var(--muted)", cls: "clamp1" }))),
    h("div", { class: "clamp2 muted", style: { fontSize: "14px", height: "2.7em", marginTop: "10px" } }, fl.summary),
    h("div", { class: "tags", style: { marginTop: "10px" } }, tags),
  ], { border: featured ? "#C2410C" : null, onclick: () => goRoute("/flow/" + fl.id) });
}
function guidesTab() {
  const flows = PK.flowList.filter((f) => matchSel(f.models));
  const cats = [["safety", "Safety first", "health_and_safety", "#C2410C"], ["troubleshoot", "Guided troubleshooting", "route", null], ["commission", "Commissioning", "fact_check", "#0E7C66"]];
  const top = [];
  if (settings.mode === "detailed") top.push(callout("info", "How guides work", "Each step shows the manual or SolarEdge document it comes from. Answer the question or confirm the action to move on; your path is kept so you can step back."));
  const groups = groupByBrand(flows);
  top.push(brandJump(groups, "guides"));
  groups.forEach(([b, items], i) => {
    top.push(brandHeader(b, `${items.length} guide${items.length !== 1 ? "s" : ""}`, { first: i === 0 }));
    for (const [cat, title, ic, color] of cats) {
      const sub = items.filter((f) => (f.category || "troubleshoot") === cat);
      if (sub.length) top.push(h("div", { style: { paddingTop: "4px" } }, sectionTitle(title, ic, color)), h("div", { class: "grid " + (cat === "safety" ? "two" : "three") }, sub.map((f) => flowCard(f, cat === "safety"))));
    }
  });
  if (!flows.length) top.push(callout("info", "No guides for this filter", "Pick another manufacturer or 'All'."));
  return page(top.filter(Boolean));
}

// ================================================================= REFERENCE
function specCard(m) {
  const doc = PK.docs[m.doc] || {};
  const col = BRAND_COLOR[m.brand || "cps"];
  return card(h("div", { class: "col g12" },
    h("div", { class: "row top", style: { gap: "12px" } }, iconTile("solar_power", col, alpha(col, 0.12)),
      h("div", { class: "col g4 grow" }, tx(m.name, 17, { weight: 700 }), tx(`${doc.title} · ${doc.rev}`, 12, { color: "var(--muted)" }))),
    h("div", null, m.specs.map(([k, v], i) => h("div", { class: "specrow" + (i % 2 ? " z" : "") }, h("div", { class: "k" }, k), h("div", { class: "v sel" }, v)))),
    tx(m.spec_note, 12, { color: "var(--muted)", italic: true })));
}
function articleCard(a) {
  const col = BRAND_COLOR[a.brand];
  return card([h("div", { class: "row", style: { gap: "12px" } }, iconTile(ARTICLE_ICON[a.section] || "hub", col, alpha(col, 0.13)), tx(a.title, 16, { weight: 700, cls: "grow clamp2" })),
    h("div", { class: "clamp2 muted", style: { fontSize: "14px", marginTop: "10px", height: "2.7em" } }, a.summary)], { onclick: () => openRoute("/article/" + a.id) });
}
const REF_ARTICLE_INTRO = {
  install: ["Installation essentials", "Clearances, cable sizes, torques, fusing, grid rules and comms wiring pulled from each installation manual, with page references."],
  comms: ["Communications & third-party monitoring", "How each brand talks to its own cloud, how a SCADA or data logger can read it in parallel, and the network settings to give site IT."],
  info: ["Useful info", "Datasheets, drawings, register maps and application notes - helpful for troubleshooting and installation, but not part of the manuals."],
};
const ARTICLE_ICON = { install: "straighten", comms: "hub", info: "lightbulb" };
function refTab() {
  const sec = S.refSec;
  const segs = seg([["specs", "Specs", "tune"], ["commission", "Commissioning", "fact_check"], ["install", "Install", "straighten"], ["comms", "Comms", "hub"], ["info", "Useful info", "lightbulb"]], sec, (v) => { S.refSec = v; render(); });
  const out = [h("div", { class: "hscroll" }, segs)];
  let groups, unit, word, body;
  if (sec === "specs") {
    groups = groupByBrand(PK.modelList.filter((m) => matchSel([m.id])), (m) => [m.id]); unit = "models"; word = "model";
    body = (g) => g.map(specCard);
  } else if (sec === "commission") {
    out.push(callout("info", "Commissioning checklists", "Step-by-step start-up for each product, with the expected readings to confirm before you move on. Each step cites its manual page or SolarEdge document."));
    groups = groupByBrand(PK.flowList.filter((f) => f.category === "commission" && matchSel(f.models))); unit = "checklists"; word = "checklist";
    body = (g) => [h("div", { class: "grid two" }, g.map((f) => flowCard(f)))];
  } else {
    const [head, text] = REF_ARTICLE_INTRO[sec] || REF_ARTICLE_INTRO.comms;
    out.push(callout("info", head, text));
    groups = groupByBrand(PK.articleList.filter((a) => (a.section || "comms") === sec && matchSel(a.models))); unit = "topics"; word = "topic";
    body = (g) => [h("div", { class: "grid two" }, g.map(articleCard))];
  }
  out.push(brandJump(groups, unit));
  groups.forEach(([b, g], i) => { out.push(brandHeader(b, `${g.length} ${g.length === 1 ? word : unit}`, { first: i === 0 })); out.push(...body(g)); });
  if (!groups.length) out.push(callout("info", "Nothing for this filter", "Pick another manufacturer or 'All'."));
  return page(out.filter(Boolean), 1100);
}

// ================================================================= OFFLINE / INSTALL
const isStandalone = () => matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
const IS_IOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
const onSite = () => USE_SW && location.protocol.startsWith("http");     // the hosted (GitHub Pages) copy
function downloadLinks() {
  const a = (href, label, ic) => h("a", { class: "obtn", href, download: "", title: href }, icon(ic, 18), label);
  return h("div", { class: "row wrap", style: { gap: "10px" } }, a("Inverter-Troubleshooter.html", "Offline file (.html)", "download"),
    a("Inverter-Troubleshooter-web.zip", "Everything (.zip)", "download"));
}
function installAction() {
  if (S.installPrompt) return button("Install app", () => { const p = S.installPrompt; S.installPrompt = null; p.prompt(); (p.userChoice || Promise.resolve()).then(() => render()); }, { icon: "install_mobile", small: true });
  return null;
}
function offlineOptions() {
  if (onSite()) {
    const how = isStandalone() ? "Installed - opens offline from your home screen."
      : IS_IOS ? "iPhone / iPad: in Safari tap Share, then 'Add to Home Screen'. It then opens offline like an app."
        : S.installPrompt ? "Install it to open offline like an app:" : "Use your browser's 'Install app' / 'Add to Home screen' option to open it offline.";
    return h("div", { class: "col g10" }, tx(how, 14), installAction(),
      tx("Or keep a copy - one file that opens in any browser with no connection (PC, Android, USB stick):", 13, { color: "var(--muted)" }), downloadLinks());
  }
  if (!SITE_URL) return null;
  return h("div", { class: "col g4" }, tx("Latest version, phone install and offline downloads:", 13, { color: "var(--muted)" }),
    h("a", { class: "docl", href: SITE_URL, target: "_blank", rel: "noopener" }, icon("open_in_new", 18), h("span", null, SITE_URL)));
}
function installBanner() { // top of Lookup on the hosted site, until installed or dismissed
  if (!onSite() || isStandalone() || store.get("install_dismissed", false)) return null;
  const close = h("button", { class: "ibtn", type: "button", title: "Dismiss", "aria-label": "Dismiss", onclick: () => { store.set("install_dismissed", true); render(); } }, icon("close", 20));
  const body = IS_IOS ? "In Safari tap Share, then 'Add to Home Screen' - it then works with no signal."
    : S.installPrompt ? "Install it and it works with no signal." : "Install it from your browser menu, or download the offline file in Settings.";
  const el = callout("info", "Use it offline in the field", h("div", { class: "col g8" }, tx(body, 14), installAction()));
  el.appendChild(close);
  return el;
}

// ================================================================= SETTINGS
function settingsTab() {
  const row = (label, ctrl, sub) => h("div", { class: "srow" }, h("div", { class: "col g2" }, h("div", { class: "l" }, label), sub ? tx(sub, 12, { color: "var(--muted)" }) : null), h("div", null, ctrl));
  const field = (key, label, hint, type) => h("div", { class: "field" }, h("label", null, label),
    h("input", { class: "input", type: type || "text", value: settings[key], placeholder: hint, autocomplete: "off", autocapitalize: "off", spellcheck: "false",
      onchange: (e) => { settings[key] = e.target.value.trim(); saveSettings(); } }));
  const status = tx(`Data pack v${PK.version} (${PK.source})`, 13, { color: "var(--muted)" });
  const urlField = field("update_url", "Update URL (optional)", "https://…/pack.json", "url");
  async function check() {
    settings.update_url = urlField.querySelector("input").value.trim(); saveSettings();
    if (!settings.update_url) { toast("Enter an update URL first"); return; }
    status.textContent = "Checking…";
    let ok, msg;
    try { [ok, msg] = await fetchUpdate(settings.update_url); }
    catch (e) { ok = false; msg = "Update failed: " + (e && e.message ? e.message : e) + (location.protocol === "file:" ? " (the host must allow cross-origin requests, e.g. raw.githubusercontent.com)" : ""); }
    status.textContent = msg; toast(msg);
    if (ok) render();
  }
  const resetBtn = PK.source === "downloaded" ? button("Use bundled pack", () => { store.set("pack", null); PK = loadPack(); toast(`Back to bundled data pack v${PK.version}`); render(); }, { primary: false, icon: "undo", small: true }) : null;

  const docs = [];
  const present = BRANDS.map((b) => b[0]).filter((b) => Object.values(PK.docs).some((d) => (d.brand || "cps") === b));
  present.forEach((brand, i) => {
    const ds = Object.values(PK.docs).filter((d) => (d.brand || "cps") === brand);
    docs.push(brandHeader(brand, `${ds.length} documents`, { filter: false, first: i === 0, sub: PK.modelList.filter((m) => m.brand === brand).map((m) => m.short).join(" · ") }));
    docs.push(tx(brand === "cps" ? "From your Manuals folder" : "Online documents (links open in browser)", 12, { color: "var(--muted)", italic: true }));
    for (const d of ds) docs.push(d.url ? h("a", { class: "docl", href: d.url, target: "_blank", rel: "noopener", title: d.url }, icon("open_in_new", 18), h("span", null, `${d.title} - ${d.rev}`))
      : h("div", { class: "docl" }, icon("description", 18, "var(--muted)"), h("span", null, `${d.title} - ${d.rev}`)));
  });
  const where = location.protocol === "file:" ? "Opened from a file on this device - works with no connection."
    : isStandalone() ? "Installed as an app - works offline."
      : MEM_ROUTE ? "Preview inside Claude." : "Opened from the web site.";
  return page([
    card(h("div", { class: "col g16" }, sectionTitle("Display", "tune"),
      row("Theme", seg([["system", "System"], ["light", "Light"], ["dark", "Dark"]], settings.theme, (v) => setSetting("theme", v)), "Light is easiest to read in direct sun."),
      row("Default detail level", seg([["quick", "Quick"], ["detailed", "Detailed"]], settings.mode, (v) => setSetting("mode", v)), "Quick: short steps. Detailed: causes, full manual text, background."),
      row("Temperature", seg([["F", "°F"], ["C", "°C"]], settings.temp_unit, (v) => setSetting("temp_unit", v)), "In °F the manual's original °C value is kept in brackets."))),
    card(h("div", { class: "col g12" }, sectionTitle("Features in testing", "warning_amber", S.dark ? "#F0B33B" : "#A35F00"),
      h("div", { class: "srow" }, h("div", { class: "col g2" }, h("div", { class: "l" }, "Strings sizing tool"),
        tx("Sizes PV strings for 2-3 MPPT string inverters and draws the wiring. Not yet field-tested - check every result against the datasheets, the NEC and the AHJ before you rely on it.", 12, { color: "var(--muted)" })),
        h("label", { class: "row", style: { gap: "10px", cursor: "pointer", fontSize: "14px", fontWeight: 600 } },
          h("span", { class: "switch" }, h("input", { type: "checkbox", checked: settings.strings_on, "aria-label": "Show the Strings tab",
            onchange: (e) => { setSetting("strings_on", e.target.checked); toast(e.target.checked ? "Strings tab turned on - it needs further testing" : "Strings tab hidden"); } }), h("span")),
          settings.strings_on ? "Shown (testing)" : "Off"))
    )),
    card(h("div", { class: "col g12" }, sectionTitle("Updates & info requests", "system_update_alt"),
      tx("The app runs fully offline. If you host a newer pack.json (e.g. on GitHub with an https raw link), it can be pulled in here. The bundled pack is kept as a fallback.", 13, { color: "var(--muted)" }),
      urlField, h("div", { class: "row wrap", style: { gap: "14px" } }, button("Check for update", check, { icon: "system_update_alt", small: true }), resetBtn, status),
      h("hr", { style: { border: 0, borderTop: "1px solid var(--line)", margin: "4px 0", width: "100%" } }),
      field("support_email", "Info-request email", "Where 'Request info' sends", "email"), field("tech_name", "Your name (added to requests)", "Optional"))),
    card(h("div", { class: "col g10" }, sectionTitle("This device", "install_mobile"), tx(where, 14), offlineOptions(),
      tx("Settings and any downloaded data pack are kept in this browser only.", 12, { color: "var(--muted)" }))),
    card(h("div", { class: "col g10" }, sectionTitle("Source documents", "menu_book"), docs,
      callout("caution", "Use with the manual", "Steps are condensed from the CPS manuals and the SolarEdge, Solectria, Tigo and APsmart documents listed above, with page or section references. Text marked 'Background' is explanatory and not from the manufacturer. Always follow site safety rules, NFPA 70E, and the current manufacturer documentation."))),
  ], 900);
}
