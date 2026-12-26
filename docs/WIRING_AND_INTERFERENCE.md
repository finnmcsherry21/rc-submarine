# Wiring and interference

![Electronics sled and harness](../renders/internal_harness_closeup.png)

## Harness

57 cables are routed: 50 inside the hull and 7 outside (four thruster cables and three tether segments). The router relaxed each path against the parts and the other wires. Result: **0 wire-to-wire clashes**. Total routed length is about 5.29 m, of which about 4.71 m is not tether.

The smallest bend radii, as a multiple of cable diameter: FUSED+ 1.5, port horizontal thruster cable 1.5, starboard horizontal thruster cable 1.7, ETH 3V3 2.1, BAT+ 2.2, BUCK IN+ 2.2. These are tight bends at terminals and cable exits; check them by hand when wiring.

Some cables come close to or touch parts near their ends (the router reports small negative gaps at terminals, pads and glands). Those are end contacts, not mid-span clashes.

| Cable | From | To | AWG | Colour | Length (mm) |
|---|---|---|---|---|---|
| BAT+ | Battery + | Fuse in | 16 | red | 21.0 |
| BAT- | Battery - | NEG bus 1 | 16 | black | 65.3 |
| FUSED+ | Fuse out | POS bus 5 | 16 | red | 20.6 |
| PH V+ | ESC PH | POS bus 1 | 18 | red | 28.4 |
| PV V+ | ESC PV | POS bus 2 | 18 | red | 33.8 |
| SH V+ | ESC SH | POS bus 3 | 18 | red | 26.8 |
| SV V+ | ESC SV | POS bus 4 | 18 | red | 30.6 |
| PH V- | ESC PH | NEG bus 4 | 18 | black | 27.8 |
| PV V- | ESC PV | NEG bus 5 | 18 | black | 32.9 |
| SH V- | ESC SH | NEG bus 2 | 18 | black | 31.8 |
| SV V- | ESC SV | NEG bus 3 | 18 | black | 38.4 |
| BUCK IN+ | Fuse out | LM2596 IN+ | 20 | red | 51.0 |
| BUCK IN- | NEG bus 1 | LM2596 IN- | 20 | black | 82.9 |
| 5V PI | LM2596 OUT+ | Pi pin 2 (5V) | 20 | red | 89.7 |
| 5V ESP | LM2596 OUT+ | ESP32 VIN | 22 | red | 83.5 |
| GND PI | LM2596 OUT- | Pi pin 6 (GND) | 20 | black | 89.4 |
| GND ESP | LM2596 OUT- | ESP32 GND | 22 | black | 90.4 |
| VBAT SENSE | LM2596 IN+ | ESP32 VP (ADC1) | 26 | orange | 91.7 |
| PH SIG | ESC PH | ESP32 D25 | 26 | white | 81.8 |
| PV SIG | ESC PV | ESP32 D26 | 26 | yellow | 98.2 |
| SH SIG | ESC SH | ESP32 D27 | 26 | blue | 87.2 |
| SV SIG | ESC SV | ESP32 D14 | 26 | green | 91.3 |
| UART TX | Pi pin 8 (TXD) | ESP32 D34 (RX) | 26 | yellow | 69.0 |
| UART RX | Pi pin 10 (RXD) | ESP32 D32 (TX) | 26 | green | 65.8 |
| IMU SCL | GY-521 SCL | ESP32 D13 | 26 | yellow | 84.0 |
| IMU SDA | GY-521 SDA | ESP32 D33 | 26 | blue | 64.0 |
| IMU VCC | GY-521 VCC | LM2596 OUT+ | 26 | red | 59.7 |
| IMU GND | GY-521 GND | LM2596 OUT- | 26 | black | 75.4 |
| LEAK PROBE | Tube low point | ESP32 D35 | 26 | white | 105.5 |
| ETH GND | Pi pin 20 | W5500 GND | 26 | black | 160.3 |
| ETH RST | Pi pin 18 | W5500 RST | 26 | gray | 163.8 |
| ETH INT | Pi pin 22 | W5500 INT | 26 | purple | 158.7 |
| ETH CS | Pi pin 24 | W5500 CS | 26 | white | 154.3 |
| ETH 3V3 | Pi pin 17 | W5500 3V3 | 26 | red | 160.0 |
| ETH MOSI | Pi pin 19 | W5500 MOSI | 26 | blue | 165.3 |
| ETH MISO | Pi pin 21 | W5500 MISO | 26 | green | 161.7 |
| ETH SCLK | Pi pin 23 | W5500 SCLK | 26 | yellow | 156.1 |
| PH PHASE A | ESC PH | Thruster PH | 18 | yellow | 58.6 |
| PH PHASE B | ESC PH | Thruster PH | 18 | green | 57.8 |
| PH PHASE C | ESC PH | Thruster PH | 18 | blue | 61.0 |
| PV PHASE A | ESC PV | Thruster PV | 18 | yellow | 52.1 |
| PV PHASE B | ESC PV | Thruster PV | 18 | green | 52.9 |
| PV PHASE C | ESC PV | Thruster PV | 18 | blue | 55.0 |
| SH PHASE A | ESC SH | Thruster SH | 18 | yellow | 61.0 |
| SH PHASE B | ESC SH | Thruster SH | 18 | green | 57.8 |
| SH PHASE C | ESC SH | Thruster SH | 18 | blue | 58.6 |
| SV PHASE A | ESC SV | Thruster SV | 18 | yellow | 55.1 |
| SV PHASE B | ESC SV | Thruster SV | 18 | green | 52.9 |
| SV PHASE C | ESC SV | Thruster SV | 18 | blue | 52.1 |
| PH CABLE | Thruster PH | Penetrator PH | 18 | black | 138.9 |
| PV CABLE | Thruster PV | Penetrator PV | 18 | black | 327.7 |
| SH CABLE | Thruster SH | Penetrator SH | 18 | black | 140.4 |
| SV CABLE | Thruster SV | Penetrator SV | 18 | black | 332.2 |
| TETHER | Penetrator | Clamp pass 1 | 26 | blue | 196.4 |
| TETHER LOOP | Clamp pass 1 | Clamp pass 2 | 26 | blue | 53.1 |
| TETHER OUT | Clamp pass 2 | Surface laptop | 26 | blue | 192.7 |
| TETHER INNER | Penetrator | RJ45 plug | 26 | blue | 136.3 |

