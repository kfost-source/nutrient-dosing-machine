"""Tests design rules on netlist.py: water paths, signal map against the controller code, fuses, voltage drop. A check of the drawings' data, not of a built machine."""
import re,os,sys
from netlist import *
H=os.path.dirname(os.path.abspath(__file__)); bad=0
def ok(name,c,ev=''):
    global bad; bad+=not c; print(('PASS  ' if c else 'FAIL  ')+name+(': '+ev if ev else ''))
G={}
for a,b,*_ in TUBES: G.setdefault(a,[]).append(b)
def paths(a,ends,seen=()):
    if a in ends: yield seen+(a,); return
    for b in G.get(a,[]):
        if b not in seen: yield from paths(b,ends,seen+(a,))
outs={'Outlet %d'%i for i in range(1,9)}; ends=outs|{'Drain hose'}
P=list(paths('House tap',{'TK-W'})); ok('Tap to machine passes a backflow preventer, two shutoffs and an air gap',all({'BF-1','SV-S','IV-01','Air gap'}<=set(p) for p in P) and P!=[])
for src in('TK-M','TK-A','TK-B','TK-C','BT-D','BT-E','BT-U','TK-W'):
    P=list(paths(src,ends)); ok(src+' to any outlet passes the outlet check, SV-01 and a zone valve',P!=[] and all('OC-01' in p and 'SV-01' in p and any(x.startswith('ZV') for x in p) for p in P),'%d paths'%len(P))
P=list(paths('TK-M',ends)); ok('Concentrate can leave only through CV-01',all('CV-01' in p for p in P))
ok('Nothing but plain water can reach the wand',all(not list(paths(s,{'Wand'})) for s in('TK-M','TK-A','TK-B','TK-C','BT-D','BT-E','BT-U')))
ok('Wand line has a vacuum breaker and a check valve',all({'VB-W','CV-W','WV-01'}<=set(p) for p in paths('TK-W',{'Wand'})))
ok('pH up can never reach the mixing tank',not list(paths('BT-U',{'TK-M'})))
ok('Fine acid enters after the water meter, before the mixer',all('MX-03' in p and 'FT-03' not in p for p in paths('DP-F',ends)))
nodes={x for t in TUBES for x in t[:2]}; ok('Every valve is on a line',SHUT<=nodes,str(SHUT-nodes) if SHUT-nodes else '%d valves'%len(SHUT))
core=open(H+'/../controls/core/ndm3_core.h').read()
def fields(name):
    b=re.sub(r'struct Zone \{.*?\} zone','int zone',re.search(r'struct '+name+r' \{(.*?)\n?.*?\};',core,re.S).group(0).split('{',1)[1],flags=re.S); b=re.sub(r'//[^\n]*','',b); return {re.sub(r'\[.*','',x).strip() for d in b.replace('};','').split(';') for x in re.sub(r'^\s*(bool|float|int|uint8_t)\s+','',d.strip()).split(',') if x.strip()}
have=lambda L:{re.sub(r'\[.*','',x).strip() for r in L for x in r[0].split(',')}
o,i=fields('Outputs'),fields('Inputs'); mo,mi=have(OUT),have(INP)|{'outletTrip'}; o-={'op','opValue','opWhere'}; i-={'boards','uncal','opDone','dogs'}   # these travel as messages between the controller and the boards and need no wire. dogs: on the production boards only, by the cable between PLC-1 and OS-1; 0 in the prototype
ok('Every controller output has a terminal',o<=mo,str(o-mo) if o-mo else '%d outputs'%len(OUT)); ok('Every controller input has a terminal',i<=mi,str(i-mi) if i-mi else '%d inputs'%len(INP)); ok('No terminal without code',not(mo-o) and not(mi-i-{'outletTrip'}),str((mo-o)|(mi-i-{'outletTrip'})))
ok('No terminal used twice',len({r[1] for r in OUT})==len(OUT))
q=sum(r[1][0]=='Q' for r in OUT); ok('Switched outputs with 20% spare fit',1.2*q<=36,'%d used of 36 on the prototype'%q)
AMP={16:10,18:7,20:5}; R={16:.0132,18:.021,20:.0333}                       # A in a bundle in a warm box (derated), ohm per m
for f,bus,a,w,L,W,l in BR:
    I=W/24; d=2*L*R[w]*I; ok('%s: load %.1f A, fuse %g A, wire %d AWG'%(f,I,a,w),I*1.25<=a<=AMP[w] and d/24<.10,'drop %.2f V (%.1f%%)'%(d,100*d/24))
AM={10:32.8,12:24.6,14:20.5}; RM={10:.0033,12:.0052,14:.0083}               # one 90 C copper wire in a 50 C box (NEC table 310.16 x 0.82), ohm per m
for n,p,by,lim,w,L,k,W,to in MAIN:
    d=(1+k)*L*RM[w]*W/24; ok('Main wire %s, %s: at most %g A for long, wire %d AWG carries %.1f A at 50 C'%(n,p,lim,w,AM[w]),lim<=AM[w] and lim<=dict(((10,30),(12,25),(14,20)))[w] and d/24<.03,'drop %.2f V (%.1f%%)'%(d,100*d/24))
ok('Fuses on Bus 2 and Bus 3 add up to what M5 is sized for',sum(b[2] for b in BR if b[1]!='always on')==[m for m in MAIN if m[0]=='M5'][0][3])
fu=[f for x in FEED for f in x[3]]; bus={b[0]:b[1] for b in BR}; amp={b[0]:b[2] for b in BR}
ok('Every fuse sits on exactly one feed, and on the feed of its own bus',sorted(fu)==sorted(bus) and all(bus[f]==x[2] for x in FEED for f in x[3]),'; '.join('%s: %s'%(x[0],', '.join(x[3])) for x in FEED))
ok('Three separate feeds, none too full or overloaded',len({x[1] for x in FEED})==3 and all(len(x[3])<=x[4] and sum(amp[f] for f in x[3])<=x[5] for x in FEED) and sum(amp[f] for x in FEED[:2] for f in x[3])<=100,', '.join('%s %g A of %g A'%(x[0],sum(amp[f] for f in x[3]),x[5]) for x in FEED))
two=lambda f:[b for b in BR if b[0]==f][0][1]; ok('Kits, safety relay and outlet processor stay powered after an emergency stop',all(two(f)=='always on' for f in('F2','F3','F4')))
ok('Every pump and valve loses power after an emergency stop',all(b[1]!='always on' for b in BR if re.search(r'P-0|DP-|AP-|SV-|IV-',b[6])))
ok('House water passes the water stop K5 at both shutoffs',all('K5' in SERIES[v] for v in('SV-S','IV-01')))
ok('Filling the mixing tank passes the high switch, and every delivery the outlet relay','K-6' in SERIES['FV-01'] and 'LSHH-M' in COIL['K-6'] and 'K4' in SERIES['SV-01'])
sf={r[1] for r in SAFE}; ok('The water stop has its own look at the meter and the tray',{'FT-01','LS-T','K5'}<=sf); ok('The outlet check has its own probes and relay',{'AT-03','AT-04','K4'}<=sf and not any(r[2] in('AT-03','AT-04') for r in INP))
ok('Everything on data line B1 has a board to answer for it',{q.strip() for r in INP if r[1]=='B1' for q in r[2].split(',')}<=set(B1_NODES)|{'WT-01','WT-02'},', '.join(B1_NODES))
print('%d failed'%bad); sys.exit(bad>0)
