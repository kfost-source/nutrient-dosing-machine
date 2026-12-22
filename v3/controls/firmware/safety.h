// Program of the prototype's second controller, which stands in for safety board OS-1: outlet check with relay K4, water stop with relay K5. The rules themselves are OutletStop and WaterStop in ../core and class Os1 in ../boards.
// It has its own probes, its own inputs and its own reset wire. The main controller can only tell it the strength limit and what the delivery valve is wanted for.
#pragma once
#include "ndm3_core.h"
#include "boards2.h"
namespace ndmf {
using ndmb::Frame;
struct SafePins { uint32_t pulses; bool trayDry, inlet, k4Seen, reset; };
// H: uint32_t ms(); void read(SafePins&); void write(bool k4, bool k5, bool fine, bool red); void send(const uint8_t*, int); int receive(uint8_t*, int most); void osSend(const uint8_t*, int); int osReceive(uint8_t*, int most)
template <class H> class Safety {
 public:
  ndmb::Os1<ndm3::OutletStop, ndm3::WaterStop> os; ndmb::ProbePoll probes; explicit Safety(H& h) : hw(h) { memset(&old, 0, sizeof old); }
  void begin() { last = askAt = hw.ms(); hw.write(false, false, false, false); }
  void poll() { uint32_t t = hw.ms(); talk(t); link(); if (t - last < 10) return; uint32_t n = t - last; last = t; SafePins p; hw.read(p); float dt = (n > 200 ? 200 : n) * .001f;
    if (first) { first = false; pulse0 = p.pulses; } if ((slot += n) >= 100) { win[wi] = (p.pulses - pulse0) * (100.f / slot); pulse0 = p.pulses; wi = (wi + 1) % 5; slot = 0; } float f = 0; for (int k = 0; k < 5; k++) f += win[k]; f *= 120 / 2200.f;
    c[0] = p.reset ? c[0] + 1 : 0; if (c[0] == 5) os.reset(); if (c[0] > 1000) c[0] = 1000;             // 50 ms of a fresh press. A stuck button works once
    c[1] = p.trayDry ? c[1] + 1 : 0; if (c[1] > 1000) c[1] = 1000;
    ndmb::OsIn in = {probes.v[0], probes.v[1], f, probeNew, p.inlet, c[1] >= 3, p.k4Seen}; probeNew = false; os.tick(dt, in); if (t < 1500 && !ready) { hw.write(false, false, false, false); return; } ready = true; hw.write(os.out.k4, os.out.k5, os.out.fine, os.out.red); }
 private:
  H& hw; SafePins old; bool first = true, probeNew = false, ready = false, waiting = false; uint32_t last = 0, askAt = 0, pulse0 = 0, slot = 0; float win[5] = {0}; int wi = 0, c[2] = {0, 0}; Frame got;
  void talk(uint32_t t) { uint8_t b[32]; int n = hw.receive(b, sizeof b); if (waiting) { for (int i = 0; i < n; i++) got.u8(b[i]); int full = probes.k ? 11 : 9; if (got.n >= full || t - askAt > 150) { if (got.n > full) got.n = full; probeNew |= probes.got(got); waiting = false; } }
    if (!waiting && t - askAt >= 120) { Frame f = probes.ask(); got = Frame(); hw.send(f.b, f.n); askAt = hw.ms(); waiting = true; } }
  void link() { uint8_t b[16]; int n = hw.osReceive(b, sizeof b); if (n <= 0) return; Frame q, a; for (int i = 0; i < n; i++) q.u8(b[i]); if (os.serve(q, a)) hw.osSend(a.b, a.n); }
};
}  // namespace ndmf
