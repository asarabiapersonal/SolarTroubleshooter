# ================================================================ 3D MODELS - equipment from the Nov/Dec 2026 documents
# Exec'd from _models3d.py before its integrity check (shares B, C, LA, EX, G, OPT, rrect, screw, plug, fan, CHAN, S, ...).
# Same conventions: millimetres, X right, Y up, Z toward the viewer, origin = bottom centre of the body.
# `approx` marks anything scaled from a drawing or photo, or assumed. No product photos for the CPS SCH or the Solectria
# string inverters are in the documents, so their colours follow the CPS / Solectria family and are marked as assumed.
import copy
import re

MAT3D.update({
    "sol_body": ["#DCDEDF", 0.05, 0.42, 1], "sol_plate": ["#E6E8E9", 0.05, 0.38, 1], "sol_side": ["#80868B", 0.3, 0.5, 1],
    "sol_logo": ["#2F4A6B", 0.1, 0.45, 1], "handle_red": ["#C62828", 0.05, 0.4, 1], "louver": ["#B7BCC0", 0.45, 0.45, 1],
    "se_ink": ["#2A2B2D", 0.0, 0.5, 1], "se_red": ["#E3262E", 0.0, 0.45, 1], "se_teal": ["#2C8C99", 0.0, 0.45, 1],
})


# ---------------------------------------------------------------------------------------------- helpers
def _ax_off(at, axis, d):
    return tuple(at[i] + (d if "xyz"[i] == axis else 0) for i in range(3))


def rotary(pfx, name, grp, at, axis, sign, info, d=60, bar_len=None, mat="knob", **kw):
    """Rotary disconnect: round base and a grip bar standing vertically (sign = facing direction along `axis`)."""
    L = bar_len or d * 0.92
    prof = [(0, 0), (d / 2, 0), (d / 2, 6 * sign), (d / 2 - 4, 9 * sign), (0, 9 * sign)]
    size = {"z": (16, L, 16), "x": (16, L, 16), "y": (16, 16, L)}[axis]
    return [LA(pfx + "_base", name, grp, prof, at, axis, mat, info, approx=True, edges=False, **kw),
            B(pfx + "_bar", name, grp, size, _ax_off(at, axis, sign * 17), mat, info, approx=True, r=3, **kw)]


def led(id, name, grp, at, mat, info, d=8, **kw):
    return C(id, name, grp, d, 2, at, "z", mat, info, approx=True, edges=False, **kw)


def ko(id, name, grp, at, dia, axis, sign, info, **kw):
    return plug(id, at, dia, axis, name, grp, info, sign=sign, **kw)


def shell(pfx, name, grp, x0, x1, y0, y1, z0, z1, mat, info, t=3, walls="blrtb", **kw):
    """Open enclosure: back, sides, top and bottom walls (shown with the cover removed). walls: b(ack) l r t b(ottom)."""
    w, h, d = x1 - x0, y1 - y0, z1 - z0
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    out = [B(pfx + "_bk", name, grp, (w, h, t), (cx, cy, z0 + t / 2), mat, info, **kw)]
    if "l" in walls:
        out.append(B(pfx + "_l", name, grp, (t, h, d), (x0 + t / 2, cy, cz), mat, info, **kw))
    return out + [B(pfx + "_r", name, grp, (t, h, d), (x1 - t / 2, cy, cz), mat, info, **kw),
                  B(pfx + "_t", name, grp, (w, t, d), (cx, y1 - t / 2, cz), mat, info, **kw),
                  B(pfx + "_b", name, grp, (w, t, d), (cx, y0 + t / 2, cz), mat, info, **kw)]


KO2, KO3, KO34, KO114, KO1, KO112 = 63.5, 92.1, 28.2, 43.7, 35.0, 50.3   # knock-out hole diameters (2, 3, 3/4, 1-1/4, 1, 1-1/2 in trade)


# ================================================================================================ CPS SCH100/125KTL
# Fig 3-1 (p.18): 1002 W (main 612.5 + wire-box 385.5, centralized) × 616 H × 250 D; distributed wire-box 1152 W overall
# (Fig 2-4, p.13). Knock-outs Figs 3-24/3-25 (p.30); internals Figs 3-29/3-30 (p.33); appearance Figs 2-3/2-4 (pp.12-13).
H1, D1, MW1, WC1, WD1 = 616, 250, 612.5, 385.5, 535.5
X1 = -501.0                                  # left edge (origin = centre of the centralized layout)
MX1 = X1 + MW1 / 2                           # main enclosure centre x
WX0 = X1 + MW1 + 4                           # wire-box left edge
ZF1 = D1 / 2
CEN, DIS = {"hide": "dist"}, {"opt": "dist"}
MAIN1_INFO = "Main enclosure: power electronics and the four status LEDs. About 55 kg (121 lb) - two people or a lift."
WB1_INFO = "Wire-box: all field wiring lands here. Centralized ≈ 15 kg; distributed (20 fused string inputs) ≈ 25 kg."
WBC1_INFO = ("Wire-box cover: tabs on the left, two screws on the right (No. 3 Phillips). Open the DC switch first, pull the right side out "
             "≈ 1 in and slide right (p.28). Refit at 4 N·m (35.4 in-lb).")
P = [
    B("main", "Main enclosure", "Main enclosure", (MW1, H1, D1 - 4), (MX1, H1 / 2, -2), "cover", MAIN1_INFO, r=10),
    EX("main_cov", "Main enclosure", "Main enclosure", rrect(MW1 - 16, H1 - 16, 8, MX1, H1 / 2), 3, (0, 0, ZF1 - 1.5), "z", "plate", MAIN1_INFO, edges=False),
    B("logo_leaf", "CPS logo", "Main enclosure", (20, 34, 1), (X1 + 120, 505, ZF1 + 0.5), "accent", "CPS logo.", approx=True, edges=False),
    B("logo_txt", "CPS logo", "Main enclosure", (84, 24, 1), (X1 + 185, 503, ZF1 + 0.5), "logo", "CPS logo.", approx=True, edges=False),
    EX("led_win", "LED window", "Main enclosure", rrect(207, 80, 12, MX1, 360), 3, (0, 0, ZF1 + 1.5), "z", "bezel",
       "LED window: POWER, RUN, GRID, FAULT (Table 6-1, p.73). All four flashing = firmware upgrade.", approx=True, bevel=1),
]
for i, (lbl, col, desc) in enumerate([("POWER", "led_green", "on = PV energized, no AC · flashing = AC on, no PV"),
                                      ("RUN", "led_green", "on = grid-tied · flashing = derated"),
                                      ("GRID", "led_green", "on = grid normal · flashing = grid fault"),
                                      ("FAULT", "led_red", "on = fault · slow = alarm · fast = protective action")]):
    P.append(led(f"led{i}", f"{lbl} LED", "Main enclosure", (MX1 - 60 + i * 40, 360, ZF1 + 3.6), col, f"{lbl}: {desc} (Table 6-1, p.73)."))
for k, (x, y) in enumerate(((X1 + 16, 16), (X1 + MW1 - 16, 16), (X1 + 16, H1 - 16), (X1 + MW1 - 16, H1 - 16), (MX1, H1 - 16), (MX1, 16))):
    P.append(screw(f"ms{k}", (x, y, ZF1), "z", "Main enclosure", "Main enclosure", "Front cover screw - don't open the main enclosure in the field."))
P.append(B("fan_tray", "Cooling fans", "Main enclosure", (6, 540, 190), (X1 - 1, 308, -10), "guard",
           "Cooling fans on the left end (Fig 2-3 item 5). Keep 6 in between one unit's intake and the next one's exhaust.", approx=True, r=3))
for i, y in enumerate((132, 308, 484)):
    P += fan(f"fan{i}", (X1 - 3, y, -10), "x", -1, f"Cooling fan {i + 1}", "Main enclosure",
             "Cooling fan (left end). Fan count and size are assumed from Fig 2-3. ExtFanErr / IntFanErr → check for blockage, then power-cycle.", d=120)
for k, x in enumerate((X1 + 40, X1 + MW1 - 40)):
    P.append(B(f"foot{k}", "Bracket hook", "Main enclosure", (30, 10, 40), (x, -5, -D1 / 2 + 30), "bracket", "Hook that sits on the wall bracket.", approx=True))
# wire-box, centralized (default) and distributed (option)
for tag, ww, sfx in ((CEN, WC1, "c"), (DIS, WD1, "d")):
    cx = WX0 + ww / 2
    hide_open = {**tag, "hide": ["open"] + (["dist"] if tag is CEN else [])}
    P += [B(f"wb_{sfx}", "Wire-box", "Wire-box", (ww, H1, D1 - 4), (cx, H1 / 2, -2), "cover", WB1_INFO, r=10, **hide_open),
          EX(f"wbcov_{sfx}", "Wire-box cover", "Wire-box", rrect(ww - 16, H1 - 16, 8, cx, H1 / 2), 3, (0, 0, ZF1 - 1.5), "z", "plate", WBC1_INFO,
             edges=False, **hide_open),
          B(f"wblbl_{sfx}", "Wire-box label", "Wire-box", (117, 14, 0.8), (WX0 + ww - 92, 91, ZF1 + 0.5), "label", "Rating / warning label.", approx=True,
            edges=False, **hide_open)]
    for k, (x, y) in enumerate(((WX0 + ww - 16, 120), (WX0 + ww - 16, H1 - 120))):
        P.append(screw(f"wbs_{sfx}{k}", (x, y, ZF1), "z", "Wire-box cover", "Wire-box", WBC1_INFO, **hide_open))
    xr = WX0 + ww
    P += rotary(f"acsw_{sfx}", "AC switch", "Wire-box", (xr, 370 if tag is CEN else 515, 58), "x", 1,
                "AC switch (right side). Turn the AC feed breaker OFF first; don't switch under load.", **tag)
    P.append(B(f"wifi_{sfx}", "Wi-Fi module", "Wire-box", (28, 70, 44), (xr + 14, 242 if tag is CEN else 397, 8), "wifi",
               "Communication module (Wi-Fi). Its side label gives the CPLK-XXXXXXX network for CPS Connect Pro - password 'Password' (p.50).", approx=True, r=4, **tag))
    P.append(LA(f"pe_{sfx}", "External ground point", "Wire-box", [(0, 0), (7, 0), (7, 5), (4, 5), (4, 16), (0, 16)], (xr, 40, -60), "x", "brass",
                "External ground connection point (Fig 3-24/3-25 item 3). Ground stud 6 N·m.", approx=True, edges=False, **tag))
