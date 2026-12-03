"""Home tabs: Lookup, Guides, Specs, Settings."""
from __future__ import annotations

import threading

import flet as ft

from .data import TYPE_LABEL, TYPE_ORDER, fetch_update, load_pack
from .theme import FLOW_ICONS, MONO, type_color, type_tint
from .data import norm as _norm
from .widgets import (T, callout, card, cite, glass_shadow, glow, icon_tile, lit, model_tag, pill,
                      section_title, stripe_box, type_badge)


def _pad(app, max_w=1280):
    return app.side_pad(max_w, used=89 if app.wide else 0)


def _models_short(app, ids):
    return [app.pack.models[m]["short"] for m in ids if m in app.pack.models]


# ================================================================= LOOKUP
def lookup(app):
    p = app.p
    pad = _pad(app)
    results_col = ft.Column(spacing=12)
    count = T("", size=12, color=p.muted)

    def fault_card(f):
        tc = type_color(f["type"], p)
        tags = [type_badge(f["type"], p, size=11)] + [model_tag(s, p) for s in _models_short(app, f["models"])]
        if f.get("flow"):
            tags.append(pill("Guide", p.primary, ft.Colors.with_opacity(0.12, p.primary),
                             icon=ft.Icons.ROUTE, size=11))
        alias = f.get("alias", "")
        if _norm(alias) in (_norm(f["code"]), _norm(f["title"])):
            alias = ""
        head = [T(f["code"], size=17, color=p.ink, mono=True, max_lines=1),
                ft.Container(T(alias, size=12, color=p.muted, max_lines=1), height=16)]
        return card(ft.Column([
            ft.Column(head, spacing=2),
            ft.Container(T(f["title"], size=14, color=p.ink, max_lines=2), height=40,
                         alignment=ft.Alignment.TOP_LEFT),
            ft.Row(tags, spacing=6, wrap=True, run_spacing=6),
        ], spacing=8), p, stripe=tc, padding=14,
            on_click=lambda e, i=f["id"]: app.go(f"/fault/{i}"),
            col={"xs": 12, "md": 6, "xl": 4})

    def refresh(update=True):
        res = app.pack.search(app.query, app.model, app.type_filter)
        count.value = f"{len(res)} result{'s' if len(res) != 1 else ''}"
        groups = group_by_brand(app, res)
        ctrls = []
        jump = brand_jump(app, groups, lv_holder, "codes")
        if jump:
            ctrls.append(jump)
        for i, (b, items) in enumerate(groups):
            ctrls.append(brand_header(app, b, f"{len(items)} code{'s' if len(items) != 1 else ''}", first=i == 0))
            if b in SAFETY and app.match(SAFETY_MODELS[b]):
                ctrls.append(ft.ResponsiveRow([safety_card(*SAFETY[b])], spacing=12))
            ctrls.append(ft.ResponsiveRow([fault_card(f) for f in items], spacing=12, run_spacing=12))
        if not res:
            msg = ("No fault codes are mapped for this model yet - add its manual to the data pack."
                   if app.model in app.pack.models and not app.pack.models[app.model]["has_faults"]
                   else "No matches. Try a number (e.g. 90), an LCD message, or a symptom like 'fan'.")
            ctrls.append(callout("info", "Nothing found", msg, p))
            # keep the safe-shutdown shortcuts reachable even when the search finds nothing
            ctrls.append(ft.ResponsiveRow([safety_card(*SAFETY[b]) for b in SAFETY
                                           if app.match(SAFETY_MODELS[b])], spacing=12, run_spacing=12))
        results_col.controls = ctrls
        if update:
            results_col.update()
            count.update()

    def on_change(e):
        app.query = e.control.value
        refresh()

    def clear(e):
        search.value = ""
        app.query = ""
        search.update()
        refresh()

    search = ft.TextField(
        value=app.query, on_change=on_change, autofocus=app.wide,
        hint_text="Code, LCD message or symptom - e.g. 0090, IsolationErr, fan",
        prefix_icon=ft.Icons.SEARCH, border_radius=14, filled=True, fill_color=p.glass_hi,
        border_color=p.glass_edge if p.dark else p.line, focused_border_color=p.primary, text_size=16,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=16),
        suffix=ft.IconButton(ft.Icons.CLOSE, icon_size=18, tooltip="Clear", on_click=clear))

    def type_chip(t):
        sel = app.type_filter == t
        col = p.primary if t == "all" else type_color(t, p)
        label = "All types" if t == "all" else TYPE_LABEL[t]

        def click(e):
            app.type_filter = t
            app.render()

        return ft.Container(
            ft.Row(([ft.Container(width=8, height=8, border_radius=4, bgcolor=col)] if t != "all" else [])
                   + [T(label, size=13, weight=ft.FontWeight.W_600, color=p.ink)], spacing=6, tight=True),
            bgcolor=ft.Colors.with_opacity(0.16, col) if sel else p.chip,
            border=ft.Border.all(1.5 if sel else 1, col if sel else (p.glass_edge if p.dark else p.line)),
            border_radius=10, shadow=glow(col, 0.25, blur=12, y=3) if sel else None,
            padding=ft.Padding.symmetric(horizontal=12, vertical=7), ink=True, on_click=click)

    present = {f["type"] for f in app.pack.fault_list if app.match(f["models"])}
    chips = ft.Row([type_chip("all")] + [type_chip(t) for t in TYPE_ORDER if t in present],
                   spacing=8, scroll=ft.ScrollMode.AUTO)

    def safety_card(route, title, sub):
        return card(ft.Row([
            icon_tile(ft.Icons.HEALTH_AND_SAFETY, "#FFFFFF", "#C2410C", size=40, icon_size=22),
            ft.Column([T(title, size=15, weight=ft.FontWeight.W_700, color=p.ink),
                       T(sub, size=13, color=p.muted)], spacing=2, expand=True),
            ft.Icon(ft.Icons.CHEVRON_RIGHT, color=p.muted)], spacing=14),
            p, padding=12, on_click=lambda e: app.go(route), col={"xs": 12, "md": 6})

    lv_holder = {}
    refresh(update=False)
    lv = ft.ListView([
        search, chips,
        ft.Row([section_title("Fault codes & symptoms", p), count], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        results_col,
    ], spacing=14, padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28), expand=True)
    lv_holder["lv"] = lv
    return lv


