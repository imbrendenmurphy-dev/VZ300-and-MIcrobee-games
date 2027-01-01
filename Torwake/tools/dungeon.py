"""The five places inside the giant: where everything is, what it looks like, and a proof that nobody can be shut in.   py tools/dungeon.py -> build/dungeons.npz, build/dung1.png ...
Each is 1024 x 256 dots, 64 x 32 places of 16 x 8.  Two lie side by side on a sheet.
room: x0, y0, x1, y1, all inside.   way: ('h', its upper row, x0, x1) two rows high, or ('v', its left column, y0, y1) two columns wide.
thing: (what, x, y in places, flag, value [, half width in dots, half height in rows])
  gate: open once its flag is set.   lock: a key sets it.   valve: open while the phase is not its value.   chest: 0 a key, 1 honey, 2 the keen edge, 3 the piece of the lullaby (after the fight)
  chime n, drum: the Ear's.   clear: sets its flag when nobody is left near it.   plate: steps set it, for value x 2 pictures or for good; heavy: only a finger is heavy enough.   sign n.   exit"""
import numpy as np, os, itertools
W, H = 1024, 256; TYPES = dict(gate=0, lock=1, valve=2, chest=3, chime=4, drum=5, clear=6, plate=7, heavy=8, sign=9, exit=10)
#               name    colours (css), floor, its pattern, wall, its edge
D = [
 dict(name='EAR', css=1, start=(7, 28), boss=(36, 1, 60, 9), look=(0, 3, 2, 1), rooms=dict(A=(2, 23, 13, 29), B=(18, 23, 29, 29), C=(34, 23, 46, 29), D=(50, 23, 61, 29), E=(50, 12, 61, 18), F=(34, 12, 46, 18), G=(18, 12, 29, 18), H=(2, 12, 13, 18), I=(2, 2, 13, 8), J=(18, 2, 29, 8), K=(36, 1, 60, 9)),
  ways=[('h', 25, 14, 17), ('h', 25, 30, 33), ('h', 25, 47, 49), ('v', 55, 19, 22), ('h', 15, 47, 49), ('v', 39, 19, 22), ('h', 15, 30, 33), ('h', 15, 14, 17), ('v', 7, 9, 11), ('h', 5, 14, 17), ('v', 23, 9, 11), ('h', 5, 30, 35)],
  things=[('exit', 8, 30, '', 0), ('sign', 4.5, 24.2, '', 0), ('clear', 24, 26.5, 'c1', 0, 96, 32), ('gate', 32, 27, 'c1', 0), ('drum', 40.5, 25, 'p1', 0), ('chime', 36.5, 28, 'p1', 0), ('chime', 40.5, 29.2, 'p1', 1), ('chime', 44.5, 28, 'p1', 2), ('gate', 48.5, 27, 'p1', 0),
          ('chest', 58, 26, 'k1', 0), ('clear', 56, 15.5, 'c2', 0, 96, 32), ('gate', 48.5, 17, 'c2', 0), ('gate', 40, 21.6, 'c2', 0), ('sign', 40.5, 13.2, '', 1), ('lock', 32, 17, 'l1', 0), ('drum', 24, 14.4, 'p2', 1), ('chime', 20, 14.5, 'p2', 0), ('chime', 20.5, 18, 'p2', 1), ('chime', 27.5, 18, 'p2', 2), ('chime', 28, 14.5, 'p2', 3),
          ('gate', 16, 17, 'p2', 0), ('chest', 4, 14.5, 'h1', 1), ('chest', 4.5, 4.5, 'k2', 0), ('clear', 24, 5.5, 'c3', 0, 96, 32), ('gate', 24, 11, 'c3', 0), ('lock', 33, 7, 'l2', 0), ('chime', 39, 3.5, '', 0), ('chime', 39, 9, '', 1), ('chime', 58, 3.5, '', 2), ('chime', 58, 9, '', 3), ('chest', 48.5, 5.5, 'note', 3)],
  ents=[(1, 21, 25), (1, 26, 28), (2, 27, 24.5), (4, 52, 14), (2, 59, 14), (1, 56, 17), (3, 37, 14), (1, 10, 4), (2, 11, 7), (2, 20, 4), (2, 27, 7), (3, 24, 3)]),
 dict(name='LUNG', css=1, start=(31, 28), boss=(22, 1, 39, 9), look=(1, 0, 2, 3), rooms=dict(A=(26, 23, 37, 29), B=(2, 23, 21, 29), C=(42, 23, 61, 29), D=(24, 12, 39, 18), E=(2, 12, 19, 18), F=(44, 12, 61, 18), G=(2, 2, 19, 8), H=(44, 2, 61, 8), K=(22, 1, 39, 9)),
  ways=[('h', 25, 22, 25), ('h', 25, 38, 41), ('v', 31, 19, 22), ('h', 15, 20, 23), ('h', 15, 40, 43), ('v', 15, 9, 11), ('v', 52, 9, 11), ('h', 5, 40, 43)],
  pits=[(9, 23, 12, 29), (48, 23, 51, 29), (55, 23, 57, 29), (6, 12, 10, 18), (7, 2, 11, 8)],
  things=[('exit', 32, 30, '', 0), ('sign', 28.5, 24.2, '', 0), ('chest', 4, 26, 'k1', 0), ('plate', 60, 27, 'p1', 0), ('gate', 32, 21.6, 'p1', 0), ('lock', 22, 17, 'l1', 0), ('chest', 3.5, 15, 'k2', 0), ('chest', 4, 5, 'h1', 1), ('gate', 42, 17, 'k2', 0), ('clear', 53, 15.5, 'c2', 0, 144, 32), ('gate', 53, 11, 'c2', 0), ('lock', 42, 7, 'l2', 0), ('chest', 31, 5.5, 'note', 3)],
  ents=[(3, 16, 27), (3, 45, 25), (1, 27, 14), (2, 36, 17), (3, 32, 14), (2, 47, 14), (2, 58, 17), (3, 53, 13), (4, 59, 14), (3, 16, 4), (1, 47, 4), (4, 58, 5), (2, 50, 7)]),
 dict(name='HEART', css=0, start=(5, 17), boss=(50, 1, 62, 9), look=(1, 3, 3, 2), rooms=dict(A=(2, 12, 13, 18), B=(18, 12, 29, 18), C=(18, 2, 29, 8), D=(18, 23, 29, 29), E=(34, 23, 45, 29), F=(34, 12, 45, 18), G=(50, 12, 61, 18), H=(50, 23, 61, 29), I=(34, 2, 45, 8), K=(50, 1, 62, 9)),
  ways=[('h', 15, 14, 17), ('v', 23, 9, 11), ('v', 23, 19, 22), ('h', 26, 30, 33), ('v', 39, 19, 22), ('h', 15, 30, 33), ('h', 15, 46, 49), ('v', 55, 19, 22), ('v', 39, 9, 11), ('h', 5, 30, 33), ('h', 5, 46, 49)],
  things=[('exit', 6, 19, '', 0), ('sign', 9.5, 13.2, '', 0), ('valve', 16, 17, '', 0), ('valve', 24, 11, '', 1), ('valve', 24, 21.6, '', 0), ('plate', 20.5, 28, 't1', 60), ('gate', 32, 28, 't1', 0), ('chest', 42.5, 26, 'k1', 0), ('valve', 40, 21.6, '', 1), ('valve', 32, 17, '', 1), ('lock', 48, 17, 'l1', 0),
          ('clear', 56, 15.5, 'c2', 0, 96, 32), ('gate', 56, 21.6, 'c2', 0), ('chest', 53, 26, 'k2', 0), ('chest', 59, 26, 'h1', 2), ('gate', 40, 11, 'k2', 0), ('gate', 32, 7, 'k2', 0), ('chest', 20, 4.5, 'h2', 1), ('lock', 48, 7, 'l2', 0), ('chest', 56.5, 5.5, 'note', 3)],
  ents=[(2, 21, 14), (1, 26, 17), (2, 26, 4), (1, 21, 7), (4, 27, 25), (2, 36, 25), (2, 43, 17), (4, 36, 14), (2, 52, 14), (2, 59, 17), (3, 56, 13), (1, 53, 17), (4, 43, 4), (2, 36, 7)]),
 dict(name='HAND', css=1, start=(55, 28), boss=(18, 1, 43, 9), look=(0, 2, 3, 2), rooms=dict(A=(50, 23, 61, 29), B=(34, 23, 45, 29), C=(18, 23, 29, 29), D=(2, 23, 13, 29), E=(18, 12, 29, 18), F=(2, 12, 13, 18), G=(2, 2, 13, 8), H=(34, 12, 45, 18), I=(50, 12, 61, 18), J=(50, 2, 61, 8), K=(18, 1, 43, 9)),
  ways=[('h', 26, 46, 49), ('h', 26, 30, 33), ('h', 26, 14, 17), ('v', 23, 19, 22), ('h', 15, 14, 17), ('v', 7, 9, 11), ('h', 15, 30, 33), ('h', 15, 46, 49), ('v', 55, 9, 11), ('h', 5, 44, 49)],
  things=[('exit', 56, 30, '', 0), ('sign', 52.5, 24.2, '', 0), ('heavy', 40, 27, 'p1', 0), ('gate', 32, 28, 'p1', 0), ('clear', 24, 26.5, 'c1', 0, 96, 32), ('gate', 16, 28, 'c1', 0), ('chest', 5, 26, 'k1', 0), ('lock', 24, 21.6, 'l1', 0), ('heavy', 21, 15, 'p2', 0), ('gate', 16, 17, 'p2', 0), ('heavy', 27, 17.5, 'p3', 0), ('gate', 32, 17, 'p3', 0),
          ('chest', 4, 15, 'h1', 1), ('chest', 5, 5, 'k2', 0), ('valve', 48, 17, '', 1), ('heavy', 58, 16, 'p4', 0), ('gate', 56, 11, 'p4', 0), ('clear', 56, 5.5, 'c3', 0, 96, 32), ('lock', 47, 7, 'l2', 0), ('chest', 31, 5.5, 'note', 3)],
  ents=[(1, 53, 25), (2, 20, 25), (2, 27, 28), (1, 24, 24), (2, 10, 25), (4, 10, 17), (2, 10, 4), (2, 5, 7), (2, 36, 14), (1, 43, 17), (2, 52, 14), (2, 53, 4), (4, 59, 5), (2, 59, 7)]),
 dict(name='DREAM', css=0, start=(31, 17), boss=(42, 1, 61, 9), look=(0, 1, 2, 0), rooms=dict(A=(26, 12, 37, 18), B=(2, 12, 21, 18), C=(42, 12, 61, 18), D=(26, 2, 37, 8), E=(2, 2, 21, 8), F=(2, 23, 21, 29), G=(26, 23, 37, 29), H=(42, 23, 61, 29), K=(42, 1, 61, 9)),
  ways=[('h', 15, 22, 25), ('h', 15, 38, 41), ('v', 31, 9, 11), ('v', 7, 9, 11), ('v', 7, 19, 22), ('h', 26, 22, 25), ('h', 26, 38, 41), ('v', 52, 19, 22), ('h', 5, 38, 41)],
  things=[('exit', 32, 19, '', 0), ('sign', 28.5, 13.2, '', 0), ('valve', 24, 17, '', 0), ('valve', 40, 17, '', 1), ('lock', 32, 11, 'l1', 0), ('clear', 12, 15.5, 'c1', 0, 160, 32), ('gate', 8, 11, 'c1', 0), ('valve', 8, 21.6, '', 1), ('chest', 18, 5, 'k1', 0), ('chest', 18, 26, 'h1', 1), ('valve', 24, 28, '', 0), ('valve', 40, 28, '', 1),
          ('valve', 53, 21.6, '', 0), ('clear', 52, 26.5, 'c2', 0, 160, 32), ('chest', 58, 26, 'k2', 0), ('lock', 40, 7, 'l2', 0), ('chest', 52, 5.5, 'note', 3)],
  ents=[(2, 6, 14), (2, 16, 17), (3, 11, 13), (1, 14, 14), (4, 5, 4), (2, 12, 7), (2, 12, 25), (3, 30, 25), (4, 34, 28), (2, 46, 25), (2, 52, 28), (3, 57, 25), (2, 46, 14), (1, 57, 17), (2, 29, 4), (2, 34, 7)])]


