# preamp-psu Rev A — specs, flash, test & troubleshoot

Holovacs / **KJ5SKJ**. Board source of truth: `preamp-psu.kicad_pcb` + `scripts/build_finished_board.py`.

## Specs

| Parameter | Value |
| --- | --- |
| Board | 100 × 80 mm, 2-layer, M3 holes H1–H4 at (4,4)/(96,4)/(4,76)/(96,76) |
| **VIN** (J1) | **13.8 V typ**, acceptable **9–28 VDC** (shack supply / Powerpole) |
| **VOUT** (J3) | Hardware span about **1.2–12 VDC** @ ≥ **1.5 A**; firmware should clamp **5.0–8.0 V** for AURSINC/Radioberry preamp |
| +5 V rail | XL1509-5.0 from VIN |
| +3.3 V rail | AMS1117-3.3 from +5 V (ESP32 / I²C / CP2102N digital) |
| Adjustable rail | LM2596S-ADJ → **VADJ**; MCP4725 injects into FB |
| Output path | VADJ → 0.05 Ω shunt (R13) → INA219 → AO3401A high-side FET → ferrite → **VOUT** |
| MCU | ESP32-WROOM-32E-N4 |
| USB | USB-C → CP2102N-A02 (flash / serial); VBUS diode-OR into +5 V |
| I²C | SDA **GPIO21**, SCL **GPIO22**, 4.7 kΩ pull-ups |
| Setpoint DAC | MCP4725A0 @ **0x60** (A0 variant) |
| Sense | INA219AID @ **0x40** (A0/A1 tied GND), shunt **0.05 Ω** |
| Enable | **GPIO4** → Q4/Q3; **active high** to turn VOUT on |
| Silk | Holovacs / KJ5SKJ |

### Defaults (firmware / power-up intent)

| Item | Default |
| --- | --- |
| VOUT / ENABLE | **Off** at boot (GPIO4 low / high-Z with R15 pull-down) |
| Recommended VOUT window | **5.0–8.0 V** (preamp); mid bring-up target ~**6.5 V** |
| Hardware VOUT absolute | Do not treat silk **1.2–12 V** as a software limit — clamp in firmware |
| USB role | Programming / UART only (not a VIN source for the preamp load) |
| Antenna | Keep metal/lid copper clear of the ESP32 antenna keepout (Cmts.User) |

### Connectors & polarity

| Ref | Function | Polarity |
| --- | --- | --- |
| J1 | VIN | **VIN+** = pad 1; **GND** = pad 2 |
| J3 | VOUT | **VOUT+** = pad 1; **GND** = pad 2 |
| J2 | USB-C | Mid-mount, left edge |

Enclosure Powerpole / barrel pigtails land on J1 / J3 the same way.

### Test points

| TP | Net | Notes |
| --- | --- | --- |
| TP1 | VIN | After input protection |
| TP2 | +5 V | XL1509 output |
| TP3 | +3.3 V | South TP row (silk **3V3**) |
| TP4 | VADJ | LM2596 output (before enable FET) |
| TP5 | FB | Feedback / DAC inject node |
| TP6 | VOUT | After enable + ferrite |

### ESP32 map (wired on this PCB)

| Function | ESP32 | Board net |
| --- | --- | --- |
| Enable VOUT | GPIO4 | ENABLE |
| I²C SDA | GPIO21 | SDA |
| I²C SCL | GPIO22 | SCL |
| UART RX | GPIO3 (U0RXD) | ESP_RXD ← CP2102N TX |
| UART TX | GPIO1 (U0TXD) | ESP_TXD → CP2102N RX |
| Boot strap | GPIO0 | ESP_IO0 (SW1, auto-reset via RTS) |
| Chip enable | EN | ESP_EN (SW2, auto-reset via DTR) |

| Silk | Ref | Net | Use |
| --- | --- | --- | --- |
| **BOOT** | SW1 | `ESP_IO0` → GND | Hold to force download / boot strap low |
| **EN** | SW2 | `ESP_EN` → GND | Tap to reset; with BOOT held, enters download |

**D4** is tied to the ENABLE net (status); confirm on/off sense on first article.

---

## Flash the ESP32

