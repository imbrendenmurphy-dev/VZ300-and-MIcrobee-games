"""Falling inside a dungeon: with a key in hand and one life left, stand where the creatures are.  We should wake at its door with every heart, and the key.   py tests/fall.py [1 | 3 | 4]"""
import sys; N = int(sys.argv[1]) if len(sys.argv) > 1 else 1; sys.argv[1:] = [str(N)]
g = dict(__name__='fall'); exec(compile(open('tests/dbot.py', encoding='utf8').read(), 'dbot.py', 'exec'), g); do, peek, tap, here, go, keys, shot, pursue = (g[k] for k in ('do', 'peek', 'tap', 'here', 'go', 'keys', 'shot', 'pursue')); g['B'].name = 'fall%d' % N
tap('SPACE', 6); do('frames 60')
for _ in range(3): tap('SPACE', 8); do('frames 40')
for c in ('quest 7', 'lifemax 8', 'hlife 8', 'goto %d' % N): do('poke ' + c)
do('frames 120'); door = here(); do('poke dkeys 1'); do('poke hlife 1')
c = [t for t in g['d']['things'] if t[0] == 'clear'][0]; do('snowreset'); fell = False
g['B'].refills = 0; do('poke hlife 8'); go(*{1: (c[1], c[2]), 3: (23, 15), 4: (40, 27)}[N], 6); far = here(); do('poke hlife 1')
for t in range(400):
    x, y = here(); e = [q for q in g['ents']()]
    if e and N == 1: _, ex, ey = min(e, key=lambda q: abs(q[1] - x) + abs(q[2] - y + g['H'])); y -= g['H']; keys([('COMMA' if ex > x else 'M')] if abs(ex - x) > 4 else [('A' if ey > y else 'Q')])
    do('frames 5')
    if peek('hlife') != 1: fell = True; break
keys([]); do('frames 120'); shot(); tap('SPACE', 8); do('frames 60'); shot(); do('frames 60'); shot(); g['B'].back(); do('frames 30'); shot(); h = here()
print('door', door, 'fell near', far, 'woke', h, 'hearts', peek('hlife'), 'dungeon', peek('dung'), 'keys', peek('dkeys')); print(do('snow'), do('peek errors 1'))
assert fell and peek('dung') == N and peek('hlife') == 8 and peek('dkeys') == 1 and abs(h[0] - door[0]) < 24 and abs(h[1] - door[1]) < 24; print('FALL', N, 'DONE')
