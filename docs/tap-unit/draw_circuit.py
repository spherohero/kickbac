"""Draw circuit.svg. Run after changing circuit.json, then compare the two.

    uv run --no-project --with schemdraw==0.23 python docs/tap-unit/draw_circuit.py

The wiring table in CIRCUIT.md is the authority; this picture explains it.
"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

schemdraw.use("svg")
INK, SOFT = "#1d2733", "#5b6875"
SMALL = 11


def text(d, at, words, size=SMALL, color=INK, halign="left"):
    d.add(
        elm.Label()
        .theta(0)
        .at(at)
        .label(words, fontsize=size, color=color, halign=halign)
    )


def module(d, at, name, title, left=(), right=(), size=(3.4, 3.2)):
    """A boxed board. Pins are listed bottom to top as (label, anchor)."""
    pins = [elm.IcPin(name=p, side="left", anchorname=a) for p, a in left]
    pins += [elm.IcPin(name=p, side="right", anchorname=a) for p, a in right]
    box = d.add(
        elm.Ic(
            pins=pins, size=size, pinspacing=0.8, edgepadH=0.4, leadlen=0.5, lblsize=12
        )
        .theta(0)
        .at(at)
    )
    x, y = box.center
    text(d, (x, y + size[1] / 2 + 0.62), name, 13, halign="center")
    text(d, (x, y + size[1] / 2 + 0.22), title, 10, SOFT, "center")
    return box


def tag(d, at, words, side="right"):
    turn = 0 if side == "right" else 180
    d.add(elm.Tag(width=1.9, height=0.5).theta(turn).at(at).label(words, fontsize=10))


def ground(d, at):
    d.add(elm.Ground(lead=False).theta(0).at(at))


def rail(d, at):
    d.add(elm.Vdd(lead=False).theta(0).at(at).label("+5V", fontsize=SMALL))


def wire(d, *points):
    for a, b in zip(points, points[1:], strict=False):
        d.add(elm.Line().at(a).to(b))


def drop(d, at, part, words, length=1.9):
    """A part (its class) from a node straight down to ground."""
    d.add(elm.Dot().at(at))
    d.add(part().at(at).down(length))
    text(d, (at[0] + 0.32, at[1] - length / 2 - 0.1), words)
    ground(d, (at[0], at[1] - length))


def battery(d, top, bottom):
    """Long plate is positive."""
    x, middle = top[0], (top[1] + bottom[1]) / 2
    wire(d, top, (x, middle + 0.1))
    wire(d, (x - 0.35, middle + 0.1), (x + 0.35, middle + 0.1))
    wire(d, (x - 0.18, middle - 0.1), (x + 0.18, middle - 0.1))
    wire(d, (x, middle - 0.1), bottom)


def mosfet(d, x, y):
    """N-channel, gate on the right. Returns drain, gate and source points."""
    drain, gate, source = (x - 0.3, y + 0.9), (x + 0.9, y), (x - 0.3, y - 0.9)
    wire(d, gate, (x + 0.38, y))
    wire(d, (x + 0.38, y - 0.45), (x + 0.38, y + 0.45))
    for low, high in ((0.25, 0.5), (-0.13, 0.13), (-0.5, -0.25)):
        wire(d, (x + 0.2, y + low), (x + 0.2, y + high))
    wire(d, (x + 0.2, y + 0.375), (x - 0.3, y + 0.375), drain)
    wire(d, (x + 0.2, y - 0.375), (x - 0.3, y - 0.375), source)
    d.add(elm.Line(arrow="->").at((x - 0.3, y)).to((x + 0.2, y)))
    wire(d, (x - 0.3, y), (x - 0.3, y - 0.375))
    return drain, gate, source


def divider(d, x, y, source, top, bottom, cap, output):
    tag(d, (x, y), source, "left")
    a = d.add(elm.Resistor().at((x, y)).to((x + 2.6, y)).label(top, fontsize=SMALL))
    drop(d, a.end, elm.Resistor, bottom)
    end = (x + 4.9, y)
    d.add(elm.Line().at(a.end).to(end))
    if cap:
        drop(d, end, elm.Capacitor, cap)
    d.add(elm.Line().at(end).to((x + 6.9, y)))
    tag(d, (x + 6.9, y), output)


target = Path(__file__).parent / "circuit.svg"
with schemdraw.Drawing(show=False, file=str(target)) as d:
    d.config(
        fontsize=SMALL, color=INK, lw=1.3, margin=0.5, bgcolor="white",
        font="Arial, Helvetica, sans-serif",
    )  # fmt: skip

    # 1. Power
    text(d, (-3.4, 14.6), "1   Power", 15)
    ps = module(
        d, (0, 9.6), "PS1", "Adafruit 6106 charger and 5 V boost",
        left=(("BATT-", "bn"), ("BATT+", "bp")),
        right=(("G", "g"), ("BAT", "bat"), ("VU", "vu"), ("5V", "v5")),
        size=(3.4, 3.4),
    )  # fmt: skip
    x = -2.0
    wire(d, ps.bp, (x, ps.bp[1]))
    wire(d, ps.bn, (x, ps.bn[1]))
    battery(d, (x, ps.bp[1]), (x, ps.bn[1]))
    text(d, (x - 0.55, ps.bp[1] - 0.3), "BT1", halign="right")
    text(d, (x - 0.55, ps.bp[1] - 0.75), "2500 mAh", 10, SOFT, "right")
    node = (ps.v5[0] + 1.2, ps.v5[1])
    d.add(elm.Line().at(ps.v5).to(node))
    d.add(elm.Dot().at(node))
    d.add(elm.Line().at(node).to((node[0], node[1] + 0.5)))
    rail(d, (node[0], node[1] + 0.5))
    d1 = d.add(
        elm.Schottky()
        .at(node)
        .to((node[0] + 2.6, node[1]))
        .label("D1  1N5817", fontsize=SMALL)
    )
    tag(d, d1.end, "XIAO 5V")
    tag(d, ps.vu, "USB_PAD")
    tag(d, ps.bat, "BAT_PAD")
    d.add(elm.Line().at(ps.g).to((ps.g[0] + 0.3, ps.g[1])))
    ground(d, (ps.g[0] + 0.3, ps.g[1]))
    c2 = (node[0] + 6.6, node[1])
    rail(d, c2)
    drop(d, c2, elm.Capacitor, "C2  10 uF")

    # 2. Alcohol sensor
    text(d, (-3.4, 7.1), "2   Alcohol sensor and heater switch", 15)
    mq = module(
        d, (-1.6, 2.0), "M1", "MQ-3 module",
        right=(("GND", "g"), ("DO", "do"), ("AO", "ao"), ("VCC", "v")),
        size=(2.8, 3.2),
    )  # fmt: skip
    d.add(elm.Line().at(mq.v).to((mq.v[0] + 0.5, mq.v[1])))
    rail(d, (mq.v[0] + 0.5, mq.v[1]))
    d.add(elm.NoConnect().at(mq.do))
    start = (mq.ao[0] + 1.6, mq.ao[1])
    d.add(elm.Line().at(mq.ao).to(start))
    r1 = d.add(
        elm.Resistor()
        .at(start)
        .to((start[0] + 2.6, start[1]))
        .label("R1  10k", fontsize=SMALL)
    )
    drop(d, r1.end, elm.Resistor, "R2  10k")
    c1 = (r1.end[0] + 2.3, r1.end[1])
    d.add(elm.Line().at(r1.end).to(c1))
    drop(d, c1, elm.Capacitor, "C1  100 nF")
    d.add(elm.Line().at(c1).to((c1[0] + 2.0, c1[1])))
    tag(d, (c1[0] + 2.0, c1[1]), "D0")
    turn = (mq.g[0] + 0.7, mq.g[1])
    drain, pin, source = mosfet(d, turn[0] + 0.3, turn[1] - 1.3)
    wire(d, mq.g, turn, drain)
    ground(d, source)
    text(d, (source[0] - 0.4, source[1] + 0.95), "Q1", halign="right")
    text(d, (source[0] - 0.4, source[1] + 0.5), "IRLZ44N", 10, SOFT, "right")
    gate = (pin[0] + 0.6, pin[1])
    wire(d, pin, gate)
    drop(d, gate, elm.Resistor, "R4  100k")
    r3 = d.add(
        elm.Resistor()
        .at(gate)
        .to((gate[0] + 2.6, gate[1]))
        .label("R3  220", fontsize=SMALL)
    )
    tag(d, r3.end, "D10")

    # 3. Voltage checks
    text(d, (14.4, 14.6), "3   Voltage checks", 15)
    divider(d, 16.6, 13.0, "+5V", "R5  100k", "R6  100k", "C4  100 nF", "D1")
    divider(d, 16.6, 9.8, "BAT_PAD", "R7  100k", "R8  100k", "C5  100 nF", "D4")
    divider(d, 16.6, 6.6, "USB_PAD", "R9  68k", "R10  100k", None, "D3")

    # 4. Blow sensor
    text(d, (14.4, 3.2), "4   Blow sensor", 15)
    m2 = module(
        d, (21.6, -1.9), "M2", "HX710B pressure module",
        left=(("GND", "g"), ("SCK", "sck"), ("OUT", "out"), ("VCC", "v")),
        size=(2.8, 3.2),
    )  # fmt: skip
    begin = (16.6, m2.v[1])
    tag(d, begin, "D5", "left")
    r11 = d.add(
        elm.Resistor().at(begin).to((19.0, m2.v[1])).label("R11  47", fontsize=SMALL)
    )
    wire(d, r11.end, m2.v)
    d.add(elm.Dot().at(r11.end))
    d.add(elm.Capacitor().at(r11.end).down(2.4))
    text(d, (18.6, m2.v[1] - 1.3), "C3  10 uF", halign="right")
    ground(d, (19.0, m2.v[1] - 2.4))
    for pin, words in ((m2.out, "D9"), (m2.sck, "D8")):
        text(d, (pin[0] - 0.1, pin[1] - 0.12), words, halign="right")
    d.add(elm.Line().at(m2.g).to((m2.g[0] - 0.3, m2.g[1])))
    ground(d, (m2.g[0] - 0.3, m2.g[1]))

    # 5. Controller
    text(d, (27.6, 14.6), "5   Controller", 15)
    u = module(
        d, (30.4, 6.4), "U1", "Seeed XIAO ESP32-S3",
        left=(("D4", "d4"), ("D3", "d3"), ("D1", "d1"), ("D0", "d0"), ("GND", "g"), ("5V", "v5")),
        right=(("3V3", "v3"), ("D2", "d2"), ("D5", "d5"), ("D9", "d9"), ("D8", "d8"), ("D10", "d10")),
        size=(3.8, 5.0),
    )  # fmt: skip
    tag(d, u.v5, "XIAO 5V", "left")
    d.add(elm.Line().at(u.g).to((u.g[0] - 0.3, u.g[1])))
    ground(d, (u.g[0] - 0.3, u.g[1]))
    d.add(elm.NoConnect().at(u.d2))
    d.add(elm.NoConnect().at(u.v3))
    notes = (
        (u.d0, "alcohol", "right"), (u.d1, "5 V rail", "right"),
        (u.d3, "USB present", "right"), (u.d4, "battery", "right"),
        (u.d10, "heater on", "left"), (u.d8, "blow clock", "left"),
        (u.d9, "blow data", "left"), (u.d5, "blow power", "left"),
    )  # fmt: skip
    for pin, words, halign in notes:
        shift = -0.15 if halign == "right" else 0.15
        text(d, (pin[0] + shift, pin[1] - 0.12), words, 10, SOFT, halign)
