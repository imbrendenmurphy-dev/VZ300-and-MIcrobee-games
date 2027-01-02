"""Is what the speaker plays what was written?  Records some flights (fire held, enemies about), sets beside each recording what a perfect speaker would
have played of the same pictures (tools/score.py), and compares the two spectra, 40 ms at a time: 1.00 = the same.  Effects are in the one and not in the other."""
import subprocess, os, re, sys, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import score as S, script as Sc
B, MU = S.everything()
def render(B, seq, sr):
    """a perfect speaker, which like the game's begins every wave at its start after a silence (noise is a different noise otherwise)"""
    y = []; ph = 0.; n = int(round(S.RATE * S.FIELD2 / 2))
    for p, w, q in seq:
        for p_, w_ in ((p, w & 15), (q, w >> 4)):
            st = B.pitch[p_][0]; W = np.unpackbits(np.frombuffer(B.waves[w_], np.uint8)).reshape(64, 2, 4); lv = W[:, 0].reshape(-1).astype(int) + W[:, 1].reshape(-1) - 1; ph = ph if st else 0.
            y.append(lv[((ph + st * np.arange(1, n + 1)).astype(np.int64) & 65535) >> 8]); ph = (ph + st * n) % 65536
    y = np.concatenate(y); t = np.arange(int(len(y) / S.RATE * sr)); return y[np.minimum((t * S.RATE / sr).astype(int), len(y) - 1)]
def load(f): w = wave.open(f); r = w.getframerate(); return r, np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)[::w.getnchannels()]
def one(a):
    n_, m, wait, quiet = a; f = 'build/t/h_' + n_; c = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000']
    if m >= 0: c += ['poke reach 6', 'poke mile0 %d' % m, 'frames 30', 'tap SPACE 4', 'frames 80', 'tap SPACE 4', 'frames 60', *([] if quiet or os.environ.get('NOFX') else ['down SPACE'])]
    if os.environ.get('NOFX'): c += ['poke sfx 201']                                       # (nothing but the sea)
    for i in range(wait // 200): c += ['poke inv 250', 'frames 200']
    c += ['poke inv 250', 'until blit_ret 9', 'peek cu 2', 'wav %s.wav' % f, 'frames 240', 'poke inv 250', 'frames 240', 'wavend', 'peek cu 2']; open(f + '.txt', 'w').write('\n'.join(c) + '\n')
    o = subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; g = [int(q.split()[0], 16) | int(q.split()[1], 16) << 8 for q in re.findall(r'(?m)^cu \w+: (.*)', o)]; r, x = load(f + '.wav'); p = g[0]; seq = [MU[Sc.WHERE[min(Sc.N - 1, q)][:2]][Sc.WHERE[min(Sc.N - 1, q)][2]] for q in range(max(0, p - 3), p + 245)]
    y = render(B, seq, r).astype(float); h = int(r * .04); st = h // 4; W = np.hanning(h); sp = lambda v: np.stack([abs(np.fft.rfft((v[i:i + h] - v[i:i + h].mean()) * W))[2:200] for i in range(0, len(v) - h, st)]); X = sp(x); Y = sp(y); n = r // st; Q = []; L = []
    for i in range(0, len(X) - n, n):                                                      # second by second: a picture that is late sets all that follows back by 20 ms
        best = (-1, 0)
        for lag in range(0, int(.6 * r / st)):
            v = Y[i + lag:i + lag + n]
            if len(v) < n: break
            q = (X[i:i + n] * v).sum() / max(1e-9, np.sqrt((X[i:i + n] ** 2).sum() * (v ** 2).sum()))
            if q > best[0]: best = (q, lag * st / r)
        Q.append(best[0]); L.append(best[1])
    return '%-14s match, second by second: middle %.3f, worst %.3f (pictures %s-%s, set %.2f to %.2f s)' % (n_, np.median(Q), min(Q), Sc.WHERE[g[0]], Sc.WHERE[g[1]][2], min(L), max(L))
if __name__ == '__main__':
    J = [('mile1', 0, 800, 0), ('mile1_nogun', 0, 800, 1), ('mile2', 1, 1200, 0), ('mile3', 2, 1200, 0), ('mile4', 3, 1200, 0), ('mile5', 4, 1200, 0), ('mile6', 5, 1200, 0)]
    with ThreadPoolExecutor(5) as ex: print('\n'.join(ex.map(one, J)))
