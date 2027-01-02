"""How evenly is the speaker looked at while a film plays?  A look is due every 207 T; tools/song.py takes them to be even, and up to half a look out does no harm.
Measured at several places of the title's round: how far out each of a picture's 1,024 looks is, looks left out or made twice, how long the first pulse is (69 T).
py tests/profile.py      CARD='sdspc 64|sdlat 6000 500' AT=2,20,45"""
import subprocess, os, re, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L = re.compile(r'write 68\w\w=(\w\w) pc=(\w+) \S* frame (\d+) line (\d+) t (\d+) BC=(\w+) DE=(\w+) HL=(\w+)'); RING, PAGES, TAB = 0xCC, 8, 0xD4
def one(at):
    f = 'build/t/profile_%d.txt' % at; open(f, 'w').write('\n'.join(['sdsave off', *os.environ.get('CARD', 'sdspc 64|sdlat 6000 500').split('|'), 'sd release', 'sym build/main.sym', 'vz release/HADAL.VZ', 'until reel.shown 900', 'frames %d' % (at * 50), 'watch 0x6800 0x6FFF regs', 'frames 30', 'watch off']) + '\n')
    o = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; W = [((int(c) * 310 + int(d)) * 228 + int(e), int(p, 16), int(bc, 16), int(hl, 16)) for a, p, c, d, e, bc, _, hl in L.findall(o)]; K = []; X = []; i = 0
    while i + 1 < len(W):
        if W[i + 1][0] - W[i][0] < 100: K.append(W[i]); X.append(W[i + 1][0] - W[i][0]); i += 2
        else: i += 1
    n = np.array([((k[3] >> 8) - RING) * 1024 + ((k[2] >> 8) - TAB) % 8 // 2 * 256 + (k[3] & 255) if not 0x8000 <= k[1] < 0x9000 and RING <= k[3] >> 8 < RING + PAGES else -1 for k in K]); return np.array([k[0] for k in K], float), n, np.array(X)
if __name__ == '__main__':
    P = [int(v) for v in os.environ.get('AT', '2,20,45,85,138,200').split(',')]; D = []
    with ThreadPoolExecutor(5) as ex: R = list(ex.map(one, P))
    for at, (t, n, w) in zip(P, R):
        i = np.nonzero(n >= 0)[0]; u = n[i].astype(float); u += 1024 * PAGES * np.cumsum(np.concatenate([[0], np.diff(u) < -2000])); skip = np.diff(u) - np.diff(i); g = np.polyfit(u, t[i], 1); e = t[i] - np.polyval(g, u); k = (u % 1024).astype(int); v = np.array([np.median(e[k == q]) if (k == q).any() else np.nan for q in range(1024)])
        d = np.diff(t); print('at %3d s: a look every %.2f T; out by %.0f..%.0f T, half of them less than %.0f; gaps %.0f..%.0f T; first pulse %.0f..%.0f T, mostly %.0f; not as counted: %d places %s' % (at, g[0], np.nanmin(v), np.nanmax(v), np.nanmedian(abs(v)), d.min(), d.max(), w.min(), w.max(), np.median(w), (skip != 0).sum(), [(int(u[j] % 1024), int(skip[j])) for j in np.nonzero(skip)[0][:6]])); D.append(v)
    print('every 32nd:', ' '.join('%.0f' % v for v in np.nanmedian(np.array(D), 0)[::32]))