CP2102N + DTR/RTS auto-reset should enter download mode without holding buttons.

1. Install [CP210x USB–UART drivers](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers) if the COM port does not appear.
2. Connect **USB-C** (J2). Device Manager / `lsusb` should show Silicon Labs CP210x.
3. Optional: apply **VIN** so +5/+3V3 are from the shack rail; USB alone usually powers the digital side via VBUS→D5→+5 V for bring-up flashing.
4. Keep **ENABLE off** (no firmware yet, or GPIO4 low) so VOUT stays safe.

### esptool (binary / factory image)

```bash
esptool.py --chip esp32 --port COMx erase_flash
esptool.py --chip esp32 --port COMx --baud 460800 write_flash -z 0x1000 firmware.bin
```

(Adjust offsets to match your build system — Arduino-ESP32 and ESP-IDF differ.)

### Arduino IDE / PlatformIO

- Board: **ESP32 Dev Module** (WROOM-32)
- Upload speed: 921600 (drop to 115200 if flaky)
- Port: the CP2102 COM port
- If upload fails: hold **SW1 (BOOT)**, tap **SW2 (EN)**, release BOOT, retry

### ESPHome / Home Assistant

Use UART on the CP2102 port for first flash, or adopt after OTA is up. Suggested pins in YAML:

```yaml
i2c:
  sda: GPIO21
  scl: GPIO22

# MCP4725 @ 0x60 — output DAC code mapped to 5.0–8.0 V after calibration
# INA219 @ 0x40 — shunt_resistance: 0.05 ohm
# output enable:
output:
  - platform: gpio
    pin: GPIO4
    id: vout_enable
    # inverted: false   # active high
```

Full ESPHome package can land after first-board calibration of the DAC↔VOUT curve.

### Manual download mode

1. Hold **SW1 (BOOT)**.
2. Tap **SW2 (EN)**.
3. Release **SW1**.
4. Upload; tap **SW2** again to run.

---

## Bring-up / test procedure

Work with a current-limited bench supply when possible (set ~13.8 V, limit ~0.5 A for first power). **No preamp load until step 5.**

### 1. Visual

- Orientation: USB-C left, VIN silk bottom-left, VOUT right.
- No solder bridges on U6 (CP2102), U5 (ESP32), U3 (ADJ buck), USB-C pad row.
- Antenna keepout free of metal cans / copper pour mistakes.

### 2. Cold resistance (optional, power off)

- J1 VIN+ to GND: not shorted (expect kilo-ohms+ after PTC/caps settle).
- J3 VOUT+ to GND: not shorted.
- USB D+/D− not shorted to each other or GND.

### 3. Rails — VIN only, ENABLE off

1. Apply **13.8 V** to J1 (**VIN+** / **GND**).
2. Measure:
   - **TP1** ≈ VIN (slightly under after Schottky)
   - **TP2** ≈ **5.0 V** (±5%)
   - **TP3** ≈ **3.3 V** (±5%)
   - **TP4 (VADJ)** — some voltage from LM2596 even with FET off (often near last FB bias; not yet “safe VOUT”)
   - **TP6 (VOUT)** ≈ **0 V** (FET off)
