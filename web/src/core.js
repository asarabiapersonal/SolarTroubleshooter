/* Inverter Troubleshooter - single-file web build.  core: helpers, theme tokens, storage, data pack, router.
   Everything the page needs is inlined by tools/build_web.py: BUNDLED_PACK, ICONS, PRESETS. No network calls
   except the optional "Check for update" in Settings. Works from file:// (offline) and from any static host. */
"use strict";

// ------------------------------------------------------------------ DOM helper
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  if (attrs) {
    for (const k in attrs) {
      const v = attrs[k];
      if (v === null || v === undefined || v === false) continue;
      if (k === "class") el.className = v;
      else if (k === "style" && typeof v === "object") {
        for (const p in v) { const x = v[p]; if (x === null || x === undefined || x === false) continue; if (p.startsWith("--")) el.style.setProperty(p, x); else el.style[p] = x; }
      }
      else if (k === "html") el.innerHTML = v;
      else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2).toLowerCase(), v);
      else if (k === "value") el.value = v;
      else el.setAttribute(k, v === true ? "" : v);
    }
  }
  add(el, kids);
  return el;
}
function add(el, kids) {
  for (const k of kids) {
    if (k === null || k === undefined || k === false) continue;
    if (Array.isArray(k)) add(el, k);
    else el.appendChild(k instanceof Node ? k : document.createTextNode(String(k)));
  }
}
function setKids(el, kids) { // Element.replaceChildren needs iOS 14+
  while (el.firstChild) el.removeChild(el.firstChild);
  add(el, kids);
}
function icon(name, size, color) {
  const s = size || 20;
  const span = h("span", { class: "ic", style: { width: s + "px", height: s + "px", color: color || null } });
  span.innerHTML = `<svg viewBox="0 0 24 24" width="${s}" height="${s}" fill="currentColor" aria-hidden="true">${ICONS[name] || ""}</svg>`;
  return span;
}
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const norm = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]/g, "");
const alpha = (hex, a) => { // "#RRGGBB" → rgba()
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};
function lighten(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => Math.round(v + (255 - v) * f));
  return "#" + c.map((v) => v.toString(16).padStart(2, "0")).join("").toUpperCase();
}

// ------------------------------------------------------------------ theme tokens (mirror src/cps/theme.py)
const TYPE_ORDER = ["warning", "alarm", "protection", "fault", "led", "gateway"];
const TYPE_LABEL = { warning: "Warning", alarm: "Alarm", protection: "Protection", fault: "Fault", led: "Symptom / LED", gateway: "Comms" };
const TYPE_COLORS = { // strong, light tint, dark tint, dark strong
  warning: ["#C27803", "#FDF2D6", "#3A2C0C", "#F0B33B"], alarm: ["#D9590B", "#FDE6D6", "#3D220F", "#F58A4A"],
  protection: ["#D02B2B", "#FCE1E1", "#3E1719", "#F26B6B"], fault: ["#A3155E", "#F9DDEB", "#3A1028", "#E65A9E"],
  led: ["#0E8A7E", "#D7F2EE", "#0F322F", "#3CC7B8"], gateway: ["#4F46E5", "#E3E2FB", "#211F49", "#8B85F5"],
};
const typeColor = (t) => (S.dark ? TYPE_COLORS[t][3] : TYPE_COLORS[t][0]);
const typeTint = (t) => (S.dark ? TYPE_COLORS[t][2] : TYPE_COLORS[t][1]);
const RESULT = { // icon, light, dark, label
  ok: ["check_circle", "#15803D", "#4ADE80", "Resolved"], fix: ["build_circle", "#C27803", "#F0B33B", "Corrective action"],
  replace: ["swap_horiz", "#D02B2B", "#F26B6B", "Replace part"], service: ["support_agent", "#4F46E5", "#8B85F5", "Contact manufacturer support"],
  danger: ["dangerous", "#B91C1C", "#F87171", "STOP - danger"], wait: ["schedule", "#0B6FA8", "#5DB3EE", "Wait / monitor"],
};
const CALLOUT = { // icon, fg light, bg light, fg dark, bg dark
  danger: ["dangerous", "#B91C1C", "#FDE3E3", "#F87171", "#3B1416"], caution: ["warning_amber", "#A35F00", "#FDF0D5", "#F0B33B", "#372A0E"],
  info: ["info", "#164E7A", "#E3EEF9", "#8CC6F2", "#132D45"], bg: ["lightbulb", "#4B3FA8", "#ECEAFB", "#A9A3F7", "#221F45"],
  ok: ["check_circle", "#15803D", "#DDF5E5", "#4ADE80", "#12321F"],
};
const FLOW_ICONS = { shield: "health_and_safety", ground: "cable", grid: "electric_bolt", fan: "wind_power", bolt: "flash_on",
  volt: "speed", arc: "flare", power: "power_settings_new", restart: "restart_alt", temp: "thermostat", network: "router", route: "route" };
