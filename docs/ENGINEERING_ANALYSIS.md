# Engineering analysis

Calculated from the CAD, supplier figures and stated assumptions. **Nothing here has been measured on a built sub.** Script: [analysis/engineering_analysis.py](../analysis/engineering_analysis.py). Results: [analysis/engineering_analysis.json](../analysis/engineering_analysis.json).

| Question | Result | Verdict |
|---|---|---|
| How deep? | **4 m**, set by the foam (safety factor 2.7) | mark the tether at 4 m |
| Does it float if everything fails? | 278 g of lift dry, 97 g with the prints full of water (fresh water) | yes, was 14 g |
| Does it stay upright? | GM 11.5 mm under water, 8.6 mm in roll at the surface | yes, but weakly |
| Full vertical thrust | 374 N·mm against 350 N·mm of righting moment | **can tip it: must be limited** |
| Heat under water | 45 °C average inside after 22 min at the 12 A limit, 25 °C water | ok |
| Heat on the bench in the sun | 50 °C after 21 min, with the thrusters off | **do not** |
| Four thrusters at full power | 23 to 30 A through a 15 A fuse | **must be limited** |
| Side plate stress | 7.1 MPa peak, safety factor 4.9 | ok |

## What was changed

- **Foam keel.** A 66 x 52 x 14 mm XPS block fills the empty rear of the keel tray, held by two zip ties. The two top foam blocks are 13.5 mm longer at the front. Lift with waterlogged prints went from 14 g to 97 g. Trim is 0.8° nose up. The cost is 0.4 mm of stability (11.9 to 11.5 mm).
- **Safety limits for the ESP32.** [firmware/sub_limits.h](../firmware/sub_limits.h) limits current, vertical thrust, pitch, temperature and voltage, and stops the thrusters when both links are lost. It is tested on a PC, not on the sub.
- **Heat alarm at no cost.** The MPU-6050 already on the sled has a temperature sensor. The limits use it: warning at 45 °C, stop at 50 °C.
- **Guide, BOM and README.** 4 m limit, 10 minute bench rule, and the foam keel step.

## 1. Depth

![Depth](analysis_depth.png)

| Check | Result |
|---|---|
| Tube | 88.9 mm outside, 76.2 mm inside, cast acrylic, 240 mm |
| Thinnest wall allowed by the supplier tolerance | 5.0 mm (nominal 6.35 mm) |
| Buckling, nominal wall, short dive | 377 m |
| Buckling, thinnest wall, short dive | 204 m |
| Buckling, thinnest wall, long load (half stiffness) | 102 m |
| **Hull limit with a safety factor of 3 on the row above** | **34 m** |
| XPS foam, 15 psi (104 kPa) minimum | crushes at 10.6 m |
| **Limit for this build, factor 2.5 on the foam** | **4 m** |

- At 4 m the pressure is 39 kPa. Tube hoop stress is 0.37 MPa, end cap stress about 4 MPa, and the push on each end 244 N. All are tiny for the hull. Buckling factor: 25.
- The hull limit is a hand estimate and lower than the supplier's 150 m, on purpose: it uses the thinnest wall, soft acrylic, and a 0.8 factor for a tube that is not quite round.
- **Losing 21 % of the foam volume uses up all the lift** when the prints are full of water. So crushed foam means a sub that does not come back.
- The vacuum test (10 inHg) loads the seals like 3.5 m of water, close to the 4 m limit. O-ring squeeze and groove sizes were not checked: they are machined by the supplier, and no drawing with those sizes was used here.
- The ratings of the dome, penetrators and vent are the supplier's.
- To go deeper, change the foam first. F-400 grade XPS (40 psi) would allow about 11 m with the same factor. Check the lift again after any change.

## 2. Buoyancy and stability

![Stability](analysis_stability.png)

| | Value |
|---|---|
| Mass | 3102 g |
| Lift, fresh, prints dry / full of water | 278 g / 97 g |
| Lift, salt, prints dry / full of water | 362 g / 177 g |
| Centre of gravity | (-7.2, 0.2, -6.2) mm |
| Centre of buoyancy | (-7.1, 0.1, 5.3) mm |
| GM under water (same as CB above CG) | 11.5 mm |
| GM at the surface, roll / pitch | 8.6 / 18.2 mm |
| Righting moment | 6.1 N·mm per degree, 350 N·mm at most |
| Trim at rest | 0.8° nose up |

**The weak point is pitch.**

- The vertical thrusters sit 22 mm in front of the centre of gravity. Diving at full thrust makes 374 N·mm, more than the sub can resist. Above about 4.5 N for the pair it leans more than 15° nose down.
- Just holding depth takes 2.7 N when the prints are dry, and leans it 8°. With 97 g of lift that is 3°. After the 30 minute soak, small stainless washers can bring the lift down, but never below 50 g.
- The tether pulls at the saddle, 86 mm above the thrust line. **A steady 1 N pull (about 100 g) leans the sub 15°, and 4 N can tip it.** Keep the tether slack.
- The limits file holds vertical thrust to half speed, fades thrust from 15° and stops it at 30°.

**Best next hardware change:** move all four thrusters about 25 mm aft, so the vertical pair sits over the centre of gravity, then trim again. That needs new side plates, guards, cable routes and an interference check, so it was not done here.

## 3. Heat in the sealed hull

