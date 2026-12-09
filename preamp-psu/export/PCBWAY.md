# PCBWay fab + assembly notes

## Board

- Size: **120 × 90 mm**
- Layers: 2
- Thickness: 1.6 mm
- Surface finish: ENIG (recommended for USB-C + fine-pitch QFN/ESP32)
- Min track/clearance designed for: 0.15 mm (6 mil)
- Min drill (general): 0.3 mm

## Source of truth

**PCB + `scripts/build_finished_board.py`** own connectivity for Rev A.  
Do **not** run *Update PCB from Schematic* — schematic sheets are documentation only and will destroy the routed netlist.

Rebuild pipeline:

```bash
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/build_finished_board.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/run_freerouting.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/finish_routing.py
kicad-cli pcb drc -o preamp-psu/export/drc.rpt --format report --severity-error --severity-warning --refill-zones preamp-psu/preamp-psu.kicad_pcb
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/verify_board.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/finalize_and_render.py
```

## Waivers (document in order notes)

1. **ESP32-WROOM (U5) pad 39** thermal vias are **0.20 mm** drill (module footprint). PCBWay min-hole rule is 0.30 mm — accept as footprint-limited or ask fab to drill as specified.
2. **J2 A8/B8** are intentional no-connects (`NC_A8` / `NC_B8`) — do not short.
3. Remaining DRC `unconnected_items` that cite Zone @ (1,1) are GND pour island / F↔B rats — critical nets are gated by `verify_board.py` (PASS).
4. Some Power-class segments near fine-pitch pads remain &lt; 0.8 mm for fan-out — bulk VIN/VOUT/+5V runs are widened where length ≥ 3 mm.
5. **TP3 (+3V3)** is placed at **(60, 55)** inside the +3V3 pour (not on the south TP row) so it does not fight VADJ/FB routing.

## Confidence gates (frozen Rev A)

| Gate | Status |
| --- | --- |
| `shorting_items` | **0** |
| `tracks_crossing` | **0** |
| `verify_board.py` | **PASS** (VIN, GND, +5V, +3V3, VADJ, VOUT, SDA/SCL, USB_DP/DM, ENABLE) |
| Fab pack | Fresh gerbers + drill + CPL; **no ETH leftovers** |

## Before upload

1. Confirm DRC hard gates above.
2. Eyeball `export/previews/silk_cu.png` / Gerber viewer.
3. Upload Gerbers + drill + CPL; use `bom/preamp-psu-bom.csv`.

### Example CLI exports (KiCad 10)

```bash
mkdir -p preamp-psu/export/gerbers
kicad-cli pcb export gerbers --output preamp-psu/export/gerbers/ preamp-psu/preamp-psu.kicad_pcb
kicad-cli pcb export drill --output preamp-psu/export/gerbers/ preamp-psu/preamp-psu.kicad_pcb
kicad-cli pcb export pos --format csv --units mm --side both \
  --output preamp-psu/export/preamp-psu-pos.csv preamp-psu/preamp-psu.kicad_pcb
```

## Assembly

- Full SMT preferred.
- ESP32-WROOM-32E antenna toward top keepout (Cmts.User).
- USB-C HRO TYPE-C-31-M-12 (or PCBWay stock mid-mount equivalent).
- Enable defaults **OFF** until firmware asserts GPIO4.
