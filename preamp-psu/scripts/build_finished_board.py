#!/usr/bin/env python3
"""
Build a finished, inspectable preamp-psu PCB:
placement, nets, silk labels, 2-layer channelized routing, GND pour.

PCB + this script are the Rev A source of truth (not the doc schematics).
Do not Update-PCB-from-Schematic over this board.
"""

from __future__ import annotations

from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
BOARD_PATH = ROOT / "preamp-psu.kicad_pcb"
FP = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")
EXPORT = ROOT / "export"

BOARD_W, BOARD_H = 120.0, 90.0

# ref -> (lib, footprint, x, y, rot)
PLACEMENT = [
    # --- Top-left: USB + UART ---
    # USB: library cable face is -Y → rot -90 points opening off left edge
    ("J2", "Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-12", 4.0, 20, -90),
    ("R4", "Resistor_SMD", "R_0402_1005Metric", 16, 8, 0),
    ("R5", "Resistor_SMD", "R_0402_1005Metric", 20, 8, 0),
    ("D5", "Diode_SMD", "D_SOD-123", 14, 32, 90),
    ("U6", "Package_DFN_QFN", "QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm", 24, 20, 0),
    ("Q1", "Package_TO_SOT_SMD", "SOT-23", 30, 14, 0),
    ("Q2", "Package_TO_SOT_SMD", "SOT-23", 30, 22, 0),
    ("R6", "Resistor_SMD", "R_0402_1005Metric", 35, 14, 0),
    ("R7", "Resistor_SMD", "R_0402_1005Metric", 35, 22, 0),
    ("SW1", "Button_Switch_SMD", "SW_SPST_B3U-1000P", 30, 30, 0),
    ("SW2", "Button_Switch_SMD", "SW_SPST_B3U-1000P", 36, 30, 0),
    ("R8", "Resistor_SMD", "R_0402_1005Metric", 30, 35, 0),
    ("R9", "Resistor_SMD", "R_0402_1005Metric", 36, 35, 0),
    # --- Top-center: ESP32 (antenna toward top) ---
    ("U5", "RF_Module", "ESP32-WROOM-32E", 55, 12, 0),
    ("C10", "Capacitor_SMD", "C_0805_2012Metric", 44, 36, 0),
    ("C11", "Capacitor_SMD", "C_0402_1005Metric", 48, 36, 0),
    ("R10", "Resistor_SMD", "R_0402_1005Metric", 44, 40, 0),
    ("R11", "Resistor_SMD", "R_0402_1005Metric", 48, 40, 0),
    ("R12", "Resistor_SMD", "R_0402_1005Metric", 52, 40, 0),
    ("D4", "LED_SMD", "LED_0805_2012Metric", 56, 40, 0),
    # --- Mid-left: 5V buck + 3V3 ---
    ("C3", "Capacitor_SMD", "C_1206_3216Metric", 6, 48, 0),
    ("U1", "Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", 20, 48, 0),
    ("D2", "Diode_SMD", "D_SMA", 28, 44, 0),
    ("L1", "Inductor_SMD", "L_6.3x6.3_H3", 36, 48, 0),
    ("C4", "Capacitor_SMD", "C_1206_3216Metric", 46, 48, 0),
    ("U2", "Package_TO_SOT_SMD", "SOT-223-3_TabPin2", 56, 48, 0),
    ("C5", "Capacitor_SMD", "C_0805_2012Metric", 64, 46, 0),
    ("C6", "Capacitor_SMD", "C_0805_2012Metric", 64, 50, 0),
    # --- Mid: ADJ buck (C7 clear of U3 courtyard) ---
    ("C7", "Capacitor_SMD", "C_1206_3216Metric", 8, 62, 0),
    ("U3", "Package_TO_SOT_SMD", "TO-263-5_TabPin3", 28, 62, 0),
    ("D3", "Diode_SMD", "D_SMC", 40, 58, 0),
    ("L2", "Inductor_SMD", "L_12x12mm_H6mm", 52, 62, 0),
    ("C8", "Capacitor_SMD", "CP_Elec_8x10.5", 68, 64, 0),
    ("R1", "Resistor_SMD", "R_0805_2012Metric", 72, 54, 90),
    ("R2", "Resistor_SMD", "R_0805_2012Metric", 76, 54, 90),
    ("R3", "Resistor_SMD", "R_0805_2012Metric", 80, 54, 90),
    ("U4", "Package_TO_SOT_SMD", "SOT-23-6", 86, 54, 0),
    ("C9", "Capacitor_SMD", "C_0805_2012Metric", 92, 54, 0),
    # --- Sense / enable / out (mid-right) ---
    ("R13", "Resistor_SMD", "R_2512_6332Metric", 78, 36, 0),
    ("U7", "Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", 88, 36, 0),
    ("C12", "Capacitor_SMD", "C_0402_1005Metric", 94, 32, 0),
    ("Q3", "Package_TO_SOT_SMD", "SOT-23", 78, 44, 0),
    ("Q4", "Package_TO_SOT_SMD", "SOT-23", 84, 44, 0),
    ("R14", "Resistor_SMD", "R_0402_1005Metric", 78, 48, 0),
    ("R15", "Resistor_SMD", "R_0402_1005Metric", 84, 48, 0),
    ("FB1", "Inductor_SMD", "L_0805_2012Metric", 90, 48, 0),
    ("C13", "Capacitor_SMD", "C_0805_2012Metric", 94, 48, 0),
    ("C14", "Capacitor_SMD", "C_0805_2012Metric", 98, 48, 0),
    # VOUT terminal
    ("J3", "TerminalBlock", "TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm", 96, 68, 180),
    # --- Bottom-left: input ---
    ("J1", "TerminalBlock", "TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm", 12, 80, 0),
    ("F1", "Fuse", "Fuse_1206_3216Metric", 24, 78, 0),
    ("D1", "Diode_SMD", "D_SMA", 34, 78, 0),
    ("C1", "Capacitor_SMD", "CP_Elec_8x10.5", 46, 80, 0),
    ("C2", "Capacitor_SMD", "C_0805_2012Metric", 56, 78, 0),
    # Test points
    ("TP1", "TestPoint", "TestPoint_Pad_D1.5mm", 64, 82, 0),
    ("TP2", "TestPoint", "TestPoint_Pad_D1.5mm", 68, 82, 0),
    # Inside +3V3 pour (not the crowded TP row — VADJ/FB own that corridor)
    ("TP3", "TestPoint", "TestPoint_Pad_D1.5mm", 60, 55, 0),
    ("TP4", "TestPoint", "TestPoint_Pad_D1.5mm", 76, 82, 0),
    ("TP5", "TestPoint", "TestPoint_Pad_D1.5mm", 80, 82, 0),
    ("TP6", "TestPoint", "TestPoint_Pad_D1.5mm", 84, 82, 0),
    # Mounting
    ("H1", "MountingHole", "MountingHole_3.2mm_M3", 4, 4, 0),
    ("H2", "MountingHole", "MountingHole_3.2mm_M3", 116, 4, 0),
    ("H3", "MountingHole", "MountingHole_3.2mm_M3", 4, 86, 0),
    ("H4", "MountingHole", "MountingHole_3.2mm_M3", 116, 86, 0),
]


