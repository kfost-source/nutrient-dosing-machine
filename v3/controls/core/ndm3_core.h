// Nutrient Dosing Machine Version 3 controller core. Portable C++11, no heap, no OS calls.
// Reworked copy of the Version 1 core (MIT license). Same rules kept: runs with no screen or network, measures before it resumes,
// one dosing pump at a time, and a final guard that no state can bypass. New: weighed doses, acid first, blending on the way out,
// pH up in the dilution water only, water wand, guide lights, probe calibration.
#pragma once
#include <stdint.h>
#include <math.h>
#include <string.h>
#include <stddef.h>
namespace ndm3 {
enum { NZ = 8, NP = 7 };
enum Pump { P_A, P_B, P_C, P_ACID, P_EC, P_BASE, P_FINE };   // P_FINE: small second acid pump, 3 mL/min at most by its own gearing, same bottle as P_ACID
enum Tank { T_A, T_B, T_C, T_ACID, T_EC, T_SPARE, T_BASE, NT };   // order of the filler lights
enum State { IDLE, FILL, SRC_CHECK, TITRATE, ACID, AIR, DOSE_A, MIX_A, DOSE_B, MIX_B, DOSE_C, MIX_C, TRIM_EC, VERIFY, DELIVER, VALVE_TEST, RINSE_FILL, RINSE_OUT, DUMP, HOLD, SAFE, WAND, CAL, PARK, SAFETEST, FLUSH, CLEAN, SETUP, NSTATE };
enum Alarm { AL_NONE, AL_DOSE_FAIL, AL_STOCK_LOW, AL_VALVE_OPEN, AL_VALVE_CLOSED, AL_PH_DRIFT, AL_EC_IMPLAUSIBLE, AL_OVERDOSE, AL_OVERFILL, AL_LEAK, AL_DRY_RUN,
  AL_ZONE_LOST, AL_WATCHDOG, AL_POWER_RESTORED, AL_LOW_BATTERY, AL_ESTOP, AL_NO_WATER, AL_DAILY_LIMIT, AL_SCALE, AL_ACID_CHECK, AL_ALK_CHANGED, AL_DILUTION, AL_OUTLET,
  AL_HOSE_OFF, AL_PUMP_WORN, AL_WAND_SPILL, AL_WAND_VALVE, AL_WRONG_TANK, AL_CAL_DUE, AL_CAL_BAD, AL_ZONE_LEAK, AL_ZONE_METER, AL_WEAK, AL_ACID_LEAK, AL_FINE_ACID, AL_TEMP, AL_OUT_PROBE, AL_BLEND, AL_WATER_LEVEL, AL_CELL, AL_STOP_TEST, AL_SOURCE, AL_SAFETY_DUE, AL_CLEAN_DUE, AL_RECIPE, AL_NOT_RINSED, AL_BOARD, AL_SETUP, AL_FAN, AL_HOT, AL_DOG, AL_TOPUP, AL_COUNT };
enum Level { LV_WARN = 1, LV_HIGH = 2, LV_CRIT = 3 };
enum Refusal { RF_NONE, RF_BUSY, RF_HARD_WATER, RF_TOO_FULL, RF_LOCKED, RF_BAD, RF_NO_LEVEL, RF_SETUP };
struct AlarmText { uint8_t level; const char* title; const char* cause; const char* fix; };
inline const AlarmText& alarmText(int a) {
  static const AlarmText T[AL_COUNT] = { {0, "", "", ""},
    {2, "Dosing pump did not deliver", "The scale did not see the dose arrive, even after one retry.", "Check for air in the suction tube, a closed shutoff valve or a worn pump tube."},
    {1, "Stock is low", "Less than two batches are left in the tank or bottle shown.", "Follow the light on top of the machine and refill it."},
    {3, "Valve stuck open", "Water moved while every valve was told to close.", "Close the manual water supply, then inspect the valve shown."},
    {2, "Valve stuck closed", "The pump is pushing but nothing flows.", "Check the hose for a kink, then inspect the valve shown. Other zones continue."},
    {2, "pH probes disagree", "The two tank pH probes differ by more than 0.30.", "Calibrate both probes in the cups on the work top."},
    {2, "EC reading is not believable", "The EC probe disagrees with the weighed doses.", "Clean and calibrate the EC probe. The batch was not delivered."},
    {2, "Batch too strong", "The scale saw more stock arrive than was asked for.", "The batch goes to drain. If it repeats, replace that pump's tube."},
    {3, "Mixing tank overfull", "The separate high-level switch closed the filling valve.", "Press Reset to drain it, then check the scale."},
    {3, "Leak detected", "There is water in the drip tray.", "Water and pumps are off. Open the tray drain, then find the leak."},
    {2, "Pump running dry", "Pump current is low and there is no flow.", "Check the tank outlet and suction hose."},
    {1, "Zone link lost", "No message from the zone sensors.", "Check the zone cable. The zone gets a small timed schedule."},
    {3, "Controller restarted by watchdog", "The controller stopped responding. All outputs were switched off.", "If this repeats, save the log and replace the controller."},
    {1, "Power was restored", "Power was lost during a batch.", "Press OK to continue. The unfinished batch goes to drain."},
    {1, "Low battery", "Supply is below 22.0 V.", "New batches are paused until the battery recovers."},
    {3, "Emergency stop pressed", "Hard-wired power to pumps and valves is off. After switching the machine on this message is normal.", "Make the machine safe and release the button. Wait 5 seconds, then press Reset."},
    {2, "No water supply", "The water tank is not filling.", "Open the supply and clean the inlet strainer."},
    {2, "Daily limit reached", "The zone has had its largest safe amount today.", "Look at the plants and the zone sensors before raising the limit."},
    {2, "Scale reading is wrong", "The scale disagrees with the water meter or the dose.", "Check that nothing touches the mixing tank, then press OK."},
    {2, "Acid amount not confirmed", "The acid bottle's weight or the pH does not match the dose.", "Check the acid bottle and its tube. The batch was not delivered."},
    {2, "Your water has changed", "The water needs a different amount of acid than last time.", "If you changed the supply, press OK to accept it."},
    {2, "Dilution water stopped", "Concentrate was shut off because plain water stopped.", "Check the water pump and the water tank."},
    {3, "Delivery stopped by the outlet check", "The solution leaving the machine was too strong or too acidic.", "The rest of the batch goes to drain. Calibrate the outlet probes."},
    {3, "Zone hose may be off", "Water left the machine but did not reach the zone tank.", "Check the hose of the zone shown, then press Reset."},
    {1, "Pump tube is wearing", "The scale shows this pump moves less than it should.", "Doses are corrected. Replace the pump tube this week."},
    {2, "Wand water did not reach the tank", "The tank's level did not rise while the wand was running.", "Check where the wand is pointing. Wipe up any spill."},
    {3, "Wand valve is leaking", "Water flows in the wand while the trigger is released.", "Close the manual water supply and replace the wand valve."},
    {3, "Water went into the wrong tank", "Another tank rose during the refill.", "Do not use that tank. Empty and rinse it, then press Reset."},
    {2, "Probe calibration is due", "A probe was last calibrated more than 30 days ago.", "Put the probes in the cups on the work top and follow the steps."},
    {1, "Calibration was not accepted", "The reading was too far from the buffer's value.", "Use fresh buffer and rinse the probe. Replace it if this repeats."},
    {2, "Water on the floor at a crop tank", "The floor sensor beside the crop tank is wet, or its wire is cut.", "Check that tank and its hose. Dry the sensor, then press OK."},
    {2, "Crop tank did not rise as expected", "The crop tank's level does not match the amount sent.", "Look for a slow leak at the hose, then check the dip tube."},
    {2, "Batch came out too weak", "It was still too weak after topping up A, B and C together.", "Check that the packs dissolved and were filled to the right line. Then calibrate the EC probe."},
    {3, "Acid is leaving the bottle", "The acid bottle got lighter while both acid pumps were off.", "Close the acid valve. Look for a loose tube or a pump that keeps turning, then press Reset."},
    {1, "Fine acid pump needs a look", "It moved a different amount of acid than it was told to.", "Check its tube, then press OK. Until then the pH ends a little high, as it would without this pump."},
    {1, "Too hot or too cold to run", "The control box or the water is outside its limits.", "Shade the machine or warm the room. It carries on by itself."},
    {1, "Outlet pH probe looks wrong", "Twice in a row it did not match the pH worked out for this mix.", "Calibrate the outlet probe in the cups. Until then the fine acid pump stays off."},
    {2, "The blend was wrong", "What left the machine was not the strength or pH that was asked for.", "Check valve CV-01, both pumps and the two flow meters. The rest of the batch goes to drain."},
    {3, "Water tank level looks stuck", "Much more water went in than the small water tank can hold.", "Close the manual water supply. Clean the level sensor in the water tank, then press Reset."},
    {2, "Tank probes look stuck", "Plain water did not read like plain water.", "Clean the flow cell and its thin tube, then calibrate both probes."},
    {3, "The outlet stop did not close", "The daily self-test found flow after the outlet stop was told to cut it.", "Do not use the machine. Relay K4 or valve SV-01 needs replacing."},
    {2, "House water shutoff does not close", "Water still came through valve SV-S after it was told to close.", "Close the water by hand after each use until SV-S is replaced. Valve IV-01 still protects the room."},
    {2, "Monthly safety test is due", "The high switch, tray sensor and stop button were last tested more than 30 days ago.", "Open Calibrate and follow the steps. No new batch starts a week after the due date."},
    {1, "Cleaning is due", "The mixing tank and lines were last cleaned more than 30 days ago.", "Open Fill and clean, then Cleaning cycle. It takes about 35 minutes, mostly by itself."},
    {2, "A recipe or limit has changed by itself", "The stored crop settings do not match their check number.", "Do not press OK until you have checked every line on the Recipes page."},
    {2, "Cleaner may still be inside", "The last rinse did not read like plain water.", "Run the cleaning cycle again with no cleaner."},
    {2, "A circuit board does not answer", "The board shown stopped answering, or it found a fault in what it drives.", "Check its cable and plugs, then press OK. If it comes back, replace the board or the part it drives."},
    {1, "First start is not finished", "This machine has not been set up completely, or a new board was put in.", "Open First start and do the steps that are still open."},
    {1, "Control box fan or filter", "The control box is warmer than it should be for this room, or one of its two temperature sensors does not answer.", "Check that the fan under the box turns and clean both filter mats. Keep the sun off the door. The message goes away by itself."},
    {2, "Control box is too hot", "The air at the controller is above 55 C. Its parts are made for 50 C.", "Switch the machine off at the main switch and let it cool. Then check the fan and both filter mats."},
    {2, "Safety test: the power did not switch off", "When the controller held back its pulse, a watchdog relay or the safety relay stayed on, or did not report. One of them may be welded.", "Do not use the machine. Have an electrician replace the safety board OS-1, or in the prototype the watchdog relay, then do the safety test again."},
    {1, "Batches keep needing a top-up", "Three batches in a row came out weak and were filled up with more A, B and C.", "Check that the packs dissolved and that each got 1.9 L of water. Then calibrate the EC probe."} };
  return T[a < AL_COUNT ? a : 0]; }
static const float NO_SENSOR = -400;
struct Inputs {   // physical units from the I/O layer
  float scale_kg, acid_kg, stock_L[NT], ph1, ph2, ec, temp, break_L, flowIn_Lpm, flowConc_Lpm, flowWater_Lpm, press_bar, ampsC, ampsW, volts, outPh, outEc, panelC, roomC;   // panelC: air at the top controller. roomC: air the fan takes in, NO_SENSOR on a board without that input. press_bar comes from a pressure switch: 0 when open, 3 when closed at 2.6 bar
  bool highSwitch, leak, estopOK, reset, wandTrigger; uint8_t boards, uncal, opDone, dogs;   // dogs: 4 when the two watchdog relays report by wires of their own, plus 1 and 2 for a relay whose contact proves that it has let go. 0 in the prototype. boards: one bit for each own board that does not answer or reports a fault: pumps, scales, level strips A, B, C, water tank, and output modules. uncal: scales or strips never calibrated, 1 tank scale, 2 acid scale, 4 to 32 the strips. opDone: answer to out.op, 1 done, 2 refused
  struct Zone { bool online, leak;  float level_L, ec, ph, arrived_L; uint16_t seq; } zone[NZ]; };   // seq: goes up with every new level measurement; a kit measures only now and then
// op: calibration step for a scale (opWhere 0 tank, 1 acid) or a level strip (2 to 5), 1 empty, 2 known amount, opValue in kg or L
struct Outputs { uint8_t op, opWhere; float opValue; bool source, inlet, fillValve, concValve, recirc, series, wand, drain, zone[NZ], dose[NP], air, horn, red, amber, green, heartbeat, light[NT], inside, testStop, stirA, stirBC, baseSel; float pumpC, pumpW, baseMlMin, fineMlMin; };
struct Crop { float ec1x, ph, ecStop, sMax, area, tank_L; bool enabled, lowPh; uint8_t risk; };        // EC above source at 1x
struct Config { float maxBatch_L, minBatch_L, conc, concLow, rinse_L, pumpMlps[NP], ecPerMl[NP], stockMin_L, stockFull_L, pack_L, packWater_L, lowVolt, totalLpm, pumpMaxLpm, acidShare, fineMax, baseMax, hotC; Crop z[NZ];
  Config() { memset(this, 0, sizeof *this); maxBatch_L = 19; minBatch_L = 4; conc = 3; concLow = 1.5f; rinse_L = 2; stockMin_L = .8f; stockFull_L = 8.9f; pack_L = 2; packWater_L = 1.9f; lowVolt = 22; totalLpm = 7.5f; pumpMaxLpm = 11.3f; acidShare = .91f; fineMax = baseMax = 3; hotC = 49;   // hotC: the bought controller and screen stand 50 C. The sensor is right above the controller, one degree is for its error
    const float q[NP] = {5, 5, 5, 1, 1, 1, .05f}, k[NP] = {.144f, .072f, .132f, 0, .132f, 0, 0}; memcpy(pumpMlps, q, sizeof q); memcpy(ecPerMl, k, sizeof k); } };   // mS/cm per mL/L of stock, ESTIMATED for the 200x stocks
struct LogEntry { uint32_t t;   // seconds of running time
  uint8_t alarm, zone; };
struct Cal { float gain, off; uint32_t t; bool ok; };
// Independent outlet stop. Meant for its own small processor with its own power switch; it shares only the commanded strength.
struct OutletStop { float bad = 0, high = 0; bool tripped = false;   // acid, too strong or a dead probe: 1.5 s. Too alkaline: 20 s, because plain water leads every delivery
  void tick(float dt, bool running, float ph, float ec, float ecLimit) { bool f = !(ph >= 5.0f && ph <= 9.5f) || !(ec >= -.05f && ec <= ecLimit); bad = running && f ? bad + dt : 0; high = running && ph > 7.6f ? high + dt : 0; if (bad >= 1.5f || high >= 20) tripped = true; } };
// Independent water stop. Runs on the same small processor as OutletStop, with its own input on the inlet meter and on the tray sensor, and its own relay K5 in the power of both house water valves.
// The largest real refill is 72 L in one go, with a tap that gives only 4 L/min. A wet, cut or unread tray sensor closes the water after 2 s.
struct WaterStop { float runL = 0, runT = 0, idle = 0, wet = 0; bool tripped = false;
  void tick(float dt, bool inletOn, float flowLpm, bool trayDry) { bool f = flowLpm > .3f; idle = f || inletOn ? 0 : idle + dt; if (idle > 60) runL = runT = 0; runL += fmaxf(0, flowLpm) * dt / 60; if (inletOn) runT += dt; wet = trayDry ? 0 : wet + dt; if (runL > 90 || runT > 1800 || wet > 2) tripped = true; } };
// the crop plan of 40 square metres that the design was calculated for: area, strength, how far a weak tank may be corrected, pH goal, fill mark in litres above the pump (a peak day plus one delivery, plus up to a quarter). n: outlets in use
inline void cropPlan(Config& c, int n) { const float A[NZ] = {4.5f, 1, 10, 7, 2.5f, 15, 5, 5}, E[NZ] = {1.5f, 1.5f, 2.4f, 1.8f, 2.0f, 1.6f, 1.5f, 1.5f}, M[NZ] = {1.27f, 1.21f, 1.27f, 1.11f, 1.50f, 1.25f, 1.2f, 1.2f}, PHT[NZ] = {5.8f, 5.8f, 6, 5.8f, 5.5f, 5.8f, 6, 6}, U[NZ] = {161, 36, 271, 190, 91, 371, 171, 171}; const bool fr[NZ] = {0, 0, 1, 1, 1, 1, 0, 0};
  for (int i = 0; i < NZ; i++) { Crop& z = c.z[i]; z.enabled = i < n; z.ec1x = E[i]; z.ph = PHT[i]; z.lowPh = z.ph < 5.6f; z.ecStop = E[i] * M[i]; z.sMax = M[i]; z.area = A[i]; z.tank_L = U[i]; z.risk = fr[i] ? 2 : 3; } }
class Controller {
 public:
  Config cfg; State st = IDLE; int zone = -1; Outputs out; uint8_t active[AL_COUNT], alarmZone[AL_COUNT]; LogEntry log[64]; uint16_t nlog = 0; uint32_t now = 0, batches = 0, dumped = 0;
  float todayL[NZ], deliveredL = 0, alk = -1, alkNow = 0, gain[NP], strength = 1, batchL = 0, finalL = 0, baseUsed = 0, acidUsed = 0, ecLimit = 9, wandGoal = 0, wandL = 0, ecSrc = 0, srcGood = 0 /* the source's EC in the last batch that was good: a wrong reading in a failed batch must not make a healthy crop look weak */; uint32_t lastFed[NZ], sec = 0; bool blocked[NZ], locked[NT], phLocked = false, useBase = false, fineOff = false; float conc = 3, fineRate = 0, fineUsed = 0, stirT[3] = {0}, dayUse[NT], avgUse[NT]; uint32_t weakFixed = 0; int weakRow = 0;   // weakRow: topped-up batches one after the other
  int wandTank = -1, refusal = RF_NONE; Cal calPh1, calPh2, calOut, calEc1, calEcO; bool allValvesBad = false; bool outletTrip = false; int chkZone = -1;   // chkZone: crop tank whose level is being compared after a delivery. sec: seconds of running time, kept over a power cut; every date below is one of these
  Controller() { memset(active, 0, sizeof active); memset(alarmZone, 0, sizeof alarmZone); memset(todayL, 0, sizeof todayL); memset(lastFed, 0, sizeof lastFed); memset(blocked, 0, sizeof blocked); memset(locked, 0, sizeof locked); memset(dayUse, 0, sizeof dayUse); memset(avgUse, 0, sizeof avgUse); for (int i = 0; i < NP; i++) gain[i] = 1; Cal c = {1, 0, 0, false};   // a new machine: nothing is calibrated or tested yet
    calPh1 = calPh2 = calOut = calEc1 = calEcO = c; off(); }
  // what must survive a power cut. Up to 3.6.0 the probe calibration, the dates of the monthly tests, blocked crops and changed recipes were missing here and were forgotten
  struct Nv { uint32_t magic; float todayL[NZ], alk, gain[NP], stirT[3], avgUse[NT], dayUse[NT], ecClean, bottle[2]; uint32_t sec, safeT, cleanT, lastRun, lastFed[NZ], recipes; Cal cal[5]; Crop z[NZ]; uint8_t st, dirty, ball, locked[NT], blocked[NZ], primed, safeOk, fineOff, onlyWater; uint32_t crc; };
  Nv save() const { Nv n; memset(&n, 0, sizeof n); n.magic = 0x4E444D33; n.dirty = dirty; n.ball = (uint8_t)((vCur + 1) | (rvOn > 0 ? 16 : 0) | (wvOn > 0 ? 32 : 0)); memcpy(n.todayL, todayL, sizeof todayL); n.alk = alk; memcpy(n.gain, gain, sizeof gain); memcpy(n.stirT, stirT, sizeof stirT); memcpy(n.avgUse, avgUse, sizeof avgUse); n.st = st; for (int i = 0; i < NT; i++) n.locked[i] = locked[i];
    memcpy(n.dayUse, dayUse, sizeof dayUse); n.ecClean = ecClean; memcpy(n.bottle, bottle, sizeof bottle); n.sec = sec; n.safeT = safeT; n.cleanT = cleanT; n.lastRun = lastRun; memcpy(n.lastFed, lastFed, sizeof lastFed); n.recipes = cfgSum; n.cal[0] = calPh1; n.cal[1] = calPh2; n.cal[2] = calOut; n.cal[3] = calEc1; n.cal[4] = calEcO; memcpy(n.z, cfg.z, sizeof n.z); for (int i = 0; i < NZ; i++) n.blocked[i] = blocked[i]; n.primed = primed; n.safeOk = safeOk; n.fineOff = fineOff; n.onlyWater = onlyWater; n.crc = sum(n); return n; }
  // offS: seconds without power, from the clock on the controller board, 0 when it is not known
  void restore(const Nv& n, bool wd, uint32_t offS = 0) { if (n.magic != 0x4E444D33 || n.crc != sum(n)) return; memcpy(todayL, n.todayL, sizeof todayL); alk = n.alk; dirty = n.dirty; vCur = (n.ball & 15) <= NZ + 1 ? (n.ball & 15) - 1 : -1; vOn = 0; rvOn = n.ball & 16 ? 1 : 0; wvOn = n.ball & 32 ? 1 : 0; memcpy(stirT, n.stirT, sizeof stirT); memcpy(avgUse, n.avgUse, sizeof avgUse); for (int i = 0; i < NP; i++) gain[i] = n.gain[i] > .7f && n.gain[i] < 1.3f ? n.gain[i] : 1; for (int i = 0; i < NT; i++) locked[i] = n.locked[i];
    memcpy(dayUse, n.dayUse, sizeof dayUse); ecClean = n.ecClean; memcpy(bottle, n.bottle, sizeof bottle); sec = n.sec + offS; safeT = n.safeT; cleanT = n.cleanT; lastRun = n.lastRun; memcpy(lastFed, n.lastFed, sizeof lastFed); cfgSum = n.recipes; calPh1 = n.cal[0]; calPh2 = n.cal[1]; calOut = n.cal[2]; calEc1 = n.cal[3]; calEcO = n.cal[4]; memcpy(cfg.z, n.z, sizeof n.z); for (int i = 0; i < NZ; i++) blocked[i] = n.blocked[i]; primed = n.primed; safeOk = n.safeOk; fineOff = n.fineOff; onlyWater = n.onlyWater;
    raise(wd ? AL_WATCHDOG : AL_POWER_RESTORED, 255); restartCheck = true; waitAck = true; }
  void newDay() { memset(todayL, 0, sizeof todayL); for (int i = 0; i < NT; i++) { avgUse[i] = avgUse[i] > 0 ? .6f * avgUse[i] + .4f * dayUse[i] : dayUse[i]; dayUse[i] = 0; } }
  float daysLeft(int tank, const Inputs& in) const { float u = fmaxf(avgUse[tank], dayUse[tank]) / 1000, m = tank < 3 ? cfg.stockMin_L : tank == T_ACID ? .15f : .05f; return u > .001f ? fmaxf(0, in.stock_L[tank] - m) / u : -1; }   // -1: not known yet
  void tick(uint32_t ms, Inputs in) { bool rs = in.reset; in.reset = rs && !rsWas; rsWas = rs;   // only a fresh press counts, so a stuck button cannot clear alarms
    dt = now == 0 ? 0 : (ms - now) / 1000.f; secMs += now == 0 ? 0 : ms - now; now = ms; sec += secMs / 1000; secMs %= 1000; lostPower(); off();
    in.ph1 = in.ph1 * calPh1.gain + calPh1.off; in.ph2 = in.ph2 * calPh2.gain + calPh2.off; in.ec *= calEc1.gain; in.outEc *= calEcO.gain; ph = .5f * (in.ph1 + in.ph2); boards(in); L = in.scale_kg; Lf = fabsf(L - Lf) > .5f ? L : Lf + (L - Lf) * fminf(1, dt / 4); phF += (ph - phF) * fminf(1, dt / 5); ecN = in.ec - 350 * powf(10, -phF); ecF += (ecN - ecF) * fminf(1, dt / 5);   // EC with the free acid's own share taken out
    inSum += in.flowIn_Lpm * dt / 60; if (interlocks(in)) { indicators(in); out.heartbeat = cutT > 3 && ((ms / 250) & 1); return; }
    out.heartbeat = !(st == SAFETEST && dog == 1) && ((ms / 250) & 1); run(in); keepBalls(); water(in); stirStock(); guard(in); tally(); indicators(in); }
  // ---- requests from the screen. Each is checked here; none can bypass an interlock ----
  void acknowledge(int a) { if (a <= 0 || a >= AL_COUNT || alarmText(a).level == LV_CRIT) return; if (a == AL_ZONE_LOST || a == AL_STOCK_LOW || a == AL_LOW_BATTERY || a == AL_CAL_DUE || a == AL_PH_DRIFT) return; if (a == AL_ALK_CHANGED) alk = alkNow; if (a == AL_VALVE_CLOSED || a == AL_ZONE_LEAK || a == AL_ZONE_METER) memset(blocked, 0, sizeof blocked); if (a == AL_FINE_ACID) fineOff = false; if (a == AL_TOPUP) weakRow = 0; if (a == AL_TEMP || a == AL_OUT_PROBE || a == AL_SAFETY_DUE || a == AL_CLEAN_DUE || a == AL_NOT_RINSED || a == AL_SETUP || a == AL_FAN || a == AL_HOT || a == AL_DOG) return; if (a == AL_BOARD && sick) return; if (a == AL_RECIPE) acceptRecipes(); if (a == AL_POWER_RESTORED) waitAck = false; active[a] = 0; strong = 0; if (st == HOLD) go(DUMP); }
  int wandRefill(int tank, int packs, const Inputs& in) { refusal = RF_NONE; if (tank < 0 || tank > T_C || packs < 1 || packs > 4) return refusal = RF_BAD; if (st != IDLE || waitAck) return refusal = RF_BUSY; if (setupNext()) return refusal = RF_SETUP; if (locked[tank]) return refusal = RF_LOCKED; if (alk < 0 || alk > (tank == T_A ? .9f : 2.6f)) return refusal = RF_HARD_WATER;   // above about 45 mg/L the calcium in tank A would turn cloudy (PHREEQC)
     if (sick) return refusal = RF_NO_LEVEL; if (in.stock_L[tank] + packs * cfg.pack_L > cfg.stockFull_L) return refusal = RF_TOO_FULL; onlyWater &= ~(1 << tank); wandTank = tank; wandGoal = packs * cfg.packWater_L; wandStart(in); return RF_NONE; }   // the salts take up room: 1.9 L of water on a pack makes 2.0 L of stock
  int wandRinse(const Inputs& in) { refusal = RF_NONE; if (st != IDLE || waitAck) return refusal = RF_BUSY; wandTank = -1; wandGoal = 12; wandStart(in); return RF_NONE; }
  void wandDone() { if (st == WAND) wandEnd(); }
  bool calStart() { if (st != IDLE && st != HOLD && !(st == SETUP && sub == 0)) return false; go(CAL); return true; }
  // two-point pH calibration: raw readings in pH 4.00 and pH 7.00 buffer
  bool calPh(int probe, float raw4, float raw7) { if (st != CAL) return false; float g = 3.f / (raw7 - raw4), o = 7 - g * raw7; if (!(g > .95f && g < 1.18f) || fabsf(o + (g - 1) * 7) > .5f) { raise(AL_CAL_BAD, probe); return false; } Cal c = {g, o, sec, true}; (probe == 0 ? calPh1 : probe == 1 ? calPh2 : calOut) = c; active[AL_CAL_BAD] = 0; if (probe == 2) { active[AL_OUT_PROBE] = 0; probeBad = 0; } return true; }
  // one-point calibration of the two EC probes in a standard solution, usually 1.41 mS/cm. probe: 0 mixing tank, 1 outlet
  bool calEc(int probe, float raw, float known) { if (st != CAL || known < .5f || known > 5) return false; float g = raw > 0 ? known / raw : 0; if (!(g > .8f && g < 1.25f)) { raise(AL_CAL_BAD, 3 + probe); return false; } Cal c = {g, 0, sec, true}; (probe == 0 ? calEc1 : calEcO) = c; active[AL_CAL_BAD] = 0; return true; }
  float rawLimit() const { return ecLimit / calEcO.gain; }                                    // the safety board compares what its probe reads, so the limit is sent in that probe's own scale
  void calDone() { if (st == CAL) go(restartCheck || L > .6f ? DUMP : IDLE); }
  bool park() { if (st != IDLE || waitAck || L > .6f) return false; go(PARK); return true; }                                      // rolling the cart: nothing can run until a person ends it
  // monthly proof test: a person lifts the float, wets the tray sensor and presses the stop button. Nothing can run meanwhile
  bool safetyStart() { if ((st != IDLE && !(st == SETUP && sub == 0)) || waitAck) return false; seen = 0; dog = 0; go(SAFETEST); return true; }
  void safetyDone() { if (st != SAFETEST) return; if (seen == 15) { safeT = sec; safeOk = true; active[AL_SAFETY_DUE] = active[AL_DOG] = 0; } go(restartCheck || L > .6f ? DUMP : IDLE); restT = 0; }
  uint8_t seen = 0, dog = 0;   /* seen: 1 float, 2 tray, 4 stop button, 8 watchdogs. dog: 0 not yet, 1 pulse held back, 2 passed, 3 failed */ bool dogOk = false; uint32_t dogAt = 0; float cutT = 0, rstT = 0; uint32_t safeT = 0; bool safeOk = false;
  // ---- first start. A new machine, or one with a new scale or strip board, is set up step by step; nothing can be made before the last step is done. Every step can be repeated later
  uint8_t onlyWater = 0;                                                                     // stock tanks that hold the plain water of step 3 and nothing else
  uint8_t primed = 0,   // 1: tubes filled and pumps measured, 2: water measured
    sick = 0, uncal = 0; int setupPump = -1; bool probesSet() const { return calPh1.ok && calPh2.ok && calOut.ok && calEc1.ok && calEcO.ok; }
  // the step that comes next: 1 scales, 2 water tank, 3 stock tanks' level strips, 4 pH probes, 5 pumps and tubes, 6 this house's water, 7 safety test, 0 all done
  int setupNext() const { return uncal & 3 ? 1 : uncal & 32 ? 2 : uncal & 28 ? 3 : !probesSet() ? 4 : !(primed & 1) ? 5 : !(primed & 2) ? 6 : !safeOk ? 7 : 0; }
  int setupStep() const { return st == SETUP ? sub : -1; } int opRes = 0;                    // opRes: last calibration step, 1 accepted, 2 refused
  bool setupStart() { if ((st != IDLE && !(st == HOLD && uncal)) || waitAck) return false; opRes = 0; go(SETUP); return true; }
  void setupEnd() { if (st == SETUP && sub == 0) { restartCheck = L > .6f; go(IDLE); } }
  bool setupReady() const { return st == SETUP && sub == 0; }
  // scale: 0 mixing tank, 1 acid bottle. kg 0: nothing on it; otherwise the known weight that lies on it
  bool setupScale(int scale, float kg) { if (!setupReady() || scale < 0 || scale > 1 || kg < 0 || kg > (scale ? 6 : 30) || (kg > 0 && kg < (scale ? 1 : 4))) return false; askOp(scale, kg > 0 ? 2 : 1, kg, 0); return true; }
  bool setupDrain() { if (!setupReady()) return false; sb(40); return true; }                      // empties the mixing tank when its scale cannot tell
  bool setupWater() { if (!setupReady()) return false; sb(10); return true; }          // empties the small water tank, sets its strip, fills in 2.8 L by the meter
  bool setupTank(int t) { if (!setupReady() || t < T_A || t > T_C || uncal & 32 || uncal & 3 || (!(uncal >> (2 + t) & 1) && keep[2 + t] > .3f)) return false; wandTank = t; wandL = wPull = wIdle = 0; wandGoal = 4; askOp(2 + t, 1, 0, 20); return true; }   // the person has confirmed that this tank is empty; a level strip that still works must agree
  // only with plain water or nothing in all three stock tanks: this step pumps them out one after the other into the same water, and A and B must never meet undiluted
  bool setupPumps() { if (!setupReady() || uncal || !probesSet() || L > 1) return false; for (int t = 0; t < 3; t++) if (!(onlyWater >> t & 1) && keep[2 + t] > .15f) return false; for (int b = 0; b < 2; b++) if (bottle[b] < .05f) newBottle(b); setupPump = -1; suP = P_A; sb(30); return true; }
  bool setupMeasure() { if (!setupReady() || uncal || !probesSet() || L > 1) return false; measuring = true; zone = -1; strength = 1; conc = cfg.conc; batchL = 8; finalL = 8; acidMet = titMl = 0; startL = L; inSum0(); go(FILL); return true; }
  bool prime(int p) { if (!setupReady() || uncal || setupNext() == 5 || p < 0 || p >= NP || L > 1) return false; setupPump = suP = p; sb(30); return true; }   // after a new tube, pump or bottle: fills the tube again
  // 10 L of plain water through one outlet, 8 is the drain: to find leaks, wrong hoses and a wrong meter. Concentrate stays shut
  bool setupOutlet(int z) { if (!setupReady() || z < 0 || z > NZ || uncal & 32) return false; suZone = z; sent = 0; sb(50); return true; }
  // one normal batch now to an outlet that has no kit at its tank; without this it gets one every 12 hours at the earliest. All limits stay
  bool sendNow(int z, const Inputs& in) { if (st != IDLE || z < 0 || z >= NZ || !cfg.z[z].enabled || in.zone[z].online) return false; lastFed[z] = sec - 13u * 3600u; return true; }
  bool cropDelivery() const { return out.series && anyZone() && st != SETUP; }                // what the safety board is told: a delivery to a crop, checked by its own probes
  bool zoneOn(int z, bool on) { if ((st != IDLE && !setupReady()) || active[AL_RECIPE] || z < 0 || z >= NZ) return false; cfg.z[z].enabled = on; if (!on) blocked[z] = false; acceptRecipes(); return true; }
  // guided cleaning: a person pours in a peroxide cleaner, never chlorine, because chlorine and acid make a poisonous gas. The machine does the rest and only ever sends it to the drain
  bool cleanStart() { if (st != IDLE || waitAck || uncal || L > .6f) return false; dirty = true; rinses = 0; active[AL_NOT_RINSED] = 0; go(CLEAN); return true; }
  int cleanStep() const { return st == CLEAN ? sub : -1; }
  void cleanStop() { if (st == CLEAN && sub < 3) { sub = 3; tS = 0; } }                                                            // stopping early still rinses
  bool dirty = false; int rinses = 0; uint32_t cleanT = 0, lastRun = 0, cfgSum = 0;
  uint32_t recipeSum() const { const uint8_t* p = (const uint8_t*)cfg.z; uint32_t s = 2166136261u; for (size_t i = 0; i < sizeof cfg.z; i++) s = (s ^ p[i]) * 16777619u; return s; }
  void acceptRecipes() { cfgSum = recipeSum(); active[AL_RECIPE] = 0; }
  void unpark() { if (st == PARK) { go(IDLE); restT = 0; } }
  bool setEc(int z, float v) { if (active[AL_RECIPE] || z < 0 || z >= NZ || !(v >= .5f && v <= cfg.z[z].ecStop)) return false; cfg.z[z].ec1x = v; cfg.z[z].sMax = fminf(1.5f, cfg.z[z].ecStop / v); acceptRecipes(); return true; }   // never above the crop's stop limit
  float phOut(float raw) const { return raw * calOut.gain + calOut.off; }
  // what a crop kit is told: 1 be quiet, a delivery is running; 2 measure your level now and do not water, because it is compared before and after a delivery; 0 as usual
  uint8_t kitMode(int z) const { return st == DELIVER ? 1 : z == chkZone || (z == zone && st >= MIX_B && st <= VERIFY) ? 2 : 0; }
  // the EC stock and pH up bottles have no scale and no strip: the machine counts what it takes out of them. 0 EC stock, 1 pH up. A person says when a full one was put in
  float bottle[2] = {0, 0}; void newBottle(int b) { if (b >= 0 && b < 2) bottle[b] = .95f; }
  void offTime(uint32_t s) { sec += s; }                                                     // the time without power became known only after the start
  bool delivering() const { return st == DELIVER || st == DUMP; }
 private:
  bool measuring = false; int suP = 0, suZone = 0, opNext = 0; float suKg = 0, suS = 0, suOn = 0; uint32_t secMs = 0; void sb(int n) { sub = n; tS = 0; memset(faultT, 0, sizeof faultT); } void inSum0() { in0 = inSum; br0 = keep[5]; }
  void askOp(int where, int what, float v, int next) { opW = where; opK = what; opV = v; opNext = next; opRes = 0; opT = 0; sb(1); } int opW = 0, opK = 0; float opV = 0, opT = 0;
  void setupFail(int a, int z) { raise(a, z); restartCheck = L > .6f; go(IDLE); off(); }
  // the steps of the first start
  void setup(const Inputs& in) { tS += dt; switch (sub) {
      case 0: return;
      case 1: if ((opT += dt) < 1.5f) return; out.op = (uint8_t)opK; out.opWhere = (uint8_t)opW; out.opValue = opV; if (opT > 1.8f && (in.opDone || opT > 12)) { opRes = in.opDone == 1 ? 1 : 2; if (opRes == 2) { sb(0); return; } if (opK == 2 && opW >= 2 && opW <= 4) onlyWater |= 1 << (opW - 2); sb(opNext); } return;   // half a second is left for the last answer to clear
      // small water tank: pump it dry to the drain, empty mark, 2.8 L in by the meter, let it rest, second mark
      case 10: srcOn = false; out.series = out.drain = true; out.pumpW = tS > 1 ? .5f : 0; if (tS > 4 && hold(2, in.ampsW < .8f, 3)) askOp(5, 1, 0, 11); else if (tS > 90) setupFail(AL_WATER_LEVEL, 255); return;
      case 11: if (tS <= dt) wandL = 0; wandL += in.flowIn_Lpm * dt / 60; if (wandL >= 2.8f) { sb(12); return; } out.source = out.inlet = true; if (hold(2, in.flowIn_Lpm < .4f, 8)) setupFail(AL_NO_WATER, 255); return;
      case 12: if (tS > 10) askOp(5, 2, wandL, 0); return;
      // a stock tank: 4 L of plain water with the wand, second mark
      case 20: { bool pull = in.wandTrigger; wIdle = pull ? 0 : wIdle + dt; if (wIdle > 180) { sb(0); return; } wandL += in.flowWater_Lpm * dt / 60; if (wandL >= wandGoal) { sb(21); return; } out.wand = true; if (pull && wvOn >= 8) pumpWater(5, in, true); return; }
      case 21: if (tS > 10) askOp(2 + wandTank, 2, wandL, 0); return;
      // pumps and tubes: 4 L into the mixing tank, then every pump in turn, watched by the scale. The stock tanks still hold the plain water of the step before, so this also rinses them
      case 30: { if (tS <= dt && in.acid_kg < .5f) { setupFail(AL_STOCK_LOW, T_ACID); return; } if (L >= 4) { sb(31); suS = suKg = suOn = 0; return; } pumpWater(6, in, false); out.fillValve = true; if (tS > 120) setupFail(AL_VALVE_CLOSED, 255); return; }
      case 31: { recirc(); if (rvOn < 9) return; if (tS <= dt || suS == 0) { w0 = suP == P_ACID ? in.acid_kg : Lf; suS = 0; } suS += dt;
          bool all = setupPump < 0, stock = suP <= P_C, small = suP == P_BASE || suP == P_FINE; float longest = stock ? (all ? 75 : 12) : 10;    // seconds; SB-1 allows 150 s in one go
          if (small) { sb(32); return; } if (suS < longest && L < cfg.maxBatch_L) { out.dose[suP] = true; suOn += dt; return; } if (suS < longest + 12) return;
          float g = (suP == P_ACID ? w0 - in.acid_kg : Lf - w0) * 1000 / (suP == P_ACID ? 1.03f : 1), want = longest * cfg.pumpMlps[suP]; suS = 0;
          if (stock && all && in.stock_L[suP] < .15f) { }                                       // this tank is empty now: next pump
          else if (stock ? g < .5f * want - 25 : suP == P_ACID ? g < 3 : false) { setupFail(suP == P_ACID ? AL_ACID_CHECK : AL_DOSE_FAIL, suP); return; }
          else if (stock && all) { gain[suP] = suKg++ > 0 ? fminf(1.2f, fmaxf(.75f, g / want)) : 1; return; }     // the first run fills the tube and is not counted
          if (!all && suP != P_ACID) gain[suP] = 1; suKg = suOn = 0; if (!all || suP == P_EC) { sb(32); return; } suP = suP == P_C ? P_ACID : suP == P_ACID ? P_EC : suP + 1; return; }
      // to the drain with plenty of plain water. On the way the small pump that feeds the dilution line fills its tube: 90 s at 3 mL a minute
      case 32: { out.series = out.drain = out.concValve = true; pumpWater(4, in, true); bool fine = setupPump == P_FINE; useBase = !fine; if (tS < 3) out.recirc = rvOn > 0; else out.pumpC = .35f; fineOff = false; if (tS > 6 && (setupPump < 0 || setupPump == P_BASE || fine) && suOn < 90 && in.flowWater_Lpm > 2) { suOn += dt; out.dose[fine ? P_FINE : P_BASE] = true; (fine ? out.fineMlMin : out.baseMlMin) = 3; }
          bool filled = suOn >= 90 || !(setupPump < 0 || setupPump == P_BASE || fine); if (L < .25f) { out.pumpC = 0; out.concValve = fine; } if (L < .25f && filled) { if (setupPump < 0) { primed |= 1; suOn = 0; sb(33); return; } sb(41); return; } if (tS > 900) setupFail(AL_VALVE_CLOSED, 255); return; }
      case 33: if (tS < 20) return; sb(34); return;                                             // the changeover relay rests between pH up and acid
      case 34: { out.series = out.drain = true; pumpWater(4, in, true); useBase = false; if (tS > 6 && suOn < 90 && in.flowWater_Lpm > 2) { suOn += dt; out.concValve = true; out.dose[P_FINE] = true; out.fineMlMin = 3; } if (suOn >= 90 && (suOn += dt) > 110) sb(41); if (tS > 240) setupFail(AL_VALVE_CLOSED, 255); return; }
      // a mixing tank with something in it and a scale that cannot be read: to the drain until the pump runs dry
      case 40: out.series = out.drain = out.concValve = true; pumpWater(4, in, true); if (tS > 3) out.pumpC = .35f; if (hold(2, tS > 8 && in.ampsC < .8f, 4)) sb(0); else if (tS > 600) setupFail(AL_VALVE_CLOSED, 255); return;
      // a minute without house water, so the independent water stop on the safety board, which allows 90 L without a pause, starts counting afresh
      case 41: if (in.flowIn_Lpm > .3f) tS = 0; if (tS > 63) sb(0); return;
      case 50: { out.series = true; if (suZone == DRAIN) out.drain = true; else out.zone[suZone] = true; pumpWater(5, in, true); sent += in.flowWater_Lpm * dt / 60; if (sent >= 10) sb(41); else if (hold(2, in.flowWater_Lpm < 1, 10)) setupFail(AL_VALVE_CLOSED, suZone < NZ ? suZone : 255); return; }
      default: sb(0); return; } }
  bool rsWas = false; float fillL = 0, fillT = 0; float bal = 3.4f, brRef = -1, balL = 0, tailT = 0; float ecF = 0, aRef = -1, aLast = 0, aIdle = 0, fineT = 0, fineA0 = 0, fix[3] = {0}; int fixP = 0; bool fixed_ = false; float Lf = 0, phF = 7, ecN = 0, dt = 0, tS = 0, faultT[12] = {0}, L = 0, ph = 7, w0 = 0, ec0 = 0, met = 0, want = 0, acid0 = 0, acidMet = 0, titMl = 0, chunk = 0, saltPred = 0, ecAcid = 0, inSum = 0, in0 = 0, br0 = 0, startL = 0, qcI = 0, qwI = 0, sent = 0, arr0 = 0, restL = 0, restT = 0, concSet = 0, waterSet = 0, xConc = 0, wand0[3] = {0}, wPull = 0, wIdle = 0, waterV = 0, vwater = 0, topUp = 0; int retry = 0, strong = 0, sub = 0; bool restartCheck = false, waitAck = false, needWater = false; int ackLeft = 0; uint32_t idleT = 0;
  void wandEnd() { if (wandTank >= 0 && wandL > .3f) stirT[wandTank] = 1200; go(IDLE); }
  void stirStock() { if (st == WAND || st == PARK) return; bool a = stirT[0] > 300, bc = stirT[1] > 300 || stirT[2] > 300; for (int i = 0; i < 3; i++) stirT[i] = fmaxf(0, stirT[i] - dt);   // 15 min of air, 5 min to settle
    out.stirBC = bc; out.stirA = a && alk >= 0 && alk <= .4f; }                                                             // above 20 mg/L, air would drive the carbon dioxide out of A and cloud it (PHREEQC)
  void tally() { const int t[NP] = {T_A, T_B, T_C, T_ACID, T_EC, T_BASE, T_ACID}; for (int i = 0; i < NP; i++) if (out.dose[i]) dayUse[t[i]] += (i == P_BASE ? out.baseMlMin / 60 : i == P_FINE ? out.fineMlMin / 60 : cfg.pumpMlps[i] * gain[i]) * dt; if (out.dose[P_EC]) bottle[0] = fmaxf(0, bottle[0] - cfg.pumpMlps[P_EC] * gain[P_EC] * dt / 1000); if (out.dose[P_BASE]) bottle[1] = fmaxf(0, bottle[1] - out.baseMlMin / 60 * dt / 1000); }
  void acidWatch(const Inputs& in) {   // nothing may leave the acid bottle unless a pump was told to move it. A sudden drop is a bottle being lifted out
    bool ran = acidOn; acidOn = false; aIdle = ran ? 0 : aIdle + dt; if (aRef < 0 || aIdle < 3 || in.acid_kg < aLast - .05f || in.acid_kg > aRef) aRef = in.acid_kg; aLast = in.acid_kg; if (hold(6, aRef - in.acid_kg > .008f, 2)) { stop(AL_ACID_LEAK, 255, SAFE); aRef = -1; } }
  bool acidOn = false;
  static uint32_t sum(const Nv& n) { const uint8_t* p = (const uint8_t*)&n; uint32_t s = 2166136261u; for (size_t i = 0; i < offsetof(Nv, crc); i++) s = (s ^ p[i]) * 16777619u; return s; }
  void off() { memset(&out, 0, sizeof out); needWater = false; }
  void go(State s) { st = s; tS = 0; sub = 0; qcI = qwI = .35f; memset(faultT, 0, sizeof faultT); }
  void raise(int a, int z) { if (!active[a]) { LogEntry& e = log[nlog % 64]; e.t = sec; e.alarm = (uint8_t)a; e.zone = (uint8_t)z; nlog++; } active[a] = 1; alarmZone[a] = (uint8_t)z; }
  bool hold(int i, bool c, float s) { faultT[i] = c ? faultT[i] + dt : 0; return faultT[i] >= s; }
  void stop(int a, int z, State s) { raise(a, z); go(s); off(); }
  void indicators(const Inputs& in) { int lv = 0; for (int a = 1; a < AL_COUNT; a++) if (active[a] && alarmText(a).level > lv) lv = alarmText(a).level; out.red = lv >= 2; out.amber = lv == 1; out.green = lv == 0; out.horn = lv == 3 || (lv == 2 && (now / 1000) % 10 == 0);
    // one filler light at a time, so the light can only mean one tank: steady while filling, blinking when a refill is wanted
    out.inside = lv > 0 || st == WAND || st == CAL || st == SETUP; if (st == WAND || (st == SETUP && (sub == 20 || sub == 21))) { if (wandTank >= 0) out.light[wandTank] = true; return; } if (st == SAFE || st == SETUP) return;
    int w = -1; float worst = 1; const float need[NT] = {cfg.stockMin_L, cfg.stockMin_L, cfg.stockMin_L, .4f, .05f, -1, .1f}; for (int i = 0; i < NT; i++) if (need[i] > 0 && !locked[i] && !unread(i) && in.stock_L[i] < need[i] && in.stock_L[i] / need[i] < worst) { worst = in.stock_L[i] / need[i]; w = i; } if (w >= 0) out.light[w] = (now / 500) & 1; }
  void guard(const Inputs& in) { guardAll(in); acidOn = out.dose[P_ACID] || out.dose[P_FINE]; }
  void guardAll(const Inputs& in) {   // the output image can never open a forbidden combination, whatever the state logic did
    int n = 0; for (int i = 0; i < NP; i++) n += out.dose[i]; if (n > 1) { memset(out.dose, 0, sizeof out.dose); out.baseMlMin = out.fineMlMin = 0; }
    for (int i = 0; i <= P_EC; i++) if (out.dose[i] && !(out.pumpC > 0 && out.recirc)) out.dose[i] = false;                     // stock and acid only into moving batch water
    bool path = out.series && (out.drain || anyZone()); if (out.dose[P_BASE] && !(path && out.pumpW > 0 && !out.fillValve && !out.wand && in.flowWater_Lpm > 1)) { out.dose[P_BASE] = false; } if (!out.dose[P_BASE]) out.baseMlMin = 0;
    if (out.dose[P_FINE] && (useBase || fineOff || out.dose[P_BASE] || !(path && out.concValve && out.pumpW > 0 && !out.fillValve && !out.wand && in.flowWater_Lpm > 1))) out.dose[P_FINE] = false; if (!out.dose[P_FINE]) out.fineMlMin = 0; out.fineMlMin = fminf(out.fineMlMin, cfg.fineMax);   // fine acid only into flowing dilution water, and never in water that gets pH up
      // pH up only into flowing dilution water
    out.baseSel = out.dose[P_BASE];   // changeover relay: gives power to the pH up pump or to the two acid pumps, never to both
    int v = 0; for (int i = 0; i < NZ; i++) v += out.zone[i]; if (v > 1 || (v && out.drain)) { memset(out.zone, 0, sizeof out.zone); out.concValve = false; }
    if (out.concValve && !(path && out.pumpW > 0)) out.concValve = false;                                                      // concentrate never leaves without dilution water running
    if (out.wand && (out.fillValve || path || n)) out.wand = false; if (out.fillValve && L > cfg.maxBatch_L + .6f) out.fillValve = false; if (out.series && !path) out.series = st == VALVE_TEST; }
  bool anyZone() const { for (int i = 0; i < NZ; i++) if (out.zone[i]) return true; return false; }
  // a board that is silent or ill. Its last good readings stay in use, so a dead scale is never taken for an empty tank, and nothing new is started. Without the pumps, the scales or the water tank's level nothing may go on
  float keep[6] = {0};
  void boards(Inputs& in) { uncal = in.uncal; sick = in.boards | (uncal & 3 ? 2 : 0) | (uncal & 60); float* v[6] = {&in.scale_kg, &in.acid_kg, &in.stock_L[0], &in.stock_L[1], &in.stock_L[2], &in.break_L}; for (int i = 0; i < 6; i++) if (sick & (i < 2 ? 2 : 1 << i)) *v[i] = keep[i]; else keep[i] = *v[i]; if (sick & 2) in.stock_L[T_ACID] = keep[1] / 1.03f; }
  bool unread(int tank) const { return sick & (tank < 3 ? 4 << tank : tank == T_ACID ? 2 : 0); }
  // Fan and filters of the control box, by two temperatures. With the fan the air at the top controller is 5 to 7 C above the air outside, with the fan stopped about 18 to 28 C in any room.
  // Ten minutes over 10 C, the room warmer than the box by 3 C (sensors swapped), or no believable room reading: a message. Batches go on, only real heat stops them
  void boxAir(const Inputs& in, float dt) { if (in.roomC != NO_SENSOR && in.panelC < 98) { float up = in.panelC - in.roomC; bool bad = !(in.roomC > -30 && in.roomC < 70) || !(up <= (active[AL_FAN] ? 8 : 10) && up >= -3); if (bad == (active[AL_FAN] != 0)) fanT = 0; else if ((fanT += dt) >= 600) { fanT = 0; if (bad) raise(AL_FAN, 255); else active[AL_FAN] = 0; } }
    if (in.panelC < 98 && in.panelC > cfg.hotC + 6) { if ((boxT += dt) >= 60) raise(AL_HOT, 255); } else { boxT = 0; if (in.panelC <= cfg.hotC) active[AL_HOT] = 0; } }   // 99: that sensor is not there, which already stops new batches
  bool boardStop(const Inputs& in) { if (!in.boards) { if (st != HOLD) active[AL_BOARD] = 0; } else { int i = 0; while (!(in.boards >> i & 1)) i++; raise(AL_BOARD, i); if (st == SETUP) { restartCheck = L > .6f; go(IDLE); return false; } } if (!sick || st == SETUP) return false; if (st == WAND) { go(IDLE); return false; } if ((sick & 99) && st != IDLE && st != HOLD && st != SAFE && st != CAL && st != PARK && st != SAFETEST) { if (!in.boards) raise(AL_SETUP, 255); go(HOLD); off(); return true; } return false; }
  void water(const Inputs& in) {   // the small water tank refills itself; the source shutoff opens only while water is being used
    bool low = in.break_L < 3.1f; if (needWater || (st == IDLE && in.break_L < 2.4f) || (srcOn && low)) { srcOn = low || needWater; } else srcOn = false; if (in.break_L > 3.55f) srcOn = false; out.source = needWater || srcOn; out.inlet = srcOn; if (st == VALVE_TEST && tS > 30 && !active[AL_SOURCE]) { out.inlet = true; out.source = false; }   // SV-S proves itself: only the machine's own valve is open, so nothing may flow
    if (hold(11, st == VALVE_TEST && tS > 31.5f && in.flowIn_Lpm > .4f, 1)) raise(AL_SOURCE, 255);
    if (sick & 32) { srcOn = false; bool fill = st == SETUP && sub == 11; out.source = out.inlet = fill; }                                                   // no water in while nobody sees its level
    if (hold(8, out.inlet && out.source && in.flowIn_Lpm < .4f, 8)) { raise(AL_NO_WATER, 255); if (needWater) { go(HOLD); off(); } noSrc = true; } if (noSrc) { out.inlet = out.source = false; if (!active[AL_NO_WATER]) noSrc = false; }
    if (brRef < 0 || fabsf(in.break_L - brRef) > .3f) { brRef = in.break_L; bal = in.break_L; }                              // the level sensor moved, so it is alive
    bal += (in.flowIn_Lpm - in.flowWater_Lpm) * dt / 60; if (out.fillValve) { bal -= fmaxf(0, Lf - balL); } balL = Lf; bal += (in.break_L - bal) * dt / 1200; if (bal > 8) { bal = in.break_L; stop(AL_WATER_LEVEL, 255, SAFE); return; }
    bool use3 = out.series || out.wand || st == WAND || st == VALVE_TEST || (st == SETUP && sub >= 10); still3 = use3 ? 0 : still3 + dt; if (still3 > 3 && hold(5, in.flowWater_Lpm > .25f, 3)) { stop(AL_WAND_VALVE, 255, SAFE); return; }   // FT-03 sees only the wand and the dilution line
    if (hold(9, !out.inlet && in.flowIn_Lpm > .4f, 3)) stop(AL_VALVE_OPEN, 255, SAFE); }
  float still3 = 0; bool srcOn = false, noSrc = false, tempBad = false; float fanT = 0, boxT = 0;
  void pumpWater(float lpm, const Inputs& in, bool metered) { needWater = true; float set = lpm / cfg.pumpMaxLpm; if (metered) { qwI += .05f * (lpm - in.flowWater_Lpm) * dt; qwI = fminf(1, fmaxf(.05f, qwI)); set = qwI; } out.pumpW = in.break_L > .25f ? set : 0; }
  bool interlocks(const Inputs& in) {
    if (st == SAFETEST) { if (dog != 1) seen |= (in.highSwitch ? 1 : 0) | (in.leak ? 2 : 0) | (in.estopOK ? 0 : 4);
      // last step, by itself once the person has pressed Reset: hold the pulse back for 2 s. Both watchdog relays must prove that they let go, and the safety relay must drop. A welded contact shows here, while the other one still protects
      if (dog == 0 && seen == 7 && in.estopOK && !in.leak && !in.highSwitch) { dog = 1; dogAt = now; dogOk = !(in.dogs & 3); }
      else if (dog == 1 && now - dogAt >= 2000) { if (dogOk && !in.estopOK && (!(in.dogs & 4) || (in.dogs & 3) == 3)) { dog = 2; seen |= 8; } else { dog = 3; safeOk = false; raise(AL_DOG, 255); } }
      return false; }
    if (cfgSum == 0) cfgSum = recipeSum(); else if (cfgSum != recipeSum()) { if (!active[AL_RECIPE]) { raise(AL_RECIPE, 255); if (st != IDLE && st != SAFE && st != HOLD && st != DUMP) { go(HOLD); off(); return true; } } }
    if (sec - cleanT > 30UL * 86400UL) raise(AL_CLEAN_DUE, 255);
    if (sec - safeT > 30UL * 86400UL) raise(AL_SAFETY_DUE, 255);
    if (st != SAFE) cutT = rstT = 0;
    if (!in.estopOK) { raise(AL_ESTOP, 255); go(SAFE); } if (in.leak) { raise(AL_LEAK, 255); go(SAFE); } if (in.highSwitch && st != DUMP) { raise(AL_OVERFILL, 255); go(SAFE); }
    // the pulse stops for 3 s and for as long as the tray is wet, so both watchdogs cut the power too. Then it must come back: without it the safety relay cannot be switched on again. The power still stays off until a person presses Reset
    if (st == SAFE) { cutT = in.leak ? 0 : cutT + dt; rstT = in.reset ? 5 : rstT - dt; if (rstT > 0 && in.estopOK && !in.leak) { if (active[AL_WATCHDOG]) waitAck = false; const int k[] = {AL_ESTOP, AL_LEAK, AL_OVERFILL, AL_VALVE_OPEN, AL_HOSE_OFF, AL_OUTLET, AL_WAND_VALVE, AL_WRONG_TANK, AL_WATCHDOG, AL_ACID_LEAK, AL_WATER_LEVEL, AL_STOP_TEST}; for (int a : k) active[a] = 0; outletTrip = false; restartCheck = primed || L > .6f; go(in.highSwitch ? DUMP : IDLE); } return true; }
    if (in.reset) { if (active[AL_WATCHDOG]) { active[AL_WATCHDOG] = 0; waitAck = false; } if (active[AL_OUTLET]) { active[AL_OUTLET] = 0; outletTrip = false; if (st == HOLD) go(DUMP); } if (active[AL_WRONG_TANK]) { active[AL_WRONG_TANK] = 0; memset(locked, 0, sizeof locked); } if (active[AL_HOSE_OFF]) { active[AL_HOSE_OFF] = 0; memset(blocked, 0, sizeof blocked); } }
    if (hold(7, in.volts < cfg.lowVolt, 5)) raise(AL_LOW_BATTERY, 255); else if (in.volts > cfg.lowVolt + 1) active[AL_LOW_BATTERY] = 0;
    { float c = cfg.hotC; if (tempBad ? in.panelC > c - 2 || in.temp < 4 : in.panelC > c || in.temp < 3) { tempBad = true; raise(AL_TEMP, 255); } else { tempBad = false; active[AL_TEMP] = 0; } }
    boxAir(in, dt);
    if (boardStop(in)) return true; if (setupNext() && st != SETUP) raise(AL_SETUP, setupNext()); else active[AL_SETUP] = 0; if (st != SETUP) acidWatch(in); else aRef = -1; if (st == SAFE) return true;
    bool lost = false; for (int i = 0; i < NZ; i++) if (cfg.z[i].enabled && !in.zone[i].online) { lost = true; raise(AL_ZONE_LOST, i); } if (!lost) active[AL_ZONE_LOST] = 0;
    for (int i = 0; i < NZ; i++) if (cfg.z[i].enabled && in.zone[i].online && in.zone[i].leak) { raise(AL_ZONE_LEAK, i); blocked[i] = true; if (st == DELIVER && zone == i) { go(HOLD); off(); } }
    if (chkZone >= 0 && now - chkT > 90000 && (!in.zone[chkZone].online || in.zone[chkZone].seq != chkSeq)) { int z = chkZone; chkZone = -1; float up = in.zone[z].level_L - chkL; if (in.zone[z].online && fabsf(up - chkSent) > .03f * chkSent + 1.8f) { raise(AL_ZONE_METER, z); blocked[z] = true; } }   // second check of every delivery: the tank's own level
    if (st != CAL && probesSet()) { phLocked = !(fabsf(in.ph1 - in.ph2) <= .30f); if (phLocked) raise(AL_PH_DRIFT, 255); else active[AL_PH_DRIFT] = 0; }
    const uint32_t due = 30UL * 86400UL; if (probesSet() && (sec - calPh1.t > due || sec - calPh2.t > due || sec - calOut.t > due || sec - calEc1.t > due || sec - calEcO.t > due)) raise(AL_CAL_DUE, 255); else active[AL_CAL_DUE] = 0;
    const float need[NT] = {cfg.stockMin_L, cfg.stockMin_L, cfg.stockMin_L, .4f, .05f, -1, .1f}; int low = -1; for (int i = 0; i < NT; i++) if (need[i] > 0 && !unread(i) && in.stock_L[i] < need[i] * (active[AL_STOCK_LOW] && alarmZone[AL_STOCK_LOW] == i ? 1.15f : 1.f) && (low < 0 || in.stock_L[i] / need[i] < in.stock_L[low] / need[low])) low = i; if (low >= 0) raise(AL_STOCK_LOW, low); else active[AL_STOCK_LOW] = 0; if (low >= 0) alarmZone[AL_STOCK_LOW] = (uint8_t)low;
    return false; }
  int choose(const Inputs& in) { for (int k = 0; k < 3; k++) if (stirT[k] > 600) return -1; int best = -1; float bs = 0; for (int i = 0; i < NZ; i++) { const Crop& z = cfg.z[i]; if (!z.enabled || blocked[i] || i == chkZone) continue; if (todayL[i] + cfg.minBatch_L * cfg.conc > 20 * z.area + 6) { if (in.zone[i].online && in.zone[i].level_L < .5f * z.tank_L) raise(AL_DAILY_LIMIT, i); continue; }
      for (int k = 0; k < 3; k++) if (locked[k] || in.stock_L[k] < cfg.stockMin_L) return -1; if (in.stock_L[T_ACID] < .15f) return -1;
      float wait = (sec - lastFed[i]) / 3600.f, s, room; if (in.zone[i].online) { room = .96f * z.tank_L - in.zone[i].level_L; float most = fminf(57, .45f * z.tank_L); if (room < most) continue; s = z.risk * 10 + 100 * (1 - in.zone[i].level_L / z.tank_L) + wait; } else { if (wait < 12) continue; s = z.risk; room = 24; }
      if (s > bs) { bs = s; best = i; finalL = fminf(fminf(57, room), 20 * z.area - todayL[i] + 6); strength = 1; if (in.zone[i].online && in.zone[i].ec > .1f) { float e = in.zone[i].ec - fmaxf(srcGood, 0); if (e < .85f * z.ec1x) strength = fminf(z.sMax, 1 + (z.ec1x - e) / z.ec1x); } } } return best; }
  float mlEach() const { const Crop& z = cfg.z[zone]; return z.ec1x * strength * finalL / (cfg.ecPerMl[P_A] + cfg.ecPerMl[P_B] + cfg.ecPerMl[P_C]); }
  // The crop and drain valves are motor ball valves: about 7 s to move, and their capacitor needs a minute of power before it can close them. SV-01 closes at once and does the fast stopping.
  // No liquid moves until the wanted valve has had time to open and the last one to close
  // A ball valve that lost its power early has either stayed open or used up its charge to close. Nobody can tell which, so it always gets the full time again
  void lostPower() { if (vCur >= 0 && vOn > 0 && !(vCur == DRAIN ? out.drain : out.zone[vCur])) { if (vOn >= 65) vCur = -1; vOn = vMove = 0; } if (rvOn > 0 && !out.recirc) rvOn = rvOn < 65 ? .001f : 0; if (wvOn > 0 && !out.wand) wvOn = wvOn < 65 ? .001f : 0; }
  static const int DRAIN = NZ; int vCur = -1; float vOn = 0, vMove = 0; void ball(int v) { if (v == DRAIN) out.drain = true; else out.zone[v] = true; }
  int outlet() const { switch (st) { case DELIVER: return zone; case VALVE_TEST: return tS < 14 ? zone : -1; case DUMP: case RINSE_OUT: case FLUSH: return DRAIN; case SETUP: return sub == 10 || sub == 32 || sub == 34 || sub == 40 ? DRAIN : sub == 50 ? suZone : -1; case CLEAN: return sub == 3 ? DRAIN : -1; default: return -1; } }
  bool valveReady() { int w = outlet(); if (vCur >= 0 && w != vCur) { if (vOn < 65) { ball(vCur); vOn += dt; return w < 0; } vCur = -1; vMove = 0; }
    if (w < 0) return true; if (vCur < 0) { vCur = w; vOn = vMove = 0; } ball(w); vOn += dt; vMove += dt; return vMove >= 9; }
  // The mixing-loop valve RV-01 and the wand valve WV-01 are motor ball valves too. Same two rules: 8 s to open before a pump pushes, and at least 65 s of power so they can close themselves
  float rvOn = 0, wvOn = 0; void recirc() { out.pumpC = rvOn >= 8 ? .8f : 0; out.recirc = true; }
  void keepBalls() { if (out.recirc || (rvOn > 0 && rvOn < 65)) { out.recirc = true; rvOn += dt; } else rvOn = 0; if (out.wand || (wvOn > 0 && wvOn < 65)) { out.wand = true; wvOn += dt; } else wvOn = 0; }
  void wandStart(const Inputs& in) { go(WAND); wandL = wPull = wIdle = 0; for (int i = 0; i < 3; i++) wand0[i] = in.stock_L[i]; }
  void tooStrong(int p) { raise(AL_OVERDOSE, p); if (++strong >= 2) go(HOLD); else go(DUMP); off(); }
  bool dry(float a, float q, float pump) { return pump > .1f && a < .8f && q < .3f; }
  void dose(int p, float ml, const Inputs& in, State next) {      // pump by volume, watch by weight
    recirc(); if (tS == 0) { w0 = Lf; ec0 = ecN; met = 0; want = ml; topUp = 0; } tS += dt; float g = (Lf - w0) * 1000 / 1.1f;
    if (hold(3, g > 1.08f * ml + 25, 1)) { tooStrong(p); return; } if (tS > 2 && met < ml / gain[p]) { out.dose[p] = true; met += cfg.pumpMlps[p] * dt; } else if (tS > 2) go(next); }
  void mix(int p, State again, State next, const Inputs& in) { recirc(); tS += dt; if (tS < 60) return; float g = (Lf - w0) * 1000 / 1.1f, dEc = ecN - ec0, exp = cfg.ecPerMl[p] * want / fmaxf(L, 1);
    if (g > 1.05f * want + 25) { tooStrong(p); return; }
    if (g < .15f * want) { if (dEc > .6f * exp) { stop(AL_SCALE, 255, HOLD); return; } if (retry++ == 0) { go(again); return; } stop(AL_DOSE_FAIL, p, HOLD); return; }
    if (fabsf(dEc - exp * g / want) > .15f * exp + .12f) { stop(AL_EC_IMPLAUSIBLE, zone, HOLD); return; }
    float r = g / fmaxf(met, 1); if (want > 180) { gain[p] += .5f * (fminf(1.2f, fmaxf(.75f, r)) - gain[p]); if (gain[p] < .88f) raise(AL_PUMP_WORN, p); }
    if (g < .985f * want - 6 && sub < 3) { sub++; topUp = want - g; tS = 0; topping = p; return; }                                 // finish a short dose by weight
    saltPred += cfg.ecPerMl[p] * g / fmaxf(L, 1); retry = 0; go(next); }
  int topping = -1; float chkL = 0, chkSent = 0; uint32_t chkT = 0; uint16_t chkSeq = 0;
  bool topOff(const Inputs&) { if (topping < 0) return false; recirc(); float run = topUp / (cfg.pumpMlps[topping] * gain[topping]); tS += dt; if (tS < run) { out.dose[topping] = true; met += cfg.pumpMlps[topping] * dt; } else { topping = -1; tS = 0; } return true; }
  void blend(const Inputs& in, bool toDrain) {   // concentrate and plain water together through the mixer
    out.series = true; if (toDrain) out.drain = true; else out.zone[zone] = true; tS += dt; float qc = cfg.totalLpm * xConc, qw = cfg.totalLpm * (1 - xConc); pumpWater(qw, in, true);
    bool ok = in.flowWater_Lpm > .7f * qw; if (tS < 3) { out.pumpC = .35f; out.recirc = rvOn > 0; if (hold(3, in.flowConc_Lpm > .3f, 1.2f)) cvBad = true; } if (tS > 3 && ok) lastOk = 0; else lastOk += dt; if (tS > 3 && lastOk < 1.2f && L > .25f) { out.concValve = true; qcI += .05f * (qc * fminf(1, in.flowWater_Lpm / qw) - in.flowConc_Lpm) * dt; qcI = fminf(1, fmaxf(.05f, qcI)); out.pumpC = qcI; }
    if (!toDrain && ok && out.concValve && tS > 6) { float e = 5.25f - phOut(in.outPh); boost = fminf(.6f, fmaxf(0, boost + (e > 0 ? .02f : .004f) * e * dt)); if (!useBase && boost > .01f && fineT == 0) useBase = true; }   // too acidic at the outlet: more pH up, whatever the plan was
    if (useBase && ok) { out.dose[P_BASE] = true; out.baseMlMin = fminf(cfg.baseMax, (toDrain ? .6f : baseRate + boost) * in.flowWater_Lpm); baseUsed += out.baseMlMin * dt / 60; }
    if (!toDrain && fineRate > .005f && ok && out.concValve && !fineGo && (concT += dt) > 15 && concT < 900) { concT = 1000; expPh = expected(); if (fabsf(phOut(in.outPh) - expPh) <= .20f) { fineGo = true; fineT = .4f; probeBad = 0; } else if (++probeBad >= 2) raise(AL_OUT_PROBE, 255); }
    if (!toDrain && fineGo && ok && out.concValve && fineUsed < fineRate * finalL) { { float e = phOut(in.outPh) - 5.2f; fineT = fminf(1, fmaxf(0, fineT + (e > 0 ? .12f : .5f) * e * dt)); } if (fineT > .02f) { out.dose[P_FINE] = true; out.fineMlMin = fminf(cfg.fineMax, 1.4f * fineRate * cfg.totalLpm * fineT); fineUsed += out.fineMlMin * dt / 60; } }   // creeps up while the outlet is above pH 5.2 and backs off four times as fast below it, because the carbon dioxide has not left yet
    sent += (in.flowConc_Lpm + in.flowWater_Lpm) * dt / 60; }
  // pH expected at the outlet before any fine acid, from the measured alkalinity. The fine pump follows the outlet probe, so that probe has to agree with this first
  float solve(float rest) const { float ct = fmaxf(0, alk) * 1.05f * (1 - xConc) + .02f, p = phosphate(), lo = 4, hi = 8; for (int i = 0; i < 18; i++) { float x = .5f * (lo + hi); if (alkAt(ct, p, x) > rest) hi = x; else lo = x; } return .5f * (lo + hi); }
  float expected() const { return solve((1 - cfg.acidShare) * alk); }
  float ecClean = 0; bool cvBad = false; float expAll = 9; float lastOk = 9, baseRate = 0, concT = 0, expPh = 0; int probeBad = 0; bool fineGo = false; float boost = 0;
  float phosphate() const { const Crop& z = cfg.z[zone]; return 1.14f * z.ec1x * strength / 1.74f; }
  static float alkAt(float ct, float p, float x) { float h = powf(10, -x); return ct * 4.8e-7f / (h + 4.8e-7f) + p / (1 + powf(10, 6.75f - x)) - 1000 * h; }   // alkalinity left in the blend at pH x, before the carbon dioxide has gone
  // One plan for each delivery: a little pH up when the acid step leaves less alkalinity than this crop's goal needs, a little acid when it leaves more. Never both. The goal is the settled pH in the crop tank
  void setBase() { baseRate = fineRate = boost = 0; useBase = false; if (alk < 0 || zone < 0) { baseRate = .3f; useBase = true; return; }
    float p = phosphate(), left = .006f + p / (1 + powf(10, 6.75f - cfg.z[zone].ph)), rest = (1 - cfg.acidShare) * alk, need = fmaxf(left, alkAt(alk * 1.05f * (1 - xConc) + .02f, p, 5.35f)), add = need - rest;
    if (add > .004f) { useBase = true; baseRate = add / fmaxf(.2f, 1 - xConc); } else if (!fineOff) fineRate = fmaxf(0, rest - left); }
  void run(const Inputs& in) {
    if (outletTrip && st != HOLD && st != CAL) { stop(AL_OUTLET, zone, HOLD); }
    bool still = st == IDLE || st == HOLD || st == CAL; if (still) { if (restT == 0) restL = L; restT += dt; if (restT > 20 && fabsf(L - restL) > .4f) { stop(AL_VALVE_OPEN, 255, SAFE); return; } if (restT > 600) restT = 0; } else restT = 0;
    if (st != HOLD && st != SAFE && st != CAL && st != PARK && st != SAFETEST && !valveReady()) return;
    if (topOff(in)) return; const Crop* z = zone >= 0 ? &cfg.z[zone] : 0;
    switch (st) {
      case IDLE: tS += dt; if (wvOn > 0) tS = 0; if (tS < 25) return; if (waitAck) return; if (restartCheck) { restartCheck = false; xConc = .2f; useBase = false; sent = 0; go(DUMP); return; }   // also with an empty tank: the outlet line may still hold strong solution
        if (setupNext()) return; if (sec - safeT > 37UL * 86400UL) return; if (active[AL_LOW_BATTERY] || active[AL_CAL_DUE] || active[AL_NO_WATER] || active[AL_LEAK] || active[AL_WRONG_TANK] || active[AL_TEMP] || phLocked) return; if (active[AL_RECIPE] || active[AL_BOARD]) return; if (dirty) { if (active[AL_NOT_RINSED]) return; rinses = 0; go(CLEAN); sub = 3; return; } measuring = false; zone = choose(in); if (zone < 0) return;
        if (sec - lastRun > 72UL * 3600UL) { sent = 0; go(FLUSH); return; } lastRun = sec;                                          // three idle days: run the standing water to the drain first
        conc = cfg.z[zone].lowPh && alk > .3f ? cfg.concLow : cfg.conc; if (strength > .8f * conc) strength = .8f * conc;   // a crop that wants a low pH gets a weaker batch, so more of its water has been aired and can take all its acid
        if (finalL * strength / conc < cfg.minBatch_L) finalL = cfg.minBatch_L * conc / strength; batchL = finalL * strength / conc; if (batchL > cfg.maxBatch_L) { batchL = cfg.maxBatch_L; finalL = batchL * conc / strength; } xConc = strength / conc; saltPred = 0; retry = 0; acidMet = titMl = 0; baseUsed = fineUsed = fineT = 0; fixed_ = false; startL = L; in0 = inSum; br0 = in.break_L; go(FILL); return;
      case FILL: { float a = alk > 0 ? cfg.acidShare * alk * finalL / 1000 : 0; float goal = measuring ? batchL : batchL - 3 * mlEach() / 1000 - a; tS += dt; vwater = inSum - in0 + br0 - in.break_L; if (L >= goal) { go(SRC_CHECK); return; } pumpWater(6, in, false); out.fillValve = true; qwI = .35f; if (L > fillL + .3f || tS < 1) { fillL = L; fillT = 0; } else fillT += dt; if (fillT > 20) { stop(AL_VALVE_CLOSED, 255, HOLD); return; }
        if (hold(2, fabsf(vwater - (L - startL)) > 1.0f, 3)) { stop(AL_SCALE, 255, HOLD); return; } if (hold(0, dry(in.ampsW, 0, out.pumpW) && in.break_L > .4f, 5)) stop(AL_DRY_RUN, 255, HOLD); return; }
      case SRC_CHECK: recirc(); tS += dt; if (hold(0, dry(in.ampsC, 0, out.pumpC), 4)) { stop(AL_DRY_RUN, 255, HOLD); return; } if (tS < 30) return; ecSrc = in.ec; if (ph < 4.7f) { stop(AL_CELL, 255, HOLD); return; } if (in.ec < -.05f || in.ec > 1.0f) { stop(AL_EC_IMPLAUSIBLE, zone, HOLD); return; } waterV = L; acid0 = in.acid_kg; chunk = (alk > 0 ? .75f * alk * L : .3f); go(TITRATE); return;
      case TITRATE: { recirc(); if (phLocked) { go(HOLD); return; } if (sub == 0) { titMl = 0; sub = 1; met = 0; }      // measure this water with the machine's own acid
        tS += dt; if (met < chunk) { out.dose[P_ACID] = true; met += cfg.pumpMlps[P_ACID] * dt; titMl += cfg.pumpMlps[P_ACID] * dt; tS = 0; return; } if (tS < 28) return;
        if (ph <= 4.5f) { alkNow = fmaxf(0, titMl / waterV - 1000 * powf(10, -phF));   /* the free acid at the end point is overshoot, not alkalinity */ acidMet = titMl; if (measuring) { alk = alkNow; measuring = false; primed |= 2; active[AL_ALK_CHANGED] = 0; go(DUMP); return; } if (alk >= 0 && fabsf(alkNow - alk) > .15f * alk + .1f) { stop(AL_ALK_CHANGED, 255, HOLD); return; } alk = alkNow; setBase(); float need = cfg.acidShare * alk * (waterV + finalL - batchL); chunk = fmaxf(0, need - acidMet); go(ACID); return; }
        if (titMl > 2.9f * waterV) { stop(AL_ACID_CHECK, 255, HOLD); return; } float k = alk > 0 ? alk : 1.f; chunk = fmaxf(.25f, waterV * k * (ph > 6 ? .08f : ph > 5.2f ? .035f : .012f)); met = 0; tS = 0; return; }
      case ACID: { recirc(); if (sub == 0) { sub = 1; met = 0; } if (met < chunk) { out.dose[P_ACID] = true; met += cfg.pumpMlps[P_ACID] * dt; acidMet += cfg.pumpMlps[P_ACID] * dt; tS = 0; return; } tS += dt; if (tS < 6) return;
        float used = (acid0 - in.acid_kg) * 1000 / 1.03f; if (fabsf(used - acidMet) > fmaxf(3.f, .06f * acidMet)) { stop(AL_ACID_CHECK, 255, HOLD); return; } acidUsed += used; go(AIR); return; }
      case AIR: { recirc(); out.air = true; tS += dt; if (tS < 300) return; float ex = (acidMet - alk * waterV) / L; float p = ex > .06f ? 3 - log10f(ex) : 4.6f; if (fabsf(ph - p) > (ex > .06f ? .3f : .9f)) { stop(AL_ACID_CHECK, 255, HOLD); return; } ecAcid = ecN; go(DOSE_A); return; }
      case DOSE_A: if (tS == 0) for (int k = 0; k < 3; k++) if (stirT[k] > 0) { recirc(); return; }   // a batch may start while fresh stock settles, but takes none of it before the rest is over
        dose(P_A, mlEach(), in, MIX_A); return; case MIX_A: mix(P_A, DOSE_A, DOSE_B, in); return;
      case DOSE_B: dose(P_B, mlEach(), in, MIX_B); return; case MIX_B: mix(P_B, DOSE_B, DOSE_C, in); return;
      case DOSE_C: dose(P_C, mlEach(), in, MIX_C); return; case MIX_C: mix(P_C, DOSE_C, TRIM_EC, in); return;
      case TRIM_EC: { recirc(); float goal = z->ec1x * conc, have = ecF - ecAcid, d = (goal - have) / goal;   // a weak batch is short of everything, so A, B and C go up together. EC stock is only potassium: 3% at most
        if (sub == 0) { if (have > goal * 1.08f) { tooStrong(255); return; } if (d <= .015f) { go(VERIFY); return; } if (d > .03f && !fixed_) { if (d > .12f) { stop(AL_WEAK, zone, HOLD); return; } fixed_ = true; weakFixed++; fixP = 0; met = 0; want = mlEach() * d; sub = 2; tS = 0; return; }
          if (d > .03f) { stop(AL_WEAK, zone, HOLD); return; } want = d * goal * L / cfg.ecPerMl[P_EC]; met = 0; sub = 1; tS = 0; }
        if (sub == 1) { if (met < want) { out.dose[P_EC] = true; met += cfg.pumpMlps[P_EC] * dt; return; } tS += dt; if (tS > 45) { saltPred += cfg.ecPerMl[P_EC] * met / L; go(VERIFY); } return; }
        if (met * gain[fixP] < want) { out.dose[fixP] = true; met += cfg.pumpMlps[fixP] * dt; tS = 0; return; } tS += dt; if (tS < 60) return; saltPred += cfg.ecPerMl[fixP] * want / L; met = 0; tS = 0; if (++fixP > 2) sub = 0; return; }
      case VERIFY: { recirc(); tS += dt; if (tS < 30) return; float goal = z->ec1x * conc, have = ecF - ecAcid; if (fabsf(have - saltPred) > .08f * saltPred + .1f) { stop(AL_EC_IMPLAUSIBLE, zone, HOLD); return; } if (have > goal * 1.08f || have < goal * .95f || ph > 5.2f) { tooStrong(255); return; }
        strong = 0; srcGood = ecSrc; if (!fixed_) { weakRow = 0; active[AL_TOPUP] = 0; } else if (++weakRow >= 3) raise(AL_TOPUP, 255); ecLimit = ecSrc + 1.10f * strength * z->ec1x; sent = 0; setBase(); expAll = solve((1 - cfg.acidShare) * alk + baseRate * (1 - xConc)); concT = 0; fineGo = false; fineUsed = fineT = 0; fineA0 = in.acid_kg; arr0 = in.zone[zone].arrived_L; startL = L; lastOk = 9; chkZone = -1; chkL = in.zone[zone].level_L; go(DELIVER); return; }
      case DELIVER: { if (!in.zone[zone].online && tS == 0) {} blend(in, false);
        if (cvBad) { cvBad = false; stop(AL_BLEND, zone, HOLD); return; }                                                     // concentrate moved while CV-01 was told to stay shut
        if (tS > 5 && lastOk > 2) { stop(in.press_bar > 2.6f ? AL_VALVE_CLOSED : AL_DILUTION, zone, HOLD); if (active[AL_VALVE_CLOSED] && zone >= 0) { blocked[zone] = true; go(DUMP); } return; }
        if (hold(0, tS > 6 && out.concValve && dry(in.ampsC, in.flowConc_Lpm, 1), 4)) { stop(AL_DRY_RUN, zone, HOLD); return; }
        if (in.zone[zone].online && sent - (in.zone[zone].arrived_L - arr0) > 1.0f + .03f * sent) { blocked[zone] = true; stop(AL_HOSE_OFF, zone, HOLD); return; }
        { float all = in.flowConc_Lpm + in.flowWater_Lpm, want_ = ecSrc + strength * z->ec1x; bool on = tS > 14 && out.concValve && L > .5f;   // what the meters and the outlet probes say must both fit the plan
          if (hold(10, on && (fabsf(in.flowConc_Lpm / fmaxf(all, .1f) - xConc) > .2f * xConc || fabsf(in.outEc - want_) > .2f * want_ || phOut(in.outPh) > expAll + .6f), 6)) { stop(AL_BLEND, zone, HOLD); return; } }
        if (sent > 1.1f * finalL + 3) { stop(AL_DILUTION, zone, HOLD); return; }
        if (L < .25f) { if (fineUsed > 0) { float u = (fineA0 - in.acid_kg) * 1000 / 1.03f; if (fabsf(u - fineUsed) > fmaxf(2.5f, .25f * fineUsed)) { raise(AL_FINE_ACID, 255); fineOff = true; } } deliveredL += sent; todayL[zone] += sent; lastFed[zone] = sec; batches++; lastRun = sec; if (in.zone[zone].online) { chkZone = zone; chkSent = sent; chkT = now; chkSeq = in.zone[zone].seq; } go(VALVE_TEST); } return; }
      case VALVE_TEST: tS += dt; if (tS < 2) return;                                                                            // prove the shutoffs one after the other, with plain water. The crop valve is still open: first SV-01, then the outlet stop
        if (tS < 7) { pumpWater(3, in, false); if (tS > 4 && hold(1, in.flowWater_Lpm > .5f, 1.5f)) stop(AL_VALVE_OPEN, 255, SAFE); return; }
        if (tS < 9) return; if (tS < 14) { out.series = out.testStop = true; pumpWater(3, in, false); if (tS > 11 && hold(1, in.flowWater_Lpm > .5f, 1.5f)) stop(AL_STOP_TEST, 255, SAFE); return; }
        if (tS < 24) return; if (tS < 29) { out.series = true; pumpWater(3, in, false); if (tS > 26 && hold(1, in.flowWater_Lpm > .5f, 1.5f)) { allValvesBad = true; stop(AL_VALVE_OPEN, zone, SAFE); } return; }   // now the crop valve has closed
        if (tS < 34) return; go(RINSE_FILL); return;
      case RINSE_FILL: tS += dt; if (L >= cfg.rinse_L) { go(RINSE_OUT); return; } pumpWater(6, in, false); out.fillValve = true; if (tS > 90) stop(AL_SCALE, 255, HOLD); return;
      case RINSE_OUT: out.drain = out.series = out.concValve = true; tS += dt; pumpWater(3, in, true); out.pumpC = .7f; if (useBase && in.flowWater_Lpm > 1.5f) { out.dose[P_BASE] = true; out.baseMlMin = fminf(cfg.baseMax, baseRate * in.flowWater_Lpm); } if (L < .25f) go(IDLE); if (tS > 180) stop(AL_VALVE_CLOSED, 255, HOLD); return;
      case DUMP: if (tS == 0) { xConc = .3f; setBase(); lastOk = 9; tailT = 0; } blend(in, true); if (active[AL_DILUTION] || tS > 5) if (lastOk > 6) { stop(AL_DILUTION, 255, HOLD); return; }   // a rejected batch is watered down on its way to the drain
        if (hold(0, tS > 6 && out.concValve && dry(in.ampsC, in.flowConc_Lpm, 1), 6)) { stop(AL_DRY_RUN, 255, HOLD); return; } if (L < .25f || tailT > 0) { useBase = false; if ((tailT += dt) > 10) { dumped++; go(IDLE); } } return;                       // ten seconds of plain water at the end, or the strong rest at the outlet probe would stop the next, weaker delivery
      case HOLD: { bool any = false; const int k[] = {AL_DOSE_FAIL, AL_EC_IMPLAUSIBLE, AL_NO_WATER, AL_DRY_RUN, AL_OVERDOSE, AL_SCALE, AL_ACID_CHECK, AL_ALK_CHANGED, AL_DILUTION, AL_OUTLET, AL_HOSE_OFF, AL_PH_DRIFT, AL_VALVE_CLOSED, AL_ZONE_LEAK, AL_WEAK, AL_BLEND, AL_CELL, AL_RECIPE, AL_BOARD}; for (int a : k) any |= active[a] != 0; any |= uncal != 0; if (!any && !waitAck) go(DUMP); return; }
      case WAND: { tS += dt; bool pull = in.wandTrigger; float d = in.flowWater_Lpm * dt / 60;
        if (!pull) { wPull = 0; wIdle += dt; if (wIdle > 2 && hold(4, in.flowWater_Lpm > .25f, 3)) { stop(AL_WAND_VALVE, 255, SAFE); return; } if (wIdle > 180) { wandEnd(); return; } } else wIdle = 0;
        wandL += d; if (pull) wPull += d; if (wandL >= wandGoal) { wandEnd(); return; }
        if (wandTank >= 0) { for (int i = 0; i < 3; i++) if (i != wandTank && in.stock_L[i] - wand0[i] > .35f) { locked[i] = true; stop(AL_WRONG_TANK, i, SAFE); return; } if (wandL - (in.stock_L[wandTank] - wand0[wandTank]) > 1.2f) { stop(AL_WAND_SPILL, wandTank, IDLE); return; } }
        out.wand = true; if (pull && wvOn >= 8 && (wandTank >= 0 || wPull < 1.8f)) pumpWater(5, in, true); return; }                       // rinsing: at most 1.8 L for each pull of the trigger
      case FLUSH: out.series = out.drain = true; pumpWater(5, in, true); tS += dt; sent += in.flowWater_Lpm * dt / 60; if (sent > 8) { lastRun = sec; go(IDLE); } if (tS > 240) stop(AL_VALVE_CLOSED, 255, HOLD); return;
      case CLEAN: tS += dt; switch (sub) {                                                                                        // 0 fill, 1 circulate, 2 soak, 3 to the drain, 4 rinse water in, 5 rinse circulates, then 3 again, four rinses in all
          case 0: case 4: { float goal = sub == 0 ? 10 : 5; if (L >= goal) { sub++; tS = 0; return; } pumpWater(6, in, false); out.fillValve = true; if (tS > 240) stop(AL_VALVE_CLOSED, 255, HOLD); return; }
          case 1: recirc(); out.air = true; if (tS > 600) { sub = 2; tS = 0; } return; case 2: if (tS > 600) { sub = 3; tS = 0; } return; case 5: recirc(); if (tS > 60) { sub = 3; tS = 0; } return;
          case 3: if (L < .25f && tS > 3) { if (rinses++ < 4) { sub = 4; tS = 0; return; } if (ecClean > 0 && fabsf(in.outEc - ecClean) > .15f) { raise(AL_NOT_RINSED, 255); go(IDLE); return; }   /* reads salts only; peroxide is taken out by four rinses, each about 1 in 20 */ dirty = false; active[AL_NOT_RINSED] = active[AL_CLEAN_DUE] = 0; cleanT = lastRun = sec; go(IDLE); return; }
            out.series = out.drain = out.concValve = true; out.pumpC = .7f; pumpWater(2.5f, in, true); if (rinses == 0 && tS < 4) ecClean = ecSrc; if (tS > 400) stop(AL_VALVE_CLOSED, 255, HOLD); return; } return;
      case SETUP: setup(in); return; case CAL: return; case PARK: case SAFETEST: return; case SAFE: return; default: return; } }
};
}  // namespace ndm3
