"""Checks the two guides against the rest of the project: python3 check_guides.py
Every drawing sheet and every tagged part of the parts list is used in the building guide, every message of the controller is in the user guide with its exact words, every button named in bold exists on the screen."""
import csv,json,os,re,sys
sys.dont_write_bytecode=True; H=os.path.dirname(os.path.abspath(__file__)); V=os.path.dirname(H); sys.path.insert(0,H); rd=lambda p:open(V+'/'+p).read(); b=rd('guides/building_guide.md'); u=rd('guides/user_guide.md'); scr=rd('controls/hmi/index.html').replace("\\u2019","’"); bad=0
def ok(t,g,x=''):
    global bad; bad+=not g; print(('PASS  ' if g else 'FAIL  ')+t+('' if g else '  '+str(x)))
n=set()
for c in re.findall(r'(?:\| |[Ss]heets? )((?:\d{3}(?: to |, | and )?)+)',b):
    for x in re.finditer(r'(\d{3})(?: to (\d{3}))?',c): n|=set(range(int(x[1]),int(x[2] or x[1])+1))
s={int(k[5:]) for k in json.loads(rd('drawings/drawings.json'))}; ok('All %d sheets have a place in the building guide'%len(s),s<=n,sorted(s-n)); 
w={int(x) for x in re.findall(r'(?<![\d.,])(\d{3})(?= to \d{3}|, \d{3}| and \d{3})',b)}-s; ok('No sheet number in a list that does not exist',not {x for x in w if x>=100 and x<400},w)
t=set()
for r in csv.DictReader(open(V+'/v3_bom.csv')):
    for x in re.findall(r'[A-Z]{1,4}-[A-Z0-9]{1,3}|[A-Z]{1,3}\d',r['tag']): t.add(x)
full=b+' '+' '.join('%s-%s'%(m[1],i) for m in re.finditer(r'([A-Z]+)-(\d) to [A-Z]+-(\d)',b) for i in range(int(m[2]),int(m[3])+1))
miss={x for x in t if not re.search(r'(?<![\w-])'+re.escape(x)+r'(?![\w])',full)}; ok('All %d part tags of the parts list appear'%len(t),not miss,sorted(miss))
import importlib.util as I
src=rd('guides/make_guides.py').split('def tables')[0].replace('import weasyprint','').replace('from PIL import Image',''); g={'__file__':H+'/make_guides.py'}; exec(src,g); A=g['alarms']()
ok('All %d messages of the controller are in the user guide, word for word'%len(A),len(A)>40 and all('| %s | %s | %s |'%x[1:] in u for x in A),[x[1] for x in A if '| %s | %s | %s |'%x[1:] not in u])
P=list(csv.reader(open(V+'/v3_stock_packs.csv')))[1:]; ok('Stock packs as in v3_stock_packs.csv',all('| %s | %s | %s |'%tuple(r) in u for r in P))
btn='Deliveries|Alarms|Crop tanks|Care and changes|Older|Start|Finish|Start cleaning|Start the safety test|Read 4|Read 7|Read, 1.41 solution|Park to move it|End parking|Rinse with the wand|Empty the mixing tank|Open service|Send one batch now|On|Off|Overview|Fill and clean|Recipes|Set up|Water test|Reset|OK|Full EC bottle is in|Full pH up bottle is in|Fine acid|pH down|pH up|EC'.split('|')
lab=scr+' '; q=[x for x in btn if re.search(r'\*\*'+re.escape(x)+r'\*\*',b+u) and not re.search("[>'\"]"+re.escape(x),lab)]; ok('Every button named in bold is on the screen',not q,q)
ok('Pictures exist',all(os.path.exists(os.path.join(H,p)) for p in re.findall(r'\]\((\.\./[^)]+)\)',b+u))); ok('Both PDFs are there',all(os.path.exists(H+'/%s.pdf'%x) for x in('building_guide','user_guide')))
ok('Tables have the same number of columns in every row',all(len({l.count('|') for l in m.strip().split('\n')})==1 for m in re.findall(r'(?:^\|.*\n)+',b+'\n\n'+u,re.M)))
print(bad,'failed'); sys.exit(bool(bad))
