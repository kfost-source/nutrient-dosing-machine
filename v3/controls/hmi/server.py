#!/usr/bin/env python3
"""Nutrient Dosing Machine Version 3 touchscreen server. Python standard library only.
  python3 server.py --serial /dev/ttyACM0    on the machine: the USB cable to the controller, whose program is in ../firmware
  python3 server.py --sim    runs the controller core against the simulated machine in ../sim
The page can only send the requests listed in ALLOWED, and the controller checks every one again, so no request can bypass an interlock.
The machine never waits for this computer. The link was tested with a simulated controller only."""
import argparse, calendar, hashlib, hmac, http.server, json, os, re, secrets, subprocess, threading, time
H = os.path.dirname(os.path.abspath(__file__)); STATE = {'data': None, 't': 0}; LOCK = threading.Lock()
ALLOWED = re.compile(r'^(ack \d{1,2}|ec [1-8] [0-3]\.\d{1,2}|wand [0-2] [1-4]|rinse|wanddone|calstart|calread [0-2] [47]|calec [01] (1\.41|2\.76)|caldone|clean|cleanstop|safestart|safedone|park|unpark|zone [1-8] [01]|setup|setupend|setwater|setpumps|setmeasure|setdrain|settank [0-2]|setscale [01] \d{1,2}(\.\d{1,2})?|prime [0-6]|bottle [01]|outlet [1-9]|sendnow [1-8])$')
SIM_ONLY = re.compile(r'^(speed \d{1,3}|reset|fault [a-z]{2,12}|clear|refill|newmachine|safesim [0-2]|estop [01]|trigger [01]|water [0-2](\.\d{1,2})?)$')
class Code:
    """Screen code of 4 to 8 digits against children and guests. There is no factory code: the owner picks one at the first use. Only a salted hash is stored."""
    def __init__(s, path): s.path, s.until, s.bad, s.wait = path, 0, 0, 0
    def isset(s): return os.path.exists(s.path)
    def hash(s, c, salt): return hashlib.pbkdf2_hmac('sha256', c.encode(), bytes.fromhex(salt), 200000).hex()
    def locked(s): return time.monotonic() > s.until
    def touch(s): s.until = time.monotonic() + 600
    def act(s, verb, c):
        now = time.monotonic()
        if now < s.wait: return 'Too many wrong tries. Wait %d seconds.' % (s.wait - now + 1)
        if verb == 'set':
            if s.isset(): return 'A code is already set.'
            salt = secrets.token_hex(16); f = os.open(s.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600); os.write(f, json.dumps({'salt': salt, 'hash': s.hash(c, salt)}).encode()); os.close(f); s.touch(); return ''
        if not s.isset(): return 'Choose a code first.'
        d = json.load(open(s.path))
        if hmac.compare_digest(s.hash(c, d['salt']), d['hash']): s.bad = 0; s.touch(); return ''
        s.bad += 1
        if s.bad >= 5: s.bad = 0; s.wait = now + 60
        return 'That is not the code.'
class Sim:
    def __init__(s):
        exe = H + '/../sim/live'
        subprocess.check_call(['g++', '-std=c++11', '-O2', '-w', '-I', H + '/../core', '-I', H + '/../sim', H + '/../sim/live.cpp', '-o', exe])
        s.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1); threading.Thread(target=s.read, daemon=True).start()
    def read(s):
        for l in s.p.stdout:
            with LOCK: STATE['data'] = json.loads(l); STATE['t'] = time.time()
    def send(s, c): s.p.stdin.write(c + '\n'); s.p.stdin.flush()
