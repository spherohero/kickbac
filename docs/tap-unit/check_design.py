"""Check the tap-unit circuit and recompute every limit quoted in its documents.

    python docs/tap-unit/check_design.py            check, then print the numbers
    python docs/tap-unit/check_design.py --wiring   print the wiring table

Values marked (est.) are engineering estimates to replace with measurements.
Everything else comes from the datasheets listed in CIRCUIT.md. This proves the
paper design is consistent. It does not prove a built unit works.
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
CIRCUIT = json.loads((HERE / "circuit.json").read_text(encoding="utf-8"))
PARTS, NETS = CIRCUIT["parts"], CIRCUIT["nets"]
GPIO = {
    "D0": 1, "D1": 2, "D2": 3, "D3": 4, "D4": 5, "D5": 6,
    "D6": 43, "D7": 44, "D8": 7, "D9": 8, "D10": 9,
}  # fmt: skip

failures = []


def check(ok, message):
    if not ok:
        failures.append(message)


def show(label, value):
    print(f"  {label:<50} {value}")


# --- Netlist -----------------------------------------------------------------

net_of = {}
for name, net in NETS.items():
    check(len(net["pins"]) >= 2, f"{name} connects nothing")
    for pin in net["pins"]:
        check(pin not in net_of, f"{pin} is on two nets")
        net_of[pin] = name
every_pin = {f"{ref}.{pin}" for ref, part in PARTS.items() for pin in part["pins"]}
listed = set(net_of) | set(CIRCUIT["not_connected"])
check(listed == every_pin, f"pins missing or unknown: {sorted(listed ^ every_pin)}")
check(not set(net_of) & set(CIRCUIT["not_connected"]), "pin both wired and open")

check("U1.3V3" not in net_of, "the XIAO 3V3 pin must never be an input")
check(set(NETS["XIAO_5V"]["pins"]) == {"D1.K", "U1.5V"}, "XIAO 5V needs its own diode")
check(net_of["M1.GND"] != "GND", "the heater must return through Q1")
check("U1.D2" not in net_of, "GPIO3 is a boot strapping pin")

# --- Electrical limits -------------------------------------------------------

BOOST = 0.595 * (1 + 732 / 100)  # TPS61023 reference and the 6106 resistors
BOOST_HIGH = 0.595 * 1.025 * (1 + 732 * 1.01 / (100 * 0.99))
SUPPLY_MAX = {"+5V": BOOST_HIGH, "MQ_AO": BOOST_HIGH, "BAT_PAD": 4.2, "USB_PAD": 5.25}


def neighbours(net):
    """(ohms, other net) for each resistor on a net."""
    for ref, part in PARTS.items():
        ends = [net_of.get(f"{ref}.{end}") for end in ("1", "2")]
        if "ohms" in part and net in ends:
            yield part["ohms"], ends[1 - ends.index(net)]


pin_volts = {}
for pin in GPIO:
    net = net_of.get(f"U1.{pin}")
    if net is None or pin in ("D5", "D8", "D9", "D10"):
        continue  # outputs, or a signal from a part powered below 3.3 V
    links = {other: ohms for ohms, other in neighbours(net)}
    source = next((other for other in links if other in SUPPLY_MAX), None)
    if source is None or "GND" not in links:
        check(False, f"{pin} is not behind a divider to ground")
        continue
    pin_volts[pin] = SUPPLY_MAX[source] * links["GND"] / (links["GND"] + links[source])
    check(pin_volts[pin] <= 3.3, f"{pin} can reach {pin_volts[pin]:.2f} V")
check(net_of["M2.VCC"] == "PRESSURE_VCC", "pressure module must run below 3.3 V")
check(5.0 * 0.95 * 100 / 168 >= 0.75 * 3.3, "USB sense cannot reach logic high")

HEATER, HEATER_WORST = 0.170, 0.200  # 29-33 ohm heater plus module; 26 ohm worst
check(4.9 <= BOOST <= 5.1, "heater supply is outside 5.0 +/- 0.1 V")
check(HEATER_WORST <= 0.200, "heater load is above the 200 mA start-up limit")

# --- Battery -----------------------------------------------------------------

CELL, CAPACITY, CAPACITY_MIN = 3.7, 2.500, 2.375


def battery_amps(heater, controller, efficiency):
    """Controller current is as Seeed measured it at a 3.7 V battery input."""
    rail = BOOST * heater
    board = CELL * controller * (4.65 / 4.35) * (4.95 / 4.65)  # two diode drops
    return (rail + board) / efficiency / CELL


ready = battery_amps(HEATER, 0.050, 0.92)
ready_worst = battery_amps(HEATER_WORST, 0.075, 0.90)
standby = battery_amps(0, 0.032, 0.90)
leak = 2.95 / 22e3 + BOOST / 832e3 + 20e-6 + BOOST / 200e3 + BOOST / 21e3 + 16e-6
asleep = leak * BOOST / 0.75 / CELL + CELL / 200e3 + 5e-6
beacon = asleep + 0.55 * battery_amps(0, 0.050, 0.90) / 10
hours_ready = CAPACITY * 0.85 / ready
hours_worst = CAPACITY_MIN * 0.80 / ready_worst
charge = CAPACITY / 1.0 * 1.4
charge_half = CAPACITY / 0.5 * 1.3
check(hours_worst >= 4, "cannot last a party")
check(charge < 6 < charge_half, "charge rate no longer matches the 6 h timer")

# --- Breath path -------------------------------------------------------------

HOLE_MM, DISCHARGE, AIR = 3.2, 0.62, 1.15


def pascals(litres_per_second):
    area = math.pi * (HOLE_MM / 2000) ** 2
    return AIR / 2 * (litres_per_second / 1000 / (DISCHARGE * area)) ** 2


def flow(pa):
    area = math.pi * (HOLE_MM / 2000) ** 2
    return DISCHARGE * area * math.sqrt(2 * pa / AIR) * 1000


WATER_25MM = 25 * 9.80665
check(pascals(0.2) < 2500, "blowing is harder than the 25 hPa guideline")
check(0.08 < flow(WATER_25MM) < 0.12, "threshold is far from 0.1 L/s")

RANGE = 0.5 * 3.3 / 128  # HX710B input limit at 3.3 V
OFFSET = 0.025 * 3.3 / 5  # sensor zero error scaled to 3.3 V
SENSITIVITY = [mv / 1000 * 3.3 / 5 / 40000 for mv in (50, 100)]  # volts per pascal
counts_per_pa = [s / (2 * RANGE) * 2**24 for s in SENSITIVITY]
noise_pa = 100e-9 / SENSITIVITY[0]  # 50 nV at 10 Hz, doubled for 40 Hz (est.)
drift_pa = 0.0008 * 40000
check(noise_pa * 100 < WATER_25MM, "threshold is too close to the noise")

# --- Radio and timing --------------------------------------------------------

DEVICE_ID = "kb-demo-01"
RECORD, SIGNATURE = 88, 64
advertising, scan_reply = 3 + 18, 2 + len(DEVICE_ID)
check(advertising <= 31 and scan_reply <= 31, "advertising data does not fit")
check(RECORD + SIGNATURE <= 512, "result is longer than a Bluetooth value")
LEASE, TEST_LIMIT = 120, 90
check(TEST_LIMIT + 20 <= LEASE, "no time left to upload")


def wiring():
    rows = ["| Net | Connect together | Note |", "|---|---|---|"]
    for name, net in NETS.items():
        rows.append(f"| `{name}` | {', '.join(net['pins'])} | {net['note']} |")
    return rows


if "--wiring" in sys.argv:
    print("\n".join(wiring()))
    sys.exit()

document = HERE / "CIRCUIT.md"
if document.exists():
    text = document.read_text(encoding="utf-8")
    for row in wiring():
        check(row in text, f"CIRCUIT.md wiring table is out of date: {row[:60]}")

print("Pins (highest voltage the XIAO can see)")
for pin, volts in sorted(pin_volts.items()):
    show(f"{pin} / GPIO{GPIO[pin]} {net_of['U1.' + pin]}", f"{volts:.2f} V")
print("Power")
show("Boost output, nominal and highest", f"{BOOST:.2f} V, {BOOST_HIGH:.2f} V")
show(
    "Heater ready, battery current",
    f"{ready * 1000:.0f} mA, worst {ready_worst * 1000:.0f} mA",
)
show(
    "Time with the heater always on (est.)",
    f"{hours_ready:.1f} h, worst {hours_worst:.1f} h",
)
show(
    "Standby, heater off, advertising (est.)",
    f"{CAPACITY * 0.85 / standby:.0f} h at {standby * 1000:.0f} mA",
)
show(
    "Sleep, waking every 10 s to advertise (est.)",
    f"{CAPACITY * 0.85 / beacon / 24:.0f} days at {beacon * 1000:.1f} mA",
)
show(
    "Sleep, radio off (est.)",
    f"{CAPACITY * 0.85 / asleep / 24:.0f} days at {asleep * 1000:.2f} mA",
)
show(
    "Full charge at 1 A and at 500 mA (est.)",
    f"{charge:.1f} h, {charge_half:.1f} h against a 6 h limit",
)
print("Breath path")
for q in (0.1, 0.2, 0.3):
    show(f"Pressure at {q} L/s through {HOLE_MM} mm", f"{pascals(q):.0f} Pa")
show(
    "Flow at the 25 mm water threshold",
    f"{flow(WATER_25MM):.3f} L/s ({WATER_25MM:.0f} Pa)",
)
show("Pressure counts per pascal", f"{counts_per_pa[0]:.0f} to {counts_per_pa[1]:.0f}")
show(
    "Noise and zero drift", f"{noise_pa:.2f} Pa (est.), {drift_pa:.0f} Pa per degree C"
)
show(
    "Sensor zero error against the input limit",
    f"{OFFSET * 1000:.1f} mV against {RANGE * 1000:.1f} mV",
)
print("Radio")
show(
    "Advertising, scan reply, result",
    f"{advertising}, {scan_reply}, {RECORD + SIGNATURE} bytes",
)
print(
    "\n"
    + (
        "FAILED\n  " + "\n  ".join(failures)
        if failures
        else "All design checks passed."
    )
)
sys.exit(bool(failures))