def mm(v: float) -> int:
    return int(pcbnew.FromMM(v))


def net(board: pcbnew.BOARD, name: str) -> pcbnew.NETINFO_ITEM:
    existing = board.FindNet(name)
    if existing:
        return existing
    item = pcbnew.NETINFO_ITEM(board, name)
    board.Add(item)
    return item


def set_pad_net(fp: pcbnew.FOOTPRINT, pad_num: str, n: pcbnew.NETINFO_ITEM) -> None:
    for p in fp.Pads():
        if p.GetNumber() == str(pad_num):
            p.SetNet(n)


def set_pads_net(fp: pcbnew.FOOTPRINT, pad_nums: list[str], n: pcbnew.NETINFO_ITEM) -> None:
    for num in pad_nums:
        set_pad_net(fp, num, n)


def pad_pos(fp: pcbnew.FOOTPRINT, pad_num: str) -> pcbnew.VECTOR2I:
    for p in fp.Pads():
        if p.GetNumber() == str(pad_num):
            return p.GetPosition()
    raise KeyError(f"{fp.GetReference()} pad {pad_num}")


def add_track(board, a: pcbnew.VECTOR2I, b: pcbnew.VECTOR2I, width_mm: float, layer, n):
    if a.x == b.x and a.y == b.y:
        return
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(a)
    t.SetEnd(b)
    t.SetWidth(mm(width_mm))
    t.SetLayer(layer)
    t.SetNet(n)
    board.Add(t)


