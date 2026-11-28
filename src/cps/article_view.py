"""Reference article screen (communications & third-party monitoring)."""
from __future__ import annotations

import flet as ft

from .widgets import T, bullets, callout, card, section_title


def _table(rows, p, wide):
    head, body = rows[0], rows[1:]
    n = len(head)
    spans = {2: [5, 7], 3: [3, 5, 4]}.get(n, [12 // n] * n)
    out = []
    if wide:
        out.append(ft.Container(
            ft.ResponsiveRow([ft.Container(T(h.upper(), size=11, weight=ft.FontWeight.W_700, color=p.muted),
                                           col={"xs": spans[i]}) for i, h in enumerate(head)], spacing=8),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8)))
    for r_i, r in enumerate(body):
        cells = []
        for i, v in enumerate(r):
            first = i == 0
            txt = T(v, size=14 if not first else 13, color=p.ink if not first else p.ink,
                    weight=ft.FontWeight.W_600 if first else None, selectable=True)
            if not wide and not first:  # stacked on phones: label each value with its column name
                txt = ft.Column([T(head[i], size=11, color=p.muted, weight=ft.FontWeight.W_700), txt], spacing=1)
            cells.append(ft.Container(txt, col={"xs": 12, "md": spans[i]} if not wide else {"xs": spans[i]}))
        out.append(ft.Container(ft.ResponsiveRow(cells, spacing=8, run_spacing=4,
                                                 vertical_alignment=ft.CrossAxisAlignment.START),
                                bgcolor=ft.Colors.with_opacity(0.6, p.surface2) if r_i % 2 == 0 else None, border_radius=8,
                                padding=ft.Padding.symmetric(horizontal=12, vertical=9)))
    return ft.Column(out, spacing=0)


def build(app, aid, route):
    p = app.p
    a = app.pack.articles[aid]
    wide = app.width >= 700
    side = app.side_pad(900)
    from .screens import brand_tag  # local import avoids a cycle

    blocks = [card(ft.Column([
        ft.Row([brand_tag(app, a["models"], p)], wrap=True),
        T(a["title"], size=24 if app.wide else 20, weight=ft.FontWeight.W_700, color=p.ink),
        T(a["summary"], size=15, color=p.muted),
    ], spacing=8), p, padding=20)]

    for s in a["sections"]:
        if s.get("bg"):
            body = [bullets(s["bullets"], p, size=14)] if s["bullets"] else []
            blocks.append(callout("bg", s["heading"], body, p))
            continue
        items = [section_title(s["heading"], p)]
        if s.get("bullets"):
            items.append(bullets(s["bullets"], p))
        if s.get("table"):
            items.append(_table(s["table"], p, wide))
        if s.get("note"):
            items.append(T(s["note"], size=12, color=p.muted, italic=True))
        blocks.append(card(ft.Column(items, spacing=12), p, padding=16))

    src_rows = [section_title("Sources", p, ft.Icons.MENU_BOOK)]
    for src in a["sources"]:
        url = app.pack.doc_url(src)
        row = ft.Row([ft.Icon(ft.Icons.OPEN_IN_NEW if url else ft.Icons.DESCRIPTION_OUTLINED, size=16,
                              color=p.primary if url else p.muted),
                      T(app.pack.cite(src), size=13, color=p.primary if url else p.ink, expand=True)],
                     spacing=8, vertical_alignment=ft.CrossAxisAlignment.START)
        if url:
            async def go(e, u=url):
                await app.open_url(u)
            row = ft.Container(row, on_click=go, ink=True, border_radius=6, tooltip=url,
                               padding=ft.Padding.symmetric(vertical=3))
        src_rows.append(row)
    blocks.append(card(ft.Column(src_rows, spacing=8), p, padding=16))

    return ft.View(
        route=route, bgcolor=p.bg, padding=0,
        appbar=ft.AppBar(title=T("Comms reference", size=17, color=p.ink, weight=ft.FontWeight.W_600),
                         bgcolor=p.chrome_hi, color=p.ink, elevation_on_scroll=0),
        controls=[ft.ListView(blocks, spacing=14, expand=True,
                              padding=ft.Padding.only(left=side, right=side, top=16, bottom=32))])
