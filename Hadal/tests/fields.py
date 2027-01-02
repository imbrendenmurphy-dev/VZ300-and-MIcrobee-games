"""Is every 20 ms what was written?  Logs each speaker write in flight, and holds the pitch heard in every field against the score of the pictures then shown (tests/ticks.py does the flying).
Fire is held: a field with an effect in it is counted apart.  py tests/fields.py [miles, as 0,2,3]"""
import sys, collections, numpy as np; sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools')
import ticks as T, score as S, script as Sc
from concurrent.futures import ThreadPoolExecutor
if __name__ == '__main__':
    B, MU = S.everything(); st = {p[0] for p in B.pitch}; ms = [int(c) for c in (sys.argv[1] if len(sys.argv) > 1 else '0,1,2,3,4,5').split(',')]
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(T.one, ms))
    for m, L in zip(ms, R):
        G = collections.defaultdict(collections.Counter)
        for w in L: G[w[2] // 70680][w[3]] += 1
        run = []; runs = []
        for f in sorted(G):
            if run and f != run[-1][0] + 1: runs.append(run); run = []
            run.append((f, G[f].most_common(1)[0][0]))
        runs.append(run); exp = {c: np.array([B.pitch[q][0] for p, w, r in v for q in (p, r)]) for (k, c), v in MU.items() if k == m}; ok = n = fx = late = 0; where = []
        for r in runs:
            h = np.array([q[1] for q in r]); best = (-1,)
            if len(h) < 40: continue
            for c, e in exp.items():                                                       # (a late picture sets what follows back: matched in halves of the piece)
                for a in range(len(e) - 40): k = min(40, len(e) - a); s = (e[a:a + k] == h[:k]).sum() + .5 * ((e[a:a + k] == h[:k]) & (h[:k] > 0)).sum(); best = max(best, (s, c, a))
            _, c, a = best; where.append('%s%d' % (c, a // 2)); e = exp[c][a:a + len(h)]; h = h[:len(e)]; kind = lambda x, y: 0 if x == y else 1 if x not in st else 3; D = {(0, 0): (0, None, None)}
            for i in range(len(h)):                                                        # the cheapest way through: each field is one of the score's, or a silence put in because the picture was late
                for j in range(max(0, i - 90), min(i, len(e) - 1) + 1):
                    if (i, j) not in D: continue
                    k = kind(h[i], e[j]); o = [((i + 1, j + 1), (0, 1, 0, 4)[k], k)] + ([((i + 1, j), .6, 2)] if h[i] == 0 else [])
                    for t, w, k in o:
                        if t not in D or D[i, j][0] + w < D[t][0]: D[t] = (D[i, j][0] + w, (i, j), k)
            t = min((q for q in D if q[0] == len(h)), key=lambda q: D[q][0]); c_ = collections.Counter()
            while D[t][1] is not None: c_[D[t][2]] += 1; t = D[t][1]
            n += len(h); ok += c_[0]; fx += c_[1]; late += c_[2]
        print('mile %d: %d fields, as written %.1f%%, an effect instead %.1f%%, silent because late %.1f%%, else %.1f%%   %s' % (m + 1, n, 100 * ok / n, 100 * fx / n, 100 * late / n, 100 * (n - ok - fx - late) / n, ' '.join(where)))