def add_via(board, pos: pcbnew.VECTOR2I, n, drill_mm=0.3, size_mm=0.6):
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(pos)
    via.SetDrill(mm(drill_mm))
    via.SetWidth(mm(size_mm))
    via.SetNet(n)
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    board.Add(via)
    return via


def route_points(board, pts: list[pcbnew.VECTOR2I], width_mm: float, n, layer):
    for a, b in zip(pts, pts[1:]):
        add_track(board, a, b, width_mm, layer, n)


def pt(x_mm: float, y_mm: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(x_mm), mm(y_mm))


# Shared via registry so we do not stack vias on the same hole
_VIA_REG: dict[tuple[str, int, int], pcbnew.PCB_VIA] = {}


def via_at(board, pos: pcbnew.VECTOR2I, n, drill_mm=0.3, size_mm=0.6):
    key = (n.GetNetname(), int(pos.x), int(pos.y))
    if key in _VIA_REG:
        return _VIA_REG[key]
    v = add_via(board, pos, n, drill_mm, size_mm)
    _VIA_REG[key] = v
    return v


def escape(board, pad: pcbnew.VECTOR2I, dx_mm: float, dy_mm: float, width: float, n, layer=None):
    """Short stub from pad in a clear direction; returns end point."""
    layer = layer or pcbnew.F_Cu
    end = pt(pcbnew.ToMM(pad.x) + dx_mm, pcbnew.ToMM(pad.y) + dy_mm)
    add_track(board, pad, end, width, layer, n)
    return end


def route_b_channel(board, a: pcbnew.VECTOR2I, b: pcbnew.VECTOR2I, width: float, n, channel_y_mm: float):
    """Via down near A, run B.Cu along channel_y, via up near B."""
    ax, ay = pcbnew.ToMM(a.x), pcbnew.ToMM(a.y)
    bx, by = pcbnew.ToMM(b.x), pcbnew.ToMM(b.y)
    a_via = pt(ax, channel_y_mm) if abs(ay - channel_y_mm) > 0.05 else a
    b_via = pt(bx, channel_y_mm) if abs(by - channel_y_mm) > 0.05 else b
    if a_via != a:
        add_track(board, a, a_via, width, pcbnew.F_Cu, n)
    if b_via != b:
        add_track(board, b, b_via, width, pcbnew.F_Cu, n)
    via_at(board, a_via, n)
    via_at(board, b_via, n)
    # B.Cu: a_via -> (ax, ch) already; horizontal then to b
    mid_a = pt(ax, channel_y_mm)
    mid_b = pt(bx, channel_y_mm)
    add_track(board, a_via, mid_a, width, pcbnew.B_Cu, n)
    add_track(board, mid_a, mid_b, width, pcbnew.B_Cu, n)
    add_track(board, mid_b, b_via, width, pcbnew.B_Cu, n)


def add_silk_text(board, text: str, x: float, y: float, size=1.2, bold=False, angle=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(0.18 if bold else 0.15))
    if angle:
        t.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    board.Add(t)
    return t


