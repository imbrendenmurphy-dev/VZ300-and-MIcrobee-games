"""What we carry: a page for each thing.  On the left its name, its picture, how it is used and the keys; in the corner on the right, in a frame, 12 (twice as large as in the game) uses it.
py tools/demos.py   draws them all to build/demos.png and build/demos.gif; pictures() makes the units for the card, 2K for each picture.
0 the suit, 1 to 10 the powers, 11 how it all stands (src/ov_map.asm writes the numbers below it)"""
import os, sys, math
import numpy as np
import sprites as S
TEXT = [('THE SUIT', 'RUN, JUMP AND|SHOOT. Q: AIM|UP. A IN THE|AIR: AIM DOWN.', ('Q', 'M', ',', 'S', 'SPACE')), ('CURL', 'A: CURL UP AND|ROLL. S DROPS|A SPARK THAT|BREAKS CRACKS.', ('A', 'M', ',', 'S')), ('THE ARC', 'STAND STILL|AND HOLD S:|IT WAKES DEAD|MACHINES.', ('S',)),
    ('THE LAMP', 'IT IS ALWAYS|LIT. THE DARK|DECKS ARE OPEN|TO YOU.', ('M', ',')), ('PICKS', 'JUMP AT ICE,|AND HOLD|TOWARDS IT.|Q AND A CLIMB.', ('Q', 'A', 'M', ',', 'SPACE')), ('FINS', 'SWIM FAST,|EVEN AGAINST A|CURRENT.|SPACE: STROKE.', ('Q', 'M', ',', 'SPACE')),
    ('THE LINE', 'HOLD Q: LOOK|UP AT THE RING.|M ,: ANOTHER.|S: GO.'.replace('UP AT THE RING', 'UP TO A RING'), ('Q', 'M', ',', 'S')), ('THE COAT', 'NO COLD IS TOO|DEEP FOR YOU,|AND NO HEAT|TOO GREAT.', ('M', ',')), ('SECOND WIND', 'JUMP, AND JUMP|ONCE MORE|WHILE YOU ARE|IN THE AIR.', ('M', ',', 'SPACE')),
    ('BREAKER', 'KEEP RUNNING:|YOU GO FASTER,|AND BREAK|PLATED WALLS.', ('M', ',')), ('DAMPER', 'SHOOT A WARM|HEARTH, AND|ITS PLACE|FREEZES AGAIN.', ('S',)), ('HOW IT STANDS', 'EVERY THIRD|CELL MAKES YOU|STRONGER.', ())]
