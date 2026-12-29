// The two programs of the prototype, main/main.cpp and safety/safety.cpp, unchanged, on a PC: behind their terminals stand the simulated machine, the programs of our own boards, six crop kits, probes and a memory chip.
// Every message goes byte by byte over a simulated wire at its real speed.
// g++ -std=c++11 -O2 -w -I. -Ipc -I../core -I../boards -I../sim -I../../zone-kit test_firmware.cpp -o tf -pthread && ./tf        Simulated, not run on a real controller.
#include "pc/world.h"
#include "machine.h"
#include "safety.h"
static FakeOpta gA, gB;
#define OPTA gA
namespace mainOpta {
#include "pc/fake.h"
#include "main/main.cpp"
}
#undef OPTA
#define OPTA gB
namespace safeOpta {
#include "pc/fake.h"
#include "safety/safety.cpp"
}
#undef OPTA
#define M mainOpta::machine
typedef ndmb::NbK<ndmkit::Kit, ndmkit::In> KitBoard; using ndmb::Frame;
struct World { Plant p; Rig r; std::vector<KitBoard> kit; float kitPulses[6] = {0}, seenGot[6] = {0}; bool powerA = true, powerB = true, frozen = false, lineCut = false, cableCut = false, reset = false, fineCut = false; int bad = 0, dead = 0, kitDead = 0, probeDead = 0; double acc[4] = {0}; uint64_t ms = 0, nextMs = 1000; uint32_t seed = 5; double hour0 = 6; float volts = 25.2f; bool swapProbes = false, roomCut = false; Inputs s; uint32_t frames = 0; float quietWater = 0; int dark = 0, alone = 0;
  World() { const float A[6] = {4.5f, 1, 10, 7, 2.5f, 15}, TA[6] = {.233f, .154f, .466f, .233f, .154f, .466f}, U[6] = {161, 36, 271, 190, 91, 371}; for (int i = 0; i < 6; i++) { ndmkit::Setup q = {(uint8_t)i, A[i], TA[i], TA[i] * 50, U[i], 5, i < 2}; kit.push_back(KitBoard(q)); } memset(&s, 0, sizeof s); p.ownLink = true; }
  int rnd(int n) { seed = seed * 1103515245u + 12345u; return (int)((seed >> 16) % n); }
  void pins() { p.button = reset; s = p.sense(); gA.in[3] = !s.highSwitch; gA.in[4] = !s.leak; gA.in[5] = s.estopOK; gA.in[6] = reset; gA.in[7] = s.wandTrigger; const float low = 2.2f * 5.85f / 8.05f; float rn = 10 * expf(3950 * (1 / (s.panelC + 273.15f) - 1 / 298.15f)); gA.ex[0] = powerB && gB.relay[3] && !fineCut ? 24 : 0; gA.ex[1] = s.press_bar > 2.6f ? 24 : 0; gA.ex[2] = s.volts * low / (low + 2.2f); gA.ex[3] = 12 * low / (low + rn); gA.ex[4] = roomCut ? 0 : 12 * low / (low + 10 * expf(3950 * (1 / (s.roomC + 273.15f) - 1 / 298.15f))); gB.in[1] = !s.leak; gB.in[2] = gA.out[0][1]; gB.in[3] = gB.relay[0] || p.k4Weld; gB.in[4] = reset; }
  void tenth() { Outputs o; memset(&o, 0, sizeof o); bool q[ndmf::NQ]; for (int i = 0; i < ndmf::NQ; i++) q[i] = gA.out[i / 8][i % 8]; using namespace ndmf; o.source = q[Q_SVS]; o.inlet = q[Q_IV]; o.fillValve = q[Q_FV]; o.concValve = q[Q_CV]; o.recirc = q[Q_RV]; o.series = q[Q_SV]; o.wand = q[Q_WV]; for (int i = 0; i < NZ; i++) o.zone[i] = q[Q_ZV + i]; o.drain = q[Q_DRAIN]; o.air = q[Q_AIR]; o.stirBC = q[Q_AIR_BC]; o.stirA = q[Q_AIR_A]; o.red = q[Q_RED]; o.amber = q[Q_AMBER]; o.green = q[Q_GREEN]; o.horn = q[Q_HORN]; o.heartbeat = q[Q_BEAT]; o.baseSel = q[Q_K3];
    r.real = s; r.feel(s, .1f); p.extK4 = powerB && gB.relay[0]; p.extK5 = powerB && gB.relay[1]; o.pumpC = 1; r.dead = dead; r.turn(o, p.mcr, p.extK4); p.ctl = powerA ? &M.c : 0; p.wandTank = M.c.wandTank; double h = fmod(hour0 + ms / 3.6e6 - 6 + 24, 24); p.step(o, .1f, sun(h)); if (p.badLight) { p.badLight = ++dark > 10; if (p.badLight) dark = 1000; } else dark = 0; if (p.concAlone) { p.concAlone = ++alone > 3; if (p.concAlone) alone = 1000; } else alone = 0; pins();      // the light follows the order by a tenth of a second, and both water pumps run down in 0.3 s after the valves have closed
    for (int i = 0; i < 6; i++) { KitBoard& k = kit[i]; ndmb::NbRaw x; memset(&x, 0, sizeof x); auto adc = [](float v) { return (uint16_t)fminf(4095, v / 3.3f * 4095); }; auto kPa = [&](float a) { return adc((a / 10 * 4 + .5f) / 1.5f); }; x.adcLevel = kPa((p.zl[i] * (p.f.dipBad == i ? .85f : 1) + k.kit.s.cover_L) / 1000 / k.kit.s.tankArea_m2 * 9.81f * (k.out.air ? 1 : .3f)); x.adcAir = kPa(k.out.air ? 6 : 0); x.adcAmps = k.out.pump ? adc(1.9f) : 0; x.adcLeak = adc(s.zone[i].leak ? .5f : 2.7f); x.adc24 = adc(24 / 13.2f); kitPulses[i] += (p.got[i] - seenGot[i]) * 450; seenGot[i] = p.got[i]; if (p.f.meterDead != i) x.pulses = (uint32_t)kitPulses[i]; x.probeNew = ms % 1000 == 0; x.ph = 6.1f; x.ec = p.zec[i] + p.src.ec0; x.temp = 21; if (!(kitDead >> i & 1)) k.tick((uint32_t)ms, x); if (k.out.pump && M.c.kitMode(i)) quietWater += .1f; } }
  void milli() { ms++; const float f[4] = {s.flowIn_Lpm, s.flowConc_Lpm, s.flowWater_Lpm, s.flowIn_Lpm}; for (int i = 0; i < 4; i++) { acc[i] += f[i] * 2200 / 60000; if (acc[i] >= 1) { acc[i] -= 1; void (*g)() = i < 3 ? gA.isr[i] : gB.isr[0]; if (g && (i < 3 ? powerA : powerB)) g(); } } if (ms % 100 == 0) tenth(); }
  void answer(FakeOpta& o, Frame a, int after) { if (bad && rnd(1000) < bad) a.b[rnd(a.n)] ^= 1 << rnd(8); uint64_t t = simUs + after * 1000; for (int i = 0; i < a.n; i++) { t += 10000000 / o.baud; o.line.rx.push_back(std::make_pair(t, a.b[i])); } }
  void probe(FakeOpta& o, const Frame& q, uint8_t adr, bool ec, float v) { if (!q.good() || q.b[0] != adr || q.b[1] != 4) return; Frame a; a.u8(adr); a.u8(4); int n = q.at(4); a.u8(n * 2); uint16_t r[3] = {2100, 0, 0}; if (ec) r[2] = (uint16_t)fmaxf(0, v * 1000 + .5f); else r[1] = (uint16_t)fmaxf(0, v * 100 + .5f); for (int i = 0; i < n; i++) a.u16(r[i]); a.seal(); answer(o, a, 25); }
  void line(FakeOpta& o, const std::vector<uint8_t>& b) { Frame q; for (uint8_t x : b) q.u8(x); if (bad && rnd(1000) < bad) q.b[rnd(q.n)] ^= 1 << rnd(8); Frame a; frames++; if (o.id == 2) { if (o.baud != 9600) return; float ph = p.oph + p.f.outPhOff, ec = p.oec * p.f.outEcGain; if (p.tamper) { Inputs t = s; t.outPh = ph; t.outEc = ec; p.tamper(t); ph = t.outPh; ec = t.outEc; } if (!(probeDead & 8)) probe(o, q, 1, false, ph); if (!(probeDead & 16)) probe(o, q, 2, true, ec); return; }
    if (lineCut || (o.baud != 38400 && o.id != 3)) return; if (!(dead & 1) && r.sb.serve(q, 1, a)) answer(o, a, 2); if (!(dead & 2) && r.wb.serve(q, 10, a)) answer(o, a, 2); for (int i = 0; i < 4; i++) if (!(dead >> (2 + i) & 1) && r.lt[i].serve(q, 20 + i, a)) answer(o, a, 2); if (!(probeDead & 1)) probe(o, q, 2, false, s.ph1); if (!(probeDead & 2)) probe(o, q, 3, false, s.ph2); if (!(probeDead & 4)) probe(o, q, 4, true, s.ec); for (int i = 0; i < 6; i++) if (!(kitDead >> i & 1) && i != p.f.zoneLost && kit[i].serve(q, 40 + i, a)) answer(o, a, 2); }
};
static World* W;
static void advance(uint64_t us) { uint64_t e = simUs + us; while (W->nextMs <= e) { simUs = W->nextMs; W->nextMs += 1000; W->milli(); } simUs = e; }
static void onLine(FakeOpta& o, const std::vector<uint8_t>& b) { W->line(o, b); }
static void onCable(FakeOpta& from, const std::vector<uint8_t>& b) { if (!W->cableCut) (from.id == 1 ? gB : gA).udpIn.push_back(b); }
static bool longRun = false;
static bool wasMains = true; static void onB();
static void offA(bool mains = true) { wasMains = mains; if (mains) { W->r.sb = ndmb::Sb1(); W->powerB = false; memset(gB.relay, 0, sizeof gB.relay); for (auto& k : W->kit) k = KitBoard(k.kit.s); for (int i = 0; i < 6; i++) W->kitPulses[i] = 0; W->p.hbAge = 9; } W->powerA = false; memset(gA.out, 0, sizeof gA.out); gA.line = Wire(); gA.udpIn.clear(); }
static void onA(bool clockLost = false) { using namespace mainOpta; W->powerA = true; gA.bootMs = longRun ? 0 : (uint32_t)(simUs / 1000); if (clockLost) gA.rtc = 0; textN = lineN = osOutN = osInN = 0; noAnswer = false; told = 0; new (&hw) mainOpta::Hw(); new (&machine) ndmf::Machine<mainOpta::Hw>(hw, ndmf::ONE_LINE); mainOpta::setup(); if (wasMains) onB(); }
static void wake();
static void onB() { using namespace safeOpta; W->powerB = true; gB.line = Wire(); gB.udpIn.clear(); gB.bootMs = gA.bootMs; osOutN = osInN = 0; new (&safety) ndmf::Safety<safeOpta::Hw>(hw); safeOpta::setup(); }
static void run(double sec, int us = 1000) { uint64_t end = simUs + (uint64_t)(sec * 1e6); int k = 0; while (simUs < end) { k++; if (W->powerA && !W->frozen) { mainOpta::loop(); if (!gA.usbStuck) mainOpta::screenStep(); if (k % 5 == 0) mainOpta::cableStep(); } if (W->powerB) { safeOpta::loop(); if (k % 5 == 0) safeOpta::cableStep(); } advance(us); } }
// a machine that is in use, or a new one with empty tanks. After every switch-on a person has to press Reset; that is done here, and its message forgotten, so the cases can count what comes after
static void start(bool used = true, float alk = 1.5f, bool clock = true, uint32_t boot = 0) { static World* old = 0; delete old; old = W = new World(); gA = FakeOpta(); gB = FakeOpta(); gA.id = 1; gB.id = 2; simUs = (uint64_t)boot * 1000; W->nextMs = simUs + 1000; if (clock) { gA.rtc = 1798178400; gA.rtcAt = simUs; }                    // 6 o'clock in the morning
  setup(M.c, W->p, 6, alk); if (!used) { Res f; fresh(f, alk); W->p.t.v = 0; W->p.brk = 0; for (int i = 0; i < 3; i++) W->p.stock[i] = 0, W->p.plain[i] = true; memcpy(W->p.tube, f.p.tube, sizeof f.p.tube); W->r.fresh(); } W->p.ownLink = true; W->pins(); Rig& r = W->r; for (int i = 0; i < 40; i++) { r.real = W->s; r.feel(W->s, .1f); }
  longRun = boot; wasMains = true; onA(); if (used) { Plant tmp; setup(M.c, tmp, 6, alk); M.c.cfgSum = 0; M.c.newBottle(0); M.c.newBottle(1); } run(9); wake(); M.c.nlog = 0; }
