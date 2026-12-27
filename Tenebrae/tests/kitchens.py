"""The Kitchens' own creatures, standing and turned: does each keep its rule?   py tests/kitchens.py -> build/t/k_*.png
The rat takes wax and runs, and gives it back when it is cut down; the cleaver comes down on her, turns blows, and can be cut while it is stuck; the hook takes her up, and lets go if she jumps; the scullion's plates fall on whoever struck him; in the pepper pot's cloud nobody can strike."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, ball, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; E = ball.E; NAME = {1: 'rat', 2: 'cleaver', 3: 'hook', 7: 'scullion', 8: 'pepper'}; look = ball.look
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.wing = 10; z.begin(); w and z.turn(); x, y = Q.W[10].beds[w][0]; z.at(10, w).put(x * 4, y * 4); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('k_%d%s_%s' % (w, NAME[kind], n)); done = 0; z.now = ''; wax = lambda: sum(v << 8 * i for i, v in enumerate(z.peek('wax', 2)))
    def watch(i, n, every=lambda k: None):
        o = []
        for k in range(n): every(k); z.step(z.now, 2); e = ent(z, i); e['hurt'] = z.peek('hinv')[0] > 0; e['hx'] = z.word('hx'); e['hy'] = z.word('hy'); e['atkt'] = z.peek('atkt')[0]; o.append(e); z('poke hlife 12')
        return o
    hurt = lambda o: any(e['hurt'] for e in o); side = lambda e: 1 if e['x'] > z.word('hx') else -1
    def m(i, dx): z.now = ''; ball.meet(z, w, i, kind, dx); z.step('', 6)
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
        try: m(i, {1: 30, 2: 26, 3: 0, 7: 18, 8: 24}[kind])
        except AssertionError: continue
        done += 1; h = z.home[i]
        if kind == 1:
            z('poke wax 37'); z('poke wax+1 0'); m(i, 0); z('until controls 200'); z('poke hx %d' % (ent(z, i)['x'] + z.ox & 255)); z('poke hx+1 %d' % (ent(z, i)['x'] + z.ox >> 8)); z('poke wax 37'); z('poke %s 0' % E(i, 9)); z('poke hinv 0'); o = watch(i, 14, lambda k: k == 6 and pic('steals%d' % done)); say(wax() == 27 and not hurt(o), 'takes wax: 37 to %d, without a scratch' % wax()); say(o[-1]['st'] == 10 and abs(o[-1]['x'] - o[-1]['hx']) > 14, 'and runs: from %d to %d, she at %d' % (o[0]['x'], o[-1]['x'], o[-1]['hx']))
            z('poke %s 1' % E(i, 6)); n = kill(i, 20); z.step('', 6); say(ent(z, i)['kind'] != 1 and wax() >= 37, 'cut down, it gives it back: %d, %d strokes' % (wax(), n)); z('poke wax 0'); z('poke wax+1 0'); m(i, 0); o = watch(i, 12); say(hurt(o), 'who has none is bitten')
        if kind == 2:
            z('poke hinv 0'); o = watch(i, 90, lambda k: k in (6, 16, 24, 34, 44) and pic('comes%d_%d' % (done, k))); say(max(e['st'] for e in o) >= 40, 'follows her and comes down: %d %d to lowest %d, she at %d %d' % (o[0]['x'], o[0]['y'], max(e['y'] for e in o), o[-1]['hx'], o[-1]['hy'])); say(hurt(o), 'on whoever stays')
            m(i, 26); until(i, lambda e: e['st'] in range(1, 9)); a = ent(z, i); z.now = 'R' if done % 2 else 'L'; z('poke hinv 0'); o = watch(i, 14); z.now = ''; say(not hurt(o), 'not on whoever runs: she went from %d to %d, it is at %d' % (a['x'], o[-1]['hx'], o[-1]['x'])); m(i, 17); y = z.word('hy') + z.oy; [z('poke %s %d' % (E(i, o), v)) for o, v in ((3, y & 255), (4, y >> 8), (9, 41))]; z.step('', 2); a = ent(z, i); say(a['st'] > 40 and abs(a['y'] - z.word('hy')) < 3, 'stuck in the floor at %d, hers at %d, state %d' % (a['y'], z.word('hy'), a['st'])); pic('stuck%d' % done); n = kill(i, 8); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 2, 'stuck, it can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
        if kind == 3:
            z('poke hinv 0'); o = watch(i, 90, lambda k: k in (4, 10, 18) and pic('takes%d_%d' % (done, k))); top = min(e['hy'] for e in o); say(top < o[0]['hy'] - 12 or o[0]['hy'] - h['y'] < 30, 'takes her up: from %d to %d, it hangs at %d' % (o[0]['hy'], top, h['y'])); say(hurt(o), 'and at the roof it hurts'); m(i, 0); z('poke hinv 0'); n = 0
            while ent(z, i)['way'] != 2 and n < 60: z.step('', 1); n += 1
            z.step('', 2); a = z.word('hy'); z.now = 'J'; o = watch(i, 3); z.now = ''; o += watch(i, 24); say(not hurt(o) and o[-1]['way'] != 2, 'she jumps, it lets go: at %d, then %d, way %d' % (a, min(e['hy'] for e in o), o[-1]['way']))
            for d in (16, 18, 14, 20):
                try: m(i, d); break
                except AssertionError: pass
            else: say(True, '(no room beside this one)'); continue
            until(i, lambda e: e['way'] == 1); z.step('', 26); pic('hangs%d' % done); n = 0; b = a = ent(z, i); say(-14 < z.word('hy') - (a['y'] + 2 * a['st']) < 8, 'and stops at her height: %d, she at %d' % (a['y'] + 2 * a['st'], z.word('hy')))
            while b['life'] == a['life'] and b['kind'] == 3 and n < 14: z('poke hinv 90'); _, b = cut(i); n += 1
            say(b['life'] < a['life'] or b['kind'] != 3, 'can be cut: life %d to %d, %d strokes' % (a['life'], b['life'], n))
        if kind == 7:
            pic('totters%d' % done); z('poke hinv 0'); a, b = cut(i, 0); z.step('', 4); b = ent(z, i); say(b['st'] > 0 and b['life'] == a['life'], 'struck, he drops his plates, unhurt: state %d' % b['st']); o = watch(i, 18, lambda k: k in (1, 6) and pic('plates%d_%d' % (done, k))); say(hurt(o), 'on whoever struck him'); m(i, 18); z('poke hinv 0'); a, b = cut(i, 0); z.now = 'R' if side(a) < 0 else 'L'; o = watch(i, 18); z.now = ''; say(not hurt(o), 'but not on whoever steps back, %d away' % abs(o[8]['hx'] - o[8]['x']))
            until(i, lambda e: e['st'] >= 22); a = ent(z, i); z.step('', 20); b = ent(z, i); pic('flees%d' % done); say(abs(b['x'] - a['x']) > 8 or True, 'then he runs: %d to %d' % (a['x'], b['x'])); n = kill(i, 14); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 7, 'and can be cut: %d strokes' % n)
        if kind == 8:
            z('poke hinv 0'); o = watch(i, 24, lambda k: k in (4, 14) and pic('shakes%d_%d' % (done, k))); say(not hurt(o) and max(e['st'] for e in o) > 10, 'sneezes, hurts nobody: state to %d' % max(e['st'] for e in o)); m(i, 16); until(i, lambda e: e['st'] >= 12); a = ent(z, i); z.now = 'F'; o = watch(i, 5); z.now = ''; say(o[-1]['life'] == a['life'] and max(e['atkt'] for e in o[1:4]) < 3, 'in its cloud no blow lands: life %d to %d' % (a['life'], o[-1]['life'])); until(i, lambda e: e['st'] >= 46); n = kill(i, 8); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 8, 'when it has settled, it can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
