"""The Clock Tower's own creatures: each kind met where it lives, standing and turned.  What does it do, does it hurt, can it be cut?   py tests/tower.py -> build/t/w*.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; NAME = {1: 'soldier', 2: 'hands', 3: 'weight', 7: 'wheel', 8: 'cuckoo'}
def ent(z, i): z('until controls 200'); e = z.peek('$%X' % (0xF000 + 11 * i), 11); return dict(kind=e[0], x=e[1] + 256 * e[2] - z.ox, y=e[3] + 256 * e[4] - z.oy, t=e[5], life=e[6], way=e[7], st=e[9])
def one(q):
    w, kind = q; z = bot.VZ(); z.begin(); w and z.turn(); z.at(2, w).put(56 * 4, (8 if w else 90) * 4); r = []; z('until controls 200'); L = [(i, ent(z, i)) for i in range(23)]; L = [(i, e) for i, e in L if e['kind'] == kind]; r.append(ok(len(L) > 1, '%s %s: %d of them, cast %d, tune %d' % (('standing', 'turned')[w], NAME[kind], len(L), z.peek('castwas')[0], z.peek('musong')[0])))
    import castle as Q; c = Q.W[2].cells(w); shots = 0
    for i, e in L[:3]:
        X, Y = e['x'], e['y']; fy = Y // 4                                               # somewhere near it to stand, on its left or right
        while fy < 95 and c[fy, X // 4] not in (1, 2): fy += 1
        dx = 4 if kind == 3 else 28; dx = dx if c[fy - 2, (X + dx) // 4] == 0 and c[fy, (X + dx) // 4] in (1, 2) else -dx; states = set(); xs = []; ys = []; hurt = 0; life = e['life']
        for how in ('waits', 'cuts'):
            z('poke lifemax 12'); z.put(X + dx, fy * 4)
            for n in range(110):
                a = ent(z, i)
                if a['kind'] != kind: break
                if how == 'waits': states.add(a['st']); xs.append(a['x']); ys.append(a['y']); hurt += z.peek('hinv')[0] == 30; z('poke hlife 12')
                else: z('poke hinv 9')
                z.step('' if how == 'waits' or n % 6 else ('R' if a['x'] > z.word('hx') else 'L') + 'F', 2)
                if how == 'waits' and n in (12, 20, 28, 46) and shots < 8: z.shot('w%d_%s_%d_%d' % (w, NAME[kind], i, n)); shots += 1
        b = ent(z, i); r.append('      at %d %d: states to %d, x %d to %d, y %d to %d, hurt her %d times, its life %d, then %s' % (X, Y, max(states or [0]), min(xs or [0]), max(xs or [0]), min(ys or [0]), max(ys or [0]), hurt, life, 'gone' if b['kind'] != kind else b['life']))
    r.append(ok(not z.peek('errors')[0], 'no errors')); z.p.kill(); return r
if __name__ == '__main__':
    sys.path.insert(0, 'tools')
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-600:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [(w, k) for w in (0, 1) for k in NAME]): print('\n'.join(r), flush=True)
