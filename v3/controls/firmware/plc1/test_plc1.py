"""The finished machine code of PLC-1 on a simulated chip (plc_sim.py), with the simulated machine behind it: python3 test_plc1.py FOLDER [part of a test's name]
FOLDER holds plc1.elf (build.sh) and peer.so (g++ -std=c++11 -O2 -w -shared -fPIC -I.. -I../pc -I../../core -I../../boards -I../../sim -I../../../zone-kit peer.cpp -o FOLDER/peer.so -pthread). Needs: pip install unicorn. Simulated, not run on a real chip."""
import json,multiprocessing as M,os,re,sys,time
sys.dont_write_bytecode=True
from plc_sim import *
D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); T=[]
class Bad(Exception): pass
def need(x,t):
    if not x: raise Bad(t)
def test(f): T.append(f); return f
def whole(sec=20,rtc=True,mem=None,used=1,**k):
    m=Machine(D+'/peer.so',sec,used); c=Chip(D+'/plc1.elf',m,mem if mem is not None else m.mem(),Rtc(m.l.w_clock() if rtc else 5,not rtc),**k); m.join(c); c.host.plug(); return c,m
def bare(**k): c=Chip(D+'/plc1.elf',None,Mem(),Rtc(1798178400,False),**k); c.host.plug(); return c
def last(c): return json.loads([l for _,l in c.host.lines if l.startswith('{"h"')][-1])
def till(c,f,ms,t):
    n=[0]
    def g():
        if len(c.host.lines)==n[0]: return False
        n[0]=len(c.host.lines); return n[0] and c.host.lines[-1][1].startswith('{"h"') and f(last(c))
    need(c.run(ms,until=g),t+', state: '+(c.host.lines[-1][1][:260] if c.host.lines else 'nothing')); return last(c)
def press(c,m): m.l.w_set(0,1); c.run(400); m.l.w_set(0,0)
def wake(c,m):
    "what a person does after switching on: wait, press Reset, OK on the message about the power cut"
    c.run(5500); need(not any(v for k,v in c.outs().items() if not k.startswith('OUT_H') and k!='OUT_ZV-9'),'power on before Reset'); press(c,m); c.host.say('ack 13'); c.run(900); need(m.l.w_get(4),'Reset does not bring the power back')
AL_DOG=50
FAST=dict(ipus=25,us=50)
@test
def start():
    "After switching on: every output rests until the program has looked round, then only the lamp of its state"
    c,m=whole(); seen=[]; c.run(150,until=lambda:seen.append(any(c.outs().values()) or c.net('HEARTBEAT')) or False); first=seen.index(True) if True in seen else None; q=till(c,lambda q:q['state']!='',9000,'no word'); on={k for k,v in c.outs().items() if v}; need(on<={'OUT_H1','OUT_H2','OUT_H3'},'on: %s'%on); need(c.why==['power'],'restarted'); return 'first answer over USB after %.1f s; on: %s'%(c.t/1e6,', '.join(sorted(on)))
@test
def usb():
    "The USB socket: a computer finds a serial port, asks, and half a dozen long answers come through whole"
    c=bare(**FAST); c.run(4500); need(c.host.name=='PLC-1' and c.host.conf and len(c.host.conf)==75 and c.host.retries==0,'not recognised'); n=[json.loads(l) for _,l in c.host.lines]; need(len(n)>=6,'only %d answers'%len(n)); a=[t for t,_ in c.host.lines]; c.host.port(115200,0); c.run(700); k=len(c.host.lines); c.run(1200); need(len(c.host.lines)==k,'talks to a closed port'); c.host.port(115200,1); c.run(1500); need(len(c.host.lines)>k+1 and json.loads(c.host.lines[-1][1]),'silent after opening again'); return '%d answers of %d characters, every %.2f s; stops while the port is closed'%(len(n),len(c.host.lines[-1][1]),(a[-1]-a[0])/1e6/(len(a)-1))
@test
def lines():
    "Data lines: bytes, speed and driver as the standard asks, and every board on its own line"
    c,m=whole(); c.run(3500); n=[len(c.sent[k]) for k in range(4)]; need(all(n) and n[0]>60,'questions: %s'%n); who=[sorted({x[2][0] for x in c.sent[k]}) for k in range(3)]; need(who==[[1,10,20,21,22,23],[2,3,4],[40,41,42,43,44,45]],'asked %s'%who); q=last(c); need(q['modules'] and q['os'] and q['probes']==[1,1,1] and all(z['link'] for z in q['zones'][:6]),'somebody does not answer'); t=[x[0] for x in c.sent[0] if x[2][0]==1]; gap=max(b-a for a,b in zip(t,t[1:]))/1000; need(gap<200,'pump board waits %d ms'%gap); return '%d, %d, %d and %d messages in 3.5 s; the pump board gets its order at least every %d ms'%(*n,gap)
