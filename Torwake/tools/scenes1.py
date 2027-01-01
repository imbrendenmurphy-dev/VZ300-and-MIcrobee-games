"""The title film: the hill at night, its face, its eye, and the name."""
from brush import *
import sprites as S
# ---------------------------------------------------------------- the sleeper as a line of hills: how high above the ground at x (its head to the left; 0 to 520 units long)
LINE = [(-60, 4), (-30, 8), (-12, 16), (0, 30), (10, 41), (22, 48), (34, 51), (46, 50), (56, 46), (62, 42), (67, 39), (72, 40), (78, 47), (84, 56), (89, 61), (94, 63), (98, 61.5), (101, 56), (103, 47), (107, 43), (111, 44), (115, 48), (119, 47), (121.5, 42), (124, 45), (129, 46), (133, 41), (137, 36), (142, 38), (149, 45), (157, 46), (164, 38), (170, 26), (180, 17), (194, 19), (212, 40), (236, 58), (262, 60), (290, 50), (318, 44), (344, 46), (368, 34), (392, 30), (412, 42), (428, 44), (446, 30), (470, 18), (488, 26), (497, 38), (505, 36), (514, 14), (530, 4), (600, 0)]
LX, LY = (np.array(q, float) for q in zip(*LINE)); _d = np.gradient(LY, LX)
def body(x, breath=0.):
    """forehead, nose, lips, chin, beard, chest, belly, knees, toes: a smooth line through LINE"""
    x = np.asarray(x, float); i = np.clip(np.searchsorted(LX, x) - 1, 0, len(LX) - 2); h = LX[i + 1] - LX[i]; t = np.clip((x - LX[i]) / h, 0, 1); y0, y1, d0, d1 = LY[i], LY[i + 1], _d[i] * h, _d[i + 1] * h
    return y0 + t * (d0 + t * (3 * (y1 - y0) - 2 * d0 - d1 + t * (2 * (y0 - y1) + d0 + d1))) + breath * np.clip(1 - ((x - 250) / 70) ** 2, 0, 1)
def roll(x, k, a=1.): return a * (6 * np.sin(x * .021 + k) + 4 * np.sin(x * .053 + k * 2.3) + 2 * np.sin(x * .13 + k * 5))
def valley(f, cam, lit=1., breath=0., wake=0.):
    """the vale by night, cam units along"""
    I = new(B); stars(I, f, 3, 70, 34, cam * .06); mx = 214 - cam * .1; moon(I, mx, 30, 15); g = np.hypot(X - mx, (V - 30)); I[(g > 17) & (g < 24) & (TX < .2)] = G
    x = X[0] + cam * .45; top = 132 - body(x - 40, breath) - roll(x, 1., .25); m = V > top[None]; sl = np.gradient(top)[None]                                             # the hill: moonlight on what faces the moon
    s = .34 - np.clip(sl * .0, -1, 1) + .55 * np.exp(-(V - top[None]) / 7.) * (sl > -.6) + .30 * (noise(9, 6, 5, cam * .45) - .5); shade(I, m, s, (B, G, Y), .7, tex(-round(cam * .45 / 2)))
    r = random.Random(11)
    for k in range(120):                                                                 # the wood that is its hair, and its beard
        wx = r.choice((r.uniform(10, 62), r.uniform(20, 66), r.uniform(192, 222))); q = (wx - cam * .45) / 2; j = int(np.clip(q, 0, W - 1))
        if -3 < q < W + 3: tree(I, int(q), int((132 - body(np.array([wx - 40.]))[0]) / 3 + 1 + r.random() * 5), r.randint(3, 5), B, B, G)
    for k, (par, y0, a, c) in enumerate(((.75, 146, .9, (G, B)), (1.15, 160, .8, (B, G)))):
        x = X[0] + cam * par; top = y0 - roll(x, 2. + k * 1.7, a); m = V > top[None]; d = V - top[None]
        shade(I, m, .15 + .5 * np.exp(-d / 9) + .22 * (noise(12, 7, 8 + k, cam * par) - .5) + (.12 if k == 0 else 0), (B, G, Y) if k == 0 else (B, G), .8, tex(-round(cam * par / 2)))
        r = random.Random(5 + k)
        for i in range(26 if k == 0 else 12):
            wx = r.uniform(0, 520); q = (wx - cam * par) / 2; ty = int((y0 - roll(np.array([wx]), 2. + k * 1.7, a)[0]) / 3) + 1
            if -8 < q < W + 8: tree(I, int(q), ty + k, r.randint(4, 7) + k * 5, G if k == 0 else B, B, Y if k == 0 else G)
        if k == 0:
            for i, wx in enumerate((92, 126, 150, 262, 300)):
                q = (wx - cam * par) / 2; ty = int((y0 - roll(np.array([float(wx)]), 2., a)[0]) / 3) + 3
                if -8 < q < W + 8: house(I, int(q), ty, (lit * 5 > i))
    return I
def vale(f, n):
    I, c, _ = plate('Vale', f); say(I, 'EVERYBODY CALLS IT A HILL.', f - 40); return I, c
