// What the main controller's program needs from its chip, an RP2350B at 150 MHz: clocks, pins, four data lines, voltages, clock chip, memory chip, watchdog. Nothing is decided in here.
// The whole program runs from the chip's own memory, because the diary's memory chip hangs on the same wires as the one the program is loaded from.
// Tested on a simulated chip only, never on a real one. See README.md in this folder.
#pragma once
#include <string.h>
#include "rp2350.h"
extern "C" int main();
namespace plc {
inline void irqOff() { __asm volatile("cpsid i" ::: "memory"); } inline void irqOn() { __asm volatile("cpsie i" ::: "memory"); }
inline uint32_t us() { return REG(TIMER0 + TIMER_TIMERAWL); }
inline uint64_t us64() { uint32_t h, l; do { h = REG(TIMER0 + TIMER_TIMERAWH); l = REG(TIMER0 + TIMER_TIMERAWL); } while (h != REG(TIMER0 + TIMER_TIMERAWH)); return (uint64_t)h << 32 | l; }
inline void waitUs(uint32_t n) { uint32_t t = us(); while (us() - t < n) {} }
inline bool waitFor(uint32_t reg, uint32_t mask, uint32_t v, uint32_t most) { uint32_t t = us(); while ((REG(reg) & mask) != v) if (us() - t > most) return false; return true; }
// ------------------------------------------------------------------ watchdog: a program that hangs starts again after 0.3 s. The outputs rest from that moment, because their enable line falls back
inline void alive() { REG(WATCHDOG + WATCHDOG_LOAD) = 300000; }
inline void watchdog() { REG(PSM + PSM_WDSEL) = 0x01FFFFFF & ~(1u << 2 | 1u << 3); REG(WATCHDOG + CLR + WATCHDOG_CTRL) = 1u << 30; alive(); REG(WATCHDOG + SET + WATCHDOG_CTRL) = 1u << 30; }   // everything starts again but the two oscillators
inline bool byWatchdog() { return REG(WATCHDOG + WATCHDOG_REASON) & 3; }
// ------------------------------------------------------------------ pins
enum { F_XIP_CS1 = 9, F_I2C = 3, F_SIO = 5, F_PIO0 = 6, F_PIO1 = 7, F_NONE = 31 };
inline void pad(int p, uint32_t v) { REG(PADS_BANK0 + PADS_GPIO0 + 4 * p) = v; }             // bit 1 clean edges, 3 pull-up, 4 to 5 strength, 6 input on, 7 output off, 8 cut off
inline void function(int p, int f) { REG(IO_BANK0 + 8 * p + 4) = f; }
inline void high(int p, bool on) { REG(SIO + (p < 32 ? (on ? SIO_GPIO_OUT_SET : SIO_GPIO_OUT_CLR) : (on ? SIO_GPIO_HI_OUT_SET : SIO_GPIO_HI_OUT_CLR))) = 1u << (p & 31); }
inline bool in(int p) { return REG(SIO + (p < 32 ? SIO_GPIO_IN : SIO_GPIO_HI_IN)) >> (p & 31) & 1; }
inline void output(int p, bool on = false) { high(p, on); REG(SIO + (p < 32 ? SIO_GPIO_OE_SET : SIO_GPIO_HI_OE_SET)) = 1u << (p & 31); function(p, F_SIO); pad(p, 1u << 4 | 1u << 1 | 1u << 6); }
inline void strong(int p) { pad(p, 3u << 4 | 1u << 1 | 1u << 6); }                          // 12 mA in place of 4, for a pin that feeds lamps in light couplers
inline void input(int p, bool pullUp = false) { REG(SIO + (p < 32 ? SIO_GPIO_OE_CLR : SIO_GPIO_HI_OE_CLR)) = 1u << (p & 31); function(p, F_SIO); pad(p, 1u << 6 | 1u << 1 | 1u << 7 | (pullUp ? 1u << 3 : 0)); }
inline void special(int p, int f, bool pullUp = false) { function(p, f); pad(p, 1u << 6 | 1u << 4 | 1u << 1 | (pullUp ? 1u << 3 : 0)); }
inline void analog(int p) { function(p, F_NONE); pad(p, 1u << 7); }
// ------------------------------------------------------------------ start: 12 MHz crystal, 150 MHz for the processor, 48 MHz for USB and the voltages, 1 MHz for the time
inline void unreset(uint32_t m) { REG(RESETS + CLR + RESETS_RESET) = m; while ((REG(RESETS + RESETS_RESET_DONE) & m) != m) {} }
inline void pll(uint32_t b, uint32_t bit, int mul, int d1, int d2) { REG(RESETS + SET + RESETS_RESET) = bit; unreset(bit); REG(b + PLL_CS) = 1; REG(b + PLL_FBDIV_INT) = mul; REG(b + CLR + PLL_PWR) = 1u << 0 | 1u << 5; while (!(REG(b + PLL_CS) >> 31)) {} REG(b + PLL_PRIM) = d1 << 16 | d2 << 12; REG(b + CLR + PLL_PWR) = 1u << 3; }
inline void begin() {
  REG(CPACR) |= 15u << 20; __asm volatile("dsb\nisb");                                       // the floating point unit
  REG(CLOCKS + CLR + CLOCKS_CLK_SYS_CTRL) = 1; while (REG(CLOCKS + CLOCKS_CLK_SYS_SELECTED) != 1) {} REG(CLOCKS + CLR + CLOCKS_CLK_REF_CTRL) = 3; while (REG(CLOCKS + CLOCKS_CLK_REF_SELECTED) != 1) {}      // the chip's own slow clock while the others are set
  REG(XOSC + XOSC_STARTUP) = 375; REG(XOSC + XOSC_CTRL) = 0xFABAA0; while (!(REG(XOSC + XOSC_STATUS) >> 31)) {}                                                                                                     // 8 ms for the crystal to swing
  pll(PLL_SYS, R_PLL_SYS, 125, 5, 2); pll(PLL_USB, R_PLL_USB, 100, 5, 5);
  REG(CLOCKS + CLOCKS_CLK_REF_CTRL) = 2; while (REG(CLOCKS + CLOCKS_CLK_REF_SELECTED) != 1u << 2) {} REG(CLOCKS + CLOCKS_CLK_REF_DIV) = 1u << 16; REG(CLOCKS + CLOCKS_CLK_SYS_DIV) = 1u << 16; REG(CLOCKS + CLOCKS_CLK_SYS_CTRL) = 0; REG(CLOCKS + CLOCKS_CLK_SYS_CTRL) = 1; while (REG(CLOCKS + CLOCKS_CLK_SYS_SELECTED) != 1u << 1) {}
  REG(CLOCKS + CLOCKS_CLK_USB_DIV) = 1u << 16; REG(CLOCKS + CLOCKS_CLK_USB_CTRL) = 1u << 11; REG(CLOCKS + CLOCKS_CLK_ADC_DIV) = 1u << 16; REG(CLOCKS + CLOCKS_CLK_ADC_CTRL) = 1u << 11;
  REG(TICKS + TICKS_TIMER0_CYCLES) = 12; REG(TICKS + TICKS_TIMER0_CTRL) = 1; REG(TICKS + TICKS_WATCHDOG_CYCLES) = 12; REG(TICKS + TICKS_WATCHDOG_CTRL) = 1;
  const uint32_t all = R_ADC | R_I2C0 | R_PIO0 | R_PIO1 | R_USB; REG(RESETS + SET + RESETS_RESET) = all; unreset(all | R_IO | R_PADS | R_TIMER0); irqOn(); }
// ------------------------------------------------------------------ data lines. The chip has two serial ports and the board needs four, so small programs for its input and output machines do it: PIO0 sends, PIO1 listens, one machine each for a line
// sending: the driver goes on, a pause, then start bit, 8 bits, stop bit for each byte, and the driver goes off after the last. One bit takes 8 steps
static const uint16_t SEND[] = {0x80A0, 0xB742, 0xF600, 0xF027, 0x7001, 0x1644, 0xF701, 0xB045, 0x1280, 0x90A0, 0x1002};
static const uint16_t LISTEN[] = {0x2020, 0xEA27, 0x4001, 0x0642, 0x00C7, 0x20A0, 0x0000, 0x8000};
class Line {
 public:
  Line(int n, int tx, int rx, int de) : k(n), tx_(tx), rx_(rx), de_(de) {}
  static void load() { for (int i = 0; i < 11; i++) REG(PIO0 + PIO_INSTR_MEM0 + 4 * i) = SEND[i]; for (int i = 0; i < 8; i++) REG(PIO1 + PIO_INSTR_MEM0 + 4 * i) = LISTEN[i]; }
  void begin(uint32_t baud, bool driver) { uint32_t div = (uint32_t)((150000000ull * 256 / 8 + baud / 2) / baud) << 8, s = sm(PIO0), l = sm(PIO1); gap = 38500000u / baud;
    REG(s + PIO_SM_CLKDIV) = div; REG(s + PIO_SM_EXECCTRL) = 1 | 10u << 12; REG(s + PIO_SM_SHIFTCTRL) = 1u << 30 | 1u << 19 | 1u << 18; REG(s + PIO_SM_PINCTRL) = tx_ | tx_ << 5 | de_ << 10 | 1u << 20 | 1u << 26 | 1u << 29;       // 1: the empty queue is what "status" reports
    REG(s + PIO_SM_INSTR) = 0xE001;                                                           // the wire rests high, and the driver stays off
    // directions are set through the same machine: first the wire, then the driver pin
    REG(s + PIO_SM_INSTR) = 0xE081; if (driver) { uint32_t p = REG(s + PIO_SM_PINCTRL); REG(s + PIO_SM_PINCTRL) = (p & ~(31u << 5)) | de_ << 5; REG(s + PIO_SM_INSTR) = 0xE000; REG(s + PIO_SM_INSTR) = 0xE081; REG(s + PIO_SM_PINCTRL) = p; special(de_, F_PIO0); }
    special(tx_, F_PIO0); special(rx_, F_PIO1, true); REG(s + PIO_SM_INSTR) = 0;
    REG(l + PIO_SM_CLKDIV) = div; REG(l + PIO_SM_EXECCTRL) = (uint32_t)rx_ << 24 | 7u << 12; REG(l + PIO_SM_SHIFTCTRL) = 1u << 31 | 1u << 19 | 1u << 18; REG(l + PIO_SM_PINCTRL) = (uint32_t)rx_ << 15; REG(l + PIO_SM_INSTR) = 0;
    has = driver; REG(PIO0 + SET + PIO_CTRL) = 1u << k | 1u << (4 + k) | 1u << (8 + k); REG(PIO1 + SET + PIO_CTRL) = 1u << k | 1u << (4 + k) | 1u << (8 + k); REG(PIO1 + SET + PIO_IRQ0_INTE) = 1u << k; REG(NVIC) = 1u << IRQ_PIO0 | 1u << IRQ_PIO1; }
  void send(const uint8_t* b, int m) { if (busy()) return; irqOff(); n = 0; for (int i = 0; i < m && i < 64; i++) tx[i] = b[i]; ti = 0; tn = m < 64 ? m : 64; irqOn(); REG(PIO0 + SET + PIO_IRQ0_INTE) = 1u << (4 + k); }
  bool busy() const { return ti < tn; }
  int bytes(uint8_t* b, int most) { irqOff(); int m = n; if (m > most) m = most; for (int i = 0; i < m; i++) b[i] = rx[i]; n = 0; irqOn(); return m; }
  int message(uint8_t* b, int most) { uint32_t l = last; if (!n || us() - l < gap || l != last) return 0; int all = n, m = bytes(b, most); return all > most ? 0 : m; }   // only a whole one, ended by silence
  void sending() { while (ti < tn && !(REG(PIO0 + PIO_FSTAT) >> (16 + k) & 1)) { REG(PIO0 + PIO_TXF0 + 4 * k) = tx[ti]; ti = ti + 1; } if (ti >= tn) REG(PIO0 + CLR + PIO_IRQ0_INTE) = 1u << (4 + k); }
  void hearing() { while (!(REG(PIO1 + PIO_FSTAT) >> (8 + k) & 1)) { uint8_t c = (uint8_t)(REG(PIO1 + PIO_RXF0 + 4 * k) >> 24); if (has && in(de_)) continue; if (n < 64) { rx[n] = c; n = n + 1; } last = us(); } }   // what comes while this side speaks is noise
 private:
  uint32_t sm(uint32_t pio) const { return pio + PIO_SM0 + 24 * k; } int k, tx_, rx_, de_; uint32_t gap = 1000; bool has = false; volatile uint32_t last = 0; volatile int n = 0, ti = 0, tn = 0; volatile uint8_t rx[64], tx[64];
};
// ------------------------------------------------------------------ voltages at pins 40 to 47, 0 to 3.3 V
inline bool adcBegin() { REG(ADC + ADC_CS) = 1; return waitFor(ADC + ADC_CS, 1u << 8, 1u << 8, 1000); }
inline float volts(int channel) { REG(ADC + ADC_CS) = 1 | (uint32_t)channel << 12; REG(ADC + SET + ADC_CS) = 1u << 2; if (!waitFor(ADC + ADC_CS, 1u << 8, 1u << 8, 100)) return 0; return (REG(ADC + ADC_RESULT) & 4095) * (3.3f / 4095); }
// ------------------------------------------------------------------ clock chip RV-3028 at address 0x52, on two wires
class Wires {
 public:
  void begin() { special(8, F_I2C, true); special(9, F_I2C, true); REG(I2C0 + I2C_ENABLE) = 0; REG(I2C0 + I2C_CON) = 1 | 2 << 1 | 1 << 5 | 1 << 6 | 1 << 8; REG(I2C0 + I2C_FS_HCNT) = 600; REG(I2C0 + I2C_FS_LCNT) = 900; REG(I2C0 + I2C_FS_SPKLEN) = 8; REG(I2C0 + I2C_SDA_HOLD) = 45; REG(I2C0 + I2C_TAR) = 0x52; REG(I2C0 + I2C_ENABLE) = 1; }   // 100,000 bits a second
  bool write(uint8_t reg, const uint8_t* b, int n) { byte(reg); for (int i = 0; i < n; i++) byte(b[i] | (i == n - 1 ? 1u << 9 : 0)); return done(); }
  bool read(uint8_t reg, uint8_t* b, int n) { byte(reg); for (int i = 0; i < n; i++) { byte(1u << 8 | (i ? 0 : 1u << 10) | (i == n - 1 ? 1u << 9 : 0)); if (!waitFor(I2C0 + I2C_STATUS, 8, 8, 3000)) { done(); return false; } b[i] = (uint8_t)REG(I2C0 + I2C_DATA_CMD); } return done(); }
 private:
  static void byte(uint32_t v) { if (waitFor(I2C0 + I2C_STATUS, 2, 2, 3000)) REG(I2C0 + I2C_DATA_CMD) = v; }
  static bool done() { bool ok = waitFor(I2C0 + I2C_STATUS, 4 | 32, 4, 5000); if (REG(I2C0 + I2C_RAW_INTR) & 1u << 6) { (void)REG(I2C0 + I2C_TX_ABRT_CLR); ok = false; } return ok; }
};
class Clock {
 public:
  // the chip runs on its capacitor only if it is told to, and the capacitor is filled only if it is told to. Both are kept in its own memory, so this is written once in its life
  void begin() { w.begin(); uint8_t s = 0, c = 0; if (!w.read(0x0E, &s, 1) || !w.read(0x37, &c, 1)) return; if ((c & 0x7F) != MODE) { uint8_t v; bool k = set(0x0F, 1 << 3); v = (c & 0x80) | MODE; k = k && w.write(0x37, &v, 1) && set(0x27, 0) && set(0x27, 0x11); for (int i = 0; k && i < 50; i++) { alive(); waitUs(2000); if (w.read(0x0E, &v, 1) && !(v & 0x80)) break; } set(0x0F, 0); }
    if (s & 1) return;                                                                        // it lost its power: the time is worth nothing
    uint32_t a = 0, b = 1; for (int i = 0; i < 4 && a != b; i++) { a = b; if (!time(b)) return; } if (a == b && b > 1700000000u) { base = b; at = us64(); } }
  uint32_t now() const { return base ? base + (uint32_t)((us64() - at) / 1000000) : 0; }
  void set(uint32_t t) { base = t; at = us64(); uint8_t b[4] = {(uint8_t)t, (uint8_t)(t >> 8), (uint8_t)(t >> 16), (uint8_t)(t >> 24)}; if (w.write(0x1B, b, 4)) set(0x0E, 0); }
 private:
  static const uint8_t MODE = 1 << 5 | 3 << 2 | 0; Wires w; uint32_t base = 0; uint64_t at = 0;   // fill the capacitor through 3 kohm, change over when the supply falls below it
  bool set(uint8_t r, uint8_t v) { return w.write(r, &v, 1); } bool time(uint32_t& t) { uint8_t b[4]; if (!w.read(0x1B, b, 4)) return false; t = b[0] | b[1] << 8 | b[2] << 16 | (uint32_t)b[3] << 24; return true; }
};
// ------------------------------------------------------------------ memory chip W25Q128 for state and diary, 16 MB, on the second select line. One bit at a time at 25 MHz: slow, simple and fast enough
class Flash {
 public:
  bool ok = false;
  bool begin() { special(0, F_XIP_CS1); REG(QMI + QMI_DIRECT_CSR) = 6u << 22 | 1; if (!waitFor(QMI + QMI_DIRECT_CSR, 2, 0, 1000)) return false; select(true); cmd(0xAB); select(false); waitUs(5); select(true); cmd(0x9F); uint32_t id = 0; for (int i = 0; i < 3; i++) id = id << 8 | x(0); select(false); return ok = (id & 0xFFFF) == 0x4018; }   // 16 MB, whoever made it
  bool read(uint32_t at, void* to, int n) { if (!free()) return false; uint8_t* b = (uint8_t*)to; select(true); cmd(0x03, at); for (int i = 0; i < n; i++) b[i] = x(0); select(false); alive(); return true; }
  bool write(uint32_t at, const void* from, int n) { const uint8_t* b = (const uint8_t*)from; while (n > 0) { int m = 256 - (at & 255); if (m > n) m = n; if (!free() || !enable()) return false; select(true); cmd(0x02, at); for (int i = 0; i < m; i++) x(b[i]); select(false); at += m; b += m; n -= m; } return free(); }
  bool erase(uint32_t at) { if (!free() || !enable()) return false; select(true); cmd(0x20, at); select(false); return true; }        // it goes on by itself for up to 0.4 s. Whoever needs the chip next waits for it, the machine does not
 private:
  static void select(bool on) { waitFor(QMI + QMI_DIRECT_CSR, 2, 0, 100); REG(QMI + (on ? SET : CLR) + QMI_DIRECT_CSR) = 1u << 3; }
  static uint8_t x(uint8_t b) { REG(QMI + QMI_DIRECT_TX) = 1u << 19 | b; while (REG(QMI + QMI_DIRECT_CSR) >> 16 & 1) {} return (uint8_t)REG(QMI + QMI_DIRECT_RX); }
  static void cmd(uint8_t c) { x(c); } static void cmd(uint8_t c, uint32_t at) { x(c); x((uint8_t)(at >> 16)); x((uint8_t)(at >> 8)); x((uint8_t)at); }
  static uint8_t status() { select(true); cmd(0x05); uint8_t s = x(0); select(false); return s; }
  bool free() { if (!ok) return false; uint32_t t = us(); while (status() & 1) { alive(); if (us() - t > 500000) return false; } return true; } static bool enable() { select(true); cmd(0x06); select(false); return status() & 2; }
};
}  // namespace plc
