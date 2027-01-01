"""The things that move.  G Y B R are the four colours (Grey Age: buff, cyan, magenta, orange), . is clear."""
def flip(a): return [r[::-1] for r in a]
def art(s): r = s.split(); assert len({len(x) for x in r}) == 1, r; return r
HEAD_D = """...BBBBBB...
..BRRRRRRB..
.BRRRRRRRRB.
.BBYYYYYYBB.
..BYBYYBYB..
..BYYYYYYB.."""
HERO_D1 = art(HEAD_D + """
.BRRYYYYRRB.
BYBRRRRRRBYB
BYBRRRRRRBYB
.BBYYYYYYBB.
..BRRBBRRB..
..BYYB.BBB..
..BBB.......""")
HERO_D2 = art(HEAD_D + """
.BRRYYYYRRB.
BYBRRRRRRBYB
BYBRRRRRRBYB
.BBYYYYYYBB.
..BRRBBRRB..
..BBB.BYYB..
.......BBB..""")
BLINK = art('RYYR'); TINY = art('YYYY BRRB .RB. YYYY')                               # left alone: his eyes shut; the glass he throws up
HEAD_U = """...BBBBBB...
..BRRRRRRB..
.BRRRRRRRRB.
.BRRRRRRRRB.
..BBRRRRBB..
..BYBBBBYB.."""
HERO_U1 = art(HEAD_U + """
.BRRRYYRRRB.
BYBRRYYRRBYB
BYBRRYYRRBYB
.BBYYYYYYBB.
..BRRRRRRB..
..BBBB.BB...
..BBB.......""")
HERO_U2 = art(HEAD_U + """
.BRRRYYRRRB.
BYBRRYYRRBYB
BYBRRYYRRBYB
.BBYYYYYYBB.
..BRRRRRRB..
...BB.BBBB..
.......BBB..""")
HERO_R1 = art("""...BBBBBB...
..BRRRRRRB..
.BRRRRRRRRBB
.BRRBYYYYBB.
..BRBYYBYB..
..BBYYYYYB..
..BRRRYYB...
..BRRBYBRB..
..BRRBYYBB..
..BYYYBBB...
..BRRRRRB...
.BYYB.BYYB..
.BBB...BBBB.""")
HERO_R2 = art("""...BBBBBB...
..BRRRRRRB..
.BRRRRRRRRBB
.BRRBYYYYBB.
..BRBYYBYB..
..BBYYYYYB..
..BRRRYYB...
..BRRBYBRB..
..BRRBYYBB..
..BYYYBBB...
..BRRRRRB...
...BYYBB....
...BBBBBB...""")
# a blow, and the foot on the spade: legs apart, both hands out before him
HERO_D3 = art(HEAD_D + """
.BRRYYYYRRB.
..BYRRRRYB..
..BBYYYYBB..
.BBYYYYYYBB.
.BRRBBBBRRB.
BYYB....BYYB
BBB......BBB""")
HERO_U3 = art(HEAD_U + """
BYBRRYYRRBYB
BYBRRYYRRBYB
.BBRRYYRRBB.
.BBYYYYYYBB.
.BRRRRRRRRB.
.BBBB..BBBB.
.BBB....BBB.""")
HERO_R3 = art("""....BBBBBB..
...BRRRRRRB.
..BRRRRRRRBB
..BRRBYYYYB.
...BRBYYBYB.
...BBYYYYYB.
..BRRRRYYBBB
.BRRRRBBYYYB
.BRRRBRRBBBB
.BYYYYBBB...
BRRRBRRRB...
BYYB..BYYB..
BBB....BBBB.""")
EFFORT = [HERO_D3, HERO_U3, flip(HERO_R3), HERO_R3]
HERO = [HERO_D1, HERO_D2, HERO_U1, HERO_U2, flip(HERO_R1), flip(HERO_R2), HERO_R1, HERO_R2]
SPADE_R = art(""".......BBBB..
BBBBBBBYYYYB.
RRRRRRRYYYYYB
BBBBBBBYYYYB.
.......BBBB..""")
SPADE_D = art(""".BRB...
.BRB...
.BRB...
BBRBB..
BYYYB..
BYYYB..
BYYYB..
.BYB...
..B....""")
SPADE_NE = art("""...BBBBB
..BYYYYB
..BYYYYB
..BYYYB.
.BRBBB..
BRB.....
RB......
B.......""")
SPADES = [SPADE_D[::-1], SPADE_NE, SPADE_R, SPADE_NE[::-1], SPADE_D, flip(SPADE_NE[::-1]), flip(SPADE_R), flip(SPADE_NE)]        # which way the blade points: up, and round with the clock
GLINT = [art("YYYY " * 4), art("YYYY " * 3), art("YYY " * 2)]        # what the blade leaves in the air
STAR = art("""...BB...
.B.YY.B.
..YYYY..
BYYYYYYB
..YYYY..
.B.YY.B.
...BB...""")
CLOD = art(""".BB.
BRRB
.BB.""")
MOUND = art("""...BBBB...
.BBRRRRBB.
BRRYRRYRRB
.BBBBBBBB.""")
THISTLE1 = art("""....B..B....
.B.BRBBRB.B.
BRBRRRRRRBRB
.BRRRRRRRRB.
BRBYYRRYYBRB
.BRYBRRBYRB.
BRRRRRRRRRRB
.BBRRBBRRBB.
..BBBBBBBB..""")
THISTLE2 = art("""..B..BB..B..
.BRBBRRBBRB.
.BRRRRRRRRB.
BRRYYRRYYRRB
.BRYBRRBYRB.
BRRRRRRRRRRB
.BRRBBBBRRB.
..BRB..BRB..
...B....B...""")
# a husk: a dry seed pod that walks.  (It was a dark man-like thing, which nobody ought to have to be.)
HUSK_R1 = art("""...BB...BB..
..BRRB.BRRB.
...BRRBRRB..
..BBBYYYBBB.
.BYYRYYYYYYB
BYYRYYBBYBBB
BYYRYYBBYBBB
BYRYYYYYYYYB
BYRYYBYBYBYB
BYYRYYBYBYBB
.BYRYYYYYYB.
..BBBBBBBB..
...BRB.BRB..
...BBB..BBB.""")
HUSK_R2 = art("""..BB...BB...
.BRRB.BRRB..
..BRRBRRB...
..BBBYYYBBB.
.BYYRYYYYYYB
BYYRYYBBYBBB
BYYRYYBBYBBB
BYRYYYYYYYYB
BYRYYBBBBBYB
BYYRYBRRRBYB
.BYRYYBBBYB.
..BBBBBBBB..
....BRBRB...
....BBBBB...""")
HUSK = [flip(HUSK_R1), flip(HUSK_R2), HUSK_R1, HUSK_R2]
CHEST0 = art("""..BBBBBBBBBB..
.BRRRRRRRRRRB.
BRRRRRRRRRRRRB
BYYYYYBBYYYYYB
BBBBBBYYBBBBBB
BRRRRBBBBRRRRB
BRRRRRRRRRRRRB
BYYYYYYYYYYYYB
BBBBBBBBBBBBBB""")
CHEST1 = art(""".BBBBBBBBBBBB.
BRRRRRRRRRRRRB
BBBBBBBBBBBBBB
BBBBBBBBBBBBBB
BBBBBBBBBBBBBB
BRRRRRRRRRRRRB
BRRRRRRRRRRRRB
BYYYYYYYYYYYYB
BBBBBBBBBBBBBB""")
HEART = art(""".BBB.BBB.
BRRRBRRRB
BRYRRRRRB
BRRRRRRRB
.BRRRRRB.
..BRRRB..
...BBB...""")
ROCK = art("""....BBBBBB....
..BBGGGGGGBB..
.BGGGGGGGRRRB.
BGGGGGGRGRRRRB
BGGGGGRGRRRRRB
BGGGGRGRRRRRBB
BGGRGRRRRRRBRB
.BRRRRRRBRBBB.
..BBRRRBRBBB..
....BBBBBB....""")
CROW1 = art("""BB..........BB
BBBB......BBBB
.BBBBBBBBBBBB.
..BBBYBBYBBB..
....BBRRBB....
.....BRRB.....
......BB......""")
CROW2 = art("""....BB..BB....
...BBBBBBBB...
..BBBYBBYBBB..
.BBBBBRRBBBBB.
BBBB.BRRB.BBBB
BB....BB....BB
B............B""")
TOAD1 = art("""..BBB..BBB..
.BYYBBBBYYB.
.BYBBYYBBYB.
BYYYYYYYYYYB
BYRYYYYYYRYB
BYYBBBBBBYYB
.BYYYYYYYYB.
BBYBBYYBBYBB
BBBB....BBBB""")
TOAD2 = art("""..BBB..BBB..
.BYYBBBBYYB.
.BYBBYYBBYB.
BYYBBBBBBYYB
BYBRRRRRRBYB
BYBRRRRRRBYB
.BYBBBBBBYB.
BBYBBYYBBYBB
BBBB....BBBB""")
FALLEN = art("""..BBBBB...BBB...
.BRRRYYBBBRRRBB.
BRRRYBYYRRRRRYYB
BRRRYYYYRRRRRBBB
BRRRYBYYRRRRRYYB
.BRRRYYBBBRRRBB.
..BBBBB...BBB...""")
LIGHT0 = art("""....BBBB....
..BBYYYYBB..
.BYYYYYYYYB.
.BYYYYYYYYB.
BYYYYYYYYYYB
BYYYYYYYYYYB
.BYYYYYYYYB.
.BYYYYYYYYB.
..BBYYYYBB..
....BBBB....""")
LIGHT1 = art(""".....BB.....
.BB.BYYB.BB.
.BRBYYYYBRB.
..BYYYYYYB..
.BYYYYYYYYB.
BYYYYYYYYYYB
.BYYYYYYYYB.
..BYYYYYYB..
.BRBYYYYBRB.
.BB.BYYB.BB.
.....BB.....""")
SPARK = art(""".BB.
BYYB
BYYB
.BB.""")
SHOT = art(""".BB.
BYYB
BYRB
.BB.""")
def _stone(u, v, x, y):
    import math
    r = u * u + v * v * (1.15 if v > 0 else 1) + .10 * math.sin(u * 9 + v * 5)
    if r > .98: return '.'
    if r > .80: return 'B'
    crack = abs(u - .12 * math.sin(v * 9) - .05) < .05 or (abs(v - .5 * u - .1) < .07 and u > 0) or (abs(v + .7 * u + .15) < .07 and u < 0)
    if crack: return 'B'
    q = u * .7 + v; return 'R' if q > .55 or (q > .1 and (x + y) & 1) else 'Y'