SAFETY = {"cps": ("/flow/safe-shutdown", "CPS: safe shutdown under a fault",
                  "Record code → OFF → AC → MPPT current < 30 A → DC"),
          "se": ("/flow/se-off", "SolarEdge: safe shutdown", "Switch to 0 → VDC < 30 V → DCD OFF → AC OFF"),
          "sol": ("/flow/sol-off", "Solectria: safe shutdown", "Record code → OFF → AC → DC → wait 5 min → verify 0 V")}
SAFETY_MODELS = {"cps": ["sca", "sc"], "se": ["se1", "se3", "sesyn"], "sol": ["pvi", "xgi1000", "xgi1500"]}


# ================================================================= GUIDES
BRAND_COLOR = {"cps": "#0E7C66", "se": "#C2410C", "sol": "#0369A1", "tigo": "#4D7C0F", "aps": "#BE185D",
               "ae": "#7E22CE", "multi": "#4F46E5"}
# (id, short name, section title) in display order: inverters, then rapid-shutdown makers, then multi-brand topics
BRANDS = (("cps", "CPS", "CPS inverters"), ("se", "SolarEdge", "SolarEdge inverters"),
          ("sol", "Solectria", "Solectria (Yaskawa) inverters"), ("tigo", "Tigo", "Tigo rapid shutdown"),
          ("aps", "APsmart", "APsmart rapid shutdown"), ("ae", "AlsoEnergy", "AlsoEnergy / Stem monitoring"),
          ("multi", "Multi-brand", "Multi-brand · mixed sites"))
INVERTER_BRANDS = ("cps", "se", "sol")
RSD_BRANDS = ("tigo", "aps")
MON_BRANDS = ("ae",)
BRAND_SHORT = {b: s for b, s, _ in BRANDS}
BRAND_MARK = {"cps": "CPS", "se": "SE", "sol": "YSS", "tigo": "TIGO", "aps": "APS", "ae": "AE"}
BRAND_TEXT_DARK = {"cps": "#4ADE9F", "se": "#FB923C", "sol": "#7DD3FC", "tigo": "#A3E635", "aps": "#F9A8D4",
                   "ae": "#D8B4FE", "multi": "#A5B4FC"}  # readable on dark surfaces


