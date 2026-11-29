# ================================================================ 3D MODELS
# Exec'd by build_pack.py (shares S, W). Each model is a list of simple parts (boxes and cylinders) placed from the
# manuals' dimension drawings. Units are MILLIMETRES here (easy to check against the drawings); the viewer converts to
# metres. Axes: X to the right (facing the front), Y up, Z toward the viewer (front face at +Z). Origin = bottom centre
# of the inverter body. `approx` marks a size or position scaled from a drawing or assumed - the viewer says so.
#
# Part:  id, name, grp, shape box|cyl, size [w, h, d] (box) or [dia, length] (cyl, along `axis` x|y|z), at [x, y, z]
#        (centre), mat, info, approx, opt (list - shown only when every listed option is on), hide (hidden when that
#        option is on), r (box corner radius), frame "world" (not moved by a tilt option).
# Option: id, label, kind show|explode|tilt, default, note.

MODELS3D = []
MAT3D = {  # name: [hex colour, metalness, roughness, opacity]
    "body": ["#D3D8DD", 0.15, 0.5, 1], "cover": ["#E0E4E8", 0.12, 0.45, 1], "band": ["#3A4652", 0.10, 0.55, 1],
    "band2": ["#4A5866", 0.10, 0.6, 1], "bezel": ["#1C232B", 0.05, 0.5, 1], "lcd": ["#16404F", 0.00, 0.2, 1],
    "key": ["#58636E", 0.10, 0.5, 1], "fan": ["#22272C", 0.10, 0.7, 1], "frame": ["#7D868F", 0.25, 0.45, 1],
    "knob": ["#1B1D20", 0.05, 0.6, 1], "plate": ["#9CA5AE", 0.20, 0.5, 1], "bracket": ["#8C959E", 0.35, 0.4, 1],
    "gland": ["#626C76", 0.15, 0.6, 1], "ko": ["#3E464E", 0.15, 0.6, 1], "grille": ["#4A535C", 0.15, 0.6, 1],
    "fuse": ["#E9E4D8", 0.00, 0.7, 1], "term": ["#5C6670", 0.10, 0.6, 1], "board": ["#2F6B4F", 0.05, 0.6, 1],
    "spd": ["#EDEDED", 0.00, 0.6, 1], "copper": ["#B87333", 0.40, 0.35, 1], "shade": ["#E7E9EB", 0.12, 0.5, 1],
    "rack": ["#A7AFB6", 0.30, 0.45, 1], "ballast": ["#A8A59C", 0.00, 0.95, 1], "lock": ["#C7CCD1", 0.40, 0.3, 1],
    "clear": ["#38BDF8", 0.00, 1.0, 0.16], "surface": ["#F59E0B", 0.00, 1.0, 0.14], "cable": ["#3A4148", 0.05, 0.75, 1],
    "se_body": ["#DADDE0", 0.15, 0.45, 1], "se_rib": ["#C3C8CD", 0.15, 0.5, 1], "se_mgr": ["#CDD2D6", 0.15, 0.5, 1],
    "wifi": ["#2B3238", 0.05, 0.6, 1],
    "led_green": ["#2BD46B", 0.00, 0.3, 1], "led_red": ["#FF3B3B", 0.00, 0.3, 1], "led_yellow": ["#FFC233", 0.00, 0.3, 1],
    "led_blue": ["#3BA3FF", 0.00, 0.3, 1],
}


def B(id, name, grp, size, at, mat, info="", **kw):
    return {"id": id, "name": name, "grp": grp, "shape": "box", "size": list(size), "at": list(at), "mat": mat, "info": info, **kw}


def C(id, name, grp, dia, length, at, axis, mat, info="", **kw):
    return {"id": id, "name": name, "grp": grp, "shape": "cyl", "size": [dia, length], "axis": axis, "at": list(at),
            "mat": mat, "info": info, **kw}


def OPT(id, label, kind="show", default=False, note=""):
    return {"id": id, "label": label, "kind": kind, "default": default, "note": note}


def SHELL(W, H, D, info, t=3):
    """Open-front wire-box shell shown instead of the solid box when the 'open' option is on."""
    zb = -D / 2
    kw = dict(opt="open")
    return [B("wbs_back", "Wire-box", "Wire-box", (W, H, t), (0, H / 2, zb + t / 2), "body", info, **kw),
            B("wbs_l", "Wire-box", "Wire-box", (t, H, D), (-W / 2 + t / 2, H / 2, 0), "body", info, **kw),
            B("wbs_r", "Wire-box", "Wire-box", (t, H, D), (W / 2 - t / 2, H / 2, 0), "body", info, **kw),
            B("wbs_t", "Wire-box", "Wire-box", (W, t, D), (0, H - t / 2, 0), "body", info, **kw),
            B("wbs_b", "Wire-box", "Wire-box", (W, t, D), (0, t / 2, 0), "body", info, **kw)]


