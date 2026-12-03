"""
Authoring source for the CPS troubleshooting data pack.

Run:  python tools/build_pack.py
Writes: src/data/pack.json

Rules for content in this file
  * `steps`, `definition`, `causes` follow the CPS manuals (page cited in `src`).
  * `quick` is a terse rewrite of the same manual steps - no new actions.
  * `why` and any text marked `note` is explanatory background written for
    training. It is shown in the app under a "Background (not from manual)"
    label so it is never confused with manufacturer instructions.
"""
import json
from pathlib import Path

PACK_VERSION = "2026.12.03-1"

DOCS = {
    "sca": {"title": "SCA36/50/60KTL-DO/US-480 Installation & Operation Manual", "short": "SCA36-60 manual",
            "rev": "Rev 4.0", "file": "CPS-SCA36-50-60KTL-DOUS-480-User-Manual-Rev-4.0.pdf",
            "pdf_offset": 7, "brand": "cps"},
    "sc": {"title": "SC14KTL-DO/US-208 & SC20KTL-DO/US-480 Installation & Operation Manual", "short": "SC14/20 manual",
           "rev": "Version 1.4", "file": "CPS_14kW_UL_user-manual.pdf", "pdf_offset": 4, "brand": "cps"},
    "flexom": {"title": "FlexOM Gateway Installation & Operation Manual", "short": "FlexOM manual",
               "rev": "Rev 1.6 (Dec 2025)", "file": "CPS-FlexOM-Gateway-User-Manual-12-2-2025.pdf",
               "pdf_offset": 0, "brand": "cps"},
    "ds5060": {"title": "SCA50/60KTL-DO/US-480 Datasheet", "short": "SCA50/60 datasheet", "rev": "8-17-2026",
               "file": "CPS-SCA50-60KTL-DO-US-480-Datasheet-8-17-2026.pdf", "pdf_offset": 0, "brand": "cps"},
    "ds2328": {"title": "SCA23/28KTL-DO/US-480 Datasheet", "short": "SCA23/28 datasheet", "rev": "Sept 2019",
               "file": "CPS-SCA23-28KTL-DO-US-480-Datasheet-Sept-19-2019.pdf", "pdf_offset": 0, "brand": "cps"},
}

MODELS = [
    {"id": "sca", "brand": "cps", "name": "SCA36/50/60KTL-DO/US-480", "short": "SCA 36-60kW",
     "doc": "sca", "has_faults": True,
     "specs": [
         ["Max DC input voltage", "1000 Vdc"],
         ["Operating DC range", "200-950 Vdc"],
         ["Start-up voltage / power", "330 V / 80 W"],
         ["MPPT range (full power)", "SCA36: 400-850 V · SCA50: 480-850 V · SCA60: 540-850 V"],
         ["MPPTs / inputs", "3 MPPT · 15 inputs (5 per MPPT)"],
         ["String fuses", "Manual Rev 4.0: 20 A supplied · 2026 datasheet: 25 A supplied · up to 30 A acceptable"],
         ["Rated AC voltage", "480 Vac, 3Φ/PE/N (neutral optional)"],
         ["AC voltage range*", "422-528 Vac"],
         ["Frequency range*", "57-63 Hz"],
         ["Max AC current @480 V", "SCA36: 43.5 A · SCA50: 60.2/66.2 A · SCA60: 72.2/79.4 A"],
         ["Max AC OCPD", "SCA36: 125 A · SCA50: 110 A · SCA60: 125 A"],
         ["Operating temperature", "-30 to +60 °C (derating from +45 °C)"],
         ["Enclosure trip temps", "Module 95 °C · Environment 83 °C (FaultPowerT / FaultEnvT)"],
         ["Insulation trip (ISOProtection)", "100 kΩ default"],
         ["GFCI static trip", "540 mA for 0.2 s (default)"],
         ["RS485", "Modbus RTU · up to 32 per chain · S1 = 120 Ω termination (ON at last inverter only)"],
         ["Modbus ID / baud", "Address 1-128, unique per network · default 9600 baud (Setting > System Parameters > Communication Setting)"],
         ["Monitoring protocols", "CPS Modbus RS485, SunSpec Modbus, HTTPS/XML via FlexOM"],
         ["Meter vs LCD tolerance", "V ±1% · I ±2% · f ±0.5% · P ±3% · T ±2 °C"],
         ["Discharge wait before opening", "5 minutes after all AC & DC sources off"],
     ],
     "spec_note": "*Range may differ with the selected grid standard. Sources: manual Rev 4.0 §10.1, §10.2, Table 6-11 (p.106-107), and 2026 datasheet.",
     "spec_src": {"doc": "sca", "sec": "10.1 Datasheet", "page": 139}},
    {"id": "sc", "brand": "cps", "name": "SC14KTL-DO/US-208 & SC20KTL-DO/US-480", "short": "SC 14/20kW",
     "doc": "sc", "has_faults": True,
     "specs": [
         ["Max DC input voltage", "600 Vdc"],
         ["Operating DC range", "SC14: 180-580 V · SC20: 260-580 V"],
         ["Start-up voltage / power", "300 V / 100 W"],
         ["MPPT range", "SC14: 300-540 V · SC20: 300-550 V"],
         ["MPPTs / inputs", "2 MPPT · 8 fused inputs (4 per MPPT)"],
         ["Rated AC voltage", "SC14: 208 Vac · SC20: 480 Vac"],
         ["AC voltage range", "SC14: 183-228 Vac · SC20: 422-528 Vac"],
         ["Frequency range", "59.3-60.5 Hz"],
         ["Max AC current", "SC14: 39 A · SC20: 24 A"],
         ["Operating temperature", "-25 to +60 °C (derating from +50 °C)"],
         ["DC derating", "Output derates when DC voltage < 300 V"],
         ["Communication", "RS485 (Modbus) · 2 ports (RS485-1/2, RJ45: pin 1 = 485+, pin 3 = 485-, pin 7 = COM)"],
         ["RS485 network", "Up to 31 inverters, daisy chain · 120 Ω between pins 1 & 3 at the first inverter / logger end · max 3280 ft"],
         ["Baud rates", "9600 or 19200 (4 Setting > 5 Commun.)"],
         ["Insulation trip (SC20 default)", "600 kΩ (range 200-1200 kΩ)"],
         ["AFCI as shipped", "Disabled - enable in 4 Setting > 6 ARC Setup where required"],
         ["Discharge wait before opening", "10 minutes after all AC & DC sources off"],
         ["Settings password", "↑ → ↓ ← (arrow keys)"],
     ],
     "spec_note": "Source: manual v1.4 Chapter 7 Technical Data (p.69-70), §3.3.3 (p.31-33), §5.3.6 (p.53-55), Table 5-3 (p.59) and safety section (p.3).",
     "spec_src": {"doc": "sc", "sec": "Chapter 7", "page": 69}},
    {"id": "flexom", "brand": "cps", "name": "FlexOM / FlexOM-4G Gateway", "short": "FlexOM Gateway",
     "doc": "flexom", "has_faults": True,
     "specs": [
         ["Default RS485 baud", "9600 (all devices on chain must match)"],
         ["Default Modbus ID scan range", "1-32"],
         ["Capacity", "1 gateway per 32 inverters"],
         ["Ethernet", "DHCP default; firewall: TCP 1884 both ways to mqtt.chintpowersystems.com (47.254.52.209)"],
         ["4G", "Pre-installed SIM (AT&T / T-Mobile / Verizon), 5-year plan"],
         ["Setup app", "CPS Connect Pro (Bluetooth)"],
         ["Long RS485 runs", "> 3281 ft (1000 m): ensure DIP switch in last inverter is ON"],
     ],
     "spec_note": "Source: FlexOM manual Rev 1.6 §2.4.3, §2.5, §4.2, §4.5.",
     "spec_src": {"doc": "flexom", "sec": "2.5 Internet Interfaces", "page": 15}},
    {"id": "sca2328", "brand": "cps", "name": "SCA23/28KTL-DO/US-480", "short": "SCA 23/28kW",
     "doc": "ds2328", "has_faults": False,
     "specs": [
         ["Max DC input voltage", "1000 Vdc"],
         ["Operating DC range", "240-950 Vdc"],
         ["Start-up voltage / power", "330 V / 300 W"],
         ["MPPT range", "SCA23: 480-800 V · SCA28: 500-800 V"],
         ["MPPTs / inputs", "2 MPPT · 8 inputs (4 per MPPT)"],
         ["Rated AC voltage", "480 Vac, 3Φ/PE/N"],
         ["AC voltage range*", "422-528 Vac"],
         ["Frequency range*", "57-63 Hz"],
         ["Max AC current @480 V", "SCA23: 27.7 A · SCA28: 33.7 A"],
     ],
     "spec_note": "Datasheet only - no installation manual for this model is in the library yet, so fault codes are not mapped. *May differ with grid standard.",
     "spec_src": {"doc": "ds2328", "sec": "Technical Data", "page": 2}},
]

# ---------------------------------------------------------------- faults
FAULTS = []


def F(id, models, code, type, title, steps, src, *, alias="", definition="", causes=None,
      quick=None, why="", cautions=None, flow=None, keywords="", related=None):
    FAULTS.append({
        "id": id, "models": models, "code": code, "alias": alias, "type": type,
        "title": title, "definition": definition, "causes": causes or [],
        "steps": steps, "quick": quick or [], "why": why, "cautions": cautions or [],
        "flow": flow, "src": src, "keywords": keywords, "related": related or [],
    })


def S(doc, sec, page, table=""):
    return {"doc": doc, "sec": sec, "table": table, "page": page}


RESTART_1 = "Restart: turn both AC and DC switches OFF, wait 1 minute for energy to discharge, then turn both ON."
RESTART_5 = "Restart: turn both AC and DC switches OFF, wait 5 minutes for energy to discharge, then turn both ON."
OPEN_CAUTION = "Before opening the wire-box: all AC and DC sources off and wait at least 5 minutes (SCA manual safety section)."

# ---- SCA36/50/60: LED table 7-1
F("sca-led-dark", ["sca"], "No POWER / blank LCD", "led",
  "Neither the POWER LED nor the LCD lights up",
  ["Turn off the external AC breaker.",
   "Switch the DC switch to OFF.",
   "Check the PV input voltage and polarity."],
  S("sca", "7.1 LED Fault and Troubleshooting", 119, "Table 7-1"),
  quick=["AC breaker OFF, DC switch OFF", "Measure PV voltage & polarity at DC inputs"],
  why="The control electronics are powered from the PV side. A dark display in daylight usually means PV voltage never reached the start-up threshold (330 V / 80 W): open string fuses, an open upstream disconnect, reversed polarity, or - on RSD wire-boxes - modules held in rapid-shutdown (~0.6-0.7 V each) because the transmitter has no AC power.",
  flow="no-power", keywords="dead blank display off nothing no lights power led dark black screen")

F("sca-led-grid", ["sca"], "GRID LED blinking", "led",
  "GRID LED is blinking (grid fault)",
  ["Turn off the external AC breaker.",
   "Switch the DC switch to OFF.",
   "Check whether the grid voltage is normal and whether the AC-side cable connection is correct and secure."],
  S("sca", "7.1 LED Fault and Troubleshooting", 119, "Table 7-1"),
  quick=["AC breaker OFF, DC switch OFF", "Verify grid voltage", "Check AC terminations correct & tight"],
  why="GRID flashes (0.5 s on / 1.6 s off) whenever the measured grid voltage or frequency is outside the selected grid standard's window. The inverter reconnects on its own once the grid has been normal for the power-on delay (default 300 s).",
  flow="grid", keywords="grid led flashing blinking utility voltage frequency", related=["sca-gridv", "sca-gridf"])

F("sca-led-fault", ["sca"], "FAULT LED on / RUN off", "led",
  "RUN LED is off or FAULT LED is lit",
  ["Read the code on the LCD (History Record → Current Error) and refer to Tables 7-2 through 7-7."],
  S("sca", "7.1 LED Fault and Troubleshooting", 119, "Table 7-1"),
  quick=["Read code: Main menu → History Record → Current Error", "Look the code up here"],
  why="FAULT LED patterns (Table 4-1): slow flash (0.5 s on / 2 s off) = alarm; fast flash (0.5 s on / 0.5 s off) = protective action; solid = fault (internal).",
  keywords="fault light red run off stopped")

# ---- SCA Table 7-2 WARNING
F("sca-extfan-warn", ["sca"], "ExtFanErr", "warning",
  "External fan error (Warning)",
  ["When ExtFanErr is displayed and output power is above 50% of rated:",
   "If the fan IS spinning → replace the inverter (the sensing circuit has a problem).",
   "If the fan is NOT spinning → remove the 6 bolts holding the two external fans, open the white snap-on connector and measure the voltage between the pins on the RED and BLACK wires.",
   "Below 6 VDC → replace the inverter.",
   "Above 6 VDC → replace the fan."],
  S("sca", "7.2 LCD Fault and Troubleshooting", 120, "Table 7-2"),
  quick=["Output > 50%?", "Fan spinning → replace inverter", "Not spinning → measure RED/BLACK: < 6 VDC replace inverter, > 6 VDC replace fan"],
  why="The test separates the three possible failures: a good fan with a bad tachometer/sense circuit, a dead fan motor (drive voltage present), or a dead fan driver in the inverter (no drive voltage).",
  cautions=["The voltage check is made with the inverter running so the fan drive is active. Keep hands and probes clear of the fan blades."],
  flow="ext-fan", keywords="fan cooling external noise", related=["sca-extfan-alarm", "sca-tempover"])

F("sca-intfan", ["sca"], "IntFanErr", "warning", "Internal fan error",
  ["Replace the inverter."],
  S("sca", "7.2 LCD Fault and Troubleshooting", 120, "Table 7-2"),
  quick=["Replace the inverter (internal fan not field-serviceable per manual)"],
  why="The internal fan sits inside the sealed power head; CPS treats it as part of the inverter assembly.",
  keywords="internal fan")

F("sca-warn0030", ["sca"], "Warn0030", "warning", "EEPROM error", alias="EepromErr",
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 120, "Table 7-2"),
  quick=["Wait 5 min", "Still present → call CPS"],
  keywords="eeprom memory warn30 0030")

