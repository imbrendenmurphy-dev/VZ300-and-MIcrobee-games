"""Stage 4, CINDER: down on the fire world, among walkers.  Somebody does not come home"""
from stagelib import *
NV = PLACES
# One flight over one ground: the fields, the lake of fire, the mountain, the generator
N1, N2, N3, N4 = 1000, 950, 640, 704
Z2 = N1 * SPEED; Z3 = Z2 + N2 * SPEED; Z4_ = Z3 + N3 * SPEED; Z4 = Z4_ + 120
PER = 2 * math.pi / N4                                       # (in the last part everything comes round in N4 pictures)
H2 = lambda k: 12 * wob(k, 240, 1), lambda k: 7.5 + 2 * wob(k, 150)
H3 = lambda k: 8 * wob(k, 200), lambda k: 9 + 3 * wob(k, 130)
H4 = lambda k: 13 * math.sin(3 * PER * k), lambda k: 10 + 3 * math.sin(4 * PER * k)
def river(z): return 16 * np.sin(z * .021) + 7 * np.sin(z * .05 + 1)
def land(k0, a, b):
    """the ground from picture k0 of the flight; the mountain goes from a to b on the horizon"""
    def back(p, c, k):
        cone = lerp(a, b, sm((k - 40) / 300.)); k = k + k0
        D = np.stack([(XC - c.cx) / c.f, -(YC - c.cy) / (c.f * ASP), np.ones((H, W))], -1) @ c.R.T; el = D[..., 1] / np.hypot(D[..., 0], D[..., 2]); az = np.arctan2(D[..., 0], D[..., 2]); vis = YY < ROWS
        p.paint(vis & (el >= 0), np.clip(1.0 - el * 1.9 + .05 * np.sin(az * 9), 0, 1), 'MOW'); mt = .055 + .05 * np.abs(np.sin(az * 5 + .6)) + .03 * np.abs(np.sin(az * 13)); p.paint(vis & (el >= 0) & (el < mt), .5, 'MO')
        q = np.abs(az - cone); v = (q < .26) & (el < .30 - q * .95) & (el > 0); p.a[vis & v] = IDX['M']; p.a[vis & v & (np.abs(az - cone - .03 * np.sin(el * 40 - k * 34 * PER)) < .012 + .03 * (el > .24))] = IDX['W']
        for i in range(5):                                   # what the mountain throws
            u = (k * 14. / N4 + i * .2) % 1; e = c.pt(c.p + 400 * np.array((math.sin(cone + (i - 2) * .11 * u), .30 + .5 * u - .75 * u * u, math.cos(cone + (i - 2) * .11 * u))))
            if e and e[1] < ROWS - 2: p.disc(e[0], e[1], 1.3, 'W')
        g = el < 0; t = np.where(g, -c.p[1] / np.where(g, D[..., 1], -1), 0); gx = c.p[0] + D[..., 0] * t; gz = c.p[2] + D[..., 2] * t; p.a[vis & g] = IDX['M']; far = t > 75
        p.paint(vis & g & ((np.floor(gz / 9) % 2 == 0) | far), .5, 'MO'); r = np.where((gz < Z2 + 20) | (gz > Z3 - 20), np.abs(gx - river(gz)), np.where(np.sin(gx * .16) + np.sin(gz * .11) + .6 * np.sin(gx * .07 + gz * .05) > .55, 0, 9))
        p.a[vis & g & (r < 3.4)] = IDX['O']; p.a[vis & g & (r < 1.7 + .5 * np.sin(gz * .4 + k * 22 * PER)) & ~far] = IDX['W']
    return back
def spire(x, z, h, r, seed):
    """a chimney of rock; one that glows"""
    m = Mesh(); P = lambda t, q, y: (x + q * math.cos(t), y, z + 3 + q * math.sin(t)); n = 6; g = np.random.default_rng(seed)
    R = [r * f * g.uniform(.85, 1.1) for f in (1, .72, .8, .4)]; Y = [0, h * .4, h * .72, h]
    for (q0, y0), (q1, y1) in zip(list(zip(R, Y)), list(zip(R, Y))[1:]):
        for i in range(n): a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n; m.face([P(b, q0, y0), P(a, q0, y0), P(a, q1, y1), P(b, q1, y1)], 'MOW', -.1)
    m.face([P(-i * 2 * math.pi / n, R[3], h) for i in range(n)], 'W', 1); return m.build()
class Spires(Blocks):
    """blocks that look like rock: what can be flown into has arrows, as everywhere"""
    def __init__(b, f, L, seed=9, n=60, span=2000):
        Blocks.__init__(b, f, L, 'MOW', 'W'); r = np.random.default_rng(seed)
        for i in range(n): z = f.z0 + 30 + i * span / n; k = (z - f.z0) / SPEED; b.m.append((z, spire(f.hx(k) + (15 + 30 * r.random()) * (1 if i % 2 else -1), z, 6 + 17 * r.random(), 2.2 + 2.6 * r.random(), i)))
