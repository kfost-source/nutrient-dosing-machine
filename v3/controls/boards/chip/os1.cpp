// Board OS-1, outlet check and water stop: joins the same program that runs in the prototype's second controller (../../firmware/safety.h) to the pins of this board's STM32C031.
#include "chip.h"
#include "../../firmware/safety.h"
using namespace chip;
static const uint8_t K4 = PB(4), K5 = PB(5), FINE = PB(0), OK = PB(13), TRIP = PB(14); static bool k4 = false, k5 = false;
static uint32_t dryAt = 0; static int steady = 0; static float before = 0;
struct Pins {
  uint32_t ms() const { return chip::ms(); }
  // the controller gives the tray sensor power only for a moment now and then. Dry is a level between 1.9 and 3.0 V that stands still for 4 ms; a cut wire passes through it on its way up and must not count
  void tray() { float v = volts(7); steady = ndmb::loopDry(v) && fabsf(v - before) < .05f ? steady + 1 : 0; before = v; if (steady >= 4) dryAt = chip::ms() | 1; }
  void read(ndmf::SafePins& p) { p.pulses = pulseCount; p.trayDry = dryAt && chip::ms() - dryAt < 2000; p.inlet = supply(6) > 12; p.k4Seen = supply(4) > 12; p.reset = supply(18) > 12; }
  void write(bool a, bool b, bool fine, bool red) { k4 = a; k5 = b; high(FINE, fine); high(OK, fine); high(TRIP, red); }
  void send(const uint8_t* b, int n) { ndmb::Frame f; for (int i = 0; i < n; i++) f.u8(b[i]); line1.forget(); line1.send(f); } int receive(uint8_t* b, int most) { return line1.bytes(b, most); }
  void osSend(const uint8_t* b, int n) { ndmb::Frame f; for (int i = 0; i < n; i++) f.u8(b[i]); line2.send(f); } int osReceive(uint8_t* b, int most) { ndmb::Frame f; if (!line2.get(f) || f.n > most) return 0; memcpy(b, f.b, f.n); return f.n; }
};
static Pins pins; static ndmf::Safety<Pins> safety(pins);
int main() {
  watchdog(300); const uint8_t O[] = {K4, K5, FINE, OK, TRIP}; for (uint8_t p : O) output(p); special(PA(9), 1); special(PA(10), 1); special(PA(12), 1); special(PA(2), 1); special(PA(3), 1); input(PA(0)); countPulses(0);
  line1.begin(9600, true); line2.begin(9600, false); bool sees = adcBegin(); safety.begin(); uint32_t last = ms(), edge = us(); bool up = false;
  for (;;) {
    // the relays hold only while this program itself turns their pins over, 1,000 pulses a second. If it hangs, they fall
    if (us() - edge >= 500) { edge = us(); up = !up; high(K4, up && k4); high(K5, up && k5); }
    uint32_t t = ms(); if (t == last) continue; last = t; if (!sees) continue; pins.tray(); safety.poll(); alive(); } }
