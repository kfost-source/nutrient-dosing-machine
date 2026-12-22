"""Mass, centre of gravity, tip angle, envelope, tray volume, structural hand checks -> checks.json"""
import json,math,os
R=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(R+'/parts.json'))['parts']
def cg(ps): m=sum(p['mass'] for p in ps); return m,[sum(p['mass']*p['cog'][i] for p in ps)/m for i in range(3)]
allow=dict(name='allowance',mass=6.0,cog=[450,280,450]) # wires, glands, screws, brackets not weighed
dry=[p for p in P if p['grp']!='Fluids' and p['tag']!='PS-01']+[allow]
md,cd=cg(dry); mf,cf=cg(dry+[p for p in P if p['grp']=='Fluids'])
# casters: contact point worst case = pivot - trail towards inside; polygon between contacts
piv=[(72.5,42.5),(72.5,517.5),(877.5,42.5),(877.5,517.5)]; tr=38
def tip(c):
    out={}
    out['+X']=math.degrees(math.atan((877.5-tr-c[0])/c[2])); out['-X']=math.degrees(math.atan((c[0]-72.5-tr)/c[2])); out['+Y']=math.degrees(math.atan((517.5-tr-c[1])/c[2])); out['-Y']=math.degrees(math.atan((c[1]-42.5-tr)/c[2])); return {k:round(v,1) for k,v in out.items()}
bb=[min(p['bb'][i] for p in P) for i in range(3)]+[max(p['bb'][i+3] for p in P) for i in range(3)]
g=9.81
# square tube 25 x 1.5
I=(25**4-22**4)/12; Z=I/12.5
o=dict(dry_kg=round(md,1),full_kg=round(mf,1),cg_dry=[round(x) for x in cd],cg_full=[round(x) for x in cf],tip_dry=tip(cd),tip_full=tip(cf),envelope=[round(x,1) for x in bb],size_mm=[round(bb[i+3]-bb[i],1) for i in range(3)],caster_need_kg=round(mf/3,1),caster_rated_kg=100)
o['tray_L']=round((697*497*82.5)*1e-6,1); o['tray_need_L']=round(1.1*22.7,1)
S=dict(); Sy=205.0 # 304 annealed yield MPa
# cradle rail: 3 tanks full (each 10.4 kg liquid+1.6) shared by 2 rails, span 710 simply supported UDL
w=3*(12.8*1.1+1.6)*g/2/710; M=w*710**2/8; S['cradle rail bending']=dict(MPa=round(M/Z,1),SF=round(Sy/(M/Z),1),deflection_mm=round(5*w*710**4/384/193000/I,2))
w=(23+2.3+6)*g/2/710; M=w*710**2/8; S['shelf rail bending']=dict(MPa=round(M/Z,1),SF=round(Sy/(M/Z),1),deflection_mm=round(5*w*710**4/384/193000/I,2))
# base rail between casters 805 span, half full mass as UDL
Zb=(25**4-19**4)/12/12.5   # base tube 25 x 3
Pp=mf*g/4; Mp=Pp*110*695/805; wt=25*g/2/805; M=Mp+wt*805**2/8   # post load 110 mm inboard of the caster + flooded drip tray
S['base rail static']=dict(MPa=round(M/Zb,1),SF=round(Sy/(M/Zb),1)); S['base rail 2 g jolt']=dict(MPa=round(2*M/Zb,1),SF=round(Sy/(2*M/Zb),1))
# threshold: 125 mm wheel hits 12 mm sill at 0.8 m/s, stops caster in compliance 8 mm; horizontal force on one caster pair
v=.8; F=mf*v*v/2/.008/2; Mc=F*(159-62.5); S['threshold impact, per front caster']=dict(force_N=round(F),plate_bolt_shear_MPa=round(F/4/36.6,1),rail_bending_MPa=round(Mc/2/Zb,1),SF=round(Sy/(Mc/2/Zb),1),speed_m_s=v,speed_for_SF3=round(v*math.sqrt(Sy/(Mc/2/Zb)/3),2))
# handle: 400 N push / lift 25% weight at bar centre, tube 25x1.5, cantilever 52 up + 65 out
Zr=math.pi/32*(25**4-22**4)/25; F=max(400,mf*g/2); Mh=2*(F/2)*480/9; S['handle, lifting half the full mass']=dict(force_N=round(F),MPa=round(Mh/Zr,1),SF=round(Sy/(Mh/Zr),1))
S['lift eyes']=dict(load_each_two_carry_N=round(mf*g/2),rated_N_DIN580_M10_axial=round(230*g),margin=round(230/(mf/2),1),note='rated deck to post insert still needs a pull test')
o['structure']=S
json.dump(o,open(R+'/checks.json','w'),indent=1); print(json.dumps(o))
