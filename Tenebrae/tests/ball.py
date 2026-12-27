"""The Ballroom's own creatures, standing and turned: does each keep its rule?   py tests/ball.py -> build/t/b_*.png
The couple sees nobody until one of them is cut down; the mask moves only while she looks away; the chandelier drips; the footman's glass flies, and can be struck; the mirror gives back a blow, and only a blow."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; NAME = {1: 'couple', 2: 'mask', 3: 'lustre', 7: 'footman', 8: 'mirror'}; E = lambda i, o: '$%X' % (0xF000 + 11 * i + o)
def meet(z, w, i, kind, dx, ret=0):
    """puts creature i back as it was, everybody else away, and her dx beside it on the same floor"""
    e = z.home[i]; g = Q.W[getattr(z, "wing", 6)].cells(w); y = e['y'] // 4
    while g[y, e['x'] // 4] not in (1, 2): y += 1
    def there(d): x = (e['x'] + d) // 4; return 2 < x < 253 and (g[y, x - 2:x + 3] != 0).all() and Q.np.isin(g[y - 5:y, x - 2:x + 3], (Q.AIR, Q.WATER)).all()
    dx = dx if there(dx) else -dx; assert there(dx), 'no room beside it'
    z('poke lifemax 12'); z.put(e['x'] + dx, y * 4); z('until controls 200'); [z('poke %s 0' % E(j, 0)) for j in range(23)]; z('frames 30'); z.tap('F', 4, 30); X = e['x'] + dx + z.ox; z('until controls 200'); z('poke hx %d' % (X & 255)); z('poke hx+1 %d' % (X >> 8))      # (waking up brings everybody back; one of them may have pushed her, or she has found something)
    for o, v in ((0, kind), (1, e['x'] + z.ox & 255), (2, e['x'] + z.ox >> 8), (3, e['y'] + z.oy & 255), (4, e['y'] + z.oy >> 8), (5, 0), (6, e['life']), (7, 0), (8, 0), (9, 0), (10, 0)): z('poke %s %d' % (E(i, o), v))
    z('poke hinv 0'); z('poke hlife 12'); z('frames 4'); return dx
def look(z, side): z('until controls 200'); z('poke hface %d' % (side < 0))
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.begin(); w and z.turn(); z.at(6, w).put(120 * 4, (86 if w else 90) * 4); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('b_%d%s_%s' % (w, NAME[kind], n)); done = 0
    def watch(i, n, every=lambda k: None, keep=1):
        o = []
        for k in range(n): every(k); z.step(z.now if hasattr(z, 'now') else '', 2); e = ent(z, i); e['hurt'] = z.peek('hinv')[0] > 0; e['hx'] = z.word('hx'); o.append(e); keep and z('poke hlife 12')
        return o
    for i in L:
        if done == 2: break
        z.now = ''
        try: dx = meet(z, w, i, kind, dict([(1, 60), (2, 48), (3, 0), (7, 44), (8, 20)])[kind])
        except AssertionError: continue
        done += 1; side = -1 if dx > 0 else 1                                              # which way to look at it
        if kind == 1:
            o = watch(i, 70); pic('dance%d' % done); xs = [e['x'] for e in o]; say(max(xs) > min(xs) + 8 and all(e['st'] == 0 for e in o), 'dances from %d to %d, sees nobody' % (min(xs), max(xs))); z('until controls 200'); z('poke %s 9' % E(i, 6)); meet(z, w, i, 1, 22); z('poke %s 9' % E(i, 6)); look(z, side); z.tap('F', 4, 2); e = ent(z, i); n = 0
            while e['st'] == 0 and n < 8: e = ent(z, i); look(z, -1 if z.word('hx') > e['x'] else 1); z.tap('F', 4, 10); n += 1
            say(ent(z, i)['st'] > 0 and ent(z, i)['kind'] == 1, 'one of them cut down: life %d' % ent(z, i)['life']); pic('mourns%d' % done); e = ent(z, i); x = z.word('hx'); o = watch(i, 60); pic('widow%d' % done); say(any(e['hurt'] for e in o), 'the other comes: from %d to %d, she at %d' % (o[0]['x'], o[-1]['x'], x))
        if kind == 2:
            look(z, side); o = watch(i, 24); a = o[-1]; b = o[0]; pic('seen%d' % done); say((a['x'], a['y']) == (b['x'], b['y']), 'looked at, it stays at %d %d' % (a['x'], a['y'])); look(z, -side); o = watch(i, 44); pic('near%d' % done); d = lambda e: abs(e['x'] - e['hx']) + abs(e['y'] - z.word('hy') + 0); say(d(o[-1]) < d(o[0]) - 20 or any(e['hurt'] for e in o), 'looked away from, it comes: %d to %d, hurts her %s' % (o[0]['x'], o[-1]['x'], any(e['hurt'] for e in o)))
        if kind == 3:
            o = watch(i, 72); pic('drip%d' % done); say(any(e['hurt'] for e in o), 'what falls from it burns her, state to %d, down %d' % (max(e['st'] for e in o), 4 * max(e['way'] for e in o))); e = z.home[i]; meet(z, w, i, 3, 28); o = watch(i, 72, lambda k: k in (49, 54, 58, 63) and pic('drop%d_%d' % (done, k))); say(not any(e['hurt'] for e in o), 'and not beside it')
        if kind == 7:
            o = watch(i, 56, lambda k: k in (24, 32, 36) and pic('serves%d_%d' % (done, k))); say(any(e['hurt'] for e in o) and max(e['st'] for e in o) > 11, 'throws at her, %d away: state to %d, hurts %s' % (abs(dx), max(e['st'] for e in o), any(e['hurt'] for e in o)))
        if kind == 8:
            o = watch(i, 40); say(not any(e['hurt'] or e['st'] for e in o), 'left alone, it is only a mirror'); look(z, side); z.tap('F', 4, 0); o = watch(i, 20, lambda k: k in (4, 8) and pic('strikes%d_%d' % (done, k))); say(any(e['hurt'] for e in o), 'struck, it strikes: life %d of %d' % (o[-1]['life'], z.home[i]['life'])); meet(z, w, i, 8, abs(dx)); look(z, side); z.tap('F', 4, 0); z.now = 'D'; o = watch(i, 20); pic('ducks%d' % done); say(not any(e['hurt'] for e in o), 'but not whoever ducks')
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
