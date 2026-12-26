# Buoyancy, trim and structure

Numbers come from [analysis/hydrostatics.json](../analysis/hydrostatics.json), which uses CAD mesh volumes and the masses in [analysis/hydrostatics.py](../analysis/hydrostatics.py). Frame: X forward, Y port, Z up, origin on the tube axis at mid length. Nothing has been weighed or floated yet.

## Mass and displacement

| Group | Mass (g) | Displaced volume (cm³) |
|---|---|---|
| Pressure hull | 847.9 | 1795.9 |
| Thrusters | 606.0 | 357.5 |
| Printed, wet | 513.7 | 595.1 |
| Foam | 11.2 | 374.5 |
| Printed, dry | 97.1 | 95.4 (inside the hull, not counted) |
| Electronics | 178.2 | 0.0 |
| Battery | 301.0 | 0.0 |
| Ballast | 400.0 | 50.0 |
| Fasteners | 102.1 | 10.6 |
| Wiring | 43.0 | 16.5 |
| **Total** | **3100.3** | **3295.4** |

- Centre of gravity: (-7.2, 0.2, -6.2) mm
- Centre of buoyancy: (-7.0, 0.1, 5.8) mm
- Ballast: 2 x 200 g, bolted at X = 63.5 mm and 5 mm

## Buoyancy

| Water | Printed parts | Buoyancy (g) | Net lift (g) | CB above CG (mm) | Trim | Righting moment |
|---|---|---|---|---|---|---|
| Fresh, 1.000 | dry inside | 3295.4 | **+195.1** | 11.9 | 1.0° nose up | 6.33 N·mm/° |
| Fresh, 1.000 | filled with water | 3114.6 | **+14.3** | 12.5 | 2.1° nose up | 6.64 N·mm/° |
| Salt, 1.025 | dry inside | 3377.8 | **+277.5** | 11.9 | 1.0° nose up | 6.33 N·mm/° |
| Salt, 1.025 | filled with water | 3192.5 | **+92.2** | 12.5 | 2.1° nose up | 6.64 N·mm/° |

The sub floats up in every case. That is on purpose: if the battery, the computers or both links fail, it comes back to the surface.

Water can fill the infill of the outside prints (180.8 cm³). In fresh water that leaves only 14 g of lift, so check buoyancy again after the first long dive. If it gets too low, add foam under the casing.

- **Trim.** Both foam blocks stop 48.5 mm ahead of mid length. That lines the lift up with the weight, and the result is 1.0° nose up.
- **Fine trim.** The ballast bolts slide in the keel slots. Moving one weight 10 mm changes the angle by about 3°.
- **Do not add weight on a dry float test.** With the prints full of water only 14 g is left in fresh water, and that is within the error of these estimates. Soak the sub for 30 minutes first, weigh the lift, and keep at least 50 g. Add foam if it is lower.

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
| clamp ring upper | hole edge distance fail x5, min wall thickness fail x1, printability warn x3, thread depth warn x2 |
| clamp ring lower | hole edge distance fail x5, min wall thickness fail x1, thread depth warn x4 |
| side plate | hole edge distance fail x6, printability fail x8, thread depth warn x8 |
| deck casing | printability fail x7, printability warn x4 |
| sail | hole edge distance fail x3 |
| keel tray | hole edge distance fail x4, printability fail x4, thread depth warn x4 |
| tether clamp base | hole edge distance fail x3 |
| tether clamp cap | hole edge distance fail x5, printability fail x3, thread depth warn x3 |
| sled deck | hole edge distance fail x16, printability fail x1 |
| sled bulkhead | hole edge distance fail x4, thread depth warn x2 |
| battery cradle | hole edge distance fail x4, thread depth warn x6 |
| ethernet bridge | hole edge distance fail x8, printability fail x10 |
| w5500 shim | hole edge distance fail x2 |
| camera mast | none |
| buck b bracket | hole edge distance fail x4, min wall thickness fail x2, printability fail x9, thread depth warn x1 |
| prop guard | hole edge distance fail x4, min wall thickness fail x2, thread depth warn x3 |
| fit coupon | hole edge distance fail x4, thread depth fail x2, thread depth warn x4 |

**The checker still reports fails, and they were reviewed instead of cleared:**

- *Hole edge distance*: a general rule for loaded holes near an edge. The holes on the sled carry only small boards.
- *Min wall*: reported on the clamp rings, prop guard and buck B bracket, on concentric bores where the checker reads a wall of 0 mm. Check these parts by eye in the slicer before printing.
- *Printability*: mostly the flat ceilings of counterbores, which the slicer can bridge.
- *Thread depth*: heat-set inserts shorter than the rule asks for. The fit coupon is the check for these.
