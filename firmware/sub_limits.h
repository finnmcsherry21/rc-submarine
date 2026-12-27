// Safety limits for the RC submarine ESP32. Plain C++, no Arduino calls, so it also builds and tests on a PC.
// Numbers come from docs/ENGINEERING_ANALYSIS.md. NOT run on hardware yet. This is not a full control firmware.
#pragma once
#include <math.h>
#include <stdint.h>

namespace sub {
// limits
constexpr float I_BUDGET_A = 12.0f;        // all thrusters together; F1 is 15 A
constexpr float I_FULL_A = 12.0f, V_FULL = 16.0f;   // one U2 mini at full power, seller's figure
constexpr float V_LOW = 9.6f;              // 3.2 V a cell: no thrust below this
constexpr float V_OK = 10.2f;              // thrust comes back above this
constexpr float VERT_MAX = 0.50f;          // both vertical thrusters at 11.1 V or less, scaled down above it: more can tip the sub nose down
constexpr float HORIZ_MAX = 0.80f;
constexpr float PITCH_SOFT = 15.0f, PITCH_HARD = 30.0f;   // degrees: fade thrust, then none
constexpr float T_STOP = 50.0f, T_WARN = 45.0f, T_BACK = 42.0f;   // MPU-6050 die temperature, deg C
constexpr float RAMP_PER_S = 2.0f;         // 0 to full in 0.5 s
constexpr uint32_t LINK_MS = 2000;         // no message on either link

enum Fault : uint8_t { OK = 0, LINK = 1, LEAK = 2, VOLT = 4, HOT = 8, TILT = 16, SENSOR = 32 };
struct In { float cmd[4]; float volts, pitch_deg, temp_c; uint32_t ms_since_link; bool leak, imu_ok; float dt; };   // cmd: PH, SH, PV, SV, -1..1
struct Out { float cmd[4]; uint8_t faults; bool warn_hot; };
struct State { float last[4] = {0, 0, 0, 0}; bool low = false, hot = false; };

inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
inline float amps(const float *c, float v) {    // estimate: current goes with speed cubed
  float k = I_FULL_A*(v/V_FULL)*(v/V_FULL), s = 0; for (int i = 0; i < 4; i++) { float a = fabsf(c[i]); s += k*a*a*a; } return s; }

inline Out limit(const In &in, State &st) {
  Out o{}; uint8_t f = OK;
  bool volts_ok = isfinite(in.volts), imu = in.imu_ok && isfinite(in.pitch_deg) && isfinite(in.temp_c);
  if (in.ms_since_link > LINK_MS) f |= LINK;
  if (in.leak) f |= LEAK;
  if (!volts_ok) f |= SENSOR; else st.low = in.volts < (st.low ? V_OK : V_LOW);
  if (st.low) f |= VOLT;
  if (!imu) f |= SENSOR; else st.hot = in.temp_c > (st.hot ? T_BACK : T_STOP);
  if (st.hot) f |= HOT;
  o.warn_hot = !imu || in.temp_c > T_WARN;
  float k = 1; if (imu) { float p = fabsf(in.pitch_deg); k = clampf((PITCH_HARD-p)/(PITCH_HARD-PITCH_SOFT), 0, 1); if (p > PITCH_SOFT) f |= TILT; } else k = 0.5f;
  bool stop = (f & (LINK | VOLT | HOT)) || !volts_ok;        // stopped = the sub floats up
  float step = RAMP_PER_S*clampf(isfinite(in.dt) ? in.dt : 0, 0, 0.1f), t[4];
  for (int i = 0; i < 4; i++) {
    float m = i < 2 ? HORIZ_MAX : VERT_MAX*(volts_ok && in.volts > 11.1f ? 11.1f/in.volts : 1), c = isfinite(in.cmd[i]) ? clampf(in.cmd[i], -1, 1)*m*k : 0;
    if (stop || (in.leak && i < 2)) c = 0;                   // leak: no driving, vertical left to the pilot
    if (stop) t[i] = 0;                                      // stop at once, ramp only while running
    else t[i] = c == 0 ? 0 : clampf(c, st.last[i]-step, st.last[i]+step);
  }
  float a = volts_ok ? amps(t, in.volts) : 0; if (a > I_BUDGET_A) { float s = cbrtf(I_BUDGET_A/a); for (float &x : t) x *= s; }
  for (int i = 0; i < 4; i++) { st.last[i] = t[i]; o.cmd[i] = t[i]; }
  o.faults = f; return o;
}
inline uint16_t esc_us(float c) { return (uint16_t)(1500.0f+400.0f*clampf(c, -1, 1)); }   // Basic ESC: 1500 stop, 1100 and 1900 full
}  // namespace sub
