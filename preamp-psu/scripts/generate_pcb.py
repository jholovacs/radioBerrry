#!/usr/bin/env python3
"""Create 80x60 mm PCB with footprints placed for FreeRouter."""

from __future__ import annotations

from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
BOARD_PATH = ROOT / "preamp-psu.kicad_pcb"
FP_DIR = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")

# Board is crowded; keep power stage lower-left, ESP/USB upper-left, ADJ mid, output right.
# Coordinates are footprint origins in mm from top-left board corner.
PLACEMENT = [
    # USB-C on left edge (mid-mount overhangs edge)
    ("J2", "Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-12", 1.5, 15, 0),
    ("R4", "Resistor_SMD", "R_0402_1005Metric", 8, 8, 0),
    ("R5", "Resistor_SMD", "R_0402_1005Metric", 8, 10, 0),
    ("D5", "Diode_SMD", "D_SOD-123", 10, 22, 90),
    ("U6", "Package_DFN_QFN", "QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm", 16, 15, 0),
    # ESP32 — antenna toward top edge / keepout
    ("U5", "RF_Module", "ESP32-WROOM-32E", 38, 2, 0),
    ("Q1", "Package_TO_SOT_SMD", "SOT-23", 16, 24, 0),
    ("Q2", "Package_TO_SOT_SMD", "SOT-23", 22, 24, 0),
    ("R6", "Resistor_SMD", "R_0402_1005Metric", 16, 28, 0),
    ("R7", "Resistor_SMD", "R_0402_1005Metric", 22, 28, 0),
    ("SW1", "Button_Switch_SMD", "SW_SPST_B3U-1000P", 28, 24, 0),
    ("SW2", "Button_Switch_SMD", "SW_SPST_B3U-1000P", 34, 24, 0),
    ("R8", "Resistor_SMD", "R_0402_1005Metric", 28, 28, 0),
    ("R9", "Resistor_SMD", "R_0402_1005Metric", 34, 28, 0),
    ("C10", "Capacitor_SMD", "C_0805_2012Metric", 40, 24, 0),
    ("C11", "Capacitor_SMD", "C_0402_1005Metric", 44, 24, 0),
    ("R10", "Resistor_SMD", "R_0402_1005Metric", 48, 24, 0),
    ("R11", "Resistor_SMD", "R_0402_1005Metric", 48, 26, 0),
    ("R12", "Resistor_SMD", "R_0402_1005Metric", 52, 24, 0),
    ("D4", "LED_SMD", "LED_0805_2012Metric", 56, 24, 0),
    # Input protect bottom-left
    ("J1", "TerminalBlock", "TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm", 8, 54, 0),
    ("F1", "Fuse", "Fuse_1206_3216Metric", 18, 52, 0),
    ("D1", "Diode_SMD", "D_SMA", 26, 52, 0),
    ("C1", "Capacitor_SMD", "CP_Elec_8x10.5", 36, 54, 0),
    ("C2", "Capacitor_SMD", "C_0805_2012Metric", 44, 52, 0),
    # 5V buck mid-left
    ("C3", "Capacitor_SMD", "C_1206_3216Metric", 10, 40, 0),
    ("U1", "Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", 18, 40, 0),
    ("D2", "Diode_SMD", "D_SMA", 26, 36, 0),
    ("L1", "Inductor_SMD", "L_6.3x6.3_H3", 32, 40, 0),
    ("C4", "Capacitor_SMD", "C_1206_3216Metric", 40, 40, 0),
    ("U2", "Package_TO_SOT_SMD", "SOT-223-3_TabPin2", 50, 40, 0),
    ("C5", "Capacitor_SMD", "C_0805_2012Metric", 58, 38, 0),
    ("C6", "Capacitor_SMD", "C_0805_2012Metric", 58, 42, 0),
    # ADJ buck mid-board
    ("C7", "Capacitor_SMD", "C_1206_3216Metric", 10, 30, 0),
    ("U3", "Package_TO_SOT_SMD", "TO-263-5_TabPin3", 22, 30, 0),
    ("D3", "Diode_SMD", "D_SMC", 34, 28, 0),
    ("L2", "Inductor_SMD", "L_12x12mm_H6mm", 46, 30, 0),
    ("C8", "Capacitor_SMD", "CP_Elec_8x10.5", 60, 32, 0),
    ("R1", "Resistor_SMD", "R_0805_2012Metric", 58, 24, 90),
    ("R2", "Resistor_SMD", "R_0805_2012Metric", 62, 24, 90),
    ("R3", "Resistor_SMD", "R_0805_2012Metric", 66, 24, 90),
    ("U4", "Package_TO_SOT_SMD", "SOT-23-6", 72, 20, 0),
    ("C9", "Capacitor_SMD", "C_0805_2012Metric", 76, 20, 0),
    # Sense / enable / output right side
    ("R13", "Resistor_SMD", "R_2512_6332Metric", 66, 36, 0),
    ("U7", "Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", 74, 36, 0),
    ("C12", "Capacitor_SMD", "C_0402_1005Metric", 78, 32, 0),
    ("Q3", "Package_TO_SOT_SMD", "SOT-23", 66, 44, 0),
    ("Q4", "Package_TO_SOT_SMD", "SOT-23", 72, 44, 0),
    ("R14", "Resistor_SMD", "R_0402_1005Metric", 66, 48, 0),
    ("R15", "Resistor_SMD", "R_0402_1005Metric", 72, 48, 0),
    ("FB1", "Inductor_SMD", "L_0805_2012Metric", 66, 52, 0),
    ("C13", "Capacitor_SMD", "C_0805_2012Metric", 70, 52, 0),
    ("C14", "Capacitor_SMD", "C_0805_2012Metric", 74, 52, 0),
    ("J3", "TerminalBlock", "TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm", 74, 56, 180),
    # Test points along bottom edge
    ("TP1", "TestPoint", "TestPoint_Pad_D1.5mm", 50, 56, 0),
    ("TP2", "TestPoint", "TestPoint_Pad_D1.5mm", 54, 56, 0),
    ("TP3", "TestPoint", "TestPoint_Pad_D1.5mm", 58, 56, 0),
    ("TP4", "TestPoint", "TestPoint_Pad_D1.5mm", 50, 50, 0),
    ("TP5", "TestPoint", "TestPoint_Pad_D1.5mm", 54, 50, 0),
    ("TP6", "TestPoint", "TestPoint_Pad_D1.5mm", 58, 50, 0),
]


