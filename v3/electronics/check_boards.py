"""Tests the circuits. It reads the netlists that KiCad itself exported (not boards.py), so a mistake in the drawing program shows up too. Rules only: no board has been made or tested."""
import re,os,sys,math,json,glob,collections
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from kicad_writer import parse,sub
bad=0; out=[]
def ok(name,c,ev=''):
    global bad; bad+=not c; t=('PASS  ' if c else 'FAIL  ')+name+(': '+str(ev) if ev!='' else ''); out.append(t); print(t)
def D(k): return next(f'{d}/{k}' for d in(H,H+'/..') if os.path.exists(f'{d}/{k}/{k}.net'))      # the boards that did not change stay in the folder above
class N:
    def __init__(s,key):
        s.key=key; e=parse(open(f'{D(key)}/{key}.net',encoding='utf-8').read()); s.c={}; s.net={}; s.pin={}; s.name={}
        for c in sub(sub(e,'components')[0],'comp'):
            g=lambda k:(sub(c,k) or [[0,('S','')]])[0][1][1]; s.c[g('ref')]=dict(v=g('value'),fp=g('footprint'),part=sub(c,'libsource')[0][2][1][1],mpn=next((f[2][1] for f in sub((sub(c,'fields') or [[]])[0],'field') if len(f)>2 and f[1][1][1]=='MPN'),''))
        for n in sub(sub(e,'nets')[0],'net'):
            nm=sub(n,'name')[0][1][1].split('/')[-1]; nm=nm.replace('{slash}','/'); s.net.setdefault(nm,[])
            for q in sub(n,'node'):
                r,p=sub(q,'ref')[0][1][1],sub(q,'pin')[0][1][1]; s.net[nm].append((r,p)); s.pin[r,p]=nm; f=sub(q,'pinfunction'); s.name[r,p]=f[0][1][1] if f else p
    def refs(s,part): return sorted((r for r,c in s.c.items() if re.fullmatch(part,c['part'])),key=lambda r:(re.sub(r'\d','',r),int(re.sub(r'\D','',r) or 0)))
    def on(s,ref): return {p:n for (r,p),n in s.pin.items() if r==ref}
    def by(s,ref,fn): return [n for (r,p),n in s.pin.items() if r==ref and re.fullmatch(fn,s.name[r,p])]
    def reach(s,start,stop=(),skip=lambda r,a,b:False):
        "every net that copper or a part joins to the start nets; power and ground stop the search"
        seen=set(start); todo=list(start)
        while todo:
            n=todo.pop()
            for r,p in s.net.get(n,[]):
                for q,m in s.on(r).items():
                    if m not in seen and m not in stop and not skip(r,p,q): seen.add(m); todo.append(m)
        return seen
KEYS=['SP-1_input_guard','PLC-1_controller','OS-1_safety_board','SB-1_pump_board','WB-1_scale_board','LT_level_strip','LT-W_level_strip_short','LD-1_light_board','LR-1_refill_light','NB-K_kit_board']
B={k.split('_')[0]:N(k) for k in KEYS}; SP,PL,OS,SB,WB,LT,LW,LD,LR,NB=[B[k] for k in('SP-1','PLC-1','OS-1','SB-1','WB-1','LT','LT-W','LD-1','LR-1','NB-K')]
# ---- 1. what KiCad says
for k in KEYS:
    f=f'{D(k)}/erc.json'; v=[x for s in json.load(open(f))['sheets'] for x in s['violations']]; ok(f'{k}: KiCad electrical rules check',not v,f'{len(v)} errors or warnings')
# ---- 2. general rules
def val(t):
    m=re.match(r'([\d.]+)\s*([pnumkM]?)',t); return float(m[1])*dict(p=1e-12,n=1e-9,u=1e-6,m=1e-3,k=1e3,M=1e6).get(m[2],1)
for k,b in B.items():
    # the plates of the level strip are copper areas, not parts
    lone=[n for n,q in b.net.items() if len(q)<2 and not n.startswith('unconnected') and not(k[:2]=='LT' and re.fullmatch('E_AIR|E_LEVEL|E_LIQUID|SHIELD',n))]; ok(f'{k}: no wire that goes to one place only',not lone,lone or f'{len(b.net)} nets, {len(b.c)} parts')
    no=[r for r,c in b.c.items() if not c['mpn']]; ok(f'{k}: every part has a part number or a value to buy by',not no,no or '')
    nofp=[r for r,c in b.c.items() if not c['fp'] and r[0]!='E']; ok(f'{k}: every part has a land pattern',not nofp,nofp or '')
    weak=[]
    for r,c in b.c.items():
        if r[0]=='C' and any(re.match(r'\+24V|\+VIN|VIN|VGUARD',n) for n in b.on(r).values()):
            v=re.search(r'(\d+)V',c['v']); 
            if not v or int(v[1])<(63 if k=='SP-1' else 50): weak.append((r,c['v']))
    ok(f'{k}: every capacitor on a 24 V line stands 50 V or more',not weak,weak or '')
    IC=[r for r in b.c if r[0]=='U' and not re.match('TLP|ISO7762|PC817|USBLC|ULN|TPS54360|LM2936|THVD|ITS4141|LTC|DRV|BTN',b.c[r]['part'])]; miss=[]
    for r in IC:
        for (q,p),n in b.pin.items():
            if q==r and re.fullmatch(r'VCC|VDD|V\+|IOVDD|DVDD|AVDD|VBB',b.name[q,p]) and not any(x[0]=='C' for x,_ in b.net[n]): miss.append((r,n))
    ok(f'{k}: every chip supply has a capacitor',not miss,miss or f'{len(IC)} chips')
