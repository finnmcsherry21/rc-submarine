# Bill of materials

**Parts to buy: $1,059.15**, plus a few small items that were not priced (listed below). Prices are in US dollars, checked on the linked pages on December 27, 2026, before shipping and tax. Owned parts come from the hardware inventory and cost $0.

The spreadsheet version is [bom.csv](bom.csv).

## Pressure hull

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [3 in cast acrylic locking tube 240 mm](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-locking-tube-r1-vp/) | BR-102649-240 | 1 | 0 | 1 | $200.00 | $200.00 | Pressure hull; rated 150 m |
| [3 in locking flange (includes locking cord and O-rings)](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-flange-vp/) | BR-100647 | 2 | 0 | 2 | $44.00 | $88.00 | Forward and aft tube ends |
| [3 in aluminum end cap 7 x M10 (includes screws)](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-end-cap-vp/) | BR-100949-007 | 1 | 0 | 1 | $20.00 | $20.00 | Aft bulkhead |
| [3 in polycarbonate dome (includes retaining ring and screws)](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-end-cap-vp/) | BR-101059 | 1 | 0 | 1 | $38.00 | $38.00 | Forward camera window; rated 750 m |

Subtotal to buy: $346.00

## Penetrators

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [WetLink penetrator M10-4.5mm-HC](https://bluerobotics.com/store/cables-connectors/penetrators/wlp-vp/) | BR-100870-145 | 1 | 0 | 1 | $15.00 | $15.00 | Slim tether |
| [WetLink penetrator M10-7.5mm-HC](https://bluerobotics.com/store/cables-connectors/penetrators/wlp-vp/) | BR-100870-175 | 4 | 0 | 4 | $15.00 | $60.00 | Four thruster cables |
| [WetLink penetrator blank M10](https://bluerobotics.com/store/cables-connectors/wlp-blank/) | BR-100434-010 | 1 | 0 | 1 | $7.00 | $7.00 | Spare payload port (CAD shows the older M10 blank) |
| [M10 enclosure vent and plug](https://bluerobotics.com/store/watertight-enclosures/enclosure-tools-supplies/vent-asm-r1/) | BR-100783 | 1 | 0 | 1 | $14.00 | $14.00 | Vent and vacuum test (CAD shows the older vent plug) |

Subtotal to buy: $96.00

## Tether

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [Fathom Slim tether 4 pair 26 AWG 4.0 mm per metre](https://bluerobotics.com/store/cables-connectors/cables/fathom-rov-tether-by-the-meter/) | BR-100987 | 10 | 0 | 10 | $9.00 | $90.00 | Ethernet link to the surface; 10 m assumed |

Subtotal to buy: $90.00

## Propulsion

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [APISQUEEN U2 mini thruster without ESC](https://www.underwaterthruster.com/products/apisqueen-u2-mini-underwater-thruster-2-1kg-thrust-16v-130w) | U2 mini CW/CCW | 4 | 0 | 4 | $32.00 | $128.00 | 2 horizontal and 2 vertical thrusters |
| [Basic ESC 30 A](https://bluerobotics.com/store/thrusters/speed-controllers/besc30-r3/) | BESC30-R3 | 4 | 0 | 4 | $44.00 | $176.00 | One per thruster |

Subtotal to buy: $304.00

## Power

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [Samsung 30Q 18650 cell](https://www.18650batterystore.com/products/samsung-30q) | INR18650-30Q | 6 | 0 | 6 | $4.99 | $29.94 | 3S2P pack |
| [3S 20 A BMS protection board (pack)](https://www.amazon.com/s?k=3s+18650+bms+20a) | generic | 1 | 0 | 1 | $5.99 | $5.99 | Pack protection; pack of 4 |
| [12.6 V 3S charger](https://www.amazon.com/s?k=12.6v+3a+lithium+charger+5.5x2.1) | generic | 1 | 0 | 1 | $11.99 | $11.99 | Charging the pack outside the hull |

Subtotal to buy: $47.92

## Electronics

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [Raspberry Pi Zero 2 W](https://www.pishop.us/product/raspberry-pi-zero-2-w/) | SC1146 | 1 | 0 | 1 | $17.25 | $17.25 | Video and tether link |
| [Raspberry Pi Camera Module 3 Wide](https://www.pishop.us/product/raspberry-pi-camera-module-3-wide/) | SC0873 | 1 | 0 | 1 | $38.50 | $38.50 | Forward camera |
| [Pi Zero mini camera cable](https://www.pishop.us/product/raspberry-pi-zero-mini-camera-cable-38mm/) | SC0004 | 1 | 0 | 1 | $2.45 | $2.45 | Camera to Pi |
| [W5500 Ethernet module](https://www.amazon.com/s?k=w5500+ethernet+module) | HiLetgo W5500 | 1 | 0 | 1 | $10.49 | $10.49 | SPI Ethernet for the Pi |
| [Blue Robotics SOS leak sensor](https://bluerobotics.com/store/sensors-cameras/leak-sensor/sos-leak-sensor/) | BR-101072 | 1 | 0 | 1 | $38.00 | $38.00 | Leak probe at the tube low point |
| ESP32 DevKit V1 Type-C |  | 1 | 1 | 0 | $0.00 | $0.00 | Thruster control and leak input |
| GY-521 MPU-6050 IMU |  | 1 | 1 | 0 | $0.00 | $0.00 | Attitude |
| LM2596 buck converter |  | 1 | 5 | 0 | $0.00 | $0.00 | 5 V for Pi and ESP32 |
| 1:4 lever wire connector (WAGO 221 style) |  | 2 | 2 | 0 | $0.00 | $0.00 | Positive and negative buses (CAD shows WAGO 221-415) |
| Mini blade fuse for the Keystone 3568 holder |  | 1 | 0 | 1 | not priced | not priced | Main fuse; the owned blade fuses are the larger ATO size |

Subtotal to buy: $106.69

## Fasteners wet

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| M4x14 A2 socket head screw |  | 8 | 0 | 8 | not priced | not priced | Clamp rings to side plates |
| M4x18 A2 socket head screw |  | 4 | 0 | 4 | not priced | not priced | Upper to lower clamp rings |
| M3x16 A2 socket head screw |  | 16 | 0 | 16 | not priced | not priced | Side plates and thrusters |
| M3x12 A2 socket head screw |  | 22 | 0 | 22 | not priced | not priced | Flange retaining rings; keel; sail; tether clamp |
| M3x20 A2 socket head screw |  | 2 | 0 | 2 | not priced | not priced | Tether clamp |

Subtotal to buy: $0.00

## Fasteners dry

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| M3x8 socket head screw 12.9 |  | 16 | 20 | 0 | $0.00 | $0.00 | Sled and internals |
| M3x4 socket head screw 12.9 |  | 2 | 20 | 0 | $0.00 | $0.00 | Ethernet bridge |
| M2x6 socket head screw 12.9 |  | 14 | 20 | 0 | $0.00 | $0.00 | Pi; ESP32; IMU; camera |

Subtotal to buy: $0.00

## Inserts

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| M4x6x6 heat-set insert |  | 12 | 22 | 0 | $0.00 | $0.00 | Clamp rings |
| M3x6x4.2 heat-set insert |  | 10 | 30 | 0 | $0.00 | $0.00 | Clamp rings and sail |
| M3x8x4.2 heat-set insert |  | 2 | 30 | 0 | $0.00 | $0.00 | Tether clamp base |
| M3x4x4.2 heat-set insert |  | 4 | 30 | 0 | $0.00 | $0.00 | Sled deck and camera mast |
| M2x4x3.2 heat-set insert |  | 10 | 30 | 0 | $0.00 | $0.00 | Sled deck boards |

Subtotal to buy: $0.00

## Ballast

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [Stainless ballast weight 200 g](https://bluerobotics.com/store/watertight-enclosures/ballast/ballast-200g-r2-rp/) | BALLAST-200G-R2 | 2 | 0 | 2 | $14.00 | $28.00 | Keel tray |

Subtotal to buy: $28.00

## Buoyancy

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [XPS foam sheet 1 in (pack)](https://www.amazon.com/s?k=xps+foam+board+1+inch) | LuckyFoam | 1 | 0 | 1 | $20.56 | $20.56 | Foam deck and saddle; cut and sanded |
| 1 mm EPDM sheet for clamp pads |  | 4 | 0 | 4 | not priced | not priced | Clamp ring pads |

Subtotal to buy: $20.56

## Wiring

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| [Silicone hookup wire 16-26 AWG](https://www.amazon.com/s?k=silicone+wire+16awg) |  | 1 | 0 | 1 | $19.98 | $19.98 | Internal harness; owned Dupont wire is too thin for power |

Subtotal to buy: $19.98

## Printed

| Item | Part number | Need | Owned | To buy | Unit | Line | Use |
|---|---|---|---|---|---|---|---|
| PLA filament (497 g including fit coupon) |  | 1 | 1 | 0 | $0.00 | $0.00 | Three plates |

Subtotal to buy: $0.00

## Notes

- **Wet screws.** Every screw outside the hull is modelled as A2 stainless. The screws in the inventory are 12.9 alloy steel, which rusts in water, so all 52 wet screws are on the to-buy list. The inventory has 20 M3x12, so even if steel were acceptable it would be 2 short.
- **Dry screws and inserts** are all covered by the inventory.
- **Buses.** The CAD shows two WAGO 221-415 five-way connectors. The inventory has two 1:4 lever connectors of the same style, which have five ports each, so they are listed as owned.
- **Fuse holder.** The model is a Keystone 3568 mini blade fuse holder. The owned inline holders take the larger ATO blade fuse and are not the same part.
- **Payload blank and vent.** The CAD uses the older Blue Robotics M10 blank and vent plug models. The blank page now sells only the M06 size, so the current WetLink M10 blank ($7) is listed. The old vent plug is only a spare for the previous vent, so the current M10 enclosure vent and plug ($14) is listed.
- **Tether length** is not fixed by the design. 10 m is assumed.
- **Not priced:** 52 A2 stainless screws, one mini blade fuse, and a small piece of 1 mm EPDM sheet. A stainless M3 assortment was seen at $9.49, but M4 lengths and the exact screw lengths were not checked one by one.
- **PLA.** The three plates use about 497 g of PLA, including the fit coupon.
