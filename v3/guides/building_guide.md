# Building guide, Nutrient Dosing Machine Version 3

**Nobody has built this machine yet.** This guide is the order worked out from the 3D model, the drawings and the simulated machine. Expect to find mistakes, write them down, and stop when something does not fit.

What you can do today: all eleven stages, because every program of the prototype is written now. But none of them has ever run on a real controller or board, only on a computer. Whoever builds the first machine needs someone who can read the programs and correct them at the bench.

Three people should look at this before work starts: a welder and a machinist at the sheets, and a qualified electrician at the wiring. The wire and fuse sizes come from calculated loads.

![The finished machine, outlet end](../pictures/layout-3/01-finished-outlet-end.jpg)

## How to use this guide
- Sheet numbers are the build drawings NDM3-002 to NDM3-305 in drawings/. Each part also has a STEP file with its shape.
- Tags like ZV-3 or AT-02 are the same in the parts list (v3_bom.csv), the plumbing and wiring diagrams (diagrams/) and on the machine's labels.
- Each stage ends with a check. Do not start the next stage before the check is passed.
- "Screen end" is the end with the control box. "Outlet end" is the other one, with the nine hose outlets. "Front" is the side with the door and the drip tray.

## Safety while building
- The empty machine weighs 168.8 kg. The frame alone is about 50 kg. Two people, and a hoist for anything heavier: straps under the base tubes, or the four lifting eyes with a spreader frame, so that each eye is pulled straight up. Older drawings showed folded channels at the top: do not lift such a frame by the eyes. Never lift the full machine by a handle.
- No power and no water until the stage says so. One person holds the plug.
- Goggles and gloves for the acid, also for 1 N. Keep the pH up bottle and the acid apart: together they foam.
- Deburr every edge that a hand can reach.

## Tools
Hand tools for M3 to M8 with a torque wrench, a ball-end key for M3, a tool for blind rivets and for rivet nuts M4, M5 and M6, a square and a flat table of 1.2 m, a tube cutter, PTFE tape, a crimp tool for wire ferrules and one for JST GH contacts, a multimeter, a laboratory supply 0 to 50 V with a current limit, a test pump with gauge for 6 bar, a measuring jug, a 5 kg and a 2 kg calibration weight.

Usual torque for stainless screws, not tested here: M3 on circuit boards 0.5 N m, M4 2, M5 4, M6 7, M8 17. Put a little anti-seize paste on stainless threads. Plastic threads by hand and one turn.

## Stage 1: buy and measure
| Step | What to do | Where to look |
|---|---|---|
| 1.1 | Order the parts for one machine. For a prototype take the lines marked "prototype" and "both": the bought controller and screen instead of boards PLC-1 and OS-1. | v3_bom.csv |
| 1.2 | Before anything is cut, go through the 17 points of "Measure before cutting" with the real parts in hand. The motor ball valves come first: they decide whether both rows of outlets fit. | README.md |
| 1.3 | Have the circuit boards made and stocked. The prototype needs SP-1, SB-1, WB-1, LD-1, seven LR-1, three LT and one LT-W. | electronics/, folder fabrication of each board |
| 1.4 | Build and try board SP-1 on the laboratory supply: it must let 24 V through and cut off at 18 V, at 33 V, at 50 V and with the wires reversed. | electronics/README.md |
| 1.5 | Load the programs of SB-1, WB-1 and the four level strips on the bench, one board at a time, and see the green light blink. Set the solder bridges of the strips first. | controls/boards/chip/README.md |
| 1.6 | Load the programs of the two bought controllers. This is their first build with the real tools, so expect to correct small things. | controls/firmware/README.md |
| 1.7 | Stick one level strip LT on a real black tank and try it with water. The whole idea of reading through the wall depends on this. | Sheet 301 |
| 1.8 | Make the owner's key for updates, and set up the screen computer: user, folders, service. | controls/update/README.md |

**Check:** a list with all 17 measured sizes, and every sheet that needs another hole is changed.

