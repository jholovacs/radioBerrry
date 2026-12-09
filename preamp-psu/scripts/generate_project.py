#!/usr/bin/env python3
"""Generate Radioberry preamp-psu KiCad 10 schematic hierarchy (documentation).

IMPORTANT (Rev A):
  These sheets are a *block-diagram / documentation* schematic. Pins are not
  fully wired for ERC. Electrical connectivity for fabrication lives in
  ``build_finished_board.py`` + ``preamp-psu.kicad_pcb``.

  Do NOT "Update PCB from Schematic" against the finished board.

  Follow-on: rewrite sheet builders to attach globals to real library pin
  coordinates, add PWR_FLAGs / NC markers, and keep USB net names
  ``USB_DP`` / ``USB_DM`` in lockstep with the PCB.
"""

from __future__ import annotations

import copy
import json
import shutil
import uuid
from pathlib import Path

from kiutils.items.common import Position, Effects, Font, TitleBlock
from kiutils.items.schitems import (
    Connection,
    GlobalLabel,
    HierarchicalSheet,
    Junction,
    NoConnect,
    Property,
    SchematicSymbol,
    Stroke,
    SymbolProjectInstance,
    SymbolProjectPath,
    Text,
)
from kiutils.schematic import Schematic
from kiutils.symbol import Symbol, SymbolLib

ROOT = Path(__file__).resolve().parents[1]
SHEETS = ROOT / "sheets"
KICAD_SYM = Path(r"C:\Program Files\KiCad\10.0\share\kicad\symbols")
KICAD_FP = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")

PROJECT = "preamp-psu"
PATH_MARK = f"/{PROJECT}.kicad_sch/"


def uid() -> str:
    return str(uuid.uuid4())


def get_prop(sym: Symbol, key: str) -> str:
    for p in sym.properties or []:
        if p.key == key:
            return p.value or ""
    return ""


def set_prop(sym: Symbol, key: str, value: str) -> None:
    for p in sym.properties or []:
        if p.key == key:
            p.value = value
            return
    if sym.properties is None:
        sym.properties = []
    sym.properties.append(prop(key, value, hide=True))


def load_symbol(lib_file: str, name: str) -> Symbol:
    lib = SymbolLib().from_file(str(KICAD_SYM / lib_file))
    for sym in lib.symbols:
        if sym.entryName == name:
            s = copy.deepcopy(sym)
            s.libraryNickname = Path(lib_file).stem
            return s
    raise KeyError(f"{name} not in {lib_file}")


def collect_symbol_chain(lib_file: str, name: str) -> list[Symbol]:
    """Return [parent..., child] so extends chains are embedded for KiCad."""
    chain: list[Symbol] = []
    seen: set[str] = set()
    current = name
    while current and current not in seen:
        seen.add(current)
        sym = load_symbol(lib_file, current)
        chain.append(sym)
        current = sym.extends
    chain.reverse()  # parents first
    return chain


def prop(key: str, value: str, x: float = 0, y: float = 0, hide: bool = False) -> Property:
    p = Property(key=key, value=value, position=Position(x, y))
    p.effects = Effects(font=Font(height=1.27, width=1.27), hide=hide)
    return p


def make_instance(
    lib_sym: Symbol,
    ref: str,
    value: str,
    x: float,
    y: float,
    footprint: str | None = None,
    angle: float = 0,
    unit: int = 1,
) -> SchematicSymbol:
    inst = SchematicSymbol()
    inst.libraryNickname = lib_sym.libraryNickname
    inst.entryName = lib_sym.entryName
    inst.position = Position(x, y, angle)
    inst.unit = unit
    inst.inBom = True
    inst.onBoard = True
    inst.dnp = False
    inst.fieldsAutoplaced = True
    inst.uuid = uid()
    fp = footprint or get_prop(lib_sym, "Footprint")
    ds = get_prop(lib_sym, "Datasheet")
    inst.properties = [
        prop("Reference", ref, x, y - 2.54),
        prop("Value", value, x, y + 2.54),
        prop("Footprint", fp or "", hide=True),
        prop("Datasheet", ds, hide=True),
        prop("Description", get_prop(lib_sym, "Description"), hide=True),
    ]
    inst.instances = [
        SymbolProjectInstance(
            name=PROJECT,
            paths=[SymbolProjectPath(sheetInstancePath="/", reference=ref, unit=unit)],
        )
    ]
    return inst


