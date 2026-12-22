// PR-02 machine controller core. Portable C++11, no heap, no OS calls: the same file runs on the Arduino Opta and in the host simulator.
// MIT license. Everything here runs with no screen, network or cloud.
#pragma once
#include <stdint.h>
#include <math.h>
#include <string.h>
namespace pr02 {
enum { NZ = 8, NP = 7 };                                  // 8 zone outlets, 7 dosing pumps
enum Pump { P_A, P_B, P_C, P_ACID, P_TRIM, P_SPARE, P_BASE };   // DP-A DP-B DP-C DP-D DP-E DP-S DP-U
enum State { IDLE, FILL, SRC_CHECK, DOSE_A, MIX_A, DOSE_B, MIX_B, DOSE_C, MIX_C, TRIM_EC, TRIM_PH, VERIFY, DELIVER, FLUSH_FILL, FLUSH_OUT, DUMP, HOLD, SAFE };
enum Alarm { AL_NONE, AL_DOSE_FAIL, AL_STOCK_LOW, AL_VALVE_OPEN, AL_VALVE_CLOSED, AL_PH_DRIFT, AL_EC_IMPLAUSIBLE, AL_OVERDOSE, AL_OVERFILL, AL_LEAK, AL_DRY_RUN,
             AL_ZONE_LOST, AL_WATCHDOG, AL_POWER_RESTORED, AL_LOW_BATTERY, AL_ESTOP, AL_NO_WATER, AL_PH_LIMIT, AL_DAILY_LIMIT, AL_COUNT };
enum Level { LV_WARN = 1, LV_HIGH = 2, LV_CRIT = 3 };
struct AlarmText { uint8_t level; const char* title; const char* cause; const char* fix; };
inline const AlarmText& alarmText(int a) {
  static const AlarmText T[AL_COUNT] = {
    {0, "", "", ""},
    {2, "Dosing pump did not deliver", "EC change does not match the metered dose, even after one retry.", "Check for air in the suction tube, a closed shutoff valve or a worn pump tube."},
    {1, "Stock tank low", "Less than two batches of stock remain.", "Refill the tank shown. Recipes that need it are skipped."},
    {3, "Valve stuck open", "Level or flow changes while every valve is closed.", "Close the manual water supply, then inspect the valve shown."},
    {2, "Valve stuck closed", "Pump pressure is high but there is no flow.", "Check the hose for a kink, then inspect the valve shown. Other zones continue."},
    {2, "pH probes disagree", "The two pH probes differ by more than 0.30.", "Calibrate both probes. pH dosing is stopped until they agree."},
    {2, "EC reading is not believable", "Measured EC conflicts with the EC predicted from the doses.", "Clean and check the EC probe. The batch was not delivered."},
    {2, "Batch too strong", "EC is above the recipe limit, or a stock tank fell faster than metered.", "The batch went to drain. Calibrate the dosing pump, then press Acknowledge."},
    {3, "Mixing tank overfull", "The independent high-level switch closed the water inlet.", "Inspect the inlet valve IV-01 and level transmitter LT-M."},
    {3, "Leak detected", "Water in the drip tray.", "Water inlet and pumps are off. Empty the tray and find the leak."},
    {2, "Pump running dry", "Pump current is low and there is no flow.", "Check the tank outlet and suction hose."},
    {1, "Zone link lost", "No message from the zone sensors.", "Check the zone cable. The zone gets a fixed safe schedule."},
    {3, "Controller restarted by watchdog", "The controller stopped responding. All outputs were switched off.", "If this repeats, export the log and replace the controller."},
    {1, "Power was restored", "Supply was interrupted during operation.", "None. The tank was measured again before continuing."},
    {1, "Low battery", "Supply is below 22.0 V.", "Batches are paused. Root-zone water comes first."},
    {3, "Emergency stop pressed", "Hard-wired power to pumps and valves is off.", "Make the machine safe, release the button, then press Reset."},
    {2, "No water supply", "The tank is not filling.", "Open the supply and clean the inlet strainer."},
    {2, "pH dose limit reached", "The per-batch acid or base limit was reached.", "Check cartridge strength and probe calibration."},
    {2, "Daily dose limit reached", "The zone reached its daily limit.", "Review the zone sensors before raising the limit."} };
  return T[a < AL_COUNT ? a : 0];
}
struct Inputs {               // physical units, already scaled by the I/O layer
  float level_L, stock_L[NP], ph1, ph2, ec, temp, flowIn_Lpm, flowOut_Lpm, press_bar, pumpAmps, volts;
  bool highSwitch, leak, estopOK, reset;
  struct Zone { bool online; float level_pct, ec, ph; } zone[NZ];
};
struct Outputs { bool inlet, recirc, pump, drain, zone[NZ]; bool dose[NP]; bool horn, red, amber, green; bool heartbeat; };
struct Recipe { float ec, ph, phBand, mlA, mlB, mlC, ecTol; };       // targets for the 3x batch; mL of 200x stock
struct ZoneCfg { bool enabled; Recipe r; float tank_L, minPct, maxBatchDay; uint8_t risk; };
struct Config {
  float batch_L, flush_L, pumpMlps[NP], maxPhMlBatch, stockMin_L, lowVolt, ecPerMl[NP];   // ecPerMl: mS/cm per (mL/L) of stock
  ZoneCfg z[NZ];
  Config() { memset(this, 0, sizeof(*this)); batch_L = 19; flush_L = 2; maxPhMlBatch = 40; stockMin_L = 0.6f; lowVolt = 22.0f;
    const float q[NP] = {3.63f, 3.63f, 3.63f, 0.73f, 0.73f, 0.73f, 0.73f}; memcpy(pumpMlps, q, sizeof q);
    const float k[NP] = {.105f, .105f, .075f, 0, .105f, 0, 0}; memcpy(ecPerMl, k, sizeof k); }
};
struct LogEntry { uint32_t t; uint8_t alarm, zone; };
class Controller {
 public:
  Config cfg; State st = IDLE; int zone = -1; Outputs out; uint8_t active[AL_COUNT]; uint8_t alarmZone[AL_COUNT];
  LogEntry log[64]; uint16_t nlog = 0; uint32_t now = 0; uint32_t batches = 0, dumped = 0; float dosed[NP]; float deliveredL = 0; float ecPred = 0, ecSrc = 0;
  uint16_t today[NZ]; uint32_t lastFed[NZ]; bool blocked[NZ]; bool phLocked = false; uint8_t strong = 0;
  Controller() { memset(active, 0, sizeof active); memset(alarmZone, 0, sizeof alarmZone); memset(today, 0, sizeof today); memset(lastFed, 0, sizeof lastFed); memset(blocked, 0, sizeof blocked); memset(dosed, 0, sizeof dosed); off(); }