def _lighter(hexcol, f=0.28):
    from .widgets import lighten
    return lighten(hexcol, f)


def brand_fg(brand, p):
    """Brand color for text/icons: lighter in dark mode so it stays readable."""
    return BRAND_TEXT_DARK[brand] if p.dark else BRAND_COLOR[brand]


def group_by_brand(app, items, models_of=lambda x: x["models"]):
    """Split items into brand sections, in BRANDS order, dropping empty ones."""
    groups = {b: [] for b, _, _ in BRANDS}
    for it in items:
        groups[app.pack.brand_of(models_of(it))].append(it)
    return [(b, groups[b]) for b, _, _ in BRANDS if groups[b]]


def brand_header(app, brand, count_label=None, filter_button=True, first=False, sub=None):
    """Banner that opens a brand's section. Carries a scroll key so the jump bar can reach it."""
    p = app.p
    col = BRAND_COLOR[brand]
    narrow = app.width < 600
    if brand == "multi":
        sub = sub or "Topics that span several brands on the same site"
        mark = ft.Icon(ft.Icons.HUB, color="#FFFFFF", size=22)
    else:
        sub = sub or " · ".join(m["short"] for m in app.pack.model_list
                                if m.get("brand") == brand and app.match([m["id"]]))
        mk = BRAND_MARK[brand]
        mark = T(mk, size={2: 15, 3: 13}.get(len(mk), 11), weight=ft.FontWeight.W_800, color="#FFFFFF")
    badge = ft.Container(mark, width=44, height=44, border_radius=12, alignment=ft.Alignment.CENTER,
                         gradient=lit(ft.Alignment.TOP_LEFT, ft.Alignment.BOTTOM_RIGHT, _lighter(col), col),
                         border=ft.Border.all(1, ft.Colors.with_opacity(0.35, "#FFFFFF")),
                         shadow=glow(col, 0.45, blur=14, y=4))
    fg = brand_fg(brand, p)
    right = []
    if count_label:
        right.append(pill(count_label, fg, ft.Colors.with_opacity(0.16, col), size=12))
    if filter_button and brand != "multi" and app.model == "all":
        go = lambda e, b=brand: app.set_setting("model", f"brand:{b}")
        tip = f"Show only {BRAND_SHORT[brand]}"
        right.append(ft.IconButton(ft.Icons.FILTER_ALT_OUTLINED, icon_color=fg, tooltip=tip, on_click=go)
                     if narrow else
                     ft.TextButton(f"Only {BRAND_SHORT[brand]}", icon=ft.Icons.FILTER_ALT_OUTLINED, on_click=go,
                                   tooltip=tip, style=ft.ButtonStyle(color=fg)))
    row = ft.Row([badge,
                  ft.Column([T(dict((b, t) for b, _, t in BRANDS)[brand], size=18, weight=ft.FontWeight.W_700,
                               color=p.ink),
                             T(sub, size=12, color=p.muted, max_lines=2)], spacing=2, expand=True),
                  *right], spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER)
    box = stripe_box(row, col, padding=12, stripe_w=5, border_color=ft.Colors.with_opacity(0.35, col),
                     gradient=lit(ft.Alignment.CENTER_LEFT, ft.Alignment.CENTER_RIGHT,
                                  ft.Colors.with_opacity(0.20 if p.dark else 0.16, col),
                                  ft.Colors.with_opacity(0.05, col), p.glass_lo),
                     shadow=glass_shadow(p, 0.6))
    return ft.Container(box, key=ft.ScrollKey(f"brand-{brand}"),
                        margin=ft.Margin.only(top=0 if first else 14))


