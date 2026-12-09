#!/usr/bin/env python3
"""Export Specctra DSN, run FreeRouting, import SES."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "export"
BOARD = ROOT / "preamp-psu.kicad_pcb"
DSN = EXPORT / "preamp-psu.dsn"
SES = EXPORT / "preamp-psu.ses"
LOG = EXPORT / "freerouting.log"
FREEROUTING = Path(r"C:\Users\jholo\AppData\Local\freerouting\freerouting.exe")


def main() -> None:
    EXPORT.mkdir(parents=True, exist_ok=True)
    board = pcbnew.LoadBoard(str(BOARD))
    print("export DSN", DSN)
    pcbnew.ExportSpecctraDSN(board, str(DSN))

    if SES.exists():
        SES.unlink()

    cmd = [
        str(FREEROUTING),
        "-de",
        str(DSN),
        "-do",
        str(SES),
        "-mp",
        "60",
        "-mt",
        "8",
    ]
    print("run", " ".join(cmd))
    with LOG.open("w", encoding="utf-8") as logf:
        proc = subprocess.run(cmd, stdout=logf, stderr=subprocess.STDOUT, text=True)
    print("freerouting exit", proc.returncode)

    if not SES.exists():
        raise SystemExit(f"No SES produced; see {LOG}")

    board = pcbnew.LoadBoard(str(BOARD))
    print("import SES", SES)
    pcbnew.ImportSpecctraSES(board, str(SES))
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD), board)
    print("saved", BOARD)


if __name__ == "__main__":
    main()
