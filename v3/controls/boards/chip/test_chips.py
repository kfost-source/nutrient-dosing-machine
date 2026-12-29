"""The finished machine code of the five boards on a simulated chip (chip_sim.py): python3 test_chips.py FOLDER_WITH_THE_ELF_FILES [part of a test's name]
Needs: pip install unicorn. Simulated, not run on a real chip."""
import math,multiprocessing as M,os,re,struct,sys,time
sys.dont_write_bytecode=True
from chip_sim import *
ELF=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); BAUD=int(os.environ.get('LINE_BAUD','38400')); T=[]
def test(f): T.append(f); return f
def crc(b):
    c=0xFFFF
    for x in b:
        c^=x
        for _ in range(8): c=c>>1^(0xA001 if c&1 else 0)
    return struct.pack('<H',c)
def seal(b): return bytes(b)+crc(bytes(b))
def ask(adr,w,nr): return seal(struct.pack('>BBHH',adr,0x17 if w else 4,0x100,nr)+(struct.pack('>HHB',0,len(w),2*len(w))+b''.join(struct.pack('>H',x&0xFFFF) for x in w) if w else b''))
class Bad(Exception): pass
def need(x,t):
    if not x: raise Bad(t)
def near(a,b,tol,t): need(a is not None and abs(a-b)<=tol,'%s: %s, expected %s'%(t,a,b))
def talk(c,u,msg,ms=30,baud=None):
    """sends a message and gives back (answer, delay in ms after the last byte)"""
    end=u.feed(msg,baud or BAUD,c.t); n=len(u.sent); quiet=12e7/(baud or BAUD)
    c.run((end-c.t)/1000+ms,until=lambda:len(u.sent)>n and c.t-u.sent[-1][0]>quiet); got=bytes(b for _,b in u.sent[n:]); return got,(u.sent[n][0]-end)/1000 if got else None
def words(a,adr,fn,nr): need(len(a)==5+2*nr and a[0]==adr and a[1]==fn and a[2]==2*nr and crc(a[:-2])==a[-2:],'answer is damaged: '+a.hex()); return struct.unpack('>%dH'%nr,a[3:-2])
def af(c,net,want): f=c.out(net); need(isinstance(f,list) and want in f,'%s should be %s, is %s'%(net,want,f))
# ---------------------------------------------------------------- SB-1
SEL={0:'A',1:'B',2:'C',3:'E',4:'U',5:'F',6:'D'}
class Sb:
    def __init__(s,**k): s.c=Chip(ELF+'/sb1.elf','SB-1_pump_board',**k); s.i={0:0.,1:0.}; s.v=dict(V_F5=24,V_F6=24,V_F7=24,V_FINE=24,V_BASE=0,V_ACID=24); s.c.inp.update(DRV_FAULT=1,DOSE_TIMEOUT=0); s.q=0; [s.c.volt.__setitem__(n,lambda n=n:s.v[n]*8.2/108.2) for n in s.v]; s.t=40.; s.c.volt.update(IS_P01=lambda:min(3.27,s.i[0]*.5),IS_P02=lambda:min(3.27,s.i[1]*.5),T_BOARD=lambda:3.3*(lambda r:r/(r+1))(math.exp(3950*(1/(s.t+273.15)-1/298.15)))); s.c.run(20)
    def order(s,pump=0,ml=0,conc=0,water=0,lights=0): s.q+=1; a,s.delay=talk(s.c,s.c.us1,ask(1,[s.q,pump,round(ml*100),round(conc*1000),round(water*1000),lights],10)); return words(a,1,0x17,10)
    def hold(s,ms,**k):
        e=s.c.t+ms*1000
        while s.c.t<e: r=s.order(**k); s.c.run(120)
        return r
    def pump(s):
        """which pump really turns, by the wiring of the 1-of-8 chip, and its steps in a second"""
        c=s.c; w=c.wave('STEP')[0]
        if c.out('DOSE_EN')!=1 or not w: return None,0
        return SEL[c.out('SEL0')+2*c.out('SEL1')+4*c.out('SEL2')],w
@test
def sb_start():
    "SB-1: after switching on nothing turns, lights or speaks"
    s=Sb(); c=s.c; c.run(300); need(c.out('DOSE_EN')==0 and c.out('INH_P01')==0 and c.out('INH_P02')==0,'outputs'); need(c.wave('PWM_P01')[1]==0 and c.wave('STEP')[1]==0 and not any(c.out('L%d'%i) for i in range(1,9)),'waves'); need(not c.us1.sent and not c.resets,'spoke or restarted'); af(c,'B1_TX','USART1_TX'); af(c,'B1_RX','USART1_RX'); af(c,'B1_DE','USART1_DE'); af(c,'STEP','TIM14_CH1'); af(c,'PWM_P01','TIM3_CH1'); af(c,'PWM_P02','TIM3_CH2'); return 'all outputs at rest, five special pins right'