def brand_jump(app, groups, lv_holder, unit):
    """'Jump to' chips, one per brand section; only shown when there is more than one section."""
    if len(groups) < 2:
        return None
    p = app.p

    def chip(b, n):
        col = BRAND_COLOR[b]

        async def jump(e):
            lv = lv_holder.get("lv")
            if lv is not None:
                await lv.scroll_to(scroll_key=f"brand-{b}", duration=350)

        return ft.Container(
            ft.Row([ft.Container(width=10, height=10, border_radius=5, bgcolor=col),
                    T(f"{BRAND_SHORT[b]} · {n} {unit[:-1] if n == 1 and unit.endswith('s') else unit}", size=13, weight=ft.FontWeight.W_600, color=p.ink)],
                   spacing=8, tight=True),
            bgcolor=p.chip, border=ft.Border.all(1, ft.Colors.with_opacity(0.5, col)), border_radius=20,
            padding=ft.Padding.symmetric(horizontal=12, vertical=7), ink=True, on_click=jump,
            tooltip=f"Jump to {BRAND_SHORT[b]}")

    return ft.Row([T("Jump to", size=12, color=p.muted, weight=ft.FontWeight.W_600)] +
                  [chip(b, len(items)) for b, items in groups],
                  spacing=8, wrap=True, run_spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER)


def brand_tag(app, models, p):
    b = app.pack.brand_of(models)
    label = BRAND_SHORT[b]
    return pill(label, brand_fg(b, p), ft.Colors.with_opacity(0.14, BRAND_COLOR[b]), size=11)


def flow_card(app, fl, featured=False, col=None, show_brand=False):
    p = app.p
    icon = FLOW_ICONS.get(fl.get("icon"), ft.Icons.ROUTE)
    if featured:
        icol, tint = "#FFFFFF", "#C2410C"
    elif fl.get("category") == "commission":
        icol, tint = "#0E7C66", ft.Colors.with_opacity(0.14, "#0E7C66")
    else:
        icol, tint = p.primary, ft.Colors.with_opacity(0.12, p.primary)
    tags = ([brand_tag(app, fl["models"], p)] if show_brand else []) + \
        [model_tag(s, p) for s in _models_short(app, fl["models"])]
    return card(ft.Column([
        ft.Row([icon_tile(icon, icol, tint), ft.Column([
            T(fl["title"], size=16, weight=ft.FontWeight.W_700, color=p.ink, max_lines=2),
            T(app.pack.cite(fl["src"]), size=12, color=p.muted, max_lines=1),
        ], spacing=2, expand=True)], spacing=12),
        ft.Container(T(fl["summary"], size=14, color=p.muted, max_lines=2), height=40,
                     alignment=ft.Alignment.TOP_LEFT),
        ft.Row(tags, spacing=6, wrap=True, run_spacing=6),
    ], spacing=10), p, padding=16,
        border_color="#C2410C" if featured else None,
        on_click=lambda e, i=fl["id"]: (app.flow_paths.pop(i, None), app.go(f"/flow/{i}")),
        col=col or ({"xs": 12, "md": 6} if featured else {"xs": 12, "md": 6, "xl": 4}))


def guides(app):
    p = app.p
    pad = _pad(app)
    flows = [f for f in app.pack.flow_list if app.match(f["models"])]
    cats = [
        ("safety", "Safety first", ft.Icons.HEALTH_AND_SAFETY, "#C2410C"),
        ("troubleshoot", "Guided troubleshooting", ft.Icons.ROUTE, None),
        ("commission", "Commissioning", ft.Icons.FACT_CHECK, "#0E7C66"),
    ]
    lv_holder = {}
    top = []
    if app.mode == "detailed":
        top.append(callout("info", "How guides work",
                           "Each step shows the manual or SolarEdge document it comes from. Answer the question "
                           "or confirm the action to move on; your path is kept so you can step back.", p))
    groups = group_by_brand(app, flows)
    jump = brand_jump(app, groups, lv_holder, "guides")
    if jump:
        top.append(jump)
    sections = []
    for i, (b, items) in enumerate(groups):
        sections.append(brand_header(app, b, f"{len(items)} guide{'s' if len(items) != 1 else ''}", first=i == 0))
        for cat, title, icon, color in cats:
            sub = [f for f in items if f.get("category", "troubleshoot") == cat]
            if sub:
                sections += [ft.Container(section_title(title, p, icon, color), padding=ft.Padding.only(top=4)),
                             ft.ResponsiveRow([flow_card(app, f, featured=cat == "safety") for f in sub],
                                              spacing=12, run_spacing=12)]
    if not flows:
        sections.append(callout("info", "No guides for this filter", "Pick another model or 'All'.", p))
    # one Column child so every section is built and the jump bar can scroll to it
    lv = ft.ListView(top + [ft.Column(sections, spacing=14)], spacing=14,
                     padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28), expand=True)
    lv_holder["lv"] = lv
    return lv


