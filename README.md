# RC submarine

A small tethered RC submarine with a 3 in acrylic pressure hull, four brushless thrusters and a slim Ethernet tether. The frame and internals are printed in PLA on a Bambu Lab P2S, on three plates.

![RC submarine](renders/assembly_iso.png)

| | |
|---|---|
| Size | 321 x 278 x 222 mm overall, tether tail not included |
| Mass | 2.92 kg |
| Hull | Blue Robotics 3 in cast acrylic tube, 240 mm, with dome and 7-hole aluminum end cap |
| Depth | 150 m, limited by the acrylic tube (supplier rating, not tested) |
| Propulsion | 4 x APISQUEEN U2 mini thrusters, 2 horizontal and 2 vertical, one Basic ESC each |
| Power | 6 x 18650 in a 3S2P pack, fused, LM2596 buck to 5 V |
| Computers | Raspberry Pi Zero 2 W with Camera Module 3 Wide and W5500 Ethernet; ESP32 DevKit V1 for thrusters, IMU and leak |
| Comms | Fathom Slim Ethernet tether, 4.0 mm, 26 AWG 4 pairs; spare M10 port for a later link |
| Buoyancy | floats up by about 259 g in fresh water and 339 g in salt water as designed |
| Print | 3 plates, 497 g PLA, about 17 h 28 min (estimate), no supports |
| Parts to buy | $1,059.15 plus a few unpriced small items |

**Status:** designed and checked in software. It has not been printed, sealed or run. Print the fit coupon first. The vehicle is positively buoyant as designed; see the hydrostatics notes.

## Files

| What | Where |
|---|---|
| Native assembly (SolidCraft) | [cad/rc_submarine_assembly.sc](cad/rc_submarine_assembly.sc), [harness](cad/harness.sc) |
| STEP assembly (zipped, 148 MB unpacked) | [cad/rc_submarine_assembly.step.zip](cad/rc_submarine_assembly.step.zip) |
| Printed parts | [cad/parts](cad/parts) |
| Print plates (3MF) and STLs | [print](print), [print/stl](print/stl) |
| Bill of materials | [BOM.md](BOM.md), [bom.csv](bom.csv) |
| Communications trade study | [docs/COMMS_TRADE_STUDY.md](docs/COMMS_TRADE_STUDY.md) |
| Hydrostatics and structures | [docs/HYDROSTATICS_AND_STRUCTURES.md](docs/HYDROSTATICS_AND_STRUCTURES.md) |
| Wiring and interference | [docs/WIRING_AND_INTERFERENCE.md](docs/WIRING_AND_INTERFERENCE.md) |
| Analysis results | [analysis](analysis) |
| Renders | [renders](renders) |

## Views

| Overall size | Exploded |
|---|---|
| ![Overall size](renders/assembly_ortho.png) | ![Exploded](renders/assembly_exploded.png) |

| Electronics and harness | Rear bulkhead and tether |
|---|---|
| ![Internals](renders/internal_harness_closeup.png) | ![Rear](renders/rear_bulkhead_tether.png) |

## Print

PLA, 0.4 mm nozzle, 0.20 mm layers, 4 walls, 25 % gyroid, no supports. The 3MF files hold the parts and their positions, not these settings. Times and masses are from a PrusaSlicer check with a profile that imitates the P2S.

| Plate | Parts | PLA | Time |
|---|---|---|---|
| [1: side plates and keel](print/plate1_side_plates_and_keel.3mf) | 2 side plates, keel tray | 205 g | 7 h 14 min |
| [2: deck and sled](print/plate2_deck_and_sled.3mf) | deck casing, sled deck, 2 upper clamp rings, tether clamp base | 145 g | 4 h 39 min |
| [3: rings and internals](print/plate3_rings_and_internals.3mf) | battery cradle, 2 lower clamp rings, sled bulkhead, Ethernet bridge, fit coupon, sail, tether clamp cap, W5500 shim, camera mast | 147 g | 5 h 35 min |

![Print plates](renders/plate_layout.png)

The foam deck and foam saddle are cut from XPS foam, and the four clamp pads from 1 mm EPDM sheet. They are not printed.

## Coordinates

X forward, Y port, Z up, origin on the tube axis at mid length, millimetres.

## Rebuild

```bash
bash cad/build_all.sh          # parts, harness, assembly, hydrostatics, interference
python cad/make_plates.py     # print plates
```

The rebuild needs the SolidCraft CLI in `_tools/` and CableCauldron 0.35.0 in `_plugins/installed/`. Neither is in git.
