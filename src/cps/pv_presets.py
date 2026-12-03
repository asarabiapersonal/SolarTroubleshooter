"""Inverter classes and module classes for the Strings tab.

Inverter classes use published numbers from CPS datasheets / manuals (the same platforms Solectria sells as
PVI TL), named generically so they read as "a 3-MPPT 60 kW 1000 V string inverter" rather than one product.
`None` = the value isn't published in the source used; that check is skipped.

Module classes are typical datasheet values for each technology / format - always enter your module's own
datasheet values for a real design.
"""
from __future__ import annotations

from .pvcalc import Inverter, Module

INVERTERS = [
    Inverter("2-MPPT · 14 kW · 208 Vac · 600 Vdc", "14 kW · 2 MPPT · 600 V", 2, 14, 600, (180, 580), (300, 540), 300,
             25, 45, "stc", 4, None, 9.5, 19,
             src="CPS SC14KTL-DO/US-208 manual, ch. 7 Technical Data"),
    Inverter("2-MPPT · 20 kW · 480 Vac · 600 Vdc", "20 kW · 2 MPPT · 600 V", 2, 20, 600, (260, 580), (300, 550), 300,
             35, 45.5, "stc", 4, None, 13.5, 27,
             src="CPS SC20KTL-DO/US-480 manual, ch. 7 Technical Data"),
    Inverter("2-MPPT · 23 kW · 480 Vac · 1000 Vdc", "23 kW · 2 MPPT · 1000 V", 2, 23, 1000, (240, 950), (480, 800), 330,
             None, 41, "x1.25", 4, None, 15.5, 31,
             src="CPS SCA23KTL-DO/US-480 datasheet (2019)"),
    Inverter("2-MPPT · 25 kW · 480 Vac · 1000 Vdc", "25 kW · 2 MPPT · 1000 V", 2, 25, 1000, (200, 950), (560, 850), 330,
             None, 45, "x1.25", 3, 20, 22, 37.5,
             ac_note="Positive-side fuses only · manual Table 3-3 says 50 A Isc, the datasheet's 45 A is used",
             src="CPS SCA25KTL-DO-R/US-480 manual Rev 2.1, pp. 31-32, 112-114"),
    Inverter("2-MPPT · 28 kW · 480 Vac · 1000 Vdc", "28 kW · 2 MPPT · 1000 V", 2, 28, 1000, (240, 950), (500, 800), 330,
             None, 48, "x1.25", 4, None, 19, 38,
             src="CPS SCA28KTL-DO/US-480 datasheet (2019)"),
    Inverter("3-MPPT · 25 kW · 208 Vac · 1000 Vdc", "25 kW · 3 MPPT · 208 V", 3, 25, 1000, (200, 950), (480, 850), None,
             None, None, "stc", 2, None, 17, 45,
             src="Solectria PVI 25TL-208 (PVI TL guide DOCR-071086-C, p. 46)"),
    Inverter("3-MPPT · 36 kW · 480 Vac · 1000 Vdc", "36 kW · 3 MPPT · 1000 V", 3, 36, 1000, (200, 950), (400, 850), 330,
             None, None, "stc", 5, None, 22.44, 61.2,
             src="CPS SCA36KTL / Solectria PVI-36TL-480-V2 (PVI TL guide p. 46)"),
    Inverter("3-MPPT · 50 kW · 480 Vac · 1000 Vdc", "50 kW · 3 MPPT · 1000 V", 3, 50, 1000, (200, 950), (480, 850), 330,
             36, 54.4, "stc", 5, 30, 33, 90, ac_note="55 kVA selectable · production limit 20.7 kW per MPPT",
             src="CPS SCA50KTL-DO/US-480 datasheet (2026); Solectria PVI 50TL-480 uses the same windows"),
    Inverter("3-MPPT · 60 kW · 480 Vac · 1000 Vdc", "60 kW · 3 MPPT · 1000 V", 3, 60, 1000, (200, 950), (540, 850), 330,
             38, 54.4, "stc", 5, 30, 33, 90, ac_note="66 kVA selectable · production limit 22.2 kW per MPPT",
             src="CPS SCA60KTL-DO/US-480 datasheet (2026); Solectria PVI 60TL-480 uses the same windows"),
]

