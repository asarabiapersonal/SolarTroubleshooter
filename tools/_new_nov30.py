# ================================================================ NEW DOCUMENTS (Nov 30 2026)
# Exec'd by build_pack.py after _new_nov28.py (shares its namespace: F, FLOW, ask/do/end, ART/sec, S, W, DOCS, MODELS,
# PANELS, FLOWS, ARTICLES). Manuals become models, fault codes, LED panels, guides and "Install" articles. Documents
# that are NOT manuals (datasheets, drawings, Modbus maps, app notes) go to each manufacturer's "Useful info" articles.
# Page numbers are the printed page footers (they equal the PDF page in all of these files).

DOCS.update({
    # ---- CPS manuals
    "sch100": {"title": "CPS SCH100/125KTL-DO/US-600 & SCH100KTL-DO/US-480 - Installation and Operation Manual",
               "short": "SCH100/125 manual", "rev": "Rev 1.9 (Feb 2024)", "brand": "cps", "pdf_offset": 0,
               "file": "CPS-SCH100-125KTL-DO-US-600-480-Manual-Rev-1.9.pdf"},
    "sch200": {"title": "CPS SCH200K-T-US-480 / SCH250K-T-US-600 PV Inverter - User Manual",
               "short": "SCH200/250 manual", "rev": "Aug 2026", "brand": "cps", "pdf_offset": 0,
               "file": "CPS-SCH200-250K-T-US-PV-Inverter-User-Manual-August-2026.pdf"},
    # ---- Solectria manuals
    "sol_2328": {"title": "Solectria PVI 23TL & PVI 28TL - Installation and Operation Manual", "short": "PVI 23-28TL manual",
                 "rev": "DOCR-070365-E", "brand": "sol", "pdf_offset": 0, "file": "pvi_23-28tl_installation_and_operation_manual.pdf"},
    "sol_36": {"title": "Solectria PVI 36TL - Installation and Operation Manual", "short": "PVI 36TL manual",
               "rev": "DOCR-070588-H", "brand": "sol", "pdf_offset": 0,
               "file": "docr-070588-h_installation_and_operation_manual_for_pvi-36tl.pdf"},
    "sol_5060f": {"title": "Yaskawa Solectria PVI 50TL / PVI 60TL - Installation and Operation Manual", "short": "PVI 50/60TL manual (Rev F)",
                  "rev": "DOCR-070645-F (2018)", "brand": "sol", "pdf_offset": 0, "file": "USESI_589072_installation_instructions.pdf"},
    "sol_50100": {"title": "Solectria PVI 50KW, 60KW, 75KW, 85KW, 100KW - Installation and Operation Manual", "short": "PVI 50-100KW manual",
                  "rev": "DOCR-070233-D (2017)", "brand": "sol", "pdf_offset": 0,
                  "file": "docr-070233-d_manual_installation_and_operation_pvi_50-100kw.pdf"},
    # ---- Solectria non-manual documents (Useful info)
    "sol_mb": {"title": "Modbus Communications for PVI 14-36TL Inverters", "short": "PVI 14-36TL Modbus map",
               "rev": "DOCR-070809-B (2017)", "brand": "sol", "pdf_offset": 0, "file": "modbus_documentation_pvi_14-36tl_inverters.pdf"},
    "sol_ds1436": {"title": "PVI 14TL / 20TL / 23TL / 28TL / 36TL - Datasheet", "short": "PVI 14-36TL datasheet",
                   "rev": "DOCR-070252-L (Apr 2015)", "brand": "sol", "pdf_offset": 0, "file": "pvi_14-36tl_datasheet.pdf"},
    "sol_dd2336": {"title": "PVI 23-36TL Product Dimension Drawing", "short": "PVI 23-36TL drawing",
                   "rev": "2015-10-23", "brand": "sol", "pdf_offset": 0, "file": "new_solectria_pvi23-36tl_dimension_drawing-1.pdf"},
    "sol_ci5060": {"title": "PVI 50TL / 60TL Customer Interface Drawings", "short": "PVI 50/60TL drawing",
                   "rev": "engineering draft", "brand": "sol", "pdf_offset": 0, "file": "pvi50-60tl_customerinterfacedrawings.pdf"},
    # ---- SolarEdge non-manual documents (Useful info)
    "se_wave": {"title": "SolarEdge Home Wave Inverter, single phase with SetApp - Datasheet (North America)", "short": "SE Home Wave datasheet",
                "rev": "DS-000153-NAM (Feb 2024)", "brand": "se", "pdf_offset": 0,
                "file": "se-solaredge-home-wave-inverter-single-phase-with-setapp-datasheet-nam.pdf"},
    "se_clear": {"title": "Clearance Guidelines for Mounting Three Phase Inverters - Application Note", "short": "SE clearance note",
                 "rev": "v2.0 (Nov 2026)", "brand": "se", "pdf_offset": 0, "file": "se-clearance-guidelines-for-multiple-inverter-mounting.pdf"},
})

# ================================================================================================ CPS SCH100/125
MODELS += [
    {"id": "sch100", "brand": "cps", "name": "CPS SCH100/125KTL-DO/US-600 · SCH100KTL-DO/US-480", "short": "SCH 100/125kW",
     "doc": "sch100", "has_faults": True,
     "specs": [
         ["Models", "SCH100KTL-DO/US-600 · SCH125KTL-DO/US-600 · SCH100KTL-DO/US-480"],
         ["Max DC input voltage", "1500 Vdc"],
         ["Operating DC range", "600 V models: 860-1450 Vdc · 480 V model: 750-1450 Vdc"],
         ["Full-power MPPT range", "600 V models: 870-1300 Vdc · 480 V model: 760-1300 Vdc (derates above 1300 V)"],
         ["Start-up voltage", "900 Vdc"],
         ["MPPT / max PV", "1 MPPT · max PV power 187.5 kW · max PV current 275 A"],
         ["Wire-box options", "Distributed: 20 fused source circuits (± fused) · Centralized: 1 circuit, 1-2 terminations per pole"],
         ["Rated AC output", "100 kW / 125 kW / 100 kW (600 / 600 / 480 V)"],
         ["Max apparent power", "100 kVA (111 kVA @ PF > 0.9) · 125 kVA (132 kVA @ PF > 0.95) · 100 kVA (105.3 kVA @ PF > 0.95)"],
         ["AC voltage range", "600 V: 528-660 Vac · 480 V: 423-528 Vac · 57-63 Hz · PF ±0.8"],
         ["Max AC current", "100K-600: 96.3/106.8 A · 125K-600: 120.3/127.0 A · 100K-480: 120.3/126.7 A · max OCPD 200 A"],
         ["Efficiency", "99.1 / 98.9% max · 98.5 / 98.0% CEC · night < 4 W"],
         ["User interface", "4 LEDs + CPS Connect Pro app over Wi-Fi (no LCD)"],
         ["Monitoring", "Modbus RS485 (PLC option) · CPS Flex Gateway, 1 per 32 inverters"],
         ["Environment", "NEMA 4X · -30 to +60 °C, derating from 45 °C (125 kW from 42 °C at PF 0.95) · 2500 m"],
         ["Dimensions / weight", "Distributed 1150 × 616 × 250 mm · centralized 1000 × 616 × 250 mm · inverter 55 kg + wire-box 25 kg (dist.) / 15 kg (cent.)"],
         ["Mounting", "15-90° from horizontal"],
     ],
     "spec_note": "Source: SCH100/125KTL manual Rev 1.9 datasheet (pp. 82-85). Delta grids must NOT be corner-grounded (p.84).",
     "spec_src": {"doc": "sch100", "sec": "Datasheet", "page": 82}},
    {"id": "sch200", "brand": "cps", "name": "CPS SCH200K-T-US-480 · SCH250K-T-US-600", "short": "SCH 200/250kW",
     "doc": "sch200", "has_faults": True,
     "specs": [
         ["Models", "SCH200K-T-US-480 · SCH250K-T-US-600"],
         ["Max DC input voltage", "1500 Vdc"],
         ["Operating DC range", "860-1450 Vdc · start-up 900 V / 250 W"],
         ["Full-power MPPT range", "900-1300 Vdc (derates above 1300 V) · 1 MPPT"],
         ["Max PV power / Isc", "200K: 340 kW · 250K: 425 kW · max Isc 450 A"],
         ["Wire-box options", "Distributed: 30 fused circuits (30 A fuses supplied) · Centralized: 1 circuit, up to 2 terminations per pole"],
         ["Rated AC output", "200 kW (200/210 kVA) @ 480 V · 250 kW (250/264 kVA) @ 600 V"],
         ["AC voltage range", "480 V: 423-528 Vac · 600 V: 528-660 Vac · PF ±0.8"],
         ["Max AC current / OCPD", "200K: 241/253 A · 250K: 241/254 A · max OCPD 400 A"],
         ["Efficiency", "98.5 / 98.8% max · 98.0 / 98.4% CEC · night < 11 / < 16 W"],
         ["User interface", "4 LEDs (COM, RUN, GRID, FAULT) + MatriCloud app over Bluetooth (stay within 5 m)"],
         ["Monitoring", "Modbus RS485 (CPS register map)"],
         ["Environment", "-30 to +60 °C, derating from 42 °C · 4000 m · < 80 dBA"],
         ["Dimensions / weight", "Power head 723 × 840 × 355 mm, 79.5 kg · wire-box 587 × 840 × 355 mm, 48 kg · vertical mounting only"],
         ["AC terminations", "M12 studs, 350-750 kcmil · N #12-1/0 AWG"],
         ["DC terminations", "Distributed #14-#8 AWG Cu · centralized up to 600 kcmil, 2 per pole"],
         ["AFCI", "Distributed wire-boxes only"],
     ],
     "spec_note": "Source: SCH200/250K manual (Aug 2026) datasheet pp. 114-115. Conflict: the datasheet footnote says delta must be corner-grounded, but p.44 says grounded delta is NOT allowed. Treat delta as not allowed and confirm with CPS.",
     "spec_src": {"doc": "sch200", "sec": "Datasheet", "page": 114}},
]

SCH = ["sch100", "sch200"]
LOOK_SCH = "/?tab=lookup&model=brand:cps"
K1 = lambda page, table="": S("sch100", "6.2 Fault and Troubleshooting", page, table)
K2 = lambda page, table="": S("sch200", "7.2 Common Faults and Troubleshooting", page, table)
SCH_RESTART = "Restart: power-cycle both the AC and DC switches. Wait 1 minute between OFF and ON so all energy discharges."
SCH_STRINGS = ["Turn OFF the AC switch to disconnect the inverter from the grid.",
               "Open the fuse holders (fuse drawers) so the PV strings are separated. Test the strings with a string test set.",
               "Add ONE string and start the inverter. If there's no alarm, turn the AC switch OFF, add the next string and start again.",
               "Continue until you find the string that triggers the alarm, then trace its wiring for leakage to earth ground."]
SCH_FUSE_WARN = "Don't open a fuse holder until you have verified there is no current in that string (> 0.25 A = leave it closed)."
SCH_OFF = "Shut down first: app OFF → AC feed breaker → AC switch → DC switch only when MPPT current < 125 A (see the SCH safe-shutdown guide)."


def sch_restart(model, code, title, src, type="protection", alias="", kw=""):
    F(f"{model}-{code.lower()}", [model], code, type, title,
      [SCH_RESTART, "If the inverter cannot clear the fault, replace the inverter."], src, alias=alias,
      quick=["AC + DC OFF · wait 1 min · ON", "Won't clear → replace inverter"], cautions=[SCH_OFF], keywords=kw + " " + model)


# ---- SCH100 alarms / warnings (Tables 6-3, 6-4)
F("sch100-commerr", ["sch100"], "CommErr", "alarm", "Internal communication failure",
  ["Observe for 5 minutes to see whether the alarm clears automatically.", "Turn OFF the 3-phase power supply and reboot the system.",
   "Contact CPS customer service."], K1(74, "Table 6-3"), definition="Communication inside the inverter failed.",
  causes=["Poor contact at the terminal-block connectors of the internal communication wires."],
  quick=["Wait 5 min", "Power-cycle", "Call CPS"], keywords="communication internal sch100 125kw")
for _c, _t in (("ExtFanErr", "External cooling fan failure"), ("IntFanErr", "Internal fan failure")):
    F("sch100-" + _c.lower(), ["sch100"], _c, "alarm", _t,
      ["Observe for 5 minutes to see whether the alarm clears automatically.", "Check for foreign objects on the fan blades.",
       "Turn OFF the 3-phase power supply and reboot the system.", "Contact CPS customer service."],
      K1(75, "Table 6-3"), causes=["Fan blocked.", "Fan service life expired.", "Fan connector making poor contact."],
      quick=["Wait 5 min", "Clear the blades", "Power-cycle", "Call CPS"], keywords="fan cooling sch100 125kw")
F("sch100-w0030", ["sch100"], "Warn0030", "warning", "Internal alarm (EEPROM)", alias="EepromErr",
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.", "Contact CPS customer service."],
  src=K1(75, "Table 6-4"), quick=["Wait 5 min", "Call CPS"], keywords="eeprom memory sch100")
F("sch100-w0040", ["sch100"], "Warn0040 / Warn0100", "warning", "DC / AC SPD fault (reserved)", alias="DC SPD / AC SPD fault",
  steps=["The manual lists both alarms as reserved: alarms seen in the field can be ignored."], src=K1(75, "Table 6-4"),
  quick=["Reserved - can be ignored per manual"], keywords="spd surge 0040 0100 sch100")
F("sch100-w0050", ["sch100"], "Warn0050", "warning", "Temperature sensor error", alias="TempSensorErr",
  steps=["Observe the temperature display (app).", "Turn OFF the 3-phase power supply and reboot the system.", "Contact CPS customer service."],
  src=K1(75, "Table 6-4"), quick=["Check temps in the app", "Power-cycle", "Call CPS"], keywords="temperature sensor sch100")
# ---- SCH100 protections (Table 6-5)
for _c, _t, _a in (("Protect0090", "Bus over-voltage", "bus over voltage"), ("Protect0030", "Inverter over-current", "inverter over current"),
                   ("Protect0020", "Grid relay error", "grid relay error"), ("Protect0150", "Mini MCU fault", "mini MCU fault"),
                   ("Protect0110", "Bus over-voltage (firmware)", "bus over voltage (FW)"),
                   ("Protect0100", "Leakage-current sensor fault", "sensor fault of leakage current")):
    sch_restart("sch100", _c, _t, K1(75, "Table 6-5"), alias=_a, kw=_a)
sch_restart("sch100", "Protect0230", "Open-loop self-test fault", K1(76, "Table 6-5"), alias="inverter open-loop self-test fault", kw="self test")
F("sch100-p0070", ["sch100"], "Protect0070 / Protect0170", "protection", "Bus imbalance / DCI high",
  ["Raise the DCImax limit (for example 400 mA) so the inverter has more room to cope with impedance and voltage imbalance between grid phases.",
   "If the alarm still occurs after the adjustment, replace the inverter."], K1(76, "Table 6-5"),
  quick=["Raise DCImax (e.g. 400 mA)", "Still trips → replace inverter"], keywords="bus imbalance dci high injection 70 170 sch100")
F("sch100-gridv", ["sch100"], "GridV.OutLim", "protection", "Grid voltage out of limits",
  ["Make sure the grid connection is good.", "Restart the inverter."], K1(76, "Table 6-5"),
  quick=["Check AC connections", "Restart"], keywords="grid voltage utility sch100")
F("sch100-gridf", ["sch100"], "GridF.OutLim", "protection", "Grid frequency out of limits",
  ["Check the AC wire connections.", "Check that the AC frequency is in range.",
   "Check the measured frequency (the manual says 'LCD' - on this model read it in the app). If it's within limits, restart the inverter."],
  K1(76, "Table 6-5"), quick=["Check AC wiring", "Frequency in range? → restart"], keywords="grid frequency hz sch100")
