"""PR-02 design basis: crops, food, water, chemistry, batch time, hydraulics, power.
Labels: [S]=sourced, [C]=calculated, [A]=assumed. Run: python3 design_basis.py  -> design_basis.json"""
import json, math, itertools, os
import phreeqpython
OUT={}
# ---------------- crops ----------------
# Commercial greenhouse yield kg/m2/yr [S, derived: AAFC Statistical Overview 2024, production/area]
YC=dict(greens=47.6,herbs=24.1,tomato=47.6,pepper=24.8,cucumber=44.0,strawberry=9.0)
HOME=0.5      # [A] home, sunlit, off-grid grower gets half of the commercial yield
LOSS=0.15     # [A] storage, trimming and crop-failure loss
AREA0=dict(greens=8,herbs=2,tomato=12,pepper=4,cucumber=4,strawberry=10)   # prompt
AREA=dict(greens=7,herbs=1,tomato=8,pepper=5,cucumber=3,strawberry=16)     # PR-02 allocation
# per 100 g edible: vitA ugRAE, C mg, K ug, folate ug, potassium mg, fibre g.  USDA FoodData Central values entered from memory: re-verify [A]
NUT=dict(greens=(436,4,102.5,136,247,2.1),herbs=(264,18,415,68,295,1.6),tomato=(42,13.7,7.9,15,237,1.2),
         pepper=(157,127.7,4.9,46,211,2.1),cucumber=(5,2.8,16.4,7,147,0.5),strawberry=(1,58.8,2.2,24,153,2.0))
DV=(900,90,120,400,4700,28); DVN=('vit A','vit C','vit K','folate','potassium','fibre')
def food(area,f):
    g={c:area[c]*YC[c]*f*(1-LOSS)*1000/365/4 for c in area}
    veg=sum(v for c,v in g.items() if c!='strawberry'); fr=g['strawberry']
    n=[sum(g[c]*NUT[c][i]/100 for c in g) for i in range(6)]
    return dict(g_per_person_day={k:round(v,1) for k,v in g.items()},veg_g=round(veg),fruit_g=round(fr),total_g=round(veg+fr),
      veg_servings_100g=round(veg/100,1),fruit_servings_150g=round(fr/150,2),pct_DV={k:round(100*a/b) for k,a,b in zip(DVN,n,DV)})
OUT['areas_m2']=AREA; OUT['area_total']=sum(AREA.values())
OUT['food_prompt_allocation']=food(AREA0,HOME); OUT['food']=food(AREA,HOME); OUT['food_half_yield']=food(AREA,HOME/2)
OUT['strawberry_area_for_2_fruit_servings_m2']=round(300*4*365/1000/(YC['strawberry']*HOME*(1-LOSS)))
# ---------------- water ----------------
A=sum(AREA.values()); WORK=19.0; STR=3.0
RHO=dict(avg=5.0,peak=16.0) # L/m2/day [S via prompt: NASA; UMass]
for k,r in RHO.items():
    f=A*r; v=f/STR; OUT['water_'+k]=dict(final_L=f,mixed_L=round(v,1),batches=math.ceil(v/WORK),stockA_L=round(f/200,2),days_per_stock_tank=round(9.46/(f/200),1))
# ---------------- chemistry (PHREEQC) ----------------
MW=dict(CaN=(236.15,dict(Ca=1,N=2)),KN=(101.10,dict(K=1,N=1)),MKP=(136.09,dict(K=1,P=1)),MgS=(246.47,dict(Mg=1,S=1)),KS=(174.26,dict(K=2,S=1)))
aw=dict(N=14.007,P=30.974,K=39.098,Ca=40.078,Mg=24.305,S=32.06)
# g per litre of FINAL solution. A: Ca nitrate + part of KNO3 + Fe chelate; B: KNO3+MKP+Epsom+micros; C: K2SO4+Epsom ("fruiting")
REC={'greens':  dict(A=dict(CaN=.70,KN=.10),B=dict(KN=.20,MKP=.17,MgS=.30),C=dict(KS=0,MgS=0)),
     'fruiting':dict(A=dict(CaN=.884,KN=.10),B=dict(KN=.17,MKP=.22,MgS=.40),C=dict(KS=.12,MgS=.11))}
def ions(r):
    m={}
    for part in r.values():
        for s,g in part.items():
            w,c=MW[s]
            for e,n in c.items(): m[e]=m.get(e,0)+g/w*n*1000
    return m
pp=phreeqpython.PhreeqPython()
chem={}
for name,r in REC.items():
    m=ions(r); row={'ppm_1x':{e:round(v*aw[e]) for e,v in m.items()},'cases':[]}
    for x in (1,2,3,4,5):
        s=pp.add_solution({'pH':6.0,'units':'mmol/kgw','temp':20,'Ca':m['Ca']*x,'K':m['K']*x,'Mg':m['Mg']*x,'N(5)':m['N']*x,'P':m['P']*x,'S(6)':m['S']*x})
        si=lambda ph:s.si(ph)
        row['cases'].append(dict(strength=x,EC_mS=round(s.sc/1000,2),SI_gypsum=round(si('Gypsum'),2),SI_hydroxyapatite=round(si('Hydroxyapatite'),2)))
    chem[name]=row
    # contact of undiluted A and B stock (200x) 1:1 = 100x each
