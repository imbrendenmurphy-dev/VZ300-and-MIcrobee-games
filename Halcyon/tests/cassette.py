"""What if the cassette's two bits do not weigh the same on a real machine?  Nobody has measured it.  The middle is one bit up, the two taking turns (tools/reel.py: ways); power over 4 kHz
under the rest, and the error under the music, with bit 2 as heavy as bit 1, 1.2, 1.5 and 2 times.   py tests/cassette.py"""
import sys, pickle; sys.path[:0] = ['tools']
import numpy as np, cine, reel
from concurrent.futures import ProcessPoolExecutor
def one(a):
    k, i = a; t, q, end = cine.sound(k, i); c = reel.ways(q)[1].ravel(); o = []
    for w in (1, 1.2, 1.5, 2, .5):
        hi = 2 * w / (1 + w); lv = -(((c >> 1) & 1) * (2 - hi) + ((c >> 2) & 1) * hi - 1); o.append(cine.edge(lv, t, end)[0])
    return cine.FILMS[i][0], o
if __name__ == '__main__':
    k = pickle.load(open('build/kernel.pkl', 'rb'))[1]
    with ProcessPoolExecutor(4) as ex:
        for n, o in ex.map(one, [(k, i) for i in range(len(cine.FILMS)) if cine.FILMS[i][0] in ('rope', 'title', 'moorings', 'sound1', 'whale', 'endtie')]): print('%-9s' % n, ' '.join('%5.1f' % v for v in o))