F("sch100-tempover", ["sch100"], "TempOver", "protection", "Over-temperature protection",
  ["Confirm the ambient temperature is within the operating range.", "Check whether the air inlet is blocked.",
   "Check whether a fan is blocked.", "Check that the installation location is appropriate.",
   "Observe for 30 minutes to see whether the alarm clears automatically.", "Contact CPS customer service."],
  K1(76, "Table 6-5"), quick=["Ambient -30 to +60 °C?", "Inlet / fans clear?", "Spacing per manual?", "Wait 30 min"],
  why="Full power to 45 °C (125 kW model: 42 °C at PF 0.95). Stacked units need the 50 sq in chimney and baffles described in the install article.",
  keywords="temperature hot overtemp heat sch100")
F("sch100-p0180", ["sch100"], "Protect0180", "protection", "DCI sampling offset",
  ["If the inverter can start up, recalibrate.", "If it keeps reporting this alarm and can't start up, replace the inverter."],
  K1(76, "Table 6-5"), quick=["Starts? → recalibrate", "Won't start → replace"], keywords="dci offset sampling 180 sch100")
F("sch100-iso", ["sch100"], "IsolationErr", "protection", "Insulation resistance low", SCH_STRINGS, K1(76, "Table 6-5"),
  quick=["AC OFF · open fuse drawers", "Add one string at a time", "Trace the faulted string to ground"], cautions=[SCH_FUSE_WARN],
  flow="sch-iso", keywords="isolation insulation riso ground fault leakage sch100", related=["sch100-gfci", "sch100-f0090"])
F("sch100-gfci", ["sch100"], "GFCIErr", "protection", "Leakage current high", SCH_STRINGS, K1(76, "Table 6-5"),
  quick=["AC OFF · open fuse drawers", "Add one string at a time", "Trace the faulted string to ground"], cautions=[SCH_FUSE_WARN],
  flow="sch-iso", keywords="gfci leakage residual ground current sch100", related=["sch100-iso"])
F("sch100-pvrev", ["sch100"], "PV Reverse", "protection", "PV input reverse connection",
  ["Turn the DC switch OFF.", "Open the fuse holder to isolate the PV strings.",
   "Use a meter to find which string is connected with reverse polarity.", "Correct the string connection."], K1(77, "Table 6-5"),
  quick=["DC OFF", "Open fuse holders", "Find the reversed string", "Fix polarity"],
  why="Installation section: a reversed string puts about 2 × Voc across the fuse and blows it. Check polarity with a 1500 V-rated meter before fitting fuses.",
  keywords="reverse polarity backwards sch100")
F("sch100-pvoc", ["sch100"], "PV Over current", "protection", "PV over-current",
  ["Check the PV input current.", SCH_RESTART, "If the inverter cannot clear the fault, replace the inverter."], K1(77, "Table 6-5"),
  quick=["Check PV current", "AC + DC OFF · wait 1 min · ON", "Won't clear → replace"], keywords="pv overcurrent current sch100")
F("sch100-pvov", ["sch100"], "PVVoltOver", "protection", "PV over-voltage",
  ["Measure the voltage at the DC terminals in the wire-box and compare it with the Measurement reading. Open-circuit PV voltage must be below 1500 V.",
   "If the display isn't within 2% of the meter, replace the inverter.", "If it is within 2%, change the number of modules in the string."],
  K1(77, "Table 6-5"), quick=["Meter vs app reading", "Off by > 2% → replace", "Within 2% → shorten strings (Voc < 1500 V)"],
  keywords="pv overvoltage voc 1500 sch100")
# ---- SCH100 faults (Table 6-6)
for _c, _t, _a in (("Fault0130", "Bus over total voltage", "bus over total voltage"), ("Fault0100", "Grid relay fault", "grid relay fault"),
                   ("Fault0080", "Bus hardware over-current", "bus hardware over current fault"), ("Fault0060", "CPLD fault", "CPLD fault"),
                   ("Fault0020", "Bus over-voltage (hardware)", "bus over volt hardware"), ("Fault0150", "Open-loop self-check failure", "open-loop self-check failure")):
    sch_restart("sch100", _c, _t, K1(77, "Table 6-6"), type="fault", alias=_a, kw=_a)
F("sch100-f0110", ["sch100"], "Fault0110", "fault", "Bus imbalance",
  ["Raise the DCImax limit (for example 400 mA) to cope with grid-phase imbalance.", "If the alarm still occurs, replace the inverter."],
  K1(78, "Table 6-6"), quick=["Raise DCImax (e.g. 400 mA)", "Still trips → replace"], keywords="bus imbalance 110 sch100")
F("sch100-f0090", ["sch100"], "Fault0090", "fault", "Dynamic leakage current high", SCH_STRINGS, K1(78, "Table 6-6"),
  quick=["AC OFF · open fuse drawers", "Add one string at a time", "Trace the faulted string"], cautions=[SCH_FUSE_WARN],
  flow="sch-iso", keywords="dynamic leakage ground 90 sch100", related=["sch100-iso"])
# ---- SCH100 LED symptoms (Table 6-2)
F("sch100-led-dark", ["sch100"], "POWER LED off", "led", "The POWER LED doesn't light up",
  ["Turn OFF the external AC breaker.", "Turn OFF the DC switch.", "Check the PV input voltage and polarity."],
  S("sch100", "6.1 LED Fault and Troubleshooting", 74, "Table 6-2"), quick=["AC breaker OFF", "DC switch OFF", "Check PV voltage & polarity"],
  why="Start-up needs about 900 Vdc on the array. POWER flashing (not off) means AC is present but there is no PV power.",
  keywords="power led off dark no power sch100")
F("sch100-led-grid", ["sch100"], "GRID LED blinking", "led", "The GRID LED is blinking",
  ["Turn OFF the external AC breaker.", "Turn OFF the DC switch.",
   "Check that the grid voltage is normal and the AC-side cable connections are correct and secure."],
  S("sch100", "6.1 LED Fault and Troubleshooting", 74, "Table 6-2"), quick=["AC breaker OFF", "DC switch OFF", "Check grid & AC wiring"],
  keywords="grid led blinking flashing sch100")

# ================================================================================================ CPS SCH200/250
F("sch200-commerr", ["sch200"], "CommErr / Warn0050", "warning", "Internal communication failure / temperature sensor error",
  alias="TempSensorErr",
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.", "Turn off the 3-phase working power supply and reboot the system.",
         "Contact CPS customer service."], src=K2(105, "Table 7-2"), quick=["Wait 5 min", "Power-cycle", "Call CPS"],
  keywords="communication internal temperature sensor warn0050 sch200 250kw")
F("sch200-fan", ["sch200"], "ExtFanErr / IntFanErr", "warning", "Cooling fan failure",
  ["Observe for 5 minutes to see whether the alarm clears automatically.", "Check for foreign objects on or in the fan blades.",
   "Turn off the 3-phase working power supply and reboot the system.", "Contact CPS customer service."], K2(105, "Table 7-2"),
  quick=["Wait 5 min", "Clear the blades", "Power-cycle", "Call CPS"],
  why="Maintenance (p.108): clean the vent and check the fans; the fan cover is held by 4 screws.", keywords="fan cooling external internal sch200")
F("sch200-w0030", ["sch200"], "Warn0030", "warning", "EEPROM error", alias="EepromErr",
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.", "Contact CPS customer service."],
  src=K2(105, "Table 7-2"), quick=["Wait 5 min", "Call CPS"], keywords="eeprom memory sch200")
for _c, _t, _a in (("Protect0000", "Bus over-voltage", "bus over voltage"), ("Protect0240", "Inverter over-current", "inverter over current"),
                   ("Protect0130", "Grid relay error", "grid relay error"), ("Protect0230", "Mini MCU fault", "mini MCU fault"),
                   ("Protect0300", "Bus over-voltage (firmware)", "bus over voltage firmware"),
                   ("Protect0390", "Leakage-current sensor fault", "leakage current sensor fault")):
    sch_restart("sch200", _c, _t, K2(105, "Table 7-3"), alias=_a, kw=_a)
F("sch200-iso", ["sch200"], "IsolationErr / GFCIErr", "protection", "Insulation resistance low / leakage current high",
  SCH_STRINGS, K2(105, "Table 7-3"), quick=["AC OFF · open fuse holders", "Add one string at a time", "Trace the faulted string to ground"],
  cautions=[SCH_FUSE_WARN], flow="sch-iso", keywords="isolation insulation gfci leakage ground fault sch200", related=["sch200-fault0650"])
F("sch200-gridv", ["sch200"], "GridV.OutLim", "protection", "Grid voltage out of limits",
  ["Check that the grid connection is good.", "Restart the inverter.", "If the fault doesn't clear, contact CPS customer service."],
  K2(106, "Table 7-3"), quick=["Check AC connections", "Restart", "Call CPS"], keywords="grid voltage utility sch200")
F("sch200-gridf", ["sch200"], "GridF.OutLim", "protection", "Grid frequency out of limits",
  ["Check the AC wire connections and that the AC frequency is in range.",
   "Check the measured frequency (display / app). If it's within limits, restart the inverter."],
  K2(106, "Table 7-3"), quick=["Check AC wiring", "Frequency in range? → restart"], keywords="grid frequency hz sch200")
F("sch200-tempover", ["sch200"], "TempOver", "protection", "Over-temperature protection",
  ["Confirm the ambient temperature is within the operating range.", "Check whether the air inlet is blocked.", "Check whether a fan is blocked.",
   "Check the installation location meets the environmental requirements.", "Observe for 30 minutes to see whether the alarm clears automatically.",
   "If it doesn't clear, contact CPS customer service."], K2(106, "Table 7-3"),
  quick=["Ambient -30 to +60 °C?", "Inlet / fans clear?", "Clearances per manual?", "Wait 30 min"],
  why="Derating starts at 42 °C. Check the clearances in the SCH200 install article (≥ 700 mm above, ≥ 800 mm at the sides for a single unit).",
  keywords="temperature hot overtemp heat sch200")
F("sch200-p0170", ["sch200"], "Protect0170", "protection", "DCI sampling offset",
  ["If the inverter can start up, recalibrate.", "If it always reports this alarm and can't start up, replace the inverter."],
  K2(106, "Table 7-3"), quick=["Starts? → recalibrate", "Won't start → replace"],
  why="Code numbers differ from the SCA / SCH100: on the SCH200 Protect0170 is the offset and Protect0180 is DCI high.",
  keywords="dci offset sampling 170 sch200")
F("sch200-p0180", ["sch200"], "Protect0180", "protection", "DCI high",
  ["Raise the DCI limit (for example 400 mA) - Table 6-6 Other Parameters.", "If the inverter can't clear the fault after raising the limit, replace the inverter."],
  K2(106, "Table 7-3"), quick=["Raise DCI (e.g. 400 mA)", "Still trips → replace"], keywords="dci high injection 180 sch200")
F("sch200-arc", ["sch200"], "Protect0630", "protection", "ARC fault",
  ["Check the PV modules, DC cables, connectors and DC BOS for visible signs of arcing or defects.",
   "Repair or replace anything damaged, then clear the arc fault.",
   "To clear: Settings > Control Commands Group > ArcFaultErase > clean.",
   "If nothing damaged is found and the fault returns, connect one string at a time to locate it. Clear the arc fault after each test.",
   "If the arc fault occurs on all strings, contact CPS customer service."], K2(106, "Table 7-3"),
  quick=["Inspect modules, cables, connectors", "Repair, then ArcFaultErase", "Returns → one string at a time"],
  alias="ARC Fault", cautions=[SCH_OFF], flow="sch200-arc", keywords="arc afci 630 arcfault sch200", related=["sch200-arcboard"])
F("sch200-arcboard", ["sch200"], "ArcboardErr", "protection", "Arc board error",
  ["Make sure the logic connector to the arc board is secure.", "Run the arc fault test in the app's Settings menu.",
   "If the alarm returns, replace the arc board or the wire-box."], K2(106, "Table 7-3"),
  quick=["Reseat arc board connector", "Run arc fault test", "Repeats → replace arc board / wire-box"],
  why="AFCI is fitted on distributed wire-boxes only (datasheet).", keywords="arc board afci sch200", related=["sch200-arc"])
for _c, _t, _a in (("Fault0130", "Grid relay fault", "grid relay fault"), ("Fault0300", "Bus hardware over-current", "bus hardware overcurrent fault"),
                   ("Fault0740", "CPLD fault", "CPLD fault"), ("Fault0030", "Bus over-voltage (hardware)", "bus over voltage hardware"),
                   ("Fault0390", "Open-loop self-check failure", "open loop self-check failure")):
    sch_restart("sch200", _c, _t, K2(107, "Table 7-4"), type="fault", alias=_a, kw=_a)
F("sch200-fault0650", ["sch200"], "Fault0650", "fault", "Static leakage current high", SCH_STRINGS, K2(107, "Table 7-4"),
  quick=["AC OFF · open fuse holders", "Add one string at a time", "Trace the faulted string"], cautions=[SCH_FUSE_WARN],
  flow="sch-iso", keywords="static leakage ground 650 sch200", related=["sch200-iso"])
F("sch200-led-dark", ["sch200"], "No POWER LED / dark display", "led", "Neither the POWER LED nor the display lights up",
  ["Turn off the external AC breaker.", "Turn the DC switch OFF.", "Check the PV input voltage and polarity."],
  S("sch200", "7.1 LED Light Troubleshooting", 104, "Table 7-1"), quick=["AC breaker OFF", "DC switch OFF", "Check PV voltage & polarity"],
  why="Start-up needs 900 Vdc / 250 W. Table 7-1 mentions a POWER LED although the LED table lists COM, RUN, GRID and FAULT - go by the app status.",
  keywords="power led off dark no power sch200")
F("sch200-led-grid", ["sch200"], "GRID LED blinking", "led", "The GRID LED is blinking",
  ["Turn off the external AC breaker.", "Turn the DC switch OFF.", "Check whether the grid is normal.",
   "Check the AC-side cable connections are correct and secure."], S("sch200", "7.1 LED Light Troubleshooting", 104, "Table 7-1"),
  quick=["AC breaker OFF", "DC switch OFF", "Check grid & AC wiring"], keywords="grid led blinking flashing sch200")

# ---- LED panels
_FAULT_LED = {"id": "fault", "label": "FAULT", "color": "red",
              "states": {"off": "No fault, or no power", "slow": "Alarm (0.5 s on / 2 s off)",
                         "fast": "Protective action (0.5 s on / 0.5 s off)", "on": "Fault"}}
_RUN_LED = {"id": "run", "label": "RUN", "color": "green",
            "states": {"on": "Grid-tied, generating", "flash": "Derated (0.5 s on / 1.5 s off)", "off": "Other state, or no power"}}
_GRID_LED = {"id": "grid", "label": "GRID", "color": "green",
             "states": {"on": "Grid normal", "flash": "Grid fault (0.5 s on / 1.5 s off)", "off": "Power supply not working"}}
_SCH_RULES = [
    {"when": {"fault": ["on"]}, "kind": "danger", "head": "Fault",
     "detail": "Read the code in the app (fault history) and look it up. Most hardware faults: power-cycle AC + DC, wait 1 min.", "link": LOOK_SCH},
    {"when": {"fault": ["fast"]}, "kind": "danger", "head": "Protective action",
     "detail": "A protection is active - read the code in the app and look it up.", "link": LOOK_SCH},
    {"when": {"grid": ["flash"]}, "kind": "caution", "head": "Grid fault",
     "detail": "AC breaker OFF, DC switch OFF, then check the grid voltage and AC connections."},
    {"when": {"fault": ["slow"]}, "kind": "caution", "head": "Alarm / warning",
     "detail": "The inverter may still run. Read the alarm (fans, comms, EEPROM, temp sensor) in the app.", "link": LOOK_SCH},
    {"when": {"run": ["flash"]}, "kind": "info", "head": "Derated running", "detail": "Producing, but at reduced power."},
    {"when": {"run": ["on"]}, "kind": "ok", "head": "Normal operation", "detail": "Grid-tied and generating."},
]
PANELS.append(
    {"id": "sch100", "brand": "cps", "models": ["sch100"], "title": "CPS SCH100/125KTL - LED panel", "face": "CPS SCH 100/125 kW",
     "leds": [{"id": "power", "label": "POWER", "color": "green",
               "states": {"on": "PV energized, no AC power", "flash": "No PV power, AC power on", "off": "No working power"}},
              _RUN_LED, _GRID_LED, _FAULT_LED],
     "default": {"power": "on", "run": "on", "grid": "on", "fault": "off"},
     "rules": [{"when": {"power": ["off"]}, "kind": "caution", "head": "No working power",
                "detail": "AC breaker OFF, DC switch OFF, then check PV voltage and polarity (start-up ≈ 900 Vdc).", "link": "/fault/sch100-led-dark"}]
              + _SCH_RULES[:2]
              + [{"when": {"power": ["flash"]}, "kind": "info", "head": "No PV power, AC present",
                  "detail": "Normal at night. In daylight check the DC switch, fuses and string voltage."}]
              + _SCH_RULES[2:]
              + [{"when": {}, "kind": "info", "head": "Not generating yet",
                  "detail": "Powered but not grid-tied - self-check, standby or another state. Check the app status."}],
     "notes": ["All four LEDs flashing together = LCD / DSP firmware upgrade in progress.",
               "Per Table 6-1 the POWER LED is solid with PV and no AC; the manual doesn't describe POWER with both present - go by RUN and GRID."],
     "src": S("sch100", "6.1 LED Fault and Troubleshooting", 73, "Table 6-1")})
