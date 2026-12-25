// Board SB-1, pumps and lights: joins class Sb1 (../boards.h) to the pins of its STM32C031. Address 1.
#include "chip.h"
using namespace chip;
static ndmb::Sb1 board; static bool heard = false; static uint32_t heardAt = 0;
static const uint8_t SEL0 = PB(10), SEL1 = PB(11), SEL2 = PB(12), DOSE_EN = PB(13), DIR = PB(14), M0 = PB(15), M1 = PA(8), M2 = PC(6), FAULT = PC(7), TIMEOUT = PA(15), INH1 = PD(0), INH2 = PD(1), LED = PB(2);
static const uint8_t LIGHT[8] = {PB(6), PB(7), PB(8), PB(9), PC(13), PD(2), PD(3), PB(3)};     // tank A, B, C, acid, EC, spare, pH up, inside
#ifndef TURN
#define TURN 1                                                                                // the way the dosing pumps turn. If a pump runs backwards, exchange two wires of one of its coils
#endif
#ifndef AMPS_PER_VOLT
#define AMPS_PER_VOLT 2.f                                                                     // SB-1 from revision B on: 10 mohm in the motor's return and an amplifier of 50 times. Revision A has the driver chip's own signal, which is not fit for this job; it would be 5
#endif
// board temperature from the 10k NTC (B 3950) under 10k from 3.3 V. A short circuit reads as very hot and stops the pumps, a broken one as very cold
static float celsius(float v) { static const float V[] = {3.014f, 2.543f, 1.650f, 0.871f, 0.494f, 0.372f, 0.246f, 0.166f, 0.101f}, T[] = {-20, 0, 25, 50, 70, 80, 95, 110, 130};
  if (v < .02f) return 200; if (v >= V[0]) return T[0]; for (int i = 1; i < 9; i++) if (v >= V[i]) return T[i] + (T[i - 1] - T[i]) * (v - V[i]) / (V[i - 1] - V[i]); return 130; }
static uint32_t stepArr = 0;
// steps come from timer 14 (3 MHz), water pump speeds from timer 3 (20 kHz). A new value is taken over at the end of a pulse, so no pulse is ever cut short
static void steps(float hz) { uint32_t arr = hz < 46 ? 0 : (uint32_t)(3000000.f / hz + .5f); if (arr > 65535) arr = 65535; if (arr == stepArr) return; if (!arr) REG(TIM14 + TIM_CCR1) = 0; else { REG(TIM14 + TIM_ARR) = arr - 1; REG(TIM14 + TIM_CCR1) = arr / 2; if (!stepArr) REG(TIM14 + TIM_EGR) = 1; } stepArr = arr; }
static void outputs() { const ndmb::Sb1Out& o = board.out;
  if (!o.doseEn) high(DOSE_EN, false);                                                        // off before anything changes
  high(SEL0, o.select & 1); high(SEL1, o.select >> 1 & 1); high(SEL2, o.select >> 2 & 1); high(M0, true); high(M1, o.micro == 8 || o.micro == 32); high(M2, o.micro == 32);   // 1/8 step: M0 and M1. 1/32: all three
  steps(o.doseEn ? o.stepHz : 0); if (o.doseEn) high(DOSE_EN, true);
  REG(TIM3 + TIM_CCR1) = (uint32_t)(o.dutyC * 2400 + .5f); REG(TIM3 + TIM_CCR2) = (uint32_t)(o.dutyW * 2400 + .5f); high(INH1, o.inhC); high(INH2, o.inhW);
  for (int i = 0; i < 8; i++) high(LIGHT[i], o.lights >> i & 1); }
int main() {
  watchdog(200); const uint8_t O[] = {SEL0, SEL1, SEL2, DOSE_EN, DIR, M0, M1, M2, INH1, INH2, LED}; for (uint8_t p : O) output(p); high(DIR, TURN); for (uint8_t p : LIGHT) output(p); input(FAULT, true); input(TIMEOUT);
  REG(RCC + RCC_APBENR1) |= 1u << 1; REG(RCC + RCC_APBENR2) |= 1u << 15; (void)REG(RCC + RCC_APBENR2);
  REG(TIM3 + TIM_PSC) = 0; REG(TIM3 + TIM_ARR) = 2399; REG(TIM3 + TIM_CCR1) = 0; REG(TIM3 + TIM_CCR2) = 0; REG(TIM3 + TIM_CCMR1) = 6 << 4 | 1 << 3 | 6 << 12 | 1 << 11; REG(TIM3 + TIM_CCER) = 0x11; REG(TIM3 + TIM_EGR) = 1; REG(TIM3 + TIM_CR1) = 0x81;
  REG(TIM14 + TIM_PSC) = 15; REG(TIM14 + TIM_ARR) = 65534; REG(TIM14 + TIM_CCR1) = 0; REG(TIM14 + TIM_CCMR1) = 6 << 4 | 1 << 3; REG(TIM14 + TIM_CCER) = 1; REG(TIM14 + TIM_EGR) = 1; REG(TIM14 + TIM_CR1) = 0x81;
  analog(PB(0)); special(PB(4), 1); special(PB(5), 1); special(PB(1), 0); special(PA(9), 1); special(PA(10), 1); special(PA(12), 1); line1.begin(LINE_BAUD, true);
  bool sees = adcBegin(); ndmb::Sb1In in; memset(&in, 0, sizeof in); uint32_t last = ms(); int slow = 0; float aC = 0, aW = 0;
  for (;;) {
    ndmb::Frame q, a; if (line1.get(q) && board.serve(q, 1, a)) { line1.send(a); heard = true; heardAt = ms(); }
    uint32_t t = ms(); if (t == last) continue; float dt = (t - last) * .001f; last = t;
    if (!sees) { in.ampsC = in.ampsW = 99; }                                                  // a board that cannot measure its currents lets no water pump run
    else { adcMissed = false; float c = volts(0), w = volts(1); if (adcMissed) in.ampsC = in.ampsW = 99; else { aC += (c * AMPS_PER_VOLT - aC) * .1f; aW += (w * AMPS_PER_VOLT - aW) * .1f; in.ampsC = aC; in.ampsW = aW; } }   // a reading that does not come counts as too much current, not as none: after 0.2 s the pumps stop
    switch (slow) { case 0: in.vF5 = supply(2); break; case 1: in.vF6 = supply(3); break; case 2: in.vF7 = supply(4); break; case 3: in.vFine = supply(5); break; case 4: in.vBase = supply(6); break; case 5: in.vAcid = supply(7); break; case 6: { adcMissed = false; float v = volts(17); if (!adcMissed) in.tBoard = celsius(v); } break; } slow = (slow + 1) % 10;
    in.driverFault = !chip::in(FAULT); in.timerTripped = chip::in(TIMEOUT); board.tick(dt, in); outputs(); if (t - heardAt > 1000) heard = false; high(LED, blink(t, heard)); alive(); } }
