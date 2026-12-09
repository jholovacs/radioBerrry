#!/usr/bin/env python3
"""Post-FreeRouter: unique GND F/B pours, one +3V3 pour, safe orphan stitches, silk."""
from __future__ import annotations

from pathlib import Path
import sys

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
BOARD_PATH = ROOT / "preamp-psu.kicad_pcb"
BOARD_W, BOARD_H = 100.0, 80.0

sys.path.insert(0, str(ROOT / "scripts"))
from build_finished_board import (  # noqa: E402
    HIDE_SILK_REFS,
    REF_SILK,
    attach_missing_project_3d_models,
)


def mm(v: float) -> int:
    return int(pcbnew.FromMM(v))


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(x), mm(y))


def add_track(board, a, b, width, layer, net):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(a)
    t.SetEnd(b)
    t.SetWidth(mm(width))
    t.SetLayer(layer)
    t.SetNet(net)
    board.Add(t)
    return t


def add_via(board, x, y, net, drill=0.3, diameter=0.6):
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(pt(x, y))
    via.SetDrill(mm(drill))
    via.SetWidth(mm(diameter))
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    via.SetNet(net)
    board.Add(via)
    return via


def clear_zones(board, netname: str | None = None):
    for z in list(board.Zones()):
        if netname is None or z.GetNetname() == netname:
            board.Delete(z)


def add_rect_zone(board, net, layer, x0, y0, x1, y1, priority=0, clearance=0.25):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetAssignedPriority(priority)
    poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    z.AddPolygon(pcbnew.VECTOR_VECTOR2I([pt(x, y) for x, y in poly]))
    board.Add(z)
    return z


def add_poly_zone(board, net, layer, poly, priority=1, clearance=0.35):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetAssignedPriority(priority)
    z.AddPolygon(pcbnew.VECTOR_VECTOR2I([pt(x, y) for x, y in poly]))
    board.Add(z)
    return z


def pad_xy(fps, ref, num):
    for p in fps[ref].Pads():
        if p.GetNumber() == str(num):
            pos = p.GetPosition()
            return pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y), p
    return None