# ------------------------------------------------------------------------------------------------ CPS SCA36/50/60KTL
# Fig 3-1 (p.23): 600 W × 1000 H × 260 D. Split power head / wire-box scaled from both views: 572 / 428 mm.
# Bracket holes Fig 3-6 (p.29); clearances Fig 3-3 (p.25); knock-outs Fig 3-20 (p.39); internals Fig 3-21 (p.40).
W6, H6, D6 = 600, 1000, 260
WB6 = 428                       # wire-box height (scaled)
ZF6, ZB6 = D6 / 2, -D6 / 2      # front / back faces
P = []
P += [
    B("ph", "Power head (main enclosure)", "Power head", (W6, H6 - WB6 - 2, D6), (0, WB6 + (H6 - WB6) / 2 + 1, 0), "body",
      "Main inverter enclosure: power electronics, LCD and keys. About 56 kg (123.5 lb) on its own - lift with a sling or the grab handles (p.31).", r=10),
    B("ph_cover", "Power head front cover", "Power head", (W6 - 16, 412, 4), (0, H6 - 8 - 206, ZF6 + 2), "cover",
      "Front cover of the main enclosure. Don't open it in the field - service is through the wire-box.", approx=True),
    B("band", "Display band", "Power head", (W6, 99, 6), (0, 530.5, ZF6 + 3), "band", "Display band: LCD, LED indicators and the four keys.", approx=True),
    B("band_logo", "Logo panel", "Power head", (161, 99, 7), (-W6 / 2 + 80.5, 530.5, ZF6 + 3.5), "band2", "Maker's logo panel (left of the display band).", approx=True),
    B("bezel", "LCD bezel", "Power head", (105, 82, 3), (143.5, 530, ZF6 + 7.5), "bezel", "LCD module with the four status LEDs on its left edge.", approx=True),
    B("lcd", "LCD screen", "Power head", (65, 62, 2), (159.5, 530, ZF6 + 9.5), "lcd",
      "LCD (Table 4-1, p.64): running data, fault codes and the setting menus. The meter-vs-LCD tolerances are in Table 6-11.", approx=True),
]
for i, (lbl, col, desc) in enumerate([("POWER", "led_green", "on = control panel energised"), ("RUN", "led_green", "on = grid-tied, flashing = derated"),
                                      ("GRID", "led_green", "on = grid normal, flashing = grid fault"), ("FAULT", "led_red", "on = fault, slow = alarm, fast = protective action")]):
    P.append(C(f"led_{lbl.lower()}", f"{lbl} LED", "Power head", 6, 3, (110, 553 - i * 15.3, ZF6 + 9.5), "z", col,
               f"{lbl} LED - {desc} (Table 4-1, p.64). Decode combinations on the LEDs tab.", approx=True))
for i, (k, desc) in enumerate([("ESC", "back / end / mute"), ("UP", "page up, +1"), ("DOWN", "page down, -1"), ("ENT", "confirm, enter setting mode")]):
    P.append(C(f"key_{k.lower()}", f"{k} key", "Power head", 15, 5, (240, 557 - i * 17.6, ZF6 + 6.5), "z", "key",
               f"{k} key: {desc} (Table 4-2, p.65). Order on the unit assumed top to bottom.", approx=True))
# 4 cooling fans on the left side, two trays of two (side view of Fig 3-1)
for t, yc in (("upper", 835), ("lower", 592)):
    P.append(B(f"fantray_{t}", f"Fan tray ({t})", "Power head", (10, 228, 96), (-W6 / 2 - 5, yc, ZB6 + 67), "frame",
               "External cooling-fan tray on the left side (2 fans). Keep the inlets clear; ExtFanErr → see the fan test guide.", approx=True))
for i, yc in enumerate((892, 773, 650, 530)):
    P.append(C(f"fan{i + 1}", f"Cooling fan {i + 1}", "Power head", 84, 8, (-W6 / 2 - 12, yc, ZB6 + 67), "x", "fan",
               f"Variable-speed cooling fan {i + 1} of 4, left side.", approx=True))
# wire-box
P += [
    B("wb", "Wire-box", "Wire-box", (W6, WB6, D6), (0, WB6 / 2, 0), "body",
      "Wire-box: all field wiring lands here - DC fuses, SPDs, AC terminals, comms. About 15 kg (33 lb) on its own.", r=10, hide="open"),
    *SHELL(W6, WB6, D6, "Wire-box: all field wiring lands here - DC fuses, SPDs, AC terminals, comms. About 15 kg (33 lb) on its own."),
    B("wb_cover", "Wire-box front cover", "Wire-box", (W6 - 16, WB6 - 16, 4), (0, WB6 / 2, ZF6 + 2), "cover",
      "Wire-box cover. Before opening: all AC and DC sources off and wait at least 5 minutes.", hide="open"),
    B("dc_sw_plate", "DC switch base", "Wire-box", (6, 72, 72), (-W6 / 2 - 3, 288, -54), "plate", "DC switch mounting plate (left side).", approx=True),
    C("dc_sw", "DC switch", "Wire-box", 50, 14, (-W6 / 2 - 13, 288, -54), "x", "knob",
      "DC switch (left side of the wire-box): disconnects the PV input. Open it only when the MPPT current is below 30 A - see the safe-shutdown guide.", approx=True),
    B("dc_sw_bar", "DC switch handle", "Wire-box", (12, 58, 16), (-W6 / 2 - 26, 288, -54), "knob", "DC switch handle.", approx=True),
    B("ac_sw_plate", "AC switch base", "Wire-box", (6, 72, 72), (W6 / 2 + 3, 288, -54), "plate", "AC switch mounting plate (right side).", approx=True),
    C("ac_sw", "AC switch", "Wire-box", 50, 14, (W6 / 2 + 13, 288, -54), "x", "knob",
      "AC switch (right side of the wire-box): disconnects the inverter from the grid. Depth position assumed to mirror the DC switch.", approx=True),
    B("ac_sw_bar", "AC switch handle", "Wire-box", (12, 58, 16), (W6 / 2 + 26, 288, -54), "knob", "AC switch handle.", approx=True),
    B("gp_dc", "DC gland plate", "Wire-box", (240, 4, 60), (-W6 / 2 + 228, -2, 45), "gland",
      "Removable gland plate for the DC knock-outs - swap it for custom 2 in or 2-1/2 in conduit (later models may not have it).", approx=True),
    B("gp_ac", "AC gland plate", "Wire-box", (100, 4, 90), (W6 / 2 - 110, -2, -57), "gland", "Removable gland plate for the AC knock-out.", approx=True),
]
for i, xl in enumerate((150, 228, 306)):
    P.append(C(f"ko_dc{i + 1}", f"DC knock-out {i + 1}", "Wire-box", 50.3, 3, (-W6 / 2 + xl, -5, 45), "y", "ko",
               f"DC input knock-out {i + 1} of 3: 1-1/2 in trade size (1.98 in dia), {xl} mm from the left edge (Fig 3-20, p.39).", approx=True))
