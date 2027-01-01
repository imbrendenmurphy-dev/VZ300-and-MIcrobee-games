"""The second half of the game in one go, as a player would: the hill has just closed its eyes, and we stand at home.  Through the ear, the mine, the castle, the hand and the dream, each found on foot; then the brow, an ending, and the book opened again.
py tests/story.py   pictures in build/t/story_*.png.  Hearts are given when there are few; nothing else is"""
import sys, time, numpy as np
sys.argv[1:] = ['0']; sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import bot as B, paint as P, rooms as Q
from bot import do, peek, keys, tap, shot, here
E = np.load('build/walk.npz')['e']; H = P.H; T0 = time.time(); src = open('tests/dbot.py', encoding='utf8').read(); KEY = dict(B.KEY)
def outside(): B.name = 'story'; B.wood = B.iron = E; B.KEY.clear(); B.KEY.update(KEY)
def turn(a):
    for _ in range(5):
        if peek('age') == a: return
        tap('RETURN', 8); do('frames 60')
        if peek('age') != a: tap('SPACE', 8); do('frames 20')
    assert peek('age') == a, ('the glass does not get to', a, here())
def walk_in(x, y, n):
    for _ in range(6):
        B.go((x, y + 14), 2); keys(['Q']); do('frames 30'); keys([]); do('frames 90')
        if peek('dung') == n: return
    raise AssertionError(('did not get into', n, here(), peek('age')))
def inside(n):
    print('--- into place', n, 'after %.0f s' % (time.time() - T0)); sys.argv = ['dbot.py', str(n)]; exec(compile(src, 'dbot.py', 'exec'), dict(__name__='__main__', CHAIN=True)); outside(); do('frames 40'); shot(); tap('SPACE', 8); do('frames 40')
outside(); tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 60'); tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 40')
for c in ('quest 7', 'told 7', 'lifemax 8', 'hlife 8'): do('poke ' + c)
do('frames 20'); do('snowreset'); do('tmark nfields'); turn(1); B.go((1792, 372), 3); B.enter(18); B.go((Q.DRUM[0], Q.DRUM[1] + H + 6), 8); tap('SPACE', 8); do('frames 90'); inside(1); assert peek('ages') == 1
turn(2); walk_in(*P.MINE, 2); inside(2); walk_in(*P.CASTLE, 3); inside(3); assert peek('ages') == 3
turn(3); walk_in(*P.HAND, 4); inside(4); turn(0); walk_in(P.EYES[0][0], P.EYES[0][1] + 10, 5); inside(5); assert peek('notes') == 31
for _ in range(6):                                                                       # (a husk may push us off the path)
    B.go((P.BROW[0], P.BROW[1] + 14), 2); keys(['Q']); do('frames 30'); keys([]); do('frames 60')
    if peek('ovcur') == 0: break
else: raise AssertionError(('the ending does not begin', here()))
shot(); tap('SPACE', 8); do('frames 40'); shot(); tap('SPACE', 8); do('frames 420'); shot()
for _ in range(4): tap('SPACE', 8); do('frames 50')
shot(); print('ending seen; now the book again'); do('frames 60'); shot()
if peek('ovcur') == 0: tap('SPACE', 8); do('frames 60'); shot()
if peek('ovcur') == 0: tap('SPACE', 8); do('frames 60')
shot(); assert (peek('notes'), peek('quest'), peek('lifemax')) == (31, 7, 8) and abs(here()[0] - P.BROW[0]) < 20, (peek('notes'), here()); print('gone on at', here())
for c in ('tstats', 'snow', 'sdhits', 'peek errors 1', 'stack $7EE2 $7FF0'): print(do(c)[:150])
print('hearts given', B.refills); print('STORY DONE in %.0f s' % (time.time() - T0))
