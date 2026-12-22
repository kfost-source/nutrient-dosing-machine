// Memory that survives a power cut: a ring of records in the flash chip. The newest record that is whole counts, so a power cut in the middle of writing loses only that one record.
// Erasing a sector can take up to 0.4 s. It is done ahead of time and only while nothing runs, so writing a record takes a few milliseconds and never delays a pump or a valve.
#pragma once
#include <stdint.h>
#include <string.h>
namespace ndmf {
// F: bool read(uint32_t at, void* to, int n), bool write(uint32_t at, const void* from, int n), bool erase(uint32_t at)     one sector of 4,096 bytes
template <class F> class Store {
 public:
  static const int SECTOR = 4096, REC = 1024, PER = SECTOR / REC, SECTORS = 64, SLOTS = SECTORS * PER, AHEAD = 8;
  uint32_t seq = 0, writes = 0, erases = 0, hurried = 0, failed = 0;   /* failed: in a row */ explicit Store(F& f) : fl(f) {}
  // finds the newest whole record. false: there is none
  bool begin(void* to, int n) { int best = -1; uint8_t b[REC]; int last = -1; for (int i = 0; i < SLOTS; i++) { if (!fl.read(i * REC, b, REC)) return false; Head h; memcpy(&h, b, sizeof h); if (!whole(h, b)) continue; if (best < 0 || (int32_t)(h.seq - seq) > 0) { best = i; seq = h.seq; } }
    bool got = false; if (best >= 0) { fl.read(best * REC, b, REC); Head h; memcpy(&h, b, sizeof h); if (h.n == (uint32_t)n) { memcpy(to, b + sizeof h, n); got = true; } last = best; }
    next = (last + 1) % SLOTS; blank = 0; while (next % PER && !isBlank(next)) next = (next + 1) % SLOTS;                    // a record that broke off is skipped
    blank = next % PER ? PER - next % PER : 0; return got; }                                 // whether the sectors after this one are properly erased cannot be told from outside, so they are erased again
  bool save(const void* from, int n) { if (n > REC - (int)sizeof(Head)) return false; if (blank == 0) { hurried++; if (!clear()) return false; }
    uint8_t b[REC]; memset(b, 0xFF, sizeof b); Head h = {MAGIC, ++seq, (uint32_t)n, 0}; memcpy(b + sizeof h, from, n); h.crc = crc(h, b); memcpy(b, &h, sizeof h); bool ok = fl.write(next * REC, b, (sizeof h + n + 255) / 256 * 256);
    uint8_t c[REC]; ok = ok && fl.read(next * REC, c, REC) && !memcmp(b, c, sizeof h + n); next = (next + 1) % SLOTS; blank--; writes++; failed = ok ? 0 : failed + 1; return ok; }
  // call it while no valve, pump or motor has power
  bool prepare() { if (blank >= AHEAD * PER) return false; return clear(); }
  int ready() const { return blank; }
 private:
  enum { MAGIC = 0x334D444E }; struct Head { uint32_t magic, seq, n, crc; }; F& fl; int next = 0, blank = 0;
  static uint32_t crc(const Head& h, const uint8_t* b) { uint32_t c = ~0u; auto add = [&](const uint8_t* p, uint32_t n) { while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = c >> 1 ^ (c & 1 ? 0xEDB88320u : 0); } }; add((const uint8_t*)&h, 12); add(b + sizeof h, h.n); return ~c; }
  static bool whole(const Head& h, const uint8_t* b) { return h.magic == MAGIC && h.n <= REC - sizeof h && h.crc == crc(h, b); }
  bool isBlank(int slot) { uint8_t b[REC]; if (!fl.read(slot * REC, b, REC)) return false; for (int i = 0; i < REC; i++) if (b[i] != 0xFF) return false; return true; }
  bool clear() { int s = ((next + blank) % SLOTS) / PER; erases++; if (!fl.erase(s * SECTOR)) { failed++; return false; } blank += PER; return true; }
};
}  // namespace ndmf
