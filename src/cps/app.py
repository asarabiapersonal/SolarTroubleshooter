"""Application shell: routing, theme, header, navigation."""
from __future__ import annotations

import asyncio
from urllib.parse import parse_qs, urlparse

import flet as ft

from . import screens, fault_view, flow_view, leds_view, article_view, strings_view, model3d_view
from .data import Pack, load_pack
from .store import Settings
from .theme import DARK, LIGHT, material_theme
from .widgets import T, glass_fill, glow, lit, lit_primary

TABS = [
    ("lookup", "Lookup", ft.Icons.SEARCH, ft.Icons.MANAGE_SEARCH),
    ("guides", "Guides", ft.Icons.ROUTE_OUTLINED, ft.Icons.ROUTE),
    ("leds", "LEDs", ft.Icons.LIGHTBULB_OUTLINE, ft.Icons.LIGHTBULB),
    ("models3d", "3D", ft.Icons.VIEW_IN_AR_OUTLINED, ft.Icons.VIEW_IN_AR),
    ("strings", "Strings", ft.Icons.SOLAR_POWER_OUTLINED, ft.Icons.SOLAR_POWER),
    ("ref", "Reference", ft.Icons.MENU_BOOK_OUTLINED, ft.Icons.MENU_BOOK),
    ("settings", "Settings", ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS),
]
WIDE = 900


