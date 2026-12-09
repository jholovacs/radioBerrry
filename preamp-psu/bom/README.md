# preamp-psu turnkey BOM

Source file: [`preamp-psu-bom.csv`](preamp-psu-bom.csv) — **one row per designator**, locked manufacturer / MPN / LCSC.

## Mount column

| Mount | Meaning |
| --- | --- |
| **SMT** | Pick-and-place (all top side) |
| **THT** | Through-hole — ask PCBWay for selective solder or hand solder (**J1**, **J3**) |
| **DNP** | Do not place — pads/holes only (**TP1–TP6**, **H1–H4**) |

## Upload to PCBWay PCBA

1. Gerbers + drill from `../export/gerbers/`
2. Centroid: `../export/preamp-psu-pos.csv`
3. This BOM CSV (filter out `Mount=DNP` rows if their form rejects them; keep THT rows)
4. Paste order notes from [`../export/PCBWAY.md`](../export/PCBWAY.md) § Turnkey PCBA

## Counts (Rev A 100×80)

| Class | Qty |
| --- | --- |
| SMT place | 52 |
| THT place | 2 (J1, J3) |
| DNP | 10 (6× TP + 4× H) |

## Substitutions

PCBWay / LCSC may substitute **equivalent package + rating**. Accept same footprint and equal-or-better voltage/current/tolerance. Do **not** substitute:

- **U4** must remain **MCP4725A0** (I²C address **0x60**)
- **U5** must remain **ESP32-WROOM-32E** with **PCB antenna** (not UE / U.FL)
- **J2** must remain mid-mount USB-C compatible with HRO TYPE-C-31-M-12 land
- **R13** must remain **0.05 Ω** (shunt calibration)