def wire(x1, y1, x2, y2) -> Connection:
    c = Connection(type="wire")
    c.points = [Position(x1, y1), Position(x2, y2)]
    c.stroke = Stroke(width=0, type="default")
    c.uuid = uid()
    return c


def glabel(name: str, x: float, y: float, angle: float = 0, shape: str = "input") -> GlobalLabel:
    g = GlobalLabel()
    g.text = name
    g.shape = shape
    g.position = Position(x, y, angle)
    g.effects = Effects(font=Font(height=1.27, width=1.27))
    g.uuid = uid()
    return g


def junc(x, y) -> Junction:
    j = Junction()
    j.position = Position(x, y)
    j.uuid = uid()
    return j


def text(msg: str, x: float, y: float, size: float = 1.27) -> Text:
    t = Text()
    t.text = msg
    t.position = Position(x, y)
    t.effects = Effects(font=Font(height=size, width=size))
    t.uuid = uid()
    return t


def noconnect(x: float, y: float) -> NoConnect:
    nc = NoConnect()
    nc.position = Position(x, y)
    nc.uuid = uid()
    return nc


def place_pwr_flag(sch, cache, ref: str, x: float, y: float):
    """Documentation PWR_FLAG — does not drive the PCB netlist."""
    return place(sch, cache, "power.kicad_sym", "PWR_FLAG", ref, "PWR_FLAG", x, y)


def add_power_parity(
    sch,
    cache,
    flags: list[tuple[str, float, float]],
    ncs: list[tuple[float, float]] | None = None,
):
    """Attach PWR_FLAGs + no-connect markers for ERC scaffolding (doc sheets only).

    Flags use PCB net names (``USB_DP``/``USB_DM``, ``+3V3``, …). This does **not**
    change the fab netlist — PCB + ``build_finished_board.py`` remain source of truth.
    """
    if sch.noConnects is None:
        sch.noConnects = []
    for i, (name, x, y) in enumerate(flags):
        place_pwr_flag(sch, cache, f"#FLG_{name}_{i}", x, y)
        sch.globalLabels.append(glabel(name, x, y - 2.54, 90, "input"))
        sch.graphicalItems.append(wire(x, y, x, y - 2.54))
    for x, y in ncs or []:
        sch.noConnects.append(noconnect(x, y))


def new_sheet(title: str) -> Schematic:
    sch = Schematic.create_new()
    sch.version = 20260306
    sch.generator = "eeschema"
    sch.generatorVersion = "10.0"
    sch.uuid = uid()
    sch.titleBlock = TitleBlock(
        title=title,
        company="KJ5SKJ / radioBerrry",
        comments={1: "Radioberry preamp PSU 13.8V to 5.0-8.5V"},
    )
    sch.libSymbols = []
    sch.schematicSymbols = []
    sch.graphicalItems = []
    sch.globalLabels = []
    sch.labels = []
    sch.junctions = []
    sch.texts = []
    sch.sheets = []
    sch.noConnects = []
    return sch


def add_lib(sch: Schematic, cache: dict, lib_file: str, name: str) -> Symbol:
    key = f"{Path(lib_file).stem}:{name}"
    if key not in cache:
        cache[key] = load_symbol(lib_file, name)
    # Embed full extends chain (parents first)
    for sym in collect_symbol_chain(lib_file, name):
        exists = any(s.entryName == sym.entryName for s in sch.libSymbols)
        if not exists:
            sch.libSymbols.append(copy.deepcopy(sym))
    return cache[key]


def place(sch, cache, lib_file, name, ref, value, x, y, footprint=None, angle=0):
    sym = add_lib(sch, cache, lib_file, name)
    inst = make_instance(sym, ref, value, x, y, footprint=footprint, angle=angle)
    sch.schematicSymbols.append(inst)
    return inst


