# Wiring and interference

The harness is a native CableCauldron design in [cad/harness.sc](../cad/harness.sc): **68 wires inside the hull** and 7 cable runs outside. The paths are in [cad/harness_paths.json](../cad/harness_paths.json). Pictures and connection diagrams are in the [assembly guide](ASSEMBLY_GUIDE.pdf).

![Harness](../renders/internal_harness_closeup.png)

## Power

- Pack (3S2P, 11.1 V nominal) to three Keystone 3568 fuse holders: **F1 15 A** for the thrusters, **F2 3 A** for the Pi, **F3 3 A** for the ESP32.
- F1 feeds the positive lever bus and the four ESCs.
- F2 goes through Schottky diode D1 to buck A, which powers only the Pi. F3 goes through D2 to buck B, which powers only the ESP32.
- C1 and C2, 1000 µF each, sit at the two buck inputs behind the diodes.
- Four thrusters at full power can draw more than 15 A, so the firmware must limit total throttle. [firmware/sub_limits.h](../firmware/sub_limits.h) does this with an estimate, not a current sensor.
- The battery protection board and the charge lead are not in the CAD. There is about 5 mm at the front end of the pack for the board; check it before welding.

## Pin map for the firmware

| Signal | ESP32 | Other end |
|---|---|---|
| Thrusters PH, PV, SH, SV | D25, D26, D27, D14 | ESC signal |
| Commands to and from the Pi | D34 in, D32 out | Pi pins 8 and 10 |
| Backup link | D17 out, D16 in, GND | tether pairs 3 and 4, 470 Ω in each signal line |
| Motion sensor | D13 SCL, D33 SDA | GY-521 |
| Leak channel A | D35, and Pi GPIO17 | SOS board |
| Leak channel B | VN sense, D4 drive | two bare tips at the low point |
| Battery voltage | VP | 100k / 22k divider |

W5500 on the Pi: MOSI 19, MISO 21, SCLK 23, CS 24, INT 22, RST 18.

## Wires inside the hull

