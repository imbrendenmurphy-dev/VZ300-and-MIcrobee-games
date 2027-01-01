"""Pictures from the easel (tools/easel/*.cs): built with the C# compiler that is part of Windows, painted once, kept in build/ink until what draws them changes.
   get(shot, n, f) -> picture, colour sets, anchors      py tools/easel.py SHOT N [count] [cols] [scale] [first last]: a sheet, build/t/ez_SHOT.png"""
import numpy as np, os, sys, glob, subprocess, hashlib, re, functools
CSC = os.environ.get('WINDIR', 'C:/Windows') + '/Microsoft.NET/Framework64/v4.0.30319/csc.exe'; EXE = 'build/easel.exe'; Z = 8192 + 64 + 96
NEEDS = dict(Ends=('Rooms', 'Tales', 'Vista', 'Title'), Load=('Flesh', 'Rooms'), Nights=('Title',), Tales=('Vista', 'Title'), Titan=('Vista', 'Title'), Flight=('Vista', 'Title'), Ride=('Flight', 'Vista', 'Title'), Flesh=('Rooms',), Vista=('Title',))          # what each file builds on, besides Core and Props
def files(): return sorted(glob.glob('tools/easel/*.cs'))
@functools.lru_cache(None)
def where():
    """which file each shot is in, and a key that changes when its painting would"""
    t = {f: open(f, 'rb').read() for f in files()}; core = b''.join(v for f, v in t.items() if os.path.basename(f) in ('Core.cs', 'Props.cs')); o = {}
    for f, v in t.items():
        for m in re.finditer(rb'public class (\w+) *: *\w+', v): o[m[1].decode()] = hashlib.md5(core + b''.join(t['tools/easel%s%s.cs' % (q, x)] for q in '/\\' for x in NEEDS.get(os.path.basename(f)[:-3], ()) if 'tools/easel%s%s.cs' % (q, x) in t) + v).hexdigest()
    return o
def build():
    s = files(); k = hashlib.md5(b''.join(open(f, 'rb').read() for f in s)).hexdigest()
    if os.path.exists(EXE) and os.path.exists(EXE + '.key') and open(EXE + '.key').read() == k: return
    r = subprocess.run([CSC, '-nologo', '-optimize+', '-platform:x64', '-out:' + EXE.replace('/', '\\')] + [f.replace('/', '\\') for f in s], stdout=-1, text=True); print(r.stdout[-3000:], end=''); assert r.returncode == 0, 'the easel does not build'
    open(EXE + '.key', 'w').write(k)
STEP = int(os.environ.get('EASELSTEP', 1))         # a look beforehand: only every so manyth picture, kept apart
def run(name, n, out, *more): subprocess.check_call([os.path.abspath(EXE), name, str(n), out, *map(str, more)])
PLATES = dict(Load=4, Unearth=105, Crash=145, Vale=175, Near=125, Eye=75, Dawn=275, Desk=150, PRidge=135, Glass=95, Age0=118, Age1=118, Age2=118, Age3=124, Shaft=480, HeartD=480, PHome=105, Bed=125, PStir=115, PLeaves=135, Lapse=140, Bell=75, Lids=180, Spiral=85, CrownUp=135, Breath=215, Heart=85,
              Palm=190, Dreamy=158, PBrow=92, PSing=130, PHush=105, Years=150, PLast=95, Peep=105, Rise=140, Steps=160, SeaWalk=175, Isle=80, Clang=45, Glare=75, Wrath=200, Foot=80, FlyGreen=480, FlyGrey=480, FlyCrown=480, FlyGone=480, RideGreen=2400, RideGrey=2400, RideCrown=2400, RideGone=2400)
DATA = dict(Rise='bones_rise', SeaWalk='bones_sea', Wrath='bones_wrath', FlyGreen='way_green', FlyGrey='way_grey', FlyCrown='way_crown', FlyGone='way_gone', **{'Ride' + n.capitalize(): 'way_ride_%s bird_ride_%s' % (n, n) for n in ('green', 'grey', 'crown', 'gone')})
def prepare():
    """whatever the films need from here, before they are put together"""
    import giant, scenes6, scenes8; giant.write(); scenes6.ways(); scenes8.ways(); need(PLATES.items())
def need(shots):
    """paint whatever of these (name, n) is not there yet"""
    for name, n in shots:
        k = '%s %d' % (where()[name], n);
        if name in DATA: k += ' ' + hashlib.md5(b''.join(open('build/ink/%s.bin' % q, 'rb').read() for q in DATA[name].split())).hexdigest() + (open('build/relief.npz.key').read() if name[:3] in ('Fly', 'Rid') else '')
        p = 'build/ink/%s%s' % ('_s%d_' % STEP if STEP > 1 else '', name); k += ' %d' % STEP if STEP > 1 else ''
        if os.path.exists(p + '.key') and open(p + '.key').read() == k and os.path.getsize(p + '.bin') == len(range(0, n, STEP)) * Z: continue
        os.makedirs('build/ink', exist_ok=True); build(); run(name, n, p + '.bin', 0, STEP); open(p + '.key', 'w').write(k); print('painted', name, n, flush=True)
@functools.lru_cache(8)
def _map(name): return np.fromfile('build/ink/%s%s.bin' % ('_s%d_' % STEP if STEP > 1 else '', name), np.uint8).reshape(-1, Z)
def split(b): return b[:8192].reshape(64, 128).copy(), b[8192:8256].copy(), b[8256:].copy().view(np.float32).reshape(8, 3)
def get(name, f): m = _map(name); return split(m[min(len(m) - 1, f // STEP)])
def stamp(): return hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(f for f in glob.glob('build/ink/*.key') if os.path.basename(f)[0] != '_'))).hexdigest().encode()
PAL = np.array([[[48, 210, 0], [193, 229, 0], [60, 60, 180], [150, 50, 50]], [[190, 200, 175], [70, 175, 115], [200, 75, 240], [212, 128, 0]]], np.uint8)
def rgb(I, c): return PAL[np.broadcast_to(np.asarray(c, int).reshape(-1, 1) if np.ndim(c) else c, I.shape), I]
def sheet(pics, out, cols=4, z=4):
    from PIL import Image; im = [np.pad(rgb(I, c).repeat(z, 0).repeat(z, 1)[:, ::1], ((0, 4), (0, 4), (0, 0))) for I, c in pics]; im += [im[0] * 0] * (-len(im) % cols)
    g = np.concatenate([np.concatenate(im[r:r + cols], 1) for r in range(0, len(im), cols)]); a = Image.fromarray(g); a.resize((a.width, int(a.height * 1.5)), 0).save(out)
if __name__ == '__main__':
    a = sys.argv; name = a[1]; n = int(a[2]); k = int(a[3]) if len(a) > 3 else 12; co = int(a[4]) if len(a) > 4 else 4; z = int(a[5]) if len(a) > 5 else 3; f0 = int(a[6]) if len(a) > 6 else 0; f1 = int(a[7]) if len(a) > 7 else n - 1; build(); st = max(1, (f1 - f0) // max(1, k - 1)); import time; t = time.time()
    run(name, n, 'build/ink/_try_%s.bin' % name, f0, st, f0 + st * (k - 1)); b = np.fromfile('build/ink/_try_%s.bin' % name, np.uint8).reshape(-1, Z); print('%s: %d pictures in %.1f s' % (name, len(b), time.time() - t)); sheet([split(q)[:2] for q in b], 'build/t/ez_%s.png' % name, co, z)
