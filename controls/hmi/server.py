#!/usr/bin/env python3
"""PR-02 touchscreen server (HMI-1). Python standard library only.
  python3 server.py --sim          runs the controller core and plant model in ../sim/live
  python3 server.py --plc 10.0.0.2 reads the Opta over Modbus TCP (register map in ../opta/registers.md; not tested on hardware)
The page can only send the requests listed in ALLOWED. The controller checks every request again. No request can bypass an interlock."""
import argparse,http.server,json,os,re,struct,socket,subprocess,threading,time
H=os.path.dirname(os.path.abspath(__file__)); STATE={'data':None,'t':0}; LOCK=threading.Lock()
ALLOWED=re.compile(r'^(ack \d{1,2}|reset|ph [1-8] [567]\.\d{1,2})$'); SIM_ONLY=re.compile(r'^(speed \d{1,3}|fault [a-z]{2,12}|clear|refill|estop [01])$')
class Sim:
    def __init__(s):
        exe=H+'/../sim/live'
        if not os.path.exists(exe): subprocess.check_call(['g++','-std=c++11','-O2','-w','-I',H+'/../core','-I',H+'/../sim',H+'/../sim/live.cpp','-o',exe])
        s.p=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1); threading.Thread(target=s.read,daemon=True).start()
    def read(s):
        for l in s.p.stdout: 
            with LOCK: STATE['data']=json.loads(l); STATE['t']=time.time()
    def send(s,c): s.p.stdin.write(c+'\n'); s.p.stdin.flush()
class Plc:
    """Minimal Modbus TCP master. Untested against real hardware."""
    def __init__(s,host): s.host=host; s.n=0; s.lk=threading.Lock(); threading.Thread(target=s.loop,daemon=True).start()
    def rq(s,pdu):
        with s.lk, socket.create_connection((s.host,502),3) as k:
            s.n=(s.n+1)&0xffff; k.sendall(struct.pack('>HHHB',s.n,0,len(pdu)+1,1)+pdu); h=k.recv(7,socket.MSG_WAITALL); return k.recv(struct.unpack('>H',h[4:6])[0]-1,socket.MSG_WAITALL)
    def loop(s):
        while True:
            try:
                r=s.rq(struct.pack('>BHH',4,0,100)); w=struct.unpack('>100h',r[2:202]); d=decode(w)
                with LOCK: STATE['data']=d; STATE['t']=time.time()
            except Exception as e: print('PLC',e)
            time.sleep(1)
    def send(s,c):
        a=c.split(); reg,val={'ack':(200,int(a[1]) if len(a)>1 else 0),'reset':(201,1),'ph':(209+int(a[1]) if a[0]=='ph' else 0,int(float(a[2])*100) if len(a)>2 else 0)}[a[0]]; s.rq(struct.pack('>BHH',6,reg,val))
ST="IDLE FILL SRC_CHECK DOSE_A MIX_A DOSE_B MIX_B DOSE_C MIX_C TRIM_EC TRIM_PH VERIFY DELIVER FLUSH_FILL FLUSH_OUT DUMP HOLD SAFE".split()
def decode(w):
    z=[dict(on=w[30+i*7],link=w[31+i*7],pct=w[32+i*7],ec=w[33+i*7]/100,ph=w[34+i*7]/100,today=w[35+i*7],blocked=w[36+i*7]) for i in range(8)]
    return dict(h=w[0]/10,speed=1,state=ST[w[1]],zone=w[2],level=w[3]/100,ec=w[4]/100,ph1=w[5]/100,ph2=w[6]/100,volts=w[7]/10,bar=w[8]/10,flow=w[9]/10,batches=w[10],dumped=w[11],power=w[12],stock=[w[13+i]/100 for i in range(7)],zones=z,alarms=[],log=[],alarmbits=w[20]&0xffff|(w[21]<<16))
class Hd(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,b,ct='application/json',code=200): s.send_response(code); s.send_header('Content-Type',ct); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.send_header('Content-Security-Policy',"default-src 'self' 'unsafe-inline'"); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if s.path=='/state':
            with LOCK: d=dict(STATE['data'] or {}); d['age']=round(time.time()-STATE['t'],1); d['sim']=isinstance(SRC,Sim)
            return s.out(json.dumps(d).encode())
        if s.path.split('?')[0] in('/','/index.html'): return s.out(open(H+'/index.html','rb').read(),'text/html; charset=utf-8')
        s.out(b'{}',code=404)
    def do_POST(s):
        o=s.headers.get('Origin'); n=min(int(s.headers.get('Content-Length') or 0),100); c=s.rfile.read(n).decode('ascii','replace').strip()
        if o and o.split('//')[-1]!=s.headers.get('Host') or s.headers.get('Content-Type')!='text/plain;pr02': return s.out(b'{"ok":false}',code=403)
        if ALLOWED.match(c) or (isinstance(SRC,Sim) and SIM_ONLY.match(c)): SRC.send(c); return s.out(b'{"ok":true}')
        s.out(b'{"ok":false,"why":"request not allowed"}',code=400)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--sim',action='store_true'); a.add_argument('--plc'); a.add_argument('--port',type=int,default=8080); a=a.parse_args(); SRC=Plc(a.plc) if a.plc else Sim()
    print('open http://localhost:%d'%a.port,flush=True); http.server.ThreadingHTTPServer(('127.0.0.1',a.port),Hd).serve_forever()
