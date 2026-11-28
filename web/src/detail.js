/* detail screens: fault code, guided flow, comms article (mirror fault_view.py, flow_view.py, article_view.py) */

// ================================================================= FAULT
function summaryText(f) {
  const lines = [`${f.code}` + (f.alias ? ` (${f.alias})` : "") + ` - ${f.title}`, `Type: ${TYPE_LABEL[f.type]}`,
    "Models: " + f.models.filter((m) => PK.models[m]).map((m) => PK.models[m].name).join(", "), "", "Steps (per manual):"];
  f.steps.forEach((s, i) => lines.push(`${i + 1}. ${s}`));
  lines.push("", "Source: " + PK.cite(f.src) + ` - ${(PK.docs[f.src.doc] || {}).rev || ""}`, `Data pack v${PK.version}`);
  return lines.join("\n");
}
function faultView(fid) {
  const f = PK.faults[fid];
  const tc = typeColor(f.type), tint = typeTint(f.type), detailed = settings.mode === "detailed";
  const heroItems = [
    h("div", { class: "tags", style: { gap: "8px" } }, typeBadge(f.type, true), brandTag(f.models), modelsShort(f.models).map(modelTag)),
    h("div", { class: "code mono sel" }, f.code),
  ];
  const alias = f.alias || "";
  if (alias && ![norm(f.code), norm(f.title)].includes(norm(alias))) {
    let label = PK.brandOf(f.models) === "cps" ? "LCD: " : "Also: ";
    if (/^(lcd|also|includes)/i.test(alias)) label = "";
    heroItems.push(h("div", { class: "mono muted", style: { fontSize: "14px" } }, label + alias));
  }
  heroItems.push(h("div", { class: "ttl" }, f.title));
  if (detailed && f.definition) heroItems.push(tx(f.definition, 15, { sel: true }));
  const blocks = [h("div", { class: "hero stripe col g8", style: { "--stripe": tc, "--hb": alpha(tc, 0.35), "--ht": alpha(tint, 0.95) } }, heroItems)];

  const cautions = f.cautions || [];
  if (cautions.length === 1) blocks.push(callout("caution", "Caution", cautions[0]));
  else if (cautions.length) blocks.push(callout("caution", "Cautions", bullets(cautions, 14)));

  if (f.flow && PK.flows[f.flow]) {
    const fl = PK.flows[f.flow];
    blocks.push(card(h("div", { class: "startcard" },
      h("div", { class: "col g2" }, tx("Guided troubleshooting", 12, { weight: 700, color: "var(--muted)" }), tx(fl.title, 16, { weight: 600 }),
        tx("One step at a time · " + PK.cite(fl.src), 13, { color: "var(--muted)" })),
      button("Start guide", () => goRoute("/flow/" + fl.id), { icon: "play_arrow" })),
    { tint: alpha(S.dark ? "#5DB3EE" : "#0B4F7C", S.dark ? 0.14 : 0.16), border: "var(--primary-35)" }));
  }
  if (detailed) {
    if (f.causes && f.causes.length) blocks.push(card(h("div", { class: "col g12" }, sectionTitle("Possible causes", "troubleshoot"), bullets(f.causes))));
    blocks.push(card(h("div", { class: "col" }, sectionTitle("Manual procedure", "menu_book"), numbered(f.steps, tc), citeBox(PK.cite(f.src)))));
    if (f.why) blocks.push(callout("bg", "Background (not from manual)", f.why));
  } else {
    blocks.push(card(h("div", { class: "col" }, sectionTitle("Quick steps", "bolt"), numbered(f.quick || f.steps, tc, 17, 14), citeBox(PK.cite(f.src)))));
    blocks.push(expander("Full manual procedure", "menu_book", numbered(f.steps, tc, 15)));
  }
  if (f.related && f.related.length) {
    blocks.push(h("div", { class: "col g10" }, sectionTitle("Related codes"), h("div", { class: "row wrap" },
      f.related.filter((r) => PK.faults[r]).map((rid) => { const r = PK.faults[rid];
        return h("button", { type: "button", class: "chip", style: { padding: "8px 12px" }, onclick: () => openRoute("/fault/" + rid) }, chipDot(typeColor(r.type), 8), h("span", { class: "mono", style: { fontSize: "13px" } }, r.code)); }))));
  }
  const copy = () => copyText(summaryText(f), "Fault summary copied");
  function request() {
    const to = settings.support_email;
    if (!to) { toast("Set an info-request email in Settings first"); return; }
    let body = summaryText(f) + "\n\nSite / inverter SN:\nQuestion:\n";
    if (settings.tech_name) body += `\n- ${settings.tech_name}`;
    toast(`Opening your mail app - to: ${to}`);
    location.href = `mailto:${to}?subject=${encodeURIComponent("Info request: " + f.code)}&body=${encodeURIComponent(body)}`;
  }
  const url = PK.docUrl(f.src);
  blocks.push(h("div", { class: "row wrap", style: { gap: "10px" } }, obtn("Copy summary", "content_copy", copy), obtn("Request info", "mail", request),
    url ? obtn("Open source document", "open_in_new", null, url) : null));
  return [appBar(f.code, { mono: true, actions: h("button", { class: "ibtn", type: "button", title: "Copy summary", "aria-label": "Copy summary", onclick: copy }, icon("content_copy", 22)) }),
    page(blocks, 920)];
}

