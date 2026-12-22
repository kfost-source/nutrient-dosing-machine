// Live demo: runs the unmodified controller core against the plant model and talks JSON lines on stdin/stdout.
// Commands: speed N | fault NAME [VALUE] | clear | ack N | estop 0/1 | reset | ph Z V | ec Z V
#include "plant.h"
#include <cstring>
#include <poll.h>
#include <unistd.h>
static const char* ST[] = {"IDLE","FILL","SRC_CHECK","DOSE_A","MIX_A","DOSE_B","MIX_B","DOSE_C","MIX_C","TRIM_EC","TRIM_PH","VERIFY","DELIVER","FLUSH_FILL","FLUSH_OUT","DUMP","HOLD","SAFE"};
static void json(const Controller& c, const Plant& p, const Inputs& s, double h, int speed) {
  printf("{\"h\":%.3f,\"speed\":%d,\"state\":\"%s\",\"zone\":%d,\"level\":%.2f,\"ec\":%.2f,\"ph1\":%.2f,\"ph2\":%.2f,\"volts\":%.1f,\"bar\":%.1f,\"flow\":%.1f,\"batches\":%u,\"dumped\":%u,\"power\":%d,\"stock\":[", h, speed, ST[c.st], c.zone, s.level_L, s.ec, s.ph1, s.ph2, s.volts, s.press_bar, s.flowOut_Lpm, (unsigned)c.batches, (unsigned)c.dumped, p.mcr);
  for (int i = 0; i < NP; i++) printf("%s%.2f", i ? "," : "", fmaxf(0, p.stock[i]));
  printf("],\"zones\":["); for (int i = 0; i < NZ; i++) printf("%s{\"on\":%d,\"link\":%d,\"pct\":%.0f,\"ec\":%.2f,\"ph\":%.2f,\"today\":%d,\"blocked\":%d}", i ? "," : "", c.cfg.z[i].enabled, s.zone[i].online, s.zone[i].level_pct, c.cfg.z[i].r.ec / (i == 2 ? 2 : 3), c.cfg.z[i].r.ph, c.today[i], c.blocked[i]);
  printf("],\"alarms\":["); bool f = true; for (int a = 1; a < AL_COUNT; a++) if (c.active[a]) { const AlarmText& t = alarmText(a); printf("%s{\"id\":%d,\"level\":%d,\"zone\":%d,\"title\":\"%s\",\"cause\":\"%s\",\"fix\":\"%s\"}", f ? "" : ",", a, t.level, c.alarmZone[a], t.title, t.cause, t.fix); f = false; }
  printf("],\"log\":["); int n = c.nlog, k = n < 12 ? n : 12; for (int i = 0; i < k; i++) { const LogEntry& e = c.log[(n - 1 - i) % 64]; printf("%s{\"h\":%.2f,\"zone\":%d,\"title\":\"%s\",\"level\":%d}", i ? "," : "", e.t / 3.6e6, e.zone, alarmText(e.alarm).title, alarmText(e.alarm).level); }
  printf("]}\n"); fflush(stdout); }
int main() {
  Controller c; Plant p; setup(c, p, 6); int speed = 60; uint32_t t = 0; bool reset = false; std::string buf; char b[512];
  for (;;) {
    struct pollfd q = {0, POLLIN, 0};
    while (poll(&q, 1, 0) > 0) { ssize_t n = read(0, b, sizeof b); if (n <= 0) return 0; buf.append(b, n); }
    size_t e; while ((e = buf.find('\n')) != std::string::npos) { std::string l = buf.substr(0, e); buf.erase(0, e + 1); char w[32] = "", n[32] = ""; float v = 1; int z = 0; sscanf(l.c_str(), "%31s %31s %f", w, n, &v); z = atoi(n); Faults& f = p.f;
      if (!strcmp(w, "speed")) speed = z < 1 ? 1 : z > 600 ? 600 : z; else if (!strcmp(w, "clear")) { f = Faults(); p.tray = 0; } else if (!strcmp(w, "ack")) c.acknowledge(z); else if (!strcmp(w, "reset")) reset = true; else if (!strcmp(w, "estop")) f.estop = z != 0;
      else if (!strcmp(w, "ph") && z >= 1 && z <= NZ && v >= 5.0f && v <= 7.0f) c.cfg.z[z - 1].r.ph = v;                 // the controller refuses values outside its own limits
      else if (!strcmp(w, "refill")) { for (int i = 0; i < 3; i++) p.stock[i] = 7.6f; p.stock[3] = p.stock[4] = p.stock[6] = .9f; }
      else if (!strcmp(w, "fault")) { std::string s = n; if (s == "deadpump") f.deadPump = P_B; else if (s == "lowstock") f.lowA = true; else if (s == "zoneopen") f.zvOpen = true; else if (s == "inletopen") f.inOpen = true; else if (s == "zoneclosed") f.zvClosed = 2; else if (s == "phdrift") f.phDrift = .6f; else if (s == "ecwrong") f.ecGain = .6f; else if (s == "overdose") f.overdose = 2; else if (s == "overfill") f.ltStuck = 10; else if (s == "leak") f.leak = true; else if (s == "dry") f.dry = true; else if (s == "zonelost") f.zoneLost = 0; else if (s == "lowbattery") f.volts = 21; else if (s == "nowater") f.noWater = true; else if (s == "welded") f.ssrInlet = true; } }
    Inputs in = p.sense(); for (int i = 0; i < speed * 2; i++) { t += 100; in = p.sense(); in.reset = reset; c.tick(t, in); p.step(c.out, .1f, 1.0f); } reset = false;   // 5 frames per second
    json(c, p, in, t / 3.6e6, speed); usleep(200000); } }
