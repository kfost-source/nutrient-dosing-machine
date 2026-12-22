"""Bending of the three plates that carry weight in Version 3, as first drawn and as changed. Simple beams between the front and rear rails (535 mm), hand formulas, no test."""
G=9.81; L=535.; EA,ES=69e3,193e3
def tube(b,t): return (b**4-(b-2*t)**4)/12
def channel(w,t,h):                                   # plate w wide with both long edges folded down h
    A=[(w*t,t/2,w*t**3/12),(t*h,t+h/2,t*h**3/12),(t*h,t+h/2,t*h**3/12)]; s=sum(a for a,_,_ in A); y=sum(a*c for a,c,_ in A)/s
    return sum(i+a*(c-y)**2 for a,c,i in A),max(y,t+h-y)
def mid(F,E,I,c): return F*L**3/(48*E*I),F*L/4*c/I     # load in the middle: sag mm, stress MPa
def spread(F,E,I,c): return 5*F*L**3/(384*E*I),F*L/8*c/I
o=[]
def p(n,r,y): o.append('%-62s sag %5.1f mm  stress %4.0f of %d MPa'%(n,r[0],r[1],y))
F=(19*1.02+2.4+1.6+3)*G; I=690*27/12
o.append('Mixing tank, scale and 19 L batch: %.0f N in the middle'%F)
p('  tank shelf alone, 3 mm aluminium, whole width helping',mid(F,EA,I,1.5),193); p('  tank shelf alone, 300 mm of its width helping',mid(F,EA,300*27/12,1.5),193)
p('  with a 25 x 25 x 2.5 steel tube under the scale',mid(F,ES,tube(25,2.5),12.5),205)
F=3*(9.5*1.12+1.5)*G; w=4.6+22.4+22.4+12
o.append('Three full stock tanks: %.0f N spread'%F)
p('  cradle plate alone, only %.0f mm of plate left beside the openings'%w,spread(F,EA,w*27/12,1.5),193)
I=(20*15**3-16*11**3)/12; p('  one of two 20 x 15 x 2 steel tubes, a third of the load each',spread(F/3,ES,I,7.5),205)   # 15 mm high: the pump box starts 18 mm below the plate
Ie=3*20**3/12+3*20*0; p('  each folded edge, 3 x 20 mm, a sixth of the load',spread(F/6,EA,Ie,10),193)
F=(4.4*1.05+3*1.1+1.5+6)*G; o.append('Acid, small bottles and the small pumps: %.0f N spread'%F)
p('  small shelf alone, 145 x 3 mm',spread(F,EA,145*27/12,1.5),193); I,c=channel(145,3,20); p('  with both long edges folded down 20 mm',spread(F,EA,I,c),193)
open(__file__.replace('.py','_results.txt'),'w').write('\n'.join(o)+'\n'); print('\n'.join(o))
