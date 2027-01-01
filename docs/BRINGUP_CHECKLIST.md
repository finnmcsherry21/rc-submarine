# Bring-Up Checklist (V3): RC Submarine

Follow in exact order. **Never run thrusters dry** and **never keep the sealed hull powered on the dry bench for more than 10 minutes** (keep in shade; open hull for longer bench work).

## Phase 1 - Fit, Waterproofing & Dry Mechanical Checks
1. Print `P_fit_coupon_V2` first on Bambu P2S (PLA, 0.4 mm nozzle) and verify M2/M3/M4 clearances and 4.20 mm M3 heat-set insert holes.
2. Print Plates 01-05 (`CAD/RC_Submarine_Plate01..05_P2S_PLA_0.4_V2.3mf`). Seal all **exterior** PLA parts with 2 coats of Helmsman Spar Urethane (24 h cure).
3. Install all 53 brass heat-set inserts (~225 C iron). Assemble frame, clamp rings with 1 mm silicone pads, 2x 200 g captive keel weights (DIN 985 nyloc nuts), and tether saddle.
4. Perform **5 kg hand pull test** on tether at saddle: confirm slack loop to aft penetrator stays completely slack.

## Phase 2 - First Power-On Electrical Checks (Sled Out of Hull, Thrusters Unplugged)
1. Check all 96 wires against `docs/wiring_to_mcu_V3.png`. Confirm fuses F1 (15 A), F2 (3 A), F3 (3 A) and SB560 diodes D1/D2 polarity.
2. **Adjust Buck A and Buck B BEFORE plugging in Pi or ESP32:** power 3S pack, probe **TP3 (Buck A OUT+)** and **TP4 (Buck B OUT+)**, trim both to **5.00 V +/- 0.05 V**.
3. Power off, connect ESP32 and Pi Zero 2 W, power on. Verify **TP1 (VBAT)** = 10.5-12.6 V, **TP3 = 5.0 V**, **TP4 = 5.0 V**.

## Phase 3 - Firmware Flash & Sensor/Failsafe Verification (Bench Mode)
1. Disconnect battery, connect USB-C to ESP32, flash V3 firmware: `arduino-cli upload -p /dev/ttyUSB0 --fqbn esp32:esp32:esp32 firmware/rc_sub_v3`.
2. Connect via `python3 firmware/topside_pilot.py --mode serial --serial-dev /dev/ttyUSB0` and send `MODE,BENCH`.
3. Verify 10 Hz `TEL` telemetry: `vbat` within +/-0.15 V of multimeter, `tempC` 20-30 C, `pitch`/`roll` respond to tilt, `leakA=0, leakB=0`, ESCs locked at `1500` us.
4. Test Leak Channel A (wet finger across SOS probe) -> verify `leakA=1` and `ALARM,LEAK,SURFACE_NOW`. Dry and send `RESET_LEAK`.
5. Test Leak Channel B (wet cloth across bare middle probes) -> verify `leakB=1` latches within 1 s. Dry and send `RESET_LEAK`.
6. Test Dual-Link Failover: drive via Pi Ethernet (`pi_bridge.py` + `--mode udp`), unplug Ethernet -> confirm CP2102 backup tether serial takes control; unplug both -> confirm `LINK` fault and `1500` us neutral within **2.0 s**.

## Phase 4 - Mandatory Leak Testing & First Wet Dive
1. Complete Sections 1-4 of `docs/LEAK_TEST_PROCEDURE_V3.md` (10 inHg vacuum for 15 min, <= 0.5 inHg drop; empty-hull 30 min dunk; >= 150 g soaked reserve buoyancy; 4.0 m tether tape mark).
2. First powered pool test: verify ESC arming beeps, gentle thrust direction on all 4 thrusters in `STAB` mode, and test `ESTOP` / `SURFACE` passive float-up from 1 m depth before diving to 4 m.
