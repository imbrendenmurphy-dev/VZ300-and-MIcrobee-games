"""py tools/test/demosteer.py release build [track ...]   the demo on each track, every picture: how much its steering and the view's lean wobble, how it drives"""
import subprocess, sys, pickle; sys.path.insert(0, 'tools/test')
from boot import BOOT
from concurrent.futures import ThreadPoolExecutor
REL = sys.argv[1]; SY = sys.argv[2]; TR = [int(a) for a in sys.argv[3:]] or list(range(1, 16))
sym = {l.split()[1]: int(l.split()[0], 16) for l in open(SY + '/glide.sym') if len(l.split()) == 2}
s8 = lambda v: v - 256 if v > 127 else v
def run(t):
    p = subprocess.Popen(['../../VZonPC/vzemu.exe', '-i'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    def do(x):
        p.stdin.write(x + '\n'); p.stdin.flush(); b = ''
        while True:
            l = p.stdout.readline()
            if not l: raise SystemExit('stopped: ' + b)
            if l.strip() == '.': return b
            b += l
    def pk(n, c): return [int(x, 16) for x in do('peek %s %d' % (n, c)).split(':')[1].split()]
    for c in ['sdsave off', 'sd ' + REL, 'sym %s/crew.sym' % SY, 'sym %s/extra.sym' % SY, 'sym %s/fe.sym' % SY, 'sym %s/glide.sym' % SY, 'sdlat 6000 500', 'crash', 'vz %s/VMAX.VZ' % REL, *BOOT, 'frames 60', 'poke demotrk %d' % ((t - 2) % 15), 'poke idles 1', 'poke idlebars 15', 'until demo_race 600']: do(c)
    lo = sym['racevars']; T = []
    for k in range(720):
        if 'NOT' in do('until demo_drive 60'): break
        R = pk('racevars', 29); g = lambda n, o=0: R[sym[n] - lo + o]; L = pk('lean', 1)[0]; b = pk('bend', 1)[0]
        T.append((g('state'), s8(g('steer')), s8(L), s8(b), s8(g('plat')), g('pspd') | g('pspd', 1) << 8, g('pdist') | g('pdist', 1) << 8, g('rank'), g('lap')))
        if k == 300: do('screen build/ds%d.png 1' % t)
    e = do('peek errors'); after = do('until title_page 200'); do('frames 60'); do('screen build/dt%d.png 1' % t); tr = pk('track', 1)[0], pk('spk', 1)[0]; c = do('crash'); p.stdin.close(); p.wait(); return t, T, tr, e.strip(), c.strip()
def flips(v):
    d = [b - a for a, b in zip(v, v[1:])]; last = 0; n = 0
    for x in d:
        if x and last and (x > 0) != (last > 0): n += 1
        if x: last = x
    return n
with ThreadPoolExecutor(7) as ex: A = list(ex.map(run, TR))
pickle.dump(A, open('build/ds_%s.pkl' % SY.replace('/', '_'), 'wb'))
tot = {}
for t, T, tr, e, c in A:
    R = [x for x in T if x[0] == 1]; out = []
    for nm, lo_, hi in (('slow', 0, 500), ('mid', 500, 750), ('fast', 750, 9999)):
        seg = []; cur = []
        for x in R:
            if lo_ <= x[5] < hi: cur.append(x)
            elif cur: seg.append(cur); cur = []
        if cur: seg.append(cur)
        n = sum(map(len, seg)); fs, fl = (sum(flips([x[i] for x in s]) for s in seg) for i in (1, 2)); q = tot.setdefault(nm, [0, 0, 0]); q[0] += n; q[1] += fs; q[2] += fl
        out.append('%s %3d pics, turns/s steer %4.1f lean %4.1f' % (nm, n, fs * 25 / max(1, n), fl * 25 / max(1, n)))
    print('%2d %3d pics %s | wall %d, rank %d, lap %d+%d, mean speed %d | then track %d spk %02X %s %s' % (t, len(R), ' | '.join(out), sum(abs(x[4]) >= 43 for x in R), R[-1][7], R[-1][8], R[-1][6], sum(x[5] for x in R) / len(R), tr[0] + 1, tr[1], e, c[:40]))
print({k: 'steer %.1f lean %.1f a second' % (v[1] * 25 / max(1, v[0]), v[2] * 25 / max(1, v[0])) for k, v in tot.items()})