def postprocess_sch_text(text: str) -> str:
    """Fix kiutils quirks so KiCad 10.0 will load the file."""
    import re

    text = text.replace("(fields_autoplaced)", "(fields_autoplaced yes)")
    text = re.sub(
        r"\(effects \(font \(size ([0-9.]+) ([0-9.]+)\)\) hide\)",
        r"(effects (font (size \1 \2)) (hide yes))",
        text,
    )
    # Add missing angles on property (at x y) tokens only
    text = re.sub(
        r'(\(property "[^"]*" "[^"]*" \(at [0-9.-]+ [0-9.-]+)\)',
        r"\1 0)",
        text,
    )
    text = re.sub(
        r'(\(text "[^"]*" \(at [0-9.-]+ [0-9.-]+)\)',
        r"\1 0)",
        text,
    )
    # Do not add angle to sheet (at x y) — KiCad sheet at is 2-valued
    return text


def write_sch(sch: Schematic, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Ensure text angles are set before serialization
    for t in sch.texts or []:
        if t.position and t.position.angle is None:
            t.position.angle = 0
    for p in sch.schematicSymbols or []:
        for pr in p.properties or []:
            if pr.position and pr.position.angle is None:
                pr.position.angle = 0
    sch.to_file(str(path))
    fixed = postprocess_sch_text(path.read_text(encoding="utf-8"))
    path.write_text(fixed, encoding="utf-8")


def build_root(cache: dict) -> Schematic:
    sch = new_sheet("Radioberry Preamp PSU")
    sch.texts.append(text("Radioberry Preamp PSU - hierarchical root", 25, 20, 2.54))
    sch.texts.append(text("13.8 V in -> adjustable 5.0-8.5 V @ >=1.5 A out + ESP32/USB-C", 25, 25))

    sheets_def = [
        ("Input Protect", "sheets/input.kicad_sch", 40, 45),
        ("Buck 5V + 3V3", "sheets/buck_5v.kicad_sch", 120, 45),
        ("Buck ADJ + DAC", "sheets/buck_adj.kicad_sch", 40, 100),
        ("ESP32 + USB-C", "sheets/esp32_usb.kicad_sch", 120, 100),
        ("Sense + Enable", "sheets/sense_enable.kicad_sch", 80, 155),
    ]
    for title, fname, x, y in sheets_def:
        sh = HierarchicalSheet()
        sh.position = Position(x, y)
        sh.width = 50.8
        sh.height = 25.4
        sh.uuid = uid()
        sh.fieldsAutoplaced = True
        sh.sheetName = prop("Sheet name", title, x, y - 2.54)
        sh.fileName = prop("Sheet file", fname, x, y + 27.94)
        sh.properties = []
        sh.pins = []
        sch.sheets.append(sh)
    return sch


def build_input(cache: dict) -> Schematic:
    sch = new_sheet("Input Protect")
    # J1 VIN screw terminal
    place(
        sch,
        cache,
        "Connector.kicad_sym",
        "Screw_Terminal_01x02",
        "J1",
        "VIN_13V8",
        40,
        50,
        "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "Polyfuse",
        "F1",
        "2A",
        70,
        40,
        "Fuse:Fuse_1206_3216Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "D_Schottky",
        "D1",
        "SS34",
        95,
        55,
        "Diode_SMD:D_SMA",
        angle=270,
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C_Polarized",
        "C1",
        "220uF/35V",
        120,
        55,
        "Capacitor_SMD:CP_Elec_8x10.5",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C2",
        "100nF",
        140,
        55,
        "Capacitor_SMD:C_0805_2012Metric",
    )
    place(sch, cache, "power.kicad_sym", "GND", "#PWR01", "GND", 120, 70)
    place(sch, cache, "Connector.kicad_sym", "TestPoint", "TP1", "VIN", 160, 40, "TestPoint:TestPoint_Pad_D1.5mm")

    # Connectivity via global labels + a few wires for readability
    sch.globalLabels += [
        glabel("VIN_RAW", 55, 45, 180, "output"),
        glabel("VIN", 160, 45, 0, "output"),
        glabel("GND", 55, 60, 180, "passive"),
    ]
    sch.graphicalItems += [
        wire(55, 45, 65, 45),
        wire(75, 45, 90, 45),
        wire(100, 45, 115, 45),
        wire(125, 45, 155, 45),
    ]
    sch.texts.append(text("Shack 13.8 V -> PTC -> Schottky -> bulk -> VIN", 30, 25))
    add_power_parity(sch, cache, [("VIN", 165, 55), ("GND", 130, 75)])
    return sch


def build_buck_5v(cache: dict) -> Schematic:
    sch = new_sheet("Buck 5V + 3V3")
    place(
        sch,
        cache,
        "Regulator_Switching.kicad_sym",
        "XL1509-5.0",
        "U1",
        "XL1509-5.0",
        80,
        60,
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "L",
        "L1",
        "22uH",
        115,
        50,
        "Inductor_SMD:L_6.3x6.3_H3",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "D_Schottky",
        "D2",
        "SS34",
        100,
        80,
        "Diode_SMD:D_SMA",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C3",
        "22uF",
        60,
        80,
        "Capacitor_SMD:C_1206_3216Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C4",
        "100uF",
        140,
        60,
        "Capacitor_SMD:C_1206_3216Metric",
    )
    place(
        sch,
        cache,
        "Regulator_Linear.kicad_sym",
        "AMS1117-3.3",
        "U2",
        "AMS1117-3.3",
        170,
        60,
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C5",
        "22uF",
        195,
        60,
        "Capacitor_SMD:C_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C6",
        "100nF",
        210,
        60,
        "Capacitor_SMD:C_0805_2012Metric",
    )
    place(sch, cache, "power.kicad_sym", "+5V", "#PWR02", "+5V", 140, 40)
    place(sch, cache, "power.kicad_sym", "+3V3", "#PWR03", "+3V3", 210, 40)
    place(sch, cache, "power.kicad_sym", "GND", "#PWR04", "GND", 140, 90)
    place(sch, cache, "Connector.kicad_sym", "TestPoint", "TP2", "+5V", 150, 40, "TestPoint:TestPoint_Pad_D1.5mm")
    place(sch, cache, "Connector.kicad_sym", "TestPoint", "TP3", "+3V3", 220, 40, "TestPoint:TestPoint_Pad_D1.5mm")

    sch.globalLabels += [
        glabel("VIN", 40, 60, 180, "input"),
        glabel("+5V", 150, 50, 0, "output"),
        glabel("+3V3", 220, 50, 0, "output"),
        glabel("GND", 40, 90, 180, "passive"),
    ]
    sch.texts.append(text("XL1509-5.0 from VIN; AMS1117-3.3 for ESP32", 30, 25))
    add_power_parity(sch, cache, [("+5V", 155, 35), ("+3V3", 225, 35), ("GND", 150, 95)])
    return sch


def build_buck_adj(cache: dict) -> Schematic:
    sch = new_sheet("Buck ADJ + DAC")
    place(
        sch,
        cache,
        "Regulator_Switching.kicad_sym",
        "LM2596S-ADJ",
        "U3",
        "LM2596S-ADJ",
        80,
        55,
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "L",
        "L2",
        "33uH/3A",
        120,
        45,
        "Inductor_SMD:L_12x12mm_H6mm",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "D_Schottky",
        "D3",
        "SS54",
        105,
        75,
        "Diode_SMD:D_SMC",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C7",
        "100uF",
        55,
        75,
        "Capacitor_SMD:C_1206_3216Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C_Polarized",
        "C8",
        "220uF/16V",
        145,
        55,
        "Capacitor_SMD:CP_Elec_8x10.5",
    )
    # FB network: R1 top, R2 bottom, R3 from DAC
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R1",
        "22k",
        170,
        40,
        "Resistor_SMD:R_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R2",
        "2.7k",
        170,
        70,
        "Resistor_SMD:R_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R3",
        "47k",
        195,
        55,
        "Resistor_SMD:R_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Analog_DAC.kicad_sym",
        "MCP4725xxx-xCH",
        "U4",
        "MCP4725A0T",
        230,
        55,
        "Package_TO_SOT_SMD:SOT-23-6",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C9",
        "100nF",
        250,
        70,
        "Capacitor_SMD:C_0805_2012Metric",
    )
    place(sch, cache, "power.kicad_sym", "GND", "#PWR05", "GND", 170, 95)
    place(sch, cache, "Connector.kicad_sym", "TestPoint", "TP4", "VADJ", 150, 35, "TestPoint:TestPoint_Pad_D1.5mm")
    place(sch, cache, "Connector.kicad_sym", "TestPoint", "TP5", "FB", 185, 55, "TestPoint:TestPoint_Pad_D1.5mm")

    sch.globalLabels += [
        glabel("VIN", 40, 55, 180, "input"),
        glabel("VADJ", 150, 40, 0, "output"),
        glabel("FB", 185, 55, 0, "passive"),
        glabel("DAC_OUT", 215, 55, 180, "passive"),
        glabel("SDA", 250, 45, 0, "bidirectional"),
        glabel("SCL", 250, 50, 0, "bidirectional"),
        glabel("+3V3", 250, 40, 0, "input"),
        glabel("GND", 40, 95, 180, "passive"),
    ]
    sch.texts.append(
        text("LM2596S-ADJ + FB injection (R1/R2/R3) from MCP4725 ~5.0-8.5 V", 30, 20)
    )
    sch.texts.append(text("Tune R3 on bring-up; defaults aim 5-8.5 V span", 30, 25))
    add_power_parity(sch, cache, [("VADJ", 155, 30), ("+3V3", 255, 35), ("GND", 50, 100)])
    return sch


