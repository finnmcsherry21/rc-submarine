// RC Submarine V3 - Complete ESP32 Control Firmware
// Target: ESP32 DevKit V1 (30-pin, ESP32-WROOM-32)
// Wiring: docs/wiring_to_mcu_V3.png
// Safety limits: firmware/sub_limits.h

#include <Arduino.h>
#include <Wire.h>
#include <esp_task_wdt.h>

#include "../sub_config.h"
#include "../sub_limits.h"
#include "../sub_protocol.h"
#include "../sub_control.h"

static sub_ctrl::Controller g_ctrl;
static HardwareSerial PiSerial(1);
static HardwareSerial BkSerial(2);

static const uint8_t ESC_PINS[4] = {
    sub_cfg::PIN_ESC_PH, sub_cfg::PIN_ESC_PV, sub_cfg::PIN_ESC_SH, sub_cfg::PIN_ESC_SV};

// Gyro startup bias (deg/s)
static float g_gx_bias = 0.0f, g_gy_bias = 0.0f, g_gz_bias = 0.0f;

// Battery voltage moving average buffer
static constexpr uint8_t VBAT_AVG_N = 16;
static float g_vbat_ring[VBAT_AVG_N];
static uint8_t g_vbat_idx = 0;
static bool g_vbat_primed = false;

// Line buffers for non-blocking serial parsing
struct LineReader {
  char buf[128];
  size_t len = 0;
  bool poll(Stream &s) {
    while (s.available() > 0) {
      int ch = s.read();
      if (ch < 0) break;
      if (ch == '\n' || ch == '\r') {
        if (len > 0) {
          buf[len] = '\0';
          len = 0;
          return true;
        }
      } else if (len + 1 < sizeof(buf)) {
        buf[len++] = static_cast<char>(ch);
      } else {
        len = 0;  // Overflow guard
      }
    }
    return false;
  }
};

static LineReader g_pi_rx, g_bk_rx, g_usb_rx;
static uint32_t g_last_loop_ms   = 0;
static uint32_t g_last_tel_ms    = 0;
static uint32_t g_last_leakb_ms  = 0;
static bool     g_leakb_raw      = false;

static void write_esc_us(uint8_t idx, uint16_t us) {
  if (idx >= 4) return;
  if (us < 1100) us = 1100;
  if (us > 1900) us = 1900;
  // 50 Hz = 20000 us period, 16-bit duty (0..65535)
  uint32_t duty = (static_cast<uint32_t>(us) * 65535UL) / 20000UL;
  ledcWrite(ESC_PINS[idx], duty);
}

static bool mpu6050_init() {
  Wire.begin(sub_cfg::PIN_IMU_SDA, sub_cfg::PIN_IMU_SCL, sub_cfg::I2C_FREQ_HZ);
  Wire.setTimeOut(20);
  // Wake from sleep (PWR_MGMT_1 = 0x6B -> 0x00)
  Wire.beginTransmission(sub_cfg::MPU6050_ADDR);
  Wire.write(0x6B);
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) return false;
  // DLPF 44 Hz (CONFIG = 0x1A -> 0x03)
  Wire.beginTransmission(sub_cfg::MPU6050_ADDR);
  Wire.write(0x1A);
  Wire.write(0x03);
  Wire.endTransmission();
  // Gyro +-250 deg/s (GYRO_CONFIG = 0x1B -> 0x00), Accel +-2 g (ACCEL_CONFIG = 0x1C -> 0x00)
  Wire.beginTransmission(sub_cfg::MPU6050_ADDR);
  Wire.write(0x1B);
  Wire.write(0x00);
  Wire.endTransmission();
  Wire.beginTransmission(sub_cfg::MPU6050_ADDR);
  Wire.write(0x1C);
  Wire.write(0x00);
  Wire.endTransmission();
  return true;
}