def mm(x: float) -> int:
    return int(pcbnew.FromMM(x))


def main() -> None:
    board = pcbnew.BOARD()
    board.SetFileName(str(BOARD_PATH))

    width, height = 80.0, 60.0
    pts = [
        pcbnew.VECTOR2I(mm(0), mm(0)),
        pcbnew.VECTOR2I(mm(width), mm(0)),
        pcbnew.VECTOR2I(mm(width), mm(height)),
        pcbnew.VECTOR2I(mm(0), mm(height)),
        pcbnew.VECTOR2I(mm(0), mm(0)),
    ]
    for a, b in zip(pts, pts[1:]):
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(a)
        seg.SetEnd(b)
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetWidth(mm(0.1))
        board.Add(seg)

    for i, (x, y) in enumerate([(3.5, 3.5), (76.5, 3.5), (3.5, 56.5), (76.5, 56.5)], start=1):
        mh = pcbnew.FootprintLoad(str(FP_DIR / "MountingHole.pretty"), "MountingHole_3.2mm_M3")
        if mh:
            mh.SetReference(f"H{i}")
            mh.SetValue("MountingHole_M3")
            mh.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
            board.Add(mh)

    keep = pcbnew.PCB_SHAPE(board)
    keep.SetShape(pcbnew.SHAPE_T_RECT)
    keep.SetStart(pcbnew.VECTOR2I(mm(30), mm(0)))
    keep.SetEnd(pcbnew.VECTOR2I(mm(62), mm(5)))
    keep.SetLayer(pcbnew.Cmts_User)
    keep.SetWidth(mm(0.15))
    board.Add(keep)

    txt = pcbnew.PCB_TEXT(board)
    txt.SetText("ESP32 ANTENNA KEEPOUT (no copper pour / no metal)")
    txt.SetPosition(pcbnew.VECTOR2I(mm(31), mm(2.2)))
    txt.SetLayer(pcbnew.Cmts_User)
    txt.SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
    board.Add(txt)

    title = pcbnew.PCB_TEXT(board)
    title.SetText("radioBerrry preamp-psu")
    title.SetPosition(pcbnew.VECTOR2I(mm(8), mm(58)))
    title.SetLayer(pcbnew.F_SilkS)
    title.SetTextSize(pcbnew.VECTOR2I(mm(1.2), mm(1.2)))
    board.Add(title)

    missing = []
    for ref, lib, fp_name, x, y, rot in PLACEMENT:
        pretty = FP_DIR / f"{lib}.pretty"
        if not (pretty / f"{fp_name}.kicad_mod").exists():
            missing.append(f"{ref}: {lib}:{fp_name}")
            continue
        fp = pcbnew.FootprintLoad(str(pretty), fp_name)
        if fp is None:
            missing.append(f"{ref}: load failed")
            continue
        fp.SetReference(ref)
        fp.SetValue(fp_name)
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
        board.Add(fp)

    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer)
        zone.SetLocalClearance(mm(0.2))
        zone.SetMinThickness(mm(0.2))
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        corners = pcbnew.VECTOR_VECTOR2I(
            [
                pcbnew.VECTOR2I(mm(0.5), mm(0.5)),
                pcbnew.VECTOR2I(mm(width - 0.5), mm(0.5)),
                pcbnew.VECTOR2I(mm(width - 0.5), mm(height - 0.5)),
                pcbnew.VECTOR2I(mm(0.5), mm(height - 0.5)),
            ]
        )
        zone.AddPolygon(corners)
        board.Add(zone)

    settings = board.GetDesignSettings()
    settings.m_TrackMinWidth = mm(0.15)
    settings.m_MinClearance = mm(0.15)
    settings.m_ViasMinSize = mm(0.6)
    settings.m_ViasMinDrill = mm(0.3)
    settings.m_MinThroughDrill = mm(0.3)

    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"Wrote {BOARD_PATH}")
    if missing:
        print("Missing:")
        for m in missing:
            print(" ", m)


if __name__ == "__main__":
    main()
