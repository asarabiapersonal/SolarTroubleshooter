"""Colors, type styles and Material theme for light and dark modes."""
from __future__ import annotations

from dataclasses import dataclass

import flet as ft

MONO = "Mono"  # registered in main.py (DejaVu Sans Mono Bold)


@dataclass
class Palette:
    dark: bool
    bg: str
    surface: str
    surface2: str
    ink: str
    muted: str
    line: str
    primary: str
    on_primary: str
    accent: str
    info_bg: str
    info_ink: str
    # ---- glass look: translucent panels lit from the top-left over a soft ambient-light background
    bg_image: str = ""        # pre-rendered ambient light (tools/make_backgrounds.py)
    glass_hi: str = ""        # panel fill at the lit (top-left) corner
    glass_lo: str = ""        # panel fill at the far (bottom-right) corner
    glass_edge: str = ""      # 1 px rim light around panels
    chrome_hi: str = ""       # header / navigation glass (a little more opaque than panels)
    chrome_lo: str = ""
    chip: str = ""            # resting fill for chips, fields and secondary buttons
    shadow: str = ""          # soft drop shadow under panels
    primary_hi: str = ""      # lighter primary for gradients on primary buttons


def _w(a):  # white at opacity a
    return ft.Colors.with_opacity(a, "#FFFFFF")


LIGHT = Palette(False, bg="#EEF2F7", surface="#FFFFFF", surface2="#EEF2F7", ink="#0F1B2D",
                muted="#53637A", line="#D3DCE7", primary="#0B4F7C", on_primary="#FFFFFF",
                accent="#E89A0C", info_bg="#E8F1FA", info_ink="#164E7A",
                bg_image="bg_light.jpg", glass_hi=_w(0.92), glass_lo=_w(0.72), glass_edge=_w(0.95),
                chrome_hi=_w(0.82), chrome_lo=_w(0.62), chip=_w(0.62),
                shadow=ft.Colors.with_opacity(0.10, "#1E3A5F"), primary_hi="#1D78B5")
DARK = Palette(True, bg="#09101A", surface="#142031", surface2="#1B2A3D", ink="#E6EDF5",
               muted="#9AABBF", line="#2A3B51", primary="#5DB3EE", on_primary="#06243A",
               accent="#F4B13E", info_bg="#14324D", info_ink="#B9DBF6",
               bg_image="bg_dark.jpg", glass_hi=_w(0.10), glass_lo=_w(0.04), glass_edge=_w(0.12),
               chrome_hi=_w(0.08), chrome_lo=_w(0.035), chip=_w(0.06),
               shadow=ft.Colors.with_opacity(0.45, "#000000"), primary_hi="#8DCCF6")

# fault-type colors: (strong color, light-mode tint, dark-mode tint)
TYPE_COLORS = {
    "warning":    ("#C27803", "#FDF2D6", "#3A2C0C"),
    "alarm":      ("#D9590B", "#FDE6D6", "#3D220F"),
    "protection": ("#D02B2B", "#FCE1E1", "#3E1719"),
    "fault":      ("#A3155E", "#F9DDEB", "#3A1028"),
    "led":        ("#0E8A7E", "#D7F2EE", "#0F322F"),
    "gateway":    ("#4F46E5", "#E3E2FB", "#211F49"),
}
TYPE_COLORS_DARK_STRONG = {"warning": "#F0B33B", "alarm": "#F58A4A", "protection": "#F26B6B",
                           "fault": "#E65A9E", "led": "#3CC7B8", "gateway": "#8B85F5"}

RESULT_STYLE = {  # end-node outcomes: icon, color, label
    "ok":      (ft.Icons.CHECK_CIRCLE, "#15803D", "Resolved"),
    "fix":     (ft.Icons.BUILD_CIRCLE, "#C27803", "Corrective action"),
    "replace": (ft.Icons.SWAP_HORIZ, "#D02B2B", "Replace part"),
    "service": (ft.Icons.SUPPORT_AGENT, "#4F46E5", "Contact manufacturer support"),
    "danger":  (ft.Icons.DANGEROUS, "#B91C1C", "STOP - danger"),
    "wait":    (ft.Icons.SCHEDULE, "#0B6FA8", "Wait / monitor"),
}
RESULT_DARK = {"ok": "#4ADE80", "fix": "#F0B33B", "replace": "#F26B6B", "service": "#8B85F5",
               "danger": "#F87171", "wait": "#5DB3EE"}

FLOW_ICONS = {
    "shield": ft.Icons.HEALTH_AND_SAFETY, "ground": ft.Icons.CABLE, "grid": ft.Icons.ELECTRIC_BOLT,
    "fan": ft.Icons.WIND_POWER, "bolt": ft.Icons.FLASH_ON, "volt": ft.Icons.SPEED,
    "arc": ft.Icons.FLARE, "power": ft.Icons.POWER_SETTINGS_NEW, "restart": ft.Icons.RESTART_ALT,
    "temp": ft.Icons.THERMOSTAT, "network": ft.Icons.ROUTER, "route": ft.Icons.ROUTE,
}


def type_color(t: str, p: Palette) -> str:
    return TYPE_COLORS_DARK_STRONG[t] if p.dark else TYPE_COLORS[t][0]


def type_tint(t: str, p: Palette) -> str:
    return TYPE_COLORS[t][2] if p.dark else TYPE_COLORS[t][1]


def result_color(r: str, p: Palette) -> str:
    return RESULT_DARK[r] if p.dark else RESULT_STYLE[r][1]


def material_theme(p: Palette) -> ft.Theme:
    cs = ft.ColorScheme(
        primary=p.primary, on_primary=p.on_primary, secondary=p.accent,
        surface=p.surface, on_surface=p.ink, on_surface_variant=p.muted,
        outline=p.line, outline_variant=p.line, surface_container=p.surface2,
        surface_container_high=p.surface2, surface_container_highest=p.surface2,
        surface_container_low=p.surface, surface_container_lowest=p.surface,
    )
    return ft.Theme(color_scheme=cs, use_material3=True, scaffold_bgcolor=ft.Colors.TRANSPARENT,
                    divider_color=p.line)
