"""Is what the speaker plays what was written?  Records the title and some flights (fire held, enemies about), sets beside each recording what a perfect speaker would
have played of the same pictures (tools/score.py), and compares the two spectra, 80 ms at a time: 1.00 = the same.  Effects are in the one and not in the other."""
import subprocess, os, re, sys, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import score as S, script as Sc
B, MU = S.everything()
def load(f): w = wave.open(f); r = w.getframerate(); return r, np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)[::w.getnchannels()]
def one(a):
    n, m, wait, quiet = a; f = 'build/t/q_' + n; c = ['sdsave off', 'sdspc 64', 'sdlat 6000 500', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke sfx 0xC9']
    if m >= 0: c += ['poke reach 6', 'poke mile0 %d' % m, 'frames 30', 'tap SPACE 4', 'frames 80', 'tap SPACE 4', 'frames 60', *([] if quiet else ['down SPACE'])]
    for i in range(wait // 200): c += ['poke inv 250', 'frames 200']
    c += ['poke inv 250', 'until blit_ret 9', 'peek cu 2', 'wav %s.wav' % f, 'frames 240', 'poke inv 250', 'frames 240', 'wavend', 'peek cu 2']; open(f + '.txt', 'w').write('\n'.join(c) + '\n')
    o = subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; g = [int(q.split()[0], 16) | int(q.split()[1], 16) << 8 for q in re.findall(r'(?m)^cu \w+: (.*)', o)]; r, x = load(f + '.wav'); p = g[0]; seq = [MU[Sc.WHERE[min(Sc.N - 1, q)][:2]][Sc.WHERE[min(Sc.N - 1, q)][2]] for q in range(max(0, p - 3), p + 245)]
    y = S.render(B, seq, r).astype(float); h = int(r * .08); sp = lambda v: (lambda z: z[:, 5:400])(np.stack([abs(np.fft.rfft((v[i:i + h] - v[i:i + h].mean()) * np.hanning(h))) for i in range(0, len(v) - h, h // 2)])); best = None; X = sp(x)
    for lag in range(0, int(r * .32), int(r * .01)):
        Y = sp(y[lag:]); k = min(len(X), len(Y)); q = (X[:k] * Y[:k]).sum(1) / np.maximum(1e-9, np.sqrt((X[:k] ** 2).sum(1) * (Y[:k] ** 2).sum(1))); q = q[(Y[:k] ** 2).sum(1) > 1e3]
        if best is None or np.median(q) > best[0]: best = (np.median(q), np.percentile(q, 10), (q > .9).mean(), lag / r)
    return '%-14s middle %.3f, worst tenth %.3f, over 0.9 for %.0f%% of the time (pictures %s-%s, lag %.2f)' % (n, *best[:2], 100 * best[2], Sc.WHERE[g[0]], Sc.WHERE[g[1]][2], best[3])
if __name__ == '__main__':
    J = [('title', -1, 0, 1), ('mile1', 0, 800, 0), ('mile1_nogun', 0, 800, 1), ('mile2', 1, 1200, 0), ('mile3', 2, 1200, 0), ('mile4', 3, 1200, 0), ('mile5', 4, 1200, 0), ('mile6', 5, 1200, 0)]
    with ThreadPoolExecutor(5) as ex: print('\n'.join(ex.map(one, J)))
