"""Compares the addresses in rp2350.h with the maker's own description of the chip: python3 check_registers.py RP2350.svd
The file comes from Raspberry Pi (BSD 3-clause) and is also in the package rp235x-pac on crates.io. It is not copied here."""
import os,re,sys,xml.etree.ElementTree as X
H=os.path.dirname(os.path.abspath(__file__)); s=re.sub(r'//.*','',open(H+'/rp2350.h').read()); r=X.parse(sys.argv[1]).getroot(); V=lambda e:int(e.text,0)
P={}; per={p.findtext('name'):p for p in r.iter('peripheral')}
for n,p in per.items():
    q=per[p.get('derivedFrom')] if p.get('derivedFrom') else p; R={}
    for c in q.find('registers'):
        o=V(c.find('addressOffset')); d=int(c.findtext('dim') or '1',0); st=int(c.findtext('dimIncrement') or '0',0)
        for i in range(d):
            nm=c.findtext('name').replace('%s',str(i)).replace('[','').replace(']','')
            if c.tag=='register': R[nm]=o+i*st
            else:
                for g in c.findall('register'): R[nm+'_'+g.findtext('name')]=o+i*st+V(g.find('addressOffset'))
    P[n]=(V(p.find('baseAddress')),R)
const={k:int(v,0) for k,v in re.findall(r'\b([A-Z][A-Z0-9_]*) = (0x[0-9A-Fa-f]+)\b',s)}; bad=n=0; left=[]
HOME={'IO':'IO_BANK0','PADS':'PADS_BANK0','PLL':'PLL_SYS','PIO':'PIO0','I2C':'I2C0','TIMER':'TIMER0','NVIC':None}
SAME={'I2C_TX_ABRT_CLR':'IC_CLR_TX_ABRT','IO_INTR0':'INTR0','IO_PROC0_INTE0':'PROC0_INTE0','PADS_GPIO0':'GPIO0','PIO_SM0':'SM0_CLKDIV','I2C_FS_HCNT':'IC_FS_SCL_HCNT','I2C_FS_LCNT':'IC_FS_SCL_LCNT','I2C_RAW_INTR':'IC_RAW_INTR_STAT','PIO_IRQ0_INTE':'IRQ0_INTE','USB_ADDR_ENDP':'ADDR_ENDP'}
for k,v in const.items():
    if k in P or k in('USB_DPRAM','SIO','USB'):
        b=P[k][0] if k in P else {'USB_DPRAM':P.get('USB_DPRAM',P.get('USBCTRL_DPRAM',(0,)))[0],'SIO':P['SIO'][0],'USB':P['USB'][0] if 'USB' in P else P['USBCTRL_REGS'][0]}[k]; n+=1; g=b==v
    else:
        a,_,t=k.partition('_'); m=HOME.get(a,a); R=(P.get(m) or P.get('USB') if a!='USB' else P['USB'])
        if not R or (m not in P): left.append(k); continue
        R=R[1]; c=[SAME.get(k),k,t,'IC_'+t,'CH_'+t,re.sub(r'^SM_','SM0_',t)]; c=[x for x in c if x in R]
        if not c: left.append(k); continue
        n+=1; b=R[c[0]]-(R['SM0_CLKDIV'] if t.startswith('SM_') else 0); g=b==v
    if not g: bad+=1; print('FAIL',k,hex(v),'the maker says',hex(b))
res={f.findtext('name'):int(re.findall(r'\d+',f.findtext('bitRange'))[-1]) if f.findtext('bitRange') else V(f.find('bitOffset')) for f in [x for x in per['RESETS'].iter('register') if x.findtext('name')=='RESET'][0].iter('field')}
for k,v in re.findall(r'R_(\w+) = 1u << (\d+)',s):
    k={'IO':'IO_BANK0','PADS':'PADS_BANK0','USB':'USBCTRL'}.get(k,k); n+=1
    if res[k]!=int(v): bad+=1; print('FAIL reset bit',k,v,res[k])
irq={i.findtext('name'):V(i.find('value')) for i in r.iter('interrupt')}
for k,m in(('IRQ_PIO0','PIO0_IRQ_0'),('IRQ_PIO1','PIO1_IRQ_0'),('IRQ_IO','IO_IRQ_BANK0')): v=int(re.search(k+r' = (\d+)',s)[1]); n+=1; bad+=v!=irq[m]; v!=irq[m] and print('FAIL',k,v,irq[m])
B,R=P['PPB']
for k,m in(('VTOR','VTOR'),('CPACR','CPACR'),('NVIC','NVIC_ISER0')): n+=1; g=const[k]==B+R[m]; bad+=not g; left.remove(k); g or print('FAIL',k)
print('%d addresses and numbers compared, %d wrong. Not in that file: %s'%(n,bad,', '.join(left) or 'none')); sys.exit(bool(bad))
