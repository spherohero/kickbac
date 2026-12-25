# Circuit

**Proposed.** For Austin. He owns the layout and the soldering; this gives the exact connections, the limits and the meter checks. `circuit.json` holds the same netlist, and `check_design.py` checks it.

![Schematic](circuit.svg)

## How it works

- **Power.** The Adafruit 6106 charges the battery and makes a steady 5 V. That rail is always on.
- **Controller.** The XIAO runs from the 5 V rail through diode D1. Seeed requires a diode there.
- **Alcohol sensor.** The MQ-3 heater draws 150 to 192 mA. Q1 switches it on only after the XIAO has started, because the 5 V converter can stall if it starts into more than about 200 mA.
- **Signals.** The MQ-3 output can reach 5 V, and the XIAO's inputs cannot take that. R1 and R2 halve it.
- **Blow sensor.** The pressure module runs from 3.3 V through a XIAO pin, so firmware can switch it off in sleep.

The perfboard sheets on the FigJam board show the hackathon circuit, with a double-pole switch and a separate booster. This replaces both. Do not combine the two.

## Wiring table

| Net | Connect together | Note |
|---|---|---|
| `BATTERY` | BT1.+, PS1.BATT+ | JST plug only. Check polarity first |
| `GND` | BT1.-, PS1.BATT-, PS1.G, U1.GND, Q1.S, R2.2, C1.2, C2.2, R4.2, R6.2, C4.2, R8.2, C5.2, R10.2, M2.GND, C3.2 | One common ground. The MQ-3 module GND is not on it |
| `+5V` | PS1.5V, D1.A, M1.VCC, C2.1, R5.1 | Always on. Thick, short wire to M1 |
| `XIAO_5V` | D1.K, U1.5V | Diode stripe faces the XIAO |
| `HEATER_RETURN` | M1.GND, Q1.D | The switched side. Sits near 5 V when the heater is off |
| `HEATER_ON` | U1.D10, R3.1 | High turns the heater on |
| `HEATER_GATE` | R3.2, Q1.G, R4.1 | R4 keeps the heater off during reset |
| `MQ_AO` | M1.AO, R1.1 | Up to 5 V. Never straight to the XIAO |
| `MQ_ADC` | R1.2, R2.1, C1.1, U1.D0 | Half of AO. Leave the D0 link open until the meter check |
| `V5_ADC` | R5.2, R6.1, C4.1, U1.D1 | Half of the 5 V rail |
| `BAT_PAD` | PS1.BAT, R7.1 | Measurement tap only |
| `BAT_ADC` | R7.2, R8.1, C5.1, U1.D4 | Half of the battery voltage |
| `USB_PAD` | PS1.VU, R9.1 | 5 V only while charging |
| `USB_SENSE` | R9.2, R10.1, U1.D3 | Also wakes the unit from sleep |
| `PRESSURE_POWER` | U1.D5, R11.1 | Lets firmware switch the sensor off in sleep |
| `PRESSURE_VCC` | R11.2, M2.VCC, C3.1 | 3.3 V, never 5 V |
| `PRESSURE_SCK` | U1.D8, M2.SCK |  |
| `PRESSURE_OUT` | U1.D9, M2.OUT |  |

**Leave open:** XIAO 3V3 (output only), D2 (boot pin), D6 and D7 (free), MQ-3 DO, and EN on the 6106.

**Part values**

| Ref | Value | Ref | Value |
|---|---|---|---|
| R1, R2 | 10 k | C1, C4, C5 | 100 nF |
| R3 | 220 | C2, C3 | 10 uF |
| R4 to R8, R10 | 100 k | D1 | 1N5817 |
| R9 | 68 k | Q1 | IRLZ44N, pins G D S from the front |
| R11 | 47 | | |

Q1 must be a logic-level part that switches fully at 3.3 V. A 2N7000 or an ordinary IRFZ44N will not do.

## Rules

1. Only the 6106 charges the battery. Never connect the battery to the XIAO's BAT pads, which have their own charger.
2. Do not cut the 6106's charge-rate jumper. At 1 A this battery takes about 3.5 hours. At 500 mA it would need about 6.5, and the charger always stops at 6.
3. Never feed the XIAO's 3V3 pin.
4. Unplug the battery before plugging USB into the XIAO. Seeed allows an outside 5 V supply only while its USB is disconnected.
5. Charge at room temperature and never unattended. The charger board has no battery temperature sensor.
6. Keep breath, liquid and the MQ-3's heat away from the battery and boards.
7. No silicone sealant, grease or tubing near the MQ-3. Its vapor ruins the sensor for good.
8. Plug in the XIAO's supplied antenna before powering it. Bluetooth does not work properly without it, and its tiny connector is only rated for about 30 uses.

## Bench checks before soldering

