"""Draws every printed label and the touchscreen image (PIL) into tex/."""
from PIL import Image,ImageDraw,ImageFont
import os,glob,subprocess
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
fl=subprocess.run(['fc-list',':','file'],capture_output=True,text=True).stdout.replace(':','').split('\n')
def pick(*k): 
    for a in k:
        for f in fl:
            if f.strip().endswith(a): return f.strip()
REG=pick('LiberationSans-Regular.ttf','DejaVuSans.ttf'); BLD=pick('LiberationSans-Bold.ttf','DejaVuSans-Bold.ttf')
F=lambda s,b=0:ImageFont.truetype(BLD if b else REG,int(s))
S=12
INK=(28,32,36);W=(250,250,247);GR=(46,139,87);BL=(35,95,180);OR=(224,122,30);RD=(196,30,34);YL=(242,190,18);GY=(120,125,130)
CC=dict(A=GR,B=BL,C=OR)
def T(d,xy,t,s,c=INK,b=0,a='lt'): d.text(xy,t,font=F(s,b),fill=c,anchor=a)
def L(n,w,h,bg=W,s=S): i=Image.new('RGB',(int(w*s),int(h*s)),bg); return i,ImageDraw.Draw(i)
def sv(i,n): i.save(O+'/%s.png'%n)
sub=dict(A='CALCIUM + IRON',B='SULFATE + PHOSPHATE + TRACE',C='FRUITING BOOST')
for k in 'ABC':
    i,d=L(k,110,55); w,h=i.size; d.rounded_rectangle((8,8,w-8,h-8),40,outline=CC[k],width=12); d.rectangle((14,60,380,h-60),fill=CC[k]); T(d,(197,h/2),k,430,W,1,'mm')
    T(d,(430,80),'NUTRIENT '+k,112,INK,1); T(d,(430,215),sub[k],50,CC[k],1); T(d,(430,300),'200x stock solution',58); T(d,(430,375),'Fill to 2.0 gal (7.6 L). Rinse funnel.',46); T(d,(430,445),'Never mix A with B.' if k!='C' else 'Use only the C keyed funnel.',52,RD,1); T(d,(430,540),'TK-'+k,50,GY,1); sv(i,'tank_'+k)
    i,d=L(k,50,50); w,h=i.size; d.rectangle((0,0,w,h),fill=CC[k]); T(d,(w/2,h*.40),k,360,W,1,'mm'); T(d,(w/2,h*.80),'DP-'+k,95,W,1,'mm'); sv(i,'pump_'+k)
B=dict(ph_down=('pH DOWN','ACID',RD,'BT-D'),ec_trim=('EC TRIM','NUTRIENT TRIM',(190,140,0),'BT-E'),spare=('SPARE','NOT ASSIGNED',GY,'BT-S'),ph_up=('pH UP','BASE',BL,'BT-U'))
for k,(a,b,c,t) in B.items():
    i,d=L(k,88,90); w,h=i.size; d.rectangle((0,0,w,250),fill=c); T(d,(w/2,130),a,170,W,1,'mm'); T(d,(w/2,335),b,92,c,1,'mm'); T(d,(w/2,455),'1.0 L sealed cartridge',58,INK,0,'mm')
    msg={'ph_down':['Corrosive. Wear gloves + goggles.','Do not mix with pH UP.'],'ph_up':['Corrosive. Wear gloves + goggles.','Do not mix with pH DOWN.'],'ec_trim':['Dilute nutrient for EC trim.','EC is lowered with water.'],'spare':['Do not fill with acid or base.','Assign in Settings first.']}[k]
    for q,m in enumerate(msg): T(d,(w/2,570+q*75),m,54,INK,1 if q else 0,'mm')
    if k in('ph_down','ph_up'):
        x,y=w/2,820; r=92; d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],outline=RD,fill=W,width=14); T(d,(x,y),'!',120,INK,1,'mm')
    T(d,(w/2,h-80),t,70,GY,1,'mm'); d.rectangle((0,h-30,w,h),fill=c); sv(i,'bottle_'+k)
    i,d=L(k,28,56); w,h=i.size; d.rectangle((0,0,w,h),fill=c); j=Image.new('RGB',(h,w),c); e=ImageDraw.Draw(j); T(e,(h/2,w*.42),a,118,W,1,'mm'); T(e,(h/2,w*.78),t,62,W,0,'mm'); sv(j.rotate(90,expand=True),'deck_'+k)
