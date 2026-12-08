# Radioberry enclosure (AURSINC Pi 4B + HAT + preamp V2)

3D-printable case for a genuine **AURSINC** Radioberry on a Raspberry Pi 4 Model B with the matching preamp / PA board stacked on top.

## What you get

| Piece | File | Role |
| --- | --- | --- |
| Base | `stl/base.stl` | Tub with Pi standoffs, port cutouts, RF jumper bay, vents |
| Lid | `stl/lid.stl` | 50 mm exhaust fan mount + hex vents |

Source of truth: `radioberry-case.scad`.

![Assembly preview](renders/assembly.png)

Printed size is about **149 × 82 × 69 mm** (XYZ). The extra length opposite Ethernet is the internal RF jumper bay.

| Base | Lid |
| --- | --- |
| ![Base](renders/base.png) | ![Lid](renders/lid.png) |

## AURSINC layout this case assumes

```
        GPIO / rear                    8.4 VDC jack only
     ┌──────────────────────────────────────────────────┐
  RF │  [RX/TX SMA jumpers]  │ Pi + Radioberry + Preamp │ Eth/USB
 bay │     ~50 mm internal   │                          │ + ANT
     │     (stay inside)     │                          │ ≥10 mm hole
     └──────────────────────────────────────────────────┘
        power / HDMI / A/V
```

- Radioberry **RX/TX** SMAs face the **SD-card end** (opposite Ethernet). The kit SMA jumpers to the preamp live in the left bay and **do not** exit the case.
- Preamp **ANT** faces the **Ethernet/USB end** but is **recessed** (board does not reach the USB/Eth shells). The wall keeps that geometry and opens a **≥10 mm** hole (default Ø12 mm) so a cable can reach the board SMA.
- Rear (GPIO) wall has **one** service hole: **8.4 VDC** for the preamp (panel 5.5×2.1 jack or the AURSINC pigtail). No SDR-port holes there.

## Features

- All Pi 4B ports: USB-C, both micro-HDMI, 3.5 mm A/V, Gigabit Ethernet, USB 3 / USB 2, microSD (card swaps are easiest with the lid off because of the RF bay depth)
- Ethernet-end **ANT access hole** (≥10 mm, default 12 mm) for the recessed preamp SMA
- Rear **8.4 V** feed for the preamp (not from the Pi 5 V rail)
- 50 × 50 mm lid fan (40 mm M3 pattern, printed spoke guard) + intake slots

## Hardware BOM

| Item | Qty | Notes |
| --- | --- | --- |
| Printed base + lid | 1 each | PETG preferred near the PA |
| M2.5 × 8–10 mm | 4 | Pi into base standoffs |
| M3 × 8–12 mm | 4 | Lid into full-height corner posts in the base |
| M3 × 16–20 mm + nuts | 4 | Fan to lid |
| 50 × 50 mm 5 V fan | 1 | Kit fan; exhaust out the lid |
| Panel DC jack 5.5 × 2.1 mm | 1 | Or route the AURSINC 8.4 V pigtail through that hole |
| Antenna SMA cable | 1 | Reaches the recessed preamp ANT through the ≥10 mm wall hole |
| Kit RX/TX SMA jumpers | 2 | Radioberry ↔ preamp, coiled in the left bay |
| Rubber feet Ø10 mm | 4 | Underside wells |

## Print settings

- **Layer height:** 0.20 mm
- **Perimeters:** 3
- **Infill:** 25–30%
- **Supports:** none — base open-side up; lid mating-lip down (fan recess up)
- **Material:** PETG near the preamp FETs

```bash
openscad -o stl/base.stl -D 'part="base"' radioberry-case.scad
openscad -o stl/lid.stl  -D 'part="lid"'  radioberry-case.scad
```

Or: `make -C enclosure stl`

## Assembly

1. Mount the Pi on the four standoffs (M2.5). Stack Radioberry, then preamp, with the kit columns.
2. Dress the **RX and TX** SMA jumpers in the left bay — keep them inside; do not exit a wall.
3. Connect the antenna SMA through the Ethernet-end **≥10 mm** access hole to the recessed preamp ANT jack.
4. Install the rear **8.4 V** jack (or strain-relieve the AURSINC pigtail). Observe polarity on the preamp input.
5. Mount the 50 mm fan on the lid as **exhaust**. Close the lid with four M3 screws.
6. Power the Pi from USB-C; power the preamp from 8.4 V separately.

## Tuning

| Parameter | When to change |
| --- | --- |
| `rf_jumper_bay` | More/less room for the RX/TX loom (default 50 mm) |
| `ant_y_from_pi`, `ant_z_above_pcb` | After measuring your stacked ANT SMA centre |
| `ant_access_d` | Hole width for recessed ANT (must be ≥10 mm; default 12) |
| `dc_jack_x_from_pi`, `dc_jack_z_above_pcb` | Align with your pigtail/jack |
| `stack_clearance_z` | Lid clearance over heatsinks / fan leads |
| `include_mic_cutout` | Set `true` if you use the preamp MIC/PTT jack |
| `use_heatset_inserts` | M3 short inserts in lid bosses |

Coordinates match the Raspberry Pi 4 mechanical drawing: origin at the PCB corner near USB-C / SD, +X toward Ethernet, +Y toward GPIO.

## License

MIT — see `/LICENSE`. Raspberry Pi is a trademark of Raspberry Pi Ltd. Radioberry is the work of pa3gsb and contributors; AURSINC is a commercial build of that ecosystem.