// ================================================================= FLOW
const KIND = { ask: ["Question", "help_outline"], do: ["Action", "task_alt"] };
function flowView(fid) {
  const fl = PK.flows[fid], nodes = fl.nodes;
  let path = (S.flowPaths[fid] || [fl.start]).filter((n) => n in nodes);
  if (!path.length) path = [fl.start];
  S.flowPaths[fid] = path;
  const node = nodes[path[path.length - 1]], detailed = settings.mode === "detailed";
  const rerender = (top) => { render(); if (top) { const sc = document.querySelector(".step"), bar = document.querySelector(".appbar");
    if (sc && sc.getBoundingClientRect().top < (bar ? bar.getBoundingClientRect().height : 0)) scrollToEl(sc); } };
  const choose = (to) => { path.push(to); rerender(true); };
  const prev = () => { if (path.length > 1) { path.pop(); rerender(true); } };
  const restart = () => { S.flowPaths[fid] = [fl.start]; rerender(true); };
  const jump = (i) => { path.splice(i + 1); rerender(true); };

  let label, ic, accent;
  if (node.kind === "end") { const r = RESULT[node.result]; ic = r[0]; accent = S.dark ? r[2] : r[1]; label = r[3]; }
  else { [label, ic] = KIND[node.kind]; accent = PRIMARY(); }
  const end = node.kind === "end";
  const doc = PK.docs[node.doc || fl.src.doc] || {};
  const items = [h("div", { class: "row wrap stephead" }, iconTile(ic, accent, alpha(accent, 0.14), 46, 26),
    h("div", { class: "col g2", style: { flex: "1 0 auto" } }, tx(`STEP ${path.length}`, 11, { weight: 700, color: "var(--muted)" }), tx(label, 15, { weight: 700, color: accent })),
    node.page ? h("span", { class: "pgtag" }, `${doc.short || "Manual"} p.${node.page}`) : null),
  h("div", { class: "q sel" }, node.text)];
  if (node.expect) items.push(h("div", { class: "expect stripe" }, h("div", { class: "lbl" }, "EXPECTED / LIMIT"), h("div", { class: "v sel" }, node.expect)));
  if (node.warn) items.push(callout(end && node.result === "danger" ? "danger" : "caution", "Safety", node.warn));
  if (node.detail) items.push(detailed || end ? tx(node.detail, 15, { sel: true }) : expander("More info", null, tx(node.detail, 15, { sel: true }), { more: true, color: "var(--primary)" }));
  const opts = node.options || [];
  if (opts.length === 1) items.push(button(opts[0].label, () => choose(opts[0].to), { icon: "arrow_forward", expand: true }));
  else if (opts.length) items.push(h("div", { class: "opts n" + opts.length }, opts.map((o) => h("button", { type: "button", class: "opt", onclick: () => choose(o.to) }, o.label))));
  else {
    const btns = [];
    if (node.link && PK.flows[node.link]) { const lk = PK.flows[node.link]; btns.push(button("Open: " + lk.title, () => goRoute("/flow/" + lk.id), { icon: "arrow_forward" })); }
    btns.push(button("Restart guide", restart, { icon: "restart_alt", primary: false }));
    items.push(h("div", { class: "row wrap", style: { gap: "12px" } }, btns));
  }
  const stepCard = h("div", { class: "step" + (end ? " end" : ""), style: end ? { "--acc": accent, "--accg": alpha(accent, 0.22) } : null }, items);
  const nav = h("div", { class: "row wrap" }, tbtn("Previous step", "undo", prev, path.length === 1), tbtn("Restart", "restart_alt", restart, path.length === 1));

  function timeline() {
    return h("div", { class: "tl" }, path.map((nid, i) => {
      const n = nodes[nid], cur = i === path.length - 1, dc = cur ? accent : PRIMARY();
      const nxt = path[i + 1], ans = !cur && n.kind === "ask" ? ((n.options || []).find((o) => o.to === nxt) || {}).label : null;
      const kids = [h("div", { class: "rail2" }, h("span", { class: "d", style: { background: cur ? dc : alpha(dc, 0.14), color: cur ? "#FFFFFF" : dc } }, i + 1), cur ? null : h("span", { class: "ln" })),
        h("div", { class: "tx" }, h("div", { class: "s clamp3", style: { color: cur ? "var(--ink)" : "var(--muted)", fontWeight: cur ? 600 : null } }, n.text), ans ? h("span", { class: "ans" }, ans) : null)];
      return cur ? h("div", { class: "it" }, kids) : h("button", { type: "button", class: "it", title: "Go back to this step", onclick: () => jump(i) }, kids);
    }));
  }
  const url = PK.docUrl(fl.src);
  const src = url ? h("a", { class: "docl", href: url, target: "_blank", rel: "noopener", title: url, style: { fontSize: "12px" } }, icon("open_in_new", 14), h("span", null, PK.cite(fl.src)))
    : h("div", { class: "docl muted", style: { fontSize: "12px" } }, icon("menu_book", 14), h("span", null, PK.cite(fl.src)));
  const title = h("div", { class: "row", style: { gap: "12px" } }, iconTile(FLOW_ICONS[fl.icon] || "route", PRIMARY(), "var(--primary-12)", 40, 22),
    h("div", { class: "col g2 grow" }, h("div", { class: "ftitle", style: { fontWeight: 700 } }, fl.title), tx(fl.summary, 13, { color: "var(--muted)" })));
  const mobilePath = h("div", { class: "narrow-only" }, expander(`Your path (${path.length} step${path.length !== 1 ? "s" : ""})`, "route", timeline()));
  const grid = h("div", { class: "flowgrid" }, h("div", { class: "col g16", style: { minWidth: 0 } }, title, stepCard, nav, mobilePath, src),
    h("div", { class: "side wide-only" }, card(h("div", { class: "col" }, sectionTitle("Your path", "route"), timeline()))));
  return [appBar(fl.category === "commission" ? "Commissioning" : "Guided troubleshooting",
    { actions: h("button", { class: "ibtn", type: "button", title: "Restart guide", "aria-label": "Restart guide", onclick: restart }, icon("restart_alt", 22)) }),
  h("div", { class: "shell page", style: { "--maxw": "1180px" } }, grid)];
}

