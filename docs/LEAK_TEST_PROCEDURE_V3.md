# Dry Vacuum, Positive-Pressure & Wet-Soak Leak-Test Procedure (V3)

**Mandatory rule:** Perform the Dry Vacuum Test (Section 2) **every single time** the pressure hull has been opened, before the submarine touches water. Never skip it.

---

## 1. Pre-Seal O-Ring, Flange & Penetrator Inspection

1. **Remove and clean all 6 hull O-rings** (per end: 2x radial **AS568-150** Buna-N 70A, 1x face **AS568-148** Buna-N 70A) plus the vent-plug O-ring and all 7 M10 penetrator O-rings.
2. Wipe grooves and acrylic tube mating bores with a **lint-free microfiber cloth** (never paper towels). Inspect under bright light for scratches, nicks, or hairs.
3. Apply a **thin, uniform sheen of Molykote 111 silicone grease** to each O-ring — glossy, never globbed (excess grease traps grit).
4. **Verify WetLink penetrator cable match before torquing:**
   - 4x ApisQueen U2 Mini thruster cables (7.0 mm OD) -> **M10-7.5mm-HC** (BR-100870-175, 6.7-7.3 mm).
   - 1x Fathom ROV tether (7.6 mm OD) -> **M10-7.5mm-LC** (BR-100869-175, 7.2-7.8 mm).
   - Tighten each WetLink nut snug with the M10 bulkhead wrench (BR-100977-010) and 14 mm plug wrench (BR-100369-014).
5. Seat both locking flanges (BR-100647) fully into the 3-inch cast acrylic tube (BR-102649-240) and insert both locking cords completely. Bolt the aft 7xM10 aluminum end cap (BR-100949-007) and forward polycarbonate dome (BR-101059) evenly in a star pattern.
6. Verify the tether slack loop between the printed deck saddle and the aft penetrator has **zero tension** under a 5 kg hand pull on the tether.

---

## 2. Dry Vacuum Leak Test (Before Every Dive)

- **Equipment:** Blue Robotics Vacuum Plug (BR-101118) + hand vacuum pump with gauge.
- **Test pressure:** **10.0 inHg vacuum (-33.9 kPa)** — equivalent to **3.45 m** external water depth (86% of the 4.0 m rated operating limit).

| Step | Action | Pass Criterion |
|---|---|---|
| 1 | Ensure electronics are **OFF** and hull is at stable room temp (18-26 C, out of sunlight). | Stable temp |
| 2 | Remove M10 vent plug screw (BR-100783); thread Vacuum Plug (BR-101118) finger-tight until O-ring seats. | Snug, no cross-thread |
| 3 | Pump smoothly to **10.0 inHg** (do not exceed 15 inHg). | Gauge reads 10.0 inHg |
| 4 | Close isolation valve / clamp hose and start a **15-minute timer**. | Timer started |
| 5 | Read gauge at 5, 10, and 15 min. | **<= 0.5 inHg drop = PASS** (absolute max 1.0 inHg). > 1.0 inHg = **FAIL — DO NOT DIVE.** |
| 6 | Release vacuum slowly, remove vacuum plug, inspect and reinstall M10 vent plug screw firmly. | Vent plug seated |

---

## 3. Pinpointing a Leak (Low Positive-Pressure Soap-Bubble Test)

If the vacuum test loses > 1.0 inHg:
1. **NEVER exceed +5 psi (+34 kPa) positive internal pressure** — higher pressure can unseat the dome or end-cap locking flange.
2. Pressurize to **+3 to +4 psi** through the vacuum plug.
3. Brush 50/50 dish-soap-and-water over each WetLink cable seal, M10 bulkhead O-ring, blank penetrator, vent plug, and radial/face flange seams.
4. Growing bubbles pinpoint the exact leak. Depressurize, dry, clean/re-grease or re-seat, and **repeat Section 2 until it holds 10 inHg for 15 min with <= 0.5 inHg drop**.

---

## 4. First-Build Empty-Hull Dunk & 30-Minute Buoyancy Soak

1. **Waterproof exterior PLA prints first:** Apply **2 thin coats of Minwax Helmsman Spar Urethane** (or clear marine epoxy) to all exterior PLA parts and cure 24 h. Prevents ~181 g infill waterlogging.
2. **Empty-hull dunk test:** Remove electronics sled, tape 3 dry paper-towel strips inside the tube (front dome, middle low point, aft end cap), pass Section 2 vacuum test, submerge 0.5-1.0 m for **30 minutes** -> must stay bone dry with zero fogging.
3. **Reserve buoyancy & trim check (full assembled mass, prints soaked 30 min):** Measure upward lift in fresh water: **must be >= 150 g (target ~245 g; never < 50 g)**, resting trim **< 2 deg**, prompt self-righting from 30 deg roll.
4. Mark tether with bright tape at **4.0 m** from the sub (hard operating depth limit for 15 psi XPS foam).
