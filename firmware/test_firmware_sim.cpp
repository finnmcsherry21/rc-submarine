#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "sub_control.h"

static void run_protocol_tests() {
  sub_proto::Command c{};
  assert(sub_proto::parse_line("CMD,0.5,-0.2,-0.4,0.0,1", c));
  assert(c.valid && fabsf(c.surge - 0.5f) < 1e-4f && fabsf(c.yaw + 0.2f) < 1e-4f && c.arm_req);

  // Valid CRC frame
  const char *body = "CMD,0.0,0.0,0.0,0.0,1";
  uint8_t crc = sub_proto::calc_xor_crc(body, strlen(body));
  char framed[64];
  snprintf(framed, sizeof(framed), "%s*%02X\n", body, crc);
  assert(sub_proto::parse_line(framed, c) && c.valid && c.arm_req);

  // Corrupted CRC must be rejected
  snprintf(framed, sizeof(framed), "%s*%02X\n", body, static_cast<uint8_t>(crc ^ 0xFF));
  assert(!sub_proto::parse_line(framed, c));

  // ESTOP & MODE
  assert(sub_proto::parse_line("ESTOP", c) && c.estop && !c.arm_req);
  assert(sub_proto::parse_line("MODE,BENCH", c) && c.mode_set && c.mode == sub_proto::Mode::BENCH);
  printf("[PASS] protocol & CRC-8 tests\n");
}

static void run_safety_and_failover_tests() {
  sub_ctrl::Controller ctrl{};
  sub_ctrl::Sensors sens{};
  sens.imu.ok = true;
  sens.imu.az_g = 1.0f;
  sens.imu.temp_c = 32.0f;
  sens.vbat_v = 11.8f;
  sub_proto::Telemetry tel{};

  // 1. Disarmed on startup before any link
  ctrl.step(sens, 100, 0.01f, tel);
  assert(!tel.armed && tel.esc_us[0] == 1500 && (tel.faults & sub::LINK));

  // 2. Refuse to arm with non-zero stick
  sub_proto::Command c{};
  sub_proto::parse_line("CMD,0.5,0.0,0.0,0.0,1", c);
  ctrl.ingest_command(c, sub_proto::LinkSrc::PI_UART, 200);
  ctrl.step(sens, 210, 0.01f, tel);
  assert(!tel.armed && tel.esc_us[0] == 1500);

  // 3. Arm cleanly at neutral
  sub_proto::parse_line("CMD,0.0,0.0,0.0,0.0,1", c);
  ctrl.ingest_command(c, sub_proto::LinkSrc::PI_UART, 250);
  ctrl.step(sens, 260, 0.01f, tel);
  assert(tel.armed && tel.faults == sub::OK);

  // 4. Drive forward, then simulate Pi link loss -> Backup tether takes over!
  sub_proto::parse_line("CMD,0.6,0.0,-0.4,0.0,1", c);
  ctrl.ingest_command(c, sub_proto::LinkSrc::PI_UART, 300);
  for (int i = 0; i < 40; ++i) ctrl.step(sens, 310 + i * 10, 0.01f, tel);
  assert(tel.armed && tel.esc_us[0] > 1650 && tel.link == sub_proto::LinkSrc::PI_UART);

  // Backup serial sends neutral at t = 1800 ms (before 2000 ms timeout)
  sub_proto::parse_line("CMD,0.2,0.0,0.0,0.0,1", c);
  ctrl.ingest_command(c, sub_proto::LinkSrc::BACKUP, 1800);
  ctrl.step(sens, 2500, 0.01f, tel);  // Pi timed out (>2000 ms), Backup still alive!
  assert(tel.armed && tel.link == sub_proto::LinkSrc::BACKUP);

  // 5. Both links lost for > 2000 ms -> hard stop & disarm (passive buoyancy floats up)
  ctrl.step(sens, 4000, 0.01f, tel);
  assert(!tel.armed && (tel.faults & sub::LINK));
  for (int i = 0; i < 4; ++i) assert(tel.esc_us[i] == 1500);

  // 6. Dual-channel leak debounce & latch (Channel B bare probes)
  sub_proto::parse_line("CMD,0.0,0.0,0.0,0.0,1", c);
  ctrl.ingest_command(c, sub_proto::LinkSrc::BACKUP, 4100);
  ctrl.step(sens, 4110, 0.01f, tel);
  assert(tel.armed);
  sub_proto::parse_line("CMD,0.6,0.0,0.4,0.0,1", c);
  ctrl.ingest_command(c, sub_proto::LinkSrc::BACKUP, 4120);
  sens.leak_b_raw = true;
  for (int i = 0; i < 4; ++i) ctrl.step(sens, 4130 + i * 10, 0.01f, tel);
  assert(tel.leak_b && (tel.faults & sub::LEAK));
  assert(tel.esc_us[0] == 1500 && tel.esc_us[2] == 1500);  // Horizontal killed!
  assert(tel.esc_us[1] > 1500 && tel.esc_us[3] > 1500);    // Upward heave still allowed!

  // 7. Over-temp cutoff at > 50 C
  sens.leak_b_raw = false;
  sens.imu.temp_c = 51.0f;
  ctrl.step(sens, 4200, 0.01f, tel);
  assert(!tel.armed && (tel.faults & sub::HOT));
  for (int i = 0; i < 4; ++i) assert(tel.esc_us[i] == 1500);

  // 8. Low-battery cutoff at < 9.9 V
  sens.imu.temp_c = 35.0f;
  sens.vbat_v = 9.7f;
  ctrl.step(sens, 4250, 0.01f, tel);
  assert(!tel.armed && (tel.faults & sub::VOLT));
  printf("[PASS] safety, failover, leak-latch, overtemp & low-battery tests\n");
}

