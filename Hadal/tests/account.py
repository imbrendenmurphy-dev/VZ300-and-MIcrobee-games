"""Which stretch of the program is given too many ticks or too few?  For every stretch between two looks: ticks counted less time gone / 512, added up for each picture.
Aim for nothing much anywhere: the sum is what the sync has to put right, and what it varies by blurs the music.  py tests/account.py [miles, as 0,2,3,5]"""
import sys, collections, numpy as np; sys.path.insert(0, 'tests')
import ticks as T
from concurrent.futures import ThreadPoolExecutor
ms = [int(c) for c in (sys.argv[1] if len(sys.argv) > 1 else '0,2,3,5').split(',')]
with ThreadPoolExecutor(4) as ex: R = list(ex.map(T.one, ms))
E = collections.Counter(); N = collections.Counter(); D = collections.Counter(); pics = 0; P = []; V = collections.defaultdict(list)
for L in R:
    cur = collections.Counter()
    for x, y in zip(L, L[1:]):
        d = y[2] - x[2]
        if not 0 < d < 20000: cur.clear(); continue
        if T.SY['flip.on'] <= y[1] < T.SY['blit_ret']: pics += 1; P.append(sum(cur.values())); [V[k].append(v) for k, v in cur.items()]; cur = collections.Counter(); continue
        if x[3] != y[3] or not y[3]: continue
        n = round(((y[4] - x[4]) % 65536) / y[3]); k = T.who(x) + ' -> ' + T.who(y)
        if n > 40: continue
        e = n - d / 512; E[k] += e; N[k] += 1; D[k] += d; cur[k] += e
P = np.array(P); print('%d pictures: %.1f ticks too many each, spread %.1f' % (pics, P.mean(), P.std()))
for k in sorted(E, key=lambda k: -abs(E[k]))[:40]: print('%6.2f a picture  %5.2f each  %5d x  %5d T  %s' % (E[k] / pics, E[k] / N[k], N[k], D[k] / N[k], k))
