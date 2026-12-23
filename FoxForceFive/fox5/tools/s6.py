"""Stage 6, THE ROOKERY: every ship there is, and then the black moon's own skin"""
from stagelib import *
from shots import DUST, rookery
V = 1.0; NV = PLACES
F = Rail(lambda k: (3 * math.sin(k * .04), 0, k * V), lambda k: (7 * wob(k, 230) + 10 * wob(k, 610), 2 + 3 * wob(k, 190), 15 * wob(k, 260, .7)))
N1, N2, ND, N3 = 1150, 640, 90, 1560
FG = calm((0, 0, N1 * V), V, 4)                              # before the gate
F1 = into(F, N1, FG)
def moon(d0, d1, n=N1, r=175):
    def back(p, c, k): stars(p, c, 'Y'); rookery(p, c, c.p + np.array((40, 30, lerp(d0, d1, k / n))), r, k); p.a[p.a == IDX['G']] = IDX['B']
    return back
def dust(p, k, v, F=FG): DUST.draw(p, F.cam(k, v), F.R(k) @ np.array((0, 0, 2.4)), 'Y')
OURS = {'RGY': 'RY', 'BGY': 'BRY', 'GY': 'RY', 'G': 'R'}         # green is the enemy's here
def fleet(q, c, k):
    z = k * V; b = max(0, (k - N1 + 190) / 180.); b = 620 * b * b; F = F1       # in the end we leave them all behind
    q.draw(CON, (-150, 62, 330 + z * .85 - b), rot(62, 0, -10), 1.0, sun=SUN0)
    for x, y, d, r in ((-34, -13, 95, 14), (52, -24, 150, -12), (-60, 20, 420, 20), (44, -16, 640, -25)): q.draw(CAR, (x, y, d + z * .72 - b), rot(r, 2, 4), 1.1, sun=SUN0, swap=OURS) if d - .28 * z - b > -30 else None
    for i, (x, y) in enumerate(((-13, -7), (13, -7.5))): q.draw(FOX, F.G(k, x * (1 + b / 120) + 1.5 * math.sin(k * .07 + i), y + math.sin(k * .09 + i * 2), 21 + 2 * i), F.R(k) @ rot(0, 0, 16 * math.sin(k * .07 + i)), 1.0, flat=12, swap=OURS)
def gunfire(p, k, v):
    c = F1.cam(k, v); z = k * V
    for i in range(7 if k < N1 - 190 else 0):                                        # the big ships' guns
        t = (k * .9 + i * 13) % 34; a = np.array((-34 + i * 9 % 80, -8, 110 + z * .72 + i * 3)); b = np.array((-150 + 45 * (i % 5), 58, 330 + z * .85))
        if t < 9: s, e = c.pt(a + (b - a) * t / 9), c.pt(a + (b - a) * min(1, t / 9 + .12)); s and e and p.line(s[0], s[1], e[0], e[1], 'Y', .8)
        elif t < 16 and i % 3 == 0: s = c.pt(b); s and s[1] < 60 and boom(p, s[0], s[1], 7, (t - 9) / 7, i)
    dust(p, k, v, F1)
L1 = (cross(F1, 60, 1) + cross(F1, 80, -1, 3) + rook(F1, 90, 200, 7, 1) + strafe(F1, 150, 1) + vee(F1, 190, 8) + chase(F1, 250, -1) + rook(F1, 310, 200, -7, 2) + pair(F1, 340) + burst(F1, 380, 7) + strafe(F1, 430, -1) + strafe(F1, 455, 1) + snake(F1, 480, 1) + chase(F1, 560, 1) + chase(F1, 572, -1, d=34)
      + rook(F1, 620, 200, 6, 0) + rook(F1, 634, 200, -6, 4, 35) + vee(F1, 640, 8, 3) + over(F1, 740) + strafe(F1, 800, 1) + pair(F1, 830) + wheel(F1, 850, 7) + strafe(F1, 900, -1) + snake(F1, 930, -1) + chase(F1, 960, 1) + burst(F1, 1010, 7) + strafe(F1, 1040, 1))