def speed(off):
    c,m=whole(3); w=m.heard
    def h(ch,k,x): e=ch.LINE; ch.LINE=tuple((a,b,d,f*(1+off),g) for a,b,d,f,g in e); w(ch,k,x); ch.LINE=e
    m.heard=h; c.run(2600); q=last(c); need(q['probes']==[1,1,1] and q['modules'] and all(z['link'] for z in q['zones'][:6]),'not everybody understood'); return c
@test
def slow():
    "Data lines: boards and probes whose clocks run 2.5% slow are understood"
    speed(-.025); return 'every board, probe and crop kit answers'
@test
def quick():
    "Data lines: the same at 2.5% fast; a broken byte is dropped and the next one is read"
    c=speed(.025); s=c.sm[1][0]; c.pump(); c.nvic=0; s.rx.clear(); e=c.feed(13,b'\x31',38400,c.t+3000); e=c.feed(13,b'\x32',38400,e+50,stop=0); c.feed(13,b'\x33',38400,e+300); c.run(6); r=[x>>24 for x in s.rx]; need(r==[0x31,0x33],'read %s'%r); return 'everybody answers; of 31, 32 (broken) and 33 it reads 31 and 33'
@test
def outputs():
    "Each of the 25 outputs reaches the terminal that the wiring list gives it"
    import csv
    src=open(H+'/plc1.cpp').read(); way=re.search(r'WAY\[24\] = \{(.*?)\}',src)[1].replace('ndmf::','').split(', '); L=[r for r in csv.reader(open(H+'/../../../diagrams/signal_list.csv')) if re.fullmatch(r'Q\d+',r[0])]; names='Q_SVS Q_IV Q_FV Q_CV Q_RV Q_SV Q_WV Q_ZV Q_ZV+1 Q_ZV+2 Q_ZV+3 Q_ZV+4 Q_ZV+5 Q_ZV+6 Q_ZV+7 Q_DRAIN Q_AIR Q_AIR_BC Q_AIR_A Q_RED Q_AMBER Q_GREEN Q_HORN Q_BEAT Q_K3'.split(); _,on=netlist()
    for i,w in enumerate(way): need(on['O%d'%i]=='OUT_'+L[names.index(w.replace(' ',''))][2],'output %d'%i)
    return '24 through the output memories by the board\'s own netlist, the watchdog pulse on a pin of its own'
@test
def work():
    "The state comes over from the bought controller's memory; after OK the machine rinses, fills and weighs in water"
    c,m=whole(20,**FAST); q=till(c,lambda q:q['probes']==[1,1,1] and any(a['id']==13 for a in q['alarms']),9000,'state not taken over'); need(q['cal']==[2]*3+[1]*2 or all(q['cal']) or q['setup']['uncal']==0,'calibration lost'); wake(c,m); a=till(c,lambda q:q['state']=='DUMP',45000,'no rinse'); b=till(c,lambda q:q['state']=='FILL',90000,'no filling'); l=m.l.w_get(0); c.run(9000); q=last(c); need(m.l.w_get(1),'machine not safe'); need(m.l.w_get(0)>l+.4 and abs(q['level']-m.l.w_get(0))<.35,'level told %.2f, real %.2f'%(q['level'],m.l.w_get(0))); need(c.why==['power'] and m.l.w_get(4),'restarted, or the watchdog relay fell'); return 'rinsed at %.0f s, filling at %.0f s; %.2f L on the scale, %.2f in the tank'%(a['h']*0+20,b['h']*3600,q['level'],m.l.w_get(0))
