#!/usr/bin/env python3
"""Unit-test FB network + firmware DAC mapping (no hardware)."""
from __future__ import annotations

import math
import sys


def vadj_from_dac(vdac: float, r1=22e3, r2=2.7e3, r3=47e3, vref=1.23) -> float:
    return vref * (1 + r1 / r2 + r1 / r3) - (r1 / r3) * vdac


def dac_from_vadj(vadj: float, r1=22e3, r2=2.7e3, r3=47e3, vref=1.23) -> float:
    return (vref * (1 + r1 / r2 + r1 / r3) - vadj) * (r3 / r1)


def vadj_to_code(vadj: float) -> int:
    vdac = max(0.0, min(3.3, dac_from_vadj(vadj)))
    return int(round(vdac / 3.3 * 4095))


def main() -> int:
    fails = 0

    # Idle / extremes with BOM resistors
    cases = {
        0.0: 11.828,  # approx
        1.23: 11.252,
        3.3: 10.283,
    }
    for vdac, approx in cases.items():
        got = vadj_from_dac(vdac)
        ok = abs(got - approx) < 0.02
        print(f"{'PASS' if ok else 'FAIL'} VADJ@DAC={vdac:g} → {got:.3f} V (expect ~{approx})")
        fails += not ok

    # Round-trip: firmware inverse for targets in 5–8 V (may clamp to DAC rail)
    for target in (5.0, 6.0, 7.0, 8.0, 10.5, 11.5):
        code = vadj_to_code(target)
        vdac = code / 4095 * 3.3
        got = vadj_from_dac(vdac)
        # With this FB network, min VADJ ≈ 10.28 V @ DAC=3.3 — 5–8 V is unreachable
        reachable = target >= vadj_from_dac(3.3) - 0.05
        if reachable:
            ok = abs(got - target) < 0.05
        else:
            ok = abs(got - vadj_from_dac(3.3)) < 0.05 and code == 4095
        print(
            f"{'PASS' if ok else 'FAIL'} target={target:.1f} V → code={code} → VADJ={got:.3f} V"
            + ("" if reachable else " (clamped: BOM FB span is ~10.3–11.8 V)")
        )
        fails += not ok

    # Document polarity for bring-up
    assert vadj_from_dac(0) > vadj_from_dac(3.3)
    print("PASS polarity: higher DAC → lower VADJ")

    if fails:
        print(f"FAILED {fails} checks")
        return 1
    print("ALL PASS")
    print(
        "NOTE: R1/R2/R3 as stuffed yield ~10.3–11.8 V; retune R2/R3 for a 5–8 V preamp window."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
