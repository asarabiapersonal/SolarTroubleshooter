"""Interactive LED decoder (inverter panel + FlexOM gateway) with true-to-manual flash timing."""
from __future__ import annotations

import asyncio
import time

import flet as ft

from .theme import MONO
from .widgets import T, bullets, callout, card, cite, section_title

# on/off milliseconds from SCA Table 4-1 / SC Table 5-1
PATTERNS = {"on": None, "off": None, "flash": (500, 1600), "slow": (500, 2000), "fast": (500, 500),
            "blink": (500, 500), "flicker": (120, 120)}  # blink/flicker: illustrative (SolarEdge publishes no rates)
STATE_LABEL = {"on": "On", "off": "Off", "flash": "Flash", "slow": "Slow flash", "fast": "Fast flash",
               "blink": "Blinking", "flicker": "Flicker", "green": "Green", "red": "Red"}


def _led_look(led, state):
    """(colour, pattern) - a bi-colour LED lists its colour states in `colors`; those show solid in that colour."""
    cm = led.get("colors") or {}
    return (cm[state], "on") if state in cm else (led["color"], state)
SE_COLS = ["green", "blue", "red"]
SE_LINKS = {"Isolation or RCD problem": "/flow/se-iso", "Grid error": "/flow/se-grid",
            "Pairing failed": "/flow/se-opt", "Pairing in progress": None,
            "Error - press P for 2 s to read the type": None}


def _se_match(row, st):
    return all(r == "*" or r == st[c] for r, c in zip(row[1:], SE_COLS))


def _se_decode(tables, st, mode):
    """Return (kind, headline, detail, route|None) for the SolarEdge LED combination."""
    if mode == "p2s":
        for row in tables["error_type"]:
            if _se_match(row, st):
                return ("danger" if row[0] == "Arc detected" else "caution", f"Error type: {row[0]}",
                        "Read the exact code in SetApp (Status) and look it up.", SE_LINKS.get(row[0], "/?tab=lookup&q=solaredge"))
        for row in tables["production"]:
            if _se_match(row, st):
                return ("ok", f"Production: {row[0]}", "No error - LEDs show output for 5 s after pressing P.", None)
        return ("caution", "Combination not in the published tables",
                "Re-check the LEDs during the 5 s after releasing P.", None)
    n = tables["normal"]
    for row in n[3:5]:  # pairing (all blink), configuration (all on) first
        if _se_match(row, st):
            return ("info", row[0], "Wait for it to finish." if "Pairing" in row[0] else "Inverter is rebooting or applying settings.", None)
    if st["red"] != "off":
        return ("danger", "Error present", "Move the switch to P for 2 s and release, then read the error-type pattern "
                "(set the mode above to 'After P for 2 s').", None)
    for row in n[:3]:
        if _se_match(row, st):
            detail = {"Producing": "Normal operation.",
                      "AC connected, not producing": "Also shown when optimizers aren't paired or the switch is OFF (safe DC). "
                                                     "Check the switch position and pairing.",
                      "Night mode / wake-up": "Normal at dawn/dusk; during wake-up after a restart."}[row[0]]
            return ("ok" if row[0] == "Producing" else "info", row[0], detail,
                    "/flow/se-opt" if row[0].startswith("AC connected") else None)
    return ("caution", "No green indication",
            "Check AC power to the inverter and the P/1/0 switch position (exact 'no AC' pattern isn't in the sources used).",
            "/flow/se-comm" if st["blue"] == "off" else None)
LED_HEX = {"green": "#2BD46B", "red": "#FF3B3B", "blue": "#3BA3FF", "yellow": "#FFC233"}

GATEWAY = [
    {"id": "app", "label": "App Connect", "color": "blue",
     "states": {"off": "BLE hardware error", "blink": "No active connection", "on": "Phone connected"}},
    {"id": "rs485", "label": "RS485 Device", "color": "green",
     "states": {"off": "Found nothing", "on": "Some devices found"}},
    {"id": "ip", "label": "IP Acknowledge", "color": "green",
     "states": {"off": "Unable to connect to LAN router or 4G base station",
                "blink": "Connected to router / base station, not yet to the target server",
                "on": "Connected to the target server"}},
]


def _lit(state, t_ms):
    if state == "on":
        return True
    if state == "off":
        return False
    on, off = PATTERNS[state]
    return (t_ms % (on + off)) < on


