# Bill of materials

**To buy: $1,306.84**, 48 lines. Already owned: 26 lines, $0.

Prices are US dollars, read on December 27, 2026, before shipping and tax. Order quantities are rounded up where a spare is cheap. Owned parts come from the hardware inventory. Same data as a spreadsheet: [bom.csv](bom.csv).

## To buy

| Group | Subtotal |
|---|---|
| Pressure hull | $346.00 |
| Penetrators | $96.00 |
| Tether and backup link | $115.98 |
| Propulsion | $304.00 |
| Power | $106.69 |
| Electronics | $93.22 |
| Leak detection | $38.00 |
| Wet fasteners (A2 stainless) | $12.39 |
| Ballast and buoyancy | $56.61 |
| Wire and consumables | $73.96 |
| Assembly and test tools | $63.99 |
| **Total** | **$1,306.84** |

### Pressure hull

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [3 in cast acrylic locking tube, 240 mm](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-locking-tube-r1-vp/) | BR-102649-240 | 1 | 1 | $200.00 | $200.00 | Pressure hull, rated 150 m |
| [3 in locking flange, with cord and O-rings](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-flange-vp/) | BR-100647 | 2 | 2 | $44.00 | $88.00 | Both tube ends, double radial O-ring |
| [3 in aluminum end cap, 7 x M10](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-end-cap-vp/) | BR-100949-007 | 1 | 1 | $20.00 | $20.00 | Aft bulkhead |
| [3 in polycarbonate dome](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-end-cap-vp/) | BR-101059 | 1 | 1 | $38.00 | $38.00 | Camera window |

