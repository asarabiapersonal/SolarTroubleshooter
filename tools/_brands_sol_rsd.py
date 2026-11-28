# ================================================================ SOLECTRIA (YASKAWA) + TIGO + APSMART RSD
# Exec'd by build_pack.py (shares its namespace: F, FLOW, ask/do/end, ART/sec, S, W, DOCS, MODELS, LEDS).
# Sources: Yaskawa Solectria Solar manuals and app notes; Tigo and APsmart installation manuals and Tigo
# Help Center articles. Text is condensed / paraphrased; page numbers are the printed page footers.

SOL = "https://solectria.com/"
DOCS.update({
    "sol_pvi": {"title": "Solectria PVI 25TL-208, PVI 36TL-480-V2, PVI 50TL-480, PVI 60TL-480 - Installation and Operation Guide",
                "short": "Solectria PVI TL guide", "rev": "DOCR-071086-C (Apr 2024)", "brand": "sol", "pdf_offset": 0,
                "url": SOL + "support/documentation/installation-operation-manuals/pvi-36tl-installation-operation-manual"},
    "sol_x1k": {"title": "SOLECTRIA XGI 1000 (60/60, 60/65, 65/65) - Installation and Operation Guide",
                "short": "XGI 1000 guide", "rev": "DOCR-070733-G (Sep 2021)", "brand": "sol", "pdf_offset": 0,
                "url": SOL + "site/assets/files/2991/docr-070733-g_xgi_1000_installation_and_operation_manual.pdf"},
    "sol_x15": {"title": "SOLECTRIA XGI 1500 (125/125 - 166/166) - Installation and Operation Guide",
                "short": "XGI 1500 guide", "rev": "DOCR-071015-Y", "brand": "sol", "pdf_offset": 0,
                "url": SOL + "site/assets/files/2628/xgi-1500-166_manual_docr-071015-y.pdf"},
    "sol_rsd": {"title": "Application Note: YSS Approved Module-Level Rapid Shutdown Solutions (compatibility & listing matrix)",
                "short": "YSS RSD matrix", "rev": "Rev 5 (16 Jan 2024)", "brand": "sol", "pdf_offset": 0,
                "url": "https://www.solectria.com//site/assets/files/2499/240116_yss_rsd_compatibility_and_listing_matrix_rev5.pdf"},
    "tigo_man": {"title": "Tigo TS4-F / TS4-R-F / TS4-A-F / TS4-A-2F and RSS Transmitter - Installation Manual (testing & troubleshooting)",
                 "short": "Tigo TS4 / RSS manual", "rev": "manual copy on manuals.plus", "brand": "tigo", "pdf_offset": 0,
                 "url": "https://manuals.plus/tigo/rss-transmitter-manual"},
    "tigo_pst": {"title": "Troubleshooting RSS Transmitter with Pure Signal Technology - Tigo Help Center",
                 "short": "Tigo PST troubleshooting", "rev": "Help Center article", "brand": "tigo", "pdf_offset": 0,
                 "url": "https://support.tigoenergy.com/hc/en-us/articles/12078879297043-Troubleshooting-RSS-Transmitter-with-Pure-Signal-Technology"},
    "tigo_qg": {"title": "Quick Guide - RSS Transmitter with Pure Signal Technology (LED status)",
                "short": "Tigo PST quick guide", "rev": "quick guide copy", "brand": "tigo", "pdf_offset": 0,
                "url": "https://solartown.com/content/t%20Guide%20-%20RSS%20Transmitter%20with%20Pure%20Signal%20Technology.pdf"},
    "aps_man": {"title": "APsmart Rapid Shutdown System - Installation/User Manual (RSD-S-PLC, Transmitter-PLC, Outdoor Kit)",
                "short": "APsmart RSD manual", "rev": "Rev 3.7 (2023/10/07)", "brand": "aps", "pdf_offset": 0,
                "url": "https://ressupply.com/documents/apsmart/RSD-S-PLC_Manual.pdf"},
})

MODELS += [
    {"id": "pvi", "brand": "sol", "name": "Solectria PVI TL string inverters (25-60 kW)",
     "short": "Solectria PVI 25-60TL", "doc": "sol_pvi", "has_faults": True,
     "specs": [
         ["Models", "PVI 25TL-208 · PVI-36TL-480-V2 · PVI 50TL-480 · PVI 60TL-480 (also PVI 25TL-480-R, own manual)"],
         ["AC output", "25TL-208: 208 Vac · others: 480 Vac · 3-phase, 60 Hz"],
         ["Max DC input", "1000 Vdc · MPPT operating range 200-950 Vdc"],
         ["Full-power MPPT window", "25TL / 50TL: 480-850 V · 36TL: 400-850 V · 60TL: 540-850 V"],
         ["MPPT zones / strings", "3 zones · 25TL-208: 2 strings each · 36/50/60TL: 5 strings each"],
         ["Max PV per zone / total", "25TL: 17 / 45 kW · 36TL: 22.44 / 61.2 kW · 50/60TL: 33 / 90 kW"],
         ["Max efficiency", "25TL-208: 97% · 36/50/60TL: 98.8%"],
         ["Communication", "Modbus RTU / SunSpec Modbus over RS485 · ID 1-128 · 9600 baud default · S1 = 120 Ω termination"],
         ["Monitoring", "Ethernet Network Card (ENC-G4 or later) up to 32 inverters → SolrenView / YConnect Pro"],
         ["Ground-fault settings", "GFCI static trip 540 mA default (100-1000) · ISOProtection 100 kΩ default (1-2000)"],
         ["Rapid shutdown", "Optional RSD wire box with SunSpec PLC transmitter (APsmart); Tigo / NEP via external transmitter"],
     ],
     "spec_note": "Source: Solectria PVI TL guide DOCR-071086-C (pp. 11, 46, 51, 62-63, 97-98). Fault messages match the CPS SCA style - compare with the CPS entries if you service both.",
     "spec_src": {"doc": "sol_pvi", "sec": "Specifications", "page": 46}},
    {"id": "xgi1000", "brand": "sol", "name": "Solectria XGI 1000 (60/60, 60/65, 65/65)",
     "short": "Solectria XGI 1000", "doc": "sol_x1k", "has_faults": True,
     "specs": [
         ["Models", "XGI 1000-60/60 · XGI 1000-60/65 · XGI 1000-65/65 (kW / kVA)"],
         ["DC system", "1000 Vdc commercial string inverter · string Voc must be < 1000 Vdc"],
         ["LED panel", "Ready, Network & Communication, Power, Maintenance (yellow) · Power Fault (red)"],
         ["Event classes", "Critical (stops, can't self-recover) · Warning (stops, self-recovers) · Information (keeps producing)"],
         ["Communication", "Ethernet only (no RS485) · Modbus over TCP/IP · shielded Cat6 ≤ 100 m (328 ft) per link"],
         ["Cluster / gateway", "Inverters form a cluster; one gateway (DHCP) links to the LAN · web UI at xgi.solar"],
         ["Default Wi-Fi", "SSID XGI-00-006 (gateway) - password per manual"],
         ["Third-party DAS", "Outside the cluster LAN: port forwarding (external ports 1702-1752) or static routing to cluster IP :502"],
         ["Safety", "De-energize, wait 5 min, verify absence of voltage before opening"],
     ],
     "spec_note": "Source: XGI 1000 guide DOCR-070733-G (pp. 6, 8, 10, 41-50, 52-53, 62-68).",
     "spec_src": {"doc": "sol_x1k", "sec": "Specifications", "page": 8}},
    {"id": "xgi1500", "brand": "sol", "name": "Solectria XGI 1500 commercial (125-166 kW)",
     "short": "Solectria XGI 1500", "doc": "sol_x15", "has_faults": True,
     "specs": [
         ["Models", "XGI 1500-125/125 · 125/150 · 150/166 · 166/166 (kW / kVA; -UL, -UL-A, -3S variants)"],
         ["Max DC input", "1500 Vdc absolute max open circuit"],
         ["MPPT", "1 zone · full power 860-1250 Vdc · operating 860-1450 Vdc"],
         ["Max operating input current", "148.3 A (125/125, 125/150) · 178.0 A (150/166) · 197.7 A (166/166)"],
         ["AC output", "600 Vac 3-phase wye, 60 Hz"],
         ["Efficiency", "99.0% max · 98.5% CEC"],
         ["Enclosure", "NEMA 4X / IP66"],
         ["Communication", "Ethernet only (no RS485) · cluster + gateway · xgi.solar · default SSID XGI-00-006"],
         ["Restart delay", "5 minutes after the grid returns"],
         ["Not covered here", "XGI 1500-175/200 and larger are utility-scale models"],
     ],
     "spec_note": "Source: XGI 1500 guide DOCR-071015-Y (pp. 6-8, 23, 31-32, 37-45, 62).",
     "spec_src": {"doc": "sol_x15", "sec": "Table 10-1", "page": 62}},
    {"id": "tigo", "brand": "tigo", "name": "Tigo TS4-A-F / TS4-A-2F + RSS Transmitter",
     "short": "Tigo TS4-A-F + RSS", "doc": "tigo_man", "has_faults": True,
     "specs": [
         ["Receivers (MLPE)", "TS4-A-F (1 module) · TS4-A-2F (2 modules) · Fire Safety (rapid shutdown only)"],
         ["How it works", "RSS Transmitter sends a SunSpec PLC keep-alive on the DC homeruns; no signal = shutdown"],
         ["Safety voltage", "0.6 V per TS4 when the keep-alive is absent (string < 30 V)"],
         ["RSS core limits", "≤ 10 strings per core · ≤ 30 modules per string · ≤ 150 A per core · ≤ 1000 ft string loop"],
         ["Core polarity", "All homeruns through a core must be the same polarity"],
         ["Transmitter power", "Control power supply on the same AC branch circuit as the inverter"],
         ["Pure Signal (PST)", "Multi-transmitter sites: Leader + Followers, interconnected; DIN-rail 12 V supply"],
         ["Disconnecting", "After shutdown wait 60 s before disconnecting DC (manual also says 30 s in one place - use 60 s)"],
         ["Test tool", "RSS Signal Detector within 2 in (5 cm) of a TS4: LED blue → yellow + beep when keep-alive present"],
         ["Solectria", "PVRSS certified with PVI TL (TS4-A-F firmware 6.7+) using an external Tigo RSS Transmitter"],
     ],
     "spec_note": "Sources: Tigo TS4 / RSS installation manual (testing & troubleshooting), Tigo Help Center PST article, YSS RSD matrix rev 5.",
     "spec_src": {"doc": "tigo_man", "sec": "Troubleshooting", "page": None}},
    {"id": "aps", "brand": "aps", "name": "APsmart RSD-S-PLC / RSD-D + Transmitter-PLC",
     "short": "APsmart RSD + Transmitter", "doc": "aps_man", "has_faults": True,
     "specs": [
         ["Receivers", "RSD-S-PLC (1 module) · RSD-D (2 modules) · SunSpec heartbeat; shuts down when signal absent"],
         ["RSD-S-PLC input", "8-80 V operating · 15 A continuous (25 A Isc) · max system 1000 V / 1500 V · 30 A series fuse"],
         ["Open-air string check", "0.6-1 V per RSD × number of RSDs"],
         ["Per string", "≤ 30 modules"],
         ["Cores", "29 mm core: 160 A each (≤ 15/15/14/10 strings for 5.9/6.35/7/8.6 mm cable) · 11 mm core: 75 A each"],
         ["Loop length", "≤ 1500 ft (450 m) from inverter (+) to inverter (-)"],
         ["Through the core", "Positive OR negative conductors only - never one of each"],
         ["Transmitter power", "12 Vdc 0.8 A from an 85-264 Vac or 180-550 Vac supply · same AC branch as the inverter"],
         ["Install order", "Install all RSDs before powering the Transmitter-PLC"],
         ["Environment", "RSD -40 to +85 °C, NEMA 6P / IP68 · Transmitter IP30 (Outdoor Kit enclosure for outdoors)"],
     ],
     "spec_note": "Source: APsmart Rapid Shutdown System manual Rev 3.7 (technical data, installation notes).",
     "spec_src": {"doc": "aps_man", "sec": "Technical data", "page": None}},
]

