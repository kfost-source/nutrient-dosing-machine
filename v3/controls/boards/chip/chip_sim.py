"""An STM32C011 or STM32C031 on a PC: the finished machine code of a board runs on an emulated processor (Unicorn), and this file plays the parts of the chip that our programs use.
It is strict: a register that is not modelled, a part whose clock is off, a write to locked memory or a second erase-less write stops the test. Pins are named by the nets of the board's circuit.
Time: a fixed number of instructions for every microsecond. 26 is about what the real chip does at 48 MHz; tests also run at a quarter of that. Not a substitute for the real chip."""
import json,os,re,struct
from unicorn import *; from unicorn.arm_const import *
H=os.path.dirname(os.path.abspath(__file__)); FACTS=json.load(open(H+'/chip_facts.json')); EL=os.path.join(H,'..','..','..','electronics','next-revision')
class Fault(Exception): pass
def nets(board):
    """pin name of the processor -> net, from the board's own KiCad netlist"""
    t=open(EL+'/%s/%s.net'%(board,board)).read(); m=re.search(r'\(comp \(ref "(\w+)"\)\s*\(value "(STM32C0\w+)"\)',t); N={}
    for x in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)(?=\n    \(net |\Z)',t,re.S):
        for y in re.finditer(r'\(node \(ref "%s"\) \(pin "\w+"\)(?: \(pinfunction "([^"]*)"\))?'%m[1],x[2]):
            for p in (y[1] or '').split('/'): N[p]=x[1].split('/')[-1]
    return m[2].lower()[:11],N
CTX=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R12,UC_ARM_REG_LR,UC_ARM_REG_PC,UC_ARM_REG_XPSR,UC_ARM_REG_SP]
class Uart:
    def __init__(s,chip,name): s.c=chip; s.name=name; s.r=dict(cr1=0,cr2=0,cr3=0,brr=0); s.rxq=[]; s.rdr=0; s.fl=0xC0; s.shift=None; s.next=None; s.sent=[]; s.err=0
    def baud(s): return 48e6/s.r['brr']
    def feed(s,data,baud,at=None):
        at=max(at or s.c.t,s.rxq[-1][0] if s.rxq else 0)
        for b in data: at+=1e7/baud; s.rxq.append((at,b,baud))
        return at
    def step(s):
        while s.rxq and s.rxq[0][0]<=s.c.t:
            _,b,bd=s.rxq.pop(0)
            if (s.r['cr1']&5)!=5: continue
            if s.shift and s.r['cr3']>>14&1: continue                        # the line chip does not listen while it speaks
            if abs(bd/s.baud()-1)>.03: s.fl|=2; b^=0x5A                       # a wrong speed shows as damaged bytes
            if s.fl&32: s.fl|=8
            else: s.rdr=b; s.fl|=32
        while s.shift and s.shift[0]<=s.c.t:
            t,b=s.shift; s.sent.append((t,b)); s.shift=None
            if s.next is not None: s.shift=(t+1e7/s.baud(),s.next); s.next=None; s.fl|=0x80
            else: s.fl|=0x40
    def read(s,o):
        if o==0x1C: return s.fl
        if o==0x24: s.fl&=~32; return s.rdr
        k={0:'cr1',4:'cr2',8:'cr3',12:'brr'}.get(o)
        if not k: raise Fault('%s read %#x'%(s.name,o))
        return s.r[k]
    def write(s,o,v):
        if o==0x20: s.fl&=~(v&0x5F); return
        if o==0x28:
            if not s.r['cr1']&8: raise Fault('sends with the sender off')
            if s.shift is None:
                if not s.fl&0x40: pass
                s.fl&=~0x40; s.shift=(s.c.t+1e7/s.baud()+(1e6/s.baud() if s.r['cr3']>>14&1 else 0),v&255)
            else:
                if s.next is not None: raise Fault('a byte was overwritten before it was sent')
                s.next=v&255; s.fl&=~0x80
            return
        k={0:'cr1',4:'cr2',8:'cr3',12:'brr'}.get(o)
        if not k: raise Fault('%s write %#x'%(s.name,o))
        if k in('cr2','cr3','brr') and s.r['cr1']&1: raise Fault('%s changed while on'%k)
        s.r[k]=v
    def irq(s): c=s.r['cr1']; return bool(c&1 and (c&32 and s.fl&0x28 or c&128 and s.fl&128 or c&64 and s.fl&64))