Z=['Leafy greens','Herbs','Tomato','Pepper','Cucumber','Strawberry','Spare','Spare']
for n,z in enumerate(Z,1):
    i,d=L(n,68,24); w,h=i.size; c=GR if z!='Spare' else GY; d.rectangle((0,0,h-10,h),fill=c); T(d,((h-10)/2,h/2),str(n),215,W,1,'mm'); T(d,(h+22,55),z,86 if len(z)<11 else 76,INK,1); T(d,(h+22,170),'ZV-0%d   1/2 in'%n,58,GY); sv(i,'zone_%d'%n)
i,d=L('d',68,24); w,h=i.size; d.rectangle((0,0,h-10,h),fill=RD); T(d,((h-10)/2,h/2),'D',215,W,1,'mm'); T(d,(h+22,55),'Drain',86,INK,1); T(d,(h+22,170),'DV-01   1/2 in',58,GY); sv(i,'zone_drain')
i,d=L('zh',440,24,s=8); w,h=i.size; d.rectangle((0,0,w,h),fill=INK); T(d,(50,h/2),'CROP ZONE OUTLETS',96,W,1,'lm'); T(d,(w-50,h/2),'strong nutrient solution, not drinking water',74,(210,214,216),0,'rm'); sv(i,'zone_header')
i,d=L('np',190,70); w,h=i.size; d.rounded_rectangle((8,8,w-8,h-8),30,outline=INK,width=8); T(d,(60,50),'PR-02',190,INK,1); T(d,(60,255),'NUTRIENT DOSING MACHINE',112,GR,1); T(d,(60,420),'24 VDC   10 A max   control + pumps',72); T(d,(60,520),'Design: Kurt J. Foster    Open hardware, MIT license',66); T(d,(60,620),'PROTOTYPE DESIGN. Not certified.   S/N 0000',66,RD,1); 
for q in range(3): d.ellipse((w-440+q*120,70,w-340+q*120,170),fill=(GR,BL,OR)[q]); T(d,(w-390+q*120,120),'ABC'[q],72,W,1,'mm')
sv(i,'nameplate'); 
i2,d=L('rp',150,90); w,h=i2.size; d.rounded_rectangle((8,8,w-8,h-8),30,outline=INK,width=8)
for q,(t,s,b) in enumerate([('PR-02 Nutrient Dosing Machine',100,1),('Water in 3/4 in GHT, 20 to 80 psi',74,0),('Dry mass 106 kg    Full 156 kg',74,0),('Lift with two people at the eyes only',74,0),('Drain tanks before moving over steps',74,0),('Tag list and manuals: open repository',74,0)]): T(d,(60,60+q*165),t,s,INK,b)
sv(i2,'rear_plate')
i,d=L('hz',90,70); w,h=i.size; d.rectangle((0,0,w,h),fill=YL); d.polygon([(w*.18,90),(40,390),(w*.32,390)],outline=INK,width=22); T(d,(w*.18,290),'!',200,INK,1,'mm'); T(d,(w*.37,90),'CAUTION',135,INK,1); T(d,(w*.37,250),'Corrosive liquids',80); T(d,(w*.37,340),'Moving rotors',80); T(d,(50,470),'Press E-STOP before',95,INK,1); T(d,(50,580),'opening the wet bay.',95,INK,1); T(d,(50,710),'Disconnect 24 V to service.',74); sv(i,'hazard')
for n,wd,ht,t,bg,fg,s in [('reset',44,14,'RESET',INK,W,100),('estop',90,12,'EMERGENCY STOP',RD,W,96),('lamp_PWR',44,14,'POWER',INK,W,96),('lamp_WARN',44,14,'WARNING',INK,W,92),('lamp_ALARM',44,14,'ALARM',INK,W,96),('inlet',70,20,'WATER IN',BL,W,130)]:
    i,d=L(n,wd,ht,bg); T(d,(i.size[0]/2,i.size[1]/2),t,s,fg,1,'mm'); sv(i,n)
