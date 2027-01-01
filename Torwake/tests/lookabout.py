"""Up each lookout in every age: does the pull-back stop exactly on the map, is the map right wherever we look, and are we home again at the end?   py tests/lookabout.py AGE   pictures in build/t/look*_*.png"""
import sys, re; A = int(sys.argv[1]) if len(sys.argv) > 1 else 0; sys.argv = ['x', '0']; sys.path[:0] = ['tests', 'tools']; import numpy as np, bot as B, paint as P
from bot import do, peek, keys, tap, shot, here
B.name = 'look%d' % A; M = np.load('build/films.npz'); MAP, SY = M['map'], {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_away.sym') if len(l.split()) == 2}; pk = lambda n: peek('$%04X' % SY[n], 2)
def poke(**k): [do('poke %s %d' % kv) for kv in k.items()]
def buf():
    t = do('peek $6000 1792'); b = bytes(int(v, 16) for l in (t if isinstance(t, str) else '\n'.join(t)).split('\n') if ':' in l for v in l.split(':', 1)[1].split()); assert len(b) == 1792, (len(b), str(t)[:200]); a = np.frombuffer(b, np.uint8).reshape(56, 32); return np.stack([a >> s & 3 for s in (6, 4, 2, 0)], 2).reshape(56, 128)
def settle(): do('until present 12')                                                    # (elsewhere the canvases may lie over our words)
def wrong():
    """dots not as on the map, those near our light left out"""
    settle(); x, y = pk('mapx'), pk('mapy'); w = buf() != MAP[y:y + 56, 512 * A + x:512 * A + x + 128]; lx, ly = pk('lightx') - x, pk('lighty') - y; yy, xx = np.mgrid[:56, :128]; w &= ~((abs(xx - lx) < 12) & (abs(yy - ly + 4) < 12)); return int(w.sum())
def begin():
    tap('SPACE', 8); do('frames 40')
    for _ in range(3): tap('SPACE', 8); do('frames 40')
    poke(quest=7, lifemax=8, hlife=8, ages=3, told=7); do('frames 20')
begin(); do('frames 60'); n = 0
while peek('age') != A and n < 6: tap('RETURN', 8); do('frames 60'); n += 1
assert peek('age') == A; do('snowreset'); do('tmark nfields')
for i, t in enumerate(P.TOWERS):
    B.go; [do('poke %s %d' % q) for q in (('hx', t[0] & 255), ('hx+1', t[0] >> 8), ('hy', (t[1] + 4) & 255), ('hy+1', (t[1] + 4) >> 8), ('hlife', 8), ('hdir', 1))]; do('frames 6'); do('poke hdir 1'); tap('SPACE', 8); assert peek('ovcur') == 7, ('not up', i, here()); h = here()
    n = 0
    while peek('sheet') != 99 and n < 200: do('frames 4'); n += 1; assert n < 200
    do('frames 20'); settle(); a = (pk('mapx'), pk('mapy')); e = MAP[a[1]:a[1] + 56, 512 * A + a[0]:512 * A + a[0] + 128]; f = M['f%d%d' % (i, A)][-1][:56]; join = int((e != f).sum()); shot(); bad = [] if (i == 3 and A < 3) else [wrong()]
    for k, fr in (('Q COMMA', 120), ('A', 90), ('M', 130), ('Q', 40), ('COMMA', 37), ('A M', 25), ('Q COMMA', 11), ('Q', 90), ('M', 120)):
        keys(k.split()); do('frames %d' % fr); keys([]); do('frames 8'); bad.append(wrong()); lim = (pk('mapx'), pk('mapy')); assert 0 <= lim[0] <= 280 and 0 <= lim[1] <= 148, lim
        if fr in (120, 130, 37): shot()
    tap('SPACE', 8); do('frames 40'); shot(); n = 0
    while peek('ovcur') == 7: do('frames 10'); n += 1; assert n < 60, 'cannot get down'
    do('frames 30'); shot(); tap('SPACE', 8); do('frames 40'); shot(); print('lookout', i, 'age', A, 'seam', join, 'wrong dots', bad, 'down after', (n * 10 + 40) / 50, 's; stands', here() == h or (h, here()), 'sheet', peek('sheet'))
print(re.search(r'snow.*', str(do('snow')))[0][:60]); print(re.search(r'fields per.*?\)', str(do('tstats')))[0]); print('errors', peek('errors')); print('LOOK %d DONE' % A)
