/* Bench rig for the Version 3 dosing test. Arduino Mega 2560, no extra libraries. MIT license.
   Runs one dosing pump at a time, and reads the tank scale, two flow meters and up to four probes.
   It is a test tool. It is not the machine's controller and has none of the machine's protections.

   Type commands in the Serial Monitor, 115200 baud, line ending "Newline". Pumps are A, B, C, D (acid) and U (pH up).
     A 52          dose 52 mL with pump A
     run U 1.2     run pump U at 1.2 mL/min until x is sent
     x             stop the pump
     cal A 52 50.8 pump A was asked for 52 mL and gave 50.8: correct it
     rpm A 330     speed of pump A, turns a minute
     v 1 1         valve 1 on;  v 1 0  valve 1 off
     tare          the scale reads zero now
     span 5.000    5.000 kg lie on the scale now
     addr 1 3      give the probe at address 1 the new address 3 (then switch its power off and on)
     log 1         one line of readings every second;  log 0  stops
     zero          flow totals back to zero
     ?             settings

   Probe addresses: 1 pH at the outlet, 2 strength (EC) at the outlet, 3 pH in the tank, 4 strength in the tank. */
#include <Wire.h>
#include <EEPROM.h>

const byte NP = 5, NV = 3;
const char NAME[NP + 1] = "ABCDU";
const byte STEP_PIN[NP] = {22, 24, 26, 28, 30}, DIR_PIN[NP] = {23, 25, 27, 29, 31}, VALVE_PIN[NV] = {40, 41, 42};
const byte ESTOP_PIN = 4, FLOW_PIN[2] = {2, 3}, RS485_DIR = 17;   // probes on Serial1 (pins 18 and 19), scale on pins 20 and 21
const float STEPS_PER_TURN = 1600;      // set the same on every driver
const float ML_PER_TURN[NP] = {1.20, 1.20, 1.20, 0.236, 0.016};   // makers' tables: Kamoer KCM-B253 (A, B, C), KCM-B196 (D), Boxer 9QX with 0.5 mm tube (U)
const float PULSES_PER_L = 2200;        // flow meter FT-110 173934-C, check with a bucket
const unsigned long LONGEST_MS = 240000; // no single dose may run longer

struct Settings { unsigned int magic; float stepsPerMl[NP], rpm[NP], kgPerCount; long zero; } s;

volatile unsigned long stepsLeft = 0, stepsDone = 0, flowCount[2] = {0, 0};
volatile bool endless = false;
volatile uint8_t* stepPort; uint8_t stepMask;
float hz = 0, goalHz = 0; char turning = -1; unsigned long startMs, rampMs, logMs, doseSteps; bool logging = false, scaleOk = false, estopWas = false;
char line[40]; byte len = 0;

ISR(TIMER1_COMPA_vect) {
  if (!endless && stepsLeft == 0) return;
  *stepPort |= stepMask; delayMicroseconds(4); *stepPort &= ~stepMask;
  stepsDone++; if (!endless) stepsLeft--;
}
void flow0() { flowCount[0]++; }
void flow1() { flowCount[1]++; }

void setHz(float f) { hz = f; unsigned long top = (unsigned long)(2000000.0 / f); byte cs = _BV(CS11); if (top > 65535UL) { top = (unsigned long)(62500.0 / f); cs = _BV(CS12); if (top > 65535UL) top = 65535UL; }
  noInterrupts(); OCR1A = (unsigned int)(top - 1); if (TCNT1 >= OCR1A) TCNT1 = 0; TCCR1B = _BV(WGM12) | cs; interrupts(); }
void halt(const __FlashStringHelper* why) {
  TIMSK1 = 0; endless = false; if (turning < 0) return; noInterrupts(); unsigned long n = stepsDone; stepsLeft = 0; interrupts();
  Serial.print(NAME[(byte)turning]); Serial.print(F(" stopped: ")); Serial.print(why); Serial.print(F(", ")); Serial.print(n / s.stepsPerMl[(byte)turning], 2); Serial.print(F(" mL by steps, ")); Serial.print((millis() - startMs) / 1000.0, 1); Serial.println(F(" s")); turning = -1; }
void start(byte p, float ml, float mlMin) {     // mlMin 0: the pump's own speed; ml 0: until x
  if (turning >= 0) { Serial.println(F("refused: a pump is running")); return; }
  if (digitalRead(ESTOP_PIN)) { Serial.println(F("refused: stop button is pressed or its wire is off")); return; }
  float top = s.rpm[p] / 60 * STEPS_PER_TURN; goalHz = mlMin > 0 ? mlMin / 60 * s.stepsPerMl[p] : top;
  if (goalHz > 600.0 / 60 * STEPS_PER_TURN || goalHz < 0.5) { Serial.println(F("refused: speed out of range")); return; }
  if (ml * s.stepsPerMl[p] / goalHz * 1000 > LONGEST_MS) { Serial.println(F("refused: this dose would take too long")); return; }
  stepPort = portOutputRegister(digitalPinToPort(STEP_PIN[p])); stepMask = digitalPinToBitMask(STEP_PIN[p]);
  doseSteps = (unsigned long)(ml * s.stepsPerMl[p] + 0.5); stepsLeft = doseSteps; stepsDone = 0; endless = ml <= 0; turning = p; startMs = rampMs = millis();
  setHz(min(goalHz, 400.0f)); TCNT1 = 0; TIFR1 = _BV(OCF1A); TIMSK1 = _BV(OCIE1A);
}