for i, xl in enumerate((415, 453)):
    P.append(C(f"ko_com{i + 1}", f"Comm knock-out {i + 1}", "Wire-box", 28.2, 3, (-W6 / 2 + xl, -5, 52), "y", "ko",
               f"Communication knock-out: 3/4 in trade size (1.11 in dia), {xl} mm from the left edge. Two more are on the right side.", approx=True))
P.append(C("ko_ac", "AC knock-out", "Wire-box", 50.3, 3, (-W6 / 2 + 490, -5, -57), "y", "ko",
           "AC output knock-out: 1-1/2 in trade size, 490 mm from the left edge, 73 mm from the back. A second one is on the right side.", approx=True))
for i, xl in enumerate((51, 68)):
    P.append(C(f"gnd{i + 1}", f"External ground point {i + 1}", "Wire-box", 9, 8, (-W6 / 2 + xl, -4, -102), "y", "copper",
               "External ground connection point (M6) on the bottom of the wire-box.", approx=True))
# internals (cover off) - Fig 3-21 Standard wire-box, proportions mapped onto the 600 × 428 box
fx = lambda f: -W6 / 2 + f * W6
fy = lambda f: WB6 - f * WB6
for c, (x0, x1, n0) in enumerate(((0.107, 0.233, 0), (0.442, 0.628, 8))):
    n = 8 if c == 0 else 7
    for k in range(n):
        y = fy(0.07 + k * 0.052)
        P.append(B(f"fuse{n0 + k + 1}", f"DC fuse holder {n0 + k + 1}", "Wire-box", ((x1 - x0) * W6 * 0.9, 16, 34), ((fx(x0) + fx(x1)) / 2, y, ZB6 + 45),
                   "fuse", "DC input fuse holder / terminal (positive) - 15 inputs, 5 per MPPT. Torque 3.0 N·m (26 in-lb). Open only at zero current.",
                   opt="open", approx=True))
P += [B(f"spd{k + 1}", f"DC SPD module {k + 1}", "Wire-box", (32, 66, 50), (fx(0.09 + k * 0.055), fy(0.70), ZB6 + 40), "spd",
        "DC surge protective device (Type II, plug-in). Replace when its window shows the failed colour.", opt="open", approx=True) for k in range(4)]
P += [
    B("gnd_int1", "Internal ground terminal", "Wire-box", (20, 50, 30), (fx(0.31), fy(0.71), ZB6 + 30), "copper", "Internal ground terminal (PE).", opt="open", approx=True),
    B("gnd_int2", "Internal ground terminal (AC)", "Wire-box", (40, 14, 30), (fx(0.85), fy(0.51), ZB6 + 30), "copper", "Internal ground terminal next to the AC block.", opt="open", approx=True),
    B("ac_term", "AC output terminal block", "Wire-box", (138, 56, 44), (fx(0.815), fy(0.365), ZB6 + 42), "term",
      "AC output terminal block (L1, L2, L3, N). Torque per Table 3-x: 14 N·m class terminals - check the label.", opt="open", approx=True),
]
# bracket (Fig 3-6 hole rows at 864 / 399 / 274 mm above the inverter bottom, columns at 0 and ±250)
P += [
    B("br_top", "Mounting bracket - upper rail", "Mounting", (560, 70, 28), (0, 864, ZB6 - 14), "bracket",
      "Upper bracket rail: 3 anchor holes (Φ10, 250 mm apart). Wall: M8 expansion anchors + M8×25 bolts; racking: M8×25 bolts + nuts (not supplied).", approx=True),
    B("br_mid", "Mounting bracket - spine", "Mounting", (70, 420, 28), (0, 620, ZB6 - 14), "bracket", "Bracket spine (shape simplified).", approx=True),
    B("br_low", "Mounting bracket - lower frame", "Mounting", (560, 165, 28), (0, 330, ZB6 - 14), "bracket",
      "Lower bracket frame: holes at 399 mm (3) and 274 mm (2) above the inverter bottom (Fig 3-6). The bracket stands the inverter 28 mm off the wall.", approx=True),
]
# accessories
SH_T, SH_H, SH_W = 2.5, 648, 609
SH_Z = ZB6 + 276 - SH_T / 2           # front panel: 276 mm from the back at the top (datasheet side view)
SH_Y0 = H6 + SH_T - SH_H              # bottom edge of the cover
win = (54.5, 232.5, 471, 589)         # window around the LCD
SH_INFO = ("Shade cover SHADE-50/60-US: 609 × 648 mm front, 276 mm deep at the top, 338.4 mm at the bottom; four fasteners. "
           "Optional on vertical installs, REQUIRED on tilted installs in sun. Window aligned to the LCD here - the datasheet drawing places it about 5 cm lower.")
P += [
    B("sh_l", "Shade cover", "Shade cover", (win[0] + SH_W / 2, SH_H, SH_T), ((-SH_W / 2 + win[0]) / 2, SH_Y0 + SH_H / 2, SH_Z), "shade", SH_INFO, opt="shade", approx=True),
    B("sh_r", "Shade cover", "Shade cover", (SH_W / 2 - win[1], SH_H, SH_T), ((SH_W / 2 + win[1]) / 2, SH_Y0 + SH_H / 2, SH_Z), "shade", SH_INFO, opt="shade", approx=True),
    B("sh_t", "Shade cover", "Shade cover", (win[1] - win[0], SH_Y0 + SH_H - win[3], SH_T), ((win[0] + win[1]) / 2, (win[3] + SH_Y0 + SH_H) / 2, SH_Z), "shade", SH_INFO, opt="shade", approx=True),
    B("sh_b", "Shade cover", "Shade cover", (win[1] - win[0], win[2] - SH_Y0, SH_T), ((win[0] + win[1]) / 2, (SH_Y0 + win[2]) / 2, SH_Z), "shade", SH_INFO, opt="shade", approx=True),
    B("sh_top", "Shade cover top flange", "Shade cover", (SH_W, SH_T, 276), (0, H6 + SH_T / 2, ZB6 + 138), "shade", SH_INFO, opt="shade", approx=True),
    B("sh_bot", "Shade cover lower bracket", "Shade cover", (SH_W, SH_T, 338.4), (0, SH_Y0 + 30, SH_Z - 169.2), "shade", SH_INFO, opt="shade", approx=True),
]
DISC_INFO = ("Disconnect cover (kit of 2, one key fits all): 6.42 × 3.66 × 1.68 in (163 × 93 × 43 mm), stainless screws, keyed lock. "
             "Hides the switch from passers-by on public sites - check with the AHJ.")
