"""The Glasshouse's own creatures, standing and turned: does each keep its rule?   py tests/glasshouse.py -> build/t/g_*.png
The rose is hard while it is shut and can be cut when it snaps; the bees leave alone whoever stands still; the creeper grows down, and a cut makes it shorter; the mandrake can be silenced in time; the toadstool throws her up, and coughs when it is struck."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, ball
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; E = ball.E; NAME = {1: 'rose', 2: 'bees', 3: 'creeper', 7: 'mandrake', 8: 'toadstool'}; meet = ball.meet; look = ball.look
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.wing = 7; z.begin(); w and z.turn(); z.at(7, w).put(100 * 4, (88 if w else 90) * 4); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('g_%d%s_%s' % (w, NAME[kind], n)); done = 0; z.now = ''
    def watch(i, n, every=lambda k: None):
        o = []
        for k in range(n): every(k); z.step(z.now, 2); e = ent(z, i); e['hurt'] = z.peek('hinv')[0] > 0; e['hx'] = z.word('hx'); e['hy'] = z.word('hy'); o.append(e); z('poke hlife 12')
        return o
    hurt = lambda o: any(e['hurt'] for e in o)
    def m(i, dx): z.now = ''; d = meet(z, w, i, kind, dx); return -1 if d > 0 else 1
    for i in L:
        if done == 2: break
        try: side = m(i, {1: 30, 2: 50, 3: 0, 7: 16, 8: 0}[kind])
        except AssertionError: continue
        done += 1; h = z.home[i]
        if kind == 1:
            o = watch(i, 70, lambda k: k in (4, 14, 22) and pic('snap%d_%d' % (done, k))); say(hurt(o) and max(e['st'] for e in o) > 30, 'snaps at her, 30 away: state to %d' % max(e['st'] for e in o)); far = 1
            try: m(i, 64)
            except AssertionError: far = 0
            if far: o = watch(i, 40); say(not hurt(o) and all(e['st'] == 0 for e in o), 'not at whoever keeps away')
            side = m(i, 16); z('poke %s 2' % E(i, 9)); look(z, side); z.tap('F', 4, 6); a = ent(z, i)['life']; side = m(i, 16); z('poke %s 40' % E(i, 9)); z('poke hinv 0'); look(z, side); z.tap('F', 4, 10); b = ent(z, i); say(a == h['life'] and (b['life'] < a or b['kind'] != 1), 'shut it is hard, open it is not: life %d, then %d, then %d' % (h['life'], a, b['life']))
        if kind == 2:
            o = watch(i, 60, lambda k: k == 40 and pic('still%d' % done)); say(not hurt(o), 'she stands still: they leave her alone, %d %d to %d %d' % (o[0]['x'], o[0]['y'], o[-1]['x'], o[-1]['y'])); m(i, 50); o = watch(i, 110, lambda k: setattr(z, 'now', 'LR'[k // 9 % 2])); pic('come%d' % done); say(hurt(o) or abs(o[-1]['x'] - o[-1]['hx']) < abs(o[0]['x'] - o[0]['hx']) - 10, 'she runs about: they come, %d %d to %d %d, she at %d %d' % (o[0]['x'], o[0]['y'], o[-1]['x'], o[-1]['y'], o[-1]['hx'], o[-1]['hy']))
            side = m(i, 16); y = z.word('hy') + z.oy - 2; z('poke %s %d' % (E(i, 3), y & 255)); z('poke %s %d' % (E(i, 4), y >> 8)); look(z, side); z.tap('F', 4, 4); a = ent(z, i); pic('apart%d' % done); say(a['st'] > 10 or a['kind'] != 2, 'a blow scatters them: state %d, life %d of %d' % (a['st'], a['life'], h['life']))
        if kind == 3:
            o = watch(i, 100, lambda k: k in (30, 60, 90) and pic('grows%d_%d' % (done, k))); top = max(e['st'] for e in o); say(hurt(o) or top >= 30, 'grows down to %d rows%s' % (2 * top, ', and bites' if hurt(o) else '')); far = 1
            try: m(i, 72)
            except AssertionError: far = 0
            if far: z('poke %s 30' % E(i, 9)); o = watch(i, 60); say(o[-1]['st'] < 25, 'and up again when she is gone: %d' % o[-1]['st'])
            side = m(i, 16); y = z.word('hy') + z.oy; o = watch(i, 100); a = ent(z, i); z('poke hinv 0'); look(z, side); z.tap('F', 4, 8); b = ent(z, i); pic('cut%d' % done); say(b['st'] < a['st'] and (b['life'] < a['life'] or b['kind'] != 3), 'it stops at her height, and cut it is shorter: %d to %d, life %d to %d' % (a['st'], b['st'], a['life'], b['life']))
        if kind == 7:
            o = watch(i, 60, lambda k: k in (2, 12, 26) and pic('scream%d_%d' % (done, k))); f = next((k for k, e in enumerate(o) if e['hurt']), None); say(hurt(o), 'comes up and screams: hurt after %s pictures, %d %d, she %d %d, states %s' % (f, o[0]['x'], o[0]['y'], o[-1]['hx'], o[-1]['hy'], [e['st'] for e in o][::6])); m(i, 80); o = watch(i, 40); say(not any(e['st'] for e in o), 'sleeps while nobody is near'); side = m(i, 16); n = 0; got = 0
            while n < 24 and ent(z, i)['kind'] == 7: look(z, side); z.step('F', 2); z.step('', 2); n += 2; got |= z.peek('hinv')[0] > 0
            say(ent(z, i)['kind'] != 7 and not got, 'cut in time it is silent: %d pictures' % n)
        if kind == 8:
            def leap(): y = z.word('hy'); z.step('J', 2); o = watch(i, 34, lambda k: k == 20 and pic('up%d' % done)); return y - min(e['hy'] for e in o), max(e['st'] for e in o)
            m(i, 60); z.now = 'J'; a, s0 = leap(); m(i, 0); z.now = 'J'; b, s1 = leap(); z.now = ''; say(s1 > 0 and b > a, 'an ordinary jump %d rows, from the toadstool %d (or a ceiling)' % (a, b)); m(i, 0); o = watch(i, 30); say(not hurt(o), 'left alone it does nothing'); side = m(i, 14); look(z, side); z.tap('F', 4, 0); o = watch(i, 24, lambda k: k == 13 and pic('cough%d' % done)); say(hurt(o), 'struck, it coughs')
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
