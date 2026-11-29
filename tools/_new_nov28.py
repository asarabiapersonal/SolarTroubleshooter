# ================================================================ NEW MANUALS (Nov 2026)
# Exec'd by build_pack.py after _brands_sol_rsd.py (shares its namespace: F, FLOW, ask/do/end, ART/sec, S, W,
# DOCS, MODELS, PANELS, FLOWS, ARTICLES). Sources are the PDFs / notes in the Manuals folder; page numbers are the
# printed page footers. Where a manual contradicts itself the app says so and uses the conservative value.

# ---------------------------------------------------------------------------------------------- CPS SCA25KTL-DO-R
DOCS.update({
    "sca25": {"title": "SCA25KTL-DO-R/US-480 Installation & Operation Manual", "short": "SCA25 manual",
              "rev": "Rev 2.1 (May 2020)", "brand": "cps", "pdf_offset": 8, "file": "CPS_25kW_User_Manual_Rev_2.1.pdf"},
    "ds_shade": {"title": "Shade Cover for CPS Three-phase String Inverters (SHADE-50/60-US) - Datasheet", "short": "Shade cover datasheet",
                 "rev": "11-27-2024", "brand": "cps", "pdf_offset": 0, "file": "CPS-SSC-Shade-Cover-Datasheet-11-27-2024.pdf"},
    "ds_disc": {"title": "Disconnect Cover for Three Phase String Inverters - Datasheet", "short": "Disconnect cover datasheet",
                "rev": "4-1-2026", "brand": "cps", "pdf_offset": 0, "file": "Disconnect-Cover-Datasheet-4-1-2026.pdf"},
    "ds_bypass": {"title": "Fuse Bypass Terminals for CPS 36/50/60 kW String Inverters - Datasheet", "short": "Fuse bypass datasheet",
                  "rev": "5-19-2025", "brand": "cps", "pdf_offset": 0, "file": "Fuse-Bypass-Terminals-Datasheet-5-19-2025.pdf"},
    "ds_rack": {"title": "15-Degree Tilt Racking Kits (SR-60) for 25KTL-208V and 36/50/60KTL - Datasheet", "short": "SR-60 rack datasheet",
                "rev": "9-25-2024", "brand": "cps", "pdf_offset": 0, "file": "SR-60-Racking-Kit-Datasheet-9-25-2024.pdf"},
})

MODELS += [
    {"id": "sca25", "brand": "cps", "name": "SCA25KTL-DO-R/US-480", "short": "SCA 25kW-480", "doc": "sca25", "has_faults": True,
     "specs": [
         ["Max DC input voltage", "1000 Vdc"],
         ["Operating DC range", "200-950 Vdc"],
         ["Start-up voltage / power", "330 V / 80 W"],
         ["MPPT range (full power)", "560-850 Vdc"],
         ["MPPTs / inputs", "2 MPPT · 6 inputs (3 per MPPT) · fuses on the positive side only"],
         ["Max PV power", "37.5 kW total · 22 kW per MPPT"],
         ["Max PV Isc (× 1.25)", "45 A per MPPT (datasheet p.112) - Table 3-3 on p.31 says 50 A; use 45 A"],
         ["String fuses", "15 A standard · holders and wire-box wiring take 15 or 20 A (p.32) - datasheet p.114 says up to 30 A; use 20 A max"],
         ["Rated AC output", "25 kW / 25 kVA · 480 Vac 3Φ/PE/N (neutral optional)"],
         ["AC range / frequency*", "422-528 Vac · 57-63 Hz"],
         ["Max AC current / OCPD", "30.5 A · 50 A max OCPD"],
         ["Efficiency", "98.5% max · 98.0% CEC"],
         ["User interface", "LEDs + Wi-Fi (CPS Connect app) - no LCD or keypad"],
         ["Monitoring", "Modbus RS485 / SunSpec · CPS Flex Gateway (1 per 32 inverters)"],
         ["Dimensions (W × H × D)", "Power head 400 × 405 × 200 mm (22 kg) · wire-box 400 × 260 × 200 mm (6 kg) · 665 mm tall overall"],
         ["Mounting", "15-90° from horizontal · shade cover SSC-25ST-2 required when tilted ≤ 75° outdoors"],
         ["Torques", "DC fuse holder & neg busbar 3.0 N·m (26.55 in-lb) · AC 14 N·m (120 in-lb) · PE 5.6 N·m (50 in-lb)"],
     ],
     "spec_note": "Source: SCA25KTL-DO-R manual Rev 2.1 (pp. 17, 31-32, 39, 112-114). Note the manual's own conflicts on Isc and fuse size - the lower values are shown. *Depends on grid standard.",
     "spec_src": {"doc": "sca25", "sec": "9.1 Datasheet", "page": 112}},
]

LOOK_25 = "/?tab=lookup&model=sca25"
K25 = lambda page, table="Table 6-2": S("sca25", "6.2 Fault and Troubleshooting", page, table)
K25_RESTART = "Restart: turn both AC and DC switches OFF, wait 1 minute for all energy to discharge, then turn both ON."
K25_APP = "Read the code in the CPS Connect app (Device screen → History). This model has no LCD."
K25_STRINGS = ["Turn OFF the AC switch to disconnect the inverter from the grid.",
               "Open the fuse holders to separate the PV strings. Test the strings with a string test set.",
               "Add one string at a time and start the inverter to see whether the alarm returns.",
               "If there's no alarm, turn the AC switch OFF, add the next string and start again.",
               "Continue until you find the string that triggers the alarm, then trace its wiring for leakage to earth ground."]


def k25_restart(id, code, title, page, table="Table 6-2", extra=None, alias="", type="protection", kw=""):
    F(id, ["sca25"], code, type, title, [K25_RESTART, extra or "If the inverter cannot clear the fault, replace the inverter."],
      K25(page, table), alias=alias, quick=["AC + DC OFF · wait 1 min · ON", "Won't clear → " + ("replace board / inverter" if extra else "replace inverter")],
      flow="restart", keywords=kw + " 25kw sca25")


# ---- alarms
F("sca25-commerr", ["sca25"], "CommErr", "alarm", "Internal communication failure",
  ["Observe for 5 minutes to see whether the alarm clears automatically.",
   "Switch off the 3-phase working power supply, then reboot the system.",
   "Contact after-sales service."],
  K25(97), definition="Communication inside the inverter fails.",
  causes=["Poor contact at the terminal-block connectors of the internal communication wires."],
  quick=["Wait 5 min", "Power-cycle", "Call CPS"], keywords="communication internal 25kw sca25")
F("sca25-extfan", ["sca25"], "ExtFanErr", "alarm", "External cooling fan failure",
  ["Observe for 5 minutes to see whether the alarm clears automatically.",
   "Check for foreign objects on the fan blades.",
   "Switch off the 3-phase working power supply, then reboot the system.",
   "Contact after-sales service (or replace the fan tray - see the fan guide)."],
  K25(97), definition="Cooling fan failure by visual check.",
  causes=["Fan is blocked.", "Fan service life has expired.", "Fan socket connector has poor contact."],
  quick=["Wait 5 min", "Clear the blades", "Power-cycle", "Replace fans"], flow="sca25-fan", keywords="fan cooling external 25kw sca25")
F("sca25-intfan", ["sca25"], "IntFanErr", "alarm", "Internal fan failure",
  ["Observe for 5 minutes to see whether the alarm clears automatically.",
   "Check for foreign objects on the fan blades.",
   "Switch off the 3-phase working power supply, then reboot the system.",
   "Contact after-sales service."],
  K25(97), quick=["Wait 5 min", "Clear the blades", "Power-cycle", "Call CPS"], keywords="fan internal 25kw sca25")
# ---- warnings
F("sca25-w0030", ["sca25"], "Warn0030", "warning", "Internal alarm (EEPROM)", alias="EepromErr",
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.", "Contact after-sales service."],
  src=K25(98, "Table 6-3"), quick=["Wait 5 min", "Call CPS"], keywords="eeprom memory 25kw sca25")