def build_esp32_usb(cache: dict) -> Schematic:
    sch = new_sheet("ESP32 + USB-C")
    place(
        sch,
        cache,
        "RF_Module.kicad_sym",
        "ESP32-WROOM-32E",
        "U5",
        "ESP32-WROOM-32E",
        120,
        80,
    )
    place(
        sch,
        cache,
        "Interface_USB.kicad_sym",
        "CP2102N-Axx-xQFN28",
        "U6",
        "CP2102N-A02-GQFN28",
        55,
        70,
    )
    place(
        sch,
        cache,
        "Connector.kicad_sym",
        "USB_C_Receptacle_USB2.0_16P",
        "J2",
        "USB_C",
        30,
        40,
        "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R4",
        "5.1k",
        45,
        25,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R5",
        "5.1k",
        55,
        25,
        "Resistor_SMD:R_0402_1005Metric",
    )
    # Auto-reset transistors
    place(
        sch,
        cache,
        "Transistor_FET.kicad_sym",
        "2N7002",
        "Q1",
        "2N7002",
        85,
        45,
    )
    place(
        sch,
        cache,
        "Transistor_FET.kicad_sym",
        "2N7002",
        "Q2",
        "2N7002",
        85,
        65,
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R6",
        "10k",
        100,
        40,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R7",
        "10k",
        100,
        60,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Switch.kicad_sym",
        "SW_Push",
        "SW1",
        "BOOT",
        170,
        40,
        "Button_Switch_SMD:SW_SPST_B3U-1000P",
    )
    place(
        sch,
        cache,
        "Switch.kicad_sym",
        "SW_Push",
        "SW2",
        "EN",
        170,
        60,
        "Button_Switch_SMD:SW_SPST_B3U-1000P",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R8",
        "10k",
        155,
        40,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R9",
        "10k",
        155,
        60,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C10",
        "10uF",
        145,
        100,
        "Capacitor_SMD:C_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C11",
        "100nF",
        160,
        100,
        "Capacitor_SMD:C_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R10",
        "4.7k",
        200,
        70,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R11",
        "4.7k",
        200,
        80,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "LED",
        "D4",
        "STATUS",
        200,
        100,
        "LED_SMD:LED_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R12",
        "1k",
        185,
        100,
        "Resistor_SMD:R_0402_1005Metric",
    )
    # USB VBUS diode-OR into +5V programming assist
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "D_Schottky",
        "D5",
        "BAT54",
        40,
        70,
        "Diode_SMD:D_SOD-123",
    )
    place(sch, cache, "power.kicad_sym", "+3V3", "#PWR06", "+3V3", 145, 30)
    place(sch, cache, "power.kicad_sym", "+5V", "#PWR07", "+5V", 40, 85)
    place(sch, cache, "power.kicad_sym", "GND", "#PWR08", "GND", 120, 120)

    sch.globalLabels += [
        glabel("+3V3", 145, 25, 90, "input"),
        glabel("+5V", 40, 90, 270, "input"),
        glabel("GND", 30, 120, 180, "passive"),
        glabel("SDA", 210, 70, 0, "bidirectional"),
        glabel("SCL", 210, 80, 0, "bidirectional"),
        glabel("ENABLE", 210, 90, 0, "output"),
        glabel("USB_DP", 50, 35, 0, "bidirectional"),
        glabel("USB_DM", 50, 45, 0, "bidirectional"),
    ]
    sch.texts.append(text("ESP32-WROOM-32E + CP2102N + USB-C (flash/serial)", 25, 15))
    sch.texts.append(text("GPIO21=SDA, GPIO22=SCL, GPIO4=ENABLE (active high via Q3 drive)", 25, 20))
    # USB SBU / unused: NC markers (PCB uses NC_A8 / NC_B8 — do not short)
    add_power_parity(
        sch,
        cache,
        [("+3V3", 150, 25), ("+5V", 45, 80), ("GND", 125, 125)],
        ncs=[(55, 55), (55, 60)],
    )
    return sch