const BRAND_COLOR = { cps: "#0E7C66", se: "#C2410C", sol: "#0369A1", tigo: "#4D7C0F", aps: "#BE185D", ae: "#7E22CE", multi: "#4F46E5" };
const BRAND_TEXT_DARK = { cps: "#4ADE9F", se: "#FB923C", sol: "#7DD3FC", tigo: "#A3E635", aps: "#F9A8D4", ae: "#D8B4FE", multi: "#A5B4FC" };
const BRANDS = [["cps", "CPS", "CPS inverters"], ["se", "SolarEdge", "SolarEdge inverters"],
  ["sol", "Solectria", "Solectria (Yaskawa) inverters"], ["tigo", "Tigo", "Tigo rapid shutdown"],
  ["aps", "APsmart", "APsmart rapid shutdown"], ["ae", "AlsoEnergy", "AlsoEnergy / Stem monitoring"],
  ["multi", "Multi-brand", "Multi-brand · mixed sites"]];
const BRAND_SHORT = Object.fromEntries(BRANDS.map((b) => [b[0], b[1]]));
const BRAND_TITLE = Object.fromEntries(BRANDS.map((b) => [b[0], b[2]]));
const BRAND_MARK = { cps: "CPS", se: "SE", sol: "YSS", tigo: "TIGO", aps: "APS", ae: "AE" };
const INVERTER_BRANDS = ["cps", "se", "sol"], RSD_BRANDS = ["tigo", "aps"], MON_BRANDS = ["ae"];
const brandFg = (b) => (S.dark ? BRAND_TEXT_DARK[b] : BRAND_COLOR[b]);
const PRIMARY = () => (S.dark ? "#5DB3EE" : "#0B4F7C");

// ------------------------------------------------------------------ settings (localStorage, with in-memory fallback)
const DEFAULTS = { mode: "quick", theme: "system", model: "all", tab: "lookup", update_url: DEFAULT_UPDATE_URL, support_email: "", tech_name: "",
  temp_unit: "F",        // °F by default; manual values keep their original °C in brackets
  strings_on: false };   // Strings sizing tool: off until it has been field-tested
const store = {
  get(key, fallback) { try { const v = localStorage.getItem("it." + key); return v === null ? fallback : JSON.parse(v); } catch (e) { return fallback; } },
  set(key, v) { try { localStorage.setItem("it." + key, JSON.stringify(v)); } catch (e) { /* storage blocked (some file:// browsers) */ } },
};
const settings = Object.assign({}, DEFAULTS, store.get("settings", {}));
function saveSettings() { store.set("settings", settings); }

// ------------------------------------------------------------------ app state (session)
const S = {
  dark: false, query: "", type: "all", refSec: "specs", flowPaths: {},
  led: { power: "on", run: "on", grid: "on", fault: "off" }, gw: { app: "on", rs485: "on", ip: "on" },
  seLed: { green: "on", blue: "on", red: "off" }, seMode: "normal", panel: {}, sv: null,
  scroll: {}, stack: [], qRoute: null, memRoute: "/",
  get mode() { return settings.mode; }, get model() { return settings.model; }, get tab() { return settings.tab; },
};

// ------------------------------------------------------------------ temperature units
// Manual text quotes °C. In °F mode every temperature is shown in °F with the original in brackets:
// "-30 to +60 °C" -> "-22 to +140 °F (-30 to +60 °C)", "95 °C" -> "203 °F (95 °C)".
// "±2 °C" is a tolerance (a difference), so it converts without the +32 offset: "±3.6 °F (±2 °C)".
const C2F = (c) => c * 9 / 5 + 32;
const F2C = (f) => (f - 32) * 5 / 9;
const useF = () => settings.temp_unit !== "C";
function fNum(x, plus) {
  const r = Math.round(x * 10) / 10;
  const s = Math.abs(r - Math.round(r)) < 1e-9 ? String(Math.round(r)) : r.toFixed(1);
  return (plus && r >= 0 ? "+" : "") + (s === "-0" ? "0" : s);
}
const NUM = "([+\\-−]?\\d+(?:\\.\\d+)?)";
const TEMP_RE = new RegExp(`${NUM}(\\s*(?:to|–)\\s*)${NUM}\\s?°C|±\\s?(\\d+(?:\\.\\d+)?)\\s?°C|${NUM}\\s?°C`, "g");
const pnum = (s) => Number(s.replace("−", "-"));
function tempText(s) {
  if (!useF() || typeof s !== "string" || s.indexOf("°C") < 0) return s;
  return s.replace(TEMP_RE, (m, a, sep, b, tol, one) => {
    if (a !== undefined) return `${fNum(C2F(pnum(a)), /^\+/.test(a))}${sep}${fNum(C2F(pnum(b)), /^\+/.test(b))} °F (${m})`;
    if (tol !== undefined) return `±${fNum(pnum(tol) * 1.8)} °F (${m})`;
    return `${fNum(C2F(pnum(one)), /^\+/.test(one))} °F (${m})`;
  });
}
function localizeTemps(o) { // deep copy of the pack with every string run through tempText
  if (typeof o === "string") return tempText(o);
  if (Array.isArray(o)) return o.map(localizeTemps);
  if (o && typeof o === "object") { const out = {}; for (const k in o) out[k] = localizeTemps(o[k]); return out; }
  return o;
}