  // Non-volatile image. Stored on every state change.
  struct Nv { uint32_t magic; uint8_t st; int8_t zone; uint16_t today[NZ]; uint32_t crc; };
  Nv save() const { Nv n; memset(&n, 0, sizeof n); n.magic = 0x50523032; n.st = st; n.zone = (int8_t)zone; memcpy(n.today, today, sizeof today); n.crc = sum(n); return n; }
  // After any restart nothing resumes blindly: measure first; a part-made batch of unknown content goes to drain.
  void restore(const Nv& n, bool watchdog) {
    if (n.magic != 0x50523032 || n.crc != sum(n)) return;
    memcpy(today, n.today, sizeof today); raise(watchdog ? AL_WATCHDOG : AL_POWER_RESTORED, 255); restartCheck = true; }

  void newDay() { memset(today, 0, sizeof today); }
  // In SAFE the heartbeat stops too, so WD-1 opens and removes machine power even if an output is welded on.
  void tick(uint32_t ms, const Inputs& in) {
    dt = (now == 0) ? 0.0f : (ms - now) / 1000.0f; now = ms; off();
    if (interlocks(in)) { indicators(); lastLevel = in.level_L; return; }
    out.heartbeat = (ms / 500) & 1; run(in); indicators(); guard(); }
  void acknowledge(int a) { if (a == AL_VALVE_CLOSED || a == AL_DOSE_FAIL || a == AL_EC_IMPLAUSIBLE || a == AL_OVERDOSE || a == AL_WATCHDOG || a == AL_POWER_RESTORED || a == AL_PH_LIMIT || a == AL_NO_WATER || a == AL_DRY_RUN) { active[a] = 0; strong = 0; if (a == AL_VALVE_CLOSED) memset(blocked, 0, sizeof blocked); if (st == HOLD) go(DUMP); } }