F("sca25-w0040", ["sca25"], "Warn0040 / Warn0100", "warning", "DC / AC SPD fault (reserved)", alias="DC SPD / AC SPD fault",
  steps=["The manual lists these alarms as reserved: alarms seen in the field can be ignored."],
  src=K25(98, "Table 6-3"), quick=["Reserved - can be ignored per manual"],
  why="On the SCA36-60 these codes mean a surge protector needs attention; this 25 kW manual says the alarm is reserved.",
  keywords="spd surge 0040 0100 25kw sca25")
F("sca25-w0050", ["sca25"], "Warn0050", "warning", "Temperature sensor error", alias="TempSensorErr",
  steps=["Observe the temperature display (app Running Data).", "Switch off the 3-phase working power supply, then reboot the system.",
         "Contact after-sales service."],
  src=K25(98, "Table 6-3"), quick=["Check temps in the app", "Power-cycle", "Call CPS"], keywords="temperature sensor 25kw sca25")
# ---- protections
k25_restart("sca25-p0090", "Protect0090", "Bus over-voltage", 98, "Table 6-3", alias="Bus over voltage", kw="dc bus overvoltage 90")
F("sca25-p0070", ["sca25"], "Protect0070", "protection", "Bus imbalance",
  ["Raise the IDCmax limit (for example 400 mA) so the inverter has more room to adjust to impedance and voltage imbalance between grid phases.",
   "If the alarm still occurs after the adjustment, replace the inverter."],
  K25(98, "Table 6-3"), quick=["Raise IDCmax (e.g. 400 mA)", "Still trips → replace inverter"], keywords="bus imbalance 70 25kw sca25")
k25_restart("sca25-p0030", "Protect0030", "Inverter over-current", 99, "Table 6-3", alias="Inverter Over Current", kw="overcurrent 30")
F("sca25-gridv", ["sca25"], "GridV.OutLim", "protection", "Grid voltage out of limits",
  ["Make sure the grid connection is good.", "Restart the inverter."],
  K25(99, "Table 6-3"), quick=["Check AC connections", "Restart"], flow="grid", keywords="grid voltage utility 25kw sca25")
F("sca25-gridf", ["sca25"], "GridF.OutLim", "protection", "Grid frequency out of limits",
  ["Check the AC wire connections and that the AC frequency is in range.",
   "Check the measured frequency (the manual says 'LCD' - on this model read it in the app). If it's within limits, restart the inverter."],
  K25(99, "Table 6-3"), quick=["Check AC wiring", "Frequency in range? → restart"], flow="grid", keywords="grid frequency hz 25kw sca25")
k25_restart("sca25-p0020", "Protect0020", "Grid relay error", 99, "Table 6-3", alias="Grid relay error", kw="relay 20")
F("sca25-tempover", ["sca25"], "TempOver", "protection", "Over-temperature protection",
  ["Confirm the ambient temperature is within the operating range.", "Check whether the air inlet is blocked.",
   "Check whether a fan is blocked.", "Check that the installation location is appropriate.",
   "Observe for 30 minutes to see whether the alarm clears automatically.", "Contact after-sales service."],
  K25(99, "Table 6-3"), quick=["Ambient within -30 to +60 °C?", "Clear inlet / vent grate", "Fans unobstructed?", "Wait 30 min"],
  why="Operating range is -30 to +60 °C with derating from +45 °C (datasheet p.113). A shade cover (SSC-25ST-2) is required when the unit is tilted ≤ 75° outdoors and cuts operating temperature in direct sun.",
  flow="sca25-fan", keywords="temperature hot overtemp heat 25kw sca25")
F("sca25-p0180", ["sca25"], "Protect0180", "protection", "DCI sampling offset",
  ["If the inverter can start up, recalibrate.", "If it always reports this alarm and can't start up, replace the inverter."],
  K25(99, "Table 6-3"), quick=["Starts? → recalibrate", "Won't start → replace"], keywords="dci offset sampling 180 25kw sca25")
F("sca25-p0170", ["sca25"], "Protect0170", "protection", "DCI high",
  ["Raise the DCImax limit (for example 400 mA) so the inverter has more room in transient conditions caused by grid-phase imbalance.",
   "If the inverter still can't clear the fault after raising the limit, replace the inverter."],
  K25(99, "Table 6-3"), quick=["Raise DCImax (e.g. 400 mA)", "Still trips → replace"], keywords="dc injection dci 170 25kw sca25")
F("sca25-iso", ["sca25"], "IsolationErr", "protection", "Insulation resistance low",
  K25_STRINGS + ["The ISOResist parameter in the hidden menu can be adjusted slightly."],
  K25(100, "Table 6-3"), quick=["AC OFF · open fuse holders", "Add one string at a time", "Trace the faulted string to ground"],
  flow="sca25-iso", keywords="isolation insulation riso ground fault leakage 25kw sca25", related=["sca25-gfci", "sca25-f0090"])
F("sca25-gfci", ["sca25"], "GFCIErr", "protection", "Leakage current high",
  K25_STRINGS, K25(100, "Table 6-3"), quick=["AC OFF · open fuse holders", "Add one string at a time", "Trace the faulted string to ground"],
  flow="sca25-iso", keywords="gfci leakage residual ground current 25kw sca25", related=["sca25-iso"])
k25_restart("sca25-p0150", "Protect0150", "Mini MCU fault", 101, "Table 6-3", alias="Mini MCU Fault", kw="mcu 150")
k25_restart("sca25-p0110", "Protect0110", "Bus over-voltage (firmware)", 101, "Table 6-3", kw="bus overvoltage firmware 110")
k25_restart("sca25-p0100", "Protect0100", "Leakage-current sensor fault", 101, "Table 6-3",
            extra="If the inverter cannot clear the fault, replace the filter (Filt) board or the inverter.", kw="leakage sensor 100")
F("sca25-pvrev", ["sca25"], "PV Reverse", "protection", "PV input reverse connection",
  ["Turn the DC switch OFF.", "Open the fuse holders to isolate the PV strings.",
   "Use a meter to find the string connected with reverse polarity.", "Correct the string connection."],
  K25(101, "Table 6-3"), quick=["DC OFF", "Open fuse holders", "Find the reversed string", "Fix polarity"], keywords="reverse polarity backwards 25kw sca25")
F("sca25-pvover", ["sca25"], "PVVoltOver", "protection", "PV over-voltage",
  ["Measure the voltage at the DC terminals in the wire-box and compare it with the app reading. Open-circuit PV voltage must be below 1000 V.",
   "If the reading isn't within 2% of the meter, replace the inverter.",
   "If it is within 2%, reduce the number of modules in the string."],
  K25(101, "Table 6-3"), quick=["Meter vs app reading", "Off by > 2% → replace", "Within 2% → shorten strings (Voc < 1000 V)"],
  keywords="pv overvoltage voc 1000 25kw sca25")
k25_restart("sca25-p0230", "Protect0230", "Open-loop self-test fault", 102, "Table 6-3", kw="self test 230")
F("sca25-arc", ["sca25"], "ARC Protect / Arcboard Err", "protection", "Arc-fault protection / arc board error",
  ["Check that the logic connector to the arc board is secure.", "Run the Arc Fault Test from the Settings menu.",
   "If the alarm returns, replace the arc board or the wire-box."],
  K25(102, "Table 6-3"), quick=["Reseat arc board connector", "Run Arc Fault Test", "Repeats → replace arc board / wire-box"],
  why="This model's GFCI/AFCI LED is solid on for AFCI protection (Table 6-1, p.93). Inspect string connectors for heat damage before re-energizing.",
  keywords="arc afci afd 25kw sca25")
# ---- faults
k25_restart("sca25-f0130", "Fault0130", "Bus over total voltage", 102, "Table 6-4", type="fault", kw="bus overvoltage 130")
F("sca25-f0110", ["sca25"], "Fault0110", "fault", "Bus imbalance",
  ["Raise the IDCmax limit (for example 400 mA) for more room to adjust to grid-phase imbalance.", "If the alarm still occurs, replace the inverter."],
  K25(102, "Table 6-4"), quick=["Raise IDCmax (e.g. 400 mA)", "Still trips → replace"], keywords="bus imbalance 110 25kw sca25")
