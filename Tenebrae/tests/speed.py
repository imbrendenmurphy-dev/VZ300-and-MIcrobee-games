"""Random but forward-going play in every room of both castles, a machine for each room: how many pictures are on time, and does anything break?   py tests/speed.py [seed] [vzemu lines ...]   (two places in each wing, six in the Keep.  PART=0 PARTS=2: every other one.  TUNE=0: without the music)"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot
from concurrent.futures import ThreadPoolExecutor
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1; extra = sys.argv[2:]
import castle as Q
KP = [[('gallery', 120, 120), ('chapel', 560, 176), ('clock', 900, 360), ('library', 400, 272), ('crypt', 300, 360), ('walls', 160, 272)], [('gallery', 300, 360), ('chapel', 560, 360), ('clock', 900, 360), ('library', 400, 184), ('crypt', 300, 88), ('walls', 160, 232)]]
P = [[(5, *q) for q in KP[w]] + [(k, Q.NAMES[k][4:12].lower().strip().replace(' ', '') + str(i), x * 4, y * 4) for k in Q.W if k != 5 for i, (x, y) in enumerate(Q.W[k].beds[w][:2])] for w in (0, 1)]
def one(q):
    w, (k, n, x, y) = q; r = random.Random('%d %d %s' % (seed, w, n)); z = bot.VZ(*extra); z.begin()
    w and z.turn(); os.environ.get('TUNE') == '0' and z('poke tuneoff 1')
    z.at(k, w).put(x, y); z('poke got 7'); z('poke lifemax 12'); z('poke hlife 12'); z('poke misses 0'); z('snowreset'); z('tmark nfields'); d = 'R'; far = set()
    for i in range(140):
        if r.random() < .1: d = 'L' if d == 'R' else 'R'
        z.step(''.join(k for k, p in ((d, .85), ('J', .4), ('F', .35), ('U', .15), ('D', .1)) if r.random() < p), r.randint(3, 14))
        if i % 12 == 0: z('poke hlife 12')
        if i % 4 == 0: z('until controls 200'); far.add((z.word('hx') // 128, z.word('hy') // 56))
    s = z('tstats').splitlines()[0]; z('until controls 200'); z.shot('sp%d%s' % (w, n)); o = '%s %-10s %s screens %d late pieces %d errors %d ignored %s snow %s castle %d' % ('turned  ' if w else 'standing', n, s, len(far), z.peek('misses')[0], z.peek('errors')[0], z('sdhits').strip().split()[-1], z('snow').split()[1], z.peek('warm')[0]); z.p.kill(); return o
if __name__ == '__main__':
    with ThreadPoolExecutor(min(6, max(2, (os.cpu_count() or 4) - 2))) as p:
        for o in p.map(one, [(w, q) for w in (0, 1) for q in P[w]][int(os.environ.get('PART', 0))::int(os.environ.get('PARTS', 1))]): print(o, flush=True)
