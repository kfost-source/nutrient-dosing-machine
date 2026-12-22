import traceback,time,sys,json,os
t0=time.time()
g={'__file__':'/root/pr02/cad/build.py','__name__':'b'}
log=open('/tmp/export.log','w')
try:
    exec(compile(open('/root/pr02/cad/build.py').read(),'/root/pr02/cad/build.py','exec'),g)
    P=g['PARTS']; log.write('parts %d  time %.0f\n'%(len(P),time.time()-t0)); log.write('\n'.join(g['WARN'])+'\n')
    exec(compile(open('/root/pr02/cad/export.py').read(),'export.py','exec'),g)
except Exception: log.write(traceback.format_exc())
log.close()