k25_restart("sca25-f0100", "Fault0100", "Grid relay fault", 103, "Table 6-4", type="fault", kw="relay 100")
F("sca25-f0090", ["sca25"], "Fault0090", "fault", "Static leakage current high",
  K25_STRINGS, K25(103, "Table 6-4"), quick=["AC OFF · open fuse holders", "Add one string at a time", "Trace the faulted string"],
  flow="sca25-iso", keywords="static leakage ground 90 25kw sca25", related=["sca25-iso"])
k25_restart("sca25-f0060", "Fault0060", "CPLD fault", 103, "Table 6-4", type="fault",
            extra="If the inverter cannot clear the fault, replace the control board or the inverter.", kw="cpld control board 60")
k25_restart("sca25-f0020", "Fault0020", "Bus over-voltage (hardware)", 103, "Table 6-4", type="fault", kw="bus overvoltage hardware 20")
k25_restart("sca25-f0150", "Fault0150", "Open-loop self-check failure", 104, "Table 6-4", type="fault", kw="self check 150")
# ---- LED symptoms
F("sca25-led-fault", ["sca25"], "FAULT LED lit or flashing", "led", "FAULT LED on, fast flash or slow flash",
  ["Solid = permanent fault · fast flash (0.5 s on / 0.5 s off) = fault · slow flash (0.5 s on / 2 s off) = warning.",
   K25_APP, "Look the code up here and follow its steps."],
  S("sca25", "6.1 LED Fault and Troubleshooting", 93, "Table 6-1"),
  quick=["Read the code in CPS Connect", "Look it up"], keywords="fault led red flashing 25kw sca25")
F("sca25-led-rsd", ["sca25"], "RSD LED red or off", "led", "RSD LED is red or off",
  ["Green = power supply working and grid checked.", "Red = power supply working but the grid isn't checked yet - check the AC supply and grid voltage.",
   "Off = rapid shutdown executed (end of discharge) or no working power - check the AC feed / RSD initiator, then the PV supply."],
  S("sca25", "6.1 LED Fault and Troubleshooting", 94, "Table 6-1"),
  quick=["Red → check AC / grid", "Off → rapid shutdown active or no power"], keywords="rsd rapid shutdown led red off 25kw sca25")

# LED panel (Table 6-1). The manual gives colours only for RSD; the others are illustrative.
PANELS.append(
    {"id": "sca25", "brand": "cps", "models": ["sca25"], "title": "CPS SCA25KTL-DO-R - LED panel", "face": "CPS SCA 25 kW-480",
     "leds": [
         {"id": "power", "label": "POWER", "color": "green", "states": {"on": "Working power on", "off": "No working power"}},
         {"id": "fault", "label": "FAULT", "color": "red",
          "states": {"off": "No fault, or no power", "slow": "Warning (0.5 s on / 2 s off)",
                     "fast": "Fault (0.5 s on / 0.5 s off)", "on": "Permanent fault"}},
         {"id": "gfci", "label": "GFCI/AFCI", "color": "yellow",
          "states": {"off": "No GFCI / AFCI fault", "slow": "GFCI fault (0.5 s on / 2 s off)", "on": "AFCI protection"}},
         {"id": "rsd", "label": "RSD", "color": "green", "colors": {"green": "green", "red": "red"},
          "states": {"green": "Power supply working, grid checked", "red": "Power supply working, grid not checked",
                     "off": "Fast shutdown executed / end of discharge / no power"}}],
     "default": {"power": "on", "fault": "off", "gfci": "off", "rsd": "green"},
     "rules": [
         {"when": {"power": ["off"]}, "kind": "caution", "head": "No working power",
          "detail": "PV below the 330 V / 80 W start-up threshold or not reaching the inverter. Check the DC switch, fuses and string voltage / polarity.",
          "link": "/flow/no-power"},
         {"when": {"gfci": ["on"]}, "kind": "danger", "head": "AFCI - arc-fault protection",
          "detail": "Check the arc-board connector, run the Arc Fault Test, inspect string connectors.", "link": "/fault/sca25-arc"},
         {"when": {"gfci": ["slow"]}, "kind": "danger", "head": "GFCI fault - leakage current",
          "detail": "Find the string leaking to ground before you restart.", "link": "/flow/sca25-iso"},
         {"when": {"fault": ["on"]}, "kind": "danger", "head": "Permanent fault",
          "detail": "Read the code in the CPS Connect app (History) and look it up.", "link": LOOK_25},
         {"when": {"fault": ["fast"]}, "kind": "danger", "head": "Fault",
          "detail": "Read the code in the CPS Connect app and look it up.", "link": LOOK_25},
         {"when": {"rsd": ["red"]}, "kind": "caution", "head": "Grid not checked yet",
          "detail": "Power supply works but the grid check hasn't passed. Check AC voltage, the AC switch and the feed breaker."},
         {"when": {"rsd": ["off"]}, "kind": "caution", "head": "Rapid shutdown executed",
          "detail": "Fast shutdown / end of discharge. Restore AC (the RSD transmitter in the wire-box needs AC) or reset the initiator."},
         {"when": {"fault": ["slow"]}, "kind": "caution", "head": "Warning active",
          "detail": "The inverter may still run. Read the warning in the app (fans, temperature sensor, EEPROM).", "link": LOOK_25},
         {"when": {}, "kind": "ok", "head": "Normal", "detail": "Power on, grid checked, no faults."}],
     "notes": ["Table 6-1 gives colours only for the RSD light; the other colours here are illustrative.",
               "Commissioning (p.50) also mentions a RUN light that Table 6-1 doesn't list - go by the app status."],
     "src": S("sca25", "6.1 LED Fault and Troubleshooting", 93, "Table 6-1")})

FLOW("sca25-off", "CPS 25 kW: safe shutdown under a fault", ["sca25"],
     "Record the code → OFF via app → AC → MPPT current < 24 A → DC. Fuse holders only at ~0 A.",
     S("sca25", "6.2 Fault and Troubleshooting", 95), "a1", {
         "a1": ask("Is it safe to approach the inverter?", [("Yes - no smoke, fire or burning smell", "a2"), ("No", "u1")], page=95),
         "u1": end("Don't access the inverter.", "danger", page=96,
                   detail="Notify someone and start the emergency plan; get an extinguisher if there's smoke or fire. If fire has escaped the enclosure call 911. "
                          "Turn the AC feed breaker OFF as soon as it's safe. If conditions worsen: use the extinguisher, or cut string conductors one at a time with insulated cutters and PPE. "
                          "Monitor until low irradiance (~30 min before sunset), then turn the inverter AC and DC switches OFF."),
         "a2": do("Read and record the fault code(s) in the CPS Connect app.", "a3", page=95),
         "a3": do("Turn the inverter OFF in the app (or by remote access).", "a4", page=95),
         "a4": do("Turn OFF the AC feed breaker, then the inverter AC switch.", "a5", page=95),
         "a5": ask("Can you read the DC MPPT currents in the app?", [("Yes", "a6"), ("No", "b1")], page=95),
         "a6": ask("Is each MPPT current below 24 A (or irradiance obviously low)?",
                   [("Yes - below 24 A", "a7"), ("No", "wait")], expect="< 24 A per MPPT", page=95),
         "a7": do("Turn OFF the DC switch.", "a8", page=95),
         "a8": ask("Did turning OFF the DC switch cause smoke?", [("No", "done"), ("Yes", "smoke")], page=96),
         "b1": do("With PPE, open the wire-box and measure the DC current on each string. Open the fuse holder of every string reading about zero.", "b2",
                  warn="Don't open a fuse holder carrying more than 0.25 A.", page=95,
                  detail="Only if there's no fire, smoke, or AC/DC voltage to ground on the enclosure."),
         "b2": ask("With all possible fuses open, is the total MPPT current below 24 A?", [("Yes", "a7"), ("No", "wait")], page=96),
         "wait": end("Wait for low irradiance (~30 min before sunset), then turn the DC switch OFF and troubleshoot.", "wait", page=96),
         "smoke": end("If safe, turn the DC switch back ON and wait for low irradiance (~30 min before sunset) before continuing.", "danger", page=96),
         "done": end("Isolated. Troubleshoot using the code you recorded.", "ok", page=96, link="restart"),
     }, icon="shield", category="safety")

