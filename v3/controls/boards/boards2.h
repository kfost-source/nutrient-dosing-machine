// Programs of safety board OS-1 and crop kit board NB-K. Version 3. Same rules as boards.h: portable, no heap, tested in simulation only, never on a real board.
#pragma once
#include "boards.h"
namespace ndmb {
// ------------------------------------------------------------------ OS-1: outlet check, water stop, link to the main controller
// Link: 9,600 baud through light. The controller sends 10 bytes every 200 ms, the board answers with 8. Nothing on the link can close a tripped relay; only the reset button or a power cycle can.
//   to the board:   0xA5, strength limit in 0.01 mS/cm (2 bytes), flags (1 = delivery to a crop, 2 = test K4, 4 = series valve wanted for the drain or a test), gain (2) and offset (2) of the pH calibration, CRC (2)
//   from the board: 0x5A, flags (1 outlet stop tripped, 2 water stop tripped, 4 link lost, 8 probe silent, 16 K4 contact closed, 32 tray wet), pH as read in 0.001 (2), strength in 0.001 mS/cm (2), CRC (2)
struct OsIn { float ph, ec, flowLpm; bool probeNew, inletOn, trayDry, k4Seen; };              // probeNew: both probes answered since the last call. inletOn: 24 V seen on the line of IV-01
struct OsOut { bool k4, k5, fine, red; };                                                    // k4, k5: the 1 kHz pulses run. fine: line to the controller, low when anything is wrong
inline bool loopDry(float volts) { return volts > 1.9f && volts < 3.0f; }                     // leak sensor with 47k at its far end: 2.7 V dry, under 1.7 V wet, 3.3 V with a cut wire. Anything but dry counts as wet
template <class Outlet, class Water> class Os1 {
 public:
  void reset() { outlet = Outlet(); water = Water(); }                                        // only from the reset button, wired to this board itself
  Outlet outlet; Water water; OsOut out; uint8_t flags = 0; float ph = 7, ec = 0; Os1() { memset(&out, 0, sizeof out); }
  bool serve(const Frame& q, Frame& a) { if (q.n != 10 || !q.good() || q.b[0] != 0xA5) return false; limit = clamp(q.at(1) * .01f, .3f, 5); ask = q.b[3]; gain = clamp(q.at(4) * 1e-4f, .95f, 1.18f); off = clamp((int16_t)q.at(6) * 1e-3f, -1.8f, 1.8f); if (fabsf(off + (gain - 1) * 7) > .5f) { gain = 1; off = 0; } quiet = 0;   // no message can set a limit or a calibration that the calibration page would refuse
    a = Frame(); a.u8(0x5A); a.u8(flags); a.u16((uint16_t)(fmaxf(0, fminf(14, ph)) * 1000 + .5f)); a.u16((uint16_t)(fmaxf(0, fminf(60, ec)) * 1000 + .5f)); a.seal(); return true; }
  // K4 gives power only while the controller says what the valve is for. So a delivery it forgets to announce, a cut cable or a dead controller simply gets no power
  void tick(float dt, const OsIn& in) { quiet += dt; if (in.probeNew) { ph = in.ph; ec = in.ec; old = 0; } else old += dt; bool dead = old > 1.5f, link = quiet < 1; if (!link) ask = 0;
    outlet.tick(dt, ask & 1, dead ? 0 : ph * gain + off, dead ? -1 : ec, limit); water.tick(dt, in.inletOn, in.flowLpm, in.trayDry);
    out.k4 = !outlet.tripped && (ask & 5) && !(ask & 2); out.k5 = !water.tripped; out.red = outlet.tripped || water.tripped; out.fine = !out.red && !dead;
    flags = (outlet.tripped ? 1 : 0) | (water.tripped ? 2 : 0) | (link ? 0 : 4) | (dead ? 8 : 0) | (in.k4Seen ? 16 : 0) | (in.trayDry ? 0 : 32); }
 private:
  uint8_t ask = 0; float quiet = 1e9f, old = 0, limit = .3f, gain = 1, off = 0; static float clamp(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
};
// the controller's side of the link
struct OsLink { bool outletTrip = false, waterTrip = false, alive = true; float ph = 7, ec = 0, lost = 0, low = 0; uint8_t flags = 0;
  static Frame ask(float limit, bool crop, bool test, bool other, float gain, float off) { Frame f; f.u8(0xA5); f.u16((uint16_t)(fmaxf(0, fminf(600, limit)) * 100 + .5f)); f.u8((crop ? 1 : 0) | (test ? 2 : 0) | (other ? 4 : 0)); f.u16((uint16_t)(gain * 1e4f + .5f)); f.u16((uint16_t)(int16_t)lroundf(off * 1000)); f.seal(); return f; }
  void got(const Frame& f) { if (f.n != 8 || !f.good() || f.b[0] != 0x5A) return; flags = f.b[1]; waterTrip = flags & 2; if (flags & 1) outletTrip = true; ph = f.at(2) * .001f; ec = f.at(4) * .001f; lost = 0; }
  void tick(float dt, bool fineLine) { lost += dt; alive = lost < 1; low = fineLine ? 0 : low + dt; if ((low > .45f && !waterTrip) || !alive) outletTrip = true; } };   // the line falls at once, the message that says why comes up to 0.2 s later; the relay itself has long opened   // a cut cable counts as a stop
// The bought probes, Modbus RTU, by their makers' manuals (Seeed S-pH-01 and S-EC-01): temperature in register 0 in 0.01 C, pH in register 1 in 0.01, strength in register 2 in 0.001 mS/cm. Both kinds leave the factory as address 1 with 9,600 baud, so each gets its own address before it is wired in (register 0x200, speed 0x201: 3 is 9,600, 4 is 19,200, 5 is 38,400, their highest)
inline Frame askProbe(uint8_t adr, bool ec) { Frame f; f.u8(adr); f.u8(4); f.u16(0); f.u16(ec ? 3 : 2); f.seal(); return f; }
inline bool readProbe(const Frame& f, uint8_t adr, bool ec, float& v, float& temp) { uint16_t r[3]; if (!readAnswer(f, adr, 4, r, ec ? 3 : 2)) return false; temp = (int16_t)r[0] * .01f; v = ec ? r[2] * .001f : r[1] * .01f; return true; }
inline Frame setProbe(uint8_t adr, uint8_t newAdr, uint8_t speed) { Frame f; f.u8(adr); f.u8(0x10); f.u16(0x200); f.u16(2); f.u8(4); f.u16(newAdr); f.u16(speed); f.seal(); return f; }   // works after the probe was switched off and on
// probes AT-03 and AT-04 on the safety board's own line: one question at a time, pH and strength in turn. Up to 3.7.0 this read the wrong register: the temperature would have been taken for the pH
struct ProbePoll { uint8_t adr[2]; int k = 0, tries = 0; bool have[2]; float v[2], temp = 0; ProbePoll() { adr[0] = 1; adr[1] = 2; have[0] = have[1] = false; v[0] = v[1] = 0; }
  Frame ask() const { return askProbe(adr[k], k == 1); }
  bool got(const Frame& f) { if (readProbe(f, adr[k], k == 1, v[k], temp)) have[k] = true; else if (++tries < 3) return false; tries = 0; k ^= 1; if (have[0] && have[1]) { have[0] = have[1] = false; return true; } return false; } };   // true: both have answered since the last time
// ------------------------------------------------------------------ NB-K: crop kit
// Data line B3: 19,200 baud, Modbus RTU, kit 1 to 8 at address 40 to 47. 0x17: writes 4 registers from 0 (clock 2, quiet 0 to 2, share of the sun in 1/10000), reads 9 from 0x100
struct NbRaw { uint16_t adcLevel, adcAir, adcAmps, adcLeak, adc24; uint32_t pulses; bool button; bool probeNew; float ph, ec, temp; };   // 12-bit readings, 3.3 V full scale
struct NbOut { bool pump, air, probes, green, red; };
template <class KitT, class InT> class NbK {
 public:
  static const int NW = 4, NR = 9; KitT kit; NbOut out; float ppl = 450;                       // pulses for one litre of FT-K: from its data sheet, then corrected by a bucket test
  template <class S> explicit NbK(const S& s) : kit(s) { memset(&out, 0, sizeof out); memset(w, 0, sizeof w); }
  bool serve(const Frame& q, uint8_t adr, Frame& a) { uint16_t n[NW]; if (!take(q, adr, n, NW, NR)) return false; memcpy(w, n, sizeof w); heard = true; quiet = 0; uint16_t r[NR]; r[0] = kit.rep.flags; r[1] = kit.rep.valid; r[2] = u(kit.rep.level_L * 10); r[3] = u(kit.rep.ph * 100); r[4] = u(kit.rep.ec * 100); r[5] = u(kit.rep.temp * 10); uint32_t v = (uint32_t)(kit.rep.arrived_L * 100); r[6] = v >> 16; r[7] = v & 0xFFFF; r[8] = (uint16_t)kit.rep.seq; a = answer(adr, 0x17, r, NR); return true; }
  void tick(uint32_t ms, const NbRaw& x) { float dt = last ? (ms - last) / 1000.f : 0; last = ms; quiet += dt; InT in; memset(&in, 0, sizeof in);
    float v = 3.3f / 4095; in.dip_kPa = (x.adcLevel * v * 1.5f - .5f) / 4 * 10; in.air_kPa = (x.adcAir * v * 1.5f - .5f) / 4 * 10; in.pump_A = x.adcAmps * v / (50 * .05f);   // 0.5 to 4.5 V for 0 to 10 kPa through 10k and 20k; 50 mohm times 50
    float r = x.adcLeak * v; in.leakWire = r < 1.9f; in.leakOK = r < 3.0f;                      // see loopDry
    if (dt > 0) { float f = (x.pulses - lastP) / ppl / dt * 60; in.inflow_Lpm = f > 40 ? 0 : f; } lastP = x.pulses; if (x.probeNew) { ph = x.ph; ec = x.ec; temp = x.temp; old = 0; } else old += dt; bool d = old > 5; in.ph = d ? 0 : ph; in.ec = d ? 0 : ec; in.temp = d ? 0 : temp;
    in.fromMachine = heard && quiet < 60; if (heard) { in.machineClock_s = join(w[0], w[1]) + (uint32_t)quiet; in.quiet = w[2] <= 2 ? (uint8_t)w[2] : 0; in.sunShare = w[3] > 10000 ? 0 : w[3] * 1e-4f; }
    press = x.button ? press + dt : 0; if (press > 1 && !did) { kit.reset(); did = true; } if (!x.button) did = false;
    kit.tick(ms, in); bool low = x.adc24 * v * 13.2f < 20; out.pump = kit.out.pump && !low; out.air = kit.out.air && !low; out.probes = kit.out.probes; bool bad = kit.rep.flags & (1 | 4 | 8 | 16 | 32); out.red = bad && (ms / 500 & 1); out.green = !bad && (in.fromMachine || (ms / 1000 & 1)); }   // green steady: all well. Green blinking: all well, but no word from the machine
 private:
  static uint16_t u(float x) { return x <= 0 ? 0 : x >= 65535 ? 65535 : (uint16_t)(x + .5f); }
  uint16_t w[NW]; bool heard = false, did = false; uint32_t last = 0, lastP = 0; float quiet = 0, old = 9, ph = 0, ec = 0, temp = 0, press = 0;
};
}  // namespace ndmb
