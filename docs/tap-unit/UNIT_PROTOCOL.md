# Unit protocol, version 1

**Proposed.** What the unit does, how a phone talks to it, and the exact bytes it signs. Numbers marked "start" are first guesses to tune on the bench.

## Unit states

| Code | State | Heater | Meaning |
|---|---|---|---|
| 0 | STANDBY | off | Awake and visible to phones |
| 1 | CHARGING | off | USB is plugged in. No tests |
| 2 | WARMING | on | Sensor not steady yet |
| 3 | READY | on | Can start a test |
| 4 | WAITING | on | Waiting for the player to blow |
| 5 | BLOWING | on | Blow detected |
| 6 | READING | on | Blow finished, sensor still responding |
| 7 | RESULT | on | Signed result waiting for the phone |
| 8 | RECOVERING | on | Sensor returning to clean air |
| 9 | LOW_BATTERY | off | Charge before testing |
| 10 | FAULT | off | See the error code |

- **Waking.** Any phone connection starts the warm-up. That is why the party tap wakes the unit.
- **Warm-up.** At least 90 seconds, and until the reading changes less than 1% in 10 seconds (start). After 10 minutes without settling: FAULT.
- **Staying ready.** The heater stays on until 60 minutes after the last connection (start), then STANDBY for 10 minutes, then sleep.
- **Sleep.** The unit wakes every 10 seconds to advertise for about 0.3 seconds. A phone finds it within about 15 seconds. After 7 days without a phone it stops advertising, and plugging in USB wakes it.
- **Recovery.** Back to READY within 10% of the clean-air reading, or after 120 seconds with the `elevated_baseline` flag set on the next result.
- **Battery.** No tests below 3.5 V, sleep at 3.4 V (start).
- **Lost connection.** Before the blow starts, the test is cancelled. After that, the unit finishes and keeps the result, so the phone can reconnect and read it.
- **Result.** Kept until the phone writes DONE, or for 120 seconds.
- **Reset.** The heater is off at every reset. A test in progress is lost and must be started again.

**Status light.** The XIAO's own yellow light, seen through a small hole:

| Light | Meaning |
|---|---|
| Off | Asleep, standing by or charging |
| One blink a second | Warming up, or the sensor is recovering |
| On | Ready |
| Fast blinking | Blow now, and keep going until it stops |
| Two short blinks, then a pause | Needs charging or attention. The app says which |

## Bluetooth service

Service `4b420001-6b69-636b-4241-432d74617001`. The other UUIDs differ only in the first group. Numbers are little-endian. IDs are the 16 UUID bytes in their written order.

| UUID starts | Name | Access | Content |
|---|---|---|---|
| `4b420002` | INFO | read | 73 bytes: protocol (1), hardware revision (1), 2 zero bytes, firmware version (4), public key (65) |
| `4b420003` | STATUS | read, notify | 16 bytes, below |
| `4b420004` | COMMAND | write with response | One command, below |
| `4b420005` | RESULT | read | 152 bytes: record (88), signature (64). Empty when there is none |