@test
def sb_pumps():
    "SB-1: each of the seven dosing pumps turns alone, at the ordered speed"
    s=Sb(); s.order(); out=[]
    for n,(p,ml,per) in enumerate((('A',300,1600/1.2),('B',300,1600/1.2),('C',300,1600/1.2),('D',60,1600/.236),('E',60,1600/.236),('U',3,6400/.016),('F',3,6400/.016)),1):
        s.v['V_BASE'],s.v['V_ACID'],s.v['V_FINE']=(24,0,0) if p=='U' else (0,24,24); s.hold(700,conc=.5,water=.5); s.hold(700,pump=n,ml=ml,conc=.5,water=.5); q,hz=s.pump(); need(q==p,'pump %s turns instead of %s'%(q,p)); near(hz,ml/60*per,ml/60*per*.09,'steps of '+p); m=(s.c.out('M0'),s.c.out('M1'),s.c.out('M2')); need(m==((1,1,1) if p in 'UF' else (1,1,0)),'step size '+p); out.append('%s %.0f'%(p,hz))
    return 'steps in a second: '+', '.join(out)
@test
def sb_water():
    "SB-1: water pumps get 20 kHz pulses with the ordered share"
    s=Sb(); s.order(); r=s.hold(900,conc=.62,water=.35); a,b=s.c.wave('PWM_P01'),s.c.wave('PWM_P02'); near(a[0],20000,1,'frequency'); near(a[1],.62,.002,'P-01'); near(b[1],.35,.002,'P-02'); need(s.c.out('INH_P01')==1==s.c.out('INH_P02'),'drivers off'); near(r[6]/1000,24,.3,'supply F5 as told'); return '%.1f kHz, %.0f%% and %.0f%%; supply told as %.1f V'%(a[0]/1000,a[1]*100,b[1]*100,r[6]/1000)
@test
def sb_silent():
    "SB-1: controller falls silent while pump A and both water pumps run"
    s=Sb(); s.order(); s.hold(900,pump=1,ml=150,conc=.5,water=.5); need(s.pump()[0]=='A','did not start'); t=s.c.t; ok=s.c.run(900,until=lambda:s.c.out('DOSE_EN')==0 and s.c.out('INH_P01')==0 and s.c.out('INH_P02')==0); need(ok,'still running'); dt=(s.c.t-t)/1000; need(dt<520,'took %d ms'%dt); return 'everything off after %d ms'%dt
@test
def sb_amps():
    "SB-1: batch pump blocked, 9 A"
    s=Sb(); s.order(); s.hold(600,conc=.8); s.i[0]=9; t=s.c.t; ok=s.c.run(400,until=lambda:s.c.out('INH_P01')==0); need(ok,'still on'); dt=(s.c.t-t)/1000; r=s.hold(400,conc=.8); need(r[0]&8 and s.c.out('INH_P01')==0,'not kept off'); return 'off after %d ms and kept off'%dt
@test
def sb_real_amps():
    "SB-1: a normal pump current of 3.3 A and a dry pump of 0.5 A are told right, and nothing stops"
    s=Sb(); s.order(); s.i[0]=3.3; s.i[1]=.5; r=s.hold(1200,conc=.8,water=.8); near(r[4]/1000,3.3,.05,'P-01'); near(r[5]/1000,.5,.05,'P-02'); need(s.c.out('INH_P01')==1 and not r[0],'stopped'); return '%.2f and %.2f A'%(r[4]/1000,r[5]/1000)
@test
def sb_adc():
    "SB-1: the converter that reads the currents falls silent while a pump runs"
    s=Sb(); s.order(); s.hold(600,conc=.8); s.c.adcDead=True; t=s.c.t; ok=s.c.run(900,until=lambda:s.c.out('INH_P01')==0); need(ok,'still on'); dt=(s.c.t-t)/1000; s.c.adcDead=False; r=s.hold(400,conc=.8); need(r[0]&8,'not told'); return 'off after %d ms and the controller is told'%dt
@test
def sb_hot():
    "SB-1: the board gets too hot"
    s=Sb(); s.order(); s.hold(600,conc=.8); s.t=100.; r=s.hold(3500,conc=.8); need(r[0]&512 and s.c.out('INH_P01')==0,'still on at 100 C'); s.t=70.; r=s.hold(1000,conc=.8); need(not r[0]&512 and s.c.out('INH_P01')==1,'does not come back'); return 'off above 95 C, on again after cooling down'
@test
def sb_hang():
    "SB-1: the program hangs while everything runs"
    s=Sb(); s.order(); s.hold(700,pump=1,ml=150,conc=.5,water=.5); c=s.c; c.frozen=True; t=c.t; ok=c.run(600,until=lambda:c.resets); need(ok,'the watchdog did not act'); dt=(c.t-t)/1000; need(c.out('DOSE_EN')=='hold' and c.out('INH_P01')=='hold','pins after the restart'); c.frozen=False; c.run(100); need(c.out('DOSE_EN')==0 and c.out('INH_P01')==0,'pumps after the restart'); need(dt<260,'took %d ms'%dt); s.hold(700,pump=1,ml=150,conc=.5,water=.5); need(s.pump()[0]=='A','does not work again'); return 'started again after %d ms with all pumps off, then works again'%dt