def _diagnose(s):
    """Return (kind, headline, detail, link_route|None) for the inverter LED combination."""
    if s["power"] == "off":
        return ("caution", "No control power",
                "Display and LEDs are dark: PV is below the start-up threshold (normal at night) or not reaching the "
                "inverter. Check PV voltage and polarity.", "/flow/no-power")
    if s["fault"] == "on":
        return ("danger", "Fault (internal)",
                "Read the code: Main menu → History Record → Current Error, then look it up.", "/?tab=lookup&q=fault")
    if s["fault"] == "fast":
        return ("danger", "Protective action",
                "The inverter has tripped on a protection. Read the code on the LCD and look it up.", "/?tab=lookup")
    if s["grid"] == "flash":
        return ("caution", "Grid fault",
                "Grid voltage or frequency is outside the window. Check the utility side and AC terminations.",
                "/flow/grid")
    if s["fault"] == "slow":
        return ("caution", "Alarm active",
                "Inverter may still run. Read the alarm code (fans, sensors, SPD, comms) and look it up.", "/?tab=lookup")
    if s["run"] == "flash":
        return ("info", "Running - derated",
                "Feeding the grid at reduced power. Derate causes: low grid voltage, MPPT voltage out of range, "
                "or excessive temperature.", None)
    if s["run"] == "off":
        return ("info", "Not grid-tied",
                "Powered but not generating: standby (PV below start-up conditions), counting down the "
                "reconnect delay (default 300 s), or switched OFF from the keypad.", None)
    if s["grid"] == "off":
        return ("caution", "Unusual combination",
                "GRID off while RUN is on is not a listed state - re-check the LEDs.", None)
    return ("ok", "Normal operation", "Grid-tied and generating, grid normal, no faults.", None)


