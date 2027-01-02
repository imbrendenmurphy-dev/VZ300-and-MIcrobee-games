"""The whole game as one strip of pictures and the ways through it; who comes when; and the proof that every way is open.
A picture is known by its place in the strip.  After it comes the next, unless an event of its own (7) jumps."""
import tall as Tall
import numpy as np
import stages as S, cine, road
from paint import smooth
T_ = np.arange(128); tau = 2 * np.pi
PATHS = [0 * T_, 5 * np.sin(T_ * tau / 64), 9 * np.sin(T_ * tau / 128), -.3 * np.minimum(T_, 90), -.2 * np.minimum(T_, 120), -20 * np.exp(-T_ / 20.), 20 * np.exp(-T_ / 20.), 2.5 * np.sin(T_ * tau / 64)]
ease = lambda a, b: (lambda z: z * z * (3 - 2 * z))(np.clip((T_ - a) / (b - a), 0, 1))
PATHS += [-9 * np.sin(T_ * tau / 128), .3 * np.minimum(T_, 90), 17 * ease(14, 44), -17 * ease(14, 44), 15 * (ease(8, 30) - ease(34, 58)), -15 * (ease(8, 30) - ease(34, 58)), 10 * (2 * np.abs((T_ / 40.) % 1 - .5) - 1) + 5, 7 * np.sin(T_ * tau / 64) + 6 * ease(0, 90)]     # 8-15: the other way about; down, up; down and back, up and back; to and fro; sinking
PATHS = [np.round(p).astype(int) for p in PATHS]
DX = [lambda t: -1, lambda t: -1 + (t % 4 == 3)]                                          # in 2 dots a picture; comes round every 8
LIVE = (76, 100); SIZE = ((18, 8), (14, 11)); LOOP = 400; FORKY = 50
AT = {}; WHERE = []                                                                        # (mile, clip) -> its first picture;  picture -> (mile, clip, t).  Mile -1: the films between
for c, n in cine.CLIPS: AT[-1, c] = len(WHERE); WHERE += [(-1, c, t) for t in range(n)]
T0 = len(WHERE)                                                                            # from here TN pictures are two screens high (tall.py): the flights of all six miles, one after the other; then the ones at the end
for ends in (False, True):
    for m, M in enumerate(S.MODS):
        for c, n in M.LENS:
            if (c in '123x') == ends: AT[m, c] = len(WHERE); WHERE += [(m, c, t) for t in range(n)]
    if not ends: TN = len(WHERE) - T0
for m in road.MILES: AT[m, 'w'] = len(WHERE); WHERE += [(m, 'w', t) for t in range(road.LEN)]
N = len(WHERE); LEN = {k: sum(1 for w in WHERE if w[:2] == k) for k in AT}
JUMP = {}; BEGIN = {}; ZONE = {}                                                           # picture -> [(to, 1 only if low)];  -> 9 the one at the end;  -> 11 how far on the lit film is
for m, M in enumerate(S.MODS):
    end = lambda c: AT[m, c] + LEN[m, c] - 1; segs = M.SEGS; prev = None
    for k, s in enumerate(segs):
        nxt = AT[m, (segs[k + 1][1] if segs[k + 1][0] in ('fork', 'dark') else segs[k + 1][0])] if k + 1 < len(segs) else AT[m, '1']; lasts = [end(s[1]), end(s[2])] if s[0] == 'fork' else [end(s[1]), end(s[1] + '+')] if s[0] == 'dark' else [end(s[0])]
        if any(e_[1] == 8 for c_ in s if isinstance(c_, str) for e_ in S.HIDE[m].get(c_, ())): JUMP[end('w')] = [(nxt, 0)]     # the whales' road comes out where the next scene begins
        fork = k + 1 < len(segs) and segs[k + 1][0] == 'fork'
        for e in lasts:
            if e + 1 != nxt or s[0] == 'dark': JUMP.setdefault(e, []).append((nxt, 0))
            if fork: JUMP.setdefault(e, []).append((AT[m, segs[k + 1][2]], 1))
        if s[0] == 'dark':
            ZONE[AT[m, s[1]]] = ZONE[AT[m, s[1] + '+']] = LEN[m, s[1]]
            for q in ([AT[m, segs[k + 1][1]], AT[m, segs[k + 1][2]]] if fork else [nxt]): ZONE[q] = 0
        if k + 1 == len(segs):
            for e in lasts: BEGIN[e] = 9
            if m + 1 < len(S.MODS): JUMP[end('x')] = [(AT[m + 1, S.MODS[m + 1].SEGS[0][0]], 0)]
    for i in range(M.PHASES): JUMP[end(str(i + 1))] = [(AT[m, str(i + 1)], 0)]
    BEGIN[end('x')] = 8
