"""The Cistern's own creatures, standing (most of it under water) and turned (dry): does each keep its rule?   py tests/cistern.py -> build/t/l_*.png
The crab's shell turns a blow, but it lands on its back, and there it can be cut; the light in the water comes nearer, and has a mouth behind it; what drips cannot be cut until it stands; the diver goes over her head when he is cut; the eel fills itself up and lets go: on land jump, in water be elsewhere."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, ball, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; E = ball.E; NAME = {1: 'crab', 2: 'light', 3: 'drip', 7: 'diver', 8: 'eel'}; look = ball.look
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.wing = 8; z.begin(); w and z.turn(); x, y = Q.W[8].beds[w][0]; z.at(8, w).put(x * 4, y * 4); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('l_%d%s_%s' % (w, NAME[kind], n)); done = 0; z.now = ''; g = Q.W[8].cells(w)
    def watch(i, n, every=lambda k: None):
        o = []
        for k in range(n): every(k); z.step(z.now, 2); e = ent(z, i); e['hurt'] = z.peek('hinv')[0] > 0; e['hx'] = z.word('hx'); e['hy'] = z.word('hy'); o.append(e); z('poke hlife 12')
        return o
    hurt = lambda o: any(e['hurt'] for e in o); side = lambda e: 1 if e['x'] > z.word('hx') else -1
    def m(i, dx): z.now = ''; ball.meet(z, w, i, kind, dx); z.step('', 6)                                   # (four pictures until everybody has been looked at)
    def cut(i, wait=4): look(z, side(ent(z, i))); a = ent(z, i); z.tap('F', 4, wait); return a, ent(z, i)
    def until(i, f, n=90):
        while not f(ent(z, i)) and n: z('poke hlife 12'); z.step('', 2); n -= 1
        return n > 0
    for i in L:
        if done == 2: break
        if kind == 2 and any(abs(z.home[i]['x'] - (x0 + x1) * 2) < 110 and abs(z.home[i]['y'] - (96 - y0 if w else y1) * 4) < 90 for x0, y0, x1, y1 in Q.W[8].ways if (y0 == 0 if w else y1 == 96)): continue      # (bitten, she might fall out of the wing here, and it after her)
        try: m(i, {1: 17, 2: 40, 3: 0, 7: 17, 8: 24}[kind])
        except AssertionError: continue
        if z.word('hy') < 0: say(False, 'she is in the fight, not here'); break
        done += 1; h = z.home[i]; wet = g[h['y'] // 4 - 2, h['x'] // 4] == 4; say(True, 'number %d, %s' % (i, 'under water' if wet else 'dry'))
        if kind == 1:
            pic('walks%d' % done); a, b = cut(i); say(b['st'] > 0 and b['life'] == a['life'], 'a blow turns it over, and does nothing else: life %d to %d, state %d' % (a['life'], b['life'], b['st'])); z.step('', 24); pic('over%d' % done); say(abs(ent(z, i)['x'] - a['x']) > 8, 'it slides from %d to %d' % (a['x'], ent(z, i)['x']))
            z('poke hinv 0'); o = watch(i, 16); say(not hurt(o), 'on its back it is harmless'); say(until(i, lambda e: e['st'] == 0), 'and then it is on its feet again'); m(i, 17); cut(i); z.step('', 16); n = 0; a = ent(z, i); b = a
            while b['life'] == a['life'] and b['kind'] == 1 and n < 12:
                for _ in range(12):
                    d = ent(z, i)['x'] - z.word('hx')
                    if abs(d) < 19: break
                    z.step('R' if d > 0 else 'L', 2)
                z('poke hinv 9'); _, b = cut(i); n += 1
            say(b['life'] < a['life'] or b['kind'] != 1, 'on its back it can be cut: life %d to %d, %d strokes' % (a['life'], b['life'], n)); m(i, 0); o = watch(i, 12); say(hurt(o), 'on its feet it pinches')
        if kind == 2:
            z('poke hinv 0'); o = watch(i, 110, lambda k: k in (4, 24, 60, 84) and pic('comes%d_%d' % (done, k))); j = [e['st'] for e in o]; say(max(j) > 9, 'comes to her from %d %d to %d %d, she at %d %d, and opens its mouth: state to %d' % (o[0]['x'], o[0]['y'], o[-1]['x'], o[-1]['y'], o[-1]['hx'], o[-1]['hy'], max(j))); say(hurt(o), 'and bites whoever waits for it')
            k = [e for e in o if 'x' in e]; say(all(g[e['y'] // 4 - 1, e['x'] // 4] in ((0, 2, 3) if w else (4, 2)) for e in k), 'and stays in the %s' % ('air' if w else 'water')); m(i, 14); n = 0; a = b = ent(z, i)
            while b['life'] == a['life'] and b['kind'] == 2 and n < 10: z('poke hinv 9'); _, b = cut(i); n += 1
            say(b['life'] < a['life'] or b['kind'] != 2, 'can be cut: life %d to %d, %d strokes' % (a['life'], b['life'], n))
        if kind == 3:
            m(i, 0); z('poke hinv 0'); o = watch(i, 12, lambda k: k in (0, 2, 5) and pic('falls%d_%d' % (done, k))); say(o[-1]['y'] > h['y'] + 8, 'it lets go when she is under it: %d to %d' % (h['y'], o[-1]['y'])); say(hurt(o), 'and hurts whoever it falls on'); until(i, lambda e: e['st'] == 2); pic('pool%d' % done); z('poke hinv 90'); a, b = cut(i); say(a['life'] == b['life'], 'lying it cannot be cut')
            until(i, lambda e: e['st'] == 3); z.step('', 20); pic('stands%d' % done); n = 0; a = b = ent(z, i)
            while b['life'] == a['life'] and b['kind'] == 3 and n < 12:
                d = b['x'] - z.word('hx'); abs(d) > 18 and z.step('R' if d > 0 else 'L', 4); z('poke hinv 90'); b['st'] == 3 and cut(i) or z.step('', 6); b = ent(z, i); n += 1
            say(b['life'] < a['life'] or b['kind'] != 3, 'standing it can: life %d to %d, %d strokes' % (a['life'], b['life'], n))
        if kind == 7:
            pic('walks%d' % done); s0 = side(ent(z, i)); a, b = cut(i, 4); say(b['life'] < a['life'] and b['st'] > 0, 'cut: life %d to %d, state %d' % (a['life'], b['life'], b['st'])); o = watch(i, 40, lambda k: k in (6, 14) and pic('leaps%d_%d' % (done, k))); say((o[25]['x'] - o[25]['hx']) * s0 < 0, 'he comes down on her other side: from %d to %d, she at %d' % (a['x'], o[25]['x'], o[25]['hx'])); 
            for d in (40, 32, 26):
                try: m(i, d); break
                except AssertionError: pass
            z('poke hinv 0'); o = watch(i, 150); say(hurt(o) or abs(o[-1]['x'] - o[-1]['hx']) < abs(o[0]['x'] - o[0]['hx']), 'and walks after her: %d to %d, she at %d' % (o[0]['x'], o[-1]['x'], o[-1]['hx']))
        if kind == 8:
            m(i, 24); z('poke hinv 0'); o = watch(i, 40, lambda k: k in (8, 20) and pic('fills%d_%d' % (done, k))); say(hurt(o), 'fills itself up and lets go: state to %d' % max(e['st'] for e in o)); m(i, 24); z('poke hinv 0'); until(i, lambda e: e['st'] >= (4 if wet else 16)); a = ent(z, i)
            if wet: z('poke hinv 0'); z.now = 'L' if side(a) > 0 else 'R'; o = watch(i, 26); say(not hurt(o) or abs(o[-1]['hx'] - a['x']) < 38, 'in the water be elsewhere: she got %d away' % abs(o[-1]['hx'] - a['x']))
            else: z.now = 'J'; o = watch(i, 14); say(not hurt(o), 'on land she jumps over it')
            z.now = ''; m(i, 17); n = 0; a = b = ent(z, i)
            while b['life'] == a['life'] and b['kind'] == 8 and n < 8: z('poke hinv 9'); _, b = cut(i); n += 1
            say(b['life'] < a['life'] or b['kind'] != 8, 'can be cut: life %d to %d' % (a['life'], b['life']))
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