### Penetrators

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [WetLink penetrator M10-7.5mm-HC](https://bluerobotics.com/store/cables-connectors/penetrators/wlp-vp/) | BR-100870-175 | 5 | 5 | $15.00 | $75.00 | 4 thruster cables and the tether |
| [WetLink blank M10](https://bluerobotics.com/store/cables-connectors/wlp-blank/) | BR-100434-010 | 1 | 1 | $7.00 | $7.00 | Spare port |
| [M10 enclosure vent and plug](https://bluerobotics.com/store/watertight-enclosures/enclosure-tools-supplies/vent-asm-r1/) | BR-100783 | 1 | 1 | $14.00 | $14.00 | Vent and vacuum port |

### Tether and backup link

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [Fathom ROV tether, 4 pair 26 AWG, 7.6 mm, per metre](https://bluerobotics.com/store/cables-connectors/cables/fathom-rov-tether-by-the-meter/) | BR-100987 | 10 m | 10 | $9.00 | $90.00 | Ethernet on pairs 1 and 2, backup serial on pairs 3 and 4 |
| [CP2102 USB to serial adapter, 3.3 V](https://www.amazon.com/dp/B0GRGLQXC6) | CP2102 | 1 | 1 | $5.99 | $5.99 | Surface end of the backup serial link |
| [RJ45 plugs and crimp tool kit](https://www.walmart.com/ip/21211051016) | - | 2 plugs | 1 | $19.99 | $19.99 | Tether ends |

### Propulsion

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [APISQUEEN U2 mini thruster](https://www.underwaterthruster.com/products/apisqueen-u2-mini-underwater-thruster-2-1kg-thrust-16v-130w) | U2 mini | 4 | 4 | $32.00 | $128.00 | 2 horizontal, 2 vertical |
| [Basic ESC 30 A](https://bluerobotics.com/store/thrusters/speed-controllers/besc30-r3/) | BESC30-R3 | 4 | 4 | $44.00 | $176.00 | One per thruster |

### Power

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [Samsung 30Q 18650 cell](https://www.18650batterystore.com/products/samsung-30q) | INR18650-30Q | 6 | 6 | $4.99 | $29.94 | 3S2P pack |
| [3S 20 A battery protection board, 4 pack](https://www.amazon.com/dp/B0BC75H2F7) | generic | 1 | 1 | $5.99 | $5.99 | Pack protection and balance |
| [Pure nickel strip and insulating tape](https://www.amazon.com/dp/B0B23T3LP4) | generic | 1 | 1 | $7.49 | $7.49 | Cell links |
| [Handheld 18650 spot welder](https://www.amazon.com/dp/B0F5MD48YF) | generic | 1 | 1 | $31.99 | $31.99 | Cell links; do not solder on cells |
| [12.6 V 3 A lithium charger](https://www.amazon.com/dp/B096ZJ28MZ) | generic | 1 | 1 | $16.90 | $16.90 | Charging with the sled out of the hull |
| [Keystone 3568 mini blade fuse holder](https://www.digikey.com/en/products/detail/keystone-electronics/3568-20/9921801) | 3568-20 | 3 | 3 | $1.45 | $4.35 | F1 thrusters, F2 Pi rail, F3 ESP32 rail |
| [Mini blade fuse kit, 120 pieces](https://www.amazon.com/dp/B0DHCCWKCC) | generic | 15 A x1, 3 A x2 | 1 | $8.09 | $8.09 | F1 15 A, F2 and F3 3 A; the rest are spares |
| [SB560 Schottky diode, 60 V 5 A](https://www.digikey.com/en/products/detail/diodes-incorporated/SB560-T/1934262) | SB560-T | 2 | 2 | $0.97 | $1.94 | D1 and D2, keep each logic rail up in a sag |

### Electronics

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [Raspberry Pi Zero 2 W](https://www.pishop.us/product/raspberry-pi-zero-2-w/) | SC1146 | 1 | 1 | $17.25 | $17.25 | Video and Ethernet link |
| [Raspberry Pi Camera Module 3 Wide](https://www.pishop.us/product/raspberry-pi-camera-module-3-wide/) | SC0873 | 1 | 1 | $38.50 | $38.50 | Forward camera |
| [Pi Zero camera cable, 22 to 15 pin, 300 mm](https://www.amazon.com/dp/B07H3L3LM2) | generic | 1 | 1 | $4.99 | $4.99 | The path in the CAD is about 215 mm |
| [W5500 SPI Ethernet module](https://www.amazon.com/dp/B0FZ8T1RBL) | W5500 | 1 | 1 | $9.49 | $9.49 | Pi to tether |
| [microSD card, 32 GB](https://www.amazon.com/dp/B0HKPVDF2T) | generic | 1 | 1 | $22.99 | $22.99 | Pi storage |

### Leak detection

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [SOS leak sensor with 4 probes](https://bluerobotics.com/store/sensors-cameras/leak-sensor/sos-leak-sensor/) | BR-101072 | 1 | 1 | $38.00 | $38.00 | Channel A, one probe at each end |

### Wet fasteners (A2 stainless)

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [M3x12 socket head screw](https://macdonaldindustrial.com/product/m3-0-5x12mm-metric-socket-head-cap-screw-a2-stainless-steel-din-912-full-thread/) | DIN 912 | 22 | 25 | $0.15 | $3.75 | Flanges, keel, sail, tether clamp |
| [M3x16 socket head screw](https://macdonaldindustrial.com/product/m3-0-5x16mm-metric-socket-head-cap-screw-a2-stainless-steel-din-912-full-thread/) | DIN 912 | 16 | 20 | $0.16 | $3.20 | Side plates and thrusters |
| [M3x20 socket head screw](https://macdonaldindustrial.com/product/m3-0-5x20mm-metric-socket-head-cap-screw-a2-stainless-steel-din-912-full-thread/) | DIN 912 | 3 | 5 | $0.15 | $0.75 | Tether saddle cap |
| [M4x14 socket head screw](https://macdonaldindustrial.com/product/m4-0-7x14mm-metric-socket-head-cap-screw-a2-stainless-steel-din-912-full-thread/) | DIN 912 | 8 | 10 | $0.26 | $2.60 | Clamp rings to side plates |
| [M4x18 socket head screw](https://macdonaldindustrial.com/product/m4-0-7x18mm-metric-socket-head-cap-screw-a2-stainless-steel-din-912-full-thread/) | DIN 912 | 4 | 5 | $0.21 | $1.05 | Upper to lower clamp rings |
| [M4x20 socket head screw](https://www.nutty.com/m4-x-0-7-x-20-socket-head-cap-screw-a2-stainless-steel-din-912/) | DIN 912 | 2 | 4 | $0.13 | $0.52 | Captive ballast |
| [M4 nylon insert lock nut](https://onesourcesupplyco.com/products/m4-x-0-7-coarse-din-985-18-8-a2-stainless-steel-nylon-insert-lock-nut) | DIN 985 | 2 | 4 | $0.13 | $0.52 | Captive ballast |

### Ballast and buoyancy

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [Stainless ballast weight, 200 g](https://bluerobotics.com/store/watertight-enclosures/ballast/ballast-200g-r2-rp/) | BALLAST-200G-R2 | 2 | 2 | $14.00 | $28.00 | Keel |
| [XPS foam panel, 1 in x 2 ft x 2 ft](https://partnersupplyusa.com/products/owens-corning-9we-owens-corning-foamular-ngx-project-panel-xps-rigid-foam-board-insulation-1-in-x-2-ft-x-2-ft) | Foamular NGX 9WE | 1 | 1 | $12.12 | $12.12 | Foam deck, saddle and keel block; the saddle is two glued layers. 15 psi foam: 4 m depth limit |
| [Silicone sheet, 1 mm, adhesive back, 3 pack](https://www.amazon.com/dp/B0FR8RZ64B) | generic | 1 | 1 | $16.49 | $16.49 | Clamp ring pads |

### Wire and consumables

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [Silicone wire 16 AWG, red and black](https://www.amazon.com/dp/B0746HRVZP) | generic | 0.2 m | 1 | $8.88 | $8.88 | Pack, F1 and buses |
| [Silicone wire 18 AWG, red and black](https://www.amazon.com/dp/B075L5WL4Y) | generic | 0.5 m | 1 | $7.99 | $7.99 | ESC feeds |
| [Silicone wire 20 AWG, colour kit](https://www.amazon.com/dp/B06Y5JBW8B) | generic | 1 m | 1 | $19.98 | $19.98 | Both logic feeds, also the 22 AWG runs |
| [Solder and flux](https://www.amazon.com/dp/B0BKZKX4GK) | generic | 1 | 1 | $8.59 | $8.59 | All joints |
| [Adhesive lined heat shrink kit](https://www.walmart.com/ip/18599268774) | generic | 1 | 1 | $12.74 | $12.74 | All joints, tether splice |
| [Molykote 111 silicone grease, 6 g](https://clivecoffee.com/products/dow-111-food-safe-lubricant) | Molykote 111 | 1 | 1 | $3.00 | $3.00 | O-rings |
| [Silica gel packs](https://www.amazon.com/dp/B00DNRI6HQ) | generic | 1 | 1 | $7.79 | $7.79 | Stops dome fog |
| [Zip ties](https://www.amazon.com/dp/B07P6JDW9L) | generic | 1 | 1 | $4.99 | $4.99 | Prop guards, cables, tether saddle, foam keel |

### Assembly and test tools

| Item | Part number | Need | Order | Unit | Subtotal | Use |
|---|---|---|---|---|---|---|
| [WetLink plug wrench, 14 mm](https://bluerobotics.com/store/cables-connectors/tools/wlp-plug-wrench-vp/) | BR-100369-014 | 1 | 1 | $18.00 | $18.00 | Penetrator plugs |
| [WetLink bulkhead wrench, M10](https://bluerobotics.com/store/cables-connectors/tools/wlp-bulkhead-wrench/) | BR-100977-010 | 1 | 1 | $18.00 | $18.00 | Penetrator bodies |
| [Vacuum plug](https://bluerobotics.com/store/watertight-enclosures/enclosure-tools-supplies/vacuum-plug/) | BR-101118 | 1 | 1 | $8.00 | $8.00 | Connects the pump to the vent port |
| [Hand vacuum pump with gauge](https://www.amazon.com/dp/B0H68TS4CN) | generic | 1 | 1 | $19.99 | $19.99 | Leak test before every dive |

## Already owned, $0

| Item | Need | Owned | Use |
|---|---|---|---|
| ESP32 DevKit V1 Type-C | 1 | 1 | Thruster control, second leak input, backup link |
| GY-521 MPU-6050 module | 1 | 1 | Attitude |
| LM2596 buck converter | 2 | 5 | Buck A for the Pi, buck B for the ESP32 |
| 1000 uF 25 V capacitor | 2 | 10 | C1 and C2 hold-up |
| 1:4 lever wire connector | 2 | 2 | Positive and negative buses, five ports each |
| Resistors (100k, 22k, 470 ohm) | 5 | 120 mixed | Battery divider, backup link; check the values are in the kit |
| Dupont wire | 29 | 1000 | All 26 AWG signal runs |
| DC barrel jack to wires | 1 | 1 | Charge lead on the pack |
| PLA filament | 618 g | on hand | 5 plates |
| Electrical tape | 1 | 1 | Insulation |
| M2x4 screw 12.9 | 2 | 20 | Dry side only |
| M2x6 screw 12.9 | 10 | 20 | Dry side only |
| M2x8 screw 12.9 | 2 | 20 | Dry side only |
| M3x4 screw 12.9 | 2 | 20 | Dry side only |
| M3x8 screw 12.9 | 16 | 20 | Dry side only |
| M2x4 heat-set insert | 14 | 30 | Sled |
| M3x4 heat-set insert | 14 | 30 | Sled and internals |
| M3x6 heat-set insert | 10 | 30 | Clamp rings and sail |
| M3x8 heat-set insert | 3 | 30 | Tether saddle |
| M4x6 heat-set insert | 12 | 22 | Clamp rings |
| Bambu Lab P2S | 1 | 1 | Printing |
| Soldering iron with insert tips | 1 | 1 | Wiring and inserts |
| Metric hex keys | 1 | 1 | Screws |
| Wire cutter and stripper | 1 | 1 | Wiring |
| Multimeter | 1 | 1 | Checks before power |
| Digital calipers | 1 | 1 | Fit checks |

## Optional, not in the total

| Item | Price | Why |
|---|---|---|
| [Third 200 g ballast weight](https://bluerobotics.com/store/watertight-enclosures/ballast/ballast-200g-r2-rp/) | $14.00 | Brings fresh water buoyancy close to neutral. It needs its own mount; the keel holds two. |
| [WetLink assembly block](https://bluerobotics.com/store/cables-connectors/tools/wlp-assembly-block-r1-rp/) | $22.00 | Holds the penetrator while tightening. |
| [Blue Robotics vacuum pump kit](https://bluerobotics.com/store/watertight-enclosures/enclosure-tools-supplies/vacuum-pump-kit-r2-rp/) | $98.00 | Replaces the $19.99 pump and the vacuum plug. |

## Notes

- **Wet screws must be stainless.** The screws in the inventory are 12.9 alloy steel and rust in water, so all 55 wet screws and 2 lock nuts are bought in A2.
- **Tether.** The design uses the 7.6 mm four pair Fathom ROV tether, because the backup serial link needs two spare pairs. The 4.0 mm Slim tether has only one pair and cannot do this. 10 m is an assumption; change the length to suit.
- **Fuses.** The blade fuses in the inventory are the larger ATO size and do not fit the Keystone 3568 holder, which takes mini blades.
- **Thruster direction.** Order two clockwise and two counter-clockwise thrusters if the seller offers the choice.
- **Camera cable.** The 38 mm Pi Zero cable is too short for this layout.
- **Small orders.** The screws are priced per piece. Shipping and minimum order charges were not checked.