SOL_ALL = ["pvi", "xgi1000", "xgi1500"]
XGI = ["xgi1000", "xgi1500"]
SOL_OFF = ("Shut down first: PVI - turn the inverter OFF (LCD or remote), AC breaker and AC switch OFF, then DC switch; "
           "XGI - AC switch OFF, then DC switch OFF. Wait 5 min and verify absence of voltage before opening.")
DNT = "DO NOT TOUCH the equipment until the ground fault is located - normally grounded metal may be energized."

# ---------------- Solectria PVI TL (Table 8-2 LCD messages)
PV_ = lambda sec, page, table="Table 8-2": S("sol_pvi", sec, page, table)

F("sol-pvi-iso", ["pvi"], "ISOLATIONERR", "protection", "Insulation resistance low (PV to ground)",
  definition="Insulation resistance between PV and ground is below the ISOProtection setting (default 100 kΩ).",
  causes=["Damaged conductor / connector insulation", "Moisture in connectors or boxes", "Faulty module"],
  steps=["Record the message and time; note weather (morning dew is common).",
         "Shut down safely, open all string fuse holders.",
         "Close one string at a time and restart; the string that brings the error back is leaking.",
         "Inspect that string: connectors, homerun, module junction boxes; insulation-test if needed.",
         "ISOResist is adjustable in a hidden menu - only change it with Solectria support."],
  src=PV_("8 Troubleshooting", 109), quick=["Open all string fuses", "Add one string at a time", "Find the leaking string", "Repair, then restart"],
  why="The inverter measures PV+ and PV- to ground before connecting. Wet or nicked insulation lowers that resistance.",
  cautions=[SOL_OFF, DNT], flow="sol-iso", keywords="isolation insulation iso riso ground fault leakage moisture 0090")

F("sol-pvi-gfci", ["pvi"], "GFCIERR", "protection", "Leakage current high (GFCI)",
  alias="Also: FAULT0090 (dynamic leakage current high)",
  definition="Residual (leakage) current to ground above the GFCI limit - static default 540 mA (0.2 s).",
  steps=["Use the same string-isolation procedure as ISOLATIONERR.",
         "FAULT0090 (dynamic leakage) is found the same way - add strings back one at a time.",
         "Check for pinched conductors at racking, conduit entries and combiner terminals."],
  src=PV_("8 Troubleshooting", 110), quick=["Isolate strings", "Add back one at a time", "Inspect the leaking string"],
  cautions=[SOL_OFF, DNT], flow="sol-iso", keywords="gfci leakage residual current ground fault 0090 dynamic", related=["sol-pvi-iso"])

F("sol-pvi-gridv", ["pvi"], "GRIDV.OUTLIM", "protection", "Grid voltage out of range",
  steps=["Measure AC line-to-line voltage with a CAT III meter and compare with the LCD.",
         "Check AC connections, breaker and AC switch.", "If the grid is back in range, restart."],
  src=PV_("8 Troubleshooting", 108), quick=["Measure AC", "Check AC connections", "Restart when in range"],
  flow="sol-grid", keywords="grid voltage high low gridv outlim ac")

F("sol-pvi-gridf", ["pvi"], "GRIDF.OUTLIM", "protection", "Grid frequency out of range",
  steps=["Check AC wiring and the frequency shown on the LCD.", "If within limits, restart."],
  src=PV_("8 Troubleshooting", 108), quick=["Check AC wiring", "Compare frequency", "Restart"],
  flow="sol-grid", keywords="grid frequency hz gridf outlim", related=["sol-pvi-gridv"])

F("sol-pvi-pvrev", ["pvi"], "PVxREVERSE", "protection", "PV string reverse polarity (x = MPPT 1-3)",
  steps=["Turn the DC switch OFF and open the fuse holders for that MPPT.",
         "Measure each string's polarity at the fuse holders to find the reversed one.", "Correct the wiring, then restart."],
  src=PV_("8 Troubleshooting", 110), quick=["DC OFF, open fuses", "Measure polarity per string", "Fix the reversed string"],
  cautions=["Never open a fuse holder under load - DC switch OFF first."], keywords="reverse polarity pv1 pv2 pv3 string backwards")

F("sol-pvi-pvov", ["pvi"], "PVxVOLTOVER", "protection", "PV input over-voltage (x = 1-3)",
  steps=["PV open-circuit voltage must stay below 1000 V - measure it.",
         "If the LCD reads within 2% of your meter, the string is too long: remove modules.",
         "If the LCD disagrees with the meter by more than 2%, the inverter is suspect - contact support."],
  src=PV_("8 Troubleshooting", 111), quick=["Measure Voc", "< 1000 V required", "Remove modules if too long"],
  keywords="over voltage voc cold string length 1000")

