"""Draws the Overview screen of controls/hmi (same layout, colours and words) from a saved simulator state. usage: screen.py state.json out.png"""
import json,sys
from PIL import Image,ImageDraw,ImageFont
d=json.load(open(sys.argv[1])); K=2; W,H=1280,800; im=Image.new('RGB',(W*K,H*K),'#0f1a20'); g=ImageDraw.Draw(im); P='/usr/share/fonts/truetype/liberation/LiberationSans-'
F=lambda s,b=False:ImageFont.truetype(P+('Bold' if b else 'Regular')+'.ttf',int(s*K))
R=lambda x0,y0,x1,y1,c,r=8:g.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],r*K,fill=c)
def T(x,y,s,sz,c='#eef4f6',b=False,a='la'): g.text((x*K,y*K),s,font=F(sz,b),fill=c,anchor=a)
N=['Leafy greens','Herbs','Tomato','Pepper','Cucumber','Strawberry','Spare','Spare'];S=['A','B','C','pH down','EC','Spare','pH up'];CAP=[9.5,9.5,9.5,4.5,1,1,1];CO=['#58c27d','#6fb4ee','#f08c45','#ef5a50','#e5c04b','#7d8f98','#b79cf0']
ST=['Water','Acid','Air','A','B','C','Check','Blend and send','Rinse']
t=int(d['h']*60); T(12,12,'Nutrient Dosing Machine',22,b=True); T(W-12,16,'Day %d %02d:%02d   %.1f V   Machine power on'%(t//1440+1,t//60%24,t%60,d['volts']),17,'#a9bbc3',a='ra')
R(12,48,W-12,90,'#17382a'); T(26,59,'Running normally.',17,'#c9f0d6')
gw=(W-24-30)/4
for i,z in enumerate(d['zones']):
    x=12+(i%4)*(gw+10); y=100+(i//4)*146; on=z['on']; R(x,y,x+gw,y+136,'#58c27d' if on else '#48606b'); R(x,y+5,x+gw,y+136,'#1b2a32'); T(x+12,y+17,'%d  %s'%(i+1,N[i]),18,b=True,c='#eef4f6' if on else '#a9bbc3')
    if not on: T(x+12,y+46,'Outlet capped',17,'#a9bbc3'); continue
    for k,(a,b) in enumerate((('Strength (EC)','%.2f'%z['now']),('Goal','%.2f'%z['ec']),('Tank','%d %%'%z['pct']))): xx=x+12+(0,108,166)[k]; T(xx,y+46,a,14,'#a9bbc3'); T(xx,y+64,b,23,b=True)
    R(x+12,y+102,x+gw-12,y+112,'#0c1519',5); R(x+12,y+102,x+12+(gw-24)*z['pct']/100,y+112,'#6fb4ee',5)
y=402; h=310; w1=(W-24-10)*.6; R(12,y,12+w1,y+h,'#1b2a32'); R(22+w1,y,W-12,y+h,'#1b2a32')
T(24,y+14,'%.0f L for zone %d %s'%(d['final'],d['zone']+1,N[d['zone']]),18,b=True); sw=(w1-24-48)/9
for i,s in enumerate(ST):
    x=24+i*(sw+6); c=('#f0ae45','#1d1503') if i==7 else ('#1f4a34','#c9f0d6') if i<7 else ('#24363f','#a9bbc3'); R(x,y+46,x+sw,y+92,c[0],6)
    ws=s.split(' ') if len(s)>7 else [s]; ws=[ws[0],' '.join(ws[1:])] if len(ws)>1 else ws
    for k,q in enumerate(ws): T(x+sw/2,y+69+(k-(len(ws)-1)/2)*16,q,14,c[1],i==7,'mm')
T(24,y+106,'Blending with plain water and sending',17); q=(('Concentrate','%.1f L/min'%d['conc']),('Plain water','%.1f L/min'%d['water']),('pH up','%.1f mL/min'%d['base']),('Leaving now, EC','%.2f'%d['outec']),('stops above','%.2f'%d['limit']),('pH','%.1f'%d['outph'])); 
for k,(a,b) in enumerate(q): xx=24+(k%3)*230; yy=y+142+(k//3)*62; T(xx,yy,a,14,'#a9bbc3'); T(xx,yy+18,b,23,b=True)
x0=34+w1; T(x0,y+14,'Stock and filler lights',18,b=True); cw=(W-24-x0-60)/7
for i,v in enumerate(d['stock']):
    x=x0+i*(cw+10); on=d['lights'][i]; g.ellipse([(x+cw/2-10)*K,(y+50)*K,(x+cw/2+10)*K,(y+70)*K],fill='#fff6cf' if on else None,outline='#5b717b',width=2*K); R(x,y+80,x+cw,y+180,'#0c1519',5); hh=100*min(1,v/CAP[i]); 
    if v>0: R(x,y+180-hh,x+cw,y+180,CO[i],5)
    T(x+cw/2,y+196,S[i],14,a='mm'); T(x+cw/2,y+215,'capped' if i==5 else '%.1f L'%v if i<4 else '%d mL'%round(v*1000),14,'#a9bbc3',a='mm')
x=12
for i,s in enumerate(('Overview','Fill and clean','Calibrate','Recipes','Alarms')): w=F(17,True).getlength(s)/K+36; R(x,726,x+w,782,'#6fb4ee' if i==0 else '#24363f'); T(x+w/2,754,s,17,'#08131a' if i==0 else '#eef4f6',True,'mm'); x+=w+10
im.save(sys.argv[2])