![Heat](analysis_thermal.png)

| Case | Heat (W) | Time (min) | Air inside (°C) | Cells (°C) | Reaches 50 °C |
|---|---|---|---|---|---|
| water 25 °C, idle | 5.6 | 120 | 38 | 38 | no |
| water 25 °C, cruise | 9.3 | 51 | 42 | 42 | no |
| water 25 °C, 12 A limit | 17.7 | 22 | 45 | 49 | no |
| bench 25 °C, idle, shade | 5.6 | 120 | 45 | 44 | no |
| bench 30 °C, idle, in the sun | 14.1 | 120 | 81 | 79 | 21 min |

- Heat path: 0.42 W per °C in water and 0.24 W per °C in air. The air inside is the bottleneck, not the water. The foam saddle covers part of the tube, and that is included.
- These are averages. The Pi, the ESP32 and the two supplies run hotter than the air next to them.
- **Bench rule:** closed hull in air for 10 minutes at most, thrusters off, in the shade. For longer tests, leave the hull open. Never run the thrusters dry.

## 4. Power and tether

![Power](analysis_power.png)

| Use | Pack current (A) | Run time (min) | Voltage drop (V) |
|---|---|---|---|
| idle, computers only | 0.5 | 559 | 0.03 |
| slow search | 2.4 | 115 | 0.14 |
| cruise | 5.5 | 51 | 0.33 |
| at the 12 A limit | 12.5 | 22 | 0.74 |

- Pack: 3S2P Samsung 30Q, 52 Wh usable (80 %). Computers and camera take about 5.6 W.
- One thruster at full power on 11.1 V: about 5.8 A. The seller now lists 12 A and 192 W at 16 V; it used to say 130 W.
- All four at full power: 23 A at 11.1 V, 30 A on a full pack. That is over F1 (15 A) and over the 20 A protection board. **If the board trips first, the computers go dark too.**
- The limits file keeps the estimate at 12 A or less: about 80 % speed on all four, 74 % on a full pack.
- A jammed motor could draw 24 to 53 A. This is a rough guess, because the winding resistance is not published. The Basic ESC reports no current and there is no current sensor, so **a jam is caught only by F1 or by the pilot.**
- **Tether, backup serial:** 10 m has 2.7 Ω of loop resistance and 0.52 nF. The edge delay is 1.6 % of a bit at 57600 baud, so there is plenty of room.
- **Tether, Ethernet:** about 2.6 dB of loss in 10 m, against a limit of 24 dB. No power goes through the tether, so its voltage drop does not matter.

## 5. Thrust, drag and strength

| | Value |
|---|---|
| Thrust, one thruster, 11.1 V, with guards (15 % loss assumed) | 8.4 N |
| Speed at the 15° pitch limit, tether trailing slack | about 0.9 m/s |
| Same, 5 m of tether across the flow | about 0.3 m/s |
| Dive speed at the vertical limit | about 0.2 m/s |
| Side plate, one thruster at 22 N on each mount | 7.1 MPa (5 mm mesh), 6.4 MPa (4 mm mesh) |
| Movement at the vertical thruster | 0.28 mm |
| Side plate, carried or jammed at 5 g | 2.5 MPa, factor 14 |
| Motor shaft, if 4 mm (size not published) | 9 MPa running, 46 MPa jammed at 30 A |
| Lowest side plate modes, dry | 86, 87, 165 Hz |
| Lowest side plate modes, in water | 58, 58, 110 Hz |

- Side plate: linear finite elements with ten-node tetrahedra, 40,946 and 53,895 nodes, PLA at 2.6 GPa and 35 MPa. The peak sits in one corner at a clamp ring and changes 10 % between the meshes, so the table at the top uses the higher stress. Movement and frequencies change by less than 1 %. The clamp rings are treated as rigid.
- **Vibration.** The shaft turns at about 74 Hz at full power, so it passes the 58 Hz mode near 78 % speed. If the picture shakes there, change speed instead of holding it, and check for a chipped prop.
- Long loads matter more than these peaks for PLA. Check the clamp rings and the saddle before each dive.

## Before the first real dive

1. Soak for 30 minutes and weigh the lift: 50 g or more.
2. In a pool, raise vertical thrust slowly and note the angle. Lower `VERT_MAX` if it leans more than 15°.
3. Measure pack current with a clamp meter at full forward and full dive. Correct `I_FULL_A`.
4. Log the MPU-6050 temperature for a whole pack.
5. Put tape on the tether at 4 m.

## Main assumptions

Drag coefficient 1.0 for the body, 1.2 for the tether. Full motor speed is 80 % of the no-load speed. Cell resistance 26 mΩ. Inside heat transfer 9 W/m²K. Sun: half of 800 W/m² on the tube turns to heat inside. Motor current follows speed cubed, and thrust follows speed squared. Expect errors of 30 % or more in speed, heat and thrust.

Sources: [tube](https://bluerobotics.com/store/watertight-enclosures/locking-series/wte-locking-tube-r1-vp/), [thruster](https://www.underwaterthruster.com/products/apisqueen-u2-mini-underwater-thruster-2-1kg-thrust-16v-130w), [foam](https://partnersupplyusa.com/products/owens-corning-9we-owens-corning-foamular-ngx-project-panel-xps-rigid-foam-board-insulation-1-in-x-2-ft-x-2-ft), read December 27, 2026.