F("sol-pvi-pvoc", ["pvi"], "PVxOVERCURRENT", "protection", "PV input over-current (x = 1-3)",
  steps=["Check PV input current against the design.", "Power-cycle the inverter.", "If it does not clear, the inverter needs replacement."],
  src=PV_("8 Troubleshooting", 111), quick=["Check PV current", "Power-cycle", "Replace if it persists"], keywords="over current pv input amps")

F("sol-pvi-temp", ["pvi"], "TEMPOVER", "protection", "Over-temperature",
  steps=["Check ambient temperature, air inlets and the installation location (sun, clearance).",
         "Check the fans.", "Wait 30 minutes; contact support if it keeps happening."],
  src=PV_("8 Troubleshooting", 108), quick=["Check ambient & airflow", "Check fans", "Wait 30 min"], keywords="temperature hot overtemp heat")

F("sol-pvi-extfan", ["pvi"], "EXTFANERR", "alarm", "External cooling fan failure",
  steps=["Wait 5 minutes, check the fan blades for obstruction.",
         "Power-cycle. If output is above 50% of rated, watch the fan.",
         "Fan spinning → replace the inverter. Not spinning → measure the fan supply pins: < 6 Vdc → replace inverter; > 6 Vdc → replace the fan."],
  src=PV_("8 Troubleshooting", 105), quick=["Check blades", "Power-cycle", "Fan supply < 6 V → inverter; > 6 V → fan"],
  keywords="fan external cooling extfan")

F("sol-pvi-intfan", ["pvi"], "IntFanErr", "alarm", "Internal fan fault",
  steps=["Internal fan is not serviceable in the field - replace the inverter (contact support)."],
  src=PV_("8 Troubleshooting", 107), quick=["Contact support - replace inverter"], keywords="internal fan")

F("sol-pvi-spd", ["pvi"], "WARN0040 / WARN0100", "warning", "DC / AC surge protector (SPD)",
  alias="WARN0040 = DC SPD · WARN0100 = AC SPD",
  steps=["Look at the SPD module window: red → replace the SPD module.", "Green → reseat the module.",
         "Otherwise contact service."],
  src=PV_("8 Troubleshooting", 107), quick=["Red window → replace", "Green → reseat"], keywords="spd surge lightning 0040 0100")

F("sol-pvi-arc", ["pvi"], "ARC PROTECT", "fault", "Arc fault detected",
  alias="Also: ARCBOARD ERR (arc board error)",
  steps=["Inspect DC connectors and homeruns for damage or loose terminations.",
         "Check the arc board logic connector.", "Run the arc test: Control Command > ARC Detect (ARC Clear is in the same menu).",
         "If it recurs, contact service (ARCBOARD ERR may need the arc board or wire box replaced)."],
  src=PV_("8 Troubleshooting", 111), quick=["Inspect DC connections", "Check arc board connector", "Run ARC Detect", "Recurs → service"],
  cautions=[SOL_OFF], keywords="arc afci arcboard arc protect")

F("sol-pvi-bus", ["pvi"], "PROTECT0090 / PROTECT0110", "fault", "Bus over-voltage",
  alias="Also: FAULT0020 (hardware) · FAULT0130 (total bus)",
  steps=["Turn both switches OFF, wait 1 minute, restart.", "If it does not clear, the inverter needs replacement / support."],
  src=PV_("8 Troubleshooting", 108), quick=["Both switches OFF 1 min", "Restart", "Persists → replace"], keywords="bus overvoltage 0090 0110 0020 0130")

F("sol-pvi-busimb", ["pvi"], "PROTECT0070 / FAULT0110", "fault", "Bus imbalance",
  steps=["Raise IDCmax (example from the manual: 400 mA) with support guidance.", "Replace the inverter if the alarm persists."],
  src=PV_("8 Troubleshooting", 108), keywords="bus imbalance 0070 0110 idcmax")

F("sol-pvi-relay", ["pvi"], "PROTECT0020 / FAULT0100", "fault", "Grid relay error / fault",
  steps=["Power-cycle (both switches OFF, then ON).", "If it does not clear, replace the inverter."],
  src=PV_("8 Troubleshooting", 108), keywords="relay grid contactor 0020 0100")

F("sol-pvi-dci", ["pvi"], "PROTECT0170 / PROTECT0180", "fault", "DC injection high / DCI sampling offset",
  steps=["0170 DCI high: raise DCImax (example 400 mA) with support guidance; replace if not cleared.",
         "0180 sampling offset: recalibrates at start; replace if it repeatedly fails to start."],
  src=PV_("8 Troubleshooting", 109), keywords="dci dc injection offset 0170 0180")

F("sol-pvi-internal", ["pvi"], "Internal PROTECT / FAULT codes", "fault", "Internal hardware / self-test faults",
  alias="PROTECT0030 · 0100 · 0150 · 0230 · FAULT0060 · 0080 · 0150",
  definition="Inverter over-current, leakage-sensor, MCU, CPLD, hardware over-current and open-loop self-test faults.",
  steps=["Power-cycle: both switches OFF, wait, then ON.", "If the code returns, contact Solectria support - most need inverter replacement "
         "(0100 may be a filter-board replacement)."],
  src=PV_("8 Troubleshooting", 112), keywords="0030 0100 0150 0230 0060 0080 cpld mcu self test internal")

F("sol-pvi-comm", ["pvi"], "COMMERR", "alarm", "Internal communication failed",
  alias="Also: TEMPSENSORERR / WARN0050 · EEPROMERR / WARN0030",
  steps=["Check internal wire terminals, wait 5 minutes, power-cycle AC.",
         "Temperature-sensor or EEPROM messages: same power-cycle, then contact support."],
  src=PV_("8 Troubleshooting", 105), keywords="commerr internal communication eeprom tempsensor 0050 0030")

F("sol-pvi-dark", ["pvi"], "POWER LED off / LCD dark", "led", "No POWER LED and no display",
  steps=["Turn the external AC breaker OFF and the DC switch OFF.", "Check PV input voltage and polarity at the fuse holders.",
         "Restore and restart once PV voltage is present and correct."],
  src=PV_("8.1 LED status", 104, "Table 8-1"), keywords="dark no power led lcd blank")

F("sol-pvi-gridled", ["pvi"], "GRID LED blinking", "led", "Grid fault indication",
  steps=["Turn the AC breaker OFF and the DC switch OFF.", "Check grid voltage and AC cable connections."],
  src=PV_("8.1 LED status", 104, "Table 8-1"), flow="sol-grid", keywords="grid led blinking flashing")

# ---------------- Solectria XGI 1000 / 1500 event codes (same scheme on both)
XG_ = lambda sec, page, table="": S("sol_x1k", sec, page, table)
XN = " Same table in the XGI 1500 guide (pp. 53-57)."

F("sol-xgi-c7", XGI, "Critical 7", "fault", "Ground fault - excessive leakage current",
  definition="Critical event: AC output stops and cannot self-recover. Red Power Fault + yellow Maintenance LEDs." + XN,
  steps=["DO NOT TOUCH the equipment.", "Have a qualified person locate and repair the ground fault (string by string at the combiner).",
         "Clear the event and restart only after repair."],
  src=XG_("7 Event Codes - Critical", 64), quick=["Do not touch", "Qualified person locates fault", "Repair, then restart"],
  cautions=[DNT], flow="sol-iso", keywords="ground fault leakage critical 7 gfdi")

F("sol-xgi-c8", XGI, "Critical 8", "fault", "Ground fault - isolation resistance low",
  definition="Critical event: insulation resistance to ground below the allowable limit." + XN,
  steps=["DO NOT TOUCH the equipment.", "Check the array for an unintended ground reference.",
         "Isolate source circuits at the combiner and insulation-test to find the leak."],
  src=XG_("7 Event Codes - Critical", 65), quick=["Do not touch", "Look for unintended ground reference", "Isolate & insulation-test"],
  cautions=[DNT], flow="sol-iso", keywords="isolation insulation resistance critical 8", related=["sol-xgi-c7"])

F("sol-xgi-c4", XGI, "Critical 4", "fault", "ARC fault detected (DC series arc)",
  steps=["Inspect and repair the PV array and DC wiring (connectors, terminations).", "Clear the fault and re-test.",
         "If it returns with no visible cause, contact support."],
  src=XG_("7 Event Codes - Critical", 64), cautions=[SOL_OFF], keywords="arc afci critical 4")

F("sol-xgi-c5", XGI, "Critical 5", "fault", "AC contactor failure",
  steps=["Power-cycle the inverter.", "Contact support if it does not clear."],
  src=XG_("7 Event Codes - Critical", 64), keywords="contactor relay critical 5")

