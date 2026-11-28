"""Strings tab: size PV strings for a 2- or 3-MPPT string inverter and draw the wiring as a 2D diagram.

Electrical model and checks live in pvcalc.py (unit-tested). This file is UI only: controls, per-MPPT
steppers, a canvas wiring diagram (modules in series, + / - home-runs, fused inputs / Y-branch /
combiner, MPPT blocks, DC/AC stage, 3-phase output) and the check list.
"""
from __future__ import annotations

import dataclasses

import flet as ft
import flet.canvas as cv

from .data import c2f, f2c, f_num, temp_text
from .pv_presets import CONNECTIONS, INVERTERS, MODULES
from .pvcalc import Site, auto_size, evaluate
from .widgets import T, callout, card, glass_fill, lit_primary, section_title

STATUS = {"ok": "#16A34A", "warn": "#D97706", "fail": "#DC2626", "info": "#64748B"}
STATUS_ICON = {"ok": ft.Icons.CHECK_CIRCLE, "warn": ft.Icons.WARNING_AMBER_ROUNDED, "fail": ft.Icons.CANCEL,
               "info": ft.Icons.INFO_OUTLINE}
CONN_SHORT = {"fused": "Fused / string", "ybranch": "Y-branch", "combiner": "Combiner"}
EDIT_FIELDS = [("pmax", "Pmax (W)"), ("voc", "Voc (V)"), ("vmp", "Vmp (V)"), ("isc", "Isc (A)"), ("imp", "Imp (A)"),
               ("b_voc", "βVoc (%/°C)"), ("g_pmax", "γPmax (%/°C)"), ("a_isc", "αIsc (%/°C)"), ("noct", "NOCT (°C)"),
               ("v_sys", "Max system V"), ("fuse", "Max series fuse (A)")]
DEFAULT_INV = next(i for i, x in enumerate(INVERTERS) if x.ac_kw == 60)
DEFAULT_MOD = next(i for i, x in enumerate(MODULES) if x.pmax == 550)


# ------------------------------------------------------------------ state
def _st(app):
    st = app.__dict__.get("sv")
    if st is None:
        st = {"inv": DEFAULT_INV, "mod": DEFAULT_MOD, "mode": "fused", "t_min": -20.0, "t_high": 35.0, "roof": False,
              "ratio": 1.25, "plan": None, "edit": {}}
        app.sv = st
    return st


def apply_query(app, q: dict):
    """Deep links / tests: ?tab=strings&inv=6&mod=1&conn=ybranch"""
    st = _st(app)
    for key, lim in (("inv", len(INVERTERS)), ("mod", len(MODULES))):
        if key in q and q[key][0].isdigit() and int(q[key][0]) < lim:
            st[key], st["plan"], st["edit"] = int(q[key][0]), None, {} if key == "mod" else st["edit"]
    if "conn" in q and q["conn"][0] in CONN_SHORT:
        st["mode"], st["plan"] = q["conn"][0], None


def _module(st):
    base = MODULES[st["mod"]]
    return dataclasses.replace(base, **st["edit"]) if st["edit"] else base


def _site(st):
    return Site(t_min=st["t_min"], t_high=st["t_high"], roof_extra=10.0 if st["roof"] else 0.0)


# ------------------------------------------------------------------ small widgets
def _stepper(app, label, value, on_change, lo=0, hi=40):
    p = app.p

    def btn(icon, delta):
        return ft.IconButton(icon, icon_size=18, icon_color=p.primary,
                             disabled=not (lo <= value + delta <= hi),
                             on_click=lambda e: on_change(value + delta),
                             style=ft.ButtonStyle(bgcolor=p.chip, side=ft.BorderSide(1, p.glass_edge if p.dark else p.line)))

    return ft.Row([T(label, size=13, color=p.muted, expand=True), btn(ft.Icons.REMOVE, -1),
                   ft.Container(T(str(value), size=17, weight=ft.FontWeight.W_700, color=p.ink, mono=True,
                                  align=ft.TextAlign.CENTER), width=40, alignment=ft.Alignment.CENTER),
                   btn(ft.Icons.ADD, +1)], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER)


