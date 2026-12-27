"""Pictures of the best places in every wing, for CONCEPT.md -> concept/real03.png   py tests/tour.py"""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, castle as Q
from concurrent.futures import ThreadPoolExecutor
L = [(0, 0, 712, 184), (0, 1, 390, 224), (0, 2, 660, 232), (0, 4, 300, 272), (0, 4, 72, 240), (0, 6, 420, 264), (0, 7, 300, 264), (0, 8, 250, 216), (0, 9, 512, 272), (0, 10, 324, 360), (1, 1, 790, 352), (1, 0, 640, 352), (1, 2, 400, 352), (1, 4, 388, 336), (1, 7, 740, 352), (1, 8, 330, 232), (1, 10, 244, 296), (1, 5, 880, 360)]
def shots(q):
    w, J = q; z = bot.VZ(); z.begin(); w and z.turn(); z('poke candles 8')
    for i, k, x, y in J:
        z.at(k, w).put(x, y); z('poke hinv 0'); z('poke hlife 6'); z.step('R', 4); z.step('F', 6); z('until present 20'); z('poke hinv 0'); z('frames 2'); z.shot('q%02d' % i)
    z.p.kill()
if __name__ == '__main__':
    N = [(i, *q[1:]) for i, q in enumerate(L)]; J = [(w, [n for n, q in zip(N, L) if q[0] == w][s::2]) for w in (0, 1) for s in (0, 1)]
    with ThreadPoolExecutor(4) as p: list(p.map(shots, J))
    subprocess.check_call([sys.executable, 'tools/sheet.py', 'concept/real03.png', '3', *['build/t/q%02d.png' % i for i in range(len(L))]])