def shadow(w, h): return [''.join('B' if ((x + .5 - w / 2) / (w / 2)) ** 2 + ((y + .5 - h / 2) / (h / 2)) ** 2 < 1 and (x + y) & 1 else '.' for x in range(w)) for y in range(h)]
BITS = art("""B.....BB....B.
.BG..BGRB..BB.
BGRB..BB..BGRB
.BB.B....B.BB.
..BGRB.BBRB...
...BB...BB...B""")
COIL = art(""".BBBB..BBB..BBB.
BYYYYBBYYYBBYYYB
BYBBYYYBBYYYBBYB
BYYBBYYYBBYYYYYB
.BYYYBBYYYBBYYB.
..BBBBBBBBBBBB..""")                                                                      # the rope, round somebody's feet
def ell(w, h, f): return [''.join(f((x + .5 - w / 2) / (w / 2), (y + .5 - h / 2) / (h / 2), x, y) for x in range(w)) for y in range(h)]
PUPIL = ell(16, 14, lambda u, v, x, y: '.' if u * u + v * v > 1 else 'G' if (u + .35) ** 2 + (v + .4) ** 2 < .07 else 'B' if u * u + v * v < .62 else 'R')
def _lid(u, v, x, y):
    d = u * u + v * v
    if d > 1: return '.'
    if d > .86: return 'B'
    if abs(v - .48 * (1 - u * u) - .05) < .09: return 'B'
    return 'R' if (v < -.25 and (x + y) & 1) or (x % 4 == 0 and y % 2 == 0) else 'G'
