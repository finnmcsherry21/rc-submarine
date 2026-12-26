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
| Depth | 150 m tube rating from the supplier. The finished sub is untested; start in a pool |
| Propulsion | 4 x APISQUEEN U2 mini, 2 horizontal and 2 vertical, one Basic ESC and two prop guards each |
| Power | 6 x 18650 in 3S2P; three fused feeds; a separate LM2596 supply for each computer |
| Computers | Raspberry Pi Zero 2 W with Camera Module 3 Wide and W5500 Ethernet; ESP32 DevKit V1 for thrusters, IMU and leak |
| Comms | 7.6 mm four pair tether: 100 Mbit Ethernet on two pairs, backup serial link on the other two |
| Print | {len(S)} plates, {g:.0f} g PLA, about {hrs} (estimate), no supports |
| Wiring | {len(IN)} wires inside the hull, {len(EX)-3} cables outside |
| Parts to buy | {'$'}{B.tot:,.2f} before shipping and tax; {own} lines already owned |

**Status:** designed and checked in software. It has not been printed, sealed or run. There is no firmware in this repository; the pin map and the failsafes it must have are in the docs.

## Start here

1. [Assembly guide (PDF)](docs/ASSEMBLY_GUIDE.pdf): printing, inserts, wiring, sealing, vacuum test and trim, in pictures
2. [Bill of materials](BOM.md), also as [bom.csv](bom.csv)
3. [Top 5 failure points and what was changed](docs/FAILURE_MODES_AND_REDUNDANCY.md)

## Files

| What | Where |
|---|---|
| Native assembly (SolidCraft) | [cad/rc_submarine_assembly.sc](cad/rc_submarine_assembly.sc), [harness](cad/harness.sc) |
| STEP assembly (zipped, 175 MB unpacked) | [cad/rc_submarine_assembly.step.zip](cad/rc_submarine_assembly.step.zip) |
| Printed parts | [cad/parts](cad/parts), STL in [print/stl](print/stl) |
| Print plates (3MF) | [print](print) |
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

The foam deck and saddle are cut from XPS foam and the four clamp pads from 1 mm silicone sheet.

## Coordinates

X forward, Y port, Z up, origin on the tube axis at mid length, millimetres.

## Rebuild

```bash
bash cad/build_all.sh          # parts, harness, assembly, buoyancy, interference
python cad/make_plates.py      # print plates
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

- **Trim.** Both foam blocks stop 48.5 mm ahead of mid length. That lines the lift up with the weight, and the result is {trim}.
- **Fine trim.** The ballast bolts slide in the keel slots. Moving one weight 10 mm changes the angle by about 3°.
- **Do not add weight on a dry float test.** With the prints full of water only {C[1]['net_g']:.0f} g is left in fresh water, and that is within the error of these estimates. Soak the sub for 30 minutes first, weigh the lift, and keep at least 50 g. Add foam if it is lower.

## Depth rating

| Part | Rated depth |
|---|---|
| 3 in cast acrylic tube, 240 mm (BR-102649-240) | 150 m |
| 3 in dome (BR-101059) | 750 m |
| 3 in aluminum end cap (BR-100949-007) | 1000 m |
| M10 vent and plug (BR-100783) | 1000 m |

The tube sets the limit from supplier data: **150 m**. It is not a tested depth for this build. The printed parts carry no water pressure.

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
- Four thrusters at full power can draw more than 15 A, so the firmware must limit total throttle.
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

These are the five things most likely to lose or flood this sub, and what was changed so that one fault does not end the dive. The changes are in the CAD, the wiring and the BOM. **Items marked firmware still have to be written, and nothing has been tested in water.**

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
- Foam ends 48.5 mm ahead of mid length, so the lift lines up with the weight. Calculated trim is {trim}.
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
print('docs ok',pairs,bad,trim,hrs,round(g))