## Stage 2: make the metal parts
| Step | What to do | Sheets |
|---|---|---|
| 2.1 | Cut and drill the frame tubes. Turn and tap the bosses for the lifting eyes and handles, cut the end caps. | 101 to 113, 116, 181 to 183 |
| 2.2 | Turn and tap the 16 caster sleeves. Weld them into the base rails, undersides flat to each other within 1 mm. | 112, 115 |
| 2.3 | Weld the frame on a flat table, joints all round. Weld the bosses into the top crosses at both walls, and the end caps into the top rails. Diagonals of each side equal within 1.5 mm. Weld on the air pump brackets and the two tray end stops. Passivate. | 100, 144, 166, 167, 181 to 183 |
| 2.4 | Caster plates, ballast plate, handles with their flanges, threshold ramps. | 114, 117, 146, 150, 151, 188 |
| 2.5 | Shelves, tank cradle plate and the two weighing plates. | 120 to 124 |
| 2.6 | Skins, deck, outlet panel, bay divider and its brackets, acid cover, sun hood. | 130 to 134, 139, 148, 155 |
| 2.7 | Door frames and windows. | 135 to 138 |
| 2.8 | Drip tray: pan, front, handle, spacers, lugs. Place its side studs with the real slides in hand. | 140 to 143, 145 |
| 2.9 | Pump boxes, their hangers, pump rack, trays, brackets, care cabinet, standoffs, back panel. | 153, 154, 156, 157, 160, 161, 163 to 165, 168, 169, 174, 176 to 180, 184, 186, 191, 192 |
| 2.10 | Powder coat what the sheets say. Mask threads and the earth points. | Finish on each sheet |

**Check:** the drip tray holds water for 24 hours. A spray test leaves both pump boxes dry inside, with lid and gaskets on. All loose parts lie on their sheet and are ticked off.

## Stage 3: make the plastic parts
| Step | What to do | Sheets |
|---|---|---|
| 3.1 | Dosing manifold MX-01 and the two outlet manifolds MF-01. Finish the short 1/8 in threads with a bottoming tap. No burrs inside. | 201, 202, 208 |
| 3.2 | Flow cell FC-01 and outlet cell OC-01 from acrylic. Try the real probes in their holes first. Anneal after machining, or they can crack. | 203, 204 |
| 3.3 | Water tank TK-W. The overflow slot sets the air gap: never close it. | 205 |
| 3.4 | Rinse ball, wand, bottles and their cups, calibration cups, work top mat, recess cups of the stop button and the main switch, caps of the two level switches. | 206, 207, 211 to 213, 162, 152, 175, 185, 187 |
| 3.5 | Filler plates for A, B and C, each with its own shape, and the three collars. | 170 to 173 |
| 3.6 | Leak sensor for the tray, with its 47 kilo-ohm resistor at the sensor end. | 302 |

**Check:** each manifold holds 6 bar of water for 10 minutes with all ports plugged. The wand tip goes through all three fillers. An A pack does not go into the B or C filler.

## Stage 4: frame on wheels
| Step | What to do | Sheets and parts |
|---|---|---|
| 4.1 | Turn the frame upside down on blankets. Bolt the ballast plate under the base rails with 12 M6 screws into the rivet nuts. | 117, 112, FR-03 |
| 4.2 | Each corner: caster plate with four countersunk M8 screws into the sleeves, then rubber pad and caster with M8. | 114, 115, CA-02, casters CA |
| 4.3 | Turn it over with four people or a hoist. Lock all four casters. | |
| 4.4 | Screw the four lifting eyes into the bosses, over the deck, and the handles last of all, in stage 9. | HD-01, LE-01 |

**Check:** all four wheels touch the floor. Each lock holds both the wheel and the turning. The frame is square and does not rock.

![Caster with its plate and rubber pad](../pictures/layout-3/12-caster.jpg)

## Stage 5: water parts in the lower half
Work from the inside to the outside. Do not tighten tube fittings before the next part is in place.

