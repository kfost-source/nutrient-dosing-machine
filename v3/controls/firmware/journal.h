// The machine's diary: what it made, sent, measured and complained about, for more than two years. Kept in the free memory chip behind the ring of store.h, and handed over to the screen computer on request.
// 32 bytes for one entry, each with its own check sum, 127 in a sector. The oldest sector is erased when room is needed, and only while no valve, pump or relay has power. If there was no such moment, new entries are dropped and counted: the diary never delays the machine.
#pragma once
#include <stdint.h>
#include <string.h>
#include "ndm3_core.h"
#include "screen.h"
namespace ndmf {
enum Event : uint8_t { EV_START = 1, EV_ALARM, EV_OVER, EV_BATCH, EV_HOUR, EV_CROP, EV_RECIPE, EV_CAL, EV_SAFETY, EV_CLEAN, EV_STOCK, EV_LOST };
struct Entry { uint32_t sec, wall; uint8_t kind, a; int16_t v[10]; uint16_t crc; };           // sec: the machine's own count, never goes back. wall: local time, 0 when unknown
static_assert(sizeof(Entry) == 32, "one entry is 32 bytes");
template <class F> class Journal {
 public:
  static const uint32_t BASE = 64 * 4096, SECTORS = 1280, PER = 127;                           // 5 MB: 162,560 entries. A peak day with six crops writes about 190
  uint32_t lost = 0, erases = 0; bool on = false; explicit Journal(F& f) : fl(f) {}
  // looks for the newest sector and the first free place in it
  void begin() { bool any = false; uint32_t best = 0, seq = 0; for (uint32_t s = 0; s < SECTORS; s++) { uint32_t q; if (!head(s, q)) continue; if (!any || (int32_t)(q - seq) > 0) { any = true; best = s; seq = q; } } on = true; blank = 0; if (!any) { sector = SECTORS - 1; no = 0; slot = PER; first = 1; return; }
    sector = best; no = seq; slot = PER; for (uint32_t i = PER; i-- > 0;) { Entry e; if (!fl.read(at(sector, i), &e, 32)) { on = false; return; } if (!empty(e)) break; slot = i; } first = no >= SECTORS ? no - SECTORS + 1 : 1; }
  uint32_t end() const { return no * PER + slot; }                                             // number of the next entry
  uint32_t oldest() const { return first * PER; }
  bool add(Entry e) { if (!on) return false; if (slot >= PER) { if (!blank) { lost += e.kind != EV_START; return false; } uint32_t s = (sector + 1) % SECTORS, h[8]; memset(h, 0xFF, sizeof h); h[0] = MAGIC; h[1] = no + 1; h[2] = ~(no + 1); if (!fl.write(BASE + s * 4096, h, 32)) { lost++; return false; } sector = s; no++; slot = 0; blank--; }
    e.crc = sum(e); bool ok = fl.write(at(sector, slot), &e, 32); slot++; if (!ok) lost++; return ok; }
  // call it while nothing has power: makes room ahead, one sector at a time
  bool prepare() { if (!on || blank >= 2) return false; uint32_t s = (sector + 1 + blank) % SECTORS, q; if (head(s, q) && q >= first) first = q + 1; erases++; if (!fl.erase(BASE + s * 4096)) return false; blank++; return true; }
  bool get(uint32_t n, Entry& e) const { if (n >= end() || n < oldest()) return false; uint32_t q = n / PER, s = (sector + SECTORS - (no - q) % SECTORS) % SECTORS; return fl.read(at(s, n % PER), &e, 32) && e.crc == sum(e) && e.kind; }
 private:
  enum : uint32_t { MAGIC = 0x4A4D444E }; F& fl; uint32_t sector = 0, no = 0, slot = 0, blank = 0, first = 1;
  static uint32_t at(uint32_t s, uint32_t i) { return BASE + s * 4096 + 32 + i * 32; } static bool empty(const Entry& e) { const uint8_t* p = (const uint8_t*)&e; for (int i = 0; i < 32; i++) if (p[i] != 0xFF) return false; return true; }
  bool head(uint32_t s, uint32_t& q) const { uint32_t h[3]; if (!fl.read(BASE + s * 4096, h, 12) || h[0] != MAGIC || h[2] != ~h[1]) return false; q = h[1]; return true; }
  static uint16_t sum(const Entry& e) { const uint8_t* p = (const uint8_t*)&e; uint16_t c = 0xFFFF; for (int i = 0; i < 30; i++) { c ^= p[i]; for (int k = 0; k < 8; k++) c = c >> 1 ^ (c & 1 ? 0xA001 : 0); } return c; }
};
// watches the controller core and writes an entry whenever something happened. It only reads, so it cannot disturb anything
template <class F> class Diary {
 public:
  Journal<F> j; explicit Diary(F& f) : j(f) {}
  void begin(const Controller& c, uint32_t wall, bool restored, bool watchdog) { j.begin(); was = c.save(); memset(up, 0, sizeof up); hour = c.sec / 3600; started = false; how = watchdog ? 2 : restored ? 1 : 0; (void)wall; }
  void watch(const Controller& c, const Inputs& in, uint32_t wall, float outPh, float outEc) { if (!j.on) return; if (!started && !(started = put(c, wall, EV_START, (uint8_t)how))) return;                // a new chip has no room yet: the first entries wait until it has
    for (int a = 1; a < AL_COUNT; a++) { bool x = c.active[a]; if (x != up[a]) { up[a] = x; put(c, wall, x ? EV_ALARM : EV_OVER, (uint8_t)a, c.alarmZone[a]); } }
    if (c.st == DELIVER) { if (!going) { going = true; zone = c.zone; litres = 0; lowPh = 99; highEc = 0; sumPh = sumEc = 0; n = 0; batch = c.batchL; strength = c.strength; if (zone >= 0) before = c.todayL[zone]; } if (in.flowWater_Lpm > .5f && in.flowConc_Lpm > .2f) { float p = c.phOut(outPh), e = outEc * c.calEcO.gain; lowPh = fminf(lowPh, p); highEc = fmaxf(highEc, e); sumPh += p; sumEc += e; n++; } }
    else if (going) { going = false; if (zone >= 0) litres = c.todayL[zone] >= before ? c.todayL[zone] - before : c.todayL[zone]; put(c, wall, EV_BATCH, (uint8_t)(zone + 1), r(batch, 100), r(litres, 10), n ? r(sumEc / n, 100) : 0, n ? r(sumPh / n, 100) : 0, n ? r(lowPh, 100) : 0, r(highEc, 100), r(c.alk, 100), r(strength, 100)); }
    Controller::Nv v = c.save(); for (int i = 0; i < NZ; i++) if (v.z[i].ec1x != was.z[i].ec1x || v.z[i].enabled != was.z[i].enabled) put(c, wall, EV_RECIPE, (uint8_t)(i + 1), r(v.z[i].ec1x, 100), v.z[i].enabled);
    for (int i = 0; i < 5; i++) if (v.cal[i].t != was.cal[i].t || v.cal[i].gain != was.cal[i].gain || v.cal[i].off != was.cal[i].off) put(c, wall, EV_CAL, (uint8_t)i, r(v.cal[i].gain, 1000), r(v.cal[i].off, 1000), v.cal[i].ok);
    if (v.safeT != was.safeT) put(c, wall, EV_SAFETY, v.safeOk); if (v.cleanT != was.cleanT) put(c, wall, EV_CLEAN, 0); if (c.st == WAND) { tank = c.wandTank; poured = c.wandL; } else if (tank >= 0) { if (poured > .3f) put(c, wall, EV_STOCK, (uint8_t)tank, r(poured, 100)); tank = -1; } was = v;
    uint32_t h = c.sec / 3600; if (h != hour) { hour = h; put(c, wall, EV_HOUR, 0, r(in.volts, 10), r(in.panelC, 10), r(in.temp, 10), r(in.stock_L[0], 100), r(in.stock_L[1], 100), r(in.stock_L[2], 100), r(in.stock_L[T_ACID], 100), r(in.stock_L[T_EC], 100), r(in.stock_L[T_BASE], 100), (int16_t)(c.batches > 32767 ? 32767 : c.batches));
      for (int i = 0; i < NZ; i++) if (c.cfg.z[i].enabled) { const Inputs::Zone& z = in.zone[i]; put(c, wall, EV_CROP, (uint8_t)(i + 1), z.online, r(z.level_L, 10), r(z.ph, 100), r(z.ec, 100), r(c.todayL[i], 10), z.leak); } if (j.lost != told) { put(c, wall, EV_LOST, 0, (int16_t)((j.lost - told) & 0x7FFF)); told = j.lost; } } }
  // one entry as a line of a table: number, date and time, hours of the machine, what, where, values in words
  void line(Text& t, uint32_t no) const { Entry e; t.i((long)no).c(';'); if (!j.get(no, e)) { t.s(";;unreadable;;"); return; } if (e.wall) date(t, e.wall); t.c(';'); t.f(e.sec / 3600.f, 2).c(';'); const int16_t* v = e.v; auto g = [&](const char* n, int k, float m, int d) { t.s(n).f(v[k] / m, d); };
    static const char* TK[] = {"A", "B", "C", "acid", "EC", "spare", "pH up"}; static const char* PR[] = {"batch pH 1", "batch pH 2", "outlet pH", "batch EC", "outlet EC"};
    switch (e.kind) { case EV_START: t.s("start;;").s(e.a == 2 ? "after a hang, by the watchdog" : e.a ? "after a power cut or restart" : "empty memory"); break; case EV_ALARM: case EV_OVER: t.s(e.kind == EV_ALARM ? "alarm;" : "alarm over;"); if (v[0] < NZ && v[0] >= 0) t.i(v[0] + 1); t.c(';'); t.s(e.a < AL_COUNT ? alarmText(e.a).title : "?"); break;
      case EV_BATCH: t.s("batch sent;"); if (e.a) t.i(e.a); g(";batch L ", 0, 100, 1); g(", sent L ", 1, 10, 1); g(", EC ", 2, 100, 2); g(" highest ", 5, 100, 2); g(", pH ", 3, 100, 2); g(" lowest ", 4, 100, 2); g(", acid need of the water meq/L ", 6, 100, 2); break;
      case EV_HOUR: t.s("hour;"); g(";V ", 0, 10, 1); g(", box C ", 1, 10, 1); g(", water C ", 2, 10, 1); g(", L in A ", 3, 100, 2); g(" B ", 4, 100, 2); g(" C ", 5, 100, 2); g(" acid ", 6, 100, 2); g(" EC ", 7, 100, 2); g(" pH up ", 8, 100, 2); t.s(", batches ").i(v[9]); break;
      case EV_CROP: t.s("crop;").i(e.a).c(';'); if (!v[0]) t.s("no word from the kit"); else { g("L ", 1, 10, 1); g(", pH ", 2, 100, 2); g(", EC ", 3, 100, 2); } g(", sent today L ", 4, 10, 1); if (v[5]) t.s(", water on the floor"); break;
      case EV_RECIPE: t.s("recipe changed;").i(e.a); g(";EC goal ", 0, 100, 2); t.s(v[1] ? ", in use" : ", off"); break; case EV_CAL: t.s("calibration;;").s(e.a < 5 ? PR[e.a] : "?"); g(", gain ", 0, 1000, 3); g(", offset ", 1, 1000, 3); if (!v[2]) t.s(", not accepted"); break;
      case EV_SAFETY: t.s("safety test;;").s(e.a ? "passed" : "not passed"); break; case EV_CLEAN: t.s("cleaned;;"); break; case EV_STOCK: t.s("wand;;tank ").s(e.a < 7 ? TK[e.a] : "?"); g(", L ", 0, 100, 2); break; case EV_LOST: t.s("entries lost;;").i(v[0]); break; default: t.s("?;;"); } }
 private:
  Controller::Nv was; bool up[AL_COUNT], started = false, going = false; uint32_t hour = 0, told = 0; int how = 0, zone = -1, n = 0, tank = -1; float litres = 0, before = 0, lowPh = 99, highEc = 0, sumPh = 0, sumEc = 0, batch = 0, strength = 0, poured = 0;
  static int16_t r(float x, float m) { x *= m; return x != x ? 0 : x > 32767 ? 32767 : x < -32767 ? -32767 : (int16_t)(x < 0 ? x - .5f : x + .5f); }
  bool put(const Controller& c, uint32_t wall, Event k, uint8_t a, int16_t v0 = 0, int16_t v1 = 0, int16_t v2 = 0, int16_t v3 = 0, int16_t v4 = 0, int16_t v5 = 0, int16_t v6 = 0, int16_t v7 = 0, int16_t v8 = 0, int16_t v9 = 0) { Entry e = {c.sec, wall, k, a, {v0, v1, v2, v3, v4, v5, v6, v7, v8, v9}, 0}; return j.add(e); }
  static void two(Text& t, int x) { t.c((char)('0' + x / 10 % 10)); t.c((char)('0' + x % 10)); }
  static void date(Text& t, uint32_t w) { int32_t z = (int32_t)(w / 86400) + 719468; int32_t era = z / 146097; uint32_t d = z - era * 146097, y = (d - d / 1460 + d / 36524 - d / 146096) / 365, dy = d - (365 * y + y / 4 - y / 100), m = (5 * dy + 2) / 153; uint32_t day = dy - (153 * m + 2) / 5 + 1, mo = m < 10 ? m + 3 : m - 9; t.i((long)(y + era * 400 + (mo <= 2))).c('-'); two(t, mo); t.c('-'); two(t, day); t.c(' '); two(t, w % 86400 / 3600); t.c(':'); two(t, w % 3600 / 60); }
};
}  // namespace ndmf
