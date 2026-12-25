# Breath path and case

**Proposed.** Sizes are starting points. Measure the real parts before drawing the case.

![Side view](case.svg)

The shape follows the FigJam board's concept: a rectangular body with the mouthpiece at one end.

## Air path

1. The player blows through their own straw.
2. Air reaches a small hole. The hole makes a little back pressure, and a side tube carries that pressure to the pressure sensor.
3. Air passes the MQ-3 in a small chamber and leaves through vents.
4. A sealed wall keeps breath out of the electronics.

| Part | Start with | Why |
|---|---|---|
| Mouthpiece | 10 mm jumbo straw cut to 60 mm, one per person | Cheap, thrown away after use |
| Hole | 3.2 mm, 2 mm thick wall | 231 Pa at 0.1 L/s and 925 Pa at 0.2 L/s: easy to blow, easy to detect |
| Pressure tap | 2.5 mm PVC tube, before the hole, rising to the sensor | Dead end, so little moisture gets in |
| Chamber | About 24 mm wide and 14 mm deep, around the MQ-3 | Refills many times in one blow |
| Vents | Four 5 mm holes facing down | Ten times the area of the hole, so they add almost no pressure |
| Seal | Viton (FKM) or nitrile O-ring around the MQ-3 can | Takes heat, blocks breath |
| Shell | PETG or ABS, not PLA | PLA softens near a hot sensor |

**No silicone anywhere near the MQ-3:** no sealant, rings, tubing, putty or spray. Its maker warns that silicone vapor makes the sensor lose sensitivity for good ([Winsen manual, section 1.1](https://download.mikroe.com/documents/datasheets/MQ-3_datasheet.pdf)).

Breathalyzer standards were used only to pick sensible targets: at least 0.1 L/s, and no more than 2,500 Pa at 0.2 L/s ([OIML R 126](https://www.oiml.org/en/files/pdf_r/r126-1-e21.pdf/@@download/file/R126-1-e21.pdf)). This unit is not tested against any standard.

## Where things go

- MQ-3 at the mouth end, battery at the other end, with an air gap around the battery.
- Pressure sensor at the highest point, so moisture drains away from it.
- NFC sticker flat inside the lid, at least 15 mm from the battery and with no board directly behind it. Metal behind a tag stops it reading.
- The XIAO's antenna on a side wall, away from the battery and the sticker.
- The 6106's USB-C port through the end wall. The XIAO's own port stays inside, for programming only.
- Two small holes: one over the XIAO's yellow light, one over the charger board's CHG light.
- The printed unit ID and a QR code on the outside, for phones that cannot read the sticker.

## Hygiene

- A new straw for every person. Never share one.
- Tell players to blow, not suck. The straw leads to a hot sensor.
- Wipe the socket between people with an alcohol-free wipe. Alcohol wipes and hand sanitizer set the sensor off.
- Wait 15 minutes after a drink, food or a cigarette. Alcohol left in the mouth makes any breath tester [read too high](https://www.ecfr.gov/current/title-49/section-40.251).
- Leave the heater on for a while after the last blow, so the chamber dries. Lasting condensation weakens the sensor.
- Do not test with lighter gas, sprayed alcohol or by drinking.

## Set the blow threshold

This gives the firmware one exact pressure without a pressure meter.

1. Seal the sensor's tube into the top of a jumbo straw with tape.
2. With the straw out of the water, type `zero` over USB.
3. Lower the straw's open end 25 mm below the surface of a glass of water. The trapped air is now at 245 Pa.
4. Type `threshold`. The unit saves it.

Through a 3.2 mm hole, 245 Pa is a flow of about 0.1 L/s.

## Tests before anyone relies on it

| Test | Pass |
|---|---|
| Ten normal blows by three people | All accepted, none described as hard to blow |
| Short puffs, or shaking the unit | No result |
| Blowing with every vent covered | Refused as blocked, no result |
| Lid closed, heater on for an hour, 20 to 25 degrees C room | Battery surface under 45 degrees C, outside under 43 |
| Twenty blows in a row | No moisture past the seal or in the pressure tube |
| Tap with three different iPhones, final case closed | The sticker reads every time |
| Bluetooth from 5 m, held normally in the hand | Stays connected |
