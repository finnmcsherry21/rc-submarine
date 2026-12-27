# Top 5 failure points

These are the five things most likely to lose or flood this sub, and what was changed so that one fault does not end the dive. The changes are in the CAD, the wiring and the BOM. **Items marked firmware are in [firmware/sub_limits.h](../firmware/sub_limits.h) as tested functions, but the control program that calls them still has to be written. Nothing has been tested in water.**

| # | Failure | Before | Now | What is left |
|---|---|---|---|---|
| 1 | Tether link or strain | one data link, tether bent tighter than its limit | two separate links; saddle takes the pull before the seal | the whole cable can still be cut |
| 2 | Water gets in unnoticed | one probe, one computer | two leak channels, two computers, vacuum test | a fast flood is still a flood |
| 3 | Voltage dip resets the computers | one 5 V supply for everything | two supplies, own fuse, diode and capacitor each | one battery pack |
| 4 | Prop catches weed, line or its own cable | open props, cables hanging below the keel | 8 guards, cables tied to the frame | fine line can still get through |
| 5 | Ballast shifts or a print cracks | loose weights, thin walls, tight screw clearance | bolted weights, thicker parts, checked clearances | PLA itself |

![Rear view](../renders/rear_bulkhead_tether.png)

## 1. Tether link and strain relief

**What goes wrong.** One bad pair, a crashed Pi or a broken plug stops all control. A pull on the cable goes into the penetrator seal and lets water in.

**Changed**
- Tether is now the 7.6 mm four pair Fathom (BR-100987). Pairs 1 and 2 carry Ethernet to the Pi. Pairs 3 and 4 carry a serial link straight to the ESP32 (D17, D16, GND), with 470 Ω in each signal line. It works with the Pi off.
- A printed saddle on the deck holds the tether through half a turn at 75 mm diameter, the supplier's minimum. It is held by 3 stainless M3x20 screws into 8 mm inserts, plus two zip ties.
- The part between saddle and end cap is a slack loop, so a pull does not reach the seal.
- Penetrator is the M10-7.5mm-HC, the size for this cable.

**Firmware.** No message on either link for 2 seconds: thrusters to neutral.

**What is left.** Both links are in one cable. If it is cut, the sub should float up: 278 g of lift in fresh water, but only 97 g if the outside prints fill with water. Confirm at least 50 g after a 30 minute soak, and add foam if it is less.

**Check.** Pull the tether with about 5 kg by hand: the loop must stay slack. Unplug the network cable: the ESP32 must still answer.

## 2. Water gets in unnoticed

**What goes wrong.** A hair on an O-ring lets in a few drops. The first sign is a dead battery or a short.

**Changed**
- Channel A: Blue Robotics SOS board with probes at the front and the rear low points. Its output goes to **both** the Pi (GPIO17) and the ESP32 (D35).
- Channel B: two bare tinned tips at the middle low point, read by the ESP32 alone (VN, D4). It needs no extra board. D4 is powered only while reading, so the tips do not corrode.
- Each flange has two radial O-rings, and each end plate one face O-ring. These are part of the bought hull.
- A vent port takes a vacuum plug, and the BOM includes the pump and gauge.

**Operation.** Vacuum test every time the hull was open: 10 inHg, 15 minutes, lose no more than 1 inHg.

**Firmware.** Either channel wet: warn the pilot, stop the horizontal thrusters, let it rise.

**What is left.** The spare lift is 278 g in fresh water, so about 278 ml of water inside is enough to sink it, or 97 ml if the prints are full of water. Surface at the first alarm.

## 3. Voltage dip resets the computers

**What goes wrong.** Four thrusters starting together pull the pack down. A single 5 V supply drops out, and both computers restart while the props are running.

**Changed**
- Two LM2596 supplies: buck A for the Pi, buck B for the ESP32. Each has its own 3 A fuse (F2, F3) and its own pair of wires straight from the pack. Neither shares the thruster bus.
- An SB560 Schottky diode (D1, D2) and a 1000 µF capacitor (C1, C2) at each input. In a dip the diode stops the capacitor from draining back into the thrusters. Calculated ride-through with no input at all is about 30 ms for the ESP32 at 1 W and 12 ms for the Pi at 2.5 W, from a pack at 11.1 V.
- The thrusters have their own 15 A fuse (F1). A jammed motor can blow it without turning off the computers.
- Buck B, both capacitors and the leak board sit on a new printed bracket.

**Firmware.** Ramp the throttle over 0.3 seconds or more, limit the total so F1 is not exceeded, and cut thrust below 9.6 V.

**What is left.** One pack and one 20 A protection board still feed everything. If that board trips, all goes dark and the sub floats up.

**Check.** Pull F2: the ESP32 stays on. Pull F3: the Pi stays on.

## 4. Props and cables

**What goes wrong.** Weed, fishing line or the sub's own cable goes into a prop. The motor stalls, or the cable is cut and water runs down it into the hull.

**Changed**
- 8 printed guards, one on each end of every duct, 9.7 g each. Each pair is joined by 3 zip ties through matching slots, so a guard cannot come off if a snap fails.
- The two vertical thruster cables used to hang in loops 36 mm below the keel. They now run along the lower edge of the side plates, with three ties per side. Lowest point Z = -46 mm, against -71 mm for the keel.
- The saddle sends the tether out above the deck, away from all four props.

**Operation.** Tape or heat-shrink under each tie. Tether stays in a helper's hand. If a thruster draws high current without turning, stop it.

**What is left.** The guards cost some thrust; how much is not measured. Thin line can still pass the grille.

## 5. Ballast, thin walls and screw clearance

**What goes wrong.** 400 g of loose steel slides, and the sub points at the bottom. Or a thin print cracks and lets go of a board.

**Changed**
- Each 200 g weight is bolted through the keel floor with a stainless M4x20 and a nylon lock nut. The bolts slide in slots for trim and then lock.
- Top foam ends 62 mm ahead of mid length, and a foam block fills the empty rear of the keel tray, so the lift lines up with the weight. Calculated trim is 0.8° nose up.
- Ethernet bridge: plate 3 mm, legs 3.7 mm (were 2.4), with 45° webs. ESP32 posts 5.4 mm and Pi posts 6.0 mm.
- Two bulkhead screws hit the Pi and ESP32 posts. They were moved and given head clearance.
- Clearance holes are 3.4 mm for M3 and 4.5 mm for M4. The fit coupon on plate 3 checks insert, screw and tether fits first.
- Outside screws are all A2 stainless. The 12.9 steel screws in the inventory would rust.

**What is left.** PLA gets soft near 55 °C and creeps under steady load. Do not leave the sub in a hot car, and check the tether saddle and clamp rings before each dive. The [print checker](HYDROSTATICS_AND_STRUCTURES.md) still lists conservative edge distance findings.

## If something fails anyway

| Fault | Sub does | Pilot does |
|---|---|---|
| Ethernet or Pi lost | ESP32 keeps going | switch to the backup link, come home without video |
| Both links lost for 2 s | thrusters stop, floats up | pull in by the tether |
| Leak alarm | warns on every link that works, stops horizontal thrust | surface at once |
| Thruster fuse blown | computers and video stay on, floats up | pull in by the tether |
| One thruster dead | - | come up, use the others |
| Battery dead | floats up | pull in by the tether |