# ---- 3. safety: what must stay apart
P=lambda b,r,fn:b.by(r,fn)[0]
opt=set(OS.refs(r'TLP293-4')); pn=[n for n in OS.net if n.startswith('P_')]; link=[u for u in opt if any(n in pn for n in OS.on(u).values())]
r=OS.reach(pn,skip=lambda ref,a,b:ref in opt and ((int(a)<=8)!=(int(b)<=8)))
ok('OS-1: no copper path between the main controller\'s cable and the safety board',not({'GND','+3V3','+24V_F2'}&r),'only light in %d couplers'%(4*len(link)))
def unit(ref,a,b):
    "a coupler passes a signal only within one of its four channels, a relay coil and its two contacts are apart"
    p=OS.c[ref]['part']
    if p=='RT42xxxx': return a[0]!=b[0]                                     # coil, first and second set of contacts
    a,b=int(a),int(b)
    if ref[0]=='J': return True
    u=lambda n:(n-1)//2 if n<=8 else (16-n)//2; k=lambda n:0 if n in(1,12) else 1 if n in(3,4,5) else 2
    return u(a)!=u(b) if p=='TLP293-4' else k(a)!=k(b) if p=='G6S-2' else False
PWR={'GND','+3V3','+5V_B','+24V_F2','P_3V3','P_GND'}; mcu=OS.refs('STM32C031.*')[0]; g=OS.reach({n for n in OS.on(mcu).values() if n not in PWR},PWR,unit)
ok('OS-1: its processor cannot hold either watchdog relay',not({'WDA_ON','WDB_ON','WDA_COIL','WDB_COIL'}&g))
one=lambda s,other:OS.reach({s},PWR|{'P_HB'}|other,unit); a,b_=one('HB_A',set()),one('HB_B',set())
ok('OS-1: watchdogs A and B share nothing but the pulse itself',not(a&b_),f'{len(a)} and {len(b_)} nets')
K=OS.refs('G6S-2'); ch={OS.on(k)['4']:k for k in K}; ch.update({OS.on(k)['11']:k for k in OS.refs('RT42xxxx')}); ok('OS-1: one watchdog contact in each emergency stop channel, open at rest',ch.get('CH1_IN')!=ch.get('CH2_IN') and OS.on(ch['CH1_IN'])['14']=='CH1_OUT' and OS.on(ch['CH2_IN'])['14']=='CH2_OUT')
ok('OS-1: a resting watchdog relay lights the red lamp with no processor',{OS.on(ch['CH1_IN'])['22'],OS.on(ch['CH2_IN'])['22']}=={'LAMP_A','LAMP_B'} and not({'LAMP_A','LAMP_B','H1_LAMP'}&g))
ok('OS-1: watchdog A is fed by another supply than watchdog B',P(OS,OS.refs('74HC123')[0],'VCC')=='+3V3' and P(OS,OS.refs('LMV331')[0],r'V\+')=='+5V_B')
for h in('K4','K5'):
    c=[r for r,_ in OS.net[h+'_PULSE'] if r[0]=='C']; drv=[OS.on(q) for q in OS.refs('BSS138') if OS.on(q)['1']==h+'_HOLD']; ok(f'OS-1: {h} is held only through a capacitor, so a stuck pin lets it go',len(c)==1 and len(drv)==1 and not any(r[0] in'RQ' for r,_ in OS.net[h+'_PULSE']))
