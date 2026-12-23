"""Stage 2, MURMURATION: the rings of Halcyon, and the flock that flies as one"""
from stagelib import *
from shots import DUST1, FL, S
V = .95
F = Rail(lambda k: (3 * wob(k, 230), 3 + 1.5 * wob(k, 310), k * V), lambda k: (-6 + 14 * wob(k, 420) + 5 * wob(k, 150), 3 * wob(k, 210), -20 * wob(k, 330, .5) + 6 * wob(k, 140)))
N1, N2, N3 = 850, 1000, 768
F3 = calm((0, 3, (N1 + N2) * V), V, -62)                     # inside the flock: turned away from the planet
F2 = into(later(F, N1), N2, F3, 190)
NR = np.array([.22, .96, -.16]); NR /= np.linalg.norm(NR); LS = np.array([-.7, .35, -.5]); PP = np.array((210, 55, 520.))
def giant(p, c, k):
    stars(p, c, 'W', .55); pos = PP + c.p; band = lambda n_, l: .16 * np.sin(n_[..., 1] * 17 + .6 * np.sin(n_[..., 0] * 5)) * (l > .04); m = sphere(p, c, pos, 190, 'MOW', LS, 0, band)
    D = np.stack([(XC - c.cx) / c.f, -(YC - c.cy) / (c.f * ASP), np.ones((H, W))], -1) @ c.R.T; dn = D @ NR; t = (PP @ NR) / np.where(abs(dn) < 1e-6, 1e-6, dn); hit = D * t[..., None] - PP; r = np.linalg.norm(hit, axis=-1)
    q = (t > 0) & (r > 235) & (r < 430) & (1 / np.maximum(t, .01) > p.z) & (YY < ROWS); p.paint(q, np.clip(.62 + .4 * np.sin(r * .085), 0, 1), 'MWW')
BELT = np.random.default_rng(4).uniform(-1, 1, (46, 5))
def belt(q, c, k, n=46, y=-13, sink=0.):
    """sink: the last twenty go down out of sight"""
    for i, b in enumerate(BELT[:n]):
        z = ((b[2] + 1) * 75 - k * V) % 150 + k * V + 1; q.draw(ROCKS[i % 5], (c.p[0] + b[0] * 60, y + b[1] * 6 - 5 - (sink if i >= 26 else 0), z), rot(k * b[3] * 5, k * b[4] * 6), 2.2 + 2 * abs(b[3]), amb=.12)
def dust(p, k, v, F=F): DUST1.draw(p, F.cam(k, v), F.R(k) @ np.array((0, 0, 2.6)), 'W')
ROCK = {'MCW': 'MMCW'}                                       # half in shadow, a bright line round it
def rock(k0, x, y, spin, x1=None, y1=None, size=3.0, n=100, hp=2, F=F):
    """a rock that comes at us: worth shooting"""
    x1 = x * .5 if x1 is None else x1; y1 = y * .5 if y1 is None else y1; m = M.rock(abs(int(k0)) % 7, 'MCW')
    return T('rock', m, lambda k: F.G(k, x + (x1 - x) * (k - k0) / n, y + (y1 - y) * (k - k0) / n, 116 - 104 * (k - k0) / n), k0, k0 + n, size, hp, 1, lambda k: rot(k * spin, k * spin * .7), near=13, amb=.1, liv=ROCK, rim=True)
R = np.random.default_rng(21)
def field(k0, k1, step, F=F): return [rock(k, R.uniform(-22, 22), R.uniform(-10, 12), R.uniform(2, 7) * R.choice([-1, 1]), size=R.uniform(1.6, 2.7), F=F) for k in range(k0, k1, step)]
L1 = field(30, 330, 25) + vee(F, 260, 7, 0) + strafe(F, 330, 1) + field(380, 760, 38) + snake(F, 400, 1) + snake(F, 520, -1) + burst(F, 600, 7) + over(F, 690, 5) + pair(F, 740) + rook(F, 470, 185, -6, 2)
R1 = {10: (1, 'ROCKS AHEAD. SHOOT', 'WHAT YOU CANNOT MISS.'), 390: (3, 'THEY FLY IN FIVES.', 'TAKE ALL FIVE.')}

# ---- the flock.  It is film: only what leaves it can be hit, and turns cyan
FILM = {'CCW': 'OOW', 'W': 'O'}
def bird(i, A, r=1.):
    a, b, cc, d = FL[i]; rr = (6 + 2.4 * math.sin(b * 3)) * r
    def f(k): u = k * .11 + a; x, y, z = A(k - 6 * (i % 7) / 7); w = 1 + .5 * math.sin(k * .06); return x + rr * 2.6 * w * math.sin(u) * math.cos(b), y + rr * 1.0 * math.sin(u * 2 + b), z + rr * 1.6 * math.cos(u) * math.sin(b + 1)
    return f
