"""Reusable UI building blocks. Every builder takes the active Palette `p`."""
from __future__ import annotations

import flet as ft

from .theme import MONO, Palette, type_color, type_tint
from .data import TYPE_LABEL

R = 14  # standard corner radius
FALLBACK = ["Sym"]  # DejaVu Sans: arrows, Ω, ≈, ≤, Φ, ▲ etc. when the platform font lacks them


# ---------------------------------------------------------------- glass look
# Panels are translucent, lit from the top-left, with a 1 px rim light and a soft shadow. They sit on a
# pre-rendered ambient-light background, so no live blur is needed (keeps tablets fast).
def lit(begin=ft.Alignment.TOP_LEFT, end=ft.Alignment.BOTTOM_RIGHT, *colors):
    return ft.LinearGradient(begin=begin, end=end, colors=list(colors))


def glass_fill(p: Palette, hi=None, lo=None):
    return lit(ft.Alignment.TOP_LEFT, ft.Alignment.BOTTOM_RIGHT, hi or p.glass_hi, lo or p.glass_lo)


def glass_shadow(p: Palette, lift=1.0):
    return [ft.BoxShadow(blur_radius=22 * lift, offset=ft.Offset(0, 8 * lift), color=p.shadow),
            ft.BoxShadow(blur_radius=2, offset=ft.Offset(0, 1),
                         color=ft.Colors.with_opacity(0.30 if p.dark else 0.05, "#000000"))]


def glow(color, strength=0.35, blur=18, y=6):
    """Colored light spill under a lit element (primary buttons, selected chips, badges)."""
    return [ft.BoxShadow(blur_radius=blur, offset=ft.Offset(0, y), color=ft.Colors.with_opacity(strength, color))]


def lighten(hexcol, f):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % tuple(int(c + (255 - c) * f) for c in (r, g, b))


def glass_wrap(control, p: Palette, radius=14, padding=None):
    """Put a Material control (ExpansionTile, etc.) on a glass panel."""
    return ft.Container(control, gradient=glass_fill(p), border=ft.Border.all(1, p.glass_edge),
                        border_radius=radius, shadow=glass_shadow(p, 0.6), padding=padding,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS)


def lit_primary(p: Palette, color=None):
    """Gradient + glow for a primary (lit) control."""
    base = color or p.primary
    hi = lighten(base, 0.25) if color else p.primary_hi
    return dict(gradient=lit(ft.Alignment.TOP_LEFT, ft.Alignment.BOTTOM_RIGHT, hi, base),
                border=ft.Border.all(1, ft.Colors.with_opacity(0.35, "#FFFFFF")),
                shadow=glow(base, 0.40 if not p.dark else 0.30, blur=16, y=5))


def T(value, size=14, weight=None, color=None, mono=False, italic=False, max_lines=None,
      selectable=False, align=None, expand=None):
    return ft.Text(value, size=size, weight=weight, color=color, italic=italic,
                   font_family=MONO if mono else None, font_family_fallback=FALLBACK, max_lines=max_lines,
                   overflow=ft.TextOverflow.ELLIPSIS if max_lines else None,
                   selectable=selectable, text_align=align, expand=expand)


def pill(label, fg, bg, icon=None, size=12, mono=False):
    row = []
    if icon:
        row.append(ft.Icon(icon, size=size + 2, color=fg))
    row.append(T(label, size=size, weight=ft.FontWeight.W_600, color=fg, mono=mono))
    return ft.Container(ft.Row(row, spacing=4, tight=True),
                        bgcolor=bg, border_radius=20,
                        padding=ft.Padding.symmetric(horizontal=10, vertical=4))


def type_badge(t, p: Palette, size=12, solid=False):
    label = TYPE_LABEL[t].upper()
    if solid:
        return pill(label, "#FFFFFF" if not p.dark else "#0C141E", type_color(t, p), size=size)
    return pill(label, type_color(t, p), type_tint(t, p), size=size)


