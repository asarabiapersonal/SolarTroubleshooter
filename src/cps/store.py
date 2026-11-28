"""Small persisted settings store (JSON file in the app's private data folder)."""
from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULTS = {
    "mode": "quick",          # quick | detailed
    "theme": "system",        # system | light | dark
    "model": "all",           # all | sca | sc | flexom | sca2328
    "update_url": "https://asarabiapersonal.github.io/SolarTroubleshooter/pack.json",   # GitHub Pages (docs/pack.json)
    "support_email": "",
    "tech_name": "",
    "temp_unit": "F",         # F | C - manual values keep their original °C in brackets
    "strings_on": False,      # Strings sizing tool: hidden until it has been field-tested
}


def storage_dir() -> Path:
    # FLET_APP_STORAGE_DATA is set by Flet in packaged desktop / Android apps.
    base = os.environ.get("FLET_APP_STORAGE_DATA")
    p = Path(base) if base else Path.home() / ".cps_troubleshooter"
    p.mkdir(parents=True, exist_ok=True)
    return p


class Settings:
    def __init__(self):
        self.path = storage_dir() / "settings.json"
        self.data = dict(DEFAULTS)
        try:
            self.data.update(json.loads(self.path.read_text(encoding="utf-8")))
        except Exception:
            pass

    def __getitem__(self, k):
        return self.data.get(k, DEFAULTS.get(k))

    def set(self, k, v):
        self.data[k] = v
        try:
            self.path.write_text(json.dumps(self.data, indent=1), encoding="utf-8")
        except Exception:
            pass