R1 = {10: (0, 'EVERYONE WHO CAN FLY IS', 'HERE. SO ARE THEY.'), 330: (1, 'SO MANY! PICK ONE. THEN', 'THE NEXT ONE.'), 800: (3, 'THAT MOON IS NOT A MOON.', 'IT IS LOOKING AT US.')}
# ---- the gate: two old bombers, one each side
def warden(ph, j):
    def path(u): d, w = away(u, N2, 32); return (3 + 8 * w) * math.sin(u * .035 * w + ph + .8), 1 + 5 * w * math.sin(u * .049 + ph), d + 5 * w * math.sin(u * .06 + ph)
    return flier(FG, 'rook', path, 0, N2, -1.8, 1.8, 22, 40, tuple(range(74 + 13 * j, N2 - 60, 26)), bank=6, near=15, job=True)
L2 = [warden(0, 0), warden(math.pi, 1)] + strafe(FG, 180, 1) + vee(FG, 300, 8, 1) + strafe(FG, 420, -1)
R2 = {8: (0, 'TWO WARDENS ON THE GATE.', 'NOBODY PASSES THEM.')}
# ---- over the surface: five towers hold the shield up
class Dip(Deck):
    """it comes down out of the sky, and goes up again in the end: only stars in sight, there and there"""
    def look(f, k): y, p, r = Deck.look(f, k); return y, p + 80 * (1 - sm(k / 65.) + sm((k - N3 + 62) / 62.)), r
