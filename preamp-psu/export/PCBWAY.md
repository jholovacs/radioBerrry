# PCBWay fab + assembly notes (turnkey Rev A)

## Board

- Size: **100 × 80 mm**
- Layers: **2**
- Thickness: **1.6 mm**
- Surface finish: **ENIG** (USB-C + QFN + ESP32 module)
- Solder mask / silkscreen: green / white (or PCBWay default)
- Min track/clearance designed for: **0.15 mm** (6 mil)
- Min drill (general): **0.3 mm** (see ESP32 via waiver below)

## Upload set

| File | Path |
| --- | --- |
| Gerbers + drill | `export/gerbers/` |
| Pick-and-place (CPL) | `export/preamp-psu-pos.csv` (54 top-side refs) |
| BOM (placeable) | `bom/preamp-psu-bom-pcbway.csv` — SMT + THT, LCSC locked |
| Full BOM (incl. DNP) | `bom/preamp-psu-bom.csv` |
| BOM notes | `bom/README.md` |

## Turnkey PCBA

**Intent:** fully assembled boards, no customer-supplied parts.

| Class | Count | Action |
| --- | --- | --- |
| SMT | 52 | PCBWay pick-and-place, top only |
| THT | 2 | **J1**, **J3** screw terminals — selective solder or hand after SMT |
| DNP | 10 | **TP1–TP6**, **H1–H4** — not in placeable BOM |

### Order notes (paste into PCBWay)

```
preamp-psu Rev A — Holovacs / KJ5SKJ
- PCBA turnkey from bom/preamp-psu-bom-pcbway.csv (LCSC column).
- All parts top side except J1/J3 THT screw terminals (selective/hand solder).
- Do NOT place TP1–TP6 or H1–H4 (pads/holes only).
- U5 ESP32-WROOM-32E: PCB antenna toward TOP edge (Cmts.User keepout) — do not substitute UE/U.FL variant.
- J2 HRO TYPE-C-31-M-12 mid-mount USB-C (or footprint-compatible mid-mount). Pads A8/B8 are intentional NC — do not short.
- U4 must be MCP4725A0 (I2C 0x60). R13 must be 0.05 ohm shunt.
- ESP32-WROOM thermal vias under pad 39 are 0.20 mm drill (footprint-limited); please drill as in Gerbers / accept waiver vs 0.30 mm house min.
- DRC unconnected zone islands on GND are expected; critical nets verified.
- ENABLE defaults OFF (R15 pull-down); no firmware loaded by fab unless requested.
```

### Assembly checklist for you

1. Hard gates still green: **0** shorts / **0** crossings; `verify_board.py` PASS.
2. Eyeball `export/previews/top.png` + Gerber viewer.
3. Start PCBWay **PCB + Assembly**; upload gerbers, CPL, `preamp-psu-bom-pcbway.csv`.
4. When BOM review opens, accept only footprint/rating-equivalent substitutes per `bom/README.md`.
5. Qty: order extras if you want spares; first article bring-up per `../BRINGUP.md`.

## Source of truth

**PCB + `scripts/build_finished_board.py`** own connectivity.  
Do **not** *Update PCB from Schematic*.

Rebuild pipeline:

```bash
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/build_finished_board.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/run_freerouting.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/finish_routing.py
kicad-cli pcb drc -o preamp-psu/export/drc.rpt --format report --severity-error --severity-warning --refill-zones preamp-psu/preamp-psu.kicad_pcb
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/verify_board.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/finalize_and_render.py
```

## Waivers

1. **U5 pad 39** thermal vias **0.20 mm** drill (module footprint).
2. **J2 A8/B8** intentional no-connects.
3. Remaining DRC `unconnected_items` on GND zones — ignore if verify PASS.
4. Some power fan-outs &lt; 0.8 mm near fine-pitch pads.
5. **TP1–TP6** south edge net labels only (no parts).

## Confidence gates

| Gate | Status |
| --- | --- |
| `shorting_items` | **0** |
| `tracks_crossing` | **0** |
| `verify_board.py` | **PASS** |
| Turnkey BOM ↔ CPL | **54 / 54** placeable refs matched |