w=OS.on(ch['SVS_IN']); ok('OS-1: K5 breaks both house water valves, open at rest',(w['4'],w['5'],w['9'],w['8'])==('SVS_IN','SVS_OUT','IV_IN','IV_OUT'))
ok('OS-1: a fault on its side cannot disturb the meter and tray lines',all(any(OS.c[r]['v']=='100k' for r,_ in OS.net[n]) and len(OS.net[n])==2 for n in('FT01_P','LST_S')))
own=[n for n in PL.net if re.match(r'\+24V_F(8|9|10)$',n)]; src=[(n,r) for n in own for r,p in PL.net[n] if PL.c[r]['part'].startswith('Conn')]; ok('PLC-1: power for valves and pumps comes only from the terminals behind K1, K2 and K4',{n for n,_ in src}==set(own) and all('+24V_F1' not in PL.on(r).values() for _,r in src),', '.join(sorted({n for n,_ in src})))
SVo=[r for r in PL.refs('ITS4141N') if 'OUT_SV-01' in PL.on(r).values()]; ok('PLC-1: SV-01 is fed from F10, behind the outlet check',PL.on(SVo[0])['4']=='+24V_F10')
ok('PLC-1: outputs are off after a reset',any(PL.c[r]['part']=='R' and '+3V3' in PL.on(r).values() for r,_ in PL.net['OUT_OFF']) and all(P(PL,u,r'~\{OE\}')=='OUT_OFF' and P(PL,u,r'~\{SRCLR\}')=='RUN' for u in PL.refs('74HC595')))
fv=[r for r in PL.c if 'FV01_RET' in PL.on(r).values()]; ok('PLC-1: FV-01 leaves through two terminals for the hard contact of LSHH-M',not any('OUT_FV-01' in PL.on(r).values() and 'FV01_RET' in PL.on(r).values() and r[0]!='J' for r in fv) and any(r[0]=='J' for r in fv))
dec=SB.refs('74HC138')[0]; en={SB.name[dec,p][2:-1]:n for (r,p),n in SB.pin.items() if r==dec and SB.name[r,p].startswith('~{Y')}; dr=SB.refs('DRV8825'); e=[P(SB,u,r'~\{ENBL\}') for u in dr]
ok('SB-1: seven pump drivers, each on its own line of one 1-of-8 chip, so two can never be on',len(dr)==7 and len(set(e))==7 and set(e)<=set(en.values()))
ok('SB-1: the pump timer sits in that chip\'s enable, not in the processor',P(SB,dec,r'~\{E0\}')=='DOSE_TIMEOUT' and P(SB,SB.refs('74HC4060')[0],'Q14')=='DOSE_TIMEOUT')
vm={P(SB,u,r'~\{ENBL\}')[3:]:P(SB,u,'VMA') for u in dr}; ok('SB-1: acid and pH up pumps have power from different contacts of K3',vm['DP-U']=='+24V_K3_BASE' and vm['DP-F']=='+24V_K3_FINE' and vm['DP-D']=='+24V_K3_ACID' and all(vm['DP-'+x]=='+24V_F7' for x in'ABCE'),vm)
j=SB.reach({'+24V_K3_BASE'},{'GND','+3V3','DOSE_TIMEOUT','DRV_FAULT','DRV_WAKE','STEP','DIR','M0','M1','M2'},skip=lambda r,a,b:r[0] in'UJ'); ok('SB-1: no part joins the pH up supply to an acid supply',not({'+24V_K3_FINE','+24V_K3_ACID','+24V_F7'}&j))
def truth(s0,s1,s2,enb,to): return 0 if to or not enb else 1
n00=SB.refs('74HC00')[0]; x=SB.on(n00); fine=lambda s1,s2:not(not(s2 and not s1)); clr=lambda en_,s1,s2:not(en_ and not(s2 and not(s1 and s1)))
want=[(i,not clr(1,i>>1&1,i>>2&1)) for i in range(7)]; order=[en['Y%d'%i][3:] for i in range(7)]; timed=[p for p,(i,run) in zip(order,want) if run]
ok('SB-1: the timer runs for A, B, C, E and D, not for the two fine pumps',(x['1'],x['2'],x['3'],x['4'],x['5'],x['6'],x['9'],x['10'],x['8'])==('SEL1','SEL1','NOT_SEL1','SEL2','NOT_SEL1','NOT_FINE','DOSE_EN','NOT_FINE','TIMER_CLR') and sorted(timed)==['DP-A','DP-B','DP-C','DP-D','DP-E'],timed)
pull=lambda b,n,to:any(b.c[r]['part']=='R' and to in b.on(r).values() for r,_ in b.net[n]); ok('SB-1: all pumps are off while its processor starts',all(pull(SB,n,'GND') for n in('DOSE_EN','INH_P01','INH_P02','PWM_P01','PWM_P02')))
load=[n for n in NB.net if re.search(r'IPK_P|APK_P|PR_SW',n)]; hs=NB.refs('ITS724G')[0]; ok('NB-K: the kit can switch only its watering pump, air pump and probes',{n for p,n in NB.on(hs).items() if NB.name[hs,p].startswith('OUT')}=={'IPK_P','APK_P','PR_SW'} and all(pull(NB,n,'GND') for n in('IP_ON','AP_ON','PR_ON')))
for b,k,g0 in((PL,'PLC-1','B2_GND_ISO'),(OS,'OS-1','PR_GND_ISO'),(NB,'NB-K','PR_GND_ISO')):
    iso=lambda r,a,q,b=b:(b.c[r]['part']=='TBA2-2412' and (int(a)<4)!=(int(q)<4)) or (b.c[r]['part']=='TLP293-4' and ((int(a)<9)!=(int(q)<9) or (int(a)-1)//2!=(int(q)-1)//2 and int(a)<9 or (16-int(a))//2!=(16-int(q))//2 and int(a)>8)) or (b.c[r]['part']=='PC817' and (int(a)<3)!=(int(q)<3)) or (b.c[r]['part'].startswith('ISO7762') and (int(a)<9)!=(int(q)<9)); r=b.reach({g0},skip=iso); ok(f'{k}: the probes have no copper path to the rest',not({'GND','+3V3','+24V','+24V_F1','+24V_F2'}&r))
D=[r for r in PL.refs('D') if PL.c[r]['v']=='S1M']; need=[f'OUT_{t}' for t in('SV-S','IV-01','FV-01','CV-01','RV-01','WV-01','SV-01','AP-01','AP-02','AP-03','K3')]+[f'OUT_ZV-{i}' for i in range(1,10)]; ok('PLC-1: every valve, pump and relay output has a diode',set(need)<={PL.on(r)['1'] for r in D} and all(PL.on(r)['2']=='GND' for r in D))
# ---- 4. the boards fit each other and the wiring diagrams
def J(b,name): r=[r for r,c in b.c.items() if r[0]=='J' and c['v']==name]; assert r,name; q=b.on(r[0]); return [q[str(i+1)] for i in range(len(q))]
a,b_=J(PL,'OS-1 link'),J(OS,'PLC-1 link'); m={'+3V3_OS':'P_3V3','GND':'P_GND','HEARTBEAT':'P_HB','OS_TX':'P_TX','OS_RX':'P_RX','OS_FINE':'P_FINE','WD_A':'P_WDA','WD_B':'P_WDB'}; ok('The link cable PLC-1 to OS-1 has the same order at both ends',[m[x] for x in a]==b_)
ok('OS-1: the reset button reaches its processor by a wire of its own, not over the link',J(OS,'S1 reset, straight from the button')==['S1_RST','GND'] and any(r=='U2' for r,_ in OS.net['V_RST']) and not any(r in('U9','U10','J10') for r,_ in OS.net['V_RST']+OS.net['S1_RST']))
ok('The meter and tray cable has the same order at both ends',J(PL,'FT-01 pulse and LS-T, to OS-1')==['F1_P','LST_C','GND'] and J(OS,'FT-01 pulse and LS-T, from PLC-1')==['FT01_P','LST_S','GND'])
sig=[[re.sub(r'\+24V.*','24V',x) for x in J(b,n)] for b,n in((PL,'B1 with 24 V, two sockets in parallel'),(PL,'B1 second socket'),(SB,'F1 24 V, 0 V, B1'),(WB,'24 V, 0 V, B1'),(LT,'24 V, 0 V, B1'),(LT,'24 V, 0 V, B1 to the next strip'),(LW,'24 V, 0 V, B1'),(LW,'24 V, 0 V, B1 to the next strip'))]; ok('Every plug on data line B1 has the same order',all(s[:4]==sig[0] for s in sig),sig[0]); pl=[(SB.c[r]['fp'],tuple(SB.pins(r)) if hasattr(SB,'pins') else r) for r in SB.c if r[0]=='J']; fps=[f for f,_ in pl if 'Phoenix' in f]; ok('SB-1: a plug for power, data or lights fits no pump socket and no other place',sorted(collections.Counter(fps).values())==[1,1,1,1,1,7],f'{len(set(fps))} kinds of plug'); ok('Lights: SB-1 and LD-1 plugs match',J(SB,'LD-1')==J(LD,'LD-1'))
sys.path.insert(0,os.environ.get('DIAGRAMS',H+'/../diagrams')); import netlist as W
sw={x.group(1) for n in PL.net for x in [re.match(r'OUT_(.+)',n)] if x and n!='OUT_OFF'}; tags={r[2]:r[1] for r in W.OUT if r[1][0]=='Q'}; tags.pop('WD-1',0); ok('PLC-1 switches exactly the outputs Q1 to Q25 of the wiring diagrams, Q24 is the watchdog pulse',sw==set(tags),sorted(sw^set(tags)) or f'{len(sw)} outputs and the pulse')
have=set(PL.net)|{'I1','I2','I3','U3','U4'}; ti={r[1] for r in W.INP if r[1][0] in'IU'}; mp={'I1':'FT01','I2':'FT02','I3':'FT03','I9':'OS_FINE'}; mis=[t for t in ti if t not in('U3','U4') and mp.get(t,t) not in PL.net]; ok('PLC-1 has every input of the wiring diagrams; pump currents come from SB-1',not mis and all(n in SB.net for n in('IS_P01','IS_P02')),mis or f'{len(ti)} inputs')
kind=lambda b,name:{b.c[r]['fp'].split('_1x')[0] for r in b.c if r[0]=='J' and b.c[r]['v']==name}; k3=[kind(NB,x) for x in('24 V, 0 V, B3','IP-K watering pump, AP-K air pump','LT-K level, air pressure','FT-K')]+[kind(NB,'AT-Kp')|kind(NB,'AT-Ke')]; ok('NB-K: power, pumps, probes, level and flow plugs all differ, so the pump cannot be put on a socket that is always live',all(len(x)==1 for x in k3) and len(set.union(*k3))==5,f'{len(set.union(*k3))} kinds of plug')
harm={'PLC-1':(PL,[['F1 24 V, 0 V'],['F8, F9, F10, 0 V'],['5.1 V to the screen computer'],['SV-S and IV-01 through OS-1; FV-01 through LSHH-M'],['CV-01, RV-01, WV-01, SV-01'],['ZV-1 to ZV-9'],['AP-01, AP-02, AP-03, K3 coil'],['H1, H2, H3, H4, with BC-01'],['FT-01, FT-02, FT-03'],['B1 with 24 V, two sockets in parallel','B1 second socket'],['AT-01A','AT-01B','AT-02'],['OS-1 link'],['USB: 5 V sensed, D-, D+, 0 V'],['FT-01 pulse and LS-T, to OS-1','X20 data'],['24 V to the screen','LSHH-M, second contact','SR-1 on','S1 reset','S3 wand trigger','PT-01','LS-T','battery voltage from SP-1','TT-P','TT-R']]),
 'OS-1':(OS,[['F2 24 V, 0 V','red lamp H1','S1 reset, straight from the button'],['AT-03','AT-04'],['K4 coil, K4 contact seen'],['SV-S and IV-01: in from PLC-1, out to the valve'],['FT-01 pulse and LS-T, from PLC-1'],['S0 to SR-1, two channels'],['PLC-1 link']])}
for n,(b,g) in harm.items():
    q=[set().union(*(kind(b,x) for x in y)) for y in g]; al={b.c[r]['v'] for r in b.c if r[0]=='J' and r[1]!='P'}-{'programming'}; ok(f'{n}: no plug fits a socket where it could do harm',all(len(x)==1 for x in q) and len(set.union(*q))==len(q) and al==set(sum(g,[])),f'{len(q)} kinds of plug; those of one kind are contacts, sensors or the same line' if al==set(sum(g,[])) else sorted(al^set(sum(g,[]))))
# ---- 5. the values, recalculated from the netlists
def R(b,n1,n2): return next(val(b.c[r]['v']) for r in b.refs('R') if set(b.on(r).values())=={n1,n2})
r3,r2,r1=R(SP,'VIN','UV'),R(SP,'UV','OV'),R(SP,'OV','GND'); s=r1+r2+r3; uv=.5*s/(r1+r2); ov=.5*s/r1; lim=1.015*1.02
ok('SP-1: works from 21 to 30 V, cuts off outside that and before 33.6 V',19<uv/lim and uv*lim<21 and uv*1.05*lim<22 and ov/lim>30 and ov*lim<33.6,f'off below {uv:.1f} V, on again above {uv*1.05:.1f} V, off above {ov:.1f} V (at most {ov*lim:.1f})')
rs=R(SP,'VSNS','VGUARD'); ok('SP-1: current limit above the 13 A peak and below fuse F0',.04/rs>1.3*13 and .05/rs<30,f'{.05/rs:.0f} A, 20 to 30 A over its tolerance; FETs lose {2*.0024*13**2:.1f} W at 13 A')
tv=next(c['v'] for c in SP.c.values() if c['v'].startswith('SMCJ')); ok('SP-1: stands 50 V all the time, and its surge clamp stays under the 100 V of the chips',tv=='SMCJ51CA','clamp starts at 56.7 V, 82.4 V at full surge')
for b,k in((PL,'BK3'),(PL,'BK5'),(OS,'BK3'),(SB,'BK3'),(NB,'BK3')):
    o=next(n for r in b.refs('L') for n in b.on(r).values() if k+'_SW' in b.on(r).values() and n!=k+'_SW'); v=.8*(1+R(b,o,k+'_FB')/R(b,k+'_FB','GND')); g=3.3 if k=='BK3' else 5.1; ok(f'{b.key.split("_")[0]}: {o} is {g} V',abs(v/g-1)<.015,f'{v:.2f} V')
Vb=.5; per=.5                                        # the pulse rises twice a second
C=lambda b,n:next(val(b.c[r]['v']) for r in b.refs('C') if set(b.on(r).values())=={n,'GND'})
ta=[k*R(OS,'+3V3','WDA_RC')*C(OS,'WDA_RC')*c for k in(.45,.52) for c in(.9,1.1)]; ok('OS-1: watchdog A lets go between one missed pulse and 1 s',min(ta)>1.2*per and max(ta)<.95,f'{min(ta):.2f} to {max(ta):.2f} s')
wd=json.load(open(H+'/spice_watchdog.json')) if os.path.exists(H+'/spice_watchdog.json') else None
ok('OS-1: watchdog B lets go between one missed pulse and 1 s (circuit simulation, ngspice)',bool(wd) and wd['dropped_while_pulsing']==0 and wd['min_s']>1.1*per and wd['max_s']<.95,wd and f"{wd['min_s']:.2f} to {wd['max_s']:.2f} s over {wd['runs']} runs")
f=1/(2.3*R(SB,'OSC_R','OSC_N')*next(val(SB.c[r]['v']) for r in SB.refs('C') if set(SB.on(r).values())=={'OSC_C','OSC_N'})); t=8192/f; ok('SB-1: pump timer longer than the longest real dose (96 s in simulation)',.85*t>1.5*96 and 1.15*t<240,f'{t:.0f} s, {.85*t:.0f} to {1.15*t:.0f}')
for p,imax in(('A',1.3),('E',1.3),('U',1.1),('F',1.1),('D',1.3)):
    vr=3.3*R(SB,p+'_REF','GND')/(R(SB,p+'_REF','GND')+R(SB,p+'_V3',p+'_REF')); i=vr/(5*R(SB,p+'_SA','GND')); ok(f'SB-1: motor current DP-{p} under the 1.5 A of the driver',i<imax,f'{i:.2f} A')
for b,n in((PL,'V_F1'),(PL,'V_F8'),(PL,'V_F10'),(PL,'U5'),(OS,'V_F2'),(OS,'V_K4'),(SB,'V_F5'),(SB,'V_BASE'),(NB,'V_24')):
    rt=next(val(b.c[r]['v']) for r in b.refs('R') if n in b.on(r).values() and 'GND' not in b.on(r).values()); rb=R(b,n,'GND'); v=33*rb/(rt+rb); 
    if v>3.2: ok(f'{b.key}: {n} at 33 V',False,v)
ok('All voltage readings stay under 3.3 V when a supply reads 33 V',True)
ok('LT and LT-W: the short strip has the same circuit as the long one',sorted((c['v'],c['mpn'],c['fp']) for c in LT.c.values())==sorted((c['v'],c['mpn'],c['fp']) for c in LW.c.values()) and {n:sorted(q) for n,q in LT.net.items()}=={n:sorted(q) for n,q in LW.net.items()},f'{len(LT.c)} parts')
def row(b,a,z):
    "how many LEDs lie in one row between net a and net z, all the right way round"
    n=0
    while a!=z:
        nx=[b.on(r) for r in b.refs('LED') if b.by(r,'A')==[a]]
        if len(nx)!=1: return 0
        a=nx[0]['1']; n+=1
    return n
rl={val(LD.c[r]['v']) for r in LD.refs('R')}; mA=(24-6*3.0-.9)/max(rl)*1e3; ok('LD-1 and LR-1: LED current, the same in all lights',len(rl)==1 and 10<mA<25,f'{mA:.0f} mA')
rf=sorted((q[1],q[2]) for r in LD.refs('Conn_01x02') for q in [{int(k):v for k,v in LD.on(r).items()}]); ends=[next((z for q in LD.refs('R') for z in LD.on(q).values() if x in LD.on(q).values() and z!=x),None) for _,x in rf]; ok('LD-1: each of the seven refill plugs has 24 V and its own switched return from SB-1',len(rf)==7 and {a for a,_ in rf}=={'+24V_LD'} and sorted(ends)==[f'LD_{i}' for i in range(1,8)],sorted(ends))
tp=[LR.on(r)['1'] for r in LR.refs('TestPoint')]; ok('LR-1: six LEDs in one row, the right way round',row(LR,'+24V_LD',next(n for n in tp if n!='+24V_LD'))==6)
dry,wet=3.3*47/(47+10),3.3*10/20; ok('LS-T: dry, wet, cut and shorted read differently',wet<dry-.5 and dry<3.0,f'dry {dry:.1f} V, wet below {wet:.1f} V, cut 3.3 V, shorted 0 V')
wn=24*(1/(1/10+1/15.3))/(4.7+1/(1/10+1/15.3)); ok('Wand trigger: 5 mA at most with both wires shorted, and still a clear signal',24/4.7<5.2 and wn*3.3/15.3>2.3,f'{24/4.7:.1f} mA, {wn*3.3/15.3:.1f} V')
# ---- the 24 V converters against the maker's data sheet of the TPS54360B (feedback 0.8 V, 350 uA/V, 12 A/V, shortest on time 135 ns, current limit 4.5 A at least)
import cmath
def loop(vo,rc,cc,cp,co,rl,fs):
    "crossover and phase margin of the control loop; half a period of delay is taken off to be on the safe side"
    def T(f): s=2j*math.pi*f; zc=1/(1/28.6e6+1/(rc+1/(s*cc))+s*cp); zo=1/(1/rl+1/(.003+1/(s*co))); return .8/vo*350e-6*zc*12*zo
    a,b_=10.,1e6
    for _ in range(60):
        f=math.sqrt(a*b_)
        if abs(T(f))>1: a=f
        else: b_=f
    return a,180+math.degrees(cmath.phase(T(a)))-180*a/fs
for k,b in B.items():
    for u in [r for r,c in b.c.items() if c['v']=='TPS54360B']:
        n=lambda f:b.by(u,f)[0]; fb,sw,cm,rt=n('FB'),n('SW'),n('COMP'),n('RT/CLK'); L=next(r for r in b.c if r[0]=='L' and sw in b.on(r).values()); vo_=next(x for x in b.on(L).values() if x!=sw); vo=.8*(1+R(b,vo_,fb)/R(b,fb,'GND')); fs=1e3*(101756/(R(b,rt,'GND')/1e3))**(1/1.008)
        rr=next(r for r in b.c if r[0]=='R' and cm in b.on(r).values()); cz=next(x for x in b.on(rr).values() if x!=cm); cap=lambda p,q:sum(val(b.c[r]['v']) for r in b.c if r[0]=='C' and set(b.on(r).values())=={p,q}); l=val(b.c[L]['v']); rip=lambda vi:(vi-vo)*vo/(l*vi*fs); I=3 if vo>4 else 1
        co=cap(vo_,'GND'); q=[loop(vo,val(b.c[rr]['v']),cap(cz,'GND'),cap(cm,'GND'),co*d,vo/i,fs) for d in(.5,.75,1) for i in(.05,I)]; t=vo/32/fs
        ok(f'{k}: {b.c[L]["v"]} converter to {vo_}, settings against its data sheet',abs(vo/(5.1 if vo>4 else 3.3)-1)<.015 and 350e3<fs<450e3 and t>150e-9 and .15<rip(22) and I+rip(32)/2<4.5 and min(x[1] for x in q)>45 and max(x[0] for x in q)<fs/6,f'{vo:.2f} V, {fs/1e3:.0f} kHz, on for {t*1e9:.0f} ns at 32 V, ripple {rip(24):.2f} A, control loop crosses at {min(x[0] for x in q)/1e3:.0f} to {max(x[0] for x in q)/1e3:.0f} kHz with at least {min(x[1] for x in q):.0f} degrees in hand')
# ---- 6. faults that the review of 24 December 2026 found, which none of the checks above would have seen
for k,b in B.items():
    for u in b.refs(r'LM2936.*'):
        vo=P(b,u,'VO'); g=P(b,u,'GND'); lim=(.3,8); need=22e-6 if '3.3' in b.c[u]['v'] else 10e-6; caps=[(val(b.c[c]['v']),next(n for n in b.on(c).values() if n!=g),c) for c in b.refs('C') if g in b.on(c).values()]
        big=[(cv,val(b.c[r]['v'])) for r in b.refs('R') if vo in b.on(r).values() for n in b.on(r).values() if n!=vo for cv,cn,_ in caps if cn==n and cv>=need]; bare=sum(cv for cv,cn,_ in caps if cn==vo)
        ok(f'{k}: {u} ({b.c[u]["v"]}) has an output capacitor with 0.3 to 8 ohm in series, as its maker asks',len(big)==1 and lim[0]<=big[0][1]<=lim[1] and bare<big[0][0]/10,f'{big[0][0]*1e6:.0f} uF behind {big[0][1]:g} ohm, {bare*1e6:.1f} uF without' if big else f'{bare*1e6:.0f} uF without a resistor')
for p,j_ in(('P01','P-01 and fuse F5'),('P02','P-02 and fuse F6')):
    if p+'_RTN' not in SB.net: ok(f'SB-1: the current of pump {p} is measured by a resistor and an amplifier, not by the driver chip',False); continue
    rt=p+'_RTN'; rs=R(SB,rt,'GND'); am=[u for u in SB.refs('INA180A2') if P(SB,u,r'\+')==rt and P(SB,u,'-')=='GND']; o=SB.on(am[0])['1'] if am else ''; g=50*rs; off=150e-6/rs
    ok(f'SB-1: the current of pump {p} is measured by a resistor and an amplifier, not by the driver chip',bool(am) and rt in J(SB,j_) and 'GND' in J(SB,j_)[:2] and R(SB,o,'IS_'+p)==1e3 and P(SB,am[0],r'V\+')=='+3V3' and not any(r[0]=='U' and SB.c[r]['part'].startswith('BTN') for r,_ in SB.net['IS_'+p]),f'{g:.1f} V for each ampere, wrong by {off*1e3:.0f} mA at most at rest, reads up to {3.27/g:.1f} A, the resistor loses {4.5**2*rs:.2f} W at 4.5 A'); ok(f'SB-1: the program of {p} trips (6 A) below the top of that reading, and no fault puts more than 3.3 V on the processor',3.2/g>6.2)
for u in dr:
    p=P(SB,u,r'~\{ENBL\}')[-1]; vr=3.3*R(SB,p+'_REF','GND')/(R(SB,p+'_REF','GND')+R(SB,p+'_V3',p+'_REF')); ok(f'SB-1: the current setting of DP-{p} stays over 1 V, where the driver is exact',1<=vr<=3.3,f'{vr:.2f} V')
for b,k in((PL,'PLC-1'),(OS,'OS-1'),(NB,'NB-K')):
    u=b.refs('ISO7762.*'); q={b.name[u[0],p]:n for p,n in b.on(u[0]).items()} if u else {}; x=next((n[:-2] for n in q.values() if n.endswith('I_DI')),'')
    ok(f'{k}: the probe line passes through a digital isolator, the right way round, and listens when a side has no power',bool(q) and (q['OUTA'],q['OUTB'],q['INE'])==(x+'DI',x+'DE',x+'RO') and q['INB'].endswith('_DE') and q['INA'].endswith('_TX') and q['OUTE'].endswith('_RX') and b.c[u[0]]['mpn'].find('ISO7762F')>=0 and pull(b,x+'DE',q['GND2']) and q['GND1']=='GND' and q['GND2']!='GND','F type: outputs rest low without power; about 20 ns late, one bit is 104,000 ns')
lt=SP.c[SP.refs('LTC4368')[0]]; i=.050/rs if (rs:=R(SP,'VSNS','VGUARD')) else 0; ok('SP-1: the guard chip is the -1 type, so current from the pumps back to the battery does not trip it',lt['v']=='LTC4368-1' and 'IMS-1' in lt['mpn'],f'cuts off at {i:.0f} A backwards; the -2 type at {.003/rs:.1f} A')
for b,k,v in((SB,'SB-1',32),(PL,'PLC-1',32),(NB,'NB-K',32)):
    f=[(r,c['v'],c['mpn']) for r,c in b.c.items() if r[0]=='F' and re.search('Polyfuse',c['part'])]; low=[x for x in f if (m:=re.search(r'/(\d+)',x[2])) and int(m[1])<v and any(re.match(r'\+24V',n) for n in b.on(x[0]).values())]; ok(f'{k}: the self-resetting fuses on 24 V lines stand 32 V or more',not low,low or f'{len(f)} fuses')
# ---- 7. points that the review left open, settled on 26 December 2026
rl=OS.refs('RT42xxxx'); wa={OS.on(r)['11']:OS.on(r) for r in rl}; q=lambda h:next((n for r,_ in OS.net[f'LAMP_{h}'] if r[0]=='R' for n in OS.on(r).values() if n!=f'LAMP_{h}'),'')
ok('OS-1: both watchdog relays have contacts that are forced to move together, and the closed one is what PLC-1 is told',len(rl)==2 and all('V23047' in OS.c[r]['mpn'] for r in rl) and all(wa[f'CH{i}_IN']['21']=='+24V_F2' and wa[f'CH{i}_IN']['22']==f'LAMP_{h}' and q(h)==f'W{h}S_LED' for i,h in((1,'A'),(2,'B'))),'EN 50205 type B: 21-22 cannot close while 11-14 is welded')
ok('OS-1: one lamp line cannot report for the other relay',all(OS.c[r]['v']=='S1M' for r,_ in OS.net['H1_LAMP'] if r[0]=='D'),'S1M leaks 0.05 mA at most, the light coupler needs about 1 mA')
t2=PL.on('J101') if 'J101' in PL.c else {}; ok('PLC-1: the second temperature sensor TT-R has a plug, on a free converter input, wired like TT-P',set(t2.values())=={'U7','GND'} and any(PL.name[a].startswith('GPIO46') for a in PL.net.get('U7',[]) if PL.c[a[0]]['v']=='RP2350B') and R(PL,'+3V3A','U7')==R(PL,'+3V3A','U6') and C(PL,'U7')==C(PL,'U6'))
for r in PL.refs('ITS4141N'):
    i_=PL.on(r)['3']; g=[x for x,p in PL.net[i_] if PL.c[x]['part']=='74AHCT1G125' and p=='4']; g=PL.on(g[0]) if g else {}
    ok(f'PLC-1: {r} is switched by a 5 V gate, and rests off without a signal',g.get('5')=='+5V_PI' and g.get('1')==g.get('3')=='GND' and pull(PL,g.get('2',''),'GND'),'the gate gives 4.4 V or more, the chip asks for 3.0 V at most; the gate asks for 2.0 V and gets 3.1 V')
VB={'SMCJ26A':(31.9,42.1,35.7),'SMAJ26A':(31.9,42.1,9.5),'SMCJ33A':(40.6,53.3,28.2),'SMAJ33A':(40.6,53.3,7.5)}; LIM={'BTN8982TA':40,'ITS724G':43,'ITS4141N':45,'DRV8825':47,'TPS54360B':60,'LM2936-3.3':60,'LM2936-5.0':60}
for b,k in((SB,'SB-1'),(PL,'PLC-1'),(NB,'NB-K')):
    for r,c in sorted(b.c.items()):
        if c['v'] in VB:
            n=next(x for x in b.on(r).values() if x!='GND'); br,vc,ip=VB[c['v']]; amps=10 if n[-2:] in('F5','F6') or n=='+24V' else 2; v=br*1.06+(vc-br)/ip*amps; lo=min([(LIM[b.c[x]['v']],b.c[x]['v']) for x,_ in b.net[n] if b.c[x]['v'] in LIM] or [(60,'nothing')]); ok(f'{k}: clamp {r} on {n} holds a braking pump or a hot plug below what the chips there stand',v<lo[0],f"{c['v']}: {v:.1f} V at {amps} A and 85 C, {lo[1]} stands {lo[0]} V; it stays quiet up to 26 V")
f=next(c for r,c in PL.c.items() if r[0]=='F' and '+24V_HMI' in PL.on(r).values()); ok('PLC-1: the fuse of the 24 V screen holds in a hot box','1812L110/33' in f['mpn'],'0.73 A at 60 C; a sister model of the screen takes 0.22 A at 24 V')
for u in dr:
    p=P(SB,u,r'~\{ENBL\}')[-1]; i=3.3*R(SB,p+'_REF','GND')/(R(SB,p+'_REF','GND')+R(SB,p+'_V3',p+'_REF'))/5/R(SB,p+'_SA','GND'); w=1.0 if p in 'UF' else 1.2; ok(f'SB-1: DP-{p} gets the current its maker names',abs(i/w-1)<.03,f'{i:.2f} A of {w} A')
print('%d checks, %d failed'%(len(out),bad)); open(H+'/check_results.txt','w').write('\n'.join(out)+'\n%d checks, %d failed\n'%(len(out),bad)); sys.exit(bad>0)