def way_mid(w): return ((w[2] + w[3] + 1) / 2, w[1] + 1) if w[0] == 'h' else (w[1] + 1, (w[2] + w[3] + 1) / 2)
def gate_way(d, t):
    """which way a gate shuts"""
    for i, w in enumerate(d['ways']):
        if w[0] == 'h' and w[2] <= t[1] <= w[3] + 1 and w[1] <= t[2] <= w[1] + 2 or w[0] == 'v' and w[1] <= t[1] <= w[1] + 2 and w[2] <= t[2] <= w[3] + 1: return i
    raise AssertionError(('a gate in no way', d['name'], t))
def places(d):
    a = np.zeros((32, 64), bool)
    for x0, y0, x1, y1 in d['rooms'].values(): a[y0:y1 + 1, x0:x1 + 1] = True
    for w in d['ways']:
        if w[0] == 'h': a[w[1]:w[1] + 2, w[2]:w[3] + 1] = True
        else: a[w[2]:w[3] + 1, w[1]:w[1] + 2] = True
    return a
def flags(d):
    f = []
    for t in d['things']:
        if t[3] and t[3] != 'note' and t[3] not in f: f.append(t[3])
    assert len(f) < 31; return f
def proof(d):
    """whatever order the keys are used in, everything can be reached.  (Phases come round by themselves, or by the glass.)"""
    a = places(d); T = d['things']; ways = d['ways']; name = d['name']; seen = set()
    room = lambda x, y: next((n for n, r in d['rooms'].items() if n != 'K' and r[0] <= x <= r[2] + 1 and r[1] <= y <= r[3] + 1.01), None) or 'K'
    link = []
    for w in ways:                                                                       # which two rooms it joins
        e = [(w[2] - 1, w[1] + .5), (w[3] + 1.5, w[1] + .5)] if w[0] == 'h' else [(w[1] + .5, w[2] - 1), (w[1] + .5, w[3] + 1.5)]; got = [n for q in e for n, r in d['rooms'].items() if r[0] <= q[0] <= r[2] + 1 and r[1] <= q[1] <= r[3] + 1]; assert len(got) == 2, (name, w, got); link.append(tuple(got))
    shut = {i: [t for t in T if t[0] in ('gate', 'lock') and gate_way(d, t) == i] for i in range(len(ways))}; end = 0
    def reach(F):
        S = {room(*d['start'])}; more = True
        while more:
            more = False
            for i, (p, q) in enumerate(link):
                if (p in S) != (q in S) and all(t[3] in F for t in shut[i]): S |= {p, q}; more = True
        return S
    todo = [frozenset()]
    while todo:
        F = todo.pop()
        if F in seen: continue
        seen.add(F); S = reach(F); G = set(F)
        for t in T:
            if t[0] in ('chest', 'clear', 'plate', 'heavy', 'drum') and t[3] not in ('note', '') and room(t[1], t[2]) in S: G.add(t[3])
        if G != set(F): todo.append(frozenset(G)); continue
        keys = sum(t[0] == 'chest' and t[4] == 0 and t[3] in F for t in T) - sum(t[0] == 'lock' and t[3] in F for t in T); near = [t for i, l in enumerate(shut) for t in shut[i] if t[0] == 'lock' and t[3] not in F and (link[i][0] in S or link[i][1] in S)]
        if keys > 0 and near: todo += [F | {t[3]} for t in near]; continue
        assert S == set(d['rooms']) and set(flags(d)) <= F, (name, 'shut in', sorted(S), sorted(set(flags(d)) - F)); end += 1
    for x0, y0, x1, y1 in d.get('pits', ()): assert (x1 - x0 + 1) * 16 <= 104, (name, 'a pit too wide')
    for t in T: x, y = t[1], t[2]; assert t[0] in ('gate', 'lock', 'valve', 'exit') or a[int(y - .3), int(x)], (name, 'in a wall', t)
    for k, x, y in d['ents']: assert a[int(y), int(x)] and not any(p[0] <= x <= p[2] + 1 and p[1] <= y <= p[3] + 1 for p in d.get('pits', ())), (name, k, x, y)
    return end


