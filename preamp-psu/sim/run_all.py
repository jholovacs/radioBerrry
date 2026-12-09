#!/usr/bin/env python3
"""Run all local sims: analytic, bring-up model, LTspice, PlatformIO firmware build."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIO = Path(os.environ.get("USERPROFILE", "")) / "AppData/Roaming/Python/Python314/Scripts/pio.exe"


def run(cmd: list[str], cwd: Path | None = None) -> int:
    print(f"\n### {' '.join(cmd)}")
    return subprocess.call(cmd, cwd=str(cwd) if cwd else None)


def main() -> int:
    rc = 0
    rc |= run([sys.executable, str(ROOT / "test_setpoint.py")])
    rc |= run([sys.executable, str(ROOT / "test_bringup.py")])
    rc |= run([sys.executable, str(ROOT / "run_ltspice.py")])

    pio = str(PIO if PIO.exists() else "pio")
    rc |= run([pio, "run", "-e", "esp32dev"], cwd=ROOT / "firmware")

    print("\nALL:", "PASS" if rc == 0 else "FAIL")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