// ---- scale chip NAU7802 at address 0x2A
void nauWrite(byte r, byte v) { Wire.beginTransmission(0x2A); Wire.write(r); Wire.write(v); Wire.endTransmission(); }
int nauRead(byte r) { Wire.beginTransmission(0x2A); Wire.write(r); if (Wire.endTransmission()) return -1; if (Wire.requestFrom(0x2A, 1) != 1) return -1; return Wire.read(); }
bool nauWait(byte r, byte mask, byte want, unsigned int ms) { unsigned long t = millis(); while (millis() - t < ms) { int v = nauRead(r); if (v >= 0 && (v & mask) == want) return true; } return false; }
bool nauStart() {
  nauWrite(0x00, 0x01); delay(2); nauWrite(0x00, 0x06); if (!nauWait(0x00, 0x08, 0x08, 200)) return false;   // reset, power up, ready
  nauWrite(0x00, 0x96); nauWrite(0x01, 0x27); nauWrite(0x02, 0x00); nauWrite(0x15, 0x30); nauWrite(0x1C, 0x80);   // 3.3 V for the load cell, gain 128, 10 readings a second
  delay(600); nauWrite(0x02, 0x04); return nauWait(0x02, 0x04, 0x00, 1000);                                       // own calibration
}
bool counts(byte n, long& out) { float sum = 0; for (byte i = 0; i < n; i++) { if (!nauWait(0x00, 0x20, 0x20, 400)) return false; Wire.beginTransmission(0x2A); Wire.write(0x12); if (Wire.endTransmission()) return false; if (Wire.requestFrom(0x2A, 3) != 3) return false; long v = (long)(int8_t)Wire.read() << 16; v |= (long)Wire.read() << 8; v |= Wire.read(); sum += v / (float)n; } out = (long)sum; return true; }

// ---- probes, Modbus RTU, 9600 baud
unsigned int crc(const byte* p, byte n) { unsigned int c = 0xFFFF; while (n--) { c ^= *p++; for (byte i = 0; i < 8; i++) c = c & 1 ? (c >> 1) ^ 0xA001 : c >> 1; } return c; }
byte talk(byte* q, byte n, byte* a, byte want) {
  unsigned int c = crc(q, n); q[n++] = c & 255; q[n++] = c >> 8; while (Serial1.read() >= 0) {} digitalWrite(RS485_DIR, HIGH); Serial1.write(q, n); Serial1.flush(); digitalWrite(RS485_DIR, LOW);
  byte got = 0; unsigned long t = millis(); while (got < want && millis() - t < 200) if (Serial1.available()) { a[got++] = Serial1.read(); }
  return got == want && crc(a, want - 2) == (unsigned int)(a[want - 2] | a[want - 1] << 8) && a[0] == q[0] ? got : 0; }
bool probe(byte adr, float& value) { bool ec = adr == 2 || adr == 4; byte q[10] = {adr, 4, 0, 0, 0, (byte)(ec ? 3 : 2)}, a[12], n = ec ? 6 : 4; if (!talk(q, 6, a, 5 + n) || a[1] != 4 || a[2] != n) return false; value = ec ? (a[7] << 8 | a[8]) * 0.001 : (a[5] << 8 | a[6]) * 0.01; return true; }

void help() {
  Serial.println(F("pump, steps per mL, rpm")); for (byte i = 0; i < NP; i++) { Serial.print(NAME[i]); Serial.print(F(", ")); Serial.print(s.stepsPerMl[i], 1); Serial.print(F(", ")); Serial.println(s.rpm[i], 0); }
  Serial.println(scaleOk ? F("scale found") : F("no scale")); Serial.println(digitalRead(ESTOP_PIN) ? F("stop button: PRESSED") : F("stop button: ready")); }
void save() { EEPROM.put(0, s); }
void readings() {
  Serial.print(F("log,")); Serial.print(millis() / 1000.0, 1); long c; Serial.print(','); if (scaleOk && counts(2, c)) Serial.print((c - s.zero) * s.kgPerCount, 4);
  for (byte a = 1; a <= 4; a++) { float v; Serial.print(','); if (probe(a, v)) Serial.print(v, a & 1 ? 2 : 3); }
  static unsigned long was[2] = {0, 0}, wasMs = 0; unsigned long now = millis(); for (byte i = 0; i < 2; i++) { noInterrupts(); unsigned long n = flowCount[i]; interrupts(); if (n < was[i]) was[i] = 0; Serial.print(','); Serial.print((n - was[i]) / PULSES_PER_L * 60000.0 / max(1UL, now - wasMs), 2); Serial.print(','); Serial.print(n / PULSES_PER_L, 3); was[i] = n; } wasMs = now; Serial.println(); }

