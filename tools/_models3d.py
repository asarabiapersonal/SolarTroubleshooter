# ================================================================ 3D MODELS
# Exec'd by build_pack.py (shares S, W, DOCS, MODELS). Each model is a list of simple solids placed from the manuals'
# dimension drawings, with shapes and colours checked against the product photos in the same documents.
# Units are MILLIMETRES (easy to check against the drawings); the viewer converts to metres.
# Axes: X to the right (facing the front), Y up, Z toward the viewer (front face at +Z). Origin = bottom centre of
# the inverter body. `approx` marks a size or position scaled from a drawing or photo, or assumed.
#
# Part fields: id, name, grp, shape, at [x, y, z] (centre; lathe: centre of its base), mat, info, approx,
#   opt (list - shown only when every listed option is on), hide (hidden when that option is on), rot [deg x, y, z],
#   frame "world" (not moved by a tilt option), edges (draw outline edges; default on for larger solids).
# Shapes:
#   box   size [w, h, d], r (corner radius)
#   cyl   size [dia, length], axis x|y|z
#   ring  size [ring dia, tube dia], axis  (torus)
#   lathe prof [[radius, h], ...] turned about `axis` (h along +axis from `at`)
#   ext   pts [[u, v], ...] outline (axis z: u = x, v = y | axis x: u = z, v = y | axis y: u = x, v = z),
#         depth along the axis (centred on `at`), holes [[pts], ...], bevel (rounded edge, mm)
#   tube  path [[x, y, z], ...] (absolute), dia  - a smooth cable through the points
#   grid  size [w, h, d] of one element, n [nx, ny, nz], pitch [px, py, pz]  - repeated element (vent slots, fins)
# Option: id, label, kind show|explode|tilt, default, note.
import math

MODELS3D = []
MAT3D = {  # name: [hex colour, metalness, roughness, opacity]  - colours sampled from the product photos
    # CPS (datasheet / manual photos)
    "cover": ["#DCDEE0", 0.05, 0.38, 1], "chassis": ["#1F2225", 0.3, 0.55, 1], "band": ["#1C1D1F", 0.1, 0.35, 1],
    "logo": ["#B5B8BA", 0.1, 0.45, 1], "bezel": ["#0F1113", 0.1, 0.3, 1], "accent": ["#7DB62F", 0.05, 0.4, 1],
    "lcd": ["#2E3B40", 0.0, 0.12, 1], "key": ["#3A3F44", 0.2, 0.45, 1], "fan": ["#16181A", 0.1, 0.7, 1],
    "guard": ["#4A5056", 0.6, 0.4, 1], "screw": ["#6C737A", 0.75, 0.3, 1], "plug": ["#3A3D41", 0.0, 0.85, 1],
    "slot": ["#060708", 0.0, 0.9, 1], "plate": ["#D9DBDD", 0.05, 0.45, 1], "knob": ["#141618", 0.1, 0.5, 1],
    "alu": ["#C4C9CE", 0.7, 0.32, 1], "din": ["#AEB4BA", 0.8, 0.3, 1], "fuse": ["#F1F1EC", 0.0, 0.55, 1],
    "fuse_cap": ["#C8CACC", 0.0, 0.5, 1], "spd": ["#EDEDEA", 0.0, 0.55, 1], "spd_win": ["#3FAE49", 0.0, 0.35, 1],
    "term": ["#7E858C", 0.2, 0.5, 1], "clearcap": ["#D6E6EE", 0.0, 0.1, 0.45], "pcb": ["#1F8A4C", 0.1, 0.5, 1],
    "rj45": ["#C2C6CA", 0.8, 0.3, 1], "copper": ["#B87333", 0.85, 0.32, 1], "brass": ["#C9A34A", 0.85, 0.32, 1],
    "label": ["#F2F2EE", 0.0, 0.6, 1], "label_yel": ["#EDC232", 0.0, 0.55, 1], "bracket": ["#2B3035", 0.35, 0.5, 1],
    "shade": ["#D7D6D2", 0.05, 0.5, 1], "bumper": ["#2E3A31", 0.0, 0.7, 1], "rack": ["#A9B0B6", 0.6, 0.42, 1],
    "ballast": ["#A8A59C", 0.0, 0.95, 1], "lock": ["#C7CCD1", 0.85, 0.28, 1], "wifi": ["#24292E", 0.1, 0.5, 1],
    "rsd": ["#33383D", 0.1, 0.6, 1], "gland": ["#2E3236", 0.0, 0.7, 1],
    # SolarEdge (installation-guide photos)
    "se_body": ["#E3E4E6", 0.05, 0.42, 1], "se_rib": ["#EBECEE", 0.05, 0.38, 1], "se_gap": ["#B9BDC1", 0.05, 0.6, 1],
    "se_frame": ["#D9DBDE", 0.05, 0.45, 1], "se_plate": ["#C8CBD0", 0.1, 0.45, 1], "se_panel": ["#ECEDEF", 0.05, 0.35, 1],
    "mc4": ["#1A1C1E", 0.05, 0.55, 1], "cable": ["#1B1D1F", 0.05, 0.6, 1], "se_bracket": ["#9AA1A8", 0.6, 0.4, 1],
    # overlays and LEDs
    "clear": ["#38BDF8", 0.0, 1.0, 0.16], "surface": ["#F59E0B", 0.0, 1.0, 0.14],
    "led_green": ["#2BD46B", 0.0, 0.3, 1], "led_red": ["#FF3B3B", 0.0, 0.3, 1], "led_yellow": ["#FFC233", 0.0, 0.3, 1],
    "led_blue": ["#3BA3FF", 0.0, 0.3, 1],
}


# ---------------------------------------------------------------------------------------------- part helpers
def _p(id, name, grp, shape, at, mat, info, kw):
    return {"id": id, "name": name, "grp": grp, "shape": shape, "at": [round(v, 2) for v in at], "mat": mat, "info": info, **kw}


def B(id, name, grp, size, at, mat, info="", **kw):
    return _p(id, name, grp, "box", at, mat, info, {"size": list(size), **kw})


def C(id, name, grp, dia, length, at, axis, mat, info="", **kw):
    return _p(id, name, grp, "cyl", at, mat, info, {"size": [dia, length], "axis": axis, **kw})


def RG(id, name, grp, D, d, at, axis, mat, info="", **kw):
    return _p(id, name, grp, "ring", at, mat, info, {"size": [D, d], "axis": axis, **kw})


def LA(id, name, grp, prof, at, axis, mat, info="", **kw):
    return _p(id, name, grp, "lathe", at, mat, info, {"prof": [[round(r, 2), round(h, 2)] for r, h in prof], "axis": axis, **kw})


def EX(id, name, grp, pts, depth, at, axis, mat, info="", holes=None, bevel=0, **kw):
    q = lambda ps: [[round(u, 2), round(v, 2)] for u, v in ps]
    return _p(id, name, grp, "ext", at, mat, info, {"pts": q(pts), "depth": depth, "axis": axis,
                                                    "holes": [q(h) for h in (holes or [])], "bevel": bevel, **kw})


def TB(id, name, grp, path, dia, mat, info="", **kw):
    xs = [p[0] for p in path], [p[1] for p in path], [p[2] for p in path]
    at = [(min(a) + max(a)) / 2 for a in xs]
    return _p(id, name, grp, "tube", at, mat, info, {"path": [[round(v, 1) for v in p] for p in path], "dia": dia, **kw})


def G(id, name, grp, size, n, pitch, at, mat, info="", **kw):
    return _p(id, name, grp, "grid", at, mat, info, {"size": list(size), "n": list(n), "pitch": list(pitch), **kw})


def OPT(id, label, kind="show", default=False, note=""):
    return {"id": id, "label": label, "kind": kind, "default": default, "note": note}


def rrect(w, h, r, cx=0.0, cy=0.0, seg=8):
    """Rounded-rectangle outline, counter-clockwise. r: one radius or (bottom-left, bottom-right, top-right, top-left)."""
    rs = r if isinstance(r, (list, tuple)) else (r, r, r, r)
    out = []
    corners = [(cx - w / 2, cy - h / 2, 180), (cx + w / 2, cy - h / 2, 270), (cx + w / 2, cy + h / 2, 0), (cx - w / 2, cy + h / 2, 90)]
    for (x, y, a0), rr in zip(corners, rs):
        if rr <= 0:
            out.append((x, y))
            continue
        ox, oy = x + (rr if x < cx else -rr), y + (rr if y < cy else -rr)
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            out.append((ox + rr * math.cos(a), oy + rr * math.sin(a)))
    return out


def slot_pts(length, width, cx=0.0, cy=0.0):
    """Stadium (oval slot) outline, long axis along u."""
    return rrect(length, width, width / 2 - 0.01, cx, cy, seg=6)


SCREW_PROF = [(0, 0), (4.6, 0), (4.6, 1.4), (3.8, 2.6), (0, 3.0)]          # pan head, Ø9.2 mm


def screw(id, at, axis, name, grp, info="Cover screw.", sign=1, **kw):
    prof = [(r, h * sign) for r, h in SCREW_PROF]
    return LA(id, name, grp, prof, at, axis, "screw", info, approx=True, edges=False, **kw)


def plug(id, at, dia, axis, name, grp, info, sign=1, **kw):
    """Rubber knock-out plug: low dome over the hole."""
    prof = [(0, 0), (dia / 2 + 2, 0), (dia / 2 + 2, 2 * sign), (dia / 2, 4 * sign), (0, 5 * sign)]
    return [LA(id, name, grp, prof, at, axis, "plug", info, approx=True, **kw)]


