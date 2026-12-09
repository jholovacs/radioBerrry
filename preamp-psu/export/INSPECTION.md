# Human inspection pack — preamp-psu Rev A

Open these first (no KiCad skill required):

| File | What you’re looking at |
| --- | --- |
| [previews/top.png](previews/top.png) | Top 3D view — parts + silk |
| [previews/bottom.png](previews/bottom.png) | Bottom copper |
| [previews/iso.png](previews/iso.png) | Isometric overview |
| [previews/silk_cu.png](previews/silk_cu.png) | Silk + copper inspection |
| [previews/f_cu.svg](previews/f_cu.svg) | Top copper only |
| [previews/b_cu.svg](previews/b_cu.svg) | Bottom copper only |
| [../bom/preamp-psu-bom-pcbway.csv](../bom/preamp-psu-bom-pcbway.csv) | Turnkey PCBA BOM (LCSC locked) |
| [preamp-psu-pos.csv](preamp-psu-pos.csv) | Pick-and-place |
| [gerbers/](gerbers/) | Gerber + drill set |
| [drc.rpt](drc.rpt) | Latest DRC report |

## Confidence gates (Rev A) — frozen

| Gate | Result |
| --- | --- |
| Shorts / crossings | **0** `shorting_items`, **0** `tracks_crossing` |
| Critical nets | `scripts/verify_board.py` **PASS** |
| Fab pack | Fresh gerbers/CPL/BOM; no ETH leftovers |
| Waivers | Listed in [PCBWAY.md](PCBWAY.md) |

**Source of truth:** PCB + `scripts/build_finished_board.py`. Schematic sheets are documentation — do not push sch→PCB.

## What this board is

**100 × 80 mm** sidecar PSU (Holovacs / **KJ5SKJ**):

- **J1** `VIN` — **13.8 V typ**, acceptable **9–28 VDC**
- **J3** `VOUT adj` — hardware **1.2–12 VDC** (firmware clamp **5–8 V** typical)
- **J2** USB-C firmware (CP2102N)
- **U5** ESP32-WROOM-32E
- **BOOT** (SW1) / **EN** (SW2) — silk next to the tactiles; manual download / reset
- **U1/L1** 5 V · **U2** 3.3 V · **U3/L2/C8** ADJ buck
- **U4** MCP4725 set · **U7** INA219 monitor · **Q3** enable FET
- **TP1–TP6** south row (VIN / 5V / 3V3 / VADJ / FB / VOUT)

## How it works

Component-by-component nets and roles: **[../DESIGN.md](../DESIGN.md)**.

## Bring-up / flash / troubleshoot

Full procedure, specs, and fault tables: **[../BRINGUP.md](../BRINGUP.md)**.

1. 13.8 V no load — TP2 (+5V), TP3 (+3V3)
2. USB-C enumerate; flash ESP32 (ENABLE off)
3. DAC mid-range; ENABLE; measure TP6; calibrate 5–8 V
4. Preamp load; confirm INA219 vs meter

## Rebuild

See [PCBWAY.md](PCBWAY.md) pipeline (`build_finished_board` → FreeRouter → `finish_routing` → DRC → `verify_board` → `finalize_and_render`).