class Chip:
    def __init__(s,elf,board,ipus=26,flash=None,us=20):
        s.us=us; s.kind,s.net=nets(board); s.pin={}; [s.pin.setdefault(v,k) for k,v in s.net.items()]; s.F=FACTS['chips'][s.kind]; s.ipus=ipus; s.t=0.; s.flash=flash; s.elf=open(elf,'rb').read(); s.inp={}; s.volt={}; s.on=True; s.resets=0; s.why=[]; s.frozen=False; s.parts=[]; s.i2c=None; s.pulses=[]; s.saves=0; s.cut=None; s.worst=0
        if s.flash is None:
            s.flash=bytearray(b'\xff'*32768); b=s.elf; ph,=struct.unpack_from('<I',b,28); pn,=struct.unpack_from('<H',b,44)
            for i in range(pn):
                ty,off,va,pa,fs,ms=struct.unpack_from('<IIIIII',b,ph+32*i)
                if ty==1 and fs: s.flash[pa-0x08000000:pa-0x08000000+fs]=b[off:off+fs]
        s.reset('power')
    def reset(s,why):
        s.why.append(why); s.resets+=why!='power'; u=s.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS); u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M0)
        u.mem_map(0x08000000,32768); u.mem_write(0x08000000,bytes(s.flash)); u.mem_map(0x20000000,0x3000); u.mem_write(0x20000000,os.urandom(0x3000)); u.mem_map(0x10000000,0x1000)
        for a,n in((0x40000000,0x24000),(0x50000000,0x2000),(0xE0000000,0x10000)): u.mmio_map(a,n,s.rd,a,s.wr,a)
        u.hook_add(UC_HOOK_MEM_WRITE,s.prog,begin=0x08000000,end=0x08007FFF)
        s.reg={}; s.us1=Uart(s,'USART1'); s.us2=Uart(s,'USART2'); s.sys=[0,0,0]; s.sysAt=s.t; s.pend=False; s.nvic=0; s.wd=None; s.wdset=[7,0xFFF,False]; s.wdAt=s.t; s.lock=True; s.keys=[]; s.fcr=0x80000000; s.fsr=0; s.fbusy=0; s.pw=[]; s.adcst=[False,0,0,0]; s.extp=0; s.err=None; s.gp={p:dict(moder=0xFFFFFFFF if p!=0 else 0xEBFFFFFF,otyper=0,ospeedr=0,pupdr=0,odr=0,afrl=0,afrh=0) for p in(0,1,2,3,5)}; s.i2=[0]*8; s.boot=s.t
        sp,pc=struct.unpack_from('<II',s.flash,0); u.reg_write(UC_ARM_REG_SP,sp); s.pc=pc|1
    # ---- pins
    def split(s,net): p=s.pin[net]; return 'ABCDF'.index(p[1]) if p[1]!='F' else 5,int(p[2:])
    def level(s,p,n):
        name='P%s%d'%('ABCD F'[p],n); v=s.inp.get(s.net.get(name))
        if callable(v): v=v()
        if v is not None: return v
        return 1 if s.gp[p]['pupdr']>>2*n&3==1 else 0
    def out(s,net):
        """what the chip puts on a net: 0 or 1, 'hold' when the pin is no output (then the resistor on the board decides), or the name of the special function"""
        p,n=s.split(net); g=s.gp[p]; m=g['moder']>>2*n&3
        if m==1: return g['odr']>>n&1
        if m==2:
            af=(g['afrh' if n>7 else 'afrl']>>4*(n&7))&15; pin=s.pin[net]
            f=s.F['pins'].get(pin,{}).get(str(af))
            if not f: raise Fault('%s: no function %d'%(pin,af))
            return f
        return 'hold'
    def wave(s,net):
        """frequency and share of a timer pin"""
        f=s.out(net); f=[x for x in f if x.startswith('TIM')] if isinstance(f,list) else 0
        if not f: return None
        T,ch=f[0].split('_CH'); ch=int(ch); b=s.F['base'][T]; g=lambda o:s.reg.get(b+o,0); arr=(s.reg.get(('arr',b),g(0x2C)))+1; hz=48e6/(g(0x28)+1)/arr
        on=g(0)&1 and g(0x20)>>4*(ch-1)&1 and (g(0x18)>>(8*(ch-1)+4)&7)==6; duty=min(1,g(0x34+4*(ch-1))/arr) if on else 0; return (hz if duty else 0,duty)
    # ---- registers
    def clock(s,name):
        r,f=s.F['enable'][name]; o,fl=FACTS['registers']['RCC'][r.lower()]
        if not s.reg.get(0x40021000+o,0)>>fl[f.lower()][0]&1: raise Fault(name+' is used while its clock is off')
    def guard(f):
        def g(s,u,o,z,*a):
            try: return f(s,u,o,z,*a)
            except Exception as e:
                s.err=s.err or e; s.u.emu_stop(); return 0
        return g
    @guard
    def rd(s,u,o,z,base):
        a=base+o
        if a==0xE000E018: s.t+=.02; s.tick(); per=s.sys[1]+1; return int(per-1-((s.t-s.sysAt)*48)%per)
        if a==0xE000ED04: return s.pend<<26
        if a in(0xE000E010,0xE000E014): return s.sys[(a-0xE000E010)//4]
        if a>=0x50000000:
            p=(a-0x50000000)//0x400; o=a&0x3FF; n={0:'moder',4:'otyper',8:'ospeedr',12:'pupdr',0x14:'odr',0x20:'afrl',0x24:'afrh'}; s.clock('GPIO'+'ABCD F'[p])
            if o==0x10: return sum(s.level(p,i)<<i for i in range(16) if s.net.get('P%s%d'%('ABCD F'[p],i)) in s.inp or s.gp[p]['pupdr']>>2*i&3)
            if o not in n: raise Fault('GPIO read %#x'%o)
            return s.gp[p][n[o]]
        for n,x in(('USART1',s.us1),('USART2',s.us2)):
            if a&~0x3FF==s.F['base'][n]: s.clock(n); x.step(); return x.read(a&0x3FF)
        if a==0x40022000: return s.reg.get(a,0x600)
        if a==0x40022010: s.t+=.05; return s.fsr|(1<<16 if s.t<s.fbusy else 0)
        if a==0x40022014: return s.fcr
        if a&~0x3FF==0x40012400: return s.adc_r(a&0x3FF)
        if a&~0x3FF==0x40005400: s.clock('I2C1'); s.t+=.05; return s.i2c.read(a&0x3FF)
        if a==0x4000300C: return 0 if s.t>s.wdAt+400 else 3
        if a in s.reg or a in(0x40021000,0x40021034,0x4002103C,0x40021040,0x40010000,0x40021860,0x40021804,0x40021880): return s.reg.get(a,0x1500 if a==0x40021000 else 0)
        raise Fault('read of %#x'%a)
    @guard
    def wr(s,u,o,z,v,base):
        a=base+o
        if a==0xE000E100: s.nvic|=v; return
        if 0xE000E010<=a<=0xE000E018:
            s.sys[(a-0xE000E010)//4]=v
            if a==0xE000E018: s.sysAt=s.t
            return
        if a>=0x50000000:
            p=(a-0x50000000)//0x400; o=a&0x3FF; g=s.gp[p]; s.clock('GPIO'+'ABCD F'[p]); n={0:'moder',4:'otyper',8:'ospeedr',12:'pupdr',0x20:'afrl',0x24:'afrh'}
            if o==0x18: old=g['odr']; g['odr']=(old&~(v>>16))|v&0xFFFF; [x.edge(s) for x in s.parts if old!=g['odr']]; s.pulses and s.mark(); return
            if o not in n: raise Fault('GPIO write %#x'%o)
            if p==0 and o==0 and v>>26&15!=0xA: raise Fault('the programming pins were changed')
            g[n[o]]=v; return
        for n,x in(('USART1',s.us1),('USART2',s.us2)):
            if a&~0x3FF==s.F['base'][n]: s.clock(n); x.step(); x.write(a&0x3FF,v); return
        if a==0x40022008:
            s.keys.append(v)
            if s.keys[-2:]==[0x45670123,0xCDEF89AB]: s.fcr&=~0x80000000
            return
        if a==0x40022010: s.fsr&=~v; return
        if a==0x40022014:
            if s.fcr>>31: raise Fault('memory control written while locked')
            s.fcr=v
            if v&2 and v>>16&1:
                pg=v>>3&15; s.fcr&=~(1<<16); s.fbusy=s.t+22000; s.saves+=1
                if pg<14: raise Fault('would erase its own program')
                if s.cut!=None and s.saves>s.cut: s.flash[pg*2048:pg*2048+1024]=b'\xff'*1024; s.on=False; u.emu_stop(); return
                s.flash[pg*2048:pg*2048+2048]=b'\xff'*2048; u.mem_write(0x08000000+pg*2048,b'\xff'*2048)
            return
        if a&~0x3FF==0x40012400: s.adc_w(a&0x3FF,v); return
        if a&~0x3FF==0x40005400: s.clock('I2C1'); s.i2c.write(a&0x3FF,v); return
        if a==0x40003000:
            if v==0xCCCC: s.wd=s.wd or s.t
            elif v==0x5555: s.wdset[2]=True
            elif v==0xAAAA: s.wd=s.t
            return
        if a in(0x40003004,0x40003008):
            if not s.wdset[2]: raise Fault('watchdog set without its key')
            s.wdset[a==0x40003008]=v; s.wdAt=s.t; return
        if a==0x40021000 and s.reg.get(0x40022000,0)&7!=1: raise Fault('48 MHz before the memory was told to wait')
        for n in('TIM3','TIM14','SYSCFG'):
            if a&~0x3FF==s.F['base'][n]:
                s.clock(n); o=a&0x3FF; b=s.F['base'][n]
                if n!='SYSCFG' and o==0x2C: s.reg[('arr',b)]=v
        if a==0x4002180C or a==0x40021810: s.extp&=~v; return
        known=(0x40022000,0x40021000,0x40021034,0x4002103C,0x40021040,0x40010000,0x40021804,0x40021860,0x40021880)
        if a not in known and a&~0x3FF not in(s.F['base']['TIM3'],s.F['base']['TIM14']): raise Fault('write to %#x'%a)
        if a&0x3FF in(0x18,0x20) and a&~0x3FF==s.F['base']['TIM14'] and v>>8: raise Fault('TIM14 has one output')
        s.reg[a]=v
    def prog(s,u,ac,a,z,v,_):
        o=a-0x08000000; v&=0xFFFFFFFF
        if s.fcr>>31 or not s.fcr&1 or z!=4 or s.t<s.fbusy: s.err=Fault('write to memory at the wrong moment'); u.emu_stop(); return
        if s.flash[o&~7:(o&~7)+8]!=b'\xff'*8 and not s.pw: s.err=Fault('memory written twice without erasing'); u.emu_stop(); return
        s.pw.append((o,v))
        if len(s.pw)==2:
            if s.pw[0][0]&7 or s.pw[1][0]!=s.pw[0][0]+4: s.err=Fault('memory takes 8 bytes at a time'); u.emu_stop(); return
            for q,w in s.pw: s.flash[q:q+4]=struct.pack('<I',w)
            s.pw=[]; s.fbusy=s.t+85
    def adc_r(s,o):
        s.clock('ADC1'); s.t+=.05; on,cal,ch,done=s.adcst
        if o==0: return (1 if on else 0)|(4 if done and s.t>=done and not getattr(s,'adcDead',False) else 0)|1<<13
        if o==8: return 1<<28|(1<<31 if s.t<cal else 0)|(1 if on else 0)
        if o==0x28: return ch
        if o==0x40:
            s.adcst[3]=0; n=[i for i in range(23) if ch>>i&1]; f=[k for k,v in s.F['pins'].items() if v.get('analog')==n[0]]
            if len(n)!=1 or len(f)!=1: raise Fault('converter channel %x'%ch)
            p,i=' ABCDF'.index(f[0][1])-1,int(f[0][2:])
            if s.gp[p if p<4 else 5]['moder']>>2*i&3!=3: raise Fault('%s is measured but not set to analog'%f[0])
            v=s.volt.get(s.net.get(f[0]),0); v=v() if callable(v) else v; return max(0,min(4095,int(v/3.3*4095+.5)))
        raise Fault('converter read %#x'%o)
    def adc_w(s,o,v):
        s.clock('ADC1')
        if o==8:
            if v>>31: 
                if s.adcst[0]: raise Fault('converter calibrated while on')
                s.adcst[1]=s.t+5
            if v&1: s.adcst[0]=True
            if v&4:
                if not s.adcst[0]: raise Fault('converter started while off')
                s.adcst[3]=s.t+2.2
        elif o==0x28: s.adcst[2]=v
        elif o not in(0,0xC,0x10,0x14): raise Fault('converter write %#x'%o)
    # ---- time
    def tick(s):
        if s.sys[0]&3==3:
            per=(s.sys[1]+1)/48
            while s.t-s.sysAt>=per: s.sysAt+=per; s.pend=True
    def call(s,vec):
        """runs one interrupt routine: the registers are kept as the real processor keeps them"""
        u=s.u; keep=[u.reg_read(r) for r in CTX]; a,=struct.unpack_from('<I',s.flash,4*vec); u.reg_write(UC_ARM_REG_SP,(keep[8]-32)&~7); u.reg_write(UC_ARM_REG_LR,0x10000001); s.go(a|1,0x10000000,20000)
        if u.reg_read(UC_ARM_REG_PC)&~1!=0x10000000: raise Fault('interrupt %d does not end'%vec)
        for r,v in zip(CTX,keep): u.reg_write(r,v)
    def go(s,pc,until,n):
        try: s.u.emu_start(pc,until,count=n)
        except UcError as e: s.err=s.err or Fault('processor: %s at %#x'%(e,s.u.reg_read(UC_ARM_REG_PC)))
        if s.err: raise s.err
    def slice(s,us):
        if not s.on: s.t+=us; return
        end=s.t+us; s.tick(); s.us1.step(); s.us2.step()
        for x in s.parts: x.step(s)
        if s.wd is not None and s.t-s.wd>(s.wdset[1]+1)*4*2**s.wdset[0]/32*1000: s.reset('watchdog'); return
        for _ in range(9):
            if s.frozen or s.u.reg_read(UC_ARM_REG_PRIMASK)&1: break
            if s.pend: s.pend=False; s.u.reg_write(UC_ARM_REG_PC,s.pc); s.call(15)
            elif s.nvic>>27&1 and s.us1.irq(): s.u.reg_write(UC_ARM_REG_PC,s.pc); s.call(43)
            elif s.nvic>>28&1 and s.us2.irq(): s.u.reg_write(UC_ARM_REG_PC,s.pc); s.call(44)
            elif s.nvic>>5&1 and s.extp&s.reg.get(0x40021880,0): s.u.reg_write(UC_ARM_REG_PC,s.pc); s.call(21)
            else: break
        if s.frozen: s.t=end; return
        if s.fbusy>s.t: pass
        s.go(s.pc|1,0,max(1,int(us*s.ipus))); s.pc=s.u.reg_read(UC_ARM_REG_PC)
        if s.t<end: s.t=end
    def mark(s): s.pulses.append((s.t,)+tuple(s.out(n) for n in s.watch))
    def run(s,ms,us=None,until=None):
        us=us or s.us; e=s.t+ms*1000
        while s.t<e:
            s.slice(us)
            if until and until(): return True
        return False
    def drop(s):
        """a falling edge at pin 0 of the port chosen for the meter"""
        if s.reg.get(0x40021804,0)&1: s.extp|=1
