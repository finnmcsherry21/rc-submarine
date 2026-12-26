# Communications trade study

**Choice: a slim Ethernet tether, the Blue Robotics Fathom Slim, 4.0 mm, four 26 AWG pairs (BR-100987), with a W5500 Ethernet module on the Raspberry Pi Zero 2 W.** One spare M10 port on the aft end cap is left blank for a later acoustic or optical link.

The request mentioned a "slim 28 AWG Cat6" tether. The product that matches the design and the saved supplier data is the Fathom Slim, which uses 26 AWG pairs, so that is what is specified here.

## Options

| | Slim Ethernet tether | Standard Fathom tether | Acoustic modem | Optical (blue/green light) | Radio through a buoy |
|---|---|---|---|---|---|
| Link | 100 Mbit Ethernet over twisted pairs | 100 Mbit Ethernet, needs a Fathom-X pair | low-rate acoustic | light through water | RF to a floating buoy, then tether or radio |
| Bandwidth | high, live video | high, live video | very low | high at short range | depends on the buoy link |
| Latency | low | low | high | low | medium |
| Range | tether length | tether length | long | short, needs clear water and alignment | tether to buoy |
| Works without a cable | no | no | yes | yes | partly |
| Drag and snag risk | low, 4.0 mm | higher, 7.6 mm | none | none | buoy line |
| Cost | $9 per metre | $6 per metre | high | high | medium |

## Tether data (Blue Robotics)

| | Fathom Slim | Standard Fathom |
|---|---|---|
| Diameter | 4.0 mm | 7.6 mm |
| Weight in air | 0.012 kg/m | 0.043 kg/m |
| Conductors | 4 UTP, 26 AWG | UTP, 26 AWG |
| Working strength | 35 kgf | 35 kgf |
| Breaking strength | 155 kgf | 155 kgf |
| Minimum working bend diameter | 25 mm | 75 mm |
| Buoyancy | neutral in fresh water, slightly positive in salt water | same |
| Penetrator | M10-4.5mm-HC | M10-7.5mm-HC |
| Price per metre | $9 (BR-100987) | $6 (BR-100638) |

Source: [Fathom ROV Tether by the metre](https://bluerobotics.com/store/cables-connectors/cables/fathom-rov-tether-by-the-meter/), saved December 26, 2026 and checked again December 27, 2026.

## Why the slim tether

- Live video from the Pi Camera 3 Wide needs a high-bandwidth, low-latency link. Ethernet gives that directly, and the W5500 connects to the Pi over SPI.
- The slim tether is about half the diameter and about a quarter of the weight per metre of the standard tether, and its minimum bend diameter is 25 mm instead of 75 mm, which suits a small vehicle and the two-pass tether clamp.
- It is near neutral, so it adds little trim change.
- Acoustic and optical links let the vehicle run without a cable, but acoustic bandwidth is too low for video, and optical links need clear water and alignment. Both cost much more. The spare M10 payload blank keeps that option open.

The tether carries data only. The vehicle runs from its own battery.
