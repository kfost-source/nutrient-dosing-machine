// Crop-zone kit controller, Version 3. Portable C++11, no heap. One small board on each crop tank.
// The kit measures, airs and waters its own crop, with or without the machine. It has no nutrient valve and no dosing: it can never add anything to the tank.
#pragma once
#include <stdint.h>
#include <math.h>
#include <string.h>
namespace ndmkit {
enum Flag { FL_LEAK = 1, FL_LOW = 2, FL_PUMP = 4, FL_AIR = 8, FL_PROBE = 16, FL_LEVEL = 32, FL_FLOWMETER = 64, FL_FULL = 128 };
struct Setup { uint8_t slot; float area_m2, tankArea_m2, cover_L, usable_L, pump_Lpm; bool raft; };     // slot 0..7 keeps two kits from watering at once
struct In { float dip_kPa, ph, ec, temp, inflow_Lpm, pump_A, air_kPa; bool leakWire, leakOK, fromMachine; uint8_t quiet; uint32_t machineClock_s; float sunShare; };   // leakOK: end-of-line resistor seen, so a cut wire counts as a leak. quiet: 1 a delivery is running, everything rests; 2 measure now and do not water, because the machine compares the level before and after a delivery
struct Out { bool pump, air, probes; };
struct Report { float level_L, ph, ec, temp, arrived_L; uint16_t flags; uint32_t seq; bool valid; };
class Kit {
 public:
  Setup s; Out out; Report rep; float wateredToday = 0; uint32_t clock = 0;
  explicit Kit(const Setup& c) : s(c) { memset(&rep, 0, sizeof rep); memset(&out, 0, sizeof out); }
  void reset() { latched = 0; dry = 0; }                                 // a person presses the button on the kit
  void tick(uint32_t ms, const In& in) {
    float dt = last ? (ms - last) / 1000.f : 0; last = ms; sec += dt; while (sec >= 1) { sec -= 1; clock++; } if (in.fromMachine) { clock = in.machineClock_s; linkAge = 0; sun = in.sunShare; } else linkAge += dt;
    bool linked = linkAge < 60, quiet = linked && in.quiet == 1, now2 = (linked && in.quiet == 2) || (!rep.seq && !quiet);    Out o; memset(&o, 0, sizeof o); rep.arrived_L += in.inflow_Lpm > 0 ? in.inflow_Lpm * dt / 60 : 0;   // after it was switched on the kit measures first, so the machine soon knows the level
    if (in.leakWire || !in.leakOK) latched |= FL_LEAK;
    // measure for 60 s in every 300 s. The dip tube needs air, so the air pump runs then too.
    if (quiet || (now2 && !was2)) n = 0; nowT = now2 ? (was2 ? nowT + dt : 0) : 0; if (nowT >= 65) nowT = 0; was2 = now2;                                // a half measurement from before is thrown away
    uint32_t c = now2 ? (uint32_t)nowT : clock % 300; bool meas = c < 60 && !quiet; bool dayNew = clock / 86400 != day; if (dayNew) { day = clock / 86400; wateredToday = 0; }
    if (meas) { o.probes = o.air = true; if (c >= 45) { float L = in.dip_kPa / 9.81f * s.tankArea_m2 * 1000 - s.cover_L; bool okL = in.dip_kPa > .1f && in.dip_kPa < 9.8f, okP = in.ph > 2.5f && in.ph < 10 && in.ec > .02f && in.ec < 8 && in.temp > 1 && in.temp < 45; set(FL_LEVEL, !okL); set(FL_PROBE, !okP);
        if (n == 0) aL = aP = aE = aT = 0; n++; aL += L; aP += in.ph; aE += in.ec; aT += in.temp; airBad = in.air_kPa < 1.f; } } 
    if (c >= 60 && n) { rep.level_L = aL / n; rep.ph = aP / n; rep.ec = aE / n; rep.temp = aT / n; n = 0; rep.seq++; rep.valid = !(rep.flags & (FL_LEVEL | FL_PROBE)); set(FL_AIR, airBad); }
    set(FL_LOW, rep.seq && rep.level_L < .02f * s.usable_L); set(FL_FULL, rep.level_L > 1.02f * s.usable_L);
    // air: after each delivery until carbon dioxide is gone, otherwise part time
    if (rep.arrived_L - seenArr > 1) { seenArr = rep.arrived_L; airLeft = 5 * s.usable_L / 193.f * 3600; } if (airLeft > 0 && !quiet) { airLeft -= dt; o.air = true; } if (clock % 3600 < (s.raft ? 1260u : 540u) && !quiet) o.air = true;
    // watering in this kit's own 7.5 minutes of every hour, so two never overlap
    uint32_t h = clock % 3600, a = s.slot * 450u; bool slotOn = h >= a && h < a + 445; float day_L = 16 * s.area_m2 * 1.3f; float share = linked ? sun : 1.f / 20; bool light = linked ? sun > 0 : true;
    if (clock / 3600 != hour) { hour = clock / 3600; if (s.raft) owed_L = 1e6f; else owed_L = fminf(owed_L + (light ? day_L * share : 0), .5f * day_L); }   // water missed in one hour is given in the next
    bool may = slotOn && owed_L > 0 && !quiet && !now2 && !(latched & (FL_LEAK | FL_PUMP)) && !(rep.flags & (FL_LOW));
    if (may) { o.pump = true; owed_L -= s.pump_Lpm * dt / 60; wateredToday += s.pump_Lpm * dt / 60; dry = in.pump_A < .25f && pumpOn > 3 ? dry + dt : 0; pumpOn += dt; if (dry > 5) latched |= FL_PUMP; } else { pumpOn = 0; }
    rep.flags = (rep.flags & ~(FL_LEAK | FL_PUMP)) | latched; out = o; }
 private:
  void set(uint16_t f, bool on) { if (on) rep.flags |= f; else rep.flags &= ~f; }
  uint32_t last = 0, day = 0; float sec = 0, linkAge = 1e9f, sun = 0, aL = 0, aP = 0, aE = 0, aT = 0, seenArr = 0, airLeft = 0, owed_L = 0, dry = 0, pumpOn = 0; int n = 0; uint16_t latched = 0; uint32_t hour = 0; bool airBad = false, was2 = false; float nowT = 0;
};
}  // namespace ndmkit