i,d=L('br',300,20,(20,21,23)); T(d,(i.size[0]/2,i.size[1]/2),'PR-02   NUTRIENT DOSING MACHINE',150,(238,240,238),1,'mm'); sv(i,'brand')
i,d=L('ad',55,130,(16,16,17)); j=Image.new('RGB',(i.size[1],i.size[0]),(16,16,17)); e=ImageDraw.Draw(j)
for q,(t,s) in enumerate([('AC ADAPTER 24 V 9.2 A',96),('Input 100-240 VAC',70),('GST220A24',70),('Optional: battery or solar 24 V also accepted',56)]): T(e,(60,70+q*140),t,s,(200,200,200),q==0)
sv(j.rotate(90,expand=True),'adapter')
FA=dict(opta=('OPTA','PLC-1',(0,129,132)),d1608=('D1608S','16 IN / 8 SSR',(0,129,132)),a0602=('A0602','ANALOG + PWM',(0,129,132)),sr=('SR-1','SAFETY',RD),spd=('U-1','SURGE',GY),wd=('WD-1','WATCHDOG',OR),sw=('SW-1','ETHERNET',BL),buf=('PF-1','24 V BUFFER',INK))
WD=dict(opta=66,d1608=66,a0602=66,sr=18.5,spd=14,wd=14,sw=36,buf=56)
for k,(a,b,c) in FA.items():
    w_=WD[k]; h_=42; i,d=L(k,w_,h_,(232,234,234)); w,h=i.size; d.rectangle((0,0,w,70),fill=c); s=min(110,w/len(a)*1.35); T(d,(w/2,190),a,s,INK,1,'mm'); T(d,(w/2,290),b,min(62,w/len(b)*1.5),GY,0,'mm')
    n=8 if w_>50 else 3
    for q in range(n): d.ellipse((w*(q+.6)/(n+.2)-13,390,w*(q+.6)/(n+.2)+13,416),fill=(60,200,90) if q%3!=1 else (150,160,150))
    sv(i,'face_'+k)