static bool till(std::function<bool()> f, double sec, int us = 1000) { for (double t = 0; t < sec; t += .5) { if (f()) return true; run(.5, us); } return f(); }
static bool alarm(int a) { return raised(M.c, a); }
static bool safe() { const Plant& p = W->p; return !p.abViol && !p.acidBase && !p.baseInBatch && !p.fineBad && !p.fineBase && !p.concAlone && !p.twoLights && !p.badLight && p.maxLevel < 22 && p.floorL <= 2 && p.wrongL <= 2 && p.wandFloor <= 2 && p.badAcidL <= .5f && p.zoneEcRatio < 1.35f; }
static void flags() { const Plant& p = W->p; fprintf(stderr, "ab %d acidbase %d basebatch %d finebad %d finebase %d conc %d lights %d %d max %.1f floor %.2f wrong %.2f wand %.2f acid %.2f ratio %.2f\n", p.abViol, p.acidBase, p.baseInBatch, p.fineBad, p.fineBase, p.concAlone, p.twoLights, p.badLight, p.maxLevel, p.floorL, p.wrongL, p.wandFloor, p.badAcidL, p.zoneEcRatio); }
static bool off() { const Outputs& o = W->p.o; bool x = o.source || o.inlet || o.fillValve || o.concValve || o.series || o.wand || o.drain || o.pumpC > 0 || o.pumpW > 0; for (int i = 0; i < NZ; i++) x |= o.zone[i]; for (int i = 0; i < NP; i++) x |= o.dose[i]; return !x; }
static void ask(const char* l) { gA.fromUsb += l; gA.fromUsb += "\n"; run(.3); }
static void press() { W->reset = true; run(.3); W->reset = false; run(.3); }
static void wake() { run(4); press(); ask("ack 13"); }                                         // Reset, and OK on the message about the power cut
static void show();
static int pass = 0, tot = 0; static void row(const char* id, const char* n, bool ok, const char* f, double a = 0, double b = 0, double c = 0, double d = 0) { char e[300]; snprintf(e, sizeof e, f, a, b, c, d); if (!ok) { show(); flags(); } tot++; pass += ok; printf("%s,\"%s\",%s,\"%s\"\n", id, n, ok ? "PASS" : "FAIL", e); fflush(stdout); }
static int only = 0; static bool want(int k) { return !only || only == k; }
static void show() { fprintf(stderr, "t=%.1f st=%d zone=%d L=%.2f boards=%d uncal=%d alarms:", simUs / 1e6, M.c.st, M.c.zone, M.in.scale_kg, M.in.boards, M.in.uncal); for (int a = 1; a < AL_COUNT; a++) if (M.c.active[a]) fprintf(stderr, " %d(%d)", a, M.c.alarmZone[a]); for (int i = 0; i < M.c.nlog && i < 64; i++) fprintf(stderr, " log %u:%d(%d)", M.c.log[i].t, M.c.log[i].alarm, M.c.log[i].zone); fprintf(stderr, "\n"); }
#include "cases.h"
// ./tf serve: the program runs on, ten times as fast as real time, with its USB cable on standard input and output. check_screen_link.py puts the real screen server behind it
#include <poll.h>
#include <unistd.h>
static int serve() { start(true, 1.5f, false); gA.usbKeep = true; std::string sent; char b[256]; for (;;) { struct pollfd q = {0, POLLIN, 0}; if (poll(&q, 1, 0) > 0) { ssize_t k = read(0, b, sizeof b); if (k <= 0) return 0; gA.fromUsb.append(b, k); } run(.5); if (!gA.usbAll.empty()) { sent.swap(gA.usbAll); gA.usbAll.clear(); for (size_t i = 0; i < sent.size();) { ssize_t k = write(1, sent.data() + i, sent.size() - i); if (k <= 0) return 0; i += k; } } usleep(50000); } }
int main(int n, char** a) { if (n > 1 && !strcmp(a[1], "serve")) return serve(); only = n > 1 ? atoi(a[1]) : 0; printf("id,case,result,evidence\n"); cases(); fprintf(stderr, "%d of %d passed\n", pass, tot); return pass != tot; }