for side, sx in (("dc", -1), ("ac", 1)):
    P.append(B(f"dcov_{side}", f"{side.upper()} disconnect cover", "Disconnect covers", (43, 93, 163), (sx * (W6 / 2 + 21.5), 288, -48), "shade", DISC_INFO, opt="disc"))
    P.append(C(f"dlock_{side}", f"{side.upper()} cover lock", "Disconnect covers", 22, 6, (sx * (W6 / 2 + 45), 288, -48 + 163 / 2 - 58), "x", "lock",
               "Keyed lock, 2.3 in (58 mm) from the cover end.", opt="disc", approx=True))
# clearances (Fig 3-3)
P += [
    B("clr_top", "Clearance above", "Clearances", (W6, 300, D6), (0, H6 + 150, 0), "clear", "Keep at least 300 mm (11.8 in) clear above the inverter (Fig 3-3, p.25).", opt="clear"),
    B("clr_l", "Clearance left", "Clearances", (300, H6, D6), (-W6 / 2 - 150, H6 / 2, 0), "clear",
      "At least 300 mm (11.8 in) to a wall at the side; at least 500 mm (19.7 in) between two inverters - more above 45 °C ambient.", opt="clear"),
    B("clr_r", "Clearance right", "Clearances", (300, H6, D6), (W6 / 2 + 150, H6 / 2, 0), "clear",
      "At least 300 mm (11.8 in) to a wall at the side; at least 500 mm (19.7 in) between two inverters - more above 45 °C ambient.", opt="clear"),
    B("clr_bot", "Clearance below", "Clearances", (W6, 600, D6), (0, -300, 0), "clear",
      "About 600 mm (23.6 in) below is the minimum for a comfortable LCD height; it may be reduced to more than 300 mm (11.8 in) - allow for flooding or snow.", opt="clear"),
]
# SR-60 15° tilt rack. Only the 15° angle and the parts list are published, so the rack shape is illustrative.
# With "tilt" on, the viewer turns every non-"world" part about the X axis through PIV by -75° (the back ends up 15° from
# horizontal, front facing up) and lifts it by LIFT; "world" parts are placed as given. Rails ride with the inverter.
import math
TILT, LIFT = 75, 200
PIV = (0, 0, ZB6 - 28)                         # bottom edge of the bracket (wall side)
RAIL_Z, RAIL_Y0, RAIL_Y1 = ZB6 - 28 - 25, -20, 1020


def tilt_pt(y, z):
    """Object-frame (y, z) → world (y, z) after the tilt and lift."""
    a = math.radians(-TILT)
    yr, zr = y - PIV[1], z - PIV[2]
    return (yr * math.cos(a) - zr * math.sin(a) + PIV[1] + LIFT, yr * math.sin(a) + zr * math.cos(a) + PIV[2])


RK_INFO = ("SR-60 15° tilt racking kit: left and right rack, 2 ballast support frames, M6×18 ground screw, 6 M8×16 screws, 4 M8 flange nuts. "
           "Holds the inverter 15° from horizontal on a flat roof. The datasheet gives no dimensions - shape illustrative.")
(lo_y, lo_z), (hi_y, hi_z) = tilt_pt(RAIL_Y0, RAIL_Z), tilt_pt(RAIL_Y1, RAIL_Z)
lo_top, hi_top = lo_y - 25, hi_y - 25          # underside of the rails at each end
for side, sx in (("l", -1), ("r", 1)):
    P.append(B(f"rk_{side}", f"SR-60 {'left' if sx < 0 else 'right'} rack", "SR-60 rack", (50, RAIL_Y1 - RAIL_Y0, 50),
               (sx * 250, (RAIL_Y0 + RAIL_Y1) / 2, RAIL_Z), "rack", RK_INFO, opt="rack", approx=True))
    P.append(B(f"rk_leg_lo_{side}", "SR-60 rack leg", "SR-60 rack", (50, lo_top - 30, 50), (sx * 250, 30 + (lo_top - 30) / 2, lo_z), "rack",
               RK_INFO, opt="rack", approx=True, frame="world"))
    P.append(B(f"rk_leg_hi_{side}", "SR-60 rack leg", "SR-60 rack", (50, hi_top - 30, 50), (sx * 250, 30 + (hi_top - 30) / 2, hi_z), "rack",
               RK_INFO, opt="rack", approx=True, frame="world"))
for k, z in (("lo", lo_z), ("hi", hi_z)):
    P.append(B(f"rk_sf_{k}", "Ballast support frame", "SR-60 rack", (760, 30, 240), (0, 15, z), "rack",
               "Ballast support frame (2 per kit). Ballast blocks are NOT included - size them for the roof and wind load.", opt="rack", approx=True, frame="world"))
    for side, sx in (("l", -1), ("r", 1)):
        P.append(B(f"rk_bl_{k}{side}", "Ballast block (not supplied)", "SR-60 rack", (190, 90, 190), (sx * 120, 75, z), "ballast",
                   "Ballast block - not supplied; shown for scale only.", opt="rack", approx=True, frame="world"))