def build_sense_enable(cache: dict) -> Schematic:
    sch = new_sheet("Sense + Enable")
    place(
        sch,
        cache,
        "Sensor_Energy.kicad_sym",
        "INA219AxD",
        "U7",
        "INA219AID",
        80,
        55,
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R13",
        "0.05/1W",
        50,
        40,
        "Resistor_SMD:R_2512_6332Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C12",
        "100nF",
        100,
        70,
        "Capacitor_SMD:C_0402_1005Metric",
    )
    # High-side P-FET + N-FET driver
    place(
        sch,
        cache,
        "Transistor_FET.kicad_sym",
        "AO3401A",
        "Q3",
        "AO3401A",
        140,
        45,
    )
    place(
        sch,
        cache,
        "Transistor_FET.kicad_sym",
        "2N7002",
        "Q4",
        "2N7002",
        140,
        75,
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R14",
        "100k",
        125,
        45,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "R",
        "R15",
        "10k",
        125,
        75,
        "Resistor_SMD:R_0402_1005Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "FerriteBead",
        "FB1",
        "600R@100MHz",
        175,
        40,
        "Inductor_SMD:L_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C13",
        "10uF",
        195,
        55,
        "Capacitor_SMD:C_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Device.kicad_sym",
        "C",
        "C14",
        "100nF",
        210,
        55,
        "Capacitor_SMD:C_0805_2012Metric",
    )
    place(
        sch,
        cache,
        "Connector.kicad_sym",
        "Screw_Terminal_01x02",
        "J3",
        "VOUT",
        230,
        50,
        "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm",
    )
    place(sch, cache, "Connector.kicad_sym", "TestPoint", "TP6", "VOUT", 215, 35, "TestPoint:TestPoint_Pad_D1.5mm")
    place(sch, cache, "power.kicad_sym", "GND", "#PWR09", "GND", 140, 100)
    place(sch, cache, "power.kicad_sym", "+3V3", "#PWR10", "+3V3", 100, 30)

    sch.globalLabels += [
        glabel("VADJ", 35, 40, 180, "input"),
        glabel("VOUT", 215, 40, 0, "output"),
        glabel("ENABLE", 140, 90, 270, "input"),
        glabel("SDA", 110, 45, 0, "bidirectional"),
        glabel("SCL", 110, 50, 0, "bidirectional"),
        glabel("+3V3", 100, 25, 90, "input"),
        glabel("GND", 230, 70, 0, "passive"),
    ]
    sch.texts.append(text("INA219 on high-side shunt; AO3401A enable (default OFF)", 25, 15))
    sch.texts.append(text("Output ferrite + caps for RF hygiene near preamp", 25, 20))
    add_power_parity(sch, cache, [("VOUT", 220, 30), ("+3V3", 105, 25), ("GND", 145, 105)])
    return sch