PANELS.append(
    {"id": "sch200", "brand": "cps", "models": ["sch200"], "title": "CPS SCH200/250K - LED panel", "face": "CPS SCH 200/250 kW",
     "leds": [{"id": "com", "label": "COM", "color": "green",
               "states": {"on": "Communication normal", "flash": "Bluetooth active", "off": "No communication"}},
              _RUN_LED, _GRID_LED, _FAULT_LED],
     "default": {"com": "on", "run": "on", "grid": "on", "fault": "off"},
     "rules": _SCH_RULES[:4]
              + [{"when": {"com": ["off"]}, "kind": "info", "head": "No communication",
                  "detail": "Inverter may still produce. Check the RS485 wiring, address and baud to the logger."}]
              + _SCH_RULES[4:]
              + [{"when": {}, "kind": "info", "head": "Not generating yet",
                  "detail": "Not grid-tied - Standby, SysChecking or Fault. Check the status in the MatriCloud app."}],
     "notes": ["All LEDs flashing together = LCD / DSP firmware upgrade in progress.",
               "COM flashing = Bluetooth link active (MatriCloud). Stay within 5 m; only one device can pair at a time."],
     "src": S("sch200", "7.1 LED Light Troubleshooting", 103)})

# ---- SCH flows
FLOW("sch-off", "CPS SCH 100-250 kW: safe shutdown under a fault", SCH,
     "Record the code → OFF in the app → AC feed breaker → AC switch → DC switch only below 125 A.",
     S("sch200", "7 Faults and Troubleshooting", 102), "a1", {
         "a1": ask("Is it safe to approach the inverter?", [("Yes - no smoke, fire or burning smell", "a2"), ("No", "u1")], page=102),
         "u1": end("Don't access the inverter.", "danger", page=102,
                   detail="Notify someone and start the emergency plan; get an extinguisher if there's smoke or fire. If fire has escaped the enclosure call 911. "
                          "Turn the AC feed breaker OFF as soon as it's safe. If conditions worsen: use the extinguisher, or cut string conductors one at a time with insulated cutters and PPE. "
                          "Monitor until low irradiance (~30 min before sunset), then turn the inverter AC and DC switches OFF."),
         "a2": do("Read and record the fault code(s) in the app (SCH100: CPS Connect Pro · SCH200: MatriCloud).", "a3", page=102),
         "a3": do("Turn the inverter OFF in the app (or by remote access).", "a4", page=102),
         "a4": do("Turn OFF the AC feed breaker, THEN the inverter AC switch.", "a5", page=104,
                  warn="Don't turn the AC switch OFF under load - open the feed breaker first."),
         "a5": ask("Can you read the DC MPPT current in the app?", [("Yes", "a6"), ("No", "b1")], page=102),
         "a6": ask("Is the MPPT current below 125 A (or irradiance obviously low)?", [("Yes - below 125 A", "a7"), ("No", "wait")],
                   expect="< 125 A", page=102),
         "a7": do("Turn OFF the DC switch.", "a8", page=102),
         "a8": ask("Did turning OFF the DC switch cause smoke?", [("No", "done"), ("Yes", "smoke")], page=102),
         "b1": do("With PPE, open the wire-box and measure the DC current on each string. Open the fuse holder of every string reading about zero.", "b2",
                  warn="Don't open a fuse holder carrying more than 0.25 A.", page=102,
                  detail="Only if there's no fire, smoke, or AC/DC voltage to ground on the enclosure."),
         "b2": ask("With all possible fuses open, is the total MPPT current below 125 A?", [("Yes", "a7"), ("No", "wait")], page=102),
         "wait": end("Wait for low irradiance (~30 min before sunset), then turn the DC switch OFF and troubleshoot.", "wait", page=102),
         "smoke": end("If safe, turn the DC switch back ON and wait for low irradiance (~30 min before sunset) before continuing.", "danger", page=102),
         "done": end("Isolated. Wait 5 minutes before opening, then troubleshoot using the code you recorded.", "ok", page=104),
     }, icon="shield", category="safety")

FLOW("sch-iso", "CPS SCH 100-250 kW: insulation / leakage fault", SCH,
     "IsolationErr, GFCIErr, Fault0090 (SCH100) or Fault0650 (SCH200) - find the string leaking to ground.",
     S("sch100", "6.2 Fault and Troubleshooting", 76, "Table 6-5"), "g1", {
         "g1": do("Turn OFF the AC switch to disconnect the inverter from the grid (feed breaker first).", "g2", page=76),
         "g2": do("Open the fuse holders / fuse drawers so the strings are separated. Test each string with a string test set.", "g3", page=76,
                  warn=SCH_FUSE_WARN),
         "g3": do("Add ONE string, start the inverter and watch for the alarm.", "g4", page=76),
         "g4": ask("Did the alarm come back?", [("No - add the next string", "g5"), ("Yes - this string", "g6")], page=76),
         "g5": do("Turn the AC switch OFF, close the next string's fuse holder and start up again.", "g4", page=76, label="Next string added"),
         "g6": end("Trace the faulted string's wiring for leakage to earth ground (connectors, pinched or wet cable, module junction boxes).", "fix", page=76,
                   detail="These are floating (ungrounded) arrays - the install section says the array must not be grounded."),
     }, icon="ground")

FLOW("sch200-arc", "CPS SCH200/250: arc fault (Protect0630)", ["sch200"],
     "Inspect, repair, clear with ArcFaultErase, then isolate string by string.", K2(106, "Table 7-3"), "r1", {
         "r1": do("Safe shutdown, then inspect the PV modules, DC cables, connectors and DC BOS for signs of arcing (melted housings, discoloured terminals).", "r2", page=106),
         "r2": ask("Found damage?", [("Yes", "r3"), ("No", "r4")], page=106),
         "r3": do("Repair or replace the damaged cable, connector or BOS part.", "r4", page=106),
         "r4": do("Clear the fault: Settings > Control Commands Group > ArcFaultErase > clean. Restart.", "r5", page=106),
         "r5": ask("Did the arc fault come back?", [("No", "ok"), ("Yes", "r6")], page=106),
         "r6": do("Connect one DC string at a time to find the one that trips. Clear the arc fault after each test.", "r7", page=106),
         "r7": ask("Does it trip on every string?", [("No - one string", "fix"), ("Yes - all strings", "svc")], page=106),
         "fix": end("Repair that string, clear the fault and restore all strings.", "fix", page=106),
         "svc": end("Contact CPS customer service. If ArcboardErr shows, reseat the arc board connector and run the arc test first.", "service", page=106),
         "ok": end("Cleared. Monitor for recurrence.", "ok", page=106),
     }, icon="bolt")

FLOW("sch100-commission", "CPS SCH100/125: commissioning (CPS Connect Pro)", ["sch100"],
     "Checklist, power-up order and app setup over the inverter's Wi-Fi.", S("sch100", "4 Commissioning", 49), "c1", {
         "c1": do("Mechanical: bracket secure, screws torqued (Table 3-5), all conduit entries sealed.", "c2", page=49),
         "c2": do("Cables: every conductor on the right terminal, DC polarity checked with a 1500 V-rated meter, DC switch OFF.", "c3", page=49),
         "c3": do("Electrical: AC breaker sized correctly, AC voltage within range, every string's open-circuit voltage below 1500 V.", "c4",
                  expect="Voc < 1500 V · 600 V model 528-660 Vac · 480 V model 423-528 Vac", page=49),
         "c4": do("Turn ON the AC breaker → the DC breaker (if fitted) → the inverter DC switch.", "c5", page=50),
         "c5": do("Open CPS Connect Pro and choose 'No-LCD Inverter'. Join Wi-Fi CPLK-XXXXXXX (the X's are on the LinKIT label on the side of the Wi-Fi module); the manual's password is 'Password'.", "c6", page=50),
         "c6": do("Settings (password 1111): grid code (IEEE 1547, CA Rule 21, ISO-NE, HECO), PV link N/A (1 MPPT), neutral, RS485 address (unique) and baud 9600, clock.", "c7", page=50,
                  warn="Confirm the grid code with the utility before selecting it."),
         "c7": ask("Is the RUN light on?", [("Yes", "ok"), ("No - FAULT light on", "flt")], page=51),
         "ok": end("Commissioned. Record the settings and RS485 address.", "ok", page=51),
         "flt": end("Open History in the app, read the fault and look it up.", "fix", page=51),
     }, icon="restart", category="commission")

FLOW("sch200-commission", "CPS SCH200/250: commissioning (MatriCloud, Bluetooth)", ["sch200"],
     "Checklist, power-up order and setup over Bluetooth.", S("sch200", "5 Commissioning", 52), "c1", {
         "c1": do("Checklist: mounting and torques (Table 4-2), conductors on the right terminals, DC polarity, AC breaker sizing, AC voltage in range, Voc < 1500 V.", "c2",
                  expect="Voc < 1500 V", page=52),
         "c2": do("Turn ON the AC breaker → the external DC disconnect → the inverter DC switch. RUN lights, then the self-check runs.", "c3", page=52),
         "c3": do("Install MatriCloud (Android 8+ / iOS 13+). Stand within 5 m. Device Access → Bluetooth Connect → pick the device.", "c4", page=53,
                  detail="The 8-digit Bluetooth ID may not match the serial number - on multi-inverter sites power units up one at a time to tell them apart. Only one phone can pair at a time."),
         "c4": do("Set the grid standard, RS485 address / baud and clock in Settings.", "c5", page=54,
                  warn="Confirm the grid standard with the utility before selecting it."),
         "c5": ask("What does the status show?", [("SysRunning", "ok"), ("Standby / SysChecking", "wait"), ("Fault", "flt")], page=54),
         "wait": end("Waiting for enough PV (900 V / 250 W start-up) or finishing the self-check. Re-check in a few minutes.", "wait", page=54),
         "ok": end("Commissioned. Record the settings and RS485 address.", "ok", page=54),
         "flt": end("Read the fault in the app and look it up.", "fix", page=104),
     }, icon="restart", category="commission")

# ---- Install articles (manual content)
ART("sch100-install", "cps", "CPS SCH100/125KTL: installation essentials",
    "Clearances, cables, torques, fuses, grid rules and RS485 pins from the SCH100/125 manual.",
    [sec("Before you mount", [
        "Don't drill weep holes. Use metallic conduit and seal every conduit entry (p.16).",
        "Transformerless: the PV array must NOT be grounded (p.16).",
        "Mount 15-90° from horizontal (datasheet)."]),
     sec("Clearances (pp. 19-20)", table=[
        ["Where", "Minimum"],
        ["Bottom to ground", "12 in"],
        ["Between one unit's intake and another's exhaust", "6 in"],
        ["Disconnect handle height", "≤ 6 ft 7 in"],
        ["Side by side (stacked / staggered)", "> 18 in"],
        ["Side by side (single row)", "> 12 in"],
        ["Stacked: chimney above each inverter", "50 sq in, plus > 6 in per stacked inverter above the chimney"],
        ["Wire-way case", "22 in min · no wire-way: > 18 in"]],
        note="Baffles are needed when inverters are stacked and not staggered."),
     sec("Cables (Table 3-3, p.34)", table=[
        ["Conductor", "Spec"],
        ["DC, distributed wire-box", "#12-6 AWG Cu, < 7.3 mm diameter"],
        ["DC, centralized wire-box", "M10 busbar, 11 mm holes · 500 kcmil (1 lug) / 300 kcmil (2 lugs)"],
        ["Ground bar A / B", "#4-14 AWG / #2-14 AWG"],
        ["RS485", "Belden 3106A, #22-18 AWG"]]),
     sec("Torques (Table 3-5, p.49)", table=[
        ["Connection", "Torque"],
        ["DC string terminal", "3 N·m"], ["Centralized DC busbar", "22.5 N·m"],
        ["AC L1-L3 (M10)", "22.5 N·m"], ["AC N", "14 N·m"],
        ["Ground bar A / B", "3 / 5 N·m"], ["Ground stud & external ground", "6 N·m"],
        ["RS485 terminal", "0.2 N·m"], ["Bracket", "6 N·m"], ["Cover", "4 N·m"],
        ["Main housing to wire-box", "12.5 N·m"], ["Fan", "1.6 N·m"]]),
     sec("AC and grid (p.39)", [
        "Max AC OCPD 200 A.",
        "Up to 30 inverters per transformer. 3-wire wye and 4-wire grounded wye are recommended; open delta and grounded delta are NOT acceptable.",
        "Delta systems must not be corner-grounded (datasheet p.84)."]),
     sec("String fuses (p.40)", [
        "Standard 25 A (20 A on wire-boxes with a DC disconnect). Adler A74 series 15 / 20 / 25 / 30 A, 1500 V.",
        "Size at 1.56 × string Isc, next size up.",
        "Check polarity with a 1500 V-rated meter before fitting fuses: a reversed string puts about 2 × Voc across the fuse and blows it."]),
     sec("RS485 terminal (Table 3-8, p.44)", table=[
        ["Pin", "Signal"], ["1 / 4", "RS485 A"], ["2 / 5", "RS485 B"], ["3 / 6", "GND"]],
        note="Two sets (in / out) for daisy-chaining. The terminal also has 12 V pins - don't land data on them. Give every inverter a unique address; 9600 baud.")],
    [{"doc": "sch100", "sec": "3 Installation", "page": 16}, {"doc": "sch100", "sec": "Table 3-3 / 3-5", "page": 34},
     {"doc": "sch100", "sec": "3.3 AC connection", "page": 39}, {"doc": "sch100", "sec": "Datasheet", "page": 84}], ["sch100"])