def smooth(sx, sy, seed):
    r = np.random.RandomState(seed); g = r.rand(H // sy + 3, W // sx + 3); y, x = np.arange(H) / sy, np.arange(W) / sx; i, j = y.astype(int), x.astype(int); f, h = (y - i)[:, None], (x - j)[None]; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    return (g[i][:, j] * (1 - h) + g[i][:, j + 1] * h) * (1 - f) + (g[i + 1][:, j] * (1 - h) + g[i + 1][:, j + 1] * h) * f
def dist(m, n):
    """how many dots to the nearest one of m, up to n (a row counts one and a half)"""
    d = np.where(m, 0., 99.)
    for _ in range(n):
        for ax, c in ((0, 1.5), (1, 1.)):
            for s in (1, -1): d = np.minimum(d, np.roll(d, s, ax) + c)
    return d
def paint(k):
    d = D[k]; r = np.random.RandomState(70 + k); fl, pat, wall, edge = d['look']; pl = places(d); f = np.repeat(np.repeat(pl, 8, 0), 16, 1); yy, xx = np.mgrid[:H, :W]; n1, n2, n3 = smooth(22, 14, k * 9 + 1), smooth(9, 6, k * 9 + 2), smooth(60, 34, k * 9 + 3)
    way = np.zeros((32, 64), bool)
    for w in d['ways']:
        if w[0] == 'h': way[w[1] - 1:w[1] + 3, max(0, w[2] - 1):w[3] + 2] = True
        else: way[max(0, w[2] - 1):w[3] + 2, w[1] - 1:w[1] + 3] = True
    way = np.repeat(np.repeat(way, 8, 0), 16, 1); near = dist(~f, 9); f = f & ~((near < n1 * 9) & ~way); chk = (xx + yy) & 1 == 0; qtr = (yy & 1 == 0) & ((xx + (yy & 2)) & 3 == 0)
    I = np.full((H, W), wall, np.uint8); out = dist(f, 14)
    # the walls: what they are made of
    if k == 0: q = np.sin((xx * .9 + n3 * 90) / 7 + np.sin(yy / 11) * 2); I[(q > .3) & chk] = pat; I[q > .86] = edge; ring = np.abs(out - 6 - 2 * n1) < .9; I[ring] = fl                          # wax and folds
    if k == 1: q = np.hypot((xx + n1 * 14) % 26 - 13, ((yy + n2 * 8) % 18 - 9) * 1.5); I[q < 10] = np.where(chk, pat, wall)[q < 10]; I[(q > 9) & (q < 10.6)] = edge; I[q < 3] = edge                     # froth
    if k == 2: q = np.sin((xx + yy * 1.6 + n3 * 120) / 5.5); I[(q > .2) & chk] = 0; I[q > .8] = edge; I[np.abs(n3 - .5) < .012] = 1                                                                   # muscle, and veins
    if k == 3: q = np.abs((n3 * 14) % 1 - .5); I[(q < .24) & chk] = pat; I[q < .08] = edge; I[(np.abs(n1 - .5) < .02)] = fl                                                                          # the skin of a palm
    if k == 4: q = smooth(5, 4, 99); I[q > .72] = edge; I[(q > .9)] = 3; I[(np.abs(n3 - .55) < .05) & chk] = pat                                                                                    # night
    # the floor
    F = np.full((H, W), fl, np.uint8); F[qtr & (n2 > .62)] = pat; F[(n1 > .74) & chk] = pat
    if k == 0: F[(np.sin(np.hypot(xx - 300, yy * 1.5 - 160) / 9) > .93) & qtr] = pat
    if k == 1: F[(yy % 9 == 0) & (n1 > .35)] = pat
    if k == 2: F[np.abs(n3 * 9 % 1 - .5) < .03] = pat
    if k == 3: F[np.abs(np.sin((xx * .35 + yy + n3 * 60) / 13)) < .05] = pat
    if k == 4: F[(n1 > .6) & qtr] = 1; F[(n1 < .3) & qtr] = 2
    I[f] = F[f]; up = np.zeros_like(f)
    for i in range(1, 9): up[:-i] |= f[i:]                                                 # the wall's face, above a floor
    face = up & ~f; I[face & chk] = edge; I[face & ~chk] = wall; I[(out > 0) & (out <= 1.5)] = 2; I[face & (np.roll(up, 1, 0) == 0)] = edge
    sol = ~f
    for x0, y0, x1, y1 in d.get('pits', ()):                                              # nothing under these
        m = (xx >= x0 * 16 + 2 * n2 * 3) & (xx < (x1 + 1) * 16 - 2 * n1 * 3) & (yy >= y0 * 8) & (yy < y1 * 8 + 8) & f; I[m] = 2; e = m & ~np.roll(m, 3, 0); I[e & chk] = 3; I[m & (n2 > .7) & qtr] = 1; I[m & ~(np.roll(m, 1, 1) & np.roll(m, -1, 1))] = 3
    def oval(x, y, a, b, c, only=None): m = ((xx - x) / a) ** 2 + ((yy - y) / b) ** 2 < 1; m = m if only is None else m & only; I[m] = c; return m
    for t in d['things']:
        x, y = int(t[1] * 16), int(t[2] * 8)
        if t[0] == 'exit': s = (slice(y - 9, y + 4), slice(x - 14, x + 14)); I[s] = 2; I[y - 9:y + 4, x - 12:x + 12] = np.where((yy[y - 9:y + 4, x - 12:x + 12] % 3 == 0), 1 if d['css'] == 0 else 0, 2); sol[y + 2:y + 8, x - 16:x + 16] = True
        if t[0] == 'sign': I[y - 9:y + 1, x - 9:x + 9] = 2; I[y - 8:y, x - 8:x + 8] = pat; I[y - 7:y - 1:2, x - 6:x + 6] = np.where(r.rand(3, 12) < .6, 2, pat); sol[y - 8:y, x - 8:x + 8] = True
        if t[0] in ('plate', 'heavy'): oval(x, y - 3, 11, 5.5, 2); oval(x, y - 4, 10, 4.5, pat if t[0] == 'plate' else edge); oval(x, y - 4, 5, 2, 2)
        if t[0] == 'chest' and t[3] != 'note': oval(x, y, 11, 3, 2)                       # (the last one is not there yet, and its mark was taken for a plate)
    return I, sol
def cells(s): return s.reshape(H // 4, 4, W // 4, 4).sum((1, 3)) >= 8
def make():
    from multiprocessing import Pool
    ends = [proof(d) for d in D]
    with Pool(5) as p: g = p.map(paint, range(5))
    g.append((np.full((H, W), 2, np.uint8), np.ones((H, W), bool))); img = [np.hstack([g[i][0], g[i + 1][0]]) for i in (0, 2, 4)]; sol = [np.hstack([cells(g[i][1]), cells(g[i + 1][1])]) for i in (0, 2, 4)]
    np.savez_compressed('build/dungeons.npz', img=np.array(img), sol=np.array(sol))
    from PIL import Image; import paint as P
    for i, d in enumerate(D): Image.fromarray(P.PAL[d['css']][g[i][0]]).resize((2048, 768), 0).save('build/dung%d.png' % (i + 1))
    print('five dungeons, none can shut you in:', ends)
if __name__ == '__main__': make()
