// The part of the main controller's program that joins the controller core (../core) to a real machine: inputs, outputs, data lines, memory, the link to the safety controller, and the screen.
// Portable C++11, no heap. What belongs to one kind of controller only is in its own folder (main/, safety/) and is kept thin. Tested on a PC with the simulated machine, never on a real controller.
#pragma once
#include "ndm3_core.h"
#include "bridge.h"
#include "boards2.h"
#include "store.h"
#include "screen.h"
#include "journal.h"
namespace ndmf {
using ndmb::Frame;
// terminals Q1 to Q25 in the order of diagrams/signal_list.csv
enum { Q_SVS, Q_IV, Q_FV, Q_CV, Q_RV, Q_SV, Q_WV, Q_ZV, Q_DRAIN = Q_ZV + NZ, Q_AIR, Q_AIR_BC, Q_AIR_A, Q_RED, Q_AMBER, Q_GREEN, Q_HORN, Q_BEAT, Q_K3, NQ };
inline void toTerminals(const Outputs& o, bool* q) { q[Q_SVS] = o.source; q[Q_IV] = o.inlet; q[Q_FV] = o.fillValve; q[Q_CV] = o.concValve; q[Q_RV] = o.recirc; q[Q_SV] = o.series; q[Q_WV] = o.wand; for (int i = 0; i < NZ; i++) q[Q_ZV + i] = o.zone[i]; q[Q_DRAIN] = o.drain; q[Q_AIR] = o.air; q[Q_AIR_BC] = o.stirBC; q[Q_AIR_A] = o.stirA; q[Q_RED] = o.red; q[Q_AMBER] = o.amber; q[Q_GREEN] = o.green; q[Q_HORN] = o.horn; q[Q_BEAT] = o.heartbeat; q[Q_K3] = o.baseSel; }
// what the terminals say. Contacts are closed (true) in the good state, so a cut wire reads as bad: high switch dry, tray dry, safety relay on, outlet check well
struct Pins { uint32_t pulses[3]; bool highDry, trayDry, safety, reset, wand, osFine, press; float busV, boxC, roomC; uint8_t dogs; };                    // dogs: see Inputs
static const float PULSES_PER_L = 2200;                                                       // Gems FT-110, by its data sheet; then corrected by the water test of the first start
// A contact counts after three equal readings, 30 ms
struct Contact { bool on = false; int n = 0; bool take(bool x) { if (x == on) n = 0; else if (++n >= 3) { on = x; n = 0; } return on; } };
// ------------------------------------------------------------------ data lines: one question at a time on each, in the order of urgency
enum Kind { K_SB, K_WB, K_LT, K_PH, K_EC, K_KIT };
struct Device { uint8_t kind, idx, adr, port; uint16_t every, wait; uint32_t due; uint16_t missed; uint32_t good; bool use; };       // every: ms between questions. wait: ms for an answer
static const int PROGRAM = 13;                                                                 // one more for every program that leaves this folder; an update checks it after loading
struct Lines { int ports; uint8_t boards, probes, kits; };                                     // which port each group is on
static const Lines ONE_LINE = {1, 0, 0, 0}, THREE_LINES = {3, 0, 1, 2};                       // the bought controller has one RS-485 port, our own board PLC-1 has three
static const uint8_t PROBE_ADR[3] = {2, 3, 4};                                                 // AT-01A, AT-01B, AT-02: must be given to the probes before they are wired in, address 1 is the pump board
struct Kit { uint16_t flags = 0, seq = 0; bool valid = false; float level = 0, ph = 0, ec = 0, temp = 0, arrived = 0; uint32_t heard = 0, fresh = 0; bool any = false; };
struct Probe { float v = 0, temp = 0; uint32_t heard = 0; bool any = false; };
struct Record { Controller::Nv nv; uint32_t wall; };
// H is the controller's own layer:
//   uint32_t ms(); bool read(Pins&); bool write(const bool* q)          false: an input or output module did not answer
//   void send(int port, const uint8_t*, int); int receive(int port, uint8_t*, int most)
//   void osSend(const uint8_t*, int); int osReceive(uint8_t*, int most)   one whole message or nothing
//   uint32_t wall()   local time in seconds, 0 when the clock was never set; void setWall(uint32_t)
//   and for the store: read(at, to, n), write(at, from, n), erase(at)
template <class H> class Machine {
 public:
  Controller c; Inputs in; ndmb::B1Master boards; ndmb::Bridge bridge; ndmb::OsLink link; Screen screen; Store<H> store; Diary<H> diary; Device dev[17]; Kit kit[NZ]; Probe probe[3]; bool q[NQ]; bool restored = false; uint32_t slowest = 0, badAnswers = 0, asked = 0, busyMs = 0;   // slowest: longest pause between two orders to the pump board, ms
  Machine(H& h, const Lines& l) : store(h), diary(h), hw(h), lines(l) { memset(&in, 0, sizeof in); memset(q, 0, sizeof q); memset(&pins, 0, sizeof pins); memset(old, 0, sizeof old); memset(&saved, 0, sizeof saved); int n = 0; auto add = [&](int kind, int idx, int adr, int port, int every, int wait) { Device d = {(uint8_t)kind, (uint8_t)idx, (uint8_t)adr, (uint8_t)port, (uint16_t)every, (uint16_t)wait, 0, 0, 0, true}; dev[n++] = d; };
    add(K_SB, 0, 1, l.boards, 100, 20); add(K_WB, 0, 10, l.boards, 100, 20); for (int i = 0; i < 4; i++) add(K_LT, i, 20 + i, l.boards, 400, 20); for (int i = 0; i < 3; i++) add(i < 2 ? K_PH : K_EC, i, PROBE_ADR[i], l.probes, 500, 60); for (int i = 0; i < NZ; i++) add(K_KIT, i, 40 + i, l.kits, 2000, 20);
    for (int i = 0; i < 3; i++) { cur[i] = -1; again[i] = false; at[i] = freeAt[i] = 0; } cropPlan(c.cfg, 6); }
  // once after the start, with every output off. watchdog: the start came from the controller's own watchdog
  void begin(bool watchdog) { Record r; last = lastRead = lastOrder = bootAt = hw.ms(); restored = store.begin(&r, sizeof r); uint32_t w = hw.wall(); if (restored) { bool known = w && r.wall && w >= r.wall && w - r.wall < 400u * 86400u; c.restore(r.nv, watchdog, known ? w - r.wall : 0); offBefore = known ? 0 : r.wall; } diary.begin(c, w, restored, watchdog); day = w / 86400; for (int i = 0; i < 17; i++) dev[i].due = bootAt; for (int i = 0; i < 3; i++) freeAt[i] = bootAt; hw.write(q); }
  // call it as often as possible
  void poll() { uint32_t t = hw.ms(); if (t - lastRead >= 10) { lastRead = t; Pins p = pins; bool ok = hw.read(p); module(0, ok); if (ok) contacts(p); } talk(); os(); if (t - last >= 100) { uint32_t n = t - last >= 1000 ? t - last : 100; last += n; tick(n); } }
  // one line from the screen computer
  bool command(const char* l) { if (!strncmp(l, "clock ", 6)) { uint32_t v = 0; for (const char* p = l + 6; *p >= '0' && *p <= '9'; p++) v = v * 10 + (*p - '0'); if (v < 1700000000u) return false; setClock(v); return true; } if (!strncmp(l, "journal ", 8)) { uint32_t v = 0; int k = 0; for (const char* p = l + 8; *p >= '0' && *p <= '9'; p++, k++) v = v * 10 + (*p - '0'); if (!k || k > 9 || l[8 + k]) return false; pageAt = v; pageWaits = true; return true; } return screen.command(c, in, l); }
  // a page of the diary for the screen computer, from the number it asked for. It asks again from the last number, so nothing is lost when the cable was out
  bool pageWaits = false;
  void page(Text& t) { pageWaits = false; uint32_t n = pageAt < diary.j.oldest() ? diary.j.oldest() : pageAt, e = diary.j.end(); t.s("{\"journal\":").i((long)n).s(",\"lines\":["); for (int k = 0; k < 30 && n < e && t.n < t.cap - 400; k++, n++) { t.s(k ? ",\"" : "\""); diary.line(t, n); t.c('"'); } t.s("],\"next\":").i((long)n).s(",\"end\":").i((long)e).s("}\n"); }
  void status(Text& t) const { char x[240]; Text e(x, sizeof x); e.s(",\"real\":1,\"clock\":").i(hw.wall() ? 1 : 0).s(",\"modules\":").i(!dead()).s(",\"os\":").i(link.alive).s(",\"wstop\":").i(link.waterTrip).s(",\"probes\":[").i(alive(0)).c(','); e.i(alive(1)).c(','); e.i(alive(2)).c(']'); e.s(",\"saves\":").i((long)store.writes); e.s(",\"prog\":").i(PROGRAM); e.s(",\"jend\":").i(diary.j.on ? (long)diary.j.end() : 0); More m = {c.sec / 3600.f, 1, pins.safety, q[Q_SVS], pins.wand, x}; screen.json(t, c, in, m); }
  bool dead() const { return missing[0] >= 3 || missing[1] >= 3; }                                                    // an input or output module is silent: three readings or orders in a row
  bool alive(int p) const { return probe[p].any && hw.ms() - probe[p].heard < 3000; }
  bool resting() const { for (int i = 0; i <= Q_AIR_A; i++) if (q[i]) return false; return !q[Q_K3] && c.out.pumpC <= 0 && c.out.pumpW <= 0; }   // no valve, pump or relay has power
  uint32_t kitClock() const { uint32_t w = hw.wall(); return w ? w : c.sec; }
 private:
  H& hw; Lines lines; Pins pins; Contact in_[7]; uint32_t old[3]; bool first = true; float win[3][5] = {{0}}; int wi = 0; uint32_t last = 0, lastRead = 0, lastOrder = 0, osAt = 0, day = 0, offBefore = 0, savedAt = 0, triedAt = 0; int missing[2] = {0, 0}; bool resetWas = false; Controller::Nv saved; bool any = false; float dayRun = 0, w1 = 0; uint32_t pageAt = 0;
  int cur[3]; bool again[3]; uint32_t at[3], freeAt[3]; Frame got[3];
  void module(int way, bool ok) { int& m = missing[way]; m = ok ? 0 : m < 1000 ? m + 1 : m; }       // reading and writing are counted apart: only one module has inputs
  void contacts(const Pins& p) { memcpy(pins.pulses, p.pulses, sizeof p.pulses); pins.busV = p.busV; pins.boxC = p.boxC; pins.roomC = p.roomC; pins.dogs = p.dogs; pins.highDry = in_[0].take(p.highDry); pins.trayDry = in_[1].take(p.trayDry); pins.safety = in_[2].take(p.safety); pins.reset = in_[3].take(p.reset); pins.wand = in_[4].take(p.wand); pins.osFine = in_[5].take(p.osFine); pins.press = in_[6].take(p.press); }
  void setClock(uint32_t v) { uint32_t w = hw.wall(); if (!w && v < offBefore) return;                      // earlier than the last thing in memory: that clock is wrong
    if (!w && offBefore) { uint32_t off = v > offBefore ? v - offBefore : 0, up = hw.ms() / 1000; if (off < 400u * 86400u && off > up) c.offTime(off - up); } offBefore = 0; if (!w || (v > w ? v - w : w - v) > 5) hw.setWall(v); if (!w) day = v / 86400; }
  void tick(uint32_t n) { float dt = n * .001f; boards.tick(dt); link.tick(dt, pins.osFine); ndmb::Bridge::readings(boards, in); in.stock_L[T_EC] = c.bottle[0]; in.stock_L[T_BASE] = c.bottle[1]; if (dead()) in.boards |= 64; if (store.failed > 2) in.boards |= 128;
    float f[3]; for (int i = 0; i < 3; i++) { win[i][wi] = first ? 0 : (pins.pulses[i] - old[i]) * (100.f / n); old[i] = pins.pulses[i]; f[i] = 0; for (int k = 0; k < 5; k++) f[i] += win[i][k]; f[i] *= 120 / PULSES_PER_L; } wi = (wi + 1) % 5; first = false; in.flowIn_Lpm = f[0]; in.flowConc_Lpm = f[1]; in.flowWater_Lpm = f[2];   // the last half second. No pulse is lost, so the litres are right
    in.highSwitch = !pins.highDry; in.leak = !pins.trayDry; in.estopOK = pins.safety; in.reset = pins.reset; in.wandTrigger = pins.wand; in.press_bar = pins.press ? 3 : 0; in.volts = pins.busV; in.panelC = pins.boxC; in.roomC = pins.roomC; in.dogs = pins.dogs;
    // a silent pH probe must never look like a good one, nor two silent probes like two that agree
    in.ph1 = alive(0) ? probe[0].v : 0; in.ph2 = alive(1) ? probe[1].v : 14; in.ec = alive(2) ? probe[2].v : 0; in.temp = alive(2) ? probe[2].temp : alive(0) ? probe[0].temp : alive(1) ? probe[1].temp : 0; in.outPh = link.ph; in.outEc = link.ec;
    uint32_t t = hw.ms(); for (int i = 0; i < NZ; i++) { Inputs::Zone& z = in.zone[i]; const Kit& k = kit[i]; bool leak = k.flags & 1; bool fresh = k.any && !k.seq;       // just switched on, first measurement still running: treated as full, so it gets nothing yet and raises no alarm
      z.online = k.any && t - k.heard < 10000 && (k.valid || leak || fresh) && (t - k.fresh < 1200000 || leak); z.leak = leak; z.level_L = fresh ? c.cfg.z[i].tank_L : k.level; z.ec = k.ec; z.ph = k.ph; z.arrived_L = k.arrived; z.seq = k.seq; }
    if (in.reset && !resetWas) link = ndmb::OsLink(); resetWas = in.reset; c.outletTrip = link.outletTrip; if ((w1 += dt) >= 1) { screen.watch(in, w1); w1 = 0; }
    uint32_t w = hw.wall(); if (w ? w / 86400 != day : (dayRun += dt) >= 86400) { day = w / 86400; dayRun = 0; c.newDay(); }
    if (starting) { if ((!boards.sick() && alive(0) && alive(1) && alive(2) && osSeen && pins.osFine && asked1()) || hw.ms() - bootAt > 5000) starting = false; else { link = ndmb::OsLink(); module(1, hw.write(q)); return; } } clock += n; c.tick(clock, in);                      // the core gets its own even clock, so a late loop never makes a pump run longer than the core knows
    Outputs o = c.out; if (dead()) { memset(&o, 0, sizeof o); o.op = 0; o.red = o.horn = true; }     // without its modules nothing may run. The watchdog pulse stops too, so relays K1 and K2 drop within a second
    diary.watch(c, in, w, link.ph, link.ec); keep(); toTerminals(o, q); module(1, hw.write(q)); bridge.orders(boards, o, c.cfg); dev[0].due = hw.ms(); }
  bool asked1() const { for (int i = 0; i < 17; i++) if (dev[i].kind == K_KIT && c.cfg.z[dev[i].idx].enabled && !dev[i].good && dev[i].missed < 2) return false; return true; }
  bool starting = true, osSeen = false; uint32_t clock = 1000, bootAt = 0;                                   // after the start every board gets up to 5 s to answer before anybody calls it silent. Until then nothing runs
  // ------------ memory: at once when something changed that must not be forgotten, otherwise every 10 minutes
  void keep() { Controller::Nv n = c.save(); bool ch = !any || n.dirty != saved.dirty || n.ball != saved.ball || n.st != saved.st || n.primed != saved.primed || n.safeOk != saved.safeOk || n.fineOff != saved.fineOff || n.onlyWater != saved.onlyWater || n.recipes != saved.recipes || n.safeT != saved.safeT || n.cleanT != saved.cleanT || n.alk != saved.alk || memcmp(n.locked, saved.locked, sizeof n.locked) || memcmp(n.blocked, saved.blocked, sizeof n.blocked) || memcmp(n.cal, saved.cal, sizeof n.cal) || memcmp(n.z, saved.z, sizeof n.z);
    if (ch || c.sec - savedAt >= 600) { Record r; memset(&r, 0, sizeof r); r.nv = n; r.wall = hw.wall(); store.save(&r, sizeof r); saved = n; any = true; savedAt = c.sec; } else if (resting() && (store.failed < 3 || c.sec - triedAt >= 60)) { triedAt = c.sec; if (!store.prepare()) diary.j.prepare(); } }
  // ------------ safety controller: a message every 200 ms
  void os() { uint8_t b[16]; int n = hw.osReceive(b, sizeof b); if (n > 0) { Frame f; for (int i = 0; i < n; i++) f.u8(b[i]); link.got(f); osSeen = true; } uint32_t t = hw.ms(); if (t - osAt < 200) return; osAt = t; bool crop = c.cropDelivery(); Frame f = ndmb::OsLink::ask(c.rawLimit(), crop, c.out.testStop, c.out.series && !crop, c.calOut.gain, c.calOut.off); hw.osSend(f.b, f.n); }
  // ------------ data lines
  Frame question(const Device& d) { switch (d.kind) { case K_SB: return boards.askSb(); case K_WB: return boards.askWb(); case K_LT: return boards.askLt(d.idx); case K_PH: case K_EC: return ndmb::askProbe(d.adr, d.kind == K_EC); default: { uint32_t k = kitClock(); uint32_t h = (k / 3600 + 24 - 6) % 24; bool w = hw.wall() != 0; float share = !w ? .05f : h < 14 ? .1122f * sinf(3.14159f * (h + .5f) / 14) : 0;                  // the plants' day: 6 to 20 o'clock
        uint16_t r[4] = {(uint16_t)(k >> 16), (uint16_t)k, c.kitMode(d.idx), (uint16_t)(share * 10000 + .5f)}; return ndmb::ask(d.adr, r, 4, 9); } } }
  static int answerSize(int kind) { switch (kind) { case K_SB: return 25; case K_WB: return 21; case K_LT: return 13; case K_PH: return 9; case K_EC: return 11; default: return 23; } }
  bool take(Device& d, const Frame& f) { uint32_t t = hw.ms(); switch (d.kind) { case K_SB: { uint32_t e = boards.seen(0); boards.gotSb(f); return boards.seen(0) != e; } case K_WB: { uint32_t e = boards.seen(1); boards.gotWb(f); return boards.seen(1) != e; } case K_LT: { uint32_t e = boards.seen(2 + d.idx); boards.gotLt(d.idx, f); return boards.seen(2 + d.idx) != e; }
      case K_PH: case K_EC: { Probe& p = probe[d.idx]; if (!ndmb::readProbe(f, d.adr, d.kind == K_EC, p.v, p.temp)) return false; p.heard = t; p.any = true; return true; }
      default: { uint16_t r[9]; if (!ndmb::readAnswer(f, d.adr, 0x17, r, 9)) return false; Kit& k = kit[d.idx]; if (!k.any || r[8] != k.seq) k.fresh = t; k.any = true; k.heard = t; k.flags = r[0]; k.valid = r[1]; k.level = r[2] * .1f; k.ph = r[3] * .01f; k.ec = r[4] * .01f; k.temp = r[5] * .1f; k.arrived = ndmb::join(r[6], r[7]) * .01f; k.seq = r[8]; return true; } } }
  int pause(const Device& d) const { if (d.kind == K_KIT) { if (!c.cfg.z[d.idx].enabled) return 0; if (d.missed > 4) return 10000; if (c.st == DELIVER && c.zone == d.idx) return 500; } else if (d.missed > 10 && d.kind != K_SB) return d.every * 4; return d.every; }   // whoever stays silent is asked less often, so it does not hold up the others
  void talk() { for (int p = 0; p < lines.ports; p++) { uint32_t t = hw.ms(); uint8_t b[32]; int n = hw.receive(p, b, sizeof b); int& k = cur[p];
      if (k >= 0) { Device& d = dev[k]; for (int i = 0; i < n; i++) got[p].u8(b[i]); int full = answerSize(d.kind); bool done = got[p].n >= full, late = t - at[p] > (uint32_t)d.wait + (lines.ports == 1 ? 12 : 30); if (!done && !late) continue; busyMs += t - at[p];
        got[p].n = done ? full : got[p].n; if (done && take(d, got[p])) { d.missed = 0; d.good++; again[p] = false; k = -1; freeAt[p] = t + 2; continue; }
        badAnswers++; freeAt[p] = t + (late ? 2 : 6); if (!again[p] && d.missed < 5) { again[p] = true; d.due = t; } else { again[p] = false; if (d.missed < 1000) d.missed++; } k = -1; continue; }                          // a damaged or missing answer is asked for once more at once
      if ((int32_t)(t - freeAt[p]) < 0) continue; int best = -1; int32_t most = -1; for (int i = 0; i < 17; i++) { Device& d = dev[i]; if (d.port != p || !pause(d)) continue; int32_t over = (int32_t)(t - d.due); if (over < 0) continue; int32_t u = d.kind == K_SB ? 0x7FFFFFFF : over * 1000 / d.every; if (u > most) { most = u; best = i; } }
      if (best < 0) continue; Device& d = dev[best]; if (d.kind == K_SB) { if (d.good && t - lastOrder > slowest) slowest = t - lastOrder; lastOrder = t; d.due = t + 100; } else d.due = t + pause(d); Frame f = question(d); got[p] = Frame(); k = best; asked++; hw.send(p, f.b, f.n); at[p] = hw.ms(); } }
};
}  // namespace ndmf