# Curated ref placements: (x, y, angle_deg, size). Mix H/V to avoid crowding.
REF_SILK = {
    "J2": (7.5, 26.5, 90, 1.05),
    "U6": (30.5, 20.0, 90, 1.05),
    "D5": (16.5, 32.0, 90, 0.9),
    "R4": (16.0, 5.5, 0, 0.8),
    "R5": (20.0, 5.5, 0, 0.8),
    "Q1": (26.0, 14.0, 90, 0.9),
    "Q2": (26.0, 22.0, 90, 0.9),
    "R6": (38.5, 14.0, 90, 0.8),
    "R7": (38.5, 22.0, 90, 0.8),
    "SW1": (24.5, 30.0, 90, 0.85),
    "SW2": (39.0, 26.8, 0, 0.85),
    "R8": (24.5, 35.0, 90, 0.8),
    "R9": (33.0, 37.8, 0, 0.8),
    "U5": (80.5, 12.0, 90, 1.1),
    "C10": (40.5, 36.0, 90, 0.8),
    "C11": (48.0, 33.0, 0, 0.8),
    "R10": (40.5, 40.0, 90, 0.8),
    "R11": (48.0, 42.8, 0, 0.8),
    "R12": (52.0, 42.8, 0, 0.8),
    "D4": (59.5, 40.0, 90, 0.85),
    "C3": (2.5, 48.0, 90, 0.8),
    "U1": (20.0, 42.5, 0, 1.05),
    "D2": (22.5, 44.0, 90, 0.85),
    "L1": (36.0, 39.5, 0, 1.0),
    "C4": (46.0, 51.5, 0, 0.8),
    "U2": (56.0, 42.0, 0, 1.05),
    "C5": (67.5, 46.0, 90, 0.8),
    "C6": (67.5, 50.0, 90, 0.8),
    "C7": (4.5, 62.0, 90, 0.8),
    "U3": (28.0, 55.5, 0, 1.05),
    "D3": (40.0, 52.5, 0, 0.9),
    "L2": (52.0, 57.5, 0, 1.05),
    "C8": (74.5, 64.0, 90, 0.85),
    "R1": (69.0, 54.0, 90, 0.8),
    "R2": (76.0, 57.8, 0, 0.8),
    "R3": (83.0, 54.0, 90, 0.8),
    "U4": (86.0, 58.5, 0, 1.0),
    "C9": (96.0, 54.0, 90, 0.8),
    "R13": (78.0, 30.5, 0, 0.8),
    "U7": (88.0, 30.5, 0, 1.05),
    "C12": (97.5, 32.0, 90, 0.8),
    "Q3": (74.0, 44.0, 90, 0.85),
    "Q4": (87.5, 44.0, 90, 0.85),
    "R14": (74.0, 48.0, 90, 0.8),
    "R15": (87.5, 48.0, 90, 0.8),
    "FB1": (90.0, 51.5, 0, 0.85),
    "C13": (98.0, 51.5, 0, 0.8),
    "C14": (102.0, 48.0, 90, 0.8),
    "J3": (102.5, 68.0, 90, 1.05),
    "J1": (22.5, 80.0, 90, 1.05),
    "F1": (24.0, 74.5, 0, 0.9),
    "D1": (34.0, 74.5, 0, 0.9),
    "C1": (52.5, 80.0, 90, 0.85),
    "C2": (59.5, 78.0, 90, 0.8),
    "TP1": (64.0, 85.5, 90, 0.8),
    "TP2": (68.0, 85.5, 90, 0.8),
    "TP3": (60.0, 58.5, 0, 0.8),
    "TP4": (76.0, 85.5, 90, 0.8),
    "TP5": (80.0, 85.5, 90, 0.8),
    "TP6": (84.0, 85.5, 90, 0.8),
}


def tidy_footprint_silk(fp: pcbnew.FOOTPRINT, board_w: float, board_h: float) -> None:
    """Place refs with curated H/V orientations; hide Values and hole refs."""
    ref = fp.Reference()
    rname = fp.GetReference()
    ref.SetLayer(pcbnew.F_SilkS)
    if rname.startswith("H"):
        ref.SetVisible(False)
    else:
        ref.SetVisible(True)
    if rname in REF_SILK:
        x, y, ang, size = REF_SILK[rname]
        ref.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        ref.SetTextThickness(mm(0.12 if size < 1.0 else 0.14))
        ref.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        ref.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
    else:
        size = 1.0
        ref.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        ref.SetTextThickness(mm(0.14))
        bb = fp.GetBoundingBox(False, False)
        x = min(max(pcbnew.ToMM(bb.GetRight()) + 1.3, 2.0), board_w - 2.0)
        y = min(max(pcbnew.ToMM((bb.GetTop() + bb.GetBottom()) / 2), 2.0), board_h - 2.0)
        ref.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        ref.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))

    val = fp.Value()
    val.SetLayer(pcbnew.F_Fab)
    val.SetVisible(False)


