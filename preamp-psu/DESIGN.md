# preamp-psu — hardware design guide (Rev A)

How the board works, what every part does, and how nets connect. Written for a reader who has never opened this project.

**Source of truth:** `preamp-psu.kicad_pcb` and the pad/net assignments in `scripts/build_finished_board.py`. Schematic sheets under `sheets/` are documentation only — do **not** *Update PCB from Schematic*.

Related: [BRINGUP.md](BRINGUP.md) (flash / test), [bom/preamp-psu-bom.csv](bom/preamp-psu-bom.csv) (MPNs), [enclosure/README.md](enclosure/README.md).

---

## What this board is

A **100 × 80 mm** 2-layer sidecar supply for an AURSINC / Radioberry HF preamp:

| Role | Connector | Intent |
| --- | --- | --- |
| Shack input | **J1** screw terminal (panel Powerpole pigtail) | **13.8 V typ**, accept **9–28 VDC** |
| Preamp output | **J3** screw terminal (panel barrel pigtail) | Adjustable **VOUT**, firmware clamp **5–8 V** typical |
| Programming | **J2** USB-C mid-mount | Flash / UART only — not the load supply |

On-board **ESP32** sets VOUT via an I²C DAC into the ADJ buck feedback node, reads voltage/current via **INA219**, and gates the output with a high-side P-FET (**ENABLE** = GPIO4, active high). Silk: **Holovacs / KJ5SKJ**.

---

## Power / control flow (big picture)

```
J1 VIN_RAW ──► F1 PTC ──► D1 Schottky ──► VIN
                                              │
                    ┌─────────────────────────┼──────────────────────┐
                    ▼                         ▼                      ▼
              U1 XL1509-5.0              U3 LM2596S-ADJ           (bulk C1/C2)
                    │                         │
                   +5V                       VADJ
                    │                         │
              U2 AMS1117-3.3                  │
                    │                         ▼
                  +3V3                   R13 0.05 Ω shunt
                    │                         │
         ESP32 / CP2102N / I²C               VSENSE
                                              │
                                    Q3 AO3401A (P-FET) ◄── Q4 + ENABLE
                                              │
                                          VOUT_PRE ──► FB1 ferrite ──► VOUT ──► J3
```

DAC path (setpoint):

```
ESP32 I²C ──► U4 MCP4725 ──► DAC_OUT ──► R3 ──┐
VADJ ──► R1 ──► FB ◄── R2 ──► GND             │
                     ▲─────────────────────────┘
                     └── U3 pin 4 (feedback)
```

USB path (programming / optional digital power):

```
J2 USB-C ──► U6 CP2102N ── UART / DTR-RTS auto-reset ──► U5 ESP32
         └── VBUS ──► D5 ──► +5V (diode-OR with XL1509)
```

---

## Net dictionary

| Net | Meaning |
| --- | --- |
| `VIN_RAW` | J1 pad 1 — raw shack input before fuse |
| `VIN_F` | After F1, before D1 |
| `VIN` | Protected bus after reverse-polarity Schottky |
| `+5V` | Fixed 5 V from XL1509 (also USB VBUS via D5) |
| `+3V3` | Digital rail from AMS1117 |
| `SW5` | XL1509 switch node → L1 |
| `SWADJ` | LM2596 switch node → L2 |
| `VADJ` | Adjustable buck output (before enable FET) |
| `FB` | LM2596 feedback node (R1/R2/R3 / DAC) |
| `DAC_OUT` | MCP4725 analog out |
| `VSENSE` | Load side of shunt R13 (INA219 + P-FET source) |
| `PGATE` | Q3 gate driven by Q4 / R14 |
| `VOUT_PRE` | After Q3, before ferrite |
| `VOUT` | Filtered output to J3 / TP6 |
| `SDA` / `SCL` | I²C (GPIO21 / GPIO22) |
| `ENABLE` | GPIO4 — high turns VOUT on |
| `USB_VBUS` / `USB_DP` / `USB_DM` | USB-C power + data |
| `CC1` / `CC2` | USB-C CC pins (5.1 kΩ to GND) |
| `ESP_TXD` / `ESP_RXD` | UART between ESP32 and CP2102N |
| `ESP_EN` / `ESP_IO0` | Chip enable / boot strap |
| `DTR` / `RTS` | CP2102N auto-reset lines into Q1/Q2 |
| `NC_A8` / `NC_B8` | USB-C SBU pins — intentional no-connects |

---

## Subsystems and every component

### 1. Input protection → `VIN`

| Ref | Part | Connects | Does |
| --- | --- | --- | --- |
| **J1** | 5.0 mm screw 1×2 | 1=`VIN_RAW`, 2=`GND` | Shack input. Silk **VIN+** / **GND**. |
| **F1** | ~1.5–2 A PTC | `VIN_RAW` ↔ `VIN_F` | Resettable overcurrent |
| **D1** | SS34 Schottky | A=`VIN_F`, K=`VIN` | Reverse-polarity / series drop |
| **C1** | 220 µF electro | `VIN`–`GND` | Bulk hold-up |
| **C2** | 100 nF | `VIN`–`GND` | HF bypass |
| **TP1** | Pad | `VIN` | Probe after protection |

