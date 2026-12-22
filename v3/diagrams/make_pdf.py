"""Binds the four sheets into one PDF and saves each as a picture. Needs weasyprint and pypdfium2. Run after draw.py."""
import os,weasyprint,pypdfium2 as P
H=os.path.dirname(os.path.abspath(__file__)); N=['sheet1_plumbing','sheet2_power_safety','sheet3_signals','sheet4_crop_kit']
h='<style>@page{size:1680px 1188px;margin:0}body{margin:0}svg{display:block;page-break-after:always}</style>'+''.join(open(H+'/%s.svg'%n).read() for n in N)
f=H+'/NDM-V3_plumbing_and_wiring.pdf'; weasyprint.HTML(string=h).write_pdf(f); d=P.PdfDocument(f); assert len(d)==4,len(d)
for i,n in enumerate(N): d[i].render(scale=1.8667).to_pil().save(H+'/%s.png'%n)
