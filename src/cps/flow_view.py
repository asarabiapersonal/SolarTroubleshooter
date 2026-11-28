"""Guided troubleshooting runner - one step at a time with a visible path."""
from __future__ import annotations

import flet as ft

from .theme import FLOW_ICONS, MONO, RESULT_STYLE, result_color
from .widgets import (T, big_button, callout, card, glass_fill, glass_shadow, glass_wrap, glow, icon_tile,
                      option_button, section_title, stripe_box)

KIND = {"ask": ("Question", ft.Icons.HELP_OUTLINE), "do": ("Action", ft.Icons.TASK_ALT)}


def _chosen(node, nxt):
    for o in node["options"]:
        if o["to"] == nxt:
            return o["label"]
    return ""


def build(app, fid, route):
    p = app.p
    fl = app.pack.flows[fid]
    nodes = fl["nodes"]
    path = app.flow_paths.get(fid) or [fl["start"]]
    path = [n for n in path if n in nodes] or [fl["start"]]
    app.flow_paths[fid] = path
    cur_id = path[-1]
    node = nodes[cur_id]
    detailed = app.mode == "detailed"
    wide = app.wide
    step_no = len(path)

    def rerender():
        app.render()

    def choose(to):
        path.append(to)
        rerender()

    def back(e=None):
        if len(path) > 1:
            path.pop()
            rerender()

    def restart(e=None):
        app.flow_paths[fid] = [fl["start"]]
        rerender()

    def jump(i):
        del path[i + 1:]
        rerender()

    # ------------------------------------------------------------ step card
    if node["kind"] == "end":
        icon, _, label = RESULT_STYLE[node["result"]]
        accent = result_color(node["result"], p)
    else:
        label, icon = KIND[node["kind"]]
        accent = p.primary
    tint = ft.Colors.with_opacity(0.14, accent)

    head = ft.Row([
        icon_tile(icon, accent, tint, size=46, icon_size=26),
        ft.Column([T(f"STEP {step_no}", size=11, weight=ft.FontWeight.W_700, color=p.muted),
                   T(label, size=15, weight=ft.FontWeight.W_700, color=accent)], spacing=0, expand=True),
    ] + ([ft.Container(T(f"{app.pack.docs[node.get('doc') or fl['src']['doc']].get('short', 'Manual')} p.{node['page']}",
                         size=12, color=p.muted, weight=ft.FontWeight.W_600),
                       border=ft.Border.all(1, p.line), border_radius=8,
                       padding=ft.Padding.symmetric(horizontal=10, vertical=5))] if node.get("page") else []),
        spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    items = [head, T(node["text"], size=24 if wide else 20, weight=ft.FontWeight.W_600, color=p.ink,
                     selectable=True)]

    if node.get("expect"):
        items.append(stripe_box(ft.Column([
            T("EXPECTED / LIMIT", size=11, weight=ft.FontWeight.W_700, color=p.muted),
            T(node["expect"], size=16, color=p.ink, mono=True)], spacing=4),
            p.accent, bg=p.surface2, radius=10, padding=ft.Padding.symmetric(horizontal=14, vertical=12)))
    if node.get("warn"):
        items.append(callout("danger" if node.get("kind") == "end" and node["result"] == "danger" else "caution",
                             "Safety", node["warn"], p))
    if node.get("detail"):
        if detailed or node["kind"] == "end":
            items.append(T(node["detail"], size=15, color=p.ink, selectable=True))
        else:
            items.append(ft.ExpansionTile(
                title=T("More info", size=14, weight=ft.FontWeight.W_600, color=p.primary),
                controls=[ft.Container(T(node["detail"], size=15, color=p.ink, selectable=True),
                                       padding=ft.Padding.only(left=4, right=4, bottom=8))],
                tile_padding=ft.Padding.symmetric(horizontal=0), controls_padding=0,
                icon_color=p.primary, collapsed_icon_color=p.primary,
                shape=ft.RoundedRectangleBorder(radius=0), collapsed_shape=ft.RoundedRectangleBorder(radius=0),
                expanded_cross_axis_alignment=ft.CrossAxisAlignment.START))

    # options
    opts = node["options"]
    if opts:
        n = len(opts)
        col = {"xs": 12, "sm": 12 if n == 1 else 6, "lg": 12 // n if n <= 3 else 6}
        btns = []
        for i, o in enumerate(opts):
            if n == 1:
                b = big_button(o["label"], lambda e, to=o["to"]: choose(to), p, icon=ft.Icons.ARROW_FORWARD,
                               expand=True)
            else:
                b = option_button(o["label"], lambda e, to=o["to"]: choose(to), p)
            btns.append(ft.Container(b, col=col))
        items.append(ft.ResponsiveRow(btns, spacing=12, run_spacing=12))
    else:  # end node
        end_btns = [big_button("Restart guide", restart, p, icon=ft.Icons.RESTART_ALT, primary=False)]
        if node.get("link") and node["link"] in app.pack.flows:
            lk = app.pack.flows[node["link"]]
            end_btns.insert(0, big_button(f"Open: {lk['title']}",
                                          lambda e: (app.flow_paths.pop(lk["id"], None),
                                                     app.go(route.rsplit("/flow/", 1)[0] + f"/flow/{lk['id']}")),
                                          p, icon=ft.Icons.ARROW_FORWARD))
        items.append(ft.Row(end_btns, spacing=12, wrap=True, run_spacing=12))

    step_card = ft.Container(
        ft.Column(items, spacing=18),
        gradient=glass_fill(p), border_radius=18, padding=24 if wide else 18,
        border=ft.Border.all(2 if node["kind"] == "end" else 1, accent if node["kind"] == "end" else p.glass_edge),
        shadow=glass_shadow(p, 1.2) + (glow(accent, 0.22, blur=28, y=8) if node["kind"] == "end" else []))

    nav = ft.Row([
        ft.TextButton("Previous step", icon=ft.Icons.UNDO, on_click=back, disabled=len(path) == 1),
        ft.TextButton("Restart", icon=ft.Icons.RESTART_ALT, on_click=restart, disabled=len(path) == 1),
    ], spacing=8, wrap=True)

    # ------------------------------------------------------------ path timeline
    tl = []
    for i, nid in enumerate(path):
        n = nodes[nid]
        current = i == len(path) - 1
        dot_col = accent if current else p.primary
        answer = _chosen(n, path[i + 1]) if not current else ""
        row_items = [T(n["text"], size=13, color=p.ink if current else p.muted, max_lines=3,
                       weight=ft.FontWeight.W_600 if current else None)]
        if answer and n["kind"] == "ask":
            row_items.append(ft.Container(T(answer, size=12, color=p.primary, weight=ft.FontWeight.W_600),
                                          bgcolor=ft.Colors.with_opacity(0.10, p.primary), border_radius=6,
                                          padding=ft.Padding.symmetric(horizontal=8, vertical=3)))
        line = ft.Container(width=2, expand=True, bgcolor=p.line) if not current else ft.Container(height=0)
        tl.append(ft.Container(ft.Row([
            ft.Column([ft.Container(
                T(str(i + 1), size=11, weight=ft.FontWeight.W_700, color="#FFFFFF" if current else dot_col),
                width=24, height=24, border_radius=12, alignment=ft.Alignment.CENTER,
                bgcolor=dot_col if current else ft.Colors.with_opacity(0.14, dot_col)), line],
                spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER, width=24),
            ft.Container(ft.Column(row_items, spacing=6), expand=True, padding=ft.Padding.only(bottom=12, top=2)),
        ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.STRETCH, intrinsic_height=True),
            on_click=None if current else (lambda e, i=i: jump(i)), ink=not current, border_radius=8,
            tooltip=None if current else "Go back to this step"))
    timeline = ft.Column(tl, spacing=0)

    src = ft.Row([ft.Icon(ft.Icons.MENU_BOOK, size=14, color=p.muted),
                  T(app.pack.cite(fl["src"]), size=12, color=p.muted, expand=True)], spacing=6)
    src_url = app.pack.doc_url(fl["src"])
    if src_url:
        async def open_src(e):
            await app.open_url(src_url)
        src = ft.Container(ft.Row([ft.Icon(ft.Icons.OPEN_IN_NEW, size=14, color=p.primary),
                                   T(app.pack.cite(fl["src"]), size=12, color=p.primary, expand=True)], spacing=6),
                           on_click=open_src, ink=True, border_radius=6, tooltip=src_url,
                           padding=ft.Padding.symmetric(vertical=4))

    title_block = ft.Row([
        icon_tile(FLOW_ICONS.get(fl.get("icon"), ft.Icons.ROUTE), p.primary,
                  ft.Colors.with_opacity(0.12, p.primary), size=40, icon_size=22),
        ft.Column([T(fl["title"], size=20 if wide else 17, weight=ft.FontWeight.W_700, color=p.ink),
                   T(fl["summary"], size=13, color=p.muted)], spacing=2, expand=True)], spacing=12)

    if wide:
        side = app.side_pad(1180)
        body = ft.Container(ft.Row([
            ft.Column([title_block, step_card, nav, src], spacing=16, expand=True, scroll=ft.ScrollMode.AUTO),
            ft.Column([card(ft.Column([section_title("Your path", p, ft.Icons.ROUTE), timeline],
                                      spacing=14), p, padding=16)],
                      width=340, scroll=ft.ScrollMode.AUTO),
        ], spacing=20, vertical_alignment=ft.CrossAxisAlignment.START, expand=True),
            padding=ft.Padding.only(left=side, right=side, top=18, bottom=18), expand=True)
    else:
        side = app.side_pad(760)
        body = ft.ListView([
            title_block, step_card, nav,
            glass_wrap(ft.ExpansionTile(
                title=T(f"Your path ({len(path)} step{'s' if len(path) != 1 else ''})", size=14,
                        weight=ft.FontWeight.W_600, color=p.ink),
                leading=ft.Icon(ft.Icons.ROUTE, color=p.muted), controls=[timeline],
                controls_padding=ft.Padding.only(left=16, right=16, bottom=8),
                bgcolor=ft.Colors.TRANSPARENT, collapsed_bgcolor=ft.Colors.TRANSPARENT,
                shape=ft.RoundedRectangleBorder(radius=14), collapsed_shape=ft.RoundedRectangleBorder(radius=14)), p),
            src,
        ], spacing=14, expand=True, padding=ft.Padding.only(left=side, right=side, top=14, bottom=28))

    return ft.View(
        route=route, bgcolor=p.bg, padding=0,
        appbar=ft.AppBar(title=T("Commissioning" if fl.get("category") == "commission" else "Guided troubleshooting", size=17, color=p.ink, weight=ft.FontWeight.W_600),
                         bgcolor=p.chrome_hi, color=p.ink, elevation_on_scroll=0,
                         actions=[ft.IconButton(ft.Icons.RESTART_ALT, tooltip="Restart guide", on_click=restart,
                                                icon_color=p.muted)]),
        controls=[body])