// ================================================================= ARTICLE
function articleTable(rows) {
  const head = rows[0], n = head.length;
  const spans = { 2: [5, 7], 3: [3, 5, 4] }[n] || Array(n).fill(1);
  const cols = spans.map((s) => s + "fr").join(" ");
  return h("div", { class: "atable", style: { "--cols": cols } },
    h("div", { class: "tr hd" }, head.map((c) => h("div", { class: "th" }, c))),
    rows.slice(1).map((r, ri) => h("div", { class: "tr" + (ri % 2 === 0 ? " z" : "") }, r.map((v, i) => h("div", { class: "td sel" + (i === 0 ? " k" : "") }, i ? h("span", { class: "hl" }, head[i]) : null, v)))));
}
function articleView(aid) {
  const a = PK.articles[aid];
  const blocks = [card(h("div", { class: "col g8" }, h("div", { class: "tags" }, brandTag(a.models)), h("h1", { class: "atitle" }, a.title), tx(a.summary, 15, { color: "var(--muted)" })), { padding: 20 })];
  for (const s of a.sections) {
    if (s.bg) { blocks.push(callout("bg", s.heading, s.bullets && s.bullets.length ? bullets(s.bullets, 14) : h("span"))); continue; }
    const items = [sectionTitle(s.heading)];
    if (s.bullets && s.bullets.length) items.push(bullets(s.bullets));
    if (s.table) items.push(articleTable(s.table));
    if (s.note) items.push(tx(s.note, 12, { color: "var(--muted)", italic: true }));
    blocks.push(card(h("div", { class: "col g12" }, items)));
  }
  blocks.push(card(h("div", { class: "col g8" }, sectionTitle("Sources", "menu_book"), a.sources.map((src) => { const url = PK.docUrl(src);
    return url ? h("a", { class: "docl", href: url, target: "_blank", rel: "noopener", title: url }, icon("open_in_new", 16), h("span", null, PK.cite(src)))
      : h("div", { class: "docl" }, icon("description", 16, "var(--muted)"), h("span", null, PK.cite(src))); }))));
  return [appBar("Comms reference"), page(blocks, 900)];
}
