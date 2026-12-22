"""Watchdog B of OS-1 in ngspice, with every part at both ends of its tolerance, a leaky transistor, and the pulse stopping high or low. Writes spice_watchdog.json. Run: python3 spice_watchdog.py   (needs ngspice)"""
import subprocess,itertools,json,os,re,tempfile
H=os.path.dirname(os.path.abspath(__file__)); NG=os.environ.get('NGSPICE','ngspice').split(); R=float(os.environ.get('RB','316e3')); C2=2.2e-6; TMP=os.environ.get('SPICE_TMP',tempfile.gettempdir()); IN=os.environ.get('SPICE_IN',TMP+'/')
def run(rb,c2,c1,vcc,bias,T,off,leak,end):
    # end: the pulse stops high or stops low. Last falling edge at 5.5 s
    pw=' '.join(f'{.5*k+a:.4f} {v}' for k in range(1,12) for a,v in((0,0),(.001,1),(.25,1),(.251,0)) if not(k==11 and not end and a>=.25))
    s=f'''watchdog B
.options temp={T}
Vcc vcc 0 {vcc}
Rpu vcc hb 1k
* the light coupler as a switch, two falling edges a second
Vp ctl 0 PWL({pw})
S1 hb 0 ctl 0 SWM
.model SWM SW(RON=60 ROFF=1G VT=0.5 VH=0.1)
C1 hb g {c1}
Rg vcc g 47k
M1 f g vcc vcc BSS84
Ileak vcc f {leak}
Rf f v 100
C2 v 0 {c2}
Rb v 0 {rb}
Ib v 0 {bias}
.model BSS84 PMOS(LEVEL=1 VTO=-1.6 KP=0.15 W=1 L=1)
.tran 1m 8 0 1m
.print tran v(v)
.options width=200 nopage
.end
'''
    with tempfile.NamedTemporaryFile('w',suffix='.cir',dir=TMP) as f:
        f.write(s); f.flush(); p=subprocess.run(NG+['-b',IN+os.path.basename(f.name)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True).stdout
    q=[(float(m[1]),float(m[2])) for m in re.finditer(r'^\d+\s+([-\d.e+]+)\s+([-\d.e+]+)\s*$',p,re.M)]; ref=vcc/3+off
    return min(v for t,v in q if 4<t<5.49)-ref,next(t for t,v in q if t>5.51 and v<ref)-5.5
res=[run(*x) for x in itertools.product((R*.99,R*1.01),(C2*.85,C2*1.1),(80e-9,110e-9),(4.85,5.15),(-250e-9,250e-9),(0,60),(-.03,.03),(0,1e-7),(0,1))]
j=dict(runs=len(res),dropped_while_pulsing=sum(a<=0 for a,_ in res),margin_V=round(min(a for a,_ in res),3),min_s=round(min(t for _,t in res),3),max_s=round(max(t for _,t in res),3)); print(j)
json.dump(j,open(H+'/spice_watchdog.json','w'))
