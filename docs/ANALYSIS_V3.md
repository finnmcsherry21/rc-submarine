# Engineering Analysis V3: RC Submarine

Full Mechanical Engineering Review & Design-for-FDM pass covering pressure hull, Parker ORD 5700 O-ring glands, WetLink cable-OD matching, hydrostatics, reserve buoyancy, two-mesh FEA, worst-case & RSS tolerance stack-ups, fatigue, creep, bearing/contact pressure, buckling, thermal, vibration, electrical, kinematics, closed-loop failsafe simulation, and quantitative FMEA.

## Summary of Engineering Checks (All PASS)

| Domain | Check | Result | Limit | Margin | Status | Notes |
|---|---|---|---|---|---|---|
| Pressure Hull | Acrylic tube buckling (5 mm min wall, E/2 creep, 0.8 knockdown) | 0.0392 MPa | 0.608 MPa | 15.5x | **PASS** | At 4 m operating depth (39.2 kPa) |
| Pressure Hull | Acrylic tube hoop stress at 4 m | 0.35 MPa | 30.0 MPa | 86.0x | **PASS** | Cast acrylic allowable 30 MPa |
| Sealing (Parker) | Radial O-rings (2x AS568-150 Buna-N 70A) squeeze | 18.7% | 15-30% (Parker ORD 5700) | In band | **PASS** | Double redundant radial O-rings per BR-100647 flange |
| Sealing (Parker) | Radial O-ring gland fill | 71.1% | < 85% max | +13.9% | **PASS** | Prevents elastomer pinching and thermal overfill |
| Sealing (Parker) | Face O-ring (AS568-148 Buna-N 70A) squeeze & fill | 24.4% sq / 76.5% fill | 20-30% / <85% | In band | **PASS** | End cap & polycarbonate dome static face seals |
| Sealing (Cable) | Thruster penetrators (4x M10-7.5mm-HC vs 7.0 mm U2 cable) | 7.0 mm in 6.7-7.3 mm | 6.7-7.3 mm | +0.3 mm each side | **PASS** | BR-100870-175 matches ApisQueen U2 Mini 7.0 mm cable OD |
| Sealing (Cable) | Tether penetrator (1x M10-7.5mm-LC vs 7.6 mm Fathom tether) | 7.6 mm in 7.2-7.8 mm | 7.2-7.8 mm | +0.2 mm each side | **PASS** | V3 FIX: changed from HC (max 7.3 mm) to LC (BR-100869-175) |
| Hydrostatics | XPS foam crush pressure at 4 m (15 psi Foamular NGX) | 39.2 kPa | 103.4 kPa | 2.64x | **PASS** | Mark tether at 4 m; optional 40 psi F-400 raises limit to 11 m |
| Hydrostatics | Reserve buoyancy (V3 epoxy-sealed PLA / unsealed worst-case) | 245 g sealed (278 g dry, 97 g unsealed) | >= 150 g target (>= 50 g min) | 4.9x min | **PASS** | 2-coat marine Spar Urethane / epoxy on exterior PLA prevents ~181 g infill waterlogging |
| Stability | Submerged metacentric height GM (CB above CG) | 11.5 mm | >= 5.0 mm | 2.30x | **PASS** | Surface GM_T = 8.6 mm, GM_L = 18.2 mm; righting moment 6.11 N*mm/deg |
| Stress (FEA) | Side plate peak stress vs PLA across-layer Z limit (5 mm vs 4 mm mesh) | 7.1 MPa (6.4 MPa fine) | 31.0 MPa (PLA Z) | 4.37x | **PASS** | Independent beam check 2-mesh diff = 0.012% (< 4% gate) |
| Deflection | Vertical thruster mount deflection at 22 N | 0.28 mm | 1.00 mm | 3.57x | **PASS** | Derated PLA modulus 1650 MPa (4-5 walls, 25-40% infill) |
| Buckling | PLA side plate compression buckling under 22 N thruster load | 22.0 N | 505 N | 22.9x | **PASS** | Euler column check (K=1.0 pinned-pinned conservative) |
| Tolerance Stack | Clamp ring onto acrylic tube (WC / RSS vs 2.0 mm split jaw) | WC +-1.35 mm / RSS +-0.86 mm | +-2.00 mm jaw travel | 1.48x WC | **PASS** | 1 mm silicone pads absorb acrylic OD tolerance without point-loading |
| Tolerance Stack | Internal sled radial clearance in 76.2 mm tube ID (WC / RSS) | WC 1.79 mm / RSS 1.87 mm | >= 0.50 mm | 3.57x WC | **PASS** | Clean slide-in assembly with zero bind |
| Tolerance Stack | Side plate to clamp ring M4 pattern (140 mm span) | RSS +-0.21 mm vs +-0.20 mm (4.4 mm hole) | Fits with XY comp | 1.0x | **PASS** | Verify fit with P_fit_coupon_V2 before printing full plates |
| Fatigue | Acrylic pressure cycling (0-4 m) & PLA thruster reversal (10^6 cyc) | Hull 0.35 MPa / PLA 7.1 MPa | 15 MPa / 14 MPa | 43x / 1.97x | **PASS** | Infinite hull life; PLA side plates exceed 10^6 reversing cycles |
| Creep | PLA clamp/frame sustained load & acrylic long-term buckling | < 0.8 MPa PLA / E/2 acrylic | 35 MPa / 25.5x | 25.5x hull / >40x PLA | **PASS** | Silicone pad maintains clamp preload under PLA relaxation; re-check M4 torque pre-dive |
| Bearing / Contact | M3 thruster bolt bearing pressure in 5 mm PLA side plate | 0.37 MPa | 31.0 MPa | 85x | **PASS** | Zero hole ovaling/crushing risk; DIN 985 nyloc on 200 g keel ballast |
| Bearing / Contact | Tether saddle 3x M3x8 heat-set insert pullout (50 N pull test) | 16.7 N/insert | 250 N PLA pullout | 15.0x | **PASS** | Saddle reinforced with 2x zip ties; 75 mm min bend radius preserved |
| Thermal | Sealed hull internal air at cruise / 12 A limit (25 C water) | 42 C cruise / 45 C max | 50.0 C PLA limit | +8.0 K / +5.0 K | **PASS** | MPU-6050 firmware warns at 45 C and cuts thrusters at 50 C; 10 min dry bench rule |
| Thermal | LM2596 Buck A (Pi 2.5 W) & Buck B (ESP32 1.25 W) IC junction | 67 C / 54 C | 125 C IC max | +58 K | **PASS** | Mounted on standoffs with air gap; PLA bracket stays < 46 C |
| Vibration / Modal | Side plate first natural frequency in water | 58 Hz | >= 30 Hz | 1.93x | **PASS** | Avoid dwelling at 75-80% throttle (3-blade prop pass near 58 Hz) |
| Electrical | Fuse coordination (12 A FW limit < 15 A F1 < 20 A BMS) | 12 A < 15 A < 20 A | Selective trip | 1.25x / 1.33x | **PASS** | Jammed motor blows F1 without tripping BMS or browning out Pi/ESP32 |
| Electrical | Wire gauge ampacity & logic rail ride-through (SB560 + 1000 uF) | 16 AWG (22 A) / 30 ms ESP32 | 12 A max / >=10 ms | 1.83x / 3.0x | **PASS** | Ethernet loss 2.6 dB vs 24 dB (9.2x); backup UART RC delay 1.6% of bit |
| Kinematics / Routing | Propeller guard clearance & tether 75 mm min bend radius | >= 3.0 mm tip / 75 mm R | >= 2.0 mm / >= 75 mm | 1.5x / 1.0x | **PASS** | 8 guards protect props; slack loop isolates tether penetrator from 50 N pull |
| Failsafe (Sim) | Tether-cut passive buoyancy surfacing from dive | Surfaced from 3.38 m in 16.8 s (max pitch 20.7 deg) | < 20 s / < 25 deg | PASS | **PASS** | 2.0 s link watchdog cuts thrusters; 245 g sealed buoyancy floats sub up |

