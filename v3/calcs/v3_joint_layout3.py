"""Frame joints, caster bolts and handles again with the weight and wheel places of the finished 3D model (cad/layout-3). Same hand formulas as v3_joint_caster_check.py. First-order only, not a test."""
import os,re
H=os.path.dirname(os.path.abspath(__file__)); s=open(H+'/v3_joint_caster_check.py').read(); q=open(H+'/../cad/v3_frame_check.py').read()
def sw(t,a,b):
    assert a in t,a; return t.replace(a,b)
q=sw(q,'42.5),(Y[1],yi[1],517.5)','22.5),(Y[1],yi[1],537.5)').split("if __name__=='__main__'")[0]
import types,sys; m=types.ModuleType('v3_frame_check'); m.__file__=H+'/../cad/v3_frame_check.py'; exec(compile(q,m.__file__,'exec'),m.__dict__); sys.modules['v3_frame_check']=m
s=sw(s,"/../cad/layout_parts.json'","/../cad/layout-3/layout3_parts.json'"); s=sw(s,"'one end lifted by it, 900 N':handle(UPH,OV,0,900),'same, 2.5 mm wall':handle(UPH,OV,0,900,2.5)","'one end of the full machine lifted by it, 1,080 N, 2.5 mm wall':handle(UPH,OV,0,1080,2.5),'one end of the empty machine, 790 N, 2.5 mm wall':handle(UPH,OV,0,790,2.5)")
s=sw(s,'/v3_joint_caster_check.json','/v3_joint_layout3.json'); exec(compile(s,H+'/v3_joint_caster_check.py','exec'),dict(__file__=H+'/v3_joint_caster_check.py',__name__='__main__'))
