#!/usr/bin/env python3
"""Post-FreeRouter: unique GND F/B pours, one +3V3 pour, safe orphan stitches, silk."""
from __future__ import annotations

from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
BOARD_PATH = ROOT / "preamp-psu.kicad_pcb"
BOARD_W, BOARD_H = 120.0, 90.0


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

    # +3V3 pour stays clear of U7 body (y<40 east) and TP/VADJ south row.
    # Covers ESP/regulator/C5/C6/DAC island.
    poly = [
        (20, 8),
        (66, 8),
        (66, 40),
        (97, 40),
        (97, 58),
        (62, 58),
        (62, 52),
        (20, 52),
    ]
    add_poly_zone(board, v33, pcbnew.F_Cu, poly, priority=1, clearance=0.35)

    # C5/C6 are inside expanded pour; U2 tab at x≈59 is inside. No pad-column bonds.

    # U7.5 / C12: thin tracks into pour corridor (zone intentionally excludes package)
    u7 = pad_xy(fps, "U7", "5")
    c12 = pad_xy(fps, "C12", "1")
    if u7:
        add_track(board, pt(u7[0], u7[1]), pt(u7[0], 41.5), 0.25, pcbnew.F_Cu, v33)
    if c12:
        # Leave pad-2 GND; jog north then east of U7 into pour corridor
        add_track(board, pt(c12[0], c12[1]), pt(c12[0], 29.5), 0.25, pcbnew.F_Cu, v33)
        add_track(board, pt(c12[0], 29.5), pt(96.8, 29.5), 0.25, pcbnew.F_Cu, v33)
        add_track(board, pt(96.8, 29.5), pt(96.8, 41.5), 0.25, pcbnew.F_Cu, v33)

    # TP3 lives inside the +3V3 pour (moved off the crowded TP row).
    tp3_fp = fps.get("TP3")
    if tp3_fp:
        tp3_fp.SetPosition(pt(60.0, 55.0))
        ref = tp3_fp.Reference()
        ref.SetPosition(pt(60.0, 58.5))
        try:
            ref.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
        except Exception:
            pass

    # Widen only longer power runs — short fanouts stay narrow to avoid shorts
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

    for d in board.GetDrawings():
        if d.GetClass() != "PCB_TEXT" or d.GetLayer() != pcbnew.F_SilkS:
            continue
        if pcbnew.ToMM(d.GetTextHeight()) < 0.8:
            d.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        if d.GetText().startswith("TP:"):
            d.SetPosition(pt(88.0, 86.0))
        if d.GetText() == "13.8V typ":
            d.SetPosition(pt(24.0, 73.0))
        # Keep polarity silk on the correct terminal pads (never slide GND under +)
        t = d.GetText()
        x = pcbnew.ToMM(d.GetPosition().x)
        if t in ("+", "VIN+", "VOUT+"):
            if x < 40 or t == "VIN+":
                d.SetText("VIN+")
                d.SetPosition(pt(9.5, 75.0))
                d.SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
            elif x > 80 or t == "VOUT+":
                d.SetText("VOUT+")
                d.SetPosition(pt(99.5, 63.0))
                d.SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
        elif t == "GND":
            if x < 40:
                d.SetPosition(pt(20.5, 85.5))
            elif 80 < x < 100:
                d.SetPosition(pt(87.5, 73.5))
    for fp in board.GetFootprints():
        ref = fp.Reference()
        if ref.IsVisible() and pcbnew.ToMM(ref.GetTextHeight()) < 0.8:
            ref.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        if fp.GetReference() == "Q2":
            ref.SetPosition(pt(34.0, 24.0))
        if fp.GetReference() == "U6":
            ref.SetPosition(pt(24.0, 14.0))

    # A few GND layer stitches so F/B pours are not reported as islands
    for x, y in ((30, 70), (50, 70), (70, 20), (100, 70), (15, 55), (40, 55), (85, 25), (55, 85)):
        add_via(board, x, y, gnd)

    ds = board.GetDesignSettings()
    ds.m_SilkClearance = mm(0.15)
    ds.m_MinSilkTextHeight = mm(0.8)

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
