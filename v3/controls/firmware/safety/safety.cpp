// Safety controller of the prototype: a second Arduino Opta RS485 (AFX00001) in place of our board OS-1. This file only joins terminals to ../safety.h. Never run on a real controller.
//   I1  FT-01, the same wire as at the main controller      I2  tray sensor LS-T, the same wire      I3  24 V on the line to IV-01      I4  second contact of K4      I5  reset button S1
//   relay 1  coil of K4      relay 2  this is K5: supply of both house valves      relay 3  free      relay 4  closed while all is well, to the main controller
//   RS-485   probes AT-03 (address 1) and AT-04 (address 2) alone, 9,600 baud      Ethernet  one short cable straight to the main controller
#include <Arduino.h>
#include <ArduinoRS485.h>
#include <Ethernet.h>
#include <EthernetUdp.h>
#include <mbed.h>
#include "safety.h"
static volatile uint32_t pulses, pulseAt; static void pulse() { uint32_t t = micros(); if (t - pulseAt > 900) { pulses++; pulseAt = t; } }
static uint8_t osOut[16], osIn[16]; static volatile int osOutN = 0, osInN = 0;
struct Hw {
  uint32_t ms() const { return millis(); }
  void begin() { for (int i = 0; i < 8; i++) pinMode(A0 + i, INPUT); const int r[4] = {D0, D1, D2, D3}, l[4] = {LED_D0, LED_D1, LED_D2, LED_D3}; for (int i = 0; i < 4; i++) { pinMode(r[i], OUTPUT); digitalWrite(r[i], LOW); pinMode(l[i], OUTPUT); } attachInterrupt(digitalPinToInterrupt(A0), pulse, FALLING); RS485.begin(9600); RS485.setDelays(50, 1150); RS485.receive(); }
  void read(ndmf::SafePins& p) { noInterrupts(); p.pulses = pulses; interrupts(); p.trayDry = digitalRead(A1) == HIGH; p.inlet = digitalRead(A2) == HIGH; p.k4Seen = digitalRead(A3) == HIGH; p.reset = digitalRead(A4) == HIGH; }
  void write(bool k4, bool k5, bool fine, bool red) { digitalWrite(D0, k4 ? HIGH : LOW); digitalWrite(D1, k5 ? HIGH : LOW); digitalWrite(D3, fine ? HIGH : LOW); digitalWrite(LED_D0, k4 ? HIGH : LOW); digitalWrite(LED_D1, k5 ? HIGH : LOW); digitalWrite(LED_D2, red ? HIGH : LOW); digitalWrite(LED_D3, fine ? HIGH : LOW); }
  void send(const uint8_t* b, int n) { while (RS485.available()) RS485.read(); RS485.noReceive(); RS485.beginTransmission(); RS485.write(b, n); RS485.endTransmission(); RS485.receive(); }
  int receive(uint8_t* b, int most) { int n = 0; while (n < most && RS485.available()) b[n++] = (uint8_t)RS485.read(); return n; }
  void osSend(const uint8_t* b, int n) { if (osOutN) return; memcpy(osOut, b, n); osOutN = n; }
  int osReceive(uint8_t* b, int most) { int n = osInN; if (n <= 0 || n > most) { osInN = 0; return 0; } memcpy(b, osIn, n); osInN = 0; return n; }
};
static Hw hw; static ndmf::Safety<Hw> safety(hw); static rtos::Thread cableThread(osPriorityBelowNormal);
static EthernetUDP udp; static byte mac[6] = {0x02, 0x4E, 0x44, 0x4D, 0x03, 0x02}; static const IPAddress HERE(10, 77, 3, 2), THERE(10, 77, 3, 1); static const uint16_t PORT = 4703;
static void cableStep() { if (osOutN) { udp.beginPacket(THERE, PORT); udp.write(osOut, osOutN); udp.endPacket(); osOutN = 0; } uint8_t b[16]; int n; while ((n = udp.parsePacket()) > 0) { bool from = udp.remoteIP() == THERE; n = udp.read(b, sizeof b); if (from && n > 0 && !osInN) { memcpy(osIn, b, n); osInN = n; } } }
static void cableLoop() { Ethernet.begin(mac, HERE); udp.begin(PORT); for (;;) { cableStep(); rtos::ThisThread::sleep_for(std::chrono::milliseconds(10)); } }
void setup() { hw.begin(); safety.begin(); cableThread.start(cableLoop); mbed::Watchdog::get_instance().start(1000); }
void loop() { safety.poll(); mbed::Watchdog::get_instance().kick(); delay(1); }
