"""Strings tab: size PV strings for a 2- or 3-MPPT string inverter and draw the wiring as a 2D diagram.

Electrical model and checks live in pvcalc.py (unit-tested). This file is UI only: controls, per-MPPT
steppers, a canvas wiring diagram (modules in series, + / - home-runs, fused inputs / Y-branch /
combiner, MPPT blocks, DC/AC stage, 3-phase output) and the check list.
"""
from __future__ import annotations

import dataclasses
import os

import flet as ft
import flet.canvas as cv

from .data import c2f, f2c, f_num, temp_text
from .pv_presets import CONNECTIONS, INVERTERS, MODULES
from . import monimport as MON
from .pvcalc import PERF_COND, Site, auto_size, evaluate, perf_compare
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
              "ratio": 1.25, "plan": None, "edit": {}, "view": "size", "pc": dict(PERF_COND), "pm": {"mppt": [], "ac": None},
              "mon": None}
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
    if "view" in q and q["view"][0] in ("size", "perf"):
        st["view"] = q["view"][0]
    # tests only: ?mon=1 imports the file named by the CPS_TEST_MONFILE environment variable (never a path from the URL)
    tf = os.environ.get("CPS_TEST_MONFILE")
    if tf and q.get("mon", [""])[0] == "1" and os.path.isfile(tf):
        with open(tf, "rb") as fh:
            st["mon_pending"] = (os.path.basename(tf), fh.read())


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
    view_seg = ft.Row([ft.SegmentedButton(
        selected=[st.get("view", "size")], show_selected_icon=False,
        on_change=lambda e: set_(view=list(e.control.selected)[0]),
        segments=[ft.Segment(value="size", label="String sizing", icon=ft.Icons.TUNE),
                  ft.Segment(value="perf", label="Performance check", icon=ft.Icons.SPEED)],
        style=ft.ButtonStyle(bgcolor={ft.ControlState.SELECTED: p.primary, ft.ControlState.DEFAULT: p.chip},
                             color={ft.ControlState.SELECTED: p.on_primary, ft.ControlState.DEFAULT: p.ink},
                             side=ft.BorderSide(1, p.glass_edge if p.dark else p.line)))], scroll=ft.ScrollMode.AUTO)
    if st.get("view") == "perf":
        return ft.ListView([testing, view_seg, controls, ft.ResponsiveRow(mcards, spacing=12, run_spacing=12), diagram,
                            *_perf_section(app, st, m, inv, plan), ft.ResponsiveRow([mod_card], spacing=12)],
                           spacing=14, padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28), expand=True)
    lv = ft.ListView([
        testing,
        view_seg,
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


# ------------------------------------------------------------------ performance check (mirror of perfSection in strings.js)
def _opt_field(app, label, value, on_set):
    """Empty = not measured."""
    p = app.p

    def commit(e):
        t = str(e.control.value).strip().replace(",", ".")
        if not t:
            on_set(None)
            return
        try:
            on_set(float(t))
        except ValueError:
            app.snack(f"{label}: enter a number or leave it empty")

    return ft.TextField(value="" if value is None else f"{value:g}", label=label, hint_text="-", dense=True, filled=True,
                        fill_color=p.glass_hi, border_radius=10, text_size=14, keyboard_type=ft.KeyboardType.NUMBER,
                        border_color=p.glass_edge if p.dark else p.line, on_blur=commit, on_submit=commit)


def _perf_section(app, st, m, inv, plan):
    p = app.p
    if st.get("mon_pending"):
        mon_import_bytes(st, plan, *st.pop("mon_pending"))
    c, pm = st["pc"], st["pm"]
    while len(pm["mppt"]) < len(plan):
        pm["mppt"].append({})
    out = perf_compare(m, inv, plan, c, {"mppt": pm["mppt"][:len(plan)], "ac": pm["ac"]})
    e = out["exp"]

    def set_c(**kw):
        c.update(kw)
        app.render()

    def set_m(k, key, v):
        pm["mppt"][k] = {**pm["mppt"][k], key: v}
        app.render()

    def reset_c():
        st["pc"] = dict(PERF_COND)
        app.render()

    def clear_m():
        st["pm"] = {"mppt": [], "ac": None}
        app.render()

    from_mod = c.get("t_mod") is not None
    t_mod_show = None if not from_mod else _t_val(app, c["t_mod"])

    def fl(lab, key):
        return ft.Container(_field(app, lab, c[key], lambda v, key=key: set_c(**{key: v})), col={"xs": 6, "md": 4})

    cond = card(ft.Column([
        section_title("Conditions right now", p, ft.Icons.LIGHT_MODE),
        T("Read irradiance with a meter in the plane of the array (or the site's POA sensor) at the same time as the "
          "electrical readings.", size=12, color=p.muted),
        ft.ResponsiveRow([
            ft.Container(_field(app, "Irradiance POA (W/m²)", c["g"], lambda v: set_c(g=max(0.0, v))), col={"xs": 6, "md": 4}),
            ft.Container(_field(app, f"Ambient ({_t_unit(app)})", _t_val(app, c["t_amb"]),
                                lambda v: set_c(t_amb=f2c(v) if app.use_f else v)), col={"xs": 6, "md": 4}),
            ft.Container(_opt_field(app, f"Module back temp ({_t_unit(app)})", t_mod_show,
                                    lambda v: set_c(t_mod=None if v is None else (f2c(v) if app.use_f else v))), col={"xs": 12, "md": 4}),
        ], spacing=12, run_spacing=10),
        T(f"Cell temperature {_t_fmt(app, e['t_cell'])} from the module back temperature (+3 °C at 1000 W/m²)." if from_mod else
          f"Cell temperature {_t_fmt(app, e['t_cell'])} estimated from ambient and NOCT - enter a module back temperature for a "
          "better number.", size=12, color=p.muted),
        section_title("Losses and age", p, ft.Icons.TUNE),
        ft.ResponsiveRow([fl("Soiling (%)", "soil"), fl("Mismatch (%)", "mism"), fl("DC wiring (%)", "wire"),
                          fl("Shading / other (%)", "other"), fl("System age (years)", "years"), fl("Degradation (%/yr)", "degr"),
                          fl("Inverter efficiency (%)", "eta")], spacing=10, run_spacing=10),
        ft.Row([ft.TextButton("Reset conditions", icon=ft.Icons.RESTART_ALT, on_click=lambda ev: reset_c())]),
    ], spacing=12), p, padding=18)

    tiles = ft.ResponsiveRow([
        _tile(app, "Cell temp", _t_fmt(app, e["t_cell"]), "from module temp" if from_mod else "from ambient"),
        _tile(app, "Expected DC", f"{e['p_dc_kw']:.1f} kW", f"{e['p_stc_kw']:.1f} kW at STC"),
        _tile(app, "Expected AC", f"{e['p_ac_kw']:.1f} kW", "at the AC rating (clipping)" if e["ac_clipped"] else f"{inv.ac_kw:g} kW rating",
              STATUS["warn"] if e["ac_clipped"] else None),
        _tile(app, "Expected PR", f"{e['pr'] * 100:.0f} %", "AC ÷ (STC × G/1000)"),
        _tile(app, "Voc / module", f"{e['voc_m']:.1f} V", "at these conditions"),
        _tile(app, "Imp / module", f"{e['imp_m']:.2f} A", "after soiling"),
    ], spacing=12, run_spacing=12)

    def cell(v, w, color=None, bold=False, mono=True):
        return ft.Container(T(v, size=13, color=color or p.ink, mono=mono, weight=ft.FontWeight.W_700 if bold else None), width=w)

    widths = (120, 90, 100, 120, 90, 90)
    head = ft.Row([ft.Container(T(x, size=11, weight=ft.FontWeight.W_700, color=p.muted), width=w)
                   for x, w in zip(("MPPT", "STRING VOC", "OPERATING V", "OPERATING I", "STRING ISC", "DC POWER"), widths)], spacing=8)
    rows = [head]
    for r in e["mppt"]:
        if not (r["n"] and r["strings"]):
            continue
        rows.append(ft.Row([cell(f"MPPT {r['idx']} · {r['strings']} × {r['n']}", widths[0], bold=True, mono=False),
                            cell(f"{r['voc']:,.0f} V", widths[1]), cell(f"{r['vmp']:,.0f} V", widths[2]),
                            cell(f"{r['imp']:.1f} A" + (" (limit)" if r["clipped"] else ""), widths[3], STATUS["warn"] if r["clipped"] else None),
                            cell(f"{r['isc_str']:.2f} A", widths[4]), cell(f"{r['p_kw']:.2f} kW", widths[5])], spacing=8))
    exp_table = card(ft.Column([
        section_title("Ideal values at these conditions", p, ft.Icons.SPEED),
        ft.Row([ft.Column(rows, spacing=8)], scroll=ft.ScrollMode.AUTO),
        T("String Voc / Isc are for ONE string tested on its own (disconnected). Operating V / I are what the inverter shows "
          "for the MPPT while producing.", size=11.5, color=p.muted, italic=True),
    ], spacing=10), p, padding=18)

    mcf = []
    for k, (n, s) in enumerate(plan):
        if not (n and s):
            continue
        x = pm["mppt"][k] or {}
        mcf.append(card(ft.Column([
            T(f"MPPT {k + 1} readings", size=14, weight=ft.FontWeight.W_700, color=p.ink),
            ft.ResponsiveRow([ft.Container(_opt_field(app, lab, x.get(key), lambda v, k=k, key=key: set_m(k, key, v)), col={"xs": 6})
                              for key, lab in (("v", "Operating V"), ("i", "Operating I (A)"), ("voc", "One string Voc (V)"),
                                               ("isc", "One string Isc (A)"))], spacing=10, run_spacing=10),
        ], spacing=8), p, padding=14, col={"xs": 12, "md": 6, "lg": 12 // max(1, len([q for q in plan if q[0] and q[1]]))}))

    def set_ac(v):
        pm["ac"] = v
        app.render()

    field_card = card(ft.Column([
        section_title("Field readings", p, ft.Icons.STRAIGHTEN),
        T("Type in what you measure - leave anything you didn't measure empty.", size=12, color=p.muted),
        ft.ResponsiveRow(mcf, spacing=12, run_spacing=12),
        ft.ResponsiveRow([ft.Container(_opt_field(app, "Inverter AC output (kW)", pm["ac"], set_ac), col={"xs": 12, "md": 4}),
                          ft.Container(ft.TextButton("Clear readings", icon=ft.Icons.RESTART_ALT, on_click=lambda ev: clear_m()),
                                       col={"xs": 12, "md": 4}, alignment=ft.Alignment.CENTER_LEFT)], spacing=12),
    ], spacing=12), p, padding=18)

    def row_el(c2):
        col = STATUS[c2["status"]]
        return ft.Column([
            ft.Row([ft.Icon(STATUS_ICON[c2["status"]], color=col, size=18), T(c2["label"], size=13, color=p.ink, expand=True),
                    T(f"{c2['meas']} · {c2['ratio'] * 100:.0f} %", size=13, color=col if c2["status"] != "ok" else p.ink, mono=True),
                    T(f"expected {c2['exp']}", size=12, color=p.muted)], spacing=8, vertical_alignment=ft.CrossAxisAlignment.START),
            ft.Container(T(temp_text(c2["why"], app.use_f), size=12, color=p.muted), padding=ft.Padding.only(left=26))], spacing=2)

    kids = [section_title("Measured vs expected", p, ft.Icons.FACT_CHECK)]
    for r in out["rows"]:
        if r["checks"]:
            kids.append(T(f"MPPT {r['idx']}", size=12, weight=ft.FontWeight.W_700, color=p.muted))
            kids += [row_el(x) for x in r["checks"]]
    if out["total"]:
        kids.append(T("System", size=12, weight=ft.FontWeight.W_700, color=p.muted))
        kids += [row_el(x) for x in out["total"]]
    if len(kids) == 1:
        kids.append(T("Enter field readings above to compare them with the ideal values.", size=13, color=p.muted))
    results = card(ft.Column(kids, spacing=8), p, padding=18)
    allc = [x for r in out["rows"] for x in r["checks"]] + out["total"]
    nf = sum(1 for x in allc if x["status"] == "fail")
    nw = sum(1 for x in allc if x["status"] == "warn")
    verdict = None
    if allc:
        verdict = (callout("danger", f"{nf} reading{'s' if nf != 1 else ''} well below expected", "See the red lines - each says what usually causes it.", p)
                   if nf else callout("caution", f"{nw} reading{'s' if nw != 1 else ''} slightly off",
                                      "Within about 5-15 % - recheck conditions (irradiance, cell temperature) before chasing a fault.", p)
                   if nw else callout("ok", "Readings match the expected values", "The array is performing as expected for these conditions.", p))
    finds = [callout("caution" if f["status"] == "warn" else "info", "Check the conditions" if f["status"] == "warn" else "Note",
                     temp_text(f["text"], app.use_f), p) for f in out["findings"] if f["status"] != "fail"]
    method = callout("info", "How it's calculated",
                     "Cell temp = ambient + (NOCT - 20) × G/800, or module back temp + 3 °C × G/1000 · current scales with G/1000, αIsc "
                     "and soiling · voltage with βVoc / βVmp and ≈ 2 % per halving of irradiance · operating current also drops by "
                     "mismatch, shading and age; voltage by DC wiring loss · the MPPT current limit and the AC rating clip the result. "
                     "Expect ±5 % from meter accuracy and irradiance sensor placement alone.", p)
    return [x for x in [cond, tiles, exp_table, _mon_card(app, st, plan), field_card, verdict, *finds, results, method] if x is not None]


# ------------------------------------------------------------------ monitoring-file import (monimport.py)
MON_MAX_BYTES = 60 * 1024 * 1024
MON_EXT = ["csv", "txt", "tsv", "xls", "xlsx", "htm", "html"]


def _mon_set_dev(mon, d):
    mon["dev"] = d
    mon["recs"] = MON.records(mon["rows"], mon["det"], d, mon["dc"])
    mon["sel"] = MON.peak_index(mon["recs"])
    mon["day"] = mon["recs"][mon["sel"]]["day"] if mon["sel"] >= 0 else None


def _mon_load(st, plan, k):
    """Copy one imported reading into the Performance check readings and conditions."""
    mon = st["mon"]
    if not (0 <= k < len(mon["recs"])):
        return
    a = MON.apply_rec(mon["recs"][k], len(plan))
    pm, c = st["pm"], st["pc"]
    while len(pm["mppt"]) < len(plan):
        pm["mppt"].append({})
    for j, x in enumerate(a["mppt"]):
        pm["mppt"][j] = {**pm["mppt"][j], "v": x["v"], "i": x["i"]}
    if mon["det"]["devices"][mon["dev"]]["ac"] is not None:
        pm["ac"] = a["ac"]
    if a["g"] is not None:
        c["g"] = max(0.0, a["g"])
    if a["t_amb"] is not None:
        c["t_amb"] = a["t_amb"]
    if a["t_mod"] is not None:
        c["t_mod"] = a["t_mod"]
    mon["sel"] = k


def mon_import_bytes(st, plan, name, data):
    """Import a file's bytes into st["mon"] (also used by the tests)."""
    if len(data) > MON_MAX_BYTES:
        st["mon"] = {"name": name, "err": "The file is larger than 60 MB - export a shorter date range."}
        return
    try:
        t = MON.read_table(data, name)
        det = MON.detect(t["rows"])
        mon = {"name": name, "kind": t["kind"], "rows": t["rows"], "dc": t["dc"], "det": det}
        _mon_set_dev(mon, 0)
        if not mon["recs"]:
            raise ValueError("The DC columns were found but every row is empty or zero.")
        st["mon"] = mon
        _mon_load(st, plan, mon["sel"])
    except Exception as ex:  # noqa: BLE001 - any parse failure is shown to the user
        st["mon"] = {"name": name, "err": str(ex) or ex.__class__.__name__}


def _mon_card(app, st, plan):
    p = app.p
    mon = st.get("mon")

    async def pick(e):
        if not hasattr(app, "file_picker"):
            app.file_picker = ft.FilePicker()
        try:
            files = await app.file_picker.pick_files(dialog_title="Import monitoring data", file_type=ft.FilePickerFileType.CUSTOM,
                                                     allowed_extensions=MON_EXT, with_data=True)
        except Exception as ex:  # noqa: BLE001
            app.snack(f"Couldn't open the file picker: {ex}")
            return
        if not files:
            return
        f = files[0]
        data = f.bytes
        if data is None and f.path:
            try:
                with open(f.path, "rb") as fh:
                    data = fh.read(MON_MAX_BYTES + 1)
            except OSError as ex:
                st["mon"] = {"name": f.name, "err": str(ex)}
                app.render()
                return
        mon_import_bytes(st, plan, f.name, data or b"")
        app.render()

    def remove(e):
        st["mon"] = None
        app.render()

    btns = ft.Row([ft.TextButton("Import another file" if mon and not mon.get("err") else "Import file", icon=ft.Icons.SYSTEM_UPDATE_ALT, on_click=pick)]
                  + ([ft.TextButton("Remove", icon=ft.Icons.CLOSE, on_click=remove)] if mon else []), spacing=8, wrap=True)
    kids = [section_title("Monitoring data", p, ft.Icons.SYSTEM_UPDATE_ALT),
            T("Import an export from the monitoring portal (.csv, Excel .xlsx or .xls). The app finds each MPPT's DC voltage and current - "
              "and AC power, irradiance and temperatures if the file has them - and fills the readings below from the time you pick.",
              size=12, color=p.muted),
            btns]
    if mon and mon.get("err"):
        kids.append(callout("danger", f"Couldn't use {mon['name']}", mon["err"], p))
    elif mon:
        det, recs, nm = mon["det"], mon["recs"], len(plan)
        dev = det["devices"][mon["dev"]]
        found = [f"DC V / A for {dev['n']} MPPT{'s' if dev['n'] != 1 else ''}"]
        if dev["ac"] is not None:
            found.append("AC power")
        if det["g"] is not None:
            found.append("POA irradiance" if det["g_kind"] == "poa" else "horizontal irradiance (GHI)")
        if det["ta"] is not None:
            found.append("ambient temp")
        if det["tm"] is not None:
            found.append("module temp")
        kids.append(T(f"{mon['name']} · {len(recs)} readings · found {', '.join(found)}", size=13, weight=ft.FontWeight.W_600, color=p.ink))
        if dev["n"] != nm:
            kids.append(callout("caution", f"The file has {dev['n']} MPPT{'s' if dev['n'] != 1 else ''}, the layout above has {nm}",
                                "Pick the matching inverter and strings above so each MPPT lines up with the right column.", p))
        if det["g"] is None:
            kids.append(callout("info", "No irradiance in the file",
                                "Type the POA irradiance for the time you load into Conditions above - the expected values depend on it. "
                                "The MPPT-to-MPPT comparison below works without it.", p))
        elif det["g_kind"] == "ghi":
            kids.append(callout("caution", "Irradiance is horizontal (GHI), not plane-of-array",
                                "GHI reads low in winter and high in summer compared with the tilted array - correct the irradiance value "
                                "in Conditions if you know the POA.", p))
        days = list(dict.fromkeys(r["day"] for r in recs))

        def set_dev(e):
            _mon_set_dev(mon, int(e.control.value))
            _mon_load(st, plan, mon["sel"])
            app.render()

        def set_day(e):
            mon["day"] = days[int(e.control.value)]
            app.render()

        def peak(e):
            _mon_load(st, plan, MON.peak_index(recs))
            mon["day"] = recs[mon["sel"]]["day"]
            app.render()

        def dd(label, items, value, on_sel):
            return ft.Dropdown(value=str(value), label=label, filled=True, fill_color=p.glass_hi, border_radius=12, text_size=14, width=260,
                               options=[ft.DropdownOption(key=str(i), text=x) for i, x in enumerate(items)], on_select=on_sel)
        pick_row = []
        if len(det["devices"]) > 1:
            pick_row.append(dd("Device", [d["name"] for d in det["devices"]], mon["dev"], set_dev))
        if len(days) > 1:
            pick_row.append(dd("Day", days, max(0, days.index(mon["day"]) if mon["day"] in days else 0), set_day))
        pick_row.append(ft.TextButton("Load peak hour", icon=ft.Icons.BOLT, on_click=peak))
        kids.append(ft.Row(pick_row, spacing=12, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER))

        cmp = MON.compare(recs, plan)
        extra = (["W/M²"] if det["g"] is not None else []) + (["AC KW"] if dev["ac"] is not None else [])
        wt, wm, wx = 74, 92, 64

        def hcell(x, w):
            return ft.Container(T(x, size=11, weight=ft.FontWeight.W_700, color=p.muted), width=w)
        head = ft.Row([hcell("TIME", wt)] + [hcell(f"MPPT {k + 1}", wm) for k in range(dev["n"])] + [hcell("DC KW", wx)]
                      + [hcell(x, wx) for x in extra], spacing=8)
        lines = [ft.Container(head, padding=ft.Padding.symmetric(horizontal=10, vertical=4))]
        for j, r in enumerate(recs):
            if r["day"] != mon["day"]:
                continue
            cr = cmp["rows"][j]
            cells = []
            for k in range(dev["n"]):
                c2 = cr["cells"][k] if k < len(cr["cells"]) else None
                ci = STATUS[c2["si"]] if c2 and c2["si"] and c2["si"] != "ok" else p.ink
                cvv = STATUS[c2["sv"]] if c2 and c2["sv"] and c2["sv"] != "ok" else p.ink
                cells.append(ft.Container(ft.Column([
                    T("–" if r["v"][k] is None else f"{r['v'][k]:,.0f} V", size=13, mono=True, color=cvv),
                    T("–" if r["i"][k] is None else f"{r['i'][k]:.1f} A", size=13, mono=True, color=ci)], spacing=1), width=wm))
            tm = r["t"][len(r["day"]):].strip() if r["t"].startswith(r["day"]) else r["t"]
            row = [ft.Container(T(tm or r["t"], size=13, weight=ft.FontWeight.W_700, color=p.ink), width=wt)] + cells \
                + [ft.Container(T(f"{r['p_kw']:.1f}", size=13, mono=True, color=p.ink), width=wx)]
            if det["g"] is not None:
                row.append(ft.Container(T("–" if r["g"] is None else f"{r['g']:.0f}", size=13, mono=True, color=p.ink), width=wx))
            if dev["ac"] is not None:
                row.append(ft.Container(T("–" if r["ac"] is None else f"{r['ac']:.1f}", size=13, mono=True, color=p.ink), width=wx))
            sel = j == mon["sel"]

            def load(e, j=j):
                _mon_load(st, plan, j)
                app.render()
            lines.append(ft.Container(ft.Row(row, spacing=8), padding=ft.Padding.symmetric(horizontal=10, vertical=6), border_radius=8,
                                      bgcolor=ft.Colors.with_opacity(0.16, p.primary) if sel else (p.chip if len(lines) % 2 == 0 else None),
                                      border=ft.Border.only(left=ft.BorderSide(3, p.primary)) if sel else None, on_click=load, ink=True))
        kids.append(ft.Row([ft.Column(lines, spacing=0)], scroll=ft.ScrollMode.AUTO))
        cur = recs[mon["sel"]] if 0 <= mon["sel"] < len(recs) else None
        kids.append(T(f"Loaded into the readings: {cur['t']}. Tap another row to load it." if cur else "Tap a row to load it into the readings.",
                      size=12, color=p.muted))
        kids.append(T("Amber / red numbers: that MPPT's current per string (or voltage per module) is low compared with the other MPPTs at "
                      "the same time.", size=11.5, color=p.muted, italic=True))
        if nm >= 2:
            kids.append(section_title(f"MPPT comparison - all {cmp['lit']} daylight readings", p, ft.Icons.FACT_CHECK))
            kids.append(T("Per-string current uses the layout above: " + " · ".join(
                f"MPPT {k + 1} = {s2} string{'s' if s2 != 1 else ''} × {n}" for k, (n, s2) in enumerate(plan))
                + ". If that doesn't match the site, fix the strings first.", size=12, weight=ft.FontWeight.W_600, color=p.ink))
            for sm in cmp["summ"]:
                t = MON.summ_text(sm)
                col = STATUS[sm["status"]] if sm["status"] else STATUS["info"]
                kids.append(ft.Row([ft.Icon(STATUS_ICON[sm["status"]] if sm["status"] else STATUS_ICON["info"], color=col, size=18),
                                    ft.Column([T(t["title"], size=14, weight=ft.FontWeight.W_600, color=p.ink),
                                               T(t["body"], size=13, color=p.muted)], spacing=2, expand=True)],
                                   spacing=10, vertical_alignment=ft.CrossAxisAlignment.START))
            kids.append(T("Compares each MPPT with the others at the same moment, so clouds and season cancel out. Only meaningful when the "
                          "MPPTs share the same tilt and direction and the string counts above match the site.", size=11.5, color=p.muted,
                          italic=True))
    return card(ft.Column(kids, spacing=10), p, padding=18)
