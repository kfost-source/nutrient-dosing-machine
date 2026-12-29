# Fan alarm for the control box
26 December 2026. On paper and in simulation only. Millimetres, finished model coordinates, for the model in `cad/layout-3`.

## How it notices
The filter fan (Rittal 3237.724) has two wires and its data sheet names no alarm output. A sensor on the fan would also miss a blocked filter.
So the controller compares two temperatures: the air right above the top controller (**TT-P**, moved) and the air the fan takes in (**TT-R**, new).

| Air through the box | Box warmer than room by (calculated, 5 to 95%) | Message |
|---|---|---|
| 15 m3/h, clean filters | 5 to 7 C, 7 C in busy hours | none |
| 7.5 m3/h | 8 to 11 C | sometimes |
| 5 m3/h, very dirty filters | 10 to 13 C | nearly always |
| none, fan stopped | 20 to 30 C in any room | always |
| 15 m3/h with full sun on the door, no shield | 10 to 13 C | nearly always, and rightly |

After a fan stops, the 10 C are reached in about 20 to 45 minutes. In a 40 C room the air reaches 50 C in about 15 to 35 minutes, so there the second line speaks first.

## What the machine does
| When | What | Lamp | Batches |
|---|---|---|---|
| Box more than 10 C above the room for 10 minutes, or a room sensor that is cut, shorted or swapped with the other | "Control box fan or filter" | amber | go on |
| Air at the top controller above **49 C** (was 50, sensor lower down) | "Too hot or too cold to run" | amber | the one in hand is finished, no new one until it is below 47 C |
| Above **55 C** for a minute | "Control box is too hot": switch off at the main switch | red, horn every 10 s | none |
| Box sensor cut | counts as too hot | amber | no new one |

The messages go away by themselves after the repair. If heat stops the controller itself, the watchdog relay takes the power from pumps and valves, as before.
**Limits:** a sensor that drifts slowly is not noticed. The monthly safety test should compare both readings with a thermometer. Our own board PLC-1
has its own two-pin plug J101 for TT-R (GPIO46) since revision D of 27 December 2026, so its fan check works too. Tested on a simulated chip only.

## Parts and places
| | TT-P box sensor (moved) | TT-R room sensor (new) |
|---|---|---|
| Part | NTC 10 kohm, B 3950 to 3977, 1%, steel sleeve with lead, for example TEWA TT05-10KC3-1S-T105-1500 | the same |
| Sleeve, size assumed 6 x 30 | lying along x: x 78 to 108, y 152 to 158, z 942 to 948, in free air 13 above PLC-1 | lying along x: x 63 to 93, y 90 to 96, z 392 to 398, outside under the box floor, beside the fan |
| Held by | clip on a 25 mm stem from the back panel (x 133), at x 105 to 133, y 150 to 160, z 940 to 950 | P-clip with one M4 screw into the box floor (z 403.7) at x 78, y 93 |
| Lead | along the duct at y 203 to 228 to PLC-1.1 | through an M12 cable gland in the box floor, hole 12.5, center x 42, y 94, then up the y 80 wall to PLC-1.1 |
| Terminal | module 1 (PLC-1.1), input 4, as today | module 1, input 5 |
| Feed | +12 V from PS-03; 2.2 kohm from the input to 0 V | the same, its own 2.2 kohm |
| Weight | 0.02 kg | 0.02 kg, gland 0.01 kg |

- `TE-1 box temperature sensor` in the model (a rail unit at x 72 to 125, y 232 to 250, z 754 to 844, 0.12 kg) is the old idea of TT-P. Take it out; the sleeve replaces it.
- With the power supply PS-01 on the cart: **nothing within 40 mm under the fan** (x 19 to 137, y 106 to 224, z 345 to 385). In the older model the
  wall plug (to z 381), the mains cord (to z 362) and its hook (to z 367) stood there. They go below z 340 or outside that square.
- The room sensor must not touch the supply, its cord or a warm wall.