# centralized front DC switch and bottom knock-outs (Fig 3-1, Fig 3-25)
P += rotary("dcsw", "DC switch", "Wire-box", (WX0 + 211, 313, ZF1), "z", 1,
            "DC switch (front of the DC-disconnect wire-box). Open it only when the MPPT current is below 125 A - see the SCH safe-shutdown guide.",
            d=74, bar_len=86, **CEN)
P += ko("ko_c_com", "Comm knock-out", "Wire-box", (WX0 + 92, -3, -70), KO34, "y", -1, "Communication knock-out, 3/4 in (Fig 3-25 item 4).", **CEN)
for k, z in enumerate((-45, 45)):
    P += ko(f"ko_c_dc{k}", "DC knock-out", "Wire-box", (WX0 + 176, -3, z), KO2, "y", -1, "DC input knock-out, 2 in conduit (Fig 3-25 item 1).", **CEN)
P += ko("ko_c_ac", "AC knock-out", "Wire-box", (WX0 + 285, -3, 0), KO2, "y", -1, "AC output knock-out, 2 in conduit (Fig 3-25 item 2).", **CEN)
# distributed: DC switch on the right side, knock-outs (Fig 3-24)
P += rotary("dcsw_d", "DC switch", "Wire-box", (WX0 + WD1, 263, 72), "x", 1,
            "DC switch (right side of the distributed wire-box). Open it only when the MPPT current is below 125 A.", d=74, bar_len=86, **DIS)
for k, z in enumerate((-45, 45)):
    P += ko(f"ko_d_dc{k}", "DC knock-out", "Wire-box", (WX0 + 201, -3, z), KO2, "y", -1, "DC input knock-out, 2 in conduit (Fig 3-24 item 1).", **DIS)
P += ko("ko_d_ac", "AC knock-out", "Wire-box", (WX0 + 443, -3, 0), KO2, "y", -1, "AC output knock-out, 2 in conduit (Fig 3-24 item 2).", **DIS)
for k, x in enumerate((411, 467)):
    P += ko(f"ko_d_com{k}", "Comm knock-out", "Wire-box", (WX0 + x, -3, -85), KO34, "y", -1, "Communication knock-out, 3/4 in (Fig 3-24 item 4).", **DIS)
# opened wire-box internals (Fig 3-29 centralized / Fig 3-30 distributed)
ZI = -D1 / 2 + 6
OC, OD = {"opt": ["open"], "hide": "dist"}, {"opt": ["open", "dist"]}
P += shell("wbo_c", "Wire-box", "Wire-box", WX0, WX0 + WC1, 0, H1, -D1 / 2 + 2, ZF1 - 4, "chassis", WB1_INFO, walls="brtb", **OC)
P += shell("wbo_d", "Wire-box", "Wire-box", WX0, WX0 + WD1, 0, H1, -D1 / 2 + 2, ZF1 - 4, "chassis", WB1_INFO, walls="brtb", **OD)
SPD1 = "Surge protective device (plug-in cartridge). Green window = OK; red = replace the cartridge."
AC1 = "AC output terminals L1-L3 (M10, 22.5 N·m) and N (14 N·m). Max AC OCPD 200 A."
GND1 = "Ground bars A (#4-14 AWG, 3 N·m) and B (#2-14 AWG, 5 N·m)."
for tag, ww, sfx in ((OC, WC1, "c"), (OD, WD1, "d")):
    xr = WX0 + ww
    P += [G(f"spdw_{sfx}", "SPD modules", "Wire-box", (14, 8, 1), (3, 1, 1), (30, 0, 0), (xr - 150, H1 - 60, ZI + 55.6), "spd_win", SPD1, **tag),
          G(f"spdb_{sfx}", "SPD modules", "Wire-box", (26, 70, 50), (3, 1, 1), (30, 0, 0), (xr - 150, H1 - 70, ZI + 30), "spd", SPD1, **tag),
          G(f"act_{sfx}", "AC output terminals", "Wire-box", (30, 46, 40), (4, 1, 1), (38, 0, 0), (xr - 92, 330, ZI + 26), "term", AC1, **tag),
          B(f"gnd_{sfx}", "Ground bars A / B", "Wire-box", (150, 18, 18), (xr - 110, 70, ZI + 14), "brass", GND1, approx=True, **tag),
          B(f"cpcb_{sfx}", "Communication board", "Wire-box", (120, 90, 3), (xr - 92, 470, ZI + 6), "pcb",
            "Communication board: RS485 terminal (pins 1/4 = A, 2/5 = B, 3/6 = GND; 0.2 N·m), Belden 3106A.", approx=True, **tag)]
P += [B("dcsw_body", "DC switch body", "Wire-box", (110, 150, 70), (WX0 + 120, 390, ZI + 40), "chassis", "DC disconnect body (behind the front handle).", approx=True, r=4, **OC),
      B("bus_pos", "PV+ busbar", "Wire-box", (110, 26, 12), (WX0 + 90, 150, ZI + 20), "copper",
        "Centralized PV+ busbar: M10 studs, 500 kcmil (1 lug) / 300 kcmil (2 lugs), 22.5 N·m.", approx=True, **OC),
      B("bus_neg", "PV- busbar", "Wire-box", (110, 26, 12), (WX0 + 90, 205, ZI + 20), "copper", "Centralized PV- busbar, as PV+.", approx=True, **OC)]
for k, (x, tag_txt) in enumerate(((WX0 + 70, "positive"), (WX0 + 220, "negative"))):
    P.append(G(f"fz{k}", f"DC fuse holders ({tag_txt})", "Wire-box", (34, 22, 44), (1, 20, 1), (0, 26, 0), (x, 300, ZI + 26), "fuse",
               f"20 fused DC string inputs, {tag_txt} side. 25 A standard (20 A with DC disconnect), Adler A74 1500 V; size at 1.56 × Isc. "
               "Wire #12-6 AWG, 3 N·m. Open a holder only at zero current.", **OD))
# mounting and clearances
BR1 = "Left and right wall brackets (Fig 3-7) - drawn simplified. Bracket 6 N·m."
for k, x in enumerate((X1 + 120, WX0 + WD1 - 160)):
    P.append(B(f"br{k}", "Wall bracket", "Mounting", (60, H1 - 80, 12), (x, H1 / 2, -D1 / 2 - 6), "bracket", BR1, approx=True, **({} if k == 0 else {})))
P += [B("clr_bot", "Clearance below", "Clearances", (1002, 305, D1), (0, -152.5, 0), "clear",
        "Keep at least 12 in (305 mm) between the bottom and the ground (pp. 19-20).", opt="clear"),
      B("clr_l", "Clearance left", "Clearances", (305, H1, D1), (X1 - 152.5, H1 / 2, 0), "clear",
        "Side by side: more than 12 in in a single row, more than 18 in stacked or staggered. Keep 6 in between one unit's intake and another's exhaust.", opt="clear"),
      B("clr_r", "Clearance right", "Clearances", (305, H1, D1), (501 + 152.5, H1 / 2, 0), "clear",
        "Side by side: more than 12 in single row (> 18 in stacked / staggered). Stacked units need a 50 sq in chimney and baffles (p.20).", opt="clear", hide="dist"),
      B("clr_r_d", "Clearance right", "Clearances", (305, H1, D1), (WX0 + WD1 + 152.5, H1 / 2, 0), "clear",
        "Side by side: more than 12 in single row (> 18 in stacked / staggered). Stacked units need a 50 sq in chimney and baffles (p.20).", opt=["clear", "dist"])]
MODELS3D.append({
    "id": "cps-sch100", "brand": "cps", "models": ["sch100"], "title": "CPS SCH100/125KTL-DO/US-600 · SCH100KTL-DO/US-480",
    "summary": "Landscape 100/125 kW unit: main enclosure with LED window and side fans, wire-box with DC/AC switches - centralized or distributed.",
    "dims": [1002, H1, D1], "envelope": {"min": [X1, 0, -D1 / 2], "max": [501, H1, D1 / 2]},
    "weight": "Inverter ≈ 55 kg (121 lb) · wire-box ≈ 15 kg centralized / 25 kg distributed",
    "facts": [["Mounting", "Vertical (long side horizontal) or tilted back to 15° from horizontal. Never flat, forward or upside down."],
              ["Knock-outs", "DC 2 × 2 in · AC 2 in · comms 3/4 in (bottom of the wire-box)"],
              ["Torques", "DC string 3 N·m · AC M10 22.5 N·m · N 14 N·m · ground stud 6 N·m · cover 4 N·m"]],
    "notes": ["Overall size, the 612.5 / 385.5 mm split and the 1152 mm distributed width are from Figs 3-1 and 2-4; knock-outs from Figs 3-24/3-25.",
              "Fans, LED window, switches and internals are scaled from the figures (±15 mm). The fan count and the bracket shape are assumptions.",
              "No colour photo is in the manual - CPS family colours are assumed."],
    "sources": [S("sch100", "2.6 Appearance", 12, "Figure 2-3"), S("sch100", "3.2.1 Dimensions", 18, "Figure 3-1"),
                S("sch100", "3.3.2 Conduit knock-outs", 30, "Figures 3-24/3-25"), S("sch100", "3.3.2.2 Interior wire box", 33, "Figures 3-29/3-30")],
    "options": [OPT("dist", "Distributed wire-box"), OPT("open", "Open wire-box"), OPT("explode", "Separate wire-box", "explode"), OPT("clear", "Clearances")],
    "explode": {"Wire-box": [260, 0, 0]},
    "parts": P,
})

