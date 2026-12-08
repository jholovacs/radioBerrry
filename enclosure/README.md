# Radioberry enclosure (Pi 4B + HAT + preamp)

3D-printable case for a Raspberry Pi 4 Model B with a Radioberry HAT and preamp / PA board stacked on top (AURSINC-style or the open-source [pa3gsb](https://github.com/pa3gsb/Radioberry-2.x) preamp).

## What you get

| Piece | File | Role |
| --- | --- | --- |
| Base | `stl/base.stl` | Tub with Pi standoffs, port cutouts, vents, lid bosses |
| Lid | `stl/lid.stl` | 50 mm exhaust fan mount, ANT access hole, hex vents |

Source of truth is the parametric model: `radioberry-case.scad`.

![Assembly preview](renders/assembly.png)

Printed size is about **108 × 84 × 69 mm** (XYZ). Height clears a Pi 4B + Radioberry + preamp stack with a 50 mm exhaust fan on the lid.

| Base | Lid |
| --- | --- |
| ![Base](renders/base.png) | ![Lid](renders/lid.png) |

## Features

- **Pi ports:** USB-C, both micro-HDMI, 3.5 mm A/V, Gigabit Ethernet, USB 3 / USB 2 stacks, microSD slot
- **Antenna:** Lid hole over the preamp edge-mount ANT SMA for a direct cable or right-angle adapter; optional rear-wall SMA bulkhead hole for a short internal jumper
- **Preamp power:** Rear-wall hole for a panel 5.5 × 2.1 mm DC jack (or the AURSINC pigtail as a strain-relieved cable exit) — intended for **8.4 VDC** (board range typically 6–8.4 V; not from the Pi 5 V rail)
- **MIC/PTT:** Optional 3.5 mm cutout on the rear wall (disable in the Customizer if your board has no jack)
- **Cooling:** 50 × 50 mm fan on the lid (40 mm M3 hole pattern, printed finger guard), intake slots on front / left / rear

## Hardware BOM

| Item | Qty | Notes |
| --- | --- | --- |
| Printed base + lid | 1 each | PETG preferred near the PA; PLA is fine for a shack RX/TX light-duty box |
| M2.5 × 8–10 mm screws | 4 | Pi into base standoffs |
| M3 × 8–12 mm screws | 4 | Lid into corner bosses (or heat-set inserts) |
| M3 × 16–20 mm screws + nuts | 4 | 50 mm fan to lid |
| 50 × 50 mm 5 V fan | 1 | The small fan shipped with many Radioberry kits; wire to the Radioberry fan header or a spare 5 V rail |
| Panel DC jack 5.5 × 2.1 mm | 1 | Centre-positive unless your supply/board say otherwise |
| SMA bulkhead jack (optional) | 1 | Fits rear hole; jumper to preamp ANT |
| Short SMA jumper (optional) | 1 | Board ANT → bulkhead |
| Stick-on rubber feet Ø10 mm | 4 | Seat in the underside wells |

## Print settings

- **Layer height:** 0.20 mm (0.16 mm if you want cleaner port edges)
- **Perimeters:** 3
- **Infill:** 25–30% gyroid or grid
- **Supports:** none required if you print base open-side up and lid fan-recess up
- **Material:** PETG for heat near the preamp FETs; avoid soft TPU for the shell
- **Orientation:** base floor on bed; lid with the mating lip down (fan recess faces up)

Generate fresh STLs after parameter tweaks:

```bash
openscad -o stl/base.stl -D 'part="base"' radioberry-case.scad
openscad -o stl/lid.stl  -D 'part="lid"'  radioberry-case.scad
```

Or: `make -C enclosure stl`

## Assembly

1. Fit the Pi on the four standoffs; secure with M2.5 screws. Do **not** power anything yet.
2. Stack Radioberry, then preamp, with the kit standoffs / columns. Connect RX/TX SMA jumpers between HAT and preamp as your board docs require.
3. Install the rear DC jack (or route the 8.4 V pigtail through that hole and knot/strain-relieve inside). Wire to the preamp power input — **observe polarity**.
4. Optional: mount an SMA bulkhead in the rear ANT hole and jumper to the preamp ANT jack. Otherwise leave the lid ANT hole clear for a direct cable.
5. Mount the 50 mm fan on the **outside** of the lid as exhaust (airflow out of the box). Guard is printed in the lid.
6. Drop the lid into the registration lip; fasten with four M3 screws.
7. Apply rubber feet. Power the Pi from USB-C as usual; power the preamp from the 8.4 V feed separately.

## Tuning the fit

Open `radioberry-case.scad` in OpenSCAD (Customizer) and adjust:

| Parameter | When to change it |
| --- | --- |
| `stack_clearance_z` | Lid hits the preamp / heatsink / fan wires — increase; too much rattle — decrease |
| `ant_x_from_pi`, `ant_y_from_pi`, `ant_z_above_pcb` | After you measure your stacked ANT SMA centre |
| `dc_jack_x_from_pi`, `dc_jack_z_above_pcb` | Align with your pigtail or barrel location |
| `include_mic_cutout` | Set `false` if unused |
| `include_ant_bulkhead` | Set `false` if you only use the lid ANT hole |
| `use_heatset_inserts` | Set `true` and use M3 short inserts in the lid bosses |
| `fan_cx_from_pi`, `fan_cy_from_pi` | Move the exhaust over the hottest area of your stack |

Coordinates match the Raspberry Pi 4 mechanical drawing: origin at the PCB corner near USB-C / SD, +X toward Ethernet, +Y toward GPIO.

Preamp ANT / power positions are taken from the open-source Radioberry preamp layout (65 × 56 mm HAT outline). AURSINC V2 clones are close but not identical — measure once and punch the Customizer values.

## License

Project license is MIT (see `/LICENSE`). Raspberry Pi is a trademark of Raspberry Pi Ltd. Radioberry is the work of pa3gsb and contributors.
