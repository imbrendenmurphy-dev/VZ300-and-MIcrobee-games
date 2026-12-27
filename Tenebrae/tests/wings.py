"""A look at every wing of both castles, a machine for each castle and half -> build/t/wings.png   py tests/wings.py"""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, castle as Q
from concurrent.futures import ThreadPoolExecutor
def half(q):
    w, ks = q; z = bot.VZ(); z.begin(); o = []; w and z.turn()
    for k in ks:
        g = Q.W[k]; z.at(k, w)
        for i, (x, y) in enumerate(g.beds[w][:2]):
            z.put(x * 4 - 24, y * 4); z('poke hinv 0'); z('frames 40'); n = 'v%d_%02d_%d' % (w, k, i); z.shot(n); z('until controls 200'); o.append((n, '%s %s: at %d %d of %d %d, wing %d, life %d, errors %d, mode %d' % ('turned  ' if w else 'standing', Q.NAMES[k], z.word('hx'), z.word('hy'), x * 4 - 24, y * 4, z.peek('z_id')[0], z.peek('hlife')[0], z.peek('errors')[0], z.peek('hmode')[0])))
    z.p.kill(); return o
if __name__ == '__main__':
    L = list(Q.W)
    with ThreadPoolExecutor(4) as p: R = [q for r in p.map(half, [(0, L[:5]), (0, L[5:]), (1, L[:5]), (1, L[5:])]) for q in r]
    for n, t in R: print(t)
    subprocess.check_call([sys.executable, 'tools/sheet.py', 'build/t/wings.png', '6', *['build/t/%s.png' % n for n, _ in R]])