def main():
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    v33 = board.FindNet("+3V3")
    gnd = board.FindNet("GND")

    clear_zones(board, "+3V3")
    clear_zones(board, "GND")

    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        add_rect_zone(
            board, gnd, layer, 1.0, 1.0, BOARD_W - 1.0, BOARD_H - 1.0, priority=0, clearance=0.25
        )

    # +3V3 pour for 100×80: ESP / regulator / C5-C6; corridor under sense toward DAC.
    # Keep clear of U7 package (stitch with thin tracks).
    poly = [
        (18, 7),
        (72, 7),
        (72, 32),
        (94, 32),
        (94, 50),
        (68, 50),
        (68, 46),
        (18, 46),
    ]
    add_poly_zone(board, v33, pcbnew.F_Cu, poly, priority=1, clearance=0.35)

    # U7.5 / C12: stay east/north of sense nets (no fan-out across VSENSE)
    u7 = pad_xy(fps, "U7", "5")
    c12 = pad_xy(fps, "C12", "1")
    if u7:
        add_track(board, pt(u7[0], u7[1]), pt(u7[0] + 2.0, u7[1]), 0.25, pcbnew.F_Cu, v33)
        add_track(board, pt(u7[0] + 2.0, u7[1]), pt(u7[0] + 2.0, 33.0), 0.25, pcbnew.F_Cu, v33)
    if c12:
        add_track(board, pt(c12[0], c12[1]), pt(c12[0], 33.0), 0.25, pcbnew.F_Cu, v33)

    # TP3 is on the south TP row; FreeRouter connects it to +3V3.

    power = {"+5V", "VIN", "VIN_RAW", "VIN_F", "VADJ", "VOUT", "SW5", "SWADJ", "VOUT_PRE", "+3V3"}
    widened = 0
    for tr in board.GetTracks():
        if isinstance(tr, pcbnew.PCB_VIA):
            continue
        if tr.GetNetname() not in power:
            continue
        w = pcbnew.ToMM(tr.GetWidth())
        length = pcbnew.ToMM(tr.GetLength())
        if 0.55 <= w < 0.8 and length >= 3.0:
            tr.SetWidth(mm(0.8))
            widened += 1
    print("widened", widened)

    # Re-apply curated silk so legend/ref collisions stay fixed after SES import.
    legend_pos = {
        "VIN+": (5.5, 64.5, 0, 0.8),
        "VOUT+": (93.5, 54.0, 0, 0.8),
        "13.8V typ": (40.0, 61.5, 0, 0.8),
        "VIN": (6.0, 62.0, 0, 1.0),
        "VOUT": (96.5, 52.0, 90, 0.95),
        "USB-C": (12.0, 5.5, 0, 0.9),
        "BOOT": (24.5, 23.8, 0, 0.85),
        "EN": (36.5, 23.8, 0, 0.85),
        "Holovacs": (28.0, 76.6, 0, 1.0),
        "KJ5SKJ": (52.0, 76.6, 0, 1.0),
        "9-28V": (2.8, 70.0, 90, 0.8),
        "1.2-12V": (97.5, 64.0, 90, 0.8),
        "github.com/jholovacs/radioBerry": (8.0, 78.5, 0, 0.55),
    }

    def ensure_silk(text: str, x: float, y: float, size: float, bold: bool = False):
        for d in board.GetDrawings():
            if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS and d.GetText() == text:
                return
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text)
        t.SetPosition(pt(x, y))
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(0.18 if bold else 0.15))
        board.Add(t)

    # SW1/SW2 functional labels (may be missing on boards built before this legend)
    ensure_silk("BOOT", 24.5, 23.8, 0.85, bold=True)
    ensure_silk("EN", 36.5, 23.8, 0.85, bold=True)

    gnd_placed = 0
    tp_labels = {"VIN", "5V", "3V3", "VADJ", "FB", "VOUT"}
    for d in board.GetDrawings():
        if d.GetClass() != "PCB_TEXT" or d.GetLayer() != pcbnew.F_SilkS:
            continue
        t = d.GetText()
        size_h = pcbnew.ToMM(d.GetTextHeight())
        # Small south-row TP names (before big VIN/VOUT legends share those strings)
        if t in tp_labels and size_h <= 0.75:
            x = pcbnew.ToMM(d.GetPosition().x)
            d.SetPosition(pt(x, 74.8))
            d.SetTextSize(pcbnew.VECTOR2I(mm(0.65), mm(0.65)))
            d.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
        elif t in legend_pos:
            x, y, ang, size = legend_pos[t]
            d.SetPosition(pt(x, y))
            d.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
            d.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
            if t in ("BOOT", "EN"):
                d.SetTextThickness(mm(0.18))
        elif t == "GND":
            # First GND = VIN side, second = VOUT side (order from build script).
            if gnd_placed == 0:
                d.SetPosition(pt(16.5, 76.5))
            else:
                d.SetPosition(pt(80.0, 66.5))
            d.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
            d.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
            gnd_placed += 1

    for fp in board.GetFootprints():
        ref = fp.Reference()
        rname = fp.GetReference()
        ref.SetLayer(pcbnew.F_SilkS)
        if rname.startswith("H") or rname in HIDE_SILK_REFS:
            ref.SetVisible(False)
            continue
        ref.SetVisible(True)
        if rname in REF_SILK:
            x, y, ang, size = REF_SILK[rname]
            ref.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
            ref.SetTextThickness(mm(0.12 if size < 1.0 else 0.14))
            ref.SetPosition(pt(x, y))
            ref.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        elif ref.IsVisible() and pcbnew.ToMM(ref.GetTextHeight()) < 0.8:
            ref.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))

    # Drop stacked duplicate vias, then add stitch vias only if missing (idempotent).
    from collections import defaultdict

    via_groups: dict[tuple[float, float], list] = defaultdict(list)
    for t in list(board.Tracks()):
        if isinstance(t, pcbnew.PCB_VIA):
            key = (round(pcbnew.ToMM(t.GetPosition().x), 2), round(pcbnew.ToMM(t.GetPosition().y), 2))
            via_groups[key].append(t)
    removed_dup = 0
    for vias in via_groups.values():
        for v in vias[1:]:
            board.Delete(v)
            removed_dup += 1
    if removed_dup:
        print("removed duplicate vias", removed_dup)

    existing_vias = [
        (pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y))
        for t in board.Tracks()
        if isinstance(t, pcbnew.PCB_VIA)
    ]

    def has_via_near(x, y, tol=0.2):
        return any(abs(vx - x) <= tol and abs(vy - y) <= tol for vx, vy in existing_vias)

    added_vias = 0
    for x, y in ((20, 62), (40, 62), (60, 18), (90, 62), (15, 42), (45, 42), (78, 22), (55, 68)):
        if 2 < x < BOARD_W - 2 and 2 < y < BOARD_H - 2 and not has_via_near(x, y):
            add_via(board, x, y, gnd)
            existing_vias.append((x, y))
            added_vias += 1
    print("stitch vias added", added_vias)

    ds = board.GetDesignSettings()
    ds.m_SilkClearance = mm(0.15)
    ds.m_MinSilkTextHeight = mm(0.7)

    attach_missing_project_3d_models(board)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD_PATH), board)
    zones = []
    for z in board.Zones():
        side = "F" if z.IsOnLayer(pcbnew.F_Cu) else ("B" if z.IsOnLayer(pcbnew.B_Cu) else "?")
        zones.append((z.GetNetname(), side))
    print("zones", zones)
    print("saved", BOARD_PATH)


if __name__ == "__main__":
    main()
