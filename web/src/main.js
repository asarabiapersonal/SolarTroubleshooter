/* main: theme, navigation, rendering, start-up */

const mqDark = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : { matches: false };
let HOST_THEME = document.documentElement.getAttribute("data-theme");   // set by an embedding viewer, if any
function applyTheme() {
  const t = settings.theme;
  const sys = HOST_THEME === "dark" || HOST_THEME === "light" ? HOST_THEME === "dark" : mqDark.matches;
  S.dark = t === "dark" || (t === "system" && sys);
  const root = document.documentElement;
  S.appliedTheme = S.dark ? "dark" : "light";
  root.dataset.theme = S.appliedTheme;
  root.style.setProperty("--bg-image", `url("${S.dark ? BG.dark : BG.light}")`);
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", S.dark ? "#09101A" : "#EEF2F7");
}
if (mqDark.addEventListener) mqDark.addEventListener("change", () => { if (settings.theme === "system") render(); });
if (window.MutationObserver) new MutationObserver(() => {   // the viewer switched light/dark on our root element
  const v = document.documentElement.getAttribute("data-theme");
  if (v !== S.appliedTheme) { HOST_THEME = v; if (settings.theme === "system") render(); else applyTheme(); }
}).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

// ------------------------------------------------------------------ navigation
// S.stack mirrors the in-app history so the Back button can use history.back() (keeps the browser / Android back
// button in step) and falls back to the parent screen when the page was opened straight on a detail link.
const curRaw = () => getRoute();
const scrollKey = (raw) => { const p = raw.split("?")[0]; return p === "/" || p === "" ? "home:" + settings.tab : raw; };
function openRoute(route) { S.scroll[scrollKey(curRaw())] = window.scrollY; setRoute(route); }
function goRoute(route) { // in-app links: "/?tab=lookup&q=fault" (home tab + search) or "/flow/<id>" (fresh guide)
  if (route.startsWith("/?")) {
    const q = {};
    route.slice(2).split("&").forEach((kv) => { const [k, v] = kv.split("="); q[k] = decodeURIComponent(v || ""); });
    if (q.tab && visibleTabs().some((x) => x[0] === q.tab)) settings.tab = q.tab;
    if (q.model) settings.model = q.model;
    S.query = q.q || ""; S.type = "all"; saveSettings();
    if (curRaw().split("?")[0] === "/") { render(); window.scrollTo(0, 0); }
    else { S.scroll["home:" + settings.tab] = 0; setRoute("/"); }
    return;
  }
  delete S.flowPaths[route.split("/").pop()];
  openRoute(route);
}
function back() {
  if (S.stack.length > 1) { if (MEM_ROUTE) setRoute(S.stack[S.stack.length - 2]); else history.back(); return; }
  const up = parseRoute().parts.slice(0, -2);   // opened straight on a detail link: go to its parent screen
  setRoute("/" + up.join("/"), true);
}
function onHashChange() {
  const raw = curRaw();
  const prev = S.stack[S.stack.length - 1];
  if (S.stack.length >= 2 && S.stack[S.stack.length - 2] === raw) S.stack.pop();
  else if (raw !== prev) S.stack.push(raw);
  if (prev) S.scroll[scrollKey(prev)] = S.lastY;
  render();
  window.scrollTo(0, S.scroll[scrollKey(raw)] || 0);
}
if (!MEM_ROUTE) window.addEventListener("hashchange", onHashChange);
window.addEventListener("scroll", () => { S.lastY = window.scrollY; }, { passive: true });
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && parseRoute().parts.length >= 2 && !(e.target && /INPUT|SELECT|TEXTAREA/.test(e.target.tagName))) back();
});