# ================================================================================================ CPS SCH200/250K
# Fig 2-4 / 2-6 (pp.10-11): 1310 W (main 723 + wire-box 587) × 840 H × 355 D. Connection interface Figs 4-1/4-2 (p.34),
# cover Fig 4-5/4-6 (p.37), bracket Fig 3-10 (p.26), internals Fig 4-20 (p.47), clearances pp.21-23.
H2, D2, MW2, WW2 = 840, 355, 723, 587
X2 = -655.0
MX2, WX2 = X2 + MW2 / 2, X2 + MW2
XR2 = WX2 + WW2
ZF2s = D2 / 2
MAIN2_INFO = "Power head (main enclosure), 723 × 840 × 355 mm, 79.5 kg (175 lb) - machine lift or 4 people (Figs 3-12/3-13)."
WB2_INFO = "Wire-box, 587 × 840 × 355 mm, 48 kg (106 lb). Vertical mounting only."
WBC2_INFO = ("Wire-box front cover: seven captive screws (5 mm hex). Turn the DC switch OFF (distributed) or the external combiners OFF (centralized) "
             "first. A support rod holds the cover open (Figs 4-5/4-6). Refit at 3 N·m.")
P = [
    B("main", "Power head", "Power head", (MW2, H2, D2 - 4), (MX2, H2 / 2, -2), "cover", MAIN2_INFO, r=12),
    EX("main_cov", "Power head", "Power head", rrect(MW2 - 18, H2 - 18, 10, MX2, H2 / 2), 3, (0, 0, ZF2s - 1.5), "z", "plate", MAIN2_INFO, edges=False),
    B("logo_leaf", "CPS logo", "Power head", (34, 62, 1), (X2 + 175, 630, ZF2s + 0.5), "accent", "CPS logo.", approx=True, edges=False),
    B("logo_txt", "CPS logo", "Power head", (180, 46, 1), (X2 + 300, 624, ZF2s + 0.5), "logo", "CPS logo.", approx=True, edges=False),
]
for k, (x, y) in enumerate([(X2 + 22, 22), (X2 + 22, H2 - 22), (WX2 - 22, 22), (WX2 - 22, H2 - 22), (X2 + 22, 300), (X2 + 22, 560),
                            (X2 + 250, H2 - 22), (X2 + 480, H2 - 22), (X2 + 250, 22), (X2 + 480, 22), (WX2 - 22, 300), (WX2 - 22, 560)]):
    P.append(screw(f"ms{k}", (x, y, ZF2s), "z", "Power head", "Power head", "Power head cover screw - don't open the power head in the field."))
for i, x in enumerate((X2 + 170, X2 + 470)):
    P += fan(f"fan{i}", (x, -2, 40), "y", -1, f"Cooling fan {i + 1}", "Power head",
             "Cooling fan under the power head (Figs 2-5/2-7 'Cooling Fan'). Position and size are assumed. Fan cover: 4 screws (p.108).", d=150)
for k, x in enumerate((X2 + 70, WX2 - 50, WX2 + 50, XR2 - 70)):
    P.append(B(f"foot{k}", "Mounting foot", "Mounting", (44, 26, 70), (x, -13, -D2 / 2 + 50), "bracket",
               "Bottom mounting foot - secures the unit to the lower rail (Fig 3-18).", approx=True))
P += [B("wb", "Wire-box", "Wire-box", (WW2, H2, D2 - 4), (WX2 + WW2 / 2, H2 / 2, -2), "cover", WB2_INFO, r=12, hide="open"),
      EX("wbcov", "Wire-box front cover", "Wire-box", rrect(WW2 - 18, H2 - 18, 10, WX2 + WW2 / 2, H2 / 2), 3, (0, 0, ZF2s - 1.5), "z", "plate", WBC2_INFO,
         edges=False, hide="open"),
      EX("led_win", "LED window", "Wire-box", rrect(200, 84, 12, WX2 + 299, 512), 3, (0, 0, ZF2s + 1.5), "z", "bezel",
         "LED window: COM, RUN, GRID, FAULT (p.103). COM flashing = Bluetooth active; all flashing = firmware upgrade.", approx=True, bevel=1, hide="open"),
      B("wblbl", "Rating label", "Wire-box", (110, 20, 0.8), (XR2 - 110, 60, ZF2s + 0.5), "label", "Rating label.", approx=True, edges=False, hide="open")]
for i, (lbl, col, desc) in enumerate([("COM", "led_green", "on = comms normal · flashing = Bluetooth active"), ("RUN", "led_green", "on = grid-tied · flashing = derated"),
                                      ("GRID", "led_green", "on = grid normal · flashing = grid fault"),
                                      ("FAULT", "led_red", "on = fault · slow = alarm · fast = protective action")]):
    P.append(led(f"led{i}", f"{lbl} LED", "Wire-box", (WX2 + 239 + i * 40, 512, ZF2s + 3.6), col, f"{lbl}: {desc} (p.103).", hide="open"))
for k, (x, y) in enumerate(((WX2 + 149, H2 - 22), (WX2 + 465, H2 - 22), (XR2 - 22, 700), (XR2 - 22, 420), (XR2 - 22, 140), (WX2 + 149, 22), (WX2 + 465, 22))):
    P.append(screw(f"wbs{k}", (x, y, ZF2s), "z", "Wire-box front cover", "Wire-box", WBC2_INFO, hide="open"))
SW_AC2 = "AC switch (right side of the wire-box). Open the AC feed breaker first; don't switch under load."
SW_DC2 = "DC switch (right side). Open it only when the MPPT current is below 125 A - see the SCH safe-shutdown guide."
P += rotary("acsw", "AC switch", "Wire-box", (XR2, 600, 95), "x", 1, SW_AC2, d=70, hide="dist")
P += rotary("dcsw", "DC switch", "Wire-box", (XR2, 340, 95), "x", 1, SW_DC2, d=80, bar_len=110, hide="dist")
for k, (y, nm, info) in enumerate(((680, "DC switch 1", SW_DC2), (470, "AC switch", SW_AC2), (260, "DC switch 2", SW_DC2))):
    P += rotary(f"dsw{k}", nm, "Wire-box", (XR2, y, 95), "x", 1, info, d=70, opt="dist")
P.append(LA("pe", "External ground point", "Wire-box", [(0, 0), (8, 0), (8, 6), (5, 6), (5, 18), (0, 18)], (XR2, 45, -140), "x", "brass",
            "External protective earth (PE) connection point (Fig 4-1 item 4), 6 N·m.", approx=True, edges=False))
# bottom knock-outs (Fig 4-2 centralized / Fig 4-1 distributed)
P += ko("ko_ac", "AC knock-out", "Wire-box", (WX2 + 145, -3, 0), KO3, "y", -1, "AC output knock-out, 3 in trade size (Fig 4-2 item 2).", hide="dist")
for k, x in enumerate((302, 464)):
    P += ko(f"ko_dc{k}", "DC knock-out", "Wire-box", (WX2 + x, -3, 0), KO3, "y", -1, "DC input knock-out, 3 in trade size - centralized wire-box (Fig 4-2 item 1).",
            hide="dist")
for k, x in enumerate((218, 375)):
    P += ko(f"ko_com{k}", "Comm knock-out", "Wire-box", (WX2 + x, -3, -125), KO34, "y", -1, "Communication knock-out, 3/4 in (Fig 4-1/4-2 item 3).")
P += ko("ko_d_ac", "AC knock-out", "Wire-box", (WX2 + 139, -3, 0), KO3, "y", -1, "AC output knock-out, 3 in (Fig 4-1 item 2).", opt="dist")
for k, x in enumerate((278, 358)):
    P += ko(f"ko_d_dc{k}", "DC knock-out", "Wire-box", (WX2 + x, -3, 30), KO2, "y", -1, "DC input knock-out, 2 in - distributed wire-box (Fig 4-1 item 1).", opt="dist")
