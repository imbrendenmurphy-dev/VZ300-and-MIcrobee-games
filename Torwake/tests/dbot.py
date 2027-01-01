"""Plays one of the five places inside the giant from its door to the lullaby, with the keys only (it is given hearts when it has few).   py tests/dbot.py 1..5   pictures in build/t/dungN_*.png"""
import sys, os, re, time, numpy as np
sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import bot as B, dungeon as U, paint as P
from bot import do, peek, keys, tap, shot, here
N = int(sys.argv[1]); d = U.D[N - 1]; OX = (N - 1) % 2 * 1024; H = P.H; fl = U.flags(d); do('sym build/ov_%s.sym' % d['name'].lower()); T0 = time.time()
sol = np.load('build/dungeons.npz')['sol'][(N - 1) // 2]; dot = np.repeat(np.repeat(sol, 4, 0), 4, 1); blk = np.zeros((256, 2048), bool)
for dx in (-4, 0, 3):
    for dy in (0, -2): blk |= np.roll(np.roll(dot, -dx, 1), -dy, 0)
base = np.zeros((4, H + 256, 1024), bool); base[:, H:, :] = ~blk[:, ::2]; base[:, :H + 4] = False
def safe(): do('until present 12')
def flags(): v = peek('dbits+%d' % (4 * (N - 1)), 4); return [bool(v[i // 8] & 128 >> i % 8) for i in range(32)]
def maps(gates=True):
    """what can be walked on now: shut gates cannot"""
    m = base.copy(); F = flags(); ph = peek('dphase')
    for t in d['things']:
        if t[0] in ('gate', 'lock') and not F[fl.index(t[3])] or t[0] == 'valve' and N == 5 and ph == t[4]:
            tall = d['ways'][U.gate_way(d, t)][0] == 'h'; x, y = OX + int(t[1] * 16), int(t[2] * 8); hw, hh, cy = (8, 13, 8) if tall else (20, 7, 5); m[:, H + y - cy - hh + 1:H + y - cy + hh, (x - hw - 1) // 2 + 1 - 1:(x + hw) // 2 + 1] = False
    B.wood = B.iron = m
def go(x, y, near=3): maps(); B.go((OX + int(x * 16), H + int(y * 8)), near)
def face(k):
    while peek('hswing'): do('frames 2')                                               # (while the spade is out we keep facing the same way)
    keys([k]); do('frames 5'); keys([])
def opeek(n, k=1): safe(); return peek(n, k)                                            # (what is in the overlay: not while the canvases are over it)
def strike(k=None):
    if k: face(k)
    do('down SPACE'); do('frames 5'); do('up SPACE'); do('frames 13')
def words(): do('frames 30'); shot(); tap('SPACE', 8); do('frames 40')
def got(f): return flags()[fl.index(f)]
def top():
    if peek('hlife') <= 2: do('poke hlife %d' % peek('lifemax')); B.refills += 1
def ents():
    safe(); v = []
    for i in range(3): v += peek('$%04X' % (0xD000 + 52 + 60 * i), 60)
    return [(v[k] & 127, v[k + 1] | v[k + 2] << 8, v[k + 3]) for k in range(0, 180, 10) if v[k] & 127]
def hit(x, y):
    """turn to dots x, y and strike"""
    hx, hy = here(); hy -= H; dx, dy = x - hx, (y - hy) * 1.5; strike(('COMMA' if dx > 0 else 'M') if abs(dx) > abs(dy) else 'A' if dy > 0 else 'Q')
def clear(f):
    t = next(t for t in d['things'] if t[0] == 'clear' and t[3] == f); cx, cy = OX + t[1] * 16, t[2] * 8
    for k in range(160):
        if got(f): break
        top(); e = [q for q in ents() if abs(q[1] - cx) <= t[5] + 4 and abs(q[2] - cy) <= t[6] + 2]; x, y = here(); y -= H
        if not e: go(t[1], t[2], 6); do('frames 10'); continue
        _, ex, ey = min(e, key=lambda q: abs(q[1] - x) + abs(q[2] - y))
        if not (abs(ex - x) < 25 and abs(ey - y) < 9 or abs(ey - y) < 19 and abs(ex - x) < 11):
            maps(); m = B.wood[0]; o = [(ex + a, ey + b) for a, b in ((-16, 0), (16, 0), (0, 13), (0, -13)) if m[H + ey + b, (ex + a) // 2]]
            if o: q = min(o, key=lambda q: abs(q[0] - x) + abs(q[1] - y)); B.go((q[0], H + q[1]), 3)
            else: do('frames 12')
            continue
        hit(ex, ey)
    assert got(f), ('not cleared', f, ents(), here(), [do('peek %s 4' % n) for n in ('nvis', 'dphase', 'dbits+16', 'blink', 'camx', 'camy')], do('peek vis 28')); shot(); print('cleared', f, 'after', k, 'rounds')
def chest(i, f):
    t = [t for t in d['things'] if t[0] == 'chest' and t[3] == f][0]; go(t[1], t[2] + 1, 3); face('Q')
    if f != 'note' and not got(f): tap('SPACE', 8)
    elif f == 'note': tap('SPACE', 8)
    words(); assert f == 'note' or got(f), ('no chest', f, here()); print('chest', f, 'keys', peek('dkeys+%d' % (N - 1)))
def lock(f, k):
    """k: which way we face"""
    t = [t for t in d['things'] if t[0] == 'lock' and t[3] == f][0]; dx, dy = {'M': (1.1, -.6), 'COMMA': (-1.1, -.6), 'Q': (0, 1.4)}[k]; go(t[1] + dx, t[2] + dy, 2); face(k)
    if not got(f): tap('SPACE', 8)
    do('frames 20'); assert got(f), ('locked still', f, here(), peek('dkeys+%d' % (N - 1))); print('unlocked', f)
def chimes(f, seq):
    dr = [t for t in d['things'] if t[0] == 'drum' and t[3] == f][0]; ch = {t[4]: t for t in d['things'] if t[0] == 'chime' and t[3] == f}
    def ring(t):
        B.quiet = True; go(t[1] - 1, t[2], 2); B.quiet = False; hit(OX + t[1] * 16, t[2] * 8)
    top(); ring(dr); top(); do('frames 220'); shot()
    for tr in range(5):
        for n in seq: ring(ch[n]); top()
        do('frames 10')
        if got(f): print('the tune', f, 'is right'); shot(); return
        do('frames 60')
    raise AssertionError(('the chimes', f, opeek('seqn')))
def pit(x0, y, x1):
    """over what has no floor, from x0 to x1: wait at its edge until the breath begins that way"""
    want = 1 if x1 > x0 else 255; k = 'COMMA' if want == 1 else 'M'
    for tr in range(4):
        top(); go(x0, y, 2); e = 0
        while not (opeek('wind') == want and opeek('breath') & 127 < 12) and e < 400: top(); do('frames 4'); e += 1
        keys([k]); e = 0
        while (here()[0] - OX - x1 * 16) * (1 if want == 1 else -1) < 0 and e < 90: do('frames 2'); e += 1
        keys([]); do('frames 4')
        if peek('ovcur') == 7 or not peek('hlife'):                                   # the last heart went: fire ends the words, and we wake at the door
            print('lost the last heart at', here()); do('frames 100'); tap('SPACE', 8); do('frames 500'); print('awake at', here()); top(); continue
        if abs(here()[0] - OX - x1 * 16) < 24: print('blown over at', x0, 'try', tr + 1); return
        top()
    raise AssertionError(('fell', here()))
def boss(f):
    t = 0; n0 = opeek('dh_bhp'); shot()
    while not flags()[31]:
        t += 1; assert t < 700, ('the fight takes too long', peek('bhp'), peek('bst')); top(); f(t)
        if t % 25 == 5: shot()
    print('it is beaten, rounds', t); shot(); do('frames 60')
def bpos(): return peek('bossx', 2), peek('bossy', 2)
def near(x, y, a=14, b=10): h = here(); return abs(h[0] - x) < a and abs(h[1] - H - y) < b
def pursue(): x, y = bpos(); hx, hy = here(); hy -= H; k = [('COMMA' if x > hx else 'M')] if abs(x - hx) > 12 else []; k += ['A' if y > hy else 'Q'] if abs(y - hy) > 5 else []; keys(k); do('frames 4')

if __name__ == '__main__':
    B.name = 'dung%d' % N
    if not globals().get('CHAIN'): tap('SPACE', 6); do('frames 60'); tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 30'); do('poke quest 7'); do('poke lifemax 8'); do('poke hlife 8'); do('poke goto %d' % N); do('frames 90'); do('snowreset'); do('tmark nfields')
    shot(); assert peek('dung') == N
    if N == 1:
        go(4.5, 26, 3); face('Q'); tap('SPACE', 8); words(); go(20, 27); clear('c1'); chimes('p1', (0, 1, 2, 1)); chest(1, 'k1'); clear('c2'); lock('l1', 'M'); chimes('p2', (0, 1, 2, 3, 2, 0)); chest(1, 'h1'); chest(1, 'k2'); clear('c3'); lock('l2', 'COMMA'); go(37, 6)
        def f(t):
            if peek('bst') == 2: x, y = bpos(); pursue(); near(x, y, 20, 13) and hit(x, y); return
            c = [(39, 3.5), (39, 9), (58, 3.5), (58, 9)]; x, y = bpos(); far = max(c, key=lambda c: abs(OX + c[0] * 16 - x)); hx = here()[0]; n = min(c, key=lambda c: abs(OX + c[0] * 16 - hx) + abs(c[1] * 8 - here()[1] + H)); s = 1 if n[0] < 48 else -1; go(n[0] + s, n[1], 2); hit(OX + n[0] * 16, n[1] * 8); keys(['COMMA' if s > 0 else 'M']); do('frames 14'); keys([])
            for _ in range(20):
                if peek('bst') == 2: break
                do('frames 5')
        boss(f)
    if N == 2:
        go(28.5, 26, 3); face('Q'); tap('SPACE', 8); words(); pit(14, 26.5, 8); chest(1, 'k1'); pit(8, 27, 14); B.LEAP = True
        for tr in range(5):
            try:
                if tr: print('woke at the door of the Lung, and tries again'); go(12, 27)
                pit(47, 27, 53); pit(54, 27, 59); go(60, 27, 2); break
            except B.Fell: pass
        else: raise SystemExit('the Lung will not let us over')
        do('frames 10'); assert got('p1'); shot()
        try: pit(58.5, 27, 54); pit(53, 27, 46.5)
        except B.Fell: print('fell on the way back: at the door, on this side')
        B.LEAP = False
        lock('l1', 'M'); pit(12, 16, 5); chest(1, 'k2'); pit(5, 16, 12); go(16, 5); pit(13, 6, 6); chest(1, 'h1'); pit(6, 6, 13); clear('c2'); lock('l2', 'M'); go(37, 6)
        def f(t):
            x, y = bpos()
            if opeek('wind') == 0: pursue(); near(x, y, 22, 14) and hit(x, y)
            else: hx = here()[0]; keys(['A' if here()[1] - H < 40 else 'Q']) if near(x, y, 30, 24) else keys([]); do('frames 4')
        boss(f)
    if N == 3:
        go(9.5, 15, 3); face('Q'); tap('SPACE', 8); words(); go(23, 15)
        for tr in range(8):                                                             # the plate, and run
            go(20.5, 28, 1); go(36, 27)
            if here()[0] - OX > 34 * 16: break
        assert got('t1') or here()[0] - OX > 34 * 16; print('ran for it, try', tr + 1); chest(1, 'k1'); lock('l1', 'COMMA'); clear('c2'); chest(1, 'k2'); chest(1, 'h1'); assert peek('edge'); go(40, 15); chest(1, 'h2'); lock('l2', 'COMMA'); go(51.5, 6)
        def f(t):
            x, y = bpos()
            if peek('bst') == 2: pursue(); near(x, y, 20, 13) and hit(x, y)
            elif peek('bst') == 1: keys(['M' if here()[0] > OX + 56 * 16 else 'COMMA']); do('frames 4')
            else: go(56, 6, 6) if near(x, y, 24, 18) else keys([]); do('frames 4')
        boss(f)
    if N == 4:
        def press(f):
            t = [t for t in d['things'] if t[3] == f][0]
            for tr in range(12):
                go(t[1], t[2], 1)
                for _ in range(40):
                    if opeek('ft') > 44: break
                    do('frames 4')
                keys(['M' if tr & 1 else 'COMMA']); do('frames 24'); keys([]); do('frames 40'); top()
                if got(f): print('a finger on', f, 'try', tr + 1); shot(); return
            raise AssertionError(('no finger', f))
        go(52.5, 26, 3); face('Q'); tap('SPACE', 8); words(); press('p1'); clear('c1'); chest(1, 'k1'); lock('l1', 'Q'); press('p2'); chest(1, 'h1'); chest(1, 'k2'); press('p3'); press('p4'); clear('c3'); lock('l2', 'M'); go(41, 6)
        def f(t):
            ft = opeek('ft')
            x, y = opeek('fx', 2), opeek('fy', 2); hx = here()[0]
            if ft > 40: keys(['M' if hx > OX + 30 * 16 else 'COMMA']) if abs(hx - x) < 18 else keys([]); do('frames 2')
            elif ft > 9 and opeek('fhit') == 0: hit(x, y) if near(x, y, 27, 12) else (keys(['COMMA' if x > hx else 'M']), do('frames 2'))
            else: keys([]); do('frames 3')
        boss(f)
    if N == 5:
        def glass(p):
            if peek('dphase') != p: tap('RETURN', 8); do('frames 30'); assert peek('dphase') == p
            B.KEY.update({(-1, 0): 'COMMA', (1, 0): 'M'} if p else {(-1, 0): 'M', (1, 0): 'COMMA'})
        go(28.5, 15, 3); face('Q'); tap('SPACE', 8); words(); glass(1); go(18, 15, 4); glass(0); clear('c1'); chest(1, 'k1'); go(8, 17, 4); go(8, 25); chest(1, 'h1'); glass(1); go(30, 27); glass(0); go(45, 27); clear('c2'); chest(1, 'k2'); glass(1); go(53, 16); glass(0); go(36, 15); lock('l1', 'Q'); lock('l2', 'COMMA'); go(45, 6)
        def f(t):
            x, y = bpos(); hx, hy = here(); hy -= H; cx = OX + 52 * 16
            if peek('dphase') == 0:                                                     # it stands across the room from us: far to the left, then turn the glass
                if hx > OX + 45 * 16: keys(['M']); do('frames 6'); return
                keys([]); tap('RETURN', 8); do('frames 20'); return
            if abs(x - hx) > 20: keys(['M']); do('frames 6'); return                      # (left is right) drive it to the wall, and come up behind it
            if abs(y - hy) > 8: keys(['A' if y > hy else 'Q']); do('frames 4'); return
            keys(['M']); do('frames 2'); keys([]); strike()
        boss(f)
    chest(1, 'note'); do('frames 60'); assert peek('notes') >> N - 1 & 1 and peek('dung') == 0, (peek('notes'), peek('dung')); shot(); print('out again with the lullaby, at', here())
    print('hearts given by the test:', B.refills)
    for c in ('tstats', 'snow', 'sdhits', 'peek errors 1', 'stack $7EE2 $7FF0'): print(do(c)[:200])
    print('PLACE %d DONE in %.0f s' % (N, time.time() - T0))