| Step | What to do | Sheets and parts |
|---|---|---|
| 5.1 | Screw the load cell WT-01 onto the shelf over the scale beam with button head screws from below. A cap screw head would hit the tray. Fit the weighing plate and set the four stops so they do not touch. | 113, 120, 123, FR-02, WT-01 |
| 5.2 | Screw both flow cells down from below, four M5 x 12 each. | 203, 204, FC-01, OC-01 |
| 5.3 | Bolt the shelf to the frame. Fix the small box of board WB-1 behind the scale with two M4 x 16 screws from below. Its lid faces the rear. | 120, WB-1 |
| 5.4 | On the bench: screw ZV-1 to ZV-9 and SV-01 to the two manifolds with PTFE tape, plug the ends, fit pressure switch PT-01 on top of the upper one. Bolt both manifolds to the bay divider with eight M6 x 45 screws and 2.5 mm spacers. | 134, 202, 208, ZV-1 to ZV-9, SV-01, PT-01 |
| 5.5 | Put the bay divider in with its four brackets. Put the outlet panel on with the nine bulkhead fittings and join each one to its valve, with its check valve. | 133, 148, OUT-1 to OUT-9, CK-C, CV-W and nine outlets |
| 5.6 | Pumps P-01 and P-02 on their rubber feet, P-02 on its rack. | 165, P-01, P-02 |
| 5.7 | Water inlet from right to left: hose connector BH-02, strainer ST-01 with the bowl down, valve IV-01, meter FT-01, then the spout over the water tank TK-W. The water must fall through free air: the end of the spout at least 40 mm above the top rim of the tank. Measure it. At the house tap, in the order of the water: backflow preventer BF-1, then valve SV-S. BF-1 needs hose thread adapters, and a tube from its vent to a drain, with air between the tube and the drain. Never plug the vent. Ask the local plumbing inspector whether this is enough. | 205, BF-1, SV-S, BH-02, ST-01, IV-01, FT-01 |
| 5.8 | Mixing tank TK-M on the weighing plate, with outlet, mixing jet MX-02, return, rinse ball and the two high switches LSHH-M, each under its cap on the lid. Mark them 1 and 2. They come open while dry: take off the clip, turn the float over and check with a meter that both are closed while dry. Every tube to this tank must hang loose, or the scale reads wrong. | 185, 206, TK-M, MX-02, LSHH-M |
| 5.9 | Tubes and valves of the mixing loop, the fill line, the concentrate line and the plain water line, one line at a time. Mark each on the list when it is in. MX-03 comes just before the outlet cell. | diagrams/tube_list.csv, sheet 1; RV-01, FV-01, CV-01, WV-01, FT-02, FT-03, MX-03, CK-C |
| 5.10 | Wand line: vacuum breaker VB-W as high as it fits under the deck, check valve CV-W, 1.5 m hose, wand in its clip. | VB-W, CV-W, sheet 207 |
| 5.11 | Lead the overflow hose of the water tank over the drip tray. | W4 |

**Check:** press 2.5 bar of water into the outlet side with a hand pump, valves closed: nothing drips in 10 minutes. The mixing tank moves freely by a millimetre in every direction.

![A motor ball valve on the outlet manifold](../pictures/layout-3/06-motor-valve.jpg)

