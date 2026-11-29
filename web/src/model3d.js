/* 3D tab: box / cylinder models built from the manuals' dimension drawings (data: PK.m3d, units mm).
   three.js r187 (MIT) is inlined by build_web.py inside __loadT3() and only runs when a 3D view first opens.
   Axes: X right, Y up, Z toward the viewer; origin at the bottom centre of the inverter. */

const MM = 0.001;
const V3_VIEWS = [["iso", "3D", "view_in_ar"], ["front", "Front"], ["left", "Left"], ["right", "Right"], ["top", "Top"]];
const V3_DIRS = { iso: [-1.05, 0.62, 1.35], front: [0, 0.04, 1], left: [-1, 0.04, 0.0001], right: [1, 0.04, 0.0001], top: [0, 1, 0.0005] };
let T3L = null;
const t3 = () => (T3L || (T3L = __loadT3()));
const mmIn = (mm) => `${Math.round(mm)} mm · ${(mm / 25.4).toFixed(1)} in`;

function m3Opts(m) {   // option state per model (kept for the session)
  S.m3o = S.m3o || {};
  if (!S.m3o[m.id]) { const o = { dims: true }; m.options.forEach((x) => { o[x.id] = !!x.default; }); S.m3o[m.id] = o; }
  return S.m3o[m.id];
}
const m3PartOn = (p, o) => (!p.opt || p.opt.every((k) => o[k])) && !(p.hide && o[p.hide]);

class V3 {
  constructor(m) {
    try { this.init(m); } catch (err) { try { if (this.renderer) { this.renderer.dispose(); this.renderer.forceContextLoss(); } } catch (e2) { /* ignore */ } throw err; }
  }
  init(m) {
    const T = t3();
    this.T = T; this.m = m; this.view = "iso"; this.sel = null;
    this.canvas = h("canvas", { class: "v3c", role: "img", "aria-label": `3D model of ${m.title}. Drag to rotate, pinch or scroll to zoom.` });
    this.lbls = h("div", { class: "v3lbls", "aria-hidden": "true" });
    this.wrap = h("div", { class: "v3d" }, this.canvas, this.lbls);
    const r = this.renderer = new T.WebGLRenderer({ canvas: this.canvas, antialias: true, alpha: true });
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    r.outputColorSpace = T.SRGBColorSpace; r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.3;
    r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap;
    const sc = this.scene = new T.Scene();
    this.cam = new T.PerspectiveCamera(32, 1, 0.02, 60);
    this.ctl = new T.OrbitControls(this.cam, this.canvas);
    this.ctl.screenSpacePanning = true; this.ctl.maxPolarAngle = Math.PI * 0.98;
    this.ctl.addEventListener("change", () => this.req());
    sc.add(new T.HemisphereLight(0xffffff, 0xa4adb6, 2.0));
    const key = this.key = new T.DirectionalLight(0xffffff, 2.3);
    key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.012;
    sc.add(key, key.target);
    const fill = new T.DirectionalLight(0xffffff, 0.75); fill.position.set(2.4, 1.1, -1.6); sc.add(fill);
    this.ground = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShadowMaterial({ opacity: 0.2 }));
    this.ground.rotation.x = -Math.PI / 2; this.ground.receiveShadow = true; sc.add(this.ground);

    const M = PK.m3d.materials;
    this.mats = {}; this.hiMats = {};
    for (const [k, [c, met, rough, op]] of Object.entries(M))
      this.mats[k] = new T.MeshStandardMaterial({ color: c, metalness: met, roughness: rough, transparent: op < 1, opacity: op, depthWrite: op >= 1, side: op < 1 ? T.DoubleSide : 0 });
    this.edgeMat = new T.LineBasicMaterial({ color: 0x111820, transparent: true, opacity: 0.32 });

