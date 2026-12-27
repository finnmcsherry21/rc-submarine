"""Writes README.md and the four documents in docs/ from the analysis results. Run from the repo root."""
import json,re,sys
sys.path.insert(0,'analysis')
H=json.load(open('analysis/hydrostatics.json')); C=H['cases']; S=json.load(open('analysis/slice.json')); PM=json.load(open('analysis/print_mass.json')); W=json.load(open('cad/harness_paths.json')); import make_bom as B
MI=open('analysis/mesh_interference_report.txt').read(); mv=[l for l in open('analysis/mechvane.txt').read().splitlines() if l.startswith('  ')]
f=lambda x:'%.1f'%x
def secs(t): return sum(int(v)*{'h':3600,'m':60,'s':1}[u] for v,u in re.findall(r'(\d+)\s*([hms])',t))
g=sum(v[0] for v in S.values()); ts=sum(secs(v[1]) for v in S.values()); hrs='%d h %d min'%(ts//3600,ts%3600//60); hm=lambda t:'%d h %02d min'%(secs(t)//3600,secs(t)%3600//60)
tr=C[0]['trim_deg']; trim='%.1f° nose %s'%(abs(tr),'up' if tr>0 else 'down'); IN=[w for w in W if not w['ext']]; EX=[w for w in W if w['ext']]
pairs=re.search(r'Bodies: (\d+)\s+pairs with touching boxes: (\d+).*?boolean: (\d+).*?: (\d+)\s+not decided: (\d+)',MI).groups(); bad=re.search(r'Unintended overlaps: (\d+)',MI)[1]
own=len(B.OWN); buy=len(B.BUY)
low=min(min(p[2] for p in w['ctrl']) for w in W if 'V CABLE' in w['name'])
open('README.md','w').write(f'''# RC submarine

A small tethered RC submarine with a 3 in acrylic pressure hull, four guarded thrusters, and two separate control links in one tether. The frame and internals are printed in PLA on a Bambu Lab P2S.

![RC submarine](renders/assembly_iso.png)

| | |
|---|---|
| Size | 321 x 292 x 187 mm, cables and tether tail not included |
| Mass | {H['mass_g']/1000:.2f} kg |
| Buoyancy | floats up by {C[0]['net_g']:.0f} g in fresh water and {C[2]['net_g']:.0f} g in salt water; {C[1]['net_g']:.0f} g and {C[3]['net_g']:.0f} g if water fills the prints |
| Trim | {trim}, centre of buoyancy {C[0]['bg_mm']:.1f} mm above the centre of gravity |
| Hull | Blue Robotics 3 in cast acrylic tube, 240 mm, with dome and 7-hole aluminum end cap |
| Depth | **4 m limit**, set by the foam. The hull itself is far stronger (tube rated 150 m by the supplier). Untested; start in a pool |
| Propulsion | 4 x APISQUEEN U2 mini, 2 horizontal and 2 vertical, one Basic ESC and two prop guards each |
| Power | 6 x 18650 in 3S2P; three fused feeds; a separate LM2596 supply for each computer |
| Computers | Raspberry Pi Zero 2 W with Camera Module 3 Wide and W5500 Ethernet; ESP32 DevKit V1 for thrusters, IMU and leak |
| Comms | 7.6 mm four pair tether: 100 Mbit Ethernet on two pairs, backup serial link on the other two |
| Print | {len(S)} plates, {g:.0f} g PLA, about {hrs} (estimate), no supports |
| Wiring | {len(IN)} wires inside the hull, {len(EX)-3} cables outside |
| Parts to buy | {'$'}{B.tot:,.2f} before shipping and tax; {own} lines already owned |

**Status:** designed and checked in software. It has not been printed, sealed or run. The only firmware here is [firmware/sub_limits.h](firmware/sub_limits.h), the safety limits, tested on a PC and not on the sub. The control program still has to be written; its pin map is in the docs.

## Start here

1. [Assembly guide (PDF)](docs/ASSEMBLY_GUIDE.pdf): printing, inserts, wiring, sealing, vacuum test and trim, in pictures
2. [Bill of materials](BOM.md), also as [bom.csv](bom.csv)
3. [Top 5 failure points and what was changed](docs/FAILURE_MODES_AND_REDUNDANCY.md)
4. [Engineering analysis](docs/ENGINEERING_ANALYSIS.md): depth, stability, heat, power, thrust and strength

## Files

| What | Where |
|---|---|
| Native assembly (SolidCraft) | [cad/rc_submarine_assembly.sc](cad/rc_submarine_assembly.sc), [harness](cad/harness.sc) |
| STEP assembly (zipped, 175 MB unpacked) | [cad/rc_submarine_assembly.step.zip](cad/rc_submarine_assembly.step.zip) |
| Printed parts | [cad/parts](cad/parts), STL in [print/stl](print/stl) |
| Print plates (3MF) | [print](print) |
| Safety limits for the ESP32 | [firmware/sub_limits.h](firmware/sub_limits.h), test in [firmware/test_limits.cpp](firmware/test_limits.cpp) |
| Communications | [docs/COMMS_TRADE_STUDY.md](docs/COMMS_TRADE_STUDY.md) |
| Buoyancy, trim and print checks | [docs/HYDROSTATICS_AND_STRUCTURES.md](docs/HYDROSTATICS_AND_STRUCTURES.md) |
| Wiring and interference | [docs/WIRING_AND_INTERFERENCE.md](docs/WIRING_AND_INTERFERENCE.md) |
| Raw results | [analysis](analysis) |

## Views

| Overall size | Exploded |
|---|---|
| ![Overall size](renders/assembly_ortho.png) | ![Exploded](renders/assembly_exploded.png) |

| Electronics and harness | Rear bulkhead and tether |
|---|---|
| ![Internals](renders/internal_harness_closeup.png) | ![Rear](renders/rear_bulkhead_tether.png) |

## Print

PLA, 0.4 mm nozzle, 0.20 mm layers, 4 walls, 25 % gyroid, no supports. The 3MF files hold the parts and their positions, not these settings. Turn on "Bridge counterbore holes" in Bambu Studio, or clear those holes with a 3.4 mm drill. Print plate 3 first: it has the fit coupon.

| Plate | PLA | Time |
|---|---|---|
'''+''.join(f"| [{k.replace('_',' ').replace('plate','Plate ',1)}](print/{k}.3mf) | {v[0]:.0f} g | {hm(v[1])} |\n" for k,v in S.items())+f'''| **Total** | **{g:.0f} g** | **{hrs}** |

Times and masses come from PrusaSlicer with a profile that imitates the P2S.

![Print plates](renders/plate_layout.png)

The foam deck, saddle and keel block are cut from XPS foam and the four clamp pads from 1 mm silicone sheet.

## Coordinates

X forward, Y port, Z up, origin on the tube axis at mid length, millimetres.

## Rebuild

```bash
bash cad/build_all.sh          # parts, harness, assembly, buoyancy, interference
python cad/make_plates.py      # print plates
python analysis/engineering_analysis.py   # depth, stability, power, heat, plots
python analysis/make_bom.py    # BOM.md and bom.csv
python docs/build_docs.py      # this README and the docs
python docs/build_guide.py     # assembly guide
```

The rebuild needs the SolidCraft CLI in `_tools/` and CableCauldron 0.35.0 in `_plugins/installed/`. Neither is in git.
''')
open('docs/HYDROSTATICS_AND_STRUCTURES.md','w').write(f'''# Buoyancy, trim and structure

Numbers come from [analysis/hydrostatics.json](../analysis/hydrostatics.json), which uses CAD mesh volumes and the masses in [analysis/hydrostatics.py](../analysis/hydrostatics.py). Frame: X forward, Y port, Z up, origin on the tube axis at mid length. Nothing has been weighed or floated yet.

## Mass and displacement

| Group | Mass (g) | Displaced volume (cm³) |
|---|---|---|
'''+''.join(f'| {k} | {f(v[0])} | {f(v[1]) if k not in ("Printed, dry",) else f(v[1])+" (inside the hull, not counted)"} |\n' for k,v in H['groups'].items())+f'''| **Total** | **{f(H['mass_g'])}** | **{f(H['volume_cm3'])}** |

- Centre of gravity: ({', '.join(f(x) for x in H['cg'])}) mm
- Centre of buoyancy: ({', '.join(f(x) for x in H['cb'])}) mm
- Ballast: 2 x 200 g, bolted at X = {H['ballast_x'][0]} mm and {H['ballast_x'][1]} mm

## Buoyancy

| Water | Printed parts | Buoyancy (g) | Net lift (g) | CB above CG (mm) | Trim | Righting moment |
|---|---|---|---|---|---|---|
'''+''.join(f"| {'Fresh, 1.000' if c['rho']<1.01 else 'Salt, 1.025'} | {'filled with water' if c['flooded'] else 'dry inside'} | {f(c['buoyancy_g'])} | **+{f(c['net_g'])}** | {f(c['bg_mm'])} | {abs(c['trim_deg']):.1f}° nose {'up' if c['trim_deg']>0 else 'down'} | {c['righting_Nmm_per_deg']:.2f} N·mm/° |\n" for c in C)+f'''
The sub floats up in every case. That is on purpose: if the battery, the computers or both links fail, it comes back to the surface.

Water can fill the infill of the outside prints ({f(H['void_cm3'])} cm³). In fresh water that leaves only {C[1]['net_g']:.0f} g of lift, so check buoyancy again after the first long dive. If it gets too low, add foam under the casing.

- **Trim.** Both top foam blocks stop 62 mm ahead of mid length. That lines the lift up with the weight, and the result is {trim}.
- **Fine trim.** The ballast bolts slide in the keel slots. Moving one weight 10 mm changes the angle by about 3°.
- **Do not add weight on a dry float test.** With the prints full of water only {C[1]['net_g']:.0f} g is left in fresh water, and that is within the error of these estimates. Soak the sub for 30 minutes first, weigh the lift, and keep at least 50 g. Add foam if it is lower.

## Depth rating

| Part | Rated depth |
|---|---|
| 3 in cast acrylic tube, 240 mm (BR-102649-240) | 150 m |
| 3 in dome (BR-101059) | 750 m |
| 3 in aluminum end cap (BR-100949-007) | 1000 m |
| M10 vent and plug (BR-100783) | 1000 m |

These are supplier figures for the hull. **This build is limited to 4 m**, because the 15 psi XPS foam that keeps it afloat can crush at about 10.6 m. See the [engineering analysis](ENGINEERING_ANALYSIS.md). The printed parts carry no water pressure.

## Printed part checks (Mechvane 0.2.0)

Profile `fdm_0.4`, each part in its print direction. Full output: [analysis/mechvane.txt](../analysis/mechvane.txt).

| Part | Findings that are not "ok" |
|---|---|
'''+''.join('| %s | %s |\n'%(l.split()[0].replace('_',' '), ', '.join(x.replace('_',' ') for x in re.split(r',\s*',l.strip().split(None,1)[1]) if ' ok ' not in x) or 'none') for l in mv)+'''
**The checker still reports fails, and they were reviewed instead of cleared:**

- *Hole edge distance*: a general rule for loaded holes near an edge. The holes on the sled carry only small boards.
- *Min wall*: reported on the clamp rings, prop guard and buck B bracket, on concentric bores where the checker reads a wall of 0 mm. Check these parts by eye in the slicer before printing.
- *Printability*: mostly the flat ceilings of counterbores, which the slicer can bridge.
- *Thread depth*: heat-set inserts shorter than the rule asks for. The fit coupon is the check for these.
''')
rows=''.join(f"| {i+1} | {w['name']} | {w['fr']} | {w['to']} | {w['awg']} | {w['color']} | {w['length_mm']:.0f} | {w['min_bend_mm']:.1f} |\n" for i,w in enumerate(IN))
er=''.join(f"| {w['name']} | {w['fr']} | {w['to']} | {w['od']} | {w['length_mm']:.0f} | {w['min_bend_mm']:.1f} |\n" for w in EX)
open('docs/WIRING_AND_INTERFERENCE.md','w').write(f'''# Wiring and interference

The harness is a native CableCauldron design in [cad/harness.sc](../cad/harness.sc): **{len(IN)} wires inside the hull** and {len(EX)} cable runs outside. The paths are in [cad/harness_paths.json](../cad/harness_paths.json). Pictures and connection diagrams are in the [assembly guide](ASSEMBLY_GUIDE.pdf).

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
{rows}
## Cables outside

| Cable | From | To | Diameter (mm) | Length (mm) | Tightest bend (mm) |
|---|---|---|---|---|---|
{er}
The two vertical thruster cables run along the lower edge of the side plates and stay above the keel (lowest point Z = {low:.0f} mm, keel bottom Z = -71 mm). In the last revision they hung in loops 36 mm below it.

The horizontal thruster cables have the tightest outside bend. Form them by hand and do not pull them tight.

## Interference

Checked on the tessellated bodies of the final STEP file with [analysis/mesh_interference.py](../analysis/mesh_interference.py): {pairs[0]} bodies, {pairs[1]} pairs with touching boxes. {pairs[2]} pairs got an exact mesh boolean. In the other {pairs[3]}, one bought part has a small gap in its mesh, so points on it were tested against the other body, with a 0.15 mm limit.

**Unintended overlaps: {bad}. Undecided pairs: {pairs[4]}.** Full list: [analysis/mesh_interference_report.txt](../analysis/mesh_interference_report.txt).

Intended overlaps are O-rings and glands drawn unsqueezed, screws in tapped metal or self-formed holes, nuts on threads, wire ends in their terminals, and the tether in its groove.

This check found and removed three real overlaps, all under 1 mm: the buck B bracket against the Pi's card slot and header, the same bracket against the LM2596, and the camera mast against the camera board.

SolidCraft's own interference command was not finished on this version. On the last one it ran out of time before a result. The router reports 0 wire-to-wire clashes.
''')
open('docs/COMMS_TRADE_STUDY.md','w').write('''# Communications trade study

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
| Carries | video, control, data | control, depth of battery, leak alarm |
| Speed | 100 Mbit/s on the wire; the W5500 and SPI give less | start at 57600 baud |
| Works if the Pi or video dies | no | yes |
| Works if the ESP32 dies | video only | no |

- The serial line is 3.3 V logic with 470 Ω in series at the sub end. It is not a true long-distance standard. At 10 m and 57600 baud it should be fine, but test it with the full cable. For a longer tether, use RS-485 converters on the same pairs.
- Firmware must hold the thrusters at neutral if neither link is heard for 2 seconds. The sub then floats up.
- Both links share one cable. If the whole tether is cut, both are gone, and the lift brings the sub up.

The tether carries data only. The sub runs from its own battery.
'''.replace('depth of battery','battery voltage'))
open('docs/FAILURE_MODES_AND_REDUNDANCY.md','w').write(f'''# Top 5 failure points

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

**What is left.** Both links are in one cable. If it is cut, the sub should float up: {C[0]['net_g']:.0f} g of lift in fresh water, but only {C[1]['net_g']:.0f} g if the outside prints fill with water. Confirm at least 50 g after a 30 minute soak, and add foam if it is less.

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

**What is left.** The spare lift is {C[0]['net_g']:.0f} g in fresh water, so about {C[0]['net_g']:.0f} ml of water inside is enough to sink it, or {C[1]['net_g']:.0f} ml if the prints are full of water. Surface at the first alarm.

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
- The two vertical thruster cables used to hang in loops 36 mm below the keel. They now run along the lower edge of the side plates, with three ties per side. Lowest point Z = {low:.0f} mm, against -71 mm for the keel.
- The saddle sends the tether out above the deck, away from all four props.

**Operation.** Tape or heat-shrink under each tie. Tether stays in a helper's hand. If a thruster draws high current without turning, stop it.

**What is left.** The guards cost some thrust; how much is not measured. Thin line can still pass the grille.

## 5. Ballast, thin walls and screw clearance

**What goes wrong.** 400 g of loose steel slides, and the sub points at the bottom. Or a thin print cracks and lets go of a board.

**Changed**
- Each 200 g weight is bolted through the keel floor with a stainless M4x20 and a nylon lock nut. The bolts slide in slots for trim and then lock.
- Top foam ends 62 mm ahead of mid length, and a foam block fills the empty rear of the keel tray, so the lift lines up with the weight. Calculated trim is {trim}.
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
''')
# ---------------------------------------------------------------- docs/ENGINEERING_ANALYSIS.md
A=json.load(open('analysis/engineering_analysis.json')); D=A['depth']; ST=A['stability']; PR=A['propulsion']; EL=A['electrical']; TH=A['thermal']; SP=A['side_plate']; s4,s5=SP['4'],SP['5']; EP=EL['profiles']; TE=EL['tether']; op=D['at_op']
heat='\n'.join('| %s | %.1f | %.0f | %.0f | %.0f | %s |'%(k,v['heat_W'],v['end_min'],v['air_end'],v['cell_end'],'%.0f min'%v['minutes_to_50'] if v['minutes_to_50'] else 'no') for k,v in TH['cases'].items())
prof='\n'.join('| %s | %.1f | %.0f | %.2f |'%(k,v['amps'],v['minutes'],v['sag_V']) for k,v in EP.items())
open('docs/ENGINEERING_ANALYSIS.md','w').write(f'''# Engineering analysis

Calculated from the CAD, supplier figures and stated assumptions. **Nothing here has been measured on a built sub.** Script: [analysis/engineering_analysis.py](../analysis/engineering_analysis.py). Results: [analysis/engineering_analysis.json](../analysis/engineering_analysis.json).

| Question | Result | Verdict |
|---|---|---|
| How deep? | **{D['operating_m']:.0f} m**, set by the foam (safety factor {op['foam_sf']:.1f}) | mark the tether at 4 m |
| Does it float if everything fails? | {C[0]['net_g']:.0f} g of lift dry, {C[1]['net_g']:.0f} g with the prints full of water (fresh water) | yes, was 14 g |
| Does it stay upright? | GM {ST['GM_submerged_mm']:.1f} mm under water, {ST['surface']['GM_T']:.1f} mm in roll at the surface | yes, but weakly |
| Full vertical thrust | {PR['heave_moment_full_Nmm']:.0f} N·mm against {ST['righting_max_Nmm']:.0f} N·mm of righting moment | **can tip it: must be limited** |
| Heat under water | {TH['cases']['water 25 °C, 12 A limit']['air_end']:.0f} °C average inside after {TH['cases']['water 25 °C, 12 A limit']['end_min']:.0f} min at the 12 A limit, 25 °C water | ok |
| Heat on the bench in the sun | 50 °C after {TH['cases']['bench 30 °C, idle, in the sun']['minutes_to_50']:.0f} min, with the thrusters off | **do not** |
| Four thrusters at full power | {EL['four_full_nominal_A']:.0f} to {EL['four_full_charged_A']:.0f} A through a 15 A fuse | **must be limited** |
| Side plate stress | {s5['full_thrust']['vm']:.1f} MPa peak, safety factor {s5['full_thrust']['sf']:.1f} | ok |

## What was changed

- **Foam keel.** A 66 x 52 x 14 mm XPS block fills the empty rear of the keel tray, held by two zip ties. The two top foam blocks are 13.5 mm longer at the front. Lift with waterlogged prints went from 14 g to {C[1]['net_g']:.0f} g. Trim is {trim}. The cost is 0.4 mm of stability (11.9 to {ST['GM_submerged_mm']:.1f} mm).
- **Safety limits for the ESP32.** [firmware/sub_limits.h](../firmware/sub_limits.h) limits current, vertical thrust, pitch, temperature and voltage, and stops the thrusters when both links are lost. It is tested on a PC, not on the sub.
- **Heat alarm at no cost.** The MPU-6050 already on the sled has a temperature sensor. The limits use it: warning at 45 °C, stop at 50 °C.
- **Guide, BOM and README.** 4 m limit, 10 minute bench rule, and the foam keel step.

## 1. Depth

![Depth](analysis_depth.png)

| Check | Result |
|---|---|
| Tube | 88.9 mm outside, 76.2 mm inside, cast acrylic, 240 mm |
| Thinnest wall allowed by the supplier tolerance | {D['worst_wall']['t']:.1f} mm (nominal {D['nominal']['t']:.2f} mm) |
| Buckling, nominal wall, short dive | {D['nominal']['buckle_m']:.0f} m |
| Buckling, thinnest wall, short dive | {D['worst_wall']['buckle_m']:.0f} m |
| Buckling, thinnest wall, long load (half stiffness) | {D['worst_wall_creep']['buckle_m']:.0f} m |
| **Hull limit with a safety factor of 3 on the row above** | **{D['hull_sf3_m']:.0f} m** |
| XPS foam, 15 psi (104 kPa) minimum | crushes at {D['foam_crush_m']:.1f} m |
| **Limit for this build, factor {D['foam_sf']} on the foam** | **{D['operating_m']:.0f} m** |

- At 4 m the pressure is {op['p_kPa']:.0f} kPa. Tube hoop stress is {op['hoop_MPa']:.2f} MPa, end cap stress about {op['cap_MPa']:.0f} MPa, and the push on each end {op['end_load_N']:.0f} N. All are tiny for the hull. Buckling factor: {op['hull_buckling_sf']:.0f}.
- The hull limit is a hand estimate and lower than the supplier's 150 m, on purpose: it uses the thinnest wall, soft acrylic, and a 0.8 factor for a tube that is not quite round.
- **Losing {D['foam_loss_to_sink_pct']:.0f} % of the foam volume uses up all the lift** when the prints are full of water. So crushed foam means a sub that does not come back.
- The vacuum test (10 inHg) loads the seals like {D['vacuum_test_equiv_m']:.1f} m of water, close to the 4 m limit. O-ring squeeze and groove sizes were not checked: they are machined by the supplier, and no drawing with those sizes was used here.
- The ratings of the dome, penetrators and vent are the supplier's.
- To go deeper, change the foam first. F-400 grade XPS (40 psi) would allow about 11 m with the same factor. Check the lift again after any change.

## 2. Buoyancy and stability

![Stability](analysis_stability.png)

| | Value |
|---|---|
| Mass | {H['mass_g']:.0f} g |
| Lift, fresh, prints dry / full of water | {C[0]['net_g']:.0f} g / {C[1]['net_g']:.0f} g |
| Lift, salt, prints dry / full of water | {C[2]['net_g']:.0f} g / {C[3]['net_g']:.0f} g |
| Centre of gravity | ({H['cg'][0]:.1f}, {H['cg'][1]:.1f}, {H['cg'][2]:.1f}) mm |
| Centre of buoyancy | ({H['cb'][0]:.1f}, {H['cb'][1]:.1f}, {H['cb'][2]:.1f}) mm |
| GM under water (same as CB above CG) | {ST['GM_submerged_mm']:.1f} mm |
| GM at the surface, roll / pitch | {ST['surface']['GM_T']:.1f} / {ST['surface']['GM_L']:.1f} mm |
| Righting moment | {ST['righting_per_deg_Nmm']:.1f} N·mm per degree, {ST['righting_max_Nmm']:.0f} N·mm at most |
| Trim at rest | {trim} |

**The weak point is pitch.**

- The vertical thrusters sit {PR['heave_arm_mm']:.0f} mm in front of the centre of gravity. Diving at full thrust makes {PR['heave_moment_full_Nmm']:.0f} N·mm, more than the sub can resist. Above about {PR['vertical_cap_N']:.1f} N for the pair it leans more than 15° nose down.
- Just holding depth takes {C[0]['net_g']/1000*9.81:.1f} N when the prints are dry, and leans it {PR['hover_pitch_dry_deg']:.0f}°. With {C[1]['net_g']:.0f} g of lift that is {PR['hover_pitch_wet_deg']:.0f}°. After the 30 minute soak, small stainless washers can bring the lift down, but never below 50 g.
- The tether pulls at the saddle, 86 mm above the thrust line. **A steady {PR['tether_pull_15deg_N']:.0f} N pull (about 100 g) leans the sub 15°, and {PR['tether_pull_tip_N']:.0f} N can tip it.** Keep the tether slack.
- The limits file holds vertical thrust to half speed, fades thrust from 15° and stops it at 30°.

**Best next hardware change:** move all four thrusters about 25 mm aft, so the vertical pair sits over the centre of gravity, then trim again. That needs new side plates, guards, cable routes and an interference check, so it was not done here.

## 3. Heat in the sealed hull

![Heat](analysis_thermal.png)

| Case | Heat (W) | Time (min) | Air inside (°C) | Cells (°C) | Reaches 50 °C |
|---|---|---|---|---|---|
{heat}

- Heat path: {TH['UA_W_per_K']['water']:.2f} W per °C in water and {TH['UA_W_per_K']['air']:.2f} W per °C in air. The air inside is the bottleneck, not the water. The foam saddle covers part of the tube, and that is included.
- These are averages. The Pi, the ESP32 and the two supplies run hotter than the air next to them.
- **Bench rule:** closed hull in air for 10 minutes at most, thrusters off, in the shade. For longer tests, leave the hull open. Never run the thrusters dry.

## 4. Power and tether

![Power](analysis_power.png)

| Use | Pack current (A) | Run time (min) | Voltage drop (V) |
|---|---|---|---|
{prof}

- Pack: 3S2P Samsung 30Q, {EL['pack_Wh_usable']:.0f} Wh usable (80 %). Computers and camera take about {EL['hotel_W']:.1f} W.
- One thruster at full power on 11.1 V: about {EL['one_full_A']:.1f} A. The seller now lists 12 A and 192 W at 16 V; it used to say 130 W.
- All four at full power: {EL['four_full_nominal_A']:.0f} A at 11.1 V, {EL['four_full_charged_A']:.0f} A on a full pack. That is over F1 (15 A) and over the 20 A protection board. **If the board trips first, the computers go dark too.**
- The limits file keeps the estimate at 12 A or less: about {100*EL['cap4_nominal']:.0f} % speed on all four, {100*EL['cap4_charged']:.0f} % on a full pack.
- A jammed motor could draw {EL['stall_est_A'][0]:.0f} to {EL['stall_est_A'][1]:.0f} A. This is a rough guess, because the winding resistance is not published. The Basic ESC reports no current and there is no current sensor, so **a jam is caught only by F1 or by the pilot.**
- **Tether, backup serial:** 10 m has {TE['loop_ohm']:.1f} Ω of loop resistance and {TE['cap_nF']:.2f} nF. The edge delay is {TE['tau_pct_of_bit']:.1f} % of a bit at 57600 baud, so there is plenty of room.
- **Tether, Ethernet:** about {TE['eth_dB_10m']:.1f} dB of loss in 10 m, against a limit of {TE['eth_budget_dB']:.0f} dB. No power goes through the tether, so its voltage drop does not matter.

## 5. Thrust, drag and strength

| | Value |
|---|---|
| Thrust, one thruster, 11.1 V, with guards (15 % loss assumed) | {PR['thrust_each_full_N']:.1f} N |
| Speed at the 15° pitch limit, tether trailing slack | about {PR['speed_cap_no_cable']:.1f} m/s |
| Same, 5 m of tether across the flow | about {PR['speed_cap_cable']:.1f} m/s |
| Dive speed at the vertical limit | about {PR['descent_at_cap']:.1f} m/s |
| Side plate, one thruster at 22 N on each mount | {s5['full_thrust']['vm']:.1f} MPa (5 mm mesh), {s4['full_thrust']['vm']:.1f} MPa (4 mm mesh) |
| Movement at the vertical thruster | {s4['full_thrust']['tip_mm'][1]:.2f} mm |
| Side plate, carried or jammed at 5 g | {s4['jammed_or_carried_5g']['vm']:.1f} MPa, factor {s4['jammed_or_carried_5g']['sf']:.0f} |
| Motor shaft, if 4 mm (size not published) | {PR['shaft_tau_MPa_4mm']:.0f} MPa running, {PR['shaft_tau_30A_MPa_4mm']:.0f} MPa jammed at 30 A |
| Lowest side plate modes, dry | {s4['f_dry'][0]:.0f}, {s4['f_dry'][1]:.0f}, {s4['f_dry'][2]:.0f} Hz |
| Lowest side plate modes, in water | {s4['f_wet'][0]:.0f}, {s4['f_wet'][1]:.0f}, {s4['f_wet'][2]:.0f} Hz |

- Side plate: linear finite elements with ten-node tetrahedra, {s5['nodes']:,} and {s4['nodes']:,} nodes, PLA at 2.6 GPa and 35 MPa. The peak sits in one corner at a clamp ring and changes 10 % between the meshes, so the table at the top uses the higher stress. Movement and frequencies change by less than 1 %. The clamp rings are treated as rigid.
- **Vibration.** The shaft turns at about {PR['shaft_1x_Hz_full']:.0f} Hz at full power, so it passes the {s4['f_wet'][0]:.0f} Hz mode near {100*s4['f_wet'][0]/PR['shaft_1x_Hz_full']:.0f} % speed. If the picture shakes there, change speed instead of holding it, and check for a chipped prop.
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
''')

print('docs ok',pairs,bad,trim,hrs,round(g))
