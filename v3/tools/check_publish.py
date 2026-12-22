"""Run before every publish: python3 tools/check_publish.py
Fails on private details, files over 95 MB and leftovers. The owner's name goes in the environment variable PRIVATE_WORDS (comma separated), so it is not written here."""
import os,re,sys,zipfile,io
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad=[]
PAT=[r'/home/[a-z]+/',r'/mnt/[a-z-]+/',r'C:\\\\Users',r'[\w.+-]+@[\w-]+\.[a-z]{2,}',r'\b(cmsg|chan|session|cse)_[0-9A-Za-z]{8,}',r'claude\.ai/']+[re.escape(w.strip()) for w in os.environ.get('PRIVATE_WORDS','').split(',') if w.strip()]
X=[re.compile(p,re.I) for p in PAT]
def look(name,data):
    t=data.decode('utf-8','ignore')
    for x in X:
        m=x.search(t)
        if m: bad.append('%s: %s'%(name,t[max(0,m.start()-20):m.end()+20].replace('\n',' ')))
n=0
for d,ds,fs in os.walk(R):
    if '__pycache__' in d: bad.append('leftover folder: '+os.path.relpath(d,R)); continue
    for f in fs:
        p=os.path.join(d,f); r=os.path.relpath(p,R); n+=1
        if r=='tools/check_publish.py': continue
        if os.path.getsize(p)>95e6: bad.append('over 95 MB: '+r)
        b=open(p,'rb').read(); 
        if zipfile.is_zipfile(p):
            z=zipfile.ZipFile(io.BytesIO(b))
            for i in z.namelist():
                if i.endswith(('.xml','.rels','.txt')): look(r+'!'+i,z.read(i))
        elif f.endswith('.pdf'):
            try:
                import pypdfium2 as P; q=P.PdfDocument(p); look(r,' '.join(q[i].get_textpage().get_text_range() for i in range(len(q))).encode()+str(q.get_metadata_dict()).encode())
            except ImportError: bad.append('cannot read '+r)
        elif not f.endswith(('.png','.jpg','.stl')): look(r,b)
        else: look(r,b[:4000])
print(n,'files checked'); print('\n'.join(bad) or 'nothing private found'); sys.exit(bool(bad))
