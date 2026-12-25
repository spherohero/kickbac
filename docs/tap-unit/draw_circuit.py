"""Draw circuit.svg. Run after changing circuit.json, then compare the two.

    uv run --no-project --with schemdraw==0.23 python docs/tap-unit/draw_circuit.py

The wiring table in CIRCUIT.md is the authority; this picture explains it.
"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

schemdraw.use("svg")
INK, SOFT = "#1d2733", "#4f5b67"
BODY, NOTE, TITLE = 14, 12.5, 18


def text(d, at, words, size=BODY, color=INK, halign="left"):
    d.add(
        elm.Label()
        .theta(0)
        .at(at)
        .label(words, fontsize=size, color=color, halign=halign)
    )


def wire(d, *points):
    for a, b in zip(points, points[1:], strict=False):
        d.add(elm.Line().at(a).to(b))


def module(d, at, name, title, left=(), right=(), size=(3.4, 3.2)):
    """A boxed board. Pins are listed bottom to top as (label, anchor)."""
    pins = [elm.IcPin(name=p, side="left", anchorname=a) for p, a in left]
    pins += [elm.IcPin(name=p, side="right", anchorname=a) for p, a in right]
    box = d.add(
        elm.Ic(
            pins=pins,
            size=size,
            pinspacing=0.8,
            edgepadH=0.4,
            leadlen=0.5,
            lblsize=BODY,
        )
        .theta(0)
        .at(at)
    )
    x, y = box.center
    text(d, (x, y + size[1] / 2 + 0.65), name, 16, halign="center")
    text(d, (x, y + size[1] / 2 + 0.2), title, NOTE, SOFT, "center")
    return box


def tag(d, at, words, side="right"):
    turn = 0 if side == "right" else 180
    d.add(elm.Tag(width=2.0, height=0.6).theta(turn).at(at).label(words, fontsize=NOTE))


def ground(d, at):
    d.add(elm.Ground(lead=False).theta(0).at(at))


def rail(d, at):
    d.add(elm.Vdd(lead=False).theta(0).at(at).label("+5V", fontsize=BODY))


def drop(d, at, part, words, length=1.9):
    """A part (its class) from a node straight down to ground."""
    d.add(elm.Dot().at(at))
    d.add(part().at(at).down(length))
    text(d, (at[0] + 0.34, at[1] - length / 2 - 0.12), words)
    ground(d, (at[0], at[1] - length))


def across(d, part, start, length, words):
    return d.add(
        part().at(start).to((start[0] + length, start[1])).label(words, fontsize=BODY)
    )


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
    node = across(d, elm.Resistor, (x, y), 2.4, top).end
    drop(d, node, elm.Resistor, bottom)
    end = (x + 4.9, y)
    wire(d, node, end)
    if cap:
        drop(d, end, elm.Capacitor, cap)
    wire(d, end, (x + 6.7, y))
    tag(d, (x + 6.7, y), output)


def power(d):
    text(d, (-4.2, 15.0), "1   Power", TITLE)
    ps = module(
        d, (0, 9.7), "PS1", "Adafruit 6106",
        left=(("BATT-", "bn"), ("BATT+", "bp")),
        right=(("G", "g"), ("BAT", "bat"), ("VU", "vu"), ("5V", "v5")),
        size=(3.4, 3.4),
    )  # fmt: skip
    x = -1.8
    wire(d, ps.bp, (x, ps.bp[1]))
    wire(d, ps.bn, (x, ps.bn[1]))
    battery(d, (x, ps.bp[1]), (x, ps.bn[1]))
    text(d, (x - 0.5, ps.bp[1] - 0.35), "BT1", halign="right")
    text(d, (x - 0.5, ps.bp[1] - 0.85), "2500 mAh", NOTE, SOFT, "right")
    node = (ps.v5[0] + 0.7, ps.v5[1])
    wire(d, ps.v5, node)
    d.add(elm.Dot().at(node))
    wire(d, node, (node[0], node[1] + 0.4))
    rail(d, (node[0], node[1] + 0.4))
    tag(d, across(d, elm.Schottky, node, 2.6, "D1  1N5817").end, "XIAO 5V")
    tag(d, ps.vu, "USB_PAD")
    tag(d, ps.bat, "BAT_PAD")
    wire(d, ps.g, (ps.g[0] + 0.3, ps.g[1]))
    ground(d, (ps.g[0] + 0.3, ps.g[1]))
    c2 = (node[0] + 3.4, node[1] - 1.5)
    rail(d, c2)
    drop(d, c2, elm.Capacitor, "C2  10 uF", 1.6)


def alcohol(d):
    text(d, (-4.2, 7.4), "2   Alcohol sensor and heater switch", TITLE)
    mq = module(
        d, (-2.6, 2.2), "M1", "MQ-3 module",
        right=(("GND", "g"), ("DO", "do"), ("AO", "ao"), ("VCC", "v")),
        size=(2.8, 3.2),
    )  # fmt: skip
    wire(d, mq.v, (mq.v[0] + 0.5, mq.v[1]))
    rail(d, (mq.v[0] + 0.5, mq.v[1]))
    d.add(elm.NoConnect().at(mq.do))
    start = (mq.ao[0] + 1.2, mq.ao[1])
    wire(d, mq.ao, start)
    node = across(d, elm.Resistor, start, 2.4, "R1  10k").end
    drop(d, node, elm.Resistor, "R2  10k", 1.7)
    c1 = (node[0] + 2.2, node[1])
    wire(d, node, c1)
    drop(d, c1, elm.Capacitor, "C1  100 nF", 1.7)
    wire(d, c1, (c1[0] + 1.5, c1[1]))
    tag(d, (c1[0] + 1.5, c1[1]), "D0")
    turn = (mq.g[0] + 0.7, mq.g[1])
    drain, pin, source = mosfet(d, turn[0] + 0.3, turn[1] - 1.5)
    wire(d, mq.g, turn, drain)
    ground(d, source)
    text(d, (source[0] - 0.4, source[1] + 0.95), "Q1", halign="right")
    text(d, (source[0] - 0.4, source[1] + 0.45), "IRLZ44N", NOTE, SOFT, "right")
    gate = (pin[0] + 0.6, pin[1])
    wire(d, pin, gate)
    drop(d, gate, elm.Resistor, "R4  100k", 1.7)
    tag(d, across(d, elm.Resistor, gate, 2.4, "R3  220").end, "D10")


def blow(d):
    text(d, (-4.2, -4.0), "3   Blow sensor", TITLE)
    m2 = module(
        d, (3.0, -9.0), "M2", "HX710B pressure module",
        left=(("GND", "g"), ("SCK", "sck"), ("OUT", "out"), ("VCC", "v")),
        size=(2.8, 3.2),
    )  # fmt: skip
    start = (-2.0, m2.v[1])
    tag(d, start, "D5", "left")
    node = across(d, elm.Resistor, start, 2.4, "R11  47").end
    wire(d, node, m2.v)
    d.add(elm.Dot().at(node))
    d.add(elm.Capacitor().at(node).down(2.4))
    text(d, (node[0] - 0.4, node[1] - 1.35), "C3  10 uF", halign="right")
    ground(d, (node[0], node[1] - 2.4))
    for pin, words in ((m2.out, "D9"), (m2.sck, "D8")):
        text(d, (pin[0] - 0.12, pin[1] - 0.13), words, halign="right")
    wire(d, m2.g, (m2.g[0] - 0.3, m2.g[1]))
    ground(d, (m2.g[0] - 0.3, m2.g[1]))


def controller(d):
    text(d, (12.6, 15.0), "4   Controller", TITLE)
    u = module(
        d, (17.0, 8.0), "U1", "Seeed XIAO ESP32-S3",
        left=(("D4", "d4"), ("D3", "d3"), ("D1", "d1"), ("D0", "d0"), ("GND", "g"), ("5V", "v5")),
        right=(("3V3", "v3"), ("D2", "d2"), ("D5", "d5"), ("D9", "d9"), ("D8", "d8"), ("D10", "d10")),
        size=(3.8, 5.0),
    )  # fmt: skip
    tag(d, u.v5, "XIAO 5V", "left")
    wire(d, u.g, (u.g[0] - 0.3, u.g[1]))
    ground(d, (u.g[0] - 0.3, u.g[1]))
    d.add(elm.NoConnect().at(u.d2))
    d.add(elm.NoConnect().at(u.v3))
    for pin, words, side in (
        (u.d0, "alcohol", -1), (u.d1, "5 V rail", -1), (u.d3, "USB present", -1),
        (u.d4, "battery", -1), (u.d10, "heater on", 1), (u.d8, "blow clock", 1),
        (u.d9, "blow data", 1), (u.d5, "blow power", 1),
    ):  # fmt: skip
        halign = "right" if side < 0 else "left"
        text(d, (pin[0] + side * 0.15, pin[1] - 0.13), words, NOTE, SOFT, halign)


def checks(d):
    text(d, (12.6, 4.6), "5   Voltage checks", TITLE)
    divider(d, 14.8, 3.0, "+5V", "R5  100k", "R6  100k", "C4  100 nF", "D1")
    divider(d, 14.8, -0.8, "BAT_PAD", "R7  100k", "R8  100k", "C5  100 nF", "D4")
    divider(d, 14.8, -4.6, "USB_PAD", "R9  68k", "R10  100k", None, "D3")


target = Path(__file__).parent / "circuit.svg"
with schemdraw.Drawing(show=False, file=str(target)) as drawing:
    drawing.config(
        fontsize=BODY, color=INK, lw=1.5, margin=0.5, bgcolor="white",
        font="Arial, Helvetica, sans-serif",
    )  # fmt: skip
    for section in (power, alcohol, blow, controller, checks):
        section(drawing)
