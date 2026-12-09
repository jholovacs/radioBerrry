#!/usr/bin/env python3
"""Critical-net continuity audit for preamp-psu (PCB is source of truth)."""
from __future__ import annotations

from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "preamp-psu.kicad_pcb"

CRITICAL = [
    ("VIN_RAW", [("J1", "1"), ("F1", "1")]),
    ("VIN", [("D1", "2"), ("C1", "1"), ("TP1", "1"), ("U1", "1"), ("U3", "1")]),
    ("+5V", [("C4", "1"), ("TP2", "1"), ("U2", "3")]),
    ("+3V3", [("C5", "1"), ("TP3", "1"), ("U5", "2"), ("U4", "3")]),
    ("VADJ", [("C8", "1"), ("TP4", "1"), ("R13", "1")]),
    ("VOUT", [("C13", "1"), ("J3", "1"), ("TP6", "1")]),
    ("SDA", [("U5", "33"), ("U4", "4"), ("U7", "3")]),
    ("SCL", [("U5", "36"), ("U4", "5"), ("U7", "4")]),
    ("ENABLE", [("U5", "26"), ("Q4", "1")]),
    ("USB_DP", [("J2", "A6"), ("U6", "4")]),
    ("USB_DM", [("J2", "A7"), ("U6", "5")]),
    ("GND", [("J1", "2"), ("J3", "2"), ("U5", "1")]),
]


def pad_item(fps, ref, num):
    for p in fps[ref].Pads():
        if p.GetNumber() == str(num):
            return p
    return None


def copper_connected(conn, a, b) -> bool:
    """True if pad b appears in the copper-connected set of pad a."""
    try:
        for p in conn.GetConnectedPads(a):
            if p.GetParentAsString and False:
                pass
            pref = p.GetParent().GetReference() if hasattr(p.GetParent(), "GetReference") else None
            if pref == b.GetParent().GetReference() and p.GetNumber() == b.GetNumber():
                return True
            if p.GetPosition() == b.GetPosition() and p.GetNetname() == b.GetNetname():
                return True
    except Exception:
        pass
    try:
        for it in conn.GetConnectedItems(a):
            if isinstance(it, pcbnew.PAD) and it.GetPosition() == b.GetPosition():
                return True
    except Exception:
        pass
    return False


def zone_linked(board, a, b) -> bool:
    """Pads share a filled copper zone (same net) or a track/via cluster via item graph."""
    net = a.GetNetname()
    if b.GetNetname() != net:
        return False
    # Same filled zone hit
    for z in board.Zones():
        if z.GetNetname() != net or not z.IsFilled():
            continue
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not z.IsOnLayer(layer):
                continue
            if z.HitTestFilledArea(layer, a.GetPosition()) and z.HitTestFilledArea(layer, b.GetPosition()):
                return True
    # Track/via flood from GetConnectedItems — treat shared ZONE membership
    conn = board.GetConnectivity()
    try:
        items_a = set()
        for it in conn.GetConnectedItems(a):
            items_a.add(id(it))
            if isinstance(it, pcbnew.ZONE) and it.GetNetname() == net:
                for itb in conn.GetConnectedItems(b):
                    if id(itb) == id(it) or (
                        isinstance(itb, pcbnew.ZONE) and itb.GetNetname() == net and itb.IsOnLayer(it.GetFirstLayer())
                    ):
                        return True
        for it in conn.GetConnectedItems(b):
            if id(it) in items_a:
                return True
    except Exception:
        pass
    return False


def pads_linked(board, conn, a, b) -> bool:
    if copper_connected(conn, a, b) or copper_connected(conn, b, a):
        return True
    if zone_linked(board, a, b):
        return True
    # Via/track path: BFS on connectivity clusters using netcode + proximity through vias
    # Fallback — same net and both touch any copper item of that net connected together
    try:
        ca = {id(x) for x in conn.GetConnectedItems(a)}
        cb = {id(x) for x in conn.GetConnectedItems(b)}
        if ca & cb:
            return True
    except Exception:
        pass
    return False


def main():
    board = pcbnew.LoadBoard(str(BOARD))
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    conn = board.GetConnectivity()
    conn.PropagateNets()
    print(f"Board: {BOARD}")
    fails = 0
    for netname, pads in CRITICAL:
        items = []
        for ref, num in pads:
            p = pad_item(fps, ref, num)
            if p is None:
                print(f"FAIL {netname}: missing {ref}.{num}")
                fails += 1
                break
            if p.GetNetname() != netname:
                print(f"FAIL {netname}: {ref}.{num} on {p.GetNetname()}")
                fails += 1
                break
            items.append((f"{ref}.{num}", p))
        else:
            base_name, base = items[0]
            bad = []
            for name, p in items[1:]:
                if not pads_linked(board, conn, base, p):
                    bad.append(name)
            if bad:
                print(f"FAIL {netname}: {base_name} not copper-linked to {bad}")
                fails += 1
            else:
                print(f"OK   {netname}: {len(items)} pads linked")
    print("---")
    print("FAILS" if fails else "PASS", f"({fails} failures)")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
