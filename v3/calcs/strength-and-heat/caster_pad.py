"""How soft is a flat 104 x 88 x 8 mm rubber pad under a caster? Hand formulas for flat rubber blocks. The earlier check assumed 200 N/mm."""
a,b,t=104.,88.,8.; A=a*b; S=A/(2*t*(a+b)); I=b*a**3/12; h=95.3
for name,E0,k in(('soft, 40 Shore A',1.5,.64),('firm, 60 Shore A',4.45,.57)):
    for edge,E in(('faces free to slip',E0),('faces gripped',E0*(1+2*k*S*S))): print('%-18s %-20s straight down %6.0f N/mm   rocking, felt at the axle %5.0f N/mm (bolts ignored; tight bolts make it stiffer)'%(name,edge,E*A/t,E*I/t/h**2))