@test
def sb_inputs():
    "SB-1: hardware timer trips, or a driver reports a fault"
    s=Sb(); s.order(); s.hold(600,pump=1,ml=150,conc=.5); s.c.inp['DOSE_TIMEOUT']=1; r=s.hold(200,pump=1,ml=150,conc=.5); need(r[0]&64 and s.pump()[0] is None,'timer'); s.c.inp['DOSE_TIMEOUT']=0; s.hold(300,conc=.5); s.hold(500,pump=2,ml=150,conc=.5); need(s.pump()[0]=='B','not free again'); s.c.inp['DRV_FAULT']=0; r=s.hold(300,pump=2,ml=150,conc=.5); need(r[0]&32 and s.pump()[0] is None,'driver'); return 'pump stops both times and the controller is told'
@test
def sb_noise():
    "SB-1: noise, cut messages, wrong speed and messages for others"
    s=Sb(); s.order(); c=s.c; u=c.us1; good=ask(1,[9,0,0,0,0,0],10); bad=0
    for m,b in((b'\x00\xff\x55'*30,BAUD),(good[:9],BAUD),(good[:-1]+b'\x00',BAUD),(good,19200),(ask(10,[9,0,0],8),BAUD),(bytes([good[0]^4])+good[1:],BAUD)): bad+=bool(talk(c,u,m,12,b)[0])
    need(not bad,'answered %d of them'%bad); s.order(); need(not c.resets,'restarted'); return 'six kinds ignored, the next good message is answered after %.1f ms'%s.delay
@test
def sb_lights():
    "SB-1: every light at its own output"
    s=Sb(); s.order()
    for i in range(8): s.order(lights=1<<i); s.c.run(5); need([s.c.out('L%d'%k) for k in range(1,9)]==[k==i+1 for k in range(1,9)],'light %d'%i)
    s.order(lights=3); s.c.run(5); need(not any(s.c.out('L%d'%k) for k in range(1,9)),'two at once'); return 'eight lights, never two refill lights'
@test
def sb_slow():
    "SB-1: the same on a chip four times slower"
    s=Sb(ipus=6.5); s.order(); s.hold(900,pump=1,ml=150,conc=.5,water=.5); q,hz=s.pump(); need(q=='A','pump'); near(hz,150/60*1600/1.2,290,'steps'); need(not s.c.resets,'restarted'); return '%.0f steps in a second, answer after %.1f ms'%(hz,s.delay)
# ---------------------------------------------------------------- WB-1
class Ads:
    """the converter: a value ten times a second, four times as long after a change of channel or a restart. As its data sheet asks, it gives none before it was on, off and on again, each for 26 us or more"""
    def __init__(s,c): s.c=c; s.kg=[12.5,3.2]; s.zero=[-95000,412000]; s.per=[1.12e-5,2.4e-6]; s.next=0; s.on=0; s.bits=0; s.n=0; s.ch=None; s.ready=False; s.clk=0; s.dead=False; s.starts=0; s.first=0; s.at=0; s.pw=0; s.seen=0; s.good=False; c.parts.append(s); c.inp['AD_DATA']=s.data
    def data(s):
        if s.dead: return 1
        if s.n: return s.bits>>(24-s.n)&1 if s.n<=24 else 1
        return 0 if s.ready else 1
    def restart(s,c,t): s.next=c.t+t; s.ready=False; s.n=0
    def step(s,c):
        on=c.out('AD_ON')==1
        if on!=s.on: s.on=on; s.starts+=on; s.restart(c,400000)
        if not on or s.dead or not s.good: return
        ch=c.out('AD_CH')
        if ch!=s.ch: s.ch=ch; s.restart(c,400000)
        if c.t>=s.next: s.next=c.t+100000; s.ready=True; s.n=0; s.bits=(int(s.kg[ch]/s.per[ch])+s.zero[ch])&0xFFFFFF
    def edge(s,c):
        p=c.out('AD_ON')==1
        if p!=s.pw:
            long=c.t-s.at>=26; s.at=c.t; s.pw=p
            if not p: s.seen=1 if long else 0; s.good=False              # it was on for long enough
            elif s.seen: s.good=long; s.seen=0
        k=c.out('AD_CLK')==1
        if k and not s.clk and s.on and (s.ready or s.n): s.n+=1; s.ready=False
        if not k and s.n>=25: s.n=0
        s.clk=k
class Wb:
    def __init__(s,**k): s.c=Chip(ELF+'/wb1.elf','WB-1_scale_board',us=50,**k); s.a=Ads(s.c); s.op=0; s.val=0; s.q=0; s.c.run(20)
    def ask(s): s.q+=1; a,s.delay=talk(s.c,s.c.us2,ask(10,[s.q&255,s.op,s.val],8),60); r=words(a,10,0x17,8); s.r=r; k=lambda i:struct.unpack('>i',struct.pack('>HH',*r[i:i+2]))[0]/1e4; return r[0],k(1),k(3),r[7]
    def hold(s,ms):
        e=s.c.t+ms*1000
        while s.c.t<e: x=s.ask(); s.c.run(200,100)
        return x
    def step(s,n,what,val=0):
        s.op=n<<8|what; s.val=val
        for _ in range(50):
            x=s.ask(); s.c.run(200,100)
            if x[3]==s.op&0xFF00|1: return True
            if x[3]>>8==n and x[3]&3: return False
        raise Bad('no result')
    def setup(s): s.a.kg=[0,0]; s.hold(3000); need(s.step(1,1),'zero tank'); need(s.step(2,17),'zero acid'); s.a.kg=[5,2]; s.hold(3000); need(s.step(3,2,5000),'5 kg'); need(s.step(4,18,2000),'2 kg')