## Stage 6: dosing pumps and stock tanks
| Step | What to do | Sheets and parts |
|---|---|---|
| 6.1 | Press the four M3 standoffs into the tray of the stock pump box if this is not done yet. Tilt board SB-1 in, top edge first, plugs P-01 to B1 at the bottom, and screw it down with a ball-end key. | 160, SB-1 |
| 6.2 | Pumps DP-A, DP-B and DP-C on the lid, each with its flat gasket. Plug their motor leads into the board. Mark every plug: the seven dosing plugs look the same. Close the lid with 12 screws and sealing washers. | 180, DP-A, DP-B, DP-C, DB-01, DB-02 |
| 6.3 | Pumps DP-D, DP-E, DP-F and DP-U on the small box, each with its gasket. Their four leads go to SB-1 through the rubber entry. | 161, DP-D, DP-E, DP-F, DP-U |
| 6.4 | Hang both boxes under the cradle plate with their hangers, and manifold MX-01 on its two plates behind the stock pump box. | 121, 163, 164, 179, 201, MX-01 |
| 6.5 | Fix the inside light LD-1 under the cradle plate: three spacers and three M3 screws, the middle one into the left cross tube. The hole at 344 mm stays empty. | 116, 303, LD-1 |
| 6.6 | Bolt the cradle plate to the cradle rails. | 107, 108, 121 |
| 6.7 | Clean the front of each stock tank with alcohol. Stick on the level strip along the front wall and the cone, head at the top right, without a crease and without a bubble at the lowest plate. Same for the short strip LT-W on the rear of the water tank. | 301, 304, LT-A, LT-B, LT-C, LT-W |
| 6.8 | Set the tanks into the cradle plate. Under each: elbow, hand shutoff HV-A, HV-B or HV-C, tube to its pump. | TK-A, TK-B, TK-C, HV-A, HV-B, HV-C |
| 6.9 | Dosing tubes from each pump to its port on MX-01, with check valves CK-A to CK-F and CK-U. From the inlet the order is acid, A, B, EC, C. Lines from DP-F and DP-U go to the plain water line L-10 instead, never to MX-01. The pump tubes are wider than the lines: put a reducing barb C3-2NK7 (4.8 to 3.2 mm) behind both ports of DP-A, DP-B and DP-C, in the level stretch after the bend, and a C1.5-1-200NK7 (2.4 to 1.6 mm) behind the outlets of DP-D and DP-E. The suction tubes of DP-D and DP-E are 2.4 mm all the way from the bottle coupler; the tee to DP-F sits in the one of DP-D. | diagrams, sheet 1; CK-A to CK-F, CK-U |
| 6.10 | Air pumps AP-01 to AP-03 on their brackets, tubes up above the liquid and then down to the stones. | 166, 167, AP-01, AP-02, AP-03 |
| 6.11 | Shelf for the bottles, acid scale WT-02 with its two spacers and its plate, the three cups, and the bottle couplers. | 122, 124, 186, 212, WT-02, BT-D, BT-E, BT-U |

**Check:** blow gently into each dosing line: air comes out at the right port and does not come back. With the lid of the stock pump box off, no lead lies on a hot part of the board.

![The open stock pump box with board SB-1](../pictures/layout-3/14-pump-box-open.jpg)

## Stage 7: control box
| Step | What to do | Sheets and parts |
|---|---|---|
| 7.1 | Put the enclosure mounting plate on the frame. Screw the box to it on its four standoffs. | 130, 174, EN-01 |
| 7.2 | First drill the box and cut the door by sheets 189 and 190. Check the two 92 x 92 mm openings on the real units, then snap in filter fan SF-01 (box floor, blowing in) and outlet filter SF-02 (high on the side). Places: calcs/strength-and-heat/fixes-for-the-model.md. On the bench: lay the rails, ducts and parts on the back panel, then drill. The converter PS-02 stands upright on its side bracket, input terminals down, with 40 mm of free air above and below. | 156, 169, 189, 190, PS-02, EN-02 |
| 7.3 | SR-1 and, in the prototype, WD-1 sit on a short rail of their own straight on the back panel, clear of the screen. Fit breaker CB-1, input guard SP-1 on its two rail clips, fuse block F-1, fuse holder F-10 at the end of the relay rail beside K4, safety relay SR-1, contactors K1 and K2, relays K3 and K4, the small relay K-6, the 38 terminals, and the controller with its modules (PLC). For the prototype also watchdog WD-1, the second controller OS-1, the two small 12 V converters PS-03 and PS-04 and the isolating hub. Clip box sensor TT-P into the free air 13 mm above the top controller and room sensor TT-R under the box floor beside the fan, its lead through a cable gland. Nothing within 40 mm under the fan. | electronics/, TT-P, TT-R, PS-03, PS-04, CB-1, SP-1, F1 to F11, SR-1, K1, K2, K3, K4, TT-P, WD-1, OS-1 |
| 7.4 | Door: screen (HMI), stop button in its yellow cup and reset button (ES-01, S1), lamps H1, H2, H3, horn H4, main switch QS-1 in its cup, 20 mm deep in the door. | 175, 187 |
| 7.5 | Sun hood, light BC-01 on top, care cabinet behind the box with its two shelves. | 153 to 155, 157, BC-01 |
| 7.6 | Probe boxes: four on the tray low at the screen end under the splash cover, the fifth on its shelf. | 176 to 178 |
| 7.7 | Power supply PS-01 (Mean Well HEP-480-24A) flat on its tray under the control box, four M4 screws over 6 mm spacers. Its mains wires point to the front, its two 24 V leads to the rear and up through two M20 cable glands into the box, long enough to reach the main switch without a joint outside. Mains entry box XB-1 in front of it, then drip cover and divider. The mains cord hangs coiled on the two cleats. Only an electrician joins the mains wires. | 168, 191, 192, PS-01, XB-1, DC-1, DV-1 |

