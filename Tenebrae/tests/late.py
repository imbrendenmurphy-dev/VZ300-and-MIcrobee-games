"""What a picture costs, one by one: T from the start of play to present, with what happened in it.   py tests/late.py [seed]"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, re
from concurrent.futures import ThreadPoolExecutor
import numpy as np, speed
def one(q):
    w, (n, x, y) = q; r = random.Random('%d %d %s' % (int(sys.argv[1]) if len(sys.argv) > 1 else 1, w, n)); z = bot.VZ(); z.begin()
    if w: z.put(600, 176); z('poke goto 1'); z('until play 400'); z('frames 120')
    z.put(x, y); z('poke lifemax 12'); z('poke hlife 12'); d = 'R'; o = []; pw = 0
    T = lambda: (lambda m: int(m[1]) * 71136 + int(m[2]) * 228)(re.search(r'frame (\d+) line (\d+)', z('regs')))
    for i in range(60):
        if r.random() < .1: d = 'L' if d == 'R' else 'R'
        z.hold(''.join(k for k, p in ((d, .85), ('J', .4), ('F', .35), ('U', .15), ('D', .1)) if r.random() < p))
        if i % 12 == 0: z('poke hlife 12')
        for j in range(r.randint(2, 6)):
            z('until play.frame 100'); a = T(); z('until update 100'); fe = z.peek('asked')[0]; fe = 3 if fe == 1 and z.peek('p_live')[0] else fe; z('until copyview 100'); b = T(); z('until present 100'); c = T(); pp = z.peek('posewas')[0]; o.append((c - a, b - a, c - b, fe, int(pp != pw), (z.word('nearp') - bot.SYM['nearl']) // 2, z.peek('atkt')[0] > 0, z.peek('hmode')[0])); pw = pp
    z.p.kill(); return ('turned ' if w else 'standing ') + n, np.array(o)
if __name__ == '__main__':
    A = []
    with ThreadPoolExecutor(6) as p:
        for n, o in p.map(one, [(w, q) for w in (0, 1) for q in speed.KP[w]]): A.append(o); print('%-18s p50 %d p75 %d p90 %d  over 117000: %d%%' % (n, *np.percentile(o[:, 0], (50, 75, 90)), 100 * np.mean(o[:, 0] > 117000)))
    o = np.vstack(A); o = o[o[:, 0] < 170000]; M = np.column_stack([np.ones(len(o)), o[:, 3] == 1, o[:, 3] == 2, o[:, 3] == 3, o[:, 4], o[:, 5], o[:, 6], o[:, 7] == 1]).astype(float)
    print('late with living piece: %d of %d late, %d living' % (((o[:, 0] > 117000) & (o[:, 3] == 3)).sum(), (o[:, 0] > 117000).sum(), (o[:, 3] == 3).sum()))
    for nm, c in (('total', 0), ('to copyview', 1), ('after', 2)): print(nm, dict(zip(('base', 'land', 'solid', 'living', 'pose', 'each one', 'blade', 'air'), np.linalg.lstsq(M, o[:, c].astype(float), rcond=None)[0].round().astype(int).tolist())))
