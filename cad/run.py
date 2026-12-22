"""Builds everything from params.csv and standins.py: meshes for Blender, the FreeCAD project and the STEP file.
usage: freecadcmd run.py   (messages go to run.log, because freecadcmd hides printed text)"""
import os,time,traceback
H=os.path.dirname(os.path.abspath(__file__)); t=time.time(); g={'__file__':H+'/build.py','__name__':'b'}; log=open(H+'/run.log','w')
try:
    for f in('build.py','post.py','export.py'):
        exec(compile(open(H+'/'+f).read(),f,'exec'),g); log.write('%s done, %d parts, %.0f s\n'%(f,len(g['PARTS']),time.time()-t)); log.flush()
    log.write('\n'.join(g['WARN'])+'\n')
except Exception: log.write(traceback.format_exc())
log.close()
