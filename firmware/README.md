# Firmware: RC Submarine V3

Complete, compiled ESP32 control firmware + Raspberry Pi Zero 2 W companion bridge + topside pilot CLI.

- **Controller:** ESP32 DevKit V1 (30-pin, ESP32-WROOM-32) + Raspberry Pi Zero 2 W
- **Wiring & pin map:** [docs/wiring_to_mcu_V3.png](../docs/wiring_to_mcu_V3.png)
- **Leak test & bring-up:** [docs/LEAK_TEST_PROCEDURE_V3.md](../docs/LEAK_TEST_PROCEDURE_V3.md), [docs/BRINGUP_CHECKLIST.md](../docs/BRINGUP_CHECKLIST.md)

## Files

| File | Role |
|---|---|
| `rc_sub_v3/rc_sub_v3.ino` | Complete ESP32 Arduino firmware (compiles cleanly with `esp32:esp32:esp32` core 4.0.0: 357 KB flash / 27%, 25.6 KB RAM / 7%) |
| `sub_config.h` | Exact GPIO map matching `wiring_to_mcu_V3.png`, ESC 50 Hz LEDC config, voltage divider, leak thresholds, PD gains |
| `sub_limits.h` | Pure-C++ physical & electrical safety limiter (12 A budget, 50% vertical cap, 15°–30° pitch fade/stop, 45/50 °C thermal, 9.9 V cutoff, 2 s watchdog) |
| `sub_protocol.h` | Framed ASCII + XOR CRC-8 command parser (`CMD`, `MODE`, `ARM`, `ESTOP`, `SURFACE`, `RESET_LEAK`, `PING`) and 10 Hz `TEL` formatter |
| `sub_control.h` | MPU-6050 complementary filter, 4-thruster mixer, STAB pitch/roll damping, dual-channel leak debouncer/latch, dual-link failover |
| `test_limits.cpp` | Host unit tests for `sub_limits.h` |
| `test_firmware_sim.cpp` | Host unit & 1-DOF heave/pitch physics simulation (dive, pitch control, tether-cut passive surfacing, leak latch, failover) |
| `pi_bridge.py` | Raspberry Pi Zero 2 W Ethernet UDP <-> ESP32 UART1 bridge + independent GPIO17 SOS leak monitor |
| `topside_pilot.py` | Topside laptop pilot CLI (works over Ethernet UDP or CP2102 backup tether serial at 57600 baud) |

## Build, test, and flash

```bash
# 1. Run host unit & closed-loop dive/surfacing simulation tests
gcc -x c++ -std=c++17 -fno-exceptions -fno-rtti -Wall -Wextra -o /tmp/test_limits firmware/test_limits.cpp -lm && /tmp/test_limits
gcc -x c++ -std=c++17 -fno-exceptions -fno-rtti -Wall -Wextra -o /tmp/test_fw_sim firmware/test_firmware_sim.cpp -lm && /tmp/test_fw_sim

# 2. Compile for ESP32 DevKit V1
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/rc_sub_v3

# 3. Flash ESP32 over USB-C (with battery disconnected!)
arduino-cli upload -p /dev/ttyUSB0 --fqbn esp32:esp32:esp32 firmware/rc_sub_v3

# 4. Run topside pilot over backup tether serial (or --mode udp over Ethernet)
python3 firmware/topside_pilot.py --mode serial --serial-dev /dev/ttyUSB0
```