def _tile(app, label, value, sub=None, color=None):
    p = app.p
    items = [T(label.upper(), size=11, weight=ft.FontWeight.W_700, color=p.muted),
             T(value, size=20, weight=ft.FontWeight.W_700, color=color or p.ink, mono=True)]
    if sub:
        items.append(T(sub, size=12, color=p.muted))
    return card(ft.Column(items, spacing=2), p, padding=14, col={"xs": 6, "md": 4, "xl": 2})


# site temperatures are kept in °C (the math and the datasheets use °C) and shown in the chosen unit
def _t_val(app, c):
    return float(f_num(c2f(c))) if app.use_f else c


def _t_fmt(app, c, whole=False):
    if app.use_f:
        return f"{round(c2f(c)) if whole else f_num(c2f(c))} °F"
    return f"{c:.0f} °C" if whole else f"{c:g} °C"


def _t_unit(app):
    return "°F" if app.use_f else "°C"


def _field(app, label, value, on_set, width=None):
    p = app.p

    def commit(e):
        try:
            v = float(str(e.control.value).replace(",", "."))
        except ValueError:
            app.snack(f"{label}: enter a number")
            return
        on_set(v)

    return ft.TextField(value=f"{value:g}", label=label, dense=True, filled=True, fill_color=p.glass_hi,
                        border_radius=10, text_size=14, keyboard_type=ft.KeyboardType.NUMBER, width=width,
                        border_color=p.glass_edge if p.dark else p.line, on_blur=commit, on_submit=commit)


