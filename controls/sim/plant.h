// Plant model shared by the fault tests (sim.cpp) and the live demo (live.cpp). Simulation only.
#pragma once
#include "pr02_core.h"
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
using namespace pr02;
struct Faults { int deadPump = -1; bool lowA = false, zvOpen = false, inOpen = false, leak = false, dry = false, noWater = false, estop = false, freeze = false, ssrInlet = false; int zvClosed = -1, zoneLost = -1; float phDrift = 0, ecGain = 1, overdose = 1, volts = 25.2f, ltStuck = -1; };
struct Plant {
  Faults f; float L = 0.1f, ml[NP] = {0}, ph = 7.4f, stock[NP] = {7.6f, 7.6f, 7.6f, .9f, .9f, 0, .9f}, zl[NZ], got[NZ] = {0}, use[NZ], area[NZ], tank[NZ], tray = 0, drainL = 0, src = 0.35f, ecm = .35f, phm = 7.4f; bool abViol = false, acidBase = false, mcr = true, hiLatched = false, hbLast = false; float hbAge = 0; double maxLevel = 0, zoneEcMax = 0; Outputs o;
  float ec() const { const float k[NP] = {.105f, .105f, .075f, 0, .105f, 0, 0}; float e = src; if (L > .05f) for (int i = 0; i < NP; i++) e += k[i] * ml[i] / L; return e; }
  void step(const Outputs& cmd, float dt, float demand) {
    o = cmd; bool hi = L > 21.0f; if (hi) hiLatched = true; if (cmd.heartbeat != hbLast) { hbLast = cmd.heartbeat; hbAge = 0; } else hbAge += dt; mcr = !f.estop && !f.freeze && hbAge < 2.0f;                     // E-stop and the hardware watchdog drop the contactor: every pump and valve loses power
    if (!mcr) { bool hb = o.heartbeat; memset(&o, 0, sizeof o); o.heartbeat = hb; }
    if (hi || hiLatched) o.inlet = false; if (!hi) hiLatched = false;                                       // LSHH-M is wired in series with IV-01
    if (f.ssrInlet && mcr && !hi) o.inlet = true; float in = (o.inlet || (f.inOpen && !(hi))) && !f.noWater ? 7.6f : 0; L += in * dt / 60; if (in > 0) ph += (7.4f - ph) * in * dt / 60 / fmaxf(L, .5f);
    int nd = 0; for (int i = 0; i < NP; i++) if (o.dose[i]) { nd++; float q = (i < 3 ? 3.63f : .73f) * dt; if (i == P_A && f.overdose > 1) q *= f.overdose; if (i == f.deadPump || stock[i] <= 0) q = 0; ml[i] += q; stock[i] -= q / 1000; if (i == P_ACID && L > 1) ph -= .55f * q / L * 19 / 5; if (i == P_BASE && L > 1) ph += .55f * q / L * 19 / 5; if (i == P_B && L > 1) ph -= .004f * q * 19 / L; }
    if (o.dose[P_A] && o.dose[P_B]) abViol = true; if (o.dose[P_ACID] && o.dose[P_BASE]) acidBase = true;
    flow = 0; press = 0; amps = 0; if (o.pump) { amps = 2.6f; int z = -1; for (int i = 0; i < NZ; i++) if (o.zone[i] && i != f.zvClosed) z = i; bool open = z >= 0 || o.drain || o.recirc; if (f.dry || L < .06f) { amps = .5f; } else if (!open) { press = 3.1f; amps = 2.4f; } else { press = o.recirc ? .6f : 1.6f; if (z >= 0 || o.drain) { flow = 7.4f; float d = fminf(L, flow * dt / 60), fr = d / L; if (z >= 0) { zl[z] += d; got[z] += d; if (d > 0 && ec() > zoneEcMax) zoneEcMax = ec(); } else drainL += d; for (int i = 0; i < NP; i++) ml[i] *= 1 - fr; L -= d; } } }
    if (f.zvOpen && !o.pump && L > .3f) { float d = .5f * dt / 60, fr = d / L; L -= d; for (int i = 0; i < NP; i++) ml[i] *= 1 - fr; }
    if (f.leak) tray += .2f * dt / 60; flowIn = in; if (L > maxLevel) maxLevel = L;
    float a = dt / 12; ecm += (ec() - ecm) * fminf(1, a); phm += (ph - phm) * fminf(1, a);
    for (int i = 0; i < NZ; i++) zl[i] = fmaxf(0, zl[i] - use[i] * demand * dt); }
  float flow = 0, press = 0, amps = 0, flowIn = 0;
  static float noise(float a) { return a * (2.0f * rand() / (float)RAND_MAX - 1); }
  Inputs sense() const { Inputs s; memset(&s, 0, sizeof s); s.level_L = f.ltStuck >= 0 ? fminf(L, f.ltStuck) : L; for (int i = 0; i < NP; i++) s.stock_L[i] = f.lowA && i == P_A ? .3f : stock[i] + (i < 3 ? noise(.015f) : 0); s.stock_L[P_SPARE] = 1; s.ph1 = phm + noise(.02f); s.ph2 = phm + f.phDrift + noise(.02f); s.ec = ecm * f.ecGain * (1 + noise(.01f)); s.temp = 21; s.flowIn_Lpm = flowIn; s.flowOut_Lpm = flow; s.press_bar = press; s.pumpAmps = amps; s.volts = f.volts; s.highSwitch = L > 21.0f; s.leak = tray > .05f; s.estopOK = !f.estop;
    for (int i = 0; i < NZ; i++) { s.zone[i].online = i != f.zoneLost; s.zone[i].level_pct = 100 * zl[i] / tank[i]; } return s; }
};
static void setup(Controller& c, Plant& p, int n) {
  const char* nm[NZ] = {"greens", "herbs", "tomato", "pepper", "cucumber", "strawberry", "spare7", "spare8"}; (void)nm;
  const float A[NZ] = {7, 1, 8, 5, 3, 16, 5, 5}, mA[NZ] = {348, 321, 391, 407, 431, 407, 348, 348}, mC[NZ] = {0, 0, 135, 140, 148, 140, 0, 0}, strength[NZ] = {3, 3, 2, 3, 3, 3, 3, 3}, ph[NZ] = {6.0f, 5.8f, 6.0f, 5.8f, 5.4f, 6.0f, 6.0f, 6.0f}; const bool fr[NZ] = {0, 0, 1, 1, 1, 1, 0, 0};
  for (int i = 0; i < NZ; i++) { ZoneCfg& z = c.cfg.z[i]; z.enabled = i < n; z.r.mlA = z.r.mlB = mA[i]; z.r.mlC = mC[i];   // docs/PR-02_engineering_data.xlsx, sheet Recipes
    z.r.ph = ph[i]; z.r.phBand = .12f; z.r.ec = .35f + (.105f * (z.r.mlA + z.r.mlB) + .075f * z.r.mlC) / 19; z.r.ecTol = .15f; z.tank_L = A[i] * 6 + 14; z.minPct = 70; z.maxBatchDay = ceilf(A[i] * 16 / strength[i] / 19 + 1.5f); z.risk = fr[i] ? 2 : 3; p.area[i] = A[i]; p.tank[i] = z.tank_L; p.zl[i] = z.tank_L * (.71f + .015f * i); p.use[i] = i < n ? A[i] * 16 / strength[i] / 86400 : 0; } }   // concentrate consumed at 1/3 of crop water: raw water make-up is local
struct Res { Controller c; Plant p; std::vector<int> trace; };
static bool raised(const Controller& c, int a) { for (int i = 0; i < c.nlog && i < 64; i++) if (c.log[i].alarm == a) return true; return false; }
template <class Fn> static void run(Res& r, int zones, double hours, Fn inject) { setup(r.c, r.p, zones); uint32_t dt = 100; for (uint32_t t = dt; t < hours * 3.6e6; t += dt) { double h = t / 3.6e6; inject(r, h); float d = (float)fmax(0, 2.0 * sin(M_PI * (fmod(h, 24) - 0) / 14)) * (fmod(h, 24) < 14); d *= 1.35f; Inputs in = r.p.sense(); if (!r.p.f.freeze) r.c.tick(t, in); if (r.trace.empty() || r.trace.back() != r.c.st) r.trace.push_back(r.c.st); r.p.step(r.c.out, dt / 1000.f, d); } }
