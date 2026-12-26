# Hydrostatics and structures

Numbers come from [analysis/hydrostatics.json](../analysis/hydrostatics.json), which uses the CAD mesh volumes and the masses listed in [analysis/hydrostatics.py](../analysis/hydrostatics.py). Frame: X forward, Y port, Z up, origin on the tube axis at mid length.

## Mass and displacement

| Group | Mass (g) | Displaced volume (cm³) |
|---|---|---|
| Pressure hull | 844.1 | 1793.9 |
| Thrusters | 606.0 | 361.5 |
| Printed parts, wet | 404.2 | 488.9 |
| Foam | 11.6 | 388.2 |
| Printed parts, dry (inside hull) | 85.9 | 85.6 |
| Electronics | 149.2 | 0 |
| Battery | 301.0 | 0 |
| Ballast, 2 x 200 g | 400.0 | 50.0 |
| Fasteners | 92.8 | 9.4 |
| Wiring | 26.6 | 3.1 |
| **Total** | **2921.3** | **3180.7** |

Parts inside the hull add mass but no displacement of their own; the hull envelope provides it. Printed masses are the sliced grams from the plate check (4 walls, 25 % gyroid).

- Centre of gravity: (-5.2, 3.7, -11.3) mm
- Centre of buoyancy: (-4.7, 0.4, 5.2) mm
- Ballast positions along X: 63.5 mm and 5.0 mm

## Buoyancy

| Water | Printed parts | Buoyancy (g) | Net (g) | BG (mm) | Trim | Righting moment |
|---|---|---|---|---|---|---|
| Fresh, 1.000 | as printed | 3180.7 | **+259.3** | 16.6 | 1.7° | 8.28 N·mm/° |
| Fresh, 1.000 | flooded | 3017.7 | +96.4 | 17.1 | 2.4° | 8.58 N·mm/° |
| Salt, 1.025 | as printed | 3260.2 | **+338.8** | 16.6 | 1.7° | 8.28 N·mm/° |
| Salt, 1.025 | flooded | 3093.2 | +171.8 | 17.1 | 2.4° | 8.58 N·mm/° |

Net is positive when the vehicle floats up. **The vehicle is positively buoyant in every case, not neutral.** With the two 200 g ballast weights it floats up by about 259 g in fresh water and 339 g in salt water. To make it neutral, add about 260 g of ballast in fresh water or about 340 g in salt water, or accept that the vertical thrusters hold it down.

"Flooded" means the internal voids of the wet printed parts (about 163 cm³, from the difference between mesh volume and sliced mass) fill with water. It lowers the buoyancy but the vehicle still floats up.

The centre of buoyancy is above the centre of gravity by 16.6 mm, so the vehicle is stable in roll and pitch. The centre of gravity is 3.7 mm to port of the centre of buoyancy, which gives a small list, and the trim is about 1.7°.

## Depth rating

| Part | Rated depth |
|---|---|
| 3 in cast acrylic tube, 240 mm (BR-102649-240) | 150 m |
| 3 in dome (BR-101059) | 750 m |
| 3 in aluminum end cap (BR-100949-007) | 1000 m |
| M10 vent and plug (BR-100783) | 1000 m |

The acrylic tube sets the limit: **150 m**, from the Blue Robotics product listing. The printed PLA parts are outside the pressure boundary or inside the dry hull, so they are not pressure loaded. This is a rating from the supplier data, not a tested depth.

## Print check (Mechvane)

Mechvane checks 0.2.0, profile `fdm_0.4`, each part in its print direction. Full output: [analysis/mechvane.txt](../analysis/mechvane.txt).

| Part | Findings |
|---|---|
| clamp_ring_upper | hole edge distance fail x5, min wall fail x1, printability warn x3, thread depth warn x2 |
| clamp_ring_lower | hole edge distance fail x5, min wall fail x1, thread depth warn x4 |
| side_plate | hole edge distance fail x10, printability fail x8, thread depth warn x8 |
| deck_casing | printability fail x6, printability warn x4 |
| sail | hole edge distance fail x3 |
| keel_tray | hole edge distance fail x4, printability fail x4, thread depth warn x4 |
| tether_clamp_base | all checks ok |
| tether_clamp_cap | hole edge distance fail x2, printability warn x2, thread depth warn x2 |
| sled_deck | hole edge distance fail x12, min wall fail x9, printability fail x1 |
| sled_bulkhead | hole edge distance fail x4, thread depth warn x2 |
| battery_cradle | hole edge distance fail x4, thread depth warn x6 |
| ethernet_bridge | hole edge distance fail x8, min wall fail x8, printability fail x6 |
| w5500_shim | hole edge distance fail x2, min wall fail x1 |
| camera_mast | hole edge distance fail x2, min wall fail x4 |
| fit_coupon | hole edge distance fail x1, thread depth fail x2, thread depth warn x4 |

Most hole edge distance findings are the checker's conservative rule on holes near part edges, and the thread depth warnings are for heat-set inserts that are shorter than the rule wants. The CAD was not changed for these. Print the fit coupon first and check the insert and screw fits.
