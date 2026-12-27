"""The Lord's tricks, each with whoever waits for it and whoever knows better.   py tests/lord.py -> build/t/lo_*.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_lord.sym') if len(l.split()) == 2}; CL = dict(gaze=(4, 96), sword=(5, 96), bell=(6, 120), dark=(7, 96), points=(8, 96))
def one(q):
    clip, how, x0 = q; num, ln = CL[clip]; r = []; z = bot.VZ(); z.begin(); z('poke level 3'); z.turn(); z.at(1, 1).put(810, 352); z('poke hinv 90'); P = lambda n, k=1: z.peek('$%X' % S[n], k)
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
            got = 1; t = ln - P('cn')[0]; inv = z.peek('hinv')[0]; hits += inv > 27 and (not o or o[-1][3] < inv); hx, hy = z.word('hx'), z.word('hy'); o.append((t, hx, hy, inv)); len(o) in (24, 34, 50, 66, 88) and z.shot('lo_%s_%s%d' % (clip, how, len(o)))
            to = None
            if how == 'aside' and clip == 'gaze': to = 96 if t < 35 else 34 if t < 62 else 14
            if to: key = 'R' if hx < to - 4 else 'L' if hx > to + 4 else ''
            if how == 'climbs':
                up = t < 28 or 48 <= t < 68; key = '' if up else 'D'; t in (48,) and put(x0, 36); t in (28, 68) and put(x0, 52)
            if how == 'ducks': key = 'D'
        elif got: break
    say = lambda c, t: r.append(ok(c, '%s, she %s at %d: %s' % (clip, how, x0, t))); at = [(a[0], a[1], a[2]) for a, b in zip(o[1:], o) if a[3] > b[3]]
    say((hits == 0) == (how != 'waits'), 'hurt %d times, at %s' % (hits, at)); e = z.peek('errors')[0]; say(e == 0, 'errors %d' % e); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-600:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, [('gaze', 'waits', 64), ('gaze', 'aside', 96), ('sword', 'waits', 90), ('sword', 'climbs', 20), ('bell', 'waits', 64), ('bell', 'ducks', 8), ('dark', 'waits', 24), ('dark', 'aside', 78), ('points', 'waits', 64), ('points', 'aside', 76)]): print('\n'.join(r), flush=True)
