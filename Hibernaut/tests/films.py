"""py tests/films.py [case ...]    the films as they reach the glass, field by field: is every picture the painted one, every row in its own colours?  Does the card keep up?  Then the ways through: fire, menu, a slow card.  Six at a time"""
import sys, os, subprocess, zlib, time
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = ['tools', 'tests']
import cinema as Ci
S = lambda f: {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % f) if len(l.split()) == 2}
BASE = ['sdspc 64', 'sdlat 6000 500', 'sdspi 13']; N = [n for n, _ in Ci.SHOWN]
CARDS = {n: (n, BASE) for n in N}; CARDS.update(broken=('intro', ['sdspc 8', 'sdfrag 40', 'sdlat 6000 500']), vz200=('title', BASE + ['machine vz200']))
def fields(raw):
    """-> v 64 x 128, css, for every field"""
    b = zlib.decompress(open(raw, 'rb').read(), -15); w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little'); p = 10; out = []; P = Ci.P.reshape(8, 3).astype(int); m = np.zeros(256, np.uint8)
    while b[p] != 255:
        if b[p] == 2: m[b[p + 1]] = ((P - np.array(list(b[p + 2:p + 5]))) ** 2).sum(1).argmin(); p += 5
        elif b[p] == 1: out.append(m[np.frombuffer(b, np.uint8, w * h, p + 1).reshape(h, w)[1::h // 64, 1::w // 128]]); p += 1 + w * h
        else: out.append(out[-1]); p += 1
    return np.array(out)
def start(card, more=()):
    return ['sdsave off', 'sdstrict on', *card, 'sd release', 'sym build/main.sym', 'crash', *more, 'vz release/HIBERNAU.VZ', 'until BUF 3000' if 0 else 'until films_go 3000']
def run(script): return subprocess.run(['../VZonPC/vzemu.exe', '-i'], input='\n'.join(script) + '\nquit\n', stdout=-1, stderr=-2, text=True).stdout
def film(case):
    n, card = CARDS[case]; m = dict(Ci.SHOWN)[n]; k = N.index(n); raw = 'build/t/film_%s.raw' % case; o = run(start(card) + ['poke filmat %d' % k, 'sym build/player.sym', 'until arm 400', 'video ' + os.path.abspath(raw), 'wav build/t/film_%s.wav' % case, 'frames %d' % (2 * m + (90 if case == 'broken' else 2)), 'peek pkt 2', 'peek stalls 2', 'videoend', 'wavend', 'sdhits'])
    f = fields(raw); os.remove(raw); z = np.load('build/films/%s.npz' % n); want = z['v'] | z['c'][:, :, None] << 2; at = 0; bad = []
    if n == 'menu': f[:, :32, Ci.MARK_X:Ci.MARK_X + 4] = want[0, 0, 0]; want[:, :32, Ci.MARK_X:Ci.MARK_X + 4] = want[0, 0, 0]                 # (the mark is the player's)
    for i in range(m):
        hit = next((j for j in [at, at + 1, at - 1, *range(at + 2, at + 14)] if 0 <= j < len(f) and (f[j] == want[i]).all()), None)
        if hit is None: j = min(range(min(at, len(f) - 1), min(at + 6, len(f))), key=lambda j: (f[j] != want[i]).sum()); bad.append((i, int((f[j] != want[i]).sum()), sorted({int(y) for y in np.nonzero(f[j] != want[i])[0]})[:3])); at += 2
        else: at = hit + 2
    return '%-7s %4d pictures, wrong %d %s  fields %d for %d  %s' % (case, m, len(bad), bad[:6], at, 2 * m, ' '.join(o.split('\n')[-12:])[-330:])
if __name__ == '__main__':
    os.makedirs('build/t', exist_ok=True)
    if len(sys.argv) == 2: print(film(sys.argv[1])); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: [print(o, flush=True) for o in ex.map(lambda c: subprocess.run([sys.executable, 'tests/films.py', c], stdout=-1, stderr=-2, text=True).stdout.strip()[-900:], sys.argv[1:] or CARDS)]