F("sol-xgi-c6", XGI, "Critical 6", "fault", "Critical over-temperature",
  steps=["Confirm the external fans are clear of debris and running.", "If fans are not running, contact support for replacement."],
  src=XG_("7 Event Codes - Critical", 64), keywords="temperature hot fan critical 6")

F("sol-xgi-c1", XGI, "Critical 1-3", "fault", "Software parameter load / internal communication failure",
  steps=["Update firmware (xgi.solar), power-cycle.", "Contact support if it persists."],
  src=XG_("7 Event Codes - Critical", 64), keywords="software parameter internal communication critical 1 2 3 firmware")

F("sol-xgi-c9", XGI, "Critical 9-12", "fault", "Internal hardware / self-check failure",
  alias="9 hardware · 10 ground-fault detection self check · 11 operational self check · 12 startup self check",
  steps=["Power-cycle the inverter.", "Contact support if the event returns."],
  src=XG_("7 Event Codes - Critical", 65), keywords="hardware self check critical 9 10 11 12")

F("sol-xgi-w3", XGI, "Warning 3 / 4", "warning", "Islanding / open phase detected",
  definition="Warning event: output stops but the inverter self-recovers. Only the yellow Maintenance LED lights.",
  steps=["Verify AC on all three phases with a CAT III meter.", "Check AC fuses / breakers and conductors.",
         "AC present on all phases but the inverter won't connect → contact support."],
  src=XG_("7 Event Codes - Warning", 65), quick=["Measure all 3 phases", "Check AC fuses/breakers", "AC OK → support"],
  flow="sol-grid", keywords="islanding open phase loss warning 3 4")

F("sol-xgi-w5", XGI, "Warning 5-13", "warning", "AC frequency / voltage out of range",
  alias="5-8 frequency (low 1, very low 2, high 1, very high 2) · 9-13 voltage (low 1-3, high 1-2)",
  steps=["Measure voltage / frequency with a CAT III meter.",
         "Differs from the inverter reading by more than 2% → contact support.",
         "Otherwise wait for the grid to recover (5-minute restart delay)."],
  src=XG_("7 Event Codes - Warning", 66), quick=["Measure with CAT III meter", "> 2% difference → support", "Else wait for grid"],
  flow="sol-grid", keywords="frequency voltage grid high low warning 5 6 7 8 9 10 11 12 13")

F("sol-xgi-w28", XGI, "Warning 28", "gateway", "Network fault",
  steps=["Check both Ethernet connections are fully seated (shielded Cat6, ≤ 100 m per link).",
         "Confirm the Wi-Fi antennas are mounted vertically.", "Check the gateway gets a DHCP address."],
  src=XG_("7 Event Codes - Warning", 67), flow="sol-xgi-net", keywords="network ethernet wifi gateway warning 28 offline")

F("sol-xgi-w1", XGI, "Warning 1 / 2 / 24-27", "warning", "Internal over-current, PLL, operation or communication fault",
  steps=["Power-cycle the inverter.", "Contact support if it recurs."],
  src=XG_("7 Event Codes - Warning", 65), keywords="pll phase lock over current operation communication warning 1 2 24 25 26 27")

F("sol-xgi-w29", XGI, "Warning 29-31", "warning", "Software update / unauthorized access / invalid configuration",
  steps=["29: power-cycle, retry the update, contact support.", "30: check for malicious access attempts on the network.",
         "31: confirm the value entered is allowed and re-enter it."],
  src=XG_("7 Event Codes - Warning", 67), keywords="software update unauthorized access invalid configuration warning 29 30 31")

F("sol-xgi-i1", XGI, "Info 1 / 2", "warning", "Power derating (temperature / customer command)",
  definition="Information event: inverter keeps producing, no LED.",
  steps=["1: check external fans (replace if needed) and that ambient temperature is normal.",
         "2: confirm a derate was requested (utility / plant controller); if not, contact support."],
  src=XG_("7 Event Codes - Information", 68), keywords="derate derating temperature command info 1 2")

F("sol-xgi-i3", XGI, "Info 3-5", "warning", "Shutdown command (remote / AC switch / digital input)",
  steps=["3 remote: reconnect to the grid from the GUI (Connect to Grid).", "4 AC switch: turn the AC switch ON.",
         "5 digital input: remove the shutdown signal on the I/O port."],
  src=XG_("7 Event Codes - Information", 68), keywords="shutdown command remote digital input ac switch info 3 4 5 not producing")

# ---------------- Tigo TS4 + RSS Transmitter (symptoms)
TG_ = lambda sec, table="": W("tigo_man", sec, table)
TIGO_WAIT = "After a rapid shutdown, wait 60 s before disconnecting DC connectors or opening the DC disconnect."

F("tigo-zero", ["tigo"], "String 0.0 V", "led", "Tigo string reads 0 V (open circuit)",
  definition="With no active transmitter each TS4 should pass 0.6 V - 0 V means an open in the string.",
  steps=["Disconnect the string from the inverter and from any parallel strings before measuring.",
         "Visually inspect modules, TS4 units, wiring and connectors.", "Locate the open with standard tests (half-split the string).",
         "At the bad position use the module-level check (TS4 output vs module output)."],
  src=TG_("Troubleshooting - string-level"), quick=["Isolate the string", "Inspect", "Find the open", "Module-level check"],
  cautions=[TIGO_WAIT], flow="tigo-rsd", keywords="tigo zero 0v open circuit string ts4")

F("tigo-safe", ["tigo"], "0.6 V per TS4 (transmitter ON)", "led", "Tigo units not passing full voltage",
  definition="Transmitter is on but the string stays at the safety voltage (0.6 V × TS4s).",
  steps=["Confirm compatibility and design limits (≤ 10 strings/core, ≤ 30 modules/string, ≤ 150 A/core, ≤ 1000 ft loop).",
         "Confirm the homeruns pass through the core with the same polarity and the transmitter is ON.",
         "Use the RSS Signal Detector at the TS4s. An open circuit also blocks the signal.",
         "Energize one string at a time through the core to the inverter; contact Tigo if it persists."],
  src=TG_("Troubleshooting - module-level"), quick=["Check limits", "Core polarity", "Signal Detector", "One string at a time"],
  flow="tigo-rsd", keywords="tigo 0.6 safety voltage keep alive no signal transmitter ts4 not turning on")

F("tigo-low", ["tigo"], "< 0.6 V × modules", "led", "Tigo string voltage too low (transmitter OFF)",
  steps=["With the transmitter OFF, measure the string: expect 0.6 V × number of TS4s.",
         "Lower → find the TS4 positions reading 0 V.",
         "At each: shut down, wait 60 s, disconnect the TS4 output; 0 V for ~30 s then 0.6 V means a short / wiring error.",
         "Check module output alone (between 16 V and Voc) - module OK + TS4 at 0 V → TS4 suspect; swap with a known-good unit."],
  src=TG_("Troubleshooting - module-level"), cautions=[TIGO_WAIT], flow="tigo-rsd", keywords="tigo low voltage short ts4 module")

F("tigo-tx-err", ["tigo"], "PST: Red ON, Green OFF", "led", "RSS Transmitter (PST) error - not transmitting",
  steps=["Remove power from ALL transmitters.", "Verify all wiring is correct and terminals are torqued.", "Re-power and check the LEDs."],
  src=W("tigo_qg", "LED status"), keywords="tigo transmitter pst red led error not transmitting")

F("tigo-tx-dark", ["tigo"], "Transmitter LEDs off", "led", "RSS Transmitter has no power",
  steps=["Check the AC feed to the control power supply (same branch as the inverter) and the 12 V output.",
         "Check the supply-to-transmitter wiring (newer units label PWR GND as -12V).",
         "Original RSS: Power ON + Signal OFF → power-cycle; if Signal stays off, contact Tigo."],
  src=W("tigo_pst", "Troubleshooting"), keywords="tigo transmitter dark no led power supply 12v")

F("tigo-sync", ["tigo"], "PST green LEDs not in unison", "led", "Multi-transmitter site out of sync",
  steps=["Check the interconnection wiring between transmitters: each output to the next unit's input.",
         "Look for reversed or disconnected interconnects.",
         "One Follower not blinking while the others are in unison → check that unit's interconnect and power."],
  src=W("tigo_pst", "Troubleshooting"), keywords="tigo pst leader follower sync unison crosstalk multiple transmitters")

# ---------------- APsmart RSD + Transmitter-PLC
AP_ = lambda sec, table="": W("aps_man", sec, table)

