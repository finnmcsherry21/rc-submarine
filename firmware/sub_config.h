#pragma once
#include <stdint.h>

// RC Submarine V3 hardware configuration
// Pin map matches docs/wiring_to_mcu_V3.png and docs/WIRING_AND_INTERFERENCE.md exactly.
namespace sub_cfg {

// Thruster ESC PWM outputs (Blue Robotics Basic ESC R3: 50 Hz, 1100-1900 us, 1500 us neutral)
constexpr uint8_t PIN_ESC_PH = 25;  // Port Horizontal   (ESP32 D25)
constexpr uint8_t PIN_ESC_PV = 26;  // Port Vertical     (ESP32 D26)
constexpr uint8_t PIN_ESC_SH = 27;  // Starboard Horiz   (ESP32 D27)
constexpr uint8_t PIN_ESC_SV = 14;  // Starboard Vert    (ESP32 D14)

constexpr uint32_t ESC_PWM_FREQ_HZ  = 50;
constexpr uint8_t  ESC_PWM_RES_BITS = 16;  // 20000 us / 65536 = 0.305 us per count

// Primary link: Raspberry Pi Zero 2 W (UART1, 3.3 V logic)
constexpr uint8_t  PIN_PI_RX   = 34;       // ESP32 D34 (input-only) <- Pi Pin 8 (TXD)
constexpr uint8_t  PIN_PI_TX   = 32;       // ESP32 D32              -> Pi Pin 10 (RXD)
constexpr uint32_t PI_BAUD     = 115200;

// Backup link: Direct tether pairs 3 & 4 via 470 ohm series resistors (UART2)
constexpr uint8_t  PIN_BK_RX   = 16;       // ESP32 D16 (RX2) <- Tether Pair 4
constexpr uint8_t  PIN_BK_TX   = 17;       // ESP32 D17 (TX2) -> Tether Pair 3
constexpr uint32_t BK_BAUD     = 57600;

// IMU: GY-521 MPU-6050 (I2C, 3.3 V)
constexpr uint8_t  PIN_IMU_SCL = 13;       // ESP32 D13
constexpr uint8_t  PIN_IMU_SDA = 33;       // ESP32 D33
constexpr uint8_t  MPU6050_ADDR = 0x68;
constexpr uint32_t I2C_FREQ_HZ  = 400000;

// Leak Channel A: Blue Robotics SOS Leak Sensor (active HIGH 3.3 V when wet)
constexpr uint8_t  PIN_LEAK_SOS = 35;      // ESP32 D35 (input-only; SOS board drives push-pull)

// Leak Channel B: Bare tinned probes at tube low point (pulsed drive to prevent electrolysis)
constexpr uint8_t  PIN_LEAK_B_DRIVE = 4;   // ESP32 D4  (pulsed HIGH 2 ms every 250 ms)
constexpr uint8_t  PIN_LEAK_B_SENSE = 39;  // ESP32 VN  (ADC1_CH3, input-only)
constexpr uint16_t LEAK_B_THRESH_MV = 300; // > 300 mV during drive pulse indicates water bridge
constexpr uint32_t LEAK_B_PERIOD_MS = 250;
constexpr uint8_t  LEAK_DEBOUNCE_COUNT = 3;

// Battery voltage sense: 100k / 22k divider on GPIO 36 (VP, ADC1_CH0)
constexpr uint8_t  PIN_VBAT_ADC = 36;      // ESP32 VP (ADC1_CH0)
constexpr float    VBAT_DIVIDER_RATIO = (100.0f + 22.0f) / 22.0f;  // 5.5454545
constexpr float    VBAT_DIODE_DROP_V  = 0.35f;  // SB560 D1 forward drop (tapped at Buck A IN+)
constexpr float    VBAT_VALID_MIN_V   = 6.0f;
constexpr float    VBAT_VALID_MAX_V   = 15.0f;

// Control loop & watchdog timings
constexpr uint32_t LOOP_PERIOD_MS     = 10;    // 100 Hz control loop
constexpr uint32_t TEL_PERIOD_MS      = 100;   // 10 Hz telemetry (5 Hz alarm burst on leak)
constexpr uint32_t WDT_TIMEOUT_S      = 3;     // ESP32 hardware Task WDT

// Pitch stabilization PD gains (STAB mode, counteracts 22.2 mm vertical-thruster arm)
constexpr float    PITCH_KP           = 0.018f; // cmd per deg pitch error
constexpr float    PITCH_KD           = 0.004f; // cmd per deg/s pitch rate
constexpr float    PITCH_FF_HEAVE     = 0.12f;  // surge trim feedforward per unit heave
constexpr float    ROLL_KD            = 0.005f; // differential vertical damping per deg/s roll rate

}  // namespace sub_cfg
