# RC Submarine V3

Tethered 4-thruster ROV / RC submarine built around a Blue Robotics 3-inch cast acrylic pressure hull (rated to 4 m operating depth, set by 15 psi XPS buoyancy foam; hull itself buckles at 102 m worst-case creep), dual-link control (Ethernet via Raspberry Pi Zero 2 W + direct backup tether serial to ESP32), dual leak detection, and passive positive-buoyancy failsafe surfacing.

## What changed in V3 (Confidence Pass: 40% -> 84%)

- **Complete compiled ESP32 firmware (`firmware/rc_sub_v3/rc_sub_v3.ino`)** + Pi bridge (`pi_bridge.py`) + topside pilot (`topside_pilot.py`): 50 Hz LEDC ESC PWM, MPU-6050 complementary filter & STAB pitch damping, dual-channel leak detection (SOS board + pulsed bare probes), dual-link failover, 3 s hardware Task WDT, 2 s link watchdog, 12 A current cap, 45/50 C thermal protection, 9.9 V battery cutoff. Compiles cleanly for `esp32:esp32:esp32` (357 KB flash / 27%, 25.6 KB RAM / 7%).
- **Critical sealing BOM fix:** Changed the Fathom ROV tether (7.6 mm OD) penetrator from `M10-7.5mm-HC` (max 7.3 mm — 0.3 mm undersize!) to `M10-7.5mm-LC` (`BR-100869-175`, 7.2-7.8 mm), while keeping 4x `M10-7.5mm-HC` for the 7.0 mm ApisQueen U2 Mini thruster cables.
- **Parker ORD 5700 O-ring gland verification:** Verified Blue Robotics 3-inch Locking Flange double radial O-rings (`2x AS568-150`, 18.7% squeeze, 71.1% fill) and face O-rings (`AS568-148`, 24.4% squeeze, 76.5% fill).
- **Reserve buoyancy & waterproofing fix:** Added 2-coat Minwax Helmsman Spar Urethane waterproofing for exterior PLA prints, keeping soaked reserve buoyancy at ~245 g (vs 97 g unsealed) and passive surfacing from 3.4 m in 16.8 s on tether cut.
- **Full Mechanical Engineering Review (`docs/ANALYSIS_V3.md`):** 27/27 checks PASS (stress XY/Z, 2-mesh FEA, deflection, buckling, WC & RSS tolerance stacks, fatigue, creep, bolt-in-PLA bearing & insert pullout, thermal, modal, electrical, kinematics, closed-loop failsafe sim, quantitative FMEA with max RPN reduced from 720 -> 40).
- **Dry Vacuum / Positive-Pressure Leak-Test Procedure (`docs/LEAK_TEST_PROCEDURE_V3.md`):** Step-by-step 10 inHg 15-minute vacuum test, +3-4 psi soap-bubble leak isolation, empty-hull 30 min dunk, and buoyancy soak verification.

## Key Deliverables

| Artifact | Path |
|---|---|
| CAD Assembly & Parts | `CAD/RC_Submarine_Assembly_V2.step`, `CAD/Parts/P_*_V2.step` |
| Print 3MFs (Bambu P2S, PLA, 0.4 mm) | `CAD/RC_Submarine_Plate01..05_P2S_PLA_0.4_V2.3mf` |
| BOM (Buy-first, inventory-checked) | `CAD/BOM_V3.csv` and `CAD/BOM_unified.csv` (50 Buy items = $1,319.32; 26 Have items) |
| 2D Photo Wiring Diagram (96 wires, PASS) | `docs/wiring_to_mcu_V3.png` / `.pdf` |
| ESP32 Firmware + Pi/Topside | `firmware/rc_sub_v3/rc_sub_v3.ino`, `firmware/pi_bridge.py`, `firmware/topside_pilot.py` |
| Engineering Analysis & FMEA | `docs/ANALYSIS_V3.md`, `analysis/engineering_analysis_v3.py` |
| Leak Test & Bring-Up | `docs/LEAK_TEST_PROCEDURE_V3.md`, `docs/BRINGUP_CHECKLIST.md` |
| IKEA-Style Assembly Guide | `docs/assembly_guide.pdf` |
| Completion Gate | `docs/COMPLETION_GATE.md` (all 4 gates PASS) |
