/* ui: reusable building blocks (mirror src/cps/widgets.py) */

function card(kids, o) {
  o = o || {};
  const st = {};
  const pad = o.padding !== undefined ? o.padding : 16;
  st.padding = pad + "px";
  if (o.stripe) { st["--stripe"] = o.stripe; st.paddingLeft = pad + 5 + "px"; }
  if (o.tint) st["--tint"] = o.tint;
  if (o.border) st["--bc"] = o.border;
  const cls = "card" + (o.stripe ? " stripe" : "") + (o.onclick ? " click" : "") + (o.border ? " bc" : "") + (o.cls ? " " + o.cls : "");
  const el = h(o.href ? "a" : "div", { class: cls, style: st, onclick: o.onclick || null, role: o.onclick ? "button" : null, tabindex: o.onclick ? "0" : null }, kids);
  if (o.onclick) el.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); o.onclick(e); } });
  return el;
}
function pill(label, fg, bg, ic, size) {
  return h("span", { class: "pill", style: { color: fg, background: bg, fontSize: (size || 12) + "px" } }, ic ? icon(ic, (size || 12) + 2) : null, label);
}
function typeBadge(t, solid, size) {
  const label = TYPE_LABEL[t].toUpperCase();
  return solid ? pill(label, S.dark ? "#0C141E" : "#FFFFFF", typeColor(t), null, size) : pill(label, typeColor(t), typeTint(t), null, size);
}
const modelTag = (s) => h("span", { class: "tag" }, s);
const citeBox = (text) => h("div", { class: "cite" }, icon("menu_book", 14), h("span", { class: "grow" }, text));
function sectionTitle(text, ic, color) {
  return h("div", { class: "sect", style: { color: color || null } }, ic ? icon(ic, 18, color || PRIMARY()) : null, text);
}
function iconTile(name, color, tint, size, isz) {
  size = size || 44;
  return h("div", { class: "icon-tile", style: { width: size + "px", height: size + "px", borderRadius: size * 0.3 + "px", background: tint, color } }, icon(name, isz || 24, color));
}
const tx = (text, size, o) => {
  o = o || {};
  return h(o.tag || "div", { class: (o.cls || "") + (o.mono ? " mono" : "") + (o.sel ? " sel" : ""),
    style: { fontSize: size + "px", color: o.color || null, fontWeight: o.weight || null, fontStyle: o.italic ? "italic" : null } }, text);
};
function callout(kind, title, body) {
  const c = CALLOUT[kind];
  const fg = S.dark ? c[3] : c[1], bg = S.dark ? c[4] : c[2];
  const st = { "--cf": fg, "--cb1": alpha(bg, S.dark ? 0.85 : 0.92), "--cb2": alpha(bg, S.dark ? 0.60 : 0.72), "--cbd": alpha(fg, 0.30), "--stripe": fg, "--sw": "4px" };
  return h("div", { class: "callout stripe", style: st }, icon(c[0], 22, fg),
    h("div", { class: "col" }, h("div", { class: "ct" }, title), typeof body === "string" ? h("div", { class: "cb sel" }, body) : body));
}
function numbered(steps, color, size, gap) {
  return h("div", { class: "num", style: { "--fs": (size || 16) + "px", "--gap": (gap || 12) + "px" } },
    steps.map((s, i) => h("div", null, h("span", { class: "n", style: { background: color } }, i + 1), h("div", { class: "t sel" }, s))));
}
const bullets = (items, size) => h("ul", { class: "bul sel", style: { "--fs": (size || 15) + "px" } }, items.map((s) => h("li", null, s)));
function button(label, onclick, o) {
  o = o || {};
  const st = {};
  let cls = "btn " + (o.primary === false ? "secondary" : "primary");
  if (o.color && o.primary !== false) { st["--bbase"] = o.color; st["--bhi"] = lighten(o.color, 0.25); st["--bfg"] = "#FFFFFF"; st["--bglow"] = alpha(o.color, S.dark ? 0.30 : 0.40); }
  if (o.expand) cls += " expand";
  if (o.small) cls += " small";
  return h("button", { class: cls, style: st, onclick, type: "button" }, o.icon ? icon(o.icon, 20) : null, h("span", null, label));
}
const tbtn = (label, ic, onclick, disabled) => h("button", { class: "tbtn", type: "button", onclick, disabled: !!disabled }, ic ? icon(ic, 18) : null, label);
function obtn(label, ic, onclick, href) {
  if (href) return h("a", { class: "obtn", href, target: "_blank", rel: "noopener", title: href }, icon(ic, 18), label);
  return h("button", { class: "obtn", type: "button", onclick }, icon(ic, 18), label);
}
function seg(options, selected, onchange, o) { // options: [[value, label, icon?]]
  o = o || {};
  return h("div", { class: "seg" + (o.full ? " full" : ""), role: "radiogroup" }, options.map(([v, l, ic]) =>
    h("button", { type: "button", class: v === selected ? "on" : null, role: "radio", "aria-checked": v === selected ? "true" : "false",
      onclick: () => { if (v !== selected) onchange(v); } }, ic ? icon(ic, 18) : null, h("span", null, l))));
}
function expander(title, ic, body, o) {
  o = o || {};
  const d = h("details", { class: "exp" + (o.more ? " more" : " glass") },
    h("summary", null, ic ? icon(ic, 22, "var(--muted)") : null, h("span", { style: { color: o.color || null } }, title), icon("expand_more", 22, o.more ? "var(--primary)" : null)),
    h("div", { class: "body" }, body));
  d.querySelector("summary > .ic:last-child").classList.add("chev");
  if (o.open) d.open = true;
  return d;
}
function chipDot(color, size) { return h("span", { class: "dot", style: { width: (size || 8) + "px", height: (size || 8) + "px", background: color } }); }

