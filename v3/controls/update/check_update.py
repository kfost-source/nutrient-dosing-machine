"""Tries the update tool with real keys, the real screen server and the unchanged controller program on this PC, joined by a simulated USB cable.
Build test_firmware first (../firmware/README.md): python3 check_update.py ../firmware/tf          Loading a real controller is not part of it."""
import json, os, pty, shutil, subprocess, sys, tempfile, threading, time, tty, urllib.request, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import update as U; bad = 0
def ok(t, g, x=''):
    global bad; bad += not g; print(('PASS  ' if g else 'FAIL  ') + t + (': ' + str(x) if x != '' else ''))
def no(t, word, f, *a):
    try: f(*a); ok(t, False, 'was accepted')
    except U.No as e: ok(t, word in str(e), e)
m, s = pty.openpty(); tty.setraw(m); tty.setraw(s); p = subprocess.Popen([sys.argv[1], 'serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def down():
    while True:
        b = os.read(p.stdout.fileno(), 4096)
        if not b: return
        os.write(m, b)
def up():
    while True: p.stdin.write(os.read(m, 256)); p.stdin.flush()
for f in (down, up): threading.Thread(target=f, daemon=True).start()
d = tempfile.mkdtemp(); R = d + '/ndm3'; PORT = 18094; os.makedirs(R + '/data'); os.makedirs(R + '/versions')
def key(n):
    os.makedirs(d + '/' + n); subprocess.check_call(['openssl', 'genpkey', '-algorithm', 'ed25519', '-out', d + '/' + n + '/secret_key.pem']); subprocess.check_call(['openssl', 'pkey', '-in', d + '/' + n + '/secret_key.pem', '-pubout', '-out', d + '/' + n + '/update_key.pem'])
key('own'); key('other'); open(d + '/main.bin', 'wb').write(os.urandom(300000))
run = d + '/run.sh'; open(run, 'w').write('[ -e %s/pid ] && kill $(cat %s/pid) 2>/dev/null; sleep .3; [ "$1" = stop ] && exit 0; [ -e %s/nostart ] || { nohup %s %s/current/server.py --serial %s --port %d --code-file %s/data/screen_code.json --history %s/data/journal.csv >/dev/null 2>&1 & echo $! > %s/pid; }; exit 0\n' % (d, d, d, sys.executable, R, os.ttyname(s), PORT, R, R, d))
b = U.Box(R, 'http://127.0.0.1:%d' % PORT, 'sh %s stop' % run, 'sh %s start' % run, ['cp', 'FILE', d + '/PORT'], 12)
st = b.state; rest = lambda: dict(st() or {}, state='IDLE') if st() else {}; b.state = rest      # the simulated machine runs ten times too fast to wait for a quiet moment
def pack(v, k='own', hmi=H + '/../hmi', main=None, **more): o = d + '/%s-%s.ndm3' % (v, k); U.pack(d + '/' + k, v, o, main=main, hmi=hmi, **more); return o
def change(src, fn): 
    o = src + '.x'; z = zipfile.ZipFile(src); w = zipfile.ZipFile(o, 'w')
    for n in z.namelist(): w.writestr(n, fn(n, z.read(n)))
    return o, w
try:
    a = pack('3.10.0'); no('Without a public key nothing is trusted', 'no public key', b.install, a); shutil.copy(d + '/own/update_key.pem', b.key)
    b.install(a); ok('First install of the screen program', b.version() == '3.10.0' and b.state().get('state') is not None); before = os.listdir(R + '/data')
    a1 = pack('3.10.1'); no('Signed with another key', 'signature', b.install, pack('3.10.1', 'other'))
    o, w = change(a1, lambda n, x: x + b'#' if n == 'screen/server.py' else x); w.close(); no('One byte more in the screen program', 'larger', b.install, o)
    o, w = change(a1, lambda n, x: x[:-1] + b'#' if n == 'screen/server.py' else x); w.close(); no('One byte of the screen program changed', 'changed', b.install, o)
    o, w = change(a1, lambda n, x: x.replace(b'3.10.1', b'3.99.1')); w.close(); no('A higher version written into it', 'signature', b.install, o)
    o, w = change(a1, lambda n, x: x); w.writestr('../../evil', 'x'); w.close(); no('A file more than signed', 'do not belong', b.install, o); open(d + '/half', 'wb').write(open(a1, 'rb').read()[:5000]); no('Half a download', 'whole update', b.install, d + '/half')
    ok('After all these the old version still runs', b.version() == '3.10.0' and b.state().get('state') is not None and os.listdir(R + '/versions') == ['3.10.0'])
    q = pack('3.11.0', main=d + '/main.bin'); no('A controller program needs its port', '--port', b.install, q); b.install(q, 'loaded.bin'); ok('Update with a program for the main controller', b.version() == '3.11.0' and open(d + '/loaded.bin', 'rb').read() == open(d + '/main.bin', 'rb').read())
    no('An older version, signed well', 'not newer', b.install, a1); no('The same version again', 'not newer', b.install, q); time.sleep(2); ok('Code, diary and key are where they were', set(before) <= set(os.listdir(R + '/data')) and os.path.exists(R + '/data/journal.csv'), sorted(os.listdir(R + '/data')))
    os.makedirs(d + '/broken'); shutil.copy(H + '/../hmi/index.html', d + '/broken'); open(d + '/broken/server.py', 'w').write('raise SystemExit(1)\n'); no('A signed version that does not start', 'back on 3.11.0', b.install, pack('3.12.0', hmi=d + '/broken')); ok('... and the screen is back', b.up(lambda q: q.get('age', 99) < 5) and b.version() == '3.11.0')
    b.state = lambda: dict(st(), state='DELIVER'); no('While the machine delivers', 'at work', b.install, pack('3.13.0', main=d + '/main.bin'), 'x.bin'); b.state = lambda: {}; no('Controller program with a silent controller', 'does not answer', b.install, pack('3.13.0', main=d + '/main.bin'), 'x.bin'); b.state = lambda: dict(rest(), prog=1) if st() else {}; no('The controller kept its old program', 'still runs program 1', b.install, pack('3.13.1', main=d + '/main.bin'), 'x.bin'); b.state = rest
    os.makedirs(R + '/versions/3.14.0.part'); b.install(pack('3.14.0')); ok('Power cut in the middle of the last update: the next try goes through', b.version() == '3.14.0'); b.back(); ok('Back to the version before', b.version() == '3.13.1' and b.up(lambda q: 'state' in q))
    # the later controller PLC-1: the same file, its own part, and first the sign that starts its loader
    import pty, termios; m1, s1 = pty.openpty(); tt = os.ttyname(s1); b.board = 'plc1'; b.loader = ['cp', 'FILE', d + '/loaded.elf']; open(d + '/plc1.elf', 'wb').write(os.urandom(80000)); zz = time.sleep; U.time.sleep = lambda x: zz(min(x, .5))
    b.install(pack('3.15.0', main=d + '/main.bin', plc1=d + '/plc1.elf'), tt); ok('PLC-1 gets its own program out of a file for both controllers, after the sign at 1,200 baud', open(d + '/loaded.elf', 'rb').read() == open(d + '/plc1.elf', 'rb').read() and termios.tcgetattr(s1)[4] == termios.B1200); U.time.sleep = zz
finally: subprocess.call(['sh', run, 'stop']); p.kill(); shutil.rmtree(d)
print('%d failed' % bad); os._exit(bool(bad))
