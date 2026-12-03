"""3D models tab (Flet). The interactive WebGL viewer lives in the browser build; here each model is drawn as
front and left-side elevations from the same part list (pack["models3d"], millimetres), with the same options,
parts list and part details, plus a button that opens the 3D view in the browser."""
from __future__ import annotations

import flet as ft
import flet.canvas as cv

from .widgets import T, bullets, callout, card, icon_tile, pill, section_title

SITE_URL = "https://asarabiapersonal.github.io/SolarTroubleshooter/"


def models(app):
    return app.pack.raw.get("models3d", {}).get("models", [])


def _opts(app, m):
    store = app.__dict__.setdefault("m3_opts", {})
    if m["id"] not in store:
        store[m["id"]] = {"dims": True, **{o["id"]: bool(o["default"]) for o in m["options"]}}
    return store[m["id"]]


def part_on(p, o):
    hd = p.get("hide") or []
    return all(o.get(k) for k in (p.get("opt") or [])) and not any(o.get(k) for k in ([hd] if isinstance(hd, str) else hd))


def _extent(p):
    """Local extents (sx, sy, sz) in mm, unrotated (mirrors m3Extent in web/src/model3d.js)."""
    def ax(a, b):
        return {"x": (a, b, b), "y": (b, a, b), "z": (b, b, a)}[p["axis"]]
    sh = p["shape"]
    if sh == "box":
        return tuple(p["size"])
    if sh == "grid":
        return tuple(v + (n - 1) * q for v, n, q in zip(p["size"], p["n"], p["pitch"]))
    if sh == "cyl":
        return ax(p["size"][1], p["size"][0])
    if sh == "ring":
        return ax(p["size"][1], p["size"][0] + p["size"][1])
    if sh == "lathe":
        hs = [q[1] for q in p["prof"]]
        return ax(max(hs) - min(hs), 2 * max(q[0] for q in p["prof"]))
    if sh == "ext":
        us, vs = [q[0] for q in p["pts"]], [q[1] for q in p["pts"]]
        du, dv = max(us) - min(us), max(vs) - min(vs)
        return {"z": (du, dv, p["depth"]), "x": (p["depth"], dv, du), "y": (du, p["depth"], dv)}[p["axis"]]
    return (0, 0, 0)


def _centre(p):
    x, y, z = p["at"]
    if p["shape"] == "ext":
        us, vs = [q[0] for q in p["pts"]], [q[1] for q in p["pts"]]
        cu, cv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
        return {"z": (x + cu, y + cv, z), "x": (x, y + cv, z + cu), "y": (x + cu, y, z + cv)}[p["axis"]]
    if p["shape"] == "lathe":
        hs = [q[1] for q in p["prof"]]
        c = (max(hs) + min(hs)) / 2
        return {"x": (x + c, y, z), "y": (x, y + c, z), "z": (x, y, z + c)}[p["axis"]]
    return (x, y, z)


def elevation_items(m, view, o):
    """Primitives for a front (x, y) or left-side (z, y) elevation, clearance zones first, then far to near
    (mirrors m3Prims in web/src/model3d.js)."""
    front = view == "front"
    look = "z" if front else "x"
    proj = (lambda q: (q[0], q[1], q[2])) if front else (lambda q: (q[2], q[1], -q[0]))
    out = []
    for p in m["parts"]:
        if not part_on(p, o) or p.get("frame") == "world":
            continue
        clear = p["grp"] == "Clearances"
        base = {"mat": p["mat"], "name": p["name"], "clear": clear}
        if p["shape"] == "tube":
            pts = [proj(q) for q in p["path"]]
            out.append({**base, "k": "line", "pts": [(q[0], q[1]) for q in pts], "w": p["dia"], "depth": max(q[2] for q in pts)})
            continue
        cu, cy, cd = proj(_centre(p))
        e = _extent(p)
        ew, eh = (e[0], e[1]) if front else (e[2], e[1])
        if p["shape"] == "ext" and p["axis"] == look:
            off = (p["at"][0], p["at"][1]) if front else (p["at"][2], p["at"][1])
            pts = [(off[0] + u, off[1] + v) for u, v in p["pts"]]
            holes = [[(off[0] + u, off[1] + v) for u, v in hl] for hl in p.get("holes") or []]
            out.append({**base, "k": "poly", "pts": pts, "holes": holes, "depth": cd})
        elif p["shape"] in ("cyl", "lathe", "ring") and p["axis"] == look:
            out.append({**base, "k": "ring" if p["shape"] == "ring" else "ellipse", "u": cu, "y": cy, "w": ew, "h": eh,
                        "sw": p["size"][1] if p["shape"] == "ring" else 0, "depth": cd})
        elif p["shape"] == "grid":
            nx, ny, nz = p["n"]
            px, py, pz = p["pitch"]
            sw, sh = (p["size"][0], p["size"][1]) if front else (p["size"][2], p["size"][1])
            nu, pu = (nx, px) if front else (nz, pz)
            for a in range(nu):
                for bb in range(ny):
                    out.append({**base, "k": "rect", "u": cu + (a - (nu - 1) / 2) * pu, "y": cy + (bb - (ny - 1) / 2) * py, "w": sw, "h": sh, "depth": cd})
        else:
            out.append({**base, "k": "rect", "u": cu, "y": cy, "w": ew, "h": eh, "depth": cd})
    out.sort(key=lambda it: (not it["clear"], it["depth"]))
    return out


