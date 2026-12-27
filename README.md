# RC submarine

A small tethered RC submarine with a 3 in acrylic pressure hull, four guarded thrusters, and two separate control links in one tether. The frame and internals are printed in PLA on a Bambu Lab P2S.

![RC submarine](renders/assembly_iso.png)

| | |
|---|---|
| Size | 321 x 292 x 187 mm, cables and tether tail not included |
| Mass | 3.10 kg |
| Buoyancy | floats up by 278 g in fresh water and 362 g in salt water; 97 g and 177 g if water fills the prints |
| Trim | 0.8° nose up, centre of buoyancy 11.5 mm above the centre of gravity |
| Hull | Blue Robotics 3 in cast acrylic tube, 240 mm, with dome and 7-hole aluminum end cap |
| Depth | **4 m limit**, set by the foam. The hull itself is far stronger (tube rated 150 m by the supplier). Untested; start in a pool |
| Propulsion | 4 x APISQUEEN U2 mini, 2 horizontal and 2 vertical, one Basic ESC and two prop guards each |
| Power | 6 x 18650 in 3S2P; three fused feeds; a separate LM2596 supply for each computer |
| Computers | Raspberry Pi Zero 2 W with Camera Module 3 Wide and W5500 Ethernet; ESP32 DevKit V1 for thrusters, IMU and leak |
| Comms | 7.6 mm four pair tether: 100 Mbit Ethernet on two pairs, backup serial link on the other two |
| Print | 5 plates, 618 g PLA, about 21 h 59 min (estimate), no supports |
| Wiring | 68 wires inside the hull, 4 cables outside |
| Parts to buy | $1,306.84 before shipping and tax; 26 lines already owned |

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
| [Plate 1 side plates and keel](print/plate1_side_plates_and_keel.3mf) | 216 g | 7 h 35 min |
| [Plate 2 deck and sled](print/plate2_deck_and_sled.3mf) | 137 g | 4 h 27 min |
| [Plate 3 rings and internals](print/plate3_rings_and_internals.3mf) | 149 g | 5 h 41 min |
| [Plate 4 prop guards a](print/plate4_prop_guards_a.3mf) | 58 g | 2 h 07 min |
| [Plate 5 prop guards b and saddle](print/plate5_prop_guards_b_and_saddle.3mf) | 58 g | 2 h 08 min |
| **Total** | **618 g** | **21 h 59 min** |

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
