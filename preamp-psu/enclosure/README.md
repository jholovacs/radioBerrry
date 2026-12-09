# preamp-psu enclosure

3D-printable case for the **100 × 80 mm** Rev A board (`../preamp-psu.kicad_pcb`).

Source of truth: [`preamp-psu-case.scad`](preamp-psu-case.scad).

![Assembly](renders/assembly.png)

| Base | Lid |
| --- | --- |
| ![Base](renders/base.png) | ![Lid](renders/lid.png) |

Printed outer size is about **121 × 109 × 29 mm** (XYZ, including lid).

## Layout

```
           rear (−Y)  ESP32 antenna / keepout
        ┌────────────────────────────────────┐
 USB-C  │                                    │  barrel
 (J2)   │         PCB 100 × 80               │  VOUT
 left   │                                    │  (→ J3)
        └────────────────────────────────────┘
           front (+Y)  Powerpole VIN (→ J1)
```

| Face | Connector | Notes |
| --- | --- | --- |
| Left (−X) | USB-C | Cutout aligned to onboard mid-mount **J2** |
| Front (+Y) | Anderson Powerpole pair | Shack **13.8 V** VIN; pigtail to **J1** |
| Right (+X) | 5.5×2.1 mm barrel | Preamp **VOUT**; pigtail to **J3** |

PCB screw terminals stay on the board — the panel parts are chassis-wired.

## Print

```bash
make stl          # base + lid + Powerpole clip
make renders      # PNG previews (needs OpenSCAD GUI/CGAL)
```

Or manually:

```bash
openscad -o stl/base.stl -D 'part="base"' preamp-psu-case.scad
openscad -o stl/lid.stl  -D 'part="lid"'  preamp-psu-case.scad
openscad -o stl/powerpole_clip.stl -D 'part="powerpole_clip"' preamp-psu-case.scad
```

| Setting | Suggestion |
| --- | --- |
| Material | PETG (desk / warm shack) or PLA for fit-check |
| Layer | 0.2 mm |
| Walls | ≥3 perimeters |
| Infill | 20–30% |
| Supports | Usually none (print base open-up, lid label-up) |

## Hardware BOM

| Item | Qty | Notes |
| --- | --- | --- |
| Printed base + lid | 1 each | |
| Powerpole retainer clip | 1 | `stl/powerpole_clip.stl` — optional face plate |
| Anderson PP15/30/45 housings | 2 | Red + black, standard stack |
| Powerpole contacts | 2 | 30 A typical for 13.8 V @ ≤3 A |
| Panel barrel jack 5.5×2.1 | 1 | Centre-positive recommended; match preamp |
| M3 × 8–10 mm | 4 | Lid → corner bosses |
| M3 × 8–10 mm | 4 | PCB → standoffs (optional nuts under floor) |
| Zip ties | 2 | Strain-relief posts near Powerpole / barrel |
| Short wire | — | Panel → J1 / J3 screw terminals |

## Fit notes

- Standoffs match board holes **H1–H4** at (4,4), (96,4), (4,76), (96,76) mm.
- USB-C cutout assumes the HRO mid-mount on the left edge (`usb_cy` ≈ 18); tweak `usb_cy` / `usb_cut_*` if you change the connector.
- Powerpole cutout is a vertical red/black stack; adjust `pp_cx`, `pp_cut_w`, `pp_cut_h` for your retainer.
- Barrel hole is Ø **8.2 mm** (common 5.5×2.1 panel jack). Confirm your jack’s bushing before printing.
- Lid hex vents stay denser over the power section; the antenna end of the board is toward the rear wall with lighter plastic and intake slots — keep metal away from the ESP32 keepout.

## Tuneables (Customizer)

Open the `.scad` in OpenSCAD Customizer: wall thickness, margins, Powerpole / barrel positions, heat-set inserts (`use_heatset_inserts`), and clearances.