LID = ell(74, 26, _lid)
def logo():
    F = dict(T="11111 11111 01110 01110 01110 01110 01110", O="01110 11111 11011 11011 11011 11111 01110", R="11110 11111 11011 11110 11100 11110 11011", W="1100011 1100011 1101011 1101011 1111111 1110111 0100010",
             A="01110 11111 11011 11111 11111 11011 11011", K="11011 11011 11110 11100 11110 11011 11011", E="11111 11111 11000 11110 11000 11111 11111")
    H_, W_ = 18, 96; g = [['.'] * W_ for _ in range(H_)]; x0 = 2
    for ch in "TORWAKE":
        r = F[ch].split()
        for y in range(14):
            for x in range(len(r[0]) * 2):
                if r[y // 2][x // 2] == '1': g[y + 2][x0 + x] = 'Y' if y < 6 else 'R' if y > 8 else ('Y' if (x + y) & 1 else 'R')
        x0 += len(r[0]) * 2 + 3
    for x, y in [(x, y) for y in range(H_) for x in range(W_) if g[y][x] in 'YR']:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (0, 2), (1, 2), (-1, -1), (1, -1), (-1, 1)):
            if 0 <= x + dx < W_ and 0 <= y + dy < H_ and g[y + dy][x + dx] == '.': g[y + dy][x + dx] = 'B'
    return [''.join(r) for r in g]