F("aps-signal", ["aps"], "Signal LED not blinking", "led", "APsmart Transmitter-PLC not transmitting",
  definition="Normal: Power LED lit and Signal LED blinking. No blinking = no heartbeat, so every RSD stays shut down.",
  steps=["If the Power LED is also off, check the power supply first (see next entry).",
         "Check the core wiring to the transmitter (Core 1 / Core 2 terminals).",
         "Confirm the transmitter / emergency-stop breaker is ON."],
  src=AP_("Transmitter-PLC installation"), flow="aps-rsd", keywords="apsmart signal led transmitter heartbeat not blinking")

F("aps-power", ["aps"], "Power LED off", "led", "APsmart Transmitter-PLC has no power",
  steps=["Check the AC feed: the transmitter supply must be on the same AC branch circuit as the inverter.",
         "Check the 12 Vdc output of the 85-264 Vac / 180-550 Vac supply and its wiring to V+ / V-.",
         "An emergency-stop button, if fitted, cuts this power on purpose."],
  src=AP_("Transmitter-PLC installation"), flow="aps-rsd", keywords="apsmart power led off supply 12v branch circuit")

F("aps-low", ["aps"], "String < 0.6 V × RSDs", "led", "APsmart open-air string check fails",
  steps=["Expected open-air voltage: 0.6-1 V per RSD × number of RSDs.",
         "Lower → check RSD input/output connections and connector types (must match the RSD's connectors).",
         "Never short-circuit RSD outputs. Faulty RSDs are not field-repairable - RMA through APsmart support."],
  src=AP_("RSD-S-PLC installation"), flow="aps-rsd", keywords="apsmart rsd low voltage open air string check")

F("aps-safe", ["aps"], "Safe voltage with transmitter ON", "led", "APsmart RSDs not turning on",
  steps=["Signal LED blinking? If not, fix the transmitter first.",
         "Only PV+ (or only PV-) conductors through the core - never one of each.",
         "Within limits: ≤ 30 modules/string, strings per core by cable size, ≤ 1500 ft loop, core current rating.",
         "Install order: all RSDs connected before the transmitter is powered - power-cycle the transmitter if not."],
  src=AP_("Installation notes"), flow="aps-rsd", keywords="apsmart rsd off safe voltage no heartbeat inverter won't start")

# ================================================================ FLOWS
FLOW("sol-off", "Solectria: safe shutdown", SOL_ALL,
     "Isolate a PVI TL or XGI inverter before opening it.", PV_("Important safety instructions", 9, ""), "s0", {
         "s0": ask("Which inverter?", [("PVI TL (25-60 kW, LCD + 4 LEDs)", "p1"), ("XGI 1000 / XGI 1500", "x1")]),
         "p1": do("Record the LCD fault message, then turn the inverter OFF from the LCD (or remotely).", "p2", page=9, doc="sol_pvi"),
         "p2": do("Turn OFF the external AC breaker and the inverter AC switch.", "p3", page=9, doc="sol_pvi"),
         "p3": ask("Check MPPT current on the LCD. Below 20 A (or low sun)?",
                   [("Yes", "p4"), ("No - still high", "p3w")], page=9, doc="sol_pvi"),
         "p3w": end("Do not operate the DC switch under high current. Wait for lower irradiance (or curtail) and re-check.", "wait",
                    page=9, doc="sol_pvi"),
         "p4": do("Turn the DC switch OFF.", "v1", page=9, doc="sol_pvi"),
         "x1": do("Disconnect from Grid in the GUI if reachable, then turn the AC switch OFF, then the DC switch OFF.", "v1",
                  page=59, doc="sol_x15", detail="XGI maintenance sequence: AC switch first, then DC switch."),
         "v1": do("Wait 5 minutes for stored energy to discharge.", "v2", page=7, doc="sol_pvi"),
         "v2": end("Verify absence of voltage (AC and DC) with a rated meter before opening. Use PPE.", "ok", page=7, doc="sol_pvi",
                   warn="PV strings stay energized in daylight up to the fuses / combiner."),
     }, icon="shield", category="safety")

FLOW("sol-iso", "Solectria ground / isolation fault", SOL_ALL,
     "ISOLATIONERR · GFCIERR · FAULT0090 · XGI Critical 7 / 8 - find the leaking string.", PV_("8 Troubleshooting", 109), "g0", {
         "g0": do("Treat the equipment as energized: do not touch the enclosure or racking until the fault is found.", "g1",
                  warn="Ground faults can energize normally grounded metal."),
         "g1": ask("Which inverter?", [("PVI TL", "p1"), ("XGI 1000 / 1500", "x1")]),
         "p1": do("Safe shutdown (DC switch OFF), then open every string fuse holder.", "p2", page=109, doc="sol_pvi"),
         "p2": do("Close ONE string, restart, and watch whether the message returns. Repeat string by string.", "p3",
                  page=109, doc="sol_pvi", expect="ISOLATIONERR trips below ISOProtection (default 100 kΩ) · GFCI static default 540 mA"),
         "p3": ask("Found the string that brings the fault back?", [("Yes", "loc"), ("No / intermittent", "wet")]),
         "x1": do("Qualified person: open the source-circuit fuses at the combiner and check the array for an unintended ground reference.", "x2",
                  page=65, doc="sol_x1k"),
         "x2": do("Insulation-test each source circuit (inverter isolated) to find the low-resistance circuit.", "x3",
                  detail="Background (not from manual): test at the array's rated test voltage and compare circuits against each other - the outlier is usually the fault."),
         "x3": ask("Found the faulted circuit?", [("Yes", "loc"), ("No / intermittent", "wet")]),
         "loc": do("Inside that string: inspect connectors, homerun, conduit entries, racking pinch points and module junction boxes.", "fix"),
         "fix": end("Repair or replace the damaged part, then restore strings and clear the event.", "fix"),
         "wet": end("Moisture-related faults often show in the morning. Troubleshoot while the fault is active; if it can't be found, contact Solectria support.",
                    "service"),
     }, icon="ground")

FLOW("sol-grid", "Solectria grid voltage / frequency", SOL_ALL,
     "GRIDV / GRIDF.OUTLIM, GRID LED blinking, XGI Warning 3-13.", XG_("7 Event Codes - Warning", 65), "a1", {
         "a1": do("Measure AC voltage on all three phases and the frequency with a CAT III meter at the inverter AC terminals.", "a2",
                  page=65, doc="sol_x1k"),
         "a2": ask("Is a phase missing or zero?", [("Yes", "open"), ("No - all present", "a3")]),
         "open": end("Check AC fuses / breakers and conductors upstream; restore the phase.", "fix", page=65, doc="sol_x1k"),
         "a3": ask("Does your meter agree with the inverter's reading within 2%?", [("Yes", "a4"), ("No - more than 2% off", "cal")],
                   page=66, doc="sol_x1k"),
         "cal": end("Measurement disagreement - contact Solectria support.", "service", page=66, doc="sol_x1k"),
         "a4": ask("Is the grid itself outside the trip limits?", [("Yes", "wait"), ("No - grid looks normal", "a5")]),
         "wait": end("Wait for the grid to recover. PVI restarts automatically; XGI waits 5 minutes after the grid returns.", "wait",
                     page=32, doc="sol_x15"),
         "a5": end("Check AC connections and torque, then restart. If it repeats with a normal grid, contact support.", "service",
                   page=108, doc="sol_pvi"),
     }, icon="grid")

FLOW("sol-xgi-net", "Solectria XGI network / monitoring", XGI,
     "Network & Communication LED off, Warning 28, or no data at the DAS.", XG_("6 Communication", 41), "n1", {
         "n1": do("Check both Ethernet ports in the Wire Box are seated. Shielded Cat6 only, ≤ 100 m (328 ft) between devices.", "n2",
                  page=41, doc="sol_x1k"),
         "n2": do("Confirm the Wi-Fi antennas are mounted vertically.", "n3", page=67, doc="sol_x1k"),
         "n3": ask("Is the cluster's gateway inverter getting a DHCP address from the site LAN?", [("Yes", "n4"), ("No / unsure", "dhcp")],
                   page=43, doc="sol_x15"),
         "dhcp": end("The gateway configures itself when it receives a DHCP address - fix the LAN / DHCP side first.", "fix",
                     page=43, doc="sol_x15"),
         "n4": do("Open xgi.solar (Wi-Fi SSID XGI-00-006 or Ethernet) and confirm every inverter is in the Inverter List. Allow up to 10 min for discovery.", "n5",
                  page=62, doc="sol_x1k"),
         "n5": ask("Is the problem a third-party DAS / SCADA that can't read the inverters?", [("Yes", "das"), ("No - fixed", "ok")]),
         "das": end("XGI has no RS485: connect the DAS over Ethernet outside the cluster LAN, via port forwarding (external ports 1702-1752) "
                    "or a static route to the inverter's cluster IP on port 502.", "fix", page=46, doc="sol_x1k"),
         "ok": end("Network restored.", "ok"),
     }, icon="network")

