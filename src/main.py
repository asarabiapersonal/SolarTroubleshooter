"""CPS Inverter Troubleshooter - offline field guide for CPS string inverters.

Run on a PC:      flet run src/main.py          (or: python src/main.py)
Build Windows:    flet build windows
Build Android:    flet build apk
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import flet as ft  # noqa: E402

from cps.app import App  # noqa: E402


def main(page: ft.Page):
    App(page)


if __name__ == "__main__":
    # CPS_WEB=1 serves the UI to a browser instead of opening a window.
    # Add CPS_HOST=0.0.0.0 to reach it from a phone/tablet on the same Wi-Fi.
    if os.environ.get("CPS_WEB"):
        ft.run(main, view=ft.AppView.WEB_BROWSER, port=int(os.environ.get("CPS_PORT", "8560")),
               host=os.environ.get("CPS_HOST") or None, assets_dir="assets", no_cdn=True)
    else:
        ft.run(main, assets_dir="assets")