| # | Wire | From | To | AWG | Colour | Length (mm) | Tightest bend (mm) |
|---|---|---|---|---|---|---|---|
| 1 | BAT+ | Battery + | Fuse in | 16 | red | 21 | 6.5 |
| 2 | BAT- | Battery - | NEG bus 1 | 16 | black | 64 | 7.3 |
| 3 | FUSED+ | Fuse out | POS bus 5 | 16 | red | 21 | 3.8 |
| 4 | PH V+ | ESC PH | POS bus 1 | 18 | red | 28 | 6.6 |
| 5 | PV V+ | ESC PV | POS bus 2 | 18 | red | 34 | 6.3 |
| 6 | SH V+ | ESC SH | POS bus 3 | 18 | red | 27 | 21.1 |
| 7 | SV V+ | ESC SV | POS bus 4 | 18 | red | 31 | 8.0 |
| 8 | PH V- | ESC PH | NEG bus 4 | 18 | black | 28 | 9.2 |
| 9 | PV V- | ESC PV | NEG bus 5 | 18 | black | 33 | 6.9 |
| 10 | SH V- | ESC SH | NEG bus 2 | 18 | black | 32 | 7.2 |
| 11 | SV V- | ESC SV | NEG bus 3 | 18 | black | 38 | 5.9 |
| 12 | FEED F2 | Battery + | Fuse F2 in | 20 | red | 20 | 5.1 |
| 13 | FEED F3 | Battery + | Fuse F3 in | 20 | red | 21 | 5.3 |
| 14 | BUCK A IN+ | Fuse F2 out | Buck A IN+ | 20 | red | 61 | 5.0 |
| 15 | BUCK A IN- | Battery - | Buck A IN- | 20 | black | 48 | 5.1 |
| 16 | BUCK B IN+ | Fuse F3 out | Buck B IN+ | 20 | red | 57 | 5.0 |
| 17 | BUCK B IN- | Battery - | Buck B IN- | 20 | black | 72 | 5.1 |
| 18 | C1+ | C1 + | Buck A IN+ | 22 | red | 47 | 6.3 |
| 19 | C1- | C1 - | Buck A IN- | 22 | black | 58 | 3.8 |
| 20 | C2+ | C2 + | Buck B IN+ | 22 | red | 10 | 1.8 |
| 21 | C2- | C2 - | Buck B IN- | 22 | black | 20 | 2.0 |
| 22 | 5V PI | Buck A OUT+ | Pi pin 2 (5V) | 20 | red | 82 | 4.9 |
| 23 | GND PI | Buck A OUT- | Pi pin 6 (GND) | 20 | black | 86 | 6.2 |
| 24 | 5V ESP | Buck B OUT+ | ESP32 VIN | 22 | red | 20 | 4.2 |
| 25 | GND ESP | Buck B OUT- | ESP32 GND | 22 | black | 12 | 1.6 |
| 26 | VBAT SENSE | Buck A IN+ | ESP32 VP (ADC1) | 26 | orange | 94 | 3.8 |
| 27 | PH SIG | ESC PH | ESP32 D25 | 26 | white | 68 | 3.4 |
| 28 | PV SIG | ESC PV | ESP32 D26 | 26 | yellow | 88 | 4.3 |
| 29 | SH SIG | ESC SH | ESP32 D27 | 26 | blue | 73 | 3.8 |
| 30 | SV SIG | ESC SV | ESP32 D14 | 26 | green | 81 | 4.0 |
| 31 | UART TX | Pi pin 8 (TXD) | ESP32 D34 (RX) | 26 | yellow | 98 | 4.7 |
| 32 | UART RX | Pi pin 10 (RXD) | ESP32 D32 (TX) | 26 | green | 100 | 3.6 |
| 33 | IMU SCL | GY-521 SCL | ESP32 D13 | 26 | yellow | 81 | 4.3 |
| 34 | IMU SDA | GY-521 SDA | ESP32 D33 | 26 | blue | 59 | 4.2 |
| 35 | IMU VCC | GY-521 VCC | ESP32 3V3 | 26 | red | 99 | 8.8 |
| 36 | IMU GND | GY-521 GND | ESP32 GND 2 | 26 | black | 86 | 2.9 |
| 37 | LEAK B SENSE | Tube low point, middle | ESP32 VN (ADC1) | 26 | white | 87 | 3.8 |
| 38 | LEAK B DRIVE | Tube low point, middle | ESP32 D4 | 26 | gray | 116 | 5.0 |
| 39 | SOS VCC | Pi pin 1 (3V3) | SOS VCC | 26 | red | 94 | 2.6 |
| 40 | SOS GND | Pi pin 9 (GND) | SOS GND | 26 | black | 91 | 3.4 |
| 41 | SOS SIG PI | SOS LEAK | Pi pin 11 (GPIO17) | 26 | white | 81 | 2.6 |
| 42 | SOS SIG ESP | SOS LEAK | ESP32 D35 | 26 | orange | 68 | 2.8 |
| 43 | PROBE A FWD | SOS probe 1 | Low point, forward | 22 | blue | 166 | 4.0 |
| 44 | PROBE A AFT | SOS probe 2 | Low point, aft | 22 | blue | 139 | 4.6 |
| 45 | ETH GND | Pi pin 20 | W5500 GND | 26 | black | 161 | 5.9 |
| 46 | ETH RST | Pi pin 18 | W5500 RST | 26 | gray | 164 | 6.2 |
| 47 | ETH INT | Pi pin 22 | W5500 INT | 26 | purple | 161 | 5.7 |
| 48 | ETH CS | Pi pin 24 | W5500 CS | 26 | white | 155 | 5.2 |
| 49 | ETH 3V3 | Pi pin 17 | W5500 3V3 | 26 | red | 160 | 2.6 |
| 50 | ETH MOSI | Pi pin 19 | W5500 MOSI | 26 | blue | 166 | 3.7 |
| 51 | ETH MISO | Pi pin 21 | W5500 MISO | 26 | green | 163 | 4.4 |
| 52 | ETH SCLK | Pi pin 23 | W5500 SCLK | 26 | yellow | 158 | 4.7 |
| 53 | BK TX | Tether pair 3 | ESP32 TX2 (D17) | 26 | green | 90 | 8.4 |
| 54 | BK RX | Tether pair 4 | ESP32 RX2 (D16) | 26 | yellow | 88 | 7.0 |
| 55 | BK GND | Tether pair 3 | ESP32 GND 2 | 26 | black | 76 | 4.8 |
| 56 | PH PHASE A | ESC PH | Thruster PH | 18 | yellow | 59 | 8.0 |
| 57 | PH PHASE B | ESC PH | Thruster PH | 18 | green | 58 | 7.3 |
| 58 | PH PHASE C | ESC PH | Thruster PH | 18 | blue | 61 | 7.8 |
| 59 | PV PHASE A | ESC PV | Thruster PV | 18 | yellow | 52 | 22.9 |
| 60 | PV PHASE B | ESC PV | Thruster PV | 18 | green | 53 | 15.3 |
| 61 | PV PHASE C | ESC PV | Thruster PV | 18 | blue | 55 | 11.6 |
| 62 | SH PHASE A | ESC SH | Thruster SH | 18 | yellow | 61 | 7.8 |
| 63 | SH PHASE B | ESC SH | Thruster SH | 18 | green | 58 | 7.3 |
| 64 | SH PHASE C | ESC SH | Thruster SH | 18 | blue | 59 | 8.0 |
| 65 | SV PHASE A | ESC SV | Thruster SV | 18 | yellow | 55 | 11.6 |
| 66 | SV PHASE B | ESC SV | Thruster SV | 18 | green | 53 | 15.4 |
| 67 | SV PHASE C | ESC SV | Thruster SV | 18 | blue | 52 | 22.7 |
| 68 | TETHER ETH | Penetrator (pairs 1 and 2) | RJ45 plug | 26 | blue | 138 | 21.8 |