def _elev(app, m, view, o, width):
    p = app.p
    mats = app.pack.raw["models3d"]["materials"]
    items = elevation_items(m, view, o)
    xs, ys = [], []
    for it in items:
        if "pts" in it:
            xs += [q[0] for q in it["pts"]]
            ys += [q[1] for q in it["pts"]]
        else:
            xs += [it["u"] - it["w"] / 2, it["u"] + it["w"] / 2]
            ys += [it["y"] - it["h"] / 2, it["y"] + it["h"] / 2]
    u0, u1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    pad = 40
    W, H = (u1 - u0) + 2 * pad, (y1 - y0) + 2 * pad
    sc = min(width / W, 360 / H)
    X = lambda u: (u - u0 + pad) * sc
    Y = lambda v: (y1 + pad - v) * sc
    shapes = []
    for it in items:
        col, op = mats[it["mat"]][0], mats[it["mat"]][3]
        fill = ft.Paint(color=ft.Colors.with_opacity(op, col) if op < 1 else col, style=ft.PaintingStyle.FILL)
        sw = 1 if (it.get("w", 30) > 25 or "pts" in it) else 0.5
        edge = ft.Paint(color=ft.Colors.with_opacity(0.6, col) if it["clear"] else ft.Colors.with_opacity(0.5, "#1B232B"),
                        stroke_width=sw, style=ft.PaintingStyle.STROKE)
        k = it["k"]
        if k == "line":
            elems = [cv.Path.MoveTo(X(it["pts"][0][0]), Y(it["pts"][0][1]))] + [cv.Path.LineTo(X(a), Y(b)) for a, b in it["pts"][1:]]
            shapes.append(cv.Path(elems, paint=ft.Paint(color=col, stroke_width=max(1, it["w"] * sc), style=ft.PaintingStyle.STROKE,
                                                        stroke_cap=ft.StrokeCap.ROUND, stroke_join=ft.StrokeJoin.ROUND)))
        elif k == "poly":
            area = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))
            outer = it["pts"]
            rings = [outer] + [hl if area(hl) * area(outer) < 0 else hl[::-1] for hl in it["holes"]]   # opposite winding = hole (non-zero fill)
            elems = []
            for ring in rings:
                elems += [cv.Path.MoveTo(X(ring[0][0]), Y(ring[0][1]))] + [cv.Path.LineTo(X(a), Y(b)) for a, b in ring[1:]] + [cv.Path.Close()]
            shapes += [cv.Path(elems, paint=fill), cv.Path(elems, paint=edge)]
        elif k in ("ellipse", "ring"):
            x, y, w, h = X(it["u"] - (it["w"] - it["sw"]) / 2), Y(it["y"] + (it["h"] - it["sw"]) / 2), (it["w"] - it["sw"]) * sc, (it["h"] - it["sw"]) * sc
            if k == "ring":
                shapes.append(cv.Oval(x, y, w, h, ft.Paint(color=col, stroke_width=max(0.5, it["sw"] * sc), style=ft.PaintingStyle.STROKE)))
            else:
                shapes += [cv.Oval(x, y, w, h, fill), cv.Oval(x, y, w, h, edge)]
        else:
            x, y, w, h = X(it["u"] - it["w"] / 2), Y(it["y"] + it["h"] / 2), it["w"] * sc, it["h"] * sc
            shapes += [cv.Rect(x, y, w, h, paint=fill), cv.Rect(x, y, w, h, paint=edge)]
    return ft.Column([ft.Container(cv.Canvas(shapes=shapes, width=W * sc, height=H * sc), width=W * sc, height=H * sc),
                      T("Front" if view == "front" else "Left side", size=12, weight=ft.FontWeight.W_700, color=p.muted)],
                     spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER)


