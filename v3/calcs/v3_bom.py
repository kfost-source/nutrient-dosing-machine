"""Version 3 machine, part by part, 22 December 2026. Writes ../v3_bom.csv and adds up the cost from the bottom, to check the earlier top-down figure.
basis: S = public price seen on 21 or 22 December 2026 or in Version 1's price list, e = estimate. No supplier has quoted. Volume rules are Version 1's: bought parts x0.72 at 1,000 units; custom parts have their own volume estimate."""
import csv,os
H=os.path.dirname(os.path.abspath(__file__))
L=[]
def b(area,tag,what,part,q,usd,basis,note='',vol=None,only=''): L.append(dict(area=area,tag=tag,what=what,part=part,qty=q,one=usd,basis=basis,kind='bought',vol=round(usd*.72,2) if vol is None else vol,note=note,only=only))
def c(area,tag,what,q,usd,vol,note='',only=''): L.append(dict(area=area,tag=tag,what=what,part='custom drawing',qty=q,one=usd,basis='e',kind='custom',vol=vol,note=note,only=only))
W='Water path'
b(W,'SV-S','Shutoff at the house tap, 1/2 in, closes fast, needs 4 psi','AutomationDirect NS211YH16CPDG4',1,139,'S','Drinking-water certified. Pilot type: right only on house pressure')
b(W,'IV-01','Shutoff at the machine, 3/8 in, closes fast, needs 4 psi','AutomationDirect NS211YH16CPCG4',1,139,'S','Was the 172 USD kind. House pressure is always enough to open this one. Drinking-water certified')
b(W,'FV-01, CV-01, SV-01','Fast valves inside the machine, 3/8 in, open at zero pressure','AutomationDirect NS201YH16CPCG4',3,172,'S','These three stop a danger, so they stay the fast kind. Drinking-water rating stops at 23 C')
b(W,'ZV-1 to ZV-9, RV-01, WV-01','Crop, drain, mixing-loop and wand valves, 1/2 in motor ball valve, stainless, closes itself on power loss','U.S. Solid 1/2 in full port, 9 to 24 V, 2 wire auto return',11,35.82,'S','Regular price; seen on sale at 34.42. Drinking-water certified by the listing; 3 to 5 s to move; needs 1 min of power before it can close itself. Page says 499 in stock but both thread types sold out. Sister model with a hand lever 42.99. Second source that needs no other change: AutomationDirect NS201YH16CPDG4, 172, certified. A look-alike at 89.05 lists no drinking-water approval')
b(W,'P-01, P-02','Batch pump and water pump, 24 V','SHURflo 2088-474-144',2,80.29,'S','Duty points in v3_sizing: 7.5 L/min needs about 1.1 to 1.3 bar, pump can do about 9')
b(W,'','Speed driver for both pumps, 5 to 30 V, 10 A each','Cytron dual 10 A motor driver',1,21.69,'S','30 V at most: must sit after the 24 V converter')
b(W,'FT-01, FT-02, FT-03','Flow meter, 1 to 15 L/min, 2,200 pulses per L','Gems FT-110 173934-C',3,108,'S','Smallest water flow used is 1.5 L/min')
b(W,'MX-03','Blending mixer, 3/8 in, 6 elements','Koflo 3/8-40C-4-6-2, 6 elements',1,94.05,'S','Was 12 elements. The flow is turbulent (Reynolds about 12,700), so six should do; dye test. Drinking-water certified')
b(W,'MX-02','Mixing jet in the tank, 1/4 in','Spraying Systems 46550-1/4-PP',1,25,'e','The 3/8 in size would run at 0.06 bar, too weak to mix; this one at about 0.44 bar')
b(W,'','Check valves on the seven doses','unresolved',7,8,'e'); b(W,'CK-C, CV-W and nine outlets','Check valves, 3/8 in, open at 0.3 psi','John Guest 3/8SCV',11,9.59,'S','8.59 each in a box of 1,000 is a real price seen. Certified for food and drinking water',vol=8.59)
b(W,'','Bulkhead fittings for the nine outlets','unresolved',9,5,'e')
b(W,'TK-W, LT-W','Small water tank with air gap and level sensor','unresolved',1,85,'e')
b(W,'BH-02, ST-01','Inlet connector and strainer','unresolved',1,38,'e')
b(W,'VB-W, wand','Vacuum breaker, hose, wand with its own trigger valve','unresolved',1,35,'e')
b(W,'','Tubing and push-in fittings','mixed',1,140,'e')
c(W,'MX-01','Dosing manifold, seven ports',1,120,60); c(W,'MF-01','Outlet manifold',1,110,55)
D='Dosing and sensors'
b(D,'DP-A, DP-B, DP-C','Stock pumps, 300 mL/min, stepper','Kamoer KCM-B163',3,65,'S','Price of a sister model')
b(D,'DP-D, DP-E','Acid and EC pumps, 60 mL/min, stepper','Kamoer KCM-B146',2,65,'S','Price of a sister model')
b(D,'DP-F, DP-U','Fine acid and pH up pumps, 0.1 to 3 mL/min, stepper','Boxer 9QX, stepper, 0.5 mm tube, 3 rollers',2,95,'e','188 turns a minute at most; tube must stand 1 N acid')
b(D,'','Stepper drivers','unresolved',7,8,'e')
b(D,'WT-01','Mixing tank scale, 50 kg single point, 0.02%','Zemic L6D-C3-50kg',1,75.61,'S','Same accuracy class and IP65. Price includes 23.82 shipping; one seller with two left. Second source: Laumas AZLUE at 142, Tedea 1242'); b(D,'WT-02','Acid bottle scale, 10 kg single point','Laumas ALLUE 10 kg',1,122,'S','Two prices on the same page, 122 and 446')
b(D,'','Scale amplifier, two channels','Laumas TLE on the prototype; on the own board later',1,225,'S','One reading per unit is not ruled out: may need two',vol=15)
b(D,'AT-01A, AT-01B, AT-03','pH probes, RS-485','Seeed S-pH-01A',3,139,'S','115 each from 10 units is a real price. Isolation not confirmed. Second source: DFRobot SEN0708 at 129, 119 from 10'); b(D,'AT-02, AT-04','EC and temperature probes, RS-485','Seeed 314990634',2,139,'S','129 each from 10 units is a real price. DFRobot has one at 149 but it stops at 2 mS/cm, too low')
b(D,'LT-A, LT-B, LT-C','Level strip on each stock tank, outside the wall','unresolved',3,40,'e'); b(D,'PT-01','Pressure switch, set to 38 psi (2.6 bar), stainless','Dwyer A6-653221',1,39.69,'S','The program only asks whether a line is shut. Sensors with a reading cost 217 to 293. Second source: Dwyer CXA at 24'); b(D,'LSHH-M','High switch, polypropylene','Madison M8700',1,30,'S','NSF component'); b(D,'LS-T','Tray leak sensor','unresolved',1,35,'e')
b(D,'AP-01, AP-02, AP-03','Air pumps with stones and tubes','unresolved',3,18,'e')
c(D,'FC-01','Flow cell with pockets that stay wet',1,140,70); c(D,'OC-01','Outlet cell',1,90,45)
T='Tanks and bottles'
b(T,'TK-A, TK-B, TK-C','Cone tank 2.5 gal, black','A-SP002.5-RT',3,60,'e','White version seen at 48.34; black is what was asked for and has no price yet'); b(T,'TK-M','Mixing tank 6 gal','A-SP0006-2P',1,72.34,'S','Price of the plain 6 gal version'); b(T,'','Rinse ball','unresolved',1,12,'e')
c(T,'BT-E, BT-U, spare','1 L bottles with keyed vented caps',3,28,14); c(T,'BT-D','4.5 L keyed acid bottle and coupler',1,40,20); c(T,'','Cups under the bottles',4,9,4.5)
E='Electrical'
b(E,'PLC','Controller with four output modules and one analog module','Arduino Opta AFX00001, AFX00006 x4, AFX00007',1,1023.9,'S','Prototype only',only='one')
c(E,'','Own controller board, 70 C parts, with outlet check processor and watchdog',1,0,210,'Volume only',only='vol')
b(E,'OS-1, WD-1','Outlet check processor and watchdog','unresolved',1,100,'e','Prototype only',only='one')
b(E,'HMI','10.1 in touchscreen computer','Seeed reTerminal DM 114070262',1,489.5,'S','Prototype only',only='one')
b(E,'HMI','7 in touch panel, 800 cd/m2 typical, works with gloves','Riverdi RVT70HSLFWCA0',1,80.16,'S','Typical, not guaranteed: ask for the minimum. Volume only',only='vol'); b(E,'','Screen computer','unresolved',1,60,'e','Volume only',only='vol')
b(E,'EN-01','Enclosure 600 x 400 x 150','Schneider NSYCRN64150',1,140.88,'S'); c(E,'EN-02','Back panel, hood',1,65,35)
b(E,'PS-02','Converter that holds 24 V, 480 W','Mean Well DDR-480B-24',1,216.6,'S'); b(E,'PS-01','Listed adapter, 24 V 360 W','Mean Well GST360A24-C6P',1,136.33,'S','320 W needed')
b(E,'SR-1','Safety relay','Dold LG5924-02-61-24',1,112,'S'); b(E,'K3, K4','Changeover relay and outlet stop relay, with sockets','AutomationDirect 781 series, two poles for K3',2,15,'e','A stuck K4 is found by the self-test after each delivery')
b(E,'ES-01, S1','Stop button and reset button','Siemens 3SU1 series',1,85,'e'); b(E,'H1 to H4','Lamps and horn','unresolved',1,64,'e')
b(E,'SP-1','Input protection','unresolved',1,85,'e'); b(E,'QS-1, fuses','Lockable switch, fuses and holders','unresolved',1,87,'e'); b(E,'','Terminals','mixed, about 38',1,112,'e','Production: wires plug into the own board, so only a few remain. The earlier list counted both',vol=12); b(E,'','Isolated data line','unresolved',1,60,'e',vol=8)
b(E,'','Wire, looms, duct','mixed',1,240,'e'); b(E,'','Cable glands M12 to M25, four packs of five','AutomationDirect BM-ENX series',4,4.5,'S','IP68'); b(E,'LD-1','Guide lights, inside light, box temperature sensor','unresolved',1,22,'e')
M='Frame and body'
c(M,'FR, SK','316 frame, stronger tubes, skins and doors',1,1400,619,'Volume: Version 2 estimate 515 plus 104 for the stronger tubes'); c(M,'TR-01','Drip tray 100 mm deep, drain valve',1,140,75); b(M,'','Tray slides, 55 kg a pair, end stops','unresolved',1,40,'e')
b(M,'CA','Casters 125 mm soft, 250 kg, total lock','price of a like part; Blickle LX-POEV 125 first choice',4,70.15,'S'); b(M,'','Rubber caster pads','like part',4,6.34,'S'); c(M,'HD-01, LE-01','Handles and lifting eyes',1,120,60); b(M,'','Fasteners, hinges, latches, gaskets, labels','mixed',1,150,'e'); c(M,'','Work top, calibration cups, care cabinet',1,70,36)
K='Locks and guards (new)'
b(K,'','Keyed cam lock on the acid cabinet, stainless','CompX Fort 7/8 in, stainless',1,7.37,'S','Not sealed: it sits inside the cabinet door, away from spray'); b(K,'','Vent plugs for the acid cabinet, low and high','unresolved',2,4,'e')
def total(one):
    k='one' if one else 'vol'; s={}
    for x in L:
        if x['only'] and x['only']!=k: continue
        s[x['area']]=s.get(x['area'],0)+x['qty']*(x['one']*(1.9 if x['kind']=='custom' and x['area']!=M else 1) if one else x['vol'])
    return s
