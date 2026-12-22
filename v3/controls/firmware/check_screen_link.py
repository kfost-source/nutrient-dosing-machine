"""Puts the real screen server (../hmi/server.py) and the unchanged controller program (main/main.cpp, on this PC) at the two ends of a simulated USB cable and uses the screen's own web address.
Build test_firmware first: python3 check_screen_link.py ./tf"""
import json, os, pty, shutil, subprocess, sys, tempfile, threading, time, tty, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); bad = 0
def ok(t, g, x=''):
    global bad; bad += not g; print(('PASS  ' if g else 'FAIL  ') + t + (': ' + str(x) if x != '' else ''))
m, s = pty.openpty(); tty.setraw(m); tty.setraw(s); name = os.ttyname(s)
p = subprocess.Popen([sys.argv[1], 'serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def down():
    while True:
        b = os.read(p.stdout.fileno(), 4096)
        if not b: return
        os.write(m, b)
def up():
    while True: p.stdin.write(os.read(m, 256)); p.stdin.flush()
for f in (down, up): threading.Thread(target=f, daemon=True).start()
d = tempfile.mkdtemp(); port = 18093; v = subprocess.Popen([sys.executable, H + '/../hmi/server.py', '--serial', name, '--port', str(port), '--code-file', d + '/code.json', '--history', d + '/journal.csv'], stdout=subprocess.DEVNULL)
U = 'http://127.0.0.1:%d' % port
def state(): return json.load(urllib.request.urlopen(U + '/state', timeout=5))
def history(kind, before=0): return json.load(urllib.request.urlopen(U + '/history?kind=%s&before=%d' % (kind, before), timeout=5))
def lines(): return open(d + '/journal.csv').read().splitlines()
def numbers(): return [int(x.split(';')[0]) for x in lines()[1:]]
def cmd(c):
    r = urllib.request.Request(U + '/cmd', c.encode(), {'Content-Type': 'text/plain;ndm3'})
    try: return json.load(urllib.request.urlopen(r, timeout=5))
    except urllib.error.HTTPError as e: return json.load(e)
try:
    t = time.time() + 15; q = {}
    while time.time() < t and 'state' not in q:
        time.sleep(.3)
        try: q = state()
        except OSError: pass
    ok('The screen shows the machine through the cable', q.get('state') is not None and len(q['zones']) == 8 and not q['sim'], q.get('state'))
    time.sleep(1.5); q = state(); ok('The controller got the time from the screen computer', q['clock'] == 1); ok('Readings are fresh', q['age'] < 1.5, '%.1f s old' % q['age'])
    ok('A change is refused before a code was chosen', not cmd('ec 1 1.45')['ok']); ok('Choosing a code', cmd('set 4711')['ok']); ok('A change goes through', cmd('ec 1 1.45')['ok']); time.sleep(1.5); ok('... and comes back from the controller', state()['zones'][0]['ec'] == 1.45)
    ok('Buttons of the simulator do nothing on a real machine', not cmd('fault leak')['ok'] and not cmd('reset')['ok'] and not cmd('estop 1')['ok']); cmd('ec 1 3.00'); time.sleep(1.5); ok('A strength above the crop\'s limit is refused by the controller', state()['zones'][0]['ec'] == 1.45)
    def server(): return subprocess.Popen([sys.executable, H + '/../hmi/server.py', '--serial', name, '--port', str(port), '--code-file', d + '/code.json', '--history', d + '/journal.csv'], stdout=subprocess.DEVNULL)
    time.sleep(2); w = history('work'); ok('The diary reaches the screen computer: start and the new recipe', [x[3] for x in w][:1] == ['recipe changed'] and 'EC goal 1.45' in w[0][5] and w[-1][3] == 'start', w[:1])
    a = state()['h']; n = numbers(); v.terminate(); v.wait(); open(d + '/journal.csv', 'a').write(str(n[-1] + 1) + ';2026-0'); time.sleep(1); v = server(); time.sleep(4); b = state(); ok('The screen computer restarts: the machine ran on and the picture is back', b['h'] > a and b['age'] < 1.5 and b['locked'])
    cmd('unlock 4711'); cmd('ec 1 1.40'); time.sleep(3); n = numbers(); ok('... the half line it left in the diary is gone, and the numbers go on without a gap', n == list(range(n[0], n[0] + len(n))) and 'EC goal 1.40' in lines()[-1] and all(len(x.split(';')) == 6 for x in lines()), '%d entries' % len(n))
    v.terminate(); v.wait(); open(d + '/journal.csv', 'a').write('900000;2026-01-01 00:00;1.00;cleaned;;\n'); v = server(); time.sleep(5); old = [x for x in os.listdir(d) if '-until-' in x]; ok('A machine with a new memory chip: the old diary is kept, a new one begins', len(old) == 1 and '900000;' in open(d + '/' + old[0]).read() and numbers() == n)
    v.terminate(); v.wait(); os.remove(d + '/journal.csv'); os.mkdir(d + '/journal.csv'); v = server(); time.sleep(5); ok('A diary that cannot be saved does not stop the screen', state()['age'] < 1.5)
finally: v.terminate(); p.kill(); shutil.rmtree(d)
print('%d failed' % bad); os._exit(bool(bad))
