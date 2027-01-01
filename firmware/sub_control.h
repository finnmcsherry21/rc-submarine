#pragma once
#include <math.h>
#include <stdint.h>
#include "sub_limits.h"
#include "sub_config.h"
#include "sub_protocol.h"

namespace sub_ctrl {

struct ImuSample {
  float ax_g = 0.0f, ay_g = 0.0f, az_g = 1.0f;
  float gx_dps = 0.0f, gy_dps = 0.0f, gz_dps = 0.0f;
  float temp_c = 25.0f;
  bool  ok = false;
};

// Complementary filter for pitch (nose-up positive) & roll (starboard-down positive)
struct AttitudeFilter {
  float pitch_deg = 0.0f;
  float roll_deg  = 0.0f;
  bool  initialized = false;

  void update(const ImuSample &s, float dt) {
    if (!s.ok || !isfinite(dt) || dt <= 0.0f || dt > 0.25f) return;
    constexpr float RAD2DEG = 57.2957795f;
    float acc_pitch = atan2f(-s.ax_g, sqrtf(s.ay_g * s.ay_g + s.az_g * s.az_g)) * RAD2DEG;
    float acc_roll  = atan2f(s.ay_g, s.az_g) * RAD2DEG;
    if (!initialized) {
      pitch_deg   = acc_pitch;
      roll_deg    = acc_roll;
      initialized = true;
      return;
    }
    constexpr float ALPHA = 0.98f;
    pitch_deg = ALPHA * (pitch_deg + s.gy_dps * dt) + (1.0f - ALPHA) * acc_pitch;
    roll_deg  = ALPHA * (roll_deg  + s.gx_dps * dt) + (1.0f - ALPHA) * acc_roll;
  }
};

struct Sensors {
  ImuSample imu{};
  float     vbat_v = 0.0f;
  bool      leak_a_raw = false;
  bool      leak_b_raw = false;
};

struct Controller {
  sub::State         lim_state{};
  AttitudeFilter     att{};
  sub_proto::Mode    mode = sub_proto::Mode::STAB;
  sub_proto::LinkSrc active_link = sub_proto::LinkSrc::NONE;

  bool     armed = false;
  bool     leak_a_latched = false;
  bool     leak_b_latched = false;
  uint8_t  leak_a_cnt = 0;
  uint8_t  leak_b_cnt = 0;

  float    cmd_surge = 0.0f;
  float    cmd_yaw   = 0.0f;
  float    cmd_heave = 0.0f;
  float    cmd_trim  = 0.0f;

  uint32_t last_pi_ms  = 0;
  uint32_t last_bk_ms  = 0;
  uint32_t last_usb_ms = 0;
  bool     ever_heard  = false;

  void ingest_command(const sub_proto::Command &c, sub_proto::LinkSrc src, uint32_t now_ms) {
    if (!c.valid) return;
    ever_heard = true;
    if (src == sub_proto::LinkSrc::PI_UART)     last_pi_ms  = now_ms;
    if (src == sub_proto::LinkSrc::BACKUP) last_bk_ms  = now_ms;
    if (src == sub_proto::LinkSrc::USB)    last_usb_ms = now_ms;

    // Backup tether serial always overrides Pi if both are active
    if (src == sub_proto::LinkSrc::BACKUP ||
        active_link == sub_proto::LinkSrc::NONE ||
        src == active_link ||
        (now_ms - last_bk_ms > sub::LINK_MS)) {
      active_link = src;
    }

    if (c.estop) {
      armed     = false;
      cmd_surge = cmd_yaw = cmd_heave = cmd_trim = 0.0f;
      return;
    }
    if (c.mode_set) {
      mode = c.mode;
      if (mode == sub_proto::Mode::BENCH || mode == sub_proto::Mode::SURFACE) {
        armed     = false;
        cmd_surge = cmd_yaw = cmd_heave = 0.0f;
      }
      return;
    }
    if (c.reset_leak) {
      if (!armed && leak_a_cnt == 0 && leak_b_cnt == 0) {
        leak_a_latched = false;
        leak_b_latched = false;
      }
      return;
    }

    // Standard CMD or ARM packet
    cmd_surge = c.surge;
    cmd_yaw   = c.yaw;
    cmd_heave = c.heave;
    cmd_trim  = c.pitch_trim;

    if (!c.arm_req) {
      armed = false;
    } else if (!armed) {
      // Safe startup arming gate: require near-zero sticks and no latched leak
      bool sticks_neutral = fabsf(cmd_surge) < 0.05f && fabsf(cmd_yaw) < 0.05f && fabsf(cmd_heave) < 0.05f;
      if (sticks_neutral && !leak_a_latched && !leak_b_latched &&
          mode != sub_proto::Mode::BENCH && mode != sub_proto::Mode::SURFACE) {
        armed = true;
      }
    }
  }

  uint32_t ms_since_any_link(uint32_t now_ms) const {
    if (!ever_heard) return sub::LINK_MS + 1;
    uint32_t best = sub::LINK_MS + 1;
    if (last_pi_ms > 0)  { uint32_t d = now_ms - last_pi_ms;  if (d < best) best = d; }
    if (last_bk_ms > 0)  { uint32_t d = now_ms - last_bk_ms;  if (d < best) best = d; }
    if (last_usb_ms > 0) { uint32_t d = now_ms - last_usb_ms; if (d < best) best = d; }
    return best;
  }

