"""Is every flight open, and is there time to get round what is in the way?  For each mile, both ways: the fewest places from which one can still come through, for a hand that
uses the whole speed, and for a slow one (up and down only every other picture).  Needs only build/f_tall*.npz.   py tests/room.py [mile ...]"""
import os, sys, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import script as Sc
def one(m):
    A = Sc.AT[m, Sc.S.MODS[m].SEGS[0][0]]; t = np.load('build/f_tall%d.npz' % (m + 1))['sol']; c = Sc.cells4(t); X, Y = np.arange(Sc.NX) * 2, np.arange(52) * 2; free = np.ones((len(t), Sc.NX, 52), bool); out = []
    for dx in (4, 10, 16):
        for dy in (2, 6): free &= ~c[:, ((Y + dy) // 4)[None, :], ((X + dx) // 4)[:, None]]
    side = Y[None, :] >= Sc.FORKY
    for low in (0, 1):
        r = [q for q in Sc.route(m, low) if q < Sc.T0 + Sc.TN]
        for slow in (0, 1):
            b = free[r[-1] - A].copy(); b[:, :28] = False; L = [(int(b.sum()), r[-1])]
            for q in r[-2::-1]:
                n = Sc.spread(b) if not slow or q % 2 else np.pad(b, ((1, 1), (0, 0)))[:-2] | b | np.pad(b, ((1, 1), (0, 0)))[2:]
                if any(k for _, k in Sc.JUMP.get(q, [])): n = n & (side if low else ~side)
                b = free[q - A] & n; L.append((int(b.sum()), q))
                if not b.any(): b = free[q - A].copy(); 
            z = [Sc.WHERE[q][1:] for k, q in L if k == 0]; low_ = {}
            for k, q in L: w = Sc.WHERE[q]; low_[w[1]] = min(low_.get(w[1], (9999, 0)), (k, w[2]))
            out.append('mile %d %-4s %-5s %s   %s' % (m + 1, ('high', 'low')[low], ('quick', 'slow')[slow], 'CLOSED at %s' % z if z else 'open', {k: '%d at %d' % v for k, v in low_.items()}))
    return out
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: [print('\n'.join(o)) for o in ex.map(one, [int(q) - 1 for q in sys.argv[1:]] or range(6))]