F("sca-warn0040", ["sca"], "Warn0040", "warning", "DC surge protection device (SPD)", alias="DC SPD",
  steps=["Visually check the DC Surge Protection Device (SPD).",
         "If the indicator is RED → replace the SPD module.",
         "If the indicator is GREEN → remove and reinstall the SPD module in its socket.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 120, "Table 7-2"),
  quick=["Check DC SPD window", "Red → replace module", "Green → reseat module"],
  why="An MOV-type SPD sacrifices itself during surges; the window turns red when the module has reached end of life. A green window with the warning active usually means poor contact in the socket.",
  cautions=[OPEN_CAUTION], flow="spd", keywords="surge lightning spd mov arrestor dc warn40 0040", related=["sca-warn0100"])

F("sca-warn0050", ["sca"], "Warn0050", "warning", "Temperature sensor error", alias="TempSensorErr",
  steps=["Observe the temperature display.",
         "Switch off the external AC disconnect, then back on to reboot the system.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 121, "Table 7-2"),
  quick=["Check temp reading on LCD", "Reboot via external AC disconnect", "Call CPS if it persists"],
  keywords="temperature sensor ntc warn50 0050", related=["sca-tempsensor"])

F("sca-warn0100", ["sca"], "Warn0100", "warning", "AC surge protection device (SPD)", alias="AC SPD",
  steps=["Visually check the Surge Protection Device (SPD).",
         "If the indicator is RED → replace the SPD module.",
         "If the indicator is GREEN → remove and reinstall the SPD module in its socket.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 121, "Table 7-2"),
  quick=["Check AC SPD window", "Red → replace module", "Green → reseat module"],
  why="Same check as the DC SPD, on the AC-side surge module. The manual's step text says 'DC SPD' for this code too; the code itself is the AC SPD warning.",
  cautions=[OPEN_CAUTION], flow="spd", keywords="surge lightning spd ac warn100 0100", related=["sca-warn0040"])

# ---- SCA Table 7-3 ALARM
F("sca-tempsensor", ["sca"], "TempSensorErr", "alarm", "Temperature sensor abnormal",
  definition="Prompt detection of abnormal temperature.",
  causes=["Temperature sensor socket connector has poor contact.", "Temperature sensor is damaged."],
  steps=["Observe the temperature display.",
         "Switch off the external AC disconnect, then back on to reboot the system.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 121, "Table 7-3"),
  quick=["Check temp reading", "Reboot via AC disconnect", "Call CPS"],
  keywords="temperature sensor", related=["sca-warn0050"])

F("sca-commerr", ["sca"], "CommErr", "alarm", "Internal communication failure",
  definition="Communication inside the inverter fails.",
  causes=["Terminal block connectors of internal communication wires have poor contact."],
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.",
         "Switch off the external AC disconnect, then back on to reboot the system.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 121, "Table 7-3"),
  quick=["Wait 5 min", "Reboot via AC disconnect", "Call CPS"],
  why="This is the link between the LCD/control board and the DSP inside the inverter - not your RS485 monitoring network. For monitoring problems see the FlexOM entries.",
  keywords="communication internal spi comm")

F("sca-extfan-alarm", ["sca"], "ExtFanErr", "alarm", "Cooling fan failure (Alarm)",
  definition="Cooling fan failure.",
  causes=["Fan is blocked.", "Fan service life has expired.", "Fan socket connector has poor contact."],
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.",
         "Check for foreign objects on the fan blades.",
         "Switch off the external AC disconnect, then back on to reboot the system.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 121, "Table 7-3"),
  quick=["Wait 5 min", "Clear debris from blades", "Reboot via AC disconnect", "Run the fan test (guide)"],
  flow="ext-fan", keywords="fan blocked debris noise", related=["sca-extfan-warn"])

F("sca-eepromerr", ["sca"], "EepromErr", "alarm", "Internal memory alarm",
  definition="Internal alarm.", causes=["Internal memory has a problem."],
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-3"),
  quick=["Wait 5 min", "Call CPS"], keywords="eeprom memory", related=["sca-warn0030"])

# ---- SCA Table 7-4 PROTECTION
F("sca-p0090", ["sca"], "Protect0090", "protection", "Bus over-voltage", alias="Bus over voltage",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-4"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  why="The DC bus is the internal capacitor bank after the boost stages. Over-voltage can follow a grid transient or very high PV voltage; a persistent trip points to an internal control/measurement fault.",
  flow="restart", keywords="dc bus overvoltage 90")

F("sca-p0070", ["sca"], "Protect0070", "protection", "Bus imbalance", alias="Bus imbalance",
  steps=["Raise the limit of IDCmax (for example, 400 mA) to allow the inverter more room to adjust in transient conditions caused by impedance and voltage imbalance between grid phases.",
         "If the alarm still occurs after adjustment, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-4"),
  quick=["Raise IDCmax (e.g. 400 mA)", "Still trips → replace inverter"],
  why="The three-level topology splits the DC bus into two halves around a midpoint. Unbalanced grid phases can push current through that midpoint and unbalance the halves.",
  cautions=["Protection settings are utility-interconnection parameters. Confirm any change with CPS and the site's interconnection requirements."],
  keywords="bus imbalance unbalance phase 70", related=["sca-f0110", "sca-p0170"])

F("sca-p0030", ["sca"], "Protect0030", "protection", "Inverter over-current",
  alias="Inverter Over Current",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-4"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="overcurrent ac output 30")

F("sca-gridv", ["sca"], "GridV.OutLim", "protection", "Grid voltage out of limits",
  steps=["Check the AC connections and that AC voltage is within range.", "Restart the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-4"),
  quick=["Measure L-L voltage (422-528 V default)", "Check AC terminations", "Restart"],
  why="The inverter trips when any phase leaves the voltage window of the selected grid standard. Typical causes: utility high/low voltage, an open phase or blown upstream fuse, loose or corroded AC lugs, or a heavily loaded transformer.",
  flow="grid", keywords="grid voltage high low overvoltage undervoltage utility ac", related=["sca-led-grid", "sca-gridf"])

F("sca-gridf", ["sca"], "GridF.OutLim", "protection", "Grid frequency out of limits",
  steps=["Check the AC connections and that AC frequency is in range.",
         "Check the measured frequency value on the LCD; if within limits, restart the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-4"),
  quick=["Check frequency on LCD (57-63 Hz default)", "Check AC terminations", "Restart"],
  why="Frequency trips are rare on a stiff utility grid. Seen more often with generator-backed or weak grids, or when a phase is missing and the frequency measurement becomes unstable.",
  flow="grid", keywords="grid frequency hz utility", related=["sca-gridv"])

F("sca-p0020", ["sca"], "Protect0020", "protection", "Grid relay error", alias="Grid relay error",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-4"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  why="Before connecting, the inverter checks its two-stage output relays. A welded or non-closing contact fails this check.",
  flow="restart", keywords="relay contactor 20", related=["sca-f0100"])

F("sca-tempover", ["sca"], "TempOver", "protection", "Over-temperature protection",
  steps=["Confirm the external ambient temperature is within the specified operating range.",
         "Check whether the air inlet is blocked.",
         "Check whether the fan is blocked.",
         "Check whether the installation location is appropriate.",
         "Observe for 30 minutes to see whether the alarm clears automatically.",
         "Contact post-sales service if not corrected."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 122, "Table 7-4"),
  quick=["Ambient within -30 to +60 °C?", "Clear inlet / vent grate", "Fans running & unobstructed?", "Wait 30 min"],
  why="Output starts derating above 45 °C ambient (at PF=1). Trip points are 95 °C at the IGBT module and 83 °C inside the enclosure. Direct afternoon sun on the heatsink, blocked grates, and failed fans are the usual causes.",
  flow="overtemp", keywords="hot heat temperature overtemp derate", related=["sca-extfan-alarm"])

F("sca-p0180", ["sca"], "Protect0180", "protection", "DCI sampling offset",
  alias="The sampling offset of DCI",
  steps=["If the inverter can start up, recalibrate.",
         "If the inverter consistently reports this alarm and cannot start up, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 123, "Table 7-4"),
  quick=["Starts? → recalibrate", "Never starts → replace inverter"],
  keywords="dci dc injection offset calibration 180")

F("sca-p0170", ["sca"], "Protect0170", "protection", "DC injection (DCI) high", alias="DCI high",
  steps=["Raise the limit of DCImax (for example, 400 mA) to allow more room to adjust in transient conditions caused by imbalance between grid phases.",
         "After raising the limit, if the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 123, "Table 7-4"),
  quick=["Raise DCImax (e.g. 400 mA)", "Still trips → replace inverter"],
  why="DC injection is a DC component in the AC output current. Standards limit it because it can saturate distribution transformers.",
  cautions=["Protection settings are utility-interconnection parameters. Confirm any change with CPS and the site's interconnection requirements."],
  keywords="dci dc injection 170", related=["sca-p0070"])

# ---- SCA Table 7-5
F("sca-iso", ["sca"], "IsolationErr", "protection", "Insulation resistance low",
  alias="Insulation resistance low",
  steps=["Turn OFF the AC switch to disconnect from the grid.",
         "Open the fuse holders to isolate the PV strings. Test the strings with a string test set.",
         "Add one PV string at a time and start up the inverter to see if the alarm occurs.",
         "If no alarm, turn OFF the AC switch to disconnect from the grid and add the next string. Turn the AC switch on and start up the inverter again.",
         "Continue until you find the string that triggers the alarm. Trace back the faulted string to find any leakage to earth ground.",
         "The parameter \"ISOResist\" in the hidden menu can be adjusted."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 123, "Table 7-5"),
  quick=["AC switch OFF", "Open all string fuse holders", "Add strings back one at a time until it trips", "Trace that string for leakage to ground"],
  why="Before every connection the inverter measures resistance from PV+ and PV− to ground. If it is below the ISO limit (default 100 kΩ - 'ISOProtection' in Other Parameters) it refuses to start. Common causes: cut or pinched insulation, wet connectors or junction boxes, and water in conduit. A fault that appears on wet mornings and clears by midday points to moisture.",
  cautions=["Open string fuse holders only when that string is carrying ≈0 A. Follow the safe shutdown procedure if current is present.",
            OPEN_CAUTION],
  flow="ground-fault", keywords="ground fault insulation isolation riso megger leakage pv to ground moisture wet",
  related=["sca-gfci", "sca-f0090"])

F("sca-gfci", ["sca"], "GFCIErr", "protection", "Leakage current high",
  alias="Leakage current high",
  steps=["Turn OFF the AC switch to disconnect from the grid.",
         "Open the fuse holders to isolate the PV strings. Test the strings with a string test set.",
         "Add one PV string at a time and start up the inverter to see if the alarm occurs.",
         "If no alarm, turn OFF the AC switch, add the next string, and start the inverter again.",
         "Continue until the string that triggers the alarm is identified.",
         "Trace back the faulted string to find any leakage to earth ground."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 123, "Table 7-5"),
  quick=["AC switch OFF", "Open all string fuse holders", "Add strings back one at a time", "Trace the tripping string"],
  why="While running, the inverter's residual-current sensor watches for current returning through ground instead of the circuit conductors. Default static trip is 540 mA for 0.2 s, plus a dynamic trip on sudden jumps. Unlike IsolationErr, this trips while producing, often when a damaged conductor touches the racking or water bridges a connector.",
  cautions=["Open string fuse holders only when that string is carrying ≈0 A.", OPEN_CAUTION],
  flow="ground-fault", keywords="ground fault leakage residual current rcd gfdi gfci",
  related=["sca-iso", "sca-f0090", "sca-p0100"])

F("sca-p0150", ["sca"], "Protect0150", "protection", "Mini MCU fault", alias="Mini MCU Fault",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 123, "Table 7-5"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="mcu processor 150")

F("sca-p0110", ["sca"], "Protect0110", "protection", "Bus over-voltage (firmware)",
  alias="BUS over voltage (firmware)",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-5"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="bus overvoltage firmware 110", related=["sca-p0090"])

F("sca-p0100", ["sca"], "Protect0100", "protection", "Leakage-current sensor fault",
  alias="The sensor fault of leakage current",
  steps=[RESTART_1, "If the inverter cannot clear the fault, contact CPS Service to replace the filter board or inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-5"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → CPS: filter board or inverter"],
  flow="restart", keywords="gfci sensor leakage 100", related=["sca-gfci"])

F("sca-pvrev", ["sca"], "PVxReverse", "protection", "PV input reverse connection (x = 1, 2, 3)",
  alias="PV1Reverse / PV2Reverse / PV3Reverse",
  steps=["Turn the DC switch OFF.",
         "Open the fuse holders to isolate the PV strings.",
         "Use a meter to find which PV string is connected in reverse polarity.",
         "Correct the PV string connection."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-5"),
  quick=["DC switch OFF", "Open fuse holders", "Meter each string for polarity", "Fix the reversed string"],
  why="'x' is the MPPT number. With one reversed string in a group, the other strings on that MPPT drive current backwards through it. That is why the string fuses matter here.",
  cautions=["A reversed string can carry current even with the DC switch OFF (it is fed by its parallel neighbours). Check current with a clamp before opening any fuse holder.",
            OPEN_CAUTION],
  keywords="reverse polarity backwards pv1 pv2 pv3 swapped")

F("sca-pvoc", ["sca"], "PVx Over current", "protection", "PV input over-current (x = 1, 2, 3)",
  steps=["Check the PV input current.", RESTART_1,
         "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-5"),
  quick=["Check MPPT input current", "AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  why="Max PV short-circuit current is 54.4 A per MPPT (2026 datasheet; Rev 4.0 manual lists 68 A per MPPT as Isc × 1.25). Too many strings on one MPPT, or bifacial and high-albedo gain, can push current past the limit.",
  flow="restart", keywords="overcurrent pv current high")

F("sca-pvov", ["sca"], "PVxVoltOver", "protection", "PV input over-voltage (x = 1, 2, 3)",
  alias="PV1VoltOver / PV2VoltOver / PV3VoltOver",
  steps=["Measure the voltage at the DC terminals in the wiring box and compare it with the reading in the Measurement Data menu. PV voltage must be less than 1000 V in open-circuit condition.",
         "If the display reading is not within 2% of the meter reading, replace the inverter.",
         "If the display reading is within 2% of the meter reading, adjust the number of panels in the string."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-5"),
  quick=["Meter DC terminals vs LCD Measurement Data", "> 2% off → replace inverter", "Within 2% → string too long, remove modules"],
  why="Module Voc rises as cell temperature falls, so the highest string voltage happens on the coldest, brightest morning. A string that is fine in summer can exceed 1000 V in winter.",
  cautions=["Use a meter and leads rated CAT III 1000 V DC or higher."],
  flow="pv-overvolt", keywords="overvoltage pv voltage high voc cold string too long")

# ---- SCA Table 7-6
F("sca-p0230", ["sca"], "Protect0230", "protection", "Inverter open-loop self-test fault",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-6"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="self test open loop 230", related=["sca-f0150"])

F("sca-arc", ["sca"], "ARC Protect", "protection", "DC arc-fault detected",
  steps=["Check that the logic connector to the Arc board is secure.",
         "Run the Arc Fault Test from the Settings menu (Control Command → ARC Detect).",
         "If the alarm re-occurs, contact CPS Service to replace the arc board or wiring box."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-6"),
  quick=["Inspect DC wiring & connectors", "Arc-board connector secure", "ARC Clear, then ARC Detect self-test", "Re-occurs → CPS: arc board / wire-box"],
  why="Arc-fault detection (UL 1699B) listens for the high-frequency noise of a series arc: a loose or burnt MC4, a cracked conductor, or a bad fuse-holder contact. An arc fault latches and must be cleared manually (Control Command → ARC Clear) after the array has been inspected (p.84).",
  cautions=["Do not clear an arc fault repeatedly without finding the cause - a real series arc is a fire risk."],
  flow="arc", keywords="arc afci arcing burning connector mc4 fire", related=["sca-arcboard"])

F("sca-arcboard", ["sca"], "Arcboard Err", "protection", "Arc board error",
  steps=["Check that the logic connector to the Arc board is secure.",
         "Run the Arc Fault Test from the Settings menu.",
         "If the alarm re-occurs, contact CPS Service to replace the arc board or wiring box."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 124, "Table 7-6"),
  quick=["Reseat arc-board logic connector", "Run ARC Detect", "Re-occurs → CPS"],
  why="The inverter will not connect to the grid until the arc board passes its self-check (p.84).",
  flow="arc", keywords="arc board afci self test", related=["sca-arc"])

# ---- SCA Table 7-7 FAULT
F("sca-f0020", ["sca"], "Fault0020", "fault", "Bus over-voltage (hardware)", alias="Bus over volt Hardware",
  steps=[RESTART_5, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 125, "Table 7-7"),
  quick=["AC+DC OFF · wait 5 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="bus overvoltage hardware 20")

F("sca-f0060", ["sca"], "Fault0060", "fault", "CPLD fault", alias="CPLD Fault",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the control board or inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 125, "Table 7-7"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → control board or inverter"],
  flow="restart", keywords="cpld logic control board 60")

F("sca-f0080", ["sca"], "Fault0080", "fault", "Bus hardware over-current", alias="Bus Hardware overcurrent fault",
  steps=[RESTART_1, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 125, "Table 7-7"),
  quick=["AC+DC OFF · wait 1 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="bus overcurrent hardware 80")

F("sca-f0090", ["sca"], "Fault0090", "fault", "Dynamic leakage current high", alias="Dynamic leakage current high",
  steps=["Turn OFF the AC switch to disconnect the inverter from the grid.",
         "Open the fuse holders to isolate the PV strings. Test the strings with a meter.",
         "Add one PV string and start the inverter to see if the alarm occurs.",
         "If no alarm, turn OFF the AC switch, add the next string, and start the inverter again.",
         "Continue until the string that triggers the alarm is identified. Trace back the faulted string to find any leakage to earth ground."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 125, "Table 7-7"),
  quick=["AC switch OFF", "Open all string fuse holders", "Add strings back one at a time", "Trace the tripping string"],
  why="'Dynamic' means a sudden step change in residual current rather than a steady level. This typically happens when a damaged conductor intermittently contacts grounded metal.",
  cautions=["Open string fuse holders only when that string is carrying ≈0 A.", OPEN_CAUTION],
  flow="ground-fault", keywords="ground fault leakage dynamic gfci 90", related=["sca-gfci", "sca-iso"])

F("sca-f0100", ["sca"], "Fault0100", "fault", "Grid relay fault", alias="Grid relay fault",
  steps=[RESTART_5, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 125, "Table 7-7"),
  quick=["AC+DC OFF · wait 5 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="relay contactor 100", related=["sca-p0020"])

F("sca-f0110", ["sca"], "Fault0110", "fault", "Bus imbalance", alias="Bus imbalance",
  steps=["Raise the limit of IDCmax (for example, 400 mA) to allow more room to adjust in transient conditions caused by imbalance between grid phases.",
         "If the alarm still occurs after adjustment, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 125, "Table 7-7"),
  quick=["Raise IDCmax (e.g. 400 mA)", "Still trips → replace inverter"],
  cautions=["Protection settings are utility-interconnection parameters. Confirm any change with CPS and the site's interconnection requirements."],
  keywords="bus imbalance 110", related=["sca-p0070"])

F("sca-f0130", ["sca"], "Fault0130", "fault", "Bus over total voltage", alias="Bus over total voltage",
  steps=[RESTART_5, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 126, "Table 7-7"),
  quick=["AC+DC OFF · wait 5 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="bus total voltage 130")

F("sca-f0150", ["sca"], "Fault0150", "fault", "Open-loop self-check failure", alias="Open-loop self-check failure",
  steps=[RESTART_5, "If the inverter cannot clear the fault, replace the inverter."],
  src=S("sca", "7.2 LCD Fault and Troubleshooting", 126, "Table 7-7"),
  quick=["AC+DC OFF · wait 5 min · ON", "Won't clear → replace inverter"],
  flow="restart", keywords="self check open loop 150", related=["sca-p0230"])

# ---- SC14/20 Table 4-1
SC_TBL = "Table 4-1"
SC_SEC = "4.4 Fault shutdown"
F("sc-tempsensor", ["sc"], "TempSensorErr", "alarm", "Temperature sensor abnormal",
  definition="Prompt detection of abnormal temperature.",
  causes=["Temperature sensor socket connector has poor contact.", "Temperature sensor is damaged."],
  steps=["Observe the temperature display.", "Switch off 3-phase working power supply and then reboot the system.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 38, SC_TBL), quick=["Check temp reading", "Power-cycle AC", "Call CPS"],
  keywords="temperature sensor")

F("sc-spicomm", ["sc"], "SPICommErr", "alarm", "Internal communication failure",
  definition="Communication inside the inverter fails.",
  causes=["Communication circuits inside the inverter are loose.", "LCD software problem.", "Inverter software problem."],
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.",
         "Turn off 3-phase working power supply and then reboot the system.", "Contact the after-sales service center."],
  src=S("sc", SC_SEC, 38, SC_TBL), quick=["Wait 5 min", "Power-cycle AC", "Call CPS"],
  why="SPI is the board-to-board serial link between the LCD and the DSP - not RS485 monitoring.",
  keywords="spi communication internal comm")

F("sc-intfan", ["sc"], "IntFanErr", "alarm", "Internal fan abnormal",
  definition="Fan inside the inverter (not visible from outside) is working abnormally.",
  causes=["Fan service life has expired.", "Fan socket connector has poor contact."],
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.",
         "Switch off 3-phase working power supply and then reboot the system.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 39, SC_TBL), quick=["Wait 5 min", "Power-cycle AC", "Call CPS"],
  keywords="internal fan")

F("sc-extfan", ["sc"], "ExtFanErr", "alarm", "External fan abnormal",
  definition="The fan visible from outside is working abnormally.",
  causes=["Fan is blocked.", "Fan service life has expired.", "Fan socket connector has poor contact."],
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.",
         "Check for foreign matter on the fan blades.",
         "Switch off 3-phase working power supply and then reboot the system.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 39, SC_TBL), quick=["Wait 5 min", "Clear debris from blades", "Power-cycle AC", "Call CPS"],
  why="The fan tray on this model is field-replaceable - see manual Chapter 6 (Disassembling / Restoring the fan tray assembly, p.63-65).",
  keywords="fan external blocked noise")

F("sc-eeprom", ["sc"], "EepromErr", "alarm", "Internal memory alarm",
  definition="Internal alarm.", causes=["Internal memory has a problem."],
  steps=["Observe for 5 minutes to see whether the alarm clears automatically.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 39, SC_TBL), quick=["Wait 5 min", "Call CPS"], keywords="eeprom memory")

F("sc-tempover", ["sc"], "TempOver", "protection", "Over-temperature",
  definition="Ambient temperature or temperature inside the inverter is too high.",
  causes=["Ambient temperature outside the inverter is too high.", "Fan is blocked.", "Cooling is affected because of incorrect installation."],
  steps=["Confirm the external ambient temperature is within the specified operating range.",
         "Check whether the air inlet is blocked.", "Check whether the fan is blocked.",
         "Check whether the installation location is appropriate.",
         "Observe for 30 minutes to see whether the alarm clears automatically.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 40, SC_TBL), quick=["Ambient within -25 to +60 °C?", "Clear air inlet", "Fans running?", "Wait 30 min"],
  why="Output derates above +50 °C ambient on this model.",
  flow="overtemp", keywords="hot heat temperature overtemp derate")

F("sc-gridv", ["sc"], "GridV.OutLim", "protection", "Grid voltage out of range",
  definition="Grid voltage exceeds the specified range.",
  causes=["Grid voltage is abnormal / power grid breaks down.", "Cable connection between the inverter and the grid is poor."],
  steps=["Observe for 10 minutes to see whether the alarm clears automatically.",
         "Check whether the grid voltage is within the specified range.",
         "Check whether the cable between the inverter and power grid is disconnected or has abnormalities.",
         "Contact after-sales service."],
  src=S("sc", SC_SEC, 40, SC_TBL),
  quick=["Wait 10 min", "Measure L-L (SC14: 183-228 V · SC20: 422-528 V)", "Inspect AC cable / terminations"],
  flow="grid", keywords="grid voltage high low utility ac")

F("sc-gridf", ["sc"], "GridF.OutLim", "protection", "Grid frequency abnormal",
  definition="Grid frequency is abnormal, or the power grid is not detected.",
  causes=["Grid frequency has abnormalities.", "Cable connection between the inverter and the grid is poor."],
  steps=["Observe for 10 minutes to see whether the alarm clears automatically.",
         "Check whether the grid frequency is within the specified range.",
         "Check whether the cable between the inverter and power grid is disconnected or has abnormalities.",
         "Contact after-sales service."],
  src=S("sc", SC_SEC, 41, SC_TBL), quick=["Wait 10 min", "Frequency within 59.3-60.5 Hz?", "Inspect AC cable"],
  why="'Grid not detected' also lands here - an open AC breaker or blown fuse upstream reads as a frequency fault.",
  flow="grid", keywords="grid frequency hz utility no grid")

F("sc-pvov", ["sc"], "PV1VoltOver / PV2VoltOver", "protection", "PV over-voltage",
  definition="PV voltage exceeds the specified value.", causes=["PV over-voltage."],
  steps=["Observe for 30 minutes to see whether the alarm clears automatically.",
         "Check whether PV voltage exceeds the specified range.",
         "Turn off the PV input switch, wait 5 minutes, then turn the switch on again.",
         "Contact after-sales service."],
  src=S("sc", SC_SEC, 42, SC_TBL),
  quick=["Wait 30 min", "Measure string Voc (max 600 Vdc)", "DC switch OFF 5 min, ON"],
  why="Max DC input is 600 Vdc on this platform. Exceeding it may cause permanent damage (Ch.7 note). Cold mornings give the highest Voc.",
  cautions=["Use a meter and leads rated CAT III 600 V DC or higher."],
  flow="pv-overvolt", keywords="overvoltage pv voltage high voc cold pv1 pv2")

F("sc-pvrev", ["sc"], "PV1Reverse / PV2Reverse", "protection", "PV reverse connection",
  definition="PV module is connected inversely.", causes=["PV positive and negative are connected inversely."],
  steps=["Check whether positive and negative are connected inversely.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 42, SC_TBL), quick=["Meter each string for polarity", "Correct reversed string"],
  cautions=["A reversed string in a parallel group can carry current even with the DC switch OFF. Check current with a clamp before opening any fuse holder."],
  keywords="reverse polarity backwards pv1 pv2")

F("sc-gfci", ["sc"], "GFCI.Err", "protection", "System leakage current too high",
  definition="System leakage current is too high.",
  causes=["Excessive parasitic capacitance on PV modules due to environmental factors.", "Grounding is abnormal.", "Fault inside the inverter."],
  steps=["Observe for 10 minutes to see whether the alarm clears automatically.",
         "Detect whether the electrical connection is abnormal.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 42, SC_TBL), quick=["Wait 10 min", "Inspect wiring / grounding", "Isolate strings (guide)"],
  why="Wet modules have higher capacitance to the frame, so normal leakage current rises after rain or heavy dew. A trip that only happens when wet and clears when dry is often environmental. A trip in dry weather points to a real fault.",
  flow="ground-fault", keywords="ground fault leakage gfci gfdi", related=["sc-iso"])

F("sc-iso", ["sc"], "IsolationErr", "protection", "Insulation impedance out of range",
  definition="Insulation impedance of PV positive to ground or PV negative to ground exceeds the specified range.",
  causes=["Air humidity is high."],
  steps=["Observe for 10 minutes to see whether the alarm clears automatically.",
         "Check the insulation of the PV system.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 43, SC_TBL), quick=["Wait 10 min", "Check PV insulation", "Isolate strings (guide)"],
  why="Measured before connection. Humidity is the manual's only listed cause, but a persistent trip in dry weather means a real insulation fault on a string.",
  flow="ground-fault", keywords="ground fault insulation isolation riso humidity moisture", related=["sc-gfci"])

F("sc-intprotect", ["sc"], "IntProtectA~Z", "protection", "Internal protection",
  definition="Internal protection of the inverter.", causes=["A protection procedure occurs inside the inverter."],
  steps=["Observe for 10 minutes to see whether the alarm clears automatically.", "Contact after-sales service."],
  src=S("sc", SC_SEC, 43, SC_TBL), quick=["Wait 10 min", "Call CPS with the letter code"],
  keywords="internal protect")

F("sc-arc", ["sc"], "ARC Protect", "protection", "Arc fault",
  definition="An electric arc occurs in the circuit.",
  causes=["An electric arc occurs on the DC side.", "Fault with the ARC board."],
  steps=["Check whether the circuit is in good condition, including cable aging and animal gnawing. If no problem is found, restart the inverter to clear the ARC Protect alarm.",
         "Contact after-sales service."],
  src=S("sc", SC_SEC, 44, SC_TBL), quick=["Inspect DC cables, connectors, rodent damage", "Nothing found → restart to clear", "Call CPS"],
  cautions=["Do not clear an arc fault repeatedly without finding the cause - a real series arc is a fire risk."],
  flow="arc", keywords="arc afci arcing burning connector rodent")

F("sc-arcboard", ["sc"], "ARC Board Error", "protection", "Arc board self-check failed",
  definition="Self-checking of the ARC board fails.",
  causes=["Communication error between the ARC board and the inverter.", "ARC board abnormal."],
  steps=["Check whether the ARC board communication cable is normal. Turn off the power supply and restart the inverter to see whether the alarm clears.",
         "Contact after-sales service."],
  src=S("sc", SC_SEC, 44, SC_TBL), quick=["Check arc-board comm cable", "Power-cycle", "Call CPS"],
  why="Per the manual, ARC Board Error does not interfere with normal operation of this model.",
  keywords="arc board afci")

F("sc-intfault", ["sc"], "IntFaultA~O", "fault", "Internal fault",
  definition="Internal fault of the inverter.", causes=["Fault occurs inside the inverter."],
  steps=["The inverter can be forced to restart once if required by operation and if it is confirmed there is no other problem.",
         "Contact after-sales service."],
  src=S("sc", SC_SEC, 44, SC_TBL), quick=["One forced restart allowed", "Call CPS with the letter code"],
  keywords="internal fault hardware")

# ---- FlexOM
F("fx-nodevices", ["flexom"], "No devices found", "gateway", "Scan finds no Modbus devices",
  steps=["Check that the gateway status is \"Online.\" If offline, the gateway is not getting an Internet connection.",
         "Ensure that the RS485 cable is wired correctly.",
         "If the RS485 length is longer than 3281 ft (1000 m), ensure the DIP switch in the last inverter is turned ON.",
         "Scan again; if still no devices appear, contact CPS Customer Service."],
  src=S("flexom", "4.5 Troubleshooting", 38),
  quick=["Gateway Online?", "RS485 A/B wiring & daisy-chain", "Unique IDs, same baud (9600)", "Termination on last inverter", "Rescan"],
  why="Every inverter needs a unique Modbus ID within the scan range (default 1-32), and every device must share the same baud rate. On SCA inverters termination is switch S1 on the comm board: ON at the last inverter only (SCA manual p.62).",
  flow="rs485", keywords="flexom gateway modbus rs485 scan no devices monitoring offline communication")

F("fx-offline", ["flexom"], "Gateway Offline", "gateway", "Gateway not reaching the CPS portal",
  steps=["Ethernet: any LAN firewall ports must be opened both ways - TCP 1884 with destination 47.254.52.209 (mqtt.chintpowersystems.com).",
         "Ethernet default is DHCP; disable it in Internet Settings to enter a static IP if required.",
         "4G: confirm the antenna is installed; the gateway auto-selects the strongest carrier."],
  src=S("flexom", "2.5 Internet Interfaces", 15),
  quick=["Read the IP Acknowledge LED", "Off → no LAN/4G link", "Blinking → open TCP 1884 to mqtt.chintpowersystems.com"],
  flow="rs485", keywords="flexom offline internet ethernet 4g firewall portal mqtt port 1884")

F("fx-led", ["flexom"], "Gateway LEDs", "gateway", "FlexOM LED indicator meanings",
  steps=["App Connect - Off: BLE hardware error · Blinking: no active connection · On: phone connected.",
         "RS485 Device - Off: found nothing · On: some devices found.",
         "IP Acknowledge - Off: unable to connect to LAN router or 4G base station · Blinking: connected to router/base station but not yet to the target server · On: connected to the target server."],
  src=S("flexom", "5 LED Indicators", 39),
  quick=["App Connect: phone link (BLE)", "RS485 Device: off = nothing found", "IP Ack: off = no network · blink = no server · on = OK"],
  keywords="flexom led light blinking bluetooth ble")

# ---------------------------------------------------------------- flows
FLOWS = []


def FLOW(id, title, models, summary, src, start, nodes, icon="route", category="troubleshoot"):
    # category: safety | troubleshoot | commission
    FLOWS.append({"id": id, "title": title, "models": models, "summary": summary,
                  "src": src, "start": start, "nodes": nodes, "icon": icon, "category": category})


def ask(text, options, detail="", warn="", expect="", page=None, doc=None):
    return {"kind": "ask", "text": text, "detail": detail, "warn": warn, "expect": expect,
            "options": [{"label": l, "to": t} for l, t in options], "page": page, "doc": doc}


def do(text, to, detail="", warn="", expect="", page=None, label="Done - next", doc=None):
    return {"kind": "do", "text": text, "detail": detail, "warn": warn, "expect": expect,
            "options": [{"label": label, "to": to}], "page": page, "doc": doc}


def end(text, result, detail="", warn="", page=None, link=None, doc=None):
    # result: ok | fix | replace | service | danger | wait
    return {"kind": "end", "text": text, "result": result, "detail": detail, "warn": warn,
            "options": [], "page": page, "link": link, "doc": doc}


FLOW("safe-shutdown", "Safe shutdown under a fault", ["sca", "sc"],
     "CPS procedure for isolating an inverter that has faulted - before you open anything.",
     S("sca", "1 Important Safety Instructions", 8), "s1", {
         "s1": ask("Is it safe to approach the inverter?",
                   [("Yes - no smoke, fire or burning smell", "s2"), ("No", "unsafe")],
                   detail="Look and smell before you touch: smoke, scorching, melted plastic, or an active alarm buzzer with visible damage all mean stop.", page=8),
         "unsafe": end("Do not access the inverter.", "danger",
                       detail="Notify someone else and start the site emergency plan. If smoke or fire exists, get a fire extinguisher. If fire has escaped the inverter enclosure, call 911 immediately.", page=8),
         "s2": do("Read and record the fault code(s) on the LCD.", "s3",
                  detail="Main menu → History Record → Current Error. Photograph the screen; codes clear on restart.", page=8),
         "s3": do("Turn OFF the inverter from the LCD keypad (or remotely).", "s4",
                  detail="SCA: Main Menu → POWER ON/OFF → OFF. SC14/20: 4 Setting (password ↑→↓←) → 1 ON/OFF → OFF.", page=8),
         "s4": do("Turn OFF the AC feed breaker, then the inverter AC switch.", "s5", page=8),
         "s5": ask("Can you read the DC MPPT currents on the LCD?",
                   [("Yes", "s6"), ("No", "s8")], page=8),
         "s6": ask("Is each MPPT current below 30 A (or irradiance obviously low)?",
                   [("Yes - below 30 A", "s7"), ("No - 30 A or more", "s9")],
                   expect="< 30 A per MPPT", page=8,
                   detail="The DC switch is load-rated, but CPS limits switching under fault conditions to below 30 A."),
         "s7": do("Turn OFF the DC switch.", "s7b", page=8),
         "s7b": ask("Did turning OFF the DC switch cause smoke?",
                    [("No", "done"), ("Yes", "smoke")], page=8),
         "smoke": end("If safe, turn the DC switch back ON and wait for low irradiance.", "wait",
                      detail="Wait until about 30 minutes before sunset, when array current is low, before continuing.", page=8),
         "s8": ask("Is there fire, smoke, or voltage (AC or DC) to ground present on the enclosure?",
                   [("None present", "s9"), ("Yes", "unsafe")], page=8,
                   warn="Verify with a meter rated for the voltage - do not assume."),
         "s9": do("With PPE, open the wire-box and measure the DC current on each string.", "s10",
                  detail="Use a DC clamp meter on each string conductor.", page=8,
                  warn="Arc-rated PPE appropriate to the site's hazard analysis."),
         "s10": do("Open the fuse holder of every string reading ≈ 0 A. Leave any string above 0.25 A closed.", "s11",
                   expect="Open only if ≤ 0.25 A", page=8,
                   warn="Never open a fuse holder under load - it is not a load-break device."),
         "s11": ask("With all possible fuses open, is the total MPPT current below 30 A?",
                    [("Yes", "s7"), ("No", "lowsun")], expect="< 30 A", page=8),
         "lowsun": end("Leave the DC switch ON. Wait for low irradiance and repeat.", "wait",
                       detail="Return about 30 minutes before sunset when current is low.", page=8),
         "done": end("Inverter isolated.", "ok",
                     detail="Wait at least 5 minutes (SCA) / 10 minutes (SC14/20) before opening covers. Verify absence of voltage, then continue with the fault-specific guide.", page=8),
     }, icon="shield", category="safety")

FLOW("ground-fault", "Ground fault - string isolation", ["sca", "sc"],
     "Find the string causing IsolationErr, GFCIErr or Fault0090 by adding strings back one at a time.",
     S("sca", "Table 7-5 / 7-7", 123), "g1", {
         "g1": do("Turn OFF the AC switch to disconnect from the grid.", "g2", page=123,
                  detail="If the inverter is producing or showing high MPPT current, run the 'Safe shutdown under a fault' guide first."),
         "g2": do("Open the fuse holders to isolate every PV string.", "g3", page=123,
                  warn="Open a fuse holder only when its string reads ≈ 0 A on a clamp meter."),
         "g3": do("Test each string with a string test set or meter.", "g4", page=123,
                  detail="Check Voc, polarity, and PV+ to ground / PV− to ground on each string. Background (not from manual): on a healthy floating string both readings drift or bleed off; a solid, steady voltage to ground on one side suggests a fault, and its value hints at the location along the string. An insulation-resistance test with the string fully isolated from the inverter gives a definite answer."),
         "g4": ask("Did any string clearly fail the test?",
                   [("Yes - found a bad string", "found"), ("No / not sure", "g5")]),
         "g5": do("Close ONE string's fuse holder, turn the AC switch ON, and start the inverter.", "g6", page=123),
         "g6": ask("Does the alarm come back?",
                   [("Yes - alarm returned", "found"), ("No - running normally", "g7")],
                   detail="IsolationErr is checked at start-up before connection. GFCIErr / Fault0090 may take some production time to appear."),
         "g7": ask("Any strings left to add?", [("Yes", "g8"), ("No - all strings in", "clear")]),
         "g8": do("Turn the AC switch OFF, close the NEXT string's fuse holder, turn AC ON and restart.", "g6", page=123),
         "found": end("Faulted string identified - trace it back for leakage to earth ground.", "fix",
                      detail="Check homeruns in conduit for pinched or cut insulation, wet connectors and junction boxes, damaged module back-sheets, and wire-management rub points on racking.", page=123),
         "clear": end("All strings in with no alarm - likely intermittent or moisture related.", "wait",
                      detail="Re-check in wet conditions. For IsolationErr the manual allows adjusting 'ISOResist' (ISOProtection, default 100 kΩ) in the hidden menu - confirm with CPS before changing protection settings.", page=123),
     }, icon="ground")

FLOW("grid", "Grid voltage / frequency fault", ["sca", "sc"],
     "GRID LED blinking, GridV.OutLim or GridF.OutLim.",
     S("sca", "Table 7-1 / 7-4", 119), "r1", {
         "r1": do("Note the grid voltage and frequency the inverter shows on the LCD.", "r2",
                  detail="SCA: Main menu → Measurement Data. SC14/20: 1 OP.Info (Uab, Ubc, Uca, Freq).", page=119),
         "r2": ask("Measure line-to-line voltage on all three phases at the utility side of the inverter's AC disconnect. All within range?",
                   [("Yes - all in range", "r3"), ("No - high, low, or missing phase", "utility")],
                   expect="SCA / SC20: 422-528 Vac (480 nom) · SC14: 183-228 Vac (208 nom)",
                   detail="The range can be narrower depending on the grid standard selected (IEEE 1547-2018, Rule 21, ISO-NE…).",
                   warn="Live measurement on 480 V - CAT III/IV meter and arc-rated PPE."),
         "r3": ask("Is the frequency within range?",
                   [("Yes", "r4"), ("No", "utility")],
                   expect="SCA: 57-63 Hz · SC14/20: 59.3-60.5 Hz (per grid standard)"),
         "r4": do("Turn off the external AC breaker and the DC switch. Inspect the AC terminations.", "r5",
                  detail="Look for loose, burnt or corroded lugs, a wrong phase landing, and a damaged neutral or ground. Re-torque to spec.", page=119),
         "r5": do("Restore DC then AC and restart the inverter.", "r6"),
         "r6": ask("Did the fault clear?",
                   [("Yes", "ok"), ("No", "r7")],
                   detail="After a grid fault the inverter waits the power-on delay (default 300 s) before reconnecting."),
         "r7": ask("Does the LCD voltage differ from your meter by more than about 1%?",
                   [("Yes - LCD reading is off", "service"), ("No - readings agree", "utility")],
                   expect="Inverter voltage tolerance ±1%"),
         "utility": end("Problem is upstream of the inverter.", "fix",
                        detail="Check upstream fuses and breakers, transformer taps, and voltage at the service. Contact the utility if service voltage is out of tolerance. The inverter reconnects automatically once the grid is normal."),
         "service": end("Inverter voltage sensing doesn't match the meter - contact CPS service.", "service",
                        detail="Have model, serial number and firmware versions ready (Main menu → Device Information)."),
         "ok": end("Grid fault cleared - inverter back online.", "ok"),
     }, icon="grid")

FLOW("ext-fan", "External fan test", ["sca"],
     "CPS diagnostic for ExtFanErr: fan, fan driver, or sensing circuit?",
     S("sca", "Table 7-2", 120), "f0", {
         "f0": do("Observe 5 minutes, check fan blades for debris, then reboot via the external AC disconnect.", "f1",
                  detail="Table 7-3 first-response steps. Clean the air vent grate with a soft brush or vacuum (p.128).", page=121),
         "f1": ask("Did the error clear?", [("Yes", "ok"), ("No", "f2")]),
         "f2": ask("With output power above 50% of rated, are the external fans spinning?",
                   [("Yes - spinning", "sense"), ("No - not spinning", "f3")],
                   detail="The CPS test is defined at > 50% output, when the fans should be commanded on.", page=120),
         "f3": do("Remove the 6 bolts holding the two external fans and open the white snap-on wire connector.", "f4", page=120,
                  warn="Inverter is energized for this test. Keep hands and probes clear of the fan blades."),
         "f4": ask("Measure DC voltage between the pins on the RED and BLACK wires (inverter-side). Above 6 VDC?",
                   [("Above 6 VDC", "fan"), ("Below 6 VDC", "driver")], expect="> 6 VDC = drive present", page=120),
         "fan": end("Drive voltage present - replace the fan.", "replace",
                    detail="Fan replacement (§8.1.3, p.128): No.2 Phillips; fan-to-tray screws 0.8-1 N·m (7.1-8.9 in-lb); fan tray to inverter 1.2 N·m (10.6 in-lb). Fasten the cable with ties.", page=128),
         "driver": end("No drive voltage - replace the inverter.", "replace", page=120),
         "sense": end("Fan runs but reports an error - sensing circuit fault. Replace the inverter.", "replace", page=120),
         "ok": end("Fan error cleared.", "ok"),
     }, icon="fan")

FLOW("spd", "Surge protection device check", ["sca"],
     "Warn0040 (DC SPD) or Warn0100 (AC SPD).", S("sca", "Table 7-2", 120), "p1", {
         "p1": do("Shut down and isolate the inverter, wait 5 minutes, then open the wire-box.", "p2",
                  warn="Follow the safe shutdown procedure if the inverter is faulted."),
         "p2": ask("What color is the SPD module indicator window?",
                   [("Red", "replace"), ("Green", "p3")], page=120),
         "p3": do("Remove and reinstall the SPD module in its socket.", "p4", page=120),
         "p4": ask("Restart. Is the warning cleared?", [("Yes", "ok"), ("No", "service")]),
         "replace": end("SPD module has reached end of life - replace the module.", "replace",
                        detail="Order the matching DC or AC module for the wire-box. Consider why it failed (lightning, grid surge) and inspect the other SPD.", page=120),
         "service": end("Contact CPS post-sales service.", "service", page=120),
         "ok": end("SPD warning cleared.", "ok"),
     }, icon="bolt")

FLOW("pv-overvolt", "PV over-voltage", ["sca", "sc"],
     "PVxVoltOver - meter vs display, then string length.", S("sca", "Table 7-5", 124), "v1", {
         "v1": do("Measure voltage at the DC input terminals in the wiring box. Note the LCD Measurement Data value for the same MPPT.", "v2",
                  warn="Meter and leads rated CAT III 1000 V DC (SCA) / 600 V DC (SC14/20) minimum.", page=124),
         "v2": ask("Is the LCD reading within 2% of your meter?",
                   [("Yes - within 2%", "v3"), ("No - more than 2% off", "replace")], expect="± 2%", page=124),
         "v3": ask("Is open-circuit string voltage at or near the inverter maximum?",
                   [("Yes", "strings"), ("No - well below", "intermittent")],
                   expect="SCA / SCA23-28: < 1000 Vdc · SC14/20: < 600 Vdc"),
         "strings": end("String is too long for the site's coldest conditions - reduce modules per string.", "fix",
                        detail="Manual: adjust the number of panels in the string. Background: Voc climbs as module temperature drops, so size against the record-low site temperature.", page=124),
         "intermittent": end("Voltage OK now - over-voltage likely occurred at a cold, bright start-up.", "wait",
                             detail="Review string sizing against record-low temperature and module Voc temperature coefficient. If sizing is fine and trips continue, contact CPS."),
         "replace": end("Inverter voltage measurement is out of tolerance - replace the inverter.", "replace", page=124),
     }, icon="volt")

FLOW("arc", "Arc fault", ["sca", "sc"],
     "ARC Protect / Arcboard Err - inspect, clear, self-test.", S("sca", "Table 7-6 & §6.2.2", 124), "a1", {
         "a1": do("Isolate the array and inspect the DC circuits.", "a2",
                  detail="Look at MC4 connectors (melted or discolored housings, partially mated), fuse-holder contacts, terminal screws, cable aging, and rodent damage.",
                  warn="A real series arc is a fire hazard - follow the safe shutdown guide."),
         "a2": ask("Did you find damage?", [("Yes", "a3"), ("No", "a4")]),
         "a3": do("Repair the damaged connection (de-energized).", "a4"),
         "a4": do("Check that the logic connector to the Arc board is secure.", "a5", page=124),
         "a5": do("Clear the latched fault: Settings → Control Command → ARC Clear.", "a6",
                  detail="SCA: password 1111. Result shows 'Succeed' or 'Failed'. SC14/20: restart the inverter to clear (manual p.44).",
                  page=84),
         "a6": do("Run the arc self-test: Settings → Control Command → ARC Detect.", "a7",
                  detail="The inverter stops producing during the test.", page=84),
         "a7": ask("Does the alarm re-occur?", [("No", "ok"), ("Yes", "service")]),
         "service": end("Contact CPS service to replace the arc board or wiring box.", "service", page=124),
         "ok": end("Arc fault cleared. Monitor for recurrence.", "ok"),
     }, icon="arc")

FLOW("no-power", "No power / blank display", ["sca", "sc", "sca2328"],
     "POWER LED and LCD both dark.", S("sca", "Table 7-1", 119), "n1", {
         "n1": ask("Is there reasonable sunlight on the array right now?",
                   [("Yes", "n2"), ("No - dusk, night, heavy overcast or snow", "night")]),
         "night": end("Normal - the inverter sleeps when PV is below its start-up threshold.", "ok",
                      detail="Start-up: SCA36-60 330 V / 80 W · SC14/20 300 V / 100 W · SCA23/28 330 V / 300 W."),
         "n2": do("Turn off the external AC breaker and switch the DC switch OFF.", "n3", page=119),
         "n3": ask("Measure PV voltage and polarity at each MPPT's DC input. What do you see?",
                   [("Normal voltage & correct polarity", "n5"), ("Low or zero voltage", "n4"),
                    ("Reversed polarity", "reverse")],
                   expect="Above start-up voltage (SCA 330 V · SC 300 V)", page=119),
         "n4": end("No PV reaching the inverter - check upstream.", "fix",
                   detail="Open string fuses, open DC disconnects or combiners, and broken homeruns. RSD wire-box: if the modules read about 0.6-0.7 V each, the MLPE is in rapid shutdown because the PLC transmitter has no AC 'keep-alive' (AC must be on) - see p.69.",
                   page=69),
         "reverse": end("Reversed string - correct polarity before energizing.", "fix",
                        warn="Check current with a clamp before opening any fuse holder."),
         "n5": do("Turn the DC switch ON, then the AC breaker ON.", "n6"),
         "n6": ask("Does the LCD light up and show 'sys checking'?", [("Yes", "ok"), ("No", "service")]),
         "ok": end("Inverter powered - follow any code that appears.", "ok"),
         "service": end("PV is present but the inverter won't power up - contact CPS service.", "service"),
     }, icon="power")

FLOW("restart", "Restart & replace decision", ["sca"],
     "Standard CPS response for internal Protect / Fault codes.", S("sca", "Tables 7-4 to 7-7", 122), "i1", {
         "i1": do("Record the code and time (History Record → Current Error).", "i2"),
         "i2": do("Turn BOTH the AC and DC switches OFF.", "i3"),
         "i3": ask("Which code group?",
                   [("Fault0020 / 0100 / 0130 / 0150", "w5"), ("Any other Protect / Fault code", "w1")],
                   detail="Table 7-7 calls for a 5-minute wait on these four hardware faults; the rest use 1 minute."),
         "w5": do("Wait 5 minutes for all energy to discharge.", "i4", expect="5 min", page=125),
         "w1": do("Wait 1 minute for all energy to discharge.", "i4", expect="1 min", page=122),
         "i4": do("Turn both switches ON and watch the start-up.", "i5"),
         "i5": ask("Did the fault clear?", [("Yes", "ok"), ("No", "replace")]),
         "replace": end("Inverter cannot clear the fault - replace per CPS (call service first).", "replace",
                        detail="Have model, serial number and firmware versions ready (Device Information). Settings → Control Command → Force Restart can be used once, for IntFault0010~0150 codes only (p.83)."),
         "ok": end("Fault cleared - log it and monitor for repeats.", "ok"),
     }, icon="restart")

FLOW("overtemp", "Over-temperature", ["sca", "sc"],
     "TempOver - environment, airflow, fans.", S("sca", "Table 7-4", 122), "t1", {
         "t1": ask("Is ambient temperature within the operating range?",
                   [("Yes", "t2"), ("No - above range", "hot")],
                   expect="SCA: -30 to +60 °C (derate from 45 °C) · SC: -25 to +60 °C (derate from 50 °C)", page=122),
         "hot": end("Ambient is above range - the inverter is protecting itself.", "wait",
                    detail="Observe; it restarts as it cools. For recurring sun-exposed installs, the SSC shade cover is the CPS accessory for this."),
         "t2": ask("Is the air inlet / vent grate blocked or dirty?", [("Yes", "clean"), ("No", "t3")], page=122),
         "clean": do("Clean the grate with a soft brush or vacuum.", "t3", page=128),
         "t3": ask("Are the external fans running and free of debris?", [("Yes", "t4"), ("No", "fans")], page=122),
         "fans": end("Fan problem - run the External fan test.", "fix", link="ext-fan"),
         "t4": ask("Is the location appropriate (clearances, no trapped hot air, not in direct afternoon sun)?",
                   [("Yes", "t5"), ("No", "site")], page=122),
         "site": end("Correct the installation conditions (clearances / shading).", "fix",
                     detail="See §3.2.3 Installation Space Requirement. The SSC shade cover is required for install angles of 75° or less."),
         "t5": ask("Observe 30 minutes. Did the alarm clear?", [("Yes", "ok"), ("No", "service")], page=122),
         "service": end("Contact CPS post-sales service.", "service"),
         "ok": end("Temperature back in range.", "ok"),
     }, icon="temp")

FLOW("rs485", "Monitoring / RS485 / FlexOM", ["flexom", "sca", "sc"],
     "Gateway offline or no inverters found on the daisy chain.", S("flexom", "4.5 Troubleshooting", 38), "m1", {
         "m1": ask("In CPS Connect Pro, is the gateway status Online?",
                   [("Online", "m3"), ("Offline", "m2")], page=38),
         "m2": ask("What is the IP Acknowledge LED doing?",
                   [("Off", "nonet"), ("Blinking", "firewall"), ("On", "m3")], page=39),
         "nonet": end("No link to a LAN router or 4G base station.", "fix",
                      detail="Ethernet: check cable, switch port, and DHCP (default) or static settings in Internet Settings. 4G: check the antenna install and signal.", page=39),
         "firewall": end("Router reached but not the CPS server - open the firewall.", "fix",
                         detail="Allow TCP 1884 both ways to 47.254.52.209 (mqtt.chintpowersystems.com).", page=15),
         "m3": do("Verify RS485 wiring: consistent A+/B− polarity end to end, daisy-chain only (no star), shield/GND carried through.", "m4",
                  detail="SCA comm board: P7 = communication input, P9 = output (RS485+, RS485−, COM). CPS recommends shielded twisted pair (CAT5e or Belden 3106A).", page=38),
         "m4": ask("Does every inverter have a unique Modbus address, and do all devices use the same baud rate?",
                   [("Yes", "m5"), ("No / not sure", "ids")],
                   expect="Gateway default 9600 baud · scan range 1-32"),
         "ids": do("Set unique addresses on each inverter's LCD and match baud rates.", "m5"),
         "m5": ask("Is termination ON at the last inverter only?",
                   [("Yes", "m6"), ("No", "term")],
                   detail="SCA: comm-board switch S1 ON = 120 Ω termination enabled; all other inverters OFF (SCA manual p.62). The FlexOM manual calls this out specifically for runs over 3281 ft / 1000 m."),
         "term": do("Set S1 ON at the last inverter in the chain and OFF everywhere else.", "m6", page=62, doc="sca"),
         "m6": ask("Rescan (Device Settings). Are the devices found?",
                   [("Yes", "ok"), ("No", "service")], detail="RS485 Device LED on = some devices found.", page=38),
         "service": end("Still no devices - contact CPS Customer Service.", "service", page=38),
         "ok": end("Devices online - complete activation (site name, time zone) and Save.", "ok", page=37),
     }, icon="network")

# ================================================================ SOLAREDGE + COMMISSIONING + COMMS
# Sources are SolarEdge public documents (URLs in DOCS). Text is condensed / paraphrased.

KC = "https://knowledge-center.solaredge.com/sites/kc/files/"
DOCS.update({
    "se_hd": {"title": "Single Phase Inverter with HD-Wave Technology, SetApp, North America - Installation Guide",
              "short": "SE HD-Wave NA guide", "rev": "MAN-01-00541 v1.4 (Aug 2020)", "brand": "se", "pdf_offset": 0,
              "url": KC + "se_hd_wave_inverter_installation_guide_na.pdf"},
    "se_hd_err": {"title": "HD-Wave Installation Guide - Appendix A: Errors and Troubleshooting",
                  "short": "SE HD-Wave error table", "rev": "MAN-01-250 v1.2", "brand": "se", "pdf_offset": 0,
                  "url": "https://8979728.fs1.hubspotusercontent-na1.net/hubfs/8979728/RoSE/Appendix%20A.pdf"},
    "se_add": {"title": "Troubleshooting SolarEdge Systems - Addendum (North America)",
               "short": "SE error addendum (NA)", "rev": "MAN-01-00332 v1.1", "brand": "se", "pdf_offset": 0,
               "url": "https://ressupply.com/documents/solaredge/SE3000H-SE11400H-US000BNX4_Installation_Addendum.pdf"},
    "se_syn": {"title": "Three Phase Inverter with Synergy Technology for North America - Installation Guide",
               "short": "SE Synergy NA guide", "rev": "v1.8 (Mar 2025)", "brand": "se", "pdf_offset": 0,
               "url": KC + "se-commercial-3ph-inverter-synergy-installation-guide-nam.pdf"},
    "se_iso": {"title": "SolarEdge Isolation Fault Troubleshooting - Application Note",
               "short": "SE isolation app note", "rev": "v1.10 (Oct 2024)", "brand": "se", "pdf_offset": 0,
               "file": "application_note_isolation_fault_troubleshooting.pdf",
               "url": KC + "application_note_isolation_fault_troubleshooting.pdf"},
    "se_rsd": {"title": "Rapid Shutdown Error Troubleshooting Guide (NAM)", "short": "SE RSD guide",
               "rev": "v2.0 (Nov 2023)", "brand": "se", "pdf_offset": 0,
               "url": KC + "se-rapid-shutdown-error-troubleshooting-guide-nam.pdf"},
    "se_eth": {"title": "Ethernet Communications Troubleshooting Guide - Application Note (NAM)",
               "short": "SE Ethernet guide", "rev": "v2.0 (Nov 2023)", "brand": "se", "pdf_offset": 0,
               "url": KC + "se-ethernet-communications-troubleshooting-guide-application-note-nam.pdf"},
    "se_opt": {"title": "Power Optimizer and String Troubleshooting Guide - North America",
               "short": "SE optimizer guide", "rev": "v1.0 (Aug 2024)", "brand": "se", "pdf_offset": 0,
               "url": KC + "se-power-optimizer-and-string-troubleshooting-guide-application-note-nam.pdf"},
    "se_sunspec": {"title": "SolarEdge Inverters - SunSpec Logging - Technical Note", "short": "SE SunSpec note",
                   "rev": "v3.2 (Jun 2025)", "brand": "se", "pdf_offset": 0,
                   "url": KC + "sunspec-implementation-technical-note.pdf"},
    "se_comm": {"title": "Communication Options - Installation Guide (LCD-generation inverters)",
                "short": "SE comm options guide", "rev": "v1.4 (Nov 2023)", "brand": "se", "pdf_offset": 0,
                "url": KC + "solaredge-communication_options_application_note_v2_250_and_above.pdf"},
    "se_ds3": {"title": "Three Phase Commercial Inverter (USA) SE10KUS/SE17.3KUS/SE30KUS/SE40KUS - Datasheet",
               "short": "SE 3-phase datasheet", "rev": "DS-000246-NAM (Jan 2025)", "brand": "se", "pdf_offset": 0,
               "url": "https://krannich-solar.com/fileadmin/user_upload/US/Datasheets/Inverters/SolarEdge/se-three-phase-commercial-inverter-made-in-the-usa-datasheet-na.pdf"},
    "se_dssyn": {"title": "Three Phase Inverter with Synergy Technology (NA) - Datasheets (208 V & 277/480 V)",
                 "short": "SE Synergy datasheets", "rev": "SE50KUS / SE66.6-120KUS", "brand": "se", "pdf_offset": 0,
                 "url": "https://krannich-solar.com/fileadmin/user_upload/US/Datasheets/Inverters/SolarEdge/se-three-phase-inverter-with-synergy-technology-made-in-the-usa-datasheet-na.pdf"},
    "se_api": {"title": "SolarEdge Monitoring API - usage limits as documented by integrators",
               "short": "SE Monitoring API", "rev": "checked Nov 2026", "brand": "se", "pdf_offset": 0,
               "url": "https://www.home-assistant.io/integrations/solaredge"},
})

MODELS += [
    {"id": "se1", "brand": "se", "name": "SolarEdge HD-Wave single phase (SE3000H-US - SE11400H-US)",
     "short": "SE HD-Wave 1Φ", "doc": "se_hd", "has_faults": True,
     "specs": [
         ["Models", "SE3000H, SE3800H, SE5000H, SE6000H, SE7600H, SE10000H, SE11400H (-US)"],
         ["AC voltage range", "211-240-264 Vac (all) · 183-208-229 Vac (SE3800H, SE6000H, SE11400H at 208 V)"],
         ["Frequency range", "59.3-60-60.5 Hz"],
         ["Max DC input voltage", "480 Vdc"],
         ["Nominal DC input voltage", "380 Vdc (208 V) / 400 Vdc (240 V)"],
         ["Max input short-circuit current", "45 Adc"],
         ["Optimizer safety voltage", "≈1 V per optimizer with inverter OFF (0.9-1.1 V acceptable)"],
         ["Isolation error threshold", "< 600 kΩ total (single phase)"],
         ["Communication", "Ethernet (≤100 m), 2× RS485 (≤1 km, 32 nodes), Wi-Fi (antenna), cellular plug-in, Home Network"],
         ["Monitoring server (SetApp units)", "prodfqdn.solaredge.com · TCP 443 outbound"],
         ["Safe to open", "Switch to 0 (OFF), wait ≥ 5 min until VDC < 30 V (SetApp Status), Safety Switch OFF, AC breaker OFF"],
         ["Setup tool", "SetApp (P/1/0 switch to P for 2 s opens the inverter Wi-Fi)"],
     ],
     "spec_note": "Sources: HD-Wave NA SetApp guide MAN-01-00541 v1.4 (specs & comms); isolation app note v1.8; optimizer guide v1.0; Ethernet guide v2.0.",
     "spec_src": {"doc": "se_hd", "sec": "Technical Specifications", "page": None}},
    {"id": "se3", "brand": "se", "name": "SolarEdge three phase with SetApp (SE10KUS - SE40KUS)",
     "short": "SE 3Φ 10-40kW", "doc": "se_ds3", "has_faults": True,
     "specs": [
         ["Current models (USA-made)", "SE10KUS, SE17.3KUS (120/208 V) · SE30KUS, SE40KUS (277/480 V)"],
         ["Earlier NA models", "SE9KUS, SE14.4KUS (208 V) · SE20KUS, SE33.3KUS (480 V)"],
         ["AC voltage, 208 V class", "L-L 183-208-229 V · L-N 105-120-132.5 V"],
         ["AC voltage, 480 V class", "L-L 422.5-480-529 V · L-N 244-277-305 V"],
         ["Frequency range", "59.3-60-60.5 Hz"],
         ["Max DC input voltage", "600 V (208 V models) · 1000 V (480 V models)"],
         ["DC inputs", "3 input pairs (fuseless) · max Isc 55 A"],
         ["Ground-fault detection", "GFDI threshold 1 A · isolation detection 167 kΩ sensitivity (datasheet)"],
         ["Isolation error threshold", "< 1 MΩ total (three phase, isolation app note)"],
         ["Communication", "2× RS485, Ethernet, cellular (optional) · Modbus TCP / SunSpec"],
         ["Arc fault / RSD", "UL 1699B arc fault built in · NEC 690.12 rapid shutdown with compatible optimizers"],
         ["Nominal VDC for isolation tests", "400 Vdc (208 V) · 850 Vdc (277/480 V)"],
     ],
     "spec_note": "Sources: datasheet DS-000246-NAM (Jan 2025); isolation app note v1.8. Earlier model list from the CEC equipment list and SolarEdge app notes.",
     "spec_src": {"doc": "se_ds3", "sec": "Datasheet", "page": None}},
    {"id": "sesyn", "brand": "se", "name": "SolarEdge Synergy three phase (SE43.2KUS - SE120KUS)",
     "short": "SE Synergy 43-120kW", "doc": "se_syn", "has_faults": True,
     "specs": [
         ["Models", "208 V: SE43.2KUS, SE50KUS · 277/480 V: SE66.6KUS, SE80KUS, SE100KUS, SE110KUS, SE120KUS"],
         ["Architecture", "One Synergy Manager + 2 or 3 Synergy Units (each unit is its own power stage)"],
         ["Max DC input voltage", "600 V (208 V models) · 1000 V (480 V models)"],
         ["Operating DC range", "SE50KUS: 370-600 V · SE120KUS (ground mount): 840-1000 V"],
         ["DC inputs", "Up to 9 or 12 strings on spring-clamp terminals; fuses needed above 3 strings per unit"],
         ["RS485", "Up to 31 followers · max 32 nodes · 1 km (3300 ft) · terminate SW1 on first & last device"],
         ["Communication", "Ethernet (CAT6), RS485-1, RS485-2, Wi-Fi (Wireless Gateway), cellular plug-in, PRI"],
         ["Monitoring firewall", "prodssl.solaredge.com · TCP 443"],
         ["Pairing check", "String V ≈ optimizers × rated safety V (1 ± 0.1 V per optimizer on standard models - confirm on the optimizer datasheet)"],
         ["Firmware upgrade", "LEDs alternate for up to 20 minutes"],
     ],
     "spec_note": "Sources: Synergy NA guide v1.8 (Mar 2025); Synergy datasheets (SE50KUS 208 V; SE80-120KUS 480 V).",
     "spec_src": {"doc": "se_syn", "sec": "Installation Guide", "page": None}},
]

SE_ALL = ["se1", "se3", "sesyn"]
SE_3P = ["se3", "sesyn"]


def W(doc, sec, table=""):
    """Citation for a web document (no page numbers)."""
    return {"doc": doc, "sec": sec, "table": table, "page": None}


SE_OFF = ("Shut down first: P/1/0 switch to 0, wait at least 5 min until SetApp shows VDC below 30 V, "
          "then Safety Switch / DCD OFF and AC breaker OFF.")

# ---------------- SolarEdge codes (1Φ = HD-Wave SetApp codes; 3Φ = three phase / Synergy codes)
F("se-iso", SE_ALL, "18x86 / 8x58", "protection", "Isolation fault (PV array leakage to ground)",
  alias="LCD units: 2x19 (1Φ) / 8x58 (3Φ)",
  definition="Checked every time the inverter enters operation. Trips when total isolation resistance is below 600 kΩ (single phase) or 1 MΩ (three phase).",
  causes=["Damaged conductor or connector insulation", "Moisture in connectors / junction boxes (often mornings)",
          "Faulty module or power optimizer"],
  steps=["Check 'Last Isolation Value' in the monitoring platform (Layout → right-click the inverter → Choose operations > Reset, then Info → General). Within 10% of the limit or below: troubleshoot on site; 10% or more above: wait for the fault to come back.",
         "Confirm the code: SetApp Status shows 18x86 (1Φ) / 8x58 (3Φ); the LCD shows 2x19 (1Φ) / 8x58 (3Φ).",
         "Connect strings one at a time to find the leaking string.",
         "Read RIso and the fault position %: SetApp Commissioning > Maintenance > Diagnostics > Isolation Status, or on the LCD (hold the light button, release within 5 s, Maintenance > Diagnostics > Isolation Status). 0% = DC+, 100% = DC-.",
         "Inside the string: optimizers × % ≈ position from DC+. Check connectors and wires there, then bypass the suspect optimizer with an MC4 extension and restart.",
         "If not found within ±1 position (1Φ) / ±2 (3Φ), the string may have several faults - use an insulation tester (see guide).",
         "Replace the faulty module/optimizer, then pair again."],
  src=S("se_iso", "Identify / Troubleshoot an isolation fault", 2),
  quick=["Check Last Isolation Value", "Isolation Status: RIso + %", "One string at a time", "Bypass suspect optimizer", "Replace, then re-pair"],
  why="Same physics as the CPS IsolationErr: the inverter measures DC+ and DC- to ground before connecting. SolarEdge adds a position estimate (%) so you can walk straight to the bad module.",
  cautions=[SE_OFF, "A ground fault can put hazardous voltage on normally grounded metal."],
  flow="se-iso", keywords="isolation riso ground fault leakage moisture 86 58 2x19 insulation megger")

F("se-rcd", SE_ALL, "18x7F / 8x2B", "protection", "Ground current - RCD (residual current trip)",
  alias="also 18x3D/18x3E (1Φ) · 8x2C, 8x39 (3Φ) · LCD 2xA, 2x25, 2x26",
  definition="Residual (ground) current surge while running, usually from an insulation failure.",
  steps=["Treat as a shock hazard - qualified technician only.",
         "Switch OFF, wait 5 minutes, disconnect AC and DC.",
         "Reconnect strings one at a time to find the faulty one; leave it disconnected.",
         "Repair the faulty string (certified installer), then contact SolarEdge support if it persists."],
  src=W("se_hd_err", "Appendix A", "Error codes"),
  quick=["OFF · wait 5 min", "Strings one at a time", "Leave faulty string out", "Repair / call SolarEdge"],
  flow="se-iso", keywords="rcd ground current residual gfci gfdi 7f 2b 39 ircd", related=["se-iso"])

F("se-vac-high", SE_ALL, "18x37 / 8x19-8x1B", "protection", "AC voltage too high",
  alias="1Φ: V-Line Max · 3Φ also 8x1F-8x21, 8x42-8x44",
  steps=["Verify the inverter's Country & Grid setting is correct.",
         "Turn inverters off and measure grid voltage at the inverter and at the service.",
         "Long AC runs: check voltage rise - a larger AC conductor may be needed.",
         "Ask the utility about high service voltage; change protection values only if the utility permits."],
  src=W("se_add", "Error code table"),
  quick=["Check Country & Grid", "Measure grid V (inverter OFF)", "Check AC wire size / voltage rise", "Call utility"],
  why="Voltage rise on the AC run adds to the utility voltage while the inverter exports - the inverter sees a higher voltage than your meter does at the panel with the inverter off.",
  flow="se-grid", keywords="ac voltage high vline max grid overvoltage 37 19 1a 1b")

F("se-vac-low", SE_ALL, "18x38 / 8x1C-8x1E", "protection", "AC voltage too low",
  alias="1Φ: V-Line Min · 3Φ also 8x22-8x24",
  steps=["Verify Country & Grid.", "Measure grid voltage on every line.",
         "Consult the utility; change protection values only if permitted."],
  src=W("se_add", "Error code table"), quick=["Check Country & Grid", "Measure every line", "Call utility"],
  flow="se-grid", keywords="ac voltage low vline min undervoltage 38 1c 1d 1e", related=["se-vac-high"])

F("se-freq", SE_ALL, "18x40-18x5F / 8x2E-8x33", "protection", "AC frequency out of range",
  alias="F-Line Max / Min",
  steps=["Verify Country & Grid.", "Check grid frequency stability (generator-fed or weak grids).",
         "Consult the utility; change protection values only if permitted."],
  src=W("se_hd_err", "Appendix A", "Error codes"), quick=["Check Country & Grid", "Check frequency source", "Call utility"],
  flow="se-grid", keywords="frequency hz fline grid")

F("se-island", SE_ALL, "18x60 / 18x62 / 8x36 / 8x38", "protection", "Islanding (grid lost)",
  steps=["The grid is down or disconnected. The inverter restarts by itself after the reconnection time once AC returns.",
         "If it persists with normal grid, check the AC breaker / disconnect and consult the utility."],
  src=W("se_add", "Error code table"), quick=["Check AC breaker / grid present", "Auto-restarts after reconnect delay"],
  flow="se-grid", keywords="islanding grid lost no ac anti-islanding 60 62 36 38")

F("se-temp", SE_ALL, "18x75 / 8x47", "protection", "Temperature too high",
  alias="3Φ also 8x77-8x79 · LCD 2x11",
  steps=["Check clearances around the inverter per the installation guide.", "Clean the heat-sink fins and remove obstructions.",
         "Three phase: check the fans (fan warnings 8x66-8x6F)."],
  src=W("se_add", "Error code table"), quick=["Clearances", "Clean heat sink", "Check fans (3Φ)"],
  keywords="temperature hot overtemp heat sink fan 75 47", related=["se-fan"])

F("se-fan", SE_3P, "8x66-8x6F (Warning 1-7)", "warning", "Fan failure warning (three phase)",
  steps=["Clean or replace the indicated fan (user-replaceable fans on current three phase models)."],
  src=W("se_add", "System warnings"), quick=["Clean or replace the fan"], keywords="fan warning cooling 66 6f", related=["se-temp"])

F("se-arc", SE_ALL, "18xC / 18xD", "protection", "Arc fault detected",
  alias="LCD units: 3x11, 2x96, 2x97 · self-test failed 2x98",
  steps=["Inspect DC wiring and connectors (MC4 seating, melted housings, loose terminals) before restarting.",
         "Follow SolarEdge's Inverter Arc Detection and Interruption procedure to clear the latched fault.",
         "If the arc self-test fails, contact SolarEdge support."],
  src=W("se_hd_err", "Appendix A", "Error codes"), quick=["Inspect DC connectors", "Clear per arc procedure", "Self-test fails → SolarEdge"],
  cautions=["A real series arc is a fire hazard - find the cause before clearing repeatedly."],
  keywords="arc afci arcing connector mc4 fire 18xc 18xd 3x11")

F("se-rsd", SE_ALL, "3x9B / 18xC7 / 8x18", "protection", "Rapid shutdown error",
  alias="18xC7 = RSD test failure (HD-Wave) · 8x18 = RSD test failure (three phase)",
  definition="The array must drop below 30 VDC within 30 s when shut down. The inverter flags an error if it sees more than 30 VDC while not producing.",
  steps=["Switch to 0 and wait at least 5 minutes; record the VDC SetApp settles at.",
         "Turn off the DCD switch, remove covers, look for debris / burn marks.",
         "Disconnect one string at a time and measure its open-air voltage.",
         "> 30 V on a string with < 28 optimizers: look for bad connections, a module wired without an optimizer, or an optimizer above 1.1 V.",
         "Batteries: check the battery isn't holding DC above 30 V with the inverter off.",
         "Record serials and voltages, then contact SolarEdge support."],
  src=W("se_rsd", "Related error codes"),
  quick=["OFF, wait 5 min, note VDC", "One string at a time", "> 30 V → find the >1.1 V optimizer / bare module", "Check battery"],
  why="Each optimizer outputs up to about 1.1 V in safe mode, so very long three phase strings (28+ optimizers) can exceed 30 V even when healthy.",
  flow="se-rsd", keywords="rapid shutdown rsd 9b c7 8x18 30v safety voltage")

F("se-country", SE_ALL, "3xB", "warning", "No country selected",
  steps=["SetApp: Commissioning > Country & Grid - select the correct grid, then Set Country & Grid."],
  src=W("se_hd_err", "Appendix A", "Error codes"), quick=["Set Country & Grid in SetApp"],
  flow="se-commission-1ph", keywords="country grid not selected 3xb commissioning")

F("se-meter", SE_ALL, "3x6E / 3x6D", "warning", "Meter communication / internal RGM error",
  steps=["3x6E: check the meter's RS485 wiring, termination and Modbus settings (see the meter installation guide).",
         "3x6D: check meter CT wiring and the connections to the communication board."],
  src=W("se_hd_err", "Appendix A", "Error codes"), quick=["Check meter RS485 + termination", "Check CTs (3x6D)"],
  flow="se-comm", keywords="meter rgm ct communication 6e 6d export limitation")

F("se-locked", SE_ALL, "3x6A", "warning", "Remotely locked / OFF-ON to reconnect",
  steps=["'OFF/ON to reconnect': cycle the P/1/0 switch to ON to resume production.",
         "'Remotely locked': contact the installer / site owner."],
  src=W("se_hd_err", "Appendix A", "Error codes"), quick=["Cycle switch to ON", "Locked → contact installer"],
  keywords="locked remote reconnect 6a")

F("se-vdc-high", SE_ALL, "18xAB / 8x34-8x37", "protection", "DC input voltage too high",
  alias="1Φ: Overvoltage Vin · 3Φ: DC Voltage Too High",
  steps=["Power off for 5 minutes and check that strings show the low safety voltage (≈1 V per optimizer).",
         "If not, find the string without safety voltage and follow the power optimizer troubleshooting.",
         "Check string voltages against the inverter maximum."],
  src=W("se_add", "Error code table"), quick=["OFF 5 min", "Check ≈1 V/optimizer", "Find bad string"],
  flow="se-opt", keywords="dc overvoltage vin string voltage high ab 34 35 37")

F("se-hw", SE_ALL, "3x2 / 3xF / 18xA6-AA", "fault", "Software / hardware / internal communication error",
  alias="includes RCD sensor 18xA9 / 8x5B, AC relay 8x59, temp sensor 18x85 / 8x57, DC injection 8x27-8x2A",
  steps=["Record the code(s) and the inverter serial number.", "Contact SolarEdge support - no field repair."],
  src=W("se_add", "Error code table"), quick=["Record code + SN", "Contact SolarEdge"],
  keywords="hardware software sw error hw relay rcd sensor dc injection 3x2 3xf a9 5b 59 85 57")

F("se-phase", SE_3P, "3xA / 8x4F", "warning", "Phase unbalance / wrong AC connection",
  alias="8x4F = Wrong AC connection",
  steps=["3xA Phase Unbalance: SetApp Power Control > Phase Balance > Disable (where allowed).",
         "8x4F Wrong AC connection: de-energize and swap L1/L2 or L2/L3."],
  src=W("se_add", "Error code table"), quick=["3xA: Phase Balance > Disable", "8x4F: swap L1/L2 or L2/L3"],
  keywords="phase unbalance rotation wrong ac connection 3xa 4f")

F("se-opt-sym", SE_ALL, "Optimizers not reporting", "led", "Optimizers not paired / not reporting / low string voltage",
  steps=["Remote: compare module and optimizer voltage with a neighbour in the Layout/Analysis tabs; re-pair from Layout (about 3 minutes, good sun); wait 24 h.",
         "On site: expect ≈1 V per optimizer in the open string (0.9-1.1 V each).",
         "0 V = outputs disconnected · low = optimizer/module not connected or reversed · high = extra optimizer or bare module in the string.",
         "Measure the suspect optimizer output (module connected) and the module itself to tell which failed."],
  src=W("se_opt", "Power optimizer troubleshooting"),
  quick=["Re-pair remotely, wait 24 h", "String ≈ 1 V × optimizers?", "Measure optimizer 0.9-1.1 V", "Then module Voc"],
  flow="se-opt", keywords="optimizer pairing not reporting p_ok string voltage 1v safety voltage low production")

F("se-nocomm", SE_ALL, "No S_OK / blue LED off", "gateway", "Inverter not communicating with the monitoring platform",
  steps=["SetApp > Monitoring Communication > tap the (i) info icon: fix the FIRST failed step (cable → IP → internet → DNS → monitoring server).",
         "Firewall: allow prodfqdn.solaredge.com TCP 443 (SetApp units) or prod.solaredge.com TCP 22222 (LCD units).",
         "RS485 followers: run Follower Detect on the leader and check the Follower List."],
  src=W("se_eth", "Status codes"), quick=["Monitoring Communication (i)", "Fix first failed step", "Whitelist server + port"],
  flow="se-comm", keywords="no communication s_ok server comm ethernet lan dhcp firewall blue led offline monitoring")

# ---------------- SolarEdge guides
FLOW("se-off", "SolarEdge safe shutdown", SE_ALL,
     "Bring optimizers to safety voltage and isolate before opening covers.", W("se_opt", "Safety precautions"), "z1", {
         "z1": do("Move the P/1/0 switch to 0 (OFF).", "z2",
                  detail="Optimizers drop to their safety output (≈1 V each) and export stops; control circuits stay powered."),
         "z2": ask("Has VDC (SetApp > Status, DC voltage) dropped to a safe level?",
                   [("Yes", "z3"), ("No - it stays high", "stuck")],
                   expect="Below 30 V before removing covers (optimizer guide) · LCD units show a message until < 50 V",
                   detail="Allow at least 5 minutes."),
         "stuck": end("DC is not discharging - possible optimizer or RSD fault.", "fix",
                      detail="Turn the DCD / Safety Switch OFF and verify with a meter. Then follow the Rapid shutdown error guide.",
                      link="se-rsd"),
         "z3": do("Turn the DCD / Safety Switch OFF and the AC breaker OFF. Power down any batteries per their manufacturer.", "z4",
                  warn="Never install hardware or Ethernet cable while AC is connected to the inverter."),
         "z4": end("Inverter isolated - verify absence of voltage, then work.", "ok"),
     }, icon="shield", category="safety")

FLOW("se-iso", "SolarEdge isolation fault", SE_ALL,
     "18x86 / 8x58 (LCD 2x19 / 8x58) - find the leaking string, then the module or optimizer.",
     S("se_iso", "Troubleshoot an isolation fault", 3), "i1", {
         "i1": ask("Monitoring platform → Layout → right-click the inverter → Choose operations > Reset, then Info → General → 'Last Isolation Value'. How close is it to the limit?",
                   [("Within 10% of the limit, or below", "i2"), ("10% or more above the limit", "wait")],
                   expect="Limit: 600 kΩ (single phase) · 1 MΩ (three phase)", page=2),
         "wait": end("Wait for the fault to recur and troubleshoot while it is active.", "wait", page=2,
                     detail="Faults caused by morning moisture often clear and come back. Troubleshoot as soon as the error shows."),
         "i2": do("Switch P/1/0 to 0 (keep a Safety Switch / DC isolator ON), wait for safe DC, then disconnect all strings.", "i3", page=3),
         "i3": do("Connect ONE string, switch to 1 (ON) and check VDC rises to nominal. Note whether the error returns.", "i4",
                  expect="Nominal VDC (NA): 350 V (1Φ) · 400 V (3Φ 208 V) · 850 V (3Φ 277/480 V)", page=4,
                  detail="Repeat one string at a time. If more than one string is faulty, check each separately."),
         "i4": ask("Did you identify the leaking string?", [("Yes - only that string connected", "i5"), ("No / several strings", "t1")], page=4),
         "i5": do("Read RIso and the fault position %: SetApp Commissioning > Maintenance > Diagnostics > Isolation Status. "
                  "On an LCD unit: hold the LCD light button, release within 5 s, then Maintenance > Diagnostics > Isolation Status.", "i6",
                  expect="0% = at DC+ · 100% = at DC- · position ≈ optimizers × %", page=4,
                  detail="Example: 15 optimizers × 55% = 8.25 → near module #8 counted from DC+. "
                         "The LCD method needs DSP1 firmware 1.210.693+ (1Φ) or 1.13.181+ (3Φ) - check the ID screen; upgrade by microSD if older."),
         "i6": ask("Any damaged connectors or DC wires between the suspect optimizer, its module and its neighbours?",
                   [("Yes - replaced them, fault gone", "fixed"), ("No, or the fault persists", "i7")], page=5),
         "i7": do("Disconnect the suspect optimizer, bridge the gap with an MC4 extension (male one end, female the other) and restart / pair.", "i8", page=5),
         "i8": ask("Does the fault clear with the suspect bypassed?", [("Yes", "m1"), ("No", "i9")], page=5),
         "i9": ask("Reconnect it and test the positions before and after it, one at a time. Found it?",
                   [("Yes", "m1"), ("No - not within ±1 (1Φ) / ±2 (3Φ)", "t1")], page=5,
                   detail="Not found inside the tolerance → the string may have more than one isolation fault."),
         "m1": do("Module or optimizer? Disconnect the module from the optimizer, turn the inverter OFF, connect the optimizer alone into the string, turn ON (pair if VDC isn't nominal).", "m2", page=6),
         "m2": ask("Result?", [("Fault cleared - module is bad", "mod"), ("Fault returned - optimizer is bad", "opt")], page=6),
         "mod": end("Repair or replace the module, then pair again.", "replace", page=6),
         "opt": end("Replace the optimizer, then pair again.", "replace", page=6),
         "fixed": end("Recheck the isolation status by turning the inverter ON. Fault gone → done.", "ok", page=5),
         "t1": do("Insulation tester: P/1/0 to 0 and wait for DC < 50 V (or 5 minutes), then disconnect every string DC cable at the inverter / Safety Switch.", "t2", page=7,
                  warn="If you can't see the panel or it shows a malfunction, wait at least 5 minutes for the input capacitors to discharge."),
         "t2": ask("Test each homerun (extension) cable, both ends disconnected: + probe on the conductor, - probe on ground. Reading?",
                   [("Below 200 MΩ", "hr"), ("200 MΩ or more", "t3")], expect="Pass ≥ 200 MΩ", page=7),
         "hr": end("Replace the faulty homerun cable.", "replace", page=7),
         "t3": ask("Test the string: confirm ≤ 50 V and ≤ 500 mA, put both connectors of the first or last optimizer on a branch cable, + probe on the branch cable, - probe on ground, 500 V test. Reading?",
                   [("Below the limit", "t4"), ("At or above the limit", "t_ok")],
                   expect="Limit: 600 kΩ (1Φ) · 1 MΩ (3Φ) · 1000 V test only with S-Series optimizers", page=7),
         "t_ok": end("This string isn't the leak. Repeat the string test on the other strings.", "fix", page=8),
         "t4": ask("Test each optimizer still on its module: disconnect it from the string, confirm ≤ 1 V and ≤ 500 mA, both output connectors on the branch cable, 500 V test. Reading?",
                   [("200 MΩ or more - this pair is good, test the next", "t4"), ("Below 200 MΩ", "t5")],
                   warn="Never connect the tester to just one optimizer connector or one DC cable - it can permanently damage the optimizer.",
                   expect="Pass ≥ 200 MΩ", page=8),
         "t5": ask("Separate them: disconnect the module, test the optimizer alone (both outputs on the branch cable, - probe on the optimizer frame), 500 V. Reading?",
                   [("200 MΩ or more → module likely faulty", "t6"), ("Below 200 MΩ → optimizer faulty", "t7")], page=9),
         "t6": end("Test the module per IEC 61215: shorted outputs to the tester's +, exposed metal to -. The note calls a typical 2 m² module faulty below 80 MΩ. Check the module maker's test requirements first.", "replace", page=9,
                   detail="Where two modules share one optimizer (commercial), test each module separately with their jumper removed. Pair again after any replacement. "
                          "Background (not from the note): IEC 61215 sets resistance × area ≥ 40 MΩ·m², which is about 20 MΩ for a 2 m² module - the note's 80 MΩ is stricter, so confirm a 20-80 MΩ reading with the module maker before condemning it."),
         "t7": end("Replace the optimizer, then test the module too in case both are faulty. Pair again afterwards.", "replace", page=9),
     }, icon="ground")

FLOW("se-opt", "SolarEdge optimizer & string check", SE_ALL,
     "Not reporting, not pairing, or wrong string voltage.", W("se_opt", "Optimizer & string troubleshooting"), "o0", {
         "o0": ask("What are you seeing?",
                   [("Optimizer(s) not reporting / low production", "r1"), ("Inverter not producing / string voltage wrong", "o1")]),
         "r1": do("Remote first: in Layout, compare the module and optimizer voltage with a working neighbour (Analysis tab). Then Layout → inverter → Choose Operation → Pair.", "r2",
                  detail="Pairing takes about 3 minutes. Do it in good sun - pairing at night or under heavy cloud can pair incorrectly. Wait 24 h before re-checking."),
         "r2": ask("After 24 hours, is it still not reporting / producing?", [("Fixed", "ok"), ("Still a problem", "o5")]),
         "o1": do("Switch to 0, wait ≥ 5 min until VDC < 30 V, DCD OFF, remove the DCD cover. Measure each string in open air.", "o2"),
         "o2": ask("String voltage vs number of optimizers?",
                   [("≈ 1 V per optimizer", "okstr"), ("0 V", "zero"), ("Above 0 but too low", "low"), ("Too high", "high")],
                   expect="≈ 1 V × optimizers (e.g. 10 optimizers ≈ 10 V) · parallel strings read like the longest string"),
         "zero": end("Optimizer outputs are disconnected - reconnect the string.", "fix"),
         "low": end("Optimizers or modules missing from the string, or polarity reversed.", "fix",
                    detail="Check every connection and polarity at junction / combiner boxes. Check the DCD fuse continuity."),
         "high": end("Extra optimizer, a module wired straight into the string, or an optimizer not in safety mode.", "fix",
                     detail="Disconnect the string and measure each optimizer to find the one not at ≈1 V. Record its serial and contact SolarEdge."),
         "okstr": end("String is healthy - check inverter error codes, design rules (Designer) and DCD fuses.", "wait"),
         "o5": do("On site: switch to 0, wait until VDC < 30 V, DCD OFF. Disconnect the suspect optimizer's outputs; measure them with the module still attached. Then measure the module alone.", "o6"),
         "o6": ask("Optimizer output reading?", [("0.9-1.1 V (acceptable)", "o7"), ("Outside 0.9-1.1 V", "rma")],
                   expect="0.9-1.1 VDC acceptable"),
         "o7": end("Optimizer OK - fix connections module↔optimizer↔string, or swap it with a neighbour. Reconnect, DCD ON, pair.", "fix",
                   detail="If its module reads lower than a verified neighbour, the module is the problem."),
         "rma": end("Optimizer faulty - submit the Power Optimizer Replacement Request to SolarEdge.", "service",
                    detail="Include: inverter SN, strings, modules per string, string VDC, faulty / new optimizer SN, module make/model, optimizer VDC, module VDC. Attach line diagrams if replacing 3+ optimizers."),
         "ok": end("Optimizer reporting again.", "ok"),
     }, icon="volt")

FLOW("se-rsd", "SolarEdge rapid shutdown error", SE_ALL,
     "3x9B / 18xC7 / 8x18 - array not dropping below 30 V.", W("se_rsd", "Troubleshooting procedure"), "q1", {
         "q1": do("Switch P/1/0 to 0 and wait at least 5 minutes. Record the VDC where SetApp stops draining.", "q2"),
         "q2": do("Turn the DCD switch OFF, remove inverter and DCD covers, look for debris, burn marks or damage (photograph it).", "q3"),
         "q3": ask("Remove one string at a time and measure its open-air voltage. Any string above 30 V?",
                   [("Yes", "q4"), ("No - all below 30 V", "q6")], expect="< 30 VDC per string"),
         "q4": ask("Does that string have fewer than 28 optimizers?", [("Yes", "q5"), ("No - 28 or more (three phase)", "long")]),
         "q5": end("Find the cause in that string.", "fix",
                   detail="Look for bad connections, an optimizer above 1.1 V in safe mode, or module/optimizer wiring errors. Record the optimizer serial and voltages and contact SolarEdge."),
         "long": end("Long three phase strings can exceed 30 V while healthy (up to 1.1 V each).", "service",
                     detail="Collect the single-line diagram, install date and location, then contact SolarEdge support."),
         "q6": ask("Is there a battery on site?", [("Yes", "q7"), ("No", "svc")]),
         "q7": end("Check the battery: with PV strings disconnected, read VDC, then shut the battery down and read again.", "fix",
                   detail="If the battery holds DC above 30 V with the inverter off, contact the battery manufacturer."),
         "svc": end("No cause found - contact SolarEdge support (recent inverter / DCD replacement can cause mismatch).", "service"),
     }, icon="power")

FLOW("se-grid", "SolarEdge grid fault", SE_ALL,
     "AC voltage / frequency / islanding trips.", W("se_add", "Error code table"), "g1", {
         "g1": do("SetApp: confirm Country & Grid matches the utility service (e.g. US 240 V, 208 V, 277/480 V).", "g2"),
         "g2": ask("With the inverter OFF, measure the grid at the inverter AC terminals. In range?",
                   [("Yes", "g3"), ("No", "util")],
                   expect="HD-Wave: 211-264 V (240 V) / 183-229 V (208 V) · 3Φ 208 V: 183-229 V L-L · 480 V: 422.5-529 V L-L · 59.3-60.5 Hz"),
         "g3": ask("Does the trip happen only while producing (voltage rises with export)?", [("Yes", "rise"), ("No / unsure", "util")]),
         "rise": end("Voltage rise on the AC run - check conductor size, terminations, and transformer tap.", "fix",
                     detail="Use a larger AC conductor for long runs. Protection values may only be changed if the utility permits."),
         "util": end("Grid problem upstream - consult the utility.", "fix",
                     detail="Islanding codes clear automatically after the reconnection time once the grid is back."),
     }, icon="grid")

FLOW("se-comm", "SolarEdge communication", SE_ALL,
     "No S_OK, Ethernet failures, RS485 followers or meter missing.", W("se_eth", "Status codes"), "e0", {
         "e0": ask("Which link is the problem?",
                   [("Ethernet to the monitoring platform", "e1"), ("RS485 followers / meter", "s1")]),
         "e1": ask("SetApp > Monitoring Communication > tap the (i) info icon. Which is the FIRST step marked failed?",
                   [("Ethernet cable connection", "cable"), ("IP address (DHCP failed)", "dhcp"),
                    ("Internet / DNS (gateway ping failed)", "inet"), ("Monitoring connection (TCP connect failed)", "fw"),
                    ("All pass", "ok")],
                   detail="LCD units: Server screen bit string - LAN Disconnected 00000000 · DHCP Failed 10000000 · Gateway Ping Failed 11000000 · TCP Connect Failed 11111110."),
         "cable": end("Check both RJ45 ends, the router/switch power and link LED, try another cable.", "fix",
                      detail="CAT5/CAT6, max 100 m (330 ft) inverter to router. Never install Ethernet while AC is connected."),
         "dhcp": end("No IP address - check the router's DHCP, or set a static IP in SetApp's Ethernet settings.", "fix",
                     detail="SolarEdge recommends default (DHCP) settings unless the network requires static addressing."),
         "inet": end("Network has no internet / DNS - confirm with a laptop on the same port; involve site IT.", "fix"),
         "fw": end("Firewall is blocking the monitoring server - whitelist it.", "fix",
                   detail="SetApp inverters: prodfqdn.solaredge.com, TCP 443 (install guides also list prodssl.solaredge.com:443). LCD inverters: prod.solaredge.com, TCP 22222."),
         "s1": do("On the leader: Site Communication > RS485-1 > Protocol > SolarEdge > SolarEdge Leader, then Follower Detect, then open Follower List.", "s2"),
         "s2": ask("Does the follower count match the number of inverters?", [("Yes", "ok"), ("No", "s3")]),
         "s3": end("Fix the bus, then detect again.", "fix",
                   detail="Unique IDs; A+/B-/G landed the same in every unit (G not from the A/B pair); termination ON only at the first and last device; max 31 followers / 32 nodes / 1 km. 'RS485 Leader Not Found' on a follower = check its link to the leader. Meter errors 3x6E: check meter wiring and termination."),
         "ok": end("Communication OK - S_OK shown under Server Comm.", "ok"),
     }, icon="network")

# ---------------- Commissioning guides (both brands)
FLOW("cps-sca-commission", "Commission CPS SCA36/50/60KTL", ["sca"],
     "Pre-checks, first power-up and LCD setup per manual Chapter 5.", S("sca", "5 Commissioning", 69), "k0", {
         "k0": ask("Has the inverter been mounted outdoors without power for more than 90 days, or through freeze cycles?",
                   [("No", "k1"), ("Yes", "cond")], page=21),
         "cond": end("Stop - have the power head inspected for condensation before applying DC or AC.", "danger",
                     detail="CPS warns condensation on the heatsink can short live semiconductors at start-up. Contact CPS (855-584-7168) to arrange inspection.", page=21),
         "k1": do("Mechanical: bracket secure, screws at specified torque, knockouts sealed and conduit water-tight.", "k2", page=69),
         "k2": do("Conductors: on the right terminals and labeled, no sharp edges on cables, DC polarity checked, DC switch OFF.", "k3", page=69),
         "k3": ask("AC breaker sized correctly and AC voltage within the normal operating range?",
                   [("Yes", "k4"), ("No", "fixac")], expect="422-528 Vac L-L (480 V nominal)", page=69),
         "fixac": end("Correct the AC side before energizing.", "fix", page=69),
         "k4": ask("String open-circuit voltage below 1000 V on every string?",
                   [("Yes", "k5"), ("No", "fixdc")], expect="< 1000 Vdc",
                   detail="With APS RSD installed and OFF, each module reads ~0.6-0.7 V - verify the string will still be under 1000 V once the RSD transmitter is powered.", page=69),
         "fixdc": end("Reduce modules per string before connecting.", "fix", page=69),
         "k5": do("Turn ON the AC breaker, any external DC switches, then the inverter DC switch. The LCD lights and shows 'sys checking'.", "k6", page=70),
         "k6": do("ENT → Setting → password 1111 → System Parameters → set Language.", "k7", page=70),
         "k7": do("System Parameters → Grid Connection Rule → select the utility's standard (IEEE1547, IEEE1547_2018, CA Rule-21, HECO, ISO-NE…).", "k8",
                  warn="Confirm with the utility first - a wrong grid standard can void the interconnection agreement.", page=71),
         "k8": do("Set Time (System Parameters → Time).", "k9", page=72),
         "k9": do("PV Input Mode: leave 'Independent' (factory default). Contact CPS before using parallel mode.", "k10", page=73),
         "k10": do("Neutral Line Setting: Yes if a neutral is landed (display only).", "k11", page=74),
         "k11": do("Communication Setting: baud (default 9600) and a unique Modbus address. Set S1 ON only at the last inverter in the chain.", "k12",
                   expect="Address 1-128 · same baud on the whole chain", page=75),
         "k12": ask("Normal operation screen shown and RUN LED lit?", [("Yes", "done"), ("No - FAULT lit", "flt")], page=76),
         "flt": end("Read History Record → Current Error and look the code up.", "fix", page=76),
         "done": end("Commissioned - record settings, serial number and grid standard.", "ok", page=76),
     }, icon="restart", category="commission")

FLOW("cps-sc-commission", "Commission CPS SC14/20KTL", ["sc"],
     "Comms wiring, manual start-up, time, Modbus and arc-fault settings.", S("sc", "4.1 Start-up", 34), "m1", {
         "m1": do("RS485 (if monitored): RJ45 pin 1 = 485+, pin 3 = 485-, pin 7 = COM; daisy-chain only; shielded cable ≤ 3280 ft.", "m2",
                  detail="Up to 31 inverters per network. Fit 120 Ω between pins 1 and 3 at the first inverter / logger end.", page=31),
         "m2": ask("String voltage below 600 Vdc on every string?", [("Yes", "m3"), ("No", "fixdc")],
                   expect="< 600 Vdc (exceeding it may damage the inverter)", page=69),
         "fixdc": end("Reduce modules per string before connecting.", "fix", page=69),
         "m3": do("Close the AC and DC switches. Then 4 Setting (password: Up, Right, Down, Left) → 1 ON/OFF → ON.", "m4",
                  detail="Manual start-up is required after initial installation. With PV below the start point the inverter stays in Standby.", page=34),
         "m4": do("4 Setting → 4 SysTime: set date and time (used for history records).", "m5", page=54),
         "m5": do("4 Setting → 5 Commun.: unique Address and BaudRate (9600 or 19200).", "m6", page=55),
         "m6": do("4 Setting → 6 ARC Setup → ARC Option → Enable (ships disabled).", "m7",
                  detail="Background (not from manual): NEC 690.11 requires DC arc-fault protection on most building-mounted PV - enable it unless the AHJ says otherwise.", page=54),
         "m7": ask("Utility requires non-default protection settings?", [("No", "m8"), ("Yes", "prot")], page=59),
         "prot": do("In Standby: PAGEDOWN + ENTER, password PAGEUP → PAGEDOWN → RIGHT → LEFT → 1 SysPara. Enter only utility-approved values.", "m8",
                    expect="SC20 defaults: 422-528 V · 59.3-60.5 Hz · insulation 600 kΩ", page=59),
         "m8": ask("After 'Sys.Checking', does the normal operation screen appear?", [("Yes", "done"), ("Standby", "sb"), ("Fault shown", "flt")], page=35),
         "sb": end("Standby = PV voltage or power below the start-up point. Re-check with more sun.", "wait", page=35),
         "flt": end("Look up the fault in Table 4-1 (Lookup tab).", "fix", page=37),
         "done": end("Commissioned - generating to the grid.", "ok", page=35),
     }, icon="restart", category="commission")

FLOW("cps-flexom-commission", "Activate the CPS FlexOM gateway", ["flexom", "sca", "sc"],
     "CPS Connect Pro: link, scan the RS485 chain, finish the site.", S("flexom", "4 Using the CPS Connect Pro App", 30), "x1", {
         "x1": do("Before you start: gateway power switch ON; Ethernet firewall open for TCP 1884 both ways to mqtt.chintpowersystems.com (47.254.52.209), or 4G antenna installed.", "x2",
                  detail="Long RS485 runs (> 3281 ft / 1000 m): the 120 Ω terminator switch for that port must be ON.", page=10),
         "x2": do("Every inverter on the chain: unique Modbus ID and the same baud rate as the gateway (default 9600).", "x3", page=14),
         "x3": do("Open CPS Connect Pro → Smart Link → select the gateway matching its SN (Bluetooth, no Wi-Fi dongle needed).", "x4", page=30),
         "x4": ask("Gateway status Online?", [("Yes", "x5"), ("No", "net")], page=32),
         "net": end("Fix the internet link first.", "fix", link="rs485",
                    detail="Internet Settings → Ethernet: DHCP is default; set static IP if the site needs it. See the Monitoring / RS485 guide.", page=33),
         "x5": do("Device Settings → scan the chain (default ID range 1-32; change under More → Settings → Comm-ID Discovery Range).", "x6", page=34),
         "x6": ask("All inverters found and online?", [("Yes", "x7"), ("No", "scan")], page=36),
         "scan": end("Check wiring, IDs, baud and termination, then rescan.", "fix", link="rs485", page=38),
         "x7": do("Tap Next → enter site name, gateway name, country and time zone → Save.", "done", page=37),
         "done": end("Gateway activated - data flows to the CPS portal.", "ok", page=37),
     }, icon="network", category="commission")

FLOW("se-commission-1ph", "Commission SolarEdge HD-Wave (SetApp)", ["se1"],
     "String check, activation, Country & Grid, pairing, comms, verify.", W("se_hd", "Commissioning (Steps 1-3)"), "h1", {
         "h1": ask("Before connecting: measure each string's open-circuit voltage. About 1 V per optimizer?",
                   [("Yes", "h2"), ("No", "bad")], expect="≈ 1 V × optimizers (0.9-1.1 V each)"),
         "bad": end("Fix the string first.", "fix", link="se-opt"),
         "h2": do("Turn ON the AC breaker. Open SetApp, scan the inverter barcode, then move P/1/0 to P for 2 s and release.", "h3",
                  detail="SetApp connects over the inverter's Wi-Fi, upgrades firmware and activates the inverter."),
         "h3": do("Commissioning → Country & Grid → choose the utility grid → Set Country & Grid. Then set Language.", "h4",
                  warn="The inverter will not produce until Country & Grid is set. Choose the grid the utility approved."),
         "h4": do("Pairing → Start Pairing (switch ON). Wait for 'Pairing Complete'.", "h5",
                  detail="Holding the switch at P for more than 5 s also starts pairing (all three LEDs blink). Green LED flickers during wake-up and stays solid in production."),
         "h5": do("Monitoring Communication: select LAN, Wi-Fi or Cellular. Site Communication: set up RS485 devices (meter, followers, third-party logger).", "h6",
                  detail="Ethernet ≤ 100 m; firewall: prodssl / prodfqdn.solaredge.com TCP 443. Leader: RS485-1 → SolarEdge Leader → Follower Detect."),
         "h6": do("Power Control: apply utility settings or export limitation if required (Energy Manager).", "h7"),
         "h7": ask("Status: Server Comm. shows S_OK and the green LED is solid (producing)?",
                   [("Yes", "h8"), ("No S_OK", "nocomm"), ("Not producing / red LED", "err")]),
         "nocomm": end("Fix communication.", "fix", link="se-comm"),
         "err": end("Read the error code in SetApp Status and look it up.", "fix"),
         "h8": ask("Are all installed optimizers reporting (paired count = installed count)?", [("Yes", "h9"), ("No", "pair")]),
         "pair": end("Re-pair in good sun; then check the missing optimizers.", "fix", link="se-opt"),
         "h9": end("Commissioned - check firmware under Information, save the report, register the site layout (Mapper app / Physical Layout).", "ok"),
     }, icon="restart", category="commission")

FLOW("se-commission-3ph", "Commission SolarEdge three phase / Synergy (SetApp)", SE_3P,
     "Leader/follower sites, Country & Grid, power class, pairing, verify.", W("se_syn", "Activating, commissioning and configuring"), "t1", {
         "t1": ask("Each string measured before connecting: optimizers × rated safety voltage?",
                   [("Yes", "t2"), ("No", "bad")], expect="e.g. 10 optimizers × 1 V ≈ 10 V (1 ± 0.1 V each) · use a meter that resolves 0.1 V",
                   detail="Each optimizer only switches on when its module supplies at least 2 W."),
         "bad": end("Fix the string first.", "fix", link="se-opt"),
         "t2": do("Turn ON the AC breaker and the DC disconnect. In SetApp scan the inverter barcode, then move P/1/0 to P for 2 s and release.", "t3",
                  detail="Activation upgrades firmware. Select the AC power class if SetApp asks - it can't be changed later without SolarEdge."),
         "t3": do("Country & Grid → set the utility grid; set Language.", "t4", warn="No production until Country & Grid is set."),
         "t4": ask("Multi-inverter site with RS485?", [("Yes - this is the leader", "t5"), ("No - single inverter", "t6")]),
         "t5": do("Site Communication → RS485-1 → Protocol → SolarEdge → SolarEdge Leader → Follower Detect → check Follower List. Use Central Commissioning from the leader.", "t6",
                  detail="Termination (SW1, left switch up) only at the first and last device. Up to 31 followers, 1 km. The leader needs the energy meter if export control is used."),
         "t6": do("Pairing runs after commissioning (or Commissioning → Pairing → Start Pairing). Wait for 'Pairing Complete'.", "t7"),
         "t7": do("Monitoring Communication → Auto Select (or LAN / Cellular / Wi-Fi). Allow prodssl.solaredge.com TCP 443.", "t8"),
         "t8": do("Power Control per the utility (P/Q settings, export limit). 'Grid Support' units are UL 1741 SB compliant.", "t9"),
         "t9": ask("Summary → Server Comm. shows S_OK, firmware correct (Information), green LED solid?",
                   [("Yes", "done"), ("No S_OK", "nocomm"), ("Error / not producing", "err")]),
         "nocomm": end("Fix communication.", "fix", link="se-comm"),
         "err": end("Read the error code and look it up (three phase codes are 8x..).", "fix"),
         "done": end("Commissioned - save the SetApp report and register the layout.", "ok"),
     }, icon="restart", category="commission")

# ---------------- Reference articles (comms & third-party monitoring)
ARTICLES = []


def ART(id, brand, title, summary, sections, sources, models=None):
    ARTICLES.append({"id": id, "brand": brand, "title": title, "summary": summary,
                     "sections": sections, "sources": sources, "models": models or []})


def sec(heading, bullets=None, table=None, note=None, bg=None):
    return {"heading": heading, "bullets": bullets or [], "table": table, "note": note, "bg": bg}


ART("cps-rs485", "cps", "CPS RS485 / Modbus network",
    "Wiring, IDs, baud and termination for SCA and SC inverters - they differ.",
    [sec("SCA36/50/60KTL", [
        "Industry-standard Modbus RTU over RS485; comm board P7 = input, P9 = output (RS485+, RS485-, COM / 485_GND).",
        "Daisy-chain, up to 32 inverters per chain. Shielded twisted pair (CAT5e or Belden 3106A).",
        "Termination: switch S1 ON at the LAST inverter only (ON also when there is only one inverter).",
        "Shield grounded at one end only, open at the other.",
        "Unique Modbus address 1-128; default baud 9600 (Setting → System Parameters → Communication Setting)."]),
     sec("SC14/20KTL", [
        "Two RJ45 ports (RS485-1/2): pin 1 = 485+, pin 3 = 485-, pin 7 = COM.",
        "Up to 31 inverters, daisy-chain (no star). Shielded cable ≤ 3280 ft.",
        "Termination: 120 Ω between pins 1 and 3 at the FIRST inverter (logger end) per the manual.",
        "Address and baud (9600 / 19200) in 4 Setting → 5 Commun."]),
     sec("Field tips", bg=True, bullets=[
        "Background (not from manual): a bus terminated at both physical ends is the RS485 norm. Follow each manual for its own product, and on mixed chains make sure exactly two terminators are present - one at each end.",
        "Same baud and parity on every device; one master (logger or FlexOM) per bus."])],
    [{"doc": "sca", "sec": "3.4 Communication Connection", "page": 60},
     {"doc": "sc", "sec": "3.3.3 Communication connection", "page": 31}], ["sca", "sc"])

ART("cps-thirdparty", "cps", "CPS + third-party monitoring (FlexOM)",
    "How a SCADA or data logger reads CPS inverters alongside the CPS portal.",
    [sec("What CPS supports", [
        "SCA datasheet: inverter monitoring via SunSpec and Modbus RS485 (CPS data mapping).",
        "SCA manual: standard CPS Modbus RS485, SunSpec Modbus and HTTPS/XML via the FlexOM gateway card."]),
     sec("Option 1 - RS485 pass-through", [
        "Wire the third-party logger / SCADA to the FlexOM AUX port (Modbus RTU server).",
        "The logger then reaches the daisy chain as if wired directly, in parallel with the FlexOM.",
        "AUX and RS485 ports each have a 120 Ω terminator switch (required ON for runs > 1000 m)."]),
     sec("Option 2 - Modbus TCP pass-through", [
        "FlexOM acts as a Modbus TCP server on the LAN and forwards reads/writes to the chain.",
        "Maximum 2 Modbus TCP client connections; SCADA must be on the same LAN subnet."]),
     sec("Network & cloud", table=[["Item", "Value"],
        ["Cloud link", "MQTT to mqtt.chintpowersystems.com (47.254.52.209)"],
        ["Firewall", "TCP 1884, open both directions"],
        ["Ethernet", "10/100, DHCP default, static optional"],
        ["4G model", "Built-in SIM (AT&T / T-Mobile / Verizon), 5-year plan; no third-party SIMs"],
        ["Capacity", "1 gateway per 32 inverters; default scan IDs 1-32; baud 9600"]]),
     sec("Field tips", bg=True, bullets=[
        "Background: register maps differ between CPS Modbus and SunSpec - confirm with CPS which map your logger expects.",
        "Check hardware compatibility with CPS before commissioning mixed inverter models or weather sensors on one chain."])],
    [{"doc": "flexom", "sec": "2.1-2.5", "page": 6}, {"doc": "sca", "sec": "2 Overview / 10.1 Datasheet", "page": 139}],
    ["flexom", "sca", "sc"])

ART("se-comm-options", "se", "SolarEdge communication options",
    "Ethernet, RS485 leader/follower, Wi-Fi, cellular, ZigBee / Home Network, Commercial Gateway.",
    [sec("Options at a glance", table=[["Option", "Use", "Limits"],
        ["Ethernet (LAN)", "Inverter → monitoring server", "CAT5/6, 100 m per run; DHCP default"],
        ["RS485-1 / RS485-2", "Leader/follower bus, meters, non-SE logger", "1 km bus, 32 nodes (1 leader + 31 followers)"],
        ["RS485-E / plug-in", "Extra bus on LCD-gen inverters", "Needs RS485 plug-in kit"],
        ["Wi-Fi", "Wireless link to site router (SetApp: antenna)", "Only the leader connects"],
        ["Cellular plug-in", "Wireless link via cellular", "Low BW: 15 min samples, 4 h uploads (SE SIM)"],
        ["ZigBee / Home Network", "Wireless to gateway or SE Home devices", "ZigBee: up to 15 devices per gateway"],
        ["Commercial Gateway", "Extends RS485, adds meters/sensors/PRI, logger port", "Two RS485 buses, LAN, optional Wi-Fi/cellular"]]),
     sec("Monitoring server addresses", [
        "SetApp inverters: prodfqdn.solaredge.com, TCP 443 (install guides also list prodssl.solaredge.com:443).",
        "LCD inverters: prod.solaredge.com, TCP 22222.",
        "Blue LED steady (SetApp) = communicating; Status → Server Comm. shows S_OK."]),
     sec("RS485 rules", [
        "One leader per bus; every device has a unique ID.",
        "Terminate only the first and last device (SW1 / SW2 on the communication board, left switch up).",
        "B-, A+ and G landed identically in every unit; G must not come from the A/B twisted pair.",
        "Leader setup (SetApp): Site Communication → RS485-1 → Protocol → SolarEdge → SolarEdge Leader → Follower Detect → Follower List."])],
    [{"doc": "se_comm", "sec": "Communication options", "page": None},
     {"doc": "se_syn", "sec": "Setting up communication", "page": None},
     {"doc": "se_eth", "sec": "Ports and servers", "page": None},
     {"doc": "se_hd", "sec": "Setting up communication", "page": None}], SE_ALL)

ART("se-sunspec", "se", "SolarEdge + third-party monitoring (SunSpec Modbus)",
    "Reading SolarEdge inverters from a non-SolarEdge logger or SCADA, with or without the SolarEdge platform.",
    [sec("Ground rules", [
        "All SetApp inverters support SunSpec; LCD inverters need CPU firmware 3.xxxx or later.",
        "Only ONE Modbus leader per system: either one Modbus RTU master or one Modbus TCP client.",
        "A follower can't talk to a SolarEdge leader and a non-SE logger on the same RS485 bus - give the logger its own bus."]),
     sec("Modbus RTU (RS485)", table=[["Setting", "Value"],
        ["SetApp path", "Commissioning → Site Communication → RS485-x → Protocol → SunSpec (Non-SE Logger)"],
        ["Device ID", "1-247, unique (sets C_DeviceAddress)"],
        ["Baud / framing", "115200 default (9600-115200 selectable) · 8 data bits, no parity, 1 stop"],
        ["Followers", "Up to 31 per leader port"],
        ["Logger + SE platform", "Logger on the leader's RS485-2 (or RS485-E); platform over Ethernet"]]),
     sec("Modbus TCP (Ethernet)", table=[["Setting", "Value"],
        ["SetApp path", "Site Communication → Modbus TCP → Enable (then Port)"],
        ["Port", "1502 default on SetApp units (502 on LCD units)"],
        ["Device ID", "1 for the inverter on Ethernet"],
        ["Sessions", "One connection / one session at a time"],
        ["Idle timeout", "2 minutes without a request"],
        ["Network", "LAN only; DHCP or static IP ('No IP' if neither); independent of the cloud link"]]),
     sec("Commercial Gateway with a logger", [
        "Inverters: RS485-1 = SolarEdge Follower, unique IDs.",
        "Gateway: RS485-1 = leader to the inverters, RS485-2 = SunSpec (Non-SE Logger) with a high, unused ID (e.g. 247).",
        "Use the gateway as leader only when extending RS485; otherwise configure it as a follower."]),
     sec("Key registers (base-0, verify on your device)", table=[["Item", "Register"],
        ["'SunS' marker", "40000"], ["Manufacturer / model / serial", "40004 / 40020 / 40052"],
        ["Modbus ID (C_DeviceAddress)", "40068"], ["Inverter model 101/102/103 header", "40069"],
        ["AC current / AC power / frequency", "40071 / 40083 / 40085"], ["Lifetime energy (acc32, Wh)", "40093"],
        ["DC voltage / DC power", "40098 / 40100"], ["Heat-sink temperature", "40103"],
        ["Status (1 Off · 2 Sleeping · 3 Starting · 4 MPPT · 5 Throttled · 6 Shutting down · 7 Fault · 8 Standby)", "40107"],
        ["Synergy multi-MPPT (model 160)", "header 40121 (firmware 4.13.xx+)"],
        ["Meter 1 (models 201-204)", "base 40121 (40171 / 40191 on 2- / 3-unit Synergy)"]],
        note="Value = raw × 10^scale-factor. Registers are big-endian; 32-bit values use little-endian word order (a big-endian map is offset 0x800). Function codes 0x03 / 0x06 / 0x10."),
     sec("Performance", [
        "Read/write response < 0.5 s; active power reaction < 1 s; reactive < 5 s; commit < 1.5 s.",
        "Direct TCP is fastest; more followers or a Commercial Gateway add latency."])],
    [{"doc": "se_sunspec", "sec": "Technical note v3.2", "page": None},
     {"doc": "se_comm", "sec": "Non-SolarEdge logger", "page": None}], SE_ALL)

ART("se-api", "se", "SolarEdge cloud Monitoring API",
    "Pulling data from the SolarEdge platform (not the inverter) into other software.",
    [sec("Access", [
        "Generated by a site admin in the monitoring portal: Admin → Site Access → API Access → generate key.",
        "REST over HTTPS at monitoringapi.solaredge.com, JSON responses, key passed as a query parameter.",
        "SolarEdge now also offers Monitoring API V2 on its developer platform."]),
     sec("Limits to design around", [
        "300 requests per day per API key and per site.",
        "3 concurrent calls from one source IP (as documented by client libraries).",
        "Site power is reported at 15-minute resolution - polling faster gains nothing."]),
     sec("When to use which", bg=True, bullets=[
        "Background: the cloud API suits dashboards and billing (delayed, rate-limited). Use SunSpec Modbus locally for real-time SCADA, control, or sites without internet."])],
    [{"doc": "se_api", "sec": "Home Assistant integration notes", "page": None}], SE_ALL)

ART("mixed-site", "multi", "Mixed CPS + SolarEdge sites on one SCADA",
    "Keeping both brands on a single logger without bus conflicts.",
    [sec("Plan the buses", bg=True, bullets=[
        "Background (combines both manufacturers' rules): use separate RS485 buses per brand - SolarEdge SunSpec defaults to 115200 baud, CPS chains default to 9600, and each bus needs one master.",
        "SolarEdge allows only one Modbus leader system-wide: if the logger polls SolarEdge over RS485, don't also poll it over Modbus TCP.",
        "CPS: put the logger on the FlexOM AUX port (RS485 pass-through) or use FlexOM Modbus TCP (max 2 clients) so the CPS portal keeps working.",
        "SolarEdge: put the logger on the leader's RS485-2 / RS485-E, or a Commercial Gateway's RS485-2, so the SolarEdge platform keeps working.",
        "Keep a register-map note per device type in the logger: CPS map vs SunSpec models 1/101-103/160/201-204."])],
    [{"doc": "se_sunspec", "sec": "Single leader / use cases", "page": None},
     {"doc": "flexom", "sec": "2.4 Typical System Design", "page": 12}], ["sca", "sc", "flexom"] + SE_ALL)

# ---------------- SolarEdge LED panel (SetApp inverters)
SE_LEDS = {
    "src": W("se_hd", "LED indications"),
    "normal": [  # (green, blue, red) patterns -> meaning
        ["Producing", "on", "*", "off"], ["AC connected, not producing", "blink", "*", "off"],
        ["Night mode / wake-up", "flicker", "*", "off"], ["Pairing in progress", "blink", "blink", "blink"],
        ["Configuration or reboot", "on", "on", "on"], ["Error - press P for 2 s to read the type", "*", "*", "on"],
    ],
    "error_type": [["Arc detected", "off", "off", "on"], ["Isolation or RCD problem", "off", "off", "blink"],
                   ["Grid error", "on", "off", "off"], ["High temperature", "blink", "off", "off"],
                   ["Pairing failed", "off", "on", "off"], ["Other issue", "off", "blink", "off"]],
    "production": [["0% output", "off", "off", "off"], ["0-33% of rated output", "on", "off", "off"],
                   ["33-66% of rated output", "off", "on", "off"], ["66-100% of rated output", "on", "on", "off"]],
    "notes": ["Blue ON in any combination = communicating with the monitoring platform (S_OK).",
              "Firmware upgrade: LEDs alternate - up to 5 min (HD-Wave) or 20 min (Synergy).",
              "P pressed 2 s: shows production % (or error type) for 5 s and opens the SetApp Wi-Fi. P held > 5 s: starts pairing."],
}


# ---------------------------------------------------------------- Solectria + Tigo + APsmart (separate authoring file)
exec((Path(__file__).resolve().parent / "_brands_sol_rsd.py").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- new manuals: CPS 25 kW, accessories, SolarEdge notes, AlsoEnergy / Stem
exec((Path(__file__).resolve().parent / "_new_nov28.py").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- new manuals: CPS SCH100-250, Solectria PVI 23-100; Useful info docs
exec((Path(__file__).resolve().parent / "_new_nov30.py").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- 3D models (box / cylinder parts from manual dimensions)
exec((Path(__file__).resolve().parent / "_models3d.py").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- LED decoder
LEDS = {
    "src": {"sca": S("sca", "4.1 Description of LCD Panel", 65, "Table 4-1"),
            "sc": S("sc", "5.1 Description of LCD panel", 46, "Table 5-1")},
    "leds": [
        {"id": "power", "label": "POWER", "color": "green",
         "states": {"on": "Energized - control panel working", "off": "Power supply not working"}},
        {"id": "run", "label": "RUN", "color": "green",
         "states": {"on": "Grid-tied, generating", "flash": "Derated running (0.5 s on / 1.6 s off)",
                    "off": "Other operating state, or no power"}},
        {"id": "grid", "label": "GRID", "color": "green",
         "states": {"on": "Grid is normal", "flash": "Grid fault (0.5 s on / 1.6 s off)", "off": "Power supply not working"}},
        {"id": "fault", "label": "FAULT", "color": "red",
         "states": {"on": "Fault (internal)", "slow": "Alarm (0.5 s on / 2 s off)",
                    "fast": "Protective action (0.5 s on / 0.5 s off)", "off": "No fault, or no power"}},
    ],
    "derate_note": "RUN flashing = derating. Causes: low grid voltage, MPPT voltage out of range, or excessive temperature (SCA §4.2, p.66).",
}

LEDS["se"] = SE_LEDS
LEDS["panels"] = PANELS
pack = {"schema": 1, "version": PACK_VERSION, "docs": DOCS, "models": MODELS,
        "faults": FAULTS, "flows": FLOWS, "leds": LEDS, "articles": ARTICLES, "models3d": MODELS3D}

# --- integrity checks
BRAND_IDS = ("cps", "se", "sol", "tigo", "aps", "ae")
FAULT_TYPES = ("warning", "alarm", "protection", "fault", "led", "gateway")
LED_COLORS = ("green", "red", "blue", "yellow")
model_ids = {m["id"] for m in MODELS}
for d in DOCS.values():
    assert d.get("brand", "cps") in BRAND_IDS, d["title"]
for a in ARTICLES:
    assert a["brand"] in BRAND_IDS + ("multi",), a["id"]
    assert a.get("section") in ("comms", "install", "info"), (a["id"], a.get("section"))
for pn in LEDS["panels"]:
    assert set(pn["models"]) <= model_ids and pn["src"]["doc"] in DOCS, pn["id"]
    assert set(pn["default"]) == {l["id"] for l in pn["leds"]}, pn["id"]
    assert pn["rules"][-1]["when"] == {}, pn["id"]  # a catch-all rule must close every panel
    for l in pn["leds"]:
        assert l["color"] in LED_COLORS, (pn["id"], l["id"])
        cm = l.get("colors", {})  # bi-colour LED: state -> colour, shown solid
        assert set(cm) <= set(l["states"]) and set(cm.values()) <= set(LED_COLORS), (pn["id"], l["id"])
    for r in pn["rules"]:
        for k, v in r["when"].items():
            led = next(l for l in pn["leds"] if l["id"] == k)
            assert set(v) <= set(led["states"]), (pn["id"], k, v)
for m in MODELS:
    assert m["doc"] in DOCS and m.get("brand") in BRAND_IDS, m["id"]
for f in FAULTS:
    assert set(f["models"]) <= model_ids and f["src"]["doc"] in DOCS, f["id"]
    assert f["type"] in FAULT_TYPES, (f["id"], f["type"])
for fl in FLOWS:
    assert set(fl["models"]) <= model_ids and fl["src"]["doc"] in DOCS, fl["id"]
    for n in fl["nodes"].values():
        assert n.get("doc") in (None, *DOCS), fl["id"]
art_ids = set()
for a in ARTICLES:
    assert a["id"] not in art_ids; art_ids.add(a["id"])
    assert set(a["models"]) <= model_ids, a["id"]
    for src in a["sources"]:
        assert src["doc"] in DOCS, (a["id"], src)
ids = set()
flow_ids = {f["id"] for f in FLOWS}
for f in FAULTS:
    assert f["id"] not in ids, f["id"]; ids.add(f["id"])
    if f["flow"]:
        assert f["flow"] in flow_ids, (f["id"], f["flow"])
for f in FAULTS:
    for r in f["related"]:
        assert r in ids, (f["id"], r)
for fl in FLOWS:
    assert fl["start"] in fl["nodes"], fl["id"]
    for nid, n in fl["nodes"].items():
        for o in n["options"]:
            assert o["to"] in fl["nodes"], (fl["id"], nid, o["to"])
        if n.get("link"):
            assert n["link"] in flow_ids
    # every node reachable
    seen, stack = set(), [fl["start"]]
    while stack:
        x = stack.pop()
        if x in seen: continue
        seen.add(x); stack += [o["to"] for o in fl["nodes"][x]["options"]]
    assert seen == set(fl["nodes"]), (fl["id"], set(fl["nodes"]) - seen)

# every non-ASCII character must exist in the bundled DejaVu fonts, otherwise
# Flutter web tries to download a Noto fallback (fails offline) and shows tofu
GLYPHS_OK = set("§°±·×ΦΩ…←↑→↓↔−≈≤≥▲▼µ–—’“”½²³é")
_bad = {c for c in json.dumps(pack, ensure_ascii=False) if ord(c) > 127} - GLYPHS_OK
assert not _bad, f"unsupported glyphs in pack: {sorted(_bad)}"

out = Path(__file__).resolve().parent.parent / "src" / "data" / "pack.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(pack, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out}  faults={len(FAULTS)} flows={len(FLOWS)} articles={len(ARTICLES)} version={PACK_VERSION}")
