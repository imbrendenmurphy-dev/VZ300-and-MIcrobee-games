"""Do the short tunes come of themselves, at the right moments?  py tests/fanfares.py   Turns the ages twice round, goes into the ear and meets who lives there, opens the first chest, and lists every tune the game plays."""
import sys, os; sys.argv = ['x', '0']; sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import bot as B, music as M, paint as P
from bot import do, peek, tap
F = list(M.FANS)
def heard(why, n):
    out = []; last = 0
    for i in range(n):
        B.do('frames 2'); f = peek('fan')
        if f and f != last: out.append(F[f - 1])
        last = f
    print('%-34s %s' % (why, out or 'nothing')); return out
def place(x, y):
    for n, v in (('hx', x), ('hy', y)): do('poke %s %d' % (n, v & 255)); do('poke %s+1 %d' % (n, v >> 8))
B.begin(0, *P.START); do('poke muson 1'); all_ = []
x, y = P.CHESTS[0][:2]; place(x, y + 6); do('frames 40'); B.keys(['Q']); do('frames 6'); B.keys([]); do('tap SPACE 6'); all_ += heard('the first chest', 60); do('tap SPACE 8'); heard('(then)', 60); do('tap SPACE 8'); do('frames 40')
do('poke quest 7'); do('poke lifemax 8'); do('poke hlife 8'); do('poke ages 3'); place(1650, 700); do('frames 60')
for i in range(8): do('poke hlife 8'); do('down RETURN'); do('frames 6'); do('up RETURN'); assert not heard('the glass, to age %d' % peek('age'), 60), 'the glass must not stop for a tune'
do('poke goto 1'); all_ += heard('into the ear', 120)
print('ages one after the other:', peek('age')); E = {'found', 'deep'}; print('missing:', E - set(all_) or 'none')