STONE = ell(40, 24, _stone)
OLD = art("""...BBBBBB...
..BYYYYYYB..
..BYRRRRYB..
..BRBRRBRB..
..BYRRRRYB..
..BYYYYYYB..
.BGBYYYYBGB.
BGGGBYYBGGGB
BRBGGBBGGBRB
.BBGGGGGGBB.
..BGGGGGGB..
..BGGGGGGB..
..BBBBBBBB..""")
WOMAN = art("""...BBBBBB...
..BGGGGGGB..
.BGGYYYYGGB.
.BGBYYYYBGB.
.BGYYYYYYGB.
..BGYYYYGB..
..BRGGGGRB..
.BRRRRRRRRB.
BYBRYYYYRBYB
.BBRYYYYRBB.
..BRYYYYRB..
.BRRRRRRRRB.
.BBBBBBBBBB.""")
MAN = art("""...BBBBBB...
..BRRRRRRB..
BBBBBBBBBBBB
..BYYYYYYB..
..BBYBBYBB..
..BYYYYYYB..
.BGGRRRRGGB.
BGBGGRRGGBGB
BYBGGGGGGBYB
.BBGGGGGGBB.
..BRRRRRRB..
..BRRBBRRB..
..BBBBBBBB..""")
CHILD = art("""...BBBBBB...
..BYYYYYYB..
..BYRRRRYB..
..BRBRRBRB..
..BRRRRRRB..
..BBRBBRBB..
.BRBGGGGBRB.
..BGGGGGGB..
..BGGBBGGB..
..BBBBBBBB..""")
HOOD = art("""....BBBB....
...BRRRRB...
..BRRRRRRB..
.BRRBBBBRRB.
.BRBYBBYBRB.
.BRBBBBBBRB.
..BRRBBRRB..
.BRRRRRRRRB.
BRBRRGGRRBRB
BGBRRGGRRBGB
.BBRRGGRRBB.
..BRRRRRRB..
.BRRRRRRRRB.
.BBBBBBBBBB.""")
FOLK = [OLD, WOMAN, MAN, CHILD, HOOD]
# ---------------------------------------------------------------- inside the giant
BARS = [''.join('B' if y in (0, 13) or x % 8 in (0, 5) else '.' if x % 8 in (6, 7) else 'RYYG'[(x % 8 - 1)] if y not in (5, 6) else 'B' if y == 5 else 'Y' for x in range(38)) for y in range(14)]
BARSV = [''.join('B' if x in (0, 9) or y % 6 in (0, 4) else '.' if y % 6 == 5 else 'YYR'[y % 6 - 1] if x not in (4, 5) else 'BY'[x - 4] for x in range(10)) for y in range(22)]
LOCK = art("""..BBBB..
.B....B.
.B....B.
BBBBBBBB
BYYYYYYB
BYYBBYYB
BYYBBYYB
BRRRRRRB
BBBBBBBB""")
CHIME = [art("""....BB....
...BYYB...
..BYYYYB..
..BYYYYB..
..BYYRYB..
..BYYRYB..
.BYYYRRYB.
.BYYYRRYB.
BBBBBBBBBB
....RR....
...BBBB...
..BBBBBB.."""), art(""".R..BB..R.
R..BRRB..R
..BRRRRB..
..BRRRRB..
R.BRRYRB.R
..BRRYRB..
.BRRRYYRB.
.BRRRYYRB.
BBBBBBBBBB
R...YY...R
...BBBB...
..BBBBBB..""")]
DRUM = ell(18, 14, lambda u, v, x, y: '.' if u * u + v * v > 1 else 'B' if u * u + v * v > .78 or y == 8 else 'Y' if y < 8 else 'R' if (x + y) & 1 else 'Y')
import math as _m
def _mite(k):
    def f(u, v, x, y):
        leg = abs(abs(u) - .8) < .22 and (y + (x > 14) * 2 + k * 2) % 5 == 0 and abs(v) < .75
        d = (u / .72) ** 2 + (v / .95) ** 2
        if d > 1: return 'B' if leg else '.'
        if d > .82: return 'B'
        if v < -.35: return ('R' if k == 2 and (x + y) % 3 == 0 else 'B') if abs(abs(u) - .25) < .1 else 'Y'
        return 'B' if y % 4 == 0 else 'R' if (x + y) & 1 or k == 2 else 'Y'
    return ell(30, 20, f)
