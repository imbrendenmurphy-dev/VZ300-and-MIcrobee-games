"""The Theatre's own creatures, standing and turned: does each keep its rule?   py tests/stage.py -> build/t/s_*.png
The horse comes apart; a puppet dies with its strings; the limelight burns whoever stays in it, and nobody who runs; the tragedian can be killed only while he is dead; the devil comes when somebody is near."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tower, ball, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; ent = tower.ent; E = ball.E; NAME = {1: 'horse', 2: 'puppet', 3: 'limelight', 7: 'tragedian', 8: 'devil'}; meet = ball.meet; look = ball.look
def one(q):
    w, kind = q; r = []; z = bot.VZ(); z.wing = 4; z.begin(); w and z.turn(); z.at(4, w).put(170 * 4, (84 if w else 90) * 4); L = [(i, ent(z, i)) for i in range(23)]; z.home = dict(L); L = [i for i, e in L if e['kind'] == kind]; say = lambda c, t: r.append(ok(c, '%s %s: %s' % (('standing', 'turned')[w], NAME[kind], t)))
    say(len(L) > 1, '%d of them, cast %d, tune %d' % (len(L), z.peek('castwas')[0], z.peek('musong')[0])); pic = lambda n: z.shot('s_%d%s_%s' % (w, NAME[kind], n)); done = 0; z.now = ''
    def watch(i, n, every=lambda k: None):
        o = []
        for k in range(n): every(k); z.step(z.now, 2); e = ent(z, i); e['hurt'] = z.peek('hinv')[0] > 0; o.append(e); z('poke hlife 12')
        return o
    hurt = lambda o: any(e['hurt'] for e in o)
    for i in L:
        if done == 2: break
        z.now = ''
        try: dx = meet(z, w, i, kind, {1: 56, 2: 50, 3: 0, 7: 60, 8: 48}[kind])
        except AssertionError: continue
        done += 1; side = -1 if dx > 0 else 1; h = z.home[i]
        if kind == 1:
            o = watch(i, 60); pic('whole%d' % done); say(max(e['x'] for e in o) - min(e['x'] for e in o) > 20 and all(e['st'] == 0 for e in o), 'prances from %d to %d' % (o[0]['x'], o[-1]['x'])); meet(z, w, i, 1, 22); z('poke %s 9' % E(i, 6)); n = 0
            while ent(z, i)['st'] == 0 and n < 8: look(z, -1 if z.word('hx') > ent(z, i)['x'] else 1); z.tap('F', 4, 10); n += 1
            o = watch(i, 50, lambda k: k in (6, 14) and pic('apart%d_%d' % (done, k))); say(max(e['st'] for e in o) > 15 and o[-1]['kind'] == 1, 'cut, it comes apart: %d dots each way, life %d' % (max(e['st'] for e in o), o[-1]['life'])); say(hurt(o), 'and its halves hurt')
        if kind == 2:
            o = watch(i, 60); pic('comes%d' % done); say(hurt(o) or abs(o[-1]['x'] - z.word('hx')) < abs(o[0]['x'] - z.word('hx')) - 15, 'comes nearer: %d %d to %d %d, she at %d' % (o[0]['x'], o[0]['y'], o[-1]['x'], o[-1]['y'], z.word('hx'))); got = []
            for hold in (4, 6, 8, 10):
                dx = meet(z, w, i, 2, 16); y = z.word('hy') + z.oy - 2; z('poke %s %d' % (E(i, 3), y & 255)); z('poke %s %d' % (E(i, 4), y >> 8)); look(z, -1 if dx > 0 else 1); z.step('J', hold); z.step('JF', 8); z.step('', 10); a = ent(z, i); got.append((a['kind'], a['life'])); hold == 6 and pic('strings%d' % done)
            say(any(k != 2 for k, _ in got), 'its strings cut from above: %s' % got)
        if kind == 3:
            o = watch(i, 110, lambda k: k in (20, 40) and pic('light%d_%d' % (done, k))); say(hurt(o), 'burns whoever stays: hot to %d, light at %d, boards %d down' % (max(e['st'] for e in o), o[-1]['way'], 4 * (o[-1]['life'] & 127))); meet(z, w, i, 3, 0); o = watch(i, 80, lambda k: setattr(z, 'now', 'L' if k // 14 % 2 else 'R')); o = [e for e in o if e['x'] == o[0]['x']]; say(not hurt(o), 'but nobody who runs: hot to %d' % max(e['st'] for e in o))
        if kind == 7:
            o = watch(i, 100, lambda k: k in (30, 40, 50) and pic('plays%d_%d' % (done, k))); say(hurt(o), 'comes and stabs: %d to %d' % (o[0]['x'], o[-1]['x'])); dx = meet(z, w, i, 7, 20); look(z, -1 if dx > 0 else 1); z.tap('F', 4, 8); a = ent(z, i); say(a['st'] >= 64 and a['life'] == h['life'], 'cut, he dies, unhurt: state %d, life %d' % (a['st'], a['life'])); o = watch(i, 74, lambda k: k == 20 and pic('dead%d' % done)); say(o[-1]['kind'] == 7 and o[-1]['st'] < 64 and o[-1]['life'] == h['life'], 'gets up again: state %d' % o[-1]['st'])
            dx = meet(z, w, i, 7, 20); look(z, -1 if dx > 0 else 1); z.tap('F', 4, 26); life = []
            for n in range(4):
                e = ent(z, i); e['kind'] == 7 and look(z, -1 if z.word('hx') > e['x'] else 1); z.step('D', 2); z.step('DF', 4); z.step('D', 18); a = ent(z, i); life.append(a['life'] if a['kind'] == 7 else 0)
            say(min(life) < h['life'], 'cut while he lies there: life %s of %d' % (life, h['life']))
        if kind == 8:
            o = watch(i, 40); say(not any(e['st'] for e in o), 'nobody near, nothing stirs'); pic('shut%d' % done); meet(z, w, i, 8, 8); o = watch(i, 50, lambda k: k in (10, 14, 20) and pic('up%d_%d' % (done, k))); say(hurt(o) and max(e['st'] for e in o) > 30, 'somebody near: out he comes, state %d' % max(e['st'] for e in o))
    say(done, 'met %d' % done); z('until controls 200'); e = z.peek('errors')[0]; r.append(ok(e == 0, 'errors %s' % e)); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