FLOW("sca25-iso", "CPS 25 kW: insulation / leakage fault", ["sca25"],
     "IsolationErr, GFCIErr or Fault0090 - find the string that leaks to ground.",
     S("sca25", "6.2 Fault and Troubleshooting", 100), "g1", {
         "g1": do("Turn OFF the AC switch to disconnect the inverter from the grid.", "g2", page=100),
         "g2": do("Open the fuse holders so the strings are separated. Test each string with a string test set.", "g3", page=100,
                  warn="Don't open fuse holders under load - check string current first (safe-shutdown guide)."),
         "g3": do("Add ONE string, start the inverter and watch for the alarm.", "g4", page=100),
         "g4": ask("Did the alarm come back?", [("No - add the next string", "g5"), ("Yes - this string", "g6")], page=100),
         "g5": do("Turn the AC switch OFF, close the next string's fuse holder and start up again.", "g4", page=100, label="Next string added"),
         "g6": end("Trace the faulted string's wiring for leakage to earth ground (connectors, pinched or wet cable, module junction boxes).", "fix", page=100,
                   detail="For IsolationErr only, the manual allows the ISOResist parameter in the hidden menu to be adjusted slightly - fix the leak first."),
     }, icon="ground")

FLOW("sca25-fan", "CPS 25 kW: cooling fans & over-temperature", ["sca25"],
     "Clean the vent grate, then replace the external fan tray if needed.",
     S("sca25", "7.1.3 Replace the Cooling Fans", 106), "f1", {
         "f1": do("Check the air vent grate and clean it with a soft brush or vacuum if it's blocked.", "f2", page=106),
         "f2": ask("Is the internal temperature still high, or are the fans noisy / not spinning?", [("Yes", "f3"), ("No - fixed", "ok")], page=106),
         "f3": do("Shut down first (app OFF, AC OFF, DC OFF), then remove the 2 screws on the fan tray (No. 2 Phillips).", "f4", page=106),
         "f4": do("Disconnect the waterproof connector, remove the 4 screws per fan and fit the new fans. Fasten the cable with ties.", "f5",
                  expect="Fan screws 0.8-1 N·m (7.1-8.9 in-lb)", page=106),
         "f5": do("Refit the fan tray with the original screws.", "f6", expect="Tray screws 1.2 N·m (10.6 in-lb)", page=106),
         "f6": end("Restart and confirm the fan alarm has cleared.", "ok", page=106),
         "ok": end("Monitor - clean the grate on a schedule that suits the site.", "ok", page=106),
     }, icon="fan")

FLOW("sca25-commission", "CPS 25 kW: commissioning (wireless app)", ["sca25"],
     "Checklist, power-up and setup in the CPS Connect app.",
     S("sca25", "4 Commissioning (via wireless APP)", 46), "c1", {
         "c1": do("Mechanical: bracket secure and screws torqued; all knockouts sealed and conduit water-tight.", "c2", page=46),
         "c2": do("Conductors: every conductor on the right terminal and labelled, no sharp cable-tie edges, DC polarity checked with the DC switch OFF.", "c3", page=46),
         "c3": do("Electrical: AC breaker sized correctly, AC voltage within range, every string's open-circuit voltage below 1000 V.", "c4",
                  expect="Voc < 1000 V · AC 422-528 V", page=47),
         "c4": do("Turn ON the AC breaker, then the DC breaker (skip if none), then the inverter DC switch.", "c5", page=47,
                  detail="When the PV supply is sufficient the LEDs light and the inverter starts."),
         "c5": do("Check the Wi-Fi module is plugged in. On a phone, join the inverter's network CPLK-XXXXXXX (the X's are on the module's 'WiFi SSID' label) and open CPS Connect.", "c6", page=47),
         "c6": do("Log in (the manual's default password is 'Password') and set GridStandard, PV Link Type (Independent only), Neutral, RS485 address & baud, and the clock.", "c7", page=48,
                  warn="Confirm the grid standard with the utility before selecting it - a wrong one can void the interconnection agreement.",
                  detail="Change the default password on the same screen."),
         "c7": ask("Does the Device screen show normal operation?", [("Yes", "ok"), ("No - FAULT light on", "flt")], page=50),
         "ok": end("Commissioned. Record the settings and the RS485 address.", "ok", page=50),
         "flt": end("Open History in the app, read the fault and look it up.", "fix", page=51),
     }, icon="restart", category="commission")

# ---- CPS accessories (reference article)
ART("cps-accessories", "cps", "CPS accessories: shade cover, disconnect cover, fuse bypass, tilt rack, Y-Comb",
    "What each accessory does, which inverters it fits, and the numbers you need on site.",
    [sec("Shade covers", [
        "SHADE-50/60-US fits the 25 kW-208 V, 36 kW and 50/60 kW inverters; mounts with four fasteners and hand tools. Overall 24 in (609 mm) wide × 25 1/2 in (648 mm) tall; side profile 10 7/8 in (276 mm) at the top, 13 5/16 in (338.4 mm) at the base.",
        "Optional for vertical installs; required for angled installs in direct sun (for example a 15° tilt rack).",
        "The LCD / LEDs and the wire-box stay accessible with the cover on. PVEL testing showed up to 15% lower operating temperature in direct sun.",
        "The SCA25KTL-DO-R/US-480 uses SSC-25ST-2, required when tilted ≤ 75° from horizontal outdoors (SCA25 manual p.18, p.111)."]),
     sec("Disconnect cover kit", [
        "Two keyed covers per kit - one over the DC switch, one over the AC switch - with stainless screws and keys.",
        "Fits CPS 25 kW-480 V, 25 kW-208 V and 36/50/60 kW inverters. One key fits all.",
        "Meant for public sites (banks, schools) to stop passers-by switching the inverter off. Check code compliance with the AHJ."]),
     sec("Fuse bypass terminals (36/50/60 kW)", [
        "Lets a combined DC circuit land on each MPPT, bypassing the input fuses: six terminals per set, two per MPPT.",
        "Kit: 6 bypass terminals, 6 M6 bolts, 6 M6 washers, 12 M4 screws."],
        table=[["Connection", "Wire range / type", "Minimum torque"],
               ["M6 machine screw (conductor)", "#6-#2 AWG, Al or Cu", "6.0 N·m (53.1 in-lb)"],
               ["M4 machine screw (terminal)", "-", "2.7 N·m (24.0 in-lb)"]]),
     sec("SR-60 15° tilt racking kit", [
        "For rooftop mounting of the 25 kW-208 V and 36/50/60 kW inverters at 15° from horizontal (1000 V applications).",
        "Kit: left rack, right rack, 2 support (ballast) frames, M6×18 ground screw, 6 M8×16 screws, 4 M8 flange nuts. Ballast blocks and the inverter bracket aren't included.",
        "A shade cover is required on a tilted inverter in direct sun."]),
     sec("Y-Comb terminal block (SCA25KTL-DO-R)", [
        "Bridges two adjacent fuse holders so a Y-branched pair (30-40 A) shares two fuses - required for thermal reasons when Y-branch connectors are used in the field.",
        "Factory fuses are 15 A; holders and wire-box wiring accept 15 or 20 A (SCA25 manual p.32, p.112)."]),
     ],
    [{"doc": "ds_shade", "sec": "Technical data", "table": "", "page": 2}, {"doc": "ds_disc", "sec": "Key features", "table": "", "page": 1},
     {"doc": "ds_bypass", "sec": "Technical data", "table": "", "page": 1}, {"doc": "ds_rack", "sec": "Parts list", "table": "", "page": 1},
     {"doc": "sca25", "sec": "8 Accessories", "table": "", "page": 111}],
    models=["sca", "sca25"])