MODELS3D.append({
    "id": "cps-sca60", "brand": "cps", "models": ["sca"], "title": "CPS SCA36/50/60KTL-DO/US-480",
    "summary": "Power head + wire-box, brackets, knock-outs, shade cover, disconnect covers, SR-60 tilt rack and clearances.",
    "dims": [W6, H6, D6], "envelope": {"min": [-W6 / 2, 0, ZB6], "max": [W6 / 2, H6, ZF6]}, "weight": "Power head ≈ 56 kg (123.5 lb) · wire-box ≈ 15 kg (33 lb)",
    "facts": [["Mounting", "Vertical, or tilted back down to 15° from horizontal. Never leaning forward or upside down."],
              ["Shade cover", "Required when tilted ≤ 75° from horizontal outdoors (SSC-60ST / SHADE-50/60-US)."],
              ["Bracket stand-off", "28 mm (1.1 in) between the wall and the inverter back."],
              ["Knock-outs", "DC 3 × 1-1/2 in · AC 2 × 1-1/2 in · comms 4 × 3/4 in · 2 × M6 ground points"]],
    "notes": ["Overall size, bracket hole pattern, knock-out positions and clearances are from the manual's dimensioned figures.",
              "The power head / wire-box split (572 / 428 mm), LCD, LEDs, keys, fans and switches are scaled from Fig 3-1 (±10 mm).",
              "Wire-box internals follow Fig 3-21 (Standard wire-box, not to scale). The SR-60 rack shape is illustrative - only the 15° tilt is published."],
    "sources": [S("sca", "3.2.1 Dimensions", 23, "Figure 3-1"), S("sca", "3.2.3 Installation Space Requirement", 25, "Figure 3-3"),
                S("sca", "3.2.4 Mounting the Inverter onto the Bracket", 29, "Figure 3-6"), S("sca", "3.3.2 Wiring Boxes", 39, "Figure 3-20"),
                S("sca", "3.3.2 Wiring Boxes", 40, "Figure 3-21"), S("ds_shade", "Technical data", 2), S("ds_disc", "Mechanical drawings", 1),
                S("ds_rack", "Parts list", 1)],
    "options": [OPT("open", "Open wire-box"), OPT("explode", "Separate wire-box", "explode"), OPT("shade", "Shade cover"),
                OPT("disc", "Disconnect covers"), OPT("clear", "Clearances"),
                OPT("rack", "SR-60 15° tilt", "tilt", note="Tilted installs in direct sun need the shade cover.")],
    "explode": {"Wire-box": [0, -220, 0]},
    "tilt": {"deg": TILT, "pivot": list(PIV), "lift": LIFT},
    "parts": P,
})

# ------------------------------------------------------------------------------------------------ CPS SCA25KTL-DO-R
# Fig 3-1 (p.17): 400 W × 665 H × 200 D; power head 405 H, wire-box 260 H (datasheet). Knock-outs Fig 3-15 (p.28),
# internals Fig 3-16 (p.29), clearances Fig 3-3 (p.19), fan tray Fig 7-1 (p.107).
W2, H2, D2, WB2 = 400, 665, 200, 260
ZF2, ZB2 = D2 / 2, -D2 / 2
P = [
    B("ph", "Power head (main enclosure)", "Power head", (W2, H2 - WB2 - 2, D2), (0, WB2 + (H2 - WB2) / 2 + 1, 0), "body",
      "Main enclosure, 400 × 405 × 200 mm, about 22 kg (48.5 lb). LEDs only - status and settings are in the CPS Connect app.", r=12),
    B("ph_cover", "Power head front cover", "Power head", (W2 - 14, 290, 4), (0, H2 - 7 - 145, ZF2 + 2), "cover", "Front cover of the main enclosure.", approx=True),
    B("band", "Indicator band", "Power head", (W2, 69, 6), (0, H2 - 339.5, ZF2 + 3), "band", "Indicator band with the four status LEDs.", approx=True),
    B("band_logo", "Logo panel", "Power head", (123, 69, 7), (-W2 / 2 + 61.5, H2 - 339.5, ZF2 + 3.5), "band2", "Maker's logo panel.", approx=True),
    B("led_win", "LED window", "Power head", (93, 27, 3), (-W2 / 2 + 295.5, H2 - 338.5, ZF2 + 7.5), "bezel", "LED window: POWER, FAULT, GFCI/AFCI, RSD (Table 6-1, p.93).", approx=True),
    B("vent", "Top vent grate", "Power head", (300, 4, 120), (0, H2 + 2, -20), "grille",
      "Air vent grate - check it regularly and clean it with a soft brush or vacuum (p.106).", approx=True),
    B("fantray", "Fan tray", "Power head", (10, 86, 85), (-W2 / 2 - 5, H2 - 341, ZB2 + 42.5), "frame",
      "External fan tray, left side: 2 screws (No. 2 Phillips), tray screws 1.2 N·m (10.6 in-lb); fan screws 0.8-1 N·m (p.106).", approx=True),
    C("fan", "Cooling fan", "Power head", 70, 8, (-W2 / 2 - 11, H2 - 341, ZB2 + 42.5), "x", "fan", "External cooling fan on the fan tray.", approx=True),
]
for i, (lbl, col, desc) in enumerate([("POWER", "led_green", "working power"), ("FAULT", "led_red", "solid permanent fault · fast flash fault · slow flash warning"),
                                      ("GFCI/AFCI", "led_yellow", "solid AFCI protection · slow flash GFCI fault"),
                                      ("RSD", "led_green", "green grid checked · red grid not checked · off rapid shutdown / no power")]):
    P.append(C(f"led{i + 1}", f"{lbl} LED", "Power head", 6, 3, (-W2 / 2 + 262 + i * 22, H2 - 338.5, ZF2 + 9.5), "z", col,
               f"{lbl}: {desc} (Table 6-1, p.93). Colours other than RSD are illustrative.", approx=True))
