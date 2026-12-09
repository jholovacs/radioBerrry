#!/usr/bin/env python3
"""Local soft-model of the ESP32 bring-up sequence (no board, no cloud)."""
from __future__ import annotations

import sys


def vadj_from_dac(vdac: float, r1=22e3, r2=2.7e3, r3=47e3, vref=1.23) -> float:
    return vref * (1 + r1 / r2 + r1 / r3) - (r1 / r3) * vdac


def dac_from_vadj(vadj: float, r1=22e3, r2=2.7e3, r3=47e3, vref=1.23) -> float:
    return (vref * (1 + r1 / r2 + r1 / r3) - vadj) * (r3 / r1)


def vadj_to_code(vadj: float) -> int:
    vdac = max(0.0, min(3.3, dac_from_vadj(vadj)))
    return int(round(vdac / 3.3 * 4095))


def bringup(*, dac_present: bool, ina_present: bool, target_v: float = 7.0) -> dict:
    """Mirror firmware/main/main.cpp setup() decision tree."""
    enable = 0
    code = vadj_to_code(target_v)
    vdac = code / 4095 * 3.3
    vadj = vadj_from_dac(vdac)
    log = [f"boot ENABLE={enable}", f"DAC code={code} for VADJ~{target_v:.2f} V"]
    if not dac_present:
        log.append("DAC missing — staying ENABLE=0")
        return {"enable": enable, "code": code, "vadj": vadj, "log": log, "ok": True}
    log.append(f"I2C MCP4725=OK INA219={'OK' if ina_present else 'MISS'}")
    enable = 1
    log.append("ENABLE=1 VOUT gated on")
    return {"enable": enable, "code": code, "vadj": vadj, "log": log, "ok": True}


def main() -> int:
    fails = 0

    r = bringup(dac_present=False, ina_present=False)
    ok = r["enable"] == 0
    print(f"{'PASS' if ok else 'FAIL'} no DAC → ENABLE stays 0")
    fails += not ok

    r = bringup(dac_present=True, ina_present=True, target_v=7.0)
    ok = r["enable"] == 1 and r["code"] == 4095  # 7 V unreachable → clamp
    print(
        f"{'PASS' if ok else 'FAIL'} DAC present → ENABLE=1, code={r['code']}, "
        f"VADJ≈{r['vadj']:.3f} V (clamped)"
    )
    fails += not ok

    r = bringup(dac_present=True, ina_present=False, target_v=11.0)
    ok = r["enable"] == 1 and abs(r["vadj"] - 11.0) < 0.05
    print(
        f"{'PASS' if ok else 'FAIL'} reachable target 11 V → code={r['code']}, "
        f"VADJ≈{r['vadj']:.3f} V"
    )
    fails += not ok

    if fails:
        print(f"FAILED {fails}")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
