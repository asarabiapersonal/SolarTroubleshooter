"""Fault / code detail screen."""
from __future__ import annotations

from urllib.parse import quote

import flet as ft

from .data import TYPE_LABEL
from .theme import type_color, type_tint
from .data import norm as _norm
from .widgets import (T, big_button, bullets, callout, card, cite, glass_shadow, glass_wrap, model_tag, numbered,
                      section_title, stripe_box, type_badge)


def summary_text(app, f):
    lines = [f"{f['code']}" + (f" ({f['alias']})" if f.get("alias") else "") + f" - {f['title']}",
             f"Type: {TYPE_LABEL[f['type']]}",
             "Models: " + ", ".join(app.pack.models[m]["name"] for m in f["models"]),
             "", "Steps (per manual):"]
    lines += [f"{i}. {s}" for i, s in enumerate(f["steps"], 1)]
    lines += ["", "Source: " + app.pack.cite(f["src"]) + f" - {app.pack.docs[f['src']['doc']]['rev']}",
              f"Data pack v{app.pack.version}"]
    return "\n".join(lines)


def build(app, fid, route):
    from .screens import brand_tag  # local import avoids a cycle
    p = app.p
    f = app.pack.faults[fid]
    tc, tint = type_color(f["type"], p), type_tint(f["type"], p)
    detailed = app.mode == "detailed"
    pad = 24 if app.wide else 14

    # ---------- hero
    hero_items = [
        ft.Row([type_badge(f["type"], p, solid=True), brand_tag(app, f["models"], p)] +
               [model_tag(app.pack.models[m]["short"], p) for m in f["models"]],
               spacing=8, wrap=True, run_spacing=6),
        T(f["code"], size=30 if app.wide else 24, color=p.ink, mono=True, selectable=True),
    ]
    alias = f.get("alias", "")
    if alias and _norm(alias) not in (_norm(f["code"]), _norm(f["title"])):
        # CPS aliases are the LCD message; SolarEdge aliases are related codes / LCD-unit codes
        label = "LCD: " if app.pack.brand_of(f["models"]) == "cps" else "Also: "
        if alias.lower().startswith(("lcd", "also", "includes")):
            label = ""
        hero_items.append(T(label + alias, size=14, color=p.muted, mono=True))
    hero_items.append(T(f["title"], size=19 if app.wide else 17, weight=ft.FontWeight.W_600, color=p.ink))
    if detailed and f.get("definition"):
        hero_items.append(T(f["definition"], size=15, color=p.ink))
    hero = stripe_box(
        ft.Column(hero_items, spacing=8), tc, radius=16, padding=20, stripe_w=6,
        border_color=ft.Colors.with_opacity(0.35, tc),
        gradient=ft.LinearGradient(begin=ft.Alignment.TOP_LEFT, end=ft.Alignment.BOTTOM_RIGHT,
                                   colors=[ft.Colors.with_opacity(0.95, tint), p.glass_hi, p.glass_lo]),
        shadow=glass_shadow(p))

    blocks = [hero]

    # ---------- safety
    cautions = f.get("cautions", [])
    if len(cautions) == 1:
        blocks.append(callout("caution", "Caution", cautions[0], p))
    elif cautions:
        blocks.append(callout("caution", "Cautions", [bullets(cautions, p, size=14)], p))

    # ---------- guided flow
    if f.get("flow"):
        fl = app.pack.flows[f["flow"]]

        def start(e, fid=fl["id"]):
            app.flow_paths.pop(fid, None)
            app.go(f"{route}/flow/{fid}")

        blocks.append(card(ft.ResponsiveRow([
            ft.Column([T("Guided troubleshooting", size=12, weight=ft.FontWeight.W_700, color=p.muted),
                       T(fl["title"], size=16, weight=ft.FontWeight.W_600, color=p.ink),
                       T("One step at a time · " + app.pack.cite(fl["src"]), size=13, color=p.muted)],
                      spacing=2, col={"xs": 12, "sm": 7}),
            ft.Container(big_button("Start guide", start, p, icon=ft.Icons.PLAY_ARROW_ROUNDED),
                         alignment=ft.Alignment.CENTER_RIGHT if app.width >= 576 else ft.Alignment.CENTER_LEFT,
                         col={"xs": 12, "sm": 5}),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER, run_spacing=12), p,
            tint=ft.Colors.with_opacity(0.16 if not p.dark else 0.14, p.primary),
            border_color=ft.Colors.with_opacity(0.35, p.primary)))

    # ---------- steps
    if detailed:
        if f.get("causes"):
            blocks.append(card(ft.Column([section_title("Possible causes", p, ft.Icons.TROUBLESHOOT),
                                          bullets(f["causes"], p)], spacing=12), p))
        blocks.append(card(ft.Column([
            section_title("Manual procedure", p, ft.Icons.MENU_BOOK),
            numbered(f["steps"], p, tc), cite(app.pack.cite(f["src"]), p)], spacing=14), p))
        if f.get("why"):
            blocks.append(callout("bg", "Background (not from manual)", f["why"], p))
    else:
        quick = f.get("quick") or f["steps"]
        blocks.append(card(ft.Column([
            section_title("Quick steps", p, ft.Icons.BOLT),
            numbered(quick, p, tc, size=17, gap=14),
            cite(app.pack.cite(f["src"]), p)], spacing=14), p))
        blocks.append(glass_wrap(ft.ExpansionTile(
            title=T("Full manual procedure", size=15, weight=ft.FontWeight.W_600, color=p.ink),
            leading=ft.Icon(ft.Icons.MENU_BOOK, color=p.muted),
            controls=[ft.Container(numbered(f["steps"], p, tc, size=15), padding=ft.Padding.only(left=16, right=16, bottom=16))],
            bgcolor=ft.Colors.TRANSPARENT, collapsed_bgcolor=ft.Colors.TRANSPARENT, icon_color=p.muted,
            collapsed_icon_color=p.muted, shape=ft.RoundedRectangleBorder(radius=14),
            collapsed_shape=ft.RoundedRectangleBorder(radius=14)), p))

    # ---------- related
    if f.get("related"):
        chips = []
        for rid in f["related"]:
            r = app.pack.faults[rid]
            chips.append(ft.Container(
                ft.Row([ft.Container(width=8, height=8, border_radius=4, bgcolor=type_color(r["type"], p)),
                        T(r["code"], size=13, mono=True, color=p.ink)], spacing=8, tight=True),
                border=ft.Border.all(1, p.glass_edge if p.dark else p.line), border_radius=10, bgcolor=p.chip,
                padding=ft.Padding.symmetric(horizontal=12, vertical=8), ink=True,
                on_click=lambda e, i=rid: app.go(f"/fault/{i}")))
        blocks.append(ft.Column([section_title("Related codes", p), ft.Row(chips, wrap=True, spacing=8, run_spacing=8)],
                                spacing=10))

    # ---------- actions
    async def copy(e):
        await app.copy(summary_text(app, f), "Fault summary copied")

    async def request(e):
        to = app.settings["support_email"]
        if not to:
            app.snack("Set an info-request email in Settings first")
            return
        body = summary_text(app, f) + "\n\nSite / inverter SN:\nQuestion:\n"
        if app.settings["tech_name"]:
            body += f"\n- {app.settings['tech_name']}"
        await app.open_url(f"mailto:{to}?subject={quote('Info request: ' + f['code'])}&body={quote(body)}")

    actions = [ft.OutlinedButton("Copy summary", icon=ft.Icons.CONTENT_COPY, on_click=copy),
               ft.OutlinedButton("Request info", icon=ft.Icons.MAIL_OUTLINE, on_click=request)]
    url = app.pack.doc_url(f["src"])
    if url:
        async def open_src(e):
            await app.open_url(url)
        actions.append(ft.OutlinedButton("Open source document", icon=ft.Icons.OPEN_IN_NEW, on_click=open_src,
                                         tooltip=url))
    blocks.append(ft.Row(actions, spacing=10, wrap=True, run_spacing=10))

    side = app.side_pad(920)
    content = ft.ListView(blocks, spacing=14, expand=True,
                          padding=ft.Padding.only(left=side, right=side, top=16, bottom=32))
    return ft.View(
        route=route, bgcolor=p.bg, padding=0,
        appbar=ft.AppBar(title=T(f["code"], size=18, mono=True, color=p.ink), bgcolor=p.chrome_hi,
                         color=p.ink, center_title=False, elevation_on_scroll=0,
                         actions=[ft.IconButton(ft.Icons.CONTENT_COPY, tooltip="Copy summary", on_click=copy,
                                                icon_color=p.muted)]),
        controls=[content])
