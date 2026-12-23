"""How well the enemies stand out.   py tools/contrast.py [s1 s2 ...]
For every segment and kind of enemy: the colours round it (3 dots) over the whole segment, its own colours, and a score, the
mean difference between a lit dot of the enemy (not its dark edge, colour 2, but in red segments) and a dot near it (0 the same colour, 100 black on white, roughly; CIE Lab)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, stagelib as L, fast
from concurrent.futures import ProcessPoolExecutor
PAL = [[(0x30,0xD2,0x00),(0xC1,0xE5,0x00),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)], [(0xBF,0xC8,0xAD),(0x41,0xAF,0x71),(0xC8,0x4E,0xF0),(0xD4,0x7F,0x00)]]
NAME = ['GYBR', 'WCMO']
def lab(c):
    c = np.array(c) / 255.; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); x = np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]) @ c / np.array((.9505, 1, 1.089)); f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116.); return np.array((116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])))
D = [np.array([[np.linalg.norm(lab(a) - lab(b)) for b in p] for a in p]) for p in PAL]
def look(s, ks):
    """-> {kind: (backdrop share of 4 colours, own share)} by dots"""
    at = [(k, k // 7 * 3 % s.nv) for k in ks]; j = fast.Job(); pl = [L.plan(j, s, k, v) for k, v in at]; o = {}
    for (k, v), t, (dots, spr) in zip(at, pl, j.run()):
        p = L.Pic('B', s.css); p.a = dots.copy(); p.y1 = L.ROWS
        if s.post: s.post(p, k, v)
        for (d, t), e in zip(t, spr):
            if e is None or (e[2] != 255).sum() < 9: continue
            x, y, a = e; h, w = a.shape; m = np.zeros((L.H + 8, L.W + 8), bool); m[y + 4:y + 4 + h, x + 4:x + 4 + w] = a != 255; g = m.copy()
            for i in range(3): g = g | np.roll(g, 1, 0) | np.roll(g, -1, 0) | np.roll(g, 1, 1) | np.roll(g, -1, 1)
            r = (g & ~m)[4:-4, 4:-4]; r[L.ROWS:] = False
            if not r.any(): continue
            b, own = o.setdefault(t.kind, [np.zeros(4), np.zeros(4)]); b += np.bincount(p.a[r], minlength=4)[:4] / r.sum(); q = np.bincount(a[a != 255], minlength=4)[:4] * (1, 1, s.red, 1); own += q / max(1, q.sum())
    return {k: (b / b.sum(), w / w.sum()) for k, (b, w) in o.items()}
def one(a):
    m, i = a; s = L.stage(m).SEGS[i]; return m, s.name, s.css, s.red, look(s, range(12, s.n, max(5, s.n // 60)))
if __name__ == '__main__':
    st = sys.argv[1:] or list(L.STAGES)
    with ProcessPoolExecutor(6) as ex:
        for m, n, c, red, o in ex.map(one, [(m, i) for m in st for i in range(len(L.stage(m).SEGS))]):
            for k, (b, w) in o.items():
                f = lambda v: ' '.join('%s%3.0f' % (NAME[c][i], 100 * v[i]) for i in range(4)); print('%s %-9s %-9s round it %s   itself %s   score %3.0f   each colour alone %s' % (m, n, k, f(b), f(w), w @ D[c] @ b, f(D[c] @ b / 100)))