def _card(app, m):
    from .screens import BRAND_COLOR  # local import avoids a cycle
    p = app.p
    col = BRAND_COLOR[m["brand"]]
    w, h, d = m["dims"]
    return card(ft.Column([
        ft.Row([icon_tile(ft.Icons.VIEW_IN_AR, col, ft.Colors.with_opacity(0.14, col)),
                ft.Column([T(m["title"], size=16, weight=ft.FontWeight.W_700, color=p.ink, max_lines=2),
                           T(f"{w:g} × {h:g} × {d:g} mm (W × H × D)", size=12, color=p.muted, mono=True)], spacing=2, expand=True)],
               spacing=12),
        T(m["summary"], size=14, color=p.muted, max_lines=2),
    ], spacing=10), p, padding=16, on_click=lambda e, i=m["id"]: app.go(f"/m3d/{i}"), col={"xs": 12, "md": 6})


def tab(app):
    """Home-screen tab: one card per model, grouped by brand like the other tabs."""
    from .screens import brand_header, brand_jump, group_by_brand, _pad
    p = app.p
    pad = _pad(app, 1100)
    controls = [callout("info", "3D models from the manuals",
                        "Built from the dimensioned drawings in each manual: overall size, mounting brackets, knock-outs "
                        "and clearances. Here they're drawn as front and side views - 'Open 3D view' shows the "
                        "interactive model in your browser.", p)]
    items = [m for m in models(app) if app.match(m["models"])]
    groups = group_by_brand(app, items)
    lv_holder = {}
    jump = brand_jump(app, groups, lv_holder, "models")
    if jump:
        controls.append(jump)
    sections = []
    for i, (b, group) in enumerate(groups):
        sections.append(brand_header(app, b, f"{len(group)} {'model' if len(group) == 1 else 'models'}", first=i == 0))
        sections.append(ft.ResponsiveRow([_card(app, m) for m in group], spacing=12, run_spacing=12))
    if not items:
        sections.append(callout("info", "No 3D model for this filter" if models(app) else "No 3D models in this data pack",
                                "Pick 'All' or CPS / SolarEdge." if models(app) else "Update the data pack in Settings.", p))
    controls.append(ft.Column(sections, spacing=14))
    lv = ft.ListView(controls, spacing=14, padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28), expand=True)
    lv_holder["lv"] = lv
    return lv


