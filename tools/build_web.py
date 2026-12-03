"""Build the browser version: one self-contained HTML file + an installable (PWA) folder for iPhone / iPad.

    python tools/build_web.py
    python tools/build_web.py --artifact OUT_DIR   # also write OUT_DIR/index.html for an embedded viewer
                                                    # (in-memory routing: such viewers only pass plain #name hashes)
    python tools/build_web.py --site docs          # also refresh the GitHub Pages site in docs/
    --site-url URL                                  # where the site is hosted (default: SITE_URL below)

Outputs (web/dist/):
  Inverter-Troubleshooter.html     everything inlined - open from a file on any PC / Android / tablet, no network
  pwa/                             same page + manifest, service worker and icons - put on any https static host
                                   (GitHub Pages, Netlify, a NAS...) and "Add to Home Screen" on iOS for offline use
  Inverter-Troubleshooter-web.zip  both of the above + READ-ME.txt

The data pack (src/data/pack.json) and the Strings presets (src/cps/pv_presets.py) are the same ones the Flet app uses.
"""
from __future__ import annotations

import base64
import dataclasses
import hashlib
import io
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "web" / "src"
DIST = ROOT / "web" / "dist"
sys.path.insert(0, str(ROOT / "src"))

from cps.pv_presets import CONNECTIONS, INVERTERS, MODULES  # noqa: E402

SITE_URL = "https://asarabiapersonal.github.io/SolarTroubleshooter/"   # GitHub Pages address of docs/
JS_ORDER = ["core.js", "ui.js", "screens.js", "detail.js", "leds.js", "pvcalc.js", "monimport.js", "strings.js", "model3d.js", "main.js"]
TITLE = "Inverter Troubleshooter"