### 2. Fixed +5 V buck (`U1`)

| Ref | Part | Connects | Does |
| --- | --- | --- | --- |
| **U1** | XL1509-5.0 | 1,4=`VIN`; 2=`SW5`; 3=`+5V`; 5–8=`GND` | 5 V buck from VIN |
| **C3** | 100 µF | `VIN`–`GND` | Buck input ceramic |
| **D2** | SS34 | A=`GND`, K=`SW5` | Freewheel diode |
| **L1** | 22 µH | `SW5` ↔ `+5V` | Buck inductor |
| **C4** | 100 µF | `+5V`–`GND` | Buck output |
| **TP2** | Pad | `+5V` | Probe 5 V rail |

### 3. +3.3 V LDO (`U2`)

| Ref | Part | Connects | Does |
| --- | --- | --- | --- |
| **U2** | AMS1117-3.3 | 1=`GND`, 2=`+3V3`, 3=`+5V` | Digital 3.3 V |
| **C5**, **C6** | 22 µF / 100 nF | `+3V3`–`GND` | LDO stability / bypass |
| **TP3** | Pad | `+3V3` | South TP row (silk **3V3**) |

Powers ESP32, CP2102N digital, MCP4725, INA219, I²C pull-ups, BOOT/EN pull-ups.

### 4. Adjustable buck + DAC setpoint (`U3` / `U4`)

| Ref | Part | Connects | Does |
| --- | --- | --- | --- |
| **U3** | LM2596S-ADJ | 1=`VIN`, 2=`SWADJ`, 3,5=`GND`, 4=`FB` | Adjustable buck → `VADJ` |
| **C7** | 100 µF | `VIN`–`GND` | ADJ buck input |
| **D3** | SS54 | A=`GND`, K=`SWADJ` | Freewheel (higher current) |
| **L2** | 33 µH | `SWADJ` ↔ `VADJ` | ADJ inductor |
| **C8** | 220 µF | `VADJ`–`GND` | Bulk ADJ output |
| **R1** | 22 kΩ | `VADJ` ↔ `FB` | FB top |
| **R2** | 2.7 kΩ | `FB` ↔ `GND` | FB bottom (sets idle ratio) |
| **R3** | 47 kΩ | `DAC_OUT` ↔ `FB` | DAC inject into FB |
| **U4** | MCP4725A0 | 1=`DAC_OUT`, 2,6=`GND`, 3=`+3V3`, 4=`SDA`, 5=`SCL` | 12-bit I²C DAC @ **0x60** |
| **C9** | 100 nF | `+3V3`–`GND` | DAC decoupling |
| **TP4** | Pad | `VADJ` | Before enable FET |
| **TP5** | Pad | `FB` | Feedback / DAC node |

Raising `DAC_OUT` injects current into `FB` and **lowers** VADJ (LM2596 holds FB at 1.23 V; see `sim/`). With stuffed R1/R2/R3 the span is ~10.3–11.8 V — retune R2/R3 for a 5–8 V preamp window; firmware still clamps.

### 5. Sense, enable, output (`U7` / `Q3` / `Q4`)

| Ref | Part | Connects | Does |
| --- | --- | --- | --- |
| **R13** | 0.05 Ω 2512 | `VADJ` ↔ `VSENSE` | Current shunt |
| **U7** | INA219AID | 8=`VADJ`, 7=`VSENSE`, 6,2,1=`GND`, 5=`+3V3`, 4=`SCL`, 3=`SDA` | Bus voltage + shunt current @ **0x40** |
| **C12** | 100 nF | `+3V3`–`GND` | INA219 decoupling |
| **Q3** | AO3401A P-FET | S=`VSENSE`, G=`PGATE`, D=`VOUT_PRE` | High-side output switch |
| **R14** | 100 kΩ | `VSENSE` ↔ `PGATE` | Keeps P-FET **off** when Q4 open |
| **Q4** | 2N7002 | G=`ENABLE`, S=`GND`, D=`PGATE` | Pulls gate low → turns Q3 **on** when ENABLE high |
| **R15** | 10 kΩ | `ENABLE` ↔ `GND` | Default ENABLE low (VOUT off) |
| **FB1** | Ferrite 600 Ω | `VOUT_PRE` ↔ `VOUT` | RF bead on output |
| **C13**, **C14** | 22 µF / 100 nF | `VOUT`–`GND` | Output filter |
| **J3** | Screw 1×2 | 1=`VOUT`, 2=`GND` | Preamp supply. Silk **VOUT+** / **GND**. |
| **TP6** | Pad | `VOUT` | Probe after enable + bead |

**Enable truth:** GPIO4 high → Q4 on → `PGATE` low → Q3 on → VOUT live. Boot with ENABLE low for safety.

### 6. USB-C + CP2102N + auto-reset