P += [
    B("wb", "Wire-box", "Wire-box", (W2, WB2, D2), (0, WB2 / 2, 0), "body", "Wire-box, 400 × 260 × 200 mm, about 6 kg (13.2 lb).", r=12, hide="open"),
    *SHELL(W2, WB2, D2, "Wire-box, 400 × 260 × 200 mm, about 6 kg (13.2 lb)."),
    B("wb_cover", "Wire-box front cover", "Wire-box", (W2 - 14, WB2 - 14, 4), (0, WB2 / 2, ZF2 + 2), "cover",
      "Wire-box cover. Before opening: AC and DC off and wait for discharge.", hide="open"),
    C("dc_sw", "DC switch", "Wire-box", 48, 14, (-W2 / 2 - 9, 177, -44), "x", "knob",
      "DC switch (left side). Turn it OFF only when MPPT current is below 24 A - see the 25 kW safe-shutdown guide.", approx=True),
    B("dc_sw_bar", "DC switch handle", "Wire-box", (12, 54, 15), (-W2 / 2 - 22, 177, -44), "knob", "DC switch handle.", approx=True),
    C("ac_sw", "AC switch", "Wire-box", 48, 14, (W2 / 2 + 9, 177, -44), "x", "knob", "AC switch (right side). Position assumed to mirror the DC switch.", approx=True),
    B("ac_sw_bar", "AC switch handle", "Wire-box", (12, 54, 15), (W2 / 2 + 22, 177, -44), "knob", "AC switch handle.", approx=True),
    C("ko_dc", "DC knock-out", "Wire-box", 50.3, 3, (-W2 / 2 + 111, -5, 40), "y", "ko", "DC input knock-out, 1-1/2 in trade size, 111 mm from the left edge (Fig 3-15, p.28).", approx=True),
    C("ko_ac", "AC knock-out", "Wire-box", 50.3, 3, (-W2 / 2 + 308, -5, -28), "y", "ko", "AC output knock-out, 1-1/2 in trade size, 308 mm from the left edge. A second is on the right side.", approx=True),
    C("ko_c1", "Comm knock-out", "Wire-box", 28.2, 3, (-W2 / 2 + 283, -5, 52), "y", "ko", "Communication knock-out, 3/4 in, 283 mm from the left edge.", approx=True),
    C("ko_c2", "Comm knock-out", "Wire-box", 28.2, 3, (-W2 / 2 + 333, -5, 52), "y", "ko", "Communication knock-out, 3/4 in, 333 mm from the left edge.", approx=True),
    B("linkit", "Linkit port", "Wire-box", (73, 4, 30), (-W2 / 2 + 207, -2, 48), "gland", "Linkit port on the bottom of the wire-box.", approx=True),
    B("wifi", "Wi-Fi module", "Wire-box", (40, 60, 26), (-W2 / 2 + 207, -32, 48), "wifi",
      "Wi-Fi module (assumed to plug into the Linkit port - size assumed). Its 'WiFi SSID' label gives the CPLK-XXXXXXX network name for CPS Connect.", approx=True),
    C("vent_wb", "Vent", "Wire-box", 26, 6, (-W2 / 2 + 196, -4, -37), "y", "gland", "Wire-box breather vent.", approx=True),
    C("gnd_ext", "External ground point", "Wire-box", 9, 8, (-W2 / 2 + 51, -4, -62), "y", "copper", "External ground connection point (M6). PE torque 5.6 N·m (50 in-lb).", approx=True),
]
# internals, Fig 3-16 (mm from the wire-box's left / top edges)
fx2 = lambda mm: -W2 / 2 + mm
fy2 = lambda mm: WB2 - mm
for k in range(6):
    P.append(B(f"fuse{k + 1}", f"DC fuse holder {k + 1}", "Wire-box", (16, 56, 30), (fx2(36 + k * 19), fy2(80), ZB2 + 40), "fuse",
               "DC input fuse holder (positive side only). 15 A standard, 15 or 20 A accepted; torque 3.0 N·m (26.55 in-lb).", opt="open", approx=True))
P += [
    B("neg_bus", "DC negative terminal", "Wire-box", (74, 20, 26), (fx2(186), fy2(99), ZB2 + 38), "term", "DC input terminal (negative) busbar, 3.0 N·m.", opt="open", approx=True),
    B("comm_bd", "Communication board", "Wire-box", (150, 120, 3), (fx2(311), fy2(80), ZB2 + 18), "board", "Communication board: RS485 (Modbus / SunSpec) and the Wi-Fi link.", opt="open", approx=True),
    B("gnd_int", "Internal ground terminal", "Wire-box", (22, 18, 20), (fx2(167), fy2(158), ZB2 + 30), "copper", "Internal ground terminal (PE), 5.6 N·m.", opt="open", approx=True),
    B("rsd_tx", "RSD transmitter", "Wire-box", (37, 32, 30), (fx2(232), fy2(161), ZB2 + 40), "term",
      "Rapid-shutdown transmitter - needs AC to send the keep-alive; RSD LED off = shutdown executed.", opt="open", approx=True),
    B("ac_term", "AC output terminal block", "Wire-box", (95, 25, 34), (fx2(306), fy2(145), ZB2 + 52), "term",
      "AC output terminal block, #8-#2 AWG Cu/Al, 14 N·m (120 in-lb).", opt="open", approx=True),
    B("br_top", "Mounting bracket - upper rail", "Mounting", (360, 60, 25), (0, 641, ZB2 - 12.5), "bracket",
      "Mounting bracket: Φ10 holes, columns 290 mm apart (Fig 3-4, p.20). Shape simplified.", approx=True),
    B("br_low", "Mounting bracket - lower rail", "Mounting", (360, 110, 25), (0, 340, ZB2 - 12.5), "bracket", "Lower bracket rail (shape simplified).", approx=True),
    B("br_l", "Mounting bracket - side", "Mounting", (40, 250, 25), (-145, 500, ZB2 - 12.5), "bracket", "Bracket upright (shape simplified).", approx=True),
    B("br_r", "Mounting bracket - side", "Mounting", (40, 250, 25), (145, 500, ZB2 - 12.5), "bracket", "Bracket upright (shape simplified).", approx=True),
    B("clr_top", "Clearance above", "Clearances", (W2, 500, D2), (0, H2 + 250, 0), "clear", "At least 500 mm (19.7 in) above (Fig 3-3, p.19).", opt="clear"),
    B("clr_l", "Clearance left", "Clearances", (300, H2, D2), (-W2 / 2 - 150, H2 / 2, 0), "clear", "At least 300 mm (11.8 in) at the sides and between inverters.", opt="clear"),
    B("clr_r", "Clearance right", "Clearances", (300, H2, D2), (W2 / 2 + 150, H2 / 2, 0), "clear", "At least 300 mm (11.8 in) at the sides and between inverters.", opt="clear"),
    B("clr_bot", "Clearance below", "Clearances", (W2, 500, D2), (0, -250, 0), "clear",
      "Fig 3-3 prints '≥500mm (23.6 in.)' - the inch figure equals 600 mm. Allow more where flooding or snow is possible.", opt="clear"),
]
for side, sx in (("dc", -1), ("ac", 1)):
    P.append(B(f"dcov_{side}", f"{side.upper()} disconnect cover", "Disconnect covers", (43, 93, 163), (sx * (W2 / 2 + 21.5), 177, -18.5), "shade", DISC_INFO, opt="disc"))
    P.append(C(f"dlock_{side}", f"{side.upper()} cover lock", "Disconnect covers", 22, 6, (sx * (W2 / 2 + 45), 177, -18.5 + 163 / 2 - 58), "x", "lock",
               "Keyed lock.", opt="disc", approx=True))