// ------------------------------------------------------------------ brand sections
function groupByBrand(items, modelsOf) {
  modelsOf = modelsOf || ((x) => x.models);
  const g = {};
  for (const it of items) (g[PK.brandOf(modelsOf(it))] = g[PK.brandOf(modelsOf(it))] || []).push(it);
  return BRANDS.filter((b) => g[b[0]]).map((b) => [b[0], g[b[0]]]);
}
const matchSel = (models) => PK.matches(models, currentModel());
function currentModel() {
  const m = settings.model;
  if (m === "all" || m.startsWith("brand:")) return m;
  const b = (PK.models[m] || {}).brand;
  return b ? "brand:" + b : "all";
}
function brandMark(brand, size) {
  const col = BRAND_COLOR[brand];
  const mk = BRAND_MARK[brand];
  const inner = brand === "multi" ? icon("hub", 22, "#FFFFFF") : h("span", { style: { fontSize: ({ 2: 15, 3: 13 }[mk.length] || 11) + "px" } }, mk);
  return h("div", { class: "bmark", style: { background: `linear-gradient(135deg, ${lighten(col, 0.28)}, ${col})`, boxShadow: `0 4px 14px ${alpha(col, 0.45)}`,
    width: size ? size + "px" : null, height: size ? size + "px" : null } }, inner);
}
function brandHeader(brand, countLabel, o) {
  o = o || {};
  const col = BRAND_COLOR[brand], fg = brandFg(brand);
  let sub = o.sub;
  if (!sub) sub = brand === "multi" ? "Topics that span several brands on the same site"
    : PK.modelList.filter((m) => m.brand === brand && matchSel([m.id])).map((m) => m.short).join(" · ");
  const right = [];
  if (countLabel) right.push(pill(countLabel, fg, alpha(col, 0.16)));
  if (o.filter !== false && brand !== "multi" && currentModel() === "all")
    right.push(h("button", { class: "tbtn only", type: "button", style: { color: fg }, title: `Show only ${BRAND_SHORT[brand]}`,
      onclick: () => setSetting("model", "brand:" + brand) }, icon("filter_alt", 18), h("span", { class: "lb" }, `Only ${BRAND_SHORT[brand]}`)));
  return h("div", { class: "bhead" + (o.first ? "" : " gap"), id: "brand-" + brand,
    style: { "--bcol": col, "--bc35": alpha(col, 0.35), "--bc16": alpha(col, S.dark ? 0.20 : 0.16), "--bc05": alpha(col, 0.05) } },
    brandMark(brand), h("div", { class: "col g2 grow" }, h("h2", null, BRAND_TITLE[brand]), h("div", { class: "bs clamp2" }, sub)), right);
}
function brandJump(groups, unit) {
  if (groups.length < 2) return null;
  return h("div", { class: "jump" }, h("span", { class: "lbl" }, "Jump to"), groups.map(([b, items]) => {
    const n = items.length, u = n === 1 && unit.endsWith("s") ? unit.slice(0, -1) : unit;
    return h("button", { class: "chip round", type: "button", style: { borderColor: alpha(BRAND_COLOR[b], 0.5) }, title: `Jump to ${BRAND_SHORT[b]}`,
      onclick: () => scrollToEl(document.getElementById("brand-" + b)) }, chipDot(BRAND_COLOR[b], 10), `${BRAND_SHORT[b]} · ${n} ${u}`);
  }));
}
function scrollToEl(el) {
  if (!el) return;
  const hdr = document.querySelector(".hdr, .appbar");
  const off = hdr && getComputedStyle(hdr).position === "sticky" ? hdr.getBoundingClientRect().height : 0;
  window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - off - 10, behavior: "smooth" });
}
function brandTag(models) {
  const b = PK.brandOf(models);
  return pill(BRAND_SHORT[b], brandFg(b), alpha(BRAND_COLOR[b], 0.14), null, 11);
}
const modelsShort = (ids) => ids.filter((m) => PK.models[m]).map((m) => PK.models[m].short);