ICON = [S.art(a) for a in ("""....yyyy....
...yyyyyy...
..yyrrrryy..
..yyrrrryy..
...yyyyyy...
.yyyyyyyyyy.
yyrryyyyrryy
yyrryyyyrryy""", """....yyyy....
..yyggggyy..
.yygyyyygyy.
.ygyyrryygy.
.ygyyrrygyy.
.yygyyggyy..
..yyggyyy...
....yyyy....""", """..yyyyyyyy..
......yyy...
....yyy.....
..yyyyyyyy..
......rrr...
....rrr.....
..rrr.......
.rr.........""", """....yyyy....
...y....y...
..gggggggg..
..g.rrrr.g..
..g.rrrr.g..
..g.rrrr.g..
..gggggggg..
.gggggggggg.""", """.yyyyyyyyyy.
yy...gg...yy
y....gg....y
.....gg.....
.....gg.....
.....gg.....
.....rr.....
.....rr.....""", """..gg....gg..
..gg....gg..
..gg....gg..
.gyyg..gyyg.
.gyyg..gyyg.
gyyyyggyyyyg
gyyyyggyyyyg
.gggg..gggg.""", """.......yyyy.
......y....y
......y....y
......ryyyy.
....rr......
...r........
.rr.........
r...........""", """..yyy..yyy..
.yyyyyyyyyy.
yyyyyrryyyyy
yy.yyrryy.yy
yy.yyrryy.yy
...yyrryy...
..yyyrryyy..
..yyyrryyy..""", """.....yy.....
....yyyy....
...yy..yy...
..yy.rr.yy..
....rrrr....
...rr..rr...
..rr....rr..
............""", """g..y........
g...yy......
g.yyyyyy....
gyyyyyyyyyrr
gyyyyyyyyyrr
g.yyyyyy....
g...yy......
g..y........""", """.....rr.....
.g...rr...g.
..g.rrrr.g..
...ryyyyr...
...gyyyyg...
..g.gyyg.g..
.g...gg...g.
.....gg.....""", """..yyyyyyyy..
..rrrrrrrr..
..ryrrrrrr..
..ryrrrrrr..
..rrrrrrrr..
..rrrrrrrr..
..rrrrrrrr..
..yyyyyyyy..""")]
BITS = dict(zip(('Q', 'A', 'M', ',', 'S', 'SPACE'), (1, 2, 4, 8, 16, 32))); U, D, L, R, F, J = 1, 2, 4, 8, 16, 32
COL = dict(g=0, y=1, b=2, r=3, o=2, s=1, i=0, h=3); W, H = 58, 50; X0, Y0 = 67, 2
def double(a):
    """twice as large, with the steps smoothed (the old rule called Scale2x)"""
    h, w = len(a), len(a[0]); at = lambda y, x: a[y][x] if 0 <= y < h and 0 <= x < w else '.'; o = []
    for y in range(h):
        p, q = [], []
        for x in range(w):
            e, b, d, f, k = at(y, x), at(y - 1, x), at(y, x - 1), at(y, x + 1), at(y + 1, x)
            if b != k and d != f: p += [d if d == b else e, f if b == f else e]; q += [d if d == k else e, f if k == f else e]
            else: p += [e, e]; q += [e, e]
        o += [''.join(p), ''.join(q)]
    return o
POSE = {k: (v, S.flip(v)) for k, v in dict(stand=S.STAND, out=S.BREATHE, run1=S.RUN1, run2=S.RUN2, run3=S.RUN3, jump=S.JUMP, up=S.UP, diag=S.DIAG, down=S.DOWN, climb=S.CLIMB, stretch=S.STRETCH, sit=S.SIT).items()}; POSE['curl'] = (S.CURL, S.flip(S.CURL)); BIG = {k: [double(q) for q in v] for k, v in POSE.items()}
ROLL = [double(a) for a in (S.CURL, S.flip(S.CURL)[::-1], S.flip(S.CURL), S.CURL[::-1])]; SWIM = [double(a) for a in S.SWIM]; GAIT = ('run1', 'run2', 'run3', 'run2')
class Box:
    """the corner that 12 is in"""
    def __init__(s, h=H): s.a = np.full((h, W), 2, np.uint8); s.h = h; s.fl = h - 6; s.y, s.x = np.mgrid[0:h, 0:W]
    def put(s, rows, x, y, rim=False):
        """a drawing, its middle at x, its feet on row y"""
        x = int(round(x)) - len(rows[0]) // 2; y = int(round(y)) - len(rows)
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != '.' and 0 <= y + j < s.h and 0 <= x + i < W: s.a[y + j, x + i] = COL[c]
    def twelve(s, pose, x, y=None, left=0): s.put(BIG[pose][left], x, s.fl if y is None else y)
    def fill(s, x0, y0, x1, y1, c, k=None):
        m = (s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1); s.a[m if k is None else m & k(s.x, s.y)] = COL[c]
    def dot(s, x, y, c='r', n=1): s.fill(int(x), int(y), int(x) + n, int(y) + n, c)
    def floor(s, off=0): s.fill(0, s.fl, W, s.fl + 1, 'y'); s.fill(0, s.fl + 1, W, s.h, 'g', lambda x, y: (x + int(off)) % 8 > 0)
