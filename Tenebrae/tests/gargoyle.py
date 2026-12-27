"""The Gargoyle's tricks, each with whoever waits for it and whoever knows better.   py tests/gargoyle.py -> build/t/ga_*.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_gargoyle.sym') if len(l.split()) == 2}; CL = dict(spout=(4, 96), swoop=(5, 120), gale=(6, 96), storm=(7, 96), stone=(8, 120))
def one(q):
    clip, how, x0 = q; num, ln = CL[clip]; r = []; z = bot.VZ(); z.begin(); z('poke level 3'); z.at(0).put(706, 108); z('poke hinv 90'); P = lambda n, k=1: z.peek('$%X' % S[n], k)
    for i in range(4):
        z.step('R', 2); z.tap('F', 6, 20)
        if z.peek('gnum')[0]: break
    z('frames 60'); z.ox = z.oy = 0
    for i in range(60):
        z('frames 24')
        if P('now')[0] == 1: break
        z.tap('F', 4, 4)
    z('until controls 200'); z('poke $%X %d' % (S['next'], num)); o = []; got = 0; hits = 0; key = ''; put = lambda x, y: [z('poke %s %d' % v) for v in (('hx', x), ('hx+1', 0), ('hy', y), ('hy+1', 0))]
    for i in range(400):
        z('until controls 200'); z('poke hlife 12'); z.step(key if got else '', 1)
        if P('now')[0] == num:
            if not got: put(x0, 36 if how == 'climbs' else 52); z('poke hinv 0')
            got = 1; t = ln - P('cn')[0]; inv = z.peek('hinv')[0]; hits += inv > 27 and (not o or o[-1][3] < inv); hx, hy = z.word('hx'), z.word('hy'); o.append((t, hx, hy, inv)); len(o) in (24, 34, 50, 66, 88) and z.shot('ga_%s_%s%d' % (clip, how, len(o)))
            if how == 'climbs' and clip == 'swoop' and t > 48: key = 'D'; t == 49 and put(x0, 52)
            if how == 'walks': key = '' if t < 15 or t > 88 else 'L' if t < 50 else 'R'
            if how == 'jumps':
                near = [hx - (x + s * (t - t0) * 3.4) for t0, x in ((20, 28), (46, 100), (72, 64)) for s in (-1, 1) if 2 < t - t0 < 30 and (hx - x) * s > 0] if clip == 'storm' else [hx - (64 - s * 52 + s * (t - t0) * 3.5) for t0, s in ((20, 1), (58, -1)) if -1 < t - t0 < 30]; key = 'J' if any(abs(d) < (17 if clip == 'storm' else 25) for d in near) else ''
        elif got: break
    say = lambda c, t: r.append(ok(c, '%s, she %s at %d: %s' % (clip, how, x0, t))); at = [(a[0], a[1], a[2]) for a, b in zip(o[1:], o) if a[3] > b[3]]
    if how == 'waits' and clip == 'gale': xs = [a[1] for a in o]; say(max(xs) > 100 and min(xs) < 70, 'blown from %d to %d and %d' % (x0, max(xs), min(xs)))
    say((hits == 0) == (how != 'waits'), 'hurt %d times, at %s' % (hits, at)); e = z.peek('errors')[0]; say(e == 0, 'errors %d' % e); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-600:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [('spout', 'waits', 90), ('spout', 'climbs', 20), ('spout', 'jumps', 44), ('swoop', 'waits', 64), ('swoop', 'climbs', 20), ('gale', 'waits', 64), ('gale', 'walks', 64), ('storm', 'waits', 80), ('storm', 'jumps', 80), ('stone', 'waits', 32), ('stone', 'aside', 64)]): print('\n'.join(r), flush=True)