The camera flat cable and the RJ45 plug are modelled in the harness file as well.

## Power path

6 x 18650 cells in the battery cradle, through the fuse holder, to the positive WAGO bus. The four ESCs and the LM2596 buck take power from the buses. The buck feeds 5 V to the Pi Zero 2 W and the ESP32. The ESP32 drives the four ESC signals, reads the IMU over I2C, senses battery voltage and reads the leak probe. The Pi talks to the W5500 over SPI and to the camera over the flat cable. The Pi and ESP32 are linked by UART.

![Rear bulkhead and tether](../renders/rear_bulkhead_tether.png)

## Interference

Full report: [analysis/interference_report.txt](../analysis/interference_report.txt).

**The full SolidCraft check of the final assembly, including the harness, is not conclusive.** It ran out of its 2400 s time budget (finished 01:42). Of 4686 candidate pairs, 3138 were cleared, 1196 were intersected and 1546 were not checked because time ran out. SolidCraft listed no overlaps, but that cannot be read as "no interference".

`analysis/interference.py` then tried a mesh check on the 1548 pairs SolidCraft did not decide:

| Mesh check result | Pairs |
|---|---|
| Not resolved (mesh lookup failed, mostly pairs with the harness) | 1370 |
| Touching, overlap about 0 | 95 |
| Overlap above 0.05 mm³ | 40 |
| Apart, no overlap | 31 |
| Bounding boxes do not touch, clear | 12 |

The 40 overlaps above 0.05 mm³ are the tube and flange seals, the dome and end cap face seals, the penetrator gland seals and nuts, the EPDM pads against the tube and clamp rings, and the two ballast weights in the keel tray. The ballast overlaps are about 1135 mm³ each, which is the weights sitting in their pockets. None of these 40 is a harness clash, but 1370 pairs, mostly harness pairs, were not resolved, so harness clearance against the parts rests on the router result above (0 wire-to-wire clashes), not on this check.

**Earlier check, before the harness was added** (`_work/intf.json`, 00:23): 1192 body pairs checked, 58 overlaps. The classifier matched 56 as intended: O-ring and locking-cord squeezes (rings drawn unsqueezed), gland nuts on gland threads, screw threads in the tapped flanges and thruster bosses, thread-forming screws in the Ethernet bridge, and face contacts.

It flagged **2 unintended overlaps**: each of the two M2x6 screws that hold the GY-521 IMU overlaps the sled deck by 1.39 mm³, at (-18, -31, -0.2) and (-34.4, -31, -0.2). This looks like the screw thread engaging the printed post, but no rule matched it, and the CAD was not changed.