# opened wire-box
ZI2 = -D2 / 2 + 6
OC2, OD2, OA2 = {"opt": ["open"], "hide": "dist"}, {"opt": ["open", "dist"]}, {"opt": ["open"]}
P += shell("wbo", "Wire-box", "Wire-box", WX2, XR2, 0, H2, -D2 / 2 + 2, ZF2s - 4, "chassis", WB2_INFO, walls="brtb", **OA2)
P += [B("spd2", "AC SPD modules", "Wire-box", (90, 80, 60), (WX2 + 120, 470, ZI2 + 36), "spd",
        "AC surge protective devices (3 modules). Green window = OK.", approx=True, r=2, **OA2),
      G("spd2w", "AC SPD modules", "Wire-box", (16, 8, 1), (3, 1, 1), (28, 0, 0), (WX2 + 120, 490, ZI2 + 66.6), "spd_win", "SPD status windows.", **OA2),
      B("cpcb2", "Communication board", "Wire-box", (200, 90, 3), (WX2 + 170, H2 - 120, ZI2 + 6), "pcb",
        "Communication board: RS485 (Modbus, CPS register map) and terminals - 0.2 N·m.", approx=True, **OA2),
      G("act2", "AC output terminals", "Wire-box", (46, 70, 50), (3, 1, 1), (62, 0, 0), (WX2 + 150, 230, ZI2 + 30), "term",
        "AC output: M12 studs L1-L3, 350-750 kcmil, 42.4 N·m (375 in-lb). Add an M12 washer if the lug hole is over 14 mm.", **OA2),
      B("nbar2", "Neutral terminal", "Wire-box", (90, 26, 26), (WX2 + 150, 120, ZI2 + 18), "term", "Neutral, #12-1/0 AWG, 14 N·m.", approx=True, **OA2),
      B("gbar2", "AC ground bar", "Wire-box", (150, 18, 18), (WX2 + 150, 60, ZI2 + 14), "brass", "AC ground bar, 5.6 N·m.", approx=True, **OA2),
      B("dcbus2p", "DC busbar (+)", "Wire-box", (34, 300, 12), (WX2 + 380, 330, ZI2 + 20), "copper",
        "Centralized DC busbar: up to 600 kcmil, 2 per pole, 42.4 N·m.", approx=True, **OC2),
      B("dcbus2n", "DC busbar (-)", "Wire-box", (34, 300, 12), (WX2 + 470, 330, ZI2 + 20), "copper", "Centralized DC busbar (-).", approx=True, **OC2)]
for k, (x, sgn) in enumerate(((XR2 - 110, "positive"), (XR2 - 60, "negative"))):
    P.append(G(f"fz2{k}", f"DC fuse holders ({sgn})", "Wire-box", (40, 20, 46), (1, 30, 1), (0, 24, 0), (x, 420, ZI2 + 28), "fuse",
               f"30 fused string inputs, {sgn} side. 30 A fuses supplied (Adler A65 25 / 30 A, 1500 V); #14-#8 AWG Cu, 3 N·m. "
               "Never open a holder until you've verified no current.", **OD2))
# bracket (Fig 3-10: top rail with 5 M10 screws, 12.5 N·m) and clearances (pp.21-23)
BR2 = "Mounting bracket: upper rail fixed with five M10 × 50 screws, flat + spring washers, 12.5 N·m (110 in-lb) (Fig 3-10); lower rail below."
P += [EX("br_top", "Mounting bracket", "Mounting", [(z, y + H2 - 120) for z, y in CHAN], 1240, (0, 0, -D2 / 2 - 14), "x", "bracket", BR2, approx=True),
      EX("br_low", "Mounting bracket", "Mounting", [(z, y + 90) for z, y in CHAN], 1240, (0, 0, -D2 / 2 - 14), "x", "bracket", BR2, approx=True),
      B("clr_top", "Clearance above", "Clearances", (1310, 700, D2), (0, H2 + 350, 0), "clear", "At least 700 mm (27.6 in) above (single inverter, p.21).", opt="clear"),
      B("clr_bot", "Clearance below", "Clearances", (1310, 600, D2), (0, -300, 0), "clear", "At least 600 mm (23.6 in) below.", opt="clear"),
      B("clr_l", "Clearance left", "Clearances", (800, H2, D2), (X2 - 400, H2 / 2, 0), "clear",
        "At least 800 mm (31.5 in) at each side for a single inverter. Side by side with baffles: ≥ 500 mm. Parallel without baffles isn't recommended.", opt="clear"),
      B("clr_r", "Clearance right", "Clearances", (800, H2, D2), (XR2 + 400, H2 / 2, 0), "clear", "At least 800 mm (31.5 in) at each side.", opt="clear"),
      B("clr_front", "Clearance in front", "Clearances", (1310, H2, 1000), (0, H2 / 2, ZF2s + 500), "clear", "At least 1000 mm (39.4 in) in front for service.", opt="clear")]
MODELS3D.append({
    "id": "cps-sch200", "brand": "cps", "models": ["sch200"], "title": "CPS SCH200K-T-US-480 · SCH250K-T-US-600",
    "summary": "1310 mm wide 200/250 kW unit: power head and wire-box with LED window, side switches, knock-outs and the hinged wire-box cover.",
    "dims": [1310, H2, D2], "envelope": {"min": [X2, 0, -D2 / 2], "max": [XR2, H2, D2 / 2]},
    "weight": "Power head 79.5 kg (175 lb) · wire-box 48 kg (106 lb)",
    "facts": [["Mounting", "Vertical only, on the two-rail bracket (5 × M10, 12.5 N·m)."],
              ["Knock-outs", "Centralized: DC 2 × 3 in, AC 3 in · distributed: DC 2 × 2 in, AC 3 in · comms 3/4 in"],
              ["Torques", "DC distributed 3 N·m · DC centralized & AC 42.4 N·m · N 14 N·m · cover 3 N·m"]],
    "notes": ["Overall size and the 723 / 587 mm split are from Figs 2-4/2-6; knock-outs from Figs 4-1/4-2; switch layout from the side views.",
              "Fans, logo, LED window and internals are scaled from the figures (±20 mm). The fan position under the power head is assumed.",
              "No colour photo is in the manual - CPS family colours are assumed."],
    "sources": [S("sch200", "2.3 Appearance and Dimensions", 10, "Figures 2-4/2-5"), S("sch200", "2.3 Appearance and Dimensions", 11, "Figures 2-6/2-7"),
                S("sch200", "4.3.1 Connection Interface", 34, "Figures 4-1/4-2"), S("sch200", "Space requirements", 21),
                S("sch200", "3.5.1 Mounting bracket", 26, "Figure 3-10"), S("sch200", "4.4 Cable Connection", 37, "Figures 4-5/4-6")],
    "options": [OPT("dist", "Distributed wire-box"), OPT("open", "Open wire-box"), OPT("explode", "Separate wire-box", "explode"), OPT("clear", "Clearances")],
    "explode": {"Wire-box": [300, 0, 0]},
    "parts": P,
})

# ================================================================================================ Solectria PVI 25-60TL (V2) - same body as the CPS SCA36-60
# DOCR-071086-C Fig 4-1 (p.25): 600 × 1000 × 260 mm, 4 fans, LCD on the power head; knock-outs Fig 4-21 (p.41) - all match the
# CPS SCA36-60 drawings, and both manuals give 56 kg power head / 15 kg wiring box. The CPS geometry is reused with Solectria texts;
# CPS-only accessories (shade cover SHADE-50/60-US, disconnect covers, SR-60 rack) and the CPS display band are dropped.
_sca = next(m for m in MODELS3D if m["id"] == "cps-sca60")
_drop_grp = {"SR-60 rack", "Shade cover", "Disconnect covers"}
_drop_id = {"band", "band_logo", "strip_seam"}
_REF = re.compile(r"\s*\((?:Table|Fig|Figs|p\.|pp\.)[^)]*\)")
_INFO = {
    "ph": "Power head (main enclosure): 56 kg (123.5 lb) - lift with a sling through the two lifting eyes or two people at the grab handles (p.34).",
    "ph_cover": "Front cover of the power head - no field-serviceable parts inside.",
    "lcd": "LCD: running data, fault codes and the settings menus (password UP, DOWN, UP, DOWN, ENT).",
    "bezel": "User LCD display with LED indicators and the four keys (Figure 3-2 items 5-7).",
    "wb": "Wiring box: 15 kg (33 lb). DC fuses, SPDs, AC terminals and comms. Total installed weight 71 kg (156.5 lb).",
    "wb_cover": "Wiring-box cover: 4 screws, No. 3 Phillips, 4 N·m (35.4 in-lb) (p.41). AC and DC off, wait 5 minutes before opening.",
    "dc_sw": "DC switch (left side of the wiring box). Open it only at low current - see the Solectria PVI safe-shutdown guide.",
    "ac_sw": "AC switch (right side of the wiring box). Open the AC feed breaker first.",
    "fuse": "DC input fuse holder / terminal - 3 MPPT zones × 5 strings (2 per zone on the 25TL-208). Open a holder only at zero current.",
    "fan": "External cooling fan (4 on the left side). Keep the inlets clear - ExtFanErr: check for blockage, then power-cycle.",
    "comm": "Communication board: RS485 Modbus / SunSpec (ID 1-128, 9600 baud default), S1 = 120 Ω termination.",
    "clr_top": "Minimum spacing above - see Figure 4-3 (p.27).",
    "clr_l": "Minimum spacing at the side - see Figure 4-3. Between two inverters: 30 in when the ambient is above 45 °C; ≥ 16 in (350 mm) with a baffle (p.28).",
    "clr_r": "Minimum spacing at the side - see Figure 4-3. Between two inverters: 30 in when the ambient is above 45 °C; ≥ 16 in (350 mm) with a baffle (p.28).",
    "clr_bot": "Space below can be changed to suit the site - install above flood and snow lines (p.26).",
    "br_": "Mounting bracket: 8 holes; total installed weight 71 kg (156.5 lb) - check the structure (p.31).",
}
P = []
for p in _sca["parts"]:
    if p["grp"] in _drop_grp or p["id"] in _drop_id:
        continue
    q = copy.deepcopy(p)
    q["info"] = _REF.sub("", q["info"]).replace("CPS ", "")
    for key, txt in _INFO.items():
        if q["id"] == key or (key in ("dc_sw", "ac_sw", "fuse", "fan", "comm", "br_") and q["id"].startswith(key)) or \
                (key in ("ph_cover", "wb_cover") and re.fullmatch(key[:2] + r"s\d+", q["id"])):
            q["info"] = txt
    if q["id"].startswith("led_"):
        q["info"] = q["info"].split(" - ")[0] + " - decode the combinations on the LEDs tab."
    if q["id"].startswith("key_"):
        q["info"] = q["name"] + " (settings password UP, DOWN, UP, DOWN, ENT)."
    P.append(q)