ART("sch200-install", "cps", "CPS SCH200/250K: installation essentials",
    "Space, torques, knockouts, transformer rules and fuses from the SCH200/250 manual.",
    [sec("Space requirements (pp. 21-23)", table=[
        ["Layout", "Minimum"],
        ["Single inverter", "≥ 700 mm above · ≥ 600 mm below · ≥ 800 mm each side · ≥ 1000 mm in front · ≥ 40 mm behind"],
        ["Under a structure", "≥ 700 mm above · ≥ 600 mm below"],
        ["Rack", "≥ 1500 mm wide with ≥ 200 mm each side · 674 mm (26.54 in) column spacing"],
        ["With baffles", "≥ 500 mm side to side · ≥ 1000 mm vertical (80 mm baffle)"]],
        note="Parallel without baffles and staggered layouts are not recommended. Vertical mounting only."),
     sec("Torques (Table 4-2, p.33)", table=[
        ["Connection", "Torque"],
        ["DC, distributed", "3 N·m"], ["DC, centralized and AC L1-L3", "42.4 N·m (375 in-lb)"],
        ["N", "14 N·m"], ["External ground", "6 N·m"], ["DC ground bar", "3 / 5.6 N·m"], ["AC ground bar", "5.6 N·m"],
        ["Comm terminals", "0.2 N·m"], ["Wire-box cover", "3 N·m"], ["Main enclosure to wire-box", "12.4 N·m"]]),
     sec("Knockouts (p.34)", ["DC: 2 in (distributed) / 3 in (centralized) · AC: 3 in · comms: 3/4 in."]),
     sec("AC and transformer (pp. 43-44)", [
        "AC lands on M12 studs - add an M12 washer if the lug hole is bigger than 14 mm. Max OCPD 400 A.",
        "Up to 15 inverters per transformer, rated at least 100% of the inverters' VA (dry type × 1.25).",
        "PID mitigation isn't available on grounded-wye windings.",
        "Loss of a single phase must be handled at site level (shunt trip / SEL relay).",
        "Grounded delta is not allowed (p.44) - the datasheet footnote says otherwise; confirm with CPS before connecting to delta."]),
     sec("String fuses (p.45)", [
        "Standard 30 A (A652300b00). Adler A65 series 25 / 30 A, 1500 V. Size at 1.56 × Isc.",
        "Never open a fuse holder until you have verified no current in that string (p.104)."])],
    [{"doc": "sch200", "sec": "Space requirements", "page": 21}, {"doc": "sch200", "sec": "Table 4-2", "page": 33},
     {"doc": "sch200", "sec": "AC connection", "page": 43}, {"doc": "sch200", "sec": "Fuses", "page": 45}], ["sch200"])

# ================================================================================================ SOLECTRIA legacy PVI
MODELS += [
    {"id": "pvi2328", "brand": "sol", "name": "Solectria PVI 23TL / PVI 28TL (480 V)", "short": "Solectria PVI 23/28TL", "doc": "sol_2328",
     "has_faults": True,
     "specs": [
         ["Max DC input voltage", "1000 Vdc"],
         ["Operating range / strike", "300-900 Vdc · strike 330 V / 300 W · shuts down below 300 V"],
         ["MPPT range (full power)", "23TL: 480-800 V · 28TL: 500-800 V"],
         ["MPPTs / inputs", "2 MPPT, combined by default · 8 fused inputs (4 per MPPT)"],
         ["Max PV power", "23TL: 15.5 kW per MPPT (31) · 28TL: 19 kW per MPPT (38)"],
         ["Max input current / Isc", "23TL: 25 / 41 A per MPPT · 28TL: 29 / 48 A per MPPT"],
         ["AC output", "23 / 28 kW · 480 Vac 3Φ + N + GND (4-wire wye only) · 88-110% · 59.3-60.5 Hz"],
         ["Max AC current / breaker", "23TL: 27.7 A / 35 A · 28TL: 33.7 A / 45 A (after S/N 12241447010 & 12231447001)"],
         ["Efficiency", "23TL: 98.6% peak · 28TL: 98.5% · CEC 98.0%"],
         ["Environment", "-25 to +60 °C, derating above 45 °C · Type 4 · 55 kg"],
         ["Communication", "RS485 Modbus (RJ45 P203/P204 or 5-pin P208) · up to 32 per chain (16 on older S/N) · 9600 baud"],
         ["Mounting", "Vertical or 15-90° from horizontal"],
     ],
     "spec_note": "Source: PVI 23-28TL manual DOCR-070365-E (Gen II wiring box), pp. 49-50.",
     "spec_src": {"doc": "sol_2328", "sec": "13 Technical Data", "page": 49}},
    {"id": "pvi36a", "brand": "sol", "name": "Solectria PVI 36TL (480 V, 2 MPPT)", "short": "Solectria PVI 36TL", "doc": "sol_36",
     "has_faults": True,
     "specs": [
         ["Max DC input voltage", "1000 Vdc"],
         ["Operating range / start-up", "200-950 Vdc · start-up 330 V / 80 W"],
         ["MPPT range (full power)", "540-800 Vdc (adjustable on the LCD)"],
         ["MPPTs / inputs", "2 MPPT · 10 inputs (5 per MPPT) · S401: 1 = independent, 2 = parallel"],
         ["Max PV power", "54 kW (27 kW per MPPT) · max DC/AC ratio 1.5"],
         ["Max input current / Isc", "35 A × 2 / 62.5 A × 2"],
         ["AC output", "36 kW · 480 Vac (422-528) · 4-wire wye only · 59.3-60.5 Hz · PF ±0.8"],
         ["Max AC current / breaker", "43.5 A / 60 A"],
         ["Efficiency", "98.4% max · 98.0% CEC · night < 3 W"],
         ["Environment", "Type 4X · -25 to +60 °C, derating from 45 °C · 4000 m"],
         ["Dimensions / weight", "600 × 1000 × 230 mm · 66 kg"],
         ["Communication", "RS485 Modbus on P208 (pin 3 = +, pin 4 = -) · S402 = 120 Ω termination · IDs 1-32 on a chain"],
         ["Mounting", "15-90° from horizontal · shade cover required at 75° or less"],
     ],
     "spec_note": "Source: PVI 36TL manual DOCR-070588-H, pp. 106-107. This is the original 2-MPPT PVI 36TL; the PVI-36TL-480-V2 is in the 'Solectria PVI 25-60TL' guide.",
     "spec_src": {"doc": "sol_36", "sec": "8 Technical Data", "page": 106}},
    {"id": "pvi50100", "brand": "sol", "name": "Solectria PVI 50KW / 60KW / 75KW / 85KW / 100KW (central, isolation transformer)",
     "short": "Solectria PVI 50-100KW", "doc": "sol_50100", "has_faults": True,
     "specs": [
         ["Max DC input voltage", "600 Vdc (630 V absolute) - grounded array with GFDI fuse"],
         ["Operating / MPPT range", "Standard: 300-600 V / 300-550 V, strike 400 V · LV units: 285-600 V / 285-550 V, strike 380 V"],
         ["Max operating input current", "50 / 60 / 75 / 85 / 100 kW: 176 / 211 / 264 / 299 / 351 A (LV: 185-370 A)"],
         ["AC output", "50 / 60 / 75 / 85 / 100 kW · 208, 240, 480 or 600 Vac 3Φ · 88-110% · 59.3-60.5 Hz"],
         ["Continuous AC current @ 480 V", "60 / 72 / 90 / 102 / 120 A (208 V: 139-278 A · 600 V: 48-96 A)"],
         ["DC ground fault", "GFDI fuse trips at 2 A - Bussmann KLM-2 only"],
         ["Environment", "-40 to +55 °C full power · rainproof enclosure"],
         ["Weight", "50-60 kW: 1,450 lb · 75-100 kW: 1,875 lb"],
         ["Customer terminals", "TB9/10 remote shutdown (24 Vdc) · TB11-13 revenue-grade meter RS485"],
     ],
     "spec_note": "Source: PVI 50-100KW manual DOCR-070233-D, pp. 82-84. Transformer-based, older generation.",
     "spec_src": {"doc": "sol_50100", "sec": "9 Technical Data", "page": 82}},
]

LEG = ["pvi2328", "pvi36a"]
LOOK_LEG = "/?tab=lookup&model=brand:sol"
L23 = lambda page: S("sol_2328", "10 Troubleshooting and Inverter Messages", page, "Table 10.1")
L36 = lambda page: S("sol_36", "6.1.2 LCD fault and troubleshooting", page, "Table 6.2")
SOL_CALL = "If the error does not clear, contact Solectria customer service."
LEG_OFF = "Shut down first: LCD 4 Settings → 1 ON/OFF → OFF, then DC disconnect OFF, then AC disconnect OFF; wait 5 minutes."
MB_NOTE = "The Modbus document (Useful info → 'Solectria PVI 14-36TL Modbus') decodes each internal code and its trip threshold."

# ---- PVI 23/28TL (Table 10.1)
F("pvi2328-tempsensor", ["pvi2328"], "TempSensorErr", "alarm", "Abnormal temperature reading",
  ["Check the temperature reading on the display.", "Switch off the inverter's internal disconnects.", "Switch the inverter back on.", SOL_CALL],
  L23(43), causes=["Internal temperature sensor making poor contact.", "Temperature sensor damaged."],
  quick=["Check temp on LCD", "Disconnects OFF → ON", "Call Solectria"], keywords="temperature sensor pvi 23tl 28tl")
F("pvi2328-spicomm", ["pvi2328"], "SPICommErr", "alarm", "Internal communication failure",
  ["Observe for 5 minutes to see whether the alarm clears.", "Switch off the inverter's internal disconnects.", "Switch the inverter back on.", SOL_CALL],
  L23(43), causes=["Poor connection of the internal communication connector."], quick=["Wait 5 min", "Disconnects OFF → ON", "Call Solectria"],
  keywords="spi comm communication internal pvi 23tl 28tl")
F("pvi2328-intfan", ["pvi2328"], "IntFanErr", "alarm", "Internal fan not operating",
  ["Observe for 5 minutes to see whether the alarm clears.", "Switch off the inverter's internal disconnects.", "Switch the inverter back on.", SOL_CALL],
  L23(43), causes=["Fan service life expired.", "Fan connector making a poor connection."], quick=["Wait 5 min", "Disconnects OFF → ON", "Call Solectria"],
  keywords="fan internal pvi 23tl 28tl")
F("pvi2328-extfan", ["pvi2328"], "ExtFanErr", "alarm", "One of the three external fans not operating",
  ["Observe for 5 minutes to see whether the alarm clears.", "Switch off the inverter's internal disconnects.", "Check the fan blades for debris.",
   "Switch the inverter back on.", SOL_CALL], L23(43),
  causes=["Fan blocked.", "Fan service life ended.", "Fan socket connector making poor contact."],
  quick=["Wait 5 min", "Clear the blades", "Disconnects OFF → ON", "Call Solectria"], keywords="fan external pvi 23tl 28tl")
F("pvi2328-eeprom", ["pvi2328"], "EepromErr", "alarm", "Incorrect memory reading",
  ["Observe for 5 minutes to see whether the alarm clears.", SOL_CALL], L23(44), causes=["Problem with the inverter's internal memory."],
  quick=["Wait 5 min", "Call Solectria"], keywords="eeprom memory pvi 23tl 28tl")
F("pvi2328-arcboard", ["pvi2328"], "Arc Board Error", "protection", "Internal arc board self-check error",
  ["Observe for 5 minutes to see whether the alarm clears.", SOL_CALL], L23(44),
  causes=["Communication error between the arc board and the inverter.", "Abnormal reading within the arc board."],
  quick=["Wait 5 min", "Call Solectria"], keywords="arc board afci pvi 23tl 28tl", related=["pvi2328-arc"])
F("pvi2328-overtemp", ["pvi2328"], "OverTemp", "protection", "Ambient or internal temperature too high",
  ["Confirm the ambient temperature is within the operating range.", "Verify the air inlet and outlet aren't blocked.", "Verify the fan isn't blocked.",
   "Verify the installation spacing was followed.", "Observe for 30 minutes to see whether the alarm clears.", SOL_CALL], L23(44),
  quick=["Ambient ≤ 45 °C for full power?", "Inlet / outlet / fans clear?", "Spacing OK?", "Wait 30 min"],
  why="Full power to 45 °C, linear derating to shutdown at 60 °C (p.51). Shade cover option cuts case temperature in direct sun.",
  keywords="temperature hot overtemp tempover heat pvi 23tl 28tl")
F("pvi2328-gridv", ["pvi2328"], "GridV.OutLim", "protection", "Grid voltage outside the specified range",
  ["Observe for 10 minutes to see whether the alarm clears.", "Verify the grid voltage is within range.", "Verify the AC wiring.", SOL_CALL], L23(44),
  causes=["Grid voltage abnormal.", "No AC voltage at the inverter.", "Improper AC wiring.", "Loose AC connections."],
  quick=["Wait 10 min", "Measure grid V", "Check AC wiring"], flow="sol-grid", keywords="grid voltage utility pvi 23tl 28tl")
F("pvi2328-gridf", ["pvi2328"], "GridF.OutLim", "protection", "Grid frequency abnormal",
  ["Observe for 10 minutes to see whether the alarm clears.", "Verify the grid frequency is within range.", "Verify the AC wiring.", SOL_CALL], L23(45),
  causes=["Grid frequency out of range.", "Loose AC connections."], quick=["Wait 10 min", "Check frequency", "Check AC wiring"],
  flow="sol-grid", keywords="grid frequency hz pvi 23tl 28tl")
F("pvi2328-pvov", ["pvi2328"], "PV1 / PV2 VoltOver", "protection", "DC input voltage above the limit",
  ["Observe for 30 minutes to see whether the alarm clears.", "Verify the DC open-circuit voltage is within the specified range (< 1000 V).",
   "Switch off the inverter's internal disconnects, then switch the inverter back on.", SOL_CALL], L23(45),
  quick=["Wait 30 min", "Measure string Voc (< 1000 V)", "Disconnects OFF → ON"], keywords="pv overvoltage voc 1000 pvi 23tl 28tl")
F("pvi2328-pvrev", ["pvi2328"], "PV1 / PV2 Reverse", "protection", "DC input reversed polarity",
  ["Verify DC polarity is correct on all inputs.", SOL_CALL], L23(45), quick=["Check polarity on every input"],
  keywords="reverse polarity backwards pvi 23tl 28tl")
F("pvi2328-gfci", ["pvi2328"], "GFCI.Err", "protection", "DC leakage current above the recommended value",
  ["Observe for 10 minutes to see whether the alarm clears.", "Have the system installer check the installation for a possible ground fault.", SOL_CALL],
  L23(45), causes=["Excessive parasitic capacitance on the PV modules due to insulation failure.", "Abnormal grounding conditions."],
  quick=["Wait 10 min", "Check for a ground fault"], flow="pvi-legacy-iso", keywords="gfci leakage ground fault pvi 23tl 28tl",
  related=["pvi2328-iso"])
F("pvi2328-iso", ["pvi2328"], "IsolationErr", "protection", "DC insulation impedance to ground too low",
  ["Have the system installer check the installation for a possible ground fault."], L23(45),
  causes=["Insulation to ground is below the recommended value."], quick=["Check for a ground fault"], flow="pvi-legacy-iso",
  why="Threshold per the Modbus map: below 250 kΩ for the 23/28TL.", keywords="isolation insulation riso ground fault pvi 23tl 28tl",
  related=["pvi2328-gfci"])
F("pvi2328-intprotect", ["pvi2328"], "IntProtect0010-0260", "protection", "Internal protection triggered",
  ["Observe for 10 minutes to see whether the alarm clears.", SOL_CALL], L23(46), quick=["Wait 10 min", "Call Solectria"],
  why=MB_NOTE + " If the same protection trips more than 3 times in 5 minutes the inverter locks out with a FaultXXXX and needs a site visit.",
  keywords="intprotect protect0010 protect0020 protect0030 protect0040 protect0050 protect0060 protect0070 protect0080 protect0090 "
           "protect0100 protect0120 protect0130 protect0140 protect0150 protect0160 protect0170 protect0180 protect0190 protect0210 "
           "protect0220 protect0230 protect0240 protect0260 internal pvi 23tl 28tl")
F("pvi2328-arc", ["pvi2328"], "Arc Protect", "protection", "Shut down for a possible arc fault",
  ["Have qualified electrical personnel inspect the wiring section of the inverter.", "If no issues are found, contact Solectria customer service."],
  L23(46), causes=["An arc fault on the DC side.", "Fault with the arc board."],
  quick=["Inspect DC wiring", "Clear: Settings → OtherCmd → ARCFaultClear", "Call Solectria"], flow="pvi-legacy-arc",
  keywords="arc afci arc protect pvi 23tl 28tl", related=["pvi2328-arcboard"])
F("pvi2328-intfault", ["pvi2328"], "IntFault0010-0150", "fault", "Internal non-critical fault",
  ["The inverter restarts once the fault clears.", SOL_CALL], L23(46), quick=["Wait for auto-restart", "Call Solectria"],
  why=MB_NOTE, keywords="intfault fault0010 fault0050 fault0070 fault0090 fault0100 fault0110 fault0120 fault0130 fault0140 fault0150 fault0160 internal pvi 23tl 28tl")