def flock(q, c, k, A, n=64, r=1., size=1.75):
    """at the end it closes round us: everyone goes to its place in tunnel()"""
    e = sm((k - N2 + 130) / 130.)
    for i in range(n):
        f = bird(i, A, r); a, b = np.array(f(k)), np.array(f(k + 1)); R_ = F2.R(k) @ facing(b - a + (0, 0, .3), 40 * math.sin(k * .2 + i))
        if e > 0: p, R1_ = place(i, k - N2); a = lerp(a, p, e); R_ = F2.R(k) @ R1_ if e > .5 else R_
        w = F2.G(k, *a)
        if c.to(w)[2] > 9: q.draw(STAR, w, R_, lerp(size, 1.45, e), amb=.3, flat=20, swap=FILM)
A2 = lambda k: (30 * wob(k, 260, .8), 6 + 7 * wob(k, 170), 95 - 45 * sm(k / 300.) + 8 * wob(k, 230) + 330 * (1 - sm(k / 120.)))       # from far off
def leave(k0, A, side, n=5, n_=125, gap=6, F=F2):
    """five leave the flock and come round at us"""
    g = newgroup(); L = []
    for j in range(n):
        def path(u, k0=k0 + j * gap, j=j): x, y, z = A(k0); q = sm(u / 80.); return lerp(x, side * (9 - 3.4 * j), q) + 7 * side * math.sin(u * .05) * (1 - q), lerp(y, F.yc + 4 - 2 * j + 2 * math.sin(u * .07), q), lerp(z, 24, q) - 7 * sm((u - 90) / 35.)
        L.append(flier(F, 'starling', path, k0 + j * gap, n_, -.6, 1.4, 1, 2, (62,) if j % 2 == 0 else (), group=g))
    return L
L2 = []
for i, k in enumerate(range(130, 800, 82)): L2 += leave(k, A2, 1 if i % 2 else -1)
L2 += field(40, 890, 85, F2) + strafe(F2, 420, 1) + strafe(F2, 640, -1) + strafe(F2, 860, 1) + rook(F2, 250, 185, 6, 1) + rook(F2, 690, 185, -6, 2)
R2 = {40: (3, 'SIXTY OF THEM, FLYING', 'AS ONE.'), 125: (1, 'SOME ARE BREAKING OFF.', 'THOSE CAN BE HIT.'), 700: (0, 'IT IS TURNING ON US.', 'STAY TOGETHER.')}
def scene2(q, c, k):
    if k < N2 - 20: belt(q, c, k + N1, 26, -13 - 90 * sm((k - N2 + 190) / 170.))
    flock(q, c, k, A2)

# ---- inside it, with the leader
A3 = lambda k: (7 * wob(k, 200), 2 + 4 * wob(k, 150, 1), 34 + 6 * wob(k, 260))
TAU = 2 * math.pi / N3                                       # (all of it comes round in N3 pictures)
def place(i, k):
    a, b, _, d = FL[i % 64]; z = (i * 2.1 - k * 400. / N3) % 80 + 9; t = a + k * TAU * (4 if i % 2 else 6); r = 9 + 3 * math.sin(b * 5 + k * TAU * 6); return np.array((r * 1.5 * math.cos(t), r * math.sin(t), z)), rot(180 + 50 * math.sin(t), 0, math.degrees(t) + 90)
def tunnel(q, c, k):
    for i in range(64):
        p, R_ = place(i, k); q.draw(STAR, F3.G(k, *p), F3.R(k) @ R_, 1.45, swap=FILM, amb=.3, flat=20)
LEAD = {'BRY': 'WWW', 'BR': 'CW', 'RY': 'W', 'Y': 'M', 'G': 'M', 'R': 'W', 'CCW': 'CWW', 'W': 'M'}
def leader():
    def path(u): d, w = away(u, N3, 25); return w * (10 * math.sin(u * .043) + 3 * math.sin(u * .11)), 3 + 5 * w * math.sin(u * .061), d + 7 * w * math.sin(u * .05)
    return flier(F3, 'starling', path, 0, N3, -1.0, 4.6, 36, 50, tuple(range(60, N3 - 50, 20)), bank=22, near=12, job=True, liv=LEAD)
L3 = [leader()] + leave(110, A3, 1, F=F3) + leave(230, A3, -1, F=F3) + burst(F3, 330, 6) + leave(420, A3, 1, F=F3) + leave(520, A3, -1, F=F3) + leave(610, A3, 1, F=F3)
R3 = {8: (3, 'WE ARE INSIDE IT.', 'FIND THE WHITE ONE.'), 380: (0, 'KILL THE LEADER AND', 'THE REST GO DARK.')}
SEGS = [Seg('ring', N1, F, L1, 1, 1, giant, lambda q, c, k: belt(q, c, k, sink=90 * sm((k - N1 + 200) / 200.)), dust, radio=R1, next='flock', chk='ring', title=(2, 'MURMURATION')),
        Seg('flock', N2, F2, L2, 1, 1, giant, scene2, lambda p, k, v: dust(p, k, v, F2), radio=R2, next='inside', chk='flock'),
        Seg('inside', N3, F3, L3, 1, 1, giant, lambda q, c, k: tunnel(q, c, k), None, radio=R3, next=None, alt='inside', flags=1, boss='starling', chk='inside')]