// ------------------------------------------------------------------ data pack
function vkey(v) { return String(v).split(/[.\-]/).map((x) => (/^\d+$/.test(x) ? Number(x) : x)); }
function vcmp(a, b) {
  const A = vkey(a), B = vkey(b);
  for (let i = 0; i < Math.max(A.length, B.length); i++) {
    const x = A[i], y = B[i];
    if (x === undefined) return -1; if (y === undefined) return 1;
    if (x === y) continue;
    if (typeof x === typeof y) return x < y ? -1 : 1;
    return typeof x === "number" ? -1 : 1;
  }
  return 0;
}
function validatePack(p) {
  if (!p || p.schema !== 1) throw new Error("Unsupported data-pack schema");
  for (const k of ["version", "docs", "models", "faults", "flows", "leds"]) if (!(k in p)) throw new Error(`Data pack missing '${k}'`);
  const flowIds = new Set(p.flows.map((f) => f.id));
  for (const f of p.faults) {
    for (const k of ["id", "code", "type", "title", "steps", "src", "models"]) if (!(k in f)) throw new Error(`Fault entry missing '${k}'`);
    if (f.flow && !flowIds.has(f.flow)) throw new Error(`${f.id} links unknown guide ${f.flow}`);
  }
  for (const fl of p.flows) {
    if (!(fl.start in fl.nodes)) throw new Error(`Guide ${fl.id} has no start node`);
    for (const n of Object.values(fl.nodes)) for (const o of n.options || []) if (!(o.to in fl.nodes)) throw new Error(`Guide ${fl.id} points to missing step ${o.to}`);
  }
}