- The advertised name is the unit ID, for example `kb-demo-01`. The service UUID is in the advertisement.
- Advertise every 20 ms for 30 seconds, then every 152.5 ms, as [Apple recommends](https://developer.apple.com/accessories/Accessory-Design-Guidelines.pdf).
- One phone at a time. Outside a test, the unit drops a phone that has sent nothing for 30 seconds, so nobody can hold it by accident.
- No pairing. Nothing here is secret, and a result is useless without the session owner's login.

**STATUS**

| Offset | Type | Field |
|---|---|---|
| 0 | u8 | Protocol, 1 |
| 1 | u8 | State code |
| 2 | u8 | Last error |
| 3 | u8 | Bits: 0 USB plugged in, 1 heater on, 2 low battery, 3 result waiting |
| 4 | u16 | Seconds left to warm up, or to start blowing |
| 6 | u16 | Blow time so far, ms |
| 8 | u16 | Battery, mV |
| 10 | u8 | Battery percent, estimated. 255 is unknown |
| 11 | u8 | Zero |
| 12 | u32 | Tests completed |

**COMMAND**

| Bytes | Command | Allowed in |
|---|---|---|
| `01` | CANCEL | WAITING, BLOWING, READING |
| `02` and session ID | START | READY |
| `03` and measurement ID | DONE: the server has it, forget the result | RESULT |

**Errors**

| Code | Name | Tell the player |
|---|---|---|
| 0 | none | |
| 1 | no_blow | No blow detected. Try again |
| 2 | too_short | Keep blowing until the ring fills |
| 3 | too_hard_or_blocked | Blow more gently and keep the vents clear |
| 4 | not_ready | Warming up |
| 5 | low_battery | Charge the breathalyzer |
| 6 | charging | Unplug it to start a test |
| 7 | sensor_fault | The sensor needs attention |
| 8 | power_fault | The breathalyzer needs attention |
| 9 | bad_command | Update the app |

**Bench builds only.** `4b420006` streams raw readings ten times a second: pressure counts (i32), MQ-3 counts (u16), AO in 0.1 mV (u16), 5 V rail in mV (u16), battery in mV (u16). It shows the sensors working without USB, which must stay unplugged while the battery is connected. Leave it out of normal builds.

## What counts as a blow

1. The unit keeps measuring still-air pressure until the blow starts. This matters: the sensor's zero can drift about 32 Pa per degree C.
2. The blow starts when pressure passes the saved 25 mm water threshold, 245 Pa.
3. It must stay above that for 4.0 seconds. Gaps up to 150 ms are ignored (start).
4. Above 5,000 Pa it is refused as too hard or blocked. Covered vents can raise the pressure with no air reaching the sensor.
5. The player has 25 seconds to start and three tries. The whole test ends 90 seconds after START.
6. The alcohol sensor's highest reading is taken from the start of the blow until 6 seconds after it ends.

No accepted blow means no record. The unit never reports zero in its place. `blow_ms` is the measured time above the threshold, so it is a real duration, not a timed window.

## The signed record

88 bytes, little-endian, no padding.

| Offset | Type | Field | Meaning |
|---|---|---|---|
| 0 | 4 bytes | magic | `KBR1` |
| 4 | u8 | sensor | 1 is MQ-3 |
| 5 | u8 | flags | 1 simulated, 2 elevated baseline, 4 heater voltage outside 4.8 to 5.2 V. Others zero |
| 6 | u16 | reserved | 0 |
| 8 | 16 bytes | session_id | From START |
| 24 | 16 bytes | measurement_id | Random UUID made by the unit |
| 40 | u32 | firmware | major x 65536 + minor x 256 + patch |
| 44 | u32 | test_counter | Rises by at least 1 per test and never repeats |
| 48 | u32 | heater_on_s | Seconds since the heater came on |
| 52 | u16 | baseline_counts | Clean-air ADC reading, 0 to 4095 |
| 54 | u16 | peak_counts | Highest ADC reading, 0 to 4095 |
| 56 | u16 | baseline_ao_dmv | Clean-air voltage at the module's AO pin, 0.1 mV |
| 58 | u16 | peak_ao_dmv | Highest AO voltage, 0.1 mV |
| 60 | u16 | heater_mv | 5 V rail during the test, mV |
| 62 | u16 | battery_mv | mV |
| 64 | u16 | blow_ms | Measured blow time |
| 66 | u16 | window_ms | Length of the reading window |
| 68 | u16 | peak_at_ms | When the peak came, from the start of the blow |
| 70 | u16 | pressure_samples | Samples during the blow |
| 72 | i32 | pressure_zero | Still-air counts just before the blow |
| 76 | i32 | pressure_mean | Mean above zero during the blow, counts |
| 80 | i32 | pressure_peak | Highest above zero, counts |
| 84 | i32 | pressure_threshold | Counts at 25 mm of water |

**Signature.** ECDSA on P-256 over SHA-256 of the 88 bytes, using the deterministic method in RFC 6979. It is sent as 32-byte r then 32-byte s.

`record-v1-vector.json` is a complete simulated example signed with a published test key. Firmware must reproduce its signature exactly, and the server must refuse to register that key.

## Unit key

- The unit makes its own key on first start and keeps it in flash. The private key never leaves the board.
- Updating the firmware keeps the key. Erasing the whole flash creates a new one, which must be registered again.
- A lost, sold or returned unit is revoked on the server. It holds no Wi-Fi password and no server credential.
- Someone who opens the case could copy the key from flash. Locking it down is permanent on this chip, so it is left out of the prototype.

A signature proves the numbers came from this unit, for this session, unchanged. It does not prove who blew, or that it was human breath.

## Setup over USB

Typed into a serial monitor, with the lid open and the battery unplugged. The pressure sensor works from USB power alone. None of this is possible over Bluetooth, so a nearby phone cannot change it.

| Command | Does |
|---|---|
| `info` | Prints `KBUNIT <unit ID> <public key hex>`, the firmware version and the saved settings. That line is safe to share, and it is what gets registered on the server |
| `name <unit ID>` | Saves the ID it advertises. It must match the server and the sticker, and fit in 29 characters |
| `zero` | Saves the still-air pressure |
| `threshold` | Saves the pressure right now, above `zero`, as the blow threshold |

Until a name and a threshold are saved, the unit stays in FAULT.

## Firmware plan

A new build, `xiao_unit`, beside the old ones. The Wi-Fi and bearer-credential code is not used.

| Piece | Job | Tested on the PC |
|---|---|---|
| `record_v1` | Pack the 88 bytes | Against the example file |
| `blow_gate` | Pressure samples in, accepted blow or error out | Normal, short, broken, too hard, drifting zero |
| `unit_state` | States, timers, heater decisions | Every timeout. Heater off on USB, low battery and reset |
| `unit_key` | Make, store and sign | Signature against the example file |
| `ble_link` | The service above | Real phone needed |
| `sensors` | Pins, ADC and pressure reads | Real board needed |

Save the counter to flash before using it, so a reset can skip a number but never repeat one. Hold the pressure module's clock low whenever its power is off.

Updates go in over the XIAO's own USB port. Version 1 has no wireless update.

Library: `h2zero/NimBLE-Arduino@2.5.1`. The feasibility build used 531 KB of flash and 30 KB of RAM.
