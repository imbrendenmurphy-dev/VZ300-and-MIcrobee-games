"""Can whatever is hidden be reached, and shot at?  And is a lantern kept over power off?  (on the copy of the card in build/t/sd that tests/log.py makes)"""
import sys, os, re, subprocess, shutil
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import numpy as np, script as Sc, stages as S
z = np.load('build/world.npz'); hi, lo = z['high'], z['low']; import more1; ev = None; bad = 0
c = Sc.cells(z['sol']); ct = z['tsol'].reshape(Sc.TN, 56, 2, 32, 4).mean((2, 4)) >= .5; tb = z['thigh'] | z['tlow']; tall = lambda q: Sc.T0 <= q < Sc.T0 + Sc.TN; cell = lambda q: ct[q - Sc.T0] if tall(q) else c[q]; way = lambda q: tb[q - Sc.T0] if tall(q) else hi[q] | lo[q]
for m in range(6):
    for clip, L in S.HIDE[m].items():
        for t, k, y in L:
            p = Sc.AT[m, clip] + t; r = min((sum(cell(p + j)[yy // 2:(yy + 11) // 2 + 1, (63 - j) // 2:min(32, (75 - j) // 2)].sum() for j in range(4, 56, 2)) + abs(yy - y) * .15, yy) for yy in range(6, 98 if tall(p) else 42, 2)); yy = r[1]; n = 0
            for j in range(20, 60):
                bk = way(p + j); X = np.arange(Sc.NX) * 2; Y = np.arange(bk.shape[1]) * 2; x0 = 2 * (63 - j) + 5; near = (abs(X + 10 - x0) <= 16)[:, None] & (abs(Y - yy) <= 10)[None]; n += (bk & near).any()
            bad += n < 12; print('mile %d %s %d: %s at row %d, %d of 40 pictures in reach%s' % (m + 1, clip, t, 'WHSDBRL*'[k - 1], yy, n, '' if n >= 12 else '  TOO FEW'))
def run(*c): open('build/t/hid.txt', 'w').write('\n'.join(['sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sd build/t/sd', 'sym build/main.sym', 'crash', 'vz build/t/sd/HADAL.VZ', 'until reel.shown 9000', 'frames 30', *c, 'peek lights 1']) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/hid.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; return [int(q, 16) for q in re.findall(r'lights \w+: (\w+)', o)]
if not os.path.exists('build/t/sd'): os.makedirs('build/t/sd')
[shutil.copy('release/' + f, 'build/t/sd') for f in ('HADAL.VZ', 'HADAL.DAT')]; go = lambda m: ['poke reach 6', 'poke mile0 %d' % (m - 1), 'tap SPACE 4', 'until picture 200', 'frames 30']; have = ['until take_ 0'] and ['until pod_take 6', 'poke pod 7', 'peek px 2']
def take(m, end): q = Sc.AT[m - 1, 'x'] + Sc.LEN[m - 1, 'x'] - 40; return [*go(m), 'until forward 6', 'poke cu %d' % (q & 255), 'poke cu+1 %d' % (q >> 8), 'until pod_take 6', 'poke px 14', 'poke py 20', 'poke pody 20', 'poke pod+1 8', 'poke pod 7', 'frames 12', 'peek lights 1', 'screen build/t/hid.png 1', 'frames %d' % end]
a = run(*take(3, 420)); b = run(); print('found in mile 3:', a, '; switched on again:', b); d = run(*take(5, 420)); e = run(); print('and in mile 5:', d, '; again:', e); assert a == [4, 4] and b == [4] and d == [20, 20] and e == [20] and not bad; print('all well')