| Check | Good | Otherwise |
|---|---|---|
| MQ-3 module, unpowered, VCC to GND | 26 to 38 ohms | Stop. Wrong or damaged heater |
| MQ-3 module, the small resistor beside AO | Read the marking: `102` is 1 k, `103` is 10 k | Send Nicholas a photo |
| MQ-3 powered from a 5 V bench supply to settle | 48 hours if stored under a month, 72 hours up to six months, 168 hours beyond that | Readings drift until it is done |
| Each pressure module on a spare XIAO, tube open | Resting count within 6,700,000 of zero | Try the next one. The part's own zero error can exceed what its converter can read, so some will fail |
| Pressure module, blow gently into the tube | Count moves clearly, then returns | Try the next one |

## Meter checks, in order

Stop at the first wrong value. Black probe on `GND` unless stated.

| # | Connected so far | Measure | Expect |
|---|---|---|---|
| 1 | Battery alone | Its plug, red to black | 3.6 to 4.2 V |
| 2 | 6106 alone, no power | Battery socket pin that will meet the black wire, to pad G | Beeps on continuity. If the other pin beeps, stop |
| 3 | 6106 and battery | `+5V` | 4.90 to 5.10 V |
| 4 | Same | `USB_PAD`, charger unplugged then plugged in | 0 V, then 4.75 to 5.25 V |
| 5 | Add D1 and the XIAO | XIAO 5V pin | 4.5 to 4.8 V |
| 6 | Same | XIAO 3V3 pin | 3.2 to 3.4 V |
| 7 | Add Q1, R1 to R4, C1, C2 and the MQ-3. D0 and D10 not connected | MQ-3 GND pin | Close to 5 V. The heater is off |
| 8 | Touch `HEATER_ON` to the XIAO 3V3 pin | MQ-3 VCC to MQ-3 GND, after 1 minute | 4.90 to 5.10 V |
| 9 | Same | Current in the MQ-3 VCC wire | 150 to 200 mA |
| 10 | Same, after 10 minutes in clean air | `MQ_AO` | 0.02 to 1.5 V |
| 11 | Same | `MQ_ADC` | Half of check 10 |
| 12 | Heater off again | `MQ_ADC` | About 2.4 V, never above 2.6 V |
| 13 | Add R5 to R8, C4 and C5 | `V5_ADC`, `BAT_ADC` | About 2.5 V, then half the battery voltage |
| 14 | Add R9 and R10, charger plugged in | `USB_SENSE` | 2.8 to 3.1 V |
| 15 | Add the pressure module, firmware running | `PRESSURE_VCC` | 3.0 to 3.3 V |

Connect D0, D1, D3, D4 and D10 only after checks 1 to 14 pass.

If check 8 reads near 4.3 V, the module probably has a 5.1 ohm resistor in series with the heater. Report it; do not change the 5 V rail. If check 10 is below 0.02 V, the module's load resistor is too small for that sensor. Report it and stop.

## Calculated numbers

From `check_design.py`. Estimates are marked and need a real measurement.

| Item | Value |
|---|---|
| 5 V rail, nominal and highest | 4.95 V, 5.16 V |
| Highest voltage at D0 and D1, D3, D4 | 2.58 V, 3.12 V, 2.10 V |
| Battery current with the heater on | 309 mA, worst 392 mA (est.) |
| Time with the heater always on | 6.9 hours, worst 4.8 (est.) |
| Heater off, visible to phones | 53 hours (est.) |
| Asleep, waking every 10 seconds | 21 days (est.) |

The rail's worst-case tolerance is wider than the MQ-3's 5.0 +/- 0.1 V limit, so checks 3 and 8 decide, not the calculation.

## Sources

- Adafruit 6106: [guide](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-5v-boost-board) and [board files](https://github.com/adafruit/Adafruit-bq25185-with-5V-Boost-PCB). They cover the 200 mA stall, the 6-hour limit, the pads and the jumper.
- [TPS61023](https://www.ti.com/lit/ds/symlink/tps61023.pdf) converter and [bq25185](https://www.ti.com/lit/ds/symlink/bq25185.pdf) charger
- [XIAO ESP32-S3 series datasheet](https://files.seeedstudio.com/wiki/XIAO/Seeed_Studio_XIAO_ESP32-S3_Series_Datasheet-26.11.3.pdf), chapters 4 and 6, and the [ESP32-S3 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf), tables 2-2 and 3-1
- MQ-3: [Winsen manual](https://download.mikroe.com/documents/datasheets/MQ-3_datasheet.pdf) and [Hanwei data](https://cdn.sparkfun.com/assets/6/a/1/7/b/MQ-3.pdf)
- [HX710B](https://components101.com/sites/default/files/component_datasheet/hx710b_datasheet.pdf) and [MPS20N0040D-S](https://cdn.sparkfun.com/assets/home_page_posts/1/9/0/2/Pressure_Sensor.pdf)
- [IRLZ44N](https://www.mouser.com/datasheet/3/70/1/infineon_irlz44npbf_datasheet_en.pdf), [1N5817](https://www.mouser.com/datasheet/2/308/1N5817_D-2309635.pdf) and the [Adafruit 328 battery](https://www.adafruit.com/product/328)
