"""Is there any place at all from which there is no way out?   py tools/traps.py [region ...]
prove.py looks at the places where one rests, takes something or comes in.  This one looks at EVERY floor one can get to, in every state of the quest, also before the last things were picked up.
A way out: a door; the hearth, if it is cold; or a power lying about with which there is one.  (Falling to our death is one too: so spikes, slag, and the dark without the lamp are not looked into.)"""
import sys, itertools, prove; from multiprocessing import Pool
from prove import *
def expand2(a):
    pos, warm, pw, op, beat, taken, path = a; e = explore(pos, warm, pw, op, beat, taken); out = set(); items = [(r, i) for r, i in e[3] - taken if REG[r].items[i][0] < 10 and REG[r].items[i][0] != CURL]
    for n in range(len(items) + 1):
        for ban in itertools.combinations(items, n):                                      # (these have not been picked up yet)
            p, o, b, *_ = explore(pos, warm, pw, op, beat, taken | set(ban))
            for r, st in prove.ENT.items(): out.add((r, warm >> r & 1, p, frozenset(i for q, i in o if q == r), st, r in b))
            if HEART in e[4] and HEART in prove.ENT: out.add((HEART, 1, p, frozenset(i for q, i in o if q == HEART), frozenset([(REG[HEART].hearth[0] - 9, REG[HEART].hearth[1])]), True))
    return a, e, out
def cases():
    seen = set(); out = set(); lev = [(START, 0, 0, frozenset(), frozenset(), frozenset(), ())]
    with Pool(6) as pool:
        while lev:
            nxt = {}
            for (pos, warm, *_, path), (pw, op, beat, taken, hs, fin, rs), o in pool.map(expand2, lev, 1):
                if (pos, warm, pw) in seen: continue
                seen.add((pos, warm, pw)); out |= o
                for h in hs:
                    if not fin and h != HEART and (not warm >> h & 1 or pw >> DAMPER & 1): k = ((h, REG[h].hearth[0] - 9, REG[h].hearth[1]), warm ^ 1 << h, pw, op, beat, taken); nxt.setdefault(k, k + (path + (h,),))
            lev = list(nxt.values())
    return out
def small(a):
    r, w, pw, op, st, bt = a; q = REG[r]; return r, w, matters(r, w, pw) | pw & sum({CRACK: 1 << CURL, PLATE: 1 << BREAKER, GATE: 1 << ARC}[t[0]] for t in q.walls), op, st, bt or not q.boss
def opens(r, pw, op, s):
    for i, (k, x0, y0, x1, y1, *sw) in enumerate(REG[r].walls):
        near = in_(s, x0 - 3, y0, x0 + 1, y1) or in_(s, x1, y0, x1 + 4, y1)
        if i not in op and (k == CRACK and near and pw & 1 or k == PLATE and near and pw >> BREAKER & 1 or k == GATE and pw >> ARC & 1 and in_(s, sw[0] - 7, sw[1] - 4, sw[0] + 8, sw[1] + 6)): op = op | {i}
    return op
def look(a):
    r, w, pw, op, st, bt = a; q = REG[r]; s = rch(r, w, pw, op, st, bt); c = q.cells(w, op); stop = np.zeros((H, CW), bool); bad = []; runs = []
    def add(x0, y0, x1, y1): stop[y0 * 4:y1 * 4 + 1, x0:x1] = True
    for d in q.doors: add(d[0] - 1, d[1], d[2] + 1, d[3])
    if q.hearth and not w: x, f = q.hearth; stop[max(0, f * 4 - 9):f * 4 + 2, x - 16:x + 17] = True
    if r == HEART and w: add(186, 20, 240, 24)
    fl = [(x, y) for y in range(1, CH) for x in range(1, CW) if s[y * 4, x] and any(c[y, k] in SOLID or c[y, k] == LEDGE or c[y, k] == VINE and c[y - 1, k] != VINE for k in (x - 1, x))]
    for x, y in fl:                                                                       # one place for each piece of floor
        if runs and runs[-1][1] == y and runs[-1][2] == x - 1: runs[-1][2] = x
        else: runs.append([x, y, x])
    left = [((a + b) // 2, y, a, b) for a, y, b in runs]
    for _ in range(3):                                                                    # (from a floor that is good itself there is a way out: once more, for those that were looked at too early)
        n = len(left); again = []
        for x, y, x0, x1 in left:
            p, o = pw, op
            while True:
                t = reach(r, w, matters(r, w, p), o, [(x, y)], bt, stop)
                if (t & stop).any(): stop[y * 4, x0:x1 + 1] = True; break
                p2 = p
                for k, u, f in q.items: p2 |= 1 << k if k < 10 and at(t, u, f) else 0
                o2 = opens(r, p2, o, t)
                if (p2, o2) == (p, o): again.append((x, y, x0, x1)); break
                p, o = p2, o2
        left = again
        if not left or len(left) == n: break
    return a, left
def main():
    ps = sorted({small(c) for c in cases()}, key=repr); ps = [p for p in ps if len(sys.argv) < 2 or str(p[0]) in sys.argv[1:]]; print(len(ps), 'cases', flush=True); all_ = {}
    with Pool(6) as pool:
        for (r, w, pw, op, *_), bad in pool.imap_unordered(look, ps, 1):
            for x, y, x0, x1 in bad: all_.setdefault((r, w, y, x0, x1), set()).add(''.join(str(i) for i in range(10) if pw >> i & 1) or '-')
    for (r, w, y, x0, x1), l in sorted(all_.items()): print('NO WAY OUT: %s %s, floor %d, cells %d to %d; powers %s' % (NAMES[r], ('cold', 'warm')[w], y, x0, x1, ' '.join(sorted(l, key=len))[:80]))
    if all_: raise SystemExit('%d places' % len(all_))
    print('every floor in %d cases: there is always a way out' % len(ps))
if __name__ == '__main__': main()
