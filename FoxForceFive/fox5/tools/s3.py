"""Stage 3, LONG SHADOW: an attack run down the dreadnought Condor.  PLACES places to fly; a choice of roads"""
from stagelib import *
NV = PLACES
# One long deck: the tail, the trench, a hangar with two doors (the road splits in it), the high or the low road, the bridge
N1, N2, N3, N5 = 1000, 900, 640, 520
Z2 = N1 * SPEED; Z3 = Z2 + N2 * SPEED; ZD = 3388; ZB = Z3 + N3 * SPEED                      # (ZD: the doors, 36 pictures after the split)
class Bridge(Deck):
    """up to the tower, slower and slower.  Whoever has not finished pulls up into the sky, over, and comes down where it began"""
    HOP = N5 - 60
    def __init__(f): Deck.__init__(f, lambda k: 11 * wob(k, 210), lambda k: 14 + 3 * wob(k, 130), ZB, 15.)
    def u(f, k): return k if k < f.HOP else k - N5
    def z(f, k): return ZB + 306.25 * (1 - math.exp(-f.u(k) / 175.))
    def look(f, k):
        y, p, r = Deck.look(f, f.u(k))
        if f.HOP - 90 < k < f.HOP: a = sm((k - f.HOP + 90) / 90.); y1, _, r1 = Deck.look(f, k - N5); y, r = lerp(y, y1, a), lerp(r, r1, a)       # among the stars nobody sees where we are, only how we lie
        return y, p + 80 * sm((k - N5 + 120) / 60.) * (1 - sm((k - f.HOP) / 60.)), r
    def cam(f, k, v): c = Deck.cam(f, k, v); u = f.u(k); c.p[:2] = f.hx(u) + (v - PLACES // 2) * STEP, f.hy(u); return c
    def G(f, k, x, y, d): return Deck.G(f, f.u(k), x, y, d)
F5 = Bridge(); LVL = lambda k: 0.
SD = np.array([-.6, .7, -.4]); LEN = 14
def plates(z0, z1, seed=12, clutter=3, x0=5, x1=26, hmax=6, runway=True, edge=30):
    r = np.random.default_rng(seed); out = []
    for z in range(int(z0), int(z1), LEN):
        o = z // LEN % 2; q = Mesh(); q.face([(-edge, 0, z), (edge, 0, z), (edge, 0, z + LEN), (-edge, 0, z + LEN)], 'BRY' if o else 'BR', -.28 if o else .1)
        for s in (-1, 1): q.face([(s * edge, 0, z), (s * edge, 0, z + LEN), (s * (edge + 16), -16, z + LEN), (s * (edge + 16), -16, z)], 'BR', 0); q.face([(s * (edge - 1.5), .05, z), (s * edge, .05, z), (s * edge, .05, z + LEN), (s * (edge - 1.5), .05, z + LEN)], 'Y', 1)
        if runway: q.face([(-1.2, .06, z), (1.2, .06, z), (1.2, .06, z + 7), (-1.2, .06, z + 7)], 'Y', 1)
        for _ in range(clutter): x = r.uniform(x0, x1) * r.choice([-1, 1]); w, h, d = r.uniform(1.5, 4), r.uniform(1, hmax), r.uniform(3, 9); q.box(x - w, 0, z + 2, x + w, h, z + 2 + d, 'BRY', 0, 'RY', 'bf')
        out.append((z, q.build()))
    return out
def sky(p, c, k): stars(p, c, 'Y'); sphere(p, c, c.p + np.array((-420, 120, 900)), 150, 'BRY', np.array([-.9, .3, -.1]), put_z=False)
def deck(P, blocks=None, more=None):
    def scene(q, c, k):
        for z, m in P:
            if -16 < z - c.p[2] < 170: q.draw(m, sun=SD, fog=(60, 260))
        if blocks: blocks.draw(q, c)
        if more: more(q, c, k)
    return scene
# ---- over the tail
H2 = lambda k: 7 * wob(k, 170, .5), lambda k: 8 + 2 * wob(k, 140)
F1 = Deck(meet(lambda k: 9 * wob(k, 230) + 5 * wob(k, 150, 1), N1, H2[0], 200), meet(lambda k: 9 + 2.4 * wob(k, 190) + 26 * (1 - sm(k / 90.)), N1, H2[1], 200))
B1 = Blocks(F1, [(300, -11, -2.5, 15), (390, 3, 12, 15), (505, -3, 3, 16), (610, -12, 1, 14), (720, 0, 12, 15), (800, -4, 4, 16), (900, -12, -1, 15)])
L1 = guns(F1, [(k, (-8, 9, -13, 12, 7, -10)[i % 6]) for i, k in enumerate(range(130, 990, 34))]) + vee(F1, 120, 6) + chase(F1, 190, 1) + wheel(F1, 300, 6, 1) + strafe(F1, 420, -1) + over(F1, 520) + chase(F1, 600, -1) + chase(F1, 612, 1, d=34) + vee(F1, 690, 5, 2) + snake(F1, 780, 1, y=3) + strafe(F1, 880, 1) + rook(F1, 440, 185, 5, 2)
R1 = {10: (2, 'THIS IS CORSAC. FOLLOW', 'MY LINE DOWN ITS BACK.'), 235: (2, 'MASTS. MIND THE ARROWS.', 'STEER WITH YOUR SIGHT.'), 640: (0, 'EVERY GUN YOU KILL IS', 'ONE LESS FOR THE REST.')}
# ---- between the gun decks
F2 = Deck(meet(H2[0], N2, LVL), meet(H2[1], N2, lambda k: 8.), Z2)
def trench():
    o = []
    for z, m in plates(Z2, ZD, 31, 2, 14, 20, 5, edge=24): o.append((z, m))
    r = np.random.default_rng(8)
    for i, z in enumerate(range(int(Z2), ZD - 20, 21)):
        m = Mesh()
        for s in (-1, 1):
            h = 15 + 6 * (i % 3 == 0) + r.uniform(0, 3); x0, x1 = sorted((s * 24, s * 36)); m.box(x0, 0, z, x1, h, z + 20, 'BRY', .16 if i % 2 else -.12, 'RY', 'bf')
            for y in (4, 9): m.face([(s * 23.9, y, z + 3), (s * 23.9, y, z + 14), (s * 23.9, y + 1.4, z + 14), (s * 23.9, y + 1.4, z + 3)], 'Y' if i % 2 else 'B', 1)
        if i % 6 == 4 and z < Z3 - 90: m.box(-24, 15, z, 24, 18, z + 4, 'BRY', .25, 'RY', 'f'); [m.face([(x - 1, 17.4, z - .05), (x + 1, 17.4, z - .05), (x + 1, 15.7, z - .05), (x - 1, 15.7, z - .05)], 'Y', 1) for x in (-16, -8, 0, 8, 16)]
        o.append((z, m.build()))
    return o
B2 = Blocks(F2, [(170, -3.5, 3.5, 14), (275, -14, -1, 14), (360, 1, 14, 14), (450, -4, 4, 14), (540, 0, 14, 14), (600, -14, 0, 14), (690, -3.5, 3.5, 14), (800, 2, 14, 14)])
L2 = guns(F2, [(k, (-9, 9, 11, -11)[i % 4]) for i, k in enumerate(range(90, 890, 30))]) + vee(F2, 60, 5) + chase(F2, 130, -1) + rook(F2, 210, 190, 4, 0) + vee(F2, 330, 5, 2) + chase(F2, 400, 1) + chase(F2, 414, -1, d=35) + wheel(F2, 500, 5, 0) + rook(F2, 610, 190, -4, 0) + vee(F2, 740, 4, 4) + over(F2, 740, 3)
R2 = {8: (2, 'DOWN BETWEEN THE DECKS.', 'THEY CANNOT ALL AIM.'), 640: (2, 'IT SPLITS AHEAD. LEFT', 'HIGH. RIGHT LOW. HOT.')}
def hangar():
    o = []
    for i, z in enumerate(range(int(Z3) - 70, ZD, 7)):
        m = Mesh(); a = -.1 if i % 2 else .15; e = z + 7
        for s in (-1, 1):
            m.face([(s * 21, 0, z), (s * 21, 0, e), (s * 21, 20, e), (s * 21, 20, z)], 'BRY', a)
            if i % 2: m.face([(s * 20.9, 9, z), (s * 20.9, 9, e), (s * 20.9, 10.5, e), (s * 20.9, 10.5, z)], 'Y', 1)
        m.face([(-21, 20, z), (21, 20, z), (21, 20, e), (-21, 20, e)], 'BR', a)
        if i == 0:
            for x0, x1, y0, y1 in ((-60, -21, 0, 32), (21, 60, 0, 32), (-21, 21, 20, 32)): m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'BRY', .1)
            for x0, x1, y0, y1 in ((-23, -21, 0, 22), (21, 23, 0, 22), (-23, 23, 20, 22)): m.face([(x0, y0, z - .1), (x1, y0, z - .1), (x1, y1, z - .1), (x0, y1, z - .1)], 'Y', 1)
        o.append((z, m.build()))
    return o
