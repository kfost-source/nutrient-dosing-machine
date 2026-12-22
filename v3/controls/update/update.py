#!/usr/bin/env python3
"""Signed updates for the Nutrient Dosing Machine Version 3. Runs on the screen computer. Python standard library and the openssl program only.
  update.py newkey KEYDIR                        once, on a computer that is never on the machine: makes the secret key and the public key
  update.py pack KEYDIR VERSION OUT.ndm3 [--main main.bin] [--safety safety.bin] [--plc1 plc1.elf]      packs and signs the screen program and, if given, the built controller programs
  update.py check FILE.ndm3                      says what is in it and whether its signature is good. Changes nothing
  update.py install FILE.ndm3 [--port DEVICE] [--board plc1]   installs it while the machine rests
  update.py back                                 returns the screen program to the version before
Nothing is read from a package before its signature fits the public key on this computer. An older or equal version is refused. No key comes with the project: every owner makes one.
The controller of the prototype itself loads whatever comes through its USB socket, so this check guards the usual way, not a person with a laptop at the open box. The processor of PLC-1 can check a second signature by itself, see README."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request, zipfile
H = os.path.dirname(os.path.abspath(__file__)); PART = {'main': 'program/main.bin', 'safety': 'program/safety.bin', 'plc1': 'program/plc1.elf'}; SCREEN = ['server.py', 'index.html']
class No(Exception): pass
def ver(v):
    if not re.fullmatch(r'\d{1,4}\.\d{1,4}\.\d{1,4}', v): raise No('A version has three numbers, like 3.10.0.')
    return tuple(map(int, v.split('.')))
def ssl(*a):
    try: return subprocess.run(['openssl', *a], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError: raise No('The openssl program is missing on this computer.')
def newkey(d):
    s, p = d + '/secret_key.pem', d + '/update_key.pem'; os.makedirs(d, mode=0o700, exist_ok=True)
    if os.path.exists(s): raise No('There is a key already. A second one would lock out every machine that knows the first.')
    old = os.umask(0o077)
    try: r = subprocess.run(['openssl', 'genpkey', '-algorithm', 'ed25519', '-aes-256-cbc', '-out', s])                              # openssl itself asks for the password of the key, twice
    finally: os.umask(old)
    if r.returncode or subprocess.run(['openssl', 'pkey', '-in', s, '-pubout', '-out', p]).returncode: raise No('No key was made.')
    print('Copy update_key.pem to the screen computer. Keep secret_key.pem off every machine, with a copy in a second place: without it no update can be made.')
def pack(d, version, out, main=None, safety=None, plc1=None, hmi=H + '/../hmi', passin=()):
    ver(version); f = {'screen/' + n: open(hmi + '/' + n, 'rb').read() for n in SCREEN}
    for k, p in (('main', main), ('safety', safety), ('plc1', plc1)):
        if p: f[PART[k]] = open(p, 'rb').read()
    n = int(re.search(r'PROGRAM = (\d+)', open(H + '/../firmware/machine.h').read())[1])
    m = json.dumps({'product': 'ndm3', 'version': version, 'program': n, 'files': {k: {'size': len(b), 'sha256': hashlib.sha256(b).hexdigest()} for k, b in f.items()}}, indent=1, sort_keys=True).encode()
    with tempfile.TemporaryDirectory() as t:
        open(t + '/m', 'wb').write(m); r = subprocess.run(['openssl', 'pkeyutl', '-sign', '-rawin', '-inkey', d + '/secret_key.pem', '-in', t + '/m', '-out', t + '/s', *passin])
        if r.returncode: raise No('It could not be signed.')
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('manifest.json', m); z.writestr('manifest.sig', open(t + '/s', 'rb').read())
            for k, b in f.items(): z.writestr(k, b)
def unpack(path, key):
    """The contents, only if everything fits: signature first, then size and check sum of each file, and not one file more."""
    if not os.path.exists(key): raise No('This computer has no public key yet, so no update can be trusted. See README.')
    try:
        with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as t:
            def take(n, most):
                with z.open(n) as f: b = f.read(most + 1)
                if len(b) > most: raise No('A file in it is larger than it says.')
                return b
            m, s = take('manifest.json', 20000), take('manifest.sig', 200); open(t + '/m', 'wb').write(m); open(t + '/s', 'wb').write(s)
            if ssl('pkeyutl', '-verify', '-rawin', '-pubin', '-inkey', key, '-in', t + '/m', '-sigfile', t + '/s').returncode: raise No('The signature is not good. This file does not come from the owner of the key, or it was damaged.')
            d = json.loads(m); ver(d['version'])
            if d['product'] != 'ndm3': raise No('This is an update for something else.')
            if sorted(z.namelist()) != sorted(['manifest.json', 'manifest.sig', *d['files']]) or not set(d['files']) <= {'screen/' + n for n in SCREEN} | set(PART.values()): raise No('It holds files that do not belong in it.')
            f = {}
            for n, i in d['files'].items():
                b = take(n, int(i['size']))
                if len(b) != i['size'] or hashlib.sha256(b).hexdigest() != i['sha256']: raise No('A file in it was changed.')
                f[n] = b
            return d, f
    except (zipfile.BadZipFile, KeyError, ValueError, OSError, RuntimeError, NotImplementedError) as e: raise No('This is not a whole update file: %s' % e)
def touch(port):
    """PLC-1 starts its loader when a computer opens its port at 1,200 baud and closes it again. It refuses while the machine works."""
    import termios
    f = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); a = termios.tcgetattr(f); a[4] = a[5] = termios.B1200; a[2] |= termios.HUPCL; termios.tcsetattr(f, termios.TCSANOW, a); os.close(f); time.sleep(3)
class Box:
    """The screen computer: root/versions/3.10.0/ holds one version, root/current points to the one in use, root/data/ holds the code, the diary and the public key and is never touched."""
    def __init__(s, root, url, stop, start, loader, wait=30, board='main'): s.root, s.url, s.stop, s.start, s.loader, s.wait = root, url, stop, start, loader, wait; s.key = root + '/data/update_key.pem'; s.cur = root + '/current'; s.board = board
    def version(s): return os.path.basename(os.readlink(s.cur)) if os.path.islink(s.cur) else '0.0.0'
    def state(s):
        try: return json.load(urllib.request.urlopen(s.url + '/state', timeout=3))
        except (OSError, ValueError): return {}
    def point(s, v):
        t = s.cur + '.new'
        if os.path.lexists(t): os.remove(t)
        os.symlink('versions/' + v, t); os.replace(t, s.cur); fd = os.open(s.root, os.O_RDONLY); os.fsync(fd); os.close(fd)                   # one step for the disk: after a power cut it is the old one or the new one
    def run(s, c, why):
        if subprocess.run(c, shell=isinstance(c, str)).returncode: raise No(why)
    def up(s, good):
        t = time.monotonic() + s.wait
        while time.monotonic() < t:
            if good(s.state()): return True
            time.sleep(.5)
        return False
    def install(s, path, port=None):
        d, f = unpack(path, s.key); v, old = d['version'], s.version()
        if ver(v) <= ver(old): raise No('Version %s is in use. %s is not newer, so it stays out.' % (old, v))
        q = s.state(); load = [k for k in PART if PART[k] in f and (k == 'safety' or k == s.board)]
        if q and q.get('age', 99) < 5 and q.get('state') not in ('IDLE', 'PARK', 'HOLD'): raise No('The machine is at work. Try again when it waits.')
        if s.board in load and (not q or q.get('age', 99) >= 5): raise No('The controller does not answer, so nobody can tell whether the machine rests. Look at the cable first.')
        if s.board in load and not port: raise No('This update has a program for the main controller. Say --port and the name of its USB port.')
        n = s.root + '/versions/' + v; t = n + '.part'
        for x in (t, n):
            if os.path.isdir(x): shutil.rmtree(x)                                             # left over from an update that did not finish; never the version in use, that is older
        os.makedirs(t)
        for k, b in f.items():
            with open(t + '/' + os.path.basename(k), 'wb') as o: o.write(b); o.flush(); os.fsync(o.fileno())
        os.rename(t, n); s.run(s.stop, 'The screen program could not be stopped.')
        try:
            if s.board in load and s.board == 'plc1': touch(port)
            if s.board in load: s.run([x.replace('PORT', port).replace('FILE', n + '/' + os.path.basename(PART[s.board])) for x in s.loader], 'The controller did not take the program. Its outputs are off until it has a whole one: try again.')
            s.point(v)
        finally: s.run(s.start, 'The screen program could not be started.')
        if not s.up(lambda q: bool(q) and (not port or q.get('age', 99) < 5)):
            if old != '0.0.0': s.run(s.stop, 'stop'); s.point(old); s.run(s.start, 'start')
            raise No('The new version did not come up. The screen program is back on %s.' % old)
        q = s.state()
        if s.board in load and q.get('prog') != d['program']: raise No('The controller still runs program %s, not %s. Load it again.' % (q.get('prog'), d['program']))
        return 'Version %s is in use.' % v + (' The safety controller has a socket of its own: join it to this computer and load %s/safety.bin.' % n if 'safety' in load else '')
    def back(s):
        old = s.version(); l = sorted((x for x in os.listdir(s.root + '/versions') if re.fullmatch(r'[\d.]+', x) and ver(x) < ver(old)), key=ver)
        if not l: raise No('There is no version before this one.')
        s.run(s.stop, 'The screen program could not be stopped.'); s.point(l[-1]); s.run(s.start, 'The screen program could not be started.'); return 'The screen program is back on %s. The controllers keep their program.' % l[-1]
if __name__ == '__main__':
    a = argparse.ArgumentParser(description='Signed updates'); a.add_argument('what', choices=['newkey', 'pack', 'check', 'install', 'back']); a.add_argument('rest', nargs='*'); a.add_argument('--main'); a.add_argument('--safety'); a.add_argument('--plc1'); a.add_argument('--board', choices=['main', 'plc1'], default='main'); a.add_argument('--port'); a.add_argument('--root', default='/opt/ndm3'); a.add_argument('--url', default='http://127.0.0.1:8080'); a = a.parse_args()
    b = Box(a.root, a.url, 'systemctl stop ndm3', 'systemctl start ndm3', ['picotool', 'load', '--verify', '--execute', 'FILE', '-t', 'elf'] if a.board == 'plc1' else ['arduino-cli', 'upload', '--fqbn', 'arduino:mbed_opta:opta', '--port', 'PORT', '--input-file', 'FILE'], board=a.board)
    try:
        if a.what == 'newkey': newkey(*a.rest)
        elif a.what == 'pack': pack(*a.rest, main=a.main, safety=a.safety, plc1=a.plc1)
        elif a.what == 'check': d, f = unpack(a.rest[0], b.key); print('The signature is good. Version %s with %s. In use: %s.' % (d['version'], ', '.join(sorted(f)), b.version()))
        elif a.what == 'install': print(b.install(a.rest[0], a.port))
        else: print(b.back())
    except No as e: sys.exit(str(e))
    except (TypeError, IndexError): sys.exit(__doc__)