def js_json(obj) -> str:
    """JSON safe to inline in a <script> element."""
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return s.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def presets() -> dict:
    def inv(x):
        d = dataclasses.asdict(x)
        d["v_op"], d["v_full"] = list(x.v_op), list(x.v_full)
        return d
    return {"inverters": [inv(x) for x in INVERTERS], "modules": [dataclasses.asdict(x) for x in MODULES],
            "connections": [list(c) for c in CONNECTIONS]}


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def png_bytes(size: int, inner: float = 1.0, full_bleed: bool = False) -> bytes:
    """App icon at `size`. full_bleed: paint the icon's own orange gradient behind it so the corners are opaque
    (iOS and Android apply their own rounded / circular masks); `inner` shrinks the artwork into the safe zone."""
    from PIL import Image
    src = Image.open(ROOT / "src" / "assets" / "icon.png").convert("RGBA")
    if not full_bleed:
        im = src.resize((size, size), Image.LANCZOS)
    else:
        w, hh = src.size
        top, bot = src.getpixel((w // 2, int(hh * 0.04))), src.getpixel((w // 2, int(hh * 0.96)))
        im = Image.new("RGBA", (size, size))
        for y in range(size):
            t = y / max(1, size - 1)
            col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,)
            im.paste(col, (0, y, size, y + 1))
        n = int(round(size * inner))
        im.alpha_composite(src.resize((n, n), Image.LANCZOS), ((size - n) // 2, (size - n) // 2))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def page(pwa: bool, pack: dict, mem_route: bool = False, site_url: str = SITE_URL) -> str:
    css = (SRC / "app.css").read_text(encoding="utf-8")
    icons = json.loads((SRC / "icons.json").read_text(encoding="utf-8"))
    bg = {"light": data_uri(ROOT / "src" / "assets" / "bg_light.jpg", "image/jpeg"),
          "dark": data_uri(ROOT / "src" / "assets" / "bg_dark.jpg", "image/jpeg")}
    head_js = (f"const BUNDLED_PACK={js_json(pack)};\nconst ICONS={js_json(icons)};\nconst PRESETS={js_json(presets())};\n"
               f"const BG={js_json(bg)};\nconst USE_SW={'true' if pwa else 'false'};\n"
               f"const MEM_ROUTE={'true' if mem_route else 'false'};\n"
               f"const SITE_URL={js_json(site_url)};\nconst DEFAULT_UPDATE_URL={js_json(site_url + 'pack.json' if site_url else '')};\n")
    # three.js runs only when a 3D view opens: the bundle sits inside a function that model3d.js calls once
    three = (SRC / "vendor" / "three3d.js").read_text(encoding="utf-8")
    three_lic = (SRC / "vendor" / "THREE-LICENSE.txt").read_text(encoding="utf-8").replace("*/", "* /")
    loader = f"/* three.js r187 - bundled by tools/build_three.py\n{three_lic}*/\nfunction __loadT3() {{\n{three}\nreturn T3;\n}}\n"
    js = head_js + loader + "\n".join((SRC / f).read_text(encoding="utf-8") for f in JS_ORDER)
    assert "</script" not in js.lower(), "a JS source contains </script>"
    favicon = "data:image/png;base64," + base64.b64encode(png_bytes(64)).decode()
    pwa_head = ("<link rel=\"manifest\" href=\"manifest.webmanifest\">\n"
                "<link rel=\"apple-touch-icon\" href=\"apple-touch-icon.png\">\n"
                "<meta name=\"apple-mobile-web-app-capable\" content=\"yes\">\n"
                "<meta name=\"mobile-web-app-capable\" content=\"yes\">\n"
                "<meta name=\"apple-mobile-web-app-status-bar-style\" content=\"default\">\n"
                "<meta name=\"apple-mobile-web-app-title\" content=\"Inverter TS\">\n") if pwa else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#EEF2F7">
<meta name="description" content="Offline troubleshooting guide for CPS, SolarEdge and Solectria inverters, Tigo / APsmart rapid shutdown and AlsoEnergy monitoring, with 3D models. Data v{pack['version']}.">
<title>{TITLE}</title>
<link rel="icon" type="image/png" href="{favicon}">
{pwa_head}<style>
{css}
</style>
</head>
<body>
<div id="app"><noscript><p style="padding:24px;font:16px sans-serif">This guide needs JavaScript. Turn it on in your browser settings, then reload.</p></noscript></div>
<script>
{js}
</script>
</body>
</html>
"""


SW = """/* offline cache for the installed app - stale-while-revalidate, so a newer upload is picked up on the next launch */
const CACHE = "inverter-ts-%s";
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return;
  const name = "./" + url.pathname.split("/").pop();
  const key = name === "./" ? "./index.html" : name;
  if (!FILES.includes(key)) return;   // only the app shell is cached: pack.json update checks and downloads always use the network
  e.respondWith(caches.open(CACHE).then((c) => c.match(key).then((hit) => {
    const net = fetch(req).then((res) => { if (res && res.ok && res.type === "basic") c.put(key, res.clone()); return res; }).catch(() => hit);
    return hit || net;
  })));
});
"""

READ_ME = """INVERTER TROUBLESHOOTER - BROWSER VERSION (data pack v{ver})
=================================================================

1) ANY PC, ANDROID PHONE / TABLET, CHROMEBOOK
   Open "Inverter-Troubleshooter.html" in a browser (double-click on a PC; on Android open it from Files /
   Downloads with Chrome). It is one self-contained file - no internet needed, nothing to install.
   You can copy it to a USB stick, email it, or keep it in OneDrive / Google Drive.

2) iPHONE / iPAD (and Android, if you prefer an app icon)
   Open {site} in Safari -> Share -> "Add to Home Screen".
   After the first open it works with no connection. On Android Chrome use "Install app".
   (iOS won't run a local HTML file reliably - that's why phones install it from the web address.)
   To host your own copy instead, upload the "pwa" folder to any https host (GitHub Pages, Netlify Drop).

3) UPDATES
   Settings -> Check for update pulls the newest data pack from {site}pack.json
   (or any other https pack.json you enter). The bundled pack stays as the fallback.

4) 3D MODELS
   The 3D tab needs WebGL (any current browser). Where it isn't available the app shows flat front and side views.
   The models are simple shapes built from the manuals' dimension drawings - check the manual before you rely on a
   number for an installation.

