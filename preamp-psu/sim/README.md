# preamp-psu simulation (local only)

Offline checks for the power path and ESP32 bring-up. No cloud services.

## Tools

| Tool | Location | Role |
|------|----------|------|
| **LTspice** | `%LOCALAPPDATA%\Programs\ADI\LTspice\LTspice.exe` (winget) | Analog: FB/DAC, ENABLE FET, rails |
| **PlatformIO** | `pio` (`pip install platformio`) | Local ESP32 firmware build |
| **Python** | system | Analytic FB math + bring-up state machine |

## Quick re-run

```bash
cd preamp-psu
python sim/run_all.py
```

Or piecemeal:

```bash
python sim/test_setpoint.py
python sim/test_bringup.py
python sim/run_ltspice.py
cd sim/firmware && pio run -e esp32dev
```

## What runs

1. **`test_setpoint.py`** — FB network KCL vs BOM resistors; DAC polarity and clamp.
2. **`test_bringup.py`** — Soft model of firmware setup(): ENABLE stays 0 without DAC; asserts after setpoint.
3. **`ltspice/*.cir`** via **`run_ltspice.py`** — setpoint sweep, ENABLE path, +5 V / +3V3 rails.
4. **`firmware/`** — PlatformIO build of the ESP32 stub (flash to hardware when ready).

## FB finding

With stuffed **R1=22 kΩ, R2=2.7 kΩ, R3=47 kΩ**, VADJ spans roughly **10.3–11.8 V** over DAC 0–3.3 V, and **raising DAC lowers VADJ**. Retune R2/R3 for a 5–8 V preamp window; see `DESIGN.md` / `BRINGUP.md`.