def build(app):
    p = app.p
    pad = app.side_pad(1100, used=89 if app.wide else 0)
    leds = app.pack.leds
    s = app.led_state
    gw = app.__dict__.setdefault("gw_state", {"app": "on", "rs485": "on", "ip": "on"})
    app._led_dots = []  # (container, color_hex, state_getter)

    def dot(color, getter, size=18):
        c = ft.Container(width=size, height=size, border_radius=size / 2)
        app._led_dots.append((c, LED_HEX[color], getter))
        _paint(c, LED_HEX[color], _lit(getter(), int(time.time() * 1000)))
        return c

    def set_led(store, key, val):
        store[key] = val
        app.render()

    # ------------------------------------------------ inverter panel
    kind, head, detail, link = _diagnose(s)
    lcd = ft.Container(
        ft.Column([T(head.upper(), size=17, color="#BFF5FF", mono=True),
                   T("Chint Power System", size=11, color="#6FA7B5", mono=True)], spacing=4,
                  alignment=ft.MainAxisAlignment.CENTER),
        bgcolor="#0B2A33", border_radius=8, padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        border=ft.Border.all(2, "#06171C"), expand=True, height=96)
    led_col = ft.Column([
        ft.Row([dot(l["color"], (lambda k=l["id"]: s[k])), T(l["label"], size=12, color="#C9D3DE",
                                                               weight=ft.FontWeight.W_700)], spacing=10)
        for l in leds["leds"]], spacing=10)
    keys = ft.Row([ft.Container(T(k, size=11, color="#9AA8B6", weight=ft.FontWeight.W_700),
                                width=46, height=30, border_radius=6, bgcolor="#2A3644",
                                alignment=ft.Alignment.CENTER) for k in ("ESC", "▲", "▼", "ENT")],
                  spacing=8, alignment=ft.MainAxisAlignment.CENTER)
    faceplate = ft.Container(
        ft.Column([ft.Row([led_col, lcd], spacing=20, vertical_alignment=ft.CrossAxisAlignment.CENTER), keys],
                  spacing=14),
        padding=20, border_radius=18,
        gradient=ft.LinearGradient(begin=ft.Alignment.TOP_CENTER, end=ft.Alignment.BOTTOM_CENTER,
                                   colors=["#26313D", "#161D26"]),
        border=ft.Border.all(1, "#3A4756"))

    selectors = []
    for l in leds["leds"]:
        opts = list(l["states"].keys())
        order = [o for o in ("off", "on", "flash", "slow", "fast") if o in opts]
        selectors.append(ft.Container(ft.Column([
            ft.Row([T(l["label"], size=14, weight=ft.FontWeight.W_700, color=p.ink)], spacing=8),
            ft.SegmentedButton(
                selected=[s[l["id"]]], show_selected_icon=False,
                on_change=lambda e, k=l["id"]: set_led(s, k, list(e.control.selected)[0]),
                segments=[ft.Segment(value=o, label=STATE_LABEL[o]) for o in order]),
            T(l["states"][s[l["id"]]], size=13, color=p.muted),
        ], spacing=8), col={"xs": 12, "md": 6}, padding=ft.Padding.only(bottom=4)))

    verdict_body = [T(detail, size=14, color=p.ink)]
    if link:
        verdict_body.append(ft.TextButton("Open guide" if link.startswith("/flow") else "Go to lookup",
                                          icon=ft.Icons.ARROW_FORWARD,
                                          on_click=lambda e: _go(app, link)))
    verdict = callout({"ok": "ok", "info": "info", "caution": "caution", "danger": "danger"}[kind],
                      head, verdict_body, p)

    notes = []
    if app.model == "sca2328":
        notes.append(callout("caution", "Datasheet-only model",
                             "LED meanings below come from the SCA36-60 and SC14/20 manuals. Confirm against "
                             "the SCA23/28 manual before relying on them.", p))

    inverter_block = card(ft.Column(notes + [
        section_title("Inverter LED panel", p, ft.Icons.LIGHTBULB),
        T("Set each LED to match what you see. Flash timing below matches the manual exactly.", size=13,
          color=p.muted),
        ft.ResponsiveRow([
            ft.Container(faceplate, col={"xs": 12, "lg": 6}),
            ft.Container(verdict, col={"xs": 12, "lg": 6}),
        ], spacing=16, run_spacing=16, vertical_alignment=ft.CrossAxisAlignment.START),
        ft.ResponsiveRow(selectors, spacing=16, run_spacing=14),
        T(leds["derate_note"], size=12, color=p.muted, italic=True),
        cite(f"{app.pack.cite(leds['src']['sca'])}   |   {app.pack.cite(leds['src']['sc'])}", p),
    ], spacing=16), p, padding=20)

    cps_blocks, se_blocks = [], []
    if app.match(["sca", "sc", "sca2328"]):
        cps_blocks.append(inverter_block)

    # ------------------------------------------------ SolarEdge SetApp inverter
    if app.match(["se1", "se3", "sesyn"]) and "se" in leds:
        se_blocks.append(_se_block(app, leds["se"], dot))

    # ------------------------------------------------ FlexOM gateway
    if app.match(["flexom"]):
        g_rows = []
        for g in GATEWAY:
            order = [o for o in ("off", "blink", "on") if o in g["states"]]
            g_rows.append(ft.Container(ft.Column([
                ft.Row([dot(g["color"], (lambda k=g["id"]: gw[k]), size=16),
                        T(g["label"], size=14, weight=ft.FontWeight.W_700, color=p.ink)], spacing=10),
                ft.SegmentedButton(
                    selected=[gw[g["id"]]], show_selected_icon=False,
                    on_change=lambda e, k=g["id"]: set_led(gw, k, list(e.control.selected)[0]),
                    segments=[ft.Segment(value=o, label=STATE_LABEL[o]) for o in order]),
                T(g["states"][gw[g["id"]]], size=13, color=p.muted),
            ], spacing=8), col={"xs": 12, "md": 4}))
        cps_blocks.append(card(ft.Column([
            section_title("FlexOM gateway LEDs", p, ft.Icons.ROUTER),
            ft.ResponsiveRow(g_rows, spacing=16, run_spacing=14),
            ft.TextButton("Monitoring / RS485 guide", icon=ft.Icons.ARROW_FORWARD,
                          on_click=lambda e: _go(app, "/flow/rs485")),
            cite(app.pack.cite({"doc": "flexom", "sec": "5 LED Indicators", "table": "§5 LED Indicators",
                                "page": 39}), p),
        ], spacing=14), p, padding=20))

    # ------------------------------------------------ rule-based panels (Solectria, Tigo, APsmart)
    by_brand = {"cps": cps_blocks, "se": se_blocks}
    for pn in app.pack.leds.get("panels", []):
        if app.match(pn["models"]):
            by_brand.setdefault(pn["brand"], []).append(_panel_block(app, pn, dot))

    # ------------------------------------------------ brand sections
    from .screens import BRANDS, brand_header, brand_jump  # local import avoids a cycle
    groups = [(b, by_brand[b]) for b, _, _ in BRANDS if by_brand.get(b)]
    lv_holder = {}
    top = []
    jump = brand_jump(app, groups, lv_holder, "panels")
    if jump:
        top.append(jump)
    sections = []
    for i, (b, bl) in enumerate(groups):
        sections.append(brand_header(app, b, first=i == 0))
        sections += bl
    lv = ft.ListView(top + [ft.Column(sections, spacing=16)], spacing=16, expand=True,
                     padding=ft.Padding.only(left=pad, right=pad, top=16, bottom=28))
    lv_holder["lv"] = lv
    return lv


