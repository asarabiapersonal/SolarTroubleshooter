"""Bundle the parts of three.js the 3D viewer needs into web/src/vendor/three3d.js.

    cd web/three && npm install        # once: three 0.187.0 + esbuild (versions pinned in package.json)
    python tools/build_three.py

The output is committed, so build_web.py never needs Node. It is an IIFE that defines `T3`
(T3.Scene, T3.WebGLRenderer, T3.OrbitControls, ...). build_web.py wraps it in a function so the
code only runs when a 3D view is first opened.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THREE_DIR = ROOT / "web" / "three"
OUT = ROOT / "web" / "src" / "vendor" / "three3d.js"


def main() -> int:
    esbuild = THREE_DIR / "node_modules" / ".bin" / ("esbuild.cmd" if sys.platform == "win32" else "esbuild")
    if not esbuild.exists():
        print("Run `npm install` in web/three first.", file=sys.stderr)
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(esbuild), "entry.js", "--bundle", "--minify", "--format=iife", "--global-name=T3",
                    "--target=es2018,safari13", "--legal-comments=inline", f"--outfile={OUT}"], cwd=THREE_DIR, check=True)
    (OUT.parent / "THREE-LICENSE.txt").write_bytes((THREE_DIR / "node_modules" / "three" / "LICENSE").read_bytes())
    print(f"wrote {OUT}  {OUT.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
