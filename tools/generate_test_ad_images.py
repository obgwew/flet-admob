# Copyright 2026 obgwew
"""Regenerate the built-in desktop test-ad PNGs (needs Pillow).

Runs the three art scripts in ``tools/test_ad_art`` and copies the results to
``src/flet_admob/assets/desktop_test``.
"""

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE / "test_ad_art"
OUT = HERE.parent / "src" / "flet_admob" / "assets" / "desktop_test"

OUT.mkdir(parents=True, exist_ok=True)
for script in sorted(ART.glob("*.py")):
    subprocess.run([sys.executable, str(script)], check=True)
    png = script.with_suffix(".png")
    shutil.move(str(png), OUT / png.name)
    print("->", OUT / png.name)
