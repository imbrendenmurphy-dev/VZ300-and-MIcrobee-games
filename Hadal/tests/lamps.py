"""The six lost lanterns, each in its place: seen, heard, found by the sonar, taken.   py tests/lamps.py  (side by side) -> build/lamps.png"""
import subprocess, sys, os, re; sys.path.insert(0, 'tools'); import numpy as np, script as Sc, stages as S
from PIL import Image; from concurrent.futures import ThreadPoolExecutor
SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; CH = S.FXORDER.index('CHIME') + 2 if hasattr(S, 'FXORDER') else __import__('score').FXORDER.index('CHIME') + 2
AT = [next((c, t, y) for c, L in S.HIDE[m].items() for t, k, y in L if k == 7) for m in range(6)]
def way(m):
    c, t, y = AT[m]; j = Sc.AT[m, c] + t - 12; T = 'build/t/lamp%d' % m; os.makedirs(T, exist_ok=True); L = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % m, 'frames 60', 'tap SPACE 4', 'until foes_draw 3000', 'poke jump %d' % (j & 255), 'poke jump+1 %d' % (j >> 8), 'poke lights %d' % (63 >> 1 & ~(1 << m)), 'snowreset']
    for i in range(125):
        L += ['poke inv 200', 'poke shield 4', 'poke py %d' % (y - 2 & ~1)] + (['down S'] if i == 62 else ['up S'] if i == 66 else ['poke nfoes 0']) + (['poke px 50'] if i > 66 else ['poke px 4']) + ['until panel_play 1' if 0 else 'until shaken 60', 'dump %s/%d.bin' % (T, i)] + (['screen %s/%d.png 1' % (T, i)] if i in (20, 30, 38, 100) else [])
    open(T + '.txt', 'w').write('\n'.join(L + ['snow', 'peek errors 1']) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', T + '.txt'], capture_output=True, text=True).stdout; G = []; rings = 0; was = False; R = []
    for i in range(125):
        d = np.fromfile('%s/%d.bin' % (T, i), np.uint8); g = lambda s: int(d[SY[s]]); on = g('sfxpri') == CH and g('sfxp') + 256 * g('sfxp') and g('sfxp+1' if 0 else 'sfxp') is not None and d[SY['sfxp'] + 1] > 0; rings += on and not was; was = bool(on); G.append((g('hid'), g('pod')))
    lit = int(d[SY['lights']]); [os.remove('%s/%d.bin' % (T, i)) for i in range(125)]; seen = sum(h == 7 for h, _ in G); pod = any(p == 7 for _, p in G)
    ok = seen > 30 and rings >= 2 and lit >> m & 1 and 'CRASH' not in o
    return 'mile %d %s: there %d pictures, rang %d times, brought out %s, lights %s  %s' % (m + 1, c, seen, rings, pod, bin(lit), 'ok' if ok else 'WRONG' + o[-200:])
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as ex: r = list(ex.map(way, range(6)))
    S_ = Image.new('RGB', (4 * 260, 6 * 196)); [S_.paste(Image.open('build/t/lamp%d/%d.png' % (m, i)).convert('RGB').resize((256, 192)), (x * 260, m * 196)) for m in range(6) for x, i in enumerate((20, 30, 38, 100))]; S_.save('build/lamps.png'); print('\n'.join(r)); print('all well' if all(q.endswith('ok') for q in r) else 'WRONG')
