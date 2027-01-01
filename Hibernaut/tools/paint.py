"""Paints the Stacks: 1024 x 384 dots, cold and warm, each with its cracked wall whole and broken.   py tools/paint.py -> build/land.npz, build/land_cold.png ...
Everything starts from the cells (4 x 4 dots): what is solid and what is painted come from the same map, so a floor always looks like one.
Colours 0 to 3: warm green yellow blue red, cold buff cyan magenta orange.  In the cold, 3 (orange) is kept for what is warm: nothing painted here may use it."""
import numpy as np, math, os
from PIL import Image, ImageDraw
W, H = 1024, 384; CW, CH = W // 4, H // 4
AIR, ROCK, LEDGE, VINE, WATER, HARM, ICE, CRACK = range(8)
PAL = [np.array([[191, 200, 173], [65, 175, 113], [200, 78, 240], [212, 127, 0]], np.uint8), np.array([[48, 210, 0], [193, 229, 0], [76, 58, 180], [154, 50, 54]], np.uint8)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CHK = (yy + xx) % 2 == 0; QTR = (yy % 2 == 0) & ((xx + (yy % 4)) % 4 == 0); EIG = (yy % 4 == 0) & ((xx + (yy % 8)) % 8 == 0)
def noise(sx, sy, seed):
    r = np.random.RandomState(seed); g = r.rand(int(H / sy) + 3, int(W / sx) + 3); x, y = xx / sx, yy / sy; i, j = x.astype(int), y.astype(int); f, e = x - i, y - j; f, e = f * f * (3 - 2 * f), e * e * (3 - 2 * e)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - e) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * e - .5

# ---------------------------------------------------------------- the map, in cells: x0, y0, x1, y1 (the last ones not included)
ROOMS = [(5, 8, 30, 19), (30, 13, 34, 19), (34, 5, 100, 22), (78, 22, 84, 25), (84, 3, 98, 8), (100, 3, 176, 32), (176, 8, 232, 32), (160, 32, 171, 42), (156, 40, 175, 94), (175, 46, 236, 58),
         (100, 76, 156, 86), (84, 78, 100, 94), (178, 64, 240, 86), (74, 88, 84, 94), (8, 44, 74, 94), (30, 28, 94, 46), (14, 19, 20, 46)]
SOLIDS = [(84, 8, 98, 11), (100, 26, 106, 32), (106, 29, 112, 32), (171, 58, 175, 60), (40, 46, 96, 50), (8, 88, 26, 94), (60, 84, 74, 88), (24, 60, 35, 62), (44, 70, 58, 72), (8, 74, 20, 76), (62, 58, 74, 60)]
CRATES = [(44, 18, 50, 22), (54, 14, 62, 22), (66, 17, 74, 22), (92, 19, 97, 22), (122, 29, 126, 32), (190, 28, 198, 32), (186, 55, 192, 58), (204, 52, 212, 58), (216, 55, 221, 58), (104, 83, 109, 86), (190, 81, 197, 86), (52, 42, 60, 46), (60, 38, 68, 46), (78, 42, 86, 46), (32, 82, 44, 94), (12, 84, 18, 88)]
LEDGES = [(200, 77, 211), (214, 72, 222), (182, 74, 190), (182, 20, 192), (200, 16, 212), (70, 36, 78)]
WALL = (175, 80, 178, 86)
START = (22, 19); HEARTH = (229, 86); CRADLES = [(9, 19), (150, 86), (184, 86)]; TWO = (90, 94); MOTHER = (540, 72, 2.3)
CELLS = [(92, 8), (165, 94), (69, 58), (90, 46), (231, 58)]                                                # the heat cells
def cells(warm, broken):
    m = np.full((CH, CW), ROCK, np.uint8)
    def put(k, x0, y0, x1, y1): m[y0:y1, x0:x1] = k
    for r in ROOMS: put(AIR, *r)
    for r in SOLIDS + CRATES: put(ROCK, *r)
    for x in range(100, 132):                                                          # the low way up from where Two lies: three cells high, too low to stand in
        f = 94 if x < 118 else 94 - (x - 116) // 2; put(AIR, x, f - 3, x + 1, f)
    for x0, y, x1 in LEDGES: put(LEDGE, x0, y, x1, y + 1)
    put(HARM, 78, 24, 84, 25)
    put(AIR if broken else CRACK, *WALL)
    liquid = WATER if warm else ICE
    for x0, y0, x1, y1 in [(156, 86, 175, 94), (74, 88, 84, 94), (8, 88, 74, 94)]: q = m[y0:y1, x0:x1]; q[q == AIR] = liquid
    if warm:
        for x0, y0, x1, y1 in [(84, 88, 100, 94), (100, 88, 128, 94)]: q = m[y0:y1, x0:x1]; q[q == AIR] = WATER
        for x0, y0, x1, y1 in [(160, 29, 163, 88), (16, 17, 19, 74), (29, 30, 32, 60), (36, 56, 39, 82), (58, 60, 61, 84), (237, 66, 240, 84), (96, 80, 98, 90)]: q = m[y0:y1, x0:x1]; q[(q == AIR) | (q == WATER)] = VINE
    else:
        put(ICE, 171, 3, 176, 32); put(ICE, 14, 19, 20, 23); put(ICE, 77, 12, 82, 14)
    return m

