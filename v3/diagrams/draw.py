"""Draws the four Version 3 sheets as SVG from netlist.py. python3 draw.py; then PDF and PNG with weasyprint and pypdfium2."""
import os,html
from netlist import *
H=os.path.dirname(os.path.abspath(__file__)); W_,H_=1680,1188
C=dict(water='#1f6fb5',conc='#c8641b',fin='#2b8a4a',acid='#c22f35',base='#7b4bb3',ec='#a58a12',a='#2f9a58',b='#2f7fc4',c='#d9812a',air='#7a8791',rej='#6b5648',ink='#1c2529',mu='#5b676d',pw='#b3261e',sig='#33639c')
class S:
    def __init__(s,n,title,sub): s.n=n; s.o=[]; s.top=[]; s.tags=set(); s.t(40,46,title,24,b=1); s.t(40,72,sub,14,c=C['mu'])
    def add(s,x): s.o.append(x)
    def t(s,x,y,v,z=13,a='start',b=0,c=C['ink'],bg=0):
        if bg: w=len(v)*z*.52+6; x0=x-(w/2 if a=='middle' else w if a=='end' else 3); s.top.append(f'<rect x="{x0:.1f}" y="{y-z:.1f}" width="{w:.1f}" height="{z*1.3:.1f}" fill="#fff"/>')
        (s.top if bg else s.o).append(f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="{a}" font-weight="{700 if b else 400}" fill="{c}">{html.escape(v)}</text>')
    def box(s,x,y,w,h,f='#fff',st=C['ink'],sw=1.6,r=4,d=''): s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}" stroke-dasharray="{d}"/>')
    def l(s,p,c=C['water'],w=4,arrow=1,d='',hop=()):
        q=' '.join(f'{x},{y}' for x,y in p)
        for hx,hy in hop: s.add(f'<circle cx="{hx}" cy="{hy}" r="9" fill="#fff"/>')
        s.o.append(f'<polyline points="{q}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="{d}"/>')
        if arrow:
            (x0,y0),(x1,y1)=p[-2:]; import math; g=math.atan2(y1-y0,x1-x0); z=5+w*1.5; a=[(x1-z*math.cos(g+k),y1-z*math.sin(g+k)) for k in(.42,-.42)]; s.o.append(f'<polygon points="{x1},{y1} {a[0][0]:.1f},{a[0][1]:.1f} {a[1][0]:.1f},{a[1][1]:.1f}" fill="{c}"/>')
    def tag(s,x,y,v,z=13,a='middle',bg=0): s.tags.add(v); s.t(x,y,v,z,a,1,bg=bg)
    def pump(s,x,y,v,note='',r=20,lx=None,ly=None,a='middle'): s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{C["ink"]}" stroke-width="2"/><polygon points="{x-r*.5},{y-r*.6} {x+r*.75},{y} {x-r*.5},{y+r*.6}" fill="{C["ink"]}"/>'); lx=x if lx is None else lx; ly=y+r+16 if ly is None else ly; s.tag(lx,ly,v,a=a,bg=1); note and s.t(lx,ly+15,note,11,a,c=C['mu'],bg=1)
    def dose(s,x,y,v,lx=None,ly=None,a='start'): s.add(f'<circle cx="{x}" cy="{y}" r="16" fill="#fff" stroke="{C["ink"]}" stroke-width="2"/>'+''.join(f'<circle cx="{x+dx}" cy="{y+dy}" r="4" fill="{C["ink"]}"/>' for dx,dy in((0,-7),(6,5),(-6,5)))); s.tag(lx or x+21,ly or y+5,v,a=a)
    def valve(s,x,y,v,vert=0,note='',lx=None,ly=None,a='middle'):
        z=12; p=f'{x-z},{y-9} {x+z},{y+9} {x+z},{y-9} {x-z},{y+9}' if not vert else f'{x-9},{y-z} {x+9},{y+z} {x-9},{y+z} {x+9},{y-z}'
        s.add(f'<polygon points="{p}" fill="#fff" stroke="{C["ink"]}" stroke-width="2"/>'+(f'<path d="M{x} {y}v-17m-8 0h16v-9h-16z" fill="#fff" stroke="{C["ink"]}" stroke-width="1.6"/>' if not vert else f'<path d="M{x} {y}h17m0 -8v16h9v-16z" fill="#fff" stroke="{C["ink"]}" stroke-width="1.6"/>')); lx=x if lx is None else lx; ly=(y+26 if not vert else y+5) if ly is None else ly; s.tag(lx if not vert or lx!=x else x+32,ly,v,a=a if not vert else 'start'); note and s.t(lx if not vert or lx!=x else x+32,ly+14,note,11,a if not vert else 'start',c=C['mu'])
    def chk(s,x,y,v='',g=0): s.add(f'<g transform="translate({x},{y}) rotate({g})"><path d="M-7 -8L7 0L-7 8Z" fill="#fff" stroke="{C["ink"]}" stroke-width="1.8"/><path d="M7 -9V9" stroke="{C["ink"]}" stroke-width="2.4"/></g>'); v and s.tag(x,y-14,v)
    def hand(s,x,y,v): s.add(f'<polygon points="{x-8},{y-9} {x+8},{y+9} {x-8},{y+9} {x+8},{y-9}" fill="#fff" stroke="{C["ink"]}" stroke-width="2"/><path d="M{x} {y}h13m0 -6v12" stroke="{C["ink"]}" stroke-width="2" fill="none"/>'); s.tag(x+18,y+4,v,10,a='start')
    def ins(s,x,y,v,r=21): s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#eef5fb" stroke="{C["sig"]}" stroke-width="1.6"/>'); a,b=(v.split('-',1)+[''])[:2]; s.tags.add(v); s.t(x,y-1,a,11,'middle',1,C['sig']); s.t(x,y+12,b,11,'middle',c=C['sig'])
    def tank(s,x,y,w,h,v,f,lv=.75,note=''): s.add(f'<rect x="{x}" y="{y+h*(1-lv):.1f}" width="{w}" height="{h*lv:.1f}" fill="{f}" opacity=".28"/>'); s.box(x,y,w,h,'none',sw=2.2,r=6); s.tag(x+w/2,y+h*.48,v,14); note and [s.t(x+w/2,y+h*.48+15*(i+1),n,11,'middle',c=C['mu']) for i,n in enumerate(note.split('/'))]
    def key(s,x,y,items):
        for i,(c,n) in enumerate(items): s.l([(x+i%4*165,y+i//4*20),(x+34+i%4*165,y+i//4*20)],c,5,0); s.t(x+42+i%4*165,y+5+i//4*20,n,12)
    def save(s,fn): s.t(W_-40,H_-24,f'Nutrient Dosing Machine Version 3, sheet {s.n} of 4, 22 December 2026. Design drawing, not built or certified.',12,'end',c=C['mu']); open(H+'/'+fn,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="{W_}" height="{H_}" font-family="Liberation Sans, Arial, sans-serif"><rect width="{W_}" height="{H_}" fill="#fff"/>'+'\n'.join(s.o+s.top)+'</svg>'); return s.tags
# ------------------------------------------------ sheet 1: plumbing
s=S(1,'Plumbing of the machine','Water comes in at the lower left. The batch is mixed at the center, blended with plain water, checked, and sent to one crop at a time.')
s.box(150,92,1330,1010,'none','#9aa6ac',1.4,10,'8 6'); s.t(166,112,'Machine',12,c=C['mu'])
s.box(170,1040,1180,46,'#f3f6f7','#9aa6ac',1.4,6); s.t(184,1068,'Slide-out drip tray under everything wet, 100 mm deep, about 30 L',12,c=C['mu']); s.ins(1130,1063,'LS-T',19); s.t(1160,1068,'drain valve',11,c=C['mu']); s.box(1262,1054,64,20,'#fff',r=3); s.tag(1294,1069,'DV-T'); s.t(1254,1069,'hand drain valve',11,'end',c=C['mu']) if 0 else None
# stock
X=dict(A=600,B=720,C=840,E=960,D=1090,U=1290)
for k,c,n in(('A','a','stock A/8.5 L'),('B','b','stock B/8.5 L'),('C','c','stock C/8.5 L')): s.tank(X[k]-45,150,90,110,'TK-'+k,C[c],.8,n)
s.tank(X['E']-40,175,80,85,'BT-E',C['ec'],.8,'EC stock/1 L'); s.tank(X['D']-50,150,125,110,'BT-D',C['acid'],.8,'pH down, 1 N acid/4.25 L on scale WT-02'.split('/')[0]+'/4.25 L'); s.ins(X['D']+100,205,'WT-02',20); s.l([(X['D']+75,205),(X['D']+80,205)],C['sig'],1.4,0)
s.tank(X['U']-40,175,80,85,'BT-U',C['base'],.8,'pH up/1 L')
s.box(1375,175,80,85,'#fafafa','#9aa6ac',1.4,6,'5 4'); s.t(1415,214,'BT-S',13,'middle',1,C['mu']); s.t(1415,230,'spare, capped',11,'middle',c=C['mu'])
s.box(520,396,640,18,'#e9edef',sw=1.8,r=8); s.tag(1035,387,'MX-01',a='middle'); 
for k,c in(('A','a'),('B','b'),('C','c'),('E','ec'),('D','acid')):
    s.l([(X[k],260),(X[k],394)],C[c],3); s.dose(X[k],315,'DP-'+k,*((X[k]-21,320,'end') if k=='D' else ())); s.chk(X[k],362,g=90)
for k in 'ABC': s.ins(X[k]-62,240,'LT-'+k,17); s.hand(X[k],278,'HV-'+k)
# mixing tank
s.tank(300,440,170,190,'TK-M',C['conc'],.62,'mixing tank, 6 gal/on scale WT-01'); s.ins(280,650,'WT-01'); s.ins(500,470,'LSHH-M',22)
s.l([(520,405),(400,405),(400,452)],C['conc'],4)
s.l([(385,630),(385,722)],C['conc'],5); s.pump(385,745,'P-01','batch pump',lx=385); s.l([(405,745),(608,745)],C['conc'],5)
s.add(f'<circle cx="615" cy="745" r="6" fill="{C["conc"]}"/>'); s.tag(615,770,'CT')
s.l([(615,745),(615,600),(1185,600),(1185,405),(1160,405)],C['conc'],4); s.valve(1000,600,'RV-01',note='mixing loop'); 
s.box(520,535,75,46,'#fdf3ea'); s.tag(557,563,'FC-01'); s.l([(615,640),(615,558),(596,558)],C['conc'],3); s.l([(520,558),(472,558)],C['conc'],3)
s.l([(615,558),(615,600)],C['conc'],3,0)
s.ins(530,515,'AT-01A',19); s.ins(572,515,'AT-01B',19); s.ins(614,515,'AT-02',19)
# concentrate out
s.l([(615,745),(985,745)],C['conc'],5); s.ins(690,745,'FT-02'); s.valve(775,745,'CV-01'); s.chk(850,745,'CK-C')
# water in
s.l([(30,900),(395,900),(395,868)],C['water'],5,0); s.l([(395,900),(395,850),(445,850),(445,872)],C['water'],5); s.t(30,868,'House tap',13,b=1); s.box(34,889,26,22,'#fff'); s.l([(47,911),(47,921)],C['water'],2); s.tag(47,936,'BF-1'); s.valve(105,900,'SV-S',note='at the tap'); s.box(162,890,24,20,'#e9edef'); s.tag(174,930,'BH-02'); s.add(f'<path d="M205 890h26l-6 20h-14z" fill="#fff" stroke="{C["ink"]}" stroke-width="1.8"/>'); s.tag(218,930,'ST-01'); s.valve(280,900,'IV-01'); s.ins(340,900,'FT-01')
s.tank(420,890,130,100,'TK-W',C['water'],.72,'water tank, 3.7 L'); s.t(456,868,'air gap',11,c=C['mu']); s.ins(405,960,'LT-W',18); s.l([(440,990),(440,1025),(345,1025)],C['water'],2.5); s.t(338,1029,'overflow hose',11,'end',c=C['mu'])
s.l([(550,960),(596,960)],C['water'],5); s.pump(618,960,'P-02','water pump'); s.l([(638,960),(985,960),(985,745)],C['water'],5,0)
s.add(f'<circle cx="660" cy="960" r="6" fill="{C["water"]}"/>')
s.l([(660,960),(660,810),(255,810),(255,425),(345,425),(345,452)],C['water'],4,hop=((385,810),) if 0 else ()); s.valve(255,700,'FV-01',1,lx=172,ly=698); s.t(172,712,'cut by K-6,',11,c=C['mu']); s.t(172,724,'LSHH-M',11,c=C['mu']); s.t(300,418,'rinse ball',11,c=C['mu'])
s.ins(730,960,'FT-03'); s.add(f'<circle cx="790" cy="960" r="6" fill="{C["water"]}"/>'); s.l([(790,960),(790,1012),(1000,1012)],C['water'],4); s.valve(850,1012,'WV-01',lx=850,ly=1034); s.chk(910,1012,'VB-W'); s.chk(960,1012,'CV-W'); s.t(1006,1016,'Water wand, 1.5 m hose, plain water only',12,b=1)
# fine acid and pH up
s.l([(X['D']+45,260),(X['D']+45,362),(1225,362),(1225,650),(915,650),(915,952)],C['acid'],2.5,hop=((1185,350),)[:0]+((915,745),)); s.dose(X['D']+45,315,'DP-F'); s.t(X['D']+66,334,'fine acid,',11,c=C['mu']); s.t(X['D']+66,347,'3 mL/min at most',11,c=C['mu'],bg=0)
s.l([(X['U'],260),(X['U'],675),(950,675),(950,952)],C['base'],2.5,hop=((950,745),)); s.dose(X['U'],315,'DP-U'); s.t(X['U']+21,334,'pH up',11,c=C['mu'])
s.l([(900,745),(935,745)],C['conc'],5,0) if 0 else None
s.chk(915,900,g=90); s.chk(950,900,g=90); s.t(907,942,'J-F',12,'end',1); s.t(958,942,'J-U',12,'start',1); s.tags|={'J-F','J-U'}; s.t(880,870,'never both:',11,'end',c=C['mu']); s.t(880,884,'changeover relay K3',11,'end',c=C['mu'])
# mixer, check, delivery
s.l([(985,745),(1375,745)],C['fin'],5,0); s.box(1005,731,100,28,'#eaf5ed'); s.add('<path d="M1012 745l12 -9 12 18 12 -18 12 18 12 -18 12 18 12 -9" fill="none" stroke="#1c2529" stroke-width="1.6"/>'); s.tag(1055,778,'MX-03'); s.t(1055,793,'static mixer',11,'middle',c=C['mu'])
s.box(1140,722,100,46,'#eaf5ed'); s.tag(1190,750,'OC-01'); s.ins(1165,797,'AT-03'); s.ins(1215,797,'AT-04'); s.t(1190,834,'outlet check: stops at pH 5.0',11,'middle',c=C['mu']); s.t(1190,848,'or 10% too strong',11,'middle',c=C['mu'])
s.valve(1300,745,'SV-01',note='every delivery')
s.box(1366,440,18,600,'#e9edef',sw=1.8,r=8); s.tag(1375,428,'MF-01'); s.ins(1340,470,'PT-01',19)
CR=['Leafy greens','Herbs','Tomato','Pepper','Cucumber','Strawberry','Spare','Spare']
for i in range(9):
    y=490+i*62; last=i==8; s.l([(1384,y),(1500,y)],C['rej'] if last else C['fin'],4); s.valve(1425,y,'ZV-%d'%(i+1)); s.t(1508,y+5,'Drain hose' if last else f'Zone {i+1}: {CR[i]}',13,b=1)
# air
for x,y,v,p in((190,500,'AP-01',[(210,500),(320,500),(320,600)]),(520,165,'AP-03',None),(720,118,'AP-02',None)):
    s.pump(x,y,v,r=14,lx=x if v=='AP-01' else x-20,ly=y+30 if v=='AP-01' else y+5,a='middle' if v=='AP-01' else 'end')
s.l([(204,500),(316,500),(316,600)],C['air'],2,d='6 4',hop=((255,500),)); s.l([(534,165),(566,165),(566,240)],C['air'],2,d='6 4'); s.l([(734,118),(752,118),(752,240)],C['air'],2,d='6 4'); s.l([(752,118),(872,118),(872,240)],C['air'],2,d='6 4'); s.t(884,122,'air after each refill: 15 min, then 5 min rest',11,c=C['mu'])
s.key(40,1128,[(C['water'],'plain water'),(C['conc'],'batch, 3 x strength'),(C['fin'],'finished solution'),(C['acid'],'acid'),(C['base'],'pH up'),(C['ec'],'EC stock'),(C['air'],'air'),(C['rej'],'to drain')]); s.t(720,1132,'All valves are closed without power. Triangles with a bar let liquid through one way only.',12,c=C['mu']); s.t(720,1150,'The blue circles are sensors. Line sizes are in tube_list.csv.',12,c=C['mu'])
T1=s.save('sheet1_plumbing.svg')
# ------------------------------------------------ sheet 2: power and safety
s=S(2,'Power and safety wiring','One regulated 24 V rail feeds everything. The emergency stop, the watchdog and the outlet check cut power by hardware, not by software.')
def blk(x,y,w,h,v,n='',f='#fff'): s.box(x,y,w,h,f); s.tag(x+w/2,y+20,v); [s.t(x+w/2,y+36+14*i,q,11,'middle',c=C['mu']) for i,q in enumerate(n.split('/')) if q]
P=C['pw']
blk(40,120,150,70,'BAT-1','24 V LiFePO4 battery,/22 to 29.2 V, or solar'); blk(40,215,150,70,'PS-01','sealed supply, 480 W,/instead of a battery')
s.l([(190,155),(230,155)],P,4,0); s.l([(190,250),(210,250),(210,155)],P,4,0,d='7 5'); blk(230,130,90,56,'F0','30 A, within/300 mm of BAT-1'.replace('300 mm of BAT-1','300 mm')); s.l([(320,155),(340,155)],P,4); blk(340,130,92,56,'QS-1','lockable/switch'); s.l([(432,155),(446,155)],P,4,0); blk(446,130,70,56,'CB-1','breaker/20 A'); s.l([(516,155),(530,155)],P,4,0); blk(530,130,130,56,'SP-1','cuts off if reversed,/under 20 or over 32 V'); s.l([(660,155),(690,155)],P,4); blk(690,120,170,76,'PS-02','24 V converter, 480 W/16.8 to 33.6 V in/24 V out, always steady','#fff6e5')
s.l([(665,155),(665,222)],C['sig'],1.8); s.t(673,238,'battery voltage to U5',11,'middle',c=C['sig'])
s.l([(860,155),(930,155)],P,5,0); s.t(880,142,'24 V',12,b=1,c=P); s.l([(930,155),(930,440)],P,6,0); s.t(918,140,'Bus 1, always on',13,'end',1) if 0 else None
def row(y,b,x0,c=P):
    f,bus,a,w,L,W,l=b; s.l([(x0,y),(x0+60,y)],c,3,0); s.box(x0+60,y-13,92,26); s.tag(x0+80,y+5,f); s.t(x0+100,y+5,f'{a} A',13); s.l([(x0+152,y),(x0+235,y)],c,3); s.t(x0+160,y-6,f'{w} AWG',11,c=C['mu']); s.box(x0+235,y-17,W_-40-x0-235,34,'#f7f9fa'); s.t(x0+247,y+5,l+f', {W} W at most',12.5 if len(l)<60 else 11.4 if len(l)<82 else 10.2)
B1=[b for b in BR if b[1]=='always on']; B2=[b for b in BR if b[1]=='after K1 and K2']; B3=[b for b in BR if 'K4' in b[1]]
s.t(950,172,'Bus 1: always on. Left group of block F-1',13,b=1); 
for i,b in enumerate(B1): row(205+i*52,b,930)
s.l([(930,440),(700,440),(700,500)],P,5,0)
def cont(x,y,v,n): s.box(x-34,y,68,46,'#fff'); s.add(f'<path d="M{x} {y+4}v12m0 14v12M{x} {y+30}l-14 -14" stroke="{C["ink"]}" stroke-width="2.4" fill="none"/>'); s.tag(x+42,y+22,v,a='start'); s.t(x+42,y+37,n,11,c=C['mu'])
cont(700,500,'K1','contactor, driven by SR-1'); s.l([(700,546),(700,570)],P,5,0); cont(700,570,'K2','contactor, driven by SR-1'); s.l([(700,616),(700,650),(930,650),(930,980)],P,6,0)
s.t(950,665,'Bus 2: machine power, gone after an emergency stop. Right group of block F-1',13,b=1)
for i,b in enumerate(B2): row(695+i*48,b,930)
s.l([(930,980),(930,1000)],P,5,0); s.l([(930,1000),(700,1000),(700,1020)],P,5,0); cont(700,1020,'K4','outlet check OS-1'); s.l([(700,1066),(700,1090),(930,1090)],P,5,0); s.t(950,1062,'Bus 3: liquid may leave. Own holder F-10',13,b=1); row(1090,B3[0],930)
for y_,q in((262,'Main wires, for an electrician to confirm: M1 to M4, from F0 to Bus 1, 10 AWG.'),(278,'M5, through K1 and K2 to Bus 2, 12 AWG. M6, through K4 to F10, 14 AWG.'),(294,'Block F-1 has two separate + studs: left Bus 1, right Bus 2. F10 sits in its own holder.')): s.t(230,y_,q,11.4,c=C['mu'])
# safety chain
s.box(40,330,560,760,'#fbfcfd','#9aa6ac',1.4,8); s.t(56,356,'Safety chain',15,b=1)
blk(60,380,200,76,'S0','emergency stop, two separate/closed contacts'); s.l([(260,404),(350,404)],C['ink'],2); s.l([(260,430),(350,430)],C['ink'],2); s.t(268,398,'channel 1',11,c=C['mu']); s.t(268,446,'channel 2',11,c=C['mu'])
blk(350,375,230,120,'SR-1','safety relay with two channels/drives K1 and K2/starts only after S1 is pressed/and both contacts are seen open','#fdeeee')
s.l([(580,520),(630,520)],P,2.5,0) if 0 else None; s.l([(465,495),(465,593),(664,593)],C['ink'],2,d='5 4'); s.l([(465,523),(664,523)],C['ink'],2,d='5 4')
blk(60,490,200,62,'S1','reset button, watched for/a stuck contact'); s.l([(260,515),(380,515),(380,497)],C['ink'],2)
blk(60,590,200,93,'WD-1','two watchdogs, one for each/channel: they open if the/pulse stops for 0.9 s, and/then light the red lamp H1'); s.l([(260,636),(420,636),(420,497)],C['ink'],2); 
blk(60,715,200,62,'Controller','pulse from output Q24'); s.l([(160,715),(160,684)],C['sig'],2)
s.box(60,815,520,120,'#fff'); s.t(74,836,'High switches LSHH-M in the mixing tank',13,b=1); s.t(74,856,'Switch 1, closed while dry, holds relay K-6. The contact of K-6 feeds valve FV-01, so an',12); s.t(74,872,'overfull tank stops its own filling. Switch 2 tells the controller (I4).',12); s.tags|={'LSHH-M','FV-01'}
for x,v in((100,'F8'),(230,'Q3'),(360,'K-6'),(500,'FV-01')): s.box(x-32,890,64,28,'#f7f9fa'); s.t(x,909,v,12,'middle',1)
for a,b in((132,198),(262,328),(392,468)): s.l([(a,904),(b,904)],P,2.5)
s.box(60,950,520,126,'#fff'); s.t(74,971,'Changeover relay K3: acid and pH up can never have power together',13,b=1); s.t(74,992,'Pole 1, from F10 after K4:  resting = fine acid DP-F     switched = pH up DP-U',12); s.t(74,1010,'Pole 2, from F11 after K2:  resting = acid DP-D            switched = nothing',12); s.t(74,1032,'The controller\'s output Q25 switches K3. If that output fails, pH up has no power,',12); s.t(74,1048,'and the outlet check then stops the delivery.',12); s.tags|={'K3','DP-F','DP-U','DP-D'}
blk(470,1010,0,0,'') if 0 else None
s.box(610,900,130,60,'#fdeeee') if 0 else None
blk(480,700,100,0,'') if 0 else None
blk(330,680,250,97,'OS-1','safety board, own processor and fuse/K4 opens below pH 5.0 or above the/strength limit for 1.5 s/K5 opens on a wet tray or too much water','#fdeeee'); s.l([(580,740),(640,740),(640,1043),(664,1043)],C['ink'],2,d='5 4')
s.box(950,400,690,224,'#fbfcfd','#9aa6ac',1.4,8); s.t(966,424,'Water stop K5: a limit on house water that the controller cannot pass',13,b=1)
s.t(966,444,'Opens when the tray is wet or its cable is cut, after 90 L with no pause, or after 30 minutes. A normal refill is 17 L in 2 minutes,',11.4); s.t(966,460,'at most 72 L in 18 minutes with a very slow tap. OS-1 reads the meter FT-01 and the tray sensor LS-T itself.',11.4)
for y0,q,v in((474,'Q1','SV-S'),(508,'Q2','IV-01')):
    for x,n in((1010,'F8'),(1140,q),(1270,'K5'),(1400,v)): s.box(x-32,y0,64,26,'#f7f9fa'); s.t(x,y0+18,n,12,'middle',1); s.tags.add(n)
    for a in(1042,1172,1302): s.l([(a,y0+13),(a+66,y0+13)],P,2.5)
s.t(966,560,'Dosing pumps, on board SB-1',13,b=1); s.t(966,580,'One chip chooses one of the seven drivers, so two pumps can never run together. A timer made of parts, not program,',11.4); s.t(966,596,'stops DP-A, DP-B, DP-C, DP-D and DP-E after about 190 s. The longest real dose is 96 s. DP-U and DP-F run slowly for',11.4); s.t(966,612,'the whole delivery, 3 mL/min at most, so the outlet check guards them instead.',11.4)
s.t(40,1120,'Every 24 V branch is fused on the positive side. All coils and motors have a diode or clamp. Returns are not switched. Wire sizes and voltage drops are in wire_list.csv.',12,c=C['mu']); s.t(40,1138,'House voltage only up to PS-01: wall plug with ground-fault protection, cord, entry box XB-1. Everything after it stays below 35 V DC. The earth wire goes from XB-1 to one earth point with frame, tray and deck. A qualified person must review this.',11.4,c=C['mu'])
T2=s.save('sheet2_power_safety.svg')
# ------------------------------------------------ sheet 3: signals
s=S(3,'Controller connections','Every signal in the controller code has one terminal here. The names on the right are the names in the code.')
def table(x,y,w,ttl,rows,cols=(48,86)):
    s.box(x,y,w,28,'#e6eef4',C['sig'],1.2,3); s.t(x+10,y+19,ttl,13,b=1)
    for i,r in enumerate(rows):
        yy=y+28+i*24; s.box(x,yy,w,24,'#fff' if i%2 else '#f8fafb','#c9d2d7',.8,0); s.t(x+10,yy+17,r[1],12.5,b=1,c=C['sig']); s.t(x+cols[0],yy+17,r[2],12.5,b=1); s.t(x+cols[0]+cols[1],yy+17,r[3],12); s.t(x+w-8,yy+17,r[0],10.5,'end',c=C['mu']); [s.tags.add(q.strip()) for q in r[2].split(',')]
    return y+28+len(rows)*24
Q=[r for r in OUT if r[1][0]=='Q']; R=[r for r in OUT if r[1][0]!='Q']
y=table(40,100,520,'Switched 24 V outputs, 25 of 36',Q); s.t(40,y+22,'Prototype: bought controller with four output modules. Production: own board PLC-1.',12,c=C['mu']); y=table(40,y+44,520,'Safety board OS-1, reads and switches by itself',[[a[3],a[0],a[1],a[2]] for a in SAFE]); s.t(40,y+20,'Prototype: a second bought controller, and a bought watchdog relay with two contacts for WD-1.',12,c=C['mu'])
y=table(580,100,520,'Pumps and lights on board SB-1, and a self-test',R,(48,70)); y=table(580,y+24,520,'Digital inputs, 24 V',[r for r in INP if r[1][0]=='I'],(48,70)); y=table(580,y+24,520,'Analog inputs',[r for r in INP if r[1][0]=='U'],(48,82))
y=table(1120,100,520,'Data lines, RS-485',[r for r in INP if r[1][0]=='B'],(48,140))
s.t(1120,y+22,'B1 boards SB-1, WB-1 and four level strips. B2 probes, isolated. B3 crop-zone kits.',12,c=C['mu']); s.t(1120,y+38,'Each line has a 120 ohm resistor at both ends and its own shielded pair.',12,c=C['mu'])
y+=62
def b3(x,y,w,h,v,n,f='#fff'): s.box(x,y,w,h,f); s.tag(x+w/2,y+20,v); [s.t(x+w/2,y+36+14*i,q,11,'middle',c=C['mu']) for i,q in enumerate(n.split('/')) if q]
b3(1290,y+110,180,90,'PLC-1','controller, runs/ndm3_core.h/works with no screen','#eef5fb'); b3(1120,y,150,74,'HMI-1','touchscreen: may ask,/never bypass'); b3(1490,y,150,74,'SB-1','pump and light board/A1, A2, S1 to S8'); b3(1120,y+240,150,74,'OS-1','safety board: gets only/the limit and the pulse','#fdeeee'); b3(1490,y+240,150,74,'X20','to six crop-zone kits')
for p,n,tx,ty in(([(1270,y+37),(1330,y+37),(1330,y+108)],'Ethernet',1278,y+30),([(1430,y+108),(1430,y+37),(1488,y+37)],'B1',1436,y+30),([(1330,y+202),(1330,y+277),(1272,y+277)],'link by light, I9',1276,y+296),([(1430,y+202),(1430,y+277),(1488,y+277)],'B3',1440,y+296)): s.l(p,C['sig'],2.4); s.t(tx,ty,n,11,c=C['mu'])
s.t(1120,y+345,'A broken wire is safe: the leak loop, the high switch and the emergency stop',12); s.t(1120,y+361,'are closed circuits, 4 to 20 mA and data lines are checked for silence,',12); s.t(1120,y+377,'and a probe out of range stops delivery.',12); s.t(1120,y+401,'The three flow meters need inputs that count pulses by interrupt.',12); s.t(1120,y+417,'Q24 must be solid state, because it switches four times a second.',12); s.t(1120,y+441,'The circuit of every own board is in electronics/. Its program is in controls/boards/.',12)
T3=s.save('sheet3_signals.svg')
# ------------------------------------------------ sheet 4: crop-zone kit
s=S(4,'Crop-zone kit, plumbing and wiring','One of these stands at each crop. Tanks: 55 gal drum for lettuce and pepper, two joined for tomato and strawberry, 30 gal drum for herbs and cucumber.')
s.t(60,130,'Plumbing',17,b=1); s.t(960,130,'Wiring',17,b=1); s.l([(920,110),(920,1080)],'#c9d2d7',1.5,0)
s.tank(300,330,330,520,'Crop tank',C['fin'],.78,'black drum, locked lid')
s.l([(60,240),(420,240),(420,296)],C['fin'],5); s.t(60,204,'From the machine\'s zone outlet, 15 m hose',12,b=1); s.ins(200,240,'FT-K'); s.valve(300,240,'FLV-K',note='float valve, shuts when full',lx=300,ly=266); s.box(395,296,50,18,'#e9edef'); s.t(456,303,'fill head, 25 mm',11,c=C['mu']); s.t(456,317,'above the overflow',11,c=C['mu'])
s.l([(630,435),(720,435),(720,900)],C['rej'],4); s.t(732,440,'overflow, 38 mm with trap',12); s.t(732,456,'to a safe drain',11,c=C['mu'])
s.pump(460,810,'IP-K',lx=490,ly=808,a='start'); s.t(490,824,'watering, 18 W',11,c=C['mu']); s.l([(460,790),(460,700),(590,700),(590,200),(700,200)],C['fin'],4); s.t(708,205,'to drippers, returns to the tank',12,b=1); s.chk(590,262,'',-90); s.t(604,266,'check valve',11,c=C['mu'])
s.pump(190,520,'AP-K','air, on the lid side',r=15); s.l([(190,505),(190,300),(345,300),(345,800)],C['air'],2,d='6 4',arrow=1); s.t(338,804,'air',11,'end',c=C['mu']); s.chk(250,300)
s.l([(380,360),(380,825)],C['sig'],2.5,0); s.t(352,376,'dip tube',11,'end',c=C['mu']) if 0 else None; s.ins(380,345,'LT-K',19); s.l([(560,360),(560,640)],C['ink'],3,0); s.l([(530,360),(530,640)],C['ink'],3,0); s.ins(530,660,'AT-Kp',19); s.ins(570,660,'AT-Ke',19); s.t(408,366,'level by a dip tube',11,c=C['mu']); s.t(520,632,'pH, EC, temp.',11,'end',c=C['mu'])
s.box(270,900,390,16,'#f3f6f7','#9aa6ac'); s.t(465,935,'floor',11,'middle',c=C['mu']); s.ins(240,905,'LS-K',19); s.t(170,940,'floor leak sensor',11,c=C['mu'],a='middle')
s.l([(465,850),(465,898)],'#9aa6ac',0.01,0)
def b4(x,y,w,h,v,n,f='#fff'): s.box(x,y,w,h,f); s.tag(x+w/2,y+20,v); [s.t(x+w/2,y+36+14*i,q,11,'middle',c=C['mu']) for i,q in enumerate(n.split('/')) if q]
b4(960,170,170,86,'X20','socket on the machine/24 V steady, fuse F3 4 A/stays on after a stop'); s.l([(1130,200),(1290,200)],C['pw'],4); s.l([(1130,228),(1290,228)],C['sig'],3); s.t(1140,192,'24 V and return, 18 AWG',11,c=C['mu']); s.t(1140,246,'shielded pair, RS-485 B3',11,c=C['mu'])
b4(1290,160,190,100,'JB-K','plug box at each crop;/the cable goes on to the/next kit; last one ends/with 120 ohm'); s.l([(1480,210),(1600,210)],C['pw'],4); s.t(1490,200,'to the next kit',11,c=C['mu'])
s.l([(1385,260),(1385,330)],C['pw'],4); b4(1290,330,190,120,'NB-K','kit controller in an/IP67 box, fuse 2 A,/runs zone_kit.h, keeps/watering if the link/to the machine is lost','#eef5fb')
rows=[('FT-K','flow meter','pulses in'),('LT-K','level: pressure sensor on the dip tube','0.5 to 4.5 V in'),('AT-Kp','pH probe','RS-485, isolated'),('AT-Ke','EC and temperature probe','RS-485, isolated'),('LS-K','floor leak sensor','closed loop; a cut wire counts as wet'),('IP-K','watering pump, 18 W','switched 24 V, motor current watched'),('AP-K','air pump, 4.5 W','switched 24 V')]
s.l([(1385,450),(1385,480),(990,480),(990,520+6*62)],C['sig'],2.5,0)
for i,(a,b,c) in enumerate(rows): yy=520+i*62; s.l([(990,yy),(1040,yy)],C['sig'],2.5); s.box(1040,yy-20,600,40,'#f7f9fa'); s.tag(1052,yy+5,a,a='start'); s.t(1120,yy+5,b,12.5); s.t(1628,yy+5,c,12,'end',c=C['mu'])
s.t(960,985,'The kits stop their pumps and air while the machine is delivering to them.',12); s.t(960,1002,'After an emergency stop the kits keep watering, because they can only move solution',12); s.t(960,1019,'that is already in the crop tank.',12); s.t(960,1043,'The machine checks each delivery twice: with FT-K while it flows, and with LT-K afterwards.',12)
T4=s.save('sheet4_crop_kit.svg')
want={x for t in TUBES for x in t[:2]}-{'House tap','Air gap','Overflow hose','Wand','Drain hose'}-{'Outlet %d'%i for i in range(1,9)}; print('sheet 1 lacks:',sorted((want|{r[2] for r in INP if r[2] in('FT-01','FT-02','FT-03','PT-01','WT-01','WT-02','LS-T','LT-W','AT-01A','AT-01B','AT-02')}|{'AT-03','AT-04','AP-01','AP-02','AP-03'})-T1)); print('sheet 2 lacks:',sorted({b[0] for b in BR}-T2)); print('sheet 3 lacks:',sorted({q.strip() for r in OUT+INP+[['',a[0],a[1]] for a in SAFE] for q in r[2].split(',')}-T3))
import csv
csv.writer(open(H+'/tube_list.csv','w',newline='')).writerows([['from','to','line','inside_diameter_mm','carries']]+TUBES+[[a,b,'air','4','air'] for a,b in AIR])
RM={10:.0033,12:.0052,14:.0083}; R={16:.0132,18:.021,20:.0333}; csv.writer(open(H+'/wire_list.csv','w',newline='')).writerows([['branch','bus','fuse_A','wire_AWG','one_way_length_m','peak_W','voltage_drop_V','loads']]+[[f,b,a,w,L,W,round(2*L*R[w]*W/24,2),l] for f,b,a,w,L,W,l in BR]+[[n,'main wire before the fuses',by,w,L,W,round((1+k)*L*RM[w]*W/24,2),p+': '+to+'. ELECTRICIAN TO CONFIRM'] for n,p,by,lim,w,L,k,W,to in MAIN])
csv.writer(open(H+'/signal_list.csv','w',newline='')).writerows([['terminal','direction','tag','what','name_in_code']]+[[r[1],'out',r[2],r[3],r[0]] for r in OUT]+[[r[1],'in',r[2],r[3],r[0]] for r in INP]+[[r[0]+' on OS-1','out' if r[1][0]=='K' or r[1]=='WD-1' else 'in',r[1],r[2],r[3]] for r in SAFE])
