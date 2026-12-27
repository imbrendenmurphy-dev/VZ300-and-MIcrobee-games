"""The Cook's own tricks: the pot (fire below, then the lid), the flame to duck, the plates to jump and to duck.   py tests/pot.py -> build/t/po_*.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_cook.sym') if len(l.split()) == 2}; CL = dict(chop=(4, 96), flambe=(5, 96), plates=(6, 96), fat=(7, 96), pot=(8, 120))
def one(q):
    clip, how = q; num, ln = CL[clip]; r = []; z = bot.VZ(); z.begin(); z('poke level 3'); z.at(10).put(658, 232); z('poke hinv 90'); P = lambda n, k=1: z.peek('$%X' % S[n], k)
    for i in range(4):
        z.step('R', 2); z.tap('F', 6, 20)
        if z.peek('gnum')[0]: break
    z('frames 60'); z.ox = z.oy = 0
    for i in range(60):
        z('frames 24')
        if P('now')[0] == 1: break
        z.tap('F', 4, 4)
    z('until controls 200'); z('poke $%X %d' % (S['next'], num)); o = []; got = 0; hits = 0; key = ''
    for i in range(400):
        z('until controls 200'); z('poke hlife 12'); z.step(key if got else '', 1)
        if P('now')[0] == num:
            got = 1; t = ln - P('cn')[0]; inv = z.peek('hinv')[0]; hits += inv > 27 and (not o or o[-1][3] < inv); o.append((t, z.word('hx'), z.word('hy'), inv, z.peek('hwet')[0], P('level_')[0])); len(o) in (28, 48, 66, 86) and z.shot('po_%s_%s%d' % (clip, how, len(o))); hy = z.word('hy')
            if how == 'ducks': key = 'D'
            if how == 'swims': key = 'D' if t >= 66 else 'U' if hy > 34 else ''
            if how == 'up': key = 'U' if hy > 24 and t < 98 else ''
        elif got: break
    say = lambda c, t: r.append(ok(c, '%s, she %s: %s' % (clip, how, t))); lev = [a[5] for a in o]; at = [a[0] for a, b in zip(o[1:], o) if a[3] > b[3]]
    if clip == 'pot': say(min(lev) == 2 and lev[-1] == 14, 'the soup up to row %d, then %d' % (min(lev), lev[-1]))
    say((hits == 0) == (how in ('ducks', 'swims')), 'hurt %d times, at %s' % (hits, at)); e = z.peek('errors')[0]; say(e == 0, 'errors %d' % e); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-600:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [('pot', 'waits'), ('pot', 'swims'), ('pot', 'up'), ('flambe', 'waits'), ('flambe', 'ducks'), ('plates', 'waits'), ('chop', 'waits'), ('fat', 'waits')]): print('\n'.join(r), flush=True)