# ---------------------------------------------------------------- its face, from the side and near
# ---------------------------------------------------------------- its face, from the side and near
def face(f, cam, twitch=0., puff=True):
    """from the side: z units to one of LINE's"""
    I = new(B); stars(I, f, 9, 60, 30, cam * .1); z = 1.95; x = (X[0] + cam) / z; ox = 1.5 * math.sin(f * 1.6) * twitch; base = 158 + ox; top = base - body(x) * z; m = V > top[None]; d = V - top[None]; sl = np.gradient(top)[None] / 2; at = lambda q, h: (q * z - cam, base - h * z)
    s = .46 + .42 * np.exp(-d / 7) + .34 * np.clip(sl, -.9, .9) * np.exp(-d / 26) + .26 * (noise(30, 16, 21, cam) - .5) + .14 * (noise(7, 5, 22, cam) - .5) - .0045 * d
    for q, h, r, k in ((104, 40, 13, -.34), (70, 32, 15, -.22), (137, 32, 11, -.2), (128, 28, 16, .12), (88, 24, 20, .12), (40, 26, 26, .1)): x0, y0 = at(q, h); s = s + k * np.exp(-((X - x0) ** 2 + (V - y0) ** 2 * 1.3) / (r * z * .62) ** 2)
    shade(I, m, s, (B, G, G, Y), .8, tex(-round(cam / 2)))
    ex, ey = at(66, 27); u = (X - ex) / 19; k = (abs(u) < 1.) & (V < ey + 8 * (1 - u * u)) & (V > ey - 11 * (1 - u * u)); shade(I, k, .95 - .5 * (V - ey + 11) / 19 - .2 * u, (B, G, Y), .7); I[(abs(V - ey - 8 * (1 - u * u)) < 2.) & (abs(u) < 1.06)] = B; I[(abs(V - ey + 12 * (1 - u * u * .8)) < 1.4) & (abs(u) < 1.15)] = B       # the eye, shut
    for i in range(-3, 4): I[cap(ex + i * 5.6, ey + 8 * (1 - (i / 3.5) ** 2), ex + i * 7.4, ey + 17 * (1 - (i / 5) ** 2), 1.3, .9)[0]] = B
    nx, ny = at(98, 42); I[disc(nx, ny, 5.5, 3.6)] = B; I[cap(*at(90, 44), *at(94, 35), 1.4, 1.2)[0]] = B; I[cap(*at(94, 35), *at(101, 36), 1.2, 1.)[0]] = B                              # nostril, and the wing of the nose
    a, b = at(121.5, 42), at(107, 31); I[cap(*a, a[0] - 11, a[1] + 5, 1.6)[0]] = B; I[cap(a[0] - 11, a[1] + 5, a[0] - 21, a[1] + 4, 1.6, 1.)[0]] = B
    r = random.Random(4)
    for i in range(230):                                                                 # hair, brow, beard, all of it wood
        wx, dp, h = r.choice(((r.uniform(-30, 26), 1.6, 8), (r.uniform(-30, 20), 2.2, 9), (r.uniform(148, 196), 1.5, 8), (r.uniform(140, 190), 2., 9), (r.uniform(47, 60), .22, 5))); q = (wx * z - cam) / 2; e = r.random() ** 1.3
        if -9 < q < W + 9: t = float(base - body(np.array([wx]))[0] * z); tree(I, int(q), int(t / 3 + e * 16 * dp) + 2, r.randint(h - 3, h), G if i % 3 else B, B, Y if i % 4 == 0 else G)
    if puff:
        for i in range(3):                                                               # its breath
            a = ((f + i * 23) % 69) / 69; px, py = at(110, 52); k = disc(px + 26 * a, py - 52 * a, 4 + 13 * a, 3 + 9 * a); I[k & (TX < .62 - .6 * a) & ~m] = Y
    return I