HX, HY = lambda k: 11 * wob(k, 250) + 5 * wob(k, 160, 1), lambda k: 9 + 2.5 * wob(k, 200) + 24 * (1 - sm(k / 80.))
F3 = Dip(meet(HX, N3, HX, 60), meet(HY, N3, HY, 60), 5000, 9.)
# ---- between them: up over the moon's edge, and down on the other side
FD = Rail(lambda k: FG.pos(N2 + k), lambda k: lerp(np.array(FG.look(0)), np.array(F3.look(0)), sm(k / ND)), cy=lambda k: lerp(26, 24, k / ND))
TW = [(300, 7), (560, -7), (820, 8), (1080, -8), (1380, 0)]
def skin():
    r = np.random.default_rng(66); o = []
    for i, z in enumerate(range(4900, int(5000 + N3 * SPEED + 220), 14)):
        m = Mesh()
        for x in range(-60, 60, 20): m.face([(x, 0, z), (x + 20, 0, z), (x + 20, 0, z + 14), (x, 0, z + 14)], 'BRY', -.32 if (i + x // 20) % 2 else -.05)
        for x in (-30, 30): m.face([(x - .5, .05, z), (x + .5, .05, z), (x + .5, .05, z + 9), (x - .5, .05, z + 9)], 'Y', 1)
        if i % 2: x = r.uniform(17, 50) * r.choice([-1, 1]); h = r.uniform(8, 30); w = r.uniform(1.5, 3.5); P = [(x - w, 0, z), (x + w, 0, z), (x + w, 0, z + 2 * w), (x - w, 0, z + 2 * w)]; T_ = (x + r.uniform(-2, 2), h, z + w); [m.face([P[a], P[(a + 1) % 4], T_], 'BRY', .1) for a in range(4)]
        if i % 3 == 0: x = r.uniform(-20, 20); m.box(x - 2.5, 0, z + 2, x + 2.5, r.uniform(1, 3), z + 8, 'BRY', .1, 'RY', 'bf')
        o.append((z, m.build()))
    for k, x in TW:
        m = Mesh(); X, z = F3.hx(k) + x, F3.z(k)
        for a, b, y0, y1 in ((3.2, 2, 0, 9), (2, 1.2, 9, 15)): [m.face([(X + a * c0, y0, z + a * s0), (X + a * c1, y0, z + a * s1), (X + b * c1, y1, z + b * s1), (X + b * c0, y1, z + b * s0)], 'BRY', .1) for (c0, s0), (c1, s1) in [((math.cos(t), math.sin(t)), (math.cos(t + math.pi / 3), math.sin(t + math.pi / 3))) for t in np.arange(6) * math.pi / 3]]
        o.append((z, m.build()))
    return o
SKIN = skin()
B3 = Blocks(F3, [(180, -3.5, 3.5, 15), (400, -13, 0, 15), (480, 1, 13, 15), (660, -3.5, 3.5, 15), (740, -13, -1, 15), (920, 0, 13, 15), (1000, -3.5, 3.5, 15), (1180, 1, 13, 15), (1270, -13, 0, 15)])
def scene3(q, c, k):
    for z, m in SKIN:
        if -16 < z - c.p[2] < 170: q.draw(m, sun=SDK, fog=(60, 230))
    B3.draw(q, c)
def orb():
    m = Mesh(); P = lambda a, b: (math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
    for i in range(6):
        a0, a1 = i * math.pi / 3, (i + 1) * math.pi / 3; m.face([P(a0, -.2), P(a1, -.2), (0, -1.1, 0)], 'G', .4); m.face([P(a0, -.2), P(a0, .5), P(a1, .5), P(a1, -.2)], 'GY', .6); m.face([P(a0, .5), (0, 1.1, 0), P(a1, .5)], 'Y', 1)
    return m.build()
ORB = orb()
def tower(k, x): w = np.array((F3.hx(k) + x, 17., F3.z(k))); return T('tower', ORB, lambda q: w, k - 105, k, 2.5, 7, 30, lambda q: rot(q * 8, 0, 0), (k - 70, k - 48, k - 28), 12, job=True, far=230, liv={'G': 'G', 'GY': 'G', 'Y': 'Y'})
L3 = [tower(*t) for t in TW] + guns(F3, [(k, (-8, 9, -12, 12)[i % 4]) for i, k in enumerate(range(120, 1470, 48)) if all(abs(k - t[0]) > 22 for t in TW)]) + vee(F3, 90, 6) + chase(F3, 200, 1) + strafe(F3, 330, -1) + wheel(F3, 400, 6) + chase(F3, 590, -1) + rook(F3, 620, 190, 5, 2) + vee(F3, 700, 6, 2) + strafe(F3, 850, 1) + snake(F3, 880, 1, y=2) + chase(F3, 1010, 1) + chase(F3, 1024, -1, d=35) + vee(F3, 1120, 6, 4) + strafe(F3, 1200, 1) + rook(F3, 1190, 180, -5, 2) + burst(F3, 1240, 6, y=2) + strafe(F3, 1330, -1)
R3 = {10: (0, 'FIVE TOWERS HOLD ITS', 'SHIELD UP. DROP THEM.'), 420: (3, 'HIT THE LIGHT AT THE', 'TOP. IT TAKES SEVEN.'), 1100: (0, 'MISS TWO AND WE GO', 'ROUND AGAIN.')}
SEGS = [Seg('battle', N1, F1, L1, 1, 0, moon(560, 400), fleet, gunfire, radio=R1, next='gate', chk='battle', cuts=(560,), title=(6, 'THE ROOKERY')),
        Seg('gate', N2, FG, L2, 1, 0, moon(400, 400), None, dust, radio=R2, next='dive', alt='gate', flags=1, chk='gate'),
        Seg('dive', ND, FD, (), 1, 0, moon(400, 330, ND), None, lambda p, k, v: dust(p, k, v, FD), next='towers'),
        Seg('towers', N3, F3, L3, NV, 0, lambda p, c, k: stars(p, c, 'Y'), scene3, None, B3, R3, next=None, alt='towers', flags=4, need=4, chk='towers')]
