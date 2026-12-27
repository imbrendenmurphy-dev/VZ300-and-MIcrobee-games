"""The Lord's court, standing and turned: does each keep its rule?   py tests/court.py -> build/t/c_*.png
The courtier turns blows until he is bowed to; the crown comes down on her head, lets her not jump, hurts in the end, and falls off if she bows; under the banner's open eye nobody may move; the jester's ball can be struck back; the chair runs off with her."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, ball, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; E = ball.E; NAME = {1: 'courtier', 2: 'crown', 3: 'banner', 7: 'jester', 8: 'chair'}; look = ball.look
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.wing = 1; z.begin(); w and z.turn(); x, y = Q.W[1].beds[w][0]; z.at(1, w).put(x * 4, y * 4); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('c_%d%s_%s' % (w, NAME[kind], n)); done = 0; z.now = ''; z('poke items_got+1 255'); z('poke items_got+13 255')      # (no messages on her way)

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
        try: m(i, {1: 24, 2: 30, 3: 8, 7: 48, 8: 34}[kind])
        except AssertionError: continue
        done += 1; h = z.home[i]
        if kind == 2 and abs(h['x'] - 280) < 120: done -= 1; continue                       # (too near the bell: striking at the crown would ring it)
        if kind == 1:
            z('poke hinv 90'); m(i, 17); n = 0; a = ent(z, i)
            for n in range(4): z('poke hinv 30'); cut(i)
            b = ent(z, i); say(0 < a['life'] - b['life'] <= 8 and b['kind'] == 1, 'upright, he turns half of every blow (4 blows of 4): life %d to %d' % (a['life'], b['life'])); m(i, 24); z('poke hinv 0'); say(hurt(watch(i, 40)), 'and walks into her')
            m(i, 24); z.now = 'D'; o = watch(i, 12); say(max(e['st'] for e in o) > 40, 'she bows, he bows: state %d' % o[-1]['st']); pic('bows%d' % done); z.now = ''; z('poke hinv 0'); o = watch(i, 8); say(not hurt(o), 'and hurts nobody'); n = kill(i, 6); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 1, 'and can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
        if kind == 2:
            z('poke hinv 0'); say(until(i, lambda e: e['st'] > 0, 120), 'comes down on her head'); z.step('', 6); pic('on%d' % done); y = z.word('hy'); z.now = 'J'; o = watch(i, 8); z.now = ''; say(min(e['hy'] for e in o) >= y - 6, 'and she cannot jump: from %d to %d' % (y, min(e['hy'] for e in o))); s = z.word('hx'); z.now = 'L'; o = watch(i, 10); z.now = ''; e = o[-1]; say(abs(e['hx'] - e['x']) < 5, 'goes with her: she %d to %d, it at %d' % (s, e['hx'], e['x'])); o += watch(i, 40); say(hurt(o), 'hurts in the end')
            m(i, 30); until(i, lambda e: e['st'] > 0, 120); z('poke hinv 0'); z.step('', 4); z.now = 'D'; o = watch(i, 20, lambda k: k == 6 and pic('falls%d' % done)); z.now = ''; say(not hurt(o) and max(e['st'] for e in o) >= 48, 'she bows, it falls off: state %d' % o[-1]['st']); m(i, 30); until(i, lambda e: e['st'] > 0, 120); z.step('D', 4); z.step('', 24); a = ent(z, i); cut(i); n = 1 if ent(z, i)['life'] < a['life'] else kill(i, 8); b = ent(z, i)
            say(b['life'] < a['life'] or b['kind'] != 2, 'then it can be cut: life %d to %d, %d strokes' % (a['life'], b['life'], n))
        if kind == 3:
            z('poke hinv 0'); o = watch(i, 110, lambda k: ent(z, i)['st'] in (20, 70) and pic('looks%d_%d' % (done, ent(z, i)['st'])))
            if max(e['st'] for e in o) == 0: done -= 1; continue                             # (she fell far below it)
            say(max(e['st'] for e in o) > 80 and not hurt(o), 'its eye opens, and whoever stands still is safe: state to %d' % max(e['st'] for e in o)); m(i, 8); until(i, lambda e: e['st'] in range(58, 70), 120); z('poke hinv 0'); z.now = 'R'; o = watch(i, 4); z.now = ''; say(hurt(o), 'whoever moves is not'); m(i, 8); until(i, lambda e: e['st'] in range(2, 30), 120); z('poke hinv 0'); z.now = 'L'; o = watch(i, 5); z.now = ''; say(not hurt(o), 'while it is shut she may')
        if kind == 7:
            z('poke hinv 0'); o = watch(i, 70, lambda k: k in (2, 12, 18, 24) and pic('throws%d_%d' % (done, k))); say(max(e['st'] for e in o) > 20, 'throws, state to %d' % max(e['st'] for e in o)); say(hurt(o), 'at whoever stays'); m(i, 48); n = 0; z('poke hlife 12')
            sy = {l.split()[1]: int(l.split()[0], 16) for l in open('build/cast_court.sym') if len(l.split()) == 2}; J = lambda q, k=1: z.peek('$%X' % sy[q], k); got = 0
            good = []
            for T in (40, 34, 28, 22, 16):                                                    # struck so far from her, coming down
                m(i, 48); z('poke %s 0' % E(i, 9)); pr = 0
                for n in range(90):
                    z('until controls 200'); bx = J('jx_', 2); by = J('jy_', 2); bx = bx[0] + 256 * bx[1] - z.ox; by = by[0] + 256 * by[1] - z.oy; e = ent(z, i); fly = J('whose')[0] != 255 and e['st'] > 0; d = (bx - z.word('hx')) * side(e) if e['kind'] == 7 else 99; z('poke hinv 0'); go = fly and not pr and d < T; pr |= go; go and look(z, side(e)); z.step('F' if go else '', 1); z('poke hlife 12')
                    if J('back_')[0]: got = 1
                    if e['kind'] != 7: good.append(T); break
            say(got, 'struck, the ball goes back'); say(len(good) > 1, 'and that is his end, struck at %s dots' % good); m(i, 17); n = kill(i, 10); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 7, 'can be cut, too: life %d to %d, %d strokes' % (h['life'], b['life'], n))
        if kind == 8:
            z('poke hinv 0'); s = z.word('hx'); o = watch(i, 180, lambda k: k in (2, 14, 22) and pic('runs%d_%d' % (done, k))); say(max(e['st'] for e in o) >= 2, 'runs under her: state to %d' % max(e['st'] for e in o)); q = [e for e in o if e['st'] == 2]; say(q and abs(q[-1]['hx'] - q[0]['hx']) > 12, 'and off with her: %d to %d' % (q[0]['hx'] if q else 0, q[-1]['hx'] if q else 0)); say(hurt(o), 'to the end of the floor')
            m(i, 34); until(i, lambda e: e['st'] == 2, 60); z('poke hinv 0'); z.now = 'J'; o = watch(i, 3); z.now = ''; o += watch(i, 12); say(not hurt(o) and o[-1]['st'] == 3, 'she jumps off: state %d' % o[-1]['st']); m(i, 17); n = kill(i, 14); b = ent(z, i); say(b['life'] < h['life'] or b['kind'] != 8, 'can be cut: life %d to %d, %d strokes' % (h['life'], b['life'], n))
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
