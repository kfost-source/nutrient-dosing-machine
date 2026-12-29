"""An RP2350B on a PC with everything that stands around it on board PLC-1: the finished machine code runs on an emulated Cortex-M33 (Unicorn), and this file plays the parts of the chip that the program uses,
its input and output machines step by step, the output memories, the clock chip, the memory chip, and a computer at the USB socket. Behind the plugs stands the simulated machine (peer.cpp).
It is strict: a register that is not modelled, a part still held in reset or a memory chip used in a wrong way stops the test. Simulated, not a substitute for the real chip."""
import ctypes as C,os,re,struct
from collections import deque
from unicorn import *; from unicorn.arm_const import *
H=os.path.dirname(os.path.abspath(__file__))
class Fault(Exception): pass
def netlist():
    """pin of the processor -> net, and output bit -> net behind the driver chip, both from the board's own KiCad netlist"""
    t=open(H+'/../../../electronics/PLC-1_controller/PLC-1_controller.net').read(); val=dict(re.findall(r'\(comp \(ref "(\w+)"\)\s*\(value "([^"]+)"\)',t)); G={}; P={}
    for x in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)(?=\n    \(net |\Z)',t,re.S):
        for r,p,f in re.findall(r'\(node \(ref "(\w+)"\) \(pin "(\w+)"\)(?: \(pinfunction "([^"]*)"\))?',x[2]):
            P.setdefault(r,{})[f or p]=x[1].split('/')[-1]
            if val[r]=='RP2350B' and f.startswith('GPIO'): G[int(re.match(r'GPIO(\d+)',f)[1])]=x[1].split('/')[-1]
    O={}
    for r,v in val.items():
        if v=='ITS724G': [O.__setitem__(P[r]['IN%d'%i],P[r]['OUT%d'%i]) for i in(1,2,3,4) if P[r].get('IN%d'%i,'GND')!='GND']
        if v=='ITS4141N':
            n=P[r]['IN']; g=[P[q] for q,w in val.items() if '74AHCT1G125' in w and n in P[q].values()]   # the 5 V gate in front of the driver
            O[next(x for p,x in g[0].items() if p in('A','2')) if g else n]=P[r]['OUT']
    return G,O
class Mem:
    """W25Q128"""
    def __init__(s,data=b''): s.d=bytearray(data)+bytearray(b'\xff'*((1<<24)-len(data))); s.wel=False; s.busy=0; s.c=None; s.erases=0; s.awake=False
    def select(s,t,on):
        if on: s.c=[]; s.pg=[]
        elif s.c is not None:
            c=s.c; s.c=None
            if not c: return
            if c[0]==6: s.wel=True
            if c[0] in(2,0x20):
                if not s.wel or len(c)<4: raise Fault('memory chip: command %02x without permission'%c[0])
                a=c[1]<<16|c[2]<<8|c[3]; s.wel=False
                if c[0]==2:
                    if len(c)>260: raise Fault('more than a page')
                    for i,v in enumerate(c[4:]): q=(a&~255)|((a+i)&255); s.d[q]&=v
                    s.busy=t+400+3*len(c)
                else: a&=~4095; s.d[a:a+4096]=b'\xff'*4096; s.busy=t+45000; s.erases+=1
    def byte(s,t,v):
        c=s.c; n=len(c); c.append(v) if n<300 or c[0]!=3 else None; k=c[0]
        if n==0:
            if t<s.busy and v!=5: raise Fault('memory chip is busy, command %02x'%v)
            if v not in(0xAB,0x9F,3,2,6,5,0x20): raise Fault('memory chip: unknown command %02x'%v)
            s.n=0; return 0xFF
        if k==5: return (1 if t<s.busy else 0)|(2 if s.wel else 0)
        if k==0x9F: return (0xEF,0x40,0x18)[min(n-1,2)]
        if k==3:
            s.n+=1
            if s.n==3: s.a=c[1]<<16|c[2]<<8|c[3]
            if s.n>3: r=s.d[s.a&0xFFFFFF]; s.a+=1; return r
        return 0xFF
class Rtc:
    """RV-3028 at address 0x52"""
    def __init__(s,unix=0,lost=True,mode=0x10): s.u=unix; s.t0=0; s.r={0x0E:1 if lost else 0,0x0F:0,0x37:mode}; s.ee=mode; s.stores=0; s.busy=0; s.p=0
    def rd(s,t,a):
        if 0x1B<=a<=0x1E: return (s.u+int((t-s.t0)/1e6))>>8*(a-0x1B)&255
        return s.r.get(a,0)|(0x80 if a==0x0E and t<s.busy else 0)
    def wr(s,t,a,v):
        if 0x1B<=a<=0x1E: k=8*(a-0x1B); u=s.u+int((t-s.t0)/1e6); s.u=u&~(255<<k)|v<<k; s.t0=t; return
        if a==0x27 and v==0x11:
            if not s.r[0x0F]&8 or s.last!=0: raise Fault('clock chip: its memory written the wrong way')
            s.ee=s.r[0x37]; s.stores+=1; s.busy=t+63000
        if a==0x27: s.last=v
        s.r[a]=v
class Sm:
    """one input/output machine of a PIO block, instruction by instruction"""
    def __init__(s,chip,blk,k): s.c=chip; s.b=blk; s.k=k; s.r={0:0x10000,4:0x1F000,8:0xC0000,0x14:0}; s.pc=s.x=s.y=s.osr=s.isr=0; s.tx=deque(); s.rx=deque(); s.t=0; s.on=False; s.wait=0; s.lost=0
    def cfg(s): r=s.r; p=r[0x14]; e=r[4]; return dict(out=p&31,set=p>>5&31,side=p>>10&31,inp=p>>15&31,nout=p>>20&63,nset=p>>26&7,nside=p>>29&7,jmp=e>>24&31,n=e&31,top=e>>12&31,bot=e>>7&31)
    def depth(s,tx): f=s.r[8]>>30&3; return (8 if f==1 else 0 if f==2 else 4) if tx else (8 if f==2 else 0 if f==1 else 4)
    def run(s,w,t):
        """gives back False when it has to wait"""
        g=s.g; d=w>>8&31; ns=g['nside']; op=w>>13; a=w>>5&7; b=w&31; wr=s.c.piopin; B=s.b
        if ns: wr(B,g['side'],d>>(5-ns),t); d&=(1<<(5-ns))-1
        nxt=None
        if op==0:
            if a==0: j=True
            elif a==1: j=s.x==0
            elif a==2: j=s.x!=0; s.x=s.x-1&0xFFFFFFFF
            elif a==3: j=s.y==0
            elif a==4: j=s.y!=0; s.y=s.y-1&0xFFFFFFFF
            elif a==6: j=s.c.linelevel(g['jmp'],t)
            else: raise Fault('PIO jump')
            if j: nxt=b
        elif op==1:
            if a&3!=1: raise Fault('PIO wait')
            if s.c.linelevel(g['inp']+b,t)!=a>>2: return False
        elif op==2:
            if a or b!=1 or not s.r[8]>>18&1: raise Fault('PIO in')
            s.isr=s.isr>>1|s.c.linelevel(g['inp'],t)<<31
        elif op==3:
            if a or b!=1 or not s.r[8]>>19&1 or g['nout']!=1: raise Fault('PIO out')
            wr(B,g['out'],s.osr&1,t); s.osr>>=1
        elif op==4:
            if w&0x80:
                if not s.tx:
                    if w&0x20: return False
                    s.osr=s.x
                else: s.osr=s.tx.popleft()
            else:
                if len(s.rx)<s.depth(False): s.rx.append(s.isr)
                else: s.lost+=1
                s.isr=0
        elif op==5:
            v={2:s.y,5:0xFFFFFFFF if len(s.tx)<g['n'] else 0}[b&7]
            if a!=2 or b>>3: raise Fault('PIO mov')
            s.y=v
        elif op==7:
            if a==0: wr(B,g['set'],b&1,t)
            elif a==4: s.c.piodir(B,g['set'],b&1)
            elif a==1: s.x=b
            else: raise Fault('PIO set')
        else: raise Fault('PIO instruction %04x'%w)
        s.pc=nxt if nxt is not None else g['bot'] if s.pc==g['top'] else s.pc+1; s.t+=(1+d)*s.per; return True
    def step(s,until):
        if not s.on: s.t=until; return
        s.g=s.cfg(); s.per=((s.r[0]>>16 or 65536)+(s.r[0]>>8&255)/256)/150; P=s.c.pio[s.b]['mem']
        while s.t<until:
            if not s.run(P[s.pc],s.t):
                n=s.c.nextedge(s.g['inp'],s.t) if s.b else None; s.t=until if n is None or n>until else max(s.t+s.per,n)           # nothing to do before the wire changes
class Host:
    """a computer at the USB socket that opens the machine as a serial port"""
    def __init__(s,c): s.c=c; s.job=None; s.text=b''; s.lines=[]; s.q=deque(); s.open=False; s.hold=False; s.pin=s.pout=0; s.data=b''; s.dev=None; s.conf=None; s.at=0; s.todo=deque(); s.addr=0; s.retries=0
    def ram(s,a,n=4): return struct.unpack('<I',bytes(s.c.u.mem_read(0x50100000+a,4)))[0] if n==4 else bytes(s.c.u.mem_read(0x50100000+a,n))
    def put(s,a,b): s.c.u.mem_write(0x50100000+a,bytes(b))
    def plug(s): s.c.sie|=1<<19; s.job=None; s.open=False; s.addr=0; s.todo=deque([(b'\x80\x06\0\1\0\0\x40\0',b''),(b'\0\5\7\0\0\0\0\0',b''),(b'\x80\x06\0\1\0\0\x12\0',b''),(b'\x80\x06\0\2\0\0\x09\0',b''),(b'\x80\x06\0\2\0\0\xff\0',b''),(b'\x80\x06\2\3\x09\4\xff\0',b''),(b'\0\x09\1\0\0\0\0\0',b''),(b'\x80\x06\0\6\0\0\x0a\0',b'')]); s.port(115200,1); s.at=s.c.t+20000
    def port(s,baud,dtr): s.todo.append((b'\x21\x20\0\0\0\0\7\0',struct.pack('<IBBB',baud,0,0,8))); s.todo.append((bytes([0x21,0x22,dtr*3,0,0,0,0,0]),b'')); s.dtr=dtr
    def say(s,l): s.q.append(l.encode()+b'\n')
    def step(s):
        c=s.c
        if c.t<s.at or not c.usbon: return
        if s.job is None and s.todo:
            q,o=s.todo.popleft(); s.job=dict(q=q,out=o,got=b'',pid=1,st='data' if q[6]|q[7]<<8 else 'status'); s.since=c.t; s.put(0,q); c.sie|=1<<17; c.stall=0; s.put(0x80,b'\0\0\0\0'); s.put(0x84,b'\0\0\0\0'); s.at=c.t+50; return
        if s.job and c.t-s.since>1e6: s.retries+=1; s.plug(); return               # a real computer starts over as well
        if s.job:
            j=s.job; q=j['q']; I=q[0]>>7; n=q[6]|q[7]<<8; way=(I if j['st']=='data' else not I); b=s.ram(0x80 if way else 0x84)
            if c.stall&(1 if way else 2) and b>>11&1:
                if q[:4]==b'\x80\x06\0\6': s.job=None; return
                raise Fault('USB refuses '+q.hex())
            if not b>>10&1 or c.sie>>17&1: return
            if b>>13&1!=j['pid']: raise Fault('USB: wrong turn of the data packets at '+q.hex())
            if c.addr!=s.addr and not(c.addr==0 and s.addr==0): raise Fault('USB: address')
            j['pid']^=1; m=b&1023; s.at=c.t+30
            if way:
                if not b>>15&1: raise Fault('USB: buffer handed over empty')
                d=s.ram(0x100,64)[:m]; s.put(0x80,struct.pack('<I',b&~(1<<10|1<<15))); c.buff|=1
                if j['st']=='status':
                    if m: raise Fault('USB: status with data')
                    s.done(j); return
                j['got']+=d
                if m<64 or len(j['got'])>=n: j['st']='status'; j['pid']=1
            else:
                d=j['out'] if j['st']=='data' else b''; s.put(0x100,d) if d else 0; s.put(0x84,struct.pack('<I',(b&~(1<<10|1023))|len(d))); c.buff|=2
                if j['st']=='status': s.done(j)
                else: j['st']='status'; j['pid']=1
            return
        if not s.open: return
        b=s.ram(0x88)
        if b>>10&1 and not s.hold:
            if b>>13&1!=s.pin: raise Fault('USB: wrong turn, data from the machine')
            s.pin^=1; m=b&1023; s.text+=s.ram(0x180,64)[:m]; s.put(0x88,struct.pack('<I',b&~(1<<10|1<<15))); c.buff|=1<<2; s.at=c.t+20
            while b'\n' in s.text: l,s.text=s.text.split(b'\n',1); s.lines.append((c.t,l.decode()))
        b=s.ram(0x8C)
        if s.q and b>>10&1:
            if b>>13&1!=s.pout: raise Fault('USB: wrong turn, data to the machine')
            s.pout^=1; l=s.q.popleft(); d,l=l[:64],l[64:]; l and s.q.appendleft(l); s.put(0x1C0,d); s.put(0x8C,struct.pack('<I',(b&~(1<<10|1023))|len(d))); c.buff|=1<<3
    def done(s,j):
        s.job=None; q=j['q']
        if q[1]==5: s.addr=q[2]; s.at=s.c.t+2000
        if q[1]==6 and q[3]==1: s.dev=j['got']
        if q[1]==6 and q[3]==2: s.conf=j['got']
        if q[1]==6 and q[3]==3: s.name=j['got'][2:].decode('utf-16le')
        if q[1]==9: s.pin=s.pout=0
        if q[1]==0x22: s.open=bool(q[2]&1)
PINS=dict(FT01=1,FT02=2,FT03=3,OUT_OFF=30,HEARTBEAT=22,SR_CLK=26,SR_OUT=27,SR_IN=28,SR_LATCH=29,LS_EXC=38)
class Chip:
    def __init__(s,elf,peer=None,mem=None,rtc=None,ipus=60,us=20):
        s.us=us; s.ipus=ipus; s.t=0.; s.gnet,s.onet=netlist(); s.name={v:k for k,v in s.gnet.items()}; s.elf=open(elf,'rb').read(); s.mem=mem or Mem(); s.rtc=rtc or Rtc(); s.peer=peer; s.why=[]; s.frozen=False; s.st=[1]*12; s.volt={}; s.lv={}; s.host=Host(s); s.loader=None; s.sent={0:[],1:[],2:[],3:[]}; s.wave={}; s.next=0; s.log=[]; s.edges={13:deque(),5:deque(),17:deque(),20:deque()}; s.lastlv={13:1,5:1,17:1,20:1}; s.pul=[0,0,0]; s.noise=None; s.flowin=True; s.reset('power')
    def reset(s,why):
        s.why.append(why); u=s.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS); u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M33); b=s.elf; ph,=struct.unpack_from('<I',b,28); pn,=struct.unpack_from('<H',b,44); fl=bytearray(b'\xff'*0x100000)
        for i in range(pn):
            ty,off,va,pa,fs,ms=struct.unpack_from('<IIIIII',b,ph+32*i)
            if ty==1 and fs: fl[pa-0x10000000:pa-0x10000000+fs]=b[off:off+fs]
        s.flash=bytes(fl); u.mem_map(0x10000000,0x100000,UC_PROT_READ|UC_PROT_EXEC); u.mem_write(0x10000000,s.flash); u.mem_map(0x20000000,0x82000); u.mem_write(0x20000000,os.urandom(0x82000)); u.mem_map(0x50100000,0x1000); u.mem_write(0x50100000,os.urandom(0x1000))
        rom=bytearray(0x8000); struct.pack_into('<H',rom,0x16,0x101); rom[0x100:0x10c]=struct.pack('<HHI',0x4800,0x4770,0x201); rom[0x200:0x202]=struct.pack('<H',0x4770); u.mem_map(0,0x8000); u.mem_write(0,bytes(rom)); u.hook_add(UC_HOOK_CODE,s.boot,begin=0x200,end=0x201)
        for a,n in((0x40000000,0x170000),(0x50110000,0x4000),(0x50200000,0x4000),(0x50300000,0x4000),(0xD0000000,0x1000),(0xE0000000,0x10000)): u.mmio_map(a,n,s.rd,a,s.wr,a)
        img=struct.unpack_from('<5I',s.flash,16)
        if img!=(0xFFFFDED3,0x10210142,0x1FF,0,0xAB123579): raise Fault("the chip's loader finds no program")
        s.r={0x40020000:0x1FFFFFFF,0x4001003C:0x41 if 0 else 0,0x40010030:0}; s.nvic=0; s.fp=False; s.wdleft=None; s.err=None; s.out=[0,0]; s.oe=[0,0]; s.func={}; s.pad={}; s.pio={0:dict(mem=[0]*32,inte=0,pins={},dirs={}),1:dict(mem=[0]*32,inte=0,pins={},dirs={})}; s.sm=[[Sm(s,b,k) for k in range(4)] for b in(0,1)]; s.intr=0; s.sie=0; s.buff=0; s.addr=0; s.stall=0; s.usbon=False; s.adc=[0,0]; s.i2=dict(q=[],rx=deque(),start=True,abort=False); s.qrx=deque(); s.csr=0; s.shift=0; s.latch=0; s.sin=0; s.pl=1; s.lat165=0; s.cpac=0; s.ticks=0; s.vtor=0x10000000; s.fault=None; s.bootat=s.t
        for x in s.host.todo,: pass
        s.host.job=None; s.host.open=False; s.host.pin=s.host.pout=0; s.host.text=b''; s.unplugged=True
        u.reg_write(UC_ARM_REG_C1_C0_2,0xF<<20); u.reg_write(UC_ARM_REG_FPEXC,1<<30); sp,pc=struct.unpack_from('<II',s.flash,0);       # the emulator has the floating point unit on from the start; whether the program switches it on is checked below
        u.reg_write(UC_ARM_REG_SP,sp); s.pc=pc|1
    def boot(s,u,a,z,_): s.loader=(u.reg_read(UC_ARM_REG_R0),u.reg_read(UC_ARM_REG_R1)); u.emu_stop()
    # ---- pins
    def drives(s,p):
        """0 or 1 when the chip drives the pin, None when it lets go"""
        if s.pad.get(p,0x100)&0x180: return None
        f=s.func.get(p,31)
        if f==5: return s.out[p>>5]>>(p&31)&1 if s.oe[p>>5]>>(p&31)&1 else None
        if f in(6,7): b=s.pio[f-6]; return b['pins'].get(p,0) if b['dirs'].get(p) else None
        return None
    def net(s,n): return s.drives(s.name[n])
    def outs(s):
        """state of the 24 output nets"""
        off=s.net('OUT_OFF'); return {s.onet['O%d'%i]:(0 if off!=0 else s.latch>>i&1) for i in range(24)}
    def level(s,p):
        d=s.drives(p); n=s.gnet.get(p)
        if d is not None: return d
        if n=='SR_IN': return s.sin>>15&1
        if p in s.edges: return s.linelevel(p,s.t)
        if n in s.lv: v=s.lv[n]; return v() if callable(v) else v
        if s.pad.get(p,0)>>3&1: return 1
        return 0
    def piopin(s,b,p,v,t):
        P=s.pio[b]['pins']
        if P.get(p)!=v:
            P[p]=v
            if s.pio[b]['dirs'].get(p) and s.func.get(p)==6: s.wave.setdefault(p,[]).append((t,v))
    def piodir(s,b,p,v): s.pio[b]['dirs'][p]=v
    DE={13:14,5:6,17:18}
    def linelevel(s,p,t):
        if p in s.DE and s.drives(s.DE[p])==1: return 1                       # the line chip does not listen while it speaks
        e=s.edges[p]
        while e and e[0][0]<=t: s.lastlv[p]=e.popleft()[1]
        return s.lastlv[p]
    def nextedge(s,p,t): e=s.edges.get(p); s.linelevel(p,t) if e else 0; return e[0][0] if e else None
    def feed(s,p,data,baud,at,stop=1):
        bit=1e6/baud; e=s.edges[p]
        for b in data:
            lv=[0]+[b>>i&1 for i in range(8)]+[stop]
            for i,v in enumerate(lv): e.append((at+i*bit,v))
            at+=10*bit
            if not stop: e.append((at,1)); at+=bit
        return at
    def spoken(s,p,de,baud):
        """what a listener at the wire hears, once the line has been quiet"""
        w=s.wave.get(p)
        if not w: return None
        bit=1e6/baud; 
        if s.t-w[-1][0]<12*bit: return None
        s.wave[p]=[]; out=[]; t=w[0][0]; lv=lambda x:[1]+[v for a,v in w if a<=x]; first=w[0][0]
        while True:
            n=[a for a,v in w if a>=t and v==0]
            if not n: break
            a=n[0]; bits=[lv(a+(i+.5)*bit)[-1] for i in range(10)]
            if bits[0] or not bits[9]: raise Fault('line at pin %d: a byte without its frame'%p)
            out.append(sum(b<<i for i,b in enumerate(bits[1:9]))); t=a+9.4*bit; end=a+10*bit
        if de is not None:
            d=s.wave.get(de,[]); s.wave[de]=[]; on=[a for a,v in d if v]; off=[a for a,v in d if not v]
            if len(on)!=1 or len(off)!=1 or on[0]>first-.3*bit or off[0]<end-.3*bit or off[0]>end+2*bit: raise Fault('line at pin %d: driver on %s off %s, message %.0f to %.0f'%(p,on,off,first,end))
        return first,end,bytes(out)
    def gpio(s):
        # the memories behind the outputs, and the ones that read back
        c,d,l=[s.drives(s.name[n]) or 0 for n in('SR_CLK','SR_OUT','SR_LATCH')]
        if not l: s.sin=s.par()
        if c and not s.pc_: s.shift=(s.shift<<1|d)&0xFFFFFF; s.sin=s.sin if not l else s.sin<<1&0xFFFF
        if l and not s.pl_: s.latch=s.shift
        s.pc_=c; s.pl_=l
    pc_=0; pl_=1
    def par(s): x=s.st+[1,1,1,1]; return sum(x[i]<<(8+i) for i in range(8))|sum(x[8+i]<<i for i in range(8))
    # ---- registers
    def need(s,bit,what):
        if s.r[0x40020000]>>bit&1: raise Fault(what+' is used while held in reset')
    def guard(f):
        def g(s,u,o,z,*a):
            try: return f(s,u,o,z,*a)
            except Exception as e: s.err=s.err or e; s.u.emu_stop(); return 0
        return g
    @guard
    def rd(s,u,o,z,base):
        a=base+o
        if base==0xD0000000:
            if o in(4,8): s.need(6,'pins'); h=o==8; return sum(s.level(i+32*h)<<i for i in range(16 if h else 32) if s.pad.get(i+32*h,0)>>6&1)
            raise Fault('SIO read %#x'%o)
        if a in(0x400B0028,0x400B0024): s.need(23,'timer'); s.t+=.2; return int(s.t)&0xFFFFFFFF if a&15==8 else int(s.t)>>32
        if base==0xE0000000:
            if a==0xE000ED88: return s.cpac
            raise Fault('processor register %#x'%a)
        if base in(0x50200000,0x50300000):
            b=base==0x50300000; s.need(11+b,'PIO')
            if o==4: s.pump(); return sum((len(m.rx)>=m.depth(False))<<k|(not m.rx)<<(8+k)|(len(m.tx)>=m.depth(True))<<(16+k)|(not m.tx)<<(24+k) for k,m in enumerate(s.sm[b]))
            if 0x20<=o<0x30:
                m=s.sm[b][(o-0x20)//4]
                if not m.rx: raise Fault('PIO read while empty')
                return m.rx.popleft()
            if 0xC8<=o<0x128: return s.sm[b][(o-0xC8)//24].r[(o-0xC8)%24]
            raise Fault('PIO read %#x'%o)
        if base==0x50110000:
            s.need(28,'USB')
            if o==0x50: return s.sie
            if o==0x58: return s.buff
            raise Fault('USB read %#x'%o)
        if a==0x400D0000: s.t+=.03; return s.csr&~(3<<16|2)|(1<<16 if not s.qrx else 0)|1<<11
        if a==0x400D0008: 
            if not s.qrx: raise Fault('memory line read while empty')
            return s.qrx.popleft()
        if a==0x400A0000: s.need(0,'converter'); s.t+=.2; return s.adc[0]&~(1<<8)|(1<<8 if s.t>=s.adc[1] else 0)
        if a==0x400A0004: return s.adcval(s.adc[0]>>12&15)
        if a>>12==0x40090:
            s.need(4,'I2C'); s.t+=.5; I=s.i2
            if o&0xFFF==0x70: return 2|4|(8 if I['rx'] else 0)
            if o&0xFFF==0x10: return I['rx'].popleft()
            if o&0xFFF==0x34: return 1<<6 if I['abort'] else 0
            if o&0xFFF==0x54: I['abort']=False; return 0
            if o&0xFFF==0x78: return len(I['rx'])
        if a==0x40020008: return ~s.r[0x40020000]&0x1FFFFFFF
        if a==0x40010044: v=s.r.get(0x4001003C,0); return 2 if v&1 else 1
        if a==0x40010038: return 1<<(s.r.get(0x40010030,0)&3)
        if a==0x40048004: s.t+=5; return 1<<31 if s.r.get(0x40048000)==0xFABAA0 else 0
        if a in(0x40050000,0x40058000):
            s.need(14 if a==0x40050000 else 15,'PLL'); s.t+=5; p=s.r.get(a+4,0x2D); return s.r.get(a,1)|(1<<31 if not p&0x21 and s.r.get(a+8) else 0)
        if a==0x400D8008: return 1 if s.why[-1]=='watchdog' else 0
        if a==0x40028230: return s.intr
        if a in s.r: return s.r[a]
        raise Fault('read of %#x'%a)
    @guard
    def wr(s,u,o,z,v,base):
        al=0
        if base not in(0xD0000000,0xE0000000): al=o>>12&3; o&=~0x3000
        a=base+o
        if base==0xD0000000:
            s.need(6,'pins'); k={0x18:(s.out,0,1),0x1C:(s.out,1,1),0x20:(s.out,0,0),0x24:(s.out,1,0),0x38:(s.oe,0,1),0x3C:(s.oe,1,1),0x40:(s.oe,0,0),0x44:(s.oe,1,0)}.get(o)
            if not k: raise Fault('SIO write %#x'%o)
            r,h,on=k; r[h]=r[h]|v if on else r[h]&~v; s.gpio(); return
        if base==0xE0000000:
            if a==0xE000E100: s.nvic|=v
            elif a==0xE000ED08: s.vtor=v
            elif a==0xE000ED88: s.cpac=v
            else: raise Fault('processor register %#x'%a)
            return
        if base in(0x50200000,0x50300000):
            b=base==0x50300000; s.need(11+b,'PIO'); P=s.pio[b]
            if 0x48<=o<0xC8: P['mem'][(o-0x48)//4]=v&0xFFFF; return
            if 0x10<=o<0x20:
                s.pump(); m=s.sm[b][(o-0x10)//4]
                if len(m.tx)>=m.depth(True): raise Fault('PIO queue overrun')
                m.tx.append(v); return
            if o==0x170: P['inte']=s.alias(P['inte'],v,al); return
            if o==0:
                if al!=2: raise Fault('PIO control')
                for k in range(4):
                    m=s.sm[b][k]
                    if v>>(4+k)&1: m.isr=m.osr=0
                    if v>>k&1: m.on=True; m.t=s.t
                return
            if 0xC8<=o<0x128:
                m=s.sm[b][(o-0xC8)//24]; q=(o-0xC8)%24
                if q==0x10: m.g=m.cfg(); m.per=1; m.run(v&0xFFFF,s.t); m.pc=v&31 if v>>13==0 else m.pc
                else: m.r[q]=v
                return
            raise Fault('PIO write %#x'%o)
        if base==0x50110000:
            s.need(28,'USB')
            if al==2: raise Fault('USB alias')
            if o==0x50: s.sie&=~v
            elif o==0x58: s.buff&=~v
            elif o==0: s.addr=v&127
            elif o==0x68: s.stall|=v
            elif o==0x4C:
                if v>>16&1 and v>>29&1 and s.r.get(base+0x40)==1 and s.r.get(base+0x74)==9 and s.r.get(base+0x78)==12 and s.r.get(0x40010060)==0x800: s.usbon=True
                else: raise Fault('USB switched on without its clock or settings')
            elif o in(0x40,0x74,0x78): s.r[a]=v
            else: raise Fault('USB write %#x'%o)
            return
        if a==0x400D0000:
            old=s.csr; s.csr=s.alias(old,v,al)
            if (old^s.csr)>>3&1: 
                if s.func.get(0)!=9 or s.pad.get(0,0x100)&0x180: raise Fault('select line of the memory chip is not joined')
                s.mem.select(s.t,s.csr>>3&1)
            return
        if a==0x400D0004:
            if not s.csr&1 or not s.csr>>3&1: raise Fault('memory line without a chip')
            s.t+=16*(s.csr>>22)/150; s.qrx.append(s.mem.byte(s.t,v&255)); return
        if a==0x400A0000:
            s.need(0,'converter'); x=s.alias(s.adc[0],v,al)
            if x>>2&1: s.adc[1]=s.t+2.2; x&=~4
            s.adc[0]=x; return
        if a>>12==0x40090: s.need(4,'I2C'); s.wires(o&0xFFF,v); return
        if a>>16==0x4002 and o>=0x28000 and o<0x28230: s.need(6,'pins'); s.func[(o-0x28000)//8]=v&31; s.gpio(); return
        if a==0x40028230: s.intr&=~v; return
        if a>>12==0x40038 and o&0xFFF: s.need(9,'pads'); s.pad[((o&0xFFF)-4)//4]=v; s.gpio() if hasattr(s,'pad') else 0; return
        if a==0x400D8004: s.wdleft=s.t+v; return
        if a==0x4001003C and v&1 and al==0 and not s.r.get(0x40050004,1)&8==0: raise Fault('processor clock from a PLL that is not ready')
        ok={0x40020000,0x40010030,0x40010034,0x4001003C,0x40010040,0x40010060,0x40010064,0x4001006C,0x40010070,0x40048000,0x4004800C,0x40050000,0x40050004,0x40050008,0x4005000C,0x40058000,0x40058004,0x40058008,0x4005800C,0x40108018,0x4010801C,0x40108030,0x40108034,0x400D8000,0x40018008,0x40028248}
        if a not in ok: raise Fault('write to %#x'%a)
        s.r[a]=s.alias(s.r.get(a,0x2D if a in(0x40050004,0x40058004) else 0),v,al)
    def alias(s,o,v,al): return (v,o^v,o|v,o&~v)[al]&0xFFFFFFFF
    def adcval(s,ch):
        p=40+ch
        if s.func.get(p)!=31 or s.pad.get(p,0)&0x40: raise Fault('pin %d is measured but not set for it'%p)
        n=s.gnet[p]; v=s.volt.get(n,0); v=v() if callable(v) else v; return max(0,min(4095,int(v/3.3*4095+.5)))
    def wires(s,o,v):
        I=s.i2
        if o!=0x10: s.r[0x40090000+o]=v; return
        if I['abort']: return
        if not s.r.get(0x4009006C) or s.func.get(8)!=3 or s.func.get(9)!=3: raise Fault('clock line used before it was set up')
        s.t+=90
        if s.r.get(0x40090004)!=0x52 or not s.rtc: I['abort']=True; return
        if v>>8&1:
            I['rx'].append(s.rtc.rd(s.t,s.rtc.p)); s.rtc.p+=1
        elif I['start']: s.rtc.p=v&255; I['start']=False
        else: s.rtc.wr(s.t,s.rtc.p,v&255); s.rtc.p+=1
        if v>>9&1: I['start']=True
    # ---- time
    def pump(s):
        for b in(0,1):
            for m in s.sm[b]: m.step(s.t)
    def irq(s):
        t=[m.tx for m in s.sm[0]]; i0=s.pio[0]['inte']; i1=s.pio[1]['inte']
        if s.nvic>>15&1 and any(i0>>(4+k)&1 and len(m.tx)<m.depth(True) for k,m in enumerate(s.sm[0])): return 31
        if s.nvic>>17&1 and any(i1>>k&1 and m.rx for k,m in enumerate(s.sm[1])): return 33
        if s.nvic>>21&1 and s.intr&s.r.get(0x40028248,0): return 37
    def go(s,pc,until,n):
        try: s.u.emu_start(pc,until,count=n)
        except UcError as e: s.err=s.err or Fault('processor: %s at %#x'%(e,s.u.reg_read(UC_ARM_REG_PC)))
        if s.err: raise s.err
    def call(s,vec):
        u=s.u; x=u.context_save(); a,=struct.unpack('<I',bytes(u.mem_read(s.vtor+4*vec,4))); u.reg_write(UC_ARM_REG_SP,(u.reg_read(UC_ARM_REG_SP)-104)&~7); u.reg_write(UC_ARM_REG_LR,0x7001); s.go(a|1,0x7000,60000)
        if u.reg_read(UC_ARM_REG_PC)&~1!=0x7000: raise Fault('interrupt %d does not end'%vec)
        u.context_restore(x)
    def slice(s,us):
        end=s.t+us; s.pump(); s.host.step(); s.outside()
        if s.wdleft is not None and s.r.get(0x400D8000,0)>>30&1 and s.t>s.wdleft:
            if s.r.get(0x40018008,0)&~0xC!=0x1FFFFF3: raise Fault('the watchdog would not start everything again')
            s.reset('watchdog'); s.host.plug(); return
        if s.loader: s.t=end; return
        if s.t-s.bootat>2e5 and s.cpac>>20&15!=15: raise Fault('floating point unit never switched on')
        for _ in range(12):
            if s.frozen or s.u.reg_read(UC_ARM_REG_PRIMASK)&1: break
            i=s.irq()
            if not i: break
            s.u.reg_write(UC_ARM_REG_PC,s.pc); s.call(i); s.pump()
        if s.frozen: s.t=end; return
        s.go(s.pc|1,0xFFFFFFFE,max(1,int(us*s.ipus))); s.pc=s.u.reg_read(UC_ARM_REG_PC)
        if s.t<end: s.t=end
    LINE=((0,12,14,38400,13),(1,4,6,9600,5),(2,16,18,38400,17),(3,19,None,9600,20))
    def outside(s):
        for k,tx,de,baud,rx in s.LINE:
            m=s.spoken(tx,de,baud)
            if m: s.sent[k].append(m); s.peer and s.peer.heard(s,k,m)
        while s.peer and s.next<=s.t: s.peer.ms(s); s.next+=1000
    def edge(s,i):
        """a falling edge at flow meter i"""
        s.intr|=4<<(4*(i+1))
    def run(s,ms,until=None):
        e=s.t+ms*1000
        while s.t<e:
            s.slice(s.us)
            if until and until(): return True
        return False
class Machine:
    """the simulated machine at the plugs"""
    Q=['OUT_SV-S','OUT_IV-01','OUT_FV-01','OUT_CV-01','OUT_RV-01','OUT_SV-01','OUT_WV-01']+['OUT_ZV-%d'%i for i in range(1,10)]+['OUT_AP-01','OUT_AP-02','OUT_AP-03','OUT_H1','OUT_H2','OUT_H3','OUT_H4','HEARTBEAT','OUT_K3']; ON=((1,10,20,21,22,23),(2,3,4),tuple(range(40,48)))
    def __init__(s,lib,sec=20,used=1): s.l=C.CDLL(lib); s.l.w_get.restype=C.c_float; s.l.w_time.restype=C.c_double; s.l.w_flash.restype=C.POINTER(C.c_uint8); s.l.w_clock.restype=C.c_uint; s.l.w_pulses.restype=C.c_uint; s.l.w_start(C.c_float(sec),used); s.t0=s.l.w_time(); s.f=(C.c_float*12)(); s.l.w_in(s.f); s.n=[s.l.w_pulses(i) for i in range(3)]; s.wrong=[]
    def mem(s): return Mem(bytes(C.cast(s.l.w_flash(),C.POINTER(C.c_uint8*(6<<20))).contents))
    def join(s,c):
        f=s.f; c.lv.update(I4=lambda:int(f[0]),I6=lambda:int(f[2]),I7=lambda:int(f[3]),I8=lambda:int(f[4]),OS_FINE=lambda:0 if f[5] else 1,U1=lambda:int(f[6]),WD_A=lambda:int(not int(f[11])&1),WD_B=lambda:int(not int(f[11])&2)); import math
        ntc=lambda i=8:10*math.exp(3950*(1/(f[i]+273.15)-1/298.15)); d=8.2/108.2; c.volt.update(U5=lambda:f[7]*8.2/99.1,U6=lambda:3.3*ntc()/(10+ntc()),U7=lambda:3.3*ntc(10)/(10+ntc(10)),I5=lambda:(2.7 if f[1] else 1.) if c.net('LS_EXC') else 0,V_F1=24*d,V_F8=lambda:f[9]*d,V_F10=lambda:f[9]*d)
    def ms(s,c):
        o=c.outs(); o['HEARTBEAT']=c.net('HEARTBEAT') or 0; q=(C.c_uint8*len(s.Q))(*[o[n] for n in s.Q]); s.q=list(q); s.l.w_ms(q); s.l.w_in(s.f); b=(C.c_uint8*64)()
        for i in range(3):
            n=s.l.w_pulses(i)
            if n!=s.n[i]: s.n[i]=n; c.edge(i)
        n=s.l.w_osout(b)
        if n: c.feed(20,bytes(b[:n]),9600,c.t+500)
    def heard(s,c,k,m):
        a,e,d=m; b=(C.c_uint8*len(d))(*d)
        if k==3: s.l.w_os(b,len(d)); return
        if d[0] not in s.ON[k]: raise Fault('a question to %d on line B%d'%(d[0],k+1))
        s.l.w_line(k,b,len(d)); r=(C.c_uint8*256)(); t=(C.c_double*256)(); n=s.l.w_answer(k,r,t)
        if n: baud=c.LINE[k][3]; c.feed(c.LINE[k][4],bytes(r[:n]),baud,max(e+(t[0]-s.l.w_time())-1e7/baud,c.t+200))
