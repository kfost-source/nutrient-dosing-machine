// PR-02 on Arduino Opta RS485 (AFX00001) + 2x Ext D1608S + 1x Ext A0602.
// STATUS: written against the documented API, syntax-checked against stub headers only (opta/stubs), NOT compiled with the Arduino core and NOT run on hardware. See docs/test_plan. Archive the IDE, core and library versions with each release.
#include <OptaBlue.h>          // Arduino_Opta_Blueprint
#include <ArduinoRS485.h>
#include <ArduinoModbus.h>
#include <mbed.h>
#include <Ethernet.h>
#include <kvstore_global_api.h>
#include "pr02_core.h"
using namespace opta; using namespace pr02;
static Controller ctl; static Inputs in;
// ---- I/O list (matches electrical/io_list.csv) ----
// D1608S #1 SSR1-8: ZV-01..ZV-08.  D1608S #2 SSR1: DV-01, 2: RV-01, 3: IV-01, 4: PL-ALARM, 5: PL-WARN, 6: PL-PWR, 7: BZ-01, 8: spare
// Opta D0: P-01 (via K-1), D1: WD-1 heartbeat, D2-D3 spare.  Opta I1..I5: LT-A LT-B LT-C LT-M PT-01, I6: P-01 current, I7: 24 V monitor / 3, I8: FT pulses are on D1608S #2 IN1, IN2
// A0602 PWM1: step clock DP-A/B/C, PWM2: DP-D, PWM3: DP-U, PWM4: DP-E/S.  O1..O5 (0/10 V): EN DP-A, DP-B, DP-C, DP-E, DP-S
static DigitalStSolidExpansion d1, d2; static AnalogExpansion an;
static const uint32_t STEP_HZ_ABC = 1333, STEP_HZ_SMALL = 1333;     // 400 rpm at 200 steps/rev; calibrate per pump
static float volt(int pin) { return analogRead(pin) * (3.3f / 65535.0f) / 0.3034f; }
static uint16_t reg(int id, int a) { return ModbusRTUClient.requestFrom(id, HOLDING_REGISTERS, a, 1) ? ModbusRTUClient.read() : 0xFFFF; }
static void loadRecipes() {              // fruiting recipes, sheet Recipes of the engineering data file. Edit here until the recipe editor is finished.
  const float mA[NZ] = {348, 321, 391, 407, 431, 407, 0, 0}, mC[NZ] = {0, 0, 135, 140, 148, 140, 0, 0}, ph[NZ] = {6.0f, 5.8f, 6.0f, 5.8f, 5.4f, 6.0f, 6.0f, 6.0f}; const uint8_t day[NZ] = {4, 2, 5, 3, 3, 6, 0, 0};
  for (int i = 0; i < NZ; i++) { ZoneCfg& z = ctl.cfg.z[i]; z.enabled = mA[i] > 0; z.r.mlA = z.r.mlB = mA[i]; z.r.mlC = mC[i]; z.r.ph = ph[i]; z.r.phBand = .12f; z.r.ecTol = .15f; z.r.ec = .35f + (.105f * 2 * mA[i] + .075f * mC[i]) / 19; z.minPct = 70; z.maxBatchDay = day[i]; z.risk = mC[i] > 0 ? 2 : 3; } }
static void readField() {
  in.stock_L[0] = volt(A0) * 0.946f; in.stock_L[1] = volt(A1) * 0.946f; in.stock_L[2] = volt(A2) * 0.946f; in.level_L = volt(A3) * 2.27f; in.press_bar = volt(A4); in.pumpAmps = volt(A5); in.volts = volt(A6) * 3.0f;
  static uint8_t slot = 0; static uint32_t seen[NZ] = {0};           // one Modbus transaction per pass keeps the loop short
  uint16_t v; switch (slot) { case 0: v = reg(1, 1); if (v != 0xFFFF) in.ph1 = v / 100.0f; break; case 1: v = reg(2, 1); if (v != 0xFFFF) in.ph2 = v / 100.0f; break; case 2: v = reg(3, 0); if (v != 0xFFFF) in.ec = v / 1000.0f; break;
    default: { int z = slot - 3; if (ModbusRTUClient.requestFrom(10 + z, HOLDING_REGISTERS, 0, 3)) { in.zone[z].level_pct = ModbusRTUClient.read() / 10.0f; in.zone[z].ec = ModbusRTUClient.read() / 1000.0f; in.zone[z].ph = ModbusRTUClient.read() / 100.0f; seen[z] = millis(); } } }
  slot = (slot + 1) % (3 + NZ); for (int z = 0; z < NZ; z++) in.zone[z].online = millis() - seen[z] < 60000;
  in.highSwitch = d2.digitalRead(2, true) == HIGH; in.leak = d2.digitalRead(3) == HIGH; in.estopOK = d2.digitalRead(4) == HIGH; in.reset = d2.digitalRead(5) == HIGH; }