P.append(B("logo_sol", "Solectria nameplate", "Power head", (150, 30, 1), (180, 950, 130.5), "sol_logo", "Solectria / Yaskawa logo plate (position assumed).",
           approx=True, edges=False))
MODELS3D.append({
    "id": "sol-pvi5060", "brand": "sol", "models": ["pvi"], "title": "Solectria PVI 25TL-208 · PVI-36TL-480-V2 · PVI 50TL / 60TL-480",
    "summary": "600 × 1000 × 260 mm power head and wiring box: LCD and keys, four side fans, DC / AC switches, knock-outs and the opened wiring box.",
    "dims": [600, 1000, 260], "envelope": _sca["envelope"],
    "weight": "Power head 56 kg (123.5 lb) · wiring box 15 kg (33 lb) · 71 kg installed",
    "facts": [["Mounting", "Vertical to 75° from vertical; shade cover MTLSR-070551 required when tilted ≤ 75° from horizontal outdoors."],
              ["Knock-outs", "DC 3 × 1-1/2 in · AC 1-1/2 in (bottom) + side · comms 3/4 in · M6 external ground"],
              ["Cover", "Wiring-box cover 4 N·m (35.4 in-lb), No. 3 Phillips"]],
    "notes": ["Drawn on the CPS SCA36-60 geometry: the Solectria drawings (Figs 4-1 and 4-21) give the same envelope, fan, LCD and knock-out layout, and the same weights.",
              "The older PVI 50/60TL Rev F manual (2018) shows the same body; units with the H4 quick-connect wiring box use Amphenol H4 connectors instead of glands.",
              "Logo position and colours are assumed; internals follow the CPS wiring box."],
    "sources": [S("sol_pvi", "4.2.2 Inverter Dimensions", 25, "Figure 4-1"), S("sol_pvi", "4.3.2 Wiring Box", 41, "Figure 4-21"),
                S("sol_pvi", "3.5 Inverter Diagrams", 13, "Figure 3-2"), S("sol_5060f", "2.2 Mechanical Installation", 16, "Figure 2.1"),
                S("sol_ci5060", "Customer interface drawing", 1)],
    "options": [o for o in _sca["options"] if o["id"] in ("open", "explode", "clear")],
    "explode": _sca["explode"],
    "parts": P,
})