V=total(False); O=total(True); labor=607+22.5+22.5+11.25; lab1=60*45
out=[]
def say(t): out.append(t); print(t)
say('%-28s %8s %8s'%('USD','one','at 1,000'))
for a in V: say('%-28s %8.0f %8.0f'%(a,O[a],V[a]))
vt=sum(V.values())+labor; ot=(sum(O.values())+lab1)*1.1+900
say('%-28s %8.0f %8.0f'%('Assembly, test, packing',lab1,labor)); say('%-28s %8.0f %8s'%('Overhead (Version 1 rule)',ot-sum(O.values())-lab1,'-')); say('%-28s %8.0f %8.0f'%('TOTAL',ot,vt))
say('Earlier top-down figures: 14,100 and 5,160')
sv=sum(x['qty']*x['vol'] for x in L if x['only']!='one' and x['basis']=='S'); say('Share of the 1,000-unit parts cost that has a public price behind it: %.0f%%'%(100*sv/sum(V.values())))
pub=sum(x['qty']*x['vol'] for x in L if x['only']!='one' and x['basis']=='S'); est=sum(V.values())-pub
lst=sum(x['qty']*x['one'] for x in L if x['only']!='one' and x['basis']=='S')
say('At 1,000 units, split by how well it is known:'); say('   parts with a public price        %.0f  (%.0f at today\'s single-piece prices; the 28%% discount is assumed)'%(pub,lst)); say('   parts that are estimates         %.0f, of which frame and panels 619, own controller board 210, wire 173'%est); say('   assembly, test, packing          %.0f  (estimate)'%labor)
say('   with no discount on the public prices the total would be %.0f'%(vt-pub+lst))
say('Before this round: 6,967. Saved: %.0f'%(6967-vt))
say('Not taken: half price on valves by contract, and own electronics behind the probes. Neither has a price behind it; bare probes cost 160 to 177, more than the complete ones')
say('Choice that takes something away: ship without the wall adapter, saves %.0f; the machine then runs from battery or solar only'%(136.33*.72))
say('On Version 1\'s own basis this list comes to %.0f, against 7,455 for Version 1'%(sum(V.values())+405+741))
with open(H+'/../v3_bom.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['area','tag','part','candidate','quantity','price for one USD','price at 1000 USD','basis (S = public price, e = estimate)','used on','note'])
    for x in L: w.writerow([x['area'],x['tag'],x['what'],x['part'],x['qty'],x['one'],x['vol'],x['basis'],{'one':'prototype','vol':'production','':'both'}[x['only']],x['note']])
open(H+'/v3_bom_results.txt','w').write('\n'.join(out)+'\n')
print(len(L),'lines',sum('unresolved' in x['part'] for x in L),'unresolved')