F("pvi2328-led-power", ["pvi2328"], "POWER LED off", "led", "POWER LED off - low DC or supply problem",
  ["Check the DC input polarity.", "Verify the DC voltage is above 180 Vdc.", "Verify the DC disconnect switch is on."],
  S("sol_2328", "9.1 LCD", 38, "Table 9.2"), quick=["Polarity OK?", "DC > 180 V?", "DC disconnect ON?"],
  keywords="power led off dark no power pvi 23tl 28tl")
F("pvi2328-led-run", ["pvi2328"], "RUN LED off", "led", "RUN LED off - not producing",
  ["Verify there's no snow on the array.", "Check whether the FAULT light is on or flashing - if so, read the LCD message and look it up."],
  S("sol_2328", "9.1 LCD", 38, "Table 9.2"), quick=["Snow on the array?", "FAULT light → read LCD"],
  why="RUN flashing = derating: check the ambient isn't above 45 °C; input power above rating also derates.", keywords="run led off not producing derate pvi 23tl 28tl")

# ---- PVI 36TL (Table 6.2)
F("pvi36a-tempsensor", ["pvi36a"], "TempSensorErr", "alarm", "Abnormal temperature detection",
  ["Observe the temperature display.", "Switch off the 3-phase working power supply, then reboot the system.",
   "Contact after-sales service - the inverter may need replacement."], L36(95),
  causes=["Sensor reading -25 °C.", "Sensor socket connector has poor contact.", "Sensor damaged."],
  quick=["Check temp on LCD", "Power-cycle", "Call Solectria"], keywords="temperature sensor pvi 36tl")
F("pvi36a-commerr", ["pvi36a"], "CommErr", "alarm", "Internal communication failure",
  ["Observe for 5 minutes to see whether the alarm clears.", "Switch off the 3-phase working power supply, then reboot the system.",
   "Contact after-sales service."], L36(95), causes=["Internal communication wire connectors have poor contact."],
  quick=["Wait 5 min", "Power-cycle", "Call Solectria"], keywords="communication internal spicommerr pvi 36tl")
F("pvi36a-extfan", ["pvi36a"], "ExtFanErr", "alarm", "Cooling fan failure",
  ["Observe for 5 minutes to see whether the alarm clears.", "Check for foreign objects on the fan blades.",
   "Switch off the 3-phase working power supply, then reboot the system.", "Contact after-sales service, or replace the fans."], L36(95),
  causes=["Fan blocked.", "Fan service life expired.", "Fan socket connector has poor contact."],
  quick=["Wait 5 min", "Clear the blades", "Power-cycle", "Replace fans"], flow="pvi36a-fan", keywords="fan cooling external pvi 36tl")
F("pvi36a-eeprom", ["pvi36a"], "EepromErr", "alarm", "Internal memory alarm",
  ["Observe for 5 minutes to see whether the alarm clears.", "The inverter still produces power normally.", "Contact after-sales service."],
  L36(96), quick=["Wait 5 min", "Still producing", "Call Solectria"], keywords="eeprom memory pvi 36tl")
F("pvi36a-tempover", ["pvi36a"], "TempOver", "protection", "Ambient or internal temperature too high (> 70 °C)",
  ["Confirm the ambient temperature is within the operating range.", "Check whether the air inlet is blocked.", "Check whether a fan is blocked.",
   "Check the installation location.", "Observe for 30 minutes to see whether the alarm clears.", "Contact after-sales service."], L36(96),
  quick=["Ambient in range?", "Inlet / fans clear?", "Spacing ≥ 500 mm (30 in above 45 °C)?", "Wait 30 min"],
  flow="pvi36a-fan", keywords="temperature hot overtemp heat pvi 36tl")
F("pvi36a-gridv", ["pvi36a"], "GridV.OutLim", "protection", "Grid voltage out of range",
  ["Observe for 10 minutes to see whether the alarm clears.", "Check the grid voltage is within range and the AC breaker hasn't tripped.",
   "Measure VAC line-to-line and line-to-neutral. If they differ by more than 2.6%, contact after-sales service.",
   "Check whether the cable between the inverter and the grid is disconnected or faulty.", "Contact after-sales service."], L36(96),
  causes=["Grid voltage abnormal or not present.", "Poor cable connection between the inverter and the grid."],
  quick=["Wait 10 min", "AC breaker tripped?", "L-L vs L-N imbalance > 2.6%?"], flow="sol-grid", keywords="grid voltage utility imbalance pvi 36tl")
F("pvi36a-gridf", ["pvi36a"], "GridF.OutLim", "protection", "Grid frequency abnormal or grid not detected",
  ["Observe for 10 minutes to see whether the alarm clears.", "Verify the grid frequency is within range.",
   "Check whether the cable between the inverter and the grid is disconnected or faulty.", "Contact after-sales service."], L36(97),
  quick=["Wait 10 min", "Check frequency", "Check AC cable"], flow="sol-grid", keywords="grid frequency hz pvi 36tl")
F("pvi36a-pvov", ["pvi36a"], "PV1 / PV2 VoltOver", "protection", "PV voltage above the limit",
  ["Observe for 30 minutes to see whether the alarm clears.", "Check whether the PV voltage exceeds the specified range (Voc < 1000 V).",
   "Turn off the PV input switch, wait 5 minutes, then turn it on again.", "Contact after-sales service."], L36(97),
  quick=["Wait 30 min", "Voc < 1000 V?", "DC OFF 5 min → ON"], keywords="pv overvoltage voc 1000 pvi 36tl")
F("pvi36a-pvrev", ["pvi36a"], "PV1 / PV2 Reverse", "protection", "PV string connected in reverse",
  ["Check whether the positive and negative poles are reversed.", "Contact after-sales service."], L36(97),
  quick=["Check polarity on every input"], keywords="reverse polarity backwards pvi 36tl")
F("pvi36a-gfci", ["pvi36a"], "GFCI.Err", "protection", "System leakage current too high",
  ["Observe for 10 minutes to see whether the alarm clears.", "Check for abnormal electrical connections.", "Contact after-sales service."], L36(97),
  causes=["Excessive parasitic capacitance on the PV modules (environment).", "Abnormal grounding.", "Internal inverter fault."],
  quick=["Wait 10 min", "Check for a ground fault"], flow="pvi-legacy-iso", keywords="gfci leakage ground fault pvi 36tl", related=["pvi36a-iso"])
F("pvi36a-iso", ["pvi36a"], "IsolationErr", "protection", "Insulation impedance to ground out of range",
  ["Observe for 10 minutes to see whether the alarm clears.", "Check the insulation of the PV system.", "Contact after-sales service."], L36(98),
  causes=["High air humidity."], quick=["Wait 10 min", "Insulation-test the strings"], flow="pvi-legacy-iso",
  keywords="isolation insulation riso ground fault pvi 36tl", related=["pvi36a-gfci"])
F("pvi36a-arc", ["pvi36a"], "ARC Protect", "protection", "Arc fault",
  ["Clear it with ARCFaultClear (System Setting → OtherCmd).", "Check for an arc in the PV input or poor PV cable connections.",
   "Contact after-sales service."], L36(98), quick=["Inspect DC connections", "OtherCmd → ARCFaultClear", "Run AFCI Test"],
  why="Type 1 AFCI. The fault can only be cleared manually. AFCI Test (OtherCmd) shows 'TestFinish' if OK or 'AFCI Fault' (pp. 89-90).",
  flow="pvi-legacy-arc", keywords="arc afci arc protect pvi 36tl", related=["pvi36a-arcboard"])
F("pvi36a-arcboard", ["pvi36a"], "Arcboard Err", "protection", "Arc board error",
  ["Check whether the arc board is in good condition.", "Clear with ARCFaultClear.", "Contact after-sales service."], L36(98),
  causes=["Poor contact or damage on the arc board."], quick=["Check arc board", "ARCFaultClear", "Call Solectria"],
  keywords="arc board afci pvi 36tl", related=["pvi36a-arc"])
F("pvi36a-intprotect", ["pvi36a"], "IntProtect0010-0620", "protection", "Internal protection",
  ["Observe for 10 minutes to see whether the alarm clears.", "Contact after-sales service."], L36(98), quick=["Wait 10 min", "Call Solectria"],
  why=MB_NOTE + " Protect0590 = DC/AC ratio too large; Protect0610 = continuous leakage > 300 mA; Protect0620 = internal 15 V supply low.",
  keywords="intprotect protect0010 protect0020 protect0030 protect0040 protect0050 protect0060 protect0070 protect0080 protect0090 "
           "protect0100 protect0120 protect0130 protect0140 protect0150 protect0160 protect0170 protect0180 protect0190 protect0210 "
           "protect0220 protect0230 protect0240 protect0260 protect0590 protect0610 protect0620 internal pvi 36tl")
F("pvi36a-intfault", ["pvi36a"], "IntFault0010-0150", "fault", "Internal fault",
  ["The inverter can be forced to restart once if operation requires it and you've confirmed there's no other problem.", "Contact after-sales service."],
  L36(99), quick=["One forced restart (if safe)", "Call Solectria"], why=MB_NOTE,
  keywords="intfault fault0010 fault0050 fault0070 fault0090 fault0100 fault0110 fault0120 fault0130 fault0140 fault0150 fault0160 internal pvi 36tl")
F("pvi36a-led-dark", ["pvi36a"], "POWER LED and LCD dark", "led", "Neither the POWER LED nor the LCD lights up",
  ["Turn off the external AC breaker.", "Switch the DC switch OFF.", "Check the PV input voltage and polarity."],
  S("sol_36", "6.1.1 LED Fault and Troubleshooting", 94, "Table 6.1"), quick=["AC breaker OFF", "DC switch OFF", "Check PV V & polarity"],
  keywords="power led off dark no power pvi 36tl")
F("pvi36a-led-grid", ["pvi36a"], "GRID LED blinking", "led", "The GRID LED is blinking",
  ["Turn off the external AC breaker.", "Switch the DC switch OFF.", "Check the grid voltage and that the AC cable connections are correct and secure."],
  S("sol_36", "6.1.1 LED Fault and Troubleshooting", 94, "Table 6.1"), quick=["AC breaker OFF", "DC switch OFF", "Check grid & AC wiring"],
  flow="sol-grid", keywords="grid led blinking flashing pvi 36tl")

PANELS.append(
    {"id": "pvi-legacy", "brand": "sol", "models": LEG, "title": "Solectria PVI 23/28TL & PVI 36TL - LED panel", "face": "Solectria PVI 23-36TL",
     "leds": [{"id": "power", "label": "POWER", "color": "green", "states": {"on": "DC voltage at the inverter", "off": "Low DC or supply problem"}},
              {"id": "run", "label": "RUN", "color": "green",
               "states": {"on": "Producing power", "flash": "Derating (0.5 s on / 1.5 s off)", "off": "Not producing"}},
              {"id": "grid", "label": "GRID", "color": "green",
               "states": {"on": "AC voltage present", "flash": "AC voltage out of range", "off": "No AC voltage"}},
              {"id": "fault", "label": "FAULT", "color": "red",
               "states": {"off": "No fault", "slow": "Alarm (0.5 s on / 2 s off)", "fast": "Protective action (0.5 s on / 0.5 s off)", "on": "Fault"}}],
     "default": {"power": "on", "run": "on", "grid": "on", "fault": "off"},
     "rules": [
         {"when": {"fault": ["fast"]}, "kind": "danger", "head": "Protection triggered",
          "detail": "Note the LCD message (Alarm menu) and look it up - protection part of the table.", "link": LOOK_LEG},
         {"when": {"fault": ["on"]}, "kind": "danger", "head": "Fault",
          "detail": "Note the LCD message and look it up - fault part of the table.", "link": LOOK_LEG},
         {"when": {"power": ["off"]}, "kind": "caution", "head": "Low DC / no DC",
          "detail": "Check DC polarity, DC voltage above 180 V (23/28TL) and that the DC disconnect is ON."},
         {"when": {"grid": ["flash"]}, "kind": "caution", "head": "AC voltage out of range",
          "detail": "Check the AC voltage is within the IEEE 1547 range and the AC wiring is secure.", "link": "/flow/sol-grid"},
         {"when": {"grid": ["off"]}, "kind": "caution", "head": "No AC voltage", "detail": "Verify AC is available at the inverter (breaker, disconnect)."},
         {"when": {"fault": ["slow"]}, "kind": "caution", "head": "Alarm",
          "detail": "Note the LCD message (fans, sensor, EEPROM, comms) and look it up.", "link": LOOK_LEG},
         {"when": {"run": ["flash"]}, "kind": "info", "head": "Derating", "detail": "Check the ambient isn't above 45 °C. Input power above rating also derates."},
         {"when": {"run": ["on"]}, "kind": "ok", "head": "Normal operation", "detail": "Producing power."},
         {"when": {}, "kind": "info", "head": "Not producing", "detail": "Check for snow on the array, then the FAULT light and LCD status (Sys.Checking / Standby)."}],
     "notes": ["The PVI 36TL manual gives 1.6 s off for the RUN / GRID flash; the 23/28TL manual gives 1.5 s.",
               "Settings password on both: UP, DOWN, UP, DOWN, then ENT.", "The buzzer sounds for faults, including grid faults."],
     "src": S("sol_2328", "9.1 LCD", 38, "Table 9.2")})

FLOW("pvi-legacy-off", "Solectria PVI 23/28TL & 36TL: shut down", LEG,
     "Ramp down from the LCD, open DC then AC, wait 5 minutes, verify.", S("sol_2328", "8.3 Turning Off the Inverter", 36), "o1", {
         "o1": do("Note the LCD message (Alarm menu) before you shut down.", "o2", page=40),
         "o2": do("LCD: from the Main Menu choose 4 Settings → 1 ON/OFF, move to OFF, press ENT. The inverter ramps the current down and stops.", "o3",
                  page=36, detail="Password if asked: UP, DOWN, UP, DOWN, ENT."),
         "o3": do("Turn OFF the DC disconnect, then the AC disconnect. Lock out all DC and AC sources.", "o4", page=47),
         "o4": do("Wait at least 5 minutes after disconnecting all DC and AC.", "o5", page=99, doc="sol_36"),
         "o5": end("Verify absence of DC and AC voltage at the wiring box before working inside.", "ok", page=47,
                   warn="PV conductors up to the fuses stay live in daylight."),
     }, icon="shield", category="safety")

FLOW("pvi-legacy-iso", "Solectria PVI 23/28TL & 36TL: ground / isolation fault", LEG,
     "GFCI.Err or IsolationErr - the manual says check the installation for a ground fault; here's how.",
     S("sol_2328", "10 Troubleshooting and Inverter Messages", 45, "Table 10.1"), "i1", {
         "i1": do("Observe for 10 minutes - humidity-related faults often clear as the array dries.", "i2", page=45),
         "i2": ask("Still faulted?", [("Yes", "i3"), ("No - cleared", "ok")], page=45),
         "i3": do("Shut down (LCD OFF, DC then AC disconnect) and lock out. Wait 5 minutes.", "i4", page=36),
         "i4": do("Remove all string fuses, then insulation-test or measure each string to ground.", "i5",
                  detail="Background (not from these manuals; matches the newer Solectria PVI manual): test string by string and compare - the outlier is usually the fault.",
                  warn="Normally grounded metal may be energized during a ground fault."),
         "i5": ask("Found the string?", [("Yes", "fix"), ("No / intermittent", "svc")]),
         "fix": end("Inspect that string's connectors, home run, conduit entries and module junction boxes. Repair, refit fuses, restart.", "fix"),
         "svc": end("Re-test while the fault is active (often early morning), or contact Solectria customer service.", "service", page=45),
         "ok": end("Cleared - log the event and watch for repeats.", "ok", page=45),
     }, icon="ground")