# ---------------------------------------------------------------------------------------------- SolarEdge (new notes)
DOCS.update({
    "se_gen": {"title": "SolarEdge Inverter - Alternative Power Source (generator) - Application Note", "short": "SE generator note",
               "rev": "v1.5 (May 2022)", "brand": "se", "pdf_offset": 0, "file": "se-inverter-support-of-voltage-sources.pdf"},
    "se_sd": {"title": "Software Upgrade using SD / microSD Card - Application Note", "short": "SE microSD upgrade note",
              "rev": "v1.1 (Aug 2018)", "brand": "se", "pdf_offset": 0, "file": "upgrading_an_inverter_using_micro_sd_card.pdf",
              "url": KC + "upgrading_an_inverter_using_micro_sd_card.pdf"},
    "se_emi": {"title": "SolarEdge Systems EMI Performance and Compliance - Technical Note", "short": "SE EMI note",
               "rev": "v3 (Aug 2025)", "brand": "se", "pdf_offset": 0, "file": "se-emi-performance-application-note.pdf"},
    "se_mm": {"title": "Monitoring Platform Mismatch Analysis Report - Application Note", "short": "SE mismatch note",
              "rev": "v2.0 (Oct 2024)", "brand": "se", "pdf_offset": 0, "file": "monitoring_platform_mismatch_analysis_report.pdf"},
    "se_alerts": {"title": "Alerts in the Monitoring Platform - Application Note", "short": "SE alerts note",
                  "rev": "v1.4 (Aug 2023)", "brand": "se", "pdf_offset": 0, "file": "se-alerts-in-monitoring-application-note.pdf"},
    "se_spd": {"title": "AC Surge Protection Device Installation / Replacement - Three Phase Inverters with Synergy Technology (P/N SExxK-xxxxIxxxx)",
               "short": "SE Synergy AC SPD guide", "rev": "v1.1 (Oct 2021)", "brand": "se", "pdf_offset": 0,
               "file": "se-synergy-manager-ac-spd-installation-guide.pdf"},
    "se_syn_intl": {"title": "Three Phase Inverter with Synergy Technology - Installation Guide (international edition, SExxK-xxxxIxxxx)",
                    "short": "SE Synergy guide (intl)", "rev": "v1.9 (Jun 2026)", "brand": "se", "pdf_offset": 0,
                    "file": "se-commercial-3ph-inverter-w-synergy-tech-installation-guide-pn-SExxK-xxxxIxxxx.pdf"},
})

F("se-112", SE_3P, "ERROR 112", "fault", "Wrong AC connection (phase order)", alias="Wrong AC Connection",
  definition="Shown on the LCD when Power Control is enabled and the grid lines aren't in L1-L2-L3 order (120° between L1-L2 and L2-L3). The inverter won't produce power.",
  steps=["Shut down the inverter (P/1/0 to 0, AC breaker OFF) and verify the phase order at the AC terminals with a phase-rotation meter.",
         "Correct the order to L1-L2-L3 (not, for example, L1-L3-L2), restore AC and turn ON."],
  src=S("se_gen", "System Requirements", 4), quick=["Check phase rotation", "Wire L1-L2-L3", "Restart"],
  cautions=[SE_OFF], keywords="phase rotation order 112 wrong ac connection power control generator",
  why="Swapping any two phases reverses rotation. With Power Control on, the inverter needs the standard sequence to calculate reactive power correctly.")

FLOW("se-generator", "SolarEdge: run with a generator (Alternative Power Source)", SE_ALL,
     "Widen trip limits automatically while a generator carries the site, then test the switch-over.",
     S("se_gen", "Configuration Options", 6), "g1", {
         "g1": ask("Is the inverter firmware new enough?",
                   [("Yes", "g2"), ("No / not sure", "fw")], page=3,
                   expect="CPU 4.8.xxx+ (SetApp, 1Φ HD-Wave and 3Φ) · LCD units: 3.2467+ (3Φ) / 3.25+ (HD-Wave)",
                   detail="Read the CPU version on the LCD ID screen or in SetApp Status."),
         "fw": end("Upgrade the firmware first (SetApp, or a microSD card on LCD units).", "fix", page=3, link="se-sd-upgrade"),
         "g2": do("Confirm the site rules: the generator(s) can carry the whole load alone, never run in parallel with the grid, and the PV system is no more than 35% of generator power.", "g3",
                  warn="PV above 35% of generator rating can damage the generator.", page=4),
         "g3": ask("How many generators?", [("One, signalled by dry / wet contacts", "g4"), ("Several, or a Power Plant Controller (PPC)", "ppc")], page=4),
         "ppc": end("Multiple generators need a PPC. It talks to the master inverter over Modbus TCP or RTU and switches it in and out of Alternative Power Source mode.", "fix", page=5,
                    detail="Configure Alternative Power Source mode on the master inverter; it sets every slave on its RS485 bus."),
         "g4": do("Make the inverter wired to the generator signal the RS485 master. Run twisted-pair CAT5 to the PRI connector on its communication board.", "g5", page=12,
                  expect="Dry contact: L1 + V · wet contact: L1 + G", detail="Check that the L1 and V terminals of the PRI connector are free first."),
         "g5": do("Enable the mode on the master. SetApp: Commissioning → Power Control → Alternative Power Source → Alternative Power Source Control → Enable. "
                  "LCD: Power Control → Grid Control → Diesel Gen <Dis> → Enable.", "g6", page=6,
                  warn="In this mode every external Power Control option on the inverter is disabled."),
         "g6": do("Let the master read the contacts. SetApp: Commissioning → Communication → GPIO → Power Reduction Interface (RRCR) Mode → Alternative Power Source. "
                  "LCD: Communication → GPIO conf → Gen.", "g7", page=7),
         "g7": do("Optional: set P(f) (two points) and P(V) (six points) power reduction under Alternative Power Source / Diesel Gen.", "g8", page=7,
                  detail="The inverter derates along the curve until the frequency or voltage reaches the trip value."),
         "g8": do("Self-test: jumper L1 to V on the communication board.", "g9", page=11, expect="Country shows 'Gen' (SetApp Status / LCD ID screen)"),
         "g9": ask("Remove the jumper. Does Country return to the default setting?", [("Yes", "ok"), ("No", "chk")], page=11),
         "chk": end("Recheck the mode, GPIO setting and PRI wiring on the master; confirm the slaves are detected on RS485.", "fix", page=6),
         "ok": end("Ready. The master switches itself and all slaves to the wider trip range when the generator signals ON, and back when it signals OFF.", "ok", page=5),
     }, icon="restart", category="commission")

FLOW("se-sd-upgrade", "SolarEdge: firmware upgrade by microSD (LCD inverters)", SE_ALL,
     "For LCD-generation inverters. SetApp inverters upgrade through SetApp.",
     S("se_sd", "Firmware Upgrade", 2), "u1", {
         "u1": do("Short-press the LCD light button until the ID screen shows, and note the CPU version.", "u2", page=2,
                  detail="Get the file from solaredge.com/service/firmware. One update per card - several updates need several cards."),
         "u2": do("Use a microSD card no bigger than 8 GB, FAT32, class 2/4/10, and copy the update file to it (in an SD adapter if the slot is full-size SD).", "u3", page=1),
         "u3": do("Turn OFF the inverter ON/OFF switch, the Safety Switch and the AC breaker. Wait 5 minutes for the capacitors to discharge.", "u4", page=2),
         "u4": do("Remove the cover's six Allen screws, pull it straight out, then lower it. Insert the card in the communication board slot.", "u5", page=2,
                  warn="Shock hazard: don't touch uninsulated wires with the cover off."),
         "u5": do("Turn AC ON. Hold Enter for 5 s, enter password 12312312 with the three rightmost buttons, then Maintenance → SW Upgrade-SD Card → Continue → Yes.", "u6", page=3),
         "u6": do("Wait for 'Done', check the new version, remove the card.", "u7", page=3),
         "u7": do("Refit the cover: corner screws first, then the two centre screws.", "u8", expect="9.0 N·m (6.6 lb·ft)", page=3),
         "u8": end("Turn the Safety Switch (and any external DC switch) ON and check the status screen shows production.", "ok", page=3),
     }, icon="restart")

