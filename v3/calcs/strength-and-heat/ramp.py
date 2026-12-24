"""The ramp of the proposed fix: 3 mm lip at its foot, then 17 mm in 122 mm. Same time simulation as threshold.py, closed top tubes."""
import sys,math,multiprocessing as mp,frame_beams as f,threshold as t
f.S['top']=f.rect(25,25,2.5)
if __name__=='__main__':
    for F in(1,0): t.CACHE[(F,.1)]=t.setup(F,.1)
    J=[(F,.1,k,.5,3.,kd,1,1,300.) for F in(1,0) for k in(400.,600.) for kd in('up','down')]
    with mp.get_context('fork').Pool(4) as po:
        for x in po.map(t.run,J): print(x['load'],'lip 3 mm',x['kind'],'wheel %d N/mm'%x['k_N_per_mm'],'| wheel load',x['peak_wheel_N'],'N |',x['stress'],'MPa',x['member'],'factor',x['factor'])
    a=math.atan(17/122); W=2177
    print('slope %.1f deg; push to hold one axle on it, full %.0f N, empty %.0f N; bend at its foot, full, 0.5 m/s: +%.0f N per wheel'%(math.degrees(a),W/2*math.sin(a),1594/2*math.sin(a),.5*math.sin(a)*math.sqrt(400e3*55)))
