from phreeqpython import PhreeqPython
pp=PhreeqPython(database='phreeqc.dat')
pp.ip.run_string("""PHASES
Brush
CaHPO4:2H2O = Ca+2 + HPO4-2 + 2H2O
log_k -6.59
END""") if hasattr(pp.ip,'run_string') else None
def run(f,base,T,x,alkT=0.0):
    # x fraction concentrate(3x) in RO tank water; dilution water carries base meq/L KHCO3
    k=f*3*5/1000 # L stock per L conc
    mm=dict(Ca=600*k*x,Mg=242*k*x,S=242*k*x,P=228*k*x)
    K=(228*k+1000*k+0.2*600*k)*x   # NH4 carried as K (proxy)
    N=(2.2*600*k+1000*k)*x
    b=base*(1-x)
    s=f"""SOLUTION 1
 temp {T}
 units mmol/kgw
 pH 7 charge
 Ca {mm['Ca']}
 Mg {mm['Mg']}
 K {K+b}
 N(5) {N}
 S(6) {mm['S']}
 P {mm['P']}
 C(4) {max(b,1e-6)+0.02}
SELECTED_OUTPUT
 -reset false
 -pH true
 -si Brush Calcite Gypsum
SAVE solution 1
END
USE solution 1
EQUILIBRIUM_PHASES 1
 CO2(g) -3.38
END"""
    pp.ip.run_string(s); a=pp.ip.get_selected_output_array(); h=a[0]; return a[1],a[-1]
print('f T base | outlet pH, brush, calc, gyp | aerated pH, brush, calcite')
for f in(1.0,1.73):
  for T in(5,25,40):
    for b in(0,0.6):
      o,a=run(f,b,T,1/3); print(f,T,b,[round(v,2) for v in o],[round(v,2) for v in a])
print('concentrate 3x in RO'); 
for f in(1,1.73):
  for T in (5,25,40): print(f,T,[round(v,2) for v in run(f,0,T,1.0)[0]])
print('plume at mixing point, base .6, worst over fractions')
for f in(1,1.73):
  for T in(5,25,40):
    r=[run(f,.6,T,x/20)[0] for x in range(1,20)]
    print(f,T,'max brush',round(max(q[1] for q in r),2),'calc',round(max(q[2] for q in r),2),'gyp',round(max(q[3] for q in r),2),'pH range',round(min(q[0] for q in r),2),round(max(q[0] for q in r),2))