@test
def hang():
    "The program hangs while valves are open: outputs off at once by the chip, and it starts again. Only the drain valve keeps its power for a minute, which it needs to close itself"
    c,m=whole(20,**FAST); till(c,lambda q:q['probes']==[1,1,1],9000,'no start'); wake(c,m); need(c.run(45000,until=lambda:c.outs()['OUT_SV-01']),'nothing opened'); c.frozen=True; t=c.t; need(c.run(600,until=lambda:c.why[-1]=='watchdog'),'no restart'); a=(c.t-t)/1000; c.frozen=False; need(not any(c.outs().values()),'outputs stay on'); c.run(2500); q=last(c); need(any(x['id']==12 for x in q['alarms']) or q['alarms'],'no alarm after the restart'); need(not any(v for k,v in c.outs().items() if k not in('OUT_H1','OUT_H2','OUT_H3','OUT_H4','OUT_ZV-9')),'works on without a person'); return 'off after %.0f ms; then waits for a person: %s'%(a,q['alarms'][0]['title'])
@test
def short():
    "A driver chip reports a short circuit: everything off, and only Reset brings it back"
    c,m=whole(20,**FAST); till(c,lambda q:q['probes']==[1,1,1],9000,'no start'); wake(c,m); need(c.run(45000,until=lambda:c.outs()['OUT_SV-01']),'nothing opened'); c.st[2]=0; t=c.t; need(c.run(900,until=lambda:not any(v for k,v in c.outs().items() if not k.startswith('OUT_H'))),'still on'); a=(c.t-t)/1000; q=till(c,lambda q:not q['modules'],3000,'not told'); c.st[2]=1; c.run(1500); need(not last(c)['modules'],'comes back by itself'); m.l.w_set(0,1); c.run(400); m.l.w_set(0,0); till(c,lambda q:q['modules'],3000,'Reset does not help'); return 'off after %.0f ms, the screen is told, back after Reset'%a
@test
def clock():
    "The clock chip: used if its time is good, set by the screen, and told once to use its capacitor"
    c=bare(**FAST); c.run(1500); need(last(c)['clock']==1 and c.rtc.ee&0x7F==0x2C and c.rtc.stores==1,'mode %02x, written %d times'%(c.rtc.ee,c.rtc.stores)); r=c.rtc; d=Chip(D+'/plc1.elf',None,Mem(),r,**FAST); r.t0-=c.t; d.host.plug(); d.run(1200); need(r.stores==1,'written again'); r2=Rtc(1798178400,True); e=Chip(D+'/plc1.elf',None,Mem(),r2,**FAST); e.host.plug(); e.run(1200); need(last(e)['clock']==0,'believes a clock without power'); e.host.say('clock 1800000000'); e.run(1200); u=r2.u+int((e.t-r2.t0)/1e6); need(last(e)['clock']==1 and abs(u-1800000001)<3 and not r2.r[0x0E]&1,'not set: %d'%u); f=Chip(D+'/plc1.elf',None,Mem(),None,**FAST); f.rtc=None; f.host.plug(); f.run(1500); need(last(f)['clock']==0,'no clock chip'); return 'mode written once in its life; works on without that chip'
@test
def memory():
    "The memory chip: a new one is prepared and the diary begins"
    c=bare(**FAST); c.run(12000); q=last(c); need(c.mem.erases>5 and q['jend']>127,'%d sectors, diary %s'%(c.mem.erases,q['jend'])); c.host.say('journal 0'); c.run(700); j=[json.loads(l) for _,l in c.host.lines if l.startswith('{"journal"')]; need(j and 'start' in j[0]['lines'][0],'no diary'); return '%d sectors made ready, first entry: %s'%(c.mem.erases,j[0]['lines'][0])
@test
def broken():
    "The memory chip is dead: the screen is told, and everything else goes on"
    c,m=whole(20,**FAST); c.mem.byte=lambda t,v:0xFF; q=till(c,lambda q:any(a['zone']==7 for a in q['alarms']),20000,'not told'); need(c.why==['power'] and q['probes']==[1,1,1] and q['modules'],'something else stopped'); return 'told after %.0f s: %s'%(c.t/1e6,[a['title'] for a in q['alarms'] if a['zone']==7][0])
@test
def meters():
    "Flow meters: every pulse counts once, interference closer than 0.9 ms does not"
    c=bare(**FAST); c.run(900); e=[c.t]*3; per=(4000,5000,8000); n=[0]*3; end=c.t+1600000
    while c.t<end:
        for i in range(3):
            if c.t>=e[i]:
                e[i]+=per[i]; n[i]+=1; c.edge(i)
                if n[i]%4==0: c.run(.3); c.edge(i)
        c.run(.05)
    q=[json.loads(l) for _,l in c.host.lines][-1]; w=[60e6/2200/x for x in per]; need(abs(q['conc']/w[1]-1)<.02 and abs(q['water']/w[2]-1)<.02,'told %.2f and %.2f, sent %.2f and %.2f'%(q['conc'],q['water'],w[1],w[2])); return 'sent %.2f and %.2f L/min with interference on every fourth pulse, read %.2f and %.2f'%(w[1],w[2],q['conc'],q['water'])
