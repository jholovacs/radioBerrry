#!/usr/bin/env python3
"""Light finalize + export inspection renders."""

from pathlib import Path
import subprocess
import pcbnew

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "export"
PREVIEWS = EXPORT / "previews"
PREVIEWS.mkdir(parents=True, exist_ok=True)
KICAD = Path(r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe")


def mm(v):
    return int(pcbnew.FromMM(v))


def main():
    board = pcbnew.LoadBoard(str(ROOT / "preamp-psu.kicad_pcb"))

    # Drop F.Cu USB_VBUS horizontals that skim the Type-C pad row
    removed = 0
    for t in list(board.GetTracks()):
        if not isinstance(t, pcbnew.PCB_TRACK):
            continue
        if t.GetNetname() != "USB_VBUS" or t.GetLayer() != pcbnew.F_Cu:
            continue
        y = pcbnew.ToMM(t.GetStart().y)
        dx = abs(pcbnew.ToMM(t.GetStart().x - t.GetEnd().x))
        if 13.0 < y < 15.5 and dx > 2.0:
            board.Remove(t)
            removed += 1
    print("removed usb row tracks", removed)

    # SBU pads: unique NC nets so they never short together
    def ensure_net(name: str):
        n = board.FindNet(name)
        if n is None:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
        return n

    nc_a8, nc_b8 = ensure_net("NC_A8"), ensure_net("NC_B8")
    usb_step = ROOT / "3dmodels" / "USB_C_Receptacle_HRO_TYPE-C-31-M-12.step"
    for fp in board.GetFootprints():
        if fp.GetReference() != "J2":
            continue
        for p in fp.Pads():
            if p.GetNumber() == "A8":
                p.SetNet(nc_a8)
            elif p.GetNumber() == "B8":
                p.SetNet(nc_b8)
        # Stock KiCad lacks this STEP; mutating Models()[i].m_Filename does not stick.
        if usb_step.is_file():
            fp.Models().clear()
            m = pcbnew.FP_3DMODEL()
            m.m_Filename = "${KIPRJMOD}/3dmodels/USB_C_Receptacle_HRO_TYPE-C-31-M-12.step"
            m.m_Show = True
            m.m_Scale.x = m.m_Scale.y = m.m_Scale.z = 1.0
            fp.Add3DModel(m)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(ROOT / "preamp-psu.kicad_pcb"), board)
    print("board saved")

    # Renders
    jobs = [
        ("top.png", ["--side", "top", "--zoom", "1.1"]),
        ("bottom.png", ["--side", "bottom", "--zoom", "1.1"]),
        ("iso.png", ["--side", "top", "--rotate", "-45,0,45", "--perspective", "--zoom", "1.0"]),
    ]
    for name, args in jobs:
        out = PREVIEWS / name
        cmd = [
            str(KICAD),
            "pcb",
            "render",
            "-o",
            str(out),
            "-w",
            "1600",
            "-h",
            "1000",
            "--quality",
            "high",
            "--background",
            "opaque",
            "-D",
            f"KIPRJMOD={ROOT}",
            *args,
            str(ROOT / "preamp-psu.kicad_pcb"),
        ]
        print("render", name)
        subprocess.run(cmd, check=False, cwd=str(ROOT))

    # Layer SVGs for copper inspection
    for layer, fname in [("F.Cu", "f_cu.svg"), ("B.Cu", "b_cu.svg"), ("F.SilkS", "f_silk.svg")]:
        out = PREVIEWS / fname
        subprocess.run(
            [
                str(KICAD),
                "pcb",
                "export",
                "svg",
                "-o",
                str(out),
                "-l",
                layer,
                "--page-size-mode",
                "2",
                str(ROOT / "preamp-psu.kicad_pcb"),
            ],
            check=False,
        )
        print("svg", fname)

    # Refresh gerbers/pos
    gdir = EXPORT / "gerbers"
    gdir.mkdir(exist_ok=True)
    subprocess.run([str(KICAD), "pcb", "export", "gerbers", "--output", str(gdir) + "/", str(ROOT / "preamp-psu.kicad_pcb")])
    subprocess.run([str(KICAD), "pcb", "export", "drill", "--output", str(gdir) + "/", str(ROOT / "preamp-psu.kicad_pcb")])
    subprocess.run(
        [
            str(KICAD),
            "pcb",
            "export",
            "pos",
            "--format",
            "csv",
            "--units",
            "mm",
            "--side",
            "both",
            "--output",
            str(EXPORT / "preamp-psu-pos.csv"),
            str(ROOT / "preamp-psu.kicad_pcb"),
        ]
    )
    print("fab exports refreshed")


if __name__ == "__main__":
    main()