# ================================================================= REFERENCE (specs / commissioning / install / comms / useful info)
def _spec_card(app, m):
    p = app.p
    rows = []
    for i, (k, v) in enumerate(m["specs"]):
        rows.append(ft.Container(
            ft.ResponsiveRow([
                ft.Container(T(k, size=13, color=p.muted, weight=ft.FontWeight.W_600), col={"xs": 12, "sm": 5}),
                ft.Container(T(v, size=14, color=p.ink, selectable=True), col={"xs": 12, "sm": 7}),
            ], spacing=4, run_spacing=2, vertical_alignment=ft.CrossAxisAlignment.START),
            bgcolor=ft.Colors.with_opacity(0.6, p.surface2) if i % 2 else None,
            padding=ft.Padding.symmetric(horizontal=14, vertical=10), border_radius=8))
    doc = app.pack.docs[m["doc"]]
    return card(ft.Column([
        ft.Row([icon_tile(ft.Icons.SOLAR_POWER, BRAND_COLOR[m.get("brand", "cps")],
                          ft.Colors.with_opacity(0.12, BRAND_COLOR[m.get("brand", "cps")])),
                ft.Column([T(m["name"], size=17, weight=ft.FontWeight.W_700, color=p.ink),
                           T(doc["title"] + " · " + doc["rev"], size=12, color=p.muted)],
                          spacing=4, expand=True)], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
        ft.Column(rows, spacing=0),
        T(m["spec_note"], size=12, color=p.muted, italic=True),
    ], spacing=12), p, padding=16)


_ARTICLE_ICON = {"install": ft.Icons.STRAIGHTEN, "comms": ft.Icons.HUB, "info": ft.Icons.LIGHTBULB}
_REF_ARTICLE_INTRO = {
    "install": ("Installation essentials", "Clearances, cable sizes, torques, fusing, grid rules and comms wiring pulled from "
                "each installation manual, with page references."),
    "comms": ("Communications & third-party monitoring", "How each brand talks to its own cloud, how a SCADA or data logger can "
              "read it in parallel, and the network settings to give site IT."),
    "info": ("Useful info", "Datasheets, drawings, register maps and application notes - helpful for troubleshooting and "
             "installation, but not part of the manuals."),
}


def _article_card(app, a):
    p = app.p
    col = BRAND_COLOR[a["brand"]]
    return card(ft.Column([
        ft.Row([icon_tile(_ARTICLE_ICON.get(a.get("section"), ft.Icons.HUB), col, ft.Colors.with_opacity(0.13, col)),
                ft.Column([T(a["title"], size=16, weight=ft.FontWeight.W_700, color=p.ink, max_lines=2)],
                          spacing=4, expand=True)], spacing=12),
        ft.Container(T(a["summary"], size=14, color=p.muted, max_lines=2), height=40, alignment=ft.Alignment.TOP_LEFT),
    ], spacing=10), p, padding=16, on_click=lambda e, i=a["id"]: app.go(f"/article/{i}"),
        col={"xs": 12, "md": 6})


def reference(app):
    p = app.p
    pad = _pad(app, 1100)

    def ch(e):
        app.ref_section = list(e.control.selected)[0]
        app.render()

    seg = ft.SegmentedButton(
        selected=[app.ref_section], show_selected_icon=False, on_change=ch,
        segments=[ft.Segment(value=v, label=l, icon=i if app.width >= 520 else None)
                  for v, l, i in (("specs", "Specs", ft.Icons.TUNE),
                                  ("commission", "Commissioning", ft.Icons.FACT_CHECK),
                                  ("install", "Install", ft.Icons.STRAIGHTEN),
                                  ("comms", "Comms", ft.Icons.HUB),
                                  ("info", "Useful info", ft.Icons.LIGHTBULB))],
        style=ft.ButtonStyle(
            bgcolor={ft.ControlState.SELECTED: p.primary, ft.ControlState.DEFAULT: p.chip},
            color={ft.ControlState.SELECTED: p.on_primary, ft.ControlState.DEFAULT: p.ink},
            side=ft.BorderSide(1, p.glass_edge if p.dark else p.line)))
    controls = [ft.Row([seg], scroll=ft.ScrollMode.AUTO)]
    lv_holder = {}

    if app.ref_section == "specs":
        items = [m for m in app.pack.model_list if app.match([m["id"]])]
        groups = group_by_brand(app, items, models_of=lambda m: [m["id"]])
        unit, word = "models", "model"

        def body(group):
            return [_spec_card(app, m) for m in group]
    elif app.ref_section == "commission":
        controls.append(callout("info", "Commissioning checklists",
                                "Step-by-step start-up for each product, with the expected readings to confirm before "
                                "you move on. Each step cites its manual page or SolarEdge document.", p))
        items = [f for f in app.pack.flow_list if f.get("category") == "commission" and app.match(f["models"])]
        groups = group_by_brand(app, items)
        unit, word = "checklists", "checklist"

        def body(group):
            return [ft.ResponsiveRow([flow_card(app, f, col={"xs": 12, "md": 6}) for f in group],
                                     spacing=12, run_spacing=12)]
    else:
        sec_id = app.ref_section if app.ref_section in _REF_ARTICLE_INTRO else "comms"
        controls.append(callout("info", *_REF_ARTICLE_INTRO[sec_id], p))
        items = [a for a in app.pack.article_list
                 if a.get("section", "comms") == sec_id and app.match(a["models"])]
        groups = group_by_brand(app, items)
        unit, word = "topics", "topic"

        def body(group):
            return [ft.ResponsiveRow([_article_card(app, a) for a in group], spacing=12, run_spacing=12)]

    jump = brand_jump(app, groups, lv_holder, unit)
    if jump:
        controls.append(jump)
    sections = []
    for i, (b, group) in enumerate(groups):
        sections.append(brand_header(app, b, f"{len(group)} {word if len(group) == 1 else unit}", first=i == 0))
        sections += body(group)
    if not groups:
        sections.append(callout("info", "Nothing for this filter", "Pick another model or 'All'.", p))
    controls.append(ft.Column(sections, spacing=14))
    lv = ft.ListView(controls, spacing=14, padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28),
                     expand=True)
    lv_holder["lv"] = lv
    return lv