 private:
  float dt = 0, tState = 0, target = 0, ecBefore = 0, lastLevel = 0, faultT[8] = {0}, phMl = 0, startLevel = 0, restLevel = 0, restT = 0, trimMl = 0, reqMl = 0, stock0 = 0; int retry = 0, mixN = 0; bool restartCheck = false, phStep = false;
  static uint32_t sum(const Nv& n) { const uint8_t* p = (const uint8_t*)&n; uint32_t s = 2166136261u; for (size_t i = 0; i < sizeof(Nv) - 4; i++) s = (s ^ p[i]) * 16777619u; return s; }
  void off() { memset(&out, 0, sizeof out); }
  void go(State s) { st = s; tState = 0; memset(faultT, 0, sizeof faultT); }
  void raise(int a, int z) { if (!active[a]) { log[nlog % 64].t = now; log[nlog % 64].alarm = (uint8_t)a; log[nlog % 64].zone = (uint8_t)z; nlog++; } active[a] = 1; alarmZone[a] = (uint8_t)z; }
  bool hold(int i, bool c, float s) { faultT[i] = c ? faultT[i] + dt : 0; return faultT[i] >= s; }
  void indicators() { int lv = 0; for (int a = 1; a < AL_COUNT; a++) if (active[a] && alarmText(a).level > lv) lv = alarmText(a).level; out.red = lv >= LV_HIGH; out.amber = lv == LV_WARN; out.green = lv == 0; out.horn = lv == LV_CRIT || (lv == LV_HIGH && (now / 1000) % 10 == 0); }
  // Last line of software defence: the output image can never open a forbidden combination, whatever the state logic did.
  void guard() {
    int n = 0; for (int i = 0; i < NP; i++) n += out.dose[i]; if (n > 1) memset(out.dose, 0, sizeof out.dose);           // one dosing pump at a time: A never meets B, acid never meets base
    if (n && !(out.pump && out.recirc)) memset(out.dose, 0, sizeof out.dose);                                            // only dose into moving water
    int v = 0; for (int i = 0; i < NZ; i++) v += out.zone[i]; if (v > 1) memset(out.zone, 0, sizeof out.zone);
    if (v && (out.inlet || n)) { memset(out.zone, 0, sizeof out.zone); out.pump = false; }
    if (out.inlet && lastLevel > cfg.batch_L + 0.8f) out.inlet = false; }
  bool interlocks(const Inputs& in) {
    if (!in.estopOK) { raise(AL_ESTOP, 255); go(SAFE); }
    if (in.leak) { raise(AL_LEAK, 255); go(SAFE); }
    if (in.highSwitch && st != DUMP) { raise(AL_OVERFILL, 255); go(SAFE); }
    if (st == SAFE) { if (in.reset && in.estopOK && !in.leak) { active[AL_ESTOP] = active[AL_LEAK] = active[AL_OVERFILL] = active[AL_VALVE_OPEN] = 0; restartCheck = true; go(in.highSwitch ? DUMP : IDLE); } return true; }   // an overfull tank is pumped to drain after Reset; the inlet stays shut
    if (hold(7, in.volts < cfg.lowVolt, 5)) raise(AL_LOW_BATTERY, 255); else if (in.volts > cfg.lowVolt + 1.0f) active[AL_LOW_BATTERY] = 0;
    for (int i = 0; i < NZ; i++) if (cfg.z[i].enabled && !in.zone[i].online) raise(AL_ZONE_LOST, i);
    bool lost = false; for (int i = 0; i < NZ; i++) lost |= cfg.z[i].enabled && !in.zone[i].online; if (!lost) active[AL_ZONE_LOST] = 0;
    phLocked = fabsf(in.ph1 - in.ph2) > 0.30f; if (phLocked) raise(AL_PH_DRIFT, 255); else active[AL_PH_DRIFT] = 0;
    bool low = false; for (int i = 0; i < NP; i++) if (i != P_SPARE && in.stock_L[i] < (i < 3 ? cfg.stockMin_L : 0.05f)) { low = true; alarmZone[AL_STOCK_LOW] = (uint8_t)i; } if (low) raise(AL_STOCK_LOW, alarmZone[AL_STOCK_LOW]); else active[AL_STOCK_LOW] = 0;
    return false; }
  int choose(const Inputs& in) {            // rank by crop risk, tank level and waiting time
    int best = -1; float bs = 0; for (int i = 0; i < NZ; i++) { const ZoneCfg& z = cfg.z[i]; if (!z.enabled || blocked[i]) continue; if (today[i] >= z.maxBatchDay) { if (in.zone[i].online && in.zone[i].level_pct < z.minPct) raise(AL_DAILY_LIMIT, i); continue; }
      if ((z.r.mlA > 0 && in.stock_L[P_A] < cfg.stockMin_L) || (z.r.mlB > 0 && in.stock_L[P_B] < cfg.stockMin_L) || (z.r.mlC > 0 && in.stock_L[P_C] < cfg.stockMin_L)) continue;
      float wait = (now - lastFed[i]) / 3.6e6f, s;
      if (in.zone[i].online) { if (in.zone[i].level_pct > z.minPct) continue; s = z.risk * 10 + (z.minPct - in.zone[i].level_pct) + wait; }
      else { if (wait < 12) continue; s = z.risk * 10; }                                                                    // link lost: one batch per 12 h, still inside the daily limit
      if (s > bs) { bs = s; best = i; } } return best; }
  void recirc() { out.pump = true; out.recirc = true; }
  void dose(int p, float ml, const Inputs& in, State next) {
    if (tState == 0) { ecBefore = in.ec; reqMl = ml; stock0 = in.stock_L[p]; } recirc(); tState += dt;
    float run = ml / cfg.pumpMlps[p]; if (tState > 2 && tState - 2 < run) { out.dose[p] = true; dosed[p] += cfg.pumpMlps[p] * dt; }
    if (tState >= run + 2) go(next); }
  void mix(int p, float ml, const Inputs& in, State again, State next) {
    recirc(); tState += dt; if (tState < 90) return;
    float want = cfg.ecPerMl[p] * ml / cfg.batch_L, got = in.ec - ecBefore;
    float used = (stock0 - in.stock_L[p]) * 1000;                                                                         // independent check: the stock tank's own level must fall by the metered volume
    if (ml > 0 && used > 1.35f * ml + 40) { raise(AL_OVERDOSE, zone); tooStrong(); return; }
    if (ml > 0 && (got < 0.6f * want || got > 1.5f * want + 0.1f)) {
      if (used > 0.5f * ml) { raise(AL_EC_IMPLAUSIBLE, zone); go(HOLD); return; }                                          // stock left the tank but EC disagrees: never dose again on a bad probe
      if (retry == 0 && got < 0.15f * want) { retry = 1; go(again); return; }
      raise(AL_DOSE_FAIL, zone); go(HOLD); return; }
    ecPred += want; retry = 0; go(next); }
  void tooStrong() { if (++strong >= 2) go(HOLD); else go(DUMP); }                                                           // one remake, then wait for a person instead of wasting stock
  bool supervisePump(const Inputs& in, bool expectOut) {                                                                   // true when a fault stopped the pump
    if (hold(0, tState > 3 && in.pumpAmps < 0.8f && in.flowOut_Lpm < 0.5f && in.press_bar < 0.2f, 4)) { raise(AL_DRY_RUN, zone); go(HOLD); return true; }
    if (expectOut && hold(1, tState > 2 && in.press_bar > 2.6f && in.flowOut_Lpm < 0.5f, 5)) { raise(AL_VALVE_CLOSED, zone); if (zone >= 0) blocked[zone] = true; go(DUMP); return true; }
    return false; }
  void run(const Inputs& in) {
    bool still = st == IDLE || st == HOLD;                                                                                 // everything closed: level must not move
    if (still) { if (restT == 0) restLevel = in.level_L; restT += dt; if (restT > 20) { if (fabsf(in.level_L - restLevel) > 0.4f) { raise(AL_VALVE_OPEN, 255); go(SAFE); return; } } if (restT > 600) restT = 0; } else restT = 0;
    lastLevel = in.level_L; const Recipe* r = zone >= 0 ? &cfg.z[zone].r : 0;
    switch (st) {
      case IDLE: tState += dt; if (tState < 25) return;                                                                    // leave time for the leak-by test between batches
        if (restartCheck) { restartCheck = false; if (in.level_L > 0.6f) { go(DUMP); return; } }
        if (active[AL_LOW_BATTERY] ) return;
        zone = choose(in); if (zone < 0) return; memset(dosed, 0, sizeof dosed); ecPred = 0; phMl = trimMl = 0; retry = 0; startLevel = in.level_L; go(FILL); return;
      case FILL: case FLUSH_FILL: { float goal = st == FILL ? cfg.batch_L : cfg.flush_L; tState += dt; if (in.level_L >= goal) { go(st == FILL ? SRC_CHECK : FLUSH_OUT); return; } out.inlet = true;
        if (hold(2, tState > 4 && in.flowIn_Lpm < 0.4f, 15)) { raise(AL_NO_WATER, zone); go(HOLD); } return; }
      case SRC_CHECK: recirc(); tState += dt; if (supervisePump(in, false)) return; if (tState > 30) { ecSrc = in.ec; ecPred = in.ec; if (in.ec < -0.05f || in.ec > 1.0f) { raise(AL_EC_IMPLAUSIBLE, zone); go(HOLD); return; } go(DOSE_A); } return;
      case DOSE_A: dose(P_A, r->mlA, in, MIX_A); return;   case MIX_A: mix(P_A, r->mlA, in, DOSE_A, DOSE_B); return;
      case DOSE_B: dose(P_B, r->mlB, in, MIX_B); return;   case MIX_B: mix(P_B, r->mlB, in, DOSE_B, r->mlC > 0 ? DOSE_C : TRIM_EC); return;
      case DOSE_C: dose(P_C, r->mlC, in, MIX_C); return;   case MIX_C: mix(P_C, r->mlC, in, DOSE_C, TRIM_EC); return;
      case TRIM_EC: { recirc(); tState += dt; float e = r->ec - in.ec;
        if (in.ec > r->ec * 1.12f) { raise(AL_OVERDOSE, zone); tooStrong(); return; }
        if (trimMl == 0) { if (fabsf(in.ec - ecPred) > 0.15f * ecPred + 0.1f) { raise(AL_EC_IMPLAUSIBLE, zone); go(HOLD); return; }
          if (e < r->ecTol) { go(TRIM_PH); return; } reqMl = fminf(60.0f, e * cfg.batch_L / cfg.ecPerMl[P_TRIM] * 0.8f); } if (tState < 60 + reqMl / cfg.pumpMlps[P_TRIM]) { if (trimMl < reqMl) { out.dose[P_TRIM] = true; trimMl += cfg.pumpMlps[P_TRIM] * dt; dosed[P_TRIM] += cfg.pumpMlps[P_TRIM] * dt; } } else { ecPred += cfg.ecPerMl[P_TRIM] * trimMl / cfg.batch_L; go(TRIM_PH); } return; }
      case TRIM_PH: { recirc(); float ph = 0.5f * (in.ph1 + in.ph2), e = ph - r->ph; if (phLocked) { go(HOLD); return; }
        if (tState == 0) { if (fabsf(e) <= r->phBand) { tState = 0; go(VERIFY); return; } if (phMl >= cfg.maxPhMlBatch) { raise(AL_PH_LIMIT, zone); go(HOLD); return; } reqMl = fminf(4.0f, fmaxf(0.3f, fabsf(e) * 2.5f)); phStep = e > 0; }
        tState += dt; int p = phStep ? P_ACID : P_BASE; float run = reqMl / cfg.pumpMlps[p]; if (tState <= run) { out.dose[p] = true; phMl += cfg.pumpMlps[p] * dt; dosed[p] += cfg.pumpMlps[p] * dt; } else if (tState > run + 45) tState = 0; return; }
      case VERIFY: recirc(); tState += dt; if (tState < 45) return;                                                        // two independent checks: probe against metered volume, and probe against recipe
        if (fabsf(in.ec - ecPred) > 0.15f * ecPred + 0.1f) { raise(AL_EC_IMPLAUSIBLE, zone); go(HOLD); return; }
        if (in.ec > r->ec * 1.12f || in.ec < r->ec * 0.85f || fabsf(0.5f * (in.ph1 + in.ph2) - r->ph) > r->phBand + 0.25f) { raise(AL_OVERDOSE, zone); tooStrong(); return; }
        strong = 0; startLevel = in.level_L; go(DELIVER); return;
      case DELIVER: out.zone[zone] = true; out.pump = true; tState += dt; if (supervisePump(in, true)) return; if (in.level_L < 0.25f) { deliveredL += startLevel; batches++; today[zone]++; lastFed[zone] = now; go(FLUSH_FILL); } return;
      case FLUSH_OUT: out.zone[zone] = true; out.pump = true; tState += dt; if (supervisePump(in, true)) return; if (in.level_L < 0.25f) go(IDLE); return;
      case DUMP: out.drain = true; out.pump = true; tState += dt; if (supervisePump(in, false)) return; if (in.level_L < 0.25f) { dumped++; go(IDLE); } return;
      case HOLD: if (st == HOLD && active[AL_PH_DRIFT] == 0 && !active[AL_DOSE_FAIL] && !active[AL_EC_IMPLAUSIBLE] && !active[AL_NO_WATER] && !active[AL_DRY_RUN] && !active[AL_PH_LIMIT] && !active[AL_OVERDOSE]) go(DUMP); return;
      case SAFE: return; } }
};
}  // namespace pr02