MODELS3D.append({
    "id": "cps-sca25", "brand": "cps", "models": ["sca25"], "title": "CPS SCA25KTL-DO-R/US-480",
    "summary": "LED-only 25 kW unit: power head, wire-box with internals, fan tray, Wi-Fi module and clearances.",
    "dims": [W2, H2, D2], "envelope": {"min": [-W2 / 2, 0, ZB2], "max": [W2 / 2, H2, ZF2]}, "weight": "Power head ≈ 22 kg (48.5 lb) · wire-box ≈ 6 kg (13.2 lb)",
    "facts": [["Mounting", "15-90° from horizontal; shade cover SSC-25ST-2 required when tilted ≤ 75° outdoors."],
              ["Knock-outs", "DC 1 × 1-1/2 in · AC 2 × 1-1/2 in · comms 4 × 3/4 in · Linkit port · vent · M6 ground"],
              ["Torques", "Fuse holder / neg busbar 3.0 N·m · AC 14 N·m · PE 5.6 N·m"]],
    "notes": ["Overall size, the 405 / 260 mm split and knock-out positions are from the manual and datasheet.",
              "Indicator band, LEDs, switches, fan tray and wire-box internals are scaled from Figs 3-1, 3-16 and 7-1 (±10 mm).",
              "The Wi-Fi module's size and its place on the Linkit port are assumptions. The bracket shape is simplified."],
    "sources": [S("sca25", "3.2.1 Dimensions", 17, "Figure 3-1"), S("sca25", "3.2.3 Installation Space Requirement", 19, "Figure 3-3"),
                S("sca25", "3.4 Wire-box", 28, "Figure 3-15"), S("sca25", "3.4 Wire-box", 29, "Figure 3-16"),
                S("sca25", "7.1.3 Replace the Cooling Fans", 106), S("sca25", "9.1 Datasheet", 113), S("ds_disc", "Mechanical drawings", 1)],
    "options": [OPT("open", "Open wire-box"), OPT("explode", "Separate wire-box", "explode"), OPT("disc", "Disconnect covers"), OPT("clear", "Clearances")],
    "explode": {"Wire-box": [0, -180, 0]},
    "parts": P,
})

# ------------------------------------------------------------------------------------------------ SolarEdge Synergy
# International installation guide v1.9 Appendix D (p.65): 3 units + Synergy Manager, 1008 W × 1145 H, unit 272 D
# (304.7 incl. bracket). Unit 540 × 315 × 260 mm (AUS guide table). Manager size scaled from the drawing.
UW, UH, UD, GAP = 315, 540, 260, 31.5
TOT_W, TOT_H = 3 * UW + 2 * GAP, 1145
MW, MH, MD = 561, 316, 280
P = []
for u in range(3):
    x = -TOT_W / 2 + UW / 2 + u * (UW + GAP)
    tag = {"opt": "3u"} if u == 2 else {}
    nm = f"Synergy unit {u + 1}"
    P.append(B(f"u{u + 1}", nm, "Synergy units", (UW, UH, UD), (x, TOT_H - UH / 2, 0), "se_body",
               f"{nm}: 540 × 315 × 260 mm, about 45 kg. Each unit is an independent DC/AC stage with its own DC input; "
               "one unit can fault while the others keep producing.", r=14, **tag))
    for k in range(7):
        P.append(B(f"u{u + 1}_rib{k + 1}", nm, "Synergy units", (UW - 50, 6, 3), (x, TOT_H - 70 - k * 52, UD / 2 + 1.5), "se_rib",
                   f"{nm} front cover.", approx=True, **tag))
    for k, dx in enumerate((-95, -55, 30, 95)):
        P.append(C(f"u{u + 1}_c{k + 1}", f"{nm} connector", "Synergy units", 26 if k < 2 else 34, 70, (x + dx, TOT_H - UH - 35, 20), "y", "gland",
                   "DC / AC / comm cable glands and connectors on the bottom of the unit (positions illustrative).", approx=True, **tag))
    P.append(C(f"u{u + 1}_cab", "Unit cables", "Cables", 30, 160, (x + 95, TOT_H - UH - 150, 20), "y", "cable",
               "Cables from the unit down to the Synergy Manager (routing simplified).", opt=["cab", "3u"] if tag else "cab", approx=True))
