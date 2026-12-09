# Schematic status (Rev A)

## Role

`sheets/*.kicad_sch` + root `preamp-psu.kicad_sch` are **documentation**.  
They illustrate the block diagram (input → bucks → ADJ/DAC → ESP32/USB → sense/enable).

## Not the fab netlist

| Artifact | Role |
| --- | --- |
| `scripts/build_finished_board.py` | Places parts, assigns pad nets |
| `preamp-psu.kicad_pcb` | Routed copper (FreeRouter + finish) |
| `scripts/generate_project.py` | Regenerates **doc** sheets only |

**Never** run *Update PCB from Schematic* on the finished board.

## ERC

Hundreds of ERC hits (`pin_not_connected`, dangling globals, off-grid endpoints) are expected until pin-aware wiring is complete. Doc sheets now include:

- PCB-parity USB names (`USB_DP` / `USB_DM`)
- `PWR_FLAG` scaffolding on power rails per sheet
- No-connect markers on the ESP32/USB sheet for unused USB pads (PCB: `NC_A8` / `NC_B8`)

## Follow-on (Phase 4 progress)

1. ~~USB net name parity~~ done (`USB_DP`/`USB_DM`).
2. ~~PWR_FLAG / NC scaffolding helpers~~ in `generate_project.py` (`add_power_parity`).
3. Next: pin-aware sheet generator (query lib pin positions; attach wires/labels to real pins).
4. Goal: ERC meaningful as documentation parity — still **no** automatic sch→PCB overwrite.