static bool mpu6050_read(sub_ctrl::ImuSample &s) {
  s.ok = false;
  Wire.beginTransmission(sub_cfg::MPU6050_ADDR);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(static_cast<int>(sub_cfg::MPU6050_ADDR), 14, true) != 14) return false;

  auto rd16 = []() -> int16_t {
    uint8_t hi = Wire.read();
    uint8_t lo = Wire.read();
    return static_cast<int16_t>((static_cast<uint16_t>(hi) << 8) | lo);
  };
  int16_t ax = rd16(), ay = rd16(), az = rd16();
  int16_t temp = rd16();
  int16_t gx = rd16(), gy = rd16(), gz = rd16();

  s.ax_g   = static_cast<float>(ax) / 16384.0f;
  s.ay_g   = static_cast<float>(ay) / 16384.0f;
  s.az_g   = static_cast<float>(az) / 16384.0f;
  s.temp_c = static_cast<float>(temp) / 340.0f + 36.53f;
  s.gx_dps = static_cast<float>(gx) / 131.0f - g_gx_bias;
  s.gy_dps = static_cast<float>(gy) / 131.0f - g_gy_bias;
  s.gz_dps = static_cast<float>(gz) / 131.0f - g_gz_bias;
  s.ok     = true;
  return true;
}

static float read_vbat_v() {
  uint32_t mv = analogReadMilliVolts(sub_cfg::PIN_VBAT_ADC);
  float v = (static_cast<float>(mv) * 0.001f) * sub_cfg::VBAT_DIVIDER_RATIO + sub_cfg::VBAT_DIODE_DROP_V;
  if (!g_vbat_primed) {
    for (uint8_t i = 0; i < VBAT_AVG_N; ++i) g_vbat_ring[i] = v;
    g_vbat_primed = true;
    return v;
  }
  g_vbat_ring[g_vbat_idx] = v;
  g_vbat_idx = (g_vbat_idx + 1) % VBAT_AVG_N;
  float sum = 0.0f;
  for (uint8_t i = 0; i < VBAT_AVG_N; ++i) sum += g_vbat_ring[i];
  return sum / static_cast<float>(VBAT_AVG_N);
}

static bool poll_leak_b() {
  digitalWrite(sub_cfg::PIN_LEAK_B_DRIVE, HIGH);
  delayMicroseconds(1500);  // 1.5 ms pulse (< 0.6% duty cycle at 4 Hz -> no probe electrolysis)
  uint32_t mv = analogReadMilliVolts(sub_cfg::PIN_LEAK_B_SENSE);
  digitalWrite(sub_cfg::PIN_LEAK_B_DRIVE, LOW);
  return mv >= sub_cfg::LEAK_B_THRESH_MV;
}

void setup() {
  // 1. Immediately attach ESC PWM outputs at 1500 us neutral before anything else
  for (uint8_t i = 0; i < 4; ++i) {
    ledcAttach(ESC_PINS[i], sub_cfg::ESC_PWM_FREQ_HZ, sub_cfg::ESC_PWM_RES_BITS);
    write_esc_us(i, 1500);
  }

  // 2. Configure leak & ADC pins
  pinMode(sub_cfg::PIN_LEAK_SOS, INPUT);
  pinMode(sub_cfg::PIN_LEAK_B_DRIVE, OUTPUT);
  digitalWrite(sub_cfg::PIN_LEAK_B_DRIVE, LOW);
  analogReadResolution(12);
  analogSetPinAttenuation(sub_cfg::PIN_VBAT_ADC, ADC_11db);
  analogSetPinAttenuation(sub_cfg::PIN_LEAK_B_SENSE, ADC_11db);

  // 3. Serial links: USB debug, Pi UART1, Backup tether UART2
  Serial.begin(115200);
  PiSerial.begin(sub_cfg::PI_BAUD, SERIAL_8N1, sub_cfg::PIN_PI_RX, sub_cfg::PIN_PI_TX);
  BkSerial.begin(sub_cfg::BK_BAUD, SERIAL_8N1, sub_cfg::PIN_BK_RX, sub_cfg::PIN_BK_TX);

  // 4. Initialize IMU & calibrate stationary gyro bias (50 samples = ~100 ms)
  if (mpu6050_init()) {
    float sx = 0, sy = 0, sz = 0;
    int good = 0;
    sub_ctrl::ImuSample tmp{};
    for (int i = 0; i < 50; ++i) {
      if (mpu6050_read(tmp)) {
        sx += tmp.gx_dps;
        sy += tmp.gy_dps;
        sz += tmp.gz_dps;
        ++good;
      }
      delay(2);
    }
    if (good > 10) {
      g_gx_bias = sx / good;
      g_gy_bias = sy / good;
      g_gz_bias = sz / good;
    }
  }

  // 5. Enable hardware Task Watchdog (3 s) so a hang resets cleanly to neutral ESCs
  esp_task_wdt_config_t wdt_cfg{};
  wdt_cfg.timeout_ms     = sub_cfg::WDT_TIMEOUT_S * 1000UL;
  wdt_cfg.idle_core_mask = 0;
  wdt_cfg.trigger_panic  = true;
  esp_task_wdt_reconfigure(&wdt_cfg);
  esp_task_wdt_add(nullptr);

  g_last_loop_ms  = millis();
  g_last_tel_ms   = g_last_loop_ms;
  g_last_leakb_ms = g_last_loop_ms;

  Serial.println("BOOT,RC_SUB_V3,READY,DISARMED");
  PiSerial.println("BOOT,RC_SUB_V3,READY,DISARMED");
  BkSerial.println("BOOT,RC_SUB_V3,READY,DISARMED");
}