mx = -TOT_W / 2 + MW / 2
P += [
    B("mgr", "Synergy Manager", "Synergy Manager", (MW, MH, MD), (mx, 26 + MH / 2, 0), "se_mgr",
      "Synergy Manager: DC disconnect (ON/OFF/P switch) and the terminals where the strings land - the units connect to it by cable. "
      "Size scaled from the drawing (≈ 561 × 316 × 280 mm).", r=12, approx=True),
    C("mgr_sw", "ON/OFF/P switch", "Synergy Manager", 56, 20, (mx + 18, 26 + MH - 93, MD / 2 + 10), "z", "knob",
      "ON/OFF/P switch: 0 = OFF. Switch to 0 and wait 5 minutes before opening any cover. P = pairing / SetApp access.", approx=True),
    B("mgr_led", "Status LEDs", "Synergy Manager", (36, 8, 3), (mx + 18, 26 + MH - 186, MD / 2 + 1.5), "bezel",
      "Status LEDs (green / blue / red) - decode them on the LEDs tab.", approx=True),
    C("mgr_l1", "LED green", "Synergy Manager", 5, 3, (mx + 6, 26 + MH - 186, MD / 2 + 4), "z", "led_green", "Green: production / pairing.", approx=True),
    C("mgr_l2", "LED blue", "Synergy Manager", 5, 3, (mx + 18, 26 + MH - 186, MD / 2 + 4), "z", "led_blue", "Blue: communication with the monitoring platform.", approx=True),
    C("mgr_l3", "LED red", "Synergy Manager", 5, 3, (mx + 30, 26 + MH - 186, MD / 2 + 4), "z", "led_red", "Red: error.", approx=True),
    B("mgr_feet", "Manager bottom glands", "Synergy Manager", (120, 26, 60), (mx + 60, 13, 0), "gland", "AC / DC conduit entries on the bottom of the Manager.", approx=True),
    C("cab_trunk", "Cable run to the Manager", "Cables", 44, UW * 2 + GAP, (-TOT_W / 2 + UW + GAP / 2, 26 + MH + 140, 20), "x", "cable",
      "Unit cables gathered and run to the Synergy Manager (routing simplified).", opt="cab", approx=True),
    C("cab_trunk3", "Cable run to the Manager", "Cables", 44, UW + GAP, (TOT_W / 2 - UW, 26 + MH + 140, 20), "x", "cable",
      "Unit cables gathered and run to the Synergy Manager (routing simplified).", opt=["cab", "3u"], approx=True),
    C("cab_drop", "Cable drop into the Manager", "Cables", 44, 140, (mx + 200, 26 + MH + 70, 20), "y", "cable", "Cables entering the top of the Manager.", opt="cab", approx=True),
    B("surface", "Required mounting surface", "Mounting", (TOT_W, TOT_H, 4), (0, TOT_H / 2, -UD / 2 - 46), "surface",
      "The wall or structure must be at least 100.8 × 114.5 cm (39.68 × 45 in) and carry 82 kg (2 units) or 114 kg (3 units) with brackets.", opt="wall"),
]
MODELS3D.append({
    "id": "se-synergy", "brand": "se", "models": ["sesyn"], "title": "SolarEdge three phase inverter with Synergy technology",
    "summary": "Two or three Synergy units over a Synergy Manager - the full wall layout.",
    "dims": [TOT_W, TOT_H, 304.7], "envelope": {"min": [-TOT_W / 2, 0, UD / 2 - 304.7], "max": [TOT_W / 2, TOT_H, UD / 2]}, "weight": "82 kg (2 units) / 114 kg (3 units) with brackets",
    "facts": [["Wall area", "At least 1008 × 1145 mm (39.68 × 45 in)"], ["Depth", "272 mm unit; 304.7 mm including the bracket"],
              ["Shut down first", "ON/OFF/P to 0, wait 5 minutes (VDC < 50 V) before opening covers"]],
    "notes": ["Some models ship with only two Synergy units - switch off 'Third unit' to see that layout.",
              "Drawn from the INTERNATIONAL guide (P/N SExxK-xxxxIxxxx) - North American SE50K-SE120KUS units follow the same layout, but check their datasheet.",
              "Unit size from the guide's spec table; the Manager size, connectors and cable routing are scaled or simplified from the drawing."],
    "sources": [S("se_syn_intl", "Appendix D: Mechanical Specifications", 65), S("se_syn_intl", "Mounting the Synergy Manager and Units", 27)],
    "options": [OPT("3u", "Third unit", default=True), OPT("cab", "Cables", default=True),
                OPT("wall", "Mounting area")],
    "parts": P,
})

# ---- integrity
for m in MODELS3D:
    assert set(m["models"]) <= {x["id"] for x in MODELS}, m["id"]
    for s in m["sources"]:
        assert s["doc"] in DOCS, (m["id"], s)
    opt_ids = {o["id"] for o in m["options"]}
    pids = set()
    for p in m["parts"]:
        assert p["id"] not in pids, (m["id"], p["id"]); pids.add(p["id"])
        assert p["mat"] in MAT3D, (m["id"], p["id"], p["mat"])
        o = p.get("opt")
        if isinstance(o, str): p["opt"] = o = [o]          # shown only when every listed option is on
        assert set(o or []) <= opt_ids and p.get("hide") in (None, *opt_ids), (m["id"], p["id"])
        assert p["shape"] in ("box", "cyl") and len(p["at"]) == 3, (m["id"], p["id"])
        assert all(v > 0 for v in p["size"]), (m["id"], p["id"], p["size"])
        p.setdefault("approx", False)
    for g in m.get("explode", {}):
        assert any(p["grp"] == g for p in m["parts"]), (m["id"], g)
MODELS3D = {"materials": MAT3D, "models": MODELS3D}
