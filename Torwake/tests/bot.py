"""Plays the quest in vzemu, finding its own way: part 1 to 5, or 0 for all of it in one go.  6, 7: into every door, in the Green Age and the Grey; 8: the caves' puzzles.  py tests/bot.py PART [extra config line ...]   pictures in build/t/NAME_*.png"""
import subprocess, sys, os, re, numpy as np
from collections import deque
sys.path.insert(0, 'tools'); import paint as P
part = int(sys.argv[1]) if __name__ == '__main__' else 0; name = 'part%d' % part if __name__ == '__main__' else 'dung' + sys.argv[1]; extra = sys.argv[2:]
E = subprocess.Popen(['../VZonPC/vzemu.exe', '-i'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1); log = []
MUSIC = False                                                                           # set by the first walk if the environment has MUSIC=1
def do(c):
    """one command -> what it printed"""
    E.stdin.write(c + '\n'); E.stdin.flush(); out = []
    while True:
        l = E.stdout.readline()
        if not l: print('\n'.join(log[-15:])); raise SystemExit('the emulator stopped')
        l = l.rstrip()
        if l == '.' : break
        if l.endswith('.') and l[:-1].strip() == '': break
        out.append(l); log.append(c + ' -> ' + l)
    if any('CRASH' in l for l in out): print('\n'.join(log[-15:])); raise SystemExit('CRASH')
    if MUSIC and c[:7] == 'frames ' or c == 'poke muson 1':                              # wait until a fanfare is over
        while peek('fan'): E.stdin.write('frames 4\n'); E.stdin.flush(); drain()
    if MUSIC and c[:7] == 'frames ' and raw('peek $8000 8') == FILM:                       # a film with sound: let it end
        print('film', (raw('peek fclip') or b'?')[0], 'seen')
        while raw('peek $8000 8') == FILM: raw('frames 25')
        raw('frames 90')
    return ' '.join(out)
FILM = open('build/film.bin', 'rb').read(8)                                              # (the whole start of the player: one byte alone may be paint)
def raw(c):
    E.stdin.write(c + '\n'); E.stdin.flush(); v = 0
    while True:
        l = E.stdout.readline().rstrip()
        if l.endswith('.') and l[:-1].strip() == '': return v
        m = re.search(r'[0-9A-F]{4}:((?: [0-9A-F]{2})+)', l); v = bytes.fromhex(m[1].replace(' ', '')) if m else v
def drain():
    while True:
        l = E.stdout.readline().rstrip()
        if l.endswith('.') and l[:-1].strip() == '': return
def peek(s, n=1):
    v = [int(x, 16) for x in re.findall(r'\b[0-9A-F]{2}\b', do('peek %s %d' % (s, n)).split(':', 1)[1])]; return v[0] if n == 1 else v[0] | v[1] << 8 if n == 2 else v
for c in ['sdsave off', 'sdspc 64'] + ['sdstrict on', 'sdlat 6000 500', 'sdspi 13', 'joyif split'] * (not os.environ.get('PLAIN')) + extra + ['sd release', 'sym build/main.sym'] + ['crash $7800'] * (not os.environ.get('PLAIN')) + [ 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 30']: do(c)
if os.environ.get('VIDEO'): do('video build/promo/%s.vid' % os.environ['VIDEO'])           # filmed, for tools/promo.py
z = np.load('build/walk.npz'); wood, iron = z['b'], z['c']; w = wood; refills = 0; KEY = {(0, 1): 'A', (0, -1): 'Q', (-1, 0): 'M', (1, 0): 'COMMA'}; down = set(); shots = 0
def keys(k):
    for q in down - set(k): do('up ' + q)
    for q in set(k) - down: do('down ' + q)
    down.clear(); down.update(k)
def back(n=12):
    """until we are ourselves again: down from a lookout, or home after a fall"""
    for _ in range(n):
        if peek('ovcur') != 7: return
        tap('SPACE', 8); do('frames 40')
    raise SystemExit('still away')
def shot():
    global shots; shots += 1; do('screen build/t/%s_%02d.png 2' % (name, shots))
def tap(k, n=6): keys([]); do('tap %s %d' % (k, n)); do('frames 6')
def here(): return peek('hx', 2), peek('hy', 2) + P.H * peek('inside')                    # (the rooms' sheet lies under the land)
def field(goal, a, near=3):
    """how many steps from everywhere to the goal; a whole ring of places at a time"""
    global MUSIC
    if os.environ.get('MUSIC') and not MUSIC: do('poke muson 1'); MUSIC = True
    f = np.pad(w[a], 1); n = f.shape[1]; free = f.ravel().copy(); d = np.full(free.size, -1, np.int32); m = np.zeros_like(f); y, u = goal[1] + 1, goal[0] // 2 + 1
    m[y - near:y + near + 1, u - near:u + near + 1] = True; at = np.flatnonzero(m.ravel() & free); k = 0
    while at.size: d[at] = k; free[at] = False; q = np.concatenate((at + 1, at - 1, at + n, at - n)); q = q[free[q]]; free[q] = False; at = np.unique(q); k += 1
    return d.reshape(f.shape)[1:-1, 1:-1]
quiet = False                                                                          # (no swinging on the way)
LEAP = False
class Fell(Exception): pass
def go(goal, near=3, every=0):
    global w, refills
    in0 = peek('inside'); q0 = peek('quest'); w = iron if peek('quest') >= 4 else wood; a = peek('age'); d = field(goal, a, near); t = 0; last = last0 = None; still = 0
    while True:
        if peek('inside') < in0: break
        if peek('inside') > in0:                                                        # through a door by mistake: out again
            keys([]); do('frames 20'); keys(['A']); do('frames 20'); keys([]); do('frames 20'); continue
        if t % 8 == 0 and peek('age') != a and not peek('dung'):                         # we fell, and woke somewhere else: back to the age we were in
            keys([]); do('frames 30'); tap('SPACE', 8); do('frames 30'); turn(a); print('fell, and went on from', here())
        x, y = here(); u = x // 2; v = d[y, u]
        if LEAP and last0 and abs(x - last0) > 200: keys([]); raise Fell()                # (the Lung: we fell, and woke at its door; the gaps must be waited for again)
        last0 = x
        if v == 0: break
        t += 1; 
        if t > 2500: shot(); print('\n'.join(log[-6:])); raise SystemExit('lost at %d,%d for %s, life %d' % (x, y, goal, peek('hlife')))
        if v < 0: o = [(yy, uu) for yy in range(max(0, y - 6), y + 7) for uu in range(u - 6, u + 7) if d[yy, uu] >= 0]; assert o, ('off the map', x, y); yy, uu = min(o, key=lambda p: abs(p[0] - y) + abs(p[1] - u)); k = 'A' if yy > y else 'Q' if yy < y else 'COMMA' if uu > u else 'M'; keys([k]); do('frames 4'); continue
        n = min(12, v); yy, uu = y, u; first = None                      # straight on as long as it goes
        for i in range(n):
            q = min(((d[yy + dy, uu + du], dy, du) for dy, du in ((0, 1), (0, -1), (1, 0), (-1, 0)) if d[yy + dy, uu + du] >= 0)); m = (q[2], q[1])
            if first is None: first = m
            if m != first: break
            yy += q[1]; uu += q[2]
        else: i = n
        keys([KEY[first]]); do('frames %d' % (2 * max(1, i - 2) if t % 5 else 2 + t % 7))
        if (x, y) == last: still += 1
        else: still = 0
        last = (x, y)
        if still > 9: keys([]); do('frames 40'); tap('SPACE', 8); do('frames 30'); still = 0        # (words on the screen: read them)
        if not quiet and (still > 2 or t % 9 == 0): do('down SPACE'); do('frames 4'); do('up SPACE')
        if every and t % every == 0: shot()
        if peek('quest') != q0: break                                       # (a swing in passing opened it)
        if peek('hlife') <= 2: do('poke hlife %d' % peek('lifemax')); refills += 1     # (it is no fighter)
    keys([]); do('frames 6')
def dig(spot, q):
    for _ in range(12):
        go(spot, 2, 12)
        if peek('quest') == q: return
        if _: keys(['QA'[_ & 1]] if _ % 4 < 2 else [('M', 'COMMA')[_ & 1]]); do('frames 4'); keys([])                 # (the spade comes down in front of us: from here, facing this way, it may miss)
        tap('SPACE', 8); do('frames 12')
        if peek('quest') == q: return
def msg(): do('frames 40'); shot(); tap('SPACE', 8); do('frames 30')
def turn(a):
    if peek('age') != a: tap('RETURN', 8); do('frames 50'); assert peek('age') == a, ('the glass did not turn', here())
D = np.load('build/indoors.npz')['doors'].tolist()
def place(x, y):
    for n, v in (('hx', x), ('hy', y)): do('poke %s %d' % (n, v & 255)); do('poke %s+1 %d' % (n, v >> 8))
def enter(i):
    x, y, ix, iy, k = D[i]
    for _ in range(4):                                                                  # (somebody may push us away from the door)
        go((x, y + 4), 1); keys(['Q']); do('frames 16'); keys([]); do('frames 24')
        if peek('inside'): break
    assert peek('inside') == 1 and peek('roomn') == k, ('did not get in', i, here(), peek('roomn'))
def leave(i):
    x, y, ix, iy, k = D[i]; go((ix, iy + P.H - 3), 1); keys(['A'] if peek('inside') else []); do('frames 14'); keys([]); do('frames 24'); h = here(); assert peek('inside') == 0 and abs(h[0] - x) < 60 and abs(h[1] - y) < 40, ('did not get out', i, h, (x, y))
def talk(x, y, n=4): go((x, y + P.H + 6), n); tap('SPACE', 8); do('frames 40'); shot(); tap('SPACE', 8); do('frames 30')
def begin(q, x, y, a=0):
    # (parts start as if)
    """as if we had come this far: q is how far the quest is, and we stand at x, y"""
    tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 40'); tap('SPACE', 8); do('frames 20'); do('poke quest %d' % q)
    for n, v in (('hx', x), ('hy', y)): do('poke %s %d' % (n, v & 255)); do('poke %s+1 %d' % (n, v >> 8))
    do('frames 12')
    turn(a)
def want(q, why): v = peek('quest'); assert v == q, (why, v, here(), peek('hdir'))

if __name__ == '__main__':
    do('snowreset'); do('tmark nfields')
    C, S = P.CHESTS, P.SPOTS; ALL = part == 0
    def chest(i, q, why, scrap=1):
        go((C[i][0], C[i][1] + 4), 2, 40)
        if peek('quest') != q: tap('SPACE', 8)
        msg(); shot(); tap('SPACE', 8) if scrap else None; do('frames 30'); want(q, why)
    def tower(i):
        t = P.TOWERS[i]; go((t[0], t[1] + 4), 2, 60); keys(['Q']); do('frames 8'); keys([]); first = not peek('told') & 2; tap('SPACE', 8); do('frames 130')
        for k in range(4):                                                              # (a husk may have knocked us off the doorstep: again)
            if abs(peek('restx', 2) - t[0]) < 12: break
            do('poke hlife 4'); print('knocked off the doorstep of', i, here()); go((t[0], t[1] + 4), 2, 60); keys(['Q']); do('frames 8'); keys([]); tap('SPACE', 8); do('frames 130')
        shot(); print('at the lookout', i, here(), 'life', peek('hlife'), 'rest', peek('restx', 2)); do('frames %d' % (200 if i == 3 else 60)); print('after', here(), 'life', peek('hlife'), 'rest', peek('restx', 2))
        do('frames 60')
        if peek('ovcur') == 7: h = here(); cam = lambda: (peek('camx', 2), peek('camy', 2)); c = cam(); keys(['COMMA', 'A']); do('frames 90'); keys([]); far = cam(); shot(); back(); assert here() == h and max(abs(far[0] - c[0]), abs(far[1] - c[1])) > 30, ('looking about', h, c, far, here()); print('looked about, as far as', far)
        tap('SPACE', 8); do('frames 20')
        assert abs(peek('restx', 2) - t[0]) < 12, ('did not rest at lookout', i, here()); print('rested at lookout', i)
    if part in (0, 1):                                                                  # the chest, the vale's lookout, the wood, the hourglass
        shot(); tap('SPACE', 8); do('frames 40'); shot(); tap('SPACE', 8); do('frames 230'); msg(); chest(0, 1, 'no scrap'); tower(0); dig(S[0], 2); msg(); want(2, 'no hourglass'); go((C[3][0], C[3][1] + 4), 2); tap('SPACE', 8); msg(); assert peek('lifemax') == 5, 'no heart'
    if part in (0, 2):                                                                  # a century on: the second scrap, the blade on the islet
        if part: begin(2, 212, 560)
        turn(1); chest(1, 3, 'no second scrap'); go(S[1], 2, 60); turn(0); dig(S[1], 4); msg(); want(4, 'no blade'); turn(1); go((880, 964), 2); tap('SPACE', 8); msg(); assert peek('lifemax') >= 5, 'no heart'
    if part in (0, 3):                                                                  # through the cracked stone to the moor, and the ring
        if part: begin(4, 762, 580, 1)
        go((800, 170), 3, 60); turn(0); chest(2, 5, 'no third scrap'); tower(1); print('stones broken', peek('broken', 6))
    if part in (0, 4):                                                                  # over the dry river to the well, and the coast
        if part: begin(5, 900, 772, 1)
        turn(1); go((S[2][0], S[2][1] + 2), 2, 60); turn(0); dig(S[2], 6); msg(); want(6, 'no bell'); part and do('poke hlife 4'); tower(3)
    if part in (0, 5):                                                                  # the eyes, and the end
        if part: begin(6, 1562, 560, 1)
        turn(1)
        for n in (0, 1) * 14:
            if peek('quest') == 7: break
            if peek('hlife') <= 4: do('poke hlife %d' % peek('lifemax')); refills += 1
            ex, ey = P.EYES[n]; go((ex + 10, ey + 15), 2, 0)
            for _w in range(30):
                if not peek('eyeshut+%d' % n): break
                do('frames 4')
            if peek('quest') == 7: break
            go((ex + 10, ey + 15), 2, 0); keys(['Q']); do('frames 6'); keys([]); tap('SPACE', 6); shot(); do('frames 8')
        want(7, 'the eyes'); do('frames 60'); shot(); tap('SPACE', 8); do('frames 80'); shot(); do('frames 120'); shot()
    if part in (6, 7):                                                                  # every door, everybody
        import rooms as Q
        a = part - 6; begin(6, *P.START, a); seen = set(); said = 0
        for i, (x, y, ix, iy, k) in enumerate(D):
            place(x, y + 5); do('frames 30'); enter(i)
            if k not in seen:
                seen.add(k); f = [q for q in Q.FOLK if q[0] == a and q[1] == k]
                if f: talk(k * 128 + f[0][2], f[0][3]); said += 1
                else: shot()
            leave(i)
        print('rooms seen', len(seen), 'talked to', said, 'honey', peek('honey')); assert len(seen) == len({v[4] for v in D}) == len(Q.ROOMS) - len(Q.DOORS2)
    if part == 8:                                                                       # the old tunnel, the pool, the ear, honey and coat
        import rooms as Q; H = P.H
        begin(6, 134, 184); enter(13); go((166, 116 + H), 3); shot(); turn(1); go((212, 116 + H), 3); turn(0); shot(); leave(14); print('through the old tunnel')
        place(800, 760); do('frames 30'); enter(15); turn(1); shot(); go((590, 118 + H), 3); turn(0); tap('SPACE', 8); do('frames 40'); shot(); tap('SPACE', 8); assert peek('coat'), 'no coat'; print('the coat')
        turn(1); go((448, 226 + H), 3); leave(15); enter(15); leave(15)
        place(1792, 366); do('frames 30'); turn(1); enter(18); shot(); talk(Q.DRUM[0], Q.DRUM[1], 8); assert peek('eyelife', 2) == 0x101, 'the ear'; shot(); leave(18); print('the ear')
        place(934, 194); turn(0); do('frames 30'); enter(16); go((1230, 226 + H), 3, 30); leave(17); print('under the river, in the Green Age', here())
        do('poke honey 1'); do('poke coat 0'); do('poke hlife 1'); place(1160, 560); print('waiting to be hurt')
        for _ in range(60):
            do('frames 60'); do('until present 10')                # (the canvases are not switched in over everybody then)
            if not peek('honey'): break
            v = re.findall(r'\b[0-9A-F]{2}\b', do('peek awake 16').split(':', 1)[1]); e = next((int(v[k + 1] + v[k], 16) for k in range(0, 16, 2) if v[k + 1] != '00'), 0)
            if e: v = re.findall(r'\b[0-9A-F]{2}\b', do('peek $%04X 5' % e).split(':', 1)[1]); place(int(v[1] + '', 16) | int(v[2], 16) << 8, int(v[3], 16) | int(v[4], 16) << 8)
        assert peek('honey') == 0, 'nobody hurt us'; do('frames 40'); shot(); tap('SPACE', 8); do('frames 20'); assert peek('hlife') > 1 and peek('age') == 0; print('the honey', peek('hlife'))
    print('lives filled up by the test:', refills)
    for c in ('tstats', 'snow', 'sdhits', 'peek errors 1', 'stack $7EE2 $7FF0'): print(do(c)[:260])
    print('PART', part, 'DONE')