def scene_(b, more=None):
    def scene(q, c, k):
        for x in b: x.draw(q, c)
        if more: more(q, c, k)
    return scene
ash = Dust(40, (50, 30, 70), 4) if 'Dust' in globals() else None
def heron(f, kp, x, walk=-.10, hp=3, pts=5, size=1.15, first=74):
    """a walker: it is passed at picture kp, x from the way we fly"""
    X = f.hx(kp) + x; Z = f.z(kp); at = lambda k: np.array((X + walk * 2 * (k - kp), 0, Z - .12 * (k - kp))); return T('heron', lambda k: LEGS[int(k * .45 + kp) % 12], at, max(0, kp - first), kp, size, hp, pts, lambda k: rot(180 + 8 * math.sin(k * .05 + kp), 0, 0), (kp - 52, kp - 34), 15)
def wingman(q, c, k, F, x, y, d, roll=0, yaw=0): q.draw(FOX, F.G(k, x, y, d), F.R(k) @ rot(yaw, 0, roll), 1.15, amb=.3, flat=14, swap=M.SWAP1)
# ---- the fields
F1 = Deck(meet(lambda k: 9 * wob(k, 260) + 5 * wob(k, 170, 1), N1, H2[0], 200), meet(lambda k: 8.5 + 2 * wob(k, 180) + 20 * (1 - sm(k / 80.)), N1, H2[1], 200), 0, 8.5, 26)
B1 = Spires(F1, [(290, -13, -2, 15), (400, 2, 13, 15), (520, -3, 3, 16), (640, -13, 1, 15), (760, 1, 13, 15), (880, -3.5, 3.5, 16)], 9, 60, N1 * SPEED - 30)
L1 = [heron(F1, k, x) for k, x in ((130, -9), (185, 12), (240, 8), (330, 11), (365, 5), (450, -10), (485, -4), (570, 10), (600, -11), (690, 9), (720, 4), (810, -9), (840, -5), (930, 10), (965, -8))] + vee(F1, 90, 6) + chase(F1, 210, -1) + strafe(F1, 330, 1) + over(F1, 420) + wheel(F1, 560, 6) + chase(F1, 650, 1) + chase(F1, 664, -1, d=35) + vee(F1, 780, 5, 2) + strafe(F1, 850, -1)
R1 = {10: (2, 'HERONS. THEY SHOOT', 'WHERE YOU ARE GOING.'), 240: (1, 'ROCK! FOLLOW THE', 'ARROWS, NOT THE FIRE.'), 700: (2, 'I HAVE THE HIGH SIDE.', 'STAY ON MY WING, KIT.')}
# ---- across the lake of fire: this is where Corsac is hit
HIT = 620
F2 = Deck(meet(H2[0], N2, H3[0]), meet(H2[1], N2, H3[1]), Z2, 8, 26)
B2 = Spires(F2, [(170, -3.5, 3.5, 16), (280, 1, 13, 15), (370, -13, -1, 15), (460, 0, 13, 15), (760, -13, 0, 15), (850, 1, 13, 15)], 19, 50, N2 * SPEED - 30)
def corsac(q, c, k):
    if 480 < k < HIT + 90:
        u = max(0, k - HIT); a = sm((k - 480) / 50.); wingman(q, c, k, F2, lerp(-30, -7, a) - .006 * u * u, max(1, 9 + 2 * wob(k, 60) - .0016 * u * u), 22 + .35 * u, 18 * wob(k, 60) - 5.5 * u, 0)