@test
def wb_first():
    "WB-1: a new board is set with 5 kg and 2 kg over the data line, then weighs"
    s=Wb(); f=s.hold(4500)[0]; need(f&24==24,'does not say that it was never set'); s.setup(); s.a.kg=[31.237,1.804]; f,t,a,_=s.hold(4500); need(not f,'faults %d'%f); near(t,31.237,.003,'tank'); near(a,1.804,.002,'acid'); af(s.c,'B1_TX','USART2_TX'); af(s.c,'B1_DE','USART2_DE'); need(s.c.saves<=5,'%d writes'%s.c.saves); return '31.237 kg read as %.3f, 1.804 as %.3f; %d writes to memory'%(t,a,s.c.saves)
@test
def wb_power():
    "WB-1: power cut afterwards, and one in the middle of a write"
    s=Wb(); s.setup(); s.c.run(1500,100); fl=s.c.flash; n=Wb(flash=bytearray(fl)); n.a.kg=[20,1.5]; f,t,a,_=n.hold(4500); need(not f,'forgot'); near(t,20,.003,'tank'); near(a,1.5,.002,'acid'); n.a.kg=[.4,1.5]; n.hold(3000); n.c.cut=0; n.op=9<<8|1
    try: n.hold(3000)
    except Bad: pass
    need(not n.c.on,'the power did not go in the middle'); k=Wb(flash=bytearray(n.c.flash)); k.a.kg=[20,1.5]; f,t,a,_=k.hold(4500); need(not f,'lost both copies'); near(t,20,.003,'tank after the cut'); return 'both times the calibration is still there'
@test
def wb_dead():
    "WB-1: converter dies, then comes back"
    s=Wb(); s.setup(); s.a.dead=True; n=s.a.starts; f=s.hold(2500)[0]; need(f&4,'not reported'); need(s.a.starts>n,'not restarted'); s.a.dead=False; f,t,a,_=s.hold(4000); need(not f,'faults %d'%f); near(t,5,.003,'tank'); return 'reported, started again %d times, then weighs again'%(s.a.starts-n)
@test
def wb_start():
    "WB-1: the converter gets the start its data sheet asks for, at the first try"
    s=Wb(); s.c.run(200); need(s.a.good,'not started as asked'); need(s.a.starts==2,'switched on %d times'%s.a.starts); f=s.hold(2600)[0]; need(not f&4,'silent'); return 'on, off and on again once the supplies stand; values from the first start on'
@test
def wb_wire():
    "WB-1: a broken wire at a scale reads out of range, and negative values are read right"
    s=Wb(); s.setup(); s.a.kg=[-1.,2]; f,t,a,_=s.hold(4000); near(t,-1,.003,'below zero'); s.a.zero[0]=8388607; s.a.kg[0]=0; f=s.hold(3500)[0]; need(f&1,'not reported'); return '-1 kg read as %.3f; the broken wire is reported'%t
@test
def wb_hang():
    "WB-1: the program hangs"
    s=Wb(); s.setup(); s.c.run(1500,100); s.c.frozen=True; t=s.c.t; need(s.c.run(900,until=lambda:s.c.resets),'watchdog'); dt=(s.c.t-t)/1000; s.c.frozen=False; s.c.run(30); s.a.kg=[7,2]; f,k,a,_=s.hold(4500); need(not f,'faults'); near(k,7,.003,'tank'); return 'started again after %d ms, calibration kept'%dt