static void writeField(const Outputs& o) {
  for (int i = 0; i < 8; i++) d1.digitalWrite(i, o.zone[i] ? HIGH : LOW);
  const bool b[8] = {o.drain, o.recirc, o.inlet, o.red, o.amber, o.green, o.horn, false}; for (int i = 0; i < 8; i++) d2.digitalWrite(i, b[i] ? HIGH : LOW); d1.updateDigitalOutputs(); d2.updateDigitalOutputs();
  digitalWrite(D0, o.pump); digitalWrite(D1, o.heartbeat);
  auto pwm = [&](int ch, bool on, uint32_t hz) { uint32_t us = 1000000UL / hz; an.setPwm(ch, us, on ? us / 2 : 0); };
  pwm(0, o.dose[P_A] || o.dose[P_B] || o.dose[P_C], STEP_HZ_ABC); pwm(1, o.dose[P_ACID], STEP_HZ_SMALL); pwm(2, o.dose[P_BASE], STEP_HZ_SMALL); pwm(3, o.dose[P_TRIM] || o.dose[P_SPARE], STEP_HZ_SMALL);
  const bool en[5] = {o.dose[P_A], o.dose[P_B], o.dose[P_C], o.dose[P_TRIM], o.dose[P_SPARE]}; for (int i = 0; i < 5; i++) an.pinVoltage(i, en[i] ? 10.0f : 0.0f, true); }
// ---- Modbus TCP server for the screen. Map: registers.md. The screen can only ask; every value is range-checked here and in the core.
static EthernetServer eth(502); static ModbusTCPServer mb;
static void publish() {
  int16_t w[100] = {0}; uint32_t bits = 0; for (int a = 1; a < AL_COUNT; a++) if (ctl.active[a]) bits |= 1UL << a;
  w[0] = (int16_t)(millis() / 360000UL); w[1] = ctl.st; w[2] = (int16_t)ctl.zone; w[3] = in.level_L * 100; w[4] = in.ec * 100; w[5] = in.ph1 * 100; w[6] = in.ph2 * 100; w[7] = in.volts * 10; w[8] = in.press_bar * 10; w[9] = in.flowOut_Lpm * 10; w[10] = ctl.batches; w[11] = ctl.dumped; w[12] = in.estopOK && ctl.st != SAFE;
  for (int i = 0; i < NP; i++) w[13 + i] = in.stock_L[i] * 100; w[20] = bits & 0xFFFF; w[21] = bits >> 16;
  for (int i = 0; i < NZ; i++) { int16_t* z = w + 30 + 7 * i; z[0] = ctl.cfg.z[i].enabled; z[1] = in.zone[i].online; z[2] = in.zone[i].level_pct; z[3] = in.zone[i].ec * 100; z[4] = in.zone[i].ph * 100; z[5] = ctl.today[i]; z[6] = ctl.blocked[i]; }
  for (int i = 0; i < 100; i++) mb.inputRegisterWrite(i, w[i]); }
static bool resetAsked = false;
static void requests() {
  static EthernetClient cl; if (!cl || !cl.connected()) { cl = eth.available(); if (cl) mb.accept(cl); } else mb.poll();
  int a = mb.holdingRegisterRead(200); if (a > 0 && a < AL_COUNT) ctl.acknowledge(a); mb.holdingRegisterWrite(200, 0);
  resetAsked = mb.holdingRegisterRead(201) == 1; mb.holdingRegisterWrite(201, 0);                                      // SR-1 still needs the physical Reset button after an E-stop
  for (int i = 0; i < NZ; i++) { int v = mb.holdingRegisterRead(210 + i); if (v >= 500 && v <= 700) ctl.cfg.z[i].r.ph = v / 100.0f; mb.holdingRegisterWrite(210 + i, 0); } }
// ---- power-fail store ----
static void saveNv() { static uint8_t last = 255; if (ctl.st == last) return; last = ctl.st; Controller::Nv n = ctl.save(); kv_set("/kv/pr02", &n, sizeof n, 0); }   // flash wear: about 20 writes per batch, 100,000 cycle flash with wear leveling must be confirmed
static bool loadNv(bool wd) { Controller::Nv n; size_t k = 0; if (kv_get("/kv/pr02", &n, sizeof n, &k) != 0 || k != sizeof n) return false; ctl.restore(n, wd); return true; }
// ---- flow meters: counted in software at each pass. Loop must stay under 1.7 ms for 279 Hz; if it does not, move FT-01/02 to Opta interrupt inputs. OPEN ITEM.
static void flow() { static bool a = false, b = false; static uint32_t na = 0, nb = 0, t = 0; bool x = d2.digitalRead(0) == HIGH, y = d2.digitalRead(1) == HIGH; na += x && !a; nb += y && !b; a = x; b = y;
  uint32_t dt = millis() - t; if (dt >= 1000) { in.flowIn_Lpm = na * 60000.0f / dt / 2200; in.flowOut_Lpm = nb * 60000.0f / dt / 2200; na = nb = 0; t = millis(); } }
void setup() {
  pinMode(D0, OUTPUT); pinMode(D1, OUTPUT); digitalWrite(D0, LOW); analogReadResolution(16);
  bool wd = mbed::ResetReason::get() == RESET_REASON_WATCHDOG; mbed::Watchdog::get_instance().start(2000);
  OptaController.begin(); OptaController.update(); d1 = OptaController.getExpansion(0); d2 = OptaController.getExpansion(1); an = OptaController.getExpansion(2); ModbusRTUClient.begin(9600);
  uint8_t mac[6] = {0x02, 0x50, 0x52, 0x30, 0x32, 0x01}; Ethernet.begin(mac, IPAddress(10, 0, 0, 2)); eth.begin(); mb.begin(); mb.configureInputRegisters(0, 100); mb.configureHoldingRegisters(200, 20);
  loadRecipes(); loadNv(wd); }
void loop() { OptaController.update(); readField(); flow(); requests(); in.reset = in.reset || resetAsked; ctl.tick(millis(), in); writeField(ctl.out); saveNv(); publish(); mbed::Watchdog::get_instance().kick(); }