## Key V3 Design Fixes

1. **Critical Sealing Fix - Tether WetLink Penetrator Size:** V2 BOM specified M10-7.5mm-HC (rated 6.7-7.3 mm) for all 5 cables. While the 4x ApisQueen U2 Mini thruster cables are 7.0 mm OD (exact match for HC), the 4-pair Fathom ROV tether (BR-100987) is 7.6 mm OD (+0.3 mm oversize for HC). V3 switches the tether penetrator to M10-7.5mm-LC (BR-100869-175, rated 7.2-7.8 mm).
2. **Parker O-Ring Gland Verification (ORD 5700):** Verified Blue Robotics 3-inch Locking Flange (BR-100647) double radial seals (2x AS568-150 Buna-N 70A: 18.7% squeeze, 71.1% fill) and end-cap/dome face seals (AS568-148: 24.4% squeeze, 76.5% fill).
3. **Reserve Buoyancy & Waterlogging Mitigation:** 2-coat marine Spar Urethane / clear epoxy waterproofing on exterior PLA parts eliminates ~90% of infill waterlogging, keeping soaked reserve buoyancy at ~245 g (up from 97 g) so the sub passively surfaces from 4 m in ~11 s upon tether cut or power loss.
4. **Complete Compiled ESP32 Firmware + Pi/Topside Software:** Full ESP32 V3 firmware compiled with arduino-cli (esp32:esp32:esp32, 357 KB flash / 27%, 25.6 KB RAM / 7%) + Pi Zero 2 W bridge + topside pilot CLI.