# ---------------------------------------------------------------- the thing in the ice (as in concept/mock.py), on a sheet of any size
def beast(w, h, cx, cy, k, jaw=0., wave=0.):
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); P = lambda a, d=0.: [(cx + x * k, cy + (y + d * (12 - x) / 30) * k) for x, y in a]
    def poly(p): i = Image.new('1', (w, h)); ImageDraw.Draw(i).polygon([(int(a), int(b)) for a, b in p], fill=1); return np.array(i)
    def ell(x, y, a, b): return ((X - x) / a) ** 2 + ((Y - y) / b) ** 2 < 1
    def seg(ax, ay, bx, by): px, py, qx, qy = X - ax, (Y - ay) * 1.5, bx - ax, (by - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); return np.hypot(px - t * qx, py - t * qy)
    skull = poly(P([(-26, 2), (-20, -5), (-8, -10), (4, -10), (11, -5), (12, 3), (4, 5), (-10, 4)], -jaw * .5)); low = poly(P([(-23, 11), (-10, 9), (4, 6), (11, 4), (8, 11), (-4, 14), (-18, 14)], jaw))
    sp = P([(8, -2), (18, -9 + wave), (27, -7 - wave), (30, 2 + wave), (25, 10 - wave), (17, 13)]); coil = np.minimum.reduce([seg(*a, *b) for a, b in zip(sp, sp[1:])]) < 5.2 * k; teeth = np.zeros((h, w), bool)
    for i in range(6): teeth |= poly(P([(-23 + i * 4, 2.5), (-20 + i * 4, 3), (-21.5 + i * 4, 7)], -jaw * .5)) | poly(P([(-20 + i * 4, 10.5), (-17 + i * 4, 10), (-18.5 + i * 4, 6.8)], jaw))
    ribs = coil & (np.floor(np.arctan2(Y - cy - k, X - cx - 18 * k) * 5 + wave * .4) % 2 == 0); ey = cy - 4 * k - jaw * .27 * k
    return dict(body=skull | low | coil, teeth=teeth, eye=ell(cx - 4 * k, ey, 3.4 * k, 2.3 * k), ribs=ribs, head=skull | low, at=(cx - 4 * k, ey), ell=ell, throat=poly(P([(-16, 5), (6, 4), (6, 7), (-14, 10)], jaw * .25)) & ~low & ~skull)