def build(app, mid, route):
    p = app.p
    m = next(x for x in models(app) if x["id"] == mid)
    o = _opts(app, m)
    side = app.side_pad(1100)
    avail = max(260, min(app.width, 1100) - 2 * side - 40)
    sel = app.__dict__.setdefault("m3_sel", {}).get(mid)

    def set_opt(k, v):
        o[k] = v
        app.render()

    def pick(name):
        app.m3_sel[mid] = None if name == sel else name
        app.render()

    async def open3d(e):
        await app.open_url(f"{SITE_URL}#/m3d/{mid}")

    views_w = avail if app.width < 700 else avail / 2 - 8
    elev = ft.ResponsiveRow([ft.Container(_elev(app, m, v, o, views_w), col={"xs": 12, "md": 6}, alignment=ft.Alignment.CENTER)
                             for v in ("front", "left")], spacing=16, run_spacing=16)
    blocks = [card(ft.Column([
        ft.Row([section_title("Front and side views", p, ft.Icons.VIEW_IN_AR),
                ft.FilledButton("Open 3D view", icon=ft.Icons.OPEN_IN_NEW, on_click=open3d)],
               alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True, run_spacing=8),
        elev,
        T("The interactive 3D model (rotate, zoom, tap parts) opens in the browser version of this app.", size=12, color=p.muted),
    ], spacing=12), p, padding=14)]

    chk = [ft.Checkbox(label=x["label"], value=bool(o.get(x["id"])), on_change=lambda e, k=x["id"]: set_opt(k, e.control.value))
           for x in m["options"] if x["kind"] == "show" and x["id"] != "rack"]
    notes = [x["note"] for x in m["options"] if x.get("note") and o.get(x["id"])]
    blocks.append(card(ft.Column([section_title("Show", p, ft.Icons.LAYERS), ft.Row(chk, wrap=True, spacing=6, run_spacing=0)]
                                 + ([callout("caution", "Note", [bullets(notes, p, size=13)], p)] if notes else []), spacing=10), p))

    part = next((x for x in m["parts"] if x["name"] == sel), None) if sel else None
    names: dict[str, list[str]] = {}
    for x in m["parts"]:
        if part_on(x, o) and x["name"] not in names.setdefault(x["grp"], []):
            names[x["grp"]].append(x["name"])
    chips = []
    for g, ns in names.items():
        chips.append(T(g, size=12, weight=ft.FontWeight.W_700, color=p.muted))
        chips.append(ft.Row([ft.Container(T(n, size=13, weight=ft.FontWeight.W_600, color=p.on_primary if n == sel else p.ink),
                                          bgcolor=p.primary if n == sel else p.chip, border_radius=18, ink=True,
                                          padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                                          on_click=lambda e, n=n: pick(n)) for n in ns], wrap=True, spacing=6, run_spacing=6))
    info = [section_title(part["name"] if part else "Pick a part", p, ft.Icons.TOUCH_APP)]
    if part:
        info.append(ft.Row([pill(part["grp"], p.muted, p.chip),
                            pill("Approximate - scaled from a drawing", "#A35F00", "#FDF0D5") if part["approx"]
                            else pill("From a dimensioned figure", "#15803D", "#DDF5E5")], wrap=True, spacing=6))
    info.append(T(part["info"] if part else "Choose a part below to see what it does, torques and service notes.", size=14, color=p.ink, selectable=True))
    info.append(ft.ExpansionTile(title=T(f"Parts list ({sum(len(v) for v in names.values())})", size=14, weight=ft.FontWeight.W_600, color=p.primary),
                                 controls=[ft.Container(ft.Column(chips, spacing=8), padding=ft.Padding.only(left=8, right=8, bottom=8))],
                                 expanded=bool(app.__dict__.get("m3_list_open")),
                                 on_change=lambda e: app.__dict__.__setitem__("m3_list_open", e.data == "true" or e.data is True)))
    blocks.append(card(ft.Column(info, spacing=8), p))

    rows = [("Size (W × H × D)", " × ".join(f"{v:g}" for v in m["dims"]) + " mm (" + " × ".join(f"{v / 25.4:.1f}" for v in m["dims"]) + " in)"),
            ("Weight", m["weight"])] + [tuple(f) for f in m["facts"]]
    spec = [ft.Container(ft.ResponsiveRow([ft.Container(T(k, size=13, color=p.muted, weight=ft.FontWeight.W_600), col={"xs": 12, "md": 5}),
                                           ft.Container(T(v, size=14, color=p.ink, selectable=True), col={"xs": 12, "md": 7})], spacing=8),
                         bgcolor=ft.Colors.with_opacity(0.6, p.surface2) if i % 2 else None, border_radius=8,
                         padding=ft.Padding.symmetric(horizontal=12, vertical=9)) for i, (k, v) in enumerate(rows)]
    blocks.append(card(ft.Column([section_title("Size and mounting", p, ft.Icons.STRAIGHTEN), ft.Column(spec, spacing=0)]
                                 + [T(n, size=12, color=p.muted, italic=True) for n in m["notes"]], spacing=10), p))
    blocks.append(card(ft.Column([section_title("Sources", p, ft.Icons.MENU_BOOK)]
                                 + [ft.Row([ft.Icon(ft.Icons.DESCRIPTION_OUTLINED, size=16, color=p.muted),
                                            T(app.pack.cite(s), size=13, color=p.ink, expand=True)], spacing=8)
                                    for s in m["sources"]], spacing=8), p))
    return ft.View(
        route=route, bgcolor=p.bg, padding=0,
        appbar=ft.AppBar(title=T(m["title"], size=17, color=p.ink, weight=ft.FontWeight.W_600, max_lines=1),
                         bgcolor=p.chrome_hi, color=p.ink, elevation_on_scroll=0),
        controls=[ft.ListView(blocks, spacing=14, expand=True, padding=ft.Padding.only(left=side, right=side, top=16, bottom=32))])
