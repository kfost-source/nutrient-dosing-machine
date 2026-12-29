"""Cost of each own board from its parts, for one prototype and for 1,000 machines. Writes boards_cost.csv, boards_parts.csv and boards_cost.json, which calcs/v3_bom.py reads.
S = public price seen on 22 December 2026 (lowest price step shown by the seller), e = estimate. Nobody has quoted."""
import csv,json,os,re,sys,collections
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import boards
S={'TI DRV8825':1.57,'ST STM32C031C6T6':1.15,'ST STM32C011F6P6':.91,'Infineon BTN8982TA':2.78,'TI ADS1232':1.59,'Analog Devices LTC4368':12.29,'TI TPS54360':.39,'Infineon ITS724G':2.33,'Infineon ITS4141N':.92,'Raspberry Pi RP2350B':1.10,'Omron G6S-2':.75,'TI FDC1004':2.29,'Mornsun B2412S':.70}
E={'TE Schrack SR2M':5.0,'TI SN74AHCT':.12,'TI ISO7762':2.0,'onsemi MBRS540':.25,'MBRS540':.25,'any, 10 mohm':.12,'Winbond W25Q128':1.6,'Micro Crystal RV-3028':1.7,'TI THVD1450':.6,'TI LM2936':.8,'TI CSD19536':1.9,'Semtech SM712':.15,'Nexperia PESD5V0':.08,'TI ULN2803':.35,'Toshiba TLP293-4':.55,'Nexperia 74HC123':.15,'TI LMV331':.12,'TI TPS3839':.3,'TI INA180':.3,'ST USBLC6':.12,'Abracon ABM8':.25,'Abracon AOTA':.2,'Vishay IHLP6767':1.6,'APV APH1040':.35,'Eaton KR':.9,'Panasonic EEV':.45,'Panasonic EEE':.22,'Littelfuse 1812':.2,'Littelfuse 0154':.7,'Cree JB2835':.06,'any, 74':.12,'any, 2 mohm':.25,'any, PC817':.06,'any, 3-way':.35,'any, 6x6':.05,'any, 1x':.15,'JST':.2,'M4 screw':.25,'copper only':0,'any, BA':.03,'BSS':.03,'2N7002':.03,'AO3401':.05,'SMCJ':.15,'SMAJ':.08,'SS54':.08,'SS14':.03,'S1M':.02,'B360':.08,'1N4148':.01}
def price(p):
    m=p.mpn
    for t,b in((S,'S'),(E,'e')):
        for k,v in t.items():
            if m.startswith(k): return v,b
    if m.startswith('Phoenix'): return .30*int(re.search(r'5/(\d+)-',m)[1]),'e'          # header and plug, per pole
    if p.ref[0]=='R': return (.05 if 'W' in m else .005),'e'
    if p.ref[0]=='C': return .15 if '1210' in m and '22uF' in m else .10 if '1210' in m or '100V' in m else .04 if '1206' in m or '0805' in m else .008,'e'
    if 'LED' in m: return .02,'e'
    raise SystemExit(f'no price for {m}')
# board: length and width in mm, layers, how many in one machine or kit. All sizes come from the layouts.
SIZE={'SP-1':(100,62,2,1),'PLC-1':(300,88,4,1),'OS-1':(150,88,4,1),'SB-1':(130,90,4,1),'WB-1':(75,50,4,1),'LT':(338,30,2,3),'LT-W':(160,30,2,1),'LD-1':(520,12,2,1),'LR-1':(32,6,2,7),'NB-K':(112,80,4,1)}
EXTRA={'LT':46*34/100,'LT-W':46*34/100}; RATE={'LT':1.6,'LT-W':1.6,'SP-1':1.5}   # side head of the strips in cm2; film, and copper of double thickness, cost more per cm2
rows=[]; tot={}; parts=[]
for f in boards.ALL:
    b=f(); k=b.key.split('_')[0]; P=[p for p in b.parts if p.ref[0] not in'#E']; w,h,la,q=SIZE[k]; c=collections.Counter(); pub=0
    for p in P: v,bs=price(p); c['parts']+=v; pub+=v*(bs=='S'); parts.append([b.key,p.ref,p.value,p.mpn,p.fp,v,bs])
    cm=w*h/100+EXTRA.get(k,0); c['bare board']=cm*(.045 if la==2 else .08)*RATE.get(k,1); c['fitting']=.03*len(P)+.25*sum(p.ref[0]=='J' for p in P)+(2 if k[:2] not in('LT','LD','LR') else .8 if k=='LR-1' else 1); c['program and test']={'PLC-1':6,'OS-1':6,'SB-1':5,'LR-1':.3,'LD-1':.5}.get(k,2)
    vol=sum(c.values()); one=round((2*c['parts']+{'PLC-1':250,'OS-1':190,'SB-1':170,'LT':45,'LR-1':13}.get(k,90))/5)*5       # one: parts at small-lot prices plus a share of a five-board order
    tot[k]=dict(vol=round(vol,2),one=one,qty=q,parts=len(P),public=round(pub,2)); rows.append([b.key,len(P),q,*[round(c[x],2) for x in('parts','bare board','fitting','program and test')],round(vol,2),one,f'{w} x {h}, {la} layers']); print(rows[-1])
with open(H+'/boards_cost.csv','w',newline='') as f: x=csv.writer(f); x.writerow(['board','parts on it','per machine or kit','parts USD at 1000','bare board','fitting','program and test','each at 1000 machines USD','each for one prototype USD','size used for the cost, mm']); x.writerows(rows)
with open(H+'/boards_parts.csv','w',newline='') as f: x=csv.writer(f); x.writerow(['board','reference','value','part number or what to buy','land pattern','price at 1000 USD','basis (S = public price, e = estimate)']); x.writerows(parts)
json.dump(tot,open(H+'/boards_cost.json','w'),indent=1)