def near(f, n):
    I, c, a = plate('Near', f); up = f - 80; x, y = int(round(a[0][0] + max(0, up) * 1.6)), int(round(a[0][1] - max(0, up) * .87))                     # a bird sits on its nose, till it moves
    art(I, ('.YY.', 'YYYY', '.YY.', '.Y..') if up < 0 else (('Y...Y', '.YYY.', '..Y..') if up // 3 % 2 else ('.....', 'YYYYY', 'Y.Y.Y')), x - 1, y - 3, dict(Y=Y)); say(I, 'NOBODY EVER ASKED THE HILL.', f - 26); return I, c
# ---------------------------------------------------------------- the eye.  Buff, cyan, magenta, orange
def eye(f, n): I, c, _ = plate('Eye', f); return I, c
# ---------------------------------------------------------------- the name
LF = dict(T="11111 11111 01110 01110 01110 01110 01110", O="01110 11111 11011 11011 11011 11111 01110", R="11110 11111 11011 11110 11100 11110 11011", W="1100011 1100011 1101011 1101011 1111111 1110111 0100010", A="01110 11111 11011 11111 11111 11011 11011", K="11011 11011 11110 11100 11110 11011 11011", E="11111 11111 11000 11110 11000 11111 11111")
def letters():
    """-> for each letter its mask of 21 rows, and where it begins"""
    o = []; x = 3
    for ch in 'TORWAKE':
        r = LF[ch].split(); m = np.array([[int(c) for c in q] for q in r], bool); m = np.repeat(np.repeat(m, 3, 0), 3, 1); p = np.pad(m, 1); c = p.copy()
        a, b, l, r_ = np.roll(p, 1, 0), np.roll(p, -1, 0), np.roll(p, 1, 1), np.roll(p, -1, 1); c &= ~((~a & ~l) | (~a & ~r_) | (~b & ~l) | (~b & ~r_))                     # the corners off
        o.append((x, c[1:-1, 1:-1])); x += m.shape[1] + 2
    return o
LET = letters(); GRAIN = np.random.RandomState(8).rand(64, 128)
def name(I, f, y0=6, k=(G, R, B, Y), drop=True, shine=None):
    """the name in stone, letter after letter from above; k: light, middle, dark, what runs over it"""
    M = np.zeros((H, W), bool); D = np.zeros((H, W), bool); land = []
    for i, (x, m) in enumerate(LET):
        t = f - i * 4; y = y0 if not drop or t >= 7 else y0 - int(34 * (1 - (t / 7) ** 2)); y += 1 if drop and t in (8, 9) else 0
        if t < 0: continue
        for r in range(m.shape[0]):
            if 0 <= y + r < H: M[y + r, x:x + m.shape[1]] |= m[r]
    for d in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (2, 2), (-1, 0), (0, -1), (-1, 1), (1, -1), (0, 2)): D |= np.roll(M, (d[1], d[0]), (0, 1))
    D[:2] &= True; I[D] = k[2]; yy = np.arange(H)[:, None] - y0; s = 1 - yy / 21. + .5 * (GRAIN - .5); up = M & ~np.roll(M, 1, 0); lf = M & ~np.roll(M, 1, 1); lo = M & ~np.roll(M, -1, 0); shade(I, M, s, (k[1], k[1], k[0], k[0]), .5); I[up | lf] = k[0]; I[lo & (TX < .6)] = k[2]
    if shine is not None: q = np.arange(W)[None] + (np.arange(H)[:, None]) * .8 - shine; I[M & (q > 0) & (q < 7)] = k[3]
    return M
HERO = ('....RRRRR...', '...RRRRRRR..', '...RRRRRRRR.', '...RYYBYBR..', '....YYYYY...', '....RRRR....', '...RRRRRR...', '..RRRRRRRY..', '..RYRRRRYY..', '...YRRRR....', '....BBBB....', '....B..B....', '....B..BB...', '...BB...BB..')
def person(I, x, y, f, s=1):
    """Wren on a rise, spade on the shoulder, the scarf in the wind; x, y: the feet, in dots"""
    for i in range(12): w = math.sin(f * .22 - i * .5) * (i * .22); dot(I, x - 3 - i, y - 9 + w - i * .15, R); i < 9 and dot(I, x - 3 - i, y - 8 + w - i * .15, R)
    for i in range(17): dot(I, x + 6 - i * .62, y - 3 - i, B); dot(I, x + 7 - i * .62, y - 3 - i, Y)
    art(I, ('BBBB.', 'BGGGB', 'BGYGB', '.BGB.'), x - 7, y - 23, dict(B=B, G=G, Y=Y)); art(I, HERO, x - 5, y - 13, dict(R=R, Y=Y, B=B))
def dawn(f, n, words=True):
    """the sun comes up behind the hill, and the hill has an eye open.  Above row 36 the one set of colours, below it the other"""
    I, c, _ = plate('Dawn', f)
    top = 172 - 34 * np.exp(-((X[0] - 34) / 44) ** 2); m = V > top[None]; shade(I, m, .62 * np.exp(-(V - top[None]) / 7) + .1, (B, G, Y), .8, None); person(I, 16, int(172 - 34) // 3 + 1, f)
    q = f - 34
    if q >= 0: name(I, q, 6, (G, R, B, Y), True, (q - 44) * 4 % 420 if q > 44 else None)
    if words and f > 96 and f // 12 % 2 == 0:
        I[56:63, 74:118] = B
        for i, ch in enumerate('PRESS FIRE'):
            for j, d_ in enumerate(F[ch]):
                for z in range(3):
                    if int(d_) >> (2 - z) & 1: dot(I, 77 + 4 * i + z, 57 + j, Y)
    return I, c
def loading():
    """the pictures while the game loads (src/boot.asm), in buff, cyan, magenta and orange: an eye asleep, and how it opens -> four times 2048 bytes"""
    o = []
    for f in range(4):
        I, c, _ = plate('Load', f); assert c.all(); name(I, 99, 3, (G, R, B, Y), False); say(I, 'LOADING ...', 99, G, B, Y); I = I.astype(np.uint8); o.append((I[:, 0::4] << 6 | I[:, 1::4] << 4 | I[:, 2::4] << 2 | I[:, 3::4]).tobytes())
    return o
SHOTS = [(vale, 175), (near, 125), (eye, 75), (dawn, 275)]