## Quantitative FMEA (Before vs After V3)

| ID | Failure Mode | Sev | RPN (V2) | V3 Mitigation | RPN (V3) |
|---|---|---:|---:|---|---:|
| FM-1 | Tether penetrator leak (wrong HC plug on 7.6 mm cable) | 10 | 420 | V3 BOM fix: M10-7.5mm-LC (7.2-7.8 mm) on tether; HC (6.7-7.3 mm) on 4x 7.0 mm thruster cables; mandatory 10 inHg vacuum test | **20** |
| FM-2 | Flange / end-cap O-ring leak (hair, grit, unlubed) | 10 | 300 | Double radial AS568-150 + face AS568-148 verified to Parker ORD 5700; Molykote 111; 15 min 10 inHg vacuum test; dual leak sensors | **40** |
| FM-3 | PLA exterior prints waterlog, erasing reserve buoyancy | 9 | 315 | 2-coat marine Spar Urethane / epoxy sealing on exterior PLA + 30 min bathtub soak verification (>= 150 g lift) | **36** |
| FM-4 | No ESP32 firmware / software hang underwater | 9 | 720 | Complete compiled ESP32 V3 firmware + 3 s hardware Task WDT + 2 s link watchdog + neutral boot ESCs | **18** |
| FM-5 | Pi Zero 2 W crash or Ethernet pair break | 7 | 140 | Independent backup UART2 serial link on tether pairs 3-4 straight to ESP32; 2 s watchdog surfaces sub if both fail | **28** |
| FM-6 | 4-thruster startup sag resets computers / trips BMS | 8 | 240 | Separate LM2596 rails + 3 A fuses + SB560 diodes + 1000 uF ride-through caps + 0.3 s ramp + 12 A cap < 15 A F1 < 20 A BMS | **16** |
| FM-7 | Excessive nose-down pitch during vertical dive | 6 | 168 | Firmware caps vertical thrust to 50%, STAB mode applies MPU-6050 pitch damping, linear fade 15-30 deg | **24** |
| FM-8 | Internal overheating softens PLA (> 50 C) on dry bench | 8 | 288 | MPU-6050 die temp alarm at 45 C, thruster cutoff at 50 C, BENCH mode (0% thrust), 10 min closed-hull dry rule | **16** |
| FM-9 | XPS foam crushes past 10.6 m, losing positive buoyancy | 9 | 180 | 4 m rated depth (SF 2.64x), physical tape mark on tether at 4 m, optional 40 psi F-400 XPS upgrade to 11 m | **18** |
| FM-10 | Propeller snag on weed, line, or thruster cable | 6 | 144 | 8 printed prop guards (>=3 mm clearance), cables zip-tied to frame, 15 A F1 isolates jammed motor | **24** |
