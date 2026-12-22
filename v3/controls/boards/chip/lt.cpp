// Boards LT and LT-W, the level strips: joins class Strip (../boards.h) to the pins of its STM32C011 and to the sensing chip FDC1004. Address 20 to 23 by two solder bridges: none 20 (tank A), first 21 (B), second 22 (C), both 23 (water tank, short strip).
#include "chip.h"
using namespace chip;
static ndmb::Strip board; static const uint8_t LED = PB(6); static Keep<ndmb::StripCal> keep; static ndmb::StripCal old; static bool same(const ndmb::StripCal& a, const ndmb::StripCal& b) { return a.air0 == b.air0 && a.liquid0 == b.liquid0 && a.level0 == b.level0 && a.pfPerMm == b.pfPerMm && a.ok == b.ok; }
// ---- the two-wire line to the sensing chip, 100 kHz
static bool i2cWait(uint32_t bit) { uint32_t t = us(); for (;;) { uint32_t s = REG(I2C1 + I2C_ISR); if (s & 1u << 4) return false; if (s & bit) return true; if (us() - t > 2000) return false; } }
static void i2cBegin() { REG(RCC + RCC_APBENR1) |= 1u << 21; REG(I2C1 + I2C_CR1) = 0; (void)REG(I2C1 + I2C_CR1); REG(I2C1 + I2C_TIMINGR) = 0xB0420F13; REG(I2C1 + I2C_CR1) = 1; }
static bool i2cEnd(bool ok) { if (!ok) { REG(I2C1 + I2C_CR2) = 1u << 14; } uint32_t t = us(); while (!(REG(I2C1 + I2C_ISR) & 1u << 5) && us() - t < 500) {} REG(I2C1 + I2C_ICR) = 0x3F38; if (!ok) i2cBegin(); return ok; }
static const uint32_t FDC = 0x50 << 1;
static bool put(uint8_t reg, uint16_t v) { const uint8_t b[3] = {reg, (uint8_t)(v >> 8), (uint8_t)v}; REG(I2C1 + I2C_CR2) = FDC | 3u << 16 | 1u << 25 | 1u << 13; for (int i = 0; i < 3; i++) { if (!i2cWait(2)) return i2cEnd(false); REG(I2C1 + I2C_TXDR) = b[i]; } return i2cEnd(i2cWait(1u << 5)); }
static bool fetch(uint8_t reg, uint16_t& v) { REG(I2C1 + I2C_CR2) = FDC | 1u << 16 | 1u << 13; if (!i2cWait(2)) return i2cEnd(false); REG(I2C1 + I2C_TXDR) = reg; if (!i2cWait(1u << 6)) return i2cEnd(false);
  REG(I2C1 + I2C_CR2) = FDC | 1u << 10 | 2u << 16 | 1u << 25 | 1u << 13; v = 0; for (int i = 0; i < 2; i++) { if (!i2cWait(4)) return i2cEnd(false); v = (uint16_t)(v << 8 | (REG(I2C1 + I2C_RXDR) & 255)); } return i2cEnd(i2cWait(1u << 5)); }
// ---- the sensing chip: three plates in turn, 100 looks a second. It sees 15 pF either way; a plate with more gets part of it taken off inside the chip, in steps of 3.125 pF
static uint8_t less[3] = {0, 0, 0}; static int plate = 0, tries = 0; static bool asked = false, chipOk = false; static float sum[3], done[3]; static int count = 0;
static bool ask(int p) { return put(0x08 + p, (uint16_t)(p << 13 | (less[p] ? 4 : 7) << 10 | less[p] << 5)) && put(0x0C, (uint16_t)(1 << 10 | 0x80 >> p)); }
static bool sense() { uint16_t s, hi, lo; if (!chipOk) { if (!fetch(0xFF, s) || s != 0x1004) return false; chipOk = true; asked = false; plate = 0; count = 0; memset(sum, 0, sizeof sum); }
  if (!asked) { asked = ask(plate); tries = 0; if (!asked) chipOk = false; return false; } if (!fetch(0x0C, s)) { chipOk = asked = false; return false; } if (!(s & 8 >> plate)) { if (++tries > 30) chipOk = asked = false; return false; }
  if (!fetch(plate * 2, hi) || !fetch(plate * 2 + 1, lo)) { chipOk = asked = false; return false; } asked = false; float pf = (int32_t)((uint32_t)hi << 16 | lo) / 134217728.f;   // 24 bits, 2^19 for one pF, shifted 8 to the left
  if (pf > 13 && less[plate] < 31) { less[plate]++; return false; } if (pf < 8 && less[plate]) { less[plate]--; return false; }
  sum[plate] += pf + less[plate] * 3.125f; if (++plate < 3) return false; plate = 0; if (++count < 5) return false; for (int i = 0; i < 3; i++) { done[i] = sum[i] / count; sum[i] = 0; } count = 0; return true; }   // about five results a second
int main() {
  watchdog(300); output(LED); input(PC(14), true); input(PC(15), true); special(PA(2), 1); special(PA(3), 1); special(PA(1), 1); line2.begin(LINE_BAUD, true); REG(RCC + RCC_APBENR2) |= 1; (void)REG(RCC + RCC_APBENR2); REG(SYSCFG) |= 3u << 3; special(PA(9), 6, true); special(PA(10), 6, true); i2cBegin(); waitUs(1000);
  uint8_t adr = 20 + !in(PC(14)) + 2 * !in(PC(15)); board.cal.span = adr == 23 ? 160 : 260; ndmb::StripCal c; if (keep.load(c)) { c.span = board.cal.span; board.cal = c; } old = board.cal; uint32_t last = ms(), look = last, heardAt = 0, saved = 0; bool heard = false;
  for (;;) {
    ndmb::Frame q, a; if (line2.get(q) && board.serve(q, adr, a)) { line2.send(a); heard = true; heardAt = ms(); }
    uint32_t t = ms(); if (t == last) continue; board.tick((t - last) * .001f); last = t;
    if (t - look >= 5) { look = t; if (sense()) board.reading(done[0], done[1], done[2]); }
    if (!same(board.cal, old) && !line2.busy() && t - saved > 1000) { saved = t; old = board.cal; keep.save(old); }
    if (t - heardAt > 8000) heard = false; high(LED, blink(t, heard)); alive(); } }