def fan(prefix, at, axis, sign, name, grp, info, d=80):
    """Fan with a wire guard: rotor, hub, 3 guard rings, a cross bar, 4 corner screws (sign = facing direction on `axis`)."""
    x, y, z = at
    out = [C(prefix + "_rotor", name, grp, d, 6, (x + sign * 3, y, z), axis, "fan", info, approx=True),
           C(prefix + "_hub", name, grp, d * 0.36, 8, (x + sign * 5, y, z), axis, "guard", info, approx=True, edges=False)]
    for k, f in enumerate((0.95, 0.68, 0.42)):
        out.append(RG(f"{prefix}_ring{k}", name, grp, d * f, 2.2, (x + sign * 9, y, z), axis, "guard", info, approx=True, edges=False))
    out.append(B(prefix + "_bar", name, grp, (2.2, d * 0.95, 2.2), (x + sign * 9, y, z), "guard", info, approx=True, edges=False))
    for k, (dy, dz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        out.append(screw(f"{prefix}_s{k}", (x + sign * 2, y + dy * d * 0.44, z + dz * d * 0.44), axis, name, grp, info, sign=sign))
    return out


# ================================================================================================ CPS SCA36/50/60KTL
# Fig 3-1 (p.23): 600 W × 1000 H × 260 D. Split power head / wire-box scaled from both views: 572 / 428 mm.
# Bracket holes Fig 3-6 (p.29); clearances Fig 3-3 (p.25); knock-outs Fig 3-20 (p.39); internals Fig 3-21 (p.40);
# colours, front-cover shape, right-side vents, switch and bracket ear from the 2026 datasheet render.
W6, H6, D6 = 600, 1000, 260
WB6 = 428                       # wire-box height (scaled)
ZF6, ZB6 = D6 / 2, -D6 / 2      # front / back faces
CV = 26                         # front-cover depth (light grey shell in front of the dark chassis)
ZC6 = ZF6 - CV                  # chassis front face
P = []
PH_INFO = "Main inverter enclosure: power electronics, LCD and keys. About 56 kg (123.5 lb) on its own - lift with a sling (two M10 eye nuts) or the grab handles (p.31)."
COV_INFO = "Front cover of the main enclosure. Don't open it in the field - service is through the wire-box."
P += [
    B("ph", "Power head (main enclosure)", "Power head", (W6 - 8, H6 - WB6 - 4, D6 - CV), (0, WB6 + (H6 - WB6) / 2, ZB6 + (D6 - CV) / 2), "chassis", PH_INFO, r=8),
    EX("ph_cover", "Power head front cover", "Power head", rrect(W6, H6 - WB6 - 2, (6, 6, 44, 44), 0, WB6 + (H6 - WB6) / 2), CV - 4,
       (0, 0, ZC6 + (CV - 4) / 2), "z", "cover", COV_INFO, bevel=4),
    EX("band", "Display band", "Power head", rrect(W6 - 2, 99, 0, 0, 530.5), 2, (0, 0, ZF6 + 1), "z", "band",
       "Display band: LCD, status LEDs and the four keys.", approx=True, edges=False),
    EX("band_logo", "Logo panel", "Power head", rrect(161, 99, 0, -W6 / 2 + 81.5, 530.5), 2.4, (0, 0, ZF6 + 1.4), "z", "logo",
       "Maker's logo panel (left end of the display band).", approx=True, edges=False),
    B("strip_seam", "Power head front cover", "Power head", (W6 - 12, 1.2, 1), (0, 481, ZF6 + 0.2), "slot", COV_INFO, approx=True, edges=False),
    EX("bezel", "LCD module", "Power head", rrect(108, 84, 5, 143.5, 530), 5, (0, 0, ZF6 + 4.5), "z", "bezel",
       "LCD module (Table 4-1, p.64): running data, fault codes and the setting menus; status LEDs on its left edge.", approx=True, bevel=1),
    EX("bezel_top", "LCD module", "Power head", rrect(108, 5, (0, 0, 5, 5), 143.5, 569.5), 5.4, (0, 0, ZF6 + 4.7), "z", "accent",
       "LCD module.", approx=True, edges=False),
    B("lcd", "LCD screen", "Power head", (64, 50, 1.5), (163, 528, ZF6 + 7.4), "lcd",
      "LCD (Table 4-1, p.64). Meter-vs-LCD tolerances are in Table 6-11 (V ±1%, I ±2%, P ±3%).", approx=True, edges=False),
]
for i, (lbl, col, desc) in enumerate([("POWER", "led_green", "on = control panel energised"), ("RUN", "led_green", "on = grid-tied, flashing = derated"),
                                      ("GRID", "led_green", "on = grid normal, flashing = grid fault"), ("FAULT", "led_red", "on = fault, slow = alarm, fast = protective action")]):
    P.append(C(f"led_{lbl.lower()}", f"{lbl} LED", "Power head", 4.5, 2, (104, 551 - i * 14, ZF6 + 7.6), "z", col,
               f"{lbl} LED - {desc} (Table 4-1, p.64). Decode combinations on the LEDs tab.", approx=True, edges=False))
for i, (k, desc) in enumerate([("ESC", "back / end / mute"), ("UP", "page up, +1"), ("DOWN", "page down, -1"), ("ENT", "confirm, enter setting mode")]):
    P.append(LA(f"key_{k.lower()}", f"{k} key", "Power head", [(0, 0), (7.5, 0), (7.5, 2.5), (6.5, 3.6), (0, 3.8)], (213, 557 - i * 18, ZF6 + 1.5), "z", "key",
                f"{k} key: {desc} (Table 4-2, p.65). Order on the unit: ESC, up, down, ENT from the top.", approx=True, edges=False))
# front-cover screws (Fig 3-1): top corners, mid sides, and the strip below the display band
for k, (x, y) in enumerate(((-283, 971), (283, 971), (-283, 704), (283, 704), (-283, 452), (-95, 452), (92, 452), (283, 452))):
    P.append(screw(f"phs{k}", (x, y, ZF6), "z", "Power head front cover", "Power head", COV_INFO))
# right side: two fields of vent slots (datasheet render), rating and warning labels (shade-cover photo)
for k, (y0, y1) in enumerate(((693, 945), (472, 672))):
    ny = int((y1 - y0) / 30)
    for s, dz in enumerate((0, 17)):
        P.append(G(f"vent_r{k}{s}", "Vent slots (right side)", "Power head", (1.2, 6, 22), (1, ny, 5), (0, 30, 34),
                   (W6 / 2 - 3.6, (y0 + y1) / 2 + s * 15 - 7.5, -60 + dz), "slot",
                   "Ventilation slots on the right side - keep them clear (no stacked equipment, no debris).", approx=True))
P += [
    B("lbl_rating", "Rating label", "Power head", (0.6, 150, 60), (W6 / 2 - 3.8, 590, 62), "label",
      "Nameplate / rating label on the right side: model, serial number, ratings - photograph it before calling support.", approx=True, edges=False),
    B("lbl_warn", "Warning label", "Power head", (0.6, 120, 60), (W6 / 2 - 3.8, 860, 62), "label",
      "Safety warnings: shock hazard, hot surface, wait 5 minutes after disconnecting.", approx=True, edges=False),
    B("lbl_warn_hd", "Warning label", "Power head", (0.8, 16, 60), (W6 / 2 - 3.9, 912, 62), "label_yel",
      "Safety warnings: shock hazard, hot surface, wait 5 minutes after disconnecting.", approx=True, edges=False),
]
# left side: 4 cooling fans in two trays (side view of Fig 3-1)
FAN_INFO = "External cooling fan (4, variable speed) on the left side. Keep the inlets clear; ExtFanErr → see the fan test guide."
for t, yc in (("upper", 835), ("lower", 592)):
    P.append(B(f"fantray_{t}", "Fan tray", "Power head", (6, 228, 100), (-W6 / 2 + 1, yc, ZB6 + 67), "guard",
               "Fan tray (2 fans each), left side.", approx=True, r=2.5))
for i, yc in enumerate((892, 773, 650, 530)):
    P += fan(f"fan{i + 1}", (-W6 / 2 - 2, yc, ZB6 + 67), "x", -1, f"Cooling fan {i + 1}", "Power head", FAN_INFO, d=84)
# top: lifting points (Fig 3-9)
for k, x in enumerate((-200, 200)):
    P.append(LA(f"eye{k}", "M10 lifting point", "Power head", [(0, 0), (9, 0), (9, 1.5), (6, 1.5), (6, -0.5), (0, -0.5)], (x, H6 - 1, -20), "y", "screw",
                "Threaded M10 lifting point - fit two eye nuts (not supplied) and keep the sling angle under 90°.", approx=True, edges=False))

# ---- wire-box
WB_INFO = "Wire-box: all field wiring lands here - DC fuses, SPDs, AC terminals, comms. About 15 kg (33 lb) on its own."
WBC_INFO = "Wire-box cover (4 screws). Before opening: all AC and DC sources off and wait at least 5 minutes."
P += [
    B("wb", "Wire-box", "Wire-box", (W6 - 4, WB6 - 4, D6 - CV), (0, WB6 / 2, ZB6 + (D6 - CV) / 2), "chassis", WB_INFO, r=8, hide="open"),
    EX("wb_cover", "Wire-box front cover", "Wire-box", rrect(W6, WB6 - 4, (44, 44, 6, 6), 0, WB6 / 2), CV - 4, (0, 0, ZC6 + (CV - 4) / 2), "z", "cover",
       WBC_INFO, bevel=4, hide="open"),
]
for k, (x, y) in enumerate(((-283, 395), (283, 395), (-283, 38), (283, 38))):
    P.append(screw(f"wbs{k}", (x, y, ZF6), "z", "Wire-box front cover", "Wire-box", WBC_INFO, hide="open"))
SW_INFO = {"dc": "DC switch (left side of the wire-box): disconnects the PV input. Open it only when the MPPT current is below 30 A - see the safe-shutdown guide.",
           "ac": "AC switch (right side of the wire-box): disconnects the inverter from the grid. Depth position assumed to mirror the DC switch."}
for side, sx in (("dc", -1), ("ac", 1)):
    nm = f"{side.upper()} switch"
    x0 = sx * W6 / 2
    P += [
        B(f"{side}_sw_plate", nm, "Wire-box", (5, 84, 84), (x0 + sx * 2.5, 288, -54), "plate", SW_INFO[side], approx=True, r=2),
        LA(f"{side}_sw_ring", nm, "Wire-box", [(0, 0), (30, 0), (30, 6 * sx), (26, 9 * sx), (0, 9 * sx)], (x0 + sx * 5, 288, -54), "x", "knob", SW_INFO[side],
           approx=True, edges=False),
        B(f"{side}_sw_bar", nm, "Wire-box", (16, 70, 18), (x0 + sx * 20, 288, -54), "knob", SW_INFO[side], approx=True, r=3),
    ]
# bottom: gland plates and knock-out plugs (Fig 3-20) - x from the left edge, z from the back
P += [
    B("gp_dc", "DC gland plate", "Wire-box", (250, 3, 70), (-W6 / 2 + 228, -1.5, 45), "chassis",
      "Removable gland plate for the 3 DC knock-outs - swap it for custom 2 in or 2-1/2 in conduit (later models may not have it).", approx=True, r=1),
    B("gp_ac", "AC gland plate", "Wire-box", (95, 3, 95), (W6 / 2 - 110, -1.5, -57), "chassis", "Removable gland plate for the AC knock-out.", approx=True, r=1),
]
for i, xl in enumerate((150, 228, 306)):
    P += plug(f"ko_dc{i + 1}", (-W6 / 2 + xl, -3, 45), 50.3, "y", f"DC knock-out {i + 1}", "Wire-box",
              f"DC input knock-out {i + 1} of 3: 1-1/2 in trade size (1.98 in dia), {xl} mm from the left edge (Fig 3-20, p.39).", sign=-1)
for i, xl in enumerate((415, 453)):
    P += plug(f"ko_com{i + 1}", (-W6 / 2 + xl, -1, 52), 28.2, "y", f"Comm knock-out {i + 1}", "Wire-box",
              f"Communication knock-out: 3/4 in trade size (1.11 in dia), {xl} mm from the left edge. Two more are on the right side.", sign=-1)
P += plug("ko_ac", (-W6 / 2 + 490, -3, -57), 50.3, "y", "AC knock-out", "Wire-box",
          "AC output knock-out: 1-1/2 in trade size, 490 mm from the left edge, 73 mm from the back. A second one is on the right side.", sign=-1)
for i, zb in enumerate((100, 148)):     # right side: 2 comm + 1 AC (Fig 3-20 detail)
    P += plug(f"ko_rc{i + 1}", (W6 / 2, 109, ZB6 + zb), 28.2, "x", f"Comm knock-out {i + 3}", "Wire-box",
              "Communication knock-out on the right side, 3/4 in trade size, 109 mm up.", sign=1)
P += plug("ko_rac", (W6 / 2, 73, ZB6 + 200), 50.3, "x", "AC knock-out (side)", "Wire-box", "Second AC knock-out on the right side, 1-1/2 in, 73 mm up.", sign=1)
for i, xl in enumerate((51, 68)):
    P.append(LA(f"gnd{i + 1}", f"External ground point {i + 1}", "Wire-box", [(0, 0), (6, 0), (6, -4), (3, -4), (3, -14), (0, -14)], (-W6 / 2 + xl, 0, -102), "y", "brass",
                "External ground connection point (M6) on the bottom of the wire-box.", approx=True, edges=False))

# wire-box opened: shell + internals (Fig 3-21 Standard wire-box mapped onto the 600 × 428 box; style from the photos)
SH_T = 3
DZ6 = D6 - CV
P += [B("wbs_back", "Wire-box", "Wire-box", (W6 - 4, WB6 - 4, SH_T), (0, WB6 / 2, ZB6 + SH_T / 2), "chassis", WB_INFO, opt="open"),
      B("wbs_l", "Wire-box", "Wire-box", (SH_T, WB6 - 4, DZ6), (-W6 / 2 + 2 + SH_T / 2, WB6 / 2, ZB6 + DZ6 / 2), "chassis", WB_INFO, opt="open"),
      B("wbs_r", "Wire-box", "Wire-box", (SH_T, WB6 - 4, DZ6), (W6 / 2 - 2 - SH_T / 2, WB6 / 2, ZB6 + DZ6 / 2), "chassis", WB_INFO, opt="open"),
      B("wbs_t", "Wire-box", "Wire-box", (W6 - 4, SH_T, DZ6), (0, WB6 - 2 - SH_T / 2, ZB6 + DZ6 / 2), "chassis", WB_INFO, opt="open"),
      B("wbs_b", "Wire-box", "Wire-box", (W6 - 4, SH_T, DZ6), (0, 2 + SH_T / 2, ZB6 + DZ6 / 2), "chassis", WB_INFO, opt="open"),
      EX("wbs_rim", "Wire-box", "Wire-box", rrect(W6, WB6 - 4, (44, 44, 6, 6), 0, WB6 / 2), 4, (0, 0, ZC6 + 2), "z", "chassis", WB_INFO, opt="open",
         holes=[rrect(W6 - 40, WB6 - 44, 20, 0, WB6 / 2)], edges=False),
      B("wb_plate", "Mounting plate", "Wire-box", (W6 - 40, WB6 - 44, 2), (0, WB6 / 2, ZB6 + 5), "alu",
        "Aluminium mounting plate that carries the DIN rails and terminals.", opt="open", approx=True, edges=False)]
fx = lambda f: -W6 / 2 + f * W6
fy = lambda f: WB6 - f * WB6
FUSE_INFO = "DC input fuse holder / terminal - 15 inputs, 5 per MPPT, fuse on the positive side. Torque 3.0 N·m (26 in-lb). Open a holder only at zero current."
for c, (x0, x1, n0, n) in enumerate(((0.107, 0.233, 0, 8), (0.442, 0.628, 8, 7))):
    w = (x1 - x0) * W6
    P.append(B(f"din{c}", "DIN rail", "Wire-box", (14, (n - 1) * 0.052 * WB6 + 30, 6), ((fx(x0) + fx(x1)) / 2, fy(0.07 + (n - 1) * 0.026), ZB6 + 9), "din",
               "35 mm DIN rail.", opt="open", approx=True, edges=False))
    for k in range(n):
        y = fy(0.07 + k * 0.052)
        P += [B(f"fuse{n0 + k + 1}", f"DC fuse holder {n0 + k + 1}", "Wire-box", (w * 0.92, 19, 44), ((fx(x0) + fx(x1)) / 2, y, ZB6 + 34), "fuse", FUSE_INFO,
                opt="open", approx=True, r=2),
              B(f"fuse{n0 + k + 1}_cap", f"DC fuse holder {n0 + k + 1}", "Wire-box", (w * 0.5, 15, 10), ((fx(x0) + fx(x1)) / 2 + w * 0.12, y, ZB6 + 60), "fuse_cap", FUSE_INFO,
                opt="open", approx=True, r=2, edges=False)]
P += [B("din_spd", "DIN rail", "Wire-box", (4 * 33 + 20, 14, 6), (fx(0.09) + 1.5 * 33, fy(0.70), ZB6 + 9), "din", "35 mm DIN rail.", opt="open", approx=True, edges=False)]
for k in range(4):
    x = fx(0.09) + k * 33
    P += [B(f"spd{k + 1}", f"DC SPD module {k + 1}", "Wire-box", (30, 66, 52), (x, fy(0.70), ZB6 + 34), "spd",
            "DC surge protective device (Type II, plug-in cartridge). Green window = OK; red = replace the cartridge.", opt="open", approx=True, r=2),
          B(f"spd{k + 1}_win", f"DC SPD module {k + 1}", "Wire-box", (12, 8, 1), (x, fy(0.70) + 18, ZB6 + 60.5), "spd_win",
            "DC surge protective device status window.", opt="open", approx=True, edges=False)]
P += [
    B("gnd_int1", "Internal ground terminal", "Wire-box", (18, 52, 22), (fx(0.31), fy(0.71), ZB6 + 22), "brass", "Internal ground terminal (PE).", opt="open", approx=True),
    B("gnd_int2", "Internal ground terminal (AC)", "Wire-box", (44, 14, 22), (fx(0.85), fy(0.51), ZB6 + 22), "brass", "Internal ground terminal next to the AC block.", opt="open", approx=True),
]
for k, ph in enumerate(("L1", "L2", "L3", "N")):    # AC output terminal block (photo: grey blocks with clear covers)
    x = fx(0.722) + k * 31
    P += [B(f"ac_t{k}", "AC output terminal block", "Wire-box", (28, 56, 40), (x, fy(0.365), ZB6 + 26), "term",
            "AC output terminal block (L1, L2, L3, N) - check the torque on the label.", opt="open", approx=True, r=2),
          B(f"ac_c{k}", "AC output terminal block", "Wire-box", (28, 56, 6), (x, fy(0.365), ZB6 + 49), "clearcap", "Clear finger-guard cover over the AC terminals.",
            opt="open", approx=True, edges=False),
          C(f"ac_s{k}", "AC output terminal block", "Wire-box", 10, 4, (x, fy(0.365) + 12, ZB6 + 53), "z", "screw", "Terminal screw.", opt="open", approx=True, edges=False)]
P += [
    B("comm_pcb", "Communication board", "Wire-box", (150, 95, 2), (fx(0.82), fy(0.15), ZB6 + 16), "pcb",
      "Communication board: RS485 in/out (P7 / P9), termination switch S1 - green board top right in the product photos.", opt="open", approx=True),
    B("comm_rj", "Communication board", "Wire-box", (18, 16, 15), (fx(0.90), fy(0.12), ZB6 + 25), "rj45", "RJ45 / RS485 connectors.", opt="open", approx=True, edges=False),
    B("comm_tb", "Communication board", "Wire-box", (46, 10, 12), (fx(0.76), fy(0.20), ZB6 + 23), "term", "RS485 terminal block (+, -, COM).", opt="open", approx=True, edges=False),
    B("divider", "Partition", "Wire-box", (2, WB6 - 60, 90), (fx(0.66), WB6 / 2, ZB6 + 48), "alu", "Partition between the DC and AC / comms sides.", opt="open", approx=True),
]
# ---- bracket (Fig 3-6 hole rows at 864 / 399 / 274 mm above the inverter bottom, columns at 0 and ±250; shape Fig 3-8)
BR_Z = ZB6 - 14
CHAN = [(-14, -35), (14, -35), (14, -32.5), (-11.5, -32.5), (-11.5, 32.5), (14, 32.5), (14, 35), (-14, 35)]   # C-channel, open toward the inverter
BR_INFO = ("Wall bracket: 8 × Φ10 holes, columns 250 mm apart, rows 864 / 399 / 274 mm above the inverter bottom (Fig 3-6). "
           "Wall: M8 anchors + M8×25 bolts; racking: M8×25 bolts + nuts (not supplied). 28 mm stand-off.")
P += [
    EX("br_top", "Mounting bracket", "Mounting", [(z, y + 864) for z, y in CHAN], 560, (0, 0, BR_Z), "x", "bracket", BR_INFO, approx=True),
    EX("br_low", "Mounting bracket", "Mounting", [(z, y * 2.3 + 336) for z, y in CHAN], 560, (0, 0, BR_Z), "x", "bracket", BR_INFO, approx=True),
    B("br_spine", "Mounting bracket", "Mounting", (64, 470, 3), (0, 625, BR_Z - 12.5), "bracket", BR_INFO, approx=True),
]
for k, (x, y) in enumerate(((-250, 864), (0, 864), (250, 864), (-250, 399), (0, 399), (250, 399), (-250, 274), (250, 274))):
    P.append(C(f"br_bolt{k}", "Mounting bracket", "Mounting", 16, 4, (x, y, ZB6 - 26), "z", "screw", BR_INFO, approx=True, edges=False))
for side, sx in (("l", -1), ("r", 1)):   # anti-theft ears beside the power head (datasheet render / Fig 3-1)
    P.append(EX(f"br_ear_{side}", "Bracket ear (padlock)", "Mounting", rrect(62, 110, 6, -120, 420), 4, (sx * (W6 / 2 + 3), 0, 0), "x", "bracket",
                "Bracket ear beside the power head - the slot takes a padlock (anti-theft).", holes=[slot_pts(34, 11, -112, 420)], approx=True))
# ---- accessories
SH_T, SH_H, SH_W = 2.5, 648, 609
SH_Z = ZB6 + 276 - SH_T / 2           # front panel 276 mm from the back at the top (datasheet side view)
SH_Y0 = H6 + SH_T - SH_H              # bottom edge of the cover
SH_INFO = ("Shade cover SHADE-50/60-US: 609 × 648 mm front, 276 mm deep at the top, 338.4 mm at the bottom; four fasteners. "
           "Optional on vertical installs, REQUIRED on tilted installs in sun. Window aligned to the LCD here - the datasheet drawing places it about 5 cm lower.")
SIDE = [(SH_Z - 40, SH_Y0), (SH_Z, SH_Y0), (SH_Z, H6), (ZB6, H6), (ZB6, H6 - 36), (SH_Z - 40, H6 - 36)]   # L-shaped side flange
P += [
    EX("sh_front", "Shade cover", "Shade cover", rrect(SH_W, SH_H, 4, 0, SH_Y0 + SH_H / 2), SH_T, (0, 0, SH_Z), "z", "shade", SH_INFO,
       holes=[rrect(178, 118, 6, 143.5, 530)], opt="shade", approx=True),
    B("sh_top", "Shade cover", "Shade cover", (SH_W, SH_T, 276), (0, H6 + SH_T / 2, ZB6 + 138), "shade", SH_INFO, opt="shade", approx=True),
    EX("sh_side_l", "Shade cover", "Shade cover", SIDE, SH_T, (-SH_W / 2 + SH_T / 2, 0, 0), "x", "shade", SH_INFO, opt="shade", approx=True),
    EX("sh_side_r", "Shade cover", "Shade cover", SIDE, SH_T, (SH_W / 2 - SH_T / 2, 0, 0), "x", "shade", SH_INFO, opt="shade", approx=True),
]
for side, sx in (("l", -1), ("r", 1)):     # lower arms back to the bracket (338.4 mm at the bottom), outside the body
    P.append(B(f"sh_arm_{side}", "Shade cover lower bracket", "Shade cover", (10, 30, 338.4), (sx * (W6 / 2 + 9), SH_Y0 + 15, SH_Z - 169.2), "shade", SH_INFO,
               opt="shade", approx=True))
for k, (x, y) in enumerate(((-SH_W / 2 + 24, SH_Y0 + 24), (SH_W / 2 - 24, SH_Y0 + 24))):   # dark fasteners at the lower corners (photo)
    P.append(C(f"sh_fast{k}", "Shade cover", "Shade cover", 26, 5, (x, y, SH_Z + 3.5), "z", "bumper", SH_INFO, opt="shade", approx=True, edges=False))
DISC_INFO = ("Disconnect cover (kit of 2, one key fits all): 6.42 × 3.66 × 1.68 in (163 × 93 × 43 mm), stainless screws, keyed lock. "
             "Hides the switch from passers-by on public sites - check with the AHJ.")
for side, sx in (("dc", -1), ("ac", 1)):
    P.append(EX(f"dcov_{side}", f"{side.upper()} disconnect cover", "Disconnect covers", rrect(163, 93, 6, -48, 288), 43, (sx * (W6 / 2 + 26.5), 0, 0), "x", "shade",
                DISC_INFO, opt="disc", bevel=2))
    P.append(LA(f"dlock_{side}", f"{side.upper()} cover lock", "Disconnect covers", [(0, 0), (11, 0), (11, 3 * sx), (9, 5 * sx), (0, 5 * sx)],
                (sx * (W6 / 2 + 48), 288, -48 + 163 / 2 - 58), "x", "lock", "Keyed lock, 2.3 in (58 mm) from the cover end.", opt="disc", approx=True, edges=False))
# ---- clearances (Fig 3-3)
P += [
    B("clr_top", "Clearance above", "Clearances", (W6, 300, D6), (0, H6 + 150, 0), "clear", "Keep at least 300 mm (11.8 in) clear above the inverter (Fig 3-3, p.25).", opt="clear"),
    B("clr_l", "Clearance left", "Clearances", (300, H6, D6), (-W6 / 2 - 150, H6 / 2, 0), "clear",
      "At least 300 mm (11.8 in) to a wall at the side; at least 500 mm (19.7 in) between two inverters - more above 45 °C ambient.", opt="clear"),
    B("clr_r", "Clearance right", "Clearances", (300, H6, D6), (W6 / 2 + 150, H6 / 2, 0), "clear",
      "At least 300 mm (11.8 in) to a wall at the side; at least 500 mm (19.7 in) between two inverters - more above 45 °C ambient.", opt="clear"),
    B("clr_bot", "Clearance below", "Clearances", (W6, 600, D6), (0, -300, 0), "clear",
      "About 600 mm (23.6 in) below is the minimum for a comfortable LCD height; it may be reduced to more than 300 mm (11.8 in) - allow for flooding or snow.", opt="clear"),
]
# ---- SR-60 15° tilt rack. Only the 15° angle and the parts list are published, so the rack shape is illustrative.
# With "tilt" on, the viewer turns every non-"world" part about the X axis through PIV by -75° (the back ends up 15° from
# horizontal, front facing up) and lifts it by LIFT; "world" parts are placed as given. Rails ride with the inverter.
TILT, LIFT = 75, 200
PIV = (0, 0, ZB6 - 28)
RAIL_Z, RAIL_Y0, RAIL_Y1 = ZB6 - 28 - 25, -20, 1020


def tilt_pt(y, z):
    a = math.radians(-TILT)
    yr, zr = y - PIV[1], z - PIV[2]
    return (yr * math.cos(a) - zr * math.sin(a) + PIV[1] + LIFT, yr * math.sin(a) + zr * math.cos(a) + PIV[2])


RK_INFO = ("SR-60 15° tilt racking kit: left and right rack, 2 ballast support frames, M6×18 ground screw, 6 M8×16 screws, 4 M8 flange nuts. "
           "Holds the inverter 15° from horizontal on a flat roof. The datasheet gives no dimensions - shape illustrative.")
ANGLE = [(-25, -25), (25, -25), (25, -21), (-21, -21), (-21, 25), (-25, 25)]   # 50 × 50 × 4 angle (u = x, v = z)
(lo_y, lo_z), (hi_y, hi_z) = tilt_pt(RAIL_Y0, RAIL_Z), tilt_pt(RAIL_Y1, RAIL_Z)
lo_top, hi_top = lo_y - 25, hi_y - 25
for side, sx in (("l", -1), ("r", 1)):
    P.append(EX(f"rk_{side}", f"SR-60 {'left' if sx < 0 else 'right'} rack", "SR-60 rack", ANGLE, RAIL_Y1 - RAIL_Y0,
                (sx * 250, (RAIL_Y0 + RAIL_Y1) / 2, RAIL_Z), "y", "rack", RK_INFO, opt="rack", approx=True))
    P.append(B(f"rk_leg_lo_{side}", "SR-60 rack leg", "SR-60 rack", (50, lo_top - 30, 50), (sx * 250, 30 + (lo_top - 30) / 2, lo_z), "rack",
               RK_INFO, opt="rack", approx=True, frame="world"))
    P.append(B(f"rk_leg_hi_{side}", "SR-60 rack leg", "SR-60 rack", (50, hi_top - 30, 50), (sx * 250, 30 + (hi_top - 30) / 2, hi_z), "rack",
               RK_INFO, opt="rack", approx=True, frame="world"))
    P.append(B(f"rk_brace_{side}", "SR-60 rack", "SR-60 rack", (8, 40, abs(hi_z - lo_z)), (sx * 250, 60, (lo_z + hi_z) / 2), "rack",
               RK_INFO, opt="rack", approx=True, frame="world"))
CH_SF = [(-120, 0), (120, 0), (120, 30), (116, 30), (116, 4), (-116, 4), (-116, 30), (-120, 30)]
for k, z in (("lo", lo_z), ("hi", hi_z)):
    P.append(EX(f"rk_sf_{k}", "Ballast support frame", "SR-60 rack", CH_SF, 760, (0, 0, z), "x", "rack",
                "Ballast support frame (2 per kit). Ballast blocks are NOT included - size them for the roof and wind load.", opt="rack", approx=True, frame="world"))
    for side, sx in (("l", -1), ("r", 1)):
        P.append(B(f"rk_bl_{k}{side}", "Ballast block (not supplied)", "SR-60 rack", (190, 90, 190), (sx * 120, 49, z), "ballast",
                   "Ballast block - not supplied; shown for scale only.", opt="rack", approx=True, frame="world", r=4))

MODELS3D.append({
    "id": "cps-sca60", "brand": "cps", "models": ["sca"], "title": "CPS SCA36/50/60KTL-DO/US-480",
    "summary": "Power head + wire-box with fans, vents, LCD and keys, wire-box internals, bracket, knock-outs, shade cover, disconnect covers, SR-60 tilt rack and clearances.",
    "dims": [W6, H6, D6], "envelope": {"min": [-W6 / 2, 0, ZB6], "max": [W6 / 2, H6, ZF6]},
    "weight": "Power head ≈ 56 kg (123.5 lb) · wire-box ≈ 15 kg (33 lb)",
    "facts": [["Mounting", "Vertical, or tilted back down to 15° from horizontal. Never leaning forward or upside down."],
              ["Shade cover", "Required when tilted ≤ 75° from horizontal outdoors (SSC-60ST / SHADE-50/60-US)."],
              ["Bracket stand-off", "28 mm (1.1 in) between the wall and the inverter back."],
              ["Knock-outs", "DC 3 × 1-1/2 in · AC 2 × 1-1/2 in · comms 4 × 3/4 in · 2 × M6 ground points"]],
    "notes": ["Overall size, bracket hole pattern, knock-out positions and clearances are from the manual's dimensioned figures.",
              "Front-cover shape, colours, right-side vents and the bracket ears follow the product render in the 2026 datasheet. "
              "The power head / wire-box split (572 / 428 mm), LCD, keys, fans and switches are scaled from Fig 3-1 (±10 mm).",
              "Wire-box internals follow Fig 3-21 (Standard wire-box, not to scale); newer wire-boxes in the 2026 datasheet lay the fuses out in one row. "
              "The SR-60 rack shape is illustrative - only the 15° tilt is published."],
    "sources": [S("sca", "3.2.1 Dimensions", 23, "Figure 3-1"), S("sca", "3.2.3 Installation Space Requirement", 25, "Figure 3-3"),
                S("sca", "3.2.4 Mounting the Inverter onto the Bracket", 29, "Figure 3-6"), S("sca", "3.2.4 Mounting the Inverter onto the Bracket", 30, "Figure 3-8"),
                S("sca", "3.3.2 Wiring Boxes", 39, "Figure 3-20"), S("sca", "3.3.2 Wiring Boxes", 40, "Figure 3-21"),
                S("ds5060", "Product photo", 1), S("ds_shade", "Technical data", 2), S("ds_disc", "Mechanical drawings", 1), S("ds_rack", "Parts list", 1)],
    "options": [OPT("open", "Open wire-box"), OPT("explode", "Separate wire-box", "explode"), OPT("shade", "Shade cover"),
                OPT("disc", "Disconnect covers"), OPT("clear", "Clearances"),
                OPT("rack", "SR-60 15° tilt", "tilt", note="Tilted installs in direct sun need the shade cover.")],
    "explode": {"Wire-box": [0, -220, 0]},
    "tilt": {"deg": TILT, "pivot": list(PIV), "lift": LIFT},
    "parts": P,
})

# ================================================================================================ CPS SCA25KTL-DO-R
# Fig 3-1 (p.17): 400 W × 665 H × 200 D; power head 405 H, wire-box 260 H (datasheet). Knock-outs Fig 3-15 (p.28),
# internals Fig 3-16 (p.29), clearances Fig 3-3 (p.19), fan tray Fig 7-1 (p.107); colours from the cover photo (p.1).
W2, H2, D2, WB2 = 400, 665, 200, 260
ZF2, ZB2 = D2 / 2, -D2 / 2
CV2 = 22
ZC2 = ZF2 - CV2
DZ2 = D2 - CV2
PH2_INFO = "Main enclosure, 400 × 405 × 200 mm, about 22 kg (48.5 lb). LEDs only - status and settings are in the CPS Connect app."
P = [
    B("ph", "Power head (main enclosure)", "Power head", (W2 - 6, H2 - WB2 - 4, DZ2), (0, WB2 + (H2 - WB2) / 2, ZB2 + DZ2 / 2), "cover", PH2_INFO, r=10),
    EX("ph_cover", "Power head front cover", "Power head", rrect(W2, H2 - WB2 - 2, (5, 5, 34, 34), 0, WB2 + (H2 - WB2) / 2), CV2 - 3, (0, 0, ZC2 + (CV2 - 3) / 2), "z", "cover",
       "Front cover of the main enclosure.", bevel=3),
    EX("band", "Indicator band", "Power head", rrect(W2 - 2, 69, 0, 0, H2 - 339.5), 2, (0, 0, ZF2 + 1), "z", "band", "Indicator band with the four status LEDs.", approx=True, edges=False),
    EX("band_logo", "Logo panel", "Power head", rrect(123, 69, 0, -W2 / 2 + 62.5, H2 - 339.5), 2.4, (0, 0, ZF2 + 1.4), "z", "logo", "Maker's logo panel.", approx=True, edges=False),
    EX("led_win", "LED window", "Power head", rrect(93, 27, 4, -W2 / 2 + 295.5, H2 - 338.5), 3, (0, 0, ZF2 + 3.5), "z", "bezel",
       "LED window: POWER, FAULT, GFCI/AFCI, RSD (Table 6-1, p.93).", approx=True, bevel=0.8),
    EX("led_win_top", "LED window", "Power head", rrect(93, 3.5, (0, 0, 4, 4), -W2 / 2 + 295.5, H2 - 326.75), 3.4, (0, 0, ZF2 + 3.7), "z", "accent", "LED window.",
       approx=True, edges=False),
    B("vent_frame", "Top vent grate", "Power head", (330, 2, 122), (0, H2 - 3, -25), "guard", "Air vent grate on top - check it regularly; clean with a soft brush or vacuum (p.106).",
      approx=True, edges=False),
    G("vent", "Top vent grate", "Power head", (4, 2, 110), (38, 1, 1), (8.5, 0, 0), (0, H2 - 1.5, -25), "slot",
      "Air vent grate on top - check it regularly; clean with a soft brush or vacuum (p.106).", approx=True),
    B("fantray", "Fan tray", "Power head", (6, 92, 90), (-W2 / 2 + 1, H2 - 341, ZB2 + 45), "guard",
      "External fan tray, left side: 2 screws (No. 2 Phillips), tray screws 1.2 N·m (10.6 in-lb); fan screws 0.8-1 N·m (p.106).", approx=True, r=2.5),
]
P += fan("fan", (-W2 / 2 - 2, H2 - 341, ZB2 + 45), "x", -1, "Cooling fan", "Power head", "External cooling fan on the fan tray (Fig 7-1).", d=72)
for i, (lbl, col, desc) in enumerate([("POWER", "led_green", "working power"), ("FAULT", "led_red", "solid permanent fault · fast flash fault · slow flash warning"),
                                      ("GFCI/AFCI", "led_yellow", "solid AFCI protection · slow flash GFCI fault"),
                                      ("RSD", "led_green", "green grid checked · red grid not checked · off rapid shutdown / no power")]):
    P.append(B(f"led{i + 1}", f"{lbl} LED", "Power head", (9, 3.5, 1.5), (-W2 / 2 + 262 + i * 22, H2 - 340, ZF2 + 5.4), col,
               f"{lbl}: {desc} (Table 6-1, p.93). Colours other than RSD are illustrative.", approx=True, edges=False))
WB2_INFO = "Wire-box, 400 × 260 × 200 mm, about 6 kg (13.2 lb)."
WBC2_INFO = "Wire-box cover (4 screws). Before opening: AC and DC off and wait for discharge."
P += [
    B("wb", "Wire-box", "Wire-box", (W2 - 4, WB2 - 4, DZ2), (0, WB2 / 2, ZB2 + DZ2 / 2), "chassis", WB2_INFO, r=8, hide="open"),
    EX("wb_cover", "Wire-box front cover", "Wire-box", rrect(W2, WB2 - 4, (34, 34, 5, 5), 0, WB2 / 2), CV2 - 3, (0, 0, ZC2 + (CV2 - 3) / 2), "z", "cover", WBC2_INFO,
       bevel=3, hide="open"),
]
for k, (x, y) in enumerate(((-190, 231), (190, 231), (-190, 32), (190, 32))):
    P.append(screw(f"wbs{k}", (x, y, ZF2), "z", "Wire-box front cover", "Wire-box", WBC2_INFO, hide="open"))
SW2 = {"dc": "DC switch (left side). Turn it OFF only when MPPT current is below 24 A - see the 25 kW safe-shutdown guide.",
       "ac": "AC switch (right side). Position assumed to mirror the DC switch."}
for side, sx in (("dc", -1), ("ac", 1)):
    x0 = sx * W2 / 2
    nm = f"{side.upper()} switch"
    P += [B(f"{side}_sw_plate", nm, "Wire-box", (5, 72, 72), (x0 + sx * 2.5, 177, -44), "chassis", SW2[side], approx=True, r=2),
          LA(f"{side}_sw_ring", nm, "Wire-box", [(0, 0), (27, 0), (27, 6 * sx), (23, 8 * sx), (0, 8 * sx)], (x0 + sx * 5, 177, -44), "x", "knob", SW2[side],
             approx=True, edges=False),
          B(f"{side}_sw_bar", nm, "Wire-box", (15, 60, 16), (x0 + sx * 18, 177, -44), "knob", SW2[side], approx=True, r=3)]
P += plug("ko_dc", (-W2 / 2 + 111, -3, 40), 50.3, "y", "DC knock-out", "Wire-box", "DC input knock-out, 1-1/2 in trade size, 111 mm from the left edge (Fig 3-15, p.28).", sign=-1)
P += plug("ko_ac", (-W2 / 2 + 308, -3, -28), 50.3, "y", "AC knock-out", "Wire-box", "AC output knock-out, 1-1/2 in trade size, 308 mm from the left edge. A second is on the right side.", sign=-1)
P += plug("ko_c1", (-W2 / 2 + 283, -1, 52), 28.2, "y", "Comm knock-out", "Wire-box", "Communication knock-out, 3/4 in, 283 mm from the left edge.", sign=-1)
P += plug("ko_c2", (-W2 / 2 + 333, -1, 52), 28.2, "y", "Comm knock-out", "Wire-box", "Communication knock-out, 3/4 in, 333 mm from the left edge.", sign=-1)
for i, zf in enumerate((35, 85)):     # right side (Fig 3-15 side view)
    P += plug(f"ko_rc{i}", (W2 / 2, 140, ZB2 + zf), 28.2, "x", "Comm knock-out (side)", "Wire-box", "Communication knock-out on the right side, 3/4 in.", sign=1)
P += plug("ko_rac", (W2 / 2, 80, ZB2 + 60), 50.3, "x", "AC knock-out (side)", "Wire-box", "Second AC knock-out on the right side, 1-1/2 in.", sign=1)
P += [
    B("linkit", "Linkit port", "Wire-box", (73, 4, 30), (-W2 / 2 + 207, -2, 48), "gland", "Linkit port on the bottom of the wire-box.", approx=True, r=1),
    B("wifi", "Wi-Fi module", "Wire-box", (40, 62, 26), (-W2 / 2 + 207, -33, 48), "wifi",
      "Wi-Fi module (assumed to plug into the Linkit port - size assumed). Its 'WiFi SSID' label gives the CPLK-XXXXXXX network name for CPS Connect.", approx=True, r=5),
    B("wifi_lbl", "Wi-Fi module", "Wire-box", (24, 30, 0.6), (-W2 / 2 + 207, -38, 61.3), "label", "SSID label (CPLK-XXXXXXX).", approx=True, edges=False),
    LA("vent_wb", "Vent", "Wire-box", [(0, 0), (13, 0), (13, -6), (11, -9), (0, -9)], (-W2 / 2 + 196, 0, -37), "y", "gland", "Wire-box breather vent.", approx=True),
    LA("gnd_ext", "External ground point", "Wire-box", [(0, 0), (6, 0), (6, -4), (3, -4), (3, -14), (0, -14)], (-W2 / 2 + 51, 0, -62), "y", "brass",
       "External ground connection point (M6). PE torque 5.6 N·m (50 in-lb).", approx=True, edges=False),
]
# wire-box opened: shell + internals, Fig 3-16 (mm from the wire-box's left / top edges)
P += [B("wbs_back", "Wire-box", "Wire-box", (W2 - 4, WB2 - 4, 3), (0, WB2 / 2, ZB2 + 1.5), "chassis", WB2_INFO, opt="open"),
      B("wbs_l", "Wire-box", "Wire-box", (3, WB2 - 4, DZ2), (-W2 / 2 + 3.5, WB2 / 2, ZB2 + DZ2 / 2), "chassis", WB2_INFO, opt="open"),
      B("wbs_r", "Wire-box", "Wire-box", (3, WB2 - 4, DZ2), (W2 / 2 - 3.5, WB2 / 2, ZB2 + DZ2 / 2), "chassis", WB2_INFO, opt="open"),
      B("wbs_t", "Wire-box", "Wire-box", (W2 - 4, 3, DZ2), (0, WB2 - 3.5, ZB2 + DZ2 / 2), "chassis", WB2_INFO, opt="open"),
      B("wbs_b", "Wire-box", "Wire-box", (W2 - 4, 3, DZ2), (0, 3.5, ZB2 + DZ2 / 2), "chassis", WB2_INFO, opt="open"),
      EX("wbs_rim", "Wire-box", "Wire-box", rrect(W2, WB2 - 4, (34, 34, 5, 5), 0, WB2 / 2), 4, (0, 0, ZC2 + 2), "z", "chassis", WB2_INFO, opt="open",
         holes=[rrect(W2 - 34, WB2 - 34, 14, 0, WB2 / 2)], edges=False),
      B("wb_plate", "Mounting plate", "Wire-box", (W2 - 30, WB2 - 30, 2), (0, WB2 / 2, ZB2 + 5), "alu", "Mounting plate.", opt="open", approx=True, edges=False)]
fx2 = lambda mm: -W2 / 2 + mm
fy2 = lambda mm: WB2 - mm
P.append(B("fuse_guard", "DC fuse holder cover", "Wire-box", (112, 70, 2), (fx2(84), fy2(40), ZB2 + 66), "clearcap",
           "Clear finger guard over the fuse holders.", opt="open", approx=True, edges=False))
for k in range(6):
    x = fx2(36 + k * 19)
    P += [B(f"fuse{k + 1}", f"DC fuse holder {k + 1}", "Wire-box", (16, 60, 36), (x, fy2(80), ZB2 + 26), "fuse",
            "DC input fuse holder (positive side only). 15 A standard, 15 or 20 A accepted; torque 3.0 N·m (26.55 in-lb).", opt="open", approx=True, r=1.5),
          B(f"fuse{k + 1}_cap", f"DC fuse holder {k + 1}", "Wire-box", (13, 26, 8), (x, fy2(72), ZB2 + 47), "fuse_cap", "Fuse carrier - pull to open.", opt="open", approx=True, r=1.5, edges=False)]
P += [B("din_f", "DIN rail", "Wire-box", (124, 14, 6), (fx2(84), fy2(80), ZB2 + 9), "din", "35 mm DIN rail.", opt="open", approx=True, edges=False),
      B("neg_bus", "DC negative terminal", "Wire-box", (74, 20, 22), (fx2(186), fy2(99), ZB2 + 20), "term", "DC input terminal (negative), 3.0 N·m.", opt="open", approx=True, r=1.5)]
for k in range(6):
    P.append(C(f"neg_s{k}", "DC negative terminal", "Wire-box", 6, 3, (fx2(158 + k * 11), fy2(99), ZB2 + 32), "z", "screw", "Terminal screw.", opt="open", approx=True, edges=False))
P += [
    B("comm_pcb", "Communication board", "Wire-box", (150, 120, 2), (fx2(311), fy2(80), ZB2 + 14), "pcb", "Communication board: RS485 (Modbus / SunSpec) and the Wi-Fi link.", opt="open", approx=True),
    B("comm_rj", "Communication board", "Wire-box", (16, 14, 14), (fx2(366), fy2(40), ZB2 + 22), "rj45", "RJ45 / RS485 connector.", opt="open", approx=True, edges=False),
    B("comm_chip", "Communication board", "Wire-box", (24, 24, 3), (fx2(300), fy2(70), ZB2 + 16.5), "bezel", "Processor.", opt="open", approx=True, edges=False),
    B("gnd_int", "Internal ground terminal", "Wire-box", (22, 18, 16), (fx2(167), fy2(158), ZB2 + 14), "brass", "Internal ground terminal (PE), 5.6 N·m.", opt="open", approx=True),
    B("rsd_tx", "RSD transmitter", "Wire-box", (37, 32, 30), (fx2(232), fy2(161), ZB2 + 20), "rsd",
      "Rapid-shutdown transmitter - needs AC to send the keep-alive; RSD LED off = shutdown executed.", opt="open", approx=True, r=2),
]
for k, ph in enumerate(("L1", "L2", "L3", "N")):
    x = fx2(270 + k * 24)
    P += [B(f"ac_t{k}", "AC output terminal block", "Wire-box", (21, 30, 30), (x, fy2(145), ZB2 + 20), "term", "AC output terminal block, #8-#2 AWG Cu/Al, 14 N·m (120 in-lb).",
            opt="open", approx=True, r=1.5),
          C(f"ac_s{k}", "AC output terminal block", "Wire-box", 8, 3, (x, fy2(139), ZB2 + 36.5), "z", "screw", "Terminal screw.", opt="open", approx=True, edges=False)]
# bracket (Fig 3-4: columns 290 mm apart; shape simplified) and clearances (Fig 3-3)
BR2_INFO = "Mounting bracket: Φ10 holes, columns 290 mm apart (Fig 3-4, p.20). Shape simplified."
P += [
    EX("br_top", "Mounting bracket", "Mounting", [(z, y + 641) for z, y in CHAN], 360, (0, 0, ZB2 - 14), "x", "bracket", BR2_INFO, approx=True),
    EX("br_low", "Mounting bracket", "Mounting", [(z, y * 1.6 + 340) for z, y in CHAN], 360, (0, 0, ZB2 - 14), "x", "bracket", BR2_INFO, approx=True),
    B("br_l", "Mounting bracket", "Mounting", (40, 250, 3), (-145, 500, ZB2 - 26.5), "bracket", BR2_INFO, approx=True),
    B("br_r", "Mounting bracket", "Mounting", (40, 250, 3), (145, 500, ZB2 - 26.5), "bracket", BR2_INFO, approx=True),
    B("clr_top", "Clearance above", "Clearances", (W2, 500, D2), (0, H2 + 250, 0), "clear", "At least 500 mm (19.7 in) above (Fig 3-3, p.19).", opt="clear"),
    B("clr_l", "Clearance left", "Clearances", (300, H2, D2), (-W2 / 2 - 150, H2 / 2, 0), "clear", "At least 300 mm (11.8 in) at the sides and between inverters.", opt="clear"),
    B("clr_r", "Clearance right", "Clearances", (300, H2, D2), (W2 / 2 + 150, H2 / 2, 0), "clear", "At least 300 mm (11.8 in) at the sides and between inverters.", opt="clear"),
    B("clr_bot", "Clearance below", "Clearances", (W2, 500, D2), (0, -250, 0), "clear",
      "Fig 3-3 prints '≥500mm (23.6 in.)' - the inch figure equals 600 mm. Allow more where flooding or snow is possible.", opt="clear"),
]
for side, sx in (("dc", -1), ("ac", 1)):
    P.append(EX(f"dcov_{side}", f"{side.upper()} disconnect cover", "Disconnect covers", rrect(163, 93, 6, -18.5, 177), 43, (sx * (W2 / 2 + 26.5), 0, 0), "x", "shade",
                DISC_INFO, opt="disc", bevel=2))
    P.append(LA(f"dlock_{side}", f"{side.upper()} cover lock", "Disconnect covers", [(0, 0), (11, 0), (11, 3 * sx), (9, 5 * sx), (0, 5 * sx)],
                (sx * (W2 / 2 + 48), 177, -18.5 + 163 / 2 - 58), "x", "lock", "Keyed lock.", opt="disc", approx=True, edges=False))

MODELS3D.append({
    "id": "cps-sca25", "brand": "cps", "models": ["sca25"], "title": "CPS SCA25KTL-DO-R/US-480",
    "summary": "LED-only 25 kW unit: power head with vent grate and fan tray, wire-box with internals, Wi-Fi module, switches and clearances.",
    "dims": [W2, H2, D2], "envelope": {"min": [-W2 / 2, 0, ZB2], "max": [W2 / 2, H2, ZF2]},
    "weight": "Power head ≈ 22 kg (48.5 lb) · wire-box ≈ 6 kg (13.2 lb)",
    "facts": [["Mounting", "15-90° from horizontal; shade cover SSC-25ST-2 required when tilted ≤ 75° outdoors."],
              ["Knock-outs", "DC 1 × 1-1/2 in · AC 2 × 1-1/2 in · comms 4 × 3/4 in · Linkit port · vent · M6 ground"],
              ["Torques", "Fuse holder / neg busbar 3.0 N·m · AC 14 N·m · PE 5.6 N·m"]],
    "notes": ["Overall size, the 405 / 260 mm split and knock-out positions are from the manual and datasheet; colours and the front-cover shape from the product photo on the cover.",
              "Indicator band, LEDs, switches, fan tray, vent grate and wire-box internals are scaled from Figs 3-1, 3-16 and 7-1 (±10 mm).",
              "The Wi-Fi module's size and its place on the Linkit port are assumptions. The bracket shape is simplified."],
    "sources": [S("sca25", "3.2.1 Dimensions", 17, "Figure 3-1"), S("sca25", "3.2.3 Installation Space Requirement", 19, "Figure 3-3"),
                S("sca25", "3.4 Wire-box", 28, "Figure 3-15"), S("sca25", "3.4 Wire-box", 29, "Figure 3-16"),
                S("sca25", "7.1.3 Replace the Cooling Fans", 107, "Figure 7-1"), S("sca25", "9.1 Datasheet", 113), S("ds_disc", "Mechanical drawings", 1)],
    "options": [OPT("open", "Open wire-box"), OPT("explode", "Separate wire-box", "explode"), OPT("disc", "Disconnect covers"), OPT("clear", "Clearances")],
    "explode": {"Wire-box": [0, -180, 0]},
    "parts": P,
})

# ================================================================================================ SolarEdge Synergy
# International installation guide v1.9: Appendix D (p.65) layout - 3 units over a Synergy Manager, 1008 W × 1145 H,
# unit 272 D (304.7 incl. bracket); unit 540 × 315 × 260 mm (AUS guide table). Shapes and colours from the guide's
# photos (units with a ribbed, arched front cover; Manager with a recessed front panel, DC disconnect and 3 LEDs).
UW, UH, UD, GAP = 315, 540, 260, 31.5
TOT_W, TOT_H = 3 * UW + 2 * GAP, 1145
MW, MH, MD = 561, 316, 280
MY0 = 26                                   # Manager body bottom (glands below)
P = []
ARCH = 12                                  # rise of the arched top edge


def unit_outline(cx, top, bottom, w, rise, r=16, n=12):
    pts = [(cx - w / 2 + r, bottom), (cx + w / 2 - r, bottom)]
    pts += [(cx + w / 2 - r + r * math.cos(math.radians(a)), bottom + r + r * math.sin(math.radians(a))) for a in range(-80, 1, 20)]
    for k in range(n + 1):                 # arch from the right shoulder to the left shoulder
        u = 1 - 2 * k / n
        pts.append((cx + u * (w / 2), top - rise + rise * (1 - u * u)))
    pts += [(cx - w / 2 + r + r * math.cos(math.radians(a)), bottom + r + r * math.sin(math.radians(a))) for a in range(180, 261, 20)]
    return pts


SE_U_INFO = ("Synergy unit: 540 × 315 × 260 mm, about 45 kg. Each unit is an independent DC/AC stage with its own DC input; "
             "one unit can fault while the others keep producing.")
for u in range(3):
    x = -TOT_W / 2 + UW / 2 + u * (UW + GAP)
    tag = {"opt": "3u"} if u == 2 else {}
    nm = f"Synergy unit {u + 1}"
    y0 = TOT_H - UH
    P.append(EX(f"u{u + 1}", nm, "Synergy units", unit_outline(x, TOT_H, y0, UW, ARCH), UD - 12, (0, 0, -6), "z", "se_body", SE_U_INFO, bevel=6, **tag))
    for k in range(8):                     # ribbed front cover (8 slats, photo)
        yk = y0 + 40 + k * 56
        P.append(EX(f"u{u + 1}_rib{k + 1}", nm, "Synergy units", rrect(UW - 44, 48, 3, x, yk + 24), 5, (0, 0, UD / 2 - 2), "z", "se_rib",
                    f"{nm} front cover.", approx=True, bevel=1.5, edges=False, **tag))
    for k, (dx, yy) in enumerate(((-1, TOT_H - 30), (1, TOT_H - 30), (-1, y0 + UH / 2), (1, y0 + UH / 2), (-1, y0 + 22), (1, y0 + 22))):
        P.append(screw(f"u{u + 1}_s{k}", (x + dx * (UW / 2 - 13), yy, UD / 2 - 6), "z", nm, "Synergy units", f"{nm} cover screw.", **tag))
    G_ = {"approx": True, **tag}
    P.append(G(f"u{u + 1}_vent", nm, "Synergy units", (220, 2, 4), (1, 1, 8), (0, 0, 22), (x, TOT_H - 1, -40), "slot", f"{nm}: air vents on top (rear view, Appendix D).", **G_))
    # bottom: 2 DC connectors (left), 2 comm cables, AC gland (right) - photo
    for k, dx in enumerate((-110, -84)):
        P.append(LA(f"u{u + 1}_dc{k}", f"{nm} DC connector", "Synergy units", [(0, 0), (9, 0), (9, -14), (7.5, -16), (7.5, -38), (5.5, -42), (0, -42)],
                    (x + dx, y0, 30), "y", "mc4", "DC input connectors (one string pair per unit).", **G_))
    for k, dx in enumerate((-30, -6)):
        P.append(LA(f"u{u + 1}_cm{k}", f"{nm} comm gland", "Synergy units", [(0, 0), (8, 0), (8, -10), (5, -14), (0, -14)], (x + dx, y0, 30), "y", "mc4",
                    "Internal interface (communication) cables to the Synergy Manager.", **G_))
    P.append(LA(f"u{u + 1}_ac", f"{nm} AC gland", "Synergy units", [(0, 0), (19, 0), (19, -12), (16, -14), (16, -30), (18, -32), (18, -48), (13, -54), (13, -70), (0, -70)],
                (x + 95, y0, 30), "y", "mc4", "AC / power cable gland to the Synergy Manager.", **G_))
    P.append(B(f"u{u + 1}_br", f"{nm} bracket", "Mounting", (UW - 60, UH - 80, 3), (x, y0 + UH / 2, -UD / 2 - 31), "se_bracket",
               "Unit mounting bracket (stands the unit off the wall; 304.7 mm overall depth).", approx=True, **tag))
mx = -TOT_W / 2 + MW / 2
M_INFO = ("Synergy Manager: DC side of the inverter - strings land here, DC disconnect on the front, ON/OFF/P switch underneath. "
          "Size scaled from the drawing (≈ 561 × 316 × 280 mm).")
MC = MY0 + MH / 2
P += [
    B("mgr", "Synergy Manager", "Synergy Manager", (MW, MH, MD), (mx, MC, 0), "se_body", M_INFO, r=14, approx=True),
    EX("mgr_panel", "Synergy Manager", "Synergy Manager", rrect(MW - 80, MH - 70, 40, mx, MC), 2.5, (0, 0, MD / 2 + 1), "z", "se_panel", M_INFO, approx=True, edges=False),
    EX("mgr_plate", "DC disconnect switch", "Synergy Manager", rrect(76, 190, 4, mx + 18, MC + 10), 3, (0, 0, MD / 2 + 3), "z", "se_plate",
       "DC Disconnect Switch (front): isolates the PV strings. Turn the ON/OFF/P switch to 0 first and wait 5 minutes before opening any cover.", approx=True),
    B("mgr_sw_base", "DC disconnect switch", "Synergy Manager", (62, 58, 6), (mx + 18, MC + 62, MD / 2 + 7.5), "se_frame", "DC Disconnect Switch.", approx=True, r=2),
    LA("mgr_sw", "DC disconnect switch", "Synergy Manager", [(0, 0), (24, 0), (24, 8), (20, 12), (0, 12)], (mx + 18, MC + 62, MD / 2 + 10.5), "z", "knob",
       "DC Disconnect Switch.", approx=True, edges=False),
    B("mgr_sw_bar", "DC disconnect switch", "Synergy Manager", (13, 50, 14), (mx + 18, MC + 62, MD / 2 + 28), "knob", "DC Disconnect Switch handle.", approx=True, r=3),
]
for k, (col, lbl) in enumerate((("led_green", "POWER"), ("led_blue", "COMM."), ("led_red", "FAULT"))):
    P.append(B(f"mgr_led{k}", f"{lbl} LED", "Synergy Manager", (3, 9, 1.5), (mx + 6 + k * 12, MC - 12, MD / 2 + 5.2), col,
               f"{lbl} indication LED - decode the combinations on the LEDs tab.", approx=True, edges=False))
for k, (dx, dy) in enumerate(((-1, 1), (0, 1), (1, 1), (-1, -1), (0, -1), (1, -1))):
    P.append(screw(f"mgr_s{k}", (mx + dx * (MW / 2 - 18), MC + dy * (MH / 2 - 16), MD / 2), "z", "Synergy Manager", "Synergy Manager", "Synergy Manager cover screw."))
P += [   # bottom: DC conduit plate, comm glands, power-bank input, AC plate, ON/OFF/P switch (bottom photo)
    B("mgr_dcplate", "DC conduit entry", "Synergy Manager", (210, 3, 200), (mx - 150, MY0 - 1.5, 0), "se_frame", "DC conduits entry plate (two knock-outs).", approx=True, r=1),
    B("mgr_acplate", "AC cable entry", "Synergy Manager", (150, 3, 200), (mx + 170, MY0 - 1.5, 0), "se_frame", "AC cable entry plate.", approx=True, r=1),
    LA("mgr_onoff", "ON/OFF/P switch", "Synergy Manager", [(0, 0), (11, 0), (11, -10), (6, -12), (6, -24), (0, -24)], (mx - 230, MY0, 60), "y", "knob",
       "ON/OFF/P switch (underneath): 0 = OFF - wait 5 minutes for VDC < 50 V before opening covers. P = pairing / SetApp access.", approx=True),
    LA("mgr_pb", "Power bank input", "Synergy Manager", [(0, 0), (7, 0), (7, -12), (0, -12)], (mx + 20, MY0, 70), "y", "mc4", "Power bank input (for commissioning without AC).", approx=True),
]
for k, dx in enumerate((-195, -105)):
    P += plug(f"mgr_ko{k}", (mx + dx, MY0 - 3, 0), 46, "y", "DC conduit entry", "Synergy Manager", "DC conduit knock-out.", sign=-1)
P += plug("mgr_ko_ac", (mx + 170, MY0 - 3, 0), 52, "y", "AC cable entry", "Synergy Manager", "AC cable knock-out.", sign=-1)
for k, dx in enumerate((10, 45)):
    P.append(LA(f"mgr_cg{k}", "Communication gland", "Synergy Manager", [(0, 0), (11, 0), (11, -8), (8, -14), (0, -14)], (mx + dx, MY0, -40), "y", "mc4",
                "Communication glands (RS485, Ethernet).", approx=True))
# cables from each unit down to the interface panel on the Manager's right side (photo); routing simplified
RX = mx + MW / 2
for u in range(3):
    x = -TOT_W / 2 + UW / 2 + u * (UW + GAP)
    tag = {"opt": ["cab", "3u"]} if u == 2 else {"opt": ["cab"]}
    y0 = TOT_H - UH
    for k, (dx, dia) in enumerate(((95, 26), (-110, 9), (-84, 9), (-30, 7), (-6, 7))):
        start = [x + dx, y0 - (70 if k == 0 else 42), 30]
        ymid = MY0 + MH + 60 + 14 * k + 8 * u
        end = [RX + 6, MC + 90 - 34 * k, 40 - 22 * k + 6 * u]
        path = [start, [x + dx, ymid + 70, 30], [(x + dx) * 0.5 + (RX + 70) * 0.5, ymid, 34], [RX + 70, (ymid + end[1]) / 2, end[2]], [RX + 24, end[1], end[2]], end]
        P.append(TB(f"cab{u}{k}", "Unit cables", "Cables", path, dia, "cable",
                    "Unit cables to the interface panel on the Manager's right side: AC / power and DC links plus the internal interface (comm) cables - routing simplified.",
                    approx=True, **tag))
P.append(B("mgr_iface", "Synergy Manager", "Synergy Manager", (6, MH - 60, MD - 80), (RX + 3, MC, -10), "se_frame",
           "Interface panel on the Manager's right side, where the unit cables plug in.", approx=True, r=2))
P.append(B("surface", "Required mounting surface", "Mounting", (TOT_W, TOT_H, 4), (0, TOT_H / 2, -UD / 2 - 46), "surface",
           "The wall or structure must be at least 100.8 × 114.5 cm (39.68 × 45 in) and carry 82 kg (2 units) or 114 kg (3 units) with brackets.", opt="wall"))
MODELS3D.append({
    "id": "se-synergy", "brand": "se", "models": ["sesyn"], "title": "SolarEdge three phase inverter with Synergy technology",
    "summary": "Two or three ribbed Synergy units over a Synergy Manager, with connectors, cables and the DC disconnect - the full wall layout.",
    "dims": [TOT_W, TOT_H, 304.7], "envelope": {"min": [-TOT_W / 2, 0, UD / 2 - 304.7], "max": [TOT_W / 2, TOT_H, UD / 2]},
    "weight": "82 kg (2 units) / 114 kg (3 units) with brackets",
    "facts": [["Wall area", "At least 1008 × 1145 mm (39.68 × 45 in)"], ["Depth", "272 mm unit; 304.7 mm including the bracket"],
              ["Shut down first", "ON/OFF/P switch (under the Manager) to 0, wait 5 minutes (VDC < 50 V) before opening covers"]],
    "notes": ["Some models ship with only two Synergy units - switch off 'Third unit' to see that layout.",
              "Drawn from the INTERNATIONAL guide (P/N SExxK-xxxxIxxxx) - North American SE50K-SE120KUS units follow the same layout, but check their datasheet.",
              "Unit size from the guide's spec table; the Manager size, connectors and cable routing are scaled or simplified from the drawing and photos."],
    "sources": [S("se_syn_intl", "Appendix D: Mechanical Specifications", 65), S("se_syn_intl", "Mounting the Synergy Manager and Units", 27),
                S("se_syn_intl", "Synergy Manager connections (photos)", 22)],
    "options": [OPT("3u", "Third unit", default=True), OPT("cab", "Cables", default=True), OPT("wall", "Mounting area")],
    "parts": P,
})

# ---- equipment from the Nov/Dec 2026 documents
exec((Path(__file__).resolve().parent / "_models3d_nov.py").read_text(encoding="utf-8"))

# ---- integrity
SHAPES = {"box": ("size",), "cyl": ("size", "axis"), "ring": ("size", "axis"), "lathe": ("prof", "axis"), "ext": ("pts", "depth", "axis"),
          "tube": ("path", "dia"), "grid": ("size", "n", "pitch")}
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
        hd = p.get("hide")
        if isinstance(hd, str): p["hide"] = hd = [hd]      # hidden when any listed option is on
        assert set(o or []) <= opt_ids and set(hd or []) <= opt_ids, (m["id"], p["id"])
        assert p["shape"] in SHAPES and all(k in p for k in SHAPES[p["shape"]]) and len(p["at"]) == 3, (m["id"], p["id"])
        assert p.get("axis", "y") in ("x", "y", "z"), (m["id"], p["id"])
        if "size" in p:
            assert all(v > 0 for v in p["size"]), (m["id"], p["id"], p["size"])
        if p["shape"] == "ext":
            assert len(p["pts"]) >= 3 and p["depth"] > 0, (m["id"], p["id"])
        p.setdefault("approx", False)
    for g in m.get("explode", {}):
        assert any(p["grp"] == g for p in m["parts"]), (m["id"], g)
MODELS3D = {"materials": MAT3D, "models": MODELS3D}