def breath(t): return 'out' if t // 9 & 1 else 'stand'
def suit():
    for t in range(66):
        b = Box(); run = t < 30; off = min(t, 30) * 4; b.floor(off); cx = 30 + 66 - off
        if -20 < cx < W + 20: b.fill(cx - 7, b.fl - 9, cx + 7, b.fl, 'g'); b.fill(cx - 6, b.fl - 8, cx + 6, b.fl - 1, 'b', lambda x, y: (x + y - cx) % 4 > 0)
        hop = max(0., 1 - ((t - 16.5) / 7) ** 2) * 15; k = 0
        if run: b.twelve('jump' if hop else GAIT[t % 4], 26, b.fl - hop); k = R | (J if 9 < t < 15 else 0)
        elif t < 46:
            b.twelve('stand', 26); q = t - 32; k = F if 0 <= q < 10 else 0
            for n in (0, 5): 0 <= q - n < 6 and b.put(double(S.SHOT[0]), 48 + (q - n) * 6, b.fl - 12)
        elif t < 60:
            b.twelve('up', 26); q = t - 48; k = U | (F if 0 <= q < 10 else 0)
            for n in (0, 5): 0 <= q - n < 6 and b.put(double(S.SHOTV[0]), 31, b.fl - 26 - (q - n) * 6)
        else: b.twelve('stand', 26)
        yield b, k
