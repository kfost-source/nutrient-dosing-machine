// Board NB-K, the crop kit: joins class NbK (../boards2.h, round ../../../zone-kit/zone_kit.h) to the pins of its STM32C031. Address 40 and up, set by the three small switches.
#include "chip.h"
#include "../boards2.h"
#include "zone_kit.h"
using namespace chip;
#if LINE_BAUD == 38400
static const uint32_t KIT_BAUD = 38400;                                                       // prototype: the same line as everything else
#else
static const uint32_t KIT_BAUD = 19200;
#endif
static const uint8_t LS_EXC = PB(1), IP_ON = PB(4), AP_ON = PB(5), PR_ON = PB(6), BUTTON = PB(13), LED_G = PB(14), LED_R = PB(15);
// what stands at each number: bed, tank floor, litres that stay over the pump, usable litres, pump L/min, raft. Six crops of the plan; 6 and 7 are spare and use the smallest one
static const ndmkit::Setup CROP[8] = {{0, 4.5f, .233f, 11.65f, 161, 5, true}, {1, 1, .154f, 7.7f, 36, 5, true}, {2, 10, .466f, 23.3f, 271, 5, false}, {3, 7, .233f, 11.65f, 190, 5, false}, {4, 2.5f, .154f, 7.7f, 91, 5, false}, {5, 15, .466f, 23.3f, 371, 5, false}, {6, 1, .154f, 7.7f, 36, 5, false}, {7, 1, .154f, 7.7f, 36, 5, false}};
int main() {
  watchdog(300); const uint8_t O[] = {LS_EXC, IP_ON, AP_ON, PR_ON, LED_G, LED_R}; for (uint8_t p : O) output(p); input(PB(10), true); input(PB(11), true); input(PB(12), true); input(BUTTON, true); input(PB(0)); countPulses(1);
  special(PA(9), 1); special(PA(10), 1); special(PA(12), 1); special(PA(1), 1); special(PA(2), 1); special(PA(3), 1); line1.begin(9600, true); line2.begin(KIT_BAUD, true); bool sees = adcBegin(); waitUs(2000);
  int slot = !in(PB(10)) + 2 * !in(PB(11)) + 4 * !in(PB(12)); static ndmb::NbK<ndmkit::Kit, ndmkit::In> kit(CROP[slot]); ndmb::ProbePoll poll; ndmb::NbRaw x; memset(&x, 0, sizeof x); high(LS_EXC, true); waitUs(15000); x.adcLeak = adc(6); high(LS_EXC, false);      // the floor sensor is read once before anything is decided
  uint32_t last = ms(), step = last, asked = last, leakAt = last; bool waiting = false, feeling = false; float a = 0;
  for (;;) {
    ndmb::Frame q, r; if (line2.get(q) && kit.serve(q, 40 + slot, r)) line2.send(r);
    uint32_t t = ms(); if (t == last) continue; last = t; alive(); a += (adc(5) - a) * .05f;
    // floor sensor: power for 15 ms twice a second, so its contacts do not wear away
    if (t - leakAt >= 500) { leakAt = t; high(LS_EXC, feeling = true); } else if (feeling && t - leakAt >= 15) { x.adcLeak = adc(6); high(LS_EXC, feeling = false); }
    // probes: one question at a time, only while they have power
    if (!kit.out.probes) waiting = false; else { ndmb::Frame f; bool come = line1.get(f); if (waiting && (come || t - asked > 200)) { waiting = false; if (poll.got(f)) { x.probeNew = true; x.ph = poll.v[0]; x.ec = poll.v[1]; x.temp = poll.temp; } } else if (!waiting && t - asked > 300) { asked = t; line1.forget(); line1.send(poll.ask()); waiting = true; } }
    if (t - step < 50) continue; step = t; x.adcLevel = adc(0); x.adcAir = adc(4); x.adcAmps = (uint16_t)a; x.adc24 = sees ? adc(7) : 0; x.pulses = pulseCount; x.button = !in(BUTTON); kit.tick(t, x); x.probeNew = false;
    high(IP_ON, kit.out.pump); high(AP_ON, kit.out.air); high(PR_ON, kit.out.probes); high(LED_G, kit.out.green); high(LED_R, kit.out.red); } }