FLOW("pvi-legacy-arc", "Solectria PVI 23/28TL & 36TL: arc fault", LEG,
     "Inspect, clear with ARCFaultClear, verify with the AFCI test.", S("sol_36", "4.4.8 Arc Fault Current Interruption", 89), "a1", {
         "a1": do("Shut down and have qualified electrical personnel inspect the DC wiring section and PV connectors for arcing damage.", "a2", page=46, doc="sol_2328"),
         "a2": ask("Found damage?", [("Yes", "a3"), ("No", "a4")]),
         "a3": do("Repair the damaged connector, cable or terminal.", "a4"),
         "a4": do("Clear the fault: Settings → OtherCmd → ARCFaultClear. The LCD shows 'Succeed'.", "a5", page=90,
                  detail="ARC Protect can only be cleared manually."),
         "a5": do("Run OtherCmd → AFCI Test. The inverter stops and tests the AFCI.", "a6", page=89),
         "a6": ask("Result?", [("TestFinish", "ok"), ("AFCI Fault / Arcboard Err", "svc")], page=89),
         "ok": end("AFCI healthy. Restart (4 Settings → 1 ON/OFF → ON) and monitor.", "ok", page=91),
         "svc": end("Check the arc board connection, then contact Solectria customer service.", "service", page=98),
     }, icon="bolt")

FLOW("pvi36a-fan", "Solectria PVI 36TL: fans & over-temperature", ["pvi36a"],
     "Clean the vents, then replace the external fans.", S("sol_36", "6.2.3 Replace Cooling Fans", 100), "f1", {
         "f1": do("Check the air vents aren't blocked; clean with a soft brush or vacuum.", "f2", page=100),
         "f2": ask("Still too hot, or abnormal fan noise?", [("Yes", "f3"), ("No - fixed", "ok")], page=100),
         "f3": do("Shut down. Remove the 10 fan-tray screws (6 upper tray, 4 lower tray) with a No. 2 Phillips.", "f4", page=100),
         "f4": do("Disconnect the waterproof fan connector, swap the fan and tie the cable to the tray.", "f5", expect="Fan screws 0.8-1 N·m (8 in-lb)", page=100),
         "f5": do("Refit the fan trays.", "f6", expect="Tray screws 1.2 N·m (10 in-lb)", page=100),
         "f6": end("Restart and confirm the fan alarm has cleared.", "ok", page=100),
         "ok": end("Monitor. Check connections every 6-12 months.", "ok", page=99),
     }, icon="fan")

FLOW("pvi2328-commission", "Commission Solectria PVI 23/28TL", ["pvi2328"],
     "Final checks, MPPT mode, power-up order, Modbus settings.", S("sol_2328", "8 Commissioning", 36), "c1", {
         "c1": do("Remove tools and parts from around the inverter. Final check of all AC and DC wiring. Utility approval in hand.", "c2", page=36),
         "c2": do("With modules connected and disconnects OFF, check each input's PV voltage and polarity with a DVM.", "c3", page=36,
                  expect="Voc < 1000 V · correct polarity"),
         "c3": ask("Equal string count on PV1 and PV2?", [("Yes", "c4"), ("No - odd number", "comb")], page=27),
         "comb": do("Keep the default combined (single) MPPT: busbar INV1+ / INV2+ fitted and S401 on PAR.", "c5", page=28,
                    detail="All inputs on PV1 only would use just 50% of the inverter."),
         "c4": do("For independent MPPTs: remove the INV1+ / INV2+ busbar and set S401 (under the ENT key, inside the wiring box) to IND. Otherwise leave it combined.", "c5", page=28),
         "c5": do("Turn ON the building 3-phase breaker → AC disconnect → DC disconnect.", "c6", page=36),
         "c6": do("Set Modbus: 4 Settings → 5 Commun (password UP, DOWN, UP, DOWN, ENT). Unique address, 9600 baud. S402 termination ON only on the last inverter.", "c7", page=41),
         "c7": ask("Does the inverter connect and the RUN LED light?", [("Yes", "ok"), ("No", "flt")], page=36,
                   expect="Connects above 330 Vdc with 300 W available"),
         "ok": end("Commissioned. Set the time (SysTime) and record the Modbus ID.", "ok", page=41),
         "flt": end("Read the Alarm menu and look up the message.", "fix", page=40),
     }, icon="restart", category="commission")

FLOW("pvi36a-commission", "Commission Solectria PVI 36TL", ["pvi36a"],
     "Checklist, power-up, grid standard, Modbus.", S("sol_36", "3 Commissioning", 69), "c1", {
         "c1": do("Mechanical: bracket secure, screws torqued.", "c2", page=69),
         "c2": do("Cables: on the right terminals, managed, DC polarity correct, DC switch OFF.", "c3", page=69),
         "c3": do("Electrical: AC breaker sized (60 A), AC voltage in range, every string's Voc below 1000 V.", "c4", page=69,
                  expect="Voc < 1000 V · 422-528 Vac"),
         "c4": do("Turn ON the AC breaker → the DC breaker (if fitted) → the DC switch. The LCD lights and shows 'sys checking'.", "c5", page=69),
         "c5": do("Set the grid standard: DOWN + ENT together on the main screen, password UP, DOWN, UP, DOWN → 5 InternConn → IEEE1547 / Rule-21 / Heco-OHM / Heco-ML.", "c6",
                  page=70, warn="Check with the utility before selecting the grid standard."),
         "c6": do("Set Modbus: 4 Setting → 5 Com. → Address (1-128, unique, different from any meter) and BaudRate (1 = 9600, 2 = 19200). S402 ON only at the last inverter.", "c7", page=58),
         "c7": ask("Normal screen and RUN LED on?", [("Yes", "ok"), ("No - FAULT LED", "flt")], page=71),
         "ok": end("Commissioned. Set time and language (4.4.4).", "ok", page=71),
         "flt": end("Read the LCD message and look it up.", "fix", page=94),
     }, icon="restart", category="commission")

# extend the generic Solectria grid guide to the older string inverters
for _fl in FLOWS:
    if _fl["id"] == "sol-grid":
        _fl["models"] = _fl["models"] + LEG

ART("pvi2328-install", "sol", "Solectria PVI 23/28TL: installation essentials",
    "Clearances, grounding, string fusing, AC sizing and the communication board.",
    [sec("Mounting & clearances (pp. 15-17)", [
        "Vertical or tilted back 15-90° from horizontal. Never tilted forward, on its back or upside down.",
        "≥ 12 in (305 mm) left and above · ≥ 20 in (508 mm) between inverters · 24 in (610 mm) below for an eye-level LCD (can drop to 10 in).",
        "Bracket: 8 holes, 13/32 in drill. Wiring box to main housing 25 in-lb; fasteners 14 in-lb.",
        "Full power to 45 °C. North side of buildings / arrays recommended; avoid direct sun."]),
     sec("Knockouts & grounding (pp. 21-23)", [
        "DC and AC: 1 or 1-1/4 in knockouts (bottom and side); comms 3/4 in. Extra knockouts may void the warranty.",
        "The side AC knockout loses about 25% of its area to the AC / comms barrier.",
        "DC and AC ground bars: 4 terminals each, 6-10 AWG Cu, 14 in-lb. AC system ground stud (M5) and external ground: 8-10 AWG, 14 in-lb."]),
     sec("DC strings (Table 5.1, p.26)", table=[
        ["Inputs", "Fuse (1000 V)", "Wire / torque"],
        ["8", "12 A", "≤ 4 AWG · 30 in-lb"], ["7", "15 A", "≤ 4 AWG · 30 in-lb"],
        ["6", "23TL 15 A · 28TL 20 A", "≤ 4 AWG · 30 in-lb"], ["5", "20 A", "≤ 4 AWG · 30 in-lb"],
        ["4", "25 A", "≤ 4 AWG · 30 in-lb"], ["2 / 1", "Fuse bypass kit (fuse externally)", "≤ 2 AWG · 50 in-lb"]],
        note="90 °C PV Cu conductors; terminals Cu only. Remove all fuses and verify polarity and Voc < 1000 V before fitting them."),
     sec("AC (Table 6.1, p.30)", [
        "5 conductors: L1, L2, L3, N and ground. 4-wire wye ONLY - corner-grounded delta and other configurations are not compatible.",
        "AC wire 6-4 AWG Cu, 30 in-lb. Breaker: 23TL 35 A · 28TL 45 A."]),
     sec("Communication board (Table 7.1, pp. 33-34)", table=[
        ["Item", "Use"],
        ["P203 / P204 (RJ45)", "RS485: pin 1 = 485+, pin 3 = 485-, pin 7 = COM"],
        ["P208 (5-pin)", "3 = RS485+, 4 = RS485-, 5 = COM"],
        ["S402", "120 Ω termination - ON only at the last inverter"],
        ["S401", "MPPT mode: PAR (combined) / IND (independent)"],
        ["P205 / P207", "Dry contact (remote alarm) / USB (factory firmware)"]],
        note="One DAS: up to 32 inverters (16 before S/N 12241447010 / 12231447001), same baud (9600), unique Modbus IDs.")],
    [{"doc": "sol_2328", "sec": "3 Inverter Mounting", "page": 15}, {"doc": "sol_2328", "sec": "5 DC Connections", "page": 26},
     {"doc": "sol_2328", "sec": "6 AC Connections", "page": 30}, {"doc": "sol_2328", "sec": "7 Communication", "page": 33}], ["pvi2328"])

ART("pvi36a-install", "sol", "Solectria PVI 36TL: installation essentials",
    "Mounting angle, spacing, cables, fuses, torques, transformer rules and Modbus wiring.",
    [sec("Mounting & spacing (pp. 16-18)", [
        "Vertical if possible; may tilt back to no less than 15° from horizontal. Shade cover REQUIRED at 75° or less.",
        "≥ 500 mm (19.7 in) between inverters - 30 in when the ambient is above 45 °C.",
        "Pillar mounting: ≥ 300 mm (11.8 in) sides, ≥ 600 mm (23.6 in) below, ≥ 200 mm (7.9 in) above.",
        "On Unistrut or array racking the gap from one inverter's bottom to the next one's top can be as small as 4 in (100 mm)."]),
     sec("Cables (Table 2.3, p.27)", table=[
        ["Conductor", "Range"],
        ["AC L1/L2/L3/N", "#6-1 AWG Cu (#6 recommended) · #4-1 AWG Al (#4 recommended)"],
        ["Ground", "#10-6 AWG Cu (#8 recommended)"],
        ["RS485", "UTP CAT-5e or 3 × #22-18 AWG"]],
        note="Knockouts: DC and AC 1-1/4 in, comms 3/4 in (bottom and side)."),
     sec("DC fusing (pp. 31-36)", [
        "Standard 15 A, 1000 V fuses. Size at 1.56 × string Isc, next size up. Holders also take 20 A (SPF020), 25 A (SPF025) and 30 A (SPF030) for combined strings - never two 30 A fuses side by side.",
        "Up to 10 inputs: ≤ 4 AWG at 30 in-lb. Bypass terminals (1-2 inputs): ≤ 2 AWG at 50 in-lb. Terminal block 3.4 N·m (30 in-lb).",
        "Max DC/AC ratio 1.5. Balance strings between the two MPPT zones unless combined (S401 = 2, busbar fitted at 14 in-lb)."]),
     sec("AC & grid (pp. 38-40)", table=[
        ["Item", "Value"],
        ["AC terminal block", "30 in-lb (3.5 N·m)"], ["Internal ground bar / stud", "14 in-lb (1.6 N·m)"],
        ["External ground point", "14 in-lb (1.6 N·m)"], ["AC breaker", "60 A, 3- or 4-pole"]],
        note="4-wire wye only. The neutral is for voltage sensing - it can be no smaller than the EGC. Transformer kVA ≥ 1.05 × total inverter kVA; up to 70 inverters per transformer."),
     sec("Modbus (pp. 42-43)", [
        "P208: pin 3 = RS485+, pin 4 = RS485-. S402 = 120 Ω termination (ON only at the last inverter). S401: 1 = independent, 2 = parallel MPPT.",
        "Up to 32 devices per chain, max 1600 ft (500 m). Shielded twisted pair (Belden 9841 or Southwire 58165802).",
        "Shield continuous and grounded ONLY at the DAS - never at an inverter (ground loops)."])],
    [{"doc": "sol_36", "sec": "2.2 Mechanical Installation", "page": 16}, {"doc": "sol_36", "sec": "2.3 Electrical Installation", "page": 27},
     {"doc": "sol_36", "sec": "2.3.2 AC and Ground Connection", "page": 40}, {"doc": "sol_36", "sec": "2.4 Communication", "page": 42}], ["pvi36a"])

# ---- PVI 50/60TL Rev F (same product as the 'pvi' model's 50/60TL; older manual)
ART("pvi5060f-install", "sol", "Solectria PVI 50/60TL (Rev F units): install & service notes",
    "Items in the 2018 Rev F manual that matter on older 50/60TL units.",
    [sec("H4 wiring box (p.38)", [
        "Units with the H4 wiring box must use the Amphenol H4 connectors from the accessory kit (14 AWG contact pins supplied; other wire sizes need other pins).",
        "MC4 is NOT compatible with Amphenol H4 - mating them can damage equipment.",
        "Strip 0.276 in (7.0 mm); Amphenol strip tool H4TS0000."]),
     sec("AC terminations (p.98 figure)", [
        "AC output: 90 °C wire, 3 AWG - 2/0 AWG Cu or 2 AWG - 2/0 AWG Al, 110 in-lb.",
        "AC ground: 90 °C Cu, 6-4 AWG on the internal bar or external stud, 50 in-lb."]),
     sec("Local firmware update (p.98)", [
        "USB drive under 8 GB, formatted FAT32. Put the LCD and DSP firmware files (from Solectria support) in the root folder.",
        "Insert it in the USB port on the communications board, enter Settings with the password, select Firmware Update and choose LCD or DSP.",
        "Repeat for the other file. If an update fails, go back to the copy step when prompted."]),
     sec("Fault codes", [
        "The Rev F troubleshooting table (pp. 86-92) matches the codes already in the app for the 'Solectria PVI 25-60TL' model - look them up there.",
        "Rev F restart wording: turn both AC and DC disconnects off for 2 minutes (alarms), or wait 1 minute between OFF and ON (protections)."])],
    [{"doc": "sol_5060f", "sec": "2.3.1.2 DC Connection for H4 Wiring Box", "page": 38},
     {"doc": "sol_5060f", "sec": "6.4 Local Firmware Update", "page": 98}, {"doc": "sol_5060f", "sec": "6.1.2 LCD Fault and Troubleshooting", "page": 86}], ["pvi"])