def leaf(s):
    m = Mesh(); q = lambda x0, x1, y0, y1, c, l, z: m.face([(s * x0, y0, z), (s * x1, y0, z), (s * x1, y1, z), (s * x0, y1, z)], c, l); q(0, 21, 0, 20, 'BRY', .12, 0); q(0, .7, 0, 20, 'Y', 1, -.1)
    for y in (3, 9, 15): q(3, 18, y, y + 2, 'BR', -.2, -.1)
    return m.build()
HANGAR, LEAVES = hangar(), (leaf(-1), leaf(1))
def inside(k, far=True):
    """the hangar, k pictures after the split: its doors open while we come"""
    def more(q, c, j):
        if c.p[2] < ZD:
            for z, m in HANGAR + (FLOOR if far else []):
                if -10 < z - c.p[2] < 170: q.draw(m, sun=SD, fog=(60, 260))
            if ZD - c.p[2] < 170:
                x = 21 * sm((k(j) - 3) / 24.)
                for s, m in zip((-1, 1), LEAVES): x < 20.9 and q.draw(m, (s * x, 0, ZD), EYE3, 1.0, sun=SD, amb=.2)
    return more
def fork(p, k, v):
    if k > 700 and k % 24 < 16: hud.say(p, 'HIGH', 14, 8, 'Y', 'R'); hud.say(p, 'LOW', 100, 8, 'Y', 'R')