def fire(p, k, v):
    if HIT <= k < HIT + 90:
        c = F2.cam(k, v)
        for i in range(8):                                   # a trail of it
            u = k - HIT - 4 * i
            if u >= 0: e = c.pt(F2.G(k, -7 - .006 * u * u, max(1, 9 - .0016 * u * u), 22 + .35 * u)); e and boom(p, e[0], e[1], 9 - .6 * i, min(.95, .15 + .1 * i), i + k // 3, 'WWOM')
    if HIT <= k < HIT + 3: p.a[:ROWS][(XX[:ROWS] + YY[:ROWS]) % 2 == 0] = IDX['W']
L2 = [heron(F2, k, x) for k, x in ((90, 9), (130, -10), (225, -7), (255, 10), (325, -11), (410, 9), (430, 4), (520, 11), (560, 6), (700, 9), (735, -5), (810, 9), (900, -9), (925, 6))] + rook(F2, 60, 200, 5, 1) + vee(F2, 230, 6) + snake(F2, 310, 1, y=1) + chase(F2, 420, 1) + strafe(F2, 510, 1) + strafe(F2, 548, 1) + chase(F2, 690, -1) + wheel(F2, 740, 6, 2) + rook(F2, 730, 200, -5, 1)
R2 = {8: (0, 'THE GENERATOR IS PAST', 'THE LAKE. KEEP LOW.'), 500: (2, 'YOU HAVE ONE ON YOU,', 'KIT. HOLD STILL.'), HIT + 14: (2, 'THREE IS HIT. KEEP', 'GOING. THAT IS AN ORDER'), HIT + 160: (0, 'CORSAC? ... KIT, EYES', 'FRONT. FINISH THIS.')}
# ---- up the mountain
F3 = Deck(meet(H3[0], N3, H4[0]), meet(H3[1], N3, H4[1]), Z3, 9, lambda k: lerp(26, 37, sm((k - N3 + 110) / 110.)))
B3 = Spires(F3, [(140, -13, 0, 17), (225, 0, 13, 17), (320, -3.5, 3.5, 17), (410, -13, 1, 17), (500, -1, 13, 17), (580, -13, 0, 17)], 29, 70, N3 * SPEED - 30)
L3 = [heron(F3, k, x) for k, x in ((80, 8), (170, 7), (190, -8), (280, -9), (360, 9), (385, -5), (460, 8), (545, -8), (615, 8))] + burst(F3, 40, 6) + strafe(F3, 120, -1) + chase(F3, 210, 1) + vee(F3, 300, 5, 1) + chase(F3, 370, -1) + rook(F3, 420, 190, 5, 1) + over(F3, 470)
R3 = {10: (1, 'THEY WILL PAY FOR THAT.', 'ALL OF THEM.')}
# ---- the great heron stands over the generator: film, with three places that hurt
def near(k): u = (k + N4 / 2) % N4 - N4 / 2; return Z4_ + SPEED * u * math.exp(-(u / 45.) ** 2) + 9 * math.sin(2 * PER * k)      # we slow down before it, sway, fall back and come again
F4 = Deck(*H4, Z4_, 10, 37); F4.z = near
B4 = Spires(F4, [], 39, 24, 300)
GS = 4.0
gx = lambda k: 12 * math.sin(3 * PER * k + .7)
gstep = lambda k: LEGS[math.floor(k * 108 / N4) % 12]
def giant(q, c, k): q.draw(gstep(k), (gx(k), 0, Z4), rot(180 + 12 * math.sin(4 * PER * k), 0, 0), GS, amb=.3, flat=40, swap={'MOW': 'OWW', 'MCW': 'OOW', 'CW': 'W', 'MO': 'M', 'O': 'W'})
def node(): m = Mesh(); o = [(math.cos(i * math.pi / 3), math.sin(i * math.pi / 3), 0) for i in range(6)]; m.face(o[::-1], 'W', 1); m.face([(.5 * x, .5 * y, -.1) for x, y, _ in o[::-1]], 'C', 1); m.face([(.5 * x, .5 * y, -.1) for x, y, _ in o], 'C', 1); m.face(o, 'W', 1); return m.build()
NODE = node()
def weak(x, y, hp, j, dz=11.): return T('node', NODE, lambda k: np.array((gx(k), 0, Z4)) + rot(180 + 12 * math.sin(4 * PER * k), 0, 0) @ np.array((-x, y, dz)), 20, N4, 2.6, hp, 20, lambda k: rot(0, 0, k * 6), tuple(range(60 + 14 * j, N4 - 20, 42)), job=True, liv={'W': 'C', 'C': 'W'})
L4 = [weak(-5.2, 17.6, 12, 0), weak(5.2, 17.6, 12, 1), weak(0, 37, 16, 2, 13.)] + vee(F4, 130, 8, 1) + strafe(F4, 240, 1) + vee(F4, 330, 8, 3) + strafe(F4, 450, -1) + chase(F4, 520, 1)
R4 = {8: (3, 'THAT IS THE GENERATOR', 'UNDER IT. BREAK KNEES.'), 300: (3, 'THREE LIGHTS. PUT THEM', 'ALL OUT.')}
SEGS = [Seg('fields', N1, F1, L1, NV, 1, land(0, .25, .25), scene_([B1, B2]), None, B1, R1, next='lake', chk='fields', title=(4, 'CINDER')),
        Seg('lake', N2, F2, L2, NV, 1, land(N1, .25, -.2), scene_([B1, B2, B3], corsac), fire, B2, R2, next='climb', chk='lake'),
        Seg('climb', N3, F3, L3, NV, 1, land(N1 + N2, -.2, 0.), scene_([B2, B3, B4], lambda q, c, k: k > N3 - 170 and giant(q, c, k - N3)), None, B3, R3, next='great', chk='climb'),
        Seg('great', N4, F4, L4, NV, 1, land(N1 + N2 + N3, 0., 0.), scene_([B4], giant), None, None, R4, next=None, alt='great', flags=1, chk='great')]
