"""The Catacombs' own creatures, standing and turned: does each keep its rule?   py tests/catacombs.py -> build/t/d_*.png
Bones struck down are a heap, and stand up again unless the heap is struck; the skull comes straight on, and a wall dazes it; the spider comes down on whoever is under it; what the sexton throws goes over whoever stands close, and struck he comes up elsewhere; the hand holds whoever steps on it until she jumps or strikes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, ball
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; E = ball.E; NAME = {1: 'bones', 2: 'skull', 3: 'spider', 7: 'sexton', 8: 'hand'}; meet = ball.meet; look = ball.look
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.wing = 9; z.begin(); w and z.turn(); z.at(9, w).put(*((114 * 4, 90 * 4) if w else (56 * 4, 90 * 4))); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('d_%d%s_%s' % (w, NAME[kind], n)); done = 0; z.now = ''
    def watch(i, n, every=lambda k: None):
        o = []
        for k in range(n): every(k); z.step(z.now, 2); e = ent(z, i); e['hurt'] = z.peek('hinv')[0] > 0; e['hx'] = z.word('hx'); e['hy'] = z.word('hy'); o.append(e); z('poke hlife 12')
        return o
    hurt = lambda o: any(e['hurt'] for e in o)
    def m(i, dx): z.now = ''; d = meet(z, w, i, kind, dx); return -1 if d > 0 else 1
    def face(i): e = ent(z, i); look(z, 1 if e['x'] > z.word('hx') else -1)
    def until(i, st, n=80):
        while ent(z, i)['st'] < st and n: z.step('', 2); n -= 1
    for i in L:
        if done == 2: break
        z.now = ''
        try: side = m(i, {1: 18, 2: 48, 3: 0, 7: 64, 8: 0}[kind])
        except AssertionError: continue
        done += 1; h = z.home[i]
        if kind == 1:
            z('poke %s 1' % E(i, 6)); n = 0
            while ent(z, i)['st'] == 0 and n < 14: z('poke hinv 9'); face(i); z.tap('F', 4, 8); n += 1
            a = ent(z, i); say(a['kind'] == 1 and a['st'] > 0, 'struck down, a heap: life %d after %d strokes' % (a['life'], n)); pic('heap%d' % done); x = z.word('hx') + z.ox + side * -30; z('poke hinv 0'); o = watch(i, 74, lambda k: k == 68 and pic('stirs%d' % done)); until(i, 0); z.step('', 60); b = ent(z, i); say(b['kind'] == 1 and b['st'] == 0 and b['life'] > 5, 'and up again, life %d' % b['life'])
            m(i, 18); z('poke %s 1' % E(i, 6)); n = 0
            while ent(z, i)['st'] == 0 and n < 14: z('poke hinv 9'); face(i); z.tap('F', 4, 8); n += 1
            k = 0
            while ent(z, i)['kind'] == 1 and k < 8: z('poke hinv 9'); e = ent(z, i); d = e['x'] - z.word('hx'); look(z, 1 if d > 0 else -1); abs(d) > 20 and z.step('R' if d > 0 else 'L', 6); z.tap('F', 4, 10); k += 1
            say(ent(z, i)['kind'] != 1, 'the heap struck, they stay down: %d strokes' % k)
        if kind == 2:
            z('poke hinv 200'); o = watch(i, 70, lambda k: k in (10, 18, 24) and pic('flies%d_%d' % (done, k))); f = [e for e in o if 14 < e['st'] < 40]; say(len(f) > 4 and abs(f[-1]['x'] - f[0]['x']) > 16 and abs(f[-1]['y'] - f[0]['y']) < 3, 'comes straight on: %d %d to %d %d, states to %d, she at %d %d' % (f[0]['x'], f[0]['y'], f[-1]['x'], f[-1]['y'], max(e['st'] for e in o), o[-1]['hx'], o[-1]['hy']) if f else 'never came'); m(i, 48); o = watch(i, 60); say(hurt(o), 'and hurts whoever stands there'); m(i, 48); until(i, 12); z.now = 'D'; o = watch(i, 30); say(not hurt(o), 'but not whoever ducks'); z.now = ''
            z.now = ''; m(i, 48); until(i, 15); n = 0
            while ent(z, i)['life'] == h['life'] and ent(z, i)['kind'] == 2 and n < 6: z('poke hinv 9'); face(i); z.tap('F', 4, 4); n += 1
            say(ent(z, i)['life'] < h['life'] or ent(z, i)['kind'] != 2, 'can be cut as it comes: life %d of %d' % (ent(z, i)['life'], h['life'])); m(i, 48); z('poke %s 60' % E(i, 9)); o = watch(i, 12); pic('dazed%d' % done); say(o[-1]['y'] > o[0]['y'], 'dazed it sinks: %d to %d' % (o[0]['y'], o[-1]['y']))
        if kind == 3:
            o = watch(i, 90, lambda k: k in (6, 12, 24, 60) and pic('down%d_%d' % (done, k))); top = max(e['st'] for e in o); say(hurt(o), 'comes down %d rows, and bites' % (2 * top)); say(o[-1]['st'] < top - 20 or top < 21, 'and goes up again: %d' % o[-1]['st']); z.now = ''
            try: m(i, 14)
            except AssertionError: m(i, 0)
            z('poke hinv 0'); n = 0
            while ent(z, i)['way'] != 2 and n < 60: z.step('', 2); n += 1
            face(i); a = ent(z, i); z.tap('F', 4, 4); b = ent(z, i); say(b['life'] < a['life'] or b['kind'] != 3, 'cut on its thread: life %d to %d' % (a['life'], b['life']))
        if kind == 7:
            o = watch(i, 60, lambda k: k in (6, 20, 28) and pic('digs%d_%d' % (done, k))); say(hurt(o), 'what he throws hurts, %d away: state to %d' % (abs(o[0]['hx'] - o[0]['x']), max(e['st'] for e in o))); m(i, 26); o = watch(i, 50); say(not hurt(o), 'but not whoever stands close'); n = 0
            side = m(i, 18); look(z, side); a = ent(z, i); z.tap('F', 4, 0); pic('sinks%d' % done); o = watch(i, 24, lambda k: k == 8 and pic('gone%d' % done)); b = o[-1]; say(b['life'] < a['life'] and (b['x'] - b['hx']) * (a['x'] - a.get('hx', o[0]['hx'])) < 0 or b['x'] == a['x'] and b['life'] < a['life'], 'struck, he goes down and comes up behind her: life %d to %d, x %d to %d, she at %d' % (a['life'], b['life'], a['x'], b['x'], b['hx']))
        if kind == 8:
            z.step('', 8); z.now = 'R'; x0 = z.word('hx'); o = watch(i, 10);      # (it takes four pictures until everybody has been looked at)
            pic('holds%d' % done); say(all(abs(e['hx'] - x0) < 8 for e in o) and o[-1]['st'] > 5, 'holds her: she ran from %d to %d, state %d' % (x0, o[-1]['hx'], o[-1]['st'])); z.now = ''; o = watch(i, 20); say(hurt(o), 'and pinches'); m(i, 0); z.step('', 8); z.tap('J', 6, 8); e = ent(z, i); say(e['st'] >= 80, 'she jumps, it lets go: state %d' % e['st']); m(i, 0); z.step('', 8); z.tap('F', 6, 4); b = ent(z, i); say(b['st'] >= 80 and b['life'] < h['life'] or b['kind'] != 8, 'or strikes: state %d, life %d of %d' % (b['st'], b['life'], h['life']))
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