s=ions(REC['fruiting']); q=pp.add_solution({'pH':5.0,'units':'mmol/kgw','temp':20,'Ca':s['Ca']*100,'K':s['K']*100,'Mg':s['Mg']*100,'N(5)':s['N']*100,'P':s['P']*100,'S(6)':s['S']*100})
chem['stock_A_meets_B_SI_gypsum']=round(q.si('Gypsum'),2)
OUT['chemistry']=chem
# ---------------- batch time ----------------
q_fill=7.6; q_del=7.4; head=218.0  # L/min, L/min @40 psi curve [S], mL/min KCM 3-roller 3.2x6.4 at 400 rpm [C from S 300 @550]
dose=WORK*STR/200*1000
t=dict(fill=WORK/q_fill,source_check=0.5,dose_A=dose/head,mix_A=1.5,dose_B=dose/head,mix_B=1.5,dose_C=dose*.5/head,mix_C=1.5,EC_trim=2.0,pH_trim=5.0,verify=1.0,deliver=WORK/q_del,flush=2.0/q_fill+2.0/q_del+0.5)
OUT['dose_mL_each']=dose; OUT['batch_min']={k:round(v,2) for k,v in t.items()}; OUT['batch_total_min']=round(sum(t.values()),1)
OUT['peak_day_hours']=round(sum(t.values())*OUT['water_peak']['batches']/60,1)
# ---------------- hydraulics ----------------
mu,rho=1.0e-3,1000
def dp(q,d,L,K):  # L/min, mm, m -> kPa
    Q=q/60000; v=Q/(math.pi*(d/1000)**2/4); Re=rho*v*d/1000/mu; f=64/Re if Re<2300 else .3164/Re**.25
    return (f*L/(d/1000)+K)*rho*v*v/2/1000, v, Re
line,v,Re=dp(q_del,9.5,22,18)           # 1/2in OD tube, 20 m field run + 2 m internal
valve=(q_del/3.785/4.3)**2*6.895*1.0    # Cv 4.3
static=9.81*2.0; chk=10.0; filt=7.0
tot=line+valve+static+chk+filt
suc,vs,_=dp(q_del,12.7,.8,6); npsha=(101.3-2.3)/9.81+0.1-suc/9.81
OUT['hydraulics']=dict(delivery_Lpm=q_del,velocity_m_s=round(v,2),Re=round(Re),line_kPa=round(line,1),valve_kPa=round(valve,2),static_kPa=round(static,1),total_kPa=round(tot),total_psi=round(tot/6.895,1),NPSHa_m=round(npsha,1),
   pump_point='2088-474-144 datasheet curve 7.4 L/min at about 25 psi, 2.7 A (interpolated)')
# jet mixing: turnover
OUT['mixing']=dict(recirc_Lpm=8.5,turnovers_in_1p5min=round(8.5*1.5/WORK,2),turnovers_across_A_dose_and_mix=round(8.5*(dose/head+1.5)/WORK,2))
# ---------------- power ----------------
L=[ # tag, W, hours avg day, hours peak day, in-simultaneous-peak?
 ('PLC-1 Opta + 3 expansions',2.2+2*3+1.8,24,24,1),('HMI-1 reTerminal DM',6,24,24,1),('Transmitters, flow, pressure',4,24,24,1),
 ('Network switch/radio link',3,24,24,1),('P-01 delivery/recirc pump 2.7 A',65,None,None,1),('Dosing pump, one at a time',28.8,None,None,1),
 ('Solenoid valves, 2 max',20,None,None,1),('Beacon + horn',3,.2,.2,1),('Safety relay, contactor',4,24,24,1)]
def day(b,which):
    e=0
    for n,w,ha,hp,_ in L:
        if ha is not None: e+=w*ha
        elif 'P-01' in n: e+=w*b*(sum(t.values())-t['fill'])/60
        elif 'Dosing' in n: e+=w*b*(t['dose_A']+t['dose_B']+t['dose_C']+1)/60
        else: e+=w*b*sum(t.values())/60
    return e
pk=sum(x[1] for x in L)
OUT['power']=dict(loads=[(n,w) for n,w,*_ in L],Wh_avg_day=round(day(OUT['water_avg']['batches'],0)),W_avg=round(day(OUT['water_avg']['batches'],0)/24,1),
   Wh_peak_day=round(day(OUT['water_peak']['batches'],0)),W_avg_peak_day=round(day(OUT['water_peak']['batches'],0)/24,1),W_simultaneous=pk,W_supply_min_30pct=round(pk*1.3))
json.dump(OUT,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'design_basis.json'),'w'),indent=1); print(json.dumps(OUT,indent=None))