    // root ─ piv (tilt pivot) ─ obj (object frame) ; world parts hang off root
    this.root = new T.Group(); sc.add(this.root);
    this.piv = new T.Group(); this.root.add(this.piv);
    this.obj = new T.Group(); this.piv.add(this.obj);
    const pv = (m.tilt && m.tilt.pivot) || [0, 0, 0];
    this.obj.position.set(-pv[0] * MM, -pv[1] * MM, -pv[2] * MM);
    this.meshes = [];
    for (const p of m.parts) {
      let g;
      if (p.shape === "box") {
        const [w, hh, d] = p.size.map((v) => v * MM);
        g = p.r ? new T.RoundedBoxGeometry(w, hh, d, 3, Math.min(p.r * MM, Math.min(w, hh, d) * 0.49)) : new T.BoxGeometry(w, hh, d);
      } else {
        g = new T.CylinderGeometry(p.size[0] / 2 * MM, p.size[0] / 2 * MM, p.size[1] * MM, p.size[0] > 40 ? 40 : 24);
        if (p.axis === "x") g.rotateZ(Math.PI / 2); else if (p.axis === "z") g.rotateX(Math.PI / 2);
      }
      const mesh = new T.Mesh(g, this.mats[p.mat]);
      mesh.position.set(p.at[0] * MM, p.at[1] * MM, p.at[2] * MM);
      const solid = M[p.mat][3] >= 1;
      mesh.castShadow = solid; mesh.receiveShadow = solid;
      mesh.userData = { part: p, base: mesh.position.clone() };
      if (solid && (p.shape === "box" || p.size[0] >= 30)) mesh.add(new T.LineSegments(new T.EdgesGeometry(g, p.r ? 40 : 25), this.edgeMat));
      (p.frame === "world" ? this.root : this.obj).add(mesh);
      this.meshes.push(mesh);
    }
    this.buildDims();
    this.bindPointer();
    if (window.ResizeObserver) { this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(this.wrap); }
    else { this.onWin = () => this.resize(); window.addEventListener("resize", this.onWin); }
    this.apply(m3Opts(m), true);
  }
  // ---- dimension lines (object frame, so they follow a tilt)
  buildDims() {
    const T = this.T, e = this.m.envelope, off = 0.07;
    const [x0, y0, z0] = e.min.map((v) => v * MM), [x1, y1, z1] = e.max.map((v) => v * MM);
    const pts = [], tick = 0.025, L = [];
    const seg = (a, b) => { pts.push(...a, ...b); };
    const dim = (a, b, t, label) => { seg(a, b); seg(a.map((v, i) => v - t[i]), a.map((v, i) => v + t[i])); seg(b.map((v, i) => v - t[i]), b.map((v, i) => v + t[i]));
      L.push([new T.Vector3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), label]); };
    dim([x0, y0, z1 + off], [x1, y0, z1 + off], [0, tick, 0], "W " + mmIn(e.max[0] - e.min[0]));
    dim([x1 + off, y0, z1], [x1 + off, y1, z1], [tick, 0, 0], "H " + mmIn(e.max[1] - e.min[1]));
    dim([x1 + off, y0, z0], [x1 + off, y0, z1], [0, tick, 0], "D " + mmIn(e.max[2] - e.min[2]));
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pts, 3));
    this.dims = new T.LineSegments(g, new T.LineBasicMaterial({ color: 0x0b6bcb }));
    this.obj.add(this.dims);
    this.dimLbls = L.map(([v, text]) => { const el = h("span", { class: "v3lbl" }, text); this.lbls.append(el); return [v, el]; });
  }
  // ---- options: visibility, explode, tilt, dimensions
  apply(o, first) {
    const m = this.m, kindOn = (k) => m.options.some((x) => x.kind === k && o[x.id]);
    const ex = (kindOn("explode") && m.explode) || {};
    for (const mesh of this.meshes) {
      const p = mesh.userData.part, d = ex[p.grp];
      mesh.visible = m3PartOn(p, o);
      mesh.position.copy(mesh.userData.base);
      if (d) mesh.position.add(new this.T.Vector3(d[0] * MM, d[1] * MM, d[2] * MM));
    }
    const tilt = m.tilt, tOn = !!(tilt && kindOn("tilt")), pv = (tilt && tilt.pivot) || [0, 0, 0];
    this.piv.rotation.x = tOn ? -tilt.deg * Math.PI / 180 : 0;
    this.piv.position.set(pv[0] * MM, (pv[1] + (tOn ? tilt.lift : 0)) * MM, pv[2] * MM);
    this.dims.visible = !!o.dims && !kindOn("explode");   // overall sizes don't apply to a separated unit
    const old = this.box && this.box.getSize(new this.T.Vector3());
    this.fitScene();
    const now = this.box.getSize(new this.T.Vector3());   // re-frame only when the model's extent changes a lot
    const moved = !old || [0, 1, 2].some((i) => Math.abs(now.getComponent(i) - old.getComponent(i)) > 0.15 * Math.max(old.getComponent(i), 0.2));
    if (first || moved) this.setView(this.view);
    this.markSel();
    this.req();
  }
  bounds() {
    const T = this.T, b = new T.Box3();
    this.root.updateMatrixWorld(true);
    for (const mesh of this.meshes) if (mesh.visible) b.expandByObject(mesh);
    if (this.dims && this.dims.visible) b.expandByObject(this.dims);
    return b;
  }
  fitScene() {
    const b = this.bounds(), c = b.getCenter(new this.T.Vector3()), sz = b.getSize(new this.T.Vector3());
    const r = Math.max(sz.x, sz.y, sz.z);
    this.ground.position.set(c.x, b.min.y - 0.001, c.z);
    this.ground.scale.set(r * 4, r * 4, 1);
    const k = this.key, sh = k.shadow.camera;
    k.target.position.copy(c); k.position.set(c.x - r * 0.9, c.y + r * 1.8, c.z + r * 1.3);
    sh.left = -r * 1.3; sh.right = r * 1.3; sh.top = r * 1.3; sh.bottom = -r * 1.3; sh.near = 0.01; sh.far = r * 6; sh.updateProjectionMatrix();
    this.box = b;
  }
  setView(v) {
    const T = this.T; this.view = v;
    const b = this.box || this.bounds(), c = b.getCenter(new T.Vector3());
    const dir = new T.Vector3(...(V3_DIRS[v] || V3_DIRS.iso)).normalize();
    const right = new T.Vector3().crossVectors(new T.Vector3(0, 1, 0), dir).normalize(), up = new T.Vector3().crossVectors(dir, right);
    const tv = Math.tan(this.cam.fov * Math.PI / 360), th = tv * (this.cam.aspect || 1);
    let dist = 0;   // nearest camera distance that keeps every bounding-box corner inside the frame
    for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) {
      const p = new T.Vector3(x, y, z).sub(c), dz = p.dot(dir);
      dist = Math.max(dist, dz + Math.abs(p.dot(right)) / th, dz + Math.abs(p.dot(up)) / tv);
    }
    dist *= 1.12;
    this.cam.position.copy(c).addScaledVector(dir, dist);
    this.cam.near = dist / 60; this.cam.far = dist * 12; this.cam.updateProjectionMatrix();
    this.ctl.target.copy(c); this.ctl.update();
    this.req();
  }
  // ---- picking
  bindPointer() {
    let down = null;
    this.canvas.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
    this.canvas.addEventListener("pointerup", (e) => {
      if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) { down = null; return; }
      down = null;
      const r = this.canvas.getBoundingClientRect(), T = this.T;
      const ray = new T.Raycaster(); ray.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), this.cam);
      const hit = ray.intersectObjects(this.meshes.filter((x) => x.visible), false)[0];
      this.select(hit ? hit.object.userData.part.name : null);
    });
  }
  select(name) {
    this.sel = name === this.sel ? null : name;
    S.m3sel = S.m3sel || {}; S.m3sel[this.m.id] = this.sel;
    this.markSel(); this.req();
    if (this.onSelect) this.onSelect(this.sel);
  }
  markSel() {
    for (const mesh of this.meshes) {
      const p = mesh.userData.part, base = this.mats[p.mat];
      if (this.sel && p.name === this.sel) {
        if (!this.hiMats[p.mat]) { const hm = base.clone(); hm.emissive = new this.T.Color(0x1d6fe0); hm.emissiveIntensity = 0.55; if (hm.transparent) hm.opacity = Math.min(1, hm.opacity * 2.4); this.hiMats[p.mat] = hm; }
        mesh.material = this.hiMats[p.mat];
      } else mesh.material = base;
    }
  }
  // ---- drawing
  resize() {
    const w = this.wrap.clientWidth, hh = this.wrap.clientHeight;
    if (!w || !hh) return;
    this.renderer.setSize(w, hh, false);
    this.cam.aspect = w / hh; this.cam.updateProjectionMatrix();
    if (!this.sized) { this.sized = true; this.setView(this.view); }
    this.req();
  }
  req() { if (!this.raf) this.raf = requestAnimationFrame(() => { this.raf = 0; this.draw(); }); }
  draw() {
    if (this.dead) return;
    this.renderer.render(this.scene, this.cam);
    const w = this.wrap.clientWidth, hh = this.wrap.clientHeight, on = this.dims.visible;
    this.obj.updateMatrixWorld(true);
    for (const [v, el] of this.dimLbls) {
      const p = v.clone().applyMatrix4(this.obj.matrixWorld).project(this.cam);
      const vis = on && p.z < 1 && Math.abs(p.x) < 1.05 && Math.abs(p.y) < 1.05;
      el.style.display = vis ? "" : "none";
      if (!vis) continue;
      const lw = el.offsetWidth, lh = el.offsetHeight;   // keep the label inside the viewer
      const x = Math.min(Math.max((p.x + 1) / 2 * w, lw / 2 + 4), w - lw / 2 - 4), y = Math.min(Math.max((1 - p.y) / 2 * hh, lh / 2 + 4), hh - lh / 2 - 4);
      el.style.transform = `translate(-50%, -50%) translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
    }
  }
  dispose() {
    this.dead = true; this.ctl.dispose();
    if (this.ro) this.ro.disconnect(); else window.removeEventListener("resize", this.onWin);
    this.scene.traverse((x) => { if (x.geometry) x.geometry.dispose(); });
    Object.values(this.mats).concat(Object.values(this.hiMats), [this.edgeMat, this.ground.material, this.dims.material]).forEach((x) => x.dispose());
    this.renderer.dispose(); this.renderer.forceContextLoss();
  }
}

function v3Release() { if (S.v3) { S.v3.dispose(); S.v3 = null; } }

// ------------------------------------------------------------------ 2D fallback (no WebGL): front and left elevations
function m3Elev(m, view, o) {
  const M = PK.m3d.materials, items = [];
  for (const p of m.parts) {
    if (!m3PartOn(p, o) || p.frame === "world") continue;
    const [x, y, z] = p.at;
    let s3, round = false;
    if (p.shape === "box") s3 = p.size;
    else { const [dia, len] = p.size, ax = p.axis; s3 = ax === "x" ? [len, dia, dia] : ax === "y" ? [dia, len, dia] : [dia, dia, len];
      round = (view === "front" && ax === "z") || (view === "left" && ax === "x"); }
    const [u, w, depth] = view === "front" ? [x, s3[0], z] : [z, s3[2], -x];
    items.push({ u, y, w, ht: s3[1], depth, round, mat: M[p.mat], clear: p.grp === "Clearances", p });
  }
  items.sort((a, b) => (b.clear - a.clear) || (a.depth - b.depth));   // clearance zones underneath, then far to near
  const u0 = Math.min(...items.map((it) => it.u - it.w / 2)), u1 = Math.max(...items.map((it) => it.u + it.w / 2));
  const y0 = Math.min(...items.map((it) => it.y - it.ht / 2)), y1 = Math.max(...items.map((it) => it.y + it.ht / 2)), pad = 40;
  const ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `${u0 - pad} ${-(y1 + pad)} ${u1 - u0 + 2 * pad} ${y1 - y0 + 2 * pad}`); svg.setAttribute("class", "v3svg");
  svg.setAttribute("role", "img"); svg.setAttribute("aria-label", `${view === "front" ? "Front" : "Left side"} elevation of ${m.title}`);
  for (const it of items) {
    const el = document.createElementNS(ns, it.round ? "ellipse" : "rect");
    if (it.round) { el.setAttribute("cx", it.u); el.setAttribute("cy", -it.y); el.setAttribute("rx", it.w / 2); el.setAttribute("ry", it.ht / 2); }
    else { el.setAttribute("x", it.u - it.w / 2); el.setAttribute("y", -(it.y + it.ht / 2)); el.setAttribute("width", it.w); el.setAttribute("height", it.ht); }
    el.setAttribute("fill", it.mat[0]); el.setAttribute("fill-opacity", it.mat[3]);
    el.setAttribute("stroke", it.clear ? it.mat[0] : "#1b232b"); el.setAttribute("stroke-width", "1.2"); el.setAttribute("stroke-opacity", it.clear ? ".6" : ".55");
    const t = document.createElementNS(ns, "title"); t.textContent = it.p.name; el.append(t);
    svg.append(el);
  }
  return svg;
}

// ------------------------------------------------------------------ screens
function m3Card(m) {
  const col = BRAND_COLOR[m.brand], [W, H, D] = m.dims;
  return card([
    h("div", { class: "row", style: { gap: "12px" } }, iconTile("view_in_ar", col, alpha(col, 0.14)),
      h("div", { class: "col g2 grow" }, tx(m.title, 16, { weight: 700, cls: "clamp2" }), tx(`${W} × ${H} × ${D} mm (W × H × D)`, 12, { color: "var(--muted)", mono: true }))),
    h("div", { class: "clamp2 muted", style: { fontSize: "14px", marginTop: "10px" } }, m.summary),
  ], { onclick: () => goRoute("/m3d/" + m.id), cls: "m3card" });
}
function models3dTab() {
  const list = (PK.m3dList || []).filter((m) => matchSel(m.models));
  const groups = groupByBrand(list);
  const out = [callout("info", "3D models from the manuals",
    "Built from the dimensioned drawings in each manual: overall size, mounting brackets, knock-outs and clearances. Tap a part to see what it is and where its numbers come from. Parts scaled from a drawing are marked approximate.")];
  out.push(brandJump(groups, "models"));
  groups.forEach(([b, g], i) => { out.push(brandHeader(b, `${g.length} ${g.length === 1 ? "model" : "models"}`, { first: i === 0 })); out.push(h("div", { class: "grid two" }, g.map(m3Card))); });
  if (!list.length) out.push(callout("info", PK.m3dList && PK.m3dList.length ? "No 3D model for this filter" : "No 3D models in this data pack",
    PK.m3dList && PK.m3dList.length ? "3D models exist for CPS SCA36-60, CPS SCA25 and SolarEdge Synergy - pick 'All' or one of those brands." : "Update the data pack in Settings."));
  return page(out, 1100);
}
function model3dView(id) {
  const m = PK.m3dById[id], o = m3Opts(m);
  if (S.v3 && S.v3.m.id !== id) v3Release();
  if (!S.v3 && !S.v3fail) {
    try { S.v3 = new V3(m); S.v3.onSelect = () => render(); } catch (err) { console.warn("3D unavailable", err); S.v3fail = String(err && err.message || err); }
  }
  const v = S.v3, selName = v ? v.sel : (S.m3sel || {})[id] || null;
  const setO = (k, val) => { o[k] = val; if (v) v.apply(o); render(); };
  const optChip = (k, label, note) => h("label", { class: "v3opt" + (o[k] ? " on" : ""), title: note || null },
    h("input", { type: "checkbox", checked: !!o[k], onchange: (e) => setO(k, e.target.checked) }), h("span", null, label));
  const blocks = [];
  if (v) {
    const bar = h("div", { class: "v3bar" }, seg(V3_VIEWS, v.view, (k) => { v.setView(k); render(); }),
      h("button", { class: "ibtn v3reset", type: "button", title: "Reset view", "aria-label": "Reset view", onclick: () => { v.setView(v.view); } }, icon("center_focus_strong", 20)));
    blocks.push(card(h("div", { class: "col g12" }, bar, v.wrap,
      tx("Drag to rotate · pinch or scroll to zoom · two-finger or right-drag to pan · tap a part for details", 12, { color: "var(--muted)" })), { padding: 12 }));
  } else {
    blocks.push(callout("caution", "3D view not available on this device", `WebGL couldn't start (${S.v3fail}). Showing flat elevations instead.`));
    blocks.push(card(h("div", { class: "v3elev" }, h("figure", null, m3Elev(m, "front", o), h("figcaption", null, "Front")),
      h("figure", null, m3Elev(m, "left", o), h("figcaption", null, "Left side"))), { padding: 12 }));
  }
  const opts = v ? [optChip("dims", "Dimensions"), ...m.options.map((x) => optChip(x.id, x.label, x.note))]
    : m.options.filter((x) => x.kind === "show").map((x) => optChip(x.id, x.label, x.note));   // flat views: show / hide only
  const notes = m.options.filter((x) => x.note && o[x.id]).map((x) => x.note);
  if (m.options.some((x) => x.kind === "tilt" && o[x.id]) && !o.shade && m.options.some((x) => x.id === "shade")) notes.unshift("Tilted in direct sun: the shade cover is required.");
  blocks.push(card(h("div", { class: "col g10" }, sectionTitle("Show", "layers"), h("div", { class: "row wrap", style: { gap: "8px" } }, opts),
    notes.length ? callout("caution", "Note", bullets(notes, 13)) : null)));
  const part = selName ? m.parts.find((p) => p.name === selName) : null;
  blocks.push(card(h("div", { class: "col g8" }, sectionTitle(part ? part.name : "Tap a part", "touch_app"),
    part ? h("div", { class: "row wrap", style: { gap: "6px" } }, pill(part.grp, "var(--muted)", "var(--chip)"),
      part.approx ? pill("Approximate - scaled from a drawing", S.dark ? "#F0B33B" : "#A35F00", S.dark ? "#372A0E" : "#FDF0D5") : pill("From a dimensioned figure", S.dark ? "#4ADE80" : "#15803D", S.dark ? "#12321F" : "#DDF5E5")) : null,
    tx(part ? part.info : "Select any part of the model - or a name below - to see what it does, torques and service notes.", 14, { sel: true }),
    m3PartList(m, o, selName, (nm) => { if (v) v.select(nm); else { S.m3sel = S.m3sel || {}; S.m3sel[id] = nm === selName ? null : nm; render(); } }))));
  blocks.push(card(h("div", { class: "col g10" }, sectionTitle("Size and mounting", "straighten"),
    h("div", null, [["Size (W × H × D)", m.dims.join(" × ") + " mm (" + m.dims.map((x) => (x / 25.4).toFixed(1)).join(" × ") + " in)"], ["Weight", m.weight], ...m.facts]
      .map(([k, val], i) => h("div", { class: "specrow" + (i % 2 ? " z" : "") }, h("div", { class: "k" }, k), h("div", { class: "v sel" }, val)))),
    m.notes.map((n) => tx(n, 12, { color: "var(--muted)", italic: true })))));
  blocks.push(card(h("div", { class: "col g8" }, sectionTitle("Sources", "menu_book"), m.sources.map((src) => h("div", { class: "docl" }, icon("description", 16, "var(--muted)"), h("span", null, PK.cite(src)))))));
  return [appBar(m.title), page(blocks, 1100)];
}
function m3PartList(m, o, selName, onPick) {
  const groups = new Map();
  for (const p of m.parts) {
    if (!m3PartOn(p, o)) continue;
    const g = groups.get(p.grp) || new Set(); g.add(p.name); groups.set(p.grp, g);
  }
  const rows = [...groups].map(([g, names]) => h("div", { class: "col g6" }, h("div", { class: "lb muted", style: { fontSize: "12px", fontWeight: 700 } }, g),
    h("div", { class: "row wrap", style: { gap: "6px" } }, [...names].map((nm) => h("button", { type: "button", class: "mchip" + (nm === selName ? " on" : ""), onclick: () => onPick(nm) }, nm)))));
  const d = expander(`Parts list (${[...groups.values()].reduce((a, s) => a + s.size, 0)})`, "layers", h("div", { class: "col g12" }, rows), { more: true, open: !!S.m3plOpen });
  d.addEventListener("toggle", () => { S.m3plOpen = d.open; });   // stays open while you pick parts
  return d;
}
