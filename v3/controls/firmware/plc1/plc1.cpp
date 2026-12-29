// Program of our own main controller, board PLC-1 with an RP2350B: joins ../machine.h, the same part that runs in the prototype's bought controller, to the pins of this board. Pins are named by the nets of its circuit (electronics/PLC-1_controller).
#include "usb.h"
#include "../machine.h"
using namespace plc;
#ifndef LINE_BAUD
#define LINE_BAUD 38400                                                                       // as the files in ../../boards/chip/built. At 115200 the crop kits talk at 19200
#endif
enum { FT01 = 1, FT02, FT03, HEARTBEAT = 22, SR_CLK = 26, SR_OUT, SR_IN, SR_LATCH, OUT_OFF, I4 = 32, I6, I7, I8, U1, LS_EXC = 38, OS_FINE = 21, WD_A = 23, WD_B, LED_RUN = 11, EC_OFF = 7 };
enum { A_U5, A_U6, A_I5, A_F1, A_F8, A_F10, A_U7 };                                            // voltages at pins 40 to 46
static Line b1(0, 12, 13, 14), b2(1, 4, 5, 6), b3(2, 16, 17, 18), os(3, 19, 20, 15);           // pump, scale and level boards; batch probes; crop kits; safety board OS-1, which has no driver to switch (pin 15 leads nowhere)
static Line* const LINES[3] = {&b1, &b2, &b3}; static volatile uint32_t pulses[3], pulseAt[3]; static Usb usb;
extern "C" { void PIO0_Handler() { b1.sending(); b2.sending(); b3.sending(); os.sending(); } void PIO1_Handler() { b1.hearing(); b2.hearing(); b3.hearing(); os.hearing(); }
void IO_Handler() { uint32_t s = REG(IO_BANK0 + IO_INTR0) & 0x4440, t = us(); REG(IO_BANK0 + IO_INTR0) = s; for (int i = 0; i < 3; i++) if (s >> (4 * (i + 1) + 2) & 1 && t - pulseAt[i] > 900) { pulses[i] = pulses[i] + 1; pulseAt[i] = t; } } }   // the fastest flow gives one every 3.4 ms; closer ones are interference
// which output pin of the board belongs to which terminal of the wiring list: Q1 to Q23 and K3. The pulse to the watchdogs has a pin of its own
static const int8_t WAY[24] = {ndmf::Q_SVS, ndmf::Q_IV, ndmf::Q_FV, ndmf::Q_CV, ndmf::Q_RV, ndmf::Q_WV, ndmf::Q_ZV, ndmf::Q_ZV + 1, ndmf::Q_ZV + 2, ndmf::Q_ZV + 3, ndmf::Q_ZV + 4, ndmf::Q_ZV + 5, ndmf::Q_ZV + 6, ndmf::Q_ZV + 7, ndmf::Q_DRAIN, ndmf::Q_AIR, ndmf::Q_AIR_BC, ndmf::Q_AIR_A, ndmf::Q_RED, ndmf::Q_AMBER, ndmf::Q_GREEN, ndmf::Q_HORN, ndmf::Q_SV, ndmf::Q_K3};
struct Hw {
  Clock clock; Flash flash; bool sees = false, dry = false, reset_ = false; uint32_t leakAt = 0, fault = 0; int low[12] = {0}; bool feeling = false;
  uint32_t ms() const { return (uint32_t)(us64() / 1000); } uint32_t wall() const { return clock.now(); } void setWall(uint32_t t) { clock.set(t); }
  void begin() { output(OUT_OFF, true); output(SR_CLK); output(SR_OUT); output(SR_LATCH, true); input(SR_IN); output(HEARTBEAT); strong(HEARTBEAT); output(LED_RUN); output(EC_OFF); output(LS_EXC); const uint8_t I[] = {FT01, FT02, FT03, I4, I6, I7, I8, U1}; for (uint8_t p : I) input(p); input(OS_FINE, true); input(WD_A, true); input(WD_B, true); for (int p = 40; p < 47; p++) analog(p);
    Line::load(); b1.begin(LINE_BAUD, true); b2.begin(9600, true); b3.begin(LINE_BAUD == 38400 ? 38400 : 19200, true); os.begin(9600, false);       // the light couplers of the probes' line are made for 9,600, the speed the probes come with
    REG(IO_BANK0 + IO_INTR0) = 0x4440; REG(IO_BANK0 + IO_PROC0_INTE0) = 0x4440; REG(NVIC) = 1u << IRQ_IO; sees = adcBegin(); clock.begin(); flash.begin(); leakAt = ms() - 500; }
  static float supply(int c, float top = 100) { return volts(c) * ((top + 8.2f) / 8.2f); }
  static float ntc(int c) { float v = volts(c); if (v > 3.2f) return 99; float r = 10 * fmaxf(v, .01f) / (3.3f - v); return 1 / (1 / 298.15f + logf(r / 10) / 3950) - 273.15f; }        // a sensor that is not there counts as too hot
  bool read(ndmf::Pins& p) { irqOff(); for (int i = 0; i < 3; i++) p.pulses[i] = pulses[i]; irqOn(); p.highDry = in(I4); p.safety = in(I6); p.reset = in(I7); p.wand = in(I8); p.press = in(U1); p.osFine = !in(OS_FINE); p.dogs = 4 | !in(WD_A) | !in(WD_B) << 1; reset_ = p.reset;
    // tray sensor: power for 20 ms four times a second, so its contacts do not wear away. OS-1 looks at the same wire meanwhile
    uint32_t t = ms(); if (t - leakAt >= 250) { leakAt = t; high(LS_EXC, feeling = true); } else if (feeling && t - leakAt >= 20) { dry = ndmb::loopDry(volts(A_I5)); high(LS_EXC, feeling = false); } p.trayDry = dry;
    p.busV = supply(A_U5, 90.9f); p.boxC = ntc(A_U6); p.roomC = ntc(A_U7); return sees; }
  // 24 outputs go out through three memories, and what their driver chips report comes back through two more at the same time. A chip that reports a fault three times running takes everything off until somebody presses Reset
  bool write(const bool* q) { uint32_t w = 0, back = 0; for (int i = 0; i < 24; i++) w |= (uint32_t)q[WAY[i]] << i; if (fault) w &= 0xFu << 18;          // the lamps and the horn may stay
    for (int i = 23; i >= 0; i--) { high(SR_OUT, w >> i & 1); back = back << 1 | in(SR_IN); high(SR_CLK, true); waitUs(1); high(SR_CLK, false); waitUs(1); } high(SR_LATCH, false); waitUs(1); high(SR_LATCH, true); high(OUT_OFF, false); high(HEARTBEAT, q[ndmf::Q_BEAT] && !fault); high(LED_RUN, q[ndmf::Q_BEAT]);
    // the first 16 of the 24 are the two memories: chip 1 sends its input 7 first
    uint32_t in16 = back >> 8 & 0xFFFF; bool valves = supply(A_F8) > 18; if (reset_) fault = 0; for (int i = 0; i < 12; i++) { bool bad = i < 8 ? !(in16 >> (8 + i) & 1) && valves : !(in16 >> (i - 8) & 1) && (i > 9 || valves); low[i] = bad ? low[i] + 1 : 0; if (low[i] >= 3) fault |= 1u << i; }
    return !fault; }
  void send(int port, const uint8_t* b, int n) { uint8_t x[64]; LINES[port]->bytes(x, 64); LINES[port]->send(b, n); } int receive(int port, uint8_t* b, int most) { return LINES[port]->bytes(b, most); }
  void osSend(const uint8_t* b, int n) { os.send(b, n); } int osReceive(uint8_t* b, int most) { return os.message(b, most); }
  bool read(uint32_t at, void* to, int n) { return flash.read(at, to, n); } bool write(uint32_t at, const void* from, int n) { return flash.write(at, from, n); } bool erase(uint32_t at) { return flash.erase(at); }
};
static Hw hw; static ndmf::Machine<Hw> machine(hw, ndmf::THREE_LINES); static char textOut[6144];
// into the chip's own loader, for a new program. Only while the machine rests, and with every output off. The loader takes only signed programs once the owner's key is burned in
static void toLoader() { high(OUT_OFF, true); high(HEARTBEAT, false); irqOff(); uint32_t p = *(volatile uint16_t*)(uintptr_t)0x16; typedef void* (*Look)(uint32_t, uint32_t); typedef int (*Reboot)(uint32_t, uint32_t, uint32_t, uint32_t); Reboot r = (Reboot)((Look)(uintptr_t)p)('R' | 'B' << 8, 4); if (r) r(0x0102, 10, 0, 0); for (;;) {} }
int main() {
  bool dog = byWatchdog(); watchdog(); hw.begin(); machine.begin(dog); usb.begin(); uint32_t told = 0; char l[48]; int n = 0;
  for (;;) { machine.poll(); usb.poll(); alive();
    uint8_t b[64]; int m = usb.take(b); for (int i = 0; i < m; i++) { char c = (char)b[i]; if (c == '\n' || c == '\r') { if (n > 0 && n < 47) { l[n] = 0; machine.command(l); } n = 0; } else if (n < 47) l[n++] = c; }           // a line that is too long is thrown away as a whole
    if (usb.loader) { usb.loader = false; if (machine.resting() && (machine.c.st == ndm3::IDLE || machine.c.st == ndm3::PARK || machine.c.st == ndm3::HOLD)) toLoader(); }
    if (usb.busy() || !usb.open()) continue; if (machine.pageWaits) { ndmf::Text t(textOut, sizeof textOut); machine.page(t); if (!t.full) usb.send(textOut, t.n); } else if (hw.ms() - told >= 500) { told = hw.ms(); ndmf::Text t(textOut, sizeof textOut); machine.status(t); if (!t.full) usb.send(textOut, t.n); } } }