// ------------------------------------------------------------------ query parameters (deep links / tests) - once per route
function applyQuery(q) {
  if (q.strings === "1" || q.strings === "0") settings.strings_on = q.strings === "1";
  if ((q.units === "F" || q.units === "C") && q.units !== settings.temp_unit) { settings.temp_unit = q.units; PK = new Pack(PK.raw, PK.source); }
  if (q.tab) { const t = q.tab === "specs" ? "ref" : q.tab; if (visibleTabs().some((x) => x[0] === t)) settings.tab = t; }
  if (["specs", "commission", "install", "comms", "info"].includes(q.sec)) S.refSec = q.sec;
  if (q.mode === "quick" || q.mode === "detailed") settings.mode = q.mode;
  if (["system", "light", "dark"].includes(q.theme)) settings.theme = q.theme;
  if (q.model) settings.model = q.model;
  if ("q" in q) S.query = q.q;
  if (q.type && (q.type === "all" || TYPE_LABEL[q.type])) S.type = q.type;
  if (q.leds) for (const kv of q.leds.split(",")) { const [k, v] = kv.split(":"); if (k in S.led) S.led[k] = v; else if (k in S.gw) S.gw[k] = v; }
  if (q.panel) {   // panel=<panel id>:<led>:<state>[,...] - rule-based LED panels (deep links / tests)
    for (const kv of q.panel.split(",")) {
      const [pid, k, v] = kv.split(":"), pn = (PK.leds.panels || []).find((x) => x.id === pid);
      if (pn) { const st = S.panel[pid] || (S.panel[pid] = Object.assign({}, pn.default)); if (k in st) st[k] = v; }
    }
  }
  if (settings.tab === "strings") stringsQuery(q);
}

// ------------------------------------------------------------------ render
const TAB_BUILD = { lookup: () => lookupTab(), guides: () => guidesTab(), leds: () => ledsTab(), models3d: () => models3dTab(), strings: () => stringsTab(), ref: () => refTab(), settings: () => settingsTab() };
function render() {
  const y = window.scrollY;
  const { parts, q, raw } = parseRoute();
  if (raw !== S.qRoute) { S.qRoute = raw; applyQuery(q); }
  applyTheme();
  let detail = null, m3d = false;
  for (let i = 0; i + 1 < parts.length; i += 2) {
    const [kind, id] = [parts[i], decodeURIComponent(parts[i + 1])];
    if (kind === "fault" && PK.faults[id]) detail = () => faultView(id);
    else if (kind === "article" && PK.articles[id]) detail = () => articleView(id);
    else if (kind === "m3d" && PK.m3dById[id]) { detail = () => model3dView(id); m3d = true; }
    else if (kind === "flow" && PK.flows[id]) {
      if (q.p !== undefined && i + 2 >= parts.length && S.qApplied !== raw) { S.flowPaths[id] = q.p.split(".").filter(Boolean); S.qApplied = raw; }
      detail = () => flowView(id);
    }
  }
  if (!m3d) v3Release();   // free the WebGL context when leaving a 3D view
  let kids;
  try {
    if (detail) kids = detail();
    else {
      if (!visibleTabs().some((x) => x[0] === settings.tab)) settings.tab = "lookup";   // e.g. Strings switched off
      kids = [header(), h("main", null, (TAB_BUILD[settings.tab] || TAB_BUILD.lookup)()), rail(), bottomNav()];
    }
  } catch (e) {
    console.error(e);
    kids = [h("div", { class: "shell page" }, callout("danger", "Something went wrong", String(e && e.stack || e)), button("Back to start", () => { setRoute("/"); }))];
  }
  document.body.className = detail ? "detail" : "home";
  const app = document.getElementById("app");
  setKids(app, kids);
  const hd = app.querySelector(".hdr, .appbar");
  document.documentElement.style.setProperty("--hdr-h", (hd ? hd.offsetHeight : 0) + "px");
  window.scrollTo(0, y);
}

window.addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); S.installPrompt = e; if (!parseRoute().parts.length) render(); });
window.addEventListener("appinstalled", () => { S.installPrompt = null; toast("Installed - it now opens offline from your home screen"); render(); });

function start() {
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  S.stack = [curRaw()];
  render();
  document.documentElement.classList.add("ready");
  if (USE_SW && "serviceWorker" in navigator && location.protocol.startsWith("http")) {
    const had = !!navigator.serviceWorker.controller;   // first install also fires controllerchange - only announce real updates
    navigator.serviceWorker.addEventListener("controllerchange", () => { if (had) toast("New version downloaded - close and reopen the app to use it"); });
    navigator.serviceWorker.register("sw.js").catch(() => { /* offline cache unavailable - page still works online */ });
  }
}
start();
