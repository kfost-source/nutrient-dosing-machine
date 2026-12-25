"""Writes the KiCad projects of all boards. Then checks them with KiCad and exports a PDF, a netlist and a parts list of each. Needs KiCad 9 (kicad-cli). Run: python3 make_boards.py [folder for the projects]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import boards,kicad_writer
out=sys.argv[1] if len(sys.argv)>1 else H
for f in boards.ALL:
    b=f(); kicad_writer.write(b,os.path.join(out,b.key)); print('%-22s %d sheets %4d parts  pages %s'%(b.key,len(b.sheets),sum(p.ref[0]!='#' for p in b.parts),[s['page'] for s in b.sheets]))