# ================================================================================================ Solectria PVI 23/28TL and PVI 36TL
# PVI 23-28TL Fig 1.3 (p.11) and PVI 36TL Fig 2.1 (p.15): 600 W × 1000 H × 230 D, bracket 28 mm. Main housing / wiring box split
# scaled from the drawings (651 / 349 mm and 579 / 421 mm). Knock-outs Fig 4.1 (p.21) / Fig 2.17 (p.26), clearances from the
# 23-36TL dimension drawing, wiring boxes Fig 5.2 (p.25) / Fig 2.16 (p.26).
def build_leg(v):
    W, H, D = 600, 1000, 230
    SPL = 349 if v == "2328" else 421
    ZF = D / 2
    doc = "sol_2328" if v == "2328" else "sol_36"
    MH = H - SPL - 2
    MAIN = ("Inverter main housing - no serviceable parts; opening it voids the warranty." +
            (" 55 kg (121 lb) with the wiring box." if v == "2328" else " 66 kg (145.5 lb) with the wiring box."))
    WBI = "Wiring box: all AC, DC and comms connections. Turn off DC then AC and wait 5 minutes before opening."
    WBC = "Wiring-box cover (4 screws)." + (" Wiring box to main housing 25 in-lb; fasteners 14 in-lb." if v == "2328" else "")
    P = [B("main", "Main housing", "Main housing", (W, MH, D), (0, SPL + 2 + MH / 2, 0), "sol_body", MAIN, r=8),
         EX("main_cov", "Main housing", "Main housing", rrect(W - 14, MH - 14, 6, 0, SPL + 2 + MH / 2), 3, (0, 0, ZF + 1.5), "z", "sol_plate", MAIN, edges=False),
         B("logo", "Solectria logo", "Main housing", (230, 30, 1), (150, 960, ZF + 3.5), "sol_logo", "Solectria logo plate.", approx=True, edges=False)]
    for k, (x, y) in enumerate(((-288, H - 40), (288, H - 40), (-288, SPL + 130), (288, SPL + 130), (-186, SPL + 14), (0, SPL + 14), (186, SPL + 14))):
        P.append(screw(f"ms{k}", (x, y, ZF + 3), "z", "Main housing", "Main housing", "Main housing cover screw - do not open."))
    # left-side fans
    FAN = "Cooling fan (left side of the main housing). Keep it clear; ExtFanErr / IntFanErr → see the alarm entry."
    fy = (878, 763, 532) if v == "2328" else (906, 794, 584)
    fz = -61 if v == "2328" else -59
    P.append(B("fantray_u", "Fan tray", "Main housing", (6, 250, 112), (-W / 2 - 1, (fy[0] + fy[1]) / 2, fz), "guard", "Upper fan tray (2 fans).", approx=True, r=2.5))
    P.append(B("fantray_l", "Fan tray", "Main housing", (6, 125, 112), (-W / 2 - 1, fy[2], fz), "guard", "Lower fan tray (1 fan).", approx=True, r=2.5))
    for i, y in enumerate(fy):
        P += fan(f"fan{i}", (-W / 2 - 3, y, fz), "x", -1, f"Cooling fan {i + 1}", "Main housing", FAN, d=96)
    # wiring box
    P += [B("wb", "Wiring box", "Wiring box", (W, SPL, D), (0, SPL / 2, 0), "sol_body", WBI, r=8, hide="open"),
          EX("wb_cov", "Wiring-box cover", "Wiring box", rrect(W - 14, SPL - 14, 6, 0, SPL / 2), 3, (0, 0, ZF + 1.5), "z", "sol_plate", WBC, edges=False, hide="open")]
    for k, (x, y) in enumerate(((-288, SPL - 26), (288, SPL - 26), (-288, 15), (288, 15))):
        P.append(screw(f"wbs{k}", (x, y, ZF + 3), "z", "Wiring-box cover", "Wiring box", WBC, hide="open"))
    lx, ly, lw, lh = (188, 271, 199, 99) if v == "2328" else (164, 349, 196, 80)
    LCDI = ("LCD: messages, measured values and settings (Settings password UP, DOWN, UP, DOWN, ENT). Status LEDs and four keys beside it." +
            (" (Fig 1.2 items 5-7)" if v == "2328" else ""))
    P += [EX("lcd_bez", "LCD panel", "Wiring box", rrect(lw, lh, 6, lx, ly), 4, (0, 0, ZF + 3.5), "z", "bezel", LCDI, approx=True, bevel=1, hide="open"),
          B("lcd", "LCD screen", "Wiring box", (lw * 0.5, lh * 0.55, 1.2), (lx - lw * 0.05, ly, ZF + 6.2), "lcd", LCDI, approx=True, edges=False, hide="open")]
    for i, (lbl, col, desc) in enumerate([("POWER", "led_green", "on = DC available; off = low DC or supply problem"),
                                          ("RUN", "led_green", "on = producing · flashing = derating"),
                                          ("GRID", "led_green", "on = AC present · flashing = AC out of range"),
                                          ("FAULT", "led_red", "on = fault · slow = alarm · fast = protection")]):
        P.append(led(f"led{i}", f"{lbl} LED", "Wiring box", (lx - lw * 0.4, ly + lh * 0.3 - i * lh * 0.2, ZF + 6.4), col, f"{lbl}: {desc}.", d=6, hide="open"))
    for i, k in enumerate(("ESC", "UP", "DOWN", "ENT")):
        P.append(LA(f"key{i}", f"{k} key", "Wiring box", [(0, 0), (6.5, 0), (6.5, 2.5), (5.5, 3.5), (0, 3.6)], (lx + lw * 0.36, ly + lh * 0.3 - i * lh * 0.2, ZF + 5.5),
                    "z", "key", f"{k} key. Settings password: UP, DOWN, UP, DOWN, ENT.", approx=True, edges=False, hide="open"))
    # switches
    DCS = "DC disconnect switch (left side of the wiring box), lockable. Shut down from the LCD first (Settings → ON/OFF → OFF), then DC, then AC."
    if v == "2328":
        P += rotary("dcsw", "DC disconnect", "Wiring box", (-W / 2, 260, 42), "x", -1, DCS, d=66)
        P += rotary("acsw", "AC disconnect", "Wiring box", (W / 2, 260, 42), "x", 1, "AC disconnect switch (right side of the wiring box), lockable.", d=66)
    else:
        P += rotary("dcsw", "DC disconnect", "Wiring box", (-W / 2, 308, -56), "x", -1, DCS, d=66)
    # knock-outs
    KO_DC = "DC input knock-out, 1 or 1-1/4 in" + (" (Fig 4.1 item 1)." if v == "2328" else " (Fig 2.17 item 1).")
    if v == "2328":
        for k, x in enumerate((97, 157, 217, 277)):
            P += ko(f"ko_dc{k}", f"DC knock-out {k + 1}", "Wiring box", (x - 300, -3, 10), KO114, "y", -1, KO_DC + f" {x} mm from the left edge.")
        P += ko("ko_ac", "AC knock-out", "Wiring box", (47, -3, 10), KO114, "y", -1, "AC output and ground knock-out, 1 or 1-1/4 in, 347 mm from the left edge (item 2).")
        P += ko("ko_com", "Comm knock-out", "Wiring box", (105, -3, 10), KO34, "y", -1, "Communication knock-out, 3/4 in, 405 mm from the left (item 3).")
        P += ko("ko_spare", "Spare comm knock-out", "Wiring box", (175, -3, 10), KO34, "y", -1, "Spare communication knock-out, 3/4 in, 475 mm from the left (item 4).")
        P.append(LA("gnd_ext", "External ground", "Wiring box", [(0, 0), (6, 0), (6, -4), (3, -4), (3, -14), (0, -14)], (215, 0, 10), "y", "brass",
                    "External ground connection, 515 mm from the left (item 5). AC system ground stud M5, 8-10 AWG, 14 in-lb.", approx=True, edges=False))
        P += ko("ko_sdc", "Side DC knock-out", "Wiring box", (-W / 2, 70, -20), KO114, "x", -1, "Side knock-out for DC input wires, 1 or 1-1/4 in (item 6).")
        P += ko("ko_sac", "Side AC knock-out", "Wiring box", (W / 2, 70, -20), KO114, "x", 1, "Side knock-out for AC output wires, 1 or 1-1/4 in (item 7) - loses ≈ 25% of its area to the AC / comms barrier.")
    else:
        for k, x in enumerate((137, 257)):
            P += ko(f"ko_dc{k}", f"DC knock-out {k + 1}", "Wiring box", (x - 300, -3, 10), KO114, "y", -1, KO_DC + f" {x} mm from the left edge.")
        P += ko("ko_ac", "AC knock-out", "Wiring box", (132, -3, 10), KO114, "y", -1, "AC output knock-out, 1-1/4 in, 432 mm from the left edge (item 2).")
        for k, x in enumerate((498, 543)):
            P += ko(f"ko_com{k}", "Comm knock-out", "Wiring box", (x - 300, -3, 10), KO34, "y", -1, f"Communication knock-out, 3/4 in, {x} mm from the left.")
        for k, z in enumerate((-56, 7)):
            P += ko(f"ko_sdc{k}", "Side DC knock-out", "Wiring box", (-W / 2, 150, z), KO114, "x", -1, "Side knock-out (left), 1-1/4 in (item 5).")
            P += ko(f"ko_sac{k}", "Side knock-out", "Wiring box", (W / 2, 150, z), KO114, "x", 1, "Side knock-out (right), 1-1/4 in (items 6/7).")
    # opened wiring box
    ZI = -D / 2 + 6
    O = {"opt": ["open"]}
    P += shell("wbo", "Wiring box", "Wiring box", -W / 2, W / 2, 0, SPL, -D / 2, ZF, "sol_side", WBI, **O)
    if v == "2328":
        P += [G("fuses", "DC fuse holders", "Wiring box", (20, 62, 40), (8, 1, 1), (24, 0, 0), (-160, SPL * 0.58, ZI + 24), "fuse",
                "8 fused DC inputs (Gen II wiring box): 12-25 A, 1000 V, by input count (Table 5.1). ≤ 4 AWG at 30 in-lb. Remove fuses before checking polarity.", **O),
              G("dcneg", "DC negative terminals", "Wiring box", (16, 40, 30), (8, 1, 1), (20, 0, 0), (-160, SPL * 0.3, ZI + 18), "term",
                "DC negative input terminals (PV1- / PV2-).", **O),
              B("mppt_bus", "MPPT combining busbar", "Wiring box", (60, 10, 6), (-40, SPL * 0.78, ZI + 40), "copper",
                "INV1+ / INV2+ busbar: fitted = combined MPPT (S401 on PAR). Remove it and set S401 to IND for independent MPPTs.", approx=True, **O),
              G("act", "AC terminals", "Wiring box", (22, 40, 30), (4, 1, 1), (26, 0, 0), (110, SPL * 0.55, ZI + 18), "term",
                "AC terminals L1, L2, L3, N: 6-4 AWG Cu, 30 in-lb. 4-wire wye only.", **O),
              B("cpcb", "Communication board", "Wiring box", (150, 90, 3), (205, SPL * 0.75, ZI + 6), "pcb",
                "Communication board: RJ45 P203/P204 (1 = 485+, 3 = 485-, 7 = COM), 5-pin P208, S402 termination, S401 MPPT mode, P205 dry contact.", approx=True, **O),
              B("gbar", "Ground bar", "Wiring box", (110, 14, 14), (-150, 40, ZI + 10), "brass", "DC / AC ground bars: 4 terminals each, 6-10 AWG Cu, 14 in-lb.", approx=True, **O)]
    else:
        P += [G("fuses", "DC fuse holders", "Wiring box", (20, 70, 40), (10, 1, 1), (26, 0, 0), (-120, SPL * 0.55, ZI + 24), "fuse",
                "10 fused inputs (5 per MPPT). 15 A, 1000 V standard; ≤ 4 AWG at 30 in-lb. Holders take 20/25/30 A SPF fuses - never two 30 A side by side.", **O),
              G("byp", "Bypass input terminals", "Wiring box", (24, 30, 30), (4, 1, 1), (60, 0, 0), (-120, SPL * 0.82, ZI + 18), "term",
                "Bypass input terminals (1-2 inputs, externally fused): ≤ 2 AWG at 50 in-lb.", **O),
              G("act", "AC output terminals", "Wiring box", (22, 40, 30), (4, 1, 1), (26, 0, 0), (180, SPL * 0.5, ZI + 18), "term",
                "AC output L1, L2, L3, N: #6-1 AWG Cu, 30 in-lb (3.5 N·m). 4-wire wye only; N is for sensing.", **O),
              B("cpcb", "Communication / LCD board", "Wiring box", (160, 100, 3), (190, SPL * 0.8, ZI + 6), "pcb",
                "Communication / LCD board: P208 (3 = RS485+, 4 = RS485-), S402 120 Ω termination, S401 MPPT mode (1 independent, 2 parallel).", approx=True, **O),
              B("gbar", "Ground bar", "Wiring box", (120, 14, 14), (-140, 40, ZI + 10), "brass", "Internal ground bar / stud: 14 in-lb (1.6 N·m).", approx=True, **O)]
    # bracket (23-36TL drawing: 8 × 3/8 in holes, columns 250 mm apart, rows 522 mm apart, lower row 203 mm above the inverter bottom)
    BR = "Wall bracket: 8 × 3/8 in (10 mm) holes, columns 250 mm (9.84 in) apart, rows 522 mm (20.55 in) apart; 28 mm (1.1 in) stand-off (23-36TL drawing)."
    P += [EX("br_top", "Wall bracket", "Mounting", [(z, y + 725) for z, y in CHAN], 500, (0, 0, -D / 2 - 14), "x", "bracket", BR, approx=True),
          EX("br_low", "Wall bracket", "Mounting", [(z, y + 203) for z, y in CHAN], 500, (0, 0, -D / 2 - 14), "x", "bracket", BR, approx=True),
          B("clr_top", "Clearance above", "Clearances", (W, 305, D), (0, H + 152.5, 0), "clear", "At least 12 in (305 mm) above (23-36TL drawing).", opt="clear"),
          B("clr_l", "Clearance left", "Clearances", (305, H, D), (-W / 2 - 152.5, H / 2, 0), "clear", "At least 12 in (305 mm) to a side wall.", opt="clear"),
          B("clr_r", "Clearance right", "Clearances", (508, H, D), (W / 2 + 254, H / 2, 0), "clear",
            "At least 20 in (508 mm) between inverters" + (" - 30 in when the ambient is above 45 °C." if v == "36" else "."), opt="clear"),
          B("clr_bot", "Clearance below", "Clearances", (W, 610, D), (0, -305, 0), "clear", "24 in (610 mm) below for an eye-level LCD - can be reduced to suit the site.",
            opt="clear")]
    return P


for v, mid, title, doc, figs in (
        ("2328", "pvi2328", "Solectria PVI 23TL / PVI 28TL", "sol_2328",
         [S("sol_2328", "1.1 Inverter Enclosure", 9, "Figure 1.2"), S("sol_2328", "1.1 Inverter Enclosure", 11, "Figure 1.3"),
          S("sol_2328", "4.1 Inverter Knockouts", 21, "Figure 4.1"), S("sol_2328", "5 Wiring box", 25, "Figure 5.2")]),
        ("36", "pvi36a", "Solectria PVI 36TL (2 MPPT)", "sol_36",
         [S("sol_36", "2.2 Mechanical Installation", 15, "Figure 2.1"), S("sol_36", "2.3 Electrical Installation", 26, "Figures 2.16/2.17")])):
    MODELS3D.append({
        "id": f"sol-pvi{v}", "brand": "sol", "models": [mid], "title": title,
        "summary": "600 × 1000 × 230 mm main housing over the wiring box: side fans, LCD with LEDs and keys, disconnects, knock-outs and the opened wiring box.",
        "dims": [600, 1000, 230], "envelope": {"min": [-300, 0, -115], "max": [300, 1000, 115]},
        "weight": "55 kg (121 lb)" if v == "2328" else "66 kg (145.5 lb)",
        "facts": [["Mounting", "Vertical, or tilted back 15-90° from horizontal" + ("" if v == "2328" else " - shade cover required at 75° or less") + "."],
                  ["Knock-outs", "DC 4 × 1-1/4 in · AC 1-1/4 in · comms 2 × 3/4 in · 2 side knock-outs" if v == "2328"
                   else "DC 2 × 1-1/4 in · AC 1-1/4 in · comms 2 × 3/4 in · side knock-outs"],
                  ["Bracket", "8 × 3/8 in holes · 250 mm columns · 522 mm rows · 28 mm stand-off"]],
        "notes": ["Size from the dimension drawing; the main housing / wiring box split, fans, LCD panel and switches are scaled from it (±15 mm).",
                  "Knock-out positions are the measured offsets from the left edge; depth positions and wiring-box internals are approximate.",
                  "No colour photo is in the documents - colours are assumed."],
        "sources": figs + [S("sol_dd2336", "Product dimension", 1)],
        "options": [OPT("open", "Open wiring box"), OPT("clear", "Clearances")],
        "parts": build_leg(v),
    })