MITE = [_mite(0), _mite(1), _mite(2)]
def _cough(k):
    def f(u, v, x, y):
        a = _m.atan2(v, u); d = _m.hypot(u, v) * (1 + .13 * _m.sin(a * 7 + k * 2)); 
        if k == 2: d = _m.hypot(u, v * 1.5 - .45) * (1 + .1 * _m.sin(a * 9))
        if d > .95: return '.'
        if d > .8: return 'B'
        e = v - (.3 if k == 2 else -.12)
        if abs(abs(u) - .3) < .11 and abs(e) < (.07 if k == 2 else .2): return 'B'
        if k != 2 and u * u * 9 + (v - .45) ** 2 * 30 < 1: return 'R'
        return 'G' if d < .55 and (x + y) & 1 else 'Y'
    return ell(28, 20, f)
COUGH = [_cough(0), _cough(1), _cough(2)]
STREAK = ['GGGG..GGGGGG..GG', '..YYYYYY..YYY...']
def _clot(flat):
    def f(u, v, x, y):
        a = _m.atan2(v, u); d = _m.hypot(u, v) * (1 + .08 * _m.sin(a * 5))
        if d > .95: return '.'
        if d > .8: return 'B'
        if (u + .35) ** 2 * 5 + (v + .4) ** 2 * 6 < .3: return 'Y'
        if abs(abs(u) - .28) < .1 and abs(v - .1) < (.12 if flat else .17): return 'B'
        return 'B' if (x * 3 + y * 5) % 11 == 0 else 'G' if flat and (x + y) & 1 else 'R'
    return ell(36, 11, f) if flat else ell(28, 20, f)
CLOT = [_clot(0), _clot(1)]
def _finger(u, v, x, y):
    if y > 33 and u * u + ((y - 33) / 7) ** 2 > 1: return '.'
    if x in (0, 17) or y > 33 and u * u + ((y - 32) / 7) ** 2 > .9: return 'B'
    if 28 <= y <= 36 and abs(u) < .55: return 'B' if y in (28, 36) or abs(u) > .45 else 'Y'
    if y in (12, 14, 24): return 'B' if x % 3 else 'R'
    return 'R' if x > 12 and (x + y) & 1 else 'G' if x < 4 and (x + y) & 1 else 'Y'