static void run_dive_and_passive_surface_sim() {
  // 1-DOF heave + 1-DOF pitch rigid-body physics check for 3.102 kg sub
  // Reserve buoyancy = 2.40 N (245 g sealed prints), GM = 11.5 mm -> K_pitch = 6.11 N*mm/deg
  // Vertical thruster arm = 22.2 mm forward of CG
  sub_ctrl::Controller ctrl{};
  sub_proto::Command c{};
  sub_proto::parse_line("CMD,0.0,0.0,0.0,0.0,1", c);
  ctrl.ingest_command(c, sub_proto::LinkSrc::PI_UART, 0);

  float depth_m = 0.0f, vz = 0.0f;       // depth positive downward
  float pitch_deg = 0.0f, pitch_rate = 0.0f;
  const float mass = 3.102f, B_net = 2.40f, CdA_z = 0.055f, rho = 1000.0f;
  const float I_pitch = 0.045f;          // kg*m^2
  const float dt = 0.01f;
  float max_pitch = 0.0f;

  // Phase 1: 15 s dive command (heave = -0.8) -> reaches ~3.0 m with controlled pitch
  for (int step = 0; step < 1500; ++step) {
    uint32_t t_ms = static_cast<uint32_t>(step * 10);
    if (step % 10 == 0) {
      sub_proto::parse_line("CMD,0.0,0.0,-0.8,0.0,1", c);
      ctrl.ingest_command(c, sub_proto::LinkSrc::PI_UART, t_ms);
    }
    sub_ctrl::Sensors sens{};
    sens.vbat_v = 11.4f;
    sens.imu.ok = true;
    sens.imu.temp_c = 38.0f;
    sens.imu.ax_g = -sinf(pitch_deg * 0.0174533f);
    sens.imu.az_g =  cosf(pitch_deg * 0.0174533f);
    sens.imu.gy_dps = pitch_rate;
    sub_proto::Telemetry tel{};
    sub::Out out = ctrl.step(sens, t_ms, dt, tel);

    float T_vert = (out.cmd[1] + out.cmd[3]) * 8.43f;  // N (negative = downward thrust)
    float F_drag = 0.5f * rho * CdA_z * vz * fabsf(vz);
    float az = (-T_vert - B_net - F_drag) / mass;
    vz += az * dt;
    depth_m += vz * dt;
    if (depth_m < 0.0f) { depth_m = 0.0f; if (vz < 0.0f) vz = 0.0f; }

    // Pitch dynamics: nose-down moment from forward vertical thrusters vs metacentric righting
    float M_thr   = T_vert * 0.0222f;                 // N*m (negative when diving)
    float M_right = -0.350f * sinf(pitch_deg * 0.0174533f);
    float M_damp  = -0.08f * (pitch_rate * 0.0174533f);
    float alpha   = (M_thr + M_right + M_damp) / I_pitch * 57.29578f;
    pitch_rate += alpha * dt;
    pitch_deg  += pitch_rate * dt;
    if (fabsf(pitch_deg) > max_pitch) max_pitch = fabsf(pitch_deg);
  }
  assert(depth_m > 1.5f && depth_m < 5.0f);
  assert(max_pitch < 22.0f);

  // Phase 2: Complete tether cut at t = 15.0 s -> must passively surface from depth_m in < 20 s
  float start_depth = depth_m;
  float surface_time_s = -1.0f;
  for (int step = 1500; step < 3500; ++step) {
    uint32_t t_ms = static_cast<uint32_t>(step * 10);
    sub_ctrl::Sensors sens{};
    sens.vbat_v = 11.4f;
    sens.imu.ok = true;
    sens.imu.temp_c = 38.0f;
    sens.imu.ax_g = -sinf(pitch_deg * 0.0174533f);
    sens.imu.az_g =  cosf(pitch_deg * 0.0174533f);
    sens.imu.gy_dps = pitch_rate;
    sub_proto::Telemetry tel{};
    sub::Out out = ctrl.step(sens, t_ms, dt, tel);

    float T_vert = (out.cmd[1] + out.cmd[3]) * 8.43f;
    float F_drag = 0.5f * rho * CdA_z * vz * fabsf(vz);
    float az = (-T_vert - B_net - F_drag) / mass;
    vz += az * dt;
    depth_m += vz * dt;
    if (depth_m <= 0.0f) {
      depth_m = 0.0f;
      surface_time_s = static_cast<float>(step - 1500) * dt;
      break;
    }
  }
  assert(surface_time_s > 0.0f && surface_time_s < 20.0f);
  printf("[PASS] dive & passive surface sim: reached %.2f m (max pitch %.1f deg), surfaced in %.1f s after tether cut\n",
         start_depth, max_pitch, surface_time_s);
}

int main() {
  run_protocol_tests();
  run_safety_and_failover_tests();
  run_dive_and_passive_surface_sim();
  printf("ALL FIRMWARE V3 HOST TESTS PASSED\n");
  return 0;
}
