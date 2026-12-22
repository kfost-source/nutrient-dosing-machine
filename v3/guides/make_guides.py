"""Writes building_guide.pdf and user_guide.pdf from the two .md files, and fills the tables of messages and stock packs in user_guide.md from the controller code and the pack list, so they cannot drift apart.
python3 make_guides.py        needs weasyprint and pillow"""
import base64,csv,html,io,os,re,sys
from PIL import Image
import weasyprint
H=os.path.dirname(os.path.abspath(__file__)); V=os.path.dirname(H)
def alarms():
    t=open(V+'/controls/core/ndm3_core.h').read(); t=t[t.index('static const AlarmText T['):]; t=t[:t.index('return T[')]
    return [(int(a),b,c,d) for a,b,c,d in re.findall(r'\{(\d), "([^"]+)", "([^"]*)", "([^"]*)"\}',t)]
def tables():
    o=[]
    for lv,n in ((3,'Critical: everything is off until you press **Reset**'),(2,'Alarm'),(1,'Notice')):
        o+=['### '+n,'| Message | Why | What to do |','|---|---|---|']+['| %s | %s | %s |'%x[1:] for x in sorted(alarms(),key=lambda x:x[1]) if x[0]==lv]+['']
    p=list(csv.reader(open(V+'/v3_stock_packs.csv')))[1:]; q=['| Pack | Salt | Grams |','|---|---|---|']+['| %s | %s | %s |'%tuple(r) for r in p]
    return {'ALARMS':'\n'.join(o).strip(),'PACKS':'\n'.join(q)}
def fill(s):
    for k,v in tables().items():
        a,b='<!-- %s -->'%k,'<!-- /%s -->'%k
        s=s.replace('{{%s}}'%k,a+'\n'+b); i=s.index(a)+len(a); s=s[:i]+'\n'+v+'\n'+s[s.index(b):]
    return s
def inl(x): return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(x,False))
def pic(p):
    m=Image.open(os.path.join(H,p)).convert('RGB'); m.thumbnail((1100,900)); b=io.BytesIO(); m.save(b,'JPEG',quality=80); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def tohtml(s):
    o=[]; L=re.sub(r'<!--.*?-->\n?','',s).split('\n'); i=0
    while i<len(L):
        l=L[i]
        if not l.strip(): i+=1; continue
        m=re.match(r'(#+) (.*)',l)
        if m: o.append('<h%d>%s</h%d>'%(len(m[1]),inl(m[2]),len(m[1]))); i+=1; continue
        m=re.match(r'!\[(.*)\]\((.*)\)',l)
        if m: o.append('<figure><img src="%s"><figcaption>%s</figcaption></figure>'%(pic(m[2]),inl(m[1]))); i+=1; continue
        if l.startswith('|'):
            r=[]
            while i<len(L) and L[i].startswith('|'): r.append([c.strip() for c in L[i].strip('|').split('|')]); i+=1
            o.append('<table class="c%d"><thead><tr>%s</tr></thead>%s</table>'%(len(r[0]),''.join('<th>%s</th>'%inl(c) for c in r[0]),''.join('<tr>%s</tr>'%''.join('<td>%s</td>'%inl(c) for c in q) for q in r[2:]))); continue
        t=None
        for rx,tag in ((r'- ','ul'),(r'\d+\. ','ol')):
            if re.match(rx,l):
                t=[]
                while i<len(L) and re.match(rx,L[i]): t.append('<li>%s</li>'%inl(re.sub('^'+rx,'',L[i]))); i+=1
                o.append('<%s>%s</%s>'%(tag,''.join(t),tag)); break
        if t is None: o.append('<p>%s</p>'%inl(l)); i+=1
    return '\n'.join(o)
CSS='''@page{size:A4;margin:16mm 15mm 18mm;@bottom-center{content:string(t) ", page " counter(page) " of " counter(pages);font:8pt Liberation Sans;color:#567}}
body{font:10pt/1.42 Liberation Sans;color:#1c2529}h1{font-size:19pt;string-set:t content();margin:0 0 8pt}h2{font-size:13.5pt;margin:15pt 0 5pt;border-bottom:1pt solid #b9c6cc;padding-bottom:2pt;break-after:avoid}h3{font-size:11pt;margin:10pt 0 3pt;break-after:avoid}
p{margin:4pt 0}ul,ol{margin:4pt 0;padding-left:16pt}li{margin:1.5pt 0}table{border-collapse:collapse;width:100%;margin:6pt 0;font-size:9pt}th{background:#e9eff1;text-align:left}th,td{border:.6pt solid #b9c6cc;padding:3pt 5pt;vertical-align:top}tr{break-inside:avoid}thead{display:table-header-group}
table.c3 td:first-child,table.c2 td:first-child{min-width:18mm}figure{margin:8pt 0;break-inside:avoid;text-align:center}img{max-width:115mm;max-height:88mm}figcaption{font-size:8.5pt;color:#567}'''
if __name__=='__main__':
    u=H+'/user_guide.md'; s=fill(open(u).read()); open(u,'w').write(s)
    for n in ('building_guide','user_guide'): d=weasyprint.HTML(string='<html lang="en"><style>%s</style>%s</html>'%(CSS,tohtml(open(H+'/%s.md'%n).read()))).render(); d.write_pdf(H+'/%s.pdf'%n); print(n,len(d.pages),'pages')