def write_project_json():
    # Start from KiCad template and customize
    pro_path = Path(r"C:\Program Files\KiCad\10.0\share\kicad\template\kicad.kicad_pro")
    data = json.loads(pro_path.read_text(encoding="utf-8"))
    data["meta"]["filename"] = f"{PROJECT}.kicad_pro"
    data.setdefault("board", {}).setdefault("design_settings", {})
    rules = data["board"]["design_settings"].setdefault("rules", {})
    rules.update(
        {
            "min_clearance": 0.15,
            "min_track_width": 0.15,
            "min_via_diameter": 0.6,
            "min_through_hole_diameter": 0.3,
            "min_via_annular_width": 0.15,
            "solder_mask_to_copper_clearance": 0.0,
        }
    )
    defaults = data["board"]["design_settings"].setdefault("defaults", {})
    defaults["track_widths"] = [0.15, 0.2, 0.25, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0]
    defaults["via_dimensions"] = [{"diameter": 0.6, "drill": 0.3}, {"diameter": 0.8, "drill": 0.4}]
    # Net classes for power
    data["net_settings"] = {
        "classes": [
            {
                "name": "Default",
                "clearance": 0.15,
                "track_width": 0.25,
                "via_diameter": 0.6,
                "via_drill": 0.3,
            },
            {
                "name": "Power",
                "clearance": 0.2,
                "track_width": 1.0,
                "via_diameter": 0.8,
                "via_drill": 0.4,
            },
        ],
        "meta": {"version": 3},
        "netclass_assignments": {
            "VIN": "Power",
            "VIN_RAW": "Power",
            "VADJ": "Power",
            "VOUT": "Power",
            "+5V": "Power",
            "+3V3": "Power",
            "GND": "Power",
        },
    }
    data["sheets"] = [
        ["Root", f"{PROJECT}.kicad_sch"],
        ["Input Protect", "sheets/input.kicad_sch"],
        ["Buck 5V + 3V3", "sheets/buck_5v.kicad_sch"],
        ["Buck ADJ + DAC", "sheets/buck_adj.kicad_sch"],
        ["ESP32 + USB-C", "sheets/esp32_usb.kicad_sch"],
        ["Sense + Enable", "sheets/sense_enable.kicad_sch"],
    ]
    (ROOT / f"{PROJECT}.kicad_pro").write_text(json.dumps(data, indent=2), encoding="utf-8")