# ================================================================================================ SOLECTRIA PVI 50-100KW
L5 = lambda page: S("sol_50100", "7.1 Inverter Messages", page)
SOL5_SVC = "Turn off the inverter and contact Solectria. The inverter may need service by an authorized provider."
for _id, _c, _type, _t, _steps, _pg, _kw in (
    ("derate", "Power Derating", "warning", "Inverter derating", ["Check string sizing, ambient temperature, fan operation, clear vents and AC wire sizing."], 74,
     "derating derate power low"),
    ("vachigh", "AC Voltage High", "protection", "AC grid voltage above the high limit",
     ["Measure the actual VAC and compare it with the LCD VAC.", "If VAC is above the limit the inverter restarts when it returns to normal."], 74, "grid voltage high"),
    ("vaclow", "AC Voltage Low", "protection", "AC grid voltage below the low limit",
     ["Measure the actual VAC and compare it with the LCD VAC.", "If VAC is below the limit the inverter restarts when it returns to normal."], 74, "grid voltage low"),
    ("fhigh", "AC Freq High", "protection", "AC grid frequency above the high limit",
     ["If possible measure the frequency, or contact the utility.", "The inverter restarts when frequency returns to the normal range."], 74, "grid frequency high hz"),
    ("flow", "AC Freq Low", "protection", "AC grid frequency below the low limit",
     ["If possible measure the frequency, or contact the utility.", "The inverter restarts when frequency returns to the normal range."], 74, "grid frequency low hz"),
    ("contactor", "Contactor Fail", "fault", "AC contactor or sensing circuit failed", [SOL5_SVC], 74, "contactor"),
    ("ct", "CT Failure", "fault", "Internal current monitoring failed",
     ["Turn the DC and AC off and restart the inverter.", "If it repeats, the inverter needs inspection and service."], 74, "ct current transformer"),
    ("thermal", "Thermal disc.", "fault", "AC contactor open while commanded closed", [SOL5_SVC], 74, "thermal disc contactor"),
    ("ntc", "NTC Failure", "fault", "Internal temperature sensor failed",
     ["Turn the DC and AC off and restart the inverter.", "If it repeats, the inverter needs inspection and service."], 75, "ntc temperature sensor"),
    ("igbt", "IGBT Overtemp", "protection", "Internal temperature over the limit",
     ["Turn the DC and AC off, let the inverter cool to ambient and restart.", "Check the intake louver, insect screen and fans (see the GFDI / maintenance guide)."], 75,
     "igbt overtemp temperature hot"),
    ("desat", "Desat Error", "fault", "Internal component sensing fault",
     ["Turn the DC and AC off and restart the inverter.", "If it repeats, the inverter needs inspection and service."], 75, "desat igbt"),
    ("waitgrid", "Waiting for grid", "warning", "Grid voltage may not be present", ["Check for grid voltage on all phases."], 75, "grid missing waiting"),
    ("reconnect", "VAC Low Reconnecting", "warning", "Abnormal AC voltage - 5 minute reconnect wait", ["Wait for the inverter to restart."], 75, "reconnect wait 5 minutes"),
    ("phasing", "Reverse phasing", "protection", "AC phasing doesn't match the inverter",
     ["Swap two phase wires at the inverter AC terminals in the AC disconnect, then restart."], 75, "phase rotation reverse"),
    ("vmpp", "Min Vmpp reached", "warning", "Tracking at the minimum MPP voltage", ["The inverter holds the DC voltage at this level until Vmpp rises."], 75, "vmpp mppt minimum"),
    ("acopen", "AC Contact Open", "fault", "AC contactor open while commanded closed", [SOL5_SVC], 75, "contactor open"),
    ("vsense", "Vsense Err", "fault", "Voltage-sensing circuit failure", [SOL5_SVC], 75, "vsense voltage sensing"),
    ("openphase", "Open Phase", "protection", "One AC phase not present",
     ["Verify there's AC voltage on all phases at the inverter and that all fuses are intact."], 75, "open phase missing fuse"),
    ("psfail", "PS Fail", "fault", "Power stage failure", [SOL5_SVC], 75, "power stage"),
    ("freqlock", "Lost Freq Lock", "fault", "Voltage-sensing circuit failure", [SOL5_SVC], 75, "frequency lock"),
    ("vdcctrl", "VDC Ctrl Fail", "fault", "DC voltage outside regulation", [SOL5_SVC], 75, "dc voltage regulation"),
):
    F("pvi50100-" + _id, ["pvi50100"], _c, _type, _t, _steps, L5(_pg), quick=_steps[:3],
      keywords=_kw + " pvi 50kw 60kw 75kw 85kw 100kw central")
F("pvi50100-gfdi", ["pvi50100"], "DC GND Fault / Ground Fault LED", "protection", "Ground fault in the PV array (GFDI)",
  ["DO NOT TOUCH any equipment - inverter, disconnects, combiners, modules or racking.",
   "Have the installer or another qualified person locate and repair the ground fault.",
   "If the GFDI fuse is blown: find and fix the fault, then replace the fuse with the same make / model (Bussmann KLM-2, 2 A, 600 Vdc). Never fit a larger fuse."],
  L5(75), quick=["Don't touch anything", "Find & fix the fault", "Replace GFDI fuse (KLM-2 2 A only)"],
  cautions=["Normally grounded conductors and equipment may be energized during a ground fault.",
            "If the GFDI fuse blows when strings are connected, find the fault before going on."],
  flow="pvi50100-gfdi", keywords="ground fault gfdi yellow led fuse klm-2 pvi 50kw 100kw", related=["pvi50100-error"])
F("pvi50100-error", ["pvi50100"], "Error LED red", "led", "Not producing because of an error or fault",
  ["Read the LCD message and look it up.", "Check: AC connected, clockwise phase rotation, DC connected and correct polarity.",
   "Check string Vmp at high temperature and Voc at low temperature suit the input range (300-600 V)."],
  S("sol_50100", "7.2 Troubleshooting", 76), quick=["Read the LCD message", "AC present & rotation OK?", "DC polarity OK?"],
  keywords="error red led pvi 50kw 100kw")
F("pvi50100-noled", ["pvi50100"], "No LEDs in sun", "led", "No LED indication while the sun is shining",
  ["Verify the AC and DC voltages are within range.", "Verify the fuses in the AC and DC disconnects (if fused / sub-combiner) are good.",
   "Control electronics start at 245 Vdc; the 24 V supply needs about 250 Vdc."],
  S("sol_50100", "7.2 Troubleshooting", 77), quick=["AC & DC in range?", "Disconnect fuses OK?", "DC > 250 V?"], keywords="no led dark no power pvi 50kw 100kw")
F("pvi50100-hot", ["pvi50100"], "Overheating / low output", "led", "Overheating, power derating or no output",
  ["Is the ambient air above 130 °F (55 °C)?", "Is the front intake louver or rear / bottom outlet blocked?",
   "Check the insect screens in the front louver (16 Phillips screws) for dust, pollen and debris.",
   "Fan not running: check the 10 A AC fan fuses and the fan relay inside the main enclosure, and that the fan spins freely.",
   "No grid sensing: grid-sensing fuses (1 A) blown - contact Solectria, don't just replace them."],
  S("sol_50100", "7.2 Troubleshooting", 76), quick=["Ambient > 55 °C?", "Clean louver screens", "Fan fuses 10 A / relay"],
  keywords="overheat derate fan fuse louver pvi 50kw 100kw")
PANELS.append(
    {"id": "pvi50100", "brand": "sol", "models": ["pvi50100"], "title": "Solectria PVI 50-100KW - LED indicators", "face": "Solectria PVI 50-100KW",
     "leds": [{"id": "power", "label": "Power", "color": "green", "states": {"on": "Powered, able to feed the grid", "off": "Unpowered"}},
              {"id": "gf", "label": "Ground Fault", "color": "yellow", "states": {"off": "No ground fault", "on": "PV array ground fault detected"}},
              {"id": "err", "label": "Error", "color": "red", "states": {"off": "Operating normally", "on": "Not producing - error or fault"}}],
     "default": {"power": "on", "gf": "off", "err": "off"},
     "rules": [
         {"when": {"gf": ["on"]}, "kind": "danger", "head": "Ground fault - DO NOT TOUCH",
          "detail": "Normally grounded conductors may be energized. Qualified person must locate the fault; GFDI fuse KLM-2 2 A only.",
          "link": "/fault/pvi50100-gfdi"},
         {"when": {"err": ["on"]}, "kind": "danger", "head": "Error / fault", "detail": "Read the LCD message and look it up.",
          "link": "/?tab=lookup&model=pvi50100"},
         {"when": {"power": ["off"]}, "kind": "caution", "head": "Unpowered",
          "detail": "Check AC and DC are in range and the disconnect fuses are good. Electronics start at 245 Vdc.", "link": "/fault/pvi50100-noled"},
         {"when": {}, "kind": "ok", "head": "Normal", "detail": "Powered and able to feed the grid."}],
     "notes": ["Start-up: green and red on (initializing), then slow green blink, fast green blink, then solid green when on-line (p.33).",
               "For other LED combinations the manual says to contact Solectria."],
     "src": S("sol_50100", "6 LED Indicators", 37)})

FLOW("pvi50100-off", "Solectria PVI 50-100KW: shut down / open the enclosure", ["pvi50100"],
     "ESC 2 s → DC → AC → 60 s after the LEDs go out.", S("sol_50100", "7.5 Opening Main Enclosure", 79), "o1", {
         "o1": do("Note the LCD message. Press and hold ESCAPE for 2 seconds to disable the power output.", "o2", page=79),
         "o2": do("Turn OFF the DC disconnect switch, then the AC disconnect switch.", "o3", page=79),
         "o3": do("Wait until all LEDs have been off for 60 seconds - the DC bus capacitors are discharging.", "o4", page=79),
         "o4": ask("Opening the DC or AC disconnect enclosure too?", [("No - main enclosure only", "ok"), ("Yes", "o5")], page=79),
         "o5": end("Isolate it at the source first: the array side of the DC disconnect stays live in daylight, and the AC side from the point of interconnection.", "danger", page=79,
                   warn="Only open when it's dry - no work if an electrical storm is possible."),
         "ok": end("Lock out, tag out and verify absence of voltage. Before closing, look for corrosion, loose parts, pests, dirt and overheated parts.", "ok", page=79),
     }, icon="shield", category="safety")

FLOW("pvi50100-gfdi", "Solectria PVI 50-100KW: ground fault (GFDI)", ["pvi50100"],
     "Yellow Ground Fault LED or 'DC GND Fault' - find the fault, then replace the GFDI fuse.", S("sol_50100", "4.7 DC GFDI", 28), "g1", {
         "g1": do("DO NOT TOUCH the inverter, disconnects, combiners, modules or racking. Normally grounded metal may be energized.", "g2", page=29),
         "g2": do("Qualified person: shut down (ESC 2 s, DC OFF, AC OFF) and wait 60 s after the LEDs go out.", "g3", page=79),
         "g3": ask("Is the GFDI fuse (holder F3) blown?", [("Yes", "g4"), ("No", "g5")], page=30),
         "g4": do("Find the fault in the array or DC wiring before replacing anything.", "g5", page=29),
         "g5": do("Isolate combined strings and test each to ground to locate the fault. Repair it.", "g6",
                  detail="Background (not from the manual): open sub-combiner fuses / breakers and test one circuit at a time."),
         "g6": do("Fit a new GFDI fuse - Bussmann KLM-2 (2 A, 600 Vdc) only.", "g7", page=80, warn="Never use a larger fuse."),
         "g7": ask("Does the fuse stay intact with all strings connected?", [("Yes", "ok"), ("No - blows again", "g4")], page=29),
         "ok": end("Ground fault eliminated. Restart and confirm the Ground Fault LED is off.", "ok", page=29),
     }, icon="ground")

FLOW("pvi50100-commission", "Commission Solectria PVI 50-100KW", ["pvi50100"],
     "Final checks, phase rotation, power-up and what you should see and hear.", S("sol_50100", "5 Commissioning the Inverter", 33), "c1", {
         "c1": do("Inverter secured; all power and grounding connections made. Remove tools, parts and shipping packing (door cowl, around the contactor, DC switch).", "c2", page=33),
         "c2": do("Final check of all AC and DC power and grounding wiring.", "c3", page=33),
         "c3": do("With disconnects OFF, check PV voltage and polarity at the DC terminals with a DVM.", "c4", page=33, expect="Voc ≤ 600 V"),
         "c4": do("Check AC phase rotation for L1, L2, L3 with a phase-rotation meter.", "c5", page=33, expect="Clockwise L1/A → L2/B → L3/C"),
         "c5": do("Turn ON the interconnection breaker → the inverter AC disconnect → the DC disconnect.", "c6", page=33),
         "c6": do("Watch the LEDs: green + red on, then slow green blink, then fast green blink. Listen for the contactor closing and a slight 60 Hz transformer hum.", "c7", page=33,
                  expect="DSP active at 245 V · on-line above 400 V (380 V LV)"),
         "c7": ask("Solid green LED with PAC and EAC on the LCD?", [("Yes", "ok"), ("Reverse phasing message", "rp"), ("No / red LED", "flt")], page=33),
         "rp": end("Swap two phase wires at the inverter AC terminals and restart.", "fix", page=75),
         "ok": end("Commissioned and on-line.", "ok", page=33),
         "flt": end("Read the LCD message and look it up.", "fix", page=74),
     }, icon="restart", category="commission")

ART("pvi50100-install", "sol", "Solectria PVI 50-100KW: installation & maintenance essentials",
    "Clearances, lifting, AC / DC rules, GFDI, remote shutdown terminals, fuses and PM intervals.",
    [sec("Placement & clearances (pp. 9-12)", [
        "Full power -40 to +55 °C (130 °F) at the intake. Keep out of direct sun (metal sun-shield if needed); north side preferred.",
        "Keep the 4 in space under the enclosure between the feet clear - air exhausts rear and bottom.",
        "≥ 8 in (200 mm) behind (12 in recommended) and ≥ 12 in (300 mm) above. All doors must open fully.",
        "Weight 1,450 lb (50-60 kW) / 1,875 lb (75-100 kW). Forks at 27 in outside spacing between the 4 × 4 in feet. Four ½ in grade 5 / 8 or stainless bolts.",
        "Remove shipping packing (front door cowl, around the contactor, DC switch mechanism)."],
        table=[["Model", "Indoor heat to remove"], ["50 kW", "7,000 Btu/hr"], ["60 kW", "8,250 Btu/hr"], ["75 kW", "8,000 Btu/hr"],
               ["85 kW", "12,000 Btu/hr"], ["100 kW", "14,000 Btu/hr"]]),
     sec("AC (pp. 18-23)", [
        "Phase rotation must be L1/A, L2/B, L3/C clockwise. Lugs are single-conductor. Terminals dual-rated Cu/Al, 75 °C.",
        "No neutral needed (3-wire). The optional neutral kit is isolated from ground; neutral current from site imbalance can heat and age the inverter.",
        "Neutral kit torque: 200 A switch 6 AWG-250 kcmil at 275 in-lb · 400 A switch 1/0-750 kcmil at 500 in-lb.",
        "No AC ground-fault protection in the inverter. Connect on the supply side of a site GFP device unless that device is listed for backfeed."]),
     sec("DC, GFDI and surge (pp. 28-31)", [
        "DC breaker sub-combiner: grounded vs ungrounded terminals torque differently (e.g. 40-100 A breakers: 275 in-lb grounded, 45 in-lb ungrounded). Hold the lug with a wrench while torquing.",
        "GFDI fuse holder F3: Bussmann KLM-2, 2 A, 600 Vdc - replace only with the same.",
        "DC SPD (Type 2) in the DC disconnect: a red flag marks an insert that needs replacing."]),
     sec("Customer terminals (pp. 31-32)", table=[
        ["Terminal", "Use"], ["TB9 / TB10", "Remote shutdown input / return - isolated 24 Vdc (21.6-26.4 V, 100 mA), 26-14 AWG"],
        ["TB11 / TB12 / TB13", "Revenue-grade meter RS485 A / B / GND"]],
        note="Remote shutdown ramps power down in about 1 second; the inverter won't reconnect until the signal is removed."),
     sec("AC disconnect fuses (Table 7.1, p.80)", table=[
        ["Voltage", "50 / 60 / 75 / 85 / 100 kW"], ["208 V", "175 / 225 / 300 / 300 / 350 A"], ["240 V", "150 / 200 / 225 / 300 / 300 A"],
        ["480 V", "110 / 110 / 125 / 150 / 150 A"], ["600 V", "110 / 110 / 110 / 110 / 125 A"]],
        note="600 Vac-rated fuses of the same type only. DC sub-combiner fuses: 600 Vdc, same type."),
     sec("Preventive maintenance (pp. 77-78)", table=[
        ["Site", "Inspect · clean louvers · connections · signals"],
        ["Indoor, climate controlled", "12 · 12 · 12 · 24 months"], ["Outdoor, covered", "12 · 6 · 6 · 12 months"],
        ["Outdoor, exposed", "6 · 6 · 6 · 12 months"], ["Harsh", "3 · 3 · 6 · 12 months"], ["Extremely harsh", "1 · 1 · 6 · 12 months"]],
        note="Clean the intake louver with the inverter off and locked out: vacuum it in place, or remove it and blow compressed air from the insect-screen side.")],
    [{"doc": "sol_50100", "sec": "2.1 Clearance Requirements", "page": 10}, {"doc": "sol_50100", "sec": "4.4 AC Power Connections", "page": 18},
     {"doc": "sol_50100", "sec": "4.9 Remote Shutdown", "page": 32}, {"doc": "sol_50100", "sec": "7.6 Fuse replacements", "page": 80},
     {"doc": "sol_50100", "sec": "7.3 Preventative Maintenance", "page": 77}], ["pvi50100"])

