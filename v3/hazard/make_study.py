"""Builds hazard_study.csv: the simulated single faults plus the dangers a simulation of the water side cannot show. Severity and likelihood are engineering judgment, 1 to 5, after the guards named."""
import csv,os
H=os.path.dirname(os.path.abspath(__file__))
# area | danger | what guards it now | how it was checked | severity | likelihood | what is left to do
R=[l.split('|') for l in '''People|Acid splash while changing the bottle or a tube|1 N acid only, keyed closed bottle, goggles and gloves in the care cabinet, weight watch on the bottle|Design|3|2|Shutoff at the bottle connector; label; have the acid classed by a specialist
People|Child opens the acid bottle or starts a dose|Bottle inside the cabinet; the screen needs a code of 4 to 8 digits, with no factory code; it can only ask for safe steps|Tested on the simulated machine|4|1|Key lock on the cabinet, chosen and on the 3D list; a way to reset a forgotten code
People|Child or animal falls into a crop drum|Lid ring and top plate open only with a special key; no other opening over 60 mm|Drawn in the kit's 3D model|5|1|Try it on a real drum; keep the key in the care cabinet
People|Someone drinks from the wand or a crop hose|Wand gives plain water only, with air gap, vacuum breaker and check valve|Path check on the plumbing list|2|2|Label: not drinking water
People|Machine tips when pushed at the top while empty|Casters 20 mm further out and a 14 kg steel plate in the base: tips at about 326 N, goal 250|Hand calculation|4|1|A real push test
People|Machine stops hard at a doorway threshold|Ramps for any step above 6 mm: factor 3.8 or more. On a bare 20 mm step only 1.5 to 2.8|Hand calculation|3|2|Real threshold test
People|Tray pulled out full tips the machine|Drain valve empties it first; stops 460 mm out; factor 3.0 with a full tray|Hand calculation|3|1|A real pull-out test with a full tray
People|Fingers caught by the sliding hood or tray|Slow hand movement only|Design|2|2|Finger gap of 25 mm or more at both
People|Stored fertilizer burns with fuel or is mixed dry|Packs per tank, instructions|Design|4|1|Say on every pack: keep from fuel, heat and children; never mix A with B dry
Electric|Short circuit in the battery cable|30 A fuse within 300 mm of the battery; lockable switch|Wiring check|4|1|Choose the fuse and holder
Electric|Mains fault through the adapter|Sealed IP65 supply behind a drip cover, cord clamped, frame earthed, ground-fault protection in the plug; everything after the supply is below 35 V|Design|5|2|Build it, spray it, measure earth under 0.1 ohm and trip the plug; a test laboratory must judge it
Electric|Battery, charger or solar controller gives too much or too little voltage|Input guard SP-1 cuts off under 19.8 V and over 31.8 V, and stands 50 V all the time|Circuit drawn and calculated|3|1|Build it and try it at 18, 33 and 50 V
Electric|Converter fails and gives too much voltage|Converter's own over-voltage cutoff|Data sheet still to be read|3|1|Confirm the cutoff level; add a clamp at 33 V if it is higher than the valves allow
Electric|Water gets into the control box|Sealed box, cable glands at the bottom, box above the wet parts|Design|3|2|Spray test; drip loops on all cables
Electric|Wire works loose or breaks|Leak loop, high switch and stop button are closed circuits; silent data lines raise an alarm|Simulated in part|2|3|Pull test on every crimp in production
Electric|Controller freezes|Two watchdogs of different kinds, one in each stop channel, cut pumps and valves in 0.9 s; a resting watchdog lights the red lamp|Simulated; circuit simulated for 512 part tolerances|2|2|Test on the real board
Electric|One watchdog, relay or supply on the safety board fails|The other channel still stops the machine; the two watchdogs share only the pulse|Netlist check, simulated|3|1|The monthly test stops the pulse. On OS-1 relays with linked contacts report a welded one, each by itself. In the prototype it shows only whether SR-1 drops
Electric|A program error in the controller|What it must never do is held by parts outside it: high switch, outlet check, water stop, pump timer, one pump at a time, changeover relay K3|Netlist check and simulated; the board programs refuse a second pump, a pump without moving water and a delivery nobody announced|3|2|Try each refusal on the real boards
Electric|Two dosing pump plugs are exchanged on board SB-1 during service|Acid, pH and EC checks of every batch and the outlet check stop it; the water pump, power, data and light plugs differ in size or poles and fit no other place|Simulated, eight exchanges|2|2|Coding pins and labels on the seven dosing pump plugs; exchanging A and C gives no alarm and does no harm
Electric|A plug goes into a wrong socket during service|On every own board, plugs that could do harm in a wrong place differ in size or number of poles; plugs of one kind are contacts, sensors or sockets of the same line|Netlist check|2|2|Labels on all plugs, coding pins on the seven dosing pumps and the two scales
Water|House hose bursts between the tap and the machine|Inlet closes when no flow arrives for 8 s; both shutoffs closed when idle|Simulated without a real hose|3|2|Up to about 3 L can escape at a strong tap; use a burst-rated hose
Water|House valves stay open by a program error|Water stop on the safety board cuts both house valves with relay K5: wet tray, 90 L without a pause, or 30 minutes|Simulated: shut with 0.3 L in the tray; with a dead tray sensor too, after 90 L|3|1|Add K5 to the monthly test of the tray sensor
Water|Machine leaks for days unseen|Tray holds about 26 L on a slope; its sensor cuts all water|Simulated|3|1|Monthly safety test covers the sensor
Water|Crop drum leaks or overflows|Float valve, overflow to a drain, floor sensor|Simulated|3|2|Lead the overflow to a real drain, never the floor
Water|Water freezes in the machine|No new batch below 3 C; can be drained|Simulated|3|2|Follow the winter steps in the user guide
Chemistry|A dosing pump is left running by a program error|A timer made of parts stops the five big pumps after 160 to 217 s; only one of seven can have power|Netlist check and calculation|2|1|A stock pump could still give about twice its longest dose; the batch check then refuses the batch
Chemistry|A pack goes into the wrong tank|EC check after each stock stops the batch|Simulated|2|2|Three different filler shapes; then empty and rinse that tank, because solids form
Chemistry|Tank A goes cloudy above 20 mg/L alkalinity|No air in tank A then; the screen asks for hand stirring|PHREEQC|2|2|Best: fill tank A with rain or purified water, about 9 L a week
Chemistry|Tank A is not fully dissolved|Doses are weighed and the batch EC is checked; up to 15% weak or strong still passes for that one tank. Weak: a notice after three batches in a row that needed a top-up|Simulated|2|3|Stir until clear; jar test
Chemistry|Acid and pH up spill together in the cabinet|Separate cups; both are weak. 1 L of pH up could give off about 24 L of carbon dioxide|Hand calculation|2|1|Vent holes low and high in the cabinet
Chemistry|All pH probes set with the same bad buffer|Batch pH is compared with the acid that was weighed in; outlet stop|Simulated, 0.3 off both ways|3|2|Fresh buffer packs with a date
Chemistry|Cucumber pH in hard water|Weaker batches (1.5x) and fine acid: at most about 0.3 above its goal|PHREEQC and simulation|1|3|Nothing to do for the user; rain or purified water brings it to the goal
Health|Germs grow in warm still water or stock|Black tanks, rinse after each batch, guided cleaning cycle every 30 days, 8 L flush after 3 idle days|Simulated|4|1|Choose a cleaner and prove the amount; crop hoses are not washed by the cycle
Health|Dirty solution reaches leaves people eat raw|Crops are watered at the root|Design|4|2|Instructions: keep solution off leaves, clean drums between crops
Data|Recipe or limit is changed by a storage fault|Recipes, limits and saved totals carry a check number; a mismatch holds the batch|Simulated|3|1|Nothing in the design
Data|New machine is used before it is set up|Makes nothing until scales, sensors, probes, pumps and water are set and the safety test is done|Simulated|3|2|Try the first start with people who have not seen it
Data|Power cut makes the machine forget its calibration or an overdue test|Both are stored with a check number, and the days without power count too|Simulated|3|1|Test on the real board
Data|Someone on the network sends commands|Screen server listens only inside the machine; every request is checked again|Code|3|1|Keep it so when remote view is added
Chemistry|Chlorine cleaner meets acid and makes a poisonous gas|The screen says peroxide only; the cycle never doses acid|Design|5|1|Same warning on the acid bottle and the cleaner clip
Data|People switch an alarm off and forget it|Alarms that matter come back by themselves; critical ones need a press at the machine|Simulated|3|2|Field test with a real user'''.split('\n')]
for r in R: assert len(r)==7,r
S=list(csv.DictReader(open(H+'/sweep_results.csv'))); rows=[]
for r in S:
    acc={'WV-01 and wand trigger':'Accepted: needs two faults; 3 L from the small water tank at most','Water supply':'Accepted: only the delivery under way is affected; its crop tank holds more than twice as much'} 
    res='Ends safely' if r['result']=='SAFE' else acc[r['part']]; al=r['first_alarm'] or 'none: no effect on the crops, or hidden until the test that covers it'
    rows.append(['Machine part',f"{r['part']}: {r['fault']}",'Controller program and hardware stops','9 simulated runs','','',res,al])
out=[['area','danger','guard','checked_by','severity_1_5','likelihood_1_5','left_to_do_or_result','alarm']]+[r+[''] for r in R]+rows
csv.writer(open(H+'/hazard_study.csv','w',newline='')).writerows(out)
top=sorted(R,key=lambda r:-int(r[4])*int(r[5])); print(len(R),'other dangers,',len(S),'part faults'); [print(int(r[4])*int(r[5]),r[1],'->',r[6]) for r in top[:9]]
