#pragma once
#include "Arduino.h"
struct EthernetClient { operator bool(); uint8_t connected(); }; struct EthernetServer { EthernetServer(uint16_t); void begin(); EthernetClient available(); }; struct EthC { int begin(uint8_t*, IPAddress); }; extern EthC Ethernet;