FLOW("sol-pvi-commission", "Commission Solectria PVI TL", ["pvi"],
     "Pre-checks, first power-up, Modbus ID, arc test and RSD setting.", PV_("6 Commissioning", 68, ""), "c1", {
         "c1": do("Mechanical: bracket secure, knockouts and conduit entries sealed, conductors landed and torqued, DC switch OFF.", "c2",
                  page=68, doc="sol_pvi"),
         "c2": do("Electrical: AC breaker sized correctly, AC voltage within range, DC polarity correct on every string.", "c3",
                  page=69, doc="sol_pvi"),
         "c3": ask("String open-circuit voltage below 1000 Vdc on every string?", [("Yes", "c4"), ("No", "c3x")],
                   page=69, doc="sol_pvi", expect="With APsmart RSDs OFF, each module reads 0.6 V - re-check Voc once the RSD transmitter is powered"),
         "c3x": end("Too many modules in series - fix the string design before energizing.", "danger", page=69, doc="sol_pvi"),
         "c4": do("Turn ON the site AC breaker, close the PV fuse holders, then turn ON the DC switch.", "c5", page=69, doc="sol_pvi"),
         "c5": do("With enough PV, the POWER LED lights and the LCD shows 'sys checking'. Set language and time; grid standard defaults to IEEE 1547.", "c6",
                  page=69, doc="sol_pvi"),
         "c6": do("Set the Modbus address (unique, 1-128) and baud (default 9600): Setting → System Parameters → Communication Setting.", "c7",
                  page=71, doc="sol_pvi", detail="Setting menu password per the manual (1111 shown in the commissioning section)."),
         "c7": do("Run the arc-fault test: Control Command → ARC Detect.", "c8", page=76, doc="sol_pvi"),
         "c8": ask("Module-level rapid shutdown on this site?", [("Yes", "c9"), ("No", "c10")]),
         "c9": do("Enable rapid shutdown (Setting → Others Parameters → RapidShutdownEn) and confirm the strings reach full Voc once the transmitter is powered.", "c10",
                  page=98, doc="sol_pvi", detail="Default is Disable in Table 7-11 - confirm on site."),
         "c10": end("Confirm RUN and GRID LEDs on, FAULT off, and output current on all three phases.", "ok", page=65, doc="sol_pvi"),
     }, icon="power", category="commission")

FLOW("sol-xgi-commission", "Commission Solectria XGI 1000 / 1500", XGI,
     "Pre-energization checks, start-up, First Time Start Wizard and cluster.", XG_("5 Start-up", 52), "c1", {
         "c1": do("Pre-checks: mounting and torque, all conductors, AC and DC switches OFF, AC breaker sizing.", "c2", page=52, doc="sol_x1k"),
         "c2": do("Confirm AC voltage in range and clockwise phase rotation; DC polarity correct.", "c3", page=52, doc="sol_x1k"),
         "c3": ask("String Voc within the inverter limit?", [("Yes", "c4"), ("No", "cx")], page=52, doc="sol_x1k",
                   expect="XGI 1000: < 1000 Vdc · XGI 1500: ≤ 1500 Vdc absolute max"),
         "cx": end("Fix the string design before energizing.", "danger"),
         "c4": do("Site AC breaker ON → close PV fuses → inverter AC switch ON → DC switch ON.", "c5", page=52, doc="sol_x1k"),
         "c5": ask("Ready LED on, Maintenance and Power Fault off?", [("Yes", "c6"), ("No", "lk")], page=53, doc="sol_x1k"),
         "lk": end("Read the event code (Critical / Warning) in xgi.solar and look it up in this app.", "fix"),
         "c6": do("Join the gateway's Wi-Fi (default SSID XGI-00-006), open xgi.solar, log in and run the First Time Start Wizard.", "c7",
                  page=53, doc="sol_x1k"),
         "c7": do("Multi-inverter: confirm every inverter appears in the Inverter List (allow 10 min), then name inverters, set the time zone and cluster name / SSID.", "c8",
                  page=62, doc="sol_x1k"),
         "c8": do("XGI 1500 commissioning test: open the PV disconnect - output must stop within 10 cycles (0.16 s); close it - the 5-minute restart timer starts.", "c9",
                  page=32, doc="sol_x15"),
         "c9": end("Confirm Ready, Network & Communication and Power LEDs on, then measure output current.", "ok", page=53, doc="sol_x1k"),
     }, icon="power", category="commission")

FLOW("tigo-rsd", "Tigo rapid shutdown troubleshooting", ["tigo"],
     "TS4-A-F / TS4-A-2F strings at 0 V, stuck at 0.6 V, or too low.", TG_("Troubleshooting"), "t0", {
         "t0": ask("Transmitter LEDs first - what do you see?",
                   [("Normal (green blinking)", "t1"), ("PST: red ON, green OFF", "terr"), ("No LEDs", "tpow")],
                   doc="tigo_qg"),
         "terr": end("Error, not transmitting: remove power from ALL transmitters, verify wiring and torque, re-power.", "fix", doc="tigo_qg"),
         "tpow": end("No power: check the AC feed (same branch as the inverter), the 12 V supply and its wiring.", "fix", doc="tigo_pst"),
         "t1": do("Turn the transmitter OFF (or the inverter AC if the transmitter is built in). Wait 60 s, then measure each string open-air.", "t2",
                  expect="0.6 V × number of TS4s"),
         "t2": ask("String reading with the transmitter OFF?",
                   [("≈ 0.6 V × TS4s", "t3"), ("0 V", "open"), ("Above 0 but too low", "low")]),
         "open": end("Open circuit in the string: isolate it, inspect, and half-split to find the open; then check that TS4 and module.", "fix"),
         "low": do("Find TS4 positions reading 0 V. At each: shut down, wait 60 s, disconnect the TS4 output and measure.", "low2",
                   expect="0 V for ~30 s then 0.6 V = the unit was shorted or mis-wired"),
         "low2": ask("Module alone between 16 V and Voc but the TS4 output stays 0 V?", [("Yes", "rep"), ("No - module output wrong", "mod")]),
         "rep": end("TS4 suspect: swap in a known-good unit to confirm, then replace.", "replace"),
         "mod": end("The module is at fault - replace the module.", "replace"),
         "t3": do("Turn the transmitter ON and measure again.", "t4", expect="Module Voc × modules"),
         "t4": ask("Do the strings reach full voltage?", [("Yes", "good"), ("No - stay at 0.6 V per TS4", "sig")]),
         "sig": do("Check limits (≤ 10 strings/core, ≤ 30 modules/string, ≤ 150 A/core, ≤ 1000 ft loop) and that all homeruns pass through the core with the SAME polarity.", "sig2"),
         "sig2": do("Use the RSS Signal Detector at the TS4s (LED turns yellow + beep when the keep-alive is present). Energize one string at a time through the core.", "sig3"),
         "sig3": end("Still no signal with correct wiring and normal LEDs → contact Tigo support.", "service"),
         "good": end("Tigo hardware is OK. If production is still low, look at shade, soiling or the inverter.", "ok"),
     }, icon="power")

FLOW("aps-rsd", "APsmart rapid shutdown troubleshooting", ["aps"],
     "RSD-S-PLC / RSD-D not turning on, or Transmitter-PLC LEDs wrong.", AP_("Transmitter-PLC installation"), "a0", {
         "a0": ask("Transmitter-PLC LEDs?",
                   [("Power ON, Signal blinking", "a1"), ("Power ON, Signal not blinking", "nosig"), ("Power OFF", "pw")]),
         "pw": end("Check the power supply first: AC feed on the inverter's branch circuit, 12 Vdc output, V+ / V- wiring, emergency stop.", "fix"),
         "nosig": end("Transmitter isn't working: check core wiring and the transmitter breaker, power-cycle; replace the transmitter if Signal never blinks.", "fix"),
         "a1": do("Turn the transmitter OFF and measure each string open-air.", "a2", expect="0.6-1 V per RSD × number of RSDs"),
         "a2": ask("Within range?", [("Yes", "a3"), ("Lower", "low")]),
         "low": end("Check RSD input/output connections and that every connector matches the RSD's connector type. Faulty RSDs → RMA (not repairable).", "fix"),
         "a3": do("Turn the transmitter ON and measure again.", "a4"),
         "a4": ask("Strings at full Voc?", [("Yes", "ok"), ("No - still at safe voltage", "lim")]),
         "lim": do("Core wiring: only PV+ (or only PV-) through the core, never one of each. Check strings per core by cable size, ≤ 30 modules/string, ≤ 1500 ft loop.", "lim2"),
         "lim2": end("Correct wiring / limits and power-cycle the transmitter (RSDs must be installed before it is powered). Persists → APsmart support.", "service"),
         "ok": end("RSD system is working.", "ok"),
     }, icon="power")

