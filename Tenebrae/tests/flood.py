"""The Drowned's hall: does the water come up and go down, does she swim in it, does his breath draw her in, and is she let go again?   py tests/flood.py -> build/t/fl_*.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_drowned.sym') if len(l.split()) == 2}; CL = dict(idle=1, flood=7, swallow=8)
def one(q):
    clip, key = q; r = []; z = bot.VZ(); z.begin(); z('poke level 3'); z.at(8).put(506, 360); z('poke hinv 90'); P = lambda n, k=1: z.peek('$%X' % S[n], k)
    for i in range(4):
        z.step('R', 2); z.tap('F', 6, 20)
        if z.peek('gnum')[0]: break
    z('frames 60'); z.ox = z.oy = 0
    for i in range(60):
        z('frames 24')
        if P('now')[0] == 1: break
        z.tap('F', 4, 4)
    z('until controls 200'); z('poke $%X %d' % (S['next'], CL[clip])); o = []; ln = dict(idle=72, flood=120, swallow=96)[clip]; got = 0
    for i in range(400):
        z('until controls 200'); z('poke hlife 12'); z.step(key if got else '', 1)
        if P('now')[0] == CL[clip]: got = 1; o.append((ln - P('cn')[0], z.word('hx'), z.word('hy'), z.peek('hwet')[0], P('level_')[0], z.peek('hinv')[0])); len(o) in (20, 45, 70, 90) and z.shot('fl_%s%s%d' % (clip, key, len(o)))
        elif got: break
    say = lambda c, t: r.append(ok(c, '%s, keys %s: %s' % (clip, key or 'none', t))); lev = [a[4] for a in o]; wet = [a[3] for a in o]
    if clip == 'flood':
        say(min(lev) == 3 and lev[-1] == 12, 'the water at row %d, then up to %d, then %d' % (lev[0], min(lev), lev[-1])); say(any(wet) and not wet[-1], 'she is in it for %d looks of %d' % (sum(wet), len(o))); y = [a[2] for a in o if a[3]]
        say(min(y) < 34 if key else max(y) >= 50, 'she is between %d and %d' % (min(y), max(y)))
        for i in range(60): z.step('', 1)
        say(z.word('hy') in (36, 52), 'and stands on something afterwards: %d' % z.word('hy'))
    if clip == 'swallow': x = [a[1] for a in o]; say(max(x) > 50 if not key else min(x) < 34, 'she goes from %d to %d, at most %d, hurt %s' % (x[0], x[-1], max(x), any(a[5] for a in o))); say(any(a[5] for a in o) == (not key), 'bitten' if not key else 'not bitten, running')
    if clip == 'idle': say(not any(wet) and set(lev) == {12}, 'ankle deep only: rows %s' % set(lev))
    for i in range(300):
        z('poke hlife 12'); z('poke hinv 9'); z('frames 24')
        if P('now')[0] == 3: break
        z('until controls 200'); P('now')[0] == 1 and z('poke $%X 3' % S['next'])
    z('frames 400'); z('until message 900'); z.tap('F', 6, 60); z('until play.frame 400'); z('frames 20'); say(z.word('hy') > 700 or z.word('hy') > 300, 'back in the castle at %d %d, wet %d' % (z.word('hx'), z.word('hy'), z.peek('hwet')[0])); e = z.peek('errors')[0]; say(e == 0, 'errors %d' % e); z.p.kill(); return r
if __name__ == '__main__':
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-600:]]
    with ThreadPoolExecutor(5) as p:
        for r in p.map(run, [('idle', ''), ('flood', ''), ('flood', 'U'), ('swallow', ''), ('swallow', 'L')]): print('\n'.join(r), flush=True)