void loop() {
  esp_task_wdt_reset();
  uint32_t now = millis();

  // Poll all three command channels non-blocking
  sub_proto::Command cmd{};
  if (g_bk_rx.poll(BkSerial) && sub_proto::parse_line(g_bk_rx.buf, cmd)) {
    g_ctrl.ingest_command(cmd, sub_proto::LinkSrc::BACKUP, now);
  }
  if (g_pi_rx.poll(PiSerial) && sub_proto::parse_line(g_pi_rx.buf, cmd)) {
    g_ctrl.ingest_command(cmd, sub_proto::LinkSrc::PI_UART, now);
  }
  if (g_usb_rx.poll(Serial) && sub_proto::parse_line(g_usb_rx.buf, cmd)) {
    g_ctrl.ingest_command(cmd, sub_proto::LinkSrc::USB, now);
  }

  // Pulsed Leak B measurement every 250 ms
  if (now - g_last_leakb_ms >= sub_cfg::LEAK_B_PERIOD_MS) {
    g_last_leakb_ms = now;
    g_leakb_raw = poll_leak_b();
  }

  // 100 Hz control & safety step
  if (now - g_last_loop_ms >= sub_cfg::LOOP_PERIOD_MS) {
    float dt = static_cast<float>(now - g_last_loop_ms) * 0.001f;
    g_last_loop_ms = now;

    sub_ctrl::Sensors sens{};
    mpu6050_read(sens.imu);
    sens.vbat_v     = read_vbat_v();
    sens.leak_a_raw = (digitalRead(sub_cfg::PIN_LEAK_SOS) == HIGH);
    sens.leak_b_raw = g_leakb_raw;

    sub_proto::Telemetry tel{};
    g_ctrl.step(sens, now, dt, tel);

    for (uint8_t i = 0; i < 4; ++i) {
      write_esc_us(i, tel.esc_us[i]);
    }

    // 10 Hz telemetry (or immediate alarm burst on leak)
    if (now - g_last_tel_ms >= sub_cfg::TEL_PERIOD_MS) {
      g_last_tel_ms = now;
      char line[160];
      if (sub_proto::format_telemetry(line, sizeof(line), tel) > 0) {
        PiSerial.print(line);
        BkSerial.print(line);
        Serial.print(line);
      }
      if (tel.leak_a || tel.leak_b) {
        const char *alarm = "ALARM,LEAK,SURFACE_NOW\n";
        PiSerial.print(alarm);
        BkSerial.print(alarm);
        Serial.print(alarm);
      }
    }
  }
}
