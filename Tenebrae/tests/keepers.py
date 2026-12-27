"""The Portrait's and the Index's tricks, each with whoever waits for it and whoever knows better.   py tests/keepers.py [portrait | index] -> build/t/ke_*.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; CL = dict(reach=(4, 96, 'portrait'), brush=(5, 96, 'portrait'), swing=(6, 120, 'portrait'), waves=(7, 96, 'portrait'), drips=(8, 96, 'portrait'), drawers=(4, 96, 'index'), finger=(5, 120, 'index'), cards=(6, 120, 'index'), stamp=(7, 96, 'index'), rain=(8, 96, 'index')); SY = {w: {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % w) if len(l.split()) == 2} for w in ('portrait', 'index')}
PATH = dict(reach=[(0, 60), (62, 60), (30, 64)], finger=[(0, 49), (43, 60), (84, 49)], stamp=[(0, 64), (52, 104)], rain=[(0, 38), (30, 24)])      # from picture t on: go to x
def one(q):
    clip, how, x0 = q; num, ln, who = CL[clip]; S = SY[who]; r = []; z = bot.VZ(); z.begin(); z('poke level 3')
    if who == 'index': z.turn(); z.at(5, 1).put(628, 184)
    else: z.at(5).put(220, 76)
    z('poke hinv 90'); P = lambda n, k=1: z.peek('$%X' % S[n], k)
    for i in range(4):
        z.step('R', 2); z.tap('F', 6, 20)
        if z.peek('gnum')[0]: break
    g = z.peek('gnum')[0]; r.append(ok(g == dict(portrait=10, index=11)[who], '%s: guardian %d wakes' % (who, g))); z('frames 60'); z.ox = z.oy = 0
    for i in range(60):
        z('frames 24')
        if P('now')[0] == 1: break
        z.tap('F', 4, 4)
    z('until controls 200'); z('poke $%X %d' % (S['next'], num)); o = []; got = 0; hits = 0; key = ''; put = lambda x, y: [z('poke %s %d' % v) for v in (('hx', x), ('hx+1', 0), ('hy', y), ('hy+1', 0))]
    for i in range(400):
        z('until controls 200'); z('poke hlife 12'); z.step(key if got else '', 1)
        if P('now')[0] == num:
            if not got: put(x0, 36 if 'climbs' in how else 52); z('poke hinv 0')
            got = 1; t = ln - P('cn')[0]; inv = z.peek('hinv')[0]; hits += inv > 27 and (not o or o[-1][3] < inv); hx, hy = z.word('hx'), z.word('hy'); o.append((t, hx, hy, inv)); len(o) in (18, 24, 34, 50, 66, 74, 88) and z.shot('ke_%s_%s%d' % (clip, how, len(o)))
            if how == 'aside':
                to = [x for t0, x in PATH[clip] if t0 <= t][-1] if clip != 'reach' else 64; key = 'R' if hx < to - 2 else 'L' if hx > to + 2 else ''
            if how == 'ducks': key = 'D'
            if how == 'climbs':                                                              # up on the ledge while it is low, down and duck while it is high
                hi = (32, 62) if clip == 'brush' else (28, 54); key = 'D' if hi[0] <= t < hi[1] else ''; t == hi[0] and put(x0, 52); t == hi[1] and put(x0, 36)
            if how == 'jumps': near = [hx - (64 + s * (4 + (t - t0) * 2.7)) for t0 in (30, 58) for s in (-1, 1) if 0 <= t - t0 < 26 and (hx - 64) * s > 0]; key = 'J' if any(abs(d) < 17 for d in near) else ''
        elif got: break
    say = lambda c, t: r.append(ok(c, '%s, she %s at %d: %s' % (clip, how, x0, t))); at = [(a[0], a[1], a[2]) for a, b in zip(o[1:], o) if a[3] > b[3]]
    say((hits == 0) == (how != 'waits'), 'hurt %d times, at %s' % (hits, at)); e = z.peek('errors')[0]; say(e == 0, 'errors %d' % e); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-600:]]
    J = [('reach', 'waits', 24), ('reach', 'aside', 64), ('brush', 'waits', 100), ('brush', 'climbs', 20), ('swing', 'waits', 64), ('swing', 'ducks', 8), ('waves', 'waits', 100), ('waves', 'jumps', 100), ('waves', 'climbs2', 20), ('drips', 'waits', 46), ('drawers', 'waits', 100), ('drawers', 'climbs', 20), ('finger', 'waits', 60), ('finger', 'aside', 48), ('cards', 'waits', 30), ('stamp', 'waits', 26), ('stamp', 'aside', 64), ('rain', 'waits', 62), ('rain', 'aside', 38)]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [q for q in J if len(sys.argv) < 2 or CL[q[0]][2] in sys.argv]): print('\n'.join(r), flush=True)