FINGER = ell(18, 40, _finger)
HURT = [r.replace('Y', 'R').replace('G', 'R') for r in FINGER]              # struck
NAIL = ['B' * 10] + ['BRRRRRRRRB'] * 7 + ['B' * 10]                        # strike now!
SELF = [[r.replace('R', 'x').replace('G', 'R').replace('Y', 'G').replace('x', 'B') for r in a] for a in HERO]
GUARD_R1 = art("""....RR......
...BBBBBB...
..BYYYYYYB..
..BYYYYYYB..
..BYYBBBBBB.
..BYYYBYBYB.
...BYYYYB.B.
..BRRYRRBYB.
.BRRBYYBRYB.
.BRRBYYRBBB.
.BYYBRRRB.B.
..BBRRRRB.B.
..BYYBYYB.B.
..BBB.BBB...""")
GUARD_R2 = art("""....RR......
...BBBBBB...
..BYYYYYYB..
..BYYYYYYB..
..BYYBBBBBB.
..BYYYBYBYB.
...BYYYYB.B.
..BRRYRRBYB.
.BRRBYYBRYB.
.BRRBYYRBBB.
.BYYBRRRB.B.
..BBRRRRB.B.
...BYYYB..B.
...BBBBB....""")
GUARD = [flip(GUARD_R1), flip(GUARD_R2), GUARD_R1, GUARD_R2]
SHADE_R1 = art("""....BBBB....
..BBGGGGBB..
.BGGGGGGGGB.
.BGGBBGBBGB.
.BGGBYGBYGB.
.BGGGGGGGGB.
.B.GGBBBG.B.
.BG.GGGG.GB.
..BG.G.GG.B.
.B.GG.G.G.B.
..B.G.G..B..
.B.B.G.B.B..
....B.B.....""")
SHADE_R2 = art("""....BBBB....
..BBGGGGBB..
.BGGGGGGGGB.
.BGGBBGBBGB.
.BGGBYGBYGB.
.BGGGGGGGGB.
.BG.GBBBGGB.
.B.GGGGG.GB.
.BGG.G.GG.B.
..B.GG.G.B..
.B.G.G.G.B..
..B.B.G.B...
...B...B....""")
SHADE = [flip(SHADE_R1), flip(SHADE_R2), SHADE_R1, SHADE_R2]
# ---------------------------------------------------------------- what grows from an acorn, the bird, the moths of the dark
SPROUT = art("""..G...G..
.GYG.GYG.
.BGGBGGB.
..BBGBB..
...BGB...
....B....
...BRB...
.BBRRRBB.""")
def _oak():
    """a great oak, seen from the south, with rungs of old boughs up its trunk"""
    import math, random
    w, h = 26, 42; r = random.Random(4); a = [['.'] * w for _ in range(h)]; c = [(13, 9, 9.5), (6, 11, 6), (20, 11, 6), (9, 6, 6.5), (17, 6, 6.5)]
    for y in range(15, h):                                                             # the trunk
        t = 3 + (y > h - 4) * (y - h + 4)
        for x in range(13 - t, 14 + t): a[y][x] = 'B' if x in (13 - t, 13 + t) or y == h - 1 else 'Y' if x < 12 else 'R'
        if y % 6 == 0:
            for x in range(6, 21): a[y][x] = 'B' if a[y][x] == '.' or y % 12 else 'B'
            for x in range(7, 20): a[y - 1][x] = 'R' if a[y - 1][x] == '.' else a[y - 1][x]
    for y in range(20):
        for x in range(w):
            d = min(math.hypot(x - u, (y - v) * 1.35) - q for u, v, q in c)
            if d < 0: k = (x - 13) * .5 + (y - 9) + r.uniform(-2.5, 2.5); a[y][x] = 'B' if d > -1.2 else 'B' if k > 6 or (k > 2.5 and (x + y) & 1) else 'Y' if k < -5 or (k < -2 and (x + y) & 1) else 'G'
    return [''.join(q) for q in a]
OAK = _oak()
BIRD0 = art("""......BBBB......
.....BYYYYB.....
.....BYBYYBBB...
.....BYYYYRRRB..
......BYYYBBB...
....BBBYYYB.....
..BBGGBYYYB.....
.BGGGGGBYYYB....
BGGGGGGBYYYB....
.BBBGGGBYYB.....
....BBBYYB......
......BRB.......
......B.B.......""")
BIRD1 = art("""BB............BB
BGBB........BBGB
BGGGBB....BBGGGB
.BGGGGBBBBGGGGB.
.BGGGGBYYBGGGGB.
..BBGGBYYBGGBB..
....BBBYYBBB....
......BYYB......
......BRRB......
.......BB.......""")
BIRD2 = art("""......BBBB......
....BBBYYBBB....
..BBGGBYYBGGBB..
.BGGGGBYYBGGGGB.
.BGGGGBYYBGGGGB.
BGGGGBBYYBBGGGGB
BGGBB.BRRB.BBGGB
BGB....BB....BGB
BB............BB
................""")
MOTH = [art("""BB.......BB
BYBB...BBYB
BYRYB.BYRYB
.BYYBBBYYB.
..BBBRBBB..
...BBRBB...
.....B....."""), art("""...B...B...
....B.B....
..BBBRBBB..
.BYYBRBYYB.
.BYRBRBRYB.
.BYBBRBBYB.
..B..B..B..""")]
# ---------------------------------------------------------------- a plate that is down; an arm that holds a rope
DOWN = art("""...BBBBBBBBBBBB...
.BBYYYYYYYYYYYYBB.
BYYYYYYYYYYYYYYYYB
BYYYYYYYYYYYYYYYYB
.BBYYYYYYYYYYYYBB.
...BBBBBBBBBBBB...""")
ARM = art("""BBB
BYB
BYB
BRB
BRB
BRB""")
