// What stands behind the terminals on a PC: a clock, wires, two data lines, a memory chip, and the simulated machine of ../../sim. Test only.
#pragma once
#include "plant.h"
#include "zone_kit.h"
#include <chrono>
#include <deque>
#include <new>
#include <time.h>
struct Wire { std::deque<std::pair<uint64_t, uint8_t> > rx; };                                 // bytes with the time at which each is complete
struct FakeOpta { bool in[8] = {false}; void (*isr[8])() = {0}; bool relay[4] = {false}, led[4] = {false}; bool out[4][8] = {{false}}; float ex[16] = {0}; int modules = 4; bool moduleDead[4] = {false}; Wire line; long baud = 9600; uint32_t postUs = 0; std::string toUsb, fromUsb; std::string usbAll; bool usbKeep = false; bool usbStuck = false; std::deque<std::vector<uint8_t> > udpIn; std::vector<uint8_t> flash = std::vector<uint8_t>(6 << 20, 0x5A); int flashFail = 0; int cutWrite = -1; uint32_t erases = 0; int busyErase = 0; uint32_t bootMs = 0; long rtc = 0; uint64_t rtcAt = 0; uint32_t kicks = 0; int id = 0; };
static uint64_t simUs = 0; static void advance(uint64_t us); static void onLine(FakeOpta& o, const std::vector<uint8_t>& b); static void onCable(FakeOpta& from, const std::vector<uint8_t>& b);