# ---------------------------------------------------------------- LT
class Fdc:
    """the sensing chip on the two-wire line"""
    def __init__(s,c): s.c=c; s.r={}; s.pf=[3.1,5.4,4.2]; s.dead=False; s.stuck=False; s.q=None; s.cr2=0; s.isr=1; s.t=0; s.rx=0; s.ptr=0; s.n=0; s.buf=[]; s.doneAt=[0]*4; s.reads=0; c.i2c=s; c.inp.update(I2C_SCL=1,I2C_SDA=1); s.on=0; s.tim=0
    def val(s,reg):
        if reg==0xFF: return 0x1004
        if reg==0x0C: return s.r.get(12,0)&0xFFF0|sum((8>>i) for i in range(4) if s.r.get(12,0)&0x80>>i and s.c.t>=s.doneAt[i])
        if reg<8:
            i=reg//2; cfg=s.r.get(8+i,0x1C00)
            if cfg>>13!=i: raise Fault('plate %d measured as %d'%(i,cfg>>13))
            off=(cfg>>5&31)*3.125 if cfg>>10&7==4 else 0; x=max(-8388608,min(8388607,int((s.pf[i]-off)*524288))); w=(x<<8)&0xFFFFFFFF; return w>>16 if reg%2==0 else w&0xFFFF
        raise Fault('sensing chip: register %#x'%reg)
    def byte(s): return 9e6/((s.tim>>28)+1 and 48e6/((s.tim>>28)+1)/((s.tim&255)+(s.tim>>8&255)+2+8))*1.0 if s.tim else 90
    def busy(s,bits): s.t=s.c.t+s.byte(); s.nextb=bits
    nextb=0
    def upd(s):
        if s.nextb and s.c.t>=s.t and not s.stuck: s.isr|=s.nextb; s.nextb=0
    def write(s,o,v):
        s.upd()
        if o==0: s.on=v&1; s.isr=1; s.nextb=0; return
        if o==0x10:
            if s.on: raise Fault('two-wire speed changed while on')
            s.tim=v; return
        if o==0x1C: s.isr&=~(v&0x3F38); return
        if not s.on: raise Fault('two-wire line used while off')
        if s.c.reg.get(0x40010000,0)>>3&3!=3: raise Fault('PA9 and PA10 were not switched to their pins')
        for n in('I2C_SCL','I2C_SDA'):
            if n+'' and s.c.out(n)!=['I2C1_'+n[4:]]: raise Fault(n+' pin function')
            p,k=s.c.split(n)
            if not s.c.gp[p]['otyper']>>k&1: raise Fault(n+' must be open drain')
        if o==4:
            if v>>14&1: s.busy(32); return
            if v>>13&1:
                need(v&0x3FF==0xA0,'address'); s.cr2=v; s.n=v>>16&255; s.buf=[]
                if s.dead: s.busy(16|32); return
                if v>>10&1: s.k=0; s.rx=s.val(s.ptr)>>8; s.busy(4)
                else: s.busy(2)
            return
        if o==0x28:
            if not s.isr&2: raise Fault('byte written too early')
            s.isr&=~2; s.buf.append(v&255)
            if len(s.buf)<s.n: s.busy(2); return
            s.ptr=s.buf[0]
            if s.n==3:
                s.r[s.ptr]=s.buf[1]<<8|s.buf[2]
                if s.ptr==12:
                    if s.r[12]>>10&3!=1: raise Fault('rate')
                    for i in range(4):
                        if s.r[12]&0x80>>i: s.doneAt[i]=s.c.t+11000
            s.busy(32 if s.cr2>>25&1 else 64); return
        raise Fault('two-wire write %#x'%o)
    def read(s,o):
        s.upd()
        if o==0: return s.on
        if o==0x18: return s.isr
        if o==0x24:
            v=s.rx; s.isr&=~4; s.k+=1
            if s.k<s.n: s.rx=s.val(s.ptr)&255; s.busy(4)
            else: s.busy(32)
            return v
        raise Fault('two-wire read %#x'%o)
class Lt:
    def __init__(s,board='LT_level_strip',adr=20,**k): s.c=Chip(ELF+'/lt.elf',board,us=50,**k); s.f=Fdc(s.c); s.adr=adr; s.op=None; s.c.inp.update(ADR0=0 if adr-20&1 else 1,ADR1=0 if adr-20&2 else 1); s.base=[3.1,5.4,4.2]; s.c.run(20)
    def level(s,mm,pull=.95,drift=.4,k=.035): wet=20 if mm>0 else 0; s.f.pf=[s.base[0]+drift+mm*k*pull,s.base[1]+drift+wet*k*pull,s.base[2]+drift]
    def ask(s): a,s.delay=talk(s.c,s.c.us2,ask(s.adr,s.op or [],4),60); return words(a,s.adr,0x17 if s.op else 4,4)
    def hold(s,ms):
        e=s.c.t+ms*1000
        while s.c.t<e: r=s.ask(); s.c.run(300,100)
        return r
    def step(s,n,what,val=0):
        s.op=[n<<8|what,val]
        for _ in range(30):
            r=s.ask(); s.c.run(300,100)
            if r[3]>>8==n and r[3]&3: s.op=None; return r[3]&3==1
        raise Bad('no result')
    def setup(s): s.level(0,drift=0); s.hold(1500); need(s.step(1,1),'empty'); s.level(120,pull=1,drift=0); s.hold(1500); need(s.step(2,2,1200),'120 mm')
@test
def lt_first():
    "LT: a new strip is set empty and at 120 mm, then follows the level"
    s=Lt(); r=s.hold(1500); need(r[0]&4,'does not say that it was never set'); s.setup(); out=[]
    for mm in(200,60,0): s.level(mm); r=s.hold(5000); need(not r[0]&~16,'faults %d at %d'%(r[0],mm)); near(r[1]/10,mm,2,'level'); out.append('%.1f'%(r[1]/10))
    return '200, 60 and 0 mm read as '+', '.join(out)