# ------------------------------------------------------------------ diagram
def _diagram(app, m, inv, plan, mode, res, avail_w):
    p = app.p
    MW, MH, GAP, ROW, HEAD, GGAP = 18, 28, 5, 48, 26, 18
    used = [n for n, s in plan if s]
    nmax = max(used or [1])
    x0 = 40
    arr_w = max(nmax * (MW + GAP) - GAP, 330)   # keep room for the MPPT header text on short strings
    route_w = 170 if mode == "combiner" else 120
    inv_x = x0 + arr_w + route_w
    inv_w, ac_w = 300, 130
    W = inv_x + inv_w + ac_w
    top = 62
    groups, y = [], top
    for k, (n, s) in enumerate(plan):
        gh = HEAD + max(s, 1) * ROW
        groups.append((k, n, s, y, gh))
        y += gh + GGAP
    H = y + 34
    sc = max(0.55, min(1.15, avail_w / W))

    pos_c = "#E5484D"
    neg_c = "#E2E8F0" if p.dark else "#1F2937"
    link_c = "#94A3B8"
    mod_fill, cell_c, frame_c = "#1D3557", "#4A6FA5", "#B8C7D9"
    dc_c = "#F59E0B"
    shapes = []

    def paint(color, w=2.0, fill=False):
        return ft.Paint(color=color, stroke_width=w * sc, style=ft.PaintingStyle.FILL if fill else ft.PaintingStyle.STROKE,
                        stroke_cap=ft.StrokeCap.ROUND)

    def line(x1, y1, x2, y2, color, w=2.0):
        shapes.append(cv.Line(x1 * sc, y1 * sc, x2 * sc, y2 * sc, paint(color, w)))

    def rect(x, y, w, h, fill=None, stroke=None, sw=1.0, r=0):
        if fill:
            shapes.append(cv.Rect(x * sc, y * sc, w * sc, h * sc, border_radius=r * sc, paint=paint(fill, fill=True)))
        if stroke:
            shapes.append(cv.Rect(x * sc, y * sc, w * sc, h * sc, border_radius=r * sc, paint=paint(stroke, sw)))

    def dot(x, y, color, r=3.2):
        shapes.append(cv.Circle(x * sc, y * sc, r * sc, paint(color, fill=True)))

    def text(x, y, value, size=10, color=None, bold=False):
        shapes.append(cv.Text(x * sc, y * sc, value, style=ft.TextStyle(
            size=max(7.0, size * sc), color=color or p.ink, weight=ft.FontWeight.W_700 if bold else ft.FontWeight.W_500)))

    def fuse(x, y):  # fuse symbol on a + conductor
        rect(x - 7, y - 3.5, 14, 7, fill=p.surface if not p.dark else "#0F172A", stroke=pos_c, sw=1.2, r=2)
        line(x - 4, y, x + 4, y, pos_c, 1.2)

    ac_v = inv.name.split(" · ")[2] if inv.name.count(" · ") >= 2 else ""
    text(x0 - 6, 10, f"{inv.short}  ·  {m.name}", 13, bold=True)
    text(x0 - 6, 30, {"fused": "Each string to its own fused input", "ybranch": "Two strings per input through Y-connectors",
                      "combiner": "External combiner per MPPT, one feeder to a fuse-bypass input"}[mode], 11, p.muted)

    # inverter enclosure
    rect(inv_x, top - 30, inv_w, H - top - 4, fill=ft.Colors.with_opacity(0.10 if p.dark else 0.55, "#FFFFFF"),
         stroke=p.glass_edge if p.dark else "#94A3B8", sw=1.4, r=16)
    text(inv_x + 16, top - 23, "STRING INVERTER", 10, p.muted, bold=True)
    dcac_x, dcac_y = inv_x + inv_w - 64, (top + H - 34) / 2 - 24
    blk_x, blk_w = inv_x + 20, inv_w - 120

    for k, n, s, gy, gh in groups:
        r = res[k]
        col = STATUS[r.status] if s else STATUS["info"]
        hdr = (f"MPPT {k + 1}  ·  {s} string{'s' if s != 1 else ''} × {n} modules  ·  {r.p_kw:.1f} kW" if s
               else f"MPPT {k + 1}  ·  unused")
        text(x0 - 6, gy + 2, hdr, 11.5, col if r.status in ("fail", "warn") else p.ink, bold=True)
        rows = []
        for j in range(s):
            ry = gy + HEAD + j * ROW
            my = ry + 2
            for i in range(n):
                mx = x0 + i * (MW + GAP)
                rect(mx, my, MW, MH, fill=mod_fill, stroke=frame_c, sw=0.8, r=2)
                line(mx + MW / 2, my + 2, mx + MW / 2, my + MH - 2, cell_c, 0.7)
                line(mx + 2, my + MH / 3, mx + MW - 2, my + MH / 3, cell_c, 0.7)
                line(mx + 2, my + 2 * MH / 3, mx + MW - 2, my + 2 * MH / 3, cell_c, 0.7)
                if i < n - 1:
                    line(mx + MW, my + MH / 2, mx + MW + GAP, my + MH / 2, link_c, 1.6)
            x_end = x0 + n * (MW + GAP) - GAP
            py, ny = my + MH / 2, ry + ROW - 10
            line(x0, py, x0 - 12, py, neg_c, 2)
            line(x0 - 12, py, x0 - 12, ny, neg_c, 2)
            text(x_end + 4, py - 15, "+", 11, pos_c, bold=True)
            text(x0 - 26, py - 8, "-", 13, neg_c, bold=True)
            text(x0 + 4, ny - 1, f"S{j + 1}  Voc {r.voc_cold / 1:,.0f} V @ {_t_fmt(app, app.sv['t_min'])}", 9,
                 STATUS["fail"] if r.voc_cold > min(inv.vdc_max, m.v_sys) else p.muted)
            rows.append((x_end, py, ny))

        # ---- routing to the inverter
        mid = gy + HEAD + max(s, 1) * ROW / 2
        terms = []   # (y_plus, y_minus, kind) entering the MPPT block
        if mode == "fused":
            for x_end, py, ny in rows:
                line(x_end, py, blk_x, py, pos_c, 2)
                line(x0 - 12, ny, blk_x, ny, neg_c, 2)
                terms.append((py, ny, "fuse"))
        elif mode == "ybranch":
            xn = x0 + arr_w + route_w * 0.55
            for q in range(0, s, 2):
                pair = rows[q:q + 2]
                if len(pair) == 1:
                    x_end, py, ny = pair[0]
                    line(x_end, py, blk_x, py, pos_c, 2)
                    line(x0 - 12, ny, blk_x, ny, neg_c, 2)
                    terms.append((py, ny, "fuse"))
                    continue
                yp = (pair[0][1] + pair[1][1]) / 2
                yn = (pair[0][2] + pair[1][2]) / 2 + 6
                for x_end, py, ny in pair:
                    line(x_end, py, xn - 22, py, pos_c, 2)
                    line(xn - 22, py, xn, yp, pos_c, 2)
                    if r.fuses_required:      # back-feed above the module fuse rating → fuse in each Y leg
                        fuse(xn - 44, py)
                    line(x0 - 12, ny, xn - 10, ny, neg_c, 2)
                    line(xn - 10, ny, xn + 12, yn, neg_c, 2)
                dot(xn, yp, pos_c)
                dot(xn + 12, yn, neg_c)
                text(xn - 6, yp - 18, "Y", 10, p.muted, bold=True)
                if r.fuses_required and q == 0:
                    text(xn - 70, pair[0][1] - 27, "in-line fuses", 8.5, p.muted)
                line(xn, yp, blk_x, yp, pos_c, 2.6)
                line(xn + 12, yn, blk_x, yn, neg_c, 2.6)
                terms.append((yp, yn, "fuse"))
        else:  # combiner
            cx = x0 + arr_w + 30
            cw = 86
            y1, y2 = gy + HEAD - 6, gy + gh - 4
            rect(cx, y1, cw, y2 - y1, fill=ft.Colors.with_opacity(0.12 if p.dark else 0.65, "#FFFFFF"),
                 stroke="#94A3B8", sw=1.2, r=8)
            text(cx + 6, y1 + 3, "COMBINER", 8.5, p.muted, bold=True)
            bus_p, bus_n = cx + cw - 26, cx + cw - 12
            for x_end, py, ny in rows:
                line(x_end, py, bus_p, py, pos_c, 2)
                fuse(cx + 22, py)
                line(x0 - 12, ny, bus_n, ny, neg_c, 2)
                dot(bus_p, py, pos_c, 2.6)
                dot(bus_n, ny, neg_c, 2.6)
            if rows:
                line(bus_p, rows[0][1], bus_p, rows[-1][1], pos_c, 3)
                line(bus_n, rows[0][2], bus_n, rows[-1][2], neg_c, 3)
                fp, fn = mid - 7, mid + 7
                line(bus_p, fp, blk_x, fp, pos_c, 3.6)
                line(bus_n, fn, blk_x, fn, neg_c, 3.6)
                text(cx + cw + 6, fp - 16, f"{r.i_max:.0f} A max", 9, p.muted)
                terms.append((fp, fn, "bypass"))

        # ---- MPPT block inside the inverter
        by1, by2 = gy + 2, gy + gh - 4
        rect(blk_x, by1, blk_w, by2 - by1, fill=ft.Colors.with_opacity(0.16, col), stroke=col, sw=1.6, r=10)
        tx = blk_x + 26
        text(tx, by1 + 6, f"MPPT {k + 1}", 12, col if s else p.muted, bold=True)
        if s:
            fz = {"fused": f"{r.fuse_string} A string fuses", "ybranch": f"{r.fuse_input} A input fuses",
                  "combiner": "fuse-bypass input"}[mode]
            lines = [(f"Vmp {r.vmp_hot:,.0f}-{r.vmp_cold:,.0f} V", p.ink), (f"Imp {r.imp:.1f} A · {r.p_kw:.1f} kW", p.ink),
                     (f"Inputs {r.inputs_used} of {inv.inputs}", p.muted), (fz, p.muted)]
            room = int((by2 - by1 - 24) // 13)   # one-string MPPTs only fit the first lines
            for i, (txt, c) in enumerate(lines[:max(2, room)]):
                text(tx, by1 + 22 + i * 13, txt, 9.5 if i < 2 else 9, c)
        for yp, yn, kind in terms:
            if kind == "fuse":
                fuse(blk_x + 9, yp)
            else:
                rect(blk_x + 3, yp - 4, 10, 8, fill=pos_c, r=2)
            rect(blk_x + 3, yn - 4, 10, 8, fill=neg_c, r=2)
        # DC link from the MPPT block to the DC/AC stage
        line(blk_x + blk_w, (by1 + by2) / 2, dcac_x - 6, dcac_y + 24, dc_c, 2.2)

    # DC/AC stage and 3-phase output
    rect(dcac_x - 6, dcac_y, 52, 48, fill=ft.Colors.with_opacity(0.2, dc_c), stroke=dc_c, sw=1.6, r=8)
    line(dcac_x - 2, dcac_y + 44, dcac_x + 42, dcac_y + 4, dc_c, 1.2)
    text(dcac_x, dcac_y + 4, "DC", 10, p.ink, bold=True)
    text(dcac_x + 22, dcac_y + 28, "AC", 10, p.ink, bold=True)
    for i, ph in enumerate(("L1", "L2", "L3")):
        yy = dcac_y + 12 + i * 12
        line(dcac_x + 46, yy, W - 46, yy, "#8B5CF6", 2)
        text(W - 42, yy - 7, ph, 9, p.muted, bold=True)
    text(dcac_x + 52, dcac_y + 52, f"{inv.ac_kw:g} kW AC", 11, p.ink, bold=True)
    text(dcac_x + 52, dcac_y + 66, f"{ac_v} 3Φ to grid", 9.5, p.muted)

    # legend
    ly = H - 24
    for i, (c, lab) in enumerate(((pos_c, "+ home-run"), (neg_c, "- home-run"), (link_c, "series link"),
                                  (dc_c, "DC bus"), ("#8B5CF6", "AC output"))):
        lx = x0 + i * 120
        line(lx, ly + 6, lx + 22, ly + 6, c, 3)
        text(lx + 28, ly, lab, 10, p.muted)

    canvas = cv.Canvas(shapes=shapes, width=W * sc, height=H * sc)
    viewer = ft.InteractiveViewer(content=canvas, min_scale=0.5, max_scale=4, constrained=False,
                                  boundary_margin=ft.Margin.all(40), clip_behavior=ft.ClipBehavior.HARD_EDGE)
    return ft.Container(viewer, height=H * sc, border_radius=12, clip_behavior=ft.ClipBehavior.HARD_EDGE,
                        bgcolor=ft.Colors.with_opacity(0.04 if p.dark else 0.35, "#FFFFFF"))


# ------------------------------------------------------------------ tab
def build(app):
    p = app.p
    st = _st(app)
    inv, m, site, mode = INVERTERS[st["inv"]], _module(st), _site(st), st["mode"]
    if not st["plan"] or len(st["plan"]) != inv.mppts:
        st["plan"] = auto_size(m, inv, site, st["ratio"], mode)
    plan = st["plan"]
    res, summ = evaluate(m, inv, site, plan, mode)
    pad = app.side_pad(1280, used=89 if app.wide else 0)
    avail = min(app.width - (89 if app.wide else 0), 1280) - 2 * pad - 42

    def set_(**kw):
        replan = kw.pop("_replan", False)
        st.update(kw)
        if replan:
            st["plan"] = None
        app.render()

    def set_plan(k, n=None, s=None):
        pl = list(st["plan"])
        n0, s0 = pl[k]
        pl[k] = (n if n is not None else n0, s if s is not None else s0)
        if pl[k][1] and not pl[k][0]:
            pl[k] = (max(summ["limits"]["n_max"], 1), pl[k][1])
        st["plan"] = pl
        app.render()

    # ---------------- controls
    inv_dd = ft.Dropdown(value=str(st["inv"]), label="Inverter class", expand=True, filled=True,
                         fill_color=p.glass_hi, border_radius=12, text_size=14,
                         options=[ft.DropdownOption(key=str(i), text=x.name) for i, x in enumerate(INVERTERS)],
                         on_select=lambda e: set_(inv=int(e.control.value), _replan=True))
    mod_dd = ft.Dropdown(value=str(st["mod"]), label="Module class", expand=True, filled=True,
                         fill_color=p.glass_hi, border_radius=12, text_size=14,
                         options=[ft.DropdownOption(key=str(i), text=x.name) for i, x in enumerate(MODULES)],
                         on_select=lambda e: set_(mod=int(e.control.value), edit={}, _replan=True))
    conn = ft.SegmentedButton(
        selected=[mode], show_selected_icon=False,
        on_change=lambda e: set_(mode=list(e.control.selected)[0], _replan=True),
        segments=[ft.Segment(value=c, label=CONN_SHORT[c]) for c, _, _ in CONNECTIONS],
        style=ft.ButtonStyle(bgcolor={ft.ControlState.SELECTED: p.primary, ft.ControlState.DEFAULT: p.chip},
                             color={ft.ControlState.SELECTED: p.on_primary, ft.ControlState.DEFAULT: p.ink},
                             side=ft.BorderSide(1, p.glass_edge if p.dark else p.line)))
    conn_note = next(d for c, _, d in CONNECTIONS if c == mode)
    ratio_lbl = T(f"Target DC/AC {st['ratio']:.2f}", size=13, color=p.muted)
    slider = ft.Slider(min=1.0, max=1.5, divisions=10, value=st["ratio"], label="{value}", expand=True,
                       on_change=lambda e: (setattr(ratio_lbl, "value", f"Target DC/AC {e.control.value:.2f}"),
                                            ratio_lbl.update()),
                       on_change_end=lambda e: st.update(ratio=round(e.control.value, 2)))
    auto_btn = ft.Container(
        ft.Row([ft.Icon(ft.Icons.AUTO_FIX_HIGH, color=p.on_primary, size=18),
                T("Auto-size", size=14, weight=ft.FontWeight.W_600, color=p.on_primary)], spacing=6, tight=True),
        padding=ft.Padding.symmetric(horizontal=16, vertical=10), border_radius=12, ink=True, **lit_primary(p),
        on_click=lambda e: set_(_replan=True))
    roof = ft.Switch(label=f"Close roof mount (+{'18 °F' if app.use_f else '10 °C'} cell)", value=st["roof"],
                     on_change=lambda e: set_(roof=e.control.value))

    controls = card(ft.Column([
        section_title("Inverter, modules and site", p, ft.Icons.TUNE),
        ft.ResponsiveRow([ft.Container(inv_dd, col={"xs": 12, "md": 6}), ft.Container(mod_dd, col={"xs": 12, "md": 6})],
                         spacing=12, run_spacing=12),
        ft.Row([conn], scroll=ft.ScrollMode.AUTO),
        T(conn_note, size=12, color=p.muted),
        ft.ResponsiveRow([
            ft.Container(_field(app, f"Record low ({_t_unit(app)})", _t_val(app, st["t_min"]),
                                lambda v: set_(t_min=f2c(v) if app.use_f else v)), col={"xs": 6, "md": 3}),
            ft.Container(_field(app, f"Design high ({_t_unit(app)})", _t_val(app, st["t_high"]),
                                lambda v: set_(t_high=f2c(v) if app.use_f else v)), col={"xs": 6, "md": 3}),
            ft.Container(roof, col={"xs": 12, "md": 6}, alignment=ft.Alignment.CENTER_LEFT),
        ], spacing=12, run_spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        ft.ResponsiveRow([
            ft.Container(ft.Row([ratio_lbl, slider], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                         col={"xs": 12, "md": 9}),
            ft.Container(auto_btn, col={"xs": 12, "md": 3}, alignment=ft.Alignment.CENTER_RIGHT),
        ], spacing=10, run_spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER),
    ], spacing=12), p, padding=18)

    # ---------------- per-MPPT steppers
    lim = summ["limits"]
    mcards = []
    for k, (n, s) in enumerate(plan):
        r = res[k]
        col = STATUS[r.status] if s else STATUS["info"]
        mcards.append(card(ft.Column([
            ft.Row([ft.Container(width=10, height=10, border_radius=5, bgcolor=col),
                    T(f"MPPT {k + 1}", size=15, weight=ft.FontWeight.W_700, color=p.ink, expand=True),
                    T(f"{r.p_kw:.1f} kW" if s else "unused", size=13, color=p.muted, mono=True)], spacing=8),
            _stepper(app, "Modules / string", n, lambda v, k=k: set_plan(k, n=v), lo=1, hi=60),
            _stepper(app, "Strings", s, lambda v, k=k: set_plan(k, s=v), lo=0, hi=30),
            T(f"Vmp {r.vmp_hot:,.0f}-{r.vmp_cold:,.0f} V · Imp {r.imp:.1f} A · Voc max {r.voc_cold:,.0f} V" if s
              else "No strings on this MPPT", size=12, color=p.muted),
        ], spacing=8), p, padding=14, col={"xs": 12, "md": 6, "lg": 12 // len(plan)}))

    # ---------------- summary
    rcol = {"ok": STATUS["ok"], "warn": STATUS["warn"], "fail": STATUS["fail"], "info": None}
    dcac = next(c for c in summ["checks"] if c.key == "dcac")
    tiles = ft.ResponsiveRow([
        _tile(app, "DC power", f"{summ['p_dc_kw']:.1f} kW", f"{summ['modules']} modules"),
        _tile(app, "DC / AC", f"{summ['dc_ac']:.2f}", f"{inv.ac_kw:g} kW AC", rcol[dcac.status]),
        _tile(app, "Strings", f"{summ['strings']}", CONN_SHORT[mode]),
        _tile(app, "String length", f"{lim['n_min_full']}-{lim['n_max']}", "modules (hot - cold limits)"),
        _tile(app, "Voc / module", f"{summ['voc_cold_mod']:.1f} V", f"at {_t_fmt(app, st['t_min'])}"),
        _tile(app, "Vmp / module", f"{summ['vmp_hot_mod']:.1f} V", f"hot cell {_t_fmt(app, summ['t_cell_hot'], True)}"),
    ], spacing=12, run_spacing=12)

    diagram = card(ft.Column([
        ft.Row([section_title("Wiring diagram", p, ft.Icons.SCHEMA),
                T("pinch / scroll to zoom · drag to pan", size=11, color=p.muted)],
               alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True),
        _diagram(app, m, inv, plan, mode, res, avail),
    ], spacing=10), p, padding=16)

    # ---------------- checks
    def check_row(c):
        color = STATUS[c.status]
        main = ft.Row([ft.Icon(STATUS_ICON[c.status], color=color, size=18),
                       T(c.label, size=13, color=p.ink, expand=True),
                       T(c.value, size=13, color=color if c.status in ("fail", "warn") else p.ink, mono=True),
                       T(c.limit, size=12, color=p.muted)], spacing=8, vertical_alignment=ft.CrossAxisAlignment.START)
        items = [main]
        if app.mode == "detailed" or c.status in ("fail", "warn"):
            items.append(ft.Container(T(temp_text(c.why, app.use_f), size=12, color=p.muted), padding=ft.Padding.only(left=26)))
        return ft.Column(items, spacing=2)

    check_cols = [section_title("Checks", p, ft.Icons.FACT_CHECK)]
    check_cols += [check_row(c) for c in summ["checks"]]
    for r in res:
        if not r.strings:
            continue
        check_cols.append(ft.Container(T(f"MPPT {r.idx}", size=12, weight=ft.FontWeight.W_700, color=p.muted),
                                       padding=ft.Padding.only(top=6)))
        check_cols += [check_row(c) for c in r.checks]
    checks = card(ft.Column(check_cols, spacing=8), p, padding=18)

    # ---------------- specs (inverter read-only, module editable)
    def spec_rows(rows):
        out = []
        for i, (a, b) in enumerate(rows):
            out.append(ft.Container(ft.Row([T(a, size=12.5, color=p.muted, expand=True), T(b, size=13, color=p.ink, mono=True)],
                                           spacing=8),
                                    bgcolor=ft.Colors.with_opacity(0.6, p.surface2) if i % 2 else None,
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=6), border_radius=6))
        return out

    f = lambda v, u="": "-" if v is None else f"{v:g}{u}"
    inv_rows = [("MPPTs × inputs", f"{inv.mppts} × {inv.inputs}"), ("Max DC voltage", f(inv.vdc_max, " V")),
                ("MPPT operating range", f"{inv.v_op[0]:g}-{inv.v_op[1]:g} V"),
                ("Full-power MPPT window", f"{inv.v_full[0]:g}-{inv.v_full[1]:g} V"),
                ("Start-up voltage", f(inv.v_start, " V")),
                ("Max operating current / MPPT", f(inv.imp_max, " A")),
                ("Max PV Isc / MPPT", f(inv.isc_max, " A") + (" (×1.25)" if inv.isc_rule == "x1.25" and inv.isc_max else "")),
                ("Max PV per MPPT / total", f"{f(inv.pv_mppt_kw)} / {f(inv.pv_total_kw)} kW"),
                ("Wire-box fuse max", f(inv.fuse_max, " A")), ("AC rating", f"{inv.ac_kw:g} kW")]
    inv_card = card(ft.Column([section_title("Inverter class", p, ft.Icons.ELECTRICAL_SERVICES),
                               T(inv.name, size=15, weight=ft.FontWeight.W_700, color=p.ink),
                               *spec_rows(inv_rows),
                               *([T(inv.ac_note, size=12, color=p.muted)] if inv.ac_note else []),
                               T("Source: " + inv.src + ". '-' = not published there; that check is skipped.",
                                 size=11.5, color=p.muted, italic=True)], spacing=6), p, padding=18,
                    col={"xs": 12, "lg": 6})

    def set_edit(key, v):
        e = dict(st["edit"])
        e[key] = v
        set_(edit=e)

    edit_grid = ft.ResponsiveRow([ft.Container(_field(app, lab, getattr(m, key), lambda v, key=key: set_edit(key, v)),
                                               col={"xs": 6, "md": 4}) for key, lab in EDIT_FIELDS],
                                 spacing=10, run_spacing=10)
    mod_card = card(ft.Column([
        section_title("Module", p, ft.Icons.SOLAR_POWER),
        T(m.name + ("  (edited)" if st["edit"] else ""), size=15, weight=ft.FontWeight.W_700, color=p.ink),
        T(m.note, size=12, color=p.muted),
        edit_grid,
        ft.Row([T(f"βVmp used ≈ γPmax - αIsc = {m.b_vmp:.3f} %/°C", size=12, color=p.muted, expand=True),
                ft.TextButton("Reset to class values", icon=ft.Icons.RESTART_ALT, on_click=lambda e: set_(edit={}))],
               wrap=True),
        T("Class values are typical datasheet numbers - type in your module's datasheet values for a real design."
          + (" Module fields stay in datasheet units (°C, %/°C)." if app.use_f else ""),
          size=11.5, color=p.muted, italic=True),
    ], spacing=8), p, padding=18, col={"xs": 12, "lg": 6})

    allc = [c for r in res for c in r.checks] + summ["checks"]
    fails = [c for c in allc if c.status == "fail"]
    warns = [c for c in allc if c.status == "warn"]
    if fails:
        verdict = callout("danger", f"{len(fails)} limit{'s' if len(fails) != 1 else ''} exceeded",
                          "See the red checks - fix these before building.", p)
    elif warns:
        verdict = callout("caution", f"Within hard limits - {len(warns)} warning{'s' if len(warns) != 1 else ''}",
                          "Nothing exceeds a hard limit; amber items cost energy (clipping / derating). "
                          + "; ".join(sorted({c.label for c in warns})) + ".", p)
    else:
        verdict = callout("ok", "Within inverter and module limits",
                          "Voltage, current, fusing and power checks pass for the temperatures entered.", p)
    method = callout("info", "How it's calculated",
                     "Voc at the record low (NEC 690.7 temperature-coefficient method) · Vmp hot with cell temp = high "
                     "ambient + (NOCT - 20) × 1.25 · max circuit current 1.25 × Isc (690.8) · string fuses ≥ 1.56 × Isc and "
                     "required when back-feed (strings - 1) × 1.25 × Isc exceeds the module fuse rating (690.9). Design "
                     "aid only - confirm with the datasheets, the code edition you work under and the AHJ.", p)

    testing = callout("caution", "In testing - check every result", [
        T("This sizing tool hasn't been field-tested yet. Confirm string lengths, currents and fusing against the module "
          "and inverter datasheets, the NEC edition you work under and the AHJ.", size=14, color=p.ink),
        ft.Row([ft.TextButton("Hide the Strings tab", icon=ft.Icons.CLOSE,
                              on_click=lambda e: (app.set_setting("strings_on", False),
                                                  app.snack("Strings tab hidden - turn it back on in Settings")))]),
    ], p)
    lv = ft.ListView([
        testing,
        controls,
        ft.ResponsiveRow(mcards, spacing=12, run_spacing=12),
        verdict,
        tiles,
        diagram,
        checks,
        ft.ResponsiveRow([inv_card, mod_card], spacing=12, run_spacing=12),
        method,
    ], spacing=14, padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28), expand=True)
    return lv