def model_tag(short, p: Palette):
    return ft.Container(T(short, size=11, color=p.muted, weight=ft.FontWeight.W_500),
                        border=ft.Border.all(1, p.line), border_radius=6,
                        padding=ft.Padding.symmetric(horizontal=7, vertical=2))


def cite(text, p: Palette):
    return ft.Container(
        ft.Row([ft.Icon(ft.Icons.MENU_BOOK, size=14, color=p.muted),
                T(text, size=12, color=p.muted, expand=True)],
               spacing=6, vertical_alignment=ft.CrossAxisAlignment.START),
        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        bgcolor=ft.Colors.with_opacity(0.65, p.surface2), border_radius=8)


def card(content, p: Palette, on_click=None, stripe=None, padding=16, bgcolor=None, col=None,
         expand=None, border_color=None, tint=None):
    """Glass panel. `tint` colors the far corner of the glass (e.g. a primary-tinted call to action)."""
    inner = ft.Container(content, padding=padding, expand=True)
    body = ft.Container(ft.Row([ft.Container(content, expand=True)], spacing=0), padding=padding,
                        border=ft.Border(left=ft.BorderSide(5, stripe))) if stripe else inner
    kw = {"col": col} if col is not None else {}
    fill = {"bgcolor": bgcolor} if bgcolor else {"gradient": glass_fill(p, lo=tint)}
    return ft.Container(
        body, border_radius=R, **fill,
        border=ft.Border.all(1.5 if border_color else 1, border_color or p.glass_edge),
        shadow=glass_shadow(p), on_click=on_click, ink=on_click is not None,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS, expand=expand, **kw)


def stripe_box(content, stripe, bg=None, gradient=None, radius=12, padding=14, stripe_w=4,
               border_color=None, shadow=None):
    """Rounded box with a colored left stripe. Uses clipping instead of a one-sided border so the
    corners stay clean (Flutter can't round non-uniform borders)."""
    # The stripe is a square-cornered left border on an inner box; the outer box rounds and clips it.
    # (No IntrinsicHeight: it mis-measured wrapped text set in a late-loading font and clipped it.)
    return ft.Container(
        ft.Container(ft.Row([ft.Container(content, expand=True)], spacing=0),
                     padding=padding, border=ft.Border(left=ft.BorderSide(stripe_w, stripe))),
        bgcolor=bg, gradient=gradient, border_radius=radius, clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        border=ft.Border.all(1, border_color) if border_color else None, shadow=shadow)


def section_title(text, p: Palette, icon=None, color=None):
    row = []
    if icon:
        row.append(ft.Icon(icon, size=18, color=color or p.primary))
    row.append(T(text.upper(), size=12, weight=ft.FontWeight.W_700, color=color or p.muted))
    return ft.Row(row, spacing=8)


def numbered(steps, p: Palette, color, size=16, gap=12):
    rows = []
    for i, s in enumerate(steps, 1):
        rows.append(ft.Row([
            ft.Container(T(str(i), size=13, weight=ft.FontWeight.W_700, color="#FFFFFF"),
                         width=26, height=26, border_radius=13, bgcolor=color,
                         alignment=ft.Alignment.CENTER),
            ft.Container(T(s, size=size, color=p.ink, selectable=True), expand=True,
                         padding=ft.Padding.only(top=2)),
        ], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START))
    return ft.Column(rows, spacing=gap)


def bullets(items, p: Palette, size=15):
    return ft.Column([
        ft.Row([ft.Container(width=6, height=6, border_radius=3, bgcolor=p.muted,
                             margin=ft.Margin.only(top=8)),
                T(s, size=size, color=p.ink, expand=True, selectable=True)],
               spacing=10, vertical_alignment=ft.CrossAxisAlignment.START)
        for s in items], spacing=8)


