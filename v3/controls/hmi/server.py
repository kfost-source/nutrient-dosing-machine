#!/usr/bin/env python3
"""Nutrient Dosing Machine Version 3 touchscreen server. Python standard library only.
  python3 server.py --sim    runs the controller core against the simulated machine in ../sim
The page can only send the requests listed in ALLOWED, and the controller checks every one again, so no request can bypass an interlock.
The link to a real controller board is not written yet for Version 3."""
import argparse, hashlib, hmac, http.server, json, os, re, secrets, subprocess, threading, time
H = os.path.dirname(os.path.abspath(__file__)); STATE = {'data': None, 't': 0}; LOCK = threading.Lock()
ALLOWED = re.compile(r'^(ack \d{1,2}|reset|ec [1-8] [0-3]\.\d{1,2}|wand [0-2] [1-4]|rinse|wanddone|calstart|calread [0-2] [47]|calec [01] (1\.41|2\.76)|caldone|clean|cleanstop|safestart|safedone|park|unpark|zone [1-8] [01]|setup|setupend|setwater|setpumps|setmeasure|setdrain|settank [0-2]|setscale [01] \d{1,2}(\.\d{1,2})?|prime [0-6]|outlet [1-9]|sendnow [1-8])$')
SIM_ONLY = re.compile(r'^(speed \d{1,3}|fault [a-z]{2,12}|clear|refill|newmachine|safesim [0-2]|estop [01]|trigger [01]|water [0-2](\.\d{1,2})?)$')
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
class Hd(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def out(s, b, ct='application/json', code=200):
        s.send_response(code); s.send_header('Content-Type', ct); s.send_header('Content-Length', str(len(b))); s.send_header('Cache-Control', 'no-store'); s.send_header('Content-Security-Policy', "default-src 'self' 'unsafe-inline'"); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if s.path == '/state':
            with LOCK: d = dict(STATE['data'] or {}); d['age'] = round(time.time() - STATE['t'], 1); d['sim'] = True; d['locked'] = LOCKER.locked(); d['nocode'] = not LOCKER.isset()
            return s.out(json.dumps(d).encode())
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
        if ALLOWED.match(c) or SIM_ONLY.match(c): SRC.send(c); return s.out(b'{"ok":true}')
        s.out(b'{"ok":false,"why":"request not allowed"}', code=400)
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--sim', action='store_true'); a.add_argument('--port', type=int, default=8080); a.add_argument('--code-file', default=H + '/screen_code.json'); a = a.parse_args()
    if not a.sim: raise SystemExit('Only --sim works so far. The link to a real board is still to be written.')
    LOCKER = Code(a.code_file); GATE = threading.Lock(); SRC = Sim(); print('open http://localhost:%d' % a.port, flush=True); http.server.ThreadingHTTPServer(('127.0.0.1', a.port), Hd).serve_forever()
