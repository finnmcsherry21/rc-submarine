// g++ -std=c++17 -Wall -Wextra -o /tmp/test_limits firmware/test_limits.cpp && /tmp/test_limits
#include "sub_limits.h"
#include <cstdio>
using namespace sub; static int bad = 0, n = 0;
#define CHECK(c) do { n++; if (!(c)) { bad++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)
static In base() { return In{{1, 1, 1, 1}, 12.6f, 0, 25, 0, false, true, 0.02f}; }
static Out run(In i, State &s, int k = 100) { Out o{}; while (k--) o = limit(i, s); return o; }
int main() {
  { State s; Out o = run(base(), s); CHECK(o.faults == OK); CHECK(amps(o.cmd, 12.6f) <= I_BUDGET_A+0.01f); CHECK(o.cmd[2] <= VERT_MAX+1e-5f); CHECK(o.cmd[0] > 0.6f); }
  { State s; Out o = limit(base(), s); CHECK(o.cmd[0] <= RAMP_PER_S*0.02f+1e-5f); }                    // ramp
  { State s; run(base(), s); In i = base(); i.ms_since_link = 2001; Out o = limit(i, s); CHECK(o.cmd[0] == 0 && o.cmd[2] == 0); CHECK(o.faults & LINK); }
  { State s; In i = base(); i.leak = true; Out o = run(i, s); CHECK(o.cmd[0] == 0 && o.cmd[1] == 0 && o.cmd[2] > 0); }
  { State s; In i = base(); i.volts = 9.5f; Out o = run(i, s); CHECK(o.cmd[0] == 0); i.volts = 10.0f; CHECK(run(i, s).cmd[0] == 0); i.volts = 10.3f; CHECK(run(i, s).cmd[0] > 0); }   // hysteresis
  { State s; In i = base(); i.temp_c = 51; CHECK(run(i, s).cmd[0] == 0); i.temp_c = 44; CHECK(run(i, s).cmd[0] == 0); i.temp_c = 41; CHECK(run(i, s).cmd[0] > 0); }
  { State s; In i = base(); i.pitch_deg = -31; Out o = run(i, s); CHECK(o.cmd[2] == 0 && o.cmd[0] == 0); CHECK(o.faults & TILT); }
  { State s; In i = base(); i.pitch_deg = NAN; Out o = run(i, s); CHECK(o.faults & SENSOR); CHECK(o.cmd[2] <= 0.5f*VERT_MAX+1e-5f); }
  { State s; In i = base(); i.volts = NAN; CHECK(run(i, s).cmd[0] == 0); i = base(); i.cmd[1] = NAN; CHECK(run(i, s).cmd[1] == 0); }
  CHECK(esc_us(0) == 1500 && esc_us(1) == 1900 && esc_us(-1) == 1100);
  printf("%d checks, %d failed\n", n, bad); return bad != 0;
}