FLOW("se-spd", "SolarEdge Synergy: replace the AC surge protector board", ["sesyn"],
     "Swap the AC SPD board in the Synergy Manager and re-enable it in SetApp.",
     S("se_spd", "Replacing the AC SPD", 2), "s1", {
         "s1": do("Turn the Synergy Manager ON/OFF/P switch to 0 and wait 5 minutes. Turn its DC disconnect OFF (if fitted) and the AC breakers OFF.", "s2", page=1,
                  warn="This guide is the international edition (P/N SExxK-xxxxIxxxx). Check the North American Synergy guide or SolarEdge support before using it on a US unit."),
         "s2": do("Remove the six Allen screws and the cover, then the upper terminal block cover. Unplug the SPD board's communication cable.", "s3", page=2),
         "s3": do("Remove the 4 screws holding the board to the AC busbars and the ground-lug screw; take the board out.", "s4", page=2),
         "s4": do("Move the 4 brackets to the new board, connect the ground lug, fit the board on the AC conductors with its 4 screws.", "s5", expect="All board screws 2.6 N·m (1.91 lb·ft)", page=3),
         "s5": do("Reconnect the communication cable, refit the terminal block cover, close the cover.", "s6", expect="Cover screws 3.5 N·m (2.6 lb·ft)", page=3),
         "s6": end("Restore DC and AC. In SetApp: Commissioning → Maintenance → Surge Protection Device (SPD) → AC SPD → Enable.", "ok", page=3),
     }, icon="shield")

ART("se-monitoring-analysis", "se", "SolarEdge monitoring: alerts and module mismatch",
    "Use the platform to find bad modules before the truck roll.",
    [sec("Module mismatch report", [
        "Needs a physical layout in the platform and at least 30 days of data. Reports → Modules Mismatch Analysis → pick a start date → Generate.",
        "Each module is compared with the average of modules that share its tilt and azimuth: power uses the module's max power, energy its average energy (last 30 days).",
        "Power mismatch = module quality. Within ±6% is normal (±3% manufacturing + ±3% measurement; aging adds 0.2-0.5% a year).",
        "Beyond ±6%, or a sudden jump → suspect PID, a failed diode or fast degradation.",
        "Energy mismatch = site quality. On an unshaded site it tracks power mismatch; a gap points to shading or soiling."],
        table=[["Energy", "Power", "What it means"],
               ["6%", "5%", "No significant mismatch"],
               ["7%", "8%", "Possible underperformers - compare with older reports and the system's age"],
               ["-29%", "-26%", "Faulty module. Voltage down 1/6 → a bypass diode has failed and one sub-string is out"],
               ["-12%", "+4%", "Module is fine, it's partly shaded"]]),
     sec("Alerts", [
        "Alert profiles (My Account → Alerts) hold the enabled rules and who gets emailed; assign a profile to many sites at once. Only account managers / admins can edit them.",
        "Categories: Equipment, Grid, Storage, Communication, Environmental, Energy Management.",
        "Impact 1 (least) to 9 (most) - higher means more energy at stake. Colour runs yellow → dark brown.",
        "Per alert: More Information (troubleshooting steps), View in Layout, View in Charts, Mute until a date, Close, or support chat. A fixed issue closes its alert automatically."]),
     sec("Before you go to site", bg=True, bullets=[
        "Background (not from the notes): an isolation alert plus a module-level mismatch on the same string is a strong hint that the leak sits at that module - start the isolation guide there."])],
    [S("se_mm", "Analyze the data", 3), S("se_alerts", "Alert profiles / Viewing alerts", 2)], models=SE_ALL)

ART("se-emi", "se", "SolarEdge: radio / TV interference (EMI)",
    "Installation practices that cut radiated noise from optimizer strings.",
    [sec("What causes it", [
        "Inverters and optimizers meet the emission standards, but every site differs: rails, roof metal, ground rods, cabling and module frames can radiate noise.",
        "Poor array grounding turns module metal into an antenna, worst at low frequencies.",
        "String wiring forms a loop antenna. The bigger the loop, the better it radiates at MHz frequencies."]),
     sec("Fixes", [
        "Ground the array properly.",
        "Route the homerun beside the string wiring, keeping + and - together (twisted if possible) - this removes the loop almost entirely, for single or multi-string layouts.",
        "Don't coil spare optimizer leads into loops on the racking. If you can't fully extend them, use as few loops as possible.",
        "FCC steps for the person affected: reorient or move the antenna, increase separation, put the receiver on a different circuit."])],
    [S("se_emi", "Installation Considerations", 3)], models=SE_ALL)


# ---------------------------------------------------------------------------------------------- AlsoEnergy / Stem
DOCS.update({
    "ae_ws": {"title": "Weather Stations Quick Guide (AlsoEnergy / Stem field notes)", "short": "Weather station guide",
              "rev": "field notes", "brand": "ae", "pdf_offset": 0, "file": "AlsoEnergy/WEATHERSTATIONS QUICK GUIDE.txt"},
    "ae_net": {"title": "Testing a Network Connection (data logger) - Stem", "short": "Logger network test",
               "rev": "Rev 3", "brand": "ae", "pdf_offset": 0, "file": "AlsoEnergy/Running a network test on a logger Rev3.pdf"},
    "ae_req": {"title": "Stem Networking Requirements", "short": "Stem networking requirements",
               "rev": "Rev 2 (Jul 2026)", "brand": "ae", "pdf_offset": 0, "file": "StemNetworkingRequirementsRev2.pdf"},
    "apogee": {"title": "Apogee SP-110 pyranometer - wiring (Operation and Measurement)", "short": "Apogee SP-110 wiring",
               "rev": "post-March 2018", "brand": "ae", "pdf_offset": 0, "file": "Apogee Wiring guide.png"},
})

MODELS.append(
    {"id": "aews", "brand": "ae", "name": "AlsoEnergy / Stem weather station & data logger", "short": "AE weather / logger",
     "doc": "ae_ws", "has_faults": True,
     "specs": [
         ["Signal path", "Sensors → blue digitizer (analog → digital) → data logger"],
         ["Digitizer power", "+24VDC and GND terminals"],
         ["Digitizer data", "RS485: B+ = data +, A- = data -"],
         ["Digitizer address", "DIP switches, bottom right (switch 1 + switch 16 up = Modbus 17) - must match PowerTrack → Admin → Hardware"],
         ["POA pyranometer", "P7 / P8 · sensitivity dev:K1 · brand dev:P1"],
         ["GHI pyranometer / wind", "P10 / P11 · sensitivity dev:K2 · brand dev:P2 (W = wind)"],
         ["Ambient temperature", "P2 / P6 · dev:TR1 (BAPI = S)"],
         ["Module temperature", "P1 / P4 · dev:TR2 (BAPI = W)"],
         ["Max lead length", "Apogee 20 m (65 ft) · Kipp & Zonen, LiCor, Hukseflux 10 m (32 ft) · digital leads up to 300 ft · don't extend analog leads"],
         ["Logger network", "Outbound 80 / 443 to the Stem / AlsoEnergy endpoints · DNS required (DHCP or static)"],
     ],
     "spec_note": "Sources: Weather Stations Quick Guide (field notes), Stem Networking Requirements Rev 2, Apogee SP-110 wiring sheet.",
     "spec_src": {"doc": "ae_ws", "sec": "Pt.4 - the Blue Digitizer", "page": None}})

AEW = lambda sec: W("ae_ws", sec)
F("ae-irr-x10", ["aews"], "Irradiance ~10× off", "led", "POA or GHI reads about ten times too high or low",
  ["Remove the digitizer's front cover and check the internal gain DIP switches - left pair = POA (P7/P8), right pair = GHI (P10/P11).",
   "Kipp & Zonen, Hukseflux, LiCor: Down / Down. Apogee: Down / Up. Wind sensor on the right pair: Up / Up.",
   "Then confirm dev:P1 / dev:P2 match the sensor brand and dev:K1 / dev:K2 match the calibration certificate (Apogee = 1)."],
  AEW("Pt.4 - Internal Dipswitch Settings"), quick=["Gain DIPs: K&Z/Hukseflux/LiCor Down/Down · Apogee Down/Up", "dev:P1/P2 brand", "dev:K1/K2 = cal cert"],
  flow="ae-weather", keywords="pyranometer irradiance poa ghi gain dip factor 10 alsoenergy stem digitizer")