int pumpOf(const char* w) { if (!w || !w[0] || w[1]) return -1; const char* p = strchr(NAME, toupper(w[0])); return p ? p - NAME : -1; }
void command() {
  char* w = strtok(line, " "); if (!w) return; char* a = strtok(NULL, " "); char* b = strtok(NULL, " "); char* c = strtok(NULL, " "); float fa = a ? atof(a) : 0, fb = b ? atof(b) : 0, fc = c ? atof(c) : 0; int p = pumpOf(w), pa = pumpOf(a);
  if (!strcmp(w, "x")) halt(F("by hand"));
  else if (p >= 0 && fa > 0) start(p, fa, 0);
  else if (!strcmp(w, "run") && pa >= 0 && fb > 0) start(pa, 0, fb);
  else if (!strcmp(w, "cal") && pa >= 0 && fb > 0 && fc > 0 && fb / fc > 0.33 && fb / fc < 3) { s.stepsPerMl[pa] *= fb / fc; save(); help(); }
  else if (!strcmp(w, "rpm") && pa >= 0 && fb >= 1 && fb <= 600) { s.rpm[pa] = fb; save(); help(); }
  else if (!strcmp(w, "v") && fa >= 1 && fa <= NV && b) { if (fb > 0 && digitalRead(ESTOP_PIN)) { Serial.println(F("refused: stop button is pressed or its wire is off")); return; } digitalWrite(VALVE_PIN[(byte)fa - 1], fb > 0); Serial.println(F("ok")); }
  else if (!strcmp(w, "tare")) { long n; if (scaleOk && counts(20, n)) { s.zero = n; save(); Serial.println(F("ok")); } else Serial.println(F("no scale")); }
  else if (!strcmp(w, "span") && fa > 0) { long n; if (scaleOk && counts(20, n) && labs(n - s.zero) > 1000) { s.kgPerCount = fa / (n - s.zero); save(); Serial.println(F("ok")); } else Serial.println(F("refused: no scale or too little weight")); }
  else if (!strcmp(w, "addr") && fa >= 1 && fb >= 1 && fa < 248 && fb < 248) { byte q[14] = {(byte)fa, 0x10, 2, 0, 0, 2, 4, 0, (byte)fb, 0, 3}, r[8]; Serial.println(talk(q, 11, r, 8) ? F("ok, now switch the probe off and on") : F("no answer")); }
  else if (!strcmp(w, "log")) { logging = fa > 0; if (logging) Serial.println(F("log,s,tank_kg,outlet_pH,outlet_EC,tank_pH,tank_EC,water_Lmin,water_L,batch_Lmin,batch_L")); }
  else if (!strcmp(w, "zero")) { noInterrupts(); flowCount[0] = flowCount[1] = 0; interrupts(); Serial.println(F("ok")); }
  else if (!strcmp(w, "?")) help();
  else Serial.println(F("not understood"));
}

void setup() {
  Serial.begin(115200); Serial1.begin(9600); pinMode(RS485_DIR, OUTPUT); pinMode(ESTOP_PIN, INPUT_PULLUP);
  for (byte i = 0; i < NP; i++) { pinMode(STEP_PIN[i], OUTPUT); pinMode(DIR_PIN[i], OUTPUT); } for (byte i = 0; i < NV; i++) pinMode(VALVE_PIN[i], OUTPUT);
  for (byte i = 0; i < 2; i++) pinMode(FLOW_PIN[i], INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN[0]), flow0, FALLING); attachInterrupt(digitalPinToInterrupt(FLOW_PIN[1]), flow1, FALLING);
  TCCR1A = 0; TIMSK1 = 0; EEPROM.get(0, s);
  if (s.magic != 0x4E34) { s.magic = 0x4E34; for (byte i = 0; i < NP; i++) { s.stepsPerMl[i] = STEPS_PER_TURN / ML_PER_TURN[i]; s.rpm[i] = i < 4 ? 250 : 190; } s.kgPerCount = 1e-5; s.zero = 0; save(); }   // first guess from the makers' tables; cal replaces it
  Wire.begin(); Wire.setWireTimeout(5000, true); Wire.setClock(100000); scaleOk = nauStart(); Serial.println(F("Bench rig ready")); help();
}
void loop() {
  bool e = digitalRead(ESTOP_PIN); if (e && turning >= 0) halt(F("stop button")); if (e && !estopWas) for (byte i = 0; i < NV; i++) digitalWrite(VALVE_PIN[i], LOW); estopWas = e;
  if (turning >= 0) { unsigned long now = millis(); if (hz < goalHz && now - rampMs >= 5) { rampMs = now; setHz(min(goalHz, hz + 200)); }
    noInterrupts(); unsigned long left = stepsLeft; interrupts(); if (!endless && left == 0) halt(F("dose done")); else if (!endless && now - startMs > LONGEST_MS + 5000) halt(F("too long")); }
  while (Serial.available()) { char ch = Serial.read(); if (ch == '\n' || ch == '\r') { line[len] = 0; if (len) command(); len = 0; } else if (len < sizeof line - 1) line[len++] = ch; }
  if (logging && millis() - logMs >= 1000) { logMs = millis(); readings(); }
}
