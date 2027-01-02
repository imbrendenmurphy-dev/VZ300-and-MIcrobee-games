"""Is there a cut anywhere?  Along every way through every mile, how much of the picture changes from one to the next (words left out of account); prints the ten greatest changes outside the bosses' ends"""
import sys, os, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import script as Sc
im = np.concatenate([np.load('build/f_%s.npz' % n)['img'] for n in ['cine'] + ['mile%d' % k for k in range(1, 7)]]); css = np.concatenate([np.load('build/f_%s.npz' % n)['css'] for n in ['cine'] + ['mile%d' % k for k in range(1, 7)]]); out = {}
for m in range(6):
    for low in (0, 1):
        r = list(Sc.route(m, low)); r = [int(q) for q in r]
        for a, b in zip(r, r[1:]):
            if (a, b) in out: continue
            A, B = im[a], im[b]; best = min((B[:, 1:127 - 0] != A[:, 1 + d:127 + d]).mean() if d < 1 else (B[:, 1:126] != A[:, 1 + d:126 + d]).mean() for d in (0, 1)); out[a, b] = (best, css[a] != css[b])
L = sorted(out.items(), key=lambda q: -q[1][0]); n = lambda p: '%d%s%d' % (Sc.WHERE[p][0] + 1, Sc.WHERE[p][1], Sc.WHERE[p][2])
print(len(L), 'steps; usual change %.1f%%' % (100 * np.median([q[1][0] for q in L]))); print('greatest in flight:', [(n(a), n(b), round(100 * v)) for (a, b), (v, _) in L if Sc.WHERE[a][1] not in ('x',)][:14]); J = [(n(a), n(b), round(100 * v[0])) for (a, b), v in out.items() if Sc.WHERE[a][1] != Sc.WHERE[b][1]]; print('from film to film:', J)
