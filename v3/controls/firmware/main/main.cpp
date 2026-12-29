// Main controller of the prototype: Arduino Opta RS485 (AFX00001) with four solid-state output modules (AFX00006). This file only joins terminals to ../machine.h. Never run on a real controller.
//   Opta I1 to I3   FT-01, FT-02, FT-03   pulses. The meters pull to 0 V, so each needs 2.2 kohm from its signal wire to +24 V
//   Opta I4 to I8   LSHH-M, LS-T, SR-1, S1, wand trigger S3 (through 4.7 kohm)
//   module 1 to 4   outputs Q1 to Q8, Q9 to Q16, Q17 to Q24, Q25. The Opta's own four relays stay free
//   module 1 I1     "all well" contact of the safety controller      I2  pressure switch PT-01
//   module 1 I5     TT-R (the same kind of sensor as TT-P, outside under the box beside the fan) from +12 V, 2.2 kohm to 0 V
//   module 1 I3     supply before the converter through 2.2 kohm, 2.2 kohm to 0 V      I4  TT-P (10 kohm NTC) from +12 V, 2.2 kohm to 0 V
//   RS-485          one line for everything, 38,400 baud: SB-1, WB-1, LT-W and LT-A to C; through the isolating hub the probes on one branch and the crop kits on the other
//   Ethernet        one short cable straight to the safety controller, never into a network      USB  the screen computer
#include <Arduino.h>
#include <ArduinoRS485.h>
#include <OptaBlue.h>
#include <Ethernet.h>
#include <EthernetUdp.h>
#include <BlockDevice.h>
#include <MBRBlockDevice.h>
#include <mbed.h>
#include "machine.h"
using namespace Opta;
static const uint32_t BAUD = 38400;                                                          // the probes' highest speed, so all boards are set to it in the prototype
static volatile uint32_t pulses[3], pulseAt[3];
template <int N> static void pulse() { uint32_t t = micros(); if (t - pulseAt[N] > 900) { pulses[N]++; pulseAt[N] = t; } }   // the fastest flow gives one every 3.4 ms; closer ones are interference
static volatile bool noAnswer = false; template <class... A> static void failed(A...) { noAnswer = true; }
// messages to and from the two slow neighbours are passed over in these boxes, because each has a thread of its own: a screen computer that stops reading or a pulled cable can hold up its thread, never the controller
static char textOut[6144], lineIn[48]; static volatile int textN = 0, lineN = 0; static uint8_t osOut[16], osIn[16]; static volatile int osOutN = 0, osInN = 0;
struct Hw {
  mbed::BlockDevice* disk = 0; bool memory = false, modules = false;
  uint32_t ms() const { return millis(); }
  uint32_t wall() const { time_t t = time(NULL); return t > 1700000000 ? (uint32_t)t : 0; } void setWall(uint32_t t) { set_time(t); }
  void begin() { for (int i = 0; i < 8; i++) pinMode(A0 + i, INPUT); attachInterrupt(digitalPinToInterrupt(A0), pulse<0>, FALLING); attachInterrupt(digitalPinToInterrupt(A1), pulse<1>, FALLING); attachInterrupt(digitalPinToInterrupt(A2), pulse<2>, FALLING); analogReadResolution(12);
    RS485.begin(BAUD); RS485.setDelays(50, 11000000UL / BAUD); RS485.receive();             // the last byte needs its time on the wire before the line is let go. Without this pause Opta owners report damaged check sums
    OptaController.begin(); modules = OptaController.getExpansionNum() == 4; for (int i = 0; i < 4 && modules; i++) { DigitalStSolidExpansion e = OptaController.getExpansion(i); if (!e) modules = false; else e.setFailedCommCb(failed); }
    static mbed::MBRBlockDevice part(mbed::BlockDevice::get_default_instance(), 4); disk = &part; memory = part.init() == 0; }     // the free 7 MB part of the memory chip; used without a file system: 256 KB for the state, then 5 MB for the diary
  bool read(ndmf::Pins& p) { if (!modules) return false; noInterrupts(); for (int i = 0; i < 3; i++) p.pulses[i] = pulses[i]; interrupts(); p.dogs = 0; p.highDry = digitalRead(A3) == HIGH; p.trayDry = digitalRead(A4) == HIGH; p.safety = digitalRead(A5) == HIGH; p.reset = digitalRead(A6) == HIGH; p.wand = digitalRead(A7) == HIGH;
    noAnswer = false; DigitalStSolidExpansion e = OptaController.getExpansion(0); e.updateAnalogInputs(); p.osFine = e.pinVoltage(0) > 6; p.press = e.pinVoltage(1) > 6; const float low = 2.2f * 5.85f / (2.2f + 5.85f);          // the input itself is 5.85 kohm
    p.busV = e.pinVoltage(2) * (2.2f + low) / low; auto ntc = [&](int k) { float v = e.pinVoltage(k); if (v < .2f) return 99.f; float r = low * (12 / fminf(v, 11.9f) - 1); return 1 / (1 / 298.15f + logf(r / 10) / 3950) - 273.15f; }; p.boxC = ntc(3); p.roomC = ntc(4); return !noAnswer; }   // a sensor that is not there counts as too hot
  // every module is written and then asked something, because a write alone is not answered
  bool write(const bool* q) { if (!modules) return false; noAnswer = false; for (int m = 0; m < 4; m++) { DigitalStSolidExpansion e = OptaController.getExpansion(m); if (!e) return false; for (int k = 0; k < 8; k++) { int n = m * 8 + k; e.digitalWrite(k, n < ndmf::NQ && q[n] ? HIGH : LOW); } e.updateDigitalOutputs(); e.updateDigitalInputs(); } return !noAnswer; }
  void send(int, const uint8_t* b, int n) { while (RS485.available()) RS485.read(); RS485.noReceive(); RS485.beginTransmission(); RS485.write(b, n); RS485.endTransmission(); RS485.receive(); }
  int receive(int, uint8_t* b, int most) { int n = 0; while (n < most && RS485.available()) b[n++] = (uint8_t)RS485.read(); return n; }
  void osSend(const uint8_t* b, int n) { if (osOutN) return; memcpy(osOut, b, n); osOutN = n; }
  int osReceive(uint8_t* b, int most) { int n = osInN; if (n <= 0 || n > most) { osInN = 0; return 0; } memcpy(b, osIn, n); osInN = 0; return n; }
  bool read(uint32_t at, void* to, int n) { return memory && disk->read(to, at, n) == 0; } bool write(uint32_t at, const void* from, int n) { return memory && disk->program(from, at, n) == 0; } bool erase(uint32_t at) { return memory && disk->erase(at, 4096) == 0; }
};
static Hw hw; static ndmf::Machine<Hw> machine(hw, ndmf::ONE_LINE); static uint32_t told = 0; static rtos::Thread screenThread(osPriorityBelowNormal), cableThread(osPriorityBelowNormal);
// the screen computer: a line of text in, a line of JSON out twice a second
static void screenStep() { static char l[48]; static int n = 0; if (textN) { Serial.write((const uint8_t*)textOut, textN); textN = 0; } while (!lineN && Serial.available()) { int c = Serial.read(); if (c == '\n' || c == '\r') { if (n > 0 && n < 47) { memcpy(lineIn, l, n); lineIn[n] = 0; lineN = n; } n = 0; } else if (n < 47) l[n++] = (char)c; } }   // a line that is too long is thrown away as a whole
static EthernetUDP udp; static byte mac[6] = {0x02, 0x4E, 0x44, 0x4D, 0x03, 0x01}; static const IPAddress HERE(10, 77, 3, 1), THERE(10, 77, 3, 2); static const uint16_t PORT = 4703;
static void cableStep() { if (osOutN) { udp.beginPacket(THERE, PORT); udp.write(osOut, osOutN); udp.endPacket(); osOutN = 0; } uint8_t b[16]; int n; while ((n = udp.parsePacket()) > 0) { bool from = udp.remoteIP() == THERE; n = udp.read(b, sizeof b); if (from && n > 0 && !osInN) { memcpy(osIn, b, n); osInN = n; } } }
static void screenLoop() { for (;;) { screenStep(); rtos::ThisThread::sleep_for(std::chrono::milliseconds(10)); } }
static void cableLoop() { Ethernet.begin(mac, HERE); udp.begin(PORT); for (;;) { cableStep(); rtos::ThisThread::sleep_for(std::chrono::milliseconds(10)); } }
void setup() { Serial.begin(115200); hw.begin(); bool dog = mbed::ResetReason::get() == RESET_REASON_WATCHDOG;   // Opta owners report that this always reads "unknown"; then a restart is shown as a power cut, which is just as safe
  machine.begin(dog); screenThread.start(screenLoop); cableThread.start(cableLoop); mbed::Watchdog::get_instance().start(5000); }
void loop() { machine.poll(); if (lineN) { machine.command(lineIn); lineN = 0; } if (machine.pageWaits && !textN) { ndmf::Text t(textOut, sizeof textOut); machine.page(t); if (!t.full) textN = t.n; } if (millis() - told >= 500 && !textN) { told = millis(); ndmf::Text t(textOut, sizeof textOut); machine.status(t); if (!t.full) textN = t.n; } mbed::Watchdog::get_instance().kick(); delay(1); }