def main() -> None:
    EXPORT.mkdir(parents=True, exist_ok=True)
    board = pcbnew.BOARD()
    board.SetFileName(str(BOARD_PATH))

    # Outline
    corners = [
        (0, 0),
        (BOARD_W, 0),
        (BOARD_W, BOARD_H),
        (0, BOARD_H),
        (0, 0),
    ]
    for (x1, y1), (x2, y2) in zip(corners, corners[1:]):
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        seg.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetWidth(mm(0.1))
        board.Add(seg)

    # ---- Board identity / clear functional silk (inside margins) ----
    add_silk_text(board, "Holovacs", 40, 87.0, size=1.4, bold=True)
    add_silk_text(board, "KJ5SKJ", 58, 87.0, size=1.3, bold=True)
    add_silk_text(board, "radioBerrry preamp-psu Rev A", 30, 3.2, size=1.0)

    # Power IN — polarity on the correct pads (J1.1=VIN+, J1.2=GND)
    add_silk_text(board, "VIN", 6.5, 72.5, size=1.15, bold=True)
    add_silk_text(board, "13.8V typ", 22.0, 73.5, size=0.95, bold=True)
    add_silk_text(board, "9-28 VDC", 3.8, 80.5, size=0.95, angle=90)
    add_silk_text(board, "VIN+", 9.5, 75.0, size=0.9, bold=True)  # pad 1
    add_silk_text(board, "GND", 20.5, 85.5, size=0.95)  # pad 2

    # Power OUT — voltage range vertical along right edge
    # Power OUT — J3.1=VOUT+, J3.2=GND (connector rotated 180°)
    add_silk_text(board, "VOUT adj", 96, 59.5, size=1.1, bold=True)
    add_silk_text(board, "1.2-12 VDC", 108.5, 68.0, size=1.0, bold=True, angle=90)
    add_silk_text(board, "VOUT+", 99.5, 63.0, size=0.9, bold=True)  # pad 1
    add_silk_text(board, "GND", 87.5, 73.5, size=0.95)  # pad 2

    add_silk_text(board, "USB-C", 8.5, 7.0, size=1.05, bold=True)

    # TP legend vertical so it clears TP1–TP6 and board edge
    add_silk_text(board, "TP: VIN 5V 3V3 VADJ FB VOUT", 92.0, 84.0, size=0.8, angle=90)

    note = pcbnew.PCB_TEXT(board)
    note.SetText("ESP32 ANTENNA KEEPOUT")
    note.SetPosition(pcbnew.VECTOR2I(mm(55), mm(2.5)))
    note.SetLayer(pcbnew.Cmts_User)
    note.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
    board.Add(note)

    keep = pcbnew.PCB_SHAPE(board)
    keep.SetShape(pcbnew.SHAPE_T_RECT)
    keep.SetStart(pcbnew.VECTOR2I(mm(48), mm(0.5)))
    keep.SetEnd(pcbnew.VECTOR2I(mm(82), mm(8)))
    keep.SetLayer(pcbnew.Cmts_User)
    keep.SetWidth(mm(0.12))
    board.Add(keep)

    # Nets
    names = [
        "GND",
        "VIN_RAW",
        "VIN",
        "+5V",
        "+3V3",
        "SW5",
        "SWADJ",
        "VADJ",
        "VSENSE",
        "VOUT",
        "FB",
        "DAC_OUT",
        "SDA",
        "SCL",
        "ENABLE",
        "USB_DP",
        "USB_DM",
        "USB_VBUS",
        "ESP_TXD",
        "ESP_RXD",
        "ESP_EN",
        "ESP_IO0",
        "DTR",
        "RTS",
        "NC",
    ]
    nets = {n: net(board, n) for n in names}
    gnd, vin, v5, v33 = nets["GND"], nets["VIN"], nets["+5V"], nets["+3V3"]

    # Place footprints
    fps: dict[str, pcbnew.FOOTPRINT] = {}
    for ref, lib, fp_name, x, y, rot in PLACEMENT:
        fp = pcbnew.FootprintLoad(str(FP / f"{lib}.pretty"), fp_name)
        if fp is None:
            raise RuntimeError(f"Cannot load {lib}:{fp_name}")
        fp.SetReference(ref)
        fp.SetValue(fp_name)
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
        tidy_footprint_silk(fp, BOARD_W, BOARD_H)
        board.Add(fp)
        fps[ref] = fp

    # HRO USB-C STEP is missing from stock KiCad 3dmodels — use project copy
    usb_step = ROOT / "3dmodels" / "USB_C_Receptacle_HRO_TYPE-C-31-M-12.step"
    if usb_step.is_file():
        for m in fps["J2"].Models():
            m.m_Filename = "${KIPRJMOD}/3dmodels/USB_C_Receptacle_HRO_TYPE-C-31-M-12.step"
            m.m_Show = True

    # --- Pad net assignment ---
    set_pad_net(fps["J1"], "1", nets["VIN_RAW"])
    set_pad_net(fps["J1"], "2", gnd)
    set_pad_net(fps["F1"], "1", nets["VIN_RAW"])
    n_f = net(board, "VIN_F")
    set_pad_net(fps["F1"], "2", n_f)
    set_pad_net(fps["D1"], "1", n_f)
    set_pad_net(fps["D1"], "2", vin)
    set_pad_net(fps["C1"], "1", vin)
    set_pad_net(fps["C1"], "2", gnd)
    set_pad_net(fps["C2"], "1", vin)
    set_pad_net(fps["C2"], "2", gnd)
    set_pad_net(fps["TP1"], "1", vin)

    # XL1509-5.0
    set_pad_net(fps["U1"], "1", vin)
    set_pad_net(fps["U1"], "2", nets["SW5"])
    set_pad_net(fps["U1"], "3", v5)
    set_pad_net(fps["U1"], "4", vin)
    for p in ["5", "6", "7", "8"]:
        set_pad_net(fps["U1"], p, gnd)
    set_pad_net(fps["C3"], "1", vin)
    set_pad_net(fps["C3"], "2", gnd)
    set_pad_net(fps["D2"], "1", gnd)
    set_pad_net(fps["D2"], "2", nets["SW5"])
    set_pad_net(fps["L1"], "1", nets["SW5"])
    set_pad_net(fps["L1"], "2", v5)
    set_pad_net(fps["C4"], "1", v5)
    set_pad_net(fps["C4"], "2", gnd)
    set_pad_net(fps["TP2"], "1", v5)

    # AMS1117-3.3
    set_pad_net(fps["U2"], "1", gnd)
    set_pad_net(fps["U2"], "2", v33)
    set_pad_net(fps["U2"], "3", v5)
    set_pad_net(fps["C5"], "1", v33)
    set_pad_net(fps["C5"], "2", gnd)
    set_pad_net(fps["C6"], "1", v33)
    set_pad_net(fps["C6"], "2", gnd)
    set_pad_net(fps["TP3"], "1", v33)

    # LM2596S-ADJ
    set_pad_net(fps["U3"], "1", vin)
    set_pad_net(fps["U3"], "2", nets["SWADJ"])
    set_pad_net(fps["U3"], "3", gnd)
    set_pad_net(fps["U3"], "4", nets["FB"])
    set_pad_net(fps["U3"], "5", gnd)
    set_pad_net(fps["C7"], "1", vin)
    set_pad_net(fps["C7"], "2", gnd)
    set_pad_net(fps["D3"], "1", gnd)
    set_pad_net(fps["D3"], "2", nets["SWADJ"])
    set_pad_net(fps["L2"], "1", nets["SWADJ"])
    set_pad_net(fps["L2"], "2", nets["VADJ"])
    set_pad_net(fps["C8"], "1", nets["VADJ"])
    set_pad_net(fps["C8"], "2", gnd)
    set_pad_net(fps["TP4"], "1", nets["VADJ"])

    set_pad_net(fps["R1"], "1", nets["VADJ"])
    set_pad_net(fps["R1"], "2", nets["FB"])
    set_pad_net(fps["R2"], "1", nets["FB"])
    set_pad_net(fps["R2"], "2", gnd)
    set_pad_net(fps["R3"], "1", nets["DAC_OUT"])
    set_pad_net(fps["R3"], "2", nets["FB"])
    set_pad_net(fps["TP5"], "1", nets["FB"])

    # MCP4725
    set_pad_net(fps["U4"], "1", nets["DAC_OUT"])
    set_pad_net(fps["U4"], "2", gnd)
    set_pad_net(fps["U4"], "3", v33)
    set_pad_net(fps["U4"], "4", nets["SDA"])
    set_pad_net(fps["U4"], "5", nets["SCL"])
    set_pad_net(fps["U4"], "6", gnd)
    set_pad_net(fps["C9"], "1", v33)
    set_pad_net(fps["C9"], "2", gnd)

    # INA219
    set_pad_net(fps["R13"], "1", nets["VADJ"])
    set_pad_net(fps["R13"], "2", nets["VSENSE"])
    set_pad_net(fps["U7"], "8", nets["VADJ"])
    set_pad_net(fps["U7"], "7", nets["VSENSE"])
    set_pad_net(fps["U7"], "6", gnd)
    set_pad_net(fps["U7"], "5", v33)
    set_pad_net(fps["U7"], "4", nets["SCL"])
    set_pad_net(fps["U7"], "3", nets["SDA"])
    set_pad_net(fps["U7"], "2", gnd)
    set_pad_net(fps["U7"], "1", gnd)
    set_pad_net(fps["C12"], "1", v33)
    set_pad_net(fps["C12"], "2", gnd)

    n_pgate = net(board, "PGATE")
    set_pad_net(fps["Q3"], "2", nets["VSENSE"])
    set_pad_net(fps["Q3"], "1", n_pgate)
    set_pad_net(fps["R14"], "1", nets["VSENSE"])
    set_pad_net(fps["R14"], "2", n_pgate)
    set_pad_net(fps["Q4"], "1", nets["ENABLE"])
    set_pad_net(fps["Q4"], "2", gnd)
    set_pad_net(fps["Q4"], "3", n_pgate)
    set_pad_net(fps["R15"], "1", nets["ENABLE"])
    set_pad_net(fps["R15"], "2", gnd)

    n_vout_pre = net(board, "VOUT_PRE")
    set_pad_net(fps["Q3"], "3", n_vout_pre)
    set_pad_net(fps["FB1"], "1", n_vout_pre)
    set_pad_net(fps["FB1"], "2", nets["VOUT"])
    set_pad_net(fps["C13"], "1", nets["VOUT"])
    set_pad_net(fps["C13"], "2", gnd)
    set_pad_net(fps["C14"], "1", nets["VOUT"])
    set_pad_net(fps["C14"], "2", gnd)
    set_pad_net(fps["J3"], "1", nets["VOUT"])
    set_pad_net(fps["J3"], "2", gnd)
    set_pad_net(fps["TP6"], "1", nets["VOUT"])

    # USB-C
    for p in fps["J2"].Pads():
        nm = p.GetNumber()
        if nm in ("A1", "A12", "B1", "B12", "S1", "S2", "SH", "0"):
            p.SetNet(gnd)
        elif nm in ("A4", "A9", "B4", "B9"):
            p.SetNet(nets["USB_VBUS"])
        elif nm in ("A6", "B6"):
            p.SetNet(nets["USB_DP"])
        elif nm in ("A7", "B7"):
            p.SetNet(nets["USB_DM"])
        elif nm == "A8":
            p.SetNet(net(board, "NC_A8"))  # intentional no-connect (unique net)
        elif nm == "B8":
            p.SetNet(net(board, "NC_B8"))

    cc1, cc2 = net(board, "CC1"), net(board, "CC2")
    for p in fps["J2"].Pads():
        if p.GetNumber() == "A5":
            p.SetNet(cc1)
        if p.GetNumber() == "B5":
            p.SetNet(cc2)
    set_pad_net(fps["R4"], "1", cc1)
    set_pad_net(fps["R4"], "2", gnd)
    set_pad_net(fps["R5"], "1", cc2)
    set_pad_net(fps["R5"], "2", gnd)

    set_pad_net(fps["D5"], "1", nets["USB_VBUS"])
    set_pad_net(fps["D5"], "2", v5)

    # CP2102N
    set_pad_net(fps["U6"], "3", gnd)
    set_pad_net(fps["U6"], "29", gnd)
    set_pad_net(fps["U6"], "4", nets["USB_DP"])
    set_pad_net(fps["U6"], "5", nets["USB_DM"])
    set_pad_net(fps["U6"], "6", v33)
    set_pad_net(fps["U6"], "7", v5)
    set_pad_net(fps["U6"], "8", nets["USB_VBUS"])
    set_pad_net(fps["U6"], "25", nets["ESP_TXD"])
    set_pad_net(fps["U6"], "26", nets["ESP_RXD"])
    set_pad_net(fps["U6"], "28", nets["DTR"])
    set_pad_net(fps["U6"], "24", nets["RTS"])

    set_pad_net(fps["Q1"], "1", nets["DTR"])
    set_pad_net(fps["Q1"], "2", gnd)
    set_pad_net(fps["Q1"], "3", nets["ESP_EN"])
    set_pad_net(fps["Q2"], "1", nets["RTS"])
    set_pad_net(fps["Q2"], "2", gnd)
    set_pad_net(fps["Q2"], "3", nets["ESP_IO0"])
    set_pad_net(fps["R6"], "1", nets["DTR"])
    set_pad_net(fps["R6"], "2", v33)  # DTR pull-up
    set_pad_net(fps["R7"], "1", nets["RTS"])
    set_pad_net(fps["R7"], "2", v33)  # RTS pull-up

    set_pad_net(fps["R8"], "1", v33)
    set_pad_net(fps["R8"], "2", nets["ESP_IO0"])
    set_pad_net(fps["R9"], "1", v33)
    set_pad_net(fps["R9"], "2", nets["ESP_EN"])
    for p in fps["SW1"].Pads():
        if p.GetNumber() in ("1", "A", "A1"):
            p.SetNet(nets["ESP_IO0"])
        else:
            p.SetNet(gnd)
    for p in fps["SW2"].Pads():
        if p.GetNumber() in ("1", "A", "A1"):
            p.SetNet(nets["ESP_EN"])
        else:
            p.SetNet(gnd)

    # ESP32-WROOM-32E
    set_pads_net(fps["U5"], ["1", "15", "38", "39"], gnd)
    set_pad_net(fps["U5"], "2", v33)
    set_pad_net(fps["U5"], "3", nets["ESP_EN"])
    set_pad_net(fps["U5"], "25", nets["ESP_IO0"])
    set_pad_net(fps["U5"], "26", nets["ENABLE"])  # IO4
    set_pad_net(fps["U5"], "33", nets["SDA"])  # IO21
    set_pad_net(fps["U5"], "36", nets["SCL"])  # IO22
    set_pad_net(fps["U5"], "34", nets["ESP_RXD"])
    set_pad_net(fps["U5"], "35", nets["ESP_TXD"])

    set_pad_net(fps["C10"], "1", v33)
    set_pad_net(fps["C10"], "2", gnd)
    set_pad_net(fps["C11"], "1", v33)
    set_pad_net(fps["C11"], "2", gnd)
    set_pad_net(fps["R10"], "1", v33)
    set_pad_net(fps["R10"], "2", nets["SDA"])
    set_pad_net(fps["R11"], "1", v33)
    set_pad_net(fps["R11"], "2", nets["SCL"])
    set_pad_net(fps["R12"], "1", v33)
    set_pad_net(fps["R12"], "2", net(board, "LED_N"))
    set_pad_net(fps["D4"], "1", net(board, "LED_N"))
    set_pad_net(fps["D4"], "2", nets["ENABLE"])

    # --- Routing deferred to FreeRouter (2-layer). No pad-column bonds (they short). ---
    # GND zones — solid pad connection to kill islands
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer)
        zone.SetNet(gnd)
        zone.SetLocalClearance(mm(0.2))
        zone.SetMinThickness(mm(0.2))
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        zone.AddPolygon(
            pcbnew.VECTOR_VECTOR2I(
                [
                    pcbnew.VECTOR2I(mm(1), mm(1)),
                    pcbnew.VECTOR2I(mm(BOARD_W - 1), mm(1)),
                    pcbnew.VECTOR2I(mm(BOARD_W - 1), mm(BOARD_H - 1)),
                    pcbnew.VECTOR2I(mm(1), mm(BOARD_H - 1)),
                ]
            )
        )
        board.Add(zone)

    settings = board.GetDesignSettings()
    settings.m_TrackMinWidth = mm(0.15)
    settings.m_MinClearance = mm(0.15)
    settings.m_ViasMinSize = mm(0.6)
    settings.m_ViasMinDrill = mm(0.3)
    settings.m_MinSilkClearance = mm(0.15)
    try:
        settings.m_TextMinimumHeight = mm(0.8)
    except Exception:
        pass

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"Saved {BOARD_PATH}")
    print(f"Board {BOARD_W}x{BOARD_H} mm  Footprints: {len(fps)}  Nets: {len(list(board.GetNetInfo().NetsByName()))}")
    print(f"Tracks: {len(list(board.GetTracks()))}")


if __name__ == "__main__":
    main()