@test
def lt_address():
    "LT and LT-W: the four addresses, and the short strip"
    for a in(20,21,22): s=Lt(adr=a); s.c.run(50); s.ask()
    s=Lt('LT-W_level_strip_short',23); s.setup(); s.level(150); r=s.hold(4500); near(r[1]/10,150,2,'short strip'); s.level(230); r=s.hold(3000); need(r[0]&8,'above its end'); return '20 to 23 answer; 150 mm on the short strip read as 150, more than its length is refused'
@test
def lt_big():
    "LT: a thicker wall or longer cable adds 40 pF to every plate"
    s=Lt(); s.base=[43.1,45.4,44.2]; s.setup(); s.level(180); r=s.hold(5000); need(not r[0],'faults %d'%r[0]); near(r[1]/10,180,2,'level'); return '180 mm read as %.1f, the chip takes part of it off by itself'%(r[1]/10)
@test
def lt_power():
    "LT: power cut keeps the calibration"
    s=Lt(); s.setup(); s.c.run(1500,100); n=Lt(flash=bytearray(s.c.flash)); n.level(90); r=n.hold(4500); need(not r[0],'faults %d'%r[0]); near(r[1]/10,90,2,'level'); need(s.c.saves<=3,'%d writes'%s.c.saves); return '90 mm read as %.1f after the cut; %d writes to memory'%(r[1]/10,s.c.saves)
@test
def lt_dead():
    "LT: sensing chip silent, line stuck, then back"
    s=Lt(); s.setup(); s.f.dead=True; r=s.hold(2500); need(r[0]&1,'silent chip not reported'); s.f.dead=False; s.level(100); r=s.hold(4000); need(not r[0],'does not recover'); s.f.stuck=True; r=s.hold(2500); need(r[0]&1,'stuck line not reported'); need(not s.c.resets,'restarted'); s.f.stuck=False; r=s.hold(4500); need(not r[0],'does not recover from the stuck line'); near(r[1]/10,100,2,'level'); return 'both reported while the board goes on answering, then 100 mm read as %.1f'%(r[1]/10)
# ---------------------------------------------------------------- probes for OS-1 and NB-K
class Probes:
    def __init__(s,c,u,power=None): s.c=c; s.u=u; s.v={1:7.02,2:1.85}; s.temp=21.3; s.n=0; s.dead=set(); s.power=power or (lambda:True); s.asked=0; c.parts.append(s)
    def edge(s,c): pass
    def step(s,c):
        u=s.u; x=u.sent[s.n:]
        if len(x)>=8 and c.t-x[-1][0]>4000:
            m=bytes(b for _,b in x[-8:]); s.n=len(u.sent); need(crc(m[:-2])==m[-2:] and m[1]==4 and m[0] in(1,2),'question to the probes '+m.hex()); s.asked+=1
            if m[0] in s.dead or not s.power(): return
            nr=m[5]; need(nr==(3 if m[0]==2 else 2),'registers'); r=[round(s.temp*100)]+([0,round(s.v[2]*1000)] if m[0]==2 else [round(s.v[1]*100)]); u.feed(seal(bytes([m[0],4,2*nr])+b''.join(struct.pack('>H',y) for y in r)),9600,c.t+20000)
# ---------------------------------------------------------------- OS-1
class Os:
    def __init__(s,**k):
        s.c=c=Chip(ELF+'/os1.elf','OS-1_safety_board',us=50,**k); s.p=Probes(c,c.us1); s.tray=2.7; s.pulse=(20000,500000); s.v=dict(V_IV=0,V_K4=0,V_RST=0); s.flow=0; s.last=0; s.hist=[]; s.lst=0; s.lt=0; c.volt['V_LST']=s.loop; [c.volt.__setitem__(n,lambda n=n:s.v[n]*8.2/108.2) for n in s.v]; c.parts.append(s); s.k=[0,0]; s.e=[0,0]
        s.lv=[0,0]
    def loop(s):
        """the controller lets current through the tray sensor for 20 ms twice a second; the wire charges up slowly"""
        on=s.c.t%s.pulse[1]<s.pulse[0]; goal=s.tray if on else 0
        dt=s.c.t-s.lt; s.lt=s.c.t; s.lst+=(goal-s.lst)*(1-2.718**(-dt/1000.)); return s.lst
    def edge(s,c):
        for i,n in enumerate(('K4_PULSE','K5_PULSE')):
            v=c.out(n)==1
            if v!=s.k[i]: s.k[i]=v; s.e[i]+=1; s.lv[i]=min(2.7,s.lv[i]+.12)
    def step(s,c):
        dt=c.t-s.last; s.last=c.t; s.lv=[x*2.718**(-dt/1e5) for x in s.lv]
        if s.flow:
            s.acc=getattr(s,'acc',0)+s.flow/60*2200*dt/1e6
            if s.acc>=1: s.acc-=1; c.drop()
    relays=property(lambda s:[x>1.5 for x in s.lv])                                  # the pump circuit on the board: every edge adds a little, 0.1 s without edges and the relay falls
    def link(s,limit=2.5,flags=1): m=seal(struct.pack('>BHBHh',0xA5,round(limit*100),flags,10000,0)); a,s.delay=talk(s.c,s.c.us2,m,40,9600); need(len(a)==8 and a[0]==0x5A and crc(a[:-2])==a[-2:],'link answer '+a.hex()); return a[1],struct.unpack('>HH',a[2:6])
    def hold(s,ms,**k):
        e=s.c.t+ms*1000
        while s.c.t<e: x=s.link(**k); s.c.run(150)
        return x
