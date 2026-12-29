// The simulated machine with all its boards, kits, probes and the safety controller, as a library for test_plc1.py: what stands at the plugs of board PLC-1. The same as in ../test_firmware.cpp, only the bought main controller is taken out.
#define main notUsed
#include "../test_firmware.cpp"
#undef main
static FakeOpta port[3]; static uint32_t count[3]; static void p0() { count[0]++; } static void p1() { count[1]++; } static void p2() { count[2]++; }
extern "C" {
// a machine in use, with the state that the bought controller has written into its memory. The bought controller then goes away
void w_start(float seconds, int used) { start(used, 1.5f); run(seconds); offA(false); W->powerA = true; gA.isr[0] = p0; gA.isr[1] = p1; gA.isr[2] = p2; port[0].id = port[2].id = 1; port[1].id = 3; port[0].baud = port[2].baud = 38400; port[1].baud = 9600; }
uint8_t* w_flash() { return gA.flash.data(); } double w_time() { return (double)simUs; } unsigned w_clock() { return 1798178400u + (unsigned)(simUs / 1000000); }
void w_ms(const uint8_t* q) { for (int i = 0; i < ndmf::NQ; i++) gA.out[i / 8][i % 8] = q[i]; if (W->powerB) { safeOpta::loop(); if (W->ms % 5 == 0) safeOpta::cableStep(); } advance(1000); }
// inputs as the plugs show them
void w_in(float* f) { const Inputs& s = W->s; float v[] = {(float)!s.highSwitch, (float)!s.leak, (float)s.estopOK, (float)W->reset, (float)s.wandTrigger, (float)(W->powerB && gB.relay[3] && !W->fineCut), (float)(s.press_bar > 2.6f), s.volts, s.panelC, W->p.mcr ? 24.f : 0.f, s.roomC, (float)(s.dogs & 3)}; memcpy(f, v, sizeof v); }
unsigned w_pulses(int i) { return count[i]; }
void w_line(int p, const uint8_t* b, int n) { W->line(port[p], std::vector<uint8_t>(b, b + n)); }
int w_answer(int p, uint8_t* b, double* t) { int n = 0; for (auto& x : port[p].line.rx) { b[n] = x.second; t[n++] = (double)x.first; } port[p].line.rx.clear(); return n; }
void w_os(const uint8_t* b, int n) { if (!W->cableCut) gB.udpIn.push_back(std::vector<uint8_t>(b, b + n)); }
int w_osout(uint8_t* b) { if (gA.udpIn.empty()) return 0; int n = (int)gA.udpIn.front().size(); memcpy(b, gA.udpIn.front().data(), n); gA.udpIn.pop_front(); return n; }
void w_set(int what, int v) { if (what == 0) W->reset = v; if (what == 1) W->dead = v; if (what == 2) W->probeDead = v; if (what == 3) W->kitDead = v; if (what == 4) W->cableCut = v; if (what == 5) W->p.f.estop = v; if (what == 6) W->p.f.leak = v; if (what == 7) W->p.f.dogWeld = v; if (what == 8) W->p.f.panelC = v; if (what == 9) W->p.f.roomC = v; if (what == 10) W->p.t.v = v; if (what == 11) W->p.tray = v; }
float w_get(int what) { switch (what) { case 0: return W->p.t.v; case 1: return safe(); case 2: return W->p.drainL; case 3: return off(); case 4: return W->p.mcr; default: return 0; } }
}
