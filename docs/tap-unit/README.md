# Tap unit: the new kickBAC breathalyzer

**Proposed December 24, 2026.** Nothing here has been bought, built, flashed, migrated or deployed. It replaces the hackathon unit, which was returned. The USB-only, Wi-Fi and battery-boost documents describe that old unit.

One battery-powered handheld. A phone taps it, talks to it over Bluetooth and carries its result to the server. The server owns every test session and keeps the database.

```mermaid
sequenceDiagram
    actor P as Player
    participant A as Phone app
    participant U as Tap unit
    participant S as Server and database
    P->>A: Tap the sticker
    A->>S: Which unit is this?
    A->>U: Connect over Bluetooth
    U-->>A: Warmed up and ready
    A->>S: Start my test
    S-->>A: Session, valid for 2 minutes
    A->>U: Session ID
    P->>U: Blow for 4 seconds
    U-->>A: Signed result
    A->>S: The same bytes, unchanged
    S->>S: Check the signature, save once
    S-->>A: Saved result
```

The first tap of the night still sets up or joins the party, exactly as today. It also wakes the unit so it can warm up. Only a later tap on the test screen starts a test.

| Document | For |
|---|---|
| [CIRCUIT.md](CIRCUIT.md) | Austin: schematic, wiring table, meter checks |
| [BREATH_AND_CASE.md](BREATH_AND_CASE.md) | Austin and Nicholas: air path, case, hygiene, heat |
| [UNIT_PROTOCOL.md](UNIT_PROTOCOL.md) | Nicholas and Liam: Bluetooth, blow rules, signed record |
| [SERVER_AND_APP.md](SERVER_AND_APP.md) | Nicholas and Liam: database, routes, app changes |

## Main choices

| Choice | Why | Instead of |
|---|---|---|
| Phone carries the result over Bluetooth | No Wi-Fi setup, and no password stored on the unit | A Wi-Fi unit |
| The unit signs every result | An edited app cannot invent or change a reading. Only a public key ever leaves the unit, so there is no secret to copy around | Trusting the phone's report |
| The MQ-3 heater has its own switch | The 5 V converter can stall if it starts into more than about 200 mA. The heater is also off while charging or asleep | Heater wired straight to 5 V |
| A pressure sensor confirms the blow | The hackathon unit could not tell a breath from no breath | Guessing from the alcohol sensor |
| The sensor stays hot all party | About 7 hours on one charge, and nobody waits between turns | Heating for each test |
| Four ready-made boards on perfboard | One unit, few parts, repairable | A custom circuit board |
| The unit keeps the ID `kb-demo-01` | The sticker, printed ID and phone shortcuts keep working | A new sticker and new shortcuts |

## Decisions for Nicholas

1. **Buy the parts below.** About $34 plus shipping.
2. **Signed results or phone-reported results.** Signed is recommended. It is already prototyped and tested, and nobody has to trust the app.
3. **Apple Developer Program, $99 a year.** Not needed to build or test. A free account covers [3 phones, and the app must be reinstalled every 7 days](https://developer.apple.com/help/account/basics/about-your-developer-account), so a real party needs it. It also lets a tap open the app on every phone without a per-phone shortcut.
4. **What a player sees.** BAC stays unavailable. The proposal is a plain number such as "Sensor response: 4.4 times clean air", never a BAC, a color band or a pass/fail. Agree the wording with Liam.

## Parts

Checked December 24, 2026. Mouser lists the three main parts, so one order covers them. Adafruit and DigiKey show the charger board out of stock. Recheck stock in the cart.

| Buy | Price | Note |
|---|---|---|
| [Seeed XIAO ESP32-S3](https://www.seeedstudio.com/XIAO-ESP32S3-p-5627.html), the standard version, Mouser 713-113991114 | $7.49 | Mouser warns of a possible 15% tariff |
| [Adafruit 6106](https://www.adafruit.com/product/6106) charger and 5 V boost, Mouser 485-6106 | $8.95 | 109 in stock, next delivery March 2027 |
| [Adafruit 328](https://www.adafruit.com/product/328) battery, 2500 mAh, Mouser 485-328 | $14.95 | 191 in stock |
| IRLZ44N transistor, Mouser 942-IRLZ44NPBF | about $2 | Active part. The IRLB8721 in many guides is discontinued |
| 1N5817 diode | about $0.70 | 1N5818 or 1N5819 also work |

**Look for these first:** the MQ-3 module, the pressure modules (HX710B, 0-40 kPa), the NFC sticker, perfboard, two 10 k resistors, two 10 uF capacitors and one 100 nF capacitor. A normal resistor kit covers the rest: six 100 k, one 68 k, one 220, one 47, and two more 100 nF capacitors.

**If missing:** pressure modules were $8.99 for four in October. A pack of 100 jumbo straws for mouthpieces is about $9. With both, the total is about $52 plus shipping, slightly over the $30-50 target.

## Order of work

Steps 2 to 4 need only the bare XIAO, so they do not wait for the circuit.

| Step | Owner | Done when |
|---|---|---|
| 1. Find parts, order the rest | Nicholas, Austin | The MQ-3 and pressure modules are in hand and bench-checked |
| 2. Server change | Nicholas | Reviewed and merged. Going live needs a verified snapshot and Nicholas's approval |
| 3. Firmware on a bare XIAO, simulated blows | Nicholas | The test server accepts a result signed by the board |
| 4. App | Liam | A simulated signed result reaches history on a real iPhone |
| 5. Circuit | Austin | Every meter check in CIRCUIT.md passes |
| 6. Air path and case | Austin, Nicholas | The blow, heat and tap tests pass |
| 7. Whole system | Everyone | Two phones and two players share one unit through a full evening |

## What has been checked

| Checked | Result |
|---|---|
| Circuit | `check_design.py` checks the netlist and limits. It also rejects ten deliberate wiring mistakes |
| Server change, as a prototype outside this repository | All existing backend tests plus 25 new ones pass (658). The schema number and route count were the only expectations updated. Eleven deliberate security breaks were each caught |
| Signing | A record signed by mbedTLS 2.28 in C is accepted by the prototype server. It matches a second implementation and the published RFC 6979 answers byte for byte |
| Firmware | A feasibility build with the final pins, Bluetooth, signing and sleep compiles on the pinned toolchain: 531 KB flash, 30 KB RAM |

**Not checked:** anything physical. No board, sensor, battery, blow, phone or sticker has been tested. Run times are estimates from datasheets. The app changes have not been compiled.

**FigJam board.** Only a small preview image was available here. Its pictures and layout shaped the case, but its small text could not be read. Compare its must-have list with this page before approving.

## Limits that do not change

- An MQ-3 reading is not a BAC. Breath moisture, warmth and other vapors move it too. This is not a medical device and never says anyone is safe to drive.
- A signature proves which unit measured something. It does not prove who blew.
- No blow means no result, not zero.