def after(p, low=False):
    for to, cond in reversed(JUMP.get(p, [])):
        if not cond or low: return to
    return p + 1
def route(m, low, dark=True):
    """the flight of a mile, to the end of its first loop"""
    p = AT[m, S.MODS[m].SEGS[0][0]]; out = []; stop = AT[m, '1'] + LOOP
    while p < stop: out.append(p); q = after(p, low); p = q if q > p else stop
    return out
def big(m, c, t):
    for a, b, y, sw in S.BIGS[m].get(c, ()) if m >= 0 else ():
        if a <= t < b: q, n = (t & ~1) - a, b - a; k = smooth(6, 60, q) - smooth(n - 46, n, q); return int(128 - 46 * k + 5 * np.sin(q * .05) * k) // 2 * 2, int(y + sw * np.sin(q * .04) - 8 * smooth(n - 46, n, q))
def jfire(m, t): return t % (64, 60, 56, 52, 48, 44)[m] == 30                              # the slow ones light up, and fire
QUICKF = [(.48, (1, 1, 3)), (.55, (1, 1, 3, 6)), (.6, (1, 3, 5, 2)), (.55, (1, 3, 4, 2, 7)), (.62, (1, 7, 4, 2, 5)), (.7, (2, 7, 4, 2, 5, 4))]     # mile -> how many of the quick ones fire, and how (FIRST in src/game.asm)
SLOWF = [(1, 1, 3), (1, 1, 4), (1, 5, 4), (1, 4, 4), (1, 4, 5, 4), (4, 1, 4, 5)]; CHASE = (.1, .25, .3, .4, .45, .5)
def bfire(m, c, t): return any(a <= t < b and (t - a) % (50, 48, 46, 44, 40, 38)[m] == 30 and t - a > 50 for a, b, *_ in S.BIGS[m].get(c, ()))
def cells4(sol): return sol.reshape(-1, 28, 4, 32, 4).mean((2, 4)) >= .5                  # what the game is told of a tall place
def cells(sol): return sol.reshape(-1, 28, 2, 32, 4).mean((2, 4)) >= .5
LAST = [AT[m, 'b'] + LEN[m, 'b'] - 1 - T0 for m in range(len(S.MODS))]
QUIET = {(0, 't'): (Tall.tall1.G0 + Tall.tall1.SQ - 45, Tall.tall1.A0 + 14)}                 # (steps) nobody comes while we are being hurried out
KID = np.zeros((N, 2), np.uint8); STAT = []; FIRE = []                                                # which of the mile's three quick ones and three slow ones the picture brings; every wave, for the tests
def make(sol, tall):
    """-> for every picture: events; how each kind moves, its half step; which kinds are on; a report"""
    c = cells(sol); integral = lambda c: np.pad(c.cumsum(1, dtype=np.int16).cumsum(2, dtype=np.int16), ((0, 0), (1, 0), (1, 0))).astype(np.int16); ct = tall.reshape(TN, 56, 2, 32, 4).mean((2, 4)) >= .5; I2 = integral(ct); cell = lambda p: ct[p - T0] if T0 <= p < T0 + TN else c[min(N - 1, p)]; ev = [[] for _ in range(N)]; T = np.array([w[2] for w in WHERE]); dx = np.stack([[d(t) for t in range(8)] for d in DX], 1)[T % 8]; ph = np.cumsum(np.stack([[d(t) for t in range(8)] for d in DX], 1), 0) & 1; phi = ph[T % 8]; on = np.zeros((N, 2), bool); worst = []; KID[:] = 0; STAT.clear(); FIRE.clear()
    for m, M in enumerate(S.MODS):
        R = [route(m, 0), route(m, 1)]; put = {}; rng = np.random.default_rng(77 + m); rf = np.random.default_rng(900 + m); segs = [[c for c in (q[1:-1] if q[0] in ('fork', 'dark') else q[:1])] for q in M.SEGS]; HT = 112; ys = np.arange(1, HT - 9); heavy = {}; I = I2; at_ = lambda q: np.where(q >= T0 + TN, LAST[m], q - T0)
        for k_, films_ in enumerate(segs):
            for clip in films_:
                if clip == 'b': continue
                r = np.array(R[1] if AT[m, clip] in R[1] else R[0]); i0 = int(np.nonzero(r == AT[m, clip])[0][0]); n_ = LEN[m, clip]; stop = n_ - (150 if k_ + 1 < len(segs) and len(segs[k_ + 1]) > 1 else 22); nxt = S.WHO[m][segs[k_ + 1][0]]; me = S.WHO[m][clip]; bad = {}
                def walls_(k, w):
                    """[t, y]: how much of one of them is in the walls on its way across, coming at t"""
                    if (k, w) in bad: return bad[k, w]
                    wd, ht = SIZE[k - 1]; t = np.arange(n_); tot = np.zeros((n_, len(ys))); x = 64 + ph[t % 8, k - 1]
                    for j in range(LIVE[k - 1] - 2):
                        q = r[np.minimum(len(r) - 1, i0 + t + j)]
                        if j: x = x + dx[q, k - 1]
                        y = ys + PATHS[w][j]; out = (y < 0) | (y + ht > HT); y0 = np.clip(y, 0, HT - ht) // 2; y1 = (np.clip(y, 0, HT - ht) + ht + 1) // 2; x0, x1 = np.clip(x // 2, 0, 31), np.clip((2 * x + wd) // 4, 0, 32); A_ = lambda yy, xx: I[at_(q)[:, None], yy[None], xx[:, None]]
                        tot += np.where(out, 4, A_(y1, x1) - A_(y0, x1) - A_(y1, x0) + A_(y0, x0)) * ((x >= 0) & (x < edge_))[:, None]
                    bad[k, w] = tot; return tot
                for band in (0, 1):                                         # (a tall place has two flights of them, one for each half)
                    base = there.copy() if band else np.zeros(n_ + 220, int); held = lambda s_: (Tall.limits(m, clip, s_) in ((56, 56),) if not band else (lambda l: l[0] == l[1] < 56)(Tall.limits(m, clip, s_))) or QUIET.get((m, clip), (1, 0))[0] <= s_ < QUIET.get((m, clip), (1, 0))[1]; shut = np.array([held(S.reel.step(m, clip, min(i, LEN[m, clip] - 1))) for i in range(n_ + 220)])    # (where the camera is held there is but one screen)
                    there = np.zeros(n_ + 220, int); there[:len(heavy.get((k_ - 1, band), []))] += heavy.get((k_ - 1, band), np.zeros(0, int)); t = 130 if k_ == 0 else (34 if len(films_) == 2 and clip == films_[band] else 100) if S.MODS[m].SEGS[k_][0] == 'fork' else 14; bag = []; count = 0; tries = 0; limit = 9 if clip != 'f' else 14; edge_ = 64 if clip != 'f' else 45                    # (down the shaft they come out of its wall)
                    while t < stop:
                        if not bag: bag = list(rng.permutation(S.POOL[m]))
                        best = None
                        for f in bag[:6] + ['lone', 'one', 'one']:
                            F_ = S.FORMS[f]; last = max(d for d, *_ in F_)
                            for q in range(t, t + 13, 4):
                                if q + last >= stop or any(q - 2 < b_ and q + d + LIVE[k - 1] + 3 > a_ for a_, b_, *_ in S.BIGS[m].get(clip, ()) for d, k, *_ in F_): continue
                                if any(q + d + LIVE[k - 1] > n_ and nxt[k - 1] != me[k - 1] for d, k, *_ in F_): continue
                                if any(len(ev[AT[m, clip] + q + d]) + sum(d == e_ for e_, *_ in F_) + len(put.get((clip, q + d), ())) > 3 for d, *_ in F_): continue
                                z = there.copy()
                                for d, k, *_ in F_: z[q + d:q + d + LIVE[k - 1]] += 1
                                if z.max() > S.MOST[m] or (z + base).max() > (6 if m == 0 else 5) or any(shut[q + d] for d, *_ in F_): continue
                                for turn in (1, -1) if any(e for _, _, e, _ in F_) else (1,):
                                    tot = np.zeros(len(ys))
                                    for d, k, e, w in F_: j_ = np.arange(len(ys)) + turn * e; v = walls_(k, w)[q + d]; tot = np.maximum(tot, np.where((j_ < 0) | (j_ >= len(ys)), 99, v[np.clip(j_, 0, len(ys) - 1)]))
                                    want = 14 + 20 * rng.random(); want += 46 * band; cost = np.where(tot <= limit, 0, 1000) + tot + np.abs(ys - want) * .4 + (q - t) * .5 + (0 if f not in ('one', 'lone') else 30) + (bag.index(f) * 2 if f in bag else 0); j = int(cost.argmin())
                                    if cost[j] < 1000 and (best is None or cost[j] < best[0]): best = (cost[j], f, q, int(ys[j]), turn)
                        if best is None: t += 8; continue
                        _, f, q, y, turn = best
                        if f in bag: bag.remove(f)
                        for d, k, e, w in S.FORMS[f]:
                            how = int(rf.choice(SLOWF[m])) if k == 2 else int(rf.choice(QUICKF[m][1])) if rf.random() < QUICKF[m][0] else 0; yy = y + turn * e; j_ = np.clip(np.arange(yy - 10, yy + 11) - 1, 0, len(ys) - 1)
                            near = k == 1 and rf.random() < CHASE[m] and np.median(walls_(k, w)[q + d][j_]) <= limit and walls_(k, w)[q + d][j_].max() <= 60 and 11 <= yy <= HT - 20     # there is room for it to come after us
                            put.setdefault((clip, q + d), []).append((k, yy, w | how << 4 | 128 * bool(near))); FIRE.append((m, k, how, bool(near)))
                        for d, k, e, w in S.FORMS[f]: there[q + d:q + d + LIVE[k - 1]] += 1
                        count += 1; STAT.append((m, clip, q, f)); t = q + max(d for d, *_ in S.FORMS[f]) + S.REST[m] + int(rng.integers(0, 14)) + (34 if count % 4 == 0 else 0)
                    if len(films_) == 1 or clip == films_[0]: heavy[k_, band] = there[n_:]
        for (clip, t), L in put.items():
            assert t < LEN[m, clip], (m, clip, t)
            for which in ([clip, clip + '+'] if (m, clip + '+') in AT else [clip]):
                p = AT[m, which] + t; ev[p] += [(k, 64 + ph[t % 8, k - 1], y, w) for k, y, w in L]
            for r in R:
                if AT[m, clip] in r:
                    i = r.index(AT[m, clip]) + t
                    for k, *_ in L: on[r[i:i + LIVE[k - 1]], k - 1] = True; KID[r[i:i + LIVE[k - 1]], k - 1] = S.WHO[m][clip][k - 1]
        for clip, bs in S.BIGS[m].items():
            for a, b, *_ in bs: ev[AT[m, clip] + a].append((3, S.BIGHP[m], 0, 0)); ev[AT[m, clip] + b - 1].append((6, 0, 0, 0))
        for clip, f in S.FIRES[m].items():                                                 # what the scenery fires
            for t in range(LEN[m, clip]): ev[AT[m, clip] + t] += [(4, int(x), int(y), 0) for x, y in f(t)]
        for clip, ps in S.PODS[m].items():
            for which in ([clip, clip + '+'] if (m, clip + '+') in AT else [clip]):
                for t, k, y in ps:
                    p = AT[m, which] + t; z = [(sum(cell(p + j)[max(0, yy) // 2:(yy + 11) // 2 + 1, max(0, 63 - j) // 2:min(32, (75 - j) // 2)].sum() for j in range(0, 60, 2)) + abs(yy - y) * .1, yy) for yy in range(8, HT - 18, 2)]; ev[p].append((10, 0, min(z)[1], k))
        for clip, ps in S.HIDE[m].items():
            for t, k, y in ps:
                assert t + 66 <= LEN[m, clip] and not any(t < b_ + 4 and t + 70 > a_ for a_, b_, *_ in S.BIGS[m].get(clip, ())) and not any(abs(t - q) < 68 for q, *_ in S.PODS[m].get(clip, ())), ('hidden where something else is', m + 1, clip, t)
                p = AT[m, clip] + t; ok = lambda yy, j: cell(p + j)[yy // 2:(yy + 11) // 2 + 1, (63 - j) // 2:min(32, (75 - j) // 2)].sum(); z = [(sum(ok(yy, j) for j in range(4, 56, 2)) + abs(yy - y) * .15, yy) for yy in range(6, HT - 14, 2)]; q = min(z); assert q[0] < 40, ('hidden in the rock', m + 1, clip, t, q); ev[p].append((12, 0, q[1], k))
        for i in range(M.PHASES):
            for t in range(LOOP):
                for k, x, y, w in S.bossev(m, i + 1, t // 2) if t % 2 == 0 else ():
                    ev[AT[m, str(i + 1)] + t].append((k, 64 + ph[t % 8, k - 1] if x is None else x, y, w | (int(rf.choice((1, 3, 2, 4) if m > 2 else (1, 3))) << 4 if k < 3 else 0)))
                    if k < 3:
                        for q in range(M.PHASES):
                            for j in range(LIVE[k - 1]): on[AT[m, str(q + 1)] + (t + j) % LOOP, k - 1] = True
        for (mm, clip), p in AT.items():                                                   # the lit film is the dark one, picture for picture
            if mm == m and clip.endswith('+'): d = AT[m, clip[:-1]]; on[p:p + LEN[m, clip]] = on[d:d + LEN[m, clip]]; KID[p:p + LEN[m, clip]] = KID[d:d + LEN[m, clip]]
    for p, z in ZONE.items(): ev[p].append((11, z & 255, z >> 8, 0))
    for p, k in BEGIN.items(): ev[p].append((k, 0, 0, 0))
    for p, L in JUMP.items():
        for to, low in L: ev[p].append((7, to & 255, to >> 8, low))
    for p, e in enumerate(ev): assert len(e) <= 4, (WHERE[p], e)
    return ev, dx, phi, on, worst
NX, NY = 53, 24
def spread(m): q = np.pad(m, 1); return np.logical_or.reduce([q[1 + i:q.shape[0] - 1 + i, 1 + j:q.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
def roomy(free):
    room = np.zeros(free.shape, np.int8); m = free.copy()
    for _ in range(5): room += m; q = np.pad(m, ((0, 0), (1, 1), (1, 1)), constant_values=True); m = m & q[:, 2:, 1:-1] & q[:, :-2, 1:-1] & q[:, 1:-1, 2:] & q[:, 1:-1, :-2]
    return room
def ways_tall(tall):
    """the same for the tall places, 52 heights: free, from where one can still come through to the last screen, and room"""
    c = cells4(tall); n = 52; X_, Y_ = np.arange(NX) * 2, np.arange(n) * 2; free = np.ones((TN, NX, n), bool)
    for dx in (4, 10, 16):
        for dy in (2, 6): free &= ~c[:, ((Y_ + dy) // 4)[None, :], ((X_ + dx) // 4)[:, None]]
    out = []; side = Y_[None, :] >= FORKY
    for low in (0, 1):
        back = free.copy()
        for p in range(TN - 1, -1, -1):
            q = after(p + T0, low) - T0
            if q >= TN: back[p, :, :28] = False; continue                                  # (one comes to the fight in the lower half)
            b = free[p] & spread(back[q])
            if any(k for _, k in JUMP.get(p + T0, [])): b = b & (side if low else ~side)
            back[p] = b
        out.append(back)
    return free, out, roomy(free)
def ways(sol):
    """can it be flown without touching anything?  -> free, and for the upper and the lower way where one can still come through from (picture, x / 2, y / 2)"""
    c = cells(sol); X_, Y_ = np.arange(NX) * 2, np.arange(NY) * 2; free = np.ones((N, NX, NY), bool)
    for dx in (4, 10, 16):
        for dy in (2, 6): free &= ~c[:, ((Y_ + dy) // 2)[None, :], ((X_ + dx) // 4)[:, None]]
    def spread(m): q = np.pad(m, 1); return np.logical_or.reduce([q[1 + i:NX + 1 + i, 1 + j:NY + 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    out = []; side = Y_[None, :] >= FORKY
    for low in (0, 1):
        back = free.copy()
        for turn in (0, 1):                                                                # (twice, for the loops)
            for p in range(N - 2, -1, -1):
                q = after(p, low); b = free[p] & spread(back[q]); L = JUMP.get(p, [])
                if any(k for _, k in L): b = b & (side if low else ~side)
                back[p] = b
        out.append(back)
    room = np.zeros((N, NX, NY), np.int8); m = free.copy()
    for _ in range(5): room += m; q = np.pad(m, ((0, 0), (1, 1), (1, 1)), constant_values=True); m = m & q[:, 2:, 1:-1] & q[:, :-2, 1:-1] & q[:, 1:-1, 2:] & q[:, 1:-1, :-2]
    return free, out, room