class History:
    """The machine's diary, copied from its memory chip into journal.csv, which any spreadsheet opens. The machine keeps the last two years by itself, so nothing is missing after this computer was off.
    It asks for the pages it lacks, one at a time. A machine with a new memory chip counts from the start again: the old file is then kept under another name."""
    HEAD = 'number;local time;machine hours;event;crop;details\n'
    LINE = re.compile(r'^\d{1,9};[ -~]{0,300}$')
    def __init__(s, path):
        s.path, s.asked, s.next, s.gate = path, 0, 0, threading.Lock()
        try:
            if os.path.exists(path):
                with open(path, 'r+b') as f:                                                       # a power cut can leave half a line at the end: drop it, the machine sends it again
                    n = f.seek(0, 2); f.seek(max(0, n - 4096)); t = f.read(); k = t.rfind(b'\n') + 1; f.truncate(n - len(t) + k); l = t[:k].splitlines()
                    if l and re.match(rb'^\d{1,9};', l[-1]): s.next = int(l[-1].split(b';')[0]) + 1
        except OSError as e: print('The diary cannot be read:', e, flush=True)
    def want(s, end):
        """The request to send now, or nothing. end: number of the next entry the machine will write, 0 when its memory chip does not answer."""
        if not end or time.monotonic() - s.asked < (3 if s.asked else 0): return ''
        if s.next > end:
            if os.path.exists(s.path): os.replace(s.path, '%s-until-%s.csv' % (s.path[:-4] if s.path.endswith('.csv') else s.path, time.strftime('%Y%m%d-%H%M%S'))); s.next = 0
        if s.next == end: return ''
        s.asked = time.monotonic(); return 'journal %d' % s.next
    def got(s, d):
        try: s.keep(d)
        except OSError as e: s.asked = time.monotonic() + 60; print('The diary cannot be saved:', e, flush=True)     # a full or broken disk must not take the screen away
    def keep(s, d):
        l = d.get('lines')
        if not isinstance(l, list): return
        l = [x for x in l if isinstance(x, str) and s.LINE.match(x) and int(x.split(';')[0]) >= s.next]; s.asked = 0
        if not l: return
        with s.gate:
            new = not os.path.exists(s.path) or not os.path.getsize(s.path)
            with open(s.path, 'a', encoding='ascii') as f: f.write((s.HEAD if new else '') + '\n'.join(l) + '\n'); f.flush(); os.fsync(f.fileno())
            s.next = int(l[-1].split(';')[0]) + 1
    def last(s, kind, before, n=40):
        """The newest entries of one kind before a number, newest first. Reads the file from its end."""
        K = {'batch': (b'batch sent',), 'alarm': (b'alarm', b'alarm over'), 'crop': (b'crop',), 'work': (b'start', b'recipe changed', b'calibration', b'safety test', b'cleaned', b'wand', b'entries lost')}.get(kind); o = []
        with s.gate:
            if not os.path.exists(s.path): return o
            with open(s.path, 'rb') as f:
                at = f.seek(0, 2); rest = b''
                while at > 0 and len(o) < n:
                    k = min(at, 65536); at -= k; f.seek(at); L = (f.read(k) + rest).split(b'\n'); rest = L.pop(0) if at else b''
                    for l in reversed(L):
                        w = l.split(b';', 5)
                        if len(w) == 6 and w[0].isdigit() and (not before or int(w[0]) < before) and (not K or w[3] in K): o.append([x.decode('ascii', 'replace') for x in w])
                        if len(o) >= n: break
        return o