F("ae-irr-wrong", ["aews"], "Irradiance wrong / swapped", "led", "POA and GHI swapped, or values not believable",
  ["dev:P1 (P7/P8) and dev:P2 (P10/P11) must match the brand in the field: A = Apogee, K = Kipp & Zonen, L = Lufft, W = wind sensor (P2 only).",
   "dev:K1 / dev:K2 must equal the sensitivity on the calibration certificate (site files); Apogee = 1.",
   "POA / GHI (or POA / BPOA) reading in reverse → dev:SWAP. It's also used when a GHI sensor moves to P7/P8 to free P10/P11 for a wind sensor.",
   "GHI + BPOA site: driver 'AE Integrated WS Standard (FW 114+) BPOA/GHI/Temps/Wind'. POA + BPOA: 'AE Integrated WS Albedo - POA & BPOA'."],
  AEW("Pt.2 - Dev Settings Guide"), quick=["dev:P1/P2 = brand (A/K/L/W)", "dev:K1/K2 = cal cert", "Reversed → dev:SWAP", "Check the driver"],
  flow="ae-weather", keywords="pyranometer poa ghi bpoa albedo swap dev settings k1 k2 p1 p2 driver alsoenergy stem")
F("ae-temp", ["aews"], "Temperature wrong", "led", "Ambient or module temperature not believable",
  ["dev:TR1 sets the sensor type on P2/P6 (ambient): S standard, H high, A AlsoEnergy, W wide. BAPI ambient = S.",
   "dev:TR2 sets the type on P1/P4 (module): S, H, P precise, W wide, HH high special. BAPI module = W; small disk = W; small rod = S.",
   "Two module sensors on one digitizer: dev:T1 = 0 reads P2/P6 as module temperature (1 = ambient, the default).",
   "Check the landing: BAPI ambient red P2 / black P6; BAPI module red P1 / black P4."],
  AEW("Pt.2 - Dev Settings Guide"), quick=["TR1 ambient (BAPI = S)", "TR2 module (BAPI / disk = W, rod = S)", "T1 = 0 for 2 module sensors"],
  keywords="temperature module ambient bapi tr1 tr2 t1 rtd alsoenergy stem")
F("ae-nocomm", ["aews"], "Logger offline", "gateway", "Data logger lost communication",
  ["Move the logger's own network cable to your laptop and set the laptop to exactly the logger's network configuration.",
   "Browse to www.stem.com and www.google.com.",
   "Laptop gets out → the logger is likely the problem. Laptop can't → it's the network (or the cable): work with site IT and retry with a known-good cable.",
   "Site IT needs outbound 80/443 to the Stem / AlsoEnergy endpoints and a reachable DNS server (see the networking article)."],
  W("ae_net", "Testing a Network Connection"), quick=["Logger's cable → laptop", "Same IP settings", "Browse stem.com / google.com", "Works → logger · fails → network"],
  flow="ae-logger-net", keywords="logger offline network ethernet dns firewall powertrack alsoenergy stem communication")

FLOW("ae-logger-net", "AlsoEnergy / Stem: logger offline - logger or network?", ["aews"],
     "Swap a laptop in for the logger on the same cable and settings.", W("ae_net", "Testing a Network Connection"), "n1", {
         "n1": do("Unplug the network cable from the logger and plug it into your laptop's Ethernet port. Use the EXACT cable the logger uses.", "n2"),
         "n2": do("Set the laptop to exactly the logger's network configuration (DHCP, or the same static IP, mask, gateway and DNS).", "n3"),
         "n3": ask("Open a browser. Do www.stem.com and www.google.com load?", [("Yes", "lg"), ("No", "nw")]),
         "lg": end("The network works - the logger is most likely at fault. Power-cycle it, check its configuration, then call Stem (866-303-5668).", "service"),
         "nw": ask("Try again with a known-good Ethernet cable. Does it work now?", [("Yes", "cab"), ("No", "it")]),
         "cab": end("Replace the logger's network cable.", "replace"),
         "it": end("Neither device gets out - it's the network. Work with site IT: outbound 80/443 to the Stem / AlsoEnergy endpoints, DNS reachable.", "fix",
                   detail="The endpoint list is in the 'Stem / AlsoEnergy logger networking' article."),
     }, icon="network")

FLOW("ae-weather", "AlsoEnergy / Stem: weather station data check", ["aews"],
     "Wiring, digitizer and dev settings, in the order that finds most problems.", AEW("Pt.1-Pt.4"), "w1", {
         "w1": ask("Is the digitizer's green ON LED lit?", [("Yes", "w2"), ("No", "pwr")]),
         "pwr": end("No 24 V: check the +24VDC and GND terminals and the supply.", "fix"),
         "w2": ask("Are the yellow TXD / RXD LEDs active when the logger polls?", [("Yes", "w3"), ("No", "rs")]),
         "rs": end("No RS485 traffic: check B+ / A- wiring, and that the address DIPs match PowerTrack → Admin → Hardware (e.g. switch 1 + 16 up = 17).", "fix"),
         "w3": ask("Which reading is wrong?", [("Irradiance", "w4"), ("Temperature", "tmp"), ("Wind / rain", "wind")]),
         "w4": do("Check the pyranometer landing against the wiring table (POA on P7/P8, GHI on P10/P11) - Apogee SP-110 colours depend on the serial number.", "w5",
                  warn="The SP-110 is self-powered. Never apply voltage to it."),
         "w5": ask("Is it off by about a factor of 10?", [("Yes", "dip"), ("No", "dev")]),
         "dip": end("Set the internal gain DIPs: K&Z / Hukseflux / LiCor Down-Down, Apogee Down-Up (left pair POA, right pair GHI).", "fix"),
         "dev": end("Check dev:P1 / P2 (brand A/K/L/W), dev:K1 / K2 (calibration certificate, Apogee = 1), and dev:SWAP if POA and GHI are reversed.", "fix"),
         "tmp": end("Check dev:TR1 (ambient P2/P6, BAPI = S), dev:TR2 (module P1/P4, BAPI = W), and dev:T1 if there are two module sensors.", "fix"),
         "wind": end("Davis anemometer: green P10 (direction), red P11, yellow P12, black P14 (speed); dev:P2 = W and the right gain pair Up/Up. Rain gauge: green P15, red P16.", "fix",
                     detail="A wind sensor and a GHI pyranometer can't both use P10/P11 - move the GHI to P7/P8 and use dev:SWAP."),
     }, icon="temp", category="commission")

