"""Out of the animal (mile one): nothing of ours to be seen left of the opening until it is shot out.   py tests/out.py  (four ways in, side by side) -> build/out_WAY.png"""
import subprocess, sys, os; sys.path.insert(0, 'tools'); import numpy as np, tall1, reel, script as Sc
from PIL import Image; from concurrent.futures import ThreadPoolExecutor
from paint import pack
SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; O = Sc.AT[0, 't'] + reel.at(0, 't', tall1.A0); N = 70
WAYS = dict(plain=[], drone=['poke drone 1', 'poke bubble 2'], held=['poke drone 1', 'down A', 'down Q', 'down SPACE'], burst=['poke gone 90'])
im = pack(np.load('build/f_tall1.npz')['img']).astype(np.uint8); BASE = Sc.AT[0, Sc.S.MODS[0].SEGS[0][0]]
def way(n):
    T = 'build/t/out_' + n; os.makedirs(T, exist_ok=True); j = O - 30
    L = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 1', 'poke mile0 0', 'frames 60', 'tap SPACE 4', 'until foes_draw 3000', 'until foes_draw 60', 'snowreset', 'poke jump %d' % (j & 255), 'poke jump+1 %d' % (j >> 8)]
    for i in range(30 + N): L += ['poke inv 0', 'poke shield 4'] + (['poke px 60', 'poke py 56'] if i < 22 else WAYS[n] if i == 22 else []) + ['until booms_draw 60'] + (['dump %s/%d.bin' % (T, i), 'screen %s/%d.png 1' % (T, i)] if i >= 24 else [])
    open(T + '.txt', 'w').write('\n'.join(L + ['snow', 'peek errors 1']) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', T + '.txt'], capture_output=True, text=True).stdout; bad = []; R = []; pics = []
    for i in range(24, 30 + N):
        d = np.fromfile('%s/%d.bin' % (T, i), np.uint8); cu = int(d[SY['cu']]) | int(d[SY['cu'] + 1]) << 8; k = cu - O; cam = int(d[SY['cam']]); b = int(d[SY['bufhi']]) << 8; q = d[b:b + 1792].reshape(56, 32); e = q != im[cu - BASE, cam:cam + 56]; R.append((k, int(d[SY['px']]), int(d[SY['py']]), cam, int(d[SY['gone']]), int(e.sum())))
        if 0 <= k < 30:
            line = max(7, int(tall1.rear(k) // 4))
            if e[:, :line].any(): bad.append((k, 'inside', int(e[:, :line].sum())))
            if k < 6 and e.any(): bad.append((k, 'seen too soon', int(e.sum())))
            if k == 16 and not e[:, line:].sum() > 20: bad.append((k, 'not out'))
        if -2 <= k < 34: pics.append(i)
    S = Image.new('RGB', (6 * 260, (len(pics) + 5) // 6 * 196)); [S.paste(Image.open('%s/%d.png' % (T, i)).convert('RGB').resize((256, 192)), (c % 6 * 260, c // 6 * 196)) for c, i in enumerate(pics)]; S.save('build/out_%s.png' % n); [os.remove(T + '/' + f) for f in os.listdir(T)]
    return '%-6s %s\n   (picture, x, y, camera, gone, bytes that are not the film) %s\n   %s' % (n, 'all well' if not bad and 'CRASH' not in o and len(pics) > 30 else 'WRONG %s' % bad[:6], [r for r in R if r[0] in (-2, 0, 4, 6, 8, 10, 12, 17, 20, 29, 50)], ' | '.join(l for l in o.splitlines() if 'snow' in l or 'errors' in l)[-160:])
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: print('\n'.join(ex.map(way, WAYS)))
