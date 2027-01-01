"""Digging: on each of the three spots and just beside it, facing all four ways, is it found?  And from too far away, not?   py tests/dig.py"""
import subprocess, sys, re; from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = ['tools']; import paint as P
def run(j):
    n, dx, dy, f = j; x, y = P.SPOTS[n]; x += dx; y += dy; L = 'build/t/dig_%d_%d_%d_%d' % j
    c = ['sdsave off', 'sdstrict on', 'sym build/main.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'crash $7800', 'sd release', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 60'] + ['tap SPACE 8', 'frames 60'] * 4
    c += ['poke hlife 4', 'poke quest %d' % (2 * n + 1), 'poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy %d' % (y & 255), 'poke hy+1 %d' % (y >> 8), 'poke hdir %d' % f, 'frames 3', 'peek hdir', 'tap SPACE 8', 'frames 40', 'peek quest', 'peek errors']
    open(L + '.txt', 'w').write('\n'.join(c) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', L + '.txt'], stdout=-1, stderr=-2, text=True).stdout; m = re.findall(r'^quest \w+: (\w\w)', r, re.M)
    return j, 'CRASH' not in r and bool(m) and int(m[-1], 16) == 2 * n + 2, m
J = [(n, dx, dy, f) for n in range(3) for dx, dy in ((0, 0), (0, -2), (8, 5), (-9, -4)) for f in range(4)]; FAR = [(n, 60, 0, f) for n in range(3) for f in range(4)]
with ThreadPoolExecutor(5) as e: o = list(e.map(run, J + FAR))
bad = [x for x in o if x[1] != (x[0][1] != 60)]; print(len(o) - len(bad), 'of', len(o), 'as they should be'); [print('BAD', x) for x in bad]
