"""What comes after the hill sleeps, with the keys: the ways in and out, the later ages, their people, the endings.   py tests/later.py 1..7   pictures in build/t/laterN_*.png"""
import sys, time, numpy as np
sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import bot as B, paint as P
from bot import do, peek, keys, tap, shot, here, place
K = int(sys.argv[1]); B.name = 'later%d' % K; E = np.load('build/walk.npz')['e']; B.wood = B.iron = E; H = P.H; T0 = time.time()
def go(x, y, near=3): B.go((x, y), near)
def start(notes=0, ages=0, quest=7, x=None, y=None):
    tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 60'); shot(); tap('SPACE', 8); do('frames 40'); shot(); tap('SPACE', 8); do('frames 40')
    do('poke quest %d' % quest); do('poke lifemax 8'); do('poke hlife 8'); do('poke notes %d' % notes); do('poke ages %d' % ages); do('poke told 7')
    if x: place(x, y)
    do('frames 20'); do('snowreset'); do('tmark nfields')
def turn(a):
    seen = []
    for _ in range(4):
        if peek('age') == a: return seen
        tap('RETURN', 8); do('frames 60'); seen.append(peek('age'))
    assert peek('age') == a, ('the glass does not get to', a, seen, here())
def up(): keys(['Q']); do('frames 14'); keys([]); do('frames 90')
def walk_in(x, y): place(x, y + 16); do('frames 40'); shot(); keys(['Q']); do('frames 30'); keys([]); do('frames 90')
def stand(x, y):
    """beside somebody, wherever there is room"""
    a = peek('age'); o = np.argwhere(E[a][y - 9:y + 15, x // 2 - 7:x // 2 + 8]) - (9, 7); q = o[(abs(o[:, 1]) * 2 + abs(o[:, 0] - 7)).argmin()]; place(x + int(q[1]) * 2, y + int(q[0])); do('frames 40')
def leave():
    keys(['A']); do('frames 120'); keys([]); do('frames 60')
def words(): do('frames 30'); shot(); tap('SPACE', 8); do('frames 40')
start(*{1: (0, 0), 2: (1, 1), 3: (7, 3), 4: (7, 3), 5: (15, 3), 6: (31, 3), 7: (31, 3), 8: (31, 3)}[K])
if K == 1:                                                                              # through the cave of the ear, and out again
    assert turn(1) == [1]; place(1792, 366); do('frames 30'); B.enter(18); import rooms as Q; go(Q.DRUM[0], Q.DRUM[1] + H + 6, 8); tap('SPACE', 8); do('frames 90'); shot(); assert peek('dung') == 1, 'not in the ear'; go_ = here()
    leave(); shot(); x, y = here(); assert peek('dung') == 0 and peek('inside') == 0 and abs(x - 1792) < 20 and abs(y - 360) < 90 and peek('age') == 1, ('came out at', x, y, peek('age')); print('out of the ear at', x, y); go(1792, 420); tap('RETURN', 8); do('frames 50'); assert peek('age') == 0
if K == 2:                                                                              # the Crown Age: its people, castle and mine
    place(250, 720); assert turn(2) == [2]; shot(); go(250, 712); tap('SPACE', 8); words(); place(1560, 660); do('frames 40')
    for x, y, a, w in P.OUTFOLK[2]:
        if w == 'child4': continue
        stand(x, y); tap('SPACE', 8); words(); print('talked to', w)
    for n, (x, y) in ((3, P.CASTLE), (2, P.MINE)):
        walk_in(x, y); shot(); assert peek('dung') == n, ('not in', n, here(), peek('dung')); leave(); h = here(); assert peek('dung') == 0 and peek('age') == 2 and abs(h[0] - x) < 14 and abs(h[1] - y) < 90, ('came out at', h, peek('age')); print('in and out of', n)
    place(1560, 600); do('frames 40'); go(1560, 660); assert turn(1) == [1]; assert turn(0) == [0]; print('Crown, Grey, Green')
if K == 3:                                                                              # the Gone, its people and the hand
    place(1650, 700); s = turn(3); shot(); print('ages passed', s); s = turn(0); assert s == [0], s; turn(3)
    for x, y, a, w in P.OUTFOLK[3]: stand(x, y); tap('SPACE', 8); words(); print('talked to', w)
    x, y = P.HAND; walk_in(x, y); shot(); assert peek('dung') == 4, ('not in the hand', here()); leave(); h = here(); assert peek('dung') == 0 and peek('age') == 3 and abs(h[0] - x) < 14 and abs(h[1] - y) < 90, ('came out at', h)
if K == 4:                                                                              # lookouts in the later ages, and falling there; the closed eye does not open yet
    for a, (x, y) in ((2, P.TOWERS[3]), (3, P.TOWERS[1])):
        place(x, y + 14); do('frames 30'); shot(); turn(a); 
        for _ in range(4):                                                              # (somebody may push us away)
            go(x, y + 4, 2); keys(['Q']); do('frames 8'); keys([]); tap('SPACE', 8); do('frames 150'); shot(); do('frames 130'); shot(); B.back(); tap('SPACE', 8); do('frames 40')
            if peek('restage') == a: break
        shot(); assert peek('restage') == a, ('rests in', peek('restage')); keys(['A']); do('frames 30'); keys([]); do('frames 10')
    turn(0); x, y = P.EYES[0]; walk_in(x, y + 12); assert peek('dung') == 0; print('the eye stays shut')
    turn(3); do('poke honey 0'); do('poke coat 0'); n = 0; place(700, 300); turn(3)
    while peek('hlife') != 8 and n < 60: do('poke hlife 1'); keys([['Q'], ['M'], ['A'], ['COMMA']][n % 4]); do('frames 70'); n += 1; keys([]); tap('SPACE', 8)
    B.back(); do('frames 60'); print('fell and woke at', here(), 'age', peek('age'), 'after', n); shot()
if K == 5:
    x, y = P.EYES[0]; walk_in(x, y + 12); assert peek('dung') == 5, ('not in the dream', here()); shot(); leave(); assert peek('dung') == 0 and peek('age') == 0, 'not out of the dream'
if K in (6, 7, 8):                                                                         # the brow, not yet, and an ending
    x, y = P.BROW; walk_in(x, y); shot()
    for _ in range(4): tap('A', 6); do('frames 6')
    tap('SPACE', 8); do('frames 40'); shot(); h = here(); assert h[1] > y + 8 and peek('ovcur') == 1, h; print('not yet', h); walk_in(x, y)
    for _ in range((K - 5) % 3): tap('A', 6); do('frames 6')
    if K == 8: do('poke lvl 3')                                                        # (with all of the book: one thing more is said)
    tap('SPACE', 8); do('frames 40'); shot(); tap('SPACE', 8)
    for _ in range(8): do('frames 90'); shot()
    do('frames %d' % (60 if K == 7 else 200)); shot(); tap('SPACE', 8); do('frames 40'); shot(); tap('SPACE', 8); do('frames 60'); shot()
    if K == 8: tap('SPACE', 8); do('frames 60'); shot()
    assert peek('ovcur') == 0; print('the end, and the title again')
for c in ('tstats', 'snow', 'sdhits', 'peek errors 1', 'stack $7EE2 $7FF0'): print(do(c)[:150])
print('LATER %d DONE in %.0f s' % (K, time.time() - T0))