# sensor wiring (Pt.1) as one table per sensor family
WIRING = [
    ["Kipp & Zonen CMP3/6/10/11, SP Lite 2 (POA)", "analog", "Blue P7 · Red P8 · Black ground"],
    ["Kipp & Zonen CMP3/6/10/11, SP Lite 2 (GHI)", "analog", "Red P10 · Blue P11 · Black ground"],
    ["Apogee SP-110 (POA)", "analog", "Black P7 · White P8 · Clear ground"],
    ["Apogee SP-110 (GHI)", "analog", "Black P11 · White P10 · Clear ground"],
    ["BAPI ambient temperature", "analog", "Red P2 · Black P6"],
    ["BAPI module temperature", "analog", "Red P1 · Black P4"],
    ["Davis anemometer", "analog", "Green P10 (direction) · Red P11 · Yellow P12 · Black P14 (speed)"],
    ["Davis rain gauge", "analog", "Green P15 · Red P16"],
    ["SSI barometric pressure", "analog", "Red P2 · Black P7 · White P6"],
    ["Kipp & Zonen SMP-3/6/10/11", "digital", "White +24 V · thin Black 24 V- · thick Black shield · Yellow D+ · Grey D- · Blue data GND · Red/Green/Brown unused"],
    ["Kipp & Zonen RT1", "digital", "Red +24 V · Blue 24 V- · thick Black shield · Yellow D+ · Grey D- · Green data GND · Brown/Black/White unused"],
    ["IMT (all)", "digital", "Red +24 V · Black 24 V- · Brown D+ · Orange D- · thick Black shield"],
    ["Hukseflux SR-05, SR-30", "digital", "Brown +24 V · Black 24 V- · Yellow shield · White D+ · Grey D- · Blue data GND"],
    ["Hukseflux SR-15", "digital", "Brown +24 V · Black 24 V- · Yellow shield · White D+ · Grey D- · Blue heater +"],
    ["Hukseflux SR-20", "digital", "Red +24 V · Blue 24 V- · Black shield · White D+ · Green D-"],
    ["Lufft WSxx-UMB", "digital", "Brown +24 V · White 24 V- · Green D+ · Yellow D- · Red heater + · Blue heater - · Grey/Pink unused"],
]
ART("ae-weather", "ae", "AlsoEnergy / Stem weather stations: wiring, digitizer and dev settings",
    "Where every sensor lands on the blue digitizer and which dev setting must match it.",
    [sec("Sensor wiring", ["Digital sensors use 24 V and RS485; analog sensors land on numbered P terminals."],
         table=[["Sensor", "Type", "Wiring"]] + WIRING),
     sec("Apogee SP-110 colour change (March 2018)", [
        "Serial 60051 and above, or with a stainless-steel connector 30 cm from the head: White = +, Black = -, Clear = shield / ground (as in the table).",
        "Serial 0-60050: Red = +, Black = -, Clear = shield / ground. The field guide says to consult Apogee for these.",
        "Self-powered: applying voltage damages the sensor. Output is a mV signal - the input needs about 0-250 mV range."],
        note="Background (not from the guides): comparing the two tables, an older unit's red lead takes the white lead's terminal (P8 POA / P10 GHI) and black stays on P7 / P11 - confirm with Apogee before relying on it."),
     sec("Blue digitizer", [
        "LEDs at the bottom centre: ON (green) = power · TXD (yellow) = transmit · RXD (yellow) = receive.",
        "Terminals at the bottom left: +24VDC, GND, B+ (RS485 +), A- (RS485 -). Sensor terminals P1-P16 along the top.",
        "Pulse 1 / Pulse 2 LEDs (top right) light when sensors are sending data correctly.",
        "Address DIPs (bottom right) set the Modbus address: switch values add (1 + 16 = 17). Must match PowerTrack → Admin → Hardware."],
        table=[["Internal gain DIPs (front cover off)", "POA pair (left, P7/P8)", "GHI pair (right, P10/P11)"],
               ["Kipp & Zonen, Hukseflux, LiCor", "Down / Down", "Down / Down"],
               ["Apogee", "Down / Up", "Down / Up"],
               ["Wind sensor", "-", "Up / Up"]]),
     sec("Dev settings", [
        "dev:K1 / dev:K2 - POA / GHI sensitivity from the calibration certificate (site files). Apogee = 1.",
        "dev:P1 / dev:P2 - POA / GHI sensor brand: A Apogee, K Kipp & Zonen, L Lufft; P2 = W for a wind sensor.",
        "dev:SWAP - swaps POA and GHI in PowerTrack (GHI on P7/P8 with wind on P10/P11, or POA / BPOA reversed).",
        "dev:T1 - 1 (default) reads P2/P6 as ambient; 0 reads it as a second module temperature.",
        "dev:TR1 (P2/P6) and dev:TR2 (P1/P4) - temperature sensor type (see the Temperature lookup entry).",
        "MinTemp, MaxTemp, Weather - not configurable and not used in calculations."]),
     sec("Lead lengths and drivers", [
        "Maximum lead: Apogee 20 m (65 ft); Kipp & Zonen, LiCor, Hukseflux 10 m (32 ft). Digital leads can be extended to 300 ft; don't extend analog leads.",
        "GHI + BPOA: driver 'AE Integrated WS Standard (FW 114+) BPOA/GHI/Temps/Wind'. POA + BPOA: 'AE Integrated WS Albedo - POA & BPOA'."])],
    [W("ae_ws", "Pt.1-Pt.4"), W("apogee", "Operation and Measurement")], models=["aews"])

ART("ae-network", "ae", "Stem / AlsoEnergy logger networking",
    "What site IT must open for PowerTrack loggers, gateways and remote support.",
    [sec("Basics", [
        "Loggers work on DHCP or a static IP behind a firewall. A DNS server reachable by the logger is required either way.",
        "Outbound 80 and 443 to the endpoints below - allow by host name where possible.",
        "PowerTrack Logger (balenaOS) also needs UDP 123 (NTP) and UDP 53 (DNS), plus *.balena-cloud.com on 443."]),
     sec("Endpoints", table=[["Host", "Port", "Used by"],
        ["www.alsoenergy.com", "443 / 80", "PM2K, EMS"],
        ["maki.alsoenergy.com", "443", "PL1K, PLCS400, PTL"],
        ["makirt.alsoenergy.com", "80 TCP", "PL1K, PLCS400, PTL"],
        ["plcs400locus.alsoenergy.com", "443", "PL1K, PLCS400 (Locus)"],
        ["api.alsoenergy.com / .eu", "443", "PMCE, EMS"],
        ["bastion1.alsoenergy.com / bastion01.alsoenergy.eu", "443 SSH", "PMCE, EMS"],
        ["dataobvius.alsoenergy.com", "443", "AcquiSuite (PowerTrack)"],
        ["obvius-listener-staticip.datareadings.com", "443", "AcquiSuite (Locus)"],
        ["streamer.alsoenergy.com", "443 TCP", "PM2K"],
        ["time.windows.com, time.nist.gov", "123 NTP", "PM2K"],
        ["wwv.nist.gov", "123 NTP", "AcquiSuite"],
        ["*.debian.org, debian-update.pv-guard.com", "443", "PMCE, EMS"],
        ["smaftpdm / ptsmaftp.alsoenergy.com", "21 FTP", "SMA FTP (PowerTrack)"],
        ["ftp-upload.datareadings.com", "21 FTP", "SMA FTP (Locus)"]],
        note="IP addresses are in the source document; host names are preferred because addresses can change."),
     sec("Remote troubleshooting", table=[["Device", "Direction", "Port / host"],
        ["PM2K", "Inbound", "3389 Remote Desktop"],
        ["PL1K / PLCS400", "Inbound", "23 Telnet, 21 FTP"],
        ["PMCE & EMS", "Inbound", "22 SSH"],
        ["AcquiSuite", "Outbound", "ra.buildingmanageronline.com, ports 443 / 80 / 2022 (remote access enabled on the device)"],
        ["LogMeIn", "Outbound", "see LogMeIn's list"]],
        note="Inbound ports can be an external port-forward to the internal port. Abbreviations: PM2K PowerManager 2200 · PL1K PowerLogger 1000 · PTL PowerTrack Logger · PMCE PowerManager CE · EMS energy management system.")],
    [S("ae_req", "Gateway and Datalogger IP Endpoints", 3), S("ae_req", "Remote Troubleshooting", 5)], models=["aews"])

PANELS.append(
    {"id": "ae_dig", "brand": "ae", "models": ["aews"], "title": "AlsoEnergy blue weather digitizer", "face": "Weather digitizer",
     "leds": [
         {"id": "on", "label": "ON", "color": "green", "states": {"on": "Power", "off": "No power"}},
         {"id": "txd", "label": "TXD", "color": "yellow", "states": {"blink": "Transmitting", "off": "Not transmitting"}},
         {"id": "rxd", "label": "RXD", "color": "yellow", "states": {"blink": "Receiving", "off": "Not receiving"}},
         {"id": "pulse", "label": "PULSE", "color": "green", "states": {"on": "Sensors sending data", "off": "No sensor data"}}],
     "default": {"on": "on", "txd": "blink", "rxd": "blink", "pulse": "on"},
     "rules": [
         {"when": {"on": ["off"]}, "kind": "danger", "head": "No power", "detail": "Check +24VDC / GND at the bottom-left terminals and the 24 V supply."},
         {"when": {"rxd": ["off"]}, "kind": "caution", "head": "Not being polled",
          "detail": "No RS485 traffic from the logger: check B+ / A- polarity and the address DIPs against PowerTrack → Admin → Hardware.", "link": "/flow/ae-weather"},
         {"when": {"txd": ["off"]}, "kind": "caution", "head": "Polled but not answering",
          "detail": "Requests arrive but the digitizer doesn't reply - usually the wrong Modbus address on the DIP switches.", "link": "/flow/ae-weather"},
         {"when": {"pulse": ["off"]}, "kind": "caution", "head": "Sensors not sending",
          "detail": "Check sensor landing on P1-P16 and the leads.", "link": "/flow/ae-weather"},
         {"when": {}, "kind": "ok", "head": "Normal", "detail": "Powered, polled and sensors sending. Wrong values → check dev settings and gain DIPs.", "link": "/flow/ae-weather"}],
     "notes": ["The guide names these LEDs; blink patterns and the polled / not-answering reading are illustrative.",
               "PULSE stands for the Pulse 1 / Pulse 2 LEDs at the top right."],
     "src": AEW("Pt.4 - the Blue Digitizer")})