![Inside the control box](../pictures/layout-3/07-control-box.jpg)

## Stage 8: wiring
Use diagrams/ sheets 2 and 3, wire_list.csv for size and fuse, and signal_list.csv for every terminal. Do all of it with the main switch off, no battery, the mains plug pulled and **no fuses in the block**.

| Step | What to do |
|---|---|
| 8.1 | Mains, by an electrician: cord with ground-fault plug into XB-1, clamped, then the wires of PS-01. Supply: fuse F0 (30 A) within 300 mm of the battery, main switch QS-1, breaker CB-1, input guard SP-1, converter PS-02. Main wires M1 to M6 by wire_list.csv: 10 AWG as far as Bus 1, 12 AWG through K1 and K2, 14 AWG at K4. The electrician confirms these sizes. Give each of the two 24 V cables of PS-01 its own lugs and pull on both. Never connect a battery and PS-01 at the same time. |
| 8.2 | On SP-1, turn the ring lug of the + wire to PS-02 sideways to the board edge. Straight ahead it would lie on the choke. |
| 8.3 | Bus 1, always on: F1 to F4 in the left group of block F-1. Bus 2, after both contactors: F5 to F9 and F11 in the right group. Bus 3, after K4: F10 in holder F-10. The two groups have separate + studs: never join them, or the pumps stay live after an emergency stop. Before the fuses go in, check with a meter that nothing connects the two + studs. Then press the stop button and check that the right stud and F-10 are dead and the left stud still has 24 V. |
| 8.4 | Safety chain with two channels: stop button, watchdog, SR-1, K1 and K2, and their closed contacts back to SR-1. Keep these wires apart from all others and give them their own color. |
| 8.5 | Water stop: K5 in the supply of both house valves SV-S and IV-01. High switch 1 (LSHH-M, closed while dry) feeds the coil of relay K-6 from F8. The open contact of K-6 is in the supply of FV-01. High switch 2 goes to input I4. The switch may not carry the valve itself: 0.3 A allowed, 0.42 A needed. |
| 8.6 | Changeover K3: acid pumps on the resting side, pH up on the switched side. |
| 8.7 | Data line B1 in one chain: controller, SB-1, WB-1, then the level strips LT-A, LT-B and LT-C through their second plugs. Close the end bridge JP3 on LT-C only. LT-W has its own cable from the loom at the rear: close JP3 there too. |
| 8.8 | Address bridges on the strips: A, B, C and water tank must all be different (20 to 23). |
| 8.9 | Data line B2: probes AT-01A, AT-01B and AT-02. Probes AT-03 and AT-04 go to the safety board, not to the controller. |
| 8.10 | Reset button S1 has three contacts: safety relay SR-1, controller, and a wire of its own to the safety board. A message from the controller can never reset the outlet check. |
| 8.11 | Refill lights: seven LR-1, two thin wires each, in one bundle to LD-1. Leave a loop, or the deck cannot be lifted. |
| 8.12 | Scales WT-01 and WT-02 to board WB-1. Their two plugs are alike: label them. |
| 8.13 | Leak sensor LS-T bonded to the lowest corner of the tray, with a loop of cable so the tray slides out. |
| 8.14 | One earth point: frame, tray, deck and control box joined with green and yellow wire, and to the earth wire of the mains cord by the stud beside XB-1. Do not count on the 0 V of the supply as an earth. |
| 8.15 | Let every cable hang in a loop below its entry, so water drips off before it gets there. |

**Only for the prototype**, because its two controllers are bought ones. The terminal of every wire is in the first lines of controls/firmware/main/main.cpp and safety/safety.cpp, the reasons in controls/firmware/README.md.