class Board:
    """The real controller at the end of a USB cable: one line of JSON twice a second, one line of text for each request. Opens the cable again whenever it was pulled."""
    def __init__(s, path): s.path, s.f, s.told, s.gate = path, None, 0, threading.Lock(); threading.Thread(target=s.run, daemon=True).start()
    def run(s):
        import select, termios, tty
        while True:
            f, buf = None, b''
            try:
                f = os.open(s.path, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); tty.setraw(f); a = termios.tcgetattr(f); a[4] = a[5] = termios.B115200; termios.tcsetattr(f, termios.TCSANOW, a); s.f, s.told = f, 0
                while True:
                    if time.monotonic() - s.told > 600 or not s.told: s.told = time.monotonic(); s.send('clock %d' % calendar.timegm(time.localtime()))        # the controller keeps the local time; it needs it for the kits' day and for how long the power was off
                    if not select.select([f], [], [], 5)[0]: continue
                    b = os.read(f, 4096)
                    if not b: raise OSError('cable pulled')
                    buf = (buf + b)[-20000:]
                    while b'\n' in buf:
                        l, buf = buf.split(b'\n', 1)
                        try: d = json.loads(l)
                        except ValueError: continue                                # the first line after plugging in is often cut
                        if isinstance(d, dict) and 'journal' in d: HISTORY.got(d); d = {'jend': d.get('end')}                 # and ask for the next page at once
                        if isinstance(d, dict) and isinstance(d.get('jend'), int):
                            try: c = HISTORY.want(d['jend'])
                            except OSError: c = ''
                            if c: s.send(c)
                        if isinstance(d, dict) and 'state' in d:
                            with LOCK: STATE['data'] = d; STATE['t'] = time.time()
            except (OSError, termios.error): pass
            s.f = None
            if f is not None: os.close(f)
            time.sleep(2)
    def send(s, c):
        with s.gate:
            if s.f is not None:
                try: os.write(s.f, (c + '\n').encode('ascii'))
                except OSError: pass
class Hd(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def out(s, b, ct='application/json', code=200):
        s.send_response(code); s.send_header('Content-Type', ct); s.send_header('Content-Length', str(len(b))); s.send_header('Cache-Control', 'no-store'); s.send_header('Content-Security-Policy', "default-src 'self' 'unsafe-inline'"); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if s.path == '/state':
            with LOCK: d = dict(STATE['data'] or {}); d['age'] = round(time.time() - STATE['t'], 1); d['sim'] = SIMULATED; d['locked'] = LOCKER.locked(); d['nocode'] = not LOCKER.isset()
            return s.out(json.dumps(d).encode())
        m = re.match(r'^/history\?kind=(all|batch|alarm|crop|work)&before=(\d{1,9})$', s.path)
        if m: return s.out(json.dumps(HISTORY.last(m[1], int(m[2]))).encode())
        if s.path.split('?')[0] in ('/', '/index.html'): return s.out(open(H + '/index.html', 'rb').read(), 'text/html; charset=utf-8')
        s.out(b'{}', code=404)
    def do_POST(s):
        o = s.headers.get('Origin'); n = min(int(s.headers.get('Content-Length') or 0), 100); c = s.rfile.read(n).decode('ascii', 'replace').strip()
        if (o and o.split('//')[-1] != s.headers.get('Host')) or s.headers.get('Content-Type') != 'text/plain;ndm3': return s.out(b'{"ok":false}', code=403)
        m = re.match(r'^(set|unlock) (\d{4,8})$', c)
        if m:
            with GATE: w = LOCKER.act(m[1], m[2])
            return s.out(json.dumps({'ok': not w, 'why': w}).encode(), code=200 if not w else 403)
        if ALLOWED.match(c) and c not in ('wanddone', 'cleanstop'):
            if LOCKER.locked(): return s.out(b'{"ok":false,"why":"locked"}', code=403)
            LOCKER.touch()
        if ALLOWED.match(c) or (SIMULATED and SIM_ONLY.match(c)): SRC.send(c); return s.out(b'{"ok":true}')
        s.out(b'{"ok":false,"why":"request not allowed"}', code=400)
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--sim', action='store_true'); a.add_argument('--serial', metavar='DEVICE'); a.add_argument('--port', type=int, default=8080); a.add_argument('--code-file', default=H + '/screen_code.json'); a.add_argument('--history', default=H + '/journal.csv', help='where the copy of the diary is kept'); a = a.parse_args()
    if bool(a.sim) == bool(a.serial): raise SystemExit('Say either --serial DEVICE, for the machine, or --sim, for the simulation.')
    LOCKER = Code(a.code_file); GATE = threading.Lock(); SIMULATED = a.sim; HISTORY = History(a.history if a.serial else os.devnull + '.none'); SRC = Sim() if a.sim else Board(a.serial); print('open http://localhost:%d' % a.port, flush=True); http.server.ThreadingHTTPServer(('127.0.0.1', a.port), Hd).serve_forever()