class App:
    def __init__(self, page: ft.Page):
        self.page = page
        self.settings = Settings()
        self.pack = load_pack(self.use_f)
        self.tab = "lookup"
        self.query = ""
        self.type_filter = "all"
        self.flow_paths: dict[str, list[str]] = {}
        self.led_state = {"power": "on", "run": "on", "grid": "on", "fault": "off"}
        self.led_gen = 0
        self.ref_section = "specs"   # specs | commission | install | comms | info
        self._wide = None
        self.clipboard = ft.Clipboard()
        self.launcher = ft.UrlLauncher()
        self.home_view = ft.View(route="/", padding=0)

        page.title = "Inverter Troubleshooter"
        if not page.web and page.platform in (ft.PagePlatform.WINDOWS, ft.PagePlatform.LINUX, ft.PagePlatform.MACOS):
            page.window.width, page.window.height = 1280, 840
            page.window.min_width, page.window.min_height = 380, 560
        page.fonts = {"Mono": "fonts/DejaVuSansMono-Bold.ttf", "Sym": "fonts/DejaVuSans.ttf"}
        page.on_route_change = lambda e: self.render()
        page.on_view_pop = self.view_pop
        page.on_resize = self.on_resize
        page.on_platform_brightness_change = lambda e: self.apply_theme(rerender=True)
        page.on_keyboard_event = self.on_key
        self.apply_theme()
        self.render()

    # ------------------------------------------------------------- state helpers
    @property
    def use_f(self) -> bool:
        return self.settings["temp_unit"] != "C"

    def visible_tabs(self):
        """Strings stays hidden until it is switched on under Settings > Features in testing."""
        return [t for t in TABS if t[0] != "strings" or self.settings["strings_on"]]

    @property
    def p(self):
        return self._palette

    @property
    def mode(self):
        return self.settings["mode"]

    @property
    def model(self):
        """Active manufacturer filter: 'all' or 'brand:<id>'. Older per-model values map to their brand."""
        m = self.settings["model"]
        if m == "all" or m.startswith("brand:"):
            return m
        brand = self.pack.models.get(m, {}).get("brand")
        return f"brand:{brand}" if brand else "all"

    def match(self, models) -> bool:
        return self.pack.matches(models, self.model)

    @property
    def width(self):
        return self.page.width or 1100

    @property
    def wide(self):
        return self.width >= WIDE

    def side_pad(self, max_w, used=0):
        """Horizontal padding that centers content at max_w on large screens."""
        base = 24 if self.wide else 14
        return max(base, (self.width - used - max_w) / 2)

    def _bucket(self):
        return (self.wide, int(self.width // 48))

    def apply_theme(self, rerender=False):
        t = self.settings["theme"]
        dark = t == "dark" or (t == "system" and self.page.platform_brightness == ft.Brightness.DARK)
        self._palette = DARK if dark else LIGHT
        self.page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT
        self.page.theme = material_theme(LIGHT)
        self.page.dark_theme = material_theme(DARK)
        self.page.bgcolor = self._palette.bg
        if rerender:
            self.render()

    def go(self, route: str):
        self.page.run_task(self.page.push_route, route)

    def snack(self, msg: str):
        self.page.show_dialog(ft.SnackBar(T(msg, color="#FFFFFF"), bgcolor="#1F2A37"))

    async def copy(self, text: str, msg="Copied to clipboard"):
        await self.clipboard.set(text)
        self.snack(msg)

    async def open_url(self, url: str):
        await self.launcher.launch_url(url)

    # ------------------------------------------------------------- events
    def on_resize(self, e):
        if self._wide != self._bucket():
            self.render()

    async def view_pop(self, e):
        if len(self.page.views) > 1:
            self.page.views.pop()
            await self.page.push_route(self.page.views[-1].route)

    def on_key(self, e: ft.KeyboardEvent):
        if e.key == "Escape" and len(self.page.views) > 1:
            self.go(self.page.views[-2].route)

    def set_setting(self, key, value, rerender=True):
        self.settings.set(key, value)
        if key == "theme":
            self.apply_theme()
        if key == "temp_unit":
            self.pack = Pack(self.pack.raw, self.pack.source, self.use_f)   # re-render manual text in the new unit
        if key == "strings_on" and not value and self.tab == "strings":
            self.tab = "settings"
        if rerender:
            self.render()

    # ------------------------------------------------------------- routing
    def render(self):
        self._wide = self._bucket()
        self.led_gen += 1  # stop any LED animation loop from the previous render
        url = urlparse(self.page.route or "/")
        q = parse_qs(url.query)
        parts = [x for x in url.path.split("/") if x]

        # Query parameters (deep links / tests) apply once per route change - re-applying them on every
        # redraw would undo the user's later taps (tab, filter, Strings dropdowns...).
        if self.page.route != getattr(self, "_q_route", None):
            self._q_route = self.page.route
            if q.get("strings", [""])[0] in ("0", "1"):
                self.settings.data["strings_on"] = q["strings"][0] == "1"
            if q.get("units", [""])[0] in ("F", "C") and q["units"][0] != self.settings["temp_unit"]:
                self.settings.data["temp_unit"] = q["units"][0]
                self.pack = Pack(self.pack.raw, self.pack.source, self.use_f)
            if "tab" in q:
                t = {"specs": "ref"}.get(q["tab"][0], q["tab"][0])
                if t in [x[0] for x in self.visible_tabs()]:
                    self.tab = t
            if "sec" in q and q["sec"][0] in ("specs", "commission", "install", "comms", "info"):
                self.ref_section = q["sec"][0]
            if "mode" in q:
                self.settings.data["mode"] = q["mode"][0]
            if "theme" in q:
                self.settings.data["theme"] = q["theme"][0]
                self.apply_theme()
            if "model" in q:
                self.settings.data["model"] = q["model"][0]
            if "q" in q:
                self.query = q["q"][0]
            if self.tab == "strings":
                strings_view.apply_query(self, q)
            if "leds" in q:  # e.g. leds=fault:fast,run:off  (testing / deep links)
                for kv in q["leds"][0].split(","):
                    k, _, v = kv.partition(":")
                    if k in self.led_state:
                        self.led_state[k] = v

        views = [self.build_home()]
        i = 0
        while i + 1 < len(parts):
            kind, ident = parts[i], parts[i + 1]
            route = "/" + "/".join(parts[: i + 2])
            if kind == "fault" and ident in self.pack.faults:
                views.append(fault_view.build(self, ident, route))
            elif kind == "article" and ident in self.pack.articles:
                views.append(article_view.build(self, ident, route))
            elif kind == "m3d" and any(m["id"] == ident for m in model3d_view.models(self)):
                views.append(model3d_view.build(self, ident, route))
            elif kind == "flow" and ident in self.pack.flows:
                if "p" in q and i + 2 >= len(parts):
                    self.flow_paths[ident] = [x for x in q["p"][0].split(".") if x]
                views.append(flow_view.build(self, ident, route))
            i += 2
        for v in views:
            v.decoration = self.backdrop()
            v.bgcolor = ft.Colors.TRANSPARENT
        self.page.views.clear()
        self.page.views.extend(views)
        self.page.update()
        if self.tab == "leds" and len(views) == 1:
            self.page.run_task(leds_view.animate, self, self.led_gen)

    # ------------------------------------------------------------- home shell
    def backdrop(self):
        """Pre-rendered ambient light (see tools/make_backgrounds.py) behind the glass panels."""
        p = self.p
        return ft.BoxDecoration(bgcolor=p.bg, image=ft.DecorationImage(src=p.bg_image, fit=ft.BoxFit.COVER))

    def build_home(self):
        p = self.p
        tabs = self.visible_tabs()
        if self.tab not in [t[0] for t in tabs]:
            self.tab = "lookup"   # e.g. Strings switched off
        idx = [t[0] for t in tabs].index(self.tab)

        def change(e):
            self.tab = tabs[e.control.selected_index][0]
            self.render()

        body = {
            "lookup": screens.lookup,
            "guides": screens.guides,
            "leds": leds_view.build,
            "models3d": model3d_view.tab,
            "ref": screens.reference,
            "strings": strings_view.build,
            "settings": screens.settings_tab,
        }[self.tab](self)

        content = ft.Column([self.header(), ft.Container(body, expand=True)], spacing=0, expand=True)

        v = self.home_view
        if self.wide:
            rail = ft.NavigationRail(
                selected_index=idx, on_change=change, bgcolor=p.chrome_lo,
                label_type=ft.NavigationRailLabelType.ALL, min_width=88,
                indicator_color=ft.Colors.with_opacity(0.16, p.primary),
                leading=ft.Container(self.logo(40), padding=ft.Padding.only(top=18, bottom=14)),
                group_alignment=-0.85,
                destinations=[ft.NavigationRailDestination(icon=a, selected_icon=b, label=l)
                              for _, l, a, b in tabs])
            v.navigation_bar = None
            v.controls = [ft.Row([rail, ft.VerticalDivider(width=1, color=p.glass_edge if p.dark else p.line),
                                  content], spacing=0, expand=True)]
        else:
            v.navigation_bar = ft.NavigationBar(
                selected_index=idx, on_change=change, bgcolor=p.chrome_hi, shadow_color="#00000000",
                indicator_color=ft.Colors.with_opacity(0.16, p.primary),
                destinations=[ft.NavigationBarDestination(icon=a, selected_icon=b, label=l)
                              for _, l, a, b in tabs])
            v.controls = [ft.SafeArea(content, expand=True)]
        return v

    def logo(self, size=40):
        return ft.Container(
            ft.Icon(ft.Icons.SOLAR_POWER, color="#FFFFFF", size=size * 0.55),
            width=size, height=size, border_radius=size * 0.28, alignment=ft.Alignment.CENTER,
            gradient=ft.LinearGradient(begin=ft.Alignment.TOP_LEFT, end=ft.Alignment.BOTTOM_RIGHT,
                                       colors=["#F8BF55", "#E0700F"]),
            border=ft.Border.all(1, ft.Colors.with_opacity(0.4, "#FFFFFF")),
            shadow=glow("#E0700F", 0.45, blur=16, y=4))

    def mode_toggle(self):
        p = self.p

        def ch(e):
            self.set_setting("mode", list(e.control.selected)[0])

        return ft.SegmentedButton(
            selected=[self.mode], on_change=ch, show_selected_icon=False,
            segments=[ft.Segment(value="quick", label="Quick", icon=ft.Icons.BOLT),
                      ft.Segment(value="detailed", label="Detailed", icon=ft.Icons.MENU_BOOK)],
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.SELECTED: p.primary, ft.ControlState.DEFAULT: p.chip},
                color={ft.ControlState.SELECTED: p.on_primary, ft.ControlState.DEFAULT: p.ink},
                side=ft.BorderSide(1, p.glass_edge if p.dark else p.line)))

    def model_chips(self):
        """Manufacturer filter: All · inverter makers · | RSD · rapid-shutdown makers."""
        from .screens import BRANDS, INVERTER_BRANDS, MON_BRANDS, RSD_BRANDS  # local import avoids a cycle
        p = self.p
        short = {b: s for b, s, _ in BRANDS}

        def chip(value, label):
            sel = self.model == value
            look = lit_primary(p) if sel else dict(bgcolor=p.chip, border=ft.Border.all(1, p.glass_edge if p.dark else p.line))
            return ft.Container(
                T(label, size=13, weight=ft.FontWeight.W_600, color=p.on_primary if sel else p.ink),
                border_radius=20, **look, padding=ft.Padding.symmetric(horizontal=14, vertical=8), ink=True,
                on_click=lambda e, m=value: self.set_setting("model", m))

        def divider(label=None):
            bar = ft.Container(width=1, height=26, bgcolor=p.line, margin=ft.Margin.symmetric(horizontal=4))
            return ft.Row([bar] + ([T(label, size=11, weight=ft.FontWeight.W_700, color=p.muted)] if label else []),
                          spacing=6, tight=True)

        present = {m.get("brand") for m in self.pack.model_list}
        items = [chip("all", "All"), divider()]
        items += [chip(f"brand:{b}", short[b]) for b in INVERTER_BRANDS if b in present]
        rsd = [b for b in RSD_BRANDS if b in present]
        if rsd:
            items.append(divider("RSD"))
            items += [chip(f"brand:{b}", short[b]) for b in rsd]
        mon = [b for b in MON_BRANDS if b in present]
        if mon:
            items.append(divider("Monitoring"))
            items += [chip(f"brand:{b}", short[b]) for b in mon]
        return ft.Row(items, spacing=8, scroll=ft.ScrollMode.AUTO, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def header(self):
        p = self.p
        pad = self.side_pad(1280, used=89 if self.wide else 0)
        title = ft.Column([
            T("Inverter Troubleshooter", size=20 if self.wide else 17,
              weight=ft.FontWeight.W_700, color=p.ink, max_lines=1),
            T(f"Commercial inverters & rapid shutdown · offline field guide · data v{self.pack.version}", size=12,
              color=p.muted, max_lines=1),
        ], spacing=1, expand=True)
        left = [title] if self.wide else [self.logo(34), title]
        top = ft.Row(left + ([self.mode_toggle()] if self.width >= 560 else []),
                     spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        rows = [top]
        if self.width < 560:
            rows.append(ft.Row([self.mode_toggle()]))
        if self.tab in ("lookup", "guides", "ref", "leds"):
            rows.append(self.model_chips())
        return ft.Container(
            ft.Column(rows, spacing=12),
            padding=ft.Padding.only(left=pad, right=pad, top=16 if self.wide else 10, bottom=12),
            gradient=lit(ft.Alignment.TOP_CENTER, ft.Alignment.BOTTOM_CENTER, p.chrome_hi, p.chrome_lo),
            border=ft.Border.only(bottom=ft.BorderSide(1, p.glass_edge if p.dark else p.line)),
            shadow=[ft.BoxShadow(blur_radius=18, offset=ft.Offset(0, 4),
                                 color=ft.Colors.with_opacity(0.25 if p.dark else 0.05, "#000000"))])