## Cables outside

| Cable | From | To | Diameter (mm) | Length (mm) | Tightest bend (mm) |
|---|---|---|---|---|---|
| PH CABLE | Thruster PH | Penetrator PH | 7.0 | 141 | 11.3 |
| PV CABLE | Thruster PV | Penetrator PV | 7.0 | 277 | 14.2 |
| SH CABLE | Thruster SH | Penetrator SH | 7.0 | 141 | 9.9 |
| SV CABLE | Thruster SV | Penetrator SV | 7.0 | 277 | 14.2 |
| TETHER | Penetrator | Saddle leg 1 | 7.6 | 245 | 37.8 |
| TETHER LOOP | Saddle leg 1 | Saddle leg 2 | 7.6 | 118 | 37.2 |
| TETHER OUT | Saddle leg 2 | Surface laptop | 7.6 | 161 | 134.9 |

The two vertical thruster cables run along the lower edge of the side plates and stay above the keel (lowest point Z = -46 mm, keel bottom Z = -71 mm). In the last revision they hung in loops 36 mm below it.

The horizontal thruster cables have the tightest outside bend. Form them by hand and do not pull them tight.

## Interference

Checked on the tessellated bodies of the final STEP file with [analysis/mesh_interference.py](../analysis/mesh_interference.py): 551 bodies, 6343 pairs with touching boxes. 5961 pairs got an exact mesh boolean. In the other 382, one bought part has a small gap in its mesh, so points on it were tested against the other body, with a 0.15 mm limit.

**Unintended overlaps: 0. Undecided pairs: 0.** Full list: [analysis/mesh_interference_report.txt](../analysis/mesh_interference_report.txt).

Intended overlaps are O-rings and glands drawn unsqueezed, screws in tapped metal or self-formed holes, nuts on threads, wire ends in their terminals, and the tether in its groove.

This check found and removed three real overlaps, all under 1 mm: the buck B bracket against the Pi's card slot and header, the same bracket against the LM2596, and the camera mast against the camera board.

SolidCraft's own interference command was not finished on this version. On the last one it ran out of time before a result. The router reports 0 wire-to-wire clashes.
