// What the screen may ask and what it is told. One line of text for each request, one line of JSON for each answer. The simulated machine (../sim/live.cpp) and the program for the real controller use this same file.
// The controller works the same with no screen connected. Every request is checked again by the controller core, so none can get round a safety rule.
#pragma once
#include "ndm3_core.h"
namespace ndmf {
using namespace ndm3;
// writes text without printf, because printf for decimal numbers is missing or slow on small controllers
struct Text { char* b; int cap, n; bool full; Text(char* p, int c) : b(p), cap(c), n(0), full(false) { b[0] = 0; }
  void c(char x) { if (n < cap - 1) { b[n++] = x; b[n] = 0; } else full = true; } Text& s(const char* p) { while (*p) c(*p++); return *this; }
  Text& i(long v) { if (v < 0) { c('-'); v = -v; } char t[12]; int k = 0; do { t[k++] = (char)('0' + v % 10); v /= 10; } while (v); while (k) c(t[--k]); return *this; }
  Text& f(float v, int d) { if (!(v == v) || v > 1e9f || v < -1e9f) return i(0); double m = 1; for (int k = 0; k < d; k++) m *= 10; double r = floor(fabs((double)v) * m + .5); if (v < 0 && r > 0) c('-'); double w = floor(r / m); i((long)w); if (d) { c('.'); long q = (long)(r - w * m + .5); for (int k = d - 1; k >= 0; k--) { long e = 1; for (int j = 0; j < k; j++) e *= 10; c((char)('0' + q / e % 10)); } } return *this; } };
struct More { float hours; int speed; bool power, source, trigger; const char* extra; };      // what the core does not know. extra: further fields, each starting with a comma
class Screen {
 public:
  int why = 0; const char* calWhy = ""; bool started = false;
  Screen() { forget(); for (int i = 0; i < 5; i++) lo[i] = hi[i] = 0, age[i] = 0; }
  // the readings of the five probes, once a second or so. A calibration takes a reading only after it has stood still for 10 s
  void watch(const Inputs& in, float dt) { const float v[5] = {in.ph1, in.ph2, in.outPh, in.ec, in.outEc}; for (int i = 0; i < 5; i++) { float w = i < 3 ? .03f : .03f * fabsf(v[i]) + .005f; if (age[i] <= 0 || v[i] > lo[i] + w || v[i] < hi[i] - w) { lo[i] = hi[i] = v[i]; age[i] = 0; } lo[i] = fminf(lo[i], v[i]); hi[i] = fmaxf(hi[i], v[i]); age[i] += dt; } }
  bool steady(int i) const { return age[i] >= 10; }
  // one request. false: not a request this program knows
  bool command(Controller& c, const Inputs& in, const char* line, bool trust = false) { char w[4][12]; int n = 0, k = 0; memset(w, 0, sizeof w); for (const char* p = line; *p && *p != '\n' && *p != '\r'; p++) { if (*p == ' ') { if (k) { n++; k = 0; if (n > 3) return false; } } else { if (k > 10 || *p < 33 || *p > 126) return false; w[n][k++] = *p; } } if (n + (k > 0) < 1) return false;
    int z = 0; float v = 0; bool hz = num(w[1], v); z = (int)v; float x = 0; bool hx = num(w[2], x); if ((w[1][0] && !hz) || (w[2][0] && !hx) || w[3][0]) return false; auto is = [&](const char* a, int args) { return !strcmp(w[0], a) && args == (hz ? 1 : 0) + (hx ? 1 : 0); };
    if (is("ack", 1)) c.acknowledge(z); else if (is("ec", 2)) c.setEc(z - 1, x); else if (is("wand", 2)) why = c.wandRefill(z, (int)x, in); else if (is("rinse", 0)) why = c.wandRinse(in); else if (is("wanddone", 0)) c.wandDone(); else if (is("park", 0)) c.park(); else if (is("unpark", 0)) c.unpark(); else if (is("clean", 0)) c.cleanStart(); else if (is("cleanstop", 0)) c.cleanStop(); else if (is("safestart", 0)) c.safetyStart(); else if (is("safedone", 0)) c.safetyDone();
    else if (is("calstart", 0)) { if (c.calStart()) forget(); } else if (is("caldone", 0)) c.calDone(); else if (is("zone", 2)) c.zoneOn(z - 1, x > 0);
    else if (is("calread", 2) && z >= 0 && z < 3 && (x == 4 || x == 7)) { calWhy = ""; float r = z == 0 ? in.ph1 : z == 1 ? in.ph2 : in.outPh; if (!steady(z) && !trust) calWhy = "The reading is still moving. Wait a moment and press again."; else if (x == 4) { raw4[z] = r; cal4[z] = true; calOk[z] = false; } else if (cal4[z]) { calOk[z] = c.calPh(z, raw4[z], r); if (!calOk[z]) calWhy = bad(); } }
    else if (is("calec", 2) && z >= 0 && z < 2) { calWhy = ""; if (!steady(3 + z) && !trust) calWhy = "The reading is still moving. Wait a moment and press again."; else { calOk[3 + z] = c.calEc(z, z ? in.outEc : in.ec, x); if (!calOk[3 + z]) calWhy = bad(); } }
    else if (is("setup", 0)) c.setupStart(); else if (is("setupend", 0)) c.setupEnd(); else if (is("setwater", 0)) c.setupWater(); else if (is("settank", 1)) c.setupTank(z); else if (is("setpumps", 0)) c.setupPumps(); else if (is("setmeasure", 0)) c.setupMeasure(); else if (is("setdrain", 0)) c.setupDrain(); else if (is("prime", 1)) c.prime(z); else if (is("outlet", 1)) c.setupOutlet(z - 1); else if (is("sendnow", 1)) c.sendNow(z - 1, in); else if (is("bottle", 1)) c.newBottle(z); else if (is("setscale", 2)) c.setupScale(z, x);
    else return false; return true; }
#define F(name, v) t.s(",\"" name "\":").i(v)
#define D(name, v, d) t.s(",\"" name "\":").f(v, d)
  void json(Text& t, const Controller& c, const Inputs& s, const More& m) const {
    static const char* ST[NSTATE] = {"IDLE", "FILL", "SRC_CHECK", "TITRATE", "ACID", "AIR", "DOSE_A", "MIX_A", "DOSE_B", "MIX_B", "DOSE_C", "MIX_C", "TRIM_EC", "VERIFY", "DELIVER", "VALVE_TEST", "RINSE_FILL", "RINSE_OUT", "DUMP", "HOLD", "SAFE", "WAND", "CAL", "PARK", "SAFETEST", "FLUSH", "CLEAN", "SETUP"};
    static const char* RF[] = {"", "The machine is busy. Wait until it shows Waiting.", "This water is too hard for tank A. Use rain or purified water for A.", "That much would overfill the tank.", "This tank is locked. Empty and rinse it first.", "Pick a tank and 1 to 4 packs.", "A circuit board does not answer, so the level cannot be watched.", "Finish the first start before you make stock."};
    t.s("{\"h\":").f(m.hours, 3); F("speed", m.speed); t.s(",\"state\":\"").s(ST[c.st]).c('"'); F("zone", c.zone); D("level", s.scale_kg, 2); D("goal", c.batchL, 2); D("final", c.finalL, 1); D("strength", c.strength, 2); D("ec", s.ec * c.calEc1.gain, 2); D("ph1", s.ph1 * c.calPh1.gain + c.calPh1.off, 2); D("ph2", s.ph2 * c.calPh2.gain + c.calPh2.off, 2); D("volts", s.volts, 1); F("batches", c.batches); F("dumped", c.dumped); F("power", m.power); D("conc", s.flowConc_Lpm, 2); D("water", s.flowWater_Lpm, 2); D("base", c.out.baseMlMin, 2); D("outph", c.phOut(s.outPh), 2); D("outec", s.outEc * c.calEcO.gain, 2); D("limit", c.ecLimit, 2); D("alk", c.alk, 2); D("fine", c.out.fineMlMin, 2);
    t.s(",\"stir\":["); for (int i = 0; i < 3; i++) { if (i) t.c(','); t.f(c.stirT[i] / 60, 0); } t.c(']'); D("panel", s.panelC, 0); D("room", s.roomC, 0); F("fixed", c.weakFixed); F("src", m.source); t.s(",\"wand\":{\"tank\":").i(c.wandTank); D("goal", c.wandGoal, 1); D("done", c.wandL, 2); t.s(",\"why\":\"").s(RF[why]).s("\"}"); F("trigger", m.trigger);
    t.s(",\"cal\":["); for (int i = 0; i < 5; i++) { if (i) t.c(','); t.i(calOk[i] ? 2 : i < 3 && cal4[i] ? 1 : 0); } t.s("],\"calwhy\":\"").s(calWhy).c('"'); D("caldays", (c.sec - c.calPh1.t) / 86400.f, 0); D("safedays", (c.sec - c.safeT) / 86400.f, 0); D("cleandays", (c.sec - c.cleanT) / 86400.f, 0); F("cstep", c.cleanStep()); F("seen", c.seen);
    t.s(",\"setup\":{\"next\":").i(c.setupNext()); F("step", c.setupStep()); F("res", c.opRes); F("tank", c.wandTank); D("done", c.wandL, 1); F("uncal", c.uncal); F("plain", c.onlyWater); t.c('}');
    t.s(",\"lights\":["); for (int i = 0; i < NT; i++) { if (i) t.c(','); t.i(c.out.light[i]); } t.s("],\"stock\":["); for (int i = 0; i < NT; i++) { if (i) t.c(','); t.f(fmaxf(0, s.stock_L[i]), 2); } t.s("],\"days\":["); for (int i = 0; i < NT; i++) { if (i) t.c(','); t.f(c.daysLeft(i, s), 1); }
    t.s("],\"zones\":["); for (int i = 0; i < NZ; i++) { const Crop& z = c.cfg.z[i]; t.s(i ? ",{\"on\":" : "{\"on\":").i(z.enabled); F("link", s.zone[i].online); D("pct", z.tank_L > 0 ? fmaxf(0, 100 * s.zone[i].level_L / z.tank_L) : 0, 0); D("ec", z.ec1x, 2); D("now", s.zone[i].ec, 2); D("max", z.ecStop, 2); D("today", c.todayL[i], 0); D("cap", 20 * z.area, 0); F("blocked", c.blocked[i]); t.c('}'); }
    t.s("],\"alarms\":["); bool f = true; for (int a = 1; a < AL_COUNT; a++) if (c.active[a]) { const AlarmText& x = alarmText(a); t.s(f ? "{\"id\":" : ",{\"id\":").i(a); F("level", x.level); F("zone", c.alarmZone[a]); t.s(",\"title\":\"").s(x.title).s("\",\"cause\":\"").s(x.cause).s("\",\"fix\":\"").s(x.fix).s("\"}"); f = false; }
    t.s("],\"log\":["); int n = c.nlog, k = n < 12 ? n : 12; for (int i = 0; i < k; i++) { const LogEntry& e = c.log[(n - 1 - i) % 64]; t.s(i ? ",{\"h\":" : "{\"h\":").f(e.t / 3600.f, 2); F("zone", e.zone); F("id", e.alarm); t.s(",\"title\":\"").s(alarmText(e.alarm).title).c('"'); F("level", alarmText(e.alarm).level); t.c('}'); } t.c(']'); if (m.extra) t.s(m.extra); t.s("}\n");
#undef F
#undef D
  }
 private:
  bool cal4[3], calOk[5]; float raw4[3], lo[5], hi[5], age[5];
  void forget() { for (int i = 0; i < 5; i++) calOk[i] = false; for (int i = 0; i < 3; i++) cal4[i] = false, raw4[i] = 0; calWhy = ""; }
  static const char* bad() { return "Not accepted: too far from the liquid's value. Use fresh liquid and rinse the probe."; }
  static bool num(const char* p, float& v) { if (!*p) return false; bool dot = false, any = false; float m = 1; v = 0; for (; *p; p++) { if (*p == '.' && !dot) dot = true; else if (*p >= '0' && *p <= '9') { any = true; if (dot) v += (*p - '0') * (m /= 10); else v = v * 10 + (*p - '0'); } else return false; } return any; }
};
}  // namespace ndmf
