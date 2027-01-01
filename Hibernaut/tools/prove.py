"""Can the quest be finished from every order of hearths, and is there nowhere to be stuck?   py tools/prove.py [-v]
The hibernaut's own way of moving (a cell a picture, the game's jump a little weakened), done for all places at once."""
import numpy as np, sys, os, hashlib, inspect
from world import *
H = CH * 4; SC = np.array([i in SOLID for i in range(16)])
def shift(a, dx, dy):
    o = np.zeros_like(a); h, w = a.shape; y0, y1 = max(0, dy), min(h, h + dy); x0, x1 = max(0, dx), min(w, w + dx)
    if y0 < y1: o[y0:y1, x0:x1] = a[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    return o
def wide(c): return c | shift(c, 1, 0)                                                   # we stand with the middle of our feet between cells x-1 and x
def climbs():
    v = -5.6; y = 0.; o = []
    while v < 6: v = min(6., v + .6); n = y + v; o.append(int(np.floor(n)) - int(np.floor(y))); y = n
    return o
ARCV = climbs(); UPN = sum(1 for d in ARCV if d < 0)
def reach(r, warm, pw, opened, starts, beaten, stop=None):
    """-> where we can stand or hang: rows x cells.  stop: enough as soon as one of these is reached (tools/traps.py)"""
    c = REG[r].cells(warm, opened); big = np.repeat(c, 4, 0); sol = wide(SC[big]); g = lambda k: wide(big == k)
    bad = np.zeros((H, CW), bool); q = REG[r]
    for k, x0, y0, x1, y1 in q.zones:
        if not pw >> {DARK: LAMP, DEEP: COAT}[k] & 1: bad[y0 * 4:y1 * 4, x0:x1] = True
    if q.boss and not beaten and (warm or q.boss[0] == 5): b = q.boss; bad[b[2] * 4:b[4] * 4 + 1, b[1]:b[3]] = True; back = bad.copy()
    def fits(n):                                                                         # feet on row y: rows y-n to y-1 clear
        o = np.ones((H, CW), bool)
        for d in range(1, n + 1): o &= ~shift(sol, 0, d)
        return o
    ok = fits(13) & ~shift(bad, 0, 1); okc = (fits(7) & ~shift(bad, 0, 1)) if pw & 1 << CURL else ok
    led = wide((big == LEDGE) | (np.repeat((c == VINE) & ~np.vstack([np.zeros((1, CW), bool), c[:-1] == VINE]), 4, 0))); topled = led & ~shift(led, 0, 1);      # (one can stand on the top of a vine)
    floor = sol | topled; harm = shift(big == HARM, 0, 1); fit = ok & ~harm
    wat = shift(big == WATER, 0, 5); fl = shift((big == FLOWR) | (big == FLOWL), 0, 5); swim = (wat | (fl if pw & 1 << FINS else False)) & fit; flow = fl & fit & ~swim
    vine = (shift(big == VINE, 0, 6) | shift(big == VINE, 0, 1)) & fit; ice = shift(big == ICE, 0, 6); cling = (shift(ice, 2, 0) | shift(ice, -1, 0) | shift(ice, 1, 0)) & fit if pw & 1 << PICKS else np.zeros_like(fit)
    rings = np.zeros_like(fit)
    seen = np.zeros((H, CW), bool)
    for x, y in starts: seen[y * 4, x] = True
    rs = [(y, x) for y, x in zip(*np.nonzero(c == RING))] if pw & 1 << LINE else []
    air = [np.zeros((H, CW), bool) for _ in range(len(ARCV) + 1)]; NB = 2 if pw & 1 << WIND else 1; lay = [[a.copy() for a in air] for _ in range(NB)]; n = -1
    def step(a, dy, okk=None):
        o = np.zeros_like(a); f = fit if okk is None else okk; a = a | shift(a, 1, 0) & f | shift(a, -1, 0) & f
        s = 1 if dy > 0 else -1; land = np.zeros_like(a)
        for _ in range(abs(dy)):
            if s > 0: land |= a & floor; a = a & ~floor
            a = shift(a, 0, s) & f
        return a, land
    while seen.sum() != n:
        if stop is not None and (seen & stop).any(): return seen
        n = seen.sum(); stand = seen & floor & okc
        for _ in range(60):                                                              # walking and crawling, a step up or down
            s = stand | shift(stand, 1, 0) & okc | shift(stand, -1, 0) & okc
            for d in (1, 2, 3, 4): s |= (shift(stand, 1, -d) | shift(stand, -1, -d) | shift(stand, 1, d) | shift(stand, -1, d)) & okc
            s &= floor
            if (s == stand).all(): break
            stand = s
        seen |= stand; seen |= shift(stand & topled & ok, 0, 1) & fit; free = seen & fit;                 # (and down through a ledge, or from the top of a vine)
        edge = (shift(stand, 1, 0) | shift(stand, -1, 0)) & fit & ~floor
        for _ in range(120):                                                             # swimming, climbing
            w = free & (swim | vine | cling); s = free | (shift(w, 1, 0) | shift(w, -1, 0) | shift(w, 0, 1) | shift(w, 0, -1)) & fit & (swim | vine | cling | shift(swim, 0, -2) | shift(vine | cling, 0, -4))
            if (s == free).all(): break
            free = s
        seen |= free; hold = free & (floor | swim | vine | cling | rings)
        for b in range(NB):
            L = lay[b]; L[0] |= hold if b == 0 else np.zeros_like(hold)
            if b == 0: L[UPN] |= edge | (free & ~floor) | (stand & topled & ok)
            else:
                for k in range(2, len(ARCV)): L[0] |= lay[0][k]
            for k, dy in enumerate(ARCV):
                a, land = step(L[k], dy); L[k + 1] |= a; seen |= land | a & (swim | vine | cling)
                if k < UPN: L[UPN] |= a
            a = L[-1]
            for _ in range(70):
                a, land = step(a, 6); seen |= land | a & (swim | vine | cling); L[-1] |= a
                if not a.any(): break
        for y, x in rs:                                                                  # a line up to a ring: from anywhere below it, on a clear slope
            if rings[y * 4 + 13, x]: continue
            tot = seen & fit
            for L in lay:
                for l in L: tot |= l
            far = lambda n0, dx: any(SC[c[min(CH - 1, max(0, y + n0 * i // 12)), x + dx * i // 12]] for i in range(13))
            if any(rings[y2 * 4 + 13, x2] and abs(x2 - x) < 24 and -7 < y2 - y < 10 and not far(y2 - y + 1, x2 - x) for y2, x2 in rs): rings[y * 4 + 13, x] = seen[y * 4 + 13, x] = True; continue      # (src/rings.asm: from ring to ring,)
            for dx in range(-23, 24):                                                    # (and from below)
                for dy in range(4, 13):
                    yy, xx = y * 4 + dy * 4, x + dx
                    if 0 <= xx < CW and yy < H and not rings[y * 4 + 13, x] and tot[yy, xx] and not far(dy - 2, dx): rings[y * 4 + 13, x] = seen[y * 4 + 13, x] = True
    return seen
def at(s, x, f, w=3, up=9): return s[max(0, f * 4 - up):f * 4 + 2, max(0, x - w):x + w + 1].any()
def in_(s, x0, y0, x1, y1): return s[y0 * 4:y1 * 4 + 1, x0:x1].any()
CACHE = {}; CODE = hashlib.md5(inspect.getsource(reach).encode()).hexdigest(); os.makedirs('build/reach', exist_ok=True)
def matters(r, warm, pw):
    """only the powers that change where we can go here"""
    q = REG[r]; ks = {k for k, *_ in q.both + (q.warm if warm else q.cold)}; zs = {z[0] for z in q.zones}
    return pw & (1 << CURL | 1 << WIND | (1 << LAMP if DARK in zs else 0) | (1 << COAT if DEEP in zs else 0) | (1 << PICKS if ICE in ks else 0) | (1 << FINS if ks & {FLOWR, FLOWL} else 0) | (1 << LINE if RING in ks else 0))
def rch(r, warm, pw, op, st, bt):
    pw = matters(r, warm, pw)
    k = (r, warm, pw, op, st, bt)
    if k not in CACHE:
        q = REG[r]; h = hashlib.md5(repr((CODE, q.cells(warm, op).tobytes(), q.zones, q.boss, pw, sorted(st), bt, warm)).encode()).hexdigest(); f = 'build/reach/%s' % h     # (kept from run to run, and for the other processes)
        try: CACHE[k] = np.unpackbits(np.fromfile(f, np.uint8)).reshape(H, CW).astype(bool)
        except (FileNotFoundError, ValueError): CACHE[k] = reach(r, warm, pw, op, st, bt); np.packbits(CACHE[k]).tofile(f + '.%d' % os.getpid()); os.replace(f + '.%d' % os.getpid(), f)
    return CACHE[k]
TRAPS = set(); ENT = {}
def explore(pos, warm, pw, op, beat, taken, log=None):
    """everything that only adds, until nothing new.  -> state, hearths in reach"""
    while True:
        before = (pw, op, beat, taken); ent = {r: set() for r in range(8)}; ent[pos[0]].add(pos[1:]); done = {}; todo = [pos[0]]; hearths = []; fin = False
        while todo:
            r = todo.pop(); q = REG[r]; st = frozenset(ent[r])
            if done.get(r) == st: continue
            done[r] = st; w = warm >> r & 1; o = frozenset(i for a, i in op if a == r); s = rch(r, w, pw, o, st, r in beat)
            for i, (k, x, f) in enumerate(q.items):
                if at(s, x, f) and (r, i) not in taken:
                    taken = taken | {(r, i)}
                    if k < 10: pw |= 1 << k; log is not None and log.append('%s: power %d' % (NAMES[r], k))
            for i, (k, x0, y0, x1, y1, *sw) in enumerate(q.walls):
                if (r, i) in op: continue
                near = in_(s, x0 - 3, y0, x0 + 1, y1) or in_(s, x1, y0, x1 + 4, y1)
                if k == CRACK and near and pw & 1 or k == PLATE and near and pw >> BREAKER & 1 or k == GATE and pw >> ARC & 1 and in_(s, sw[0] - 7, sw[1] - 4, sw[0] + 8, sw[1] + 6): op = op | {(r, i)}; log is not None and log.append('%s: wall %d' % (NAMES[r], i))
            if q.boss and r not in beat and (w or q.boss[0] == 5) and in_(s, q.boss[1] - 3, *q.boss[2:3], q.boss[3] + 4, q.boss[4]): beat = beat | {r}; log is not None and log.append('%s: guardian' % NAMES[r])
            for x0, y0, x1, y1, t, x, y in q.doors:
                if in_(s, x0 - 1, y0, x1 + 1, y1) and (x, y) not in ent[t]: ent[t].add((x, y)); todo.append(t)
            if q.hearth and at(s, q.hearth[0], q.hearth[1], 16): hearths.append(r); fin |= r == HEART
        if (pw, op, beat, taken) == before:
            for r in done:                                                               # wherever we rest or are drawn to: is there a way on, or back?
                q = REG[r]; w = warm >> r & 1; o = frozenset(i for a, i in op if a == r); s = rch(r, w, pw, o, frozenset(ent[r]), r in beat)
                for x, f in [(x, f) for _, x, f in q.items] + q.cradles + [d[5:] for a in REG for d in a.doors if d[4] == r]:
                    if at(s, x, f, 1, 2):
                        ys = np.nonzero(s[f * 4 - 2:f * 4 + 2, x])[0]
                        if not len(ys) or (f * 4 - 2 + ys[0]) % 4: continue
                        t = rch(r, w, pw, o, frozenset([(x, (f * 4 - 2 + ys[0]) // 4)]), r in beat)
                        if not any(in_(t, d[0] - 1, d[1], d[2] + 1, d[3]) for d in q.doors) and not (q.hearth and at(t, *q.hearth, 16)): TRAPS.add((NAMES[r], 'warm' if w else 'cold', x, f, ''.join(str(i) for i in range(10) if pw >> i & 1)))
        if (pw, op, beat, taken) == before: ENT.clear(); ENT.update({r: frozenset(ent[r]) for r in done}); return pw, op, beat, taken, sorted(set(hearths)), fin, sorted(r for r in done)
def expand(a):
    pos, warm, pw, op, beat, taken, path = a; log = []; TRAPS.clear(); return pos, warm, path, explore(pos, warm, pw, op, beat, taken, log), log, set(TRAPS)
def main():
    from multiprocessing import Pool; v = '-v' in sys.argv; seen = {}; bad = fins = 0; traps = set(); lev = [(START, 0, 0, frozenset(), frozenset(), frozenset(), [])]
    with Pool(6) as pool:
        while lev:                                                                       # one more hearth each time round
            nxt = {}
            for pos, warm, path, (pw, op, beat, taken, hs, fin, rs), log, tr in pool.map(expand, lev, 1):
                traps |= tr; key = (pos, warm, pw)
                if key in seen: continue
                seen[key] = path; fins += fin
                if v: print(' ' * len(path), [NAMES[p][4:7] for p in path], 'powers', ''.join(str(i) for i in range(10) if pw >> i & 1), 'hearths', hs, 'regions', rs, 'END' if fin else '', '|', ', '.join(log))
                if fin: continue
                go = [h for h in hs if h != HEART and (not warm >> h & 1 or pw >> DAMPER & 1)]
                if not go: bad += 1; print('STUCK after', [NAMES[p] for p in path], 'powers', [i for i in range(10) if pw >> i & 1], 'regions', rs, 'hearths', hs)
                for h in go:
                    p = (h, REG[h].hearth[0] - 9, REG[h].hearth[1]); k = (p, warm ^ 1 << h, pw, op, beat, taken); nxt.setdefault(k, k + (path + [h],))
            lev = list(nxt.values())
    for t in sorted({t[:4] for t in traps}): print('TRAP', t, min((u[4] for u in traps if u[:4] == t), key=len))
    if bad or traps: raise SystemExit('%d ways to be stuck' % (bad + len({t[:4] for t in traps})))
    print('proved: %d states of the quest, %d of them at the end, nobody ever stuck' % (len(seen), fins))
def pictures():
    import os; from PIL import Image; os.makedirs('build/maps', exist_ok=True); PAL = np.array([[20, 20, 30], [110, 110, 120], [200, 200, 90], [40, 160, 40], [40, 70, 190], [230, 60, 40], [150, 210, 230], [190, 120, 60], [200, 90, 160], [90, 220, 160], [70, 110, 240], [70, 110, 240], [255, 255, 255], [0] * 3, [0] * 3, [0] * 3], np.uint8)
    for r, q in enumerate(REG):
        im = np.zeros((2 * CH + 2, CW, 3), np.uint8)
        for w in (0, 1):
            s = reach(r, w, 1023, frozenset(range(8)), frozenset([d[5:] for a in REG for d in a.doors if d[4] == r] + ([START[1:]] if r == 0 else [])), True); a = PAL[q.cells(w)].copy(); sm = s.reshape(CH, 4, CW).any(1); a[sm] = a[sm] // 2 + np.array([90, 60, 0], np.uint8)
            for k, x, f in q.items: a[f - 2:f, x - 1:x + 1] = (255, 0, 255) if k < 10 else (255, 160, 200)
            for x, f in q.cradles: a[f - 2:f, x - 1:x + 1] = (0, 255, 255)
            for x0, y0, x1, y1, *_ in q.doors: a[y0:y1, x0:x1] = (0, 255, 0)
            if q.hearth: x, f = q.hearth; a[f - 5:f, x - 2:x + 2] = (255, 140, 0)
            for e in q.ents[w]: a[min(CH - 1, e[2] - (e[0] != 3)), e[1]] = (255, 0, 0)
            im[w * (CH + 2):w * (CH + 2) + CH] = a
        Image.fromarray(im).resize((CW * 4, (2 * CH + 2) * 4), 0).save('build/maps/%d.png' % r)
if __name__ == '__main__': pictures(); main()
