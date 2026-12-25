import FreeCAD
import sys,os,json,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import v3_model as M; M.finish()
if 'check' in sys.argv: import checks; checks.go(M)
if 'edges' in sys.argv: import checks; checks.edges(M)
if 'mesh' in sys.argv: import export; export.mesh(M)
if 'cad' in sys.argv: import export; export.cad(M)
if 'light' in sys.argv: import export; export.cad(M,True)