FLOW("tigo-commission", "Commission Tigo TS4 rapid shutdown", ["tigo"],
     "Verify safety voltage, then full voltage with the RSS Transmitter on.", TG_("Testing rapid shutdown"), "k1", {
         "k1": do("Before the transmitter is energized: install every TS4 and confirm every homerun passes through the core with the same polarity.", "k2",
                  doc="tigo_man"),
         "k2": do("Measure each string open-air with the transmitter OFF.", "k3", expect="0.6 V × TS4s (string < 30 V)"),
         "k3": do("Power the transmitter (same AC branch as the inverter). PST: Leader red ON + green blinking, Followers red OFF + green blinking.", "k4",
                  doc="tigo_qg"),
         "k4": do("Measure again: strings should reach module Voc × modules. Then start the inverter.", "k5"),
         "k5": do("Test: switch off the transmitter (or the inverter AC if built in) and confirm strings drop to 0.6 V per TS4.", "k6"),
         "k6": end("Record the readings. Remember: wait 60 s after shutdown before disconnecting DC.", "ok"),
     }, icon="power", category="commission")

FLOW("aps-commission", "Commission APsmart rapid shutdown", ["aps"],
     "Install order, open-air check, transmitter LEDs and shutdown test.", AP_("Installation notes"), "k1", {
         "k1": do("Install and connect every RSD before powering the Transmitter-PLC. Don't connect homeruns to the inverter until string tests are done.", "k2"),
         "k2": do("Open-air check of each string with the transmitter OFF.", "k3", expect="0.6-1 V per RSD × RSDs"),
         "k3": do("Core: PV+ only (or PV- only) through it; mount so it can't swing. Transmitter supply on the inverter's AC branch circuit.", "k4"),
         "k4": do("Power the transmitter: Power LED on, Signal LED blinking. Strings should then reach full Voc.", "k5"),
         "k5": do("Shutdown test: open the transmitter breaker (or emergency stop) and confirm strings fall back to the safe voltage.", "k6"),
         "k6": end("Record the readings.", "ok"),
     }, icon="power", category="commission")

# ================================================================ ARTICLES
ART("sol-comms", "sol", "Solectria monitoring & third-party DAS",
    "PVI TL on RS485 / SunSpec; XGI on Ethernet clusters - and how a SCADA reads each.",
    [sec("PVI TL (25-60 kW)", [
        "Modbus RTU and SunSpec Modbus over RS485 (also HTTPS/XML via the network card).",
        "RS485: 5-pin input P7, 3-pin output P9, debug port P8. Shielded twisted pair (Belden 9841 / 3106A) or CAT-5e.",
        "Termination: switch S1 ON adds 120 Ω - at the end of the chain.",
        "Modbus ID 1-128 (unique), 9600 baud default: Setting → System Parameters → Communication Setting.",
        "Ethernet Network Card (ENC-G4 or later) handles up to 32 inverters and sends data to SolrenView / YConnect Pro."]),
     sec("XGI 1000 / XGI 1500", [
        "Ethernet only - no RS485. Shielded Cat6, ≤ 100 m (328 ft) between devices; two interchangeable Ethernet ports.",
        "Inverters form a cluster with auto-assigned cluster IPs; one gateway inverter (DHCP) links the cluster to the LAN / internet.",
        "Local UI at xgi.solar over Wi-Fi (default SSID XGI-00-006) or Ethernet.",
        "Third-party DAS sits outside the cluster LAN: port forwarding (external ports 1702-1752) or static routing to cluster-IP:502.",
        "16-pin I/O port = shutdown and auxiliary power inputs, not communication."]),
     sec("Mixed fleets", bg=True, bullets=[
        "Background: PVI chains need an RS485 port on the logger; XGI needs an Ethernet route into the cluster - plan both if a site has both families.",
        "Keep PVI chains separate from other brands' RS485 buses (each bus has one master and one baud rate)."])],
    [S("sol_pvi", "4 Communication installation", 60), S("sol_x1k", "6 Communication", 41)], SOL_ALL)

ART("rsd-sunspec", "multi", "Module-level rapid shutdown: Tigo & APsmart",
    "How SunSpec PLC rapid shutdown works, what to measure, and which pairs are certified.",
    [sec("How it works", [
        "A transmitter puts a 'keep-alive' (heartbeat) signal on the DC homeruns through a core (current transformer).",
        "Each module-level receiver (Tigo TS4-A-F / -2F, APsmart RSD-S-PLC / RSD-D) stays ON only while it hears the signal.",
        "The transmitter is powered from the inverter's AC branch: lose AC (or open the RSD switch / E-stop) → signal stops → modules drop to the safety voltage.",
        "Safety voltage: Tigo 0.6 V per TS4 · APsmart 0.6-1 V per RSD (open-air check)."]),
     sec("Limits side by side", table=[
        ["", "Tigo RSS", "APsmart Transmitter-PLC"],
        ["Modules per string", "≤ 30", "≤ 30"],
        ["Per core", "≤ 10 strings, ≤ 150 A", "29 mm: ≤ 15 strings, 160 A · 11 mm: 75 A"],
        ["Loop length", "≤ 1000 ft", "≤ 1500 ft (450 m)"],
        ["Through the core", "All homeruns same polarity", "PV+ only or PV- only"],
        ["Normal LEDs", "Green blinking (PST: red ON = Leader)", "Power ON, Signal blinking"]]),
     sec("Solectria PVI TL certified pairs (YSS matrix rev 5)", table=[
        ["Inverter", "APsmart RSD-S-PLC & RSD-D", "Tigo TS4-A-F (fw 6.7+) & TS4-A-2F"],
        ["PVI 25TL-480-R", "Inverter + wire box PVI-25TL-480-APS20", "External Tigo RSS Transmitter"],
        ["PVI 25TL-208", "Wire box PVI-25TL-208WB-APS", "External Tigo RSS Transmitter"],
        ["PVI 36TL-480-V2 / 50TL / 60TL", "APsmart-equipped wire box (see matrix for P/N)", "External Tigo RSS Transmitter"]],
        note="Devices not listed are not approved by YSS. Using an external Tigo (or NEP) transmitter with an APsmart wire box: DC and AC OFF, "
             "then disconnect the APsmart transmitter's power (36/50/60TL and 25TL-208: transmitter-to-supply wires; 25TL-480: the two core wires)."),
     sec("Field tips", bg=True, bullets=[
        "Background: measure with the transmitter OFF first - a correct safety voltage proves every receiver and connector before you chase signal problems.",
        "Background: two transmitters on parallel homeruns can cross-talk; Tigo PST links transmitters as Leader / Followers for that reason."])],
    [W("sol_rsd", "Compatibility matrix"), W("tigo_man", "Troubleshooting"), W("aps_man", "Technical data")],
    ["tigo", "aps", "pvi"])