  sub::Out step(const Sensors &sens, uint32_t now_ms, float dt, sub_proto::Telemetry &tel) {
    // 1. Update IMU attitude estimate
    att.update(sens.imu, dt);

    // 2. Debounce & latch dual leak channels
    if (sens.leak_a_raw) {
      if (leak_a_cnt < sub_cfg::LEAK_DEBOUNCE_COUNT) ++leak_a_cnt;
      if (leak_a_cnt >= sub_cfg::LEAK_DEBOUNCE_COUNT) leak_a_latched = true;
    } else {
      leak_a_cnt = 0;
    }
    if (sens.leak_b_raw) {
      if (leak_b_cnt < sub_cfg::LEAK_DEBOUNCE_COUNT) ++leak_b_cnt;
      if (leak_b_cnt >= sub_cfg::LEAK_DEBOUNCE_COUNT) leak_b_latched = true;
    } else {
      leak_b_cnt = 0;
    }

    // 3. Validate battery voltage reading
    float vbat = (isfinite(sens.vbat_v) && sens.vbat_v >= sub_cfg::VBAT_VALID_MIN_V &&
                  sens.vbat_v <= sub_cfg::VBAT_VALID_MAX_V)
                     ? sens.vbat_v
                     : NAN;

    // 4. Mix 4 thrusters: [0]=PH, [1]=PV, [2]=SH, [3]=SV
    sub::In in{};
    in.volts         = vbat;
    in.pitch_deg     = att.pitch_deg;
    in.temp_c        = sens.imu.temp_c;
    in.imu_ok        = sens.imu.ok;
    in.leak          = leak_a_latched || leak_b_latched;
    in.ms_since_link = ms_since_any_link(now_ms);
    in.dt            = dt;

    if (in.ms_since_link > sub::LINK_MS) {
      active_link = sub_proto::LinkSrc::NONE;
      armed = false;
    }

    if (armed && mode != sub_proto::Mode::BENCH && mode != sub_proto::Mode::SURFACE) {
      float surge = cmd_surge;
      float yaw   = cmd_yaw;
      float heave = cmd_heave;
      float roll_diff = 0.0f;

      if (mode == sub_proto::Mode::STAB && sens.imu.ok) {
        // Counteract nose-down pitch caused by 22.2 mm forward vertical thruster arm
        float pitch_err = 0.0f - att.pitch_deg;
        float pitch_corr = sub_cfg::PITCH_KP * pitch_err - sub_cfg::PITCH_KD * sens.imu.gy_dps;
        // Scale heave down smoothly if nose pitches > 10 deg; add small roll damping
        if (fabsf(att.pitch_deg) > 10.0f && heave < 0.0f) {
          heave *= sub::clampf(1.0f - (fabsf(att.pitch_deg) - 10.0f) / 10.0f, 0.25f, 1.0f);
        }
        surge = sub::clampf(surge + sub_cfg::PITCH_FF_HEAVE * heave + 0.5f * pitch_corr, -1.0f, 1.0f);
        roll_diff = sub::clampf(-sub_cfg::ROLL_KD * sens.imu.gx_dps, -0.2f, 0.2f);
      }

      // Horizontal differential pair (PH, SH)
      in.cmd[0] = sub::clampf(surge + yaw, -1.0f, 1.0f);
      in.cmd[2] = sub::clampf(surge - yaw, -1.0f, 1.0f);
      // Vertical pair (PV, SV) with roll damping + optional trim
      in.cmd[1] = sub::clampf(heave + roll_diff + 0.2f * cmd_trim, -1.0f, 1.0f);
      in.cmd[3] = sub::clampf(heave - roll_diff - 0.2f * cmd_trim, -1.0f, 1.0f);
    } else {
      for (int i = 0; i < 4; ++i) in.cmd[i] = 0.0f;
    }

    // 5. Enforce all physical & electrical safety limits (12 A, 50 C, 9.9 V, 15-30 deg pitch, leak, link)
    sub::Out out = sub::limit(in, lim_state);

    // Disarm automatically on hard stop faults so sub cannot unexpectedly spin back up
    if (out.faults & (sub::LINK | sub::VOLT | sub::HOT)) {
      armed = false;
    }

    // 6. Populate telemetry
    tel.ms        = now_ms;
    tel.armed     = armed;
    tel.mode      = mode;
    tel.vbat      = isfinite(vbat) ? vbat : 0.0f;
    tel.temp_c    = sens.imu.ok ? sens.imu.temp_c : -99.0f;
    tel.pitch_deg = att.pitch_deg;
    tel.roll_deg  = att.roll_deg;
    tel.leak_a    = leak_a_latched;
    tel.leak_b    = leak_b_latched;
    tel.faults    = out.faults;
    for (int i = 0; i < 4; ++i) tel.esc_us[i] = sub::esc_us(out.cmd[i]);
    tel.link      = active_link;
    return out;
  }
};

}  // namespace sub_ctrl