# ================================================================= SETTINGS
def settings_tab(app):
    p = app.p
    pad = _pad(app)
    s = app.settings
    pad = _pad(app, 900)

    def seg(key, options):
        return ft.SegmentedButton(
            selected=[s[key]], show_selected_icon=False,
            on_change=lambda e: app.set_setting(key, list(e.control.selected)[0]),
            segments=[ft.Segment(value=v, label=l) for v, l in options])

    def field(key, label, hint, kb=ft.KeyboardType.TEXT):
        return ft.TextField(value=s[key], label=label, hint_text=hint, keyboard_type=kb,
                            border_radius=12, on_blur=lambda e: s.set(key, e.control.value.strip()),
                            on_submit=lambda e: s.set(key, e.control.value.strip()))

    url_field = field("update_url", "Update URL (optional)", "https://…/pack.json", ft.KeyboardType.URL)
    status = T(f"Data pack v{app.pack.version} ({app.pack.source})", size=13, color=p.muted)

    def check_update(e):
        s.set("update_url", url_field.value.strip())
        if not s["update_url"]:
            app.snack("Enter an update URL first")
            return
        status.value = "Checking…"
        status.update()

        def work():
            try:
                ok, msg = fetch_update(s["update_url"], app.pack.version)
                if ok:
                    app.pack = load_pack(app.use_f)
            except Exception as ex:  # offline, bad JSON, failed validation…
                ok, msg = False, f"Update failed: {ex}"
            status.value = msg
            app.snack(msg)
            if ok:
                app.render()
            else:
                status.update()

        threading.Thread(target=work, daemon=True).start()

    def row(label, ctrl, sub=None):
        left = [T(label, size=15, weight=ft.FontWeight.W_600, color=p.ink)]
        if sub:
            left.append(T(sub, size=12, color=p.muted))
        return ft.ResponsiveRow([ft.Column(left, spacing=2, col={"xs": 12, "md": 5}),
                                 ft.Container(ctrl, col={"xs": 12, "md": 7})],
                                vertical_alignment=ft.CrossAxisAlignment.CENTER, run_spacing=8)

    def doc_row(d):
        url = d.get("url")
        row = ft.Row([ft.Icon(ft.Icons.OPEN_IN_NEW if url else ft.Icons.DESCRIPTION_OUTLINED, size=18,
                              color=p.primary if url else p.muted),
                      T(f"{d['title']} - {d['rev']}", size=13, color=p.primary if url else p.ink, expand=True)],
                     spacing=8, vertical_alignment=ft.CrossAxisAlignment.START)
        if not url:
            return row

        async def open_doc(e, u=url):
            await app.open_url(u)

        return ft.Container(row, on_click=open_doc, ink=True, border_radius=6,
                            padding=ft.Padding.symmetric(vertical=2), tooltip=url)

    docs = []
    where_by = {"cps": "From your Manuals folder"}
    present = [b for b, _, _ in BRANDS if any(d.get("brand", "cps") == b for d in app.pack.docs.values())]
    for i, brand in enumerate(present):
        where = where_by.get(brand, "Online documents (links open in browser)")
        ds = [d for d in app.pack.docs.values() if d.get("brand", "cps") == brand]
        docs.append(brand_header(app, brand, f"{len(ds)} documents", filter_button=False, first=i == 0,
                                 sub=" · ".join(m["short"] for m in app.pack.model_list if m.get("brand") == brand)))
        docs.append(T(where, size=12, color=p.muted, italic=True))
        docs += [doc_row(d) for d in ds]

    controls = [
        card(ft.Column([
            section_title("Display", p, ft.Icons.TUNE),
            row("Theme", seg("theme", [("system", "System"), ("light", "Light"), ("dark", "Dark")]),
                "Light is easiest to read in direct sun."),
            row("Default detail level", seg("mode", [("quick", "Quick"), ("detailed", "Detailed")]),
                "Quick: short steps. Detailed: causes, full manual text, background."),
            row("Temperature", seg("temp_unit", [("F", "°F"), ("C", "°C")]),
                "In °F the manual's original °C value is kept in brackets."),
        ], spacing=16), p),
        card(ft.Column([
            section_title("Features in testing", p, ft.Icons.WARNING_AMBER_ROUNDED),
            row("Strings sizing tool", ft.Switch(
                label="Shown (testing)" if s["strings_on"] else "Off", value=bool(s["strings_on"]),
                on_change=lambda e: (app.set_setting("strings_on", e.control.value),
                                     app.snack("Strings tab turned on - it needs further testing" if e.control.value
                                               else "Strings tab hidden"))),
                "Sizes PV strings for 2-3 MPPT string inverters and draws the wiring. Not yet field-tested - check every "
                "result against the datasheets, the NEC and the AHJ before you rely on it."),
        ], spacing=16), p),
        card(ft.Column([
            section_title("Updates & info requests", p, ft.Icons.SYSTEM_UPDATE_ALT),
            T("The app runs fully offline. If you host a newer pack.json (e.g. on GitHub or a shared drive "
              "with an https link), it can be pulled in here. The bundled pack is kept as a fallback.",
              size=13, color=p.muted),
            url_field,
            ft.Row([ft.Button("Check for update", icon=ft.Icons.SYSTEM_UPDATE_ALT, on_click=check_update),
                    status], spacing=14, wrap=True),
            ft.Divider(color=p.line),
            field("support_email", "Info-request email", "Where 'Request info' sends", ft.KeyboardType.EMAIL),
            field("tech_name", "Your name (added to requests)", "Optional"),
        ], spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH), p),
        card(ft.Column([
            section_title("Source documents", p, ft.Icons.MENU_BOOK),
            *docs,
            callout("caution", "Use with the manual",
                    "Steps are condensed from the CPS manuals and SolarEdge documents listed above, with page or "
                    "section references. Text marked 'Background' is explanatory and not from the manufacturer. "
                    "Always follow site safety rules, NFPA 70E, and the current manufacturer documentation.", p),
        ], spacing=10), p),
    ]
    return ft.ListView(controls, spacing=14, padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28),
                       expand=True)