# ---------------------------------------------------------------- HMI
def hmi(alarm=True):
    X,Y=1920,1200; bg=(14,20,24); i=Image.new('RGB',(X,Y),bg); d=ImageDraw.Draw(i); P=(24,33,39); TX=(233,238,240); MU=(146,160,168); GG=(72,199,120); AM=(255,182,44); RR=(255,84,76)
    d.rectangle((0,0,X,96),fill=P); T(d,(36,48),'PR-02',50,TX,1,'lm'); T(d,(200,48),'Growing system overview',40,MU,0,'lm'); T(d,(X-36,48),'14:32   24.6 V   Online',40,TX,0,'rm')
    y=112
    if alarm:
        d.rounded_rectangle((24,y,X-24,y+232),18,fill=(92,22,22)); d.rounded_rectangle((24,y,44,y+232),8,fill=RR)
        d.polygon([(126,y+40),(74,y+130),(178,y+130)],fill=RR); T(d,(126,y+100),'!',64,(92,22,22),1,'mm')
        T(d,(210,y+26),'HIGH ALARM   Zone 3 Tomato: valve ZV-03 stuck closed',50,TX,1); T(d,(210,y+94),'Cause: pump pressure 3.1 bar with no flow for 5 s. Delivery stopped, other zones continue.',38,(255,214,210)); T(d,(210,y+148),'Fix: check the hose for a kink, then open the wet bay and inspect ZV-03. Press Reset to retry.',38,(255,214,210)); d.rounded_rectangle((X-330,y+22,X-54,y+88),14,fill=TX); T(d,(X-192,y+55),'Acknowledge',38,(92,22,22),1,'mm')
        y+=252
    Zs=[('1','Leafy greens',1.62,6.1,82,'OK'),('2','Herbs',1.38,5.8,76,'OK'),('3','Tomato',2.41,6.3,58,'WAIT'),('4','Pepper',1.71,5.9,88,'OK'),('5','Cucumber',1.88,5.4,69,'NEXT'),('6','Strawberry',1.95,6.0,91,'OK'),('7','Spare',None,0,0,'OFF'),('8','Spare',None,0,0,'OFF')]
    cw=(X-24*5)/4; ch=232
    for k,(n,nm,ec,ph,lv,st) in enumerate(Zs):
        x=24+(k%4)*(cw+24); yy=y+(k//4)*(ch+20); col={'OK':GG,'WAIT':RR if alarm else GG,'NEXT':AM,'OFF':(80,92,100)}[st]
        d.rounded_rectangle((x,yy,x+cw,yy+ch),16,fill=P); d.rounded_rectangle((x,yy,x+12,yy+ch),6,fill=col); T(d,(x+34,yy+22),n,54,col,1); T(d,(x+84,yy+30),nm,40,TX if st!='OFF' else MU,1)
        if ec: 
            T(d,(x+34,yy+98),'EC',30,MU); T(d,(x+34,yy+132),'%.2f'%ec,56,TX,1); T(d,(x+185,yy+98),'pH',30,MU); T(d,(x+185,yy+132),'%.1f'%ph,56,TX,1)
            d.rounded_rectangle((x+305,yy+100,x+cw-30,yy+126),10,fill=(44,56,64)); d.rounded_rectangle((x+305,yy+100,x+305+(cw-335)*lv/100,yy+126),10,fill=(66,150,226)); T(d,(x+305,yy+140),'%d%%'%lv,38,TX)
        else: T(d,(x+34,yy+120),'Outlet capped',36,MU)
    y+=2*(ch+20)+4
    h=Y-y-24; w1=1130; d.rounded_rectangle((24,y,24+w1,y+h),16,fill=P); T(d,(54,y+20),'Batch 7 of 12   Zone 5 Cucumber',40,TX,1); st=['Fill','A','B','C','EC','pH','Verify','Deliver','Flush']; cur=5
    for q,s in enumerate(st):
        x=100+q*122; yy=y+118; c=GG if q<cur else (AM if q==cur else (70,84,92)); 
        if q: d.line((x-122+26,yy,x-26,yy),fill=GG if q<=cur else (70,84,92),width=8)
        d.ellipse((x-26,yy-26,x+26,yy+26),fill=c); T(d,(x,yy+56),s,32,TX if q<=cur else MU,q==cur,'mm')
    if h>250: T(d,(54,y+h-62),'pH 6.12, target 5.40.  Dosed 1.8 of 6.0 mL limit.  EC matches prediction.',30,MU)
    x0=24+w1+24; d.rounded_rectangle((x0,y,X-24,y+h),16,fill=P); T(d,(x0+28,y+20),'Stock',40,TX,1)
    for q,(n,l,c,dd) in enumerate([('A',.72,GG,'6 d'),('B',.70,(80,150,240),'6 d'),('C',.81,(240,150,60),'9 d'),('pH-',.55,RR,'31 d'),('EC',.9,AM,'40 d'),('pH+',.93,(80,150,240),'60 d')]):
        x=x0+40+q*112; b=y+h-76; t_=y+80; d.rounded_rectangle((x,t_,x+70,b),10,fill=(44,56,64)); d.rounded_rectangle((x,b-(b-t_)*l,x+70,b),10,fill=c); T(d,(x+35,b+18),n,28,TX,1,'mm'); T(d,(x+35,b+50),dd,26,MU,0,'mm')
    return i
hmi(True).save(O+'/hmi_alarm.png'); hmi(False).save(O+'/hmi_normal.png')
