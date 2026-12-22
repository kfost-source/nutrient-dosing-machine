// The board programs between the controller core and the simulated machine: every value and every order goes through a real frame on the simulated data line. Simulation only.
#pragma once
#include "boards2.h"
#ifndef RATE
#define RATE 10
#define AVG 4
#endif
struct Rig {
  // what the real scales and strips are like. The boards know it only after they were calibrated
  int32_t zero[2] = {-95000, 412000}; float per[2] = {1.12e-5f, 2.4e-6f}, onScale[2] = {0, 0}; ndmb::StripCal tru[4]; int opWas = 0;   // onScale: a known weight that a person has put on it, kg
  ndmb::Sb1 sb; ndmb::Wb1 wb; ndmb::Strip lt[4]; ndmb::B1Master m; bool ready = false; int k = 0; float acc[ndm3::NP], left = 0; int lastCh = -1; uint32_t seed = 7;
  int dead = 0, badFrames = 0; float rate = RATE; bool keepPower = false, fault = false, jam = false;                    // dead: one bit per board, pump board, scales, strips A, B, C, water. badFrames: damaged frames in a thousand
  Rig() { wb.avg = AVG; memset(acc, 0, sizeof acc); for (int i = 0; i < 2; i++) { wb.cal[i].zero = zero[i]; wb.cal[i].kgPerCount = per[i]; wb.cal[i].ok = true; } for (int i = 0; i < 4; i++) { ndmb::StripCal c = {3.1f, 5.4f, 4.2f, .035f, i < 3 ? 260.f : 160.f, true}; lt[i].cal = tru[i] = c; } }
  // a machine that was never set up: every board as it comes from the factory
  void fresh() { for (int i = 0; i < 2; i++) wb.cal[i].ok = false, wb.cal[i].zero = 0, wb.cal[i].kgPerCount = 0; for (int i = 0; i < 4; i++) { float sp = tru[i].span; tru[i].pfPerMm = .031f + .002f * i; tru[i].level0 += .3f * i; memset(&lt[i].cal, 0, sizeof lt[i].cal); lt[i].cal.span = sp; } }
  int rnd(int n) { seed = seed * 1103515245u + 12345u; return (int)((seed >> 16) % n); }
  ndmb::Frame wire(ndmb::Frame f) { if (badFrames && rnd(1000) < badFrames) f.b[rnd(f.n)] ^= 1 << rnd(8); return f; }
  // a damaged or missing answer is asked for once more at once: a question and its answer take 5 ms
  void talk() { using namespace ndmb; Frame a; int i = k % 4; for (int n = 0; n < 2; n++) { uint32_t e = m.seen(0); if (!(dead & 1) && sb.serve(wire(m.askSb()), 1, a)) m.gotSb(wire(a)); if (m.seen(0) != e) break; } for (int n = 0; n < 2; n++) { uint32_t e = m.seen(1); if (!(dead & 2) && wb.serve(wire(m.askWb()), 10, a)) m.gotWb(wire(a)); if (m.seen(1) != e) break; }
    for (int n = 0; n < 2; n++) { uint32_t e = m.seen(2 + i); if (!(dead & (4 << i)) && lt[i].serve(wire(m.askLt(i)), 20 + i, a)) m.gotLt(i, wire(a)); if (m.seen(2 + i) != e) break; } k++; }
  // the sensors of the machine as the boards see them, for dt seconds
  void feel(const ndm3::Inputs& in, float dt) { using namespace ndmb; for (int i = 0; i < 4; i++) { const TankTable& t = i < 3 ? STOCK_TANK : WATER_TANK; float v = fmaxf(0, i < 3 ? in.stock_L[i] : in.break_L), h = v > .02f ? t.height(v) : 0, wet = v > .02f ? 20 : 0, pull = .95f, drift = .4f; const StripCal& c = tru[i]; lt[i].tick(dt); lt[i].reading(c.level0 + drift + fminf(h, c.span) * c.pfPerMm * pull, c.liquid0 + drift + wet * c.pfPerMm * pull, c.air0 + drift); }
    wb.tick(dt); float t = dt; while (t > 0) { if (wb.channel != lastCh) { lastCh = wb.channel; left = 4 / rate; } if (left > t) { left -= t; break; } t -= left; left = 1 / rate; int c = wb.channel; float kg = (c ? in.acid_kg : in.scale_kg) + onScale[c]; wb.conversion((int32_t)lroundf(kg / per[c]) + zero[c]); } }
  void sense(ndm3::Inputs& in) { using namespace ndm3; if (!ready) { ready = true; Outputs o; memset(&o, 0, sizeof o); for (int i = 0; i < 40; i++) { feel(in, .1f); talk(); m.tick(.1f); } }
    feel(in, .1f); m.tick(.1f); real = in; const ndmb::B1Data& d = m.d; in.scale_kg = d.tankKg; in.acid_kg = d.acidKg; in.stock_L[T_ACID] = d.acidKg / 1.03f; for (int i = 0; i < 3; i++) in.stock_L[i] = ndmb::STOCK_TANK.litres(d.stripMm[i]); in.break_L = ndmb::WATER_TANK.litres(d.stripMm[3]); in.ampsC = d.ampsC; in.ampsW = d.ampsW; in.boards = m.sick(); in.uncal = m.uncal(); in.opDone = (uint8_t)m.opResult(); }
  ndm3::Inputs real;
  // orders out, then 100 ms of the pump board; o becomes what the pumps and lights really do
  void act(ndm3::Outputs& o, const ndm3::Config& cfg, bool frozen, bool power, bool k4) { using namespace ndm3; int p = -1; float q = 0; for (int i = 0; i < NP; i++) if (o.dose[i]) { p = i; q = i == P_BASE ? o.baseMlMin : i == P_FINE ? o.fineMlMin : cfg.pumpMlps[i] * 60; } uint8_t l = 0; for (int i = 0; i < NT; i++) l |= o.light[i] << i; l |= o.inside << 7;
    if (!frozen && o.op && !opWas) { using namespace ndmb; int w = o.opWhere; m.calStep(w, o.op, w < 2 ? (uint16_t)(o.opValue * 1000 + .5f) : o.opValue > 0 ? (uint16_t)((w < 5 ? STOCK_TANK : WATER_TANK).height(o.opValue) * 10 + .5f) : 0); } opWas = o.op;
    if (!frozen) { m.order(p, q, o.pumpC, o.pumpW, l); talk(); } float ml0[NP], dc = 0, dw = 0; memcpy(ml0, sb.ml, sizeof ml0); ndmb::Sb1In s; memset(&s, 0, sizeof s); s.ampsC = real.ampsC; s.ampsW = real.ampsW; if (jam && sb.out.dutyC > 0) s.ampsC = 9; s.driverFault = fault; float v = power || keepPower ? 24 : 0; s.vF5 = s.vF6 = s.vF7 = v; s.vBase = o.baseSel && k4 ? v : 0; s.vAcid = o.baseSel ? 0 : v; s.vFine = !o.baseSel && k4 ? v : 0;
    if (dead & 1) { memset(o.dose, 0, sizeof o.dose); o.pumpC = o.pumpW = 0; memset(o.light, 0, sizeof o.light); return; }
    int n = p >= 0 || o.pumpC > 0 || o.pumpW > 0 || sb.out.dutyC > 0 || sb.out.dutyW > 0 || sb.out.doseEn || sb.faults ? 10 : 1; for (int i = 0; i < n; i++) { sb.tick(.1f / n, s); dc += sb.out.dutyC / n; dw += sb.out.dutyW / n; }   // 10 ms steps while anything turns
    float base = 0, fine = 0; for (int i = 0; i < NP; i++) { const float r[NP] = {5, 5, 5, 1, 1, 0, 0}; float d = sb.ml[i] - ml0[i]; o.dose[i] = false; if (i == P_BASE) { base = d; o.dose[i] = d > 0; continue; } if (i == P_FINE) { fine = d; o.dose[i] = d > 0; continue; } if (d > 0) acc[i] += d; else if (sb.turning() >= 0 && sb.turning() != i) acc[i] = 0; if (acc[i] >= r[i] * .0999f) { acc[i] -= r[i] * .1f; o.dose[i] = true; } }
    o.baseMlMin = base * 600; o.fineMlMin = fine * 600; o.pumpC = dc; o.pumpW = dw; for (int i = 0; i < NT; i++) o.light[i] = sb.out.lights >> i & 1; o.inside = sb.out.lights >> 7; }
};
