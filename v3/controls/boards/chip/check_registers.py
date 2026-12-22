"""Compares every address and register offset in stm32c0.h with an independent list (chip_facts.json, see its first line): python3 check_registers.py"""
import json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__)); F=json.load(open(H+'/chip_facts.json')); t=open(H+'/stm32c0.h').read(); bad=n=0
def ok(name,a,b):
    global bad,n; n+=1; bad+=a!=b
    if a!=b: print('FAIL ',name,hex(a),b)
E=dict((k,int(v,0)) for k,v in re.findall(r'(\w+) = (0x[0-9A-Fa-f]+|\d+)',t)); base={'FLASHR':'FLASH','GPIO':'GPIOA'}; reg={'US':'USART','WD':'IWDG'}
for k,v in E.items():
    if k in('SYSTICK','NVIC') or k.startswith('IRQ'): continue                 # parts of the processor itself, the same in every Cortex-M0+
    if '_' not in k:
        for c in F['chips']: ok(c+' '+k,v,F['chips'][c]['base'].get(base.get(k,k)))
        continue
    p,r=k.split('_',1); r=r.lower(); R=F['registers'][reg.get(p,p)]; m=re.match(r'(\w+?)(\d)$',r)
    if r in R: ok(k,v,R[r][0])
    elif r=='ccmr1': ok(k,v,R['ccmr_output'][0])
    elif r in('ccr1','ccr2'): ok(k,v,R['ccr'][0]+4*(int(r[-1])-1))
    elif m and m[1] in R: ok(k,v,R[m[1]][0])
    else: ok(k,v,None)
print(n,'numbers compared,',bad,'wrong'); sys.exit(bool(bad))