@test
def os_normal():
    "OS-1: reads its probes, holds both relays, tells the controller"
    s=Os(); f,(ph,ec)=s.hold(4000); need(f&~16==0,'flags %d'%f); near(ph/1000,7.02,.006,'pH'); near(ec/1000,1.85,.002,'strength'); need(all(s.relays) and s.c.out('FINE')==1,'relays %s'%s.relays); n=s.e[0]; t=s.c.t; s.hold(1000); r=(s.e[0]-n)/((s.c.t-t)/1e6)/2; near(r,1000,120,'pulses'); af(s.c,'PR_DE','USART1_DE'); af(s.c,'LK_TX','USART2_TX'); return 'pH %.2f and %.2f mS/cm, relays held by %.0f pulses a second'%(ph/1000,ec/1000,r)
@test
def os_strong():
    "OS-1: solution too strong during a delivery; only the button resets it"
    s=Os(); s.hold(3500); s.p.v[2]=4.5; t=s.c.t; need(s.c.run(1,until=None)==False,''); e=s.c.t+8e6
    while s.relays[0] and s.c.t<e: s.link(); s.c.run(100)
    dt=(s.c.t-t)/1e6; need(not s.relays[0],'K4 stays on'); need(s.relays[1],'K5 must stay on'); s.p.v[2]=1.8; f=s.hold(3000)[0]; need(f&1 and not s.relays[0] and s.c.out('FINE')==0,'did not stay off'); s.v['V_RST']=24; s.hold(400); s.v['V_RST']=0; f=s.hold(2500)[0]; need(not f&1 and s.relays[0],'button'); return 'K4 off after %.1f s, stays off until the button is pressed'%dt
@test
def os_tray():
    "OS-1: tray wet, wire cut, wire shorted"
    out=[]
    for n,v in(('wet',1.4),('cut',3.3),('shorted',0.)):
        s=Os(); s.hold(3500); need(s.relays[1],'not on'); s.tray=v; t=s.c.t; e=t+6e6
        while s.relays[1] and s.c.t<e: s.link(); s.c.run(60)
        need(not s.relays[1],n+' not seen'); out.append('%s %.1f s'%(n,(s.c.t-t)/1e6))
    return 'house water off: '+', '.join(out)
@test
def os_water():
    "OS-1: house water runs without a pause at 25 L/min, chip five times slower"
    s=Os(ipus=5); s.hold(3000); s.v['V_IV']=24; s.flow=25; t=s.c.t; e=t+300e6; s.c.us=125
    while s.relays[1] and s.c.t<e: s.c.run(2000,until=lambda:not s.relays[1])
    L=(s.c.t-t)/6e7*25; need(not s.relays[1],'never stopped'); near(L,90,6,'litres'); return 'K5 off after %.0f L'%L
@test
def os_silent():
    "OS-1: controller silent, or a probe silent"
    s=Os(); s.hold(3500); t=s.c.t; need(s.c.run(2500,until=lambda:not s.relays[0]),'K4 on without the controller'); a=(s.c.t-t)/1e6; s.hold(2500); need(s.relays[0],'not back'); s.p.dead.add(1); t=s.c.t; e=t+8e6
    while s.relays[0] and s.c.t<e: s.link(); s.c.run(100)
    need(not s.relays[0],'K4 on without a probe'); return 'K4 off %.1f s after the controller fell silent, %.1f s after the pH probe did'%(a,(s.c.t-t)/1e6)
@test
def os_hang():
    "OS-1: the program hangs with a pin high"
    s=Os(); s.hold(3500); s.c.run(3,until=lambda:s.c.out('K4_PULSE')==1); s.c.frozen=True; t=s.c.t; need(s.c.run(300,until=lambda:not any(s.relays)),'relays stay on'); return 'both relays fall after %.0f ms'%((s.c.t-t)/1000)