# ================================================================ LED PANELS (rule-based decoders; first matching rule wins)
LOOK_SOL = "/?tab=lookup&model=brand:sol"
PANELS = [
    {"id": "pvi", "brand": "sol", "models": ["pvi"], "title": "Solectria PVI TL - LED panel", "face": "Solectria PVI TL",
     "leds": [
         {"id": "power", "label": "POWER", "color": "green", "states": {"on": "DC power available", "off": "DC power not available"}},
         {"id": "run", "label": "RUN", "color": "green",
          "states": {"on": "Grid-tied generation", "flash": "Derated (0.5 s on / 1.6 s off)", "off": "Other status or no supply"}},
         {"id": "grid", "label": "GRID", "color": "green",
          "states": {"on": "Grid normal", "flash": "Grid fault (0.5 s on / 1.6 s off)", "off": "Power supply not working"}},
         {"id": "fault", "label": "FAULT", "color": "red",
          "states": {"off": "No fault, or no power", "slow": "Warning / alarm (0.5 s on / 2 s off)",
                     "fast": "Protective action (0.5 s on / 0.5 s off)", "on": "Fault occurred"}}],
     "default": {"power": "on", "run": "on", "grid": "on", "fault": "off"},
     "rules": [
         {"when": {"fault": ["fast"]}, "kind": "danger", "head": "Protective action",
          "detail": "A protection is active - read the LCD message and look it up.", "link": LOOK_SOL},
         {"when": {"fault": ["on"]}, "kind": "danger", "head": "Fault",
          "detail": "Read the LCD message. Most internal faults: power-cycle, then contact support.", "link": LOOK_SOL},
         {"when": {"fault": ["slow"]}, "kind": "caution", "head": "Warning / alarm",
          "detail": "Read the LCD message (fan, SPD, sensor, EEPROM...) and look it up.", "link": LOOK_SOL},
         {"when": {"power": ["off"]}, "kind": "caution", "head": "No DC power",
          "detail": "POWER LED and LCD dark: AC breaker OFF, DC switch OFF, then check PV voltage and polarity (Table 8-1)."},
         {"when": {"grid": ["flash"]}, "kind": "caution", "head": "Grid fault",
          "detail": "AC breaker OFF and DC switch OFF; check grid voltage and AC cable connections.", "link": "/flow/sol-grid"},
         {"when": {"grid": ["off"]}, "kind": "caution", "head": "GRID LED off",
          "detail": "Table 5-1: power supply not working. Check the AC side and restart."},
         {"when": {"run": ["flash"]}, "kind": "info", "head": "Derated running", "detail": "Producing, but at reduced power."},
         {"when": {"run": ["on"]}, "kind": "ok", "head": "Normal operation", "detail": "Grid-tied and generating."},
         {"when": {}, "kind": "info", "head": "Not generating yet",
          "detail": "DC available and grid normal but not tied - start-up ('sys checking') or another operating state."}],
     "notes": ["Same four-LED layout and flash timing as the CPS SCA panel."],
     "src": S("sol_pvi", "5 LED indicators", 65, "Table 5-1")},
    {"id": "xgi", "brand": "sol", "models": XGI, "title": "Solectria XGI - LED status panel", "face": "Solectria XGI 1000 / 1500",
     "leds": [
         {"id": "ready", "label": "Ready", "color": "yellow", "states": {"on": "Initialized, ready to operate", "off": "Not ready"}},
         {"id": "net", "label": "Network", "color": "yellow", "states": {"on": "Network & communication working", "off": "Offline"}},
         {"id": "power", "label": "Power", "color": "yellow", "states": {"on": "Generating AC power", "off": "Not generating"}},
         {"id": "maint", "label": "Maint.", "color": "yellow", "states": {"off": "No service needed", "on": "Needs maintenance / service"}},
         {"id": "pfault", "label": "Power Fault", "color": "red", "states": {"off": "No power fault", "on": "Power fault - may be a hazard"}}],
     "default": {"ready": "on", "net": "on", "power": "on", "maint": "off", "pfault": "off"},
     "rules": [
         {"when": {"pfault": ["on"]}, "kind": "danger", "head": "Critical event",
          "detail": "Output stopped and the inverter can't self-recover. Read the Critical code in xgi.solar. Codes 7 / 8 = ground fault: do not touch.",
          "link": LOOK_SOL + "&q=critical"},
         {"when": {"maint": ["on"]}, "kind": "caution", "head": "Warning event",
          "detail": "Output stopped; the inverter self-recovers when the condition clears. Read the Warning code.",
          "link": LOOK_SOL + "&q=warning"},
         {"when": {"ready": ["off"]}, "kind": "info", "head": "Not ready",
          "detail": "Not initialized - check the AC and DC switches and that PV is available."},
         {"when": {"power": ["on"], "net": ["on"]}, "kind": "ok", "head": "Normal operation",
          "detail": "Ready, Network & Communication and Power on; Maintenance and Power Fault off."},
         {"when": {"power": ["on"]}, "kind": "caution", "head": "Producing - network offline",
          "detail": "Check Ethernet, antennas and the gateway (Warning 28).", "link": "/flow/sol-xgi-net"},
         {"when": {}, "kind": "info", "head": "Ready, not producing",
          "detail": "Low PV, the 5-minute restart timer, or a shutdown command (Info 3-5: remote, AC switch, digital input).",
          "link": LOOK_SOL + "&q=shutdown"}],
     "notes": ["Information events (derating, shutdown commands) light no LED - check the event log."],
     "src": S("sol_x1k", "1 LED status panel", 8, "Table 1-2")},
    {"id": "tigo_pst", "brand": "tigo", "models": ["tigo"], "title": "Tigo RSS Transmitter (Pure Signal)", "face": "Tigo RSSx PST",
     "leds": [
         {"id": "red", "label": "Red", "color": "red", "states": {"on": "On", "off": "Off"}},
         {"id": "green", "label": "Green", "color": "green", "states": {"blink": "Flashing", "off": "Off"}}],
     "default": {"red": "on", "green": "blink"},
     "rules": [
         {"when": {"red": ["on"], "green": ["blink"]}, "kind": "ok", "head": "Leader (transmitter 1) - normal",
          "detail": "Sending the keep-alive. On multi-transmitter sites all green LEDs should blink in unison."},
         {"when": {"red": ["off"], "green": ["blink"]}, "kind": "ok", "head": "Follower (transmitters 2-10) - normal",
          "detail": "Normal operation. Not in unison with the Leader → check the interconnect wiring."},
         {"when": {"red": ["on"], "green": ["off"]}, "kind": "danger", "head": "Error - not transmitting",
          "detail": "Remove power from ALL transmitters, verify wiring and torque, then re-power.", "link": "/flow/tigo-rsd"},
         {"when": {}, "kind": "caution", "head": "No LEDs - no power",
          "detail": "Check the AC feed, the 12 V DIN-rail supply and its wiring.", "link": "/flow/tigo-rsd"}],
     "notes": [],
     "src": W("tigo_qg", "LED status")},
    {"id": "tigo_rss", "brand": "tigo", "models": ["tigo"], "title": "Tigo RSS Transmitter (original)", "face": "Tigo RSS Transmitter",
     "leds": [
         {"id": "power", "label": "Power", "color": "green", "states": {"on": "Solid", "off": "Off"}},
         {"id": "signal", "label": "Signal", "color": "green", "states": {"blink": "Blinking", "off": "Off"}}],
     "default": {"power": "on", "signal": "blink"},
     "rules": [
         {"when": {"power": ["on"], "signal": ["blink"]}, "kind": "ok", "head": "On and sending keep-alive", "detail": "Normal."},
         {"when": {"power": ["on"]}, "kind": "caution", "head": "Powered, not signalling",
          "detail": "Power-cycle the transmitter; if Signal stays off, contact Tigo support.", "link": "/flow/tigo-rsd"},
         {"when": {}, "kind": "caution", "head": "Off or unpowered",
          "detail": "Check wiring, the power supply and the AC feed.", "link": "/flow/tigo-rsd"}],
     "notes": ["LED colors shown are illustrative - the manual names them Power and Signal."],
     "src": W("tigo_man", "Troubleshooting - RSS Transmitter")},
    {"id": "aps_tx", "brand": "aps", "models": ["aps"], "title": "APsmart Transmitter-PLC", "face": "APsmart Transmitter-PLC",
     "leds": [
         {"id": "power", "label": "Power", "color": "green", "states": {"on": "Lit", "off": "Off"}},
         {"id": "signal", "label": "Signal", "color": "green", "states": {"blink": "Blinking", "off": "Not blinking"}}],
     "default": {"power": "on", "signal": "blink"},
     "rules": [
         {"when": {"power": ["on"], "signal": ["blink"]}, "kind": "ok", "head": "Normal - heartbeat on",
          "detail": "RSDs receive the heartbeat and keep modules connected."},
         {"when": {"power": ["on"]}, "kind": "danger", "head": "Transmitter not working",
          "detail": "No heartbeat - every RSD stays shut down. Check core wiring and the transmitter breaker; power-cycle.",
          "link": "/flow/aps-rsd"},
         {"when": {}, "kind": "caution", "head": "No power - check the supply first",
          "detail": "AC feed on the inverter's branch circuit, 12 Vdc supply output, V+ / V- wiring, emergency stop.",
          "link": "/flow/aps-rsd"}],
     "notes": ["LED colors shown are illustrative - the manual names them Power and Signal."],
     "src": W("aps_man", "Transmitter-PLC installation")},
]
