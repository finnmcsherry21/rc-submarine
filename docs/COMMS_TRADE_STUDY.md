# Communications trade study

**Choice: one 7.6 mm Fathom ROV tether with four 26 AWG pairs (BR-100987), used as two separate links.** Pairs 1 and 2 carry 100 Mbit Ethernet from a W5500 on the Raspberry Pi. Pairs 3 and 4 carry a slow serial link straight to the ESP32. One M10 port on the end cap stays free.

An earlier version of this document mixed up two Blue Robotics cables. BR-100987 is the 7.6 mm four pair tether. The 4.0 mm Slim tether is BR-100638 and has only **one** pair.

## The two tethers

| | Fathom ROV tether (chosen) | Fathom Slim |
|---|---|---|
| Part number | BR-100987 | BR-100638 |
| Diameter | 7.6 mm | 4.0 mm |
| Pairs | 4, 26 AWG | 1 |
| Ethernet | direct, two pairs | needs an extra modem board at each end |
| Spare pairs for a backup link | 2 | 0 |
| Weight in air | 0.043 kg/m | lighter |
| In fresh water | neutral | neutral |
| Working strength | 35 kgf | see supplier page |
| Smallest bend diameter | 75 mm | smaller |
| Penetrator | M10-7.5mm-HC | M10-4.5mm-HC |
| Price per metre | $9 | $6 |

Source: [Fathom ROV tether by the metre](https://bluerobotics.com/store/cables-connectors/cables/fathom-rov-tether-by-the-meter/), read December 27, 2026.

The thicker tether has more drag and needs a wider bend. It is worth it because a second, independent link removes the most likely way to lose the sub.

## Options

| | Four pair tether | One pair slim tether | Acoustic modem | Optical link | Radio on a buoy |
|---|---|---|---|---|---|
| Live video | yes | yes, with modems | no | short range, clear water | through the buoy |
| Delay | low | low | high | low | medium |
| Backup link in the same cable | yes | no | - | - | no |
| Works without a cable to the sub | no | no | yes | yes | no |
| Cost | low | medium | high | high | medium |

Radio does not pass through water at useful range, so it needs a cable to a floating antenna anyway.

## How the two links work

| | Main link | Backup link |
|---|---|---|
| Path | laptop, pairs 1 and 2, W5500, Pi | laptop USB, CP2102 adapter, pairs 3 and 4, ESP32 |
| Carries | video, control, data | control, battery voltage, leak alarm |
| Speed | 100 Mbit/s on the wire; the W5500 and SPI give less | start at 57600 baud |
| Works if the Pi or video dies | no | yes |
| Works if the ESP32 dies | video only | no |

- The serial line is 3.3 V logic with 470 Ω in series at the sub end. It is not a true long-distance standard. At 10 m and 57600 baud it should be fine, but test it with the full cable. For a longer tether, use RS-485 converters on the same pairs.
- Firmware must hold the thrusters at neutral if neither link is heard for 2 seconds. The sub then floats up.
- Both links share one cable. If the whole tether is cut, both are gone, and the lift brings the sub up.

The tether carries data only. The sub runs from its own battery.