3. If TP2/TP3 wrong → stop; see [rails](#rails-dead-or-wrong).

### 4. USB + flash

1. Plug USB-C; confirm COM port.
2. Flash firmware that keeps **GPIO4 low** until commanded.
3. Serial monitor @ 115200: boot log from ESP32.
4. I²C scan should show **0x40** (INA219) and **0x60** (MCP4725).

### 5. Setpoint + enable (still no heavy load)

1. Set DAC for mid-scale (~6–7 V target after your map exists).
2. Assert **ENABLE** (GPIO4 high).
3. **TP6** should rise to the commanded voltage; **TP4** ≈ same (minus FET/shunt drop).
4. DMM on J3 vs TP6 should match.
5. INA219 bus voltage ≈ VOUT; current ≈ 0 with open output.
6. De-assert ENABLE → TP6 falls.

### 6. Preamp load

1. Set firmware clamp **5.0–8.0 V**; pick a known-good preamp voltage (often ~8.4 V or your AURSINC rating — **confirm preamp label**).
2. Connect load / preamp to J3 (or enclosure barrel).
3. Compare INA219 current/voltage to a series meter.
4. Watch input current and U3/L2 temperature under load.

### 7. Enclosure path (if used)

- Powerpole → J1, barrel → J3, strain-relief ties on posts.
- USB-C still reachable for service flash.
- Re-check VOUT polarity on the barrel (centre-positive recommended).

---

## Troubleshoot

### Rails dead or wrong

| Symptom | Likely cause | What to check |
| --- | --- | --- |
| Nothing lives; VIN collapses | Reverse polarity, short, bad F1 | J1 polarity; F1 continuity; VIN–GND resistance |
| TP1 OK, TP2 ≠ 5 V | XL1509 (U1) / L1 / D2 | U1 orientation; SW node; inductor solder |
| TP2 OK, TP3 ≠ 3.3 V | AMS1117 (U2) | U2 tab/pin solder; C5/C6 |
| TP3 OK, ESP won’t boot | Strapping / EN / 3V3 dip | EN high (R9); IO0 high (R8) at reset; 3V3 under load |
| TP4 wild / 0 V | LM2596 (U3) / FB parts | U3, L2, D3, R1/R2/R3, TP5 |

### USB / flash

| Symptom | Likely cause | What to check |
| --- | --- | --- |
| No COM port | Driver / J2 / U6 | Cable data-capable; CP210x driver; U6 3V3/5V/VBUS |
| Port OK, upload fails | Auto-reset or strap | Manual BOOT/EN; Q1/Q2; DTR/RTS; try 115200 baud |
| Garbled serial | Baud / TX–RX | 115200 8N1; confirm ESP TX→CP2102 RX path |
| Enumerates then drops | 5 V brownout | Add VIN; check D5; shorten USB cable |

### I²C / DAC / sense

| Symptom | Likely cause | What to check |
| --- | --- | --- |
| No devices on scan | Bus stuck / power | SDA/SCL ~3.3 V idle; R10/R11; U4/U7 3V3 |
| 0x60 missing | MCP4725 | U4 orientation; C9; address A0 part |
| 0x40 missing | INA219 | U7; C12; shunt R13 not open |
| DAC changes, VOUT flat | ENABLE off or FET | GPIO4; Q4/Q3; R14/R15; TP6 vs TP4 |
| VADJ OK, VOUT 0 | FET / enable chain | Q3 source/drain; PGATE; ENABLE high |
| Voltage OK, current nonsense | Shunt / cal | R13 = **0.05 Ω**; INA219 calibration for that shunt |

### Output / load

| Symptom | Likely cause | What to check |
| --- | --- | --- |
| VOUT high with ENABLE off | FET shorted / drive wrong | Q3; R14 pull-up; Q4 |
| VOUT sags under load | Current limit / buck / VIN | Input voltage; L2/U3 heat; F1; wiring gauge |
| Oscillation / noise | Comp / layout / load | Scope TP4/TP6; output C13/C14; ferrite FB1 |
| Preamp unhappy | Wrong voltage / polarity | Clamp 5–8 V; J3 **VOUT+** vs GND; centre-positive barrel |

### Thermal / RF

- U3 tab and L2 will warm under ≥1 A — ensure airflow / PETG case vents.
- Keep junk metal off the ESP32 antenna end; Wi-Fi RSSI is a quick sanity check after flash.

---

## Safe sequences (cheat sheet)

**First power:** VIN → TP2/TP3 → USB flash (ENABLE off) → DAC mid → ENABLE → TP6 → load.

**Recovery flash:** USB → BOOT+EN dance → esptool → EN reset → confirm ENABLE still off until UI says on.

**Shutdown:** DISABLE output → unplug load → remove VIN → unplug USB.

---

## Related docs

| Doc | Role |
| --- | --- |
| [README.md](README.md) | Project overview |
| [export/INSPECTION.md](export/INSPECTION.md) | Visual / gerber pack |
| [export/PCBWAY.md](export/PCBWAY.md) | Fab notes + waivers |
| [enclosure/README.md](enclosure/README.md) | Case + Powerpole / barrel |