MODULES = [
    Module("Mono PERC 400 W · 108 half-cell", 400, 37.1, 31.0, 13.79, 12.90, -0.28, -0.35, 0.048, 45, 1500, 25,
           "Residential / small commercial format (~1.72 × 1.13 m)."),
    Module("Mono PERC 550 W · 144 half-cell", 550, 49.9, 41.8, 13.94, 13.16, -0.27, -0.35, 0.048, 45, 1500, 25,
           "Large commercial format (~2.28 × 1.13 m)."),
    Module("TOPCon 440 W · 108 half-cell", 440, 39.3, 32.8, 14.10, 13.42, -0.25, -0.30, 0.046, 43, 1500, 25,
           "n-type; lower temperature coefficients than PERC."),
    Module("TOPCon 580 W · 144 half-cell bifacial", 580, 52.0, 43.5, 14.10, 13.34, -0.25, -0.29, 0.046, 43, 1500, 30,
           "Front-side STC values; rear gain adds current - check the bifacial Isc for fusing."),
    Module("Poly 320 W · 72-cell (legacy)", 320, 45.9, 37.4, 9.05, 8.56, -0.31, -0.40, 0.05, 45, 1000, 15,
           "Common on older sites - note the 1000 V system rating and 15 A fuse."),
    Module("Thin-film CdTe 460 W (high V, low I)", 460, 219.0, 183.1, 2.64, 2.51, -0.28, -0.32, 0.04, 45, 1500, 5,
           "Few modules per string, many strings - usually needs an external combiner."),
    Module("Heliene 72M 370 W · 72-cell mono", 370, 48.81, 40.153, 9.97, 9.28, -0.31, -0.39, 0.045, 45, 1500, 15,
           "Heliene 72M datasheet (2017): 1956 × 992 × 40 mm, 23.6 kg. Sold in 1000 V or 1500 V versions - check the label."),
    Module("Heliene 72M 360 W · 72-cell mono", 360, 48.19, 39.713, 9.81, 9.13, -0.31, -0.39, 0.045, 45, 1500, 15,
           "Heliene 72M datasheet (2017): 1956 × 992 × 40 mm, 23.6 kg. Sold in 1000 V or 1500 V versions - check the label."),
    Module("Heliene 72M 350 W · 72-cell mono", 350, 47.57, 39.133, 9.65, 9.01, -0.31, -0.39, 0.045, 45, 1500, 15,
           "Heliene 72M datasheet (2017): 1956 × 992 × 40 mm, 23.6 kg. Sold in 1000 V or 1500 V versions - check the label."),
    Module("Heliene 72M 340 W · 72-cell mono", 340, 46.95, 38.503, 9.49, 8.89, -0.31, -0.39, 0.045, 45, 1500, 15,
           "Heliene 72M datasheet (2017): 1956 × 992 × 40 mm, 23.6 kg. Sold in 1000 V or 1500 V versions - check the label."),
    Module("Heliene 72M 335 W · 72-cell mono", 335, 46.65, 38.213, 9.41, 8.83, -0.31, -0.39, 0.045, 45, 1500, 15,
           "Heliene 72M datasheet (2017): 1956 × 992 × 40 mm, 23.6 kg. Sold in 1000 V or 1500 V versions - check the label."),
]

CONNECTIONS = [
    ("fused", "Fused input per string", "Each string home-runs to its own fuse holder in the wire box."),
    ("ybranch", "Y-branch (2 per input)", "Two strings joined with a Y-connector, one input per pair."),
    ("combiner", "Combiner → 1 feeder", "Strings fused in an external combiner; one feeder per MPPT on a fuse-bypass terminal."),
]
