"""Version 3 connections as data: tubes, power branches, signals. draw.py draws from the same tags and check.py tests the rules on these lists.
Wire and fuse sizes are first choices from the calculated loads, not a certified electrical design."""
# from, to, line tag, tube inside diameter mm, what is in it
TUBES=[l.split('|') for l in '''House tap|SV-S|W1|12.7|water
SV-S|BH-02|W2 hose|12.7|water
BH-02|ST-01|W3|12.7|water
ST-01|IV-01|W3|12.7|water
IV-01|FT-01|W3|12.7|water
FT-01|Air gap|W3|12.7|water
Air gap|TK-W|open fall|0|water
TK-W|Overflow hose|W4|19|water
TK-W|P-02|L-09|12.7|water
P-02|FV-01|L-11|9.5|water
FV-01|TK-M|L-11, rinse ball|9.5|water
P-02|FT-03|L-10|9.5|water
FT-03|WV-01|L-14|9.5|water
WV-01|VB-W|L-14|9.5|water
VB-W|CV-W|L-14|9.5|water
CV-W|Wand|1.5 m hose|9.5|water
FT-03|J-F|L-10|9.5|water
J-F|J-U|L-10|9.5|water with fine acid
J-U|MX-03|L-10|9.5|water, pH set
TK-M|P-01|L-01|12.7|concentrate
P-01|CT|L-02|9.5|concentrate
CT|RV-01|L-02|9.5|concentrate
RV-01|MX-01|L-04|9.5|concentrate
MX-01|TK-M|L-04|9.5|concentrate
CT|FC-01|L-06|6.35|concentrate
FC-01|TK-M|L-06|6.35|concentrate
CT|FT-02|L-03|9.5|concentrate
FT-02|CV-01|L-03|9.5|concentrate
CV-01|CK-C|L-03|9.5|concentrate
CK-C|MX-03|L-03|9.5|concentrate
MX-03|OC-01|L-12|9.5|finished
OC-01|SV-01|L-12|9.5|finished
SV-01|MF-01|L-12|9.5|finished
TK-A|HV-A|L-SA|3.2|stock A
HV-A|DP-A|L-SA|3.2|stock A
DP-A|MX-01|L-DA|3.2|stock A
TK-B|HV-B|L-SB|3.2|stock B
HV-B|DP-B|L-SB|3.2|stock B
DP-B|MX-01|L-DB|3.2|stock B
TK-C|HV-C|L-SC|3.2|stock C
HV-C|DP-C|L-SC|3.2|stock C
DP-C|MX-01|L-DC|3.2|stock C
BT-D|DP-D|L-SD|1.6|acid
DP-D|MX-01|L-DD|1.6|acid
BT-D|DP-F|L-SF|1.6|acid
DP-F|J-F|L-DF|1.6|acid
BT-E|DP-E|L-SE|1.6|EC stock
DP-E|MX-01|L-DE|1.6|EC stock
BT-U|DP-U|L-SU|1.6|pH up
DP-U|J-U|L-DU|1.6|pH up'''.split('\n')]
for i in range(1,9): TUBES+=[['MF-01','ZV-%d'%i,'manifold','12.7','finished'],['ZV-%d'%i,'Outlet %d'%i,'O-%d'%i,'9.5','finished']]
TUBES+=[['MF-01','ZV-9','manifold','12.7','finished'],['ZV-9','Drain hose','O-9','9.5','reject']]
AIR=[('AP-01','TK-M'),('AP-02','TK-B'),('AP-02','TK-C'),('AP-03','TK-A')]
SHUT={'SV-S','IV-01','FV-01','CV-01','RV-01','SV-01','WV-01'}|{'ZV-%d'%i for i in range(1,10)}      # all closed without power. ZV-1 to ZV-9, RV-01 and WV-01 are motor ball valves: they need a minute of power before they can close themselves, SV-01 does the fast stopping
# branch, bus, fuse A, wire AWG, one-way length m, peak W, loads
BR=[('F1','always on',4,18,2,26,'Controller, pump and light board, probes, screen, box fan SF-01, beacon, horn, lights'),
('F2','always on',1,20,2,4,'Safety board OS-1 with AT-03, AT-04, K4 and K5'),
('F3','always on',4,18,20,64,'Crop-zone kits: socket X20, cable to six kits'),
('F4','always on',1,20,2,4,'Safety relay SR-1; in the prototype also WD-1'),
('F5','after K1 and K2',5,16,2,65,'Batch pump P-01 through its speed driver'),
('F6','after K1 and K2',5,16,2,65,'Water pump P-02 through its speed driver'),
('F7','after K1 and K2',3,18,2,29,'Stock pumps DP-A, DP-B, DP-C, DP-E: one at a time'),
('F8','after K1 and K2',3,18,3,35,'Valves SV-S, IV-01, FV-01, CV-01, RV-01, WV-01, ZV-1 to ZV-9'),
('F9','after K1 and K2',2,18,2,12,'Air pumps AP-01, AP-02, AP-03'),
('F10','after K1, K2 and K4',2,18,3,20,'SV-01, and through K3 the pH up pump DP-U or fine acid pump DP-F'),
('F11','after K1 and K2',2,18,2,15,'Acid pump DP-D, through the other pole of K3')]
# Where each fuse sits. Fuse block F-1 (Blue Sea 5032) has two groups of six with a + stud each and no link between them; 30 A a fuse, 80 A a group, 100 A in all.
# F10 has its own holder on the rail beside K4 (Phoenix ST 4-FSI/C, 30 A). feed, place, bus, fuses, room for, most A
FEED=[('Bus 1','block F-1, left group','always on',['F1','F2','F3','F4'],6,80),
('Bus 2','block F-1, right group','after K1 and K2',['F5','F6','F7','F8','F9','F11'],6,80),
('Bus 3','holder F-10','after K1, K2 and K4',['F10'],1,30)]
# Main 24 V wires before the fuses, + and 0 V alike. AN ELECTRICIAN MUST CONFIRM THESE SIZES AND LUGS.
# name, from and to, protected or limited by, most A that can flow for long, wire AWG, one-way length m (estimate), + and 0 V both carry it, peak W, lands on
MAIN=[('M1','Battery through F0 to QS-1','30 A fuse F0',30,10,2,1,244,'ring lugs on the 3/8 in studs of QS-1. Only if a battery is used; never together with PS-01, whose own two cables of 17 AWG land here instead, each on its own lugs'),
('M2','QS-1 to CB-1 to SP-1','SP-1 cuts off at 20 to 30 A, CB-1 is 20 A',30,10,.8,1,244,'3/8 in ring lug at QS-1, ferrule in CB-1 (takes 18 to 4 AWG), M4 ring lug on SP-1. 0 V goes straight from the supply to SP-1'),
('M3','SP-1 to PS-02','SP-1 cuts off at 20 to 30 A, CB-1 is 20 A',30,10,.6,1,244,'M4 ring lugs on SP-1, ferrules in PS-02 (its maker allows 10 AWG for 30 A, 5 mm stripped)'),
('M4','PS-02 to Bus 1, the left + stud of the fuse block','PS-02 limits itself to 135%',27,10,.6,1,224,'ferrules in PS-02, #10 ring lugs on the left + stud and the 0 V stud of the fuse block'),
('M5','Bus 1 to K1 to K2 to Bus 2, the right + stud','the fuses after it add up to 22 A',22,12,.8,0,201,'#10 ring lugs on the two + studs of the fuse block, ferrules in K1 and K2. OPEN, ask the maker of K1 and K2: largest wire size, and the direct-current rating at 24 V. They are rated 20 A for long on alternating current; the real load is about 10 A, but the fuses after them add up to 22 A'),
('M6','Bus 2 to K4 to F10','fuse F10, 2 A, after it',2,14,.6,0,20,'#10 ring lug on the right + stud, ferrules in the socket of K4 (its contact terminals take 20 to 12 AWG by the maker) and in holder F-10 (28 to 10 AWG)')]
# code name in ndm3_core.h, terminal, tag, what it does
OUT=[l.split('|') for l in '''source|Q1|SV-S|Water shutoff at the house tap, through K5
inlet|Q2|IV-01|Water shutoff at the machine, through K5
fillValve|Q3|FV-01|Water into the mixing tank, through relay K-6
concValve|Q4|CV-01|Concentrate to the mixer
recirc|Q5|RV-01|Mixing loop
series|Q6|SV-01|All deliveries, in series with K4
wand|Q7|WV-01|Water wand
zone[0]|Q8|ZV-1|Zone 1
zone[1]|Q9|ZV-2|Zone 2
zone[2]|Q10|ZV-3|Zone 3
zone[3]|Q11|ZV-4|Zone 4
zone[4]|Q12|ZV-5|Zone 5
zone[5]|Q13|ZV-6|Zone 6
zone[6]|Q14|ZV-7|Zone 7
zone[7]|Q15|ZV-8|Zone 8
drain|Q16|ZV-9|Drain
air|Q17|AP-01|Air to the mixing tank
stirBC|Q18|AP-02|Air to tanks B and C
stirA|Q19|AP-03|Air to tank A
red|Q20|H1|Red light, and red of BC-01
amber|Q21|H2|Amber light, and amber of BC-01
green|Q22|H3|Green light, and green of BC-01
horn|Q23|H4|Horn
heartbeat|Q24|WD-1|Pulse to the watchdog, solid state
baseSel|Q25|K3|Changeover: acid pumps or pH up pump
pumpC|A1|P-01|Batch pump speed driver
pumpW|A2|P-02|Water pump speed driver
dose[P_A]|S1|DP-A|Stock A
dose[P_B]|S2|DP-B|Stock B
dose[P_C]|S3|DP-C|Stock C
dose[P_ACID]|S4|DP-D|Acid into the batch
dose[P_EC]|S5|DP-E|EC stock
dose[P_BASE], baseMlMin|S6|DP-U|pH up into the dilution water
dose[P_FINE], fineMlMin|S7|DP-F|Fine acid into the dilution water
light[], inside|S8|LD-1|Inside light, and seven refill lights LR-1 through it
testStop|B2|OS-1|Self-test of the outlet stop, by data line'''.split('\n')]
INP=[l.split('|') for l in '''flowIn_Lpm|I1|FT-01|Pulses, interrupt input
flowConc_Lpm|I2|FT-02|Pulses, interrupt input
flowWater_Lpm|I3|FT-03|Pulses, interrupt input
highSwitch|I4|LSHH-M|High switch 2, closed when dry
leak|I5|LS-T|Drip tray, closed loop through the sensor
estopOK|I6|SR-1|Safety relay is on
reset|I7|S1|Reset button
wandTrigger|I8|S3|Wand trigger, 24 V limited to 5 mA
outletTrip|I9|OS-1|Outlet check has stopped delivery
press_bar|U1|PT-01|Pressure switch, closes at 2.6 bar
break_L|B1|LT-W|Level strip on the water tank
ampsC|U3|P-01|Motor current, read by SB-1
ampsW|U4|P-02|Motor current, read by SB-1
volts|U5|Input bus|Before the converter, through a divider
panelC|U6|TT-P|Control box temperature, at the top controller
roomC|U7|TT-R|Room air at the box fan, for the fan alarm
scale_kg|B1|WT-01|Mixing tank scale, through WB-1
acid_kg|B1|WT-02|Acid bottle scale, through WB-1
stock_L[]|B1|LT-A, LT-B, LT-C|Level strips, whole height; bottles counted
ph1|B2|AT-01A|Batch pH
ph2|B2|AT-01B|Batch pH
ec, temp|B2|AT-02|Batch EC and temperature
outPh, outEc|B2|OS-1|Outlet pH and EC, passed on
zone[]|B3|X20|Crop-zone kits: level, EC, pH, flow, leak'''.split('\n')]
# what the safety board OS-1 reads and switches by itself. Terminal, tag, what, which part of its program (or hardware)
SAFE=[l.split('|') for l in '''X1|AT-03|Outlet pH, its own data line|OutletStop
X2|AT-04|Outlet EC, its own data line|OutletStop
X3|K4|Power for SV-01, DP-U and DP-F|OutletStop
X4|FT-01|House water meter, read a second time|WaterStop
X5|LS-T|Drip tray, read a second time|WaterStop
X6|K5|House water, in series with Q1 and Q2|WaterStop
X7|WD-1|Two watchdogs, one in each stop channel|hardware
X8|S1|Reset button, by its own wire|reset'''.split('\n')]
SERIES={'SV-S':['F8','Q1','K5'],'IV-01':['F8','Q2','K5'],'FV-01':['F8','Q3','K-6'],'SV-01':['K4','F10','Q6']}      # what a valve's power passes, one after the other
COIL={'K-6':['F8','LSHH-M']}      # high switch 1, closed while dry, holds relay K-6. The switch may carry 0.28 A, FV-01 takes 0.42 A. High switch 2 goes to I4
B1_NODES=['SB-1','WB-1','LT-W','LT-A','LT-B','LT-C']      # own boards on data line B1, all with the same order of wires; the level strips have small plugs and pass the line on from strip to strip. A1, A2, S1 to S8, U3 and U4 are terminals of SB-1, not of the controller