Settings and any downloaded pack are stored in that browser only. Steps are condensed from the manufacturer
documents listed in Settings > Source documents - always follow the current manual, site rules and NFPA 70E.
3D viewer: three.js (MIT licence, see THREE-LICENSE.txt). Icons: Material Icons (Apache 2.0, see ICONS-LICENSE.txt).
"""


def manifest(ver: str) -> str:
    return json.dumps({
        "name": TITLE, "short_name": "Inverter TS", "description": f"Offline inverter & RSD troubleshooting guide (data v{ver})",
        "start_url": "./index.html", "scope": "./", "display": "standalone", "orientation": "any",
        "background_color": "#EEF2F7", "theme_color": "#0B4F7C",
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                  {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
    }, indent=2)


def main():
    arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    artifact_dir = Path(arg("--artifact")) if arg("--artifact") else None
    site_dir = Path(arg("--site")) if arg("--site") else None
    site_url = arg("--site-url") if arg("--site-url") is not None else SITE_URL
    if site_url and not site_url.endswith("/"):
        site_url += "/"
    pack = json.loads((ROOT / "src" / "data" / "pack.json").read_text(encoding="utf-8"))
    ver = pack["version"]
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "pwa").mkdir(parents=True)

    single = page(False, pack, site_url=site_url)
    (DIST / "Inverter-Troubleshooter.html").write_text(single, encoding="utf-8")

    pwa_html = page(True, pack, site_url=site_url)
    build_id = hashlib.sha256(pwa_html.encode()).hexdigest()[:10]
    pw = DIST / "pwa"
    (pw / "index.html").write_text(pwa_html, encoding="utf-8")
    (pw / "manifest.webmanifest").write_text(manifest(ver), encoding="utf-8")
    (pw / "sw.js").write_text(SW % f"{ver}-{build_id}", encoding="utf-8")
    (pw / "icon-192.png").write_bytes(png_bytes(192))
    (pw / "icon-512.png").write_bytes(png_bytes(512))
    (pw / "icon-maskable-512.png").write_bytes(png_bytes(512, inner=0.84, full_bleed=True))
    (pw / "apple-touch-icon.png").write_bytes(png_bytes(180, inner=1.0, full_bleed=True))
    (pw / ".nojekyll").write_text("")
    (DIST / "READ-ME.txt").write_text(READ_ME.format(ver=ver, site=site_url or "your hosted copy"), encoding="utf-8")
    shutil.copy(SRC / "ICONS-LICENSE.txt", DIST / "ICONS-LICENSE.txt")
    shutil.copy(SRC / "vendor" / "THREE-LICENSE.txt", DIST / "THREE-LICENSE.txt")

    zpath = DIST / "Inverter-Troubleshooter-web.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(DIST.rglob("*")):
            if f.is_file() and f != zpath:
                z.write(f, f.relative_to(DIST).as_posix())
    kb = lambda p: f"{p.stat().st_size / 1024:,.0f} KB"
    if artifact_dir:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        (artifact_dir / "index.html").write_text(page(False, pack, mem_route=True, site_url=site_url), encoding="utf-8")
        print(f"embedded-viewer page: {artifact_dir / 'index.html'} ({kb(artifact_dir / 'index.html')})")
    if site_dir:   # GitHub Pages site: the installable app + offline downloads + the update feed
        if site_dir.exists():
            for f in site_dir.iterdir():
                if f.is_file():
                    f.unlink()
        site_dir.mkdir(parents=True, exist_ok=True)
        for f in pw.iterdir():
            shutil.copy(f, site_dir / f.name)
        for n in ("Inverter-Troubleshooter.html", "Inverter-Troubleshooter-web.zip", "READ-ME.txt", "ICONS-LICENSE.txt", "THREE-LICENSE.txt"):
            shutil.copy(DIST / n, site_dir / n)
        shutil.copy(ROOT / "src" / "data" / "pack.json", site_dir / "pack.json")
        print(f"site: {site_dir} ({len(list(site_dir.iterdir()))} files) for {site_url}")
    print(f"data v{ver}  single file {kb(DIST / 'Inverter-Troubleshooter.html')}  pwa/index.html {kb(pw / 'index.html')}  zip {kb(zpath)}")


if __name__ == "__main__":
    main()