# ================================================================================================ Solectria PVI 50-100KW (floor-standing)
# Fig 1.2/1.3 (p.8) renders and Fig 3.3 mounting-hole diagram (p.13): feet holes 32.1 in × 30 in, Φ0.563 in, body 24 in deep,
# 35 in door swing. The full drawing (DOCR-070190) isn't in the documents: width and height are scaled from the renders.
IN = 25.4
BW, BD, FH = 35.5 * IN, 24 * IN, 4 * IN          # body width / depth, 4 in clear space under the enclosure
BH = 66 * IN                                      # body height (scaled, approx)
TOP = FH + BH
ZF5 = BD / 2
P5 = "Inverter cabinet: 50-60 kW 1,450 lb · 75-100 kW 1,875 lb. Forklift only - forks 27 in outside, between the 4 × 4 in feet; never tilt it."
P = [B("body", "Inverter cabinet", "Cabinet", (BW, BH, BD), (0, FH + BH / 2, 0), "sol_body", P5, r=6),
     EX("door", "Front door", "Cabinet", rrect(BW - 50, BH - 70, 8, 0, FH + BH / 2), 4, (0, 0, ZF5 + 2), "z", "sol_plate",
        "Front door (hinged on the left). Before opening the main enclosure: ESC 2 s, DC OFF, AC OFF, wait 60 s after the LEDs go out.", approx=True, bevel=1.5),
     B("logo_sun", "Solectria logo", "Cabinet", (60, 60, 1), (-140, FH + 1420, ZF5 + 4.5), "sol_logo", "Solectria Renewables logo.", approx=True, edges=False),
     B("logo_txt", "Solectria logo", "Cabinet", (300, 50, 1), (60, FH + 1420, ZF5 + 4.5), "sol_logo", "Solectria Renewables logo.", approx=True, edges=False),
     EX("hmi", "LCD, keypad & LEDs", "Cabinet", rrect(90, 250, 6, -358, FH + 1000), 6, (0, 0, ZF5 + 7), "z", "bezel",
        "SolrenView gateway HMI: LCD, keypad (hold ESC 2 s to stop the output) and LEDs - Power (green), Ground Fault (yellow), Error (red).", approx=True, bevel=1),
     B("hmi_lcd", "LCD, keypad & LEDs", "Cabinet", (66, 46, 1.2), (-358, FH + 1080, ZF5 + 10.6), "lcd", "LCD: messages, PAC and EAC.", approx=True, edges=False),
     B("nameplate", "Nameplate", "Cabinet", (70, 120, 0.8), (-358, FH + 790, ZF5 + 4.4), "label", "Nameplate: model, serial, ratings.", approx=True, edges=False),
     B("flag", "Label", "Cabinet", (60, 40, 0.8), (40, FH + 590, ZF5 + 4.4), "label", "Warning label.", approx=True, edges=False),
     B("lock", "Door lock", "Cabinet", (24, 70, 12), (BW / 2 - 60, FH + 770, ZF5 + 10), "lock", "Door handle / key lock.", approx=True, r=3)]
for i, (col, lbl, d) in enumerate((("led_green", "Power", "powered, able to feed the grid"), ("led_yellow", "Ground Fault", "PV array ground fault - DO NOT TOUCH"),
                                   ("led_red", "Error", "not producing - error or fault"))):
    P.append(led(f"led{i}", f"{lbl} LED", "Cabinet", (-380 + i * 22, FH + 920, ZF5 + 10.6), col, f"{lbl} LED: {d}.", d=9))
for i in range(4):
    P.append(LA(f"key{i}", "Keypad", "Cabinet", [(0, 0), (8, 0), (8, 3), (6.5, 4.5), (0, 4.6)], (-385 + i * 18, FH + 1010, ZF5 + 10), "z", "key",
                "Keypad - hold ESC for 2 s to disable the power output.", approx=True, edges=False))
LOUV = "Cooling air intake louver with insect screens (16 Phillips screws). Clean it on the PM schedule - blocked louvers cause overheating and derating."
P += [B("louv", "Air intake louver", "Cabinet", (600, 293, 8), (41, FH + 1049, ZF5 + 6), "louver", LOUV, approx=True, r=4),
      G("louv_s", "Air intake louver", "Cabinet", (570, 7, 6), (1, 13, 1), (0, 20, 0), (41, FH + 1049, ZF5 + 10.5), "slot", LOUV),
      B("exh", "Exhaust louver", "Cabinet", (508, 243, 8), (0, FH + 584, -ZF5 - 4), "louver",
        "Exhaust air output (rear). Keep at least 8 in (12 in recommended) behind the cabinet.", approx=True, r=4),
      G("exh_s", "Exhaust louver", "Cabinet", (8, 225, 6), (22, 1, 1), (22, 0, 0), (0, FH + 584, -ZF5 - 8.5), "slot", "Exhaust air output (rear)."),
      C("air", "Communications / SolrenView AIR", "Cabinet", 22, 70, (BW / 2 - 90, TOP + 35, -ZF5 + 90), "y", "knob",
        "Communications port / SolrenView AIR antenna (top, rear right).", approx=True),
      B("air_base", "Communications / SolrenView AIR", "Cabinet", (60, 14, 60), (BW / 2 - 90, TOP + 7, -ZF5 + 90), "gland", "Communications entry.", approx=True)]
# feet: 4 × 4 in angles, holes Φ0.563 in on a 32.1 × 30 in pattern
FT = "Mounting foot: Φ0.563 in holes on a 32.1 × 30 in pattern (Fig 3.3). Four ½ in grade 5 / 8 or stainless bolts. Keep the 4 in space between the feet clear (exhaust)."
for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    x, z = sx * 32.1 * IN / 2, sz * 30 * IN / 2
    P += [B(f"foot{k}", "Mounting foot", "Cabinet", (4 * IN, FH, 4 * IN), (x, FH / 2, sz * (BD / 2 - 2 * IN)), "sol_side", FT, approx=True),
          B(f"footp{k}", "Mounting foot", "Cabinet", (4 * IN, 6, 5 * IN), (x, 3, z), "sol_side", FT, approx=True),
          C(f"footh{k}", "Mounting foot", "Cabinet", 0.563 * IN, 7, (x, 3.5, z), "y", "slot", FT, approx=True, edges=False)]
# side disconnect enclosures (AC left, DC right) with red handles
for side, sx, w, y0, y1, nm, info in (("ac", -1, 7.5 * IN, FH + 186, TOP - 107, "AC disconnect",
                                      "AC disconnect enclosure (left): fused AC disconnect - fuse table 7.1 (600 Vac fuses of the same type only). Isolate at the point of interconnection before opening."),
                                     ("dc", 1, 8 * IN, FH + 186, TOP - 25, "DC disconnect",
                                      "DC disconnect enclosure (right): DC switch, GFDI fuse (F3, Bussmann KLM-2 2 A), Type 2 DC SPD and the optional sub-combiner. The array side stays live in daylight.")):
    x = sx * (BW / 2 + w / 2)
    P += [B(f"{side}_box", nm, nm + " enclosure", (w, y1 - y0, 580), (x, (y0 + y1) / 2, -BD / 2 + 290), "sol_side", info, approx=True, r=4),
          LA(f"{side}_hb", nm + " handle", nm + " enclosure", [(0, 0), (40, 0), (40, 8 * sx), (34, 12 * sx), (0, 12 * sx)], (sx * (BW / 2 + w), FH + 1034, 150), "x",
             "handle_red", nm + " handle - turn OFF to isolate; lockable.", approx=True, edges=False),
          B(f"{side}_hh", nm + " handle", nm + " enclosure", (22, 110, 22), (sx * (BW / 2 + w + 22), FH + 1034, 150), "handle_red", nm + " handle.", approx=True, r=4)]
# clearances
P += [B("clr_back", "Clearance behind", "Clearances", (BW, BH, 203), (0, FH + BH / 2, -ZF5 - 101.5), "clear", "At least 8 in (200 mm) behind - 12 in recommended (p.10).",
        opt="clear"),
      B("clr_top", "Clearance above", "Clearances", (BW, 305, BD), (0, TOP + 152.5, 0), "clear", "At least 12 in (300 mm) above.", opt="clear"),
      B("clr_door", "Door swing", "Clearances", (BW, BH, 35 * IN), (0, FH + BH / 2, ZF5 + 35 * IN / 2), "clear",
        "Door swing: 35 in in front (Fig 3.3) - all doors must open fully.", opt="clear")]
