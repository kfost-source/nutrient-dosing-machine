// The USB socket to the screen computer: the chip looks like a serial port (class CDC-ACM), so the same screen program talks to it as to the bought controller. Asked in the main loop, no interrupt.
#pragma once
#include "chip.h"
namespace plc {
class Usb {
 public:
  bool loader = false;                                                                        // somebody opened the port at 1,200 baud and closed it: the usual way to ask for the chip's loader
  void begin() { for (int i = 0; i < 0x180 / 4; i++) ram(4 * i) = 0; REG(USB + USB_MUXING) = 1 | 1u << 3; REG(USB + USB_PWR) = 1u << 2 | 1u << 3; REG(USB + USB_MAIN_CTRL) = 1; REG(USB + USB_SIE_CTRL) = 1u << 29 | 1u << 16; }
  bool open() const { return set && dtr; }
  // one whole answer; false: the last one is still on its way
  bool send(const char* b, int n) { if (out < left) return false; text = b; left = n; out = 0; return true; } bool busy() const { return out < left; }
  int take(uint8_t* b) { if (!got) return 0; int m = got; for (int i = 0; i < m; i++) b[i] = in_[i]; got = 0; arm(OUT1, 64, outPid); outPid ^= 1; return m; }
  void poll() { uint32_t s = REG(USB + USB_SIE_STATUS);
    if (s & 1u << 19) { REG(USB + USB_SIE_STATUS) = 1u << 19; REG(USB + USB_BUFF_STATUS) = 0xFFFFFFFF; REG(USB + USB_ADDR_ENDP) = 0; set = dtr = false; got = 0; address = 0; reply = 0; stop(); }            // a first question may have come in behind the reset
    if (s & 1u << 17) { uint8_t q[8]; for (int i = 0; i < 8; i++) q[i] = byte(i); REG(USB + USB_SIE_STATUS) = 1u << 17; setup(q); }
    uint32_t b = REG(USB + USB_BUFF_STATUS); if (b) { REG(USB + USB_BUFF_STATUS) = b;
      if (b & 1) { if (address) { REG(USB + USB_ADDR_ENDP) = address; address = 0; } more(); }
      if (b & 2) { int n = ram(BUF + OUT0) & 1023; if (wants && n == 7) { rate = byte(0x100) | byte(0x101) << 8 | byte(0x102) << 16; wants = false; pid0 = 1; answer(0, 0, 0); } }
      if (b & 1u << 3 && set) { int n = ram(BUF + OUT1) & 1023; if (n > 64) n = 64; for (int i = 0; i < n; i++) in_[i] = byte(0x1C0 + i); got = n; if (!n) { arm(OUT1, 64, outPid); outPid ^= 1; } } }
    if (!open()) { out = left = 0; } else if (!(ram(BUF + IN1) & 1u << 10) && (out < left || tail)) { int n = left - out; if (n > 64) n = 64; for (int i = 0; i < n; i++) put(0x180 + i, (uint8_t)text[out + i]); out += n; tail = n == 64 && out >= left; arm(IN1, n, inPid, true); inPid ^= 1; } }   // an answer that fills its last packet needs an empty one behind it
 private:
  enum { BUF = 0x80, IN0 = 0, OUT0 = 4, IN1 = 8, OUT1 = 12, IN2 = 16 }; bool set = false, dtr = false, wants = false, tail = false; int got = 0, left = 0, out = 0; const char* text = 0; uint8_t in_[64], small[8]; uint32_t rate = 0; int outPid = 0, inPid = 0, pid0 = 1; uint8_t address = 0; const uint8_t* reply = 0; int rest = 0; bool last0 = false;
  static volatile uint32_t& ram(uint32_t a) { return REG(USB_DPRAM + a); } static uint8_t byte(uint32_t a) { return (uint8_t)(ram(a & ~3u) >> 8 * (a & 3)); } static void put(uint32_t a, uint8_t v) { *(volatile uint8_t*)(uintptr_t)(USB_DPRAM + a) = v; }
  // hands a buffer to the USB part. The word goes in first and the "ready" bit a little later, because that part has a clock of its own
  static void arm(int which, int n, int pid, bool full = false) { uint32_t v = n | (uint32_t)pid << 13 | (full ? 1u << 15 : 0); ram(BUF + which) = v; __asm volatile("nop\nnop\nnop\nnop\nnop\nnop\nnop\nnop\nnop\nnop\nnop\nnop"); ram(BUF + which) = v | 1u << 10; }
  void stop() { ram(0x08) = ram(0x0C) = ram(0x10) = 0; ram(BUF + IN1) = ram(BUF + OUT1) = ram(BUF + IN2) = 0; }
  void answer(const void* p, int n, int most) { reply = (const uint8_t*)p; rest = n > most ? most : n; last0 = n < most && rest % 64 == 0; packet(); }
  void packet() { int n = rest > 64 ? 64 : rest; for (int i = 0; i < n; i++) put(0x100 + i, reply[i]); reply += n; rest -= n; arm(IN0, n, pid0, true); pid0 ^= 1; }
  void more() { if (reply && (rest > 0 || last0)) { if (!rest) last0 = false; packet(); } else if (reply) { reply = 0; arm(OUT0, 64, 1); } }         // data sent: now the computer confirms with an empty packet
  void refuse() { REG(USB + USB_EP_STALL_ARM) = 3; ram(BUF + IN0) = 1u << 11; ram(BUF + OUT0) = 1u << 11; }
  void setup(const uint8_t* q) { pid0 = 1; reply = 0; rest = 0; last0 = wants = false; ram(BUF + IN0) = 0; ram(BUF + OUT0) = 0; int n = q[6] | q[7] << 8, v = q[2] | q[3] << 8; uint32_t what = q[0] << 8 | q[1];
    switch (what) {
      case 0x8006: if (q[3] == 1) return answer(DEVICE, 18, n); if (q[3] == 2) return answer(CONFIG, 75, n); if (q[3] == 3 && q[2] < 4) return answer(WORDS[q[2]], WORDS[q[2]][0], n); return refuse();
      case 0x0005: address = q[2] & 127; return answer(0, 0, 0);
      case 0x0009: set = q[2] == 1; stop(); if (set) { outPid = 0; inPid = 0; got = 0; ram(0x08) = 0x180 | 2u << 26 | 1u << 29 | 1u << 31; ram(0x0C) = 0x1C0 | 2u << 26 | 1u << 29 | 1u << 31; ram(0x10) = 0x200 | 3u << 26 | 1u << 29 | 1u << 31; arm(OUT1, 64, outPid); outPid ^= 1; } return answer(0, 0, 0);
      case 0x8008: small[0] = set; return answer(small, 1, n); case 0x8000: case 0x8100: case 0x8200: small[0] = small[1] = 0; return answer(small, 2, n); case 0x0201: if (q[4] == 0x81) inPid = 0; if (q[4] == 1) { outPid = 0; arm(OUT1, 64, 0); outPid = 1; } return answer(0, 0, 0); case 0x010B: return answer(0, 0, 0);
      case 0x2120: if (n != 7) return refuse(); wants = true; return arm(OUT0, 64, 1);                        // speed: seven bytes follow
      case 0xA121: small[0] = (uint8_t)rate; small[1] = (uint8_t)(rate >> 8); small[2] = (uint8_t)(rate >> 16); small[3] = small[4] = small[5] = 0; small[6] = 8; return answer(small, 7, n);
      case 0x2122: { bool d = v & 1; if (dtr && !d && rate == 1200) loader = true; dtr = d; out = left = 0; tail = false; return answer(0, 0, 0); } case 0x2123: return answer(0, 0, 0); default: return refuse(); } }
  static const uint8_t DEVICE[18], CONFIG[75], *const WORDS[4];
};
// maker 0x1209 and product 1 are meant for private tests only. Whoever sells machines needs a number of their own
const uint8_t Usb::DEVICE[18] = {18, 1, 0, 2, 2, 0, 0, 64, 0x09, 0x12, 1, 0, 0, 1, 1, 2, 3, 1};
const uint8_t Usb::CONFIG[75] = {9, 2, 75, 0, 2, 1, 0, 0xC0, 0, 8, 11, 0, 2, 2, 2, 1, 0, 9, 4, 0, 0, 1, 2, 2, 1, 0, 5, 0x24, 0, 0x10, 1, 5, 0x24, 1, 0, 1, 4, 0x24, 2, 2, 5, 0x24, 6, 0, 1, 7, 5, 0x82, 3, 8, 0, 16, 9, 4, 1, 0, 2, 10, 0, 0, 0, 7, 5, 0x01, 2, 64, 0, 0, 7, 5, 0x81, 2, 64, 0, 0};
static const uint8_t W0[] = {4, 3, 9, 4}, W1[] = {10, 3, 'N', 0, 'D', 0, 'M', 0, '3', 0}, W2[] = {12, 3, 'P', 0, 'L', 0, 'C', 0, '-', 0, '1', 0}, W3[] = {4, 3, '1', 0};
const uint8_t* const Usb::WORDS[4] = {W0, W1, W2, W3};
}  // namespace plc
