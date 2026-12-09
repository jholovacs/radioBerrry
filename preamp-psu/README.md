# Radioberry Preamp PSU

KiCad **10** project for a PCBWay-assemblable sidecar supply:

**VIN 13.8 V typ (acceptable 9–28 VDC)** → **VOUT adjustable 1.2–12 VDC** hardware capacity @ ≥1.5 A (firmware typically clamps **5.0–8.0 V** for the AURSINC/Radioberry preamp), with on-board **ESP32-WROOM-32E**, **USB-C** firmware upload (CP2102N), MCP4725 setpoint, INA219 voltage/current telemetry, and high-side enable. Silk includes **Holovacs / KJ5SKJ**.

## Layout

| Path | Role |
| --- | --- |
| `preamp-psu.kicad_pro` | Project |
| `preamp-psu.kicad_sch` | Root hierarchy |
| `sheets/*.kicad_sch` | Input, 5V/3V3, ADJ+DAC, ESP32+USB, sense/enable |
| `preamp-psu.kicad_pcb` | 100×80 mm 2-layer board, parts placed |
| `preamp-psu.kicad_dru` | PCBWay-oriented clearance/track rules |
| `bom/preamp-psu-bom.csv` | Turnkey BOM (MPN + LCSC); see `bom/README.md` |
| `bom/preamp-psu-bom-pcbway.csv` | Placeable-only BOM for PCBWay PCBA upload |
| `export/` | ERC/DRC reports, netlist, Gerber notes |
| `scripts/generate_*.py` | Regenerators (schematic / PCB) |
| `enclosure/` | 3D-printable case (Powerpole VIN, barrel VOUT, USB-C) |

## Block diagram

```
13.8V -> PTC/Schottky/bulk -> VIN
  VIN -> XL1509-5.0 -> +5V -> AMS1117-3.3 -> +3V3 -> ESP32 / I2C
  VIN -> LM2596S-ADJ -> VADJ --INA219 shunt--> P-FET enable -> ferrite -> VOUT
  MCP4725 (I2C) -> FB inject (R1/R2/R3) on LM2596
  USB-C -> CP2102N -> ESP32 UART (BOOT/EN auto-reset)
```

## Understand the hardware

**[DESIGN.md](DESIGN.md)** — every component, net, and how power/control flow through the board (written for a first-time reader).

Bring-up / flash / fault tables: **[BRINGUP.md](BRINGUP.md)**.

## Human inspection (start here)

See **[export/INSPECTION.md](export/INSPECTION.md)** and `export/previews/` (`top.png`, `iso.png`, `silk_cu.png`).

**PCB + `scripts/build_finished_board.py` are the Rev A source of truth.** Schematic sheets document intent only — never *Update PCB from Schematic*.

Hard fab gates: **0 shorts**, **0 track crossings**, then `scripts/verify_board.py`. Pipeline and waivers: [export/PCBWAY.md](export/PCBWAY.md).

## Open in KiCad (optional)

1. Open `preamp-psu.kicad_pro` in KiCad 10.
2. For layout edits: change placement/nets in `build_finished_board.py` (or Pcbnew carefully) → FreeRouter → `finish_routing.py` → DRC.

### Regenerate (optional)

```bash
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/generate_project.py
"/c/Program Files/KiCad/10.0/bin/python.exe" preamp-psu/scripts/generate_pcb.py
```

## FreeRouter workflow

Do **not** *Update PCB from Schematic*. Nets come from `build_finished_board.py`.

Preferred CLI path (see [export/PCBWAY.md](export/PCBWAY.md)):

`build_finished_board.py` → `run_freerouting.py` → `finish_routing.py` → DRC → `verify_board.py` → `finalize_and_render.py`.

CLI DRC:

```bash
kicad-cli pcb drc -o preamp-psu/export/drc.rpt --format report --severity-error --severity-warning preamp-psu/preamp-psu.kicad_pcb
```

## PCBWay submission

Suggested stackup: **2-layer, 1.6 mm, ENIG, green solder mask**.

1. Finish routing + DRC clean.
2. Export Gerbers + drill (`File → Fabrication Outputs` or `kicad-cli pcb export gerbers/drill`).
3. Export pick-and-place (CPL) and BOM (`bom/preamp-psu-bom.csv` as starting point).
4. Upload to PCBWay **PCB + SMT Assembly**. Prefer their basic/extended library equivalents where stocked; ESP32-WROOM-32E and USB-C are commonly available.
5. Assembly notes:
   - USB-C mid-mount on board edge
   - ESP32 antenna keepout marked on Cmts.User — keep copper/metal clear above the module antenna
   - Enable defaults **OFF** until firmware asserts GPIO

### Export checklist

```text
export/gerbers/*.gbr + .drl
export/preamp-psu-pos.csv   (CPL)
bom/preamp-psu-bom.csv
export/preamp-psu.net       (optional IPC / internal)
```

## Specs, flash, test & troubleshoot

See **[BRINGUP.md](BRINGUP.md)** for:

- Electrical specs and firmware defaults (ENABLE off, 5.0–8.0 V clamp)
- Test-point map, ESP32 GPIO / I²C addresses
- CP2102N flash (esptool / Arduino / ESPHome) and BOOT/EN buttons
- Step-by-step bring-up and fault tables (rails, USB, I²C, VOUT)

### Buttons (silk)

| Silk | Ref | Function |
| --- | --- | --- |
| **BOOT** | SW1 | Grounds GPIO0 — hold for download mode |
| **EN** | SW2 | Grounds EN — tap to reset; hold BOOT + tap EN if auto-reset fails |

### Quick bring-up

1. 13.8 V no load — TP2 (+5 V), TP3 (+3.3 V); TP6 ≈ 0 (ENABLE off)
2. USB-C → flash ESP32 (keep GPIO4 low)
3. DAC mid (~6.5 V) → ENABLE → measure TP6 / J3; calibrate **5.0–8.0 V**
4. Preamp load; compare INA219 to a meter

## Callsign / project

KJ5SKJ — part of [radioBerry](../README.md) accessories.
