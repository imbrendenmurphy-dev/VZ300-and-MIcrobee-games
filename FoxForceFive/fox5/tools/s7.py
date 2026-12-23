"""Stage 7, THE SPILLWAY: down the canyon to the core.  The first minute is the canyon test, made longer."""
from stagelib import *
from shots import cx, cy, seg
NP, NV, STEP, SPEED = 3300, 9, 1.75, 2.35
z_ = lambda k: 20 + k * SPEED
ZEND = z_(NP) + 6
G0 = lambda x, y, z: np.array((cx(z) + x, cy(z) + y, z))
class Canyon:
    yc = 8.5
    def R(s, k): return np.eye(3)
    def G(s, k, x, y, d): return G0(x, y, z_(k) + d)
    def cam(s, k, v):
        z = z_(k); i = z / 9.; h = 7.5
        for j in range(int(i) - 6, int(i) + 7):                  # duck under or climb over the bridges (it has to look back far enough: or the ship jumps)
            if j % 11 == 7: zz = j * 9 + 2; h += math.exp(-((z - zz + 5) / 15.) ** 2) * ((4.6 if j % 2 else 12.5) - 7.5)
        la = z + 30; cur = cx(z + 40) - 2 * cx(z + 20) + cx(z); yaw = math.degrees(math.atan2(cx(la) - cx(z), 30))
        return Cam((cx(z) + (v - NV // 2) * STEP, cy(z) + h, z), yaw=yaw, pitch=math.degrees(math.atan2(cy(la) + 7.2 - cy(z) - h, 30)), roll=soft(cur * 5, 26), cy=26, fov=82)
F = Canyon()
# what stands in the way: (picture it is reached, which part of the canyon it fills)
PYLONS = [(330, 'L'), (430, 'R'), (545, 'M'), (660, 'R'), (735, 'L'), (850, 'S'), (960, 'M'), (1060, 'L'), (1130, 'R'), (1290, 'M'), (1420, 'S'), (1530, 'L'), (1590, 'R'), (1650, 'L'), (1790, 'M'), (1900, 'R'), (1960, 'M'), (2090, 'S'), (2230, 'L'),
          (2285, 'R'), (2340, 'L'), (2480, 'S'), (2560, 'M'), (2640, 'R'), (2700, 'L'), (2830, 'JL'), (2900, 'JR'), (2970, 'JM'), (3040, 'JR'), (3110, 'JL')]
FILL = {'L': [(-11, 0)], 'R': [(0, 11)], 'M': [(-3.4, 3.4)], 'S': [(-11, -4), (4, 11)], 'JL': [(-3, 11)], 'JR': [(-11, 3)], 'JM': [(-11, -3.2), (3.2, 11)]}       # J: the jaws, open at the left, right, middle
def pylon(k, kind):
    z = z_(k); m = Mesh(); ox, oy = cx(z), cy(z); top = 24 if kind[0] == 'J' else 16
    for a, b in FILL[kind]:
        m.box(ox + a, oy, z, ox + b, oy + top, z + 5, 'BRY', .12, 'Y', 'f')
        for e, s in ((a, 1), (b, -1)):
            if abs(e) < 11: m.face([(ox + e, oy, z - .05), (ox + e + s * 1.1, oy, z - .05), (ox + e + s * 1.1, oy + top, z - .05), (ox + e, oy + top, z - .05)], 'Y', 1)
        if kind[0] == 'J':                                    # teeth
            for e, s in ((a, -1), (b, 1)):
                if abs(e) < 11:
                    for y in range(1, 20, 4): m.face([(ox + e, oy + y, z - .02), (ox + e, oy + y + 3, z - .02), (ox + e + s * 1.6, oy + y + 1.5, z - .02)], 'Y', 1)
        for j in range(5):                                    # chevrons pointing at the way past
            for e, s in ((a, 1), (b, -1)):
                if abs(e) < 11: y = oy + 1.5 + j * 3; x = ox + e + s * 2.2; m.face([(x, y, z - .06), (x + s * 1.5, y - 1, z - .06), (x + s * 1.5, y, z - .06)], 'RY', 1).face([(x, y, z - .06), (x + s * 1.5, y + 1, z - .06), (x + s * 1.5, y, z - .06)], 'RY', 1)
    return m.build()
PYL = [(k, kind, pylon(k, kind)) for k, kind in PYLONS]
def crashes(kind, v): x = (v - NV // 2) * STEP; return any(a - 1.7 < x < b + 1.7 for a, b in FILL[kind])
def block(k, v):
    for kp, kind in PYLONS:
        if kp - 48 <= k <= kp and crashes(kind, v):
            if k >= kp - 1: return True, 0
            w = min([w for w in range(NV) if not crashes(kind, w)], key=lambda w: abs(w - v) + .01 * w); return False, 1 if w > v else 2
    return False, 0


def gun(i, kp, x, y):
    q = G0(x, y, z_(kp)); R = rot(0, 0, 0) if y == 0 else rot(0, 0, 90 if x < 0 else -90); return T('gun', TUR, lambda k: q, max(0, kp - 62), kp, 2.6, 1, 1, lambda k: R, (kp - 40,) if i % 3 != 1 else (kp - 46,), 13)
def talon(k0, n=178, job=False):
    def at(k): u = k - k0; d = 13 + 14 * sm(u / 30.) + 5 * math.sin(u * .05) + 60 * sm((u - n + 28) / 30.); return F.G(k, 6.2 * math.sin(u * .058), 10 * sm(u / 25.) + 3 * math.sin(u * .083), d)
    return [T('talon', TAL, at, k0, k0 + n, 1.5, 10, 20, lambda k: rot(12 * math.cos(k * .058), 0, k * 5.), tuple(range(k0 + 34, k0 + n - 28, 24)), 14)]
def targets():
    L = []
    for i, (kp, x, y) in enumerate([(150, -7.4, 0), (205, 7.4, 0), (262, -7.4, 0), (300, 9.6, 8), (385, -7.4, 0), (400, 7.2, 0), (470, -9.6, 8), (500, 7.4, 0), (590, -7.4, 0), (612, 7.4, 0), (700, -9.6, 8), (720, 7.4, 0), (790, -7.4, 0), (806, 7.4, 0),
                                    (905, 9.6, 8), (925, -7.4, 0), (1015, 7.4, 0), (1025, -7.4, 0), (1095, 7.4, 0), (1185, -7.4, 0), (1200, 7.4, 0), (1250, -9.6, 8), (1345, 7.4, 0), (1360, -7.4, 0)]
                                   + [(k, (-7.4, 7.4, -9.6, 9.6)[j % 4], (0, 0, 8, 8)[j % 4]) for j, k in enumerate(range(1475, 3160, 58)) if all(abs(k - p) > 14 for p, _ in PYLONS)]): L.append(gun(i, kp, x, y))
    for k0, w, a in ((95, 0, (4, 0)), (200, 1, (5.5, 2)), (300, 2, (3,)), (400, 0, (5, 2)), (475, 1, (5, 0)), (585, 2, (4,)), (745, 0, (4.5, 4)), (815, 1, (6, 1)), (925, 0, (5, 5)), (985, 2, (4,)), (1105, 1, (5.5, 3)), (1200, 0, (5, 3)),
                     (1500, 0, (5, 1)), (1600, 1, (5.5, 4)), (1735, 2, (4,)), (1850, 0, (4, 2)), (1930, 1, (5, 1)), (2080, 2, (3.5,)), (2290, 0, (4, 5)), (2380, 1, (6, 3)), (2520, 2, (4,)), (2600, 0, (5, 0)), (2690, 1, (5, 2)), (2850, 0, (3, 2)), (2960, 0, (3, 4)), (3060, 0, (3, 0))): L += (vee, wheel, over)[w](F, k0, *a)
    for k0, n, s in ((335, 160, 1), (350, 165, -1), (590, 160, -1), (870, 165, 1), (888, 160, -1), (1110, 165, 1), (1325, 150, -1), (1340, 150, 1), (1560, 160, 1), (1700, 150, -1), (1716, 150, 1), (2010, 160, -1), (2160, 160, 1), (2176, 160, -1), (2430, 160, 1), (2620, 150, -1), (2780, 150, 1), (2920, 150, -1)): L += chase(F, k0, s, n)
    for k0, n in ((640, 200), (1030, 190), (1780, 190), (2240, 190), (2540, 180)): L += rook(F, k0, n)
    return L + talon(1300) + talon(2060) + talon(2880, 230)
RADIO = {12: (0, 'KIT, THIS IS VIXEN.', 'GET US TO THE CORE.'), 285: (3, 'PYLONS AHEAD.', 'FOLLOW THE ARROWS.'), 575: (1, 'BOMBER IN THE CANYON!', 'IT TAKES FIVE HITS.'), 1296: (5, 'YOU AGAIN, LITTLE FOX.', 'STILL COLD OUTSIDE?'),
         1470: (3, 'HALF WAY. WALLS ARE', 'CLOSING. STAY FAST.'), 2055: (5, 'THIS LIGHT IS OURS.', 'TURN BACK.'), 2770: (0, 'THE JAWS ARE SHUTTING.', 'PICK YOUR GAP EARLY.'), 2990: (3, 'I WILL HOLD THEM HERE.', 'GO ON, KIT. ONE SHOT.')}
FAR = {'Y': 'R', 'RY': 'BR', 'G': 'B'}; NEAR = {'G': 'B'}                                  # detail far off is only noise
def ring():
    m = Mesh(); a = G0(0, 0, ZEND); m.face([a + (-45, -5, 0), a + (45, -5, 0), a + (45, 40, 0), a + (-45, 40, 0)], 'BR', .1); o = G0(0, 8, ZEND)
    for i, (r, c) in enumerate(((11.5, 'B'), (10.5, 'R'), (8, 'Y'))): m.face([o + (r * math.cos(t), r * math.sin(t), -.1 - .1 * i) for t in np.arange(12) * math.pi / 6], c, 1)
    return m.build()
RING = ring()
def back(p, c, k): stars(p, c, 'Y')
def scene(q, c, k):
    i0 = int(c.p[2] // 9)
    for i in range(i0 - 1, i0 + 20):
        if i * 9 < ZEND: q.draw(seg(i), sun=SUN0, fog=(60, 200), amb=.12, swap=FAR if i * 9 - c.p[2] > 88 else NEAR)
    for kp, kind, m in PYL:
        if -8 < z_(kp) - c.p[2] < 170: q.draw(m, sun=SUN0, fog=(90, 260), amb=.2)
    if ZEND - c.p[2] < 190: q.draw(RING, sun=SUN0, amb=.3)
def post(p, k, v):
    left = max(0, 9.9 * (1 - k / NP))
    if k > 60 and k % 150 < 60 and k % 20 < 14: hud.say(p, 'CORE %d.%d KM' % (int(left), int(left * 10) % 10), None, 45, 'Y', 'R')
    if k > NP - 20: glare(p, (k - NP + 20) / 15.)


# ---------------------------------------------------------------- the core: one shot, one held breath.  Miss, and we come round again
NC = 330
C = Rail(lambda k: (0, 0, k * .36), lambda k: (4 * wob(k, 230), 3 * wob(k, 170, 1), k * .4), fov=80); CZ = 150.
def shaft(a):
    m = Mesh()
    for i in range(20):
        for s in range(10): t0, t1 = s * math.pi / 5, (s + 1) * math.pi / 5; P = lambda t, z: (26 * math.cos(t), 26 * math.sin(t), z); z = i * 14.; m.face([P(t0, z), P(t1, z), P(t1, z + 14), P(t0, z + 14)], 'BRY', .25 if (i + s) % 2 else -.1)
    return m.build()
SHAFT = shaft(0)
def cback(p, c, k): stars(p, c, 'Y', .5)
def cscene(q, c, k): q.draw(SHAFT, sun=np.array([0, 0, 1.]), amb=.25, fog=(70, 260))
def cpost(p, k, v):
    c = C.cam(k, v); q = c.pt((0, 0, CZ)); d = CZ - c.p[2]; g = np.hypot(XC - q[0], (YC - q[1]) / ASP); a = np.arctan2((YC - q[1]) / ASP, XC - q[0]); r = c.f * 8 / d; vis = YY < ROWS
    m = vis & (g < r * 2.2 + 3 * np.sin(a * 7 + k * .5)); p.paint(m, np.clip(1.5 - g / r * .75, 0, 1), 'YRBB'); p.a[vis & (g < r * .55)] = IDX['R']
    for i in range(3): t = k * .1 + i * 1.05; X, Y = XC - q[0], (YC - q[1]) / ASP; e = np.abs(np.hypot(X * math.cos(t) + Y * math.sin(t), (Y * math.cos(t) - X * math.sin(t)) * 2.6) - r * 1.9) < .7 + r * .07; p.a[vis & e] = IDX['B']
    glare(p, max(1 - k / 16., (k - NC + 18) / 15.))            # out of the light, and into it again
def star():
    m = Mesh(); P = [(3.4 * math.cos(i * math.pi / 4), 3.4 * math.sin(i * math.pi / 4), 0) for i in range(8)]; m.face(P, 'Y', 1); m.face([(.55 * x, .55 * y, -.1) for x, y, _ in P], 'G', 1); return m.build()
CORE = [T('core', star(), lambda k: np.array((0, 0, CZ - 4.)), 30, NC, 1.0, 14, 100, lambda k: rot(0, 0, k * 6), tuple(range(90, NC, 40)), job=True, liv={'Y': 'G', 'G': 'Y'})]
SEGS = [Seg('canyon', NP, F, targets(), NV, 0, back, scene, post, block, RADIO, next='core', cuts=(1070, 2180), title=(7, 'THE SPILLWAY')),
        Seg('core', NC, C, CORE + vee(C, 60, 7., 0) + vee(C, 170, 7., 3), 1, 0, cback, cscene, cpost, radio={6: (0, 'THERE IT IS, KIT.', 'TURN IT LOOSE.')}, next=None, alt='core', flags=1, boss='core', chk='core')]