# ================================================================================================ USEFUL INFO (non-manual docs)
ART("sol-mb-1436", "sol", "Solectria PVI 14-36TL: Modbus map & alarm decoder",
    "Port settings, key registers, operating states and what each internal Protect / Fault code means.",
    [sec("Port settings (p.4)", [
        "Modbus RTU, 8 data bits, no parity, 1 stop bit, half duplex. 9600 or 19200 baud. IDs 1-128.",
        "Up to 3000 ft total, no more than 300 ft between inverters.",
        "32/64-bit values are big-endian across consecutive registers. 'Not implemented' reads 0x8000 (int16), 0xFFFF (uint16)."]),
     sec("Read registers - function 0x04 (pp. 5-8)", table=[
        ["Register", "Value"], ["0x0005", "Firmware: 0xAABB = DSP AA, LCD BB (× 0.01)"], ["0x0006 (4)", "Serial number, BCD"],
        ["0x000A (10)", "Model string, e.g. PVI36TL-480"], ["0x0016 (2)", "Lifetime energy, kWh"], ["0x0018", "Today's energy, × 0.1 kWh"],
        ["0x001D / 0x001E", "AC power kW / apparent kVA, × 0.1"], ["0x001F-0x0021", "Grid Uab / Ubc / Uca, × 0.1 V"],
        ["0x0022-0x0024", "Phase A / B / C current, × 0.1 A"], ["0x0025 / 0x0026", "MPPT1 V / A, × 0.1"], ["0x0027 / 0x0028", "MPPT2 V / A, × 0.1"],
        ["0x002B", "Grid frequency, × 0.1 Hz"], ["0x002C / 0x002D", "Heatsink / internal temperature in degrees C, × 0.1"], ["0x002F", "Operating state (below)"],
        ["0x0030 (4)", "Error timestamp, BCD"], ["0x0034", "Permanent fault (PFault) register"], ["0x0035", "Warning register"],
        ["0x0036-0x003A", "Fault0-Fault4 registers (Fault3/4 on 23-36TL only)"]]),
     sec("Operating state 0x002F (p.9)", table=[
        ["Value", "State · LEDs (Power Run Grid Fault)"], ["0x8000", "Fault · On Off On Blink"], ["0x4000", "Check · On Off On Off"],
        ["0x2000", "Standby (low PV or manual off) · On Off On Off"], ["0x1000", "Running · On On On Off"], ["0x0800", "Derating · On Blink On Off"]]),
     sec("Control registers - read 0x03, write 0x06 / 0x10 (pp. 10-16)", [
        "0x1000 On/Off: write 0xAAAA = on, 0x5555 = off. Turns back on by itself when DC power cycles (next morning).",
        "0x1001 temporary active power limit (× 0.1 %, 0-1000) - enable curtailment first by writing 1 to 0x1046. Resets overnight.",
        "0x1002 temporary power factor (× 0.001) - on 23-36TL enable with 1 in 0x1047. 0x1003 temporary reactive power, up to ±60%.",
        "Don't write to reserved or unlisted registers - it can damage the inverter and void the warranty."]),
     sec("Alarm severity (p.23)", table=[
        ["Category", "Behaviour · FAULT LED"], ["Warning", "Keeps running · slow blink"], ["Fault", "Stops until the condition clears · fast blink"],
        ["PFault", "Stops and stays off - site visit, cycle DC and AC · steady on"]],
        note="A PFault is the same Protect code tripping more than 3 times in 5 minutes (e.g. Protect0090 → Fault0130)."),
     sec("23/28/36TL code decoder (pp. 24-30)", table=[
        ["Code", "Meaning (trip point)"],
        ["Protect0010", "Output current sampling offset (> 3%)"], ["Protect0020", "Grid relay error - voltages across the relay don't match"],
        ["Protect0030", "Inverter over-current (> 65 A)"], ["Protect0040 / 0240", "MPPT1 / MPPT2 boost over-current (> 25 A)"],
        ["Protect0050", "Inverter soft-start timeout (> 10 s)"], ["Protect0060", "Bus soft-start timeout - bus can't reach reference"],
        ["Protect0070", "Bus imbalance (> 100 V)"], ["Protect0080", "Bus low (sum < 100 V)"], ["Protect0090", "Bus over-voltage, firmware (sum > 925 V)"],
        ["Protect0100", "Leakage-current sensor failure"], ["Protect0120", "Power module tripped"], ["Protect0130", "Inverter current imbalance (> 8%)"],
        ["Protect0140", "Hardware over-current"], ["Protect0150", "MiniMCU grid error"], ["Protect0160", "Can't identify 50/60 Hz (< 55 or > 70 Hz)"],
        ["Protect0170", "DC injection high (> 0.5% In, settable)"], ["Protect0180", "DCI sampling offset (> 10%)"],
        ["Protect0190", "Inverter voltage sampling offset (> 5%)"], ["Protect0260", "PV abnormal input"],
        ["Protect0590", "DC/AC ratio too large"], ["Protect0610", "Static GFCI - continuous leakage > 300 mA"], ["Protect0620", "Internal 15 V supply low"],
        ["GFCIErr", "Dynamic leakage - sudden > 30 mA"], ["IsolationErr", "Insulation < 250 kΩ (23/28TL)"],
        ["PV1/PV2 VoltOver", "MPPT over-voltage (> 1020 V)"], ["PV1/PV2 Reverse", "Negative MPPT current (< -2 A)"],
        ["TempOver", "Power module > 107 °C or cabinet > 70 °C"], ["GridF.OutLim", "< 59.3 Hz or > 60.5 Hz"],
        ["GridV.OutLim", "Phase / line < 88% or > 110%, loss of a phase, or imbalance > 2.6%"],
        ["Warn0050 / Warn0030 / Warn0090", "Temp sensor (< -25 °C) / DSP EEPROM / LCD EEPROM"],
        ["Fault0130 / 0120 / 0110 / 0100", "Protect0090 / 0080 / 0070 / 0020 more than 3× in 5 min"],
        ["Fault0090 / 0070 / 0050", "Protect0610 / 0170 / 0140 more than 3× in 5 min"],
        ["Fault0010 / 0140 / 0150 / 0160", "Protect0120 / 0210 / 0230 / 0620 more than 3× in 5 min"]],
        note="PVI 14TL and 20TL use different thresholds (20TL shows IntProtectA-Z letters instead of numbers) - check the document for those."),
     sec("Field tips", bg=True, bullets=[
        "Background (not from the document): reading 0x002F and 0x0034-0x003A remotely tells you before the truck roll whether a site visit is mandatory (PFault) or the unit will recover by itself (Fault)."])],
    [{"doc": "sol_mb", "sec": "1.5 RS485 Modbus", "page": 4}, {"doc": "sol_mb", "sec": "2 Modbus Register Tables", "page": 5},
     {"doc": "sol_mb", "sec": "4 Inverter Alarms", "page": 23}], ["pvi2328", "pvi36a"])

ART("sol-ds-1436", "sol", "Solectria PVI 14-36TL datasheet: specs side by side",
    "Quick comparison of the 14 / 20 / 23 / 28 / 36TL family - useful for string sizing and replacements.",
    [sec("DC input", table=[
        ["Spec", "14TL · 20TL · 23TL · 28TL · 36TL"],
        ["Max Voc", "600 V · 600 V · 1000 V · 1000 V · 1000 V"],
        ["Operating range", "180-580 · 260-580 · 300-900 · 300-900 · 280-950 V"],
        ["Full-power MPPT", "300-540 · 300-550 · 480-800 · 500-800 · 520-800 V"],
        ["Max current per MPPT", "25 · 35 · 25 · 29 · 34 A"],
        ["Max Isc per MPPT", "45.5 · 45 · 41 · 48 · 60 A"],
        ["Max PV per MPPT", "9.5 · 13.5 · 15.5 · 19 · 27 kW"],
        ["Strike", "300 V (14/20TL) · 330 V (23-36TL)"]],
        note="2 MPP trackers with 4 fused inputs each (8 total). Fuses 15 A (30 A only for combined inputs on the larger models)."),
     sec("AC output & general", table=[
        ["Spec", "14TL · 20TL · 23TL · 28TL · 36TL"],
        ["Voltage / power", "208 V 14 kW · 480 V 20 / 23 / 28 / 36 kW"],
        ["Max current", "39 · 25.5 · 27.7 · 33.7 · 43.3 A"],
        ["Peak / CEC efficiency", "96.9/96.0 · 97.4/97.0 · 98.6/98.0 · 98.6/98.0 · 98.5/98.0 %"],
        ["Ambient (derating)", "14/20TL over 50 °C · 23-36TL over 45 °C"],
        ["Size (H × W × D)", "14/20TL 1057 × 544 × 216 mm · 23-36TL 1001 × 600 × 232 mm"],
        ["Weight", "64 · 60 · 47.2 · 47.2 · 56.5 kg"]],
        note="RS485 Modbus RTU standard; SolrenView monitoring and revenue-grade metering optional. Type 4, < 50 dBA @ 3 m.")],
    [{"doc": "sol_ds1436", "sec": "Specifications", "page": 2}], ["pvi2328", "pvi36a"])

ART("sol-drawings", "sol", "Solectria wall layouts: PVI 23-36TL and PVI 50/60TL drawings",
    "Clearances, bracket holes and overall sizes from the dimension drawings.",
    [sec("PVI 23TL / 28TL / 36TL", table=[
        ["Item", "Dimension"],
        ["Clearance", "≥ 12 in (305 mm) above and to the side wall · ≥ 20 in (508 mm) between inverters · ≥ 24 in (610 mm) below (can be changed to suit the site)"],
        ["Bracket holes", "8 × 3/8 in (10 mm) · 9.84 in (250 mm) column spacing · 20.55 in (522 mm) vertical"],
        ["Layout", "≥ 13.8 in (350 mm) from the side wall to the first holes · ≥ 43.6 in (1108 mm) centre to centre between inverters · bracket 18.9-19.7 in (480-500 mm) wide"],
        ["Bracket height", "Lower holes ≥ 32 in (813 mm) above floor · ≥ 20.7 in (525 mm) from the ceiling"],
        ["Inverter", "600 × 1000 mm (23.6 × 39.4 in)"]]),
     sec("PVI 50TL / 60TL", table=[
        ["Item", "Dimension"],
        ["Clearance", "≥ 300 mm (11.8 in) above and to the side · ≥ 500 mm (19.7 in) between inverters · ≥ 600 mm (23.6 in) below"],
        ["Bracket holes", "8 × 10 mm · 250 mm (9.84 in) column spacing · 465 mm (18.3 in) vertical"],
        ["Layout", "≥ 350 mm (13.8 in) side wall to first holes · ≥ 1100 mm (43.3 in) centre to centre · bracket 480-500 mm wide"],
        ["Bracket height", "Lower holes ≥ 874 mm (34.4 in) above floor · ≥ 435 mm (17.1 in) from the ceiling"],
        ["Inverter", "600 × 1000 mm, 260 mm deep (23.6 × 39.4 × 10.2 in)"]]),
     sec("Field tips", bg=True, bullets=[
        "Background (not from the drawings): drill the bracket using the bracket itself as the template, and mark the next inverter from the first bracket's centre so the spacing stays exact."])],
    [{"doc": "sol_dd2336", "sec": "Product dimension", "page": 1}, {"doc": "sol_ci5060", "sec": "Customer interface drawing", "page": 1}],
    ["pvi2328", "pvi36a", "pvi"])

ART("se-clearance", "se", "SolarEdge three phase: clearances for multiple inverters",
    "Spacing for Synergy and commercial three-phase units, side by side, stacked or diagonal.",
    [sec("All three-phase models (pp. 3-5)", table=[
        ["Gap", "Minimum"],
        ["To a side wall", "10 cm (4 in)"],
        ["Between inverters side by side", "5 cm (2 in) · 20 cm (8 in) where the annual average high is ≥ 25 °C / 77 °F"],
        ["Above / below each unit", "40 cm (16 in)"],
        ["Synergy diagonal offset", "36.5 cm (14.3 in) · 51.5 cm (20.3 in) in hot climates"],
        ["Back to back", "20 cm"],
        ["Metal back sheet in direct sun", "30 cm recommended - less may derate early"]],
        note="Same clearances with or without the DC Safety Switch. Never block airflow behind the DC safety unit."),
     sec("New Synergy (SExxK-xxxxIxxxx) replacing old Synergy (p.4)", [
        "Bottom clearance can be cut from 40 cm to 20 cm if there's no heat source below."]),
     sec("Placement (p.2)", [
        "Keep units shaded - direct sun reduces output and shortens life. Use a simple shade structure if there's no shade.",
        "Metal fencing: use mesh or open beams so air can flow.",
        "Out of public reach (locked utility room or rooftop); check local placement rules.",
        "Indoor walls with no sun exposure need no special clearance beyond the table."])],
    [{"doc": "se_clear", "sec": "Clearance guidelines", "page": 3}], ["se3", "sesyn"])

ART("se-homewave", "se", "SolarEdge Home Wave (HD-Wave) single phase: datasheet numbers",
    "Ratings you need on site for the SE3000H-US to SE11400H-US (SetApp).",
    [sec("Per model @ 240 V", table=[
        ["Model", "AC VA · max AC A · max DC W · max DC A"],
        ["SE3000H", "3000 · 12.5 · 4650 · 8.5"], ["SE3800H", "3800 · 16 · 5900 · 10.5"], ["SE5000H", "5000 · 21 · 7750 · 13.5"],
        ["SE5700H", "5760 · 24 · 8900 · 16"], ["SE6000H", "6000 · 25 · 9300 · 16.5"], ["SE7600H", "7600 · 32 · 11800 · 20"],
        ["SE10000H", "10000 · 42 · 15500 · 27"], ["SE11400H", "11400 · 47.5 · 17650 · 30.5"]],
        note="208 V versions: SE3800H 3300 VA / 16 A, SE5700H & SE6000H 5000 VA / 24 A, SE11400H 10000 VA / 48.5 A."),
     sec("Common to all", [
        "AC 211-240-264 V (208 V models 183-208-229 V) · 59.3-60.5 Hz · PF 1, adjustable ±0.85.",
        "DC: 480 V max, 380 V nominal, 45 A max short-circuit input · transformerless, ungrounded · isolation detection 600 kΩ · GFDI 1 A.",
        "Efficiency 99% CEC (98.5% @ 208 V on the 11400) · night < 2.5 W.",
        "Commissioning with SetApp over the built-in Wi-Fi access point. Rapid shutdown on AC loss (NEC 2014-2023 690.12); arc-fault protection built in.",
        "Comms: RS485, Ethernet; optional Home Network, Wi-Fi, cellular. Optional revenue-grade (0.5%) and consumption metering - CTs ordered separately (SEACT0750-200NA-20 / -400NA-20)."]),
     sec("Install", [
        "Conduit 1 in max. AC 14-6 AWG (14-4 AWG on 10000/11400). DC 1-2 strings (1-3 on 10000/11400), 14-6 AWG.",
        "-40 to +60 °C, full power to at least 50 °C. NEMA 4X with the Safety Switch. Natural convection.",
        "Size with Safety Switch: 17.7 × 14.6 × 6.8 in (3-7.6 kW) · 21.06 × 14.6 × 7.3 in (10-11.4 kW; 8.2 in deep on SE11400H-USxxxBxx5)."])],
    [{"doc": "se_wave", "sec": "Datasheet", "page": 2}], ["se1"])

# ---------------------------------------------------------------- Reference sections for every article
# comms = Comms tab · install = installation essentials from manuals · info = Useful info (non-manual docs)
ART_SECTION = {
    "cps-accessories": "info", "se-monitoring-analysis": "info", "se-emi": "info", "ae-weather": "info", "rsd-sunspec": "info",
    "sch100-install": "install", "sch200-install": "install", "pvi2328-install": "install", "pvi36a-install": "install",
    "pvi5060f-install": "install", "pvi50100-install": "install",
    "sol-mb-1436": "info", "sol-ds-1436": "info", "sol-drawings": "info", "se-clearance": "info", "se-homewave": "info",
}
for _a in ARTICLES:
    _a["section"] = ART_SECTION.get(_a["id"], "comms")
