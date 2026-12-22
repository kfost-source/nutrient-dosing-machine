// Board WB-1, the two scales: joins class Wb1 (../boards.h) to the pins of its STM32C011 and to the converter ADS1232. Address 10.
#include "chip.h"
using namespace chip;
static ndmb::Wb1 board; static const uint8_t CH = PA(4), CLK = PA(5), DATA = PA(6), ON = PA(7), LED = PB(6);
struct Saved { ndmb::ScaleCal c[2]; }; static Keep<Saved> keep; static Saved old; static bool same(const ndmb::ScaleCal& a, const ndmb::ScaleCal& b) { return a.zero == b.zero && a.kgPerCount == b.kgPerCount && a.ok == b.ok; }
// the converter shows a finished value by pulling DATA low. 24 clock pulses bring the bits, the highest first; a 25th lets DATA go high again until the next value is ready
static bool converter(int32_t& v) { if (in(DATA)) return false; uint32_t x = 0; for (int i = 0; i < 25; i++) { high(CLK, true); waitUs(1); if (i < 24) x = x << 1 | in(DATA); high(CLK, false); waitUs(1); } v = (int32_t)(x << 8) >> 8; return true; }
static void restart() { high(CLK, false); high(ON, true); waitUs(100); high(ON, false); waitUs(100); high(ON, true); }   // the start the data sheet asks for once the supplies stand: on, off, on, each for more than 26 us
int main() {
  watchdog(300); output(CH); output(CLK); output(ON); output(LED); input(DATA, true); input(PC(14), true); input(PC(15), true); special(PA(2), 1); special(PA(3), 1); special(PA(1), 1); line2.begin(LINE_BAUD, true);
  if (keep.load(old)) { board.cal[0] = old.c[0]; board.cal[1] = old.c[1]; } else { memset(&old, 0, sizeof old); } waitUs(5000); restart(); uint32_t last = ms(), got = last, heardAt = 0, saved = 0; bool heard = false;
  for (;;) {
    ndmb::Frame q, a; if (line2.get(q) && board.serve(q, 10, a)) { line2.send(a); heard = true; heardAt = ms(); }
    uint32_t t = ms(); int32_t v; if (converter(v)) { got = t; board.conversion(v); high(CH, board.channel); } else if (t - got > 1500) { got = t; restart(); }   // nothing for 1.5 s: start the converter again. Meanwhile the controller sees it as silent
    if (t == last) continue; board.tick((t - last) * .001f); last = t;
    if ((!same(board.cal[0], old.c[0]) || !same(board.cal[1], old.c[1])) && !line2.busy() && t - saved > 1000) { saved = t; old.c[0] = board.cal[0]; old.c[1] = board.cal[1]; keep.save(old); }
    if (t - heardAt > 3000) heard = false; high(LED, blink(t, heard)); alive(); } }
