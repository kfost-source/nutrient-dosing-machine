"""Puts the labels on the crop-kit picture. usage: python3 zone_kit_labels.py RENDER.png OUT.png"""
import sys,glob
from PIL import Image,ImageDraw,ImageFont
F=[f for f in glob.glob('/usr/share/fonts/truetype/**/*.ttf',recursive=True) if 'LiberationSans-Regular' in f or f.endswith('DejaVuSans.ttf')]; F=sorted(F,key=lambda f:'Liberation' not in f)[0]
f=ImageFont.truetype(F,25); ink=(24,28,34); hot=(200,72,10); im=Image.open(sys.argv[1]).convert('RGB'); d=ImageDraw.Draw(im)
def call(t,at,p,side='L'):
    L=t.split('\n'); w=max(d.textlength(l,font=f) for l in L); y=at[1]+14*len(L); x=at[0]+w+8 if side=='L' else at[0]-8
    d.line([(x,y),p],fill=hot,width=3); d.ellipse([p[0]-7,p[1]-7,p[0]+7,p[1]+7],fill=hot)
    for i,l in enumerate(L): d.text((at[0],at[1]+27*i),l,font=f,fill=ink)
call('Air pump',(560,60),(765,152)); call('Flow meter and float valve',(60,90),(757,195)); call('Spout ends in air, so\nnothing can siphon back',(60,190),(742,254)); call('pH probe',(60,390),(622,410)); call('EC and temperature probe',(60,500),(664,500)); call('Level tube: air pressure\nshows the depth',(60,620),(702,650)); call('Watering pump',(60,1040),(765,1035)); call('Floor leak sensor',(560,1150),(925,1135))
call('Kit controller',(1010,40),(880,185),'R'); call('Lid ring and plate open only\nwith a special key',(1180,190),(1016,212),'R'); call('Overflow to a drain',(1180,360),(1035,375),'R'); call('To the plants',(1180,700),(975,775),'R'); call('Air stone',(1180,830),(835,915),'R'); call('Hose from the machine',(1180,1000),(940,950),'R')
im.save(sys.argv[2])