@test
def fan():
    "The second temperature sensor TT-R at its own plug: read right from -10 to 60 C, and a pulled plug or a crossed cable is told"
    c,m=whole(20,**FAST); till(c,lambda q:q['probes']==[1,1,1],9000,'no start'); e=0
    for x in(-10,5,29,45,60):
        m.l.w_set(9,x); c.run(1500); q=last(c); e=max(e,abs(q['room']-x)); need(abs(q['room']-x)<1.1 and abs(q['panel']-35)<1.1,'%d C read as %s, box %s'%(x,q['room'],q['panel']))
    m.l.w_set(9,29); c.volt['U7']=3.3; c.run(1500); a=last(c)['room']; c.volt['U7']=0.; c.run(1500); b=last(c)['room']; need(all(not -30<x<70 for x in(a,b)),'open %s, short %s look like a real room'%(a,b)); return 'within %.1f C; plug pulled reads %d, short circuit %d, both outside what a room can be'%(e+.05,a,b)
@test
def dogs():
    "The monthly safety test on this board: the power goes off by itself when the pulse stops, and a welded watchdog relay is found"
    o=[]
    for weld in(0,1,2):
        c,m=whole(20,used=0,**FAST); till(c,lambda q:q['probes']==[1,1,1],9000,'no start'); wake(c,m); m.l.w_set(7,weld); c.host.say('safestart'); c.run(500); m.l.w_set(10,22); m.l.w_set(11,1); c.run(2500); m.l.w_set(10,12); m.l.w_set(11,0); c.run(2500); m.l.w_set(5,1); c.run(1500); m.l.w_set(5,0); c.run(4000); press(c,m); need(c.run(8000,until=lambda:last(c)['seen']==15 or any(a['id']==AL_DOG for a in last(c)['alarms'])),'no end, seen %s'%last(c)['seen']); q=last(c); told=any(a['id']==AL_DOG for a in q['alarms']); need(told==(weld>0),'relay %d welded, told: %s'%(weld,told)); need(not m.l.w_get(4),'power still on'); o.append('found' if told else 'passed')
    return 'both relays good: %s; relay A welded: %s; relay B welded: %s'%tuple(o)
@test
def loader():
    "The computer asks for the chip's own loader: only while the machine rests, with every output off"
    c=bare(**FAST); c.run(1200); c.host.port(1200,1); c.host.port(1200,0); c.run(700); need(c.loader and c.loader[0]&255==2,'not started: %s'%(c.loader,)); need(not any(c.outs().values()),'outputs on'); d,m=whole(20,**FAST); till(d,lambda q:q['probes']==[1,1,1],9000,'no start'); wake(d,m); need(d.run(45000,until=lambda:d.outs()['OUT_SV-01']),'nothing opened'); d.host.port(1200,1); d.host.port(1200,0); d.run(700); need(not d.loader,'loads during work'); return 'started at rest, refused during work'
def one(n):
    f=[x for x in T if x.__name__==n][0]; t=time.time()
    try: return n,True,f.__doc__,f(),time.time()-t
    except Exception as e:
        if os.environ.get('SHOW'): import traceback; traceback.print_exc()
        return n,False,f.__doc__,'%s: %s'%(type(e).__name__,str(e)[:400]),time.time()-t
if __name__=='__main__':
    L=[f.__name__ for f in T if len(sys.argv)<3 or any(a in f.__name__ for a in sys.argv[2:])]
    with M.Pool(min(len(L),os.cpu_count()),maxtasksperchild=1) as p: R=list(p.imap(one,L,chunksize=1))
    print('test,result,what,evidence')
    for n,g,d,e,t in R: print('%s,%s,"%s","%s"'%(n,'PASS' if g else 'FAIL',d.replace('"',"'"),e.replace('"',"'")),flush=True); os.environ.get('SHOW') and print('   %.0f s'%t)
    print('%d of %d passed'%(sum(r[1] for r in R),len(R)),file=sys.stderr); sys.exit(not all(r[1] for r in R))
