"""We fall, and the light goes home: from far off, in another age, in a cave, a step from the bed, at the land's corners, and with fire pressed on the way.   py tests/home.py   pictures in build/t/home_*.png"""
import sys, numpy as np; sys.argv = ['x', '0']; sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import bot as B, paint as P
from bot import do, peek, keys, tap, shot
import os; B.name = 'home'
def place(x, y):
    for n, v in (('hx', x), ('hy', y)): do('poke %s %d' % (n, v & 255)); do('poke %s+1 %d' % (n, v >> 8))
def ground(x, y, a=0):
    """the nearest open place"""
    w = np.load('build/walk.npz')['e'][a][:P.H]; k = np.ones(w.shape, bool)
    for j in (-6, 0, 6):
        for i in (-6, 0, 6): k &= np.roll(w, (j, i), (0, 1))
    k[:20] = k[-20:] = False; k[:, :12] = k[:, -12:] = False; o = np.argwhere(k); q = o[np.abs((o - (y, x // 2)) * (1, 2)).sum(1).argmin()]; place(int(q[1]) * 2, int(q[0])); do('frames 40')
def at(): return peek('hx', 2), peek('hy', 2)
def fall(why, home, age, skip=False, cave=None):
    """something the toad spat hits us"""
    a0 = peek('age')
    for _ in range(40):
        do('poke honey 0'); do('poke coat 0'); do('poke hlife 1'); do('poke hinv 0'); x, y = at()
        for n, v in (('shotx', x), ('shoty', y)): do('poke %s %d' % (n, v & 255)); do('poke %s+1 %d' % (n, v >> 8))
        do('poke shott 20'); do('frames 3')
        if peek('hlife') == 0: break
    assert peek('hlife') == 0, why + ': not hurt'
    n = 0
    while peek('ovcur') != 7: do('frames 2'); n += 1; assert n < 50, why
    do('frames 150' if not B.MUSIC else 'frames 270'); shot(); tap('SPACE', 6); way = [at()]; f = 0; moved = 0
    while peek('ovcur') == 7:
        do('frames 4'); f += 4; q = at()
        if q != way[-1]: way.append(q); moved += 1
        if skip and moved == 6: tap('SPACE', 6)
        if moved == 12 and f % 8 == 0: shot()
        assert f < 900, (why, 'never home', q)
    do('frames 20'); shot(); h = at(); assert (h, peek('age'), peek('inside'), peek('hlife'), peek('errors')) == (home, age, 0, peek('lifemax'), 0), (why, h, home, peek('age'), peek('inside'), peek('hlife'))
    if cave: assert min(abs(q[0] - cave[0]) + abs(q[1] - cave[1]) for q in way[:3]) < 60, (why, 'did not set out from its door', way[:3], cave)
    d = [abs(q[0] - home[0]) + 2 * abs(q[1] - home[1]) for q in way[1 if cave else 0:]]; assert all(p >= q - 2 for p, q in zip(d, d[1:])), (why, 'not straight home', way)
    print('%-34s %4d dots off, home in %.1f s, by way of %d places' % (why, d[0], f / 50.2, len(way)))
B.begin(6, *P.START); do('poke ages 3'); do('poke muson %d' % bool(os.environ.get('MUSIC'))); B.MUSIC = bool(os.environ.get('MUSIC')); do('snowreset')
home = at(); home = (peek('restx', 2), peek('resty', 2))
place(1490, 368); do('frames 60'); fall('far off', home, 0)
place(1490, 368); do('frames 60'); fall('fire on the way', home, 0, skip=True)
place(home[0] + 8, home[1] + 4); do('frames 40'); fall('a step from the bed', home, 0)
ground(1900, 80)
tap('RETURN', 8); B.do('frames %d' % (300 if B.MUSIC else 60)); x, y = at(); ground(x, y, peek('age'))
print('age', peek('age')); fall('in another age', home, 0)
import json; z = np.load('build/indoors.npz'); D = [d for d in z['doors'].tolist() if d[4] > 15][:1] or [z['doors'].tolist()[-1]]; x, y, ix, iy, k = D[0]
for q in (z['doors'].tolist()[0], D[0]):
    x, y, ix, iy, k = q; place(x, y + 12); do('frames 40'); keys(['Q']); do('frames 40'); keys([]); do('frames 60'); assert peek('inside') == 1, ('not in', q, at()); keys(['Q']); do('frames 20'); keys([]); fall('inside, room %d' % k, home, 0, cave=(x, y))
do('poke restx %d' % (30 & 255)); do('poke restx+1 0'); do('poke resty 60'); do('poke resty+1 0'); ground(2000, 990); fall('from corner to corner', (30, 60), 0)
do('poke restx %d' % (1930 & 255)); do('poke restx+1 %d' % (1930 >> 8)); do('poke resty %d' % (646 & 255)); do('poke resty+1 2'); do('poke restage 3'); ground(700, 300); fall('to the coast, in the Gone Age', (1930, 646), 3)
print(do('snow'), 'errors', peek('errors')); assert 'snow: 0' in do('snow'); print('HOME DONE')
