"""Can she catch every chain that hangs over a floor by holding up, and nothing else?   py tests/chains.py
No powers; from the middle of the chain and from 6 dots to each side; the creatures are sent away.  And: up does nothing where no chain hangs, and the way out of the Catacombs, from where one falls in to the Keep, with up, left and right alone"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, castle as Q
from concurrent.futures import ThreadPoolExecutor
MOST = 6                                                                                    # cells between floor and chain that she can leap
def places(t):
    m = Q.world(t); o = []
    for k, w in Q.W.items():
        c, r = Q.slot(k, t)
        for x0, y0, x1, y1 in w.chains:
            b = r * 96 + (96 - y0 if t else y1); X = c * 256 + x0
            if b >= 288 or m[b, X] == Q.VINE or m[b - 1, X] != Q.VINE: continue
            n = 0
            while m[b + n, X] == Q.AIR: n += 1
            if n <= MOST and m[b + n, X] in (1, 2): o.append((k, t, x0 * 4 + 4, (b + n - r * 96) * 4, n))
    return o
def quiet(z): [z('poke $%X 0' % (0xF000 + 11 * j)) for j in range(23)]
def one(q):
    t, P = q; z = bot.VZ('sdlat 6000 500', 'joyif off'); z.begin(); t and z.turn(); o = []
    for k, _, x, y, n in P:
        for d in (0, -6, 6):
            m = Q.W[k].cells(t); g = [int(m[y // 4, (x + d + q) // 4]) for q in (-4, 3)]
            if not any(v in (1, 2) for v in g): continue                                     # (nothing to stand on there)
            z.at(k, t).put(x + d, y); z('until play.frame 40'); quiet(z); z('poke got 0'); a = z.word('hx'), z.word('hy'); got = 0; fell = 0
            for i in range(60):
                z('poke hlife 6'); z.step('U', 2); got = got or z.peek('hmode')[0] == 2
            z.step('', 1); up = a[1] - z.word('hy'); good = got and up > 24
            o.append('%s chain %-16s %-8s x %4d, %d cells above the floor, she %+d: %s, %d rows up' % ('ok    ' if good else 'WRONG ', Q.NAMES[k], 'turned' if t else 'standing', x, n, d, 'caught' if got else 'missed', up))
    z.p.kill(); return o
def out(_):
    z = bot.VZ('sdlat 6000 500', 'joyif off'); z.begin(); z.at(Q.TOMBS, 0).put(640, 96); quiet(z); z('poke got 0'); y0 = z.word('hy'); z.step('U', 60); o = ['%s up where no chain hangs: she stays, %d rows' % ('ok    ' if z.word('hy') == y0 and z.peek('hmode')[0] == 0 else 'WRONG ', y0 - z.word('hy'))]
    z.goto(698); z.shot('chain_hint')
    for i in range(150): z('poke hlife 6'); z.step('U', 2)
    z.step('UR', 8); z.step('R', 40); z.step('', 20); z.shot('chain_out'); y = z.word('hy'); m = z.peek('hmode')[0]; o.append('%s from where one falls in, back in the Keep: at %d %d, mode %d, errors %d' % ('ok    ' if y == -24 and m == 0 else 'WRONG ', z.word('hx'), y, m, z.peek('errors')[0])); z.p.kill(); return o
if __name__ == '__main__':
    P = [places(t) for t in (0, 1)]; J = [(one, (t, P[t][i::4 if t == 0 else 2])) for t in (0, 1) for i in range(4 if t == 0 else 2)] + [(out, 0)]
    with ThreadPoolExecutor(7) as p: R = [l for r in p.map(lambda j: j[0](j[1]), J) for l in r]
    print('\n'.join(R)); sys.exit(any(l.startswith('WRONG') for l in R))