# ---- high: past the masts
OUT = lambda k, n=80.: sm((k - 36) / n)                      # both roads begin straight on, until the doors are behind us
F3 = Deck(meet(lambda k: 10 * wob(k, 200) * OUT(k), N3, F5.hx), meet(lambda k: 8 + (19 + 4 * wob(k, 160)) * OUT(k), N3, F5.hy), Z3, 27.)
def masts():
    o = plates(ZD, ZB, 77, 4, 5, 26, 9, runway=False); r = np.random.default_rng(3)
    for i, z in enumerate(range(ZD + 40, int(ZB) - 5, 23)): m = Mesh(); x = r.uniform(12, 27) * (1 if i % 2 else -1); h = r.uniform(28, 46); m.box(x - 1.3, 0, z, x + 1.3, h, z + 2.6, 'BRY', .1, 'Y', 'bf'); m.box(x - 6, h * .72, z, x + 6, h * .72 + 1.4, z + 2, 'RY', .2, 'Y', 'f'); m.box(x - 4, h * .88, z, x + 4, h * .88 + 1.2, z + 2, 'RY', .2, 'Y', 'f'); o.append((z, m.build()))
    return o
B3 = Blocks(F3, [(150, -10, 0, 40), (250, 0, 10, 42), (340, -3, 3, 42), (430, -11, -1, 40), (530, 1, 11, 42)])
L3 = vee(F3, 50, 6) + chase(F3, 70, 1) + strafe(F3, 130, -1) + wheel(F3, 170, 7) + snake(F3, 270, 1) + strafe(F3, 330, 1) + chase(F3, 370, -1) + burst(F3, 420, 6) + over(F3, 490) + strafe(F3, 520, -1)
# ---- low: down the runway, twice the guns, twice the points
F4 = Deck(meet(lambda k: 4 * wob(k, 210) * OUT(k), N3, F5.hx), meet(lambda k: 8 + (1.2 * wob(k, 90) - 2.8) * OUT(k, 60.), N3, F5.hy), Z3, 6.5)
def lowway():
    o = plates(ZD, ZB, 19, 3, 16, 27, 12)
    for i, z in enumerate(range(ZD, int(ZB) - 7, 14)):
        m = Mesh(); m.face([(-5, .07, z), (5, .07, z), (5, .07, z + 9), (-5, .07, z + 9)], 'B', 1)
        for s in (-1, 1): m.box(min(s * 13, s * 14), 0, z, max(s * 13, s * 14), 1.4, z + 3, 'Y', 1)
        o.append((z, m.build()))
    return o
