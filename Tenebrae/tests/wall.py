"""The Outer Wall's own creatures, standing and turned: does each keep its rule?   py tests/wall.py -> build/t/w_*.png
The cannonball cannot be cut, but goes off where it is struck to, and breaks at the end of its floor, and what is in its way with it; the raven comes down in a curve; the bats sleep until somebody strikes or jumps below them; the archer's arrow comes down where she was; the wind blows her back, unless she ducks."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, ball, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; E = ball.E; NAME = {1: 'ball', 2: 'raven', 3: 'bats', 7: 'archer', 8: 'wind'}; look = ball.look
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.wing = 0; z.begin(); w and z.turn(); x, y = Q.W[0].beds[w][0]; z.at(0, w).put(x * 4, y * 4); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('w_%d%s_%s' % (w, NAME[kind], n)); done = took = 0; z.now = ''
    def watch(i, n, every=lambda k: None):
        o = []
        for k in range(n): every(k); z.step(z.now, 2); e = ent(z, i); e['hurt'] = z.peek('hinv')[0] > 0; e['hx'] = z.word('hx'); e['hy'] = z.word('hy'); e['mode'] = z.peek('hmode')[0]; o.append(e); z('poke hlife 12')
        return o
    hurt = lambda o: any(e['hurt'] for e in o); side = lambda e: 1 if e['x'] > z.word('hx') else -1
    def m(i, dx):
        z.now = ''
        for d in (dx, dx - 6, dx - 10, 14):
            try: ball.meet(z, w, i, kind, d); break
            except AssertionError as e:
                if d == 14 or 'no room' not in str(e): raise
        z.step('', 6)
    def cut(i, wait=4): look(z, side(ent(z, i))); a = ent(z, i); z.tap('F', 4, wait); return a, ent(z, i)
    def until(i, f, n=90):
        while not f(ent(z, i)) and n: z('poke hlife 12'); z.step('', 2); n -= 1
        return n > 0
    def kill(i, n=12):
        """follows it and strikes until it is cut -> strokes"""
        a = ent(z, i); k = 0
        while ent(z, i)['kind'] == kind and ent(z, i)['life'] == a['life'] and k < n:
            for _ in range(20):
                d = ent(z, i)['x'] - z.word('hx')
                if abs(d) < 18: break
                z.step('R' if d > 0 else 'L', 2)
            z('poke hinv 9'); cut(i); k += 1
        return k
    for i in L:
        if done == 2: break
        try: m(i, {1: 30, 2: 40, 3: 14, 7: 34, 8: 34}[kind])
        except AssertionError: continue
        done += 1; h = z.home[i]
        if kind == 1:
            z('poke hinv 0'); o = watch(i, 70, lambda k: k == 5 and pic('rolls%d' % done)); say(max(e['x'] for e in o) - min(e['x'] for e in o) > 12, 'rolls to and fro: %d to %d' % (min(e['x'] for e in o), max(e['x'] for e in o)))
            m(i, 0); z('poke hinv 0'); say(hurt(watch(i, 8)), 'over whoever stays'); m(i, 18); n = 0
            while ent(z, i)['kind'] == 1 and ent(z, i)['st'] == 0 and n < 14: d = ent(z, i)['x'] - z.word('hx'); abs(d) > 20 and z.step('R' if d > 0 else 'L', 2); z('poke hinv 30'); a, b = cut(i, 0); z.step('', 2); b = ent(z, i); n += 1
            say(b['st'] == 1 and b['life'] == a['life'] or b['kind'] != 1, 'struck, it goes off: state %d, %d strokes' % (b['st'], n)); a = b; z.step('', 6); b = ent(z, i); pic('sent%d' % done); say(b['kind'] != 1 or abs(b['x'] - a['x']) >= 8, 'quickly: %d to %d' % (a['x'], b['x']))
            if not took and ent(z, i)['kind'] == 1 and ent(z, i)['t'] < 24:                                        # an archer in its way
                took = 1; z('until controls 200'); j = (i + 1) % 23; e = ent(z, i); X = e['x'] + z.ox + (-16 if e['way'] & 1 else 16); Y = e['y'] + z.oy
                for a, v in ((0, 7), (1, X & 255), (2, X >> 8), (3, Y & 255), (4, Y >> 8), (5, 0), (6, 12), (7, 0), (8, 0), (9, 0), (10, 0)): z('poke %s %d' % (E(j, a), v))
                z.step('', 16); say(ent(z, j)['kind'] != 7, 'and takes an archer with it: kind %d' % ent(z, j)['kind'])
            n = 0
            while ent(z, i)['kind'] == 1 and n < 200: d = ent(z, i)['x'] - z.word('hx'); z.step(('R' if d > 20 else 'L' if d < -20 else '') + 'J' * (abs(d) > 20 and n // 6 % 2), 2); z('poke hlife 12'); n += 1
            say(ent(z, i)['kind'] != 1, 'and breaks at the end, after %d' % n)
        if kind == 2:
            z('poke hinv 0'); o = watch(i, 60, lambda k: k in (6, 12, 18, 26) and pic('comes%d_%d' % (done, k))); say(max(e['st'] for e in o) > 27, 'calls and comes down: from %d to %d, she at %d' % (o[0]['y'], max(e['y'] for e in o), o[0]['hy'])); say(hurt(o), 'on whoever stays')
            m(i, 40); until(i, lambda e: e['st'] in range(1, 9)); z.now = 'D'; z('poke hinv 0'); o = watch(i, 26); z.now = ''; say(not hurt(o), 'it goes over whoever ducks: lowest %d, she at %d' % (max(e['y'] for e in o), o[-1]['hy'])); m(i, 30); n = 0
            b = a = ent(z, i)
            while b['kind'] == 2 and b['life'] == h['life'] and n < 8: n % 3 == 2 and m(i, 40); z('until controls 200'); until(i, lambda e: 12 <= e['st'] < 30 and abs(e['x'] - z.word('hx')) < 26 and abs(e['y'] - z.word('hy') + 7) < 11, 60); z('poke hinv 9'); cut(i); b = ent(z, i); n += 1
            say(b['life'] < h['life'] or b['kind'] != 2, 'can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
        if kind == 3:
            pic('sleep%d' % done); o = watch(i, 12); z.now = 'R'; o += watch(i, 6); z.now = 'L'; o += watch(i, 12); z.now = ''; say(max(e['st'] for e in o) == 0 or any(e['mode'] for e in o), 'they sleep while she walks by: state %d%s' % (max(e['st'] for e in o), ', but she fell' * any(e['mode'] for e in o))); m(i, 14); z('poke hinv 0'); look(z, 1); z.tap('F', 4, 4); o = watch(i, 60, lambda k: k in (6, 16) and pic('wake%d_%d' % (done, k))); say(max(e['st'] for e in o) > 0, 'a stroke wakes them, state %d' % max(e['st'] for e in o)); say(hurt(o), 'and they bite'); z('poke %s 129' % E(i, 9)); say(until(i, lambda e: e['st'] == 0, 200), 'they go home: at %d, was %d' % (ent(z, i)['y'], h['y'])); say(abs(ent(z, i)['y'] - h['y']) < 5 or ent(z, i)['x'] != h['x'], 'and hang as before')
            m(i, 14); z.tap('F', 4, 4); until(i, lambda e: abs(e['x'] - z.word('hx')) < 20 and abs(z.word('hy') - e['y']) < 14); n = kill(i, 16); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 3, 'can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
        if kind == 7:
            z('poke hinv 0'); o = watch(i, 60, lambda k: ent(z, i)['st'] in (14, 25) and pic('shoots%d_%d' % (done, ent(z, i)['st']))); say(max(e['st'] for e in o) > 25, 'shoots, state to %d' % max(e['st'] for e in o)); roof = lambda e: (Q.W[0].cells(w)[max(0, e['hy'] // 4 - 13):e['hy'] // 4 - 1, e['hx'] // 4 % 256] != Q.AIR).any(); say(hurt(o) or roof(o[-1]), 'and it comes down on whoever stays' if hurt(o) else 'she has a roof over her')
            m(i, 34); until(i, lambda e: 14 <= e['st'] < 25); a = ent(z, i); z.now = 'L' if side(a) > 0 else 'R'; z('poke hinv 0'); s = z.word('hx'); o = watch(i, 14); z.now = ''; say(not hurt(o) or abs(o[-1]['hx'] - s) < 8, 'not on whoever walks: %d to %d' % (s, o[-1]['hx'])); m(i, 17); n = kill(i, 10); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 7, 'can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
        if kind == 8:
            z('poke hinv 0'); until(i, lambda e: e['st'] >= 14); a = ent(z, i); s = z.word('hx'); o = watch(i, 16, lambda k: k in (4, 9) and pic('blows%d_%d' % (done, k))); say(abs(o[-1]['hx'] - a['x']) > abs(s - a['x']) + 8 or o[-1]['hx'] == o[-6]['hx'], 'blows her back: from %d to %d, it is at %d' % (s, o[-1]['hx'], a['x'])); say(not hurt(o), 'without a scratch')
            m(i, 34); until(i, lambda e: e['st'] == 0 or e['st'] > 60); z.now = 'D'; until(i, lambda e: 1 <= e['st'] < 8); z.step('D', 12); s = z.word('hx'); o = watch(i, 18, lambda k: k == 6 and pic('ducks%d' % done)); z.now = ''; say(abs(o[-1]['hx'] - s) < 3, 'over whoever ducks: %d to %d, state %d' % (s, o[-1]['hx'], o[-1]['st'])); m(i, 17); n = kill(i, 14); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 8, 'can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