| Ref | Part | Connects | Does |
| --- | --- | --- | --- |
| **J2** | HRO USB-C mid-mount | GND shells; VBUS; DP/DM; CC1/CC2; A8/B8 NC | Programming port |
| **R4**, **R5** | 5.1 kΩ | CC1/CC2 → `GND` | USB-C UFP CC resistors |
| **D5** | BAT54 | A=`USB_VBUS`, K=`+5V` | Diode-OR USB into +5 V for flash without VIN |
| **U6** | CP2102N QFN-28 | USB DP/DM; VBUS; +5V/+3V3; UART; DTR/RTS | USB–UART bridge |
| **Q1** | 2N7002 | G=`DTR`, S=`GND`, D=`ESP_EN` | Auto-reset (EN pulse) |
| **Q2** | 2N7002 | G=`RTS`, S=`GND`, D=`ESP_IO0` | Auto-boot (IO0) |
| **R6**, **R7** | 10 kΩ | DTR/RTS → `+3V3` | Idle high on DTR/RTS |
| **R8**, **R9** | 10 kΩ | `+3V3` → `ESP_IO0` / `ESP_EN` | Boot / EN pull-ups |
| **SW1** | Tactile | `ESP_IO0`–`GND` | Manual **BOOT** (silk **BOOT**) |
| **SW2** | Tactile | `ESP_EN`–`GND` | Manual **EN** / reset (silk **EN**) |

Silk next to the buttons reads **BOOT** (SW1) and **EN** (SW2). Hold BOOT, tap EN, release BOOT to force download mode if USB auto-reset fails.

Typical esptool auto-reset: DTR/RTS toggle EN and IO0 into download mode without holding buttons.

### 7. ESP32 and digital peripherals

| Ref | Part | Connects | Does |
| --- | --- | --- | --- |
| **U5** | ESP32-WROOM-32E-N4 | See pin map below | MCU: DAC setpoint, INA219, ENABLE |
| **C10**, **C11** | 10 µF / 100 nF | `+3V3`–`GND` | Module bulk / bypass |
| **R10**, **R11** | 4.7 kΩ | `+3V3` → `SDA` / `SCL` | I²C pull-ups |
| **R12** | 1 kΩ | `+3V3` → LED cathode net | LED series |
| **D4** | Green LED | Cathode via R12 to +3V3; anode on `ENABLE` | Lights when ENABLE high (status) |
| **H1–H4** | M3 holes | — | Mounting at (4,4), (96,4), (4,76), (96,76) |

#### ESP32 pad → board net (wired on this PCB)

| Module pad / function | Board net | Role |
| --- | --- | --- |
| GND (1, 15, 38, 39) | `GND` | Ground / thermal |
| 3V3 (2) | `+3V3` | Module power |
| EN (3) | `ESP_EN` | Chip enable |
| GPIO0 (25) | `ESP_IO0` | Boot strap |
| GPIO4 (26) | `ENABLE` | VOUT enable (active high) |
| GPIO21 (33) | `SDA` | I²C data |
| GPIO22 (36) | `SCL` | I²C clock |
| U0RXD (34) | `ESP_RXD` | From CP2102N TX |
| U0TXD (35) | `ESP_TXD` | To CP2102N RX |

I²C devices: **MCP4725 @ 0x60**, **INA219 @ 0x40**.

---

## Test points (south edge, 4 mm pitch)

| TP | Silk | Net |
| --- | --- | --- |
| TP1 | VIN | `VIN` |
| TP2 | 5V | `+5V` |
| TP3 | 3V3 | `+3V3` |
| TP4 | VADJ | `VADJ` |
| TP5 | FB | `FB` |
| TP6 | VOUT | `VOUT` |

---

## Board layout bands (100 × 80)

Approximate Y bands in `build_finished_board.py`:

| Y (mm) | Contents |
| --- | --- |
| 0–22 | USB-C, CP2102N, BOOT/EN, ESP32 (antenna toward top keepout) |
| 22–42 | 5 V buck + 3.3 V LDO; sense/INA219 cluster mid-right |
| 42–60 | ADJ buck, FB resistors, DAC; VOUT terminal |
| 60–76 | VIN chain, south TP row |

Left edge: USB. Bottom-left: VIN. Bottom-rightish: VOUT. Keep metal clear of the ESP32 antenna keepout on Cmts.User.

---

## What firmware must do

1. Leave **GPIO4 / ENABLE low** at boot (VOUT off).
2. Talk I²C: set MCP4725 for desired VADJ; read INA219 for V/I.
3. Clamp commanded VOUT to the preamp window (**5.0–8.0 V** typical) — hardware can go wider.
4. Raise ENABLE only after setpoint is sane; drop ENABLE on fault.

Physical procedures: [BRINGUP.md](BRINGUP.md).

---

## Rebuild / edit rule

Change connectivity or placement in **`scripts/build_finished_board.py`**, then:

`build_finished_board.py` → `run_freerouting.py` → `finish_routing.py` → DRC (0 shorts / 0 crossings) → `verify_board.py` → `finalize_and_render.py`.
