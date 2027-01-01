#pragma once
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <math.h>

namespace sub_proto {

enum class Mode : uint8_t {
  MANUAL  = 0,
  STAB    = 1,  // Pitch/roll assisted stabilization
  BENCH   = 2,  // Thrusters forced to 0% for safe dry bench testing
  SURFACE = 3,  // Autonomous passive surface (thrusters neutral)
};

enum class LinkSrc : uint8_t {
  NONE   = 0,
  PI_UART = 1,
  BACKUP = 2,
  USB    = 3,
};

struct Command {
  float surge      = 0.0f;  // -1..+1 forward/reverse
  float yaw        = 0.0f;  // -1..+1 port/starboard turn
  float heave      = 0.0f;  // -1..+1 dive(-)/ascend(+)
  float pitch_trim = 0.0f;  // -1..+1 manual pitch/roll trim
  bool  arm_req    = false;
  bool  estop      = false;
  bool  reset_leak = false;
  bool  mode_set   = false;
  Mode  mode       = Mode::STAB;
  bool  valid      = false;
};

// Standard XOR NMEA-style checksum (2 hex chars after '*'), optional if '*' omitted for human CLI
inline uint8_t calc_xor_crc(const char *s, size_t len) {
  uint8_t c = 0;
  for (size_t i = 0; i < len; ++i) c ^= static_cast<uint8_t>(s[i]);
  return c;
}

inline int hex_val(char ch) {
  if (ch >= '0' && ch <= '9') return ch - '0';
  if (ch >= 'A' && ch <= 'F') return ch - 'A' + 10;
  if (ch >= 'a' && ch <= 'f') return ch - 'a' + 10;
  return -1;
}

inline bool verify_and_strip_crc(char *line) {
  char *star = strchr(line, '*');
  if (!star) return true;  // Unframed CLI command allowed for bench/backup terminal
  if (!star[1] || !star[2]) return false;
  int hi = hex_val(star[1]), lo = hex_val(star[2]);
  if (hi < 0 || lo < 0) return false;
  uint8_t expected = static_cast<uint8_t>((hi << 4) | lo);
  uint8_t actual   = calc_xor_crc(line, static_cast<size_t>(star - line));
  if (expected != actual) return false;
  *star = '\0';
  return true;
}

inline float clamp_unit(float x) {
  if (!isfinite(x)) return 0.0f;
  return x < -1.0f ? -1.0f : (x > 1.0f ? 1.0f : x);
}

// Parse one null-terminated ASCII line into Command.
// Supported lines:
//   CMD,<surge>,<yaw>,<heave>,<pitch_trim>,<arm>[*XX]
//   MODE,<MANUAL|STAB|BENCH|SURFACE>[*XX]
//   ARM,<0|1>[*XX]
//   ESTOP[*XX]
//   SURFACE[*XX]
//   RESET_LEAK[*XX]
//   PING[*XX]
inline bool parse_line(const char *raw, Command &out) {
  out = Command{};
  if (!raw || !raw[0]) return false;
  char buf[128];
  size_t n = strlen(raw);
  while (n > 0 && (raw[n - 1] == '\r' || raw[n - 1] == '\n' || raw[n - 1] == ' ')) --n;
  if (n == 0 || n >= sizeof(buf)) return false;
  memcpy(buf, raw, n);
  buf[n] = '\0';

  if (!verify_and_strip_crc(buf)) return false;

  if (strncmp(buf, "CMD,", 4) == 0) {
    float s = 0, y = 0, h = 0, pt = 0;
    int arm = 0;
    int matched = sscanf(buf + 4, "%f,%f,%f,%f,%d", &s, &y, &h, &pt, &arm);
    if (matched < 3) return false;
    out.surge      = clamp_unit(s);
    out.yaw        = clamp_unit(y);
    out.heave      = clamp_unit(h);
    out.pitch_trim = matched >= 4 ? clamp_unit(pt) : 0.0f;
    out.arm_req    = matched >= 5 ? (arm != 0) : false;
    out.valid      = true;
    return true;
  }
  if (strcmp(buf, "ESTOP") == 0) {
    out.estop   = true;
    out.arm_req = false;
    out.valid   = true;
    return true;
  }
  if (strcmp(buf, "SURFACE") == 0) {
    out.mode_set = true;
    out.mode     = Mode::SURFACE;
    out.arm_req  = false;
    out.valid    = true;
    return true;
  }
  if (strcmp(buf, "RESET_LEAK") == 0) {
    out.reset_leak = true;
    out.valid      = true;
    return true;
  }
  if (strcmp(buf, "PING") == 0 || strcmp(buf, "STATUS") == 0) {
    out.valid = true;
    return true;
  }
  if (strncmp(buf, "ARM,", 4) == 0) {
    out.arm_req = (buf[4] == '1');
    out.valid   = true;
    return true;
  }
  if (strncmp(buf, "MODE,", 5) == 0) {
    const char *m = buf + 5;
    out.mode_set = true;
    if (strcmp(m, "MANUAL") == 0)       out.mode = Mode::MANUAL;
    else if (strcmp(m, "STAB") == 0)    out.mode = Mode::STAB;
    else if (strcmp(m, "BENCH") == 0)   out.mode = Mode::BENCH;
    else if (strcmp(m, "SURFACE") == 0) out.mode = Mode::SURFACE;
    else return false;
    out.valid = true;
    return true;
  }
  return false;
}

inline const char *mode_name(Mode m) {
  switch (m) {
    case Mode::MANUAL:  return "MANUAL";
    case Mode::STAB:    return "STAB";
    case Mode::BENCH:   return "BENCH";
    case Mode::SURFACE: return "SURFACE";
  }
  return "UNKNOWN";
}

inline const char *link_name(LinkSrc s) {
  switch (s) {
    case LinkSrc::NONE:   return "NONE";
    case LinkSrc::PI_UART:     return "PI";
    case LinkSrc::BACKUP: return "BACKUP";
    case LinkSrc::USB:    return "USB";
  }
  return "NONE";
}

struct Telemetry {
  uint32_t ms = 0;
  bool armed = false;
  Mode mode = Mode::STAB;
  float vbat = 0.0f;
  float temp_c = 0.0f;
  float pitch_deg = 0.0f;
  float roll_deg = 0.0f;
  bool leak_a = false;
  bool leak_b = false;
  uint8_t faults = 0;
  uint16_t esc_us[4] = {1500, 1500, 1500, 1500};
  LinkSrc link = LinkSrc::NONE;
};

inline int format_telemetry(char *dst, size_t dst_sz, const Telemetry &t) {
  int n = snprintf(
      dst, dst_sz,
      "TEL,%lu,%d,%s,%.2f,%.1f,%.1f,%.1f,%d,%d,0x%02X,%u,%u,%u,%u,%s",
      static_cast<unsigned long>(t.ms),
      t.armed ? 1 : 0,
      mode_name(t.mode),
      t.vbat, t.temp_c, t.pitch_deg, t.roll_deg,
      t.leak_a ? 1 : 0, t.leak_b ? 1 : 0,
      static_cast<unsigned>(t.faults),
      t.esc_us[0], t.esc_us[1], t.esc_us[2], t.esc_us[3],
      link_name(t.link));
  if (n < 0 || static_cast<size_t>(n) + 5 >= dst_sz) return -1;
  uint8_t crc = calc_xor_crc(dst, static_cast<size_t>(n));
  int tail = snprintf(dst + n, dst_sz - static_cast<size_t>(n), "*%02X\n", crc);
  return tail > 0 ? (n + tail) : -1;
}

}  // namespace sub_proto
