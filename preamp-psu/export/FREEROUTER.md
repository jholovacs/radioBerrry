# FreeRouter steps

Do **not** Update PCB from Schematic — nets are assigned by `scripts/build_finished_board.py`.

Preferred:

```bash
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/build_finished_board.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/run_freerouting.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/finish_routing.py
```

Manual equivalent:

1. Open `preamp-psu.kicad_pcb` in Pcbnew (after `build_finished_board.py`).
2. File → Export → Specctra DSN → `export/preamp-psu.dsn`.
3. Run FreeRouting; export session `export/preamp-psu.ses`.
4. File → Import → Specctra Session.
5. Run `finish_routing.py` (GND F/B + +3V3 pour, silk, widen).
6. DRC + `verify_board.py`.