def edge(m): p = np.pad(m, 1, mode='edge'); return m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
def grow(m): p = np.pad(m, 1); return m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
def dots(m): return np.kron(m, np.ones((4, 4), bool)).astype(bool)
def box(x0, y0, x1, y1): return slice(y0 * 4, y1 * 4), slice(x0 * 4, x1 * 4)
DIG = {'0': '75557', '1': '26227', '2': '71747', '3': '71717', '4': '55711', '5': '74717', '6': '74757', '7': '71122', '8': '75757', '9': '75717'}
def paint(warm, broken):
    c = cells(warm, broken); v = np.zeros((H, W), np.uint8); solid = dots(np.isin(c, (ROCK, CRACK))); r = np.random.RandomState(12)
    n1, n2, n3, f, f2 = noise(16, 10, 3), noise(9, 6, 5), noise(30, 18, 9), noise(3, 2, 6), noise(5, 4, 11)
    # behind everything: the racks of the hold, far away
    rack = ((xx % 88) < 7) | ((yy % 60) < 4); brace = np.abs((xx % 88) * 60 / 88 - (yy % 60)) < 1.2; rib = rack & (((xx % 88) == 0) | ((xx % 88) == 6) | ((yy % 60 == 0) & ((xx % 88) >= 7)) | ((yy % 60 == 3) & ((xx % 88) >= 7)))
    if warm:
        v[:] = 2; v[(n1 > .1) & QTR] = 0; v[rack & EIG] = 0; v[rib & CHK & (n3 > -.15)] = 0; v[(n3 > .16) & QTR] = 0; v[(n3 > .22) & (f > .4)] = 0
    else: v[(n1 > .05) & QTR] = 1; v[rack & QTR] = 1; v[rib & (n3 > -.2)] = 1; v[brace & (n3 > 0) & CHK] = 1
    # the great window: stars, and a world that ought not to be there
    sl = box(196, 47, 224, 55); a = v[sl]; h, w = a.shape; Y, X = np.mgrid[0:h, 0:w]; a[:] = 2; a[np.random.RandomState(4).rand(h, w) > .985] = 1 if warm else 0; q = ((X - 70) / 26) ** 2 + ((Y - 22) / 17) ** 2; a[q < 1] = 0 if warm else 1; a[(q < 1) & (((X - 60) / 26) ** 2 + ((Y - 17) / 17) ** 2 > 1) & ((X + Y) % 2 == 0)] = 2; a[(q < 1) & (f2[:h, :w] > .1)] = 1 if warm else 0
    a[:, ::28] = a[:, 1::28] = a[:2] = a[-2:] = 1 if warm else 1; a[:, 2::28] = 2
    # Old Mother, or where she was
    sl = (slice(14, 128), slice(448, 640)); a = v[sl]; h, w = a.shape; g = tuple(q[sl] for q in (CHK, QTR, noise(5, 14, 8), noise(4, 3, 4), xx, yy, n2)); B = beast(w, h, MOTHER[0] - 448, MOTHER[1] - 14, MOTHER[2]); e = 8 + (g[6] * 20)
    slab = (g[4] - 448 > 6 + g[6][:1] * 30) & (g[4] < 632 + g[6] * 16) & (g[5] > 20 + g[6] * 12)
    if not warm:
        a[slab] = 1; a[slab & (g[2] > .2) & g[0]] = 0; b, hd = B['body'], B['head']; a[slab & grow(b)] = 1; a[b & g[0]] = 2; a[hd] = 2; a[B['ribs']] = 2; a[hd & (g[3] > .25)] = 1; a[B['teeth']] = 0; a[B['eye']] = 0; a[edge(B['eye'])] = 2; a[edge(b) & ~hd] = 2
        a[slab & (np.abs((g[4] * .8 + g[5] * 1.4) % 57 - 20) < .8)] = 0; a[edge(slab)] = 0
    else:
        hole = grow(grow(B['body'])) | (np.abs(g[4] - 448 - 95) < 60 + g[6] * 30) & (np.abs(g[5] - 74) < 36 + g[2] * 16); a[hole] = 2; a[hole & g[1]] = 3; a[edge(hole)] = 3; a[edge(slab) & (g[2] > .1)] = 0
        for i in range(7): x = 14 + i * 26 + r.randint(-6, 6); d = np.abs((g[4] - 448 - x) - (g[5] - 128) * (.5 if i % 2 else -.4)); a[(d < 1.4) & (g[5] > 128 - r.randint(20, 60)) & hole] = 3
        for i in range(26): x, y = r.randint(4, w - 10), 113 - r.randint(0, 9); a[y:y + 2 + i % 3, x:x + 2 + i % 4] = i % 2
    # rock: ragged at the sides and below, straight on top
    top = solid & ~np.vstack([np.ones((1, W), bool), solid[:-1]]); under = lambda d: np.vstack([np.zeros((d, W), bool), top[:-d]]) & solid; bot = solid & ~np.vstack([solid[1:], np.ones((1, W), bool)]); lef = solid & ~np.hstack([np.ones((H, 1), bool), solid[:, :-1]]); rig = solid & ~np.hstack([solid[:, 1:], np.ones((H, 1), bool)])
    v[solid] = 2; v[solid & ((n2 > .1) | bool(warm)) & CHK] = 0 if warm else 1; v[solid & (f > .36)] = 0 if warm else 1; v[solid & (n2 > .14) & bool(warm)] = 0; v[solid & (n2 > .14) & (f < -.3)] = 2; v[solid & (noise(40, 26, 21) > .2) & EIG & (not warm)] = 1
    v[(lef | rig | bot) & (f2 > -.1)] = 0 if warm else 1
    for q in CRATES:
        a = v[box(*q)]; h, w = a.shape; Y, X = np.mgrid[0:h, 0:w]; k = (q[0] * 7 + q[1]) % 3; body, dark = (0, 2) if warm else (1, 2)
        a[:] = dark; a[(X % 4 < 2) & (Y > 3) & (Y < h - 2)] = body; a[(Y == h // 2)] = dark; a[:, :2] = a[:, -2:] = body; a[-1:] = dark; a[3] = dark
        if w > 20 and h > 13: s = '%02d' % (q[0] % 90 + 7); a[5:12, 4:14] = dark; [a.__setitem__((6 + j, 5 + i * 4 + b_), 1 if warm else 0) for i, ch in enumerate(s) for j, z in enumerate(DIG[ch]) for b_ in range(3) if int(z) >> (2 - b_) & 1]
    v[top | under(1)] = 1 if warm else 0; v[under(1) & (f > .1) & bool(warm)] = 0; v[under(2)] = 2
    for x0, y, x1 in LEDGES: a = v[box(x0, y, x1, y + 1)]; a[:2] = 1 if warm else 0; a[1] = a[1] if not warm else 0; a[2:3] = 2; a[3, ::2] = 2; a[3:, ::16] = 2
    cr = dots(c == CRACK)
    if cr.any(): v[cr] = 2; v[cr & CHK & (f2 > 0)] = 0 if warm else 1; v[cr & (np.abs((xx + np.round(3 * np.sin(yy * .9)) * 1.3 + yy * .6) % 9 - 4) < .7)] = 1 if warm else 0; v[cr & (np.abs((yy + np.round(2 * np.sin(xx * .8))) % 11 - 5) < .6)] = 1 if warm else 0; v[edge(cr)] = 1
    if broken:
        for i in range(10): x, y = WALL[0] * 4 - 3 + r.randint(0, 16), WALL[3] * 4 - 1 - r.randint(0, 2); v[y - 1:y + 1, x:x + 2 + i % 2] = i % 3 % 2 if warm else 2
    ice = dots(c == ICE)
    if ice.any(): v[ice] = 1; v[ice & (noise(5, 12, 8) > .16) & CHK] = 0; v[ice & (np.abs((xx * .8 + yy * 1.4) % 41 - 20) < .8)] = 0; it = ice & ~np.vstack([np.ones((1, W), bool), ice[:-1]]); v[it] = 0; v[np.vstack([it[:1] & False, it[:-1]])] = 0; v[edge(ice) & ~it] = 2
    hm = c == HARM
    for y, x in zip(*np.nonzero(hm)):
        a = v[y * 4 - 2:y * 4 + 4, x * 4:x * 4 + 4]
        for j in range(6): w = 1 + (j > 2); a[j, 2 - (w > 1):2 + 1] = 3 if warm else 1; a[j, min(3, 2 + 1)] = 2
    wt = dots(c == WATER)
    if wt.any(): v[wt] = 2; v[wt & (yy % 5 == 1) & (noise(8, 1.3, 9) > .12)] = 0; s = wt & ~np.vstack([np.ones((1, W), bool), dots(np.isin(c, (WATER, VINE, ROCK)))[:-1]]); v[s] = 1
    if warm:                                                                            # vines: the ones to climb are thick, the others only hang
        for y, x in zip(*np.nonzero((c == VINE) & ~np.hstack([np.zeros((CH, 1), bool), (c == VINE)[:, :-1]]))):
            for j in range(y * 4, y * 4 + 4):
                for k in (2, 6, 10): d = x * 4 + k + int(round(1.4 * math.sin(j * .42 + k + x))); v[j, d] = 0; v[j, d + 1] = 0; v[j, d + (2 if j % 6 < 3 else -1)] = 1 if j % 3 == 0 else 0
                if j % 8 == 3: v[j, x * 4 + 3:x * 4 + 10] = 1
        empty = c == AIR
        for x in range(2, CW - 2):
            for y in range(1, CH - 4):
                if empty[y, x] and c[y - 1, x] == ROCK and r.rand() < .3:
                    l = r.randint(4, 26); X = x * 4 + r.randint(0, 3)
                    for j in range(l):
                        if not empty[(y * 4 + j) // 4, X // 4] or X > 640 and False: break
                        d = X + int(round(math.sin(j * .5 + x))); v[y * 4 + j, d] = 0; 
                        if j % 4 == 0: v[y * 4 + j, d + (1 if j % 8 else -1)] = 1 if j % 3 == 0 else 0
                if empty[y, x] and c[y + 1, x] == ROCK and r.rand() < .34:              # grass, and now and then a flower
                    X = x * 4; b = y * 4 + 3; h = r.randint(2, 5)
                    for i in range(4): v[b - r.randint(0, h):b + 1, X + i] = 0
                    if r.rand() < .25: v[b - h - 3:b - h, X + 1:X + 3] = 1; v[b - h:b + 1, X + 1] = 0
    else:
        for x in range(2, CW - 2):
            for y in range(1, CH - 3):
                if c[y, x] == AIR and c[y - 1, x] == ROCK and r.rand() < .34:
                    l = r.randint(3, 11); X = x * 4
                    for j in range(l):
                        w = max(1, int(3 * (1 - j / l) + .7)); v[y * 4 + j, X:X + w] = 1; v[y * 4 + j, X] = 0
    x, y = HEARTH[0] * 4, HEARTH[1] * 4                                                 # the hearth: an iron bowl on a stand under a hood
    for j in range(22):
        w = 11 if j < 3 else 4 if j < 9 else 8 + (j - 9) // 2; v[y - 1 - j, x - w:x + w] = 2; v[y - 1 - j, x - w:x - w + 2] = v[y - 1 - j, x + w - 2:x + w] = 1 if warm else 1
    v[y - 22, x - 14:x + 14] = 1 if warm else 1; v[y - 21, x - 14:x + 14] = 2; v[y - 60:y - 40, x - 1:x + 1] = 1
    for j in range(8): v[y - 40 - 8 + j, x - 5 - 2 * j:x + 5 + 2 * j] = 2; v[y - 48 + j, [x - 5 - 2 * j, x + 4 + 2 * j]] = 1
    for i, (cx, cy) in enumerate(CRADLES):                                              # a cradle: a round bed, open to the front
        X, Y = cx * 4, cy * 4; q = ((xx - X) / 10) ** 2 + ((yy - Y + 7) / 7.5) ** 2; m = (q < 1) & (yy < Y); v[m] = 1; v[(q < .55) & (yy < Y)] = 2; v[(q < .55) & (yy > Y - 5) & (yy < Y) & CHK] = 0; v[Y - 1, X - 11:X + 11] = 0 if not warm else 1
    X, Y = TWO[0] * 4, TWO[1] * 4                                                       # where Two lies: ice, and in it somebody curled up
    if not warm: q = ((xx - X) / 17) ** 2 + ((yy - Y + 6) / 17) ** 2; m = (q < 1) & (yy < Y); v[m] = 1; v[m & CHK & (f2 > .05)] = 0; v[edge(m) & (yy < Y - 1)] = 0; m = ((xx - X) / 7) ** 2 + ((yy - Y + 7) / 5) ** 2 < 1; v[m] = 0; v[edge(m)] = 2; v[Y - 9:Y - 6, X + 1:X + 5] = 2; v[Y - 5:Y - 4, X - 4:X + 3] = 2
    if not warm: assert not (v == 3).any(), 'orange is for what is warm'
    return v, c
def picture(v, warm): return Image.fromarray(PAL[warm][v]).resize((W * 2, H * 3), 0)
def film():
    """Old Mother wakes: 128 x 56 dots, warm colours"""
    out = []; N = 118; s = lambda t, a, b: min(1, max(0, (t - a) / (b - a))) ** 2 * (3 - 2 * min(1, max(0, (t - a) / (b - a)))); Y, X = np.mgrid[0:56, 0:128]; ch = (X + Y) % 2 == 0; qt = (Y % 2 == 0) & ((X + Y % 4) % 4 == 0); r = np.random.RandomState(3); st = r.rand(56, 128)
    for t in range(N):
        k = 1.5 + .75 * s(t, 40, 80); op = 6 * s(t, 58, 78) - 3.5 * s(t, 104, 112) + (math.sin(t * 1.9) * .5 if 70 < t < 104 else 0); sh = int(2 * math.sin(t * 2.3)) if 68 < t < 104 else 0; b = beast(128, 56, 76 + sh, 27 + 3 * s(t, 40, 80) - 2 * math.sin(t * .1), k, op, math.sin(t * .22) * 1.2)
        v = np.full((56, 128), 2, np.uint8); v[qt & (st > .6 - .3 * s(t, 30, 60))] = 0; lit = s(t, 24, 52); hd = b['head']; bd = b['body']; v[grow(bd)] = 2
        if lit > .1: v[bd & ch] = 0; v[b['ribs']] = 0
        if lit > .5: v[b['ribs'] & edge(b['ribs'])] = 1; v[hd] = 0; v[hd & (Y < b['at'][1]) & (lit > .9)] = 1; v[hd & (Y < b['at'][1] + 5) & ch] = 1
        v[edge(hd)] = 2 if lit > .5 else 0; v[b['throat'] & (op > 1)] = 3
        if lit > .1: v[b['teeth']] = 1
        o = s(t, 4, 20) * (.15 if 26 < t < 29 else 1); ex, ey = b['at']; lid = b['ell'](ex, ey, 3.4 * k, max(.3, 2.3 * k * o)); v[grow(b['eye'])] = 2; v[lid] = 3; v[b['ell'](ex - 1.2 * k + .8 * k * s(t, 30, 38), ey, 1 * k, max(.2, 1.4 * k * o))] = 1
        if op > 4:
            for i in range(7): a = 2.6 + i * .18; d = 40 + (t * 7 + i * 23) % 50; x, y = int(ex + 8 + math.cos(a) * d), int(34 - math.sin(a) * d * .5 + 6); v[max(0, y):max(0, y + 1), max(0, x - 5):max(0, x)] = 1
        if t > N - 8: v[:] = np.where(((X * 7 + Y * 13) % 8) < t - (N - 8), 2, v)
        out.append(v)
    return np.array(out)
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); V = [[list(paint(w, b)) for b in (0, 1)] for w in (0, 1)]; f = film()
    for w in (0, 1): n = V[w][0][0].copy(); b = box(WALL[0] - 1, WALL[1] - 1, WALL[2] + 1, WALL[3] + 1); n[b] = V[w][1][0][b]; V[w][1][0] = n      # only the wall itself may differ
    np.savez('build/land.npz', img=np.array([[q[0] for q in p] for p in V]), cell=np.array([[q[1] for q in p] for p in V]), film=f)
    picture(V[0][0][0], 0).save('build/land_cold.png'); picture(V[1][0][0], 1).save('build/land_warm.png'); s = Image.new('RGB', (4 * 262, 3 * 172))
    for i in range(12): s.paste(Image.fromarray(PAL[1][f[min(len(f) - 1, i * 10)]]).resize((256, 168), 0), (i % 4 * 262, i // 4 * 172))
    s.save('build/film.png'); print('painted', V[0][0][0].shape, len(f), 'pictures')