B4 = Blocks(F4, [(120, 2, 12, 9), (210, -12, -2, 9), (290, -3, 3, 9), (380, -12, 0, 9), (440, 0, 12, 9), (540, -3.5, 3.5, 9)])
L4 = guns(F4, [(k, (-7, 7, -10, 10)[i % 4]) for i, k in enumerate(range(50, 630, 25))]) + vee(F4, 40, 4, y=1) + rook(F4, 120, 190, 4, 1, pts=10) + chase(F4, 200, -1) + vee(F4, 290, 4, 3, y=1) + rook(F4, 330, 190, -4, 1, pts=10) + chase(F4, 420, 1) + chase(F4, 432, -1, d=36) + vee(F4, 500, 4, 1, y=1)
# ---- the bridge: seven windows
BZ = ZB + 330
def tower():
    m = Mesh(); m.box(-11, 0, BZ, 11, 16, BZ + 24, 'BRY', 0, 'RY').box(-22, 16, BZ, 22, 27, BZ + 14, 'BRY', .12, 'Y').face([(-22, 27, BZ), (0, 38, BZ + 8), (22, 27, BZ)], 'BRY', .1)
    for s in (-1, 1): m.box(min(s * 14, s * 17), 27, BZ + 2, max(s * 14, s * 17), 44, BZ + 5, 'RY', .1, 'Y')
    return m.build()
def pane(): m = Mesh(); m.box(-2, -2.1, -.4, 2, 2.1, 0, 'GY', .6); m.face([(-1.3, -1.3, -.5), (1.3, -1.3, -.5), (1.3, 1.3, -.5), (-1.3, 1.3, -.5)], 'Y', 1); return m.build()
PANE, TOWER, P5 = pane(), tower(), plates(int(ZB) // 14 * 14 + 14, int(BZ) + 20, 55, 4)
WIN = [T('window', PANE, lambda k, w=np.array((i * 5.6, 21.5, BZ - .3)): w, 20, N5, 1.0, 4, 10, lambda k: EYE3, tuple(range(70 + 17 * (i + 3), N5 - 125, 119)), job=True, far=400, liv={'GY': 'B', 'Y': 'G'}) for i in range(-3, 4)]
L5 = WIN + vee(F5, 90, 7) + chase(F5, 150, 1) + vee(F5, 230, 6, 3) + strafe(F5, 270, -1)
R5 = {8: (2, 'THE BRIDGE. SEVEN', 'WINDOWS. ALL OF THEM.')}
TR = trench(); FLOOR = [(z, m) for z, m in plates(Z2, ZD, 31, 2, 14, 20, 5, edge=24) if z > Z3 - 30]
def tower_(q, c, k):
    if 0 < BZ - c.p[2] < 520: q.draw(TOWER, sun=SD, amb=.2)
def both(*L): return lambda q, c, k: [f(q, c, k) for f in L]
SEGS = [Seg('tail', N1, F1, L1, NV, 0, sky, deck(plates(-98, Z2) + TR, B1), None, B1, R1, next='decks', chk='tail', title=(3, 'LONG SHADOW')),
        Seg('decks', N2, F2, L2, NV, 0, sky, deck(TR, B2, inside(lambda k: 0, False)), fork, B2, R2, next='low', alt='high', flags=2, chk='decks'),
        Seg('high', N3, F3, L3, NV, 0, sky, deck(masts() + P5, B3, both(tower_, inside(lambda k: k))), None, B3, {10: (0, 'GOOD VIEW FROM HERE.', 'BAD COVER.')}, next='bridge'),
        Seg('low', N3, F4, L4, NV, 0, sky, deck(lowway() + P5, B4, both(tower_, inside(lambda k: k))), None, B4, {10: (2, 'HA! LOW IT IS.', 'KEEP YOUR HEAD DOWN.')}, next='bridge'),
        Seg('bridge', N5, F5, L5, NV, 0, sky, deck(P5, None, tower_), None, None, R5, next=None, alt='bridge', flags=1, chk='bridge')]