def curl():
    for t in range(64):
        b = Box(); b.floor(); gone = t >= 44; k = 0
        if not gone: b.fill(44, 14, W, b.fl, 'g'); b.fill(45, 15, W, b.fl, 'b', lambda x, y: (y % 7 == 0) | ((x + y // 7 * 5) % 10 == 0)); [b.dot(50 + [0, 2, 1, 3, 2][i // 4 % 5], 16 + i, 'r', 1) for i in range(26)]
        else:
            b.fill(44, 0, W, 14, 'g', lambda x, y: (y > 11) | ((x + y) % 2 == 0)); q = t - 44
            if q < 12: [b.dot(48 + math.cos(a) * q * 2.2 + 3, 28 + math.sin(a) * q * 2 + q * q * .12, 'ryg'[i % 3], 2) for i, a in enumerate(np.arange(9) * .7)]
        x = 16
        if t < 8: b.twelve('stand', x); k = D if t > 5 else 0
        elif t < 20: x = 16 + (t - 8) * 1.5; b.put(ROLL[int(x / 3) % 4], x, b.fl); k = R
        elif t < 24: x = 34; b.put(ROLL[int(x / 3) % 4], x, b.fl); k = F if t < 22 else 0
        elif t < 38: x = 34 - min(20, (t - 24) * 2); b.put(ROLL[int(x / 3) % 4], x, b.fl); k = L if x > 14 else 0
        elif t < 48: x = 14; b.put(ROLL[int(x / 3) % 4], x, b.fl)
        else: x = 14 + (t - 48) * 3.4; b.put(ROLL[int(x / 3) % 4], x, b.fl); k = R
        if 20 <= t < 40: b.put(double(S.SPARK[t // 2 % 2]), 38, b.fl)
        elif t < 44 and t >= 40: b.put(double(S.BOOM[t // 2 % 2]), 42, b.fl + 4)
        yield b, k
def arc():
    for t in range(64):
        b = Box(); b.floor(); on = t > 42; hold = 10 < t < 50; f = t // 3
        b.fill(36, 12, 54, b.fl, 'y' if on else 'g'); b.fill(37, 13, 53, b.fl, 'b'); b.fill(39, 15, 51, 27, 'y' if on else 'g', (lambda x, y: True) if on else (lambda x, y: (x + y) % 2 == 0)); b.fill(40, 30, 50, 31, 'y' if on else 'g'); b.fill(40, 34, 50, 35, 'y' if on else 'g')
        if on: b.fill(42, 18, 44, 21, 'r'); b.fill(47, 18, 49, 21, 'r'); b.fill(42, 23 + (t // 8 & 1), 49, 24 + (t // 8 & 1), 'r'); [b.dot(41 + 3 * i, 38, 'ry'[(f + i) % 2], 2) for i in range(3)]
        b.twelve('stand' if hold else breath(t), 14)
        if hold:
            for i in range(7): u = ((t * .09 + i / 7) % 1); b.put(S.SPARK[(t // 2 + i) % 2], 27 + 16 * u, b.fl - 9 - 14 * math.sin(u * 2.2) + 3 * math.sin(t * .9 + i * 2))
        yield b, F if hold else 0
def lamp():
    for t in range(64):
        b = Box(); go = t < 50; off = min(t, 50) * 2; x, y = 29, b.fl - 18; r = 21 + math.sin(t * .5)
        b.floor(off); b.fill(0, 0, W, b.fl, 'g', lambda x, y: (y % 8 == 0) | ((x + off + y // 8 * 7) % 16 == 0)); p = (40 - off) % 64 - 3; b.fill(p, 4, p + 5, b.fl, 'y', lambda x, y: (x + y) % 2 == 0)
        far = (b.x - x) ** 2 + ((b.y - y) * 1.15) ** 2; b.a[far > r * r] = 2; b.a[(far > r * r) & (far < (r + 4) ** 2) & ((b.x + b.y) % 2 == 0) & (b.y % 3 == 0)] = 1
        for i, (ex, ey) in enumerate(((52, 9), (6, 14), (50, 40))):
            if (t + i * 17) % 40 < 30: b.dot(ex, ey, 'r', 2); b.dot(ex + 4, ey, 'r', 2)
        b.twelve(GAIT[t % 4] if go else breath(t), x); yield b, R if go else 0
def picks():
    for t in range(68):
        b = Box(); k = 0; up = 0 if t < 22 else min(t - 22, 26) * 1.5 - max(0, t - 54) * 1.5; go = 22 <= t < 48 or t >= 54
        b.fill(0, b.fl + up, W, b.fl + up + 1, 'y'); b.fill(0, b.fl + up + 1, W, b.h, 'g', lambda x, y: x % 8 > 0)
        b.fill(38, 0, W, b.fl + up, 'y'); b.fill(40, 0, W, b.fl + up, 'g', lambda x, y: ((x * 3 + (y - int(up)) * 5) % 17 > 3)); b.fill(40, 0, W, b.fl + up, 'y', lambda x, y: ((x * 2 - (y - int(up))) % 23 == 0))
        if t < 12: b.twelve(GAIT[t % 4] if t > 5 else 'stand', 8 + max(0, t - 5) * 1.5); k = R if t > 5 else 0
        elif t < 22: q = t - 12; b.twelve('jump', 17 + q * 1.1, b.fl - min(q * 1.6, 8)); k = R | J
        else: b.twelve('climb', 28, b.fl - 8 + (1 if go and t // 3 & 1 else 0), t // 3 & 1 if go else 0); k = R | (U if t < 48 else D if t >= 54 else 0)
        if t >= 22 and go and t % 6 < 2: b.dot(39, b.fl - 30, 'r', 2); b.dot(36, b.fl - 33, 'y')
        yield b, k
def fins():
    for t in range(64):
        b = Box(); b.fill(0, 5, W, 6, 'y', lambda x, y: (x + t) % 12 < 8); b.fill(0, 6, W, 7, 'y', lambda x, y: (x + t) % 12 >= 8)
        for i in range(12): y = 10 + i * 3.3; x = (i * 37 - t * (4 + i % 3)) % (W + 14) - 12; b.fill(x, int(y), x + 7 + i % 4, int(y) + 1, 'g')
        b.floor(t * 2); stroke = 24 < t % 64 < 34; x = 27 + 5 * math.sin(t * math.pi / 32); y = 34 + 5 * math.cos(t * math.pi / 32)
        b.put(SWIM[t // 4 % 2], x, y); 
        for i in range(4): u = (t * 2 + i * 11) % 34; b.dot(x + 12 - u * .3 + i, y - 16 - u * .6, 'y', 1 + i % 2) if y - 16 - u * .6 > 7 else None
        yield b, R | (J if stroke else 0) | (U if 34 < t < 50 else 0)
def line_(b, x0, y0, x1, y1, c): n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1; [b.dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c, 2) for i in range(n + 1)]
def ring(b, x, y, lit, t):
    b.fill(x, 0, x + 1, y - 4, 'g'); d = ((b.x - x) / 5) ** 2 + ((b.y - y) / 4.5) ** 2; b.a[(d < 1.1) & (d > .3)] = 1
    if lit and t // 2 & 1: [b.dot(x + i * 8 - (i > 0), y + j * 6 - (j > 0), 'r', 2) for i in (-1, 1) for j in (-1, 1)]
def hook():
    for t in range(66):
        b = Box(); b.floor(); rx, ry = 44, 8; k = 0; ring(b, rx, ry, 8 <= t < 24, t)
        if t < 8: b.twelve('stand', 14)
        elif t < 24: b.twelve('diag', 14); k = U | (F if t > 20 else 0)
        elif t < 28: b.twelve('diag', 14); u = (t - 23) / 5; line_(b, 25, b.fl - 27, 25 + (rx - 28) * u, b.fl - 27 + (ry + 29 - b.fl) * u, 'r')
        elif t < 35: u = (t - 28) / 7; x, y = 14 + (rx - 14) * u, b.fl + (ry + 32 - b.fl) * u; line_(b, x + 8 - 8 * u, y - 24, rx, ry, 'r'); b.twelve('jump', x, y)
        elif t < 56: b.twelve('climb', rx + 1.5 * math.sin(t * .35), ry + 31); b.fill(rx, ry + 2, rx + 1, ry + 6, 'r')
        else: q = t - 56; b.twelve('jump' if q < 5 else 'stand', rx - q * 3 if q < 5 else 29, min(b.fl, ry + 32 + q * q * .3), 1); k = L if q < 5 else 0
        yield b, k
def coat():
    for t in range(72):
        b = Box(); hot = t >= 36; b.floor(); x, y = 29, b.fl - 14
        for i in range(22):
            if hot: px = (i * 23 + 4 * math.sin(t * .2 + i)) % W; py = (i * 17 - t * (1 + i % 3)) % b.fl; c = 'ry'[i % 3 == 0]
            else: px = (i * 23 - t * 2) % W; py = (i * 17 + t * (1 + i % 2)) % b.fl; c = 'gy'[i % 3 == 0]
            if ((px - x) / 17) ** 2 + ((py - y) / 20) ** 2 > 1: b.dot(px, py, c, 2 if i % 4 == 0 else 1)
        if not hot: b.fill(0, 0, W, 5, 'y', lambda x, y: y < 2 + (x * 7 % 5) * (x % 3 > 0))
        else: b.fill(0, b.fl - 4, W, b.fl, 'r', lambda x, y: (y > b.fl - 2 - 3 * np.abs(np.sin(x * .6 + t * .4))) & (np.abs(x - 29) > 14))
        a = np.arctan2(b.y - y, b.x - x); d = ((b.x - x) / 17) ** 2 + ((b.y - y) / 19) ** 2; b.a[(np.abs(d - 1) < .07) & (b.y < b.fl) & (np.sin(a * 8 + t * .5) > -.2)] = 3 if not hot else 0
        b.twelve(breath(t), x); yield b, 0
def wind():
    for t in range(60):
        b = Box(); b.floor(t * 2); k = R; q = t % 30; h = 0
        if 4 <= q < 11: h = 11 * math.sin((q - 4) * math.pi / 11); k |= J if q < 7 else 0
        elif 11 <= q < 25: u = (q - 11) / 14; h = 10 * (1 - u) + 13 * math.sin(u * math.pi) * 1.05; k |= J if q < 14 else 0
        if 11 <= q < 17:
            z = q - 11; [b.dot(24 + i * (3 + z), b.fl - 8 + z + abs(i), 'ry'[i & 1], 2) for i in (-2, -1, 0, 1, 2)]
        b.twelve('jump' if 4 <= q < 25 else GAIT[t % 4], 26, b.fl - min(h, 15)); yield b, k
def breaker():
    for t in range(60):
        v = min(7, 2 + t * .2); off = sum(min(7, 2 + i * .2) for i in range(t)); b = Box(); b.floor(off); wx = 46 + (40 - t) * 7; hit = t >= 42
        if t > 12: [b.fill((i * 29 - off * 1.4) % (W + 20) - 20, 5 + i * 5, (i * 29 - off * 1.4) % (W + 20) - 20 + v * 2, 6 + i * 5, 'g') for i in range(8)]
        if not hit and wx < W: b.fill(wx, 0, wx + 10, b.fl, 'y'); b.fill(wx + 1, 0, wx + 9, b.fl, 'g', lambda x, y: y % 9 > 0); [b.dot(wx + 2 + 5 * i, 4 + 9 * j, 'r', 1) for i in (0, 1) for j in range(5)]
        if hit and t < 56: q = t - 41; [b.dot(38 + q * (i % 5 - 2.6) * 1.6, 8 + i * 3 + q * q * .22 - q * (i % 3), 'gyr'[i % 3], 2 + i % 2) for i in range(12)]
        b.twelve(GAIT[t % 4], 22 + (t > 12) * min(5, (t - 12) * .3))
        if t > 20: b.fill(6 - t % 3, b.fl - 12, 13, b.fl - 11, 'r'); b.fill(4 + t % 4, b.fl - 8, 12, b.fl - 7, 'r')
        yield b, R
def damper():
    for t in range(76):
        b = Box(); b.floor(); f = max(0, min(1, 1 - (t - 14) / 26)); hx = 46; k = F if 8 <= t < 36 and t % 8 < 4 else 0; c = 'y' if f else 'g'
        b.fill(hx - 9, 24, hx + 10, 26, c); [b.fill(hx - 8 + j // 2, 26 + j, hx + 9 - j // 2, 27 + j, c if j in (0, 9) else 'b') for j in range(10)]; [(b.dot(hx - 8 + j // 2, 26 + j, c), b.dot(hx + 8 - j // 2, 26 + j, c)) for j in range(10)]; b.fill(hx - 2, 36, hx + 3, b.fl, c)
        if f: n = int(6 + 14 * f); b.put(S.fire(t * 1.3, 16, n), hx, 24)
        else:
            q = t - 40; [b.fill(x, 0, x + 1, min(q, 3 + x * 7 % 9), 'y' if x % 3 else 'g') for x in range(1, W, 2)]; [b.dot((i * 19 - q) % W, (i * 13 + q * (1 + i % 2)) % b.fl, 'y') for i in range(12)]; b.fill(hx - 8, 23, hx + 9, 24, 'y')
        b.twelve(breath(t) if t > 40 else 'stand', 14)
        for s in range(8, 36, 8):
            if 0 <= t - s < 3: b.put(double(S.SHOT[0]), 31 + (t - s) * 4, b.fl - 12)
        yield b, k
def stands():
    for t in range(80):
        b = Box(37); b.floor(); n = sum(t >= q for q in (18, 30, 42)); up = 46 <= t < 62
        for i in range(3):
            q = t - (10 + 12 * i)
            if q < 8: u = max(0, q / 8); b.put(S.CELL[0], 50 - u * 21, 11 + 9 * i + (1 if (t // 6 + i) & 1 else 0) + u * (b.fl - 21 - 9 * i))
        for i in range(3): b.fill(3, 25 - 8 * i, 9, 31 - 8 * i, 'y'); b.fill(4, 26 - 8 * i, 8, 30 - 8 * i, 'r' if n > i else 'b')
        b.twelve('stretch' if up else breath(t), 29)
        if up: [b.dot(29 + math.cos(a) * (15 + t % 4), 16 + math.sin(a) * (15 + t % 4), 'r', 1) for a in np.arange(12) * math.pi / 6]
        yield b, 0
SCENES = [suit, curl, arc, lamp, picks, fins, hook, coat, wind, breaker, damper, stands]
def pictures(glyph):
    """-> for each page: its name, its units.  Byte 1833 of a picture: its colours"""
    def say(a, x, y, s):
        for ch in s:
            for j, b in enumerate(glyph(ch)): a[y + j, x:x + 4] = [b >> k & 3 for k in (6, 4, 2, 0)]
            x += 4
    out = []
    for i, (name, text, keys) in enumerate(TEXT):
        l = []
        for b, h in SCENES[i]():
            a = np.full((56, 128), 2, np.uint8); say(a, 4, 3, name); n = text.split('|'); wide = i < 11; ic = ICON[i]
            for y, r in enumerate(ic):
                for x, c in enumerate(r):
                    if c != '.': a[11 + y, 4 + x] = COL[c]
            a[14:16, 19:62] = 0; a[14, 19:62:2] = 1
            for j, s in enumerate(n): assert len(s) <= 14, s; say(a, 4, (21 if wide else 23) + 6 * j, s)
            x = 4
            for k in keys:
                w = 4 * len(k) + 3; on = h & BITS[k]; a[47:54, x:x + w] = 1; t = np.full((5, w), 2, np.uint8); say(t, 1, 0, k); t = t[:, :w - 2]; a[48:53, x + 1:x + w - 1] = np.where(t == 1, 1, 3 if on else 2); x += w + 1
            assert x <= X0 - 1, (name, x); hh = b.h; a[Y0 - 1:Y0 + hh + 1, X0 - 1:X0 + W + 1] = 1; a[Y0:Y0 + hh, X0:X0 + W] = b.a; l.append((a[:, 0::4] << 6 | a[:, 1::4] << 4 | a[:, 2::4] << 2 | a[:, 3::4]).astype(np.uint8).tobytes() + bytes(41) + bytes([0]) + bytes(214))
        out.append((name, l))
    return out
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '.'); import build as B; from PIL import Image
    P = np.array([[0x30, 0xd0, 0], [0xc1, 0xe5, 0], [0x4b, 0x3a, 0xb4], [0x9a, 0x32, 0x36]], np.uint8); pg = pictures(B.glyph); un = lambda u: P[(lambda b: np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], -1).reshape(56, 128))(np.frombuffer(u[:1792], np.uint8).reshape(56, 32))]
    o = np.zeros((12 * 58, 6 * 130, 3), np.uint8)
    for i, (_, l) in enumerate(pg):
        for j in range(6): o[i * 58:i * 58 + 56, j * 130:j * 130 + 128] = un(l[(2 * j + 1) * len(l) // 12])
    Image.fromarray(o).resize((o.shape[1] * 2, o.shape[0] * 3), 0).save('build/demos.png'); fr = []
    for t in range(80):
        g = np.zeros((4 * 58, 3 * 130, 3), np.uint8)
        for i, (_, l) in enumerate(pg): g[i // 3 * 58:i // 3 * 58 + 56, i % 3 * 130:i % 3 * 130 + 128] = un(l[t % len(l)])
        fr.append(Image.fromarray(g).resize((g.shape[1] * 3, g.shape[0] * 4), 0))
    fr[0].save('build/demos.gif', save_all=True, append_images=fr[1:], duration=80, loop=0); print([len(l) for _, l in pg])