class Pack {
  constructor(raw0, source) {
    const raw = useF() ? localizeTemps(raw0) : raw0;   // display copy; raw0 stays as published
    this.raw = raw0; this.source = source; this.version = raw.version; this.docs = raw.docs;
    this.modelList = raw.models; this.models = Object.fromEntries(raw.models.map((m) => [m.id, m]));
    this.faultList = raw.faults; this.faults = Object.fromEntries(raw.faults.map((f) => [f.id, f]));
    this.flowList = raw.flows; this.flows = Object.fromEntries(raw.flows.map((f) => [f.id, f]));
    this.leds = raw.leds; this.articleList = raw.articles || []; this.articles = Object.fromEntries(this.articleList.map((a) => [a.id, a]));
    this.m3d = raw.models3d || { materials: {}, models: [] }; this.m3dList = this.m3d.models; this.m3dById = Object.fromEntries(this.m3dList.map((m) => [m.id, m]));
    this.index = this.faultList.map((f) => [f, [f.code, f.alias || "", f.title, f.keywords || "", f.definition || "", (f.causes || []).join(" ")].join(" ").toLowerCase()]);
  }
  matches(models, sel) {
    if (sel === "all" || !models || !models.length) return true;
    if (sel.startsWith("brand:")) { const b = sel.slice(6); return models.some((m) => (this.models[m] || {}).brand === b); }
    return models.includes(sel);
  }
  brandOf(models) {
    const b = new Set(models.filter((m) => this.models[m]).map((m) => this.models[m].brand));
    return b.size === 1 ? [...b][0] : "multi";
  }
  cite(src, page) {
    const doc = this.docs[src.doc] || {};
    const p = page || src.page;
    const parts = [doc.short || doc.title || src.doc];
    if (src.table || src.sec) parts.push(src.table || src.sec);
    if (p) { const off = doc.pdf_offset || 0; parts.push(`p.${p}` + (off ? ` (PDF ${p + off})` : "")); }
    else if (doc.rev) parts.push(doc.rev);
    return parts.join(" · ");
  }
  docUrl(src) { return ((this.docs[src && src.doc]) || {}).url || null; }
  search(query, model, ftype) {
    const q = query.trim().toLowerCase();
    let out = [];
    for (const [f, blob] of this.index) {
      if (!this.matches(f.models, model)) continue;
      if (ftype !== "all" && f.type !== ftype) continue;
      if (!q) { out.push([0, f]); continue; }
      const sc = Pack.score(q, f, blob);
      if (sc > 0) out.push([sc, f]);
    }
    if (q) out.sort((a, b) => b[0] - a[0]);
    else out.sort((a, b) => TYPE_ORDER.indexOf(a[1].type) - TYPE_ORDER.indexOf(b[1].type) || (a[1].code.toLowerCase() < b[1].code.toLowerCase() ? -1 : a[1].code.toLowerCase() > b[1].code.toLowerCase() ? 1 : 0));
    return out.map((x) => x[1]);
  }
  static score(q, f, blob) {
    const code = f.code.toLowerCase(), alias = (f.alias || "").toLowerCase();
    let s = 0;
    if (q === code || q === alias) s += 100;
    else if (code.startsWith(q) || alias.startsWith(q)) s += 60;
    else if (code.includes(q) || alias.includes(q)) s += 40;
    if (/^\d+$/.test(q)) {
      const nums = ((f.code + " " + alias).match(/\d+/g) || []).map(Number);
      if (nums.includes(Number(q))) s += 80;
    }
    const words = q.split(/\s+/).filter(Boolean);
    const hits = words.filter((w) => blob.includes(w)).length;
    if (words.length && hits === words.length) {
      s += 20 + 5 * hits;
      if (words.some((w) => f.title.toLowerCase().includes(w))) s += 10;
    }
    return s;
  }
}

function loadPack() {
  const saved = store.get("pack", null);
  if (saved) {
    try { validatePack(saved); if (vcmp(saved.version, BUNDLED_PACK.version) > 0) return new Pack(saved, "downloaded"); } catch (e) { /* ignore */ }
  }
  return new Pack(BUNDLED_PACK, "bundled");
}
let PK = loadPack();

async function fetchUpdate(url) {
  if (!/^https?:\/\//i.test(url)) return [false, "Update URL must start with https://"];
  const r = await fetch(url, { cache: "no-store" });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  const raw = await r.json();
  validatePack(raw);
  if (vcmp(raw.version, PK.version) <= 0) return [false, `Already up to date (v${PK.version})`];
  store.set("pack", raw);
  PK = new Pack(raw, "downloaded");
  return [true, `Installed data pack v${raw.version}`];
}

// ------------------------------------------------------------------ route parsing  (#/  #/fault/id  #/flow/id  #/article/id ; ?query for deep links)
// Routes live in location.hash ("#/fault/id"), or - in an embedded viewer that only passes plain "#name" hashes
// (MEM_ROUTE build) - in memory. getRoute / setRoute are the only places that touch either.
function getRoute() { return (MEM_ROUTE ? S.memRoute : location.hash.replace(/^#/, "")) || "/"; }
function setRoute(route, replace) {
  if (MEM_ROUTE) { if (replace) S.stack.pop(); S.memRoute = route; setTimeout(onHashChange, 0); return; }
  if (replace) location.replace("#" + route); else location.hash = route;
}
function parseRoute() {
  const raw = getRoute();
  const [path, qs] = raw.split("?");
  const parts = path.split("/").filter(Boolean);
  const q = {};
  if (qs) for (const kv of qs.split("&")) { const [k, v] = kv.split("="); q[decodeURIComponent(k)] = decodeURIComponent(v || ""); }
  return { parts, q, raw };
}
// ------------------------------------------------------------------ toast, clipboard, links
let toastTimer = null;
function toast(msg) {
  let t = document.getElementById("toast");
  if (!t) { t = h("div", { id: "toast" }); document.body.appendChild(t); }
  t.textContent = msg; t.classList.add("show");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2600);
}
async function copyText(text, msg) {
  try { await navigator.clipboard.writeText(text); }
  catch (e) {
    const ta = h("textarea", { style: { position: "fixed", opacity: "0" } }); ta.value = text;
    document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); } catch (e2) { /* ignore */ } ta.remove();
  }
  toast(msg || "Copied to clipboard");
}
const extLink = (url, kids, cls) => h("a", { href: url, target: "_blank", rel: "noopener", class: cls || "link" }, kids);
