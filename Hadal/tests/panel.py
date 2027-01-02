"""The line under the films: is every letter there, a few seconds after a film with recorded sound has begun?  At the title, on the test screens, at CARRY ON?, for several cards."""
import subprocess, os, re, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}
CASE = dict(title=['frames 200'], title2=['frames 2500'], tests=['tap T 4', 'until reel.shown 300', 'frames 200'], cont=['tap SPACE 4', 'frames 60', 'tap SPACE 4', 'until picture 900', 'poke ships 1', 'poke shield 1', 'poke inv 0', 'poke overt 50', 'frames 5', 'until reel.shown 900', 'frames 200'])
def one(a):
    nm, card = a; f = 'build/t/pan_%s_%s' % (nm, card); open(f + '.txt', 'w').write('\n'.join(['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat %s' % ('6000 500' if card < 100 else '30000 1500'), 'sdspi %d' % (card % 100), 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 900', *CASE[nm], 'peek panwant 32', 'peek panhas 32', 'peek errors 1', 'peek rlate 1', 'snow', 'screen %s.png 1' % f]) + '\n')
    o = subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; g = {k: re.findall(r'(?m)^%s \w+: (.*)' % k, o) for k in ('panwant', 'panhas', 'errors', 'rlate')}
    w, h = (g[k][0].split() if g[k] else [] for k in ('panwant', 'panhas')); from PIL import Image; import numpy as np; I = np.array(Image.open(f + '.png').convert('RGB')).astype(int); y = I.shape[0] * 7 // 8; low = I[y + I.shape[0] // 32:]; ink = (abs(low - low[-1, 0]).sum(2) > 60).mean()
    ok = len(w) == 32 and w == h and ink > .05; return ok, '%-7s card %3d: %s  %s of 32 letters there, ink %.2f, left out %s, errors %s' % (nm, card, 'ok ' if ok else 'BAD', sum(p == q for p, q in zip(w, h)), ink, g['rlate'], g['errors'])
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex: R = list(ex.map(one, [(n, c) for n in CASE for c in (13, 14, 114)]))
    print('\n'.join(r[1] for r in R)); print('all well' if all(r[0] for r in R) else 'BAD')
