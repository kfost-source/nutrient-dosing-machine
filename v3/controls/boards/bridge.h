// Between the controller core and data line B1: what the core orders becomes a message, what the boards answer becomes readings. The simulation (rig.h) and the program for the real controller (../firmware) use this same file.
#pragma once
#include "ndm3_core.h"
#include "boards.h"
namespace ndmb {
struct Bridge { int opWas = 0;
  // orders for the pump board, and a calibration step when the core asks for one
  void orders(B1Master& m, const ndm3::Outputs& o, const ndm3::Config& cfg) { using namespace ndm3; int p = -1; float q = 0; for (int i = 0; i < NP; i++) if (o.dose[i]) { p = i; q = i == P_BASE ? o.baseMlMin : i == P_FINE ? o.fineMlMin : cfg.pumpMlps[i] * 60; } uint8_t l = 0; for (int i = 0; i < NT; i++) l |= o.light[i] << i; l |= o.inside << 7;
    if (o.op && !opWas) { int w = o.opWhere; m.calStep(w, o.op, w < 2 ? (uint16_t)(o.opValue * 1000 + .5f) : o.opValue > 0 ? (uint16_t)((w < 5 ? STOCK_TANK : WATER_TANK).height(o.opValue) * 10 + .5f) : 0); } opWas = o.op; m.order(p, q, o.pumpC, o.pumpW, l); }
  static void readings(const B1Master& m, ndm3::Inputs& in) { const B1Data& d = m.d; in.scale_kg = d.tankKg; in.acid_kg = d.acidKg; in.stock_L[ndm3::T_ACID] = d.acidKg / 1.03f; for (int i = 0; i < 3; i++) in.stock_L[i] = STOCK_TANK.litres(d.stripMm[i]); in.break_L = WATER_TANK.litres(d.stripMm[3]); in.ampsC = d.ampsC; in.ampsW = d.ampsW; in.boards = m.sick(); in.uncal = m.uncal(); in.opDone = (uint8_t)m.opResult(); }
};
}  // namespace ndmb
