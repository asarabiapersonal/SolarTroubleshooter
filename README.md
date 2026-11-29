# SolarTroubleshooter

Offline field guide for commercial inverters up to 200 kW, module-level rapid shutdown and site monitoring: fault-code lookup, step-by-step troubleshooting and commissioning guides, LED decoders, 3D models built from the manuals' dimension drawings, and a string-sizing tool with a wiring diagram.

## Get it

**Open the app: https://asarabiapersonal.github.io/SolarTroubleshooter/**

| Device | Keep it offline |
|---|---|
| **iPhone / iPad** | Open the link in **Safari** → Share → **Add to Home Screen**. It opens like an app and works with no signal. |
| **Android phone / tablet** | Open the link in **Chrome** → **Install app** (or tap Install on the banner in the app). |
| **Any PC, Chromebook or Android** | Download **[Inverter-Troubleshooter.html](https://asarabiapersonal.github.io/SolarTroubleshooter/Inverter-Troubleshooter.html)**. It's one file: no install, opens in any browser with no internet. Keep it on a USB stick, OneDrive or email. |
| **Everything in one download** | **[Inverter-Troubleshooter-web.zip](https://asarabiapersonal.github.io/SolarTroubleshooter/Inverter-Troubleshooter-web.zip)**: the offline file, the installable site folder and a READ-ME. |
| **Native Windows / Android app** | Clone this repo and follow **Run it on your PC** below (Python + Flet). |

**Updates.** All content is in one data pack, published at [https://asarabiapersonal.github.io/SolarTroubleshooter/pack.json](https://asarabiapersonal.github.io/SolarTroubleshooter/pack.json). Installed phone apps update themselves the next time they open with a connection. In a downloaded file or the Flet app, **Settings → Check for update** pulls the newest pack from this site. The bundled pack stays as a fallback.

---

Two versions share the same data pack: a **browser version** (plain JavaScript, `web/`, published to `docs/`) and a **Python + Flet app** (`src/`) for Windows PCs/tablets and Android.

**Brands.** Inverters: **CPS** (from the CPS installation and operation manuals), **SolarEdge** and **Solectria (Yaskawa)**. Rapid shutdown: **Tigo** and **APsmart**. Monitoring: **AlsoEnergy / Stem** (weather stations and data loggers). Non-CPS content comes from each manufacturer's published manuals, app notes and help-center articles; every document is listed under **Settings → Source documents** with a link.

| Area | Content |
|---|---|
| **Units** | **°F by default**, °C in Settings. Manual temperatures show °F with the manual's original °C in brackets, e.g. "-22 to +140 °F (-30 to +60 °C)". |
| **Manufacturer filter** | All · CPS · SolarEdge · Solectria · RSD: Tigo · APsmart · Monitoring: AlsoEnergy. Every tab follows it, and each tab groups its content into one section per brand (plus a multi-brand section). |
| **Lookup** | 160 codes and symptoms: CPS 93 (SCA36-60, SC14/20, SCA25KTL-DO-R, FlexOM) · SolarEdge 19 · Solectria 34 (PVI TL LCD messages, XGI Critical / Warning / Information events) · Tigo 6 · APsmart 4 · AlsoEnergy 4. Search by code, number, message or symptom. |
| **Guides** | 41 step-by-step trees: safe shutdown (CPS SCA/SC and SCA25, SolarEdge, Solectria), troubleshooting (isolation / ground fault incl. the SolarEdge insulation-tester drill-down, grid, fans, comms, optimizers, SolarEdge microSD firmware and Synergy AC SPD, Tigo and APsmart RSD, AlsoEnergy logger network and weather-station data), and commissioning (CPS SCA/SC/SCA25/FlexOM, SolarEdge incl. generator / Alternative Power Source, Solectria PVI TL and XGI, Tigo, APsmart, AlsoEnergy weather station). |
| **LEDs** | Interactive decoders: CPS panel, SCA25KTL-DO-R (incl. the green / red RSD light) and FlexOM gateway, SolarEdge (incl. "P for 2 s"), Solectria PVI TL and XGI status panels, Tigo RSS Transmitter (Pure Signal and original), APsmart Transmitter-PLC, AlsoEnergy weather digitizer. |
| **3D** | Models built in code from the manuals' dimension drawings: CPS SCA36/50/60 (bracket hole pattern, knock-outs, wire-box internals, shade cover, disconnect covers, SR-60 15° tilt rack, clearances), CPS SCA25KTL-DO-R and the SolarEdge Synergy wall layout. Rotate, zoom, tap any part for what it is and where its numbers come from; parts scaled from a drawing are marked approximate. Browser version: three.js (WebGL) with a flat front/side fallback; Flet app: front and side views plus **Open 3D view**. |
| **Strings** *(in testing)* | **Hidden by default** - turn it on under **Settings → Features in testing**; it then shows an "in testing" banner. String sizing + 2D wiring diagram for 2- and 3-MPPT string inverters. Inverter classes built from published limits: CPS datasheets / manual (14/20 kW 600 V; 23/28 and 50/60 kW 1000 V) and the Solectria PVI TL guide (25 kW 208 V, 36 kW); module classes from PERC, TOPCon, legacy poly and CdTe thin film (datasheet values editable). Connection styles: fused input per string, Y-branch (2 per input), external combiner → fuse-bypass. Draws every module, + / - home-run, fuse, Y node, combiner, MPPT block, DC/AC stage and 3-phase output; checks cold Voc (NEC 690.7), hot / cold Vmp vs the MPPT window, MPPT current and Isc, fusing and back-feed (690.8 / 690.9), per-MPPT and total PV power and DC/AC. Auto-size fills the MPPTs toward a target DC/AC. |
| **Reference** | *Specs* per product. *Commissioning* checklists. *Comms*: CPS RS485/FlexOM, CPS accessories, SolarEdge monitoring alerts / mismatch report and EMI, AlsoEnergy weather-station wiring and Stem logger networking, SolarEdge options/SunSpec/API, Solectria PVI RS485 and XGI Ethernet clusters with third-party DAS, SunSpec PLC rapid shutdown (Tigo vs APsmart limits, Solectria certified pairs), mixed sites. |
| **Quick / Detailed** | Quick shows short steps. Detailed adds causes, the full procedure and a background explanation. Background text is always labeled **not from manual**. |

Every step cites its source: **manual page** (plus PDF page for CPS), or **document + section + revision** for web documents, with a link to the source.

Coverage limits: Solectria XGI 1500-175/200 and larger are utility-scale models and are not included. Older Solectria PVI TL units (PVI 14-28TL, earlier PVI 36/50/60TL revisions) use similar LCD messages, but check the manual for your revision.

---

## 0 · Browser version and the website (`docs/`)

GitHub Pages serves the `docs/` folder at https://asarabiapersonal.github.io/SolarTroubleshooter/. Everything in it is generated by `tools/build_web.py`. Same data pack, same Strings math (cross-checked against `pvcalc.py` on 3,240 combinations) and same look as the Flet app:

| File in `docs/` | What it is |
|---|---|
| `index.html` + `manifest.webmanifest`, `sw.js`, icons | The installable app (offline cache via a service worker). |
| `Inverter-Troubleshooter.html` | One self-contained file (~680 KB) that runs from a local file with no network. |
| `Inverter-Troubleshooter-web.zip` | Both of the above plus `READ-ME.txt`. |
| `pack.json` | The update feed for downloaded copies and the Flet app. |

**Publish a change** (content or web code in `web/src/`):

```powershell
py tools\build_pack.py              # only if the content changed
py tools\build_web.py --site docs   # rebuilds docs/ (and web/dist/)
git add -A; git commit -m "Update"; git push
```

GitHub Pages republishes within a minute or two. The site address is set in `SITE_URL` at the top of `tools/build_web.py` (and the Flet default in `src/cps/store.py`). Change both if the repo moves.

Settings and any downloaded data pack are kept in each browser only.

## 1 · Run it on your PC (fastest)

```powershell
cd cps_troubleshooter
py -m pip install flet==1.1.4
py src\main.py
```

## 2 · Build a Windows app (.exe)

You need **Visual Studio 2022** with the *Desktop development with C++* workload. Flet downloads Flutter itself the first time.

```powershell
py -m pip install "flet[all]==1.1.4"
flet build windows
```

The output is in `build\windows\`. Copy that whole folder to any Windows PC or Windows tablet.

## 3 · Build an Android tablet app (.apk)

```powershell
flet build apk
```

The first build downloads the Android SDK and JDK automatically, so it takes a while. To install the result:

1. Copy `build\apk\*.apk` to the tablet.
2. Allow *Install unknown apps*.
3. Open the APK.

## 4 · Updating content

All troubleshooting content lives in one authoring file, `tools/build_pack.py`:

1. Edit it.
2. Run `py tools\build_pack.py` (Solectria, Tigo and APsmart content lives in `tools\_brands_sol_rsd.py`; the CPS 25 kW, accessory, newer SolarEdge and AlsoEnergy content in `tools\_new_nov28.py`; the 3D models in `tools\_models3d.py` - it loads all three). The integrity checks catch broken links between guide steps, unknown models/documents, unreachable steps and characters the bundled fonts can't draw.
3. The script writes `src/data/pack.json`. Rebuild the app.

**Over-the-air content updates (optional).** You don't have to reinstall the app to update content:

1. Bump `PACK_VERSION` in `tools/build_pack.py` and run the script.
2. Run `py tools\build_web.py --site docs`, then commit and push. GitHub Pages publishes the new `docs/pack.json`.
3. In the app, tap **Settings → Check for update**. The Update URL already points at this site; any other https `pack.json` works too.

The app validates the download before using it and keeps the bundled pack as a fallback.

**Info requests.** Set an email under **Settings**. **Request info** on any fault then opens a pre-filled email with the code, model, steps and source page.

## 5 · Testing

`tests/` has the automated visual checks used during development:

```bash
CPS_WEB=1 python src/main.py          # serve the UI on :8560
python tests/sweep.py 412x915,1280x800 # render every code and guide step, flag render failures
python tests/shoot.py OUT "/fault/sca-iso?mode=detailed" --sizes 800x1280
python -m pytest tests/                 # hand-checked string-sizing numbers and °C -> °F conversions

python tools/check_pvcalc_js.py        # browser == Python: string math and °F conversions (needs Node.js)
python web/tests/sweep_web.py          # every screen at 5 widths x light/dark: overflow, clipping, overlap, JS errors
python web/tests/interact_web.py       # clicks through search, guides, LEDs, 3D viewer, Strings, settings, update, offline install
```

## Project layout

```
src/main.py            entry point
src/cps/app.py         routing, theme, header, navigation (rail on wide / bottom bar on narrow)
src/cps/screens.py     Lookup, Guides, Reference, Settings tabs
src/cps/strings_view.py  Strings tab (controls + canvas wiring diagram)
src/cps/pvcalc.py      string-sizing math (pure Python, unit-tested)
src/cps/pv_presets.py  inverter and module classes with sources
src/cps/article_view.py  Reference articles (comms, third-party monitoring)
src/cps/fault_view.py  code detail screen
src/cps/flow_view.py   guided troubleshooting runner
src/cps/leds_view.py   LED decoders (CPS, FlexOM, SolarEdge) with animated flash timing
src/cps/model3d_view.py  3D tab: front / side views drawn from the model parts, link to the 3D viewer
src/cps/data.py        pack loading, validation, search, update download
src/cps/theme.py       colors, light/dark palettes, glass tokens
src/cps/widgets.py     shared building blocks (glass panels, lit buttons, callouts, chips)
src/data/pack.json     generated content (do not hand-edit; use tools/build_pack.py)
src/assets/            icon, fonts (DejaVu: symbol fallback and monospace codes),
                       bg_light.jpg / bg_dark.jpg ambient-light backgrounds
tools/_brands_sol_rsd.py   Solectria, Tigo and APsmart content (loaded by build_pack.py)
tools/_new_nov28.py        CPS SCA25 + accessories, SolarEdge notes, AlsoEnergy / Stem (loaded by build_pack.py)
tools/_models3d.py         3D model part lists in mm, from the manuals' dimension drawings
tools/build_three.py       bundles three.js r187 (web/three, npm) into web/src/vendor/three3d.js
tools/make_backgrounds.py  re-renders the two backgrounds (colors and light positions at the bottom)
tools/build_web.py     builds the browser version into web/dist/ (inlines pack, icons, backgrounds)
web/src/               browser version: core.js (data, search, storage), ui.js, screens.js, detail.js,
                       leds.js, pvcalc.js + strings.js (Strings tab, SVG diagram), model3d.js (3D viewer),
                       main.js, app.css, icons.json, vendor/three3d.js (three.js, loaded only when a 3D view opens)
web/tests/             browser layout sweep and interaction tests
```

**Look.** Panels are frosted glass lit from the top-left: translucent fill, a thin rim light and a soft shadow, over a pre-rendered ambient-light background. Primary buttons, selected chips, brand badges and lit LEDs carry a soft glow. There is no live blur, so scrolling stays smooth on tablets. Glass strength is set in `theme.py` (`glass_hi`, `glass_lo`, `chrome_*`, `chip`).

> Steps are condensed from the CPS manuals and SolarEdge documents listed in the app. Always follow site safety rules, NFPA 70E, and the current manufacturer documentation.

## Licenses and credits

- Code: MIT (see `LICENSE`).
- Icons: Google Material Symbols, Apache 2.0 (`web/src/ICONS-LICENSE.txt`).
- 3D viewer: three.js r187, MIT (`web/src/vendor/THREE-LICENSE.txt`).
- Fonts used by the Flet app: DejaVu (`src/assets/fonts/DEJAVU-LICENSE.txt`).
- Product names and trademarks belong to their owners. This project is not affiliated with Chint Power Systems, SolarEdge, Yaskawa Solectria Solar, Tigo, APsmart, AlsoEnergy, Stem or Apogee. Troubleshooting steps are condensed from their published documentation, each with a page or section reference. Always use the current manufacturer documentation.
