// What all our boards need from their chip (STM32C011 or STM32C031, 48 MHz): clock, pins, data lines, voltages, memory for calibration, watchdog. Nothing is decided in here; that is in ../boards.h and ../boards2.h.
// Tested on a simulated chip only, never on a real one. See README.md in this folder.
#pragma once
#include "stm32c0.h"
#include "../boards.h"
#ifndef LINE_BAUD
#define LINE_BAUD 38400                                                                      // prototype: one line for boards, probes and kits. Production, with a line of its own: 115200
#endif
extern "C" int main();
namespace chip {
using ndmb::Frame;
static const uint32_t HZ = 48000000;
inline void irqOff() { __asm volatile("cpsid i" ::: "memory"); } inline void irqOn() { __asm volatile("cpsie i" ::: "memory"); }
extern volatile uint32_t msCount;                                                           // counted by the SysTick interrupt in start.cpp
inline uint32_t ms() { return msCount; }
// microseconds since the start, wraps after 71 minutes; only differences are used
inline uint32_t us() { uint32_t m, v; do { m = msCount; v = REG(SYSTICK + 8); if (REG(0xE000ED04) & 1u << 26) { v = REG(SYSTICK + 8); m++; } } while (m - msCount > 1); return m * 1000 + (47999 - v) / 48; }   // inside another interrupt the new millisecond may still wait to be counted
inline void waitUs(uint32_t n) { uint32_t t = us(); while (us() - t < n) {} }
// ------------------------------------------------------------------ pins. PA(3) is pin 3 of port A
constexpr uint8_t PA(int n) { return n; } constexpr uint8_t PB(int n) { return 16 + n; } constexpr uint8_t PC(int n) { return 32 + n; } constexpr uint8_t PD(int n) { return 48 + n; } constexpr uint8_t PF(int n) { return 80 + n; }
inline uint32_t port(uint8_t p) { return GPIO + 0x400u * (p >> 4); }
inline void field(uint32_t reg, int at, uint32_t mask, uint32_t v) { REG(reg) = (REG(reg) & ~(mask << at)) | v << at; }
inline void high(uint8_t p, bool on) { REG(port(p) + GPIO_BSRR) = 1u << ((p & 15) + (on ? 0 : 16)); }
inline bool in(uint8_t p) { return REG(port(p) + GPIO_IDR) >> (p & 15) & 1; }
inline void output(uint8_t p, bool on = false) { high(p, on); field(port(p) + GPIO_MODER, (p & 15) * 2, 3, 1); }
inline void input(uint8_t p, bool pullUp = false) { field(port(p) + GPIO_PUPDR, (p & 15) * 2, 3, pullUp); field(port(p) + GPIO_MODER, (p & 15) * 2, 3, 0); }
inline void analog(uint8_t p) { field(port(p) + GPIO_MODER, (p & 15) * 2, 3, 3); }
inline void special(uint8_t p, int af, bool openDrain = false) { int n = p & 15; field(port(p) + GPIO_AFR + (n >> 3) * 4, (n & 7) * 4, 15, af); field(port(p) + GPIO_OTYPER, n, 1, openDrain); field(port(p) + GPIO_OSPEEDR, n * 2, 3, 1); field(port(p) + GPIO_MODER, n * 2, 3, 2); }
// ------------------------------------------------------------------ start
inline void begin() {
  field(FLASHR + FLASH_ACR, 0, 7, 1); while ((REG(FLASHR + FLASH_ACR) & 7) != 1) {} REG(FLASHR + FLASH_ACR) |= 3 << 8;      // one wait state above 24 MHz, then the full 48 MHz
  field(RCC + RCC_CR, 11, 7, 0);
  REG(SYSTICK + 4) = 47999; REG(SYSTICK + 8) = 0; REG(SYSTICK) = 7; REG(RCC + RCC_GPIOENR) = 0x2F; (void)REG(RCC + RCC_GPIOENR); irqOn(); }
// the chip's own watchdog, with a clock of its own (about 32 kHz, 28 to 37): a program that hangs is started again, and all outputs rest meanwhile
inline void watchdog(uint32_t t) { REG(IWDG + WD_KR) = 0xCCCC; REG(IWDG + WD_KR) = 0x5555; REG(IWDG + WD_PR) = 2; REG(IWDG + WD_RLR) = t * 2; uint32_t w = us(); while (REG(IWDG + WD_SR) & 3 && us() - w < 20000) {} REG(IWDG + WD_KR) = 0xAAAA; }   // PR 2: divided by 16, so two counts in a millisecond
inline void alive() { REG(IWDG + WD_KR) = 0xAAAA; }
// ------------------------------------------------------------------ a data line with the driver switched by the chip itself. Bytes are taken by the interrupt, so nothing is lost while the program calculates
class Line {
 public:
  Line(uint32_t base, int irq) : u(base), irq_(irq) {}
  void begin(uint32_t baud, bool driver) { if (u == USART1) REG(RCC + RCC_APBENR2) |= 1u << 14; else REG(RCC + RCC_APBENR1) |= 1u << 17; REG(u + US_CR1) = 0; REG(u + US_BRR) = (HZ + baud / 2) / baud; gap = 38500000u / baud; if (baud > 19200 && gap < 750) gap = 750;   // 3.5 characters of silence end a message
    REG(u + US_CR3) = (driver ? 1u << 14 : 0) | 1u << 12; REG(u + US_CR1) = (driver ? 16u << 16 | 16u << 21 : 0) | 1u << 5 | 1u << 3 | 1u << 2 | 1; REG(NVIC) = 1u << irq_; }
  bool get(Frame& f) { uint32_t l = last; if (!n || us() - l < gap || l != last) return false; irqOff(); int m = n; bool ok = !bad; f = Frame(); for (int i = 0; i < m && i < 64; i++) f.b[i] = rx[i]; f.n = m; n = 0; bad = false; irqOn(); return ok && m <= 64; }
  int bytes(uint8_t* b, int most) { irqOff(); int m = n; if (m > most) m = most; for (int i = 0; i < m; i++) b[i] = rx[i]; n = 0; bad = false; irqOn(); return m; }   // for a line where the board asks: whatever has come so far
  void forget() { irqOff(); n = 0; bad = false; irqOn(); }
  bool busy() const { return tn != 0; }
  void send(const Frame& f) { if (tn) return; for (int i = 0; i < f.n; i++) tx[i] = f.b[i]; ti = 0; tn = f.n; irqOff(); REG(u + US_ICR) = 1u << 6; REG(u + US_CR1) |= 1u << 7; irqOn(); }
  void interrupt() { uint32_t s = REG(u + US_ISR); if (s & 7) { REG(u + US_ICR) = 7; if (!tn) bad = true; } if (s & 1u << 5) { uint8_t c = (uint8_t)REG(u + US_RDR); if (!tn) { if (n < 64) rx[n] = c; if (n < 65) n = n + 1; last = us(); } }   // whatever comes in while this board speaks is its own echo or noise
    uint32_t c1 = REG(u + US_CR1); if (c1 & 1u << 7 && s & 1u << 7) { REG(u + US_TDR) = tx[ti]; ti = ti + 1; if (ti >= tn) REG(u + US_CR1) = (c1 & ~(1u << 7)) | 1u << 6; } else if (c1 & 1u << 6 && s & 1u << 6) { REG(u + US_CR1) = c1 & ~(1u << 6); tn = 0; } }
 private:
  uint32_t u, gap = 1000; int irq_; volatile uint32_t last = 0; volatile int n = 0, tn = 0, ti = 0; volatile bool bad = false; volatile uint8_t rx[64], tx[64];
};
extern Line line1, line2;                                                                    // USART1 and USART2
// ------------------------------------------------------------------ voltages at the pins, 0 to 3.3 V
inline bool adcWait(uint32_t reg, uint32_t mask, uint32_t v) { uint32_t t = us(); while ((REG(ADC1 + reg) & mask) != v) if (us() - t > 500) return false; return true; }
inline bool adcBegin() { REG(RCC + RCC_APBENR2) |= 1u << 20; REG(ADC1 + ADC_CR) = 1u << 28; waitUs(30); REG(ADC1 + ADC_CFGR2) = 1u << 30; REG(ADC1 + ADC_CR) = 1u << 28 | 1u << 31; if (!adcWait(ADC_CR, 1u << 31, 0)) return false; waitUs(2);
  REG(ADC1 + ADC_SMPR) = 5; REG(ADC1 + ADC_CFGR1) = 1u << 12; REG(ADC1 + ADC_ISR) = 1; REG(ADC1 + ADC_CR) |= 1; return adcWait(ADC_ISR, 1, 1); }      // 39.5 cycles at 24 MHz for one look, about 2.2 us in all
static bool adcMissed = false;                                                               // set when a reading did not come. A 0 alone could not be told from a real 0 V
inline uint16_t adc(int channel) { if (REG(ADC1 + ADC_CHSELR) != 1u << channel) { REG(ADC1 + ADC_ISR) = 1u << 13; REG(ADC1 + ADC_CHSELR) = 1u << channel; if (!adcWait(ADC_ISR, 1u << 13, 1u << 13)) { adcMissed = true; return 0; } } REG(ADC1 + ADC_ISR) = 4; REG(ADC1 + ADC_CR) |= 4; if (!adcWait(ADC_ISR, 4, 4)) { adcMissed = true; return 0; } return (uint16_t)REG(ADC1 + ADC_DR); }
inline float volts(int channel) { return adc(channel) * (3.3f / 4095); }
inline float supply(int channel) { return volts(channel) * (108.2f / 8.2f); }                 // through 100k and 8.2k
// ------------------------------------------------------------------ calibration that survives a power cut: the last two pages of the chip's own memory, written in turn. The older copy stays until the new one is complete
template <class T> class Keep {
 public:
  bool load(T& x) { Rec a[2]; bool ok[2]; for (int i = 0; i < 2; i++) { memcpy(&a[i], (const void*)(uintptr_t)page(i), sizeof(Rec)); ok[i] = a[i].magic == MAGIC && a[i].crc == sum(a[i]); } if (!ok[0] && !ok[1]) return false; at = ok[0] && ok[1] ? (int32_t)(a[1].seq - a[0].seq) > 0 : ok[1]; seq = a[at].seq; x = a[at].x; return true; }
  bool save(const T& x) { Rec r; memset(&r, 0, sizeof r); r.magic = MAGIC; r.seq = ++seq; r.x = x; r.crc = sum(r); at ^= 1; if (!erase(page(at))) return false; uint32_t w[SIZE / 4]; memset(w, 0xFF, sizeof w); memcpy(w, &r, sizeof r); bool ok = true; for (int i = 0; i < SIZE / 8 && ok; i++) ok = write(page(at) + i * 8, w[i * 2], w[i * 2 + 1]); return ok && !memcmp((const void*)(uintptr_t)page(at), &r, sizeof r); }
 private:
  struct Rec { uint32_t magic, seq; T x; uint32_t crc; }; static const uint32_t MAGIC = 0x4E444D33; static const int SIZE = (sizeof(Rec) + 7) & ~7; int at = 1; uint32_t seq = 0;
  static uint32_t page(int i) { return 0x08007000 + 2048 * i; } static uint32_t sum(const Rec& r) { uint32_t h = 2166136261u; const uint8_t* p = (const uint8_t*)&r; for (unsigned i = 0; i < sizeof(Rec) - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
  static bool idle() { uint32_t t = us(); while (REG(FLASHR + FLASH_SR) & (1u << 16 | 1u << 18)) if (us() - t > 60000) return false; return true; }
  static void unlock() { if (REG(FLASHR + FLASH_CR) & 1u << 31) { REG(FLASHR + FLASH_KEYR) = 0x45670123; REG(FLASHR + FLASH_KEYR) = 0xCDEF89AB; } REG(FLASHR + FLASH_SR) = 0xC3FA; }
  static bool done(bool ok) { REG(FLASHR + FLASH_CR) = 1u << 31; return ok && !(REG(FLASHR + FLASH_SR) & 0xC3FA); }
  static bool erase(uint32_t a) { if (!idle()) return false; unlock(); alive(); REG(FLASHR + FLASH_CR) = 2 | (a >> 11 & 15) << 3; REG(FLASHR + FLASH_CR) |= 1u << 16; bool ok = idle(); alive(); return done(ok); }   // the chip stands still for up to 40 ms: the controller asks once more
  static bool write(uint32_t a, uint32_t lo, uint32_t hi) { if (!idle()) return false; unlock(); REG(FLASHR + FLASH_CR) = 1; irqOff(); REG(a) = lo; REG(a + 4) = hi; irqOn(); return done(idle()); }
};
// pulses of a flow meter on pin 0 of port A or B. Closer than 0.9 ms counts as interference
extern volatile uint32_t pulseCount;
inline void countPulses(int portNr) { field(EXTI + EXTI_EXTICR1, 0, 255, portNr); REG(EXTI + EXTI_FTSR1) |= 1; REG(EXTI + EXTI_FPR1) = 1; REG(EXTI + EXTI_IMR1) |= 1; REG(NVIC) = 1u << IRQ_EXTI0_1; }
// a light that shows the program lives: slow blink when the controller talks to the board, fast when it does not
inline bool blink(uint32_t t, bool heard) { return heard ? t / 500 & 1 : t / 100 & 1; }
}  // namespace chip
