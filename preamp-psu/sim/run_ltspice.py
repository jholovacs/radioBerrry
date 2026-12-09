#!/usr/bin/env python3
"""Batch-run LTspice nets under sim/ltspice and summarize .meas results."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LTSPICE = Path(r"C:\Users\jholo\AppData\Local\Programs\ADI\LTspice\LTspice.exe")
CIR_DIR = ROOT / "ltspice"
OUT_DIR = ROOT / "results"
PASS = True

# Avoid matching Windows paths like D:\... across newlines into V(VADJ)=
MEAS_RE = re.compile(
    r"(?im)^\s*([a-z][a-z0-9_]*)\s*:\s*[A-Za-z(][^=\n]*=\s*([-+0-9.eE]+)"
)


def vadj_analytical(vdac: float, r1=22e3, r2=2.7e3, r3=47e3, vref=1.23) -> float:
    return vref * (1 + r1 / r2 + r1 / r3) - (r1 / r3) * vdac


def run_cir(cir: Path) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [str(LTSPICE), "-b", "-Run", str(cir)]
    print(f"==> {cir.name}")
    subprocess.run(cmd, check=False, cwd=str(cir.parent), timeout=120)
    src_log = cir.with_suffix(".log")
    log = OUT_DIR / f"{cir.stem}.log"
    if src_log.exists():
        log.write_text(src_log.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
    return log if log.exists() else src_log


def parse_meas(log: Path) -> dict[str, list[float]]:
    text = log.read_text(encoding="utf-8", errors="replace")
    found: dict[str, list[float]] = {}
    for name, val in MEAS_RE.findall(text):
        found.setdefault(name.lower(), []).append(float(val))
    return found


def check(name: str, ok: bool, detail: str) -> None:
    global PASS
    status = "PASS" if ok else "FAIL"
    if not ok:
        PASS = False
    print(f"  [{status}] {name}: {detail}")


def run_fb_sweep() -> None:
    """One .op per DAC value — LTspice .meas+.step only kept the first step."""
    template = (CIR_DIR / "fb_setpoint.cir").read_text(encoding="utf-8")
    # Strip .step; inject single .param
    base = re.sub(r"(?m)^\s*\.step\b.*\n", "", template)
    vdacs = [0.0, 1.23, 1.65, 2.5, 3.3]
    got_list: list[float] = []
    with tempfile.TemporaryDirectory(dir=CIR_DIR) as tmp:
        tdir = Path(tmp)
        for vd in vdacs:
            body = re.sub(
                r"(?m)^\s*\.param\s+Vdac=.*$",
                f".param Vdac={vd}",
                base,
            )
            cir = tdir / f"fb_{vd:g}.cir".replace(".", "p")
            cir.write_text(body, encoding="utf-8")
            log = run_cir(cir)
            meas = parse_meas(log)
            if "vadj" not in meas:
                check(f"VADJ@DAC={vd:g}", False, f"no vadj in {log.name}: {meas}")
                return
            got = meas["vadj"][0]
            got_list.append(got)
            exp = vadj_analytical(vd)
            check(
                f"VADJ@DAC={vd:g}",
                abs(got - exp) < 0.05,
                f"sim={got:.3f} V analytic={exp:.3f} V",
            )
    if len(got_list) >= 2:
        check(
            "DAC raise lowers VADJ",
            got_list[0] > got_list[-1],
            f"{got_list[0]:.3f} → {got_list[-1]:.3f} V",
        )


def run_enable_cases() -> None:
    template = (CIR_DIR / "enable_path.cir").read_text(encoding="utf-8")
    base = re.sub(r"(?m)^\s*\.step\b.*\n", "", template)
    cases = [(0.0, "off", lambda v: v < 0.5), (3.3, "on", lambda v: abs(v - 7.0) < 0.5)]
    with tempfile.TemporaryDirectory(dir=CIR_DIR) as tmp:
        tdir = Path(tmp)
        for ven, label, pred in cases:
            body = re.sub(
                r"(?m)^\s*\.param\s+Ven=.*$",
                f".param Ven={ven}",
                base,
            )
            cir = tdir / f"en_{label}.cir"
            cir.write_text(body, encoding="utf-8")
            log = run_cir(cir)
            meas = parse_meas(log)
            if "vout" not in meas:
                check(f"ENABLE={ven:g}", False, f"no vout: {meas}")
                continue
            vout = meas["vout"][0]
            check(
                f"ENABLE={ven:g} ({label})",
                pred(vout),
                f"VOUT={vout:.6g} V  PGATE={meas.get('pgate', ['?'])[0]}",
            )


def main() -> int:
    if not LTSPICE.exists():
        print(f"LTspice not found at {LTSPICE}", file=sys.stderr)
        return 2

    run_fb_sweep()
    run_enable_cases()

    log = run_cir(CIR_DIR / "rails.cir")
    meas = parse_meas(log)
    print("rails measurements:", meas)
    if "v5" in meas and "v33" in meas:
        check("+5V rail", abs(meas["v5"][0] - 5.0) < 0.05, f"{meas['v5'][0]:.3f} V")
        check("+3V3 rail", abs(meas["v33"][0] - 3.3) < 0.05, f"{meas['v33'][0]:.3f} V")
    else:
        check("rails meas parse", False, f"missing rails in {log}")

    print("OVERALL:", "PASS" if PASS else "FAIL")
    return 0 if PASS else 1


if __name__ == "__main__":
    raise SystemExit(main())