CALLOUT = {
    "danger":  (ft.Icons.DANGEROUS, "#B91C1C", "#FDE3E3", "#F87171", "#3B1416"),
    "caution": (ft.Icons.WARNING_AMBER_ROUNDED, "#A35F00", "#FDF0D5", "#F0B33B", "#372A0E"),
    "info":    (ft.Icons.INFO_OUTLINE, "#164E7A", "#E3EEF9", "#8CC6F2", "#132D45"),
    "bg":      (ft.Icons.LIGHTBULB_OUTLINE, "#4B3FA8", "#ECEAFB", "#A9A3F7", "#221F45"),
    "ok":      (ft.Icons.CHECK_CIRCLE, "#15803D", "#DDF5E5", "#4ADE80", "#12321F"),
}


def callout(kind, title, body, p: Palette):
    icon, fg_l, bg_l, fg_d, bg_d = CALLOUT[kind]
    fg, bg = (fg_d, bg_d) if p.dark else (fg_l, bg_l)
    items = [T(title, size=13, weight=ft.FontWeight.W_700, color=fg)]
    if isinstance(body, str):
        items.append(T(body, size=14, color=p.ink, selectable=True))
    else:
        items.extend(body)
    return stripe_box(
        ft.Row([ft.Icon(icon, color=fg, size=22),
                ft.Column(items, spacing=4, expand=True)],
               spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
        fg, gradient=lit(ft.Alignment.TOP_LEFT, ft.Alignment.BOTTOM_RIGHT,
                         ft.Colors.with_opacity(0.92 if not p.dark else 0.85, bg),
                         ft.Colors.with_opacity(0.72 if not p.dark else 0.60, bg)),
        border_color=ft.Colors.with_opacity(0.30, fg), shadow=glass_shadow(p, 0.5))


def icon_tile(icon, color, tint, size=44, icon_size=24):
    return ft.Container(ft.Icon(icon, color=color, size=icon_size), width=size, height=size,
                        border_radius=size * 0.3, bgcolor=tint, alignment=ft.Alignment.CENTER,
                        border=ft.Border.all(1, ft.Colors.with_opacity(0.18, "#FFFFFF")))


def big_button(label, on_click, p: Palette, icon=None, primary=True, color=None, expand=False):
    """Primary: lit gradient with a soft glow. Secondary: clear glass."""
    if primary:
        fg = "#FFFFFF" if color else p.on_primary
        deco = lit_primary(p, color)
    else:
        fg = p.ink
        deco = dict(gradient=glass_fill(p), border=ft.Border.all(1.2, p.line if not p.dark else p.glass_edge),
                    shadow=glass_shadow(p, 0.5))
    row = ([ft.Icon(icon, color=fg, size=20)] if icon else []) + \
        [T(label, size=16, weight=ft.FontWeight.W_600, color=fg)]
    # NB: never pass expand=False - Flet 1.1 wraps the control in Expanded, which breaks inside wrap Rows.
    kw = {"expand": True} if expand else {}
    return ft.Container(ft.Row(row, spacing=8, tight=True, alignment=ft.MainAxisAlignment.CENTER),
                        alignment=ft.Alignment.CENTER, padding=ft.Padding.symmetric(horizontal=20, vertical=16),
                        border_radius=12, ink=True, on_click=on_click, **deco, **kw)


def option_button(label, on_click, p: Palette):
    """Answer choice in a guide: tinted, large touch target, wraps long labels."""
    return ft.Container(
        T(label, size=16, weight=ft.FontWeight.W_600, color=p.ink, align=ft.TextAlign.CENTER),
        alignment=ft.Alignment.CENTER, on_click=on_click, ink=True, border_radius=12,
        padding=ft.Padding.symmetric(horizontal=16, vertical=16), min_height=58,
        gradient=glass_fill(p, lo=ft.Colors.with_opacity(0.12 if not p.dark else 0.14, p.primary)),
        border=ft.Border.all(1.5, ft.Colors.with_opacity(0.45, p.primary)), shadow=glass_shadow(p, 0.5))