def write_dru():
    dru = """(version 1)
(rule "PCBWay min clearance"
  (constraint clearance (min 0.15mm))
)
(rule "PCBWay min track"
  (constraint track_width (min 0.15mm))
)
(rule "PCBWay min hole"
  (constraint hole (min 0.3mm))
)
(rule "Power track width"
  (condition "A.hasNetclass('Power')")
  (constraint track_width (min 0.8mm))
)
(rule "Antenna keepout note"
  (constraint courtyard_clearance (min 0.2mm))
)
"""
    (ROOT / f"{PROJECT}.kicad_dru").write_text(dru, encoding="utf-8")


def write_fp_sym_tables():
    (ROOT / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n  (lib (name "preamp-psu")(type "KiCad")(uri "${KIPRJMOD}/footprints.pretty")(options "")(descr "Local footprints"))\n)\n',
        encoding="utf-8",
    )
    (ROOT / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n)\n',
        encoding="utf-8",
    )
    (ROOT / "footprints.pretty").mkdir(exist_ok=True)


def main():
    cache: dict = {}
    SHEETS.mkdir(parents=True, exist_ok=True)

    write_sch(build_root(cache), ROOT / f"{PROJECT}.kicad_sch")
    write_sch(build_input(cache), SHEETS / "input.kicad_sch")
    write_sch(build_buck_5v(cache), SHEETS / "buck_5v.kicad_sch")
    write_sch(build_buck_adj(cache), SHEETS / "buck_adj.kicad_sch")
    write_sch(build_esp32_usb(cache), SHEETS / "esp32_usb.kicad_sch")
    write_sch(build_sense_enable(cache), SHEETS / "sense_enable.kicad_sch")

    write_project_json()
    write_dru()
    write_fp_sym_tables()
    print("Schematic hierarchy written to", ROOT)


if __name__ == "__main__":
    main()