MODELS3D.append({
    "id": "sol-pvi50100", "brand": "sol", "models": ["pvi50100"], "title": "Solectria PVI 50KW-100KW (central inverter)",
    "summary": "Floor-standing cabinet with the HMI, intake and exhaust louvers, AC and DC disconnect enclosures, red handles and the 4 × 4 in feet.",
    "dims": [round(BW + 15.5 * IN), round(TOP), round(BD)],
    "envelope": {"min": [-BW / 2 - 7.5 * IN, 0, -BD / 2], "max": [BW / 2 + 8 * IN, TOP, BD / 2]},
    "weight": "50-60 kW 1,450 lb (658 kg) · 75-100 kW 1,875 lb (850 kg)",
    "facts": [["Anchoring", "Four ½ in grade 5 / 8 or stainless bolts on a 32.1 × 30 in hole pattern (Φ0.563 in)"],
              ["Clearances", "≥ 8 in behind (12 in rec.) · ≥ 12 in above · 35 in door swing · 4 in clear under the cabinet"],
              ["Lifting", "Forklift from the front or back, forks 27 in outside; never tilt"]],
    "notes": ["Only the foot pattern, the 24 in depth and the door swing are dimensioned in the manual (Fig 3.3); width (≈ 35.5 in body) and height (≈ 70 in) are scaled from the renders - check drawing DOCR-070190.",
              "Disconnect enclosure sizes, louvers, HMI and handle positions are scaled from Figs 1.2/1.3.",
              "Colours follow the renders (light grey cabinet, darker side enclosures, red handles)."],
    "sources": [S("sol_50100", "1 Introduction", 8, "Figures 1.2/1.3"), S("sol_50100", "3.3 Mounting", 13, "Fig. 3.3"),
                S("sol_50100", "2.1 Clearance Requirements", 10)],
    "options": [OPT("clear", "Clearances")],
    "parts": P,
})

# ================================================================================================ SolarEdge Home Wave (HD-Wave) single phase
# Datasheet DS-000153-NAM (p.1 photo, p.2 table): with Safety Switch 17.7 × 14.6 × 6.8 in (3-7.6 kW) and 21.06 × 14.6 × 7.3 in
# (10-11.4 kW). Inverter / Safety Switch split and the knob, screws and logo positions scaled from the product photo.
HW_W = 14.6 * IN
SIZES = {"s": (17.7 * IN, 286, 6.8 * IN), "b": (21.06 * IN, 361, 7.3 * IN)}
INV_I = "Inverter (SetApp): commissioning over its Wi-Fi with SetApp - switch the P/1/0 switch to P for 2 s. 99% CEC, 480 Vdc max."
SS_I = ("Safety Switch (DC disconnect + wiring compartment): turn the inverter switch to 0 and wait until VDC < 50 V, then switch the Safety Switch OFF before opening covers. "
        "Conduit 1 in max; AC and DC 14-6 AWG (14-4 AWG AC on 10-11.4 kW).")
P = []
for sz, tag in (("s", {"hide": "big"}), ("b", {"opt": "big"})):
    H, HI, D = SIZES[sz]
    HS = H - HI - 4
    zc = 4
    P += [B(f"inv_{sz}", "Inverter", "Inverter", (HW_W, HI, D - 8), (0, HS + 4 + HI / 2, zc), "se_body", INV_I, r=14, **tag),
          B(f"ss_{sz}", "Safety Switch", "Safety Switch", (HW_W, HS, D - 8), (0, HS / 2, zc), "se_body", SS_I, r=12, **tag),
          B(f"br_{sz}", "Mounting bracket", "Mounting", (HW_W - 80, HI - 60, 8), (0, HS + 4 + HI / 2, -D / 2 + 4), "se_bracket", "Mounting bracket (behind the inverter).",
            approx=True, **tag)]
    zf = zc + (D - 8) / 2
    for k, (sx, fy) in enumerate(((-1, 0.94), (1, 0.94), (-1, 0.5), (1, 0.5), (-1, 0.07), (1, 0.07))):
        P.append(screw(f"is_{sz}{k}", (sx * (HW_W / 2 - 16), HS + 4 + HI * fy, zf), "z", "Inverter", "Inverter", "Inverter cover screw.", **tag))
    for k, (sx, fy) in enumerate(((-1, 0.86), (1, 0.86), (-1, 0.12), (1, 0.12))):
        P.append(screw(f"ss_s_{sz}{k}", (sx * (HW_W / 2 - 16), HS * fy, zf), "z", "Safety Switch", "Safety Switch", "Safety Switch cover screw.", **tag))
    ly = HS + 4 + 24
    P += [B(f"lg1_{sz}", "SolarEdge logo", "Inverter", (40, 9, 0.6), (-HW_W / 2 + 46, ly, zf + 0.3), "se_ink", "solaredge logo.", approx=True, edges=False, **tag),
          B(f"lg2_{sz}", "SolarEdge logo", "Inverter", (20, 9, 0.6), (-HW_W / 2 + 76, ly, zf + 0.3), "se_red", "solaredge logo.", approx=True, edges=False, **tag),
          B(f"lg3_{sz}", "HD-Wave logo", "Inverter", (40, 8, 0.6), (-HW_W / 2 + 118, ly, zf + 0.3), "se_teal", "HD-Wave logo.", approx=True, edges=False, **tag)]
    ky = HS * 0.46
    P += [C(f"knob_base_{sz}", "Safety Switch handle", "Safety Switch", 72, 4, (0, ky, zf + 2), "z", "se_ink", SS_I, approx=True, edges=False, **tag),
          C(f"knob_{sz}", "Safety Switch handle", "Safety Switch", 58, 18, (0, ky, zf + 13), "z", "knob", SS_I, approx=True, **tag),
          B(f"knob_bar_{sz}", "Safety Switch handle", "Safety Switch", (14, 50, 12), (0, ky, zf + 27), "knob", SS_I, approx=True, r=3, **tag)]
    for k, x in enumerate((-123, -64)):
        P.append(LA(f"gl_{sz}{k}", "Cable gland", "Safety Switch", [(0, 0), (12, 0), (12, -8), (9, -12), (9, -20), (0, -20)], (x, 0, zc + 10), "y", "gland",
                    "Cable gland / conduit entry on the bottom of the Safety Switch.", approx=True, **tag))
    for k, x in enumerate((40, 110)):
        P += ko(f"ko_{sz}{k}", "Conduit knock-out", "Safety Switch", (x, -3, zc + 10), KO1, "y", -1, "Conduit entry, 1 in max (datasheet).", **tag)
MODELS3D.append({
    "id": "se-homewave", "brand": "se", "models": ["se1"], "title": "SolarEdge Home Wave (HD-Wave) single phase with SetApp",
    "summary": "Inverter over its Safety Switch, both sizes: 3-7.6 kW (17.7 in tall) and 10-11.4 kW (21.06 in) - knob, screws, glands and bracket.",
    "dims": [round(HW_W), round(17.7 * IN), round(6.8 * IN)], "envelope": {"min": [-HW_W / 2, 0, -6.8 * IN / 2], "max": [HW_W / 2, 17.7 * IN, 6.8 * IN / 2]},
    "weight": "See the datasheet table for the exact model",
    "facts": [["Sizes", "3-7.6 kW: 17.7 × 14.6 × 6.8 in · 10-11.4 kW: 21.06 × 14.6 × 7.3 in (8.2 in deep on SE11400H-USxxxBxx5)"],
              ["Conduit / wire", "1 in max · AC 14-6 AWG (14-4 on 10-11.4 kW) · DC 1-2 strings (1-3), 14-6 AWG"],
              ["Shut down first", "P/1/0 switch to 0, wait for VDC < 50 V, then Safety Switch OFF"]],
    "notes": ["Overall sizes are from the datasheet; the inverter / Safety Switch split, knob, screws, logo and gland positions are scaled from its product photo.",
              "The P/1/0 switch and LEDs aren't shown - their positions aren't in the datasheet."],
    "sources": [S("se_wave", "Datasheet", 1), S("se_wave", "Datasheet", 2)],
    "options": [OPT("big", "10-11.4 kW size")],
    "parts": P,
})

# ================================================================================================ SolarEdge Synergy: clearances (app note)
_syn = next(m for m in MODELS3D if m["id"] == "se-synergy")
_SW, _SH, _UD = TOT_W, TOT_H, UD
_syn["parts"] += [
    B("clr_top", "Clearance above", "Clearances", (_SW, 400, _UD), (0, _SH + 200, 0), "clear", "At least 40 cm (16 in) above each unit (clearance app note, p.3).", opt="clear"),
    B("clr_bot", "Clearance below", "Clearances", (_SW, 400, _UD), (0, -200, 0), "clear",
      "At least 40 cm (16 in) below. A new Synergy replacing an old one may use 20 cm if there's no heat source below (p.4).", opt="clear"),
    B("clr_l", "Clearance to a side wall", "Clearances", (100, _SH, _UD), (-_SW / 2 - 50, _SH / 2, 0), "clear",
      "At least 10 cm (4 in) to a side wall. Between inverters side by side: 5 cm (2 in), 20 cm (8 in) where the annual average high is 25 °C or more.", opt="clear"),
    B("clr_r", "Clearance to a side wall", "Clearances", (100, _SH, _UD), (_SW / 2 + 50, _SH / 2, 0), "clear",
      "At least 10 cm (4 in) to a side wall. Diagonal offset between Synergy units: 36.5 cm (14.3 in), 51.5 cm (20.3 in) in hot climates.", opt="clear"),
]
_syn["options"].append(OPT("clear", "Clearances"))
_syn["sources"].append(S("se_clear", "Clearance guidelines", 3))
_syn["facts"].append(["Clearances", "40 cm above and below · 10 cm to side walls · 5 cm between units (20 cm in hot climates)"])