# ---------------------------------------------------------------- NB-K
class Nb:
    def __init__(s,slot=2,area=.466,cover=23.3,**k):
        s.c=c=Chip(ELF+'/nbk.elf','NB-K_kit_board',us=50,**k); s.slot=slot; s.area=area; s.cover=cover; s.L=150.; s.leak=2.7; s.amps=.75; s.v24=24.; s.flow=0; s.acc=0; s.last=0; s.lk=0; s.ltt=0; s.air=1.5; s.onSince=None; s.w=[0,0,0,0]
        s.p=Probes(c,c.us1,lambda:s.onSince is not None and c.t-s.onSince>1.5e6); s.p.v={1:5.85,2:1.72}; c.inp.update(SLOT0=int(not slot&1),SLOT1=int(not slot&2),SLOT2=int(not slot&4),BUTTON=1); c.parts.append(s)
        c.volt.update(LVL=lambda:(.5+.4*(s.L+s.cover)/s.area/1000*9.81)*2/3,AIRP=lambda:(.5+.4*(s.air if c.out('AP_ON')==1 else 0))*2/3,IP_A=lambda:2.5*s.amps if c.out('IP_ON')==1 else 0,LEAK=s.loop,V_24=lambda:s.v24*8.2/108.2); c.run(40)
    def loop(s): on=s.c.out('LS_EXC')==1; dt=s.c.t-s.ltt; s.ltt=s.c.t; s.lk+=((s.leak if on else 0)-s.lk)*(1-2.718**(-dt/1800.)); return s.lk
    def edge(s,c): s.loop()
    def step(s,c):
        dt=c.t-s.last; s.last=c.t; s.loop(); on=c.out('PR_ON')==1; s.onSince=(s.onSince if s.onSince is not None else c.t) if on else None
        s.acc+=s.flow/60*450*dt/1e6
        if s.acc>=1: s.acc-=1; c.drop()
    def ask(s): t=int(s.c.t/1e6)+40000; a,s.delay=talk(s.c,s.c.us2,ask(40+s.slot,[t>>16,t&0xFFFF,s.w[2],s.w[3]],9),40,38400 if BAUD==38400 else 19200); return words(a,40+s.slot,0x17,9)
    def hold(s,ms,us=100):
        e=s.c.t+ms*1000
        while s.c.t<e: r=s.ask(); s.c.run(900,us)
        return r
@test
def nb_measure():
    "NB-K: measures level, pH, strength and temperature after switching on"
    s=Nb(ipus=13); r=s.hold(75000,200); need(r[1],'no valid measurement, flags %d'%r[0]); near(r[2]/10,150,3,'litres'); near(r[3]/100,5.85,.02,'pH'); near(r[4]/100,1.72,.02,'strength'); near(r[5]/10,21.3,.2,'temperature'); need(not r[0],'flags %d'%r[0]); need(s.c.out('PR_ON')==0,'probes keep their power'); return '%.0f L, pH %.2f, %.2f mS/cm, %.1f C'%(r[2]/10,r[3]/100,r[4]/100,r[5]/10)
@test
def nb_leak():
    "NB-K: wet floor or cut wire, then the button"
    out=[]
    for n,v in(('wet',1.2),('cut',3.3)):
        s=Nb(ipus=13); s.w[2]=1; r=s.hold(3000); need(not r[0]&1,'false leak'); s.leak=v; t=s.c.t; e=t+4e6
        while not s.ask()[0]&1 and s.c.t<e: s.c.run(50)
        need(s.ask()[0]&1,n+' not seen'); out.append('%s %.1f s'%(n,(s.c.t-t)/1e6)); need(s.c.run(1200,until=lambda:s.c.out('LED_R')==1),'red light'); s.leak=2.7; r=s.hold(1500); need(r[0]&1,'forgot'); s.c.inp['BUTTON']=0; s.hold(1800); s.c.inp['BUTTON']=1; r=s.hold(1000); need(not r[0]&1,'button')
    return 'reported: '+', '.join(out)+'; gone after the button'
@test
def nb_flow():
    "NB-K: counts the water that arrives; two addresses"
    s=Nb(slot=5,ipus=13); s.w[2]=1; s.hold(2000); s.flow=7.5; s.hold(40000,200); s.flow=0; r=s.hold(1500); L=(r[6]<<16|r[7])/100; near(L,7.5/60*(s.c.t/1e6-3.5),.45,'litres'); return '%.2f L at 7.5 L/min for about 40 s'%L
@test
def nb_alone():
    "NB-K: supply too low stops the pumps; wrong messages do nothing"
    s=Nb(ipus=13); s.v24=17; s.c.run(3000,100); need(s.c.out('IP_ON')==0 and s.c.out('AP_ON')==0,'pumps at 17 V'); a,_=talk(s.c,s.c.us2,ask(46,[0,0,0,0],9),30); need(not a,'answers for another kit'); s.ask(); return 'pumps off at 17 V, other addresses ignored'
def job(i):
    t=time.time(); f=T[i]
    try: return i,'PASS',f(),time.time()-t
    except (Bad,Fault,AssertionError) as e: return i,'FAIL',str(e),time.time()-t
    except Exception as e: import traceback; return i,'FAIL',traceback.format_exc()[-300:].replace('\n',' '),time.time()-t
if __name__=='__main__':
    w=sys.argv[2] if len(sys.argv)>2 else ''; I=[i for i,f in enumerate(T) if w in f.__name__]; bad=0; print('test,result,evidence')
    with M.Pool(4) as p:
        for i,r,e,d in sorted(p.imap_unordered(job,I)): bad+=r!='PASS'; print('"%s",%s,"%s"'%(T[i].__doc__,r,str(e).replace('"',"'"))); print('%.0f s'%d,file=sys.stderr) if d>40 else 0
    print('%d of %d passed'%(len(I)-bad,len(I)),file=sys.stderr); sys.exit(bool(bad))
