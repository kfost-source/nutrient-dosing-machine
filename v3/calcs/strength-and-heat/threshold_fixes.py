"""Which changes bring the threshold strike back to a factor of 3? Same time simulation as threshold.py, other members or wheels."""
import json,sys,multiprocessing as mp,frame_beams as f,threshold as t
r_=f.rect
V={'as drawn':{},'top frame closed tube 25x25x2.5':dict(top=r_(25,25,2.5)),'top closed, posts and rails 30x30x3':dict(top=r_(25,25,2.5),post=r_(30,30,3),rail=r_(30,30,3)),'top closed, posts and rails 25x25x3':dict(top=r_(25,25,2.5),post=r_(25,25,3),rail=r_(25,25,3))}
S0=dict(f.S)
def go(a):
    n,args,R=a; f.S.clear();f.S.update(S0);f.S.update(V[n]); t.R=R; key=(args[0],args[1])
    if n not in go.c: go.c[n]={}
    if key not in go.c[n]: go.c[n][key]=t.setup(*key)
    t.CACHE=go.c[n]; r=t.run(args); r['variant']=n; r['wheel_radius']=R; return r
go.c={}
if __name__=='__main__':
    J=[(n,(1,.1,400.,.5,20.,kd,1,b,300.),62.5) for n in V for kd in('up','down') for b in(1,0)]
    J+=[('as drawn',(1,.1,400.,v,20.,kd,1,1,p),62.5) for v,kd,p in((.1,'down',0.),(.2,'up',300.),(.2,'down',0.),(.3,'down',0.))]
    J+=[('as drawn',(1,.1,400.,.5,h,'up',1,1,300.),62.5) for h in(12.,14.,16.)]+[('as drawn',(1,.1,400.,.5,h,'down',1,1,0.),62.5) for h in(6.25,10.)]
    J+=[('as drawn',(1,.1,400.,.5,20.,kd,1,1,300.),80.) for kd in('up','down')]+[('as drawn',(1,.1,100.,.5,20.,kd,1,1,300.),62.5) for kd in('up','down')]
    with mp.get_context('fork').Pool(4) as p: r=p.map(go,J,chunksize=2)
    json.dump(r,open(sys.argv[2],'w'),indent=1,default=float)
    for x in r: print(x['variant'].ljust(40),'k',x['k_N_per_mm'],'v',x['speed'],'h',x['step'],x['kind'],x['wheels'],'R',x['wheel_radius'],'| N',x['peak_wheel_N'],'end',x['lead_wheel_x_end'],x['speed_end'],'|',x['stress'],x['member'],x['factor'])