def _decode_panel(pn, st):
    """First rule whose conditions all hold (every panel ends with a catch-all rule)."""
    for r in pn["rules"]:
        if all(st[k] in v for k, v in r["when"].items()):
            return r
    return pn["rules"][-1]


def _panel_block(app, pn, dot):
    """Generic LED decoder driven by the data pack: LEDs + states + ordered rules."""
    p = app.p
    st = app.__dict__.setdefault("panel_state", {}).setdefault(pn["id"], dict(pn["default"]))

    def set_state(k, v):
        st[k] = v
        app.render()

    r = _decode_panel(pn, st)
    leds_row = ft.Row([ft.Column([dot(_led_look(l, st[l["id"]])[0], (lambda l=l: _led_look(l, st[l["id"]])[1]), size=22),
                                  T(l["label"], size=11, color="#5A6A7E", weight=ft.FontWeight.W_700,
                                    align=ft.TextAlign.CENTER)],
                                 spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER) for l in pn["leds"]],
                      spacing=22 if len(pn["leds"]) > 3 else 30, alignment=ft.MainAxisAlignment.CENTER, wrap=True,
                      run_spacing=10)
    faceplate = ft.Container(ft.Column([
        T(pn["face"], size=12, color="#5A6A7E", weight=ft.FontWeight.W_700, align=ft.TextAlign.CENTER), leds_row],
        spacing=16, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        padding=20, border_radius=18, border=ft.Border.all(1, "#C9D2DC"),
        gradient=ft.LinearGradient(begin=ft.Alignment.TOP_CENTER, end=ft.Alignment.BOTTOM_CENTER,
                                   colors=["#F7F9FB", "#E6EBF0"]))

    selectors = []
    for l in pn["leds"]:
        selectors.append(ft.Container(ft.Column([
            T(l["label"], size=14, weight=ft.FontWeight.W_700, color=p.ink),
            ft.SegmentedButton(selected=[st[l["id"]]], show_selected_icon=False,
                               on_change=lambda e, k=l["id"]: set_state(k, list(e.control.selected)[0]),
                               segments=[ft.Segment(value=o, label=STATE_LABEL[o]) for o in l["states"]]),
            T(l["states"][st[l["id"]]], size=13, color=p.muted),
        ], spacing=8), col={"xs": 12, "md": 6, "lg": 6 if len(l["states"]) >= 4 else 4}))

    body = [T(r["detail"], size=14, color=p.ink)]
    if r.get("link"):
        link = r["link"]
        body.append(ft.TextButton("Open guide" if link.startswith("/flow") else "Go to lookup",
                                  icon=ft.Icons.ARROW_FORWARD, on_click=lambda e: _go(app, link)))
    verdict = callout(r["kind"], r["head"], body, p)

    return card(ft.Column([
        section_title(pn["title"], p, ft.Icons.LIGHTBULB),
        T("Set each LED to match what you see.", size=13, color=p.muted),
        ft.ResponsiveRow([ft.Container(faceplate, col={"xs": 12, "lg": 6}),
                          ft.Container(verdict, col={"xs": 12, "lg": 6})],
                         spacing=16, run_spacing=16, vertical_alignment=ft.CrossAxisAlignment.START),
        ft.ResponsiveRow(selectors, spacing=16, run_spacing=14),
        *[T(n, size=12, color=p.muted, italic=True) for n in pn.get("notes", [])],
        cite(app.pack.cite(pn["src"]), p),
    ], spacing=16), p, padding=20)


def _se_block(app, tables, dot):
    p = app.p
    st = app.__dict__.setdefault("se_led", {"green": "on", "blue": "on", "red": "off"})
    mode = app.__dict__.setdefault("se_mode", "normal")
    names = {"green": ("Green", "Power / production"), "blue": ("Blue", "Communication"), "red": ("Red", "Error")}

    def set_state(k, v):
        st[k] = v
        app.render()

    def set_mode(e):
        app.se_mode = list(e.control.selected)[0]
        app.render()

    kind, head, detail, link = _se_decode(tables, st, mode)
    # faceplate: LEDs + P/1/0 switch
    leds_row = ft.Row([ft.Column([dot(c, (lambda k=c: st[k]), size=22),
                                  T(names[c][0], size=11, color="#5A6A7E", weight=ft.FontWeight.W_700)],
                                 spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER) for c in SE_COLS],
                      spacing=26, alignment=ft.MainAxisAlignment.CENTER)
    pos = "P" if mode == "p2s" else "1"
    switch = ft.Row([ft.Container(T(x, size=13, weight=ft.FontWeight.W_700, color="#FFFFFF" if x == pos else "#5A6A7E"),
                                  width=34, height=30, border_radius=8, alignment=ft.Alignment.CENTER,
                                  bgcolor="#C2410C" if x == pos else "#DDE3EA") for x in ("P", "1", "0")],
                    spacing=6, alignment=ft.MainAxisAlignment.CENTER)
    faceplate = ft.Container(ft.Column([
        T("SolarEdge (SetApp)", size=12, color="#5A6A7E", weight=ft.FontWeight.W_700, align=ft.TextAlign.CENTER),
        leds_row, switch], spacing=16, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        padding=20, border_radius=18, border=ft.Border.all(1, "#C9D2DC"),
        gradient=ft.LinearGradient(begin=ft.Alignment.TOP_CENTER, end=ft.Alignment.BOTTOM_CENTER,
                                   colors=["#F7F9FB", "#E6EBF0"]))

    selectors = []
    for c in SE_COLS:
        selectors.append(ft.Container(ft.Column([
            T(f"{names[c][0]} - {names[c][1]}", size=14, weight=ft.FontWeight.W_700, color=p.ink),
            ft.SegmentedButton(selected=[st[c]], show_selected_icon=False,
                               on_change=lambda e, k=c: set_state(k, list(e.control.selected)[0]),
                               segments=[ft.Segment(value=o, label=STATE_LABEL[o]) for o in ("off", "on", "blink", "flicker")]),
        ], spacing=8), col={"xs": 12, "lg": 4}))

    body = [T(detail, size=14, color=p.ink)]
    if mode == "normal" and st["red"] == "off":
        body.append(T("Blue: " + ("communicating with the monitoring platform (S_OK)." if st["blue"] == "on"
                                  else "not communicating - check Monitoring Communication."), size=13, color=p.muted))
    if link:
        body.append(ft.TextButton("Open guide" if link.startswith("/flow") else "Go to lookup",
                                  icon=ft.Icons.ARROW_FORWARD, on_click=lambda e: _go(app, link)))
    verdict = callout({"ok": "ok", "info": "info", "caution": "caution", "danger": "danger"}[kind], head, body, p)

    mode_sel = ft.SegmentedButton(
        selected=[mode], show_selected_icon=False, on_change=set_mode,
        segments=[ft.Segment(value="normal", label="Switch ON (normal)"),
                  ft.Segment(value="p2s", label="After P for 2 s")])

    return card(ft.Column([
        section_title("SolarEdge inverter LEDs", p, ft.Icons.LIGHTBULB),
        T("Pick what the LEDs are doing. After an error, move the switch to P for 2 s and release - the LEDs then show "
          "the error type (or the production level) for 5 s.", size=13, color=p.muted),
        ft.Row([mode_sel], scroll=ft.ScrollMode.AUTO),
        ft.ResponsiveRow([ft.Container(faceplate, col={"xs": 12, "lg": 5}),
                          ft.Container(verdict, col={"xs": 12, "lg": 7})],
                         spacing=16, run_spacing=16, vertical_alignment=ft.CrossAxisAlignment.START),
        ft.ResponsiveRow(selectors, spacing=16, run_spacing=14),
        bullets(tables["notes"], p, size=13),
        T("Blink / flicker speeds in this animation are illustrative - SolarEdge doesn't publish rates.",
          size=12, color=p.muted, italic=True),
        cite(f"{app.pack.cite(tables['src'])}   |   {app.pack.cite({'doc': 'se_syn', 'sec': 'LED indications', 'page': None})}", p),
    ], spacing=16), p, padding=20)


def _go(app, route):
    if route.startswith("/?"):
        q = dict(x.split("=") for x in route[2:].split("&"))
        app.tab = q.get("tab", app.tab)
        app.query = q.get("q", "")
        app.type_filter = "all"
        app.render()
    else:
        app.flow_paths.pop(route.split("/")[-1], None)
        app.go(route)


def _paint(c, hexcol, lit):
    c.bgcolor = hexcol if lit else "#3A4652"
    c.border = ft.Border.all(1, ft.Colors.with_opacity(0.35, "#000000"))
    c.shadow = ft.BoxShadow(blur_radius=14, spread_radius=1, color=ft.Colors.with_opacity(0.67, hexcol)) if lit else None
    c.data = lit


async def animate(app, gen):
    """Repaint flashing LEDs every 100 ms while the LED tab is showing."""
    while app.led_gen == gen:
        now = int(time.time() * 1000)
        changed = []
        for c, hexcol, getter in getattr(app, "_led_dots", []):
            lit = _lit(getter(), now)
            if c.data != lit:
                _paint(c, hexcol, lit)
                changed.append(c)
        for c in changed:
            try:
                c.update()
            except Exception:
                return
        await asyncio.sleep(0.1)