| Step | What to do |
|---|---|
| 8.16 | The bought controller has one data line only. Join B1 to it. The isolating hub sits right beside it on the same line: branch 1 carries the three batch probes, branch 2 goes to socket X20 for the crop kits. |
| 8.17 | Set each probe on the bench first, one at a time on a USB adapter: AT-01A address 2, AT-01B 3, AT-02 4, all at 38,400 baud. AT-03 address 1 and AT-04 address 2 stay at 9,600. Label them at once. |
| 8.18 | Put a 2.2 kilo-ohm resistor from the signal wire of each flow meter to 24 V. FT-01 goes on to both controllers. |
| 8.19 | Converter PS-03 gives 12 V to the tray sensor LS-T and the sensors TT-P and TT-R of the control box. **Never give LS-T 24 V, it stands 18 V.** Lead its 24 V signal loop through the contact that is closed while dry. |
| 8.20 | Converter PS-04 gives 12 V to the three batch probes only. Its 0 V touches nothing else in the machine. |
| 8.21 | One short network cable straight from one controller to the other, never to a router. One USB cable from the main controller to the screen. |

**Check, still without power:** pull each crimp. Measure between + and 0 V of every branch: no short circuit. Frame to tray, deck and box, and to the earth pin of the mains plug, under 0.1 ohm. With the stop button pressed, both channels are open. Prototype: no connection between the 0 V of PS-04 and the frame. With high switch 1 lifted, relay K-6 has no power and the supply of FV-01 is open. Plug and socket of every board carry the same label.

![Level strips and the wires of the refill lights, deck taken off](../pictures/layout-3/17-level-and-light-wires.jpg)

## Stage 9: close it and give it power
| Step | What to do | Look for |
|---|---|---|
| 9.1 | Laboratory supply at 24 V, limit 1 A, in place of the battery. Mains plug pulled, leads of PS-01 not connected yet. No fuses in the block. Switch on. | Measure PS-02 with a multimeter: 24.0 V. Leave its adjuster there and never set it above 25 V, because the surge clamps on the boards are chosen for 24 V. SP-1 is cool. |
| 9.2 | Go down to 19 V, then up to 32.5 V. | SP-1 cuts off below about 19.8 V and above about 31.8 V. |
| 9.3 | Off. Put in F1, limit 2 A. On. | Lights on the controller and on all boards. Screen starts. Prototype: PS-03 and PS-04 give 12 V before their wires go on. Relay K-6 stays off until F8 is in. |
| 9.4 | Off. Add F2 and F4. On. | Safety board and SR-1 have power. K1 and K2 stay open. |
| 9.5 | Off. Take F1 out again. On. Press the stop button, release it, press reset. The controller has no power now and gives no pulse, so the watchdog must keep K1 and K2 open. | Bus 2 stays dead. The red lamp is on. |
| 9.6 | Off. Put F1 back. Lay the four threshold ramps RP-01 on the base plate. Slide in the drip tray on its slides, fit deck, collars, filler plates and the refill lights bonded down all round, then rear skin and doors with their key latches, acid cover with its lock, work top with the five cups, handles. | Sheets 131, 132, 135 to 139, 140 to 145, 152, 162, 170 to 173, 305; TR-01, TR-02, FR, SK |
| 9.7 | Stick on the labels of the list in the user guide. | |

**Check:** length at most 1,000 mm, width at most 610 mm. The tray stops about 460 mm out. Push sideways at the top with a spring scale, machine empty: it must stand at 250 N. Catch it with a strap while you try.

![The finished machine, screen end](../pictures/layout-3/02-finished-screen-end.jpg)

## Stage 10: first start
The machine leads you through seven steps on the page **Set up**. It makes nothing before the last one is done. Have ready: 5 kg and 2 kg weights, fresh pH 4 and pH 7 buffer, EC standard 1.41 mS/cm, the filled acid, pH up and EC bottles, and an open house tap that gives at least 5 L a minute.

The programs are in the controllers and boards since stage 1. First, with fuses F5 to F11 out, start the screen with the USB port of the controller. The page **Overview** names every board that does not answer. Check the high switch, tray sensor, reset button and wand trigger one by one with a multimeter at their terminals. Then put the fuses in one by one, watching the current.

