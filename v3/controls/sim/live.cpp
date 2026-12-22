// Live demo: the unmodified controller core against the simulated machine, JSON lines on stdin and stdout. Requests and answers are those of the real program, ../firmware/screen.h.
// Simulator only: speed N | fault NAME | clear | water ALK | trigger 0/1 | refill | reset | estop 0/1 | safesim 0..2 | newmachine
#include "plant.h"
#include "../firmware/screen.h"
#include <cstring>
#include <poll.h>
#include <unistd.h>
int main() {
  Res r; Controller& c = r.c; Plant& p = r.p; setup(c, p, 6); ndmf::Screen scr; int speed = 60, day = 0; bool reset = false; std::string buf; char b[512]; static char out[16384];
  for (;;) { struct pollfd q = {0, POLLIN, 0}; while (poll(&q, 1, 0) > 0) { ssize_t n = read(0, b, sizeof b); if (n <= 0) return 0; buf.append(b, n); }
    size_t e; while ((e = buf.find('\n')) != std::string::npos) { std::string l = buf.substr(0, e); buf.erase(0, e + 1); char w[32] = "", n[32] = ""; float v = 1; sscanf(l.c_str(), "%31s %31s %f", w, n, &v); int z = atoi(n); Faults& f = p.f; Inputs in = p.sense(); std::string k = w, s = n;
      if (k == "speed") speed = z < 1 ? 1 : z > 600 ? 600 : z; else if (k == "clear") { f = Faults(); p.tray = 0; } else if (k == "reset") reset = true; else if (k == "estop") f.estop = z != 0; else if (k == "water") p.source((float)atof(n)); else if (k == "trigger") f.trigger = z != 0;
      else if (k == "safesim") { p.tamper = z == 0 ? std::function<void(Inputs&)>([](Inputs& s) { s.highSwitch = true; }) : z == 1 ? std::function<void(Inputs&)>([](Inputs& s) { s.leak = true; }) : std::function<void(Inputs&)>([](Inputs& s) { s.estopOK = false; }); }
      else if (k == "newmachine") { fresh(r, .8f); day = 0; }
      else if (k == "refill") { for (int i = 0; i < 3; i++) p.stock[i] = 8, p.plain[i] = false; p.stock[T_ACID] = 4.2f; p.stock[T_EC] = p.stock[T_BASE] = .9f; }
      else if (k == "fault") { if (s == "deadpump") f.deadPump = P_B; else if (s == "lowstock") p.stock[T_B] = .5f; else if (s == "zoneopen") f.zvOpen = 5; else if (s == "inletopen") f.inOpen = true; else if (s == "zoneclosed") f.zvClosed = 2; else if (s == "phdrift") f.phDrift = .6f; else if (s == "ecwrong") f.ecGain = .6f; else if (s == "overdose") f.overdose = 2; else if (s == "scale") f.scaleStuck = 3; else if (s == "leak") f.leak = true; else if (s == "dry") f.dryC = true; else if (s == "zonelost") f.zoneLost = 0; else if (s == "lowbattery") f.volts = 21; else if (s == "nowater") f.noWater = true; else if (s == "dilution") f.waterPump = true; else if (s == "outlet") f.outPhOff = -9; else if (s == "hoseoff") f.hoseOff = 0; else if (s == "acid") f.acidGain = .7f; else if (s == "wandfloor") f.wandInto = -1; else if (s == "hot") f.panelC = 54; else if (s == "fineacid") f.fineOn = true; else if (s == "weakstock") f.weak = .94f; }
      else {   // the simulated person does with the hands what the request goes with
        if (k == "safedone") p.tamper = nullptr; if (k == "setscale" && z >= 0 && z < 2) { r.b.onScale[z] = z ? v - in.acid_kg : v; for (int i = 0; i < 30; i++) step(r, 0); }     // lifts the bottle off and lays the weight on
        if (k == "bottle") p.stock[z ? T_BASE : T_EC] = .95f; if (k == "calread") { float x = v == 4 ? 4.03f + .02f * z : 7.05f - .02f * z; in.ph1 = in.ph2 = in.outPh = x; } if (k == "calec") { in.ec = 1.38f; in.outEc = 1.42f; }
        State was = c.st; scr.command(c, in, l.c_str(), true); if (k == "wand" && was != WAND && c.st == WAND) p.plain[z] = false; } }
    for (int i = 0; i < speed * 2; i++) { step(r, sun(r.t / 3.6e6), reset); reset = false; int d = (int)(r.t / 86400000u); if (d != day) { day = d; c.newDay(); } if (c.setupStep() != 1) r.b.onScale[0] = r.b.onScale[1] = 0; }
    ndmf::More m = {(float)(r.t / 3.6e6), speed, p.mcr, p.o.source, p.f.trigger, 0}; ndmf::Text t(out, sizeof out); Inputs s = p.sense(); scr.json(t, c, s, m); fwrite(out, 1, t.n, stdout); fflush(stdout); usleep(200000); } }
