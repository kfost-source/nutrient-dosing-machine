// Programs of the own boards SB-1 (pumps and lights), WB-1 (scales) and LT (level strips), and the controller's side of data line B1. Version 3.
// Portable C++11, no heap. Everything that decides something is in here and is tested on a PC. chip/ joins it to the pins of the STM32C0 chips.
// Tested in simulation only, never on a real board.
//
// Data line B1: RS-485, 115,200 baud, 8N1, Modbus RTU, so the bought prototype controller can speak it with its standard library. The controller asks, a board answers.
//   SB-1  address 1        function 0x17: writes 6 registers from 0, reads 10 from 0x100
//   WB-1  address 10       function 0x17: writes 3 registers from 0, reads 8 from 0x100
//   LT    address 20 to 23 function 0x04: reads 4 registers from 0x100     (tank A, B, C, water tank: two solder bridges); 0x17 with 2 registers from 0 for a calibration step
#pragma once
#include <stdint.h>
#include <math.h>
#include <string.h>
namespace ndmb {
// ------------------------------------------------------------------ Modbus RTU
inline uint16_t crc16(const uint8_t* p, int n) { static const uint16_t T[16] = {0x0000, 0xCC01, 0xD801, 0x1400, 0xF001, 0x3C00, 0x2800, 0xE401, 0xA001, 0x6C00, 0x7800, 0xB401, 0x5000, 0x9C01, 0x8801, 0x4400}; uint16_t c = 0xFFFF; for (int i = 0; i < n; i++) { c ^= p[i]; c = (c >> 4) ^ T[c & 15]; c = (c >> 4) ^ T[c & 15]; } return c; }
struct Frame { uint8_t b[64]; int n; Frame() : n(0) { memset(b, 0, sizeof b); }
  void u8(uint8_t v) { if (n < 64) b[n++] = v; } void u16(uint16_t v) { u8(v >> 8); u8(v & 255); } uint16_t at(int i) const { return (uint16_t)(b[i] << 8 | b[i + 1]); }
  void seal() { uint16_t c = crc16(b, n); u8(c & 255); u8(c >> 8); }
  bool good() const { return n >= 4 && n <= 64 && crc16(b, n - 2) == (uint16_t)(b[n - 2] | b[n - 1] << 8); } };
inline Frame ask(uint8_t adr, const uint16_t* w, int nw, int nr) { Frame f; f.u8(adr); f.u8(nw ? 0x17 : 0x04); f.u16(0x100); f.u16(nr); if (nw) { f.u16(0); f.u16(nw); f.u8(nw * 2); for (int i = 0; i < nw; i++) f.u16(w[i]); } f.seal(); return f; }
// a board takes a request: false when it is not meant for it, is damaged or has another shape than agreed. Nothing is changed then, and nothing is answered.
inline bool take(const Frame& f, uint8_t adr, uint16_t* w, int nw, int nr) { if (!f.good() || f.b[0] != adr) return false; if (nw == 0) return f.n == 8 && f.b[1] == 4 && f.at(2) == 0x100 && f.at(4) == nr;
  if (f.b[1] != 0x17 || f.n != 13 + 2 * nw || f.at(2) != 0x100 || f.at(4) != nr || f.at(6) != 0 || f.at(8) != nw || f.b[10] != nw * 2) return false; for (int i = 0; i < nw; i++) w[i] = f.at(11 + 2 * i); return true; }
inline Frame answer(uint8_t adr, uint8_t fn, const uint16_t* r, int nr) { Frame f; f.u8(adr); f.u8(fn); f.u8(nr * 2); for (int i = 0; i < nr; i++) f.u16(r[i]); f.seal(); return f; }
inline bool readAnswer(const Frame& f, uint8_t adr, uint8_t fn, uint16_t* r, int nr) { if (!f.good() || f.b[0] != adr || f.b[1] != fn || f.b[2] != nr * 2 || f.n != 5 + 2 * nr) return false; for (int i = 0; i < nr; i++) r[i] = f.at(3 + 2 * i); return true; }
inline uint32_t join(uint16_t hi, uint16_t lo) { return (uint32_t)hi << 16 | lo; }
// ------------------------------------------------------------------ SB-1: pumps and lights
enum { DP_A, DP_B, DP_C, DP_D, DP_E, DP_U, DP_F, NDP };                                     // same order as in ndm3_core.h
enum { SF_SILENT = 1, SF_RULE = 2, SF_LONG = 4, SF_OVER1 = 8, SF_OVER2 = 16, SF_DRIVER = 32, SF_TIMER = 64, SF_POWER = 128, SF_LIGHT = 256, SF_HOT = 512 };
struct PumpSet { float mlRev; uint8_t micro; uint16_t rpmMax; float rampS; float longest; };   // mL for one turn: to be measured on every machine. micro: steps in one full step
static const PumpSet PUMP[NDP] = {{1.20f, 8, 400, .12f, 150}, {1.20f, 8, 400, .12f, 150}, {1.20f, 8, 400, .12f, 150}, {.236f, 8, 400, .06f, 150}, {.236f, 8, 400, .06f, 150}, {.016f, 32, 240, .06f, 900}, {.016f, 32, 240, .06f, 900}};
// from the makers' tables, not measured. A, B, C: Kamoer KCM-B253, 670 mL/min at 550 rpm and 420 at 350. D, E: KCM-B196, 130 at 550 and 82 at 350. U, F: Boxer 9QX, 0.5 mm tube, 3 rollers, 16 uL a turn. 400 rpm: the speed Kamoer recommends; Boxer: stay under 300. See calcs/v3_sizing.py
static const uint8_t SELECT[NDP] = {0, 1, 2, 6, 3, 4, 5};                                   // input of the 1-of-8 chip for each pump
struct Sb1In { float ampsC, ampsW, vF5, vF6, vF7, vFine, vBase, vAcid; bool driverFault, timerTripped; float tBoard; };   // driverFault: line DRV_FAULT is low
struct Sb1Out { uint8_t select, micro; bool doseEn, inhC, inhW; float stepHz, dutyC, dutyW; uint8_t lights; };
class Sb1 {
 public:
  static const int NW = 6, NR = 10; Sb1Out out; uint16_t faults = 0; float ml[NDP];
  Sb1() { memset(&out, 0, sizeof out); memset(ml, 0, sizeof ml); memset(w, 0, sizeof w); }
  bool serve(const Frame& q, uint8_t adr, Frame& a) { uint16_t n[NW]; if (!take(q, adr, n, NW, NR)) return false; memcpy(w, n, sizeof w); silent = 0; seen = true; uint16_t r[NR]; fill(r); a = answer(adr, 0x17, r, NR); return true; }
  // call every millisecond or slower; dt in seconds
  void tick(float dt, const Sb1In& in) { silent += dt; bool live = seen && silent < .5f; if (!live) { memset(w, 0, sizeof w); set(SF_SILENT, seen); } else set(SF_SILENT, false); last = in;
    // water pumps: soft start in 0.3 s, off at once, off for good when the current stays over the limit until the order goes to zero
    float gC = w[3] > 1000 ? 0 : w[3] / 1000.f, gW = w[4] > 1000 ? 0 : w[4] / 1000.f; guardAmps(in.ampsC, gC, overC, SF_OVER1, dt); guardAmps(in.ampsW, gW, overW, SF_OVER2, dt);
    if (in.tBoard > 95) hot += dt; else if (in.tBoard < 80) { hot = 0; set(SF_HOT, false); } if (hot > 2) set(SF_HOT, true); if (faults & SF_HOT) gC = gW = 0;      // the board itself is too hot: every pump rests until it has cooled down
    out.dutyC = gC <= 0 ? 0 : fminf(gC, out.dutyC + dt / .3f); out.dutyW = gW <= 0 ? 0 : fminf(gW, out.dutyW + dt / .3f); out.inhC = out.dutyC > 0; out.inhW = out.dutyW > 0;
    // dosing pumps: the wiring lets only one turn. The program changes pumps only while the drivers are off.
    int want = w[1] >= 1 && w[1] <= NDP ? w[1] - 1 : -1; float q = w[2] * .01f / 60; if (w[1] > NDP) set(SF_RULE, true); if (w[1] == 0) { set(SF_RULE, false); set(SF_LONG, false); set(SF_DRIVER, false); set(SF_TIMER, false); }
    set(SF_POWER, false); if (want >= 0) { bool toBatch = want <= DP_E; if (toBatch ? gC <= 0 : gW <= 0) { want = -1; set(SF_RULE, true); }      // stock and acid only with the batch pump running, pH up and fine acid only with the water pump running
      else if (volts(want, in) < 15) { want = -1; set(SF_POWER, true); } }
    if (in.timerTripped) set(SF_TIMER, true); if (in.driverFault && out.doseEn) fault += dt; else fault = 0; if (fault > .05f) set(SF_DRIVER, true);
    if (faults & (SF_LONG | SF_DRIVER | SF_TIMER | SF_HOT)) want = -1;
    if (want != cur) { hz = 0; out.doseEn = false; rest += dt; if (rest >= .005f) { cur = want; run = 0; rest = 0; debt = 0; if (cur >= 0) { out.select = SELECT[cur]; out.micro = PUMP[cur].micro; } } }
    else if (cur >= 0) { rest += out.doseEn ? 0 : dt; if (!out.doseEn && rest >= .005f) { out.doseEn = true; rest = 0; } else if (out.doseEn) { const PumpSet& p = PUMP[cur]; float top = p.rpmMax / 60.f * 200 * p.micro, perMl = 200 * p.micro / p.mlRev, goal = fminf(top, q * perMl * (debt > .002f * q ? 1.08f : 1)); hz = fminf(goal, hz + top * dt / p.rampS); debt = fmaxf(0, fminf(q, debt + q * dt - hz * dt / perMl));   // what the soft start left out is caught up at 8% more speed
      ml[cur] += hz * dt / (200 * p.micro) * p.mlRev; run += dt; if (run > p.longest) set(SF_LONG, true); } }
    else { rest = 0; out.doseEn = false; hz = 0; } out.stepHz = hz;
    uint8_t l = w[5] & 0x7F, one = 0; if (l && !(l & (l - 1))) one = l; set(SF_LIGHT, l && !one); out.lights = one | (w[5] & 0x80); }   // one refill light at a time, or none; bit 7 is the inside light
  int turning() const { return hz > 0 ? cur : -1; }
 private:
  uint16_t w[NW]; Sb1In last; bool seen = false; float silent = 1e9f, overC = 0, overW = 0, hot = 0, fault = 0, rest = 0, run = 0, hz = 0, debt = 0; int cur = -1;
  void set(uint16_t f, bool on) { if (on) faults |= f; else faults &= ~f; }
  static float volts(int p, const Sb1In& in) { return p <= DP_C || p == DP_E ? in.vF7 : p == DP_D ? in.vAcid : p == DP_U ? in.vBase : in.vFine; }
  void guardAmps(float a, float& g, float& t, uint16_t f, float dt) { if (g <= 0) { t = 0; set(f, false); } else { t = a > 6 ? t + dt : 0; if (t > .2f) set(f, true); } if (faults & f) g = 0; }
  void fill(uint16_t* r) { uint32_t u = (uint32_t)(cur >= 0 ? ml[cur] * 1000 : 0); r[0] = faults; r[1] = (uint16_t)(turning() + 1); r[2] = u >> 16; r[3] = u & 0xFFFF; r[4] = mA(last.ampsC); r[5] = mA(last.ampsW); r[6] = mA(last.vF5); r[7] = mA(last.vF7); r[8] = mA(last.vBase); r[9] = mA(last.vAcid); }
  static uint16_t mA(float x) { return x <= 0 ? 0 : x >= 65 ? 65000 : (uint16_t)(x * 1000 + .5f); }
};
// ------------------------------------------------------------------ WB-1: two scales on one converter
enum { WF_TANK = 1, WF_ACID = 2, WF_CONV = 4, WF_CAL_T = 8, WF_CAL_A = 16, WF_CAL = 24 };      // reading out of range, converter silent, never calibrated: tank scale, acid scale
// A calibration step is a register with a counter in its high byte, so each step is done once however often the message is repeated. Low byte: what to do. The board answers with the same counter and 1 (done) or 2 (refused); 0 while it waits for a steady reading
enum { OP_ZERO = 1, OP_KNOWN = 2 };
struct ScaleCal { int32_t zero; float kgPerCount; bool ok; };
class Wb1 {
 public:
  static const int NW = 3, NR = 8; uint8_t channel = 0; int avg = 4; ScaleCal cal[2]; float kg[2]; uint16_t faults = 0;   // channel: 0 tank, 1 acid bottle; drives pin AD_CH
  Wb1() { memset(cal, 0, sizeof cal); memset(kg, 0, sizeof kg); memset(w, 0, sizeof w); memset(age, 0, sizeof age); memset(cnt, 0, sizeof cnt); memset(lastRaw, 0, sizeof lastRaw); }
  bool serve(const Frame& q, uint8_t adr, Frame& a) { uint16_t n[NW]; if (!take(q, adr, n, NW, NR)) return false; memcpy(w, n, sizeof w); uint16_t r[NR]; r[0] = faults; put(r + 1, kg[0]); put(r + 3, kg[1]); r[5] = cnt[0]; r[6] = cnt[1]; r[7] = result; if (w[1] >> 8 && w[1] != opSeen) { opSeen = w[1]; opT = 0; opNew[0] = cnt[0]; opNew[1] = cnt[1]; result = w[1] & 0xFF00; } a = answer(adr, 0x17, r, NR); return true; }
  void tick(float dt) { quiet += dt; for (int i = 0; i < 2; i++) age[i] += dt; if (quiet > .5f) faults |= WF_CONV;
    // a step waits for two new averages that agree within about 10 g on the tank scale and 2 g on the acid scale, 5 s at most
    if (opSeen && !(result & 3)) { opT += dt; int c = opSeen >> 4 & 1; bool two = (uint16_t)(cnt[c] - opNew[c]) >= 2; if (two && still[c] < 900) result |= ((opSeen & 15) == OP_ZERO ? zero(c) : (opSeen & 15) == OP_KNOWN && span(c, w[2] * .001f)) ? 1 : 2; else if (opT > 5) result |= 2; } }
  // one finished conversion of the converter. The first one after a change of channel is thrown away.
  void conversion(int32_t raw) { quiet = 0; faults &= ~WF_CONV; if (skip) { skip--; return; } int c = channel; bool bad = raw <= -8300000 || raw >= 8300000; uint16_t f = c ? WF_ACID : WF_TANK; if (bad) faults |= f; else faults &= ~f;
    if (!cal[c].ok) faults |= c ? WF_CAL_A : WF_CAL_T; if (!bad) { sum += raw; n++; } if (++got >= need(c)) { if (n) { int32_t x = (int32_t)(sum / n); still[c] = x > lastRaw[c] ? x - lastRaw[c] : lastRaw[c] - x; lastRaw[c] = x; kg[c] = (lastRaw[c] - cal[c].zero) * cal[c].kgPerCount; age[c] = 0; cnt[c]++; } sum = 0; n = got = 0; next(c); } }
  // service page: empty scale, then a known weight
  bool zero(int c) { if (age[c] > 2) return false; cal[c].zero = lastRaw[c]; return true; }
  // what one count weighs by the data sheets: 2 mV/V at full load, 5 V, gain 128. A result more than a quarter away means a wrong weight was typed in, or something touches the scale
  static float design(int c) { return (c ? 10.f : 50.f) * 1.953f / 8388608; }
  bool span(int c, float known) { int32_t d = lastRaw[c] - cal[c].zero; if (age[c] > 2 || known <= 0 || d < 1000) return false; float k = known / d; if (fabsf(k / design(c) - 1) > .25f) return false; cal[c].kgPerCount = k; cal[c].ok = true; faults &= ~(c ? WF_CAL_A : WF_CAL_T); return true; }
  static int32_t kgOf(const uint16_t* r) { return (int32_t)join(r[0], r[1]); }                 // in 0.1 g
 private:
  uint16_t w[NW], cnt[2]; int skip = 1, got = 0, n = 0, turn = 0; int64_t sum = 0; float age[2], quiet = 0, opT = 0; int32_t lastRaw[2], still[2] = {0, 0}; uint16_t opSeen = 0, result = 0, opNew[2] = {0, 0};
  int need(int) const { return avg; }
  void next(int) { channel ^= 1; skip = 1; }                                                 // both scales in turn
  static void put(uint16_t* r, float v) { int32_t x = (int32_t)lroundf(v * 10000); r[0] = (uint32_t)x >> 16; r[1] = x & 0xFFFF; }
};
// ------------------------------------------------------------------ LT: level strip
enum { LF_CHIP = 1, LF_PLATES = 2, LF_CAL = 4, LF_RANGE = 8, LF_DRY = 16 };                 // LF_DRY is no fault: both plates read as in the empty tank
struct StripCal { float air0, liquid0, level0, pfPerMm; float span; bool ok; };               // readings with the tank empty (pF), gain, height of the level plate in mm
class Strip {
 public:
  static const int NR = 4, NW = 2; StripCal cal; float mm = 0; uint16_t faults = 0; Strip() { memset(&cal, 0, sizeof cal); cal.span = 260; }                 // 260 mm on a stock tank; the program of address 23, the short strip, sets 160
  bool serve(const Frame& q, uint8_t adr, Frame& a) { uint16_t n[NW]; bool op = take(q, adr, n, NW, NR); if (!op && !take(q, adr, 0, 0, NR)) return false; if (op && n[0] >> 8 && n[0] != opSeen) { opSeen = n[0]; opVal = n[1]; result = n[0] & 0xFF00; opT = 0; opN = 0; memset(opSum, 0, sizeof opSum); }
    uint16_t r[NR] = {faults, (uint16_t)(mm <= 0 ? 0 : mm * 10 + .5f), cnt, result}; a = answer(adr, op ? 0x17 : 4, r, NR); return true; }
  void tick(float dt) { age += dt; if (age > 1) faults |= LF_CHIP; if (opSeen && !(result & 3) && (opT += dt) > 5) result |= 2; }
  // calibration: first with the tank empty and dry, then with a metered amount of plain water up to a known height. The lowest plate, always under water then, must agree within a quarter with the long one,
  // so a strip that does not lie flat, a tank that was not empty or water in the wrong tank is refused
  void calibrate(float level, float liquid, float air) { opSum[0] += level; opSum[1] += liquid; opSum[2] += air; if (++opN < 10) return; float l = opSum[0] / opN, q = opSum[1] / opN, a = opSum[2] / opN; bool ok = false;
    if ((opSeen & 255) == OP_ZERO) { cal.level0 = l; cal.liquid0 = q; cal.air0 = a; cal.ok = false; ok = true; }
    else if ((opSeen & 255) == OP_KNOWN && opVal > 300) { float d = a - cal.air0, k = (l - d - cal.level0) / (opVal * .1f), k2 = (q - d - cal.liquid0) / 20; if (k > .015f && k < .08f && fabsf(k2 / k - 1) < .25f && fabsf(d) < 1) { cal.pfPerMm = k; cal.ok = true; ok = true; faults &= ~LF_CAL; } }
    result |= ok ? 1 : 2; }
  // one set of readings in pF. The liquid plate always sees liquid and the air plate never does: together they tell how strongly this liquid pulls today, and what the empty plate reads today.
  void reading(float level, float liquid, float air) { age = 0; cnt++; faults &= ~LF_CHIP; if (opSeen && !(result & 3)) calibrate(level, liquid, air); if (!cal.ok) { faults |= LF_CAL; return; } float drift = air - cal.air0, pull = (liquid - drift - cal.liquid0) / (cal.pfPerMm * 20);
    // an empty tank, for example after it was rinsed: both plates read as they did when it was empty. That is a level of zero and no fault, or nobody could refill it with the wand
    if (fabsf(drift) < 3 && fabsf(pull) < .2f && fabsf(level - drift - cal.level0) < cal.pfPerMm * 4) { faults &= ~(LF_PLATES | LF_RANGE); faults |= LF_DRY; mm = 0; return; } faults &= ~LF_DRY;
    bool ok = pull > .5f && pull < 1.6f && fabsf(drift) < 3; if (!ok) { faults |= LF_PLATES; return; } faults &= ~LF_PLATES;
    float h = (level - drift - cal.level0) / (cal.pfPerMm * pull); if (h < -15 || h > cal.span + 15) { faults |= LF_RANGE; return; } faults &= ~LF_RANGE; h = fminf(cal.span, fmaxf(0, h)); mm = cnt < 3 ? h : mm + (h - mm) * .3f; }
 private:
  float age = 0, opT = 0, opSum[3]; uint16_t cnt = 0, opSeen = 0, opVal = 0, result = 0; int opN = 0;
};
// litres from the height of the liquid above the lower end of the level plate. The table is learned on each machine at the first fill with a known amount of water, because moulded tanks vary
struct TankTable { int n; float mm[10], L[10];
  float litres(float h) const { if (h <= mm[0]) return h <= 0 ? 0 : L[0] * h / (mm[0] > 0 ? mm[0] : 1); for (int i = 1; i < n; i++) if (h <= mm[i] || i == n - 1) return L[i - 1] + (L[i] - L[i - 1]) * (h - mm[i - 1]) / (mm[i] - mm[i - 1]); return 0; }
  float height(float v) const { if (v <= L[0]) return v < L[0] * .98f ? mm[0] - 1 : mm[0]; for (int i = 1; i < n; i++) if (v <= L[i] || i == n - 1) return mm[i - 1] + (mm[i] - mm[i - 1]) * (v - L[i - 1]) / (L[i] - L[i - 1]); return 0; } };
static const TankTable STOCK_TANK = {9, {0, 10, 40, 90, 120, 140, 196, 220, 260}, {.01f, .04f, .302f, 1.686f, 3.336f, 4.574f, 8.039f, 9.524f, 11.999f}};   // from the 3D model of the 2.5 gallon tank; plate starts 10 mm above the outlet
static const TankTable WATER_TANK = {2, {0, 160}, {.258f, 3.703f}};                         // 312 x 69 mm inside; the plate starts 12 mm above the floor
// ------------------------------------------------------------------ the controller's side of B1
struct B1Data { float tankKg, acidKg, stripMm[4], ampsC, ampsW; uint32_t doseMicroL; int dosePump; uint16_t sbFaults, wbFaults, ltFaults[4]; bool sb, wb, lt[4]; };
class B1Master {
 public:
  B1Data d; uint32_t errors = 0; B1Master() { memset(&d, 0, sizeof d); for (int i = 0; i < 6; i++) { lost[i] = 1e9f; good[i] = 0; } }
  // orders for SB-1. Only one pump can be named, so two can never be asked for
  void order(int pump, float mlMin, float speedC, float speedW, uint8_t lights) { o[0] = ++seq; o[1] = (uint16_t)(pump + 1); o[2] = clip(mlMin * 100, 65535); o[3] = clip(speedC * 1000, 1000); o[4] = clip(speedW * 1000, 1000); o[5] = lights; }
  Frame askSb() { return ask(1, o, 6, Sb1::NR); } Frame askWb() { uint16_t z[3] = {seq, (uint16_t)(opB == 10 || opB == 11 ? op : 0), opV}; return ask(10, z, 3, Wb1::NR); } Frame askLt(int i) { uint16_t z[2] = {op, opV}; return opB == 20 + i ? ask(20 + i, z, 2, Strip::NR) : ask(20 + i, 0, 0, Strip::NR); }
  // calibration steps. where: 0 tank scale, 1 acid scale, 2 to 5 level strips A, B, C, water tank. value: g on the scale, or height of the water in 0.1 mm. Then opResult(): 0 wait, 1 done, 2 refused. The order is dropped as soon as the answer is there, so a board that restarts later does not find it
  void calStep(int where, int what, uint16_t value) { opB = where < 2 ? 10 + where : 18 + where; if (++opSeq > 255) opSeq = 1; op = (uint16_t)(opSeq << 8 | (where == 1 ? 16 : 0) | what); opV = value; res = 0; opAge = 0; }
  int opResult() const { return res; }
  void gotSb(const Frame& f) { uint16_t r[10]; if (!readAnswer(f, 1, 0x17, r, 10)) { errors++; return; } good[0]++; lost[0] = 0; d.sbFaults = r[0]; d.dosePump = r[1] - 1; d.doseMicroL = join(r[2], r[3]); d.ampsC = r[4] * .001f; d.ampsW = r[5] * .001f; }
  void gotWb(const Frame& f) { uint16_t r[8]; if (!readAnswer(f, 10, 0x17, r, 8)) { errors++; return; } good[1]++; if (!wbAny || r[5] != cT || r[6] != cA) lost[1] = 0; wbAny = true; cT = r[5]; cA = r[6]; d.wbFaults = r[0]; if (opB == 10 || opB == 11) opGot(r[7]); d.tankKg = Wb1::kgOf(r + 1) * 1e-4f; d.acidKg = Wb1::kgOf(r + 3) * 1e-4f; }   // an answer whose counters stand still is as good as none
  uint32_t seen(int board) const { return good[board]; }                                      // answers taken so far: when it stands still after a question, ask once more
  uint8_t sick() const { uint8_t b = 0; if (!d.sb || (d.sbFaults & (SF_LONG | SF_OVER1 | SF_OVER2 | SF_DRIVER | SF_TIMER | SF_HOT))) b |= 1; if (!d.wb || (d.wbFaults & ~WF_CAL)) b |= 2; for (int i = 0; i < 4; i++) if (!d.lt[i] && !(lost[2 + i] < 4 && (d.ltFaults[i] & LF_CAL) && !(d.ltFaults[i] & LF_CHIP))) b |= 4 << i; return b; }
  // boards that answer but were never calibrated: 1 tank scale, 2 acid scale, 4 to 32 level strips A, B, C, water tank
  uint8_t uncal() const { uint8_t b = d.wb ? d.wbFaults >> 3 & 3 : 0; for (int i = 0; i < 4; i++) if (lost[2 + i] < 4 && (d.ltFaults[i] & LF_CAL)) b |= 4 << i; return b; }
  void gotLt(int i, const Frame& f) { uint16_t r[4]; if (!readAnswer(f, 20 + i, 4, r, 4) && !readAnswer(f, 20 + i, 0x17, r, 4)) { errors++; return; } if (opB == 20 + i) opGot(r[3]); good[2 + i]++; lost[2 + i] = 0; d.ltFaults[i] = r[0]; d.stripMm[i] = r[1] * .1f; }
  // a board that does not answer, or whose sensor is ill, reads zero. The controller core already treats zero as a fault of that part (hazard study: "dead" cases).
  void tick(float dt) { if (opB >= 0 && (opAge += dt) > 8) { res = 2; opB = -1; } for (int i = 0; i < 6; i++) lost[i] += dt; d.sb = lost[0] < .6f; d.wb = lost[1] < 1.2f; if (!d.sb) d.ampsC = d.ampsW = 0; if (!d.wb || (d.wbFaults & (WF_CONV | WF_CAL_T | WF_TANK))) d.tankKg = 0; if (!d.wb || (d.wbFaults & (WF_CONV | WF_CAL_A | WF_ACID))) d.acidKg = 0; for (int i = 0; i < 4; i++) { d.lt[i] = lost[2 + i] < 4 && !(d.ltFaults[i] & ~LF_DRY); if (!d.lt[i]) d.stripMm[i] = 0; } }
 private:
  uint16_t o[6] = {0, 0, 0, 0, 0, 0}, seq = 0, cT = 0, cA = 0; bool wbAny = false; float lost[6]; uint32_t good[6];
  int opB = -1, opSeq = 0, res = 0; uint16_t op = 0, opV = 0; float opAge = 0; void opGot(uint16_t r) { if (opB >= 0 && (r & 0xFF00) == (op & 0xFF00) && (r & 3)) { res = r & 3; opB = -1; } }
  static uint16_t clip(float x, float m) { return x <= 0 ? 0 : x >= m ? (uint16_t)m : (uint16_t)(x + .5f); }
};
}  // namespace ndmb