| Step on the screen | What you do | What the machine does |
|---|---|---|
| 1 Scales | Nothing on the tank plate but the empty tank: press **Empty**. Put 5 kg into the tank: press **On it: 5 kg**. The same with 2 kg on the acid scale, bottle lifted out. | Refuses a shaky reading and a weight that does not fit the scale. |
| 2 Small water tank | Open the house tap, press **Start**. | Pumps the tank dry, sets the sensor, fills in 2.8 L by the meter. |
| 3 Stock tanks | For each tank: see that it is empty and dry, press **Tank A is empty**, then hold the wand in the lit filler. | Stops at 4.0 L and sets the level strip. Refuses it if the strip does not lie flat. |
| 4 Probes | All five probes in the cups on the work top. | Checks each reading before it accepts it. |
| 5 Pumps and tubes | Open the three hand shutoffs, put four full bottles in, press **Start**. The machine counts the EC and pH up bottles from here on. Watch every joint for drips. | About an hour: pumps the plain water out through each stock pump, weighs it, fills the small tubes, sends everything to the drain. |
| 6 Your water | Press **Start**. | Finds out how much acid your water needs, about 15 minutes. |
| 7 Safety test | Lift the float, wet the tray sensor and dry it, press the stop button and release it. Wait 5 seconds, then press Reset. | Holds back its pulse for 2 seconds, and the power must go off. Accepts only when it has seen all four. |

In the simulated machine this takes about 1.3 hours of machine time. Your own time is not known.

## Stage 11: tests before the first crop
Write every result down. A machine that fails one of these goes back to the stage where the part belongs. For the tests with plain water use **Water test** on the page Set up: it sends 10 L through the outlet you pick, with the concentrate shut.

| Test | How | Pass |
|---|---|---|
| Weighing | 5 kg on the middle and near each corner of the tank plate | within 25 g everywhere |
| Water meter FT-03 | water test into a bucket on a scale | 10 kg within 3% |
| Every outlet | water test on 1 to 8 and on the drain | water comes out of the right hose only, no drip inside |
| Stop button | press during a water test | all pumps and valves dead within 1 s |
| Frozen program | stop the controller program during a water test | all dead within 1 s, red lamp on |
| Wet tray | pour half a litre into the tray during a refill | house water off within 5 s |
| High switch | lift the float while the tank fills | filling stops at once |
| Hose off | first batch to a crop kit: pull its hose off into a bucket | stops after about 1 L |
| Outlet check | first batch into the drum below: put the outlet pH probe into the pH 4 cup | stops within 3 s |
| Wand | let go of the trigger | closes at once, no drip |
| Doorway | roll it over a 19 mm threshold on its ramps, tanks full of water | nothing loosens |
| Hot day | run it for six hours at 40 C, with a thermometer at the top controller | below 50 C there |
| Fan alarm | pull the plug of fan SF-01 while the machine rests, box closed | "Control box fan or filter" within about an hour. Plug it in again: the message goes away |

Then fill the stock as the user guide says. Lead the hose of outlet 8 into a clean drum of at least 60 L, switch outlet 8 on under **Recipes**, and press **Send one batch now** on the Overview page. It sends about 24 L. Do this three times, not to a crop. Measure strength and pH with a hand meter: strength within 5% of the goal, pH 5.0 or higher. Only then connect a crop.

## The kits at the crop tanks
One kit stands at each crop. Its design is in zone-kit/, its wiring on sheet 4 of the diagrams, its board is NB-K. In short:
1. Cut the openings into the drum lid and fit the fill head at least 25 mm above the overflow.
2. Lead the 38 mm overflow through its trap to a real drain, never to the floor.
3. Hang the probes, dip tube, air stone and pump in. Put the floor sensor beside the drum, where water would run.
4. Close the lid ring and the top plate with the special-key screws. A drum must never stand open where a child can reach it.
5. Join the kits with the cable from socket X20, one after the other, and give each its own number.
6. Use 13 mm hose from the machine. A 10 mm hose leaves the pump almost no reserve.

## Sheets that are not named above
Sheet 002 is the general arrangement. Its limits are 1,000 mm long, 610 mm wide and 1,100 mm high.
