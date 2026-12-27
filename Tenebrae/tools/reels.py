"""The films that tell the story: before the title, how it began, the last candle, and the three ways it can end.  128 x 56 dots, 25 pictures a second, words and all.   py tools/reels.py [name ...] -> build/reels.npz, build/reel_NAME.png
A reel is a row of scenes: a function of the picture's number, how many pictures, what is said.  Words stand in the dark band below, where the game puts its own; the picture then has 35 rows.  (ov_tale.asm shows them.)"""
import numpy as np, math, os, sys, re
import organist as O, portrait as A, lord as L, sprites as S, outside as OUT, pages as G
from organist import W, H, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm
from portrait import poly, turner
X, Y = O.X.copy(), O.Y.copy(); PI2 = 2 * math.pi; BAND = 35; TURN = OUT.TURNC
exec(re.search(r"GL = .*?\.split\(\)\)\)", open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build.py'), encoding='utf8').read(), re.S).group(0))
REELS = [('hearse', None), ('prologue', 'prologue'), ('out', None), ('burn', 'crowned'), ('carry', 'prologue')]      # in ov_tale.asm's order, and the tune each begins with
ENDS = ['MORNING. NOBODY RANG FOR IT.|ILSE VARR SLEEPS.', 'THE CASTLE HAS A LORD AGAIN.|IT IS LISTENING FOR A BELL.', 'THE CASTLE IS GONE.|ILSE VARR IS NOT.']
THINGS = 56; SCORE = 'LEVEL     THINGS     OF %d    %%' % THINGS                       # ov_tale.asm puts her numbers in
class Pic(O.Pic):
    def __init__(s): s.v = np.full((H, W), DK, np.uint8); s.fx = s.shake = s.css = 0; s.song = None; s.weak = None; s.harm = []
class zoom:
    """everything drawn inside is this much larger, about cx, cy"""
    def __init__(s, k, cx, cy): s.k = k, cx, cy
    def __enter__(s):
        k, cx, cy = s.k
        for m in (O, A, L): m.X = (X - cx) / k + cx; m.Y = (Y - cy) / k + cy
    def __exit__(s, *a):
        for m in (O, A, L): m.X = X; m.Y = Y
def rnd(n, seed): return np.random.RandomState(seed).rand(n)
def write(v, s, x, y):
    for i, c in enumerate(s):
        for j, d in enumerate(F[c]):
            for k in (2, 1, 0):
                a, b = y + j, x + i * 4 + 2 - k
                if int(d) >> k & 1 and 0 <= a < H and 0 <= b < W: v[a, b] = LT
def say(v, text, t):
    v[BAND] = LT; v[BAND + 1:] = DK; n = max(0, int(t * 1.4))
    for i, l in enumerate(text.split('|')): assert len(l) <= 31, l; write(v, l[:max(0, n)], 4, 37 + 6 * i); n -= len(l)
def blit(v, a, x, y, k=1, only=None):
    """a drawing of sprites.py, its lower left at x, y"""
    h = len(a) * k
    for j, r in enumerate(a):
        for i, c in enumerate(r):
            if c == '.': continue
            y0, x0 = int(y) - h + j * k, int(x) + i * k; q = v[max(0, y0):max(0, y0 + k), max(0, x0):max(0, x0 + k)]; q[:] = S.KEYS[0][c] if only is None else only
def stars(v, t, rows=30, seed=3, n=34):
    for i, (a, b) in enumerate(rnd(2 * n, seed).reshape(-1, 2)):
        if (t + i * 7) % 60 > 3: v[int(b * rows), int(a * 128)] = LT if i % 4 == 0 else MD
def moon(v, x, y, r=7.):
    m = ell(x, y, r, r / 1.45); v[grow(m)] = DK; v[m] = LT; v[ell(x - r * .3, y - 1, r * .25, r * .16) | ell(x + r * .3, y + 1.4, r * .3, r * .2)] = MD
def flame(v, x, y, t, r=1.): L.flame(v, x, y, t, r)
def smoke(v, x, y, k):
    """k pictures after it went out"""
    for i in range(int(min(k, 16))):
        a = y - i * .9; b = x + math.sin(i * .5 + k * .16) * (i * .16)
        if 0 <= a < H and 0 <= b < W and k < 34 and (i + k) % 3 and (k < 18 or i > k - 18): v[int(a), int(b)] = MD
def glow(v, x, y, r, where=None):
    d = np.hypot(X - x, (Y - y) * 1.5); e = v == DK; e &= True if where is None else where; v[e & (d < r) & QT] = MD; v[e & (d < r * .55) & CH & (Y % 2 == 0)] = MD
# ---------------------------------------------------------------- before the title: fifteen candles, and fourteen go out
SPOT = [(64 + s * (7 - i) * 6.4, 27 + (7 - i) * 2.6) for i in range(7) for s in (-1, 1)] + [(64, 26)]      # in the order in which they go out
def logo(v, k):
    a = S.logo(); g = rnd(18 * 104, 9).reshape(18, 104)
    for j, r in enumerate(a):
        for i, c in enumerate(r):
            if c != '.' and g[j, i] < k: v[4 + j, 12 + i] = S.KEYS[0][c]
def hearse(t):
    """240: they go out from the lowest upwards, left and right by turns; the last one shows us the name, and then it is dark"""
    p = Pic(); v = p.v; out = [36 + i * 9 for i in range(14)] + [212]; n = sum(t < q for q in out); light = n / 15 if n > 1 else .42 * (n > 0)
    if light: glow(v, 64, 40 - (n == 1) * 10, 26 + 52 * light + (t // 2 % 3))
    for s in (-1, 1): v[seg(64, 32, 64 + s * 48, 51, 1.6)] = MD if n < 5 else LT
    v[rect(17, 50, 112, 51)] = MD; v[rect(63, 32, 66, 55)] = MD; v[rect(52, 54, 77, 56)] = MD
    for i, (x, y) in enumerate(SPOT):
        x = int(x); y = int(y) + 2; v[y:y + 5, x - 1:x + 1] = LT if t < out[i] or n > 4 else MD; v[y + 5, x - 2:x + 2] = MD
        if t < out[i]: flame(v, x - .5, y - .4, t + i * 5, .72 if i < 14 else .9)
        elif i < 14 or t > 212: smoke(v, x, y - 1, t - out[i])
        if t == out[i]: p.fx = 1
    logo(v, sm((t - 150) / 40))
    if t in (212,): p.fx = 9
    if 212 <= t < 220: p.shake = 1
    if t > 212: k = (t - 212) / 27; q = np.arange(H)[:, None] > 23; v[q & (RND < k)] = DK
    if t < 8: v[RND * 8 > t] = DK
    return p
# ---------------------------------------------------------------- how it began
FRONT = OUT.front(); SHAPE = OUT.BODY; LAMPS = [tuple(q) for q in np.argwhere(FRONT == HOT)]
def cliff(t, up=0, lamps=1., fall=None, sky=1):
    """the castle at night, over the sea; up = how far the view has risen"""
    v = np.full((H + 24, W), DK, np.uint8); f = FRONT.copy(); r = rnd(len(LAMPS), 5)
    for (y, x), q in zip(LAMPS, r):
        if q > lamps or (q * 97 + t) % 50 < 2: f[y, x] = MD
    b = SHAPE; v[14:14 + H][b] = f[b]; s = v[14:14 + H]; free = ~b
    if sky:
        z = np.full((H, W), DK, np.uint8); stars(z, t, 40); moon(z, 114, 8, 6); m = np.zeros((H + 24, W), bool); m[14:14 + H] = b; k = ~m[:H]; v[:H][k] = z[k]
    y = np.arange(H + 24)[:, None]; x = np.arange(W)[None]; w = 60 + np.sin(x * .3 + t * PI2 / 24) * .8; v[y > w] = MD; v[(y > w) & (y < w + 1.3)] = LT; v[(y > w + 3) & ((x + y * 3 + t // 3) % 8 < 3)] = DK
    a = int(round(24 - up)); return v[a:a + H]
def far(t):
    p = Pic(); p.v[:] = cliff(t, 24 * sm((t - 20) / 110), 1 - sm((t - 110) / 60) * .97); t == 100 and setattr(p, 'fx', 26); return p
def lights(t):
    """fifteen candles, and he who lit them"""
    p = Pic(); q = dict(L.IDLE, y=17, x=64, lit=0, look=[-1.6, 1.6, 0][min(2, t // 70)] if t < 200 else 0, eye=min(1., t / 20), wide=1.5 * (t > 150)); n = max(0, min(15, (t - 30) // 9)); 
    with zoom(.74, 64, 24): L.face(p, 64, 24, q, t)
    v = p.v
    v[31:] = DK
    for i in range(15):
        x = 8 + i * 8; v[29:36, x - 1:x + 1] = LT; v[29:36, x - 2] = DK; v[29:36, x + 1] = DK
        if i < n: flame(v, x - .5, 28.4, t + i * 3, .7); (t - 30) % 9 == 0 and i == n - 1 and setattr(p, 'fx', 1)
    t == 168 and setattr(p, 'fx', 21); return p
def tower(v):
    for x in (8, 118): v[:, x] = MD; v[:, x + 1] = MD
    v[(Y % 6 == 0) & ((X < 8) | (X > 119))] = MD; v[(X < 8) & ((X + Y // 6 * 4) % 8 == 0)] = MD; v[(X > 119) & ((X + Y // 6 * 4) % 8 == 0)] = MD
def ilse(p, x, y, k, t, **q):
    with zoom(k, x, y): A.lady(p, np.ones((H, W), bool), x, y, dict(A.IDLE, bell=0, **q), t)
def ringer(t):
    """she rang the bell: the rope runs through her hands"""
    p = Pic(); tower(p.v); a = math.sin(t * PI2 / 50); y = 15 + 2.4 * a; q = dict(look=.9 if t < 90 else -.7 * math.sin(t * .05), eye=1 if (t % 70) > 3 else 0, jaw=0)
    glow(p.v, 92, 14, 40); ilse(p, 50, y, 1.12, t, **q); v = p.v; r = 92; v[:, r:r + 2] = LT; v[(np.arange(H) + int(8 * a) + 60) % 4 == 0, r:r + 2] = MD; v[:, [r - 1, r + 2]] = DK
    for i in (0, 1): h = 16 + 7 * a + i * 7; m = ell(r + .5, h, 5, 3.4); p.solid(m, LT, CH & (X > r + 2)); s = seg(r - 5, h + 1, 64, 33 + 2 * a, 6); p.v[grow(s) & ~m & (X > 63)] = DK; p.v[s & ~m] = MD
    t % 50 == 12 and setattr(p, 'fx', 14); return p
def bed(t):
    """the lid goes down; the candle beside it stays"""
    p = Pic(); v = p.v; glow(v, 104, 14, 44 + t // 3 % 2); v[33] = MD; v[34, ::2] = MD
    m = poly([(16, 20), (88, 20), (84, 33), (20, 33)]); p.solid(m, MD, QT); v[21, 17:88] = LT; ly = 13 * (1 - sm((t - 40) / 36))
    if ly > 1:                                                                              # she lies there
        v[(ell(74, 18, 6.4, 3.6)) & (Y < 21)] = HOT; v[ell(69, 17.4, 3.4, 2.4) & (Y < 21)] = LT; v[seg(64, 19.4, 28, 19.4, 3.4) & (Y < 21)] = MD; v[ell(54, 17.6, 3.6, 1.5)] = LT; v[17, 70] = DK
    k = poly([(13, 18 - ly), (91, 18 - ly * 1.1), (90, 20.4 - ly * 1.1), (14, 20.4 - ly)]); p.solid(k, LT, CH & (Y > 19 - ly)); t == 76 and (setattr(p, 'fx', 9)); p.shake = 76 <= t < 80
    h = 1 - .55 * sm((t - 90) / 60); y = 33 - 15 * h; v[rect(102, y, 106, 33)] = LT; v[rect(105, y, 106, 33)] = MD; flame(v, 103.5, y - .6, t, 1.15)
    if t > 90:                                                                              # a hundred years of webs
        for i, (a, b, c, d) in enumerate(((13, 6, 24, 18), (13, 12, 32, 18), (90, 18, 101, 28), (95, 33, 88, 22), (13, 2, 13, 17), (10, 33, 20, 23), (13, 9, 28, 18))):
            u = sm((t - 92 - i * 7) / 14); u > 0 and v.__setitem__(seg(a, b, a + (c - a) * u, b + (d - b) * u, 1.2), MD)
    return p
def bell(p, x, y, a, k=1.):
    q = turner(x, y, a); s = lambda l: [q(b * k, c * k / 1.35) for b, c in l]; v = p.v
    half = [(5, 2), (10, 6), (13, 14), (15, 25), (18, 33), (22, 38)]; m = poly(s([(-b, c) for b, c in half[::-1]] + half)); cl = q(-a * 26 * k, 41 * k / 1.35); c = ell(*cl, 4.4 * k, 3.2 * k); p.solid(c, MD, CH)
    p.solid(m, LT, None); u = (X - x) * math.cos(a) + (Y - y) * math.sin(a); w = -(X - x) * math.sin(a) + (Y - y) * math.cos(a); v[m & (u > 6 * k) & CH] = MD; v[m & (u > 13 * k)] = MD; v[m & (np.abs(w - 24 * k / 1.35) < 1)] = HOT; v[m & (np.abs(w - 9 * k / 1.35) < .7)] = MD
    v[poly(s([(-3, -4), (3, -4), (4, 3), (-4, 3)]))] = MD
def tolls(t):
    """for a hundred years it hung still.  Then somebody rang it"""
    p = Pic(); v = p.v
    for i, x in enumerate((14, 36, 92, 114)): v[:, x] = MD; v[(X > x) & (X < x + 4) & QT] = MD
    v[1:4] = LT; v[3:5, ::2] = MD; w = max(0, t - 70); a = .5 * sm(w / 60) * math.sin(w * PI2 / 44); bell(p, 64, 3, a, .74)
    for q in (125, 147, 169, 191):
        if t == q: p.fx = 9
        if q <= t < q + 4: p.shake = 1
        k = t - q
        if 0 <= k < 16: d = np.hypot(X - 64, (Y - 20) * 1.5); v[(np.abs(d - 30 - k * 3.4) < 1) & (v == DK)] = LT if k < 6 else MD
    if t < 70:                                                                              # a spider, coming down
        y = 5 + t * .32; v[5:int(y), 98] = MD; v[ell(98, y, 2.4, 1.6)] = LT; v[int(y), [95, 101]] = MD
    return p
def wakes(t):
    """in the dark: two eyes; and then a line of light"""
    p = Pic(); v = p.v; e = 0 if t < 30 else 1 if (t - 30) % 46 > 3 else 0; u = sm((t - 96) / 40); q = dict(eye=e * min(1, (t - 30) / 8) if t < 60 else e, look=0 if t < 66 else -1.2 if t < 84 else 1.2 if t < 96 else 0, y=0)
    full = Pic(); ilse(full, 64, 28, 1.45, t, **{k: b for k, b in q.items() if k != 'y'}); f = full.v
    lit = np.abs(Y - 27 - (X - 64) * .02) < 34 * u; near = (ell(57.9, 27.2, 4.2, 3.1) | ell(70.7, 27.2, 4.2, 3.1)) & (e > 0) & (t >= 30); v[near] = f[near]; v[lit] = f[lit]; ed = lit & ~(np.abs(Y - 27 - (X - 64) * .02) < 34 * u - 1.5); v[ed] = LT
    t == 30 and setattr(p, 'fx', 15); t == 96 and setattr(p, 'fx', 12); t == 116 and setattr(p, 'fx', 12)
    if t > 142: v[RND < (t - 142) / 8] = LT
    return p
# ---------------------------------------------------------------- the last candle
def candle(v, x, y, t, k=1., lit=1):
    v[rect(x - 5 * k, y, x + 5 * k, y + 60)] = LT; v[rect(x + 2 * k, y, x + 5 * k, y + 60) & CH] = MD; v[rect(x + 4 * k, y, x + 5 * k, y + 60)] = MD; v[ell(x - 3 * k, y + 2, 1.4 * k, 5 * k)] = LT; v[rect(x - .5, y - 2, x + .5, y)] = MD
    if lit: flame(v, x, y - 1, t, 1.9 * k)
def choice(t):
    p = Pic(); glow(p.v, 92, 14, 52 + t // 3 % 2); ilse(p, 40, 15, 1.05, t, look=1.1, eye=1 if t > 2 else 0); candle(p.v, 94, 20, t % 24, .9); p.v[BAND] = LT; p.v[BAND + 1:] = DK; return p
# ---------------------------------------------------------------- it is put out
def pinch(t):
    p = Pic(); v = p.v; lit = t < 74; lit and glow(v, 84, 24, 60 + t // 3 % 2); candle(v, 84, 30, t, 1.2, lit); u = sm((t - 14) / 50); hx = 6 + 66 * u
    if t < 96:
        hx -= sm((t - 80) / 16) * 60; g = sm((t - 60) / 14); s = seg(-20, 34, hx - 12, 24, 11); p.solid(s, MD, CH & (Y > 26)); p.solid(seg(hx - 14, 21, hx - 13, 28, 4), LT); p.solid(ell(hx - 5, 23, 8, 5), LT, CH & (Y > 25))
        for a, b in ((-1, 1), (1, -1)): m = seg(hx, 22 + a, hx + 7, 22 + a * (4.4 - 3.2 * g), 3); p.solid(m, LT); m = seg(hx + 7, 22 + a * (4.4 - 3.2 * g), hx + 12, 22 + a * (3.4 - 2.8 * g), 2.4); p.solid(m, LT)
    if not lit: smoke(v, 84, 28, (t - 74) * .7); v[(RND < (t - 74) / 46)] = DK
    t == 74 and setattr(p, 'fx', 8); return p
def noise(t):
    p = Pic(); v = p.v
    for q in (10, 34, 52, 66, 78, 88):
        if t == q: p.fx = 9
        if q <= t < q + 7: p.shake = 1; v[(rnd(H * W, q).reshape(H, W) < .05 * (7 - t + q) / 7)] = LT; q > 60 and v.__setitem__(np.abs(X - 20 - q + 9 * np.sin(Y * .4 + q)) < .8, MD)
    return p
def falls(t):
    """it turns over once more, and this time it does not stop"""
    p = Pic(); v = p.v; z = np.full((H, W), DK, np.uint8); stars(z, t, 48); moon(z, 114, 8, 6); f = FRONT.copy(); f[f == HOT] = MD; b = SHAPE; v[:] = z; k = sm((t - 20) / 60); c = math.cos(math.pi * k)
    if t < 90:
        for y in range(50):
            s = 25 + (y - 25) / c if abs(c) > .06 else 99
            if 0 <= s < 50: q = b[int(s)]; v[y][q] = f[int(s)][q]
    else:
        g = rnd(16, 11); u = b[:50][::-1]; n = f[:50][::-1]
        for i in range(16):
            d = max(0, t - 90 - g[i] * 60 - abs(i - 8) * 2); d = d * d * .045
            for x in range(i * 8, i * 8 + 8):
                e = d + (x * 5 % 3) * min(1, d); y0 = np.arange(50) - int(e); w = (y0 >= 0); q = np.zeros(50, bool); q[w] = u[y0[w], x]; v[:50, x][q] = n[y0[q], x]
            if 2 < d < 60 and (t + i) % 9 == 0: p.fx = 2
        for i, (a, h) in enumerate(rnd(80, 13).reshape(-1, 2)):
            q = t - 96 - i * 2.2
            if 0 <= q < 40: v[ell(a * 128, 47 - q * .35 * (1 + h), 2 + q * .16 * (1 + h), 1 + q * .09) & (CH if q > 12 else True) & (Y < 48)] = LT if i % 3 else MD
        t in (92, 116, 140) and setattr(p, 'fx', 9)
    w = 48 + np.sin(X * .3 + t * .2) * .8; v[Y > w] = MD; v[(Y > w) & (Y < w + 1.3)] = LT; v[(Y > w + 2) & ((X + Y * 3 + t // 3) % 7 < 3)] = DK; p.shake = int(20 <= t < 34 or 92 <= t < 165); t in (20, 50, 80) and setattr(p, 'fx', 12)
    return p
def dawnsky(v, t, sun, hz=26):
    """orange on magenta: other colours, for the first time not the castle's"""
    r = np.hypot(X - 88, (Y - sun) * 1.45); up = Y < hz; v[up & (r < 60) & (Y.astype(int) % 6 == 5) & (r > 16)] = HOT; v[up & (r < 34) & (Y.astype(int) % 6 == 2) & (r > 15)] = HOT; m = up & (r < 12); v[m] = HOT; v[up & (r < 9)] = LT
    w = Y >= hz; v[w] = MD; v[w & (Y < hz + 1)] = LT; g = w & (np.abs(X - 88 - 2 * np.sin(Y * 1.7 + t * PI2 / 24)) < 10 - (Y - hz) * .5) & (Y.astype(int) % 2 == 0); v[g] = LT; v[w & ((X * 1 + Y * 5 + t // 2).astype(int) % 12 < 3) & (Y.astype(int) % 2 == 1)] = DK
def headland(v, x1, y0=22): m = (Y > y0 + np.clip(X - x1 + 12, 0, 99) ** 1.5 * .16 + .8 * np.sin(X * .4)) & (X < x1 + 14); v[grow(m) & ~m] = LT; v[m] = DK; v[m & QT] = MD; return m
def moth(v, x, y, t): blit(v, S.MOTH[t // 2 % len(S.MOTH)], x, y)
def morning(t):
    """the sea, the sun; the bell lies in the grass"""
    p = Pic(); p.css = 16; v = p.v; dawnsky(v, t, 30 - 15 * sm((t - 10) / 170)); headland(v, 58)
    b = Pic(); bell(b, 34, 26, 2.05, .5); k = ell(24, 21, 20, 12) & (b.v != DK) & (Y < 25); v[grow(k) & (Y < 25)] = DK; v[k] = b.v[k]
    for i in range(7): x = 6 + i * 7; y = 24 + (i * 5) % 7; v[seg(x, y, x + 1.4 * math.sin(t * PI2 / 24 + i), y - 4, 1)] = LT       # grass
    u = sm((t - 60) / 90); mx = 120 - 88 * u + 6 * math.sin(t * .11) * (1 - u); my = 14 + 3 * u + 4 * math.sin(t * .19) * (1 - u)
    if t > 50: moth(v, mx - 6, my + (0 if u < 1 else 0), t if u < 1 else 0)
    p.song = 'morning'; return p
# ---------------------------------------------------------------- it burns on
def warm(t):
    p = Pic(); glow(p.v, 92, 14, 52 + t // 3 % 2); m = sm((t - 50) / 60); ilse(p, 40 + 8 * m, 15, 1.05 + .2 * m, t, look=1.1 * (1 - sm((t - 80) / 20)), mad=m, jaw=1.2 * sm((t - 100) / 20), eye=1 if t % 60 > 2 else 0); candle(p.v, 98, 20, t, .9); t == 60 and setattr(p, 'fx', 20); return p
def crowned(t):
    p = Pic(); v = p.v
    for x in (10, 34, 94, 118): v[(np.abs(X - x) < 6) & (Y < 34 - np.abs(X - x)) & CH] = HOT; v[(np.abs(np.abs(X - x) - 6) < .6) & (Y < 28)] = MD
    v[ell(64, 26, 34, 34)] = DK; ilse(p, 64, 26, 1.0, t, mad=1, jaw=0, eye=1 if t % 80 > 3 else 0, look=0 if t < 120 else math.sin(t * .06)); y = -14 + 27.5 * sm((t - 10) / 50); L.crown(p, 64, y + 2, 0, 5 if t > 74 else 0, t, .9); n = max(0, min(14, (t - 80) // 6))
    for i in range(14):
        x = 4 + i * 4 if i < 7 else 72 + i * 4; x += 0; v[30:36, x] = LT
        if i < n: flame(v, x, 29.4, t + i * 3, .55)
    t in (60, 74) and setattr(p, 'fx', {60: 26, 74: 22}[t]); t >= 80 and (t - 80) % 6 == 0 and t < 164 and setattr(p, 'fx', 1); return p
def again(t):
    p = Pic(); p.v[:] = cliff(t, 24, sm((t - 10) / 90)); t in (100, 150) and setattr(p, 'fx', 9); p.song = 'crowned'; return p
# ---------------------------------------------------------------- it is carried away
def owl(v, x, y, shut, rows=35): o = G.owl(shut)[:rows, :46].copy(); q = v[y:y + rows, x:x + 46]; q[:] = o[:q.shape[0], :q.shape[1]]
def rang(t):
    p = Pic(); glow(p.v, 74, 20, 40 + t // 3 % 2); ilse(p, 100, 16, 1., t, look=-1.2, eye=1 if t % 66 > 3 else 0); owl(p.v, 0, 0, t % 56 < 4); candle(p.v, 64, 24, t, .7); t in (10, 90) and setattr(p, 'fx', 24); return p
def lantern(t):
    """a cage of glass comes down over it"""
    p = Pic(); v = p.v; glow(v, 64, 18, 56 + t // 3 % 2); candle(v, 64, 23, t, .7); y = -30 + 30 * sm((t - 20) / 50)
    for x in (48, 80): v[(np.abs(X - x) < 1.2) & (Y > y + 5) & (Y < y + 33)] = LT
    v[(np.abs(X - 56) < .6) & (Y > y + 5) & (Y < y + 33)] = MD; v[(np.abs(X - 72) < .6) & (Y > y + 5) & (Y < y + 33)] = MD; m = poly([(45, y + 6), (54, y), (74, y), (83, y + 6)]); p.solid(m, LT, CH & (X > 66)); m = rect(44, y + 31, 85, y + 35); p.solid(m, LT, CH & (Y > y + 33)); t == 70 and setattr(p, 'fx', 14)
    if t > 76: v[np.hypot(X - 64, (Y - 18) * 1.5) > 200] = DK
    return p
def lamp(v, x, y, t): v[max(0, int(y) - 1):int(y) + 5, int(x) - 1:int(x) + 4] = DK; v[int(y), int(x):int(x) + 3] = LT; v[int(y) + 4, int(x):int(x) + 3] = LT; v[int(y) + 1:int(y) + 4, int(x) + 1] = HOT; t % 6 < 3 and v.__setitem__((int(y) + 2, int(x) + 1), LT)
def runs(t):
    """through the hall, twice as large as life, and it comes down behind her"""
    p = Pic(); v = p.v; o = t * 5
    for i in range(8):
        x = i * 30 - o % 30 - 20; v[(np.abs(X - x) < 3) & (Y < 48)] = MD; v[(X > x) & (X < x + 3) & CH & (Y < 48)] = DK; m = (np.abs(X - x - 15) < 7) & (Y > 12 + (X - x - 15) ** 2 * .12) & (Y < 36); v[m] = DK; v[grow(m) & ~m] = MD; v[m & ((X * 3 + Y * 7).astype(int) % 29 == 0)] = LT
    v[48:] = DK; v[48] = LT; v[49:52][(X[49:52].astype(int) + o) % 16 > 1] = MD; v[52:][((X[52:].astype(int) + o) % 16 > 1) & CH[52:]] = MD
    for i, (a, s) in enumerate(rnd(48, 21).reshape(-1, 2)):                                 # stones
        k = (t * (1.6 + s) + i * 23) % 60 - 6; x = (a * 170 - t * 5 + 3000) % 170 - 20; y = k * k * .035; y < 50 and p.solid(ell(x, y, 3 + 3 * s, 2 + 2 * s), LT if i % 2 else MD, CH & (X > x))
    left = 6 + np.sin(Y * .5 + t) * 4 + np.sin(Y * 1.1) * 3; v[X < left] = DK; v[(X < left + 9) & (X >= left) & CH] = DK
    hd = S.HOUNDS[(t // 2 % 5) * 2]; blit(v, hd, 74, 49, 2); r = S.POSES[2 + (t // 3 % 4) * 2]; blit(v, r, 24, 49, 2); lamp(v, 66, 26, t); owlb(v, 98 + 4 * math.sin(t * .2), 14 + 3 * math.sin(t * .31), t)
    t % 18 == 4 and setattr(p, 'fx', 9); p.shake = int(t % 18 < 7 and t > 4); t % 6 == 0 and p.fx == 0 and setattr(p, 'fx', 1); t == 0 and setattr(p, 'song', None); return p
def owlb(v, x, y, t):
    """he flies ahead"""
    u = (t // 3) % 4; w = (-5, 0, 4, 0)[u]
    for s in (-1, 1): v[poly([(x + s * 2, y - 1), (x + s * 9, y + w - 2), (x + s * 13, y + w), (x + s * 8, y + w + 2), (x + s * 2, y + 2)])] = LT
    v[ell(x, y, 3.6, 3)] = LT; v[max(0, int(y) - 1), [int(x) - 1, int(x) + 1]] = HOT; v[ell(x, y + 2.4, 2.6, 1.6)] = MD
def road(t):
    """morning; two behind her that were never her enemies, and the castle is only a heap on a hill"""
    p = Pic(); p.css = 16; v = p.v; dawnsky(v, t, 29 - 12 * sm(t / 200), 24); gy = 30; g = Y > gy + 1.2 * np.sin(X * .06); m = (Y > 25 - np.clip(22 - np.abs(X - 22), 0, 22) * .5 + (X.astype(int) * 7 % 5) * .5 * (np.abs(X - 22) < 14)) & (Y < 32) & (X < 52); v[grow(m)] = LT; v[m] = DK; v[m & QT] = MD
    if t < 150:
        for i in range(5): k = (t + i * 30) % 150; v[ell(20 + i * 3 + k * .1, 14 - k * .08, 3 + k * .02, 2) & (CH if i % 2 else QT)] = MD       # it still smokes
    v[g] = DK; v[(np.abs(Y - gy - 1.2 * np.sin(X * .06)) < .9)] = LT; o = t; v[g & ((X.astype(int) + o + Y.astype(int) * 5) % 12 < 2)] = MD
    x = 60 + 14 * sm(t / 240) ; r = S.POSES[2 + (t // 6 % 4) * 2]; hd = S.HOUNDS[(t // 6 % 4) * 2]; blit(v, hd, x - 34, gy + 1); blit(v, r, x, gy + 1); lamp(v, x + 18, gy - 9, t); moth(v, x + 2 + 5 * math.sin(t * PI2 / 24), gy - 17 + 2 * math.sin(t * PI2 / 24), t); owlb(v, 108 + 3 * math.sin(t * PI2 / 24), 9 + 2 * math.sin(t * PI2 / 24), t)
    p.song = 'road'; return p
CUTS = dict(
    hearse=[(hearse, 240, '')],
    prologue=[(far, 190, 'THE CASTLE HAS BEEN DEAD|A HUNDRED YEARS.'), (lights, 200, 'ITS LORD WOULD NOT DIE. HE LIT|FIFTEEN CANDLES. WHILE ONE OF|THEM BURNS, HIS COURT LIVES.'), (ringer, 175, 'THE LAST ONE HE LIT FOR ILSE|VARR, WHO RANG THE BELL.|NOBODY ASKED HER.'), (bed, 165, 'SHE DIED, AS PEOPLE DO.|HER CANDLE DID NOT.'), (tolls, 215, 'NO HAND HAS TOUCHED THE BELL|SINCE. UNTIL TONIGHT.'), (wakes, 150, '')],
    choice=[(choice, 24, None)],
    out=[(pinch, 125, 'THE LAST CANDLE IS OUT.'), (noise, 100, 'AND THEN THERE IS A GREAT|NOISE IN THE DARK.'), (falls, 215, ''), (morning, 240, 'AND THEN IT IS MORNING.|THE CASTLE NEVER HAD ONE.')],
    burn=[(warm, 160, 'IT IS WARM. IT IS HERS. WHY|SHOULD SHE BE THE ONE TO GO?'), (crowned, 200, 'FOURTEEN CAN BE LIT AGAIN.|A CASTLE WANTS A LORD.'), (again, 200, 'AND A LORD WANTS SOMEBODY|TO RING THE BELL.')],
    carry=[(rang, 190, 'I RANG, SAYS THE LIBRARIAN. I|HAD READ EVERYTHING ELSE, AND|I WANTED TO KNOW HOW IT ENDS.'), (lantern, 115, 'A FLAME NEED NOT GO OUT.|IT CAN GO OUTSIDE.'), (runs, 150, ''), (road, 264, 'BEHIND THEM THE CASTLE FALLS.|NOBODY LOOKS ROUND.')])
for i, n in enumerate(('out', 'burn', 'carry')): f, m, _ = CUTS[n][-1]; CUTS[n].append((lambda t, f=f, m=m: f(m - 24 + t), 24, ENDS[i] + '|' + SCORE))      # the last page: its last second again and again
def shoot(a):
    n, i, ts = a; f, m, text = CUTS[n][i]; page = text is not None and SCORE in text; o = np.zeros((len(ts), 2048), np.uint8)
    import tunes as TU
    for j, t in enumerate(ts):
        p = f(t); v = p.v
        if text: say(v, text, 99 if page else t - 12)
        if f not in (hearse, choice) and not page and t < 5: v[(RND * 5 > t + .5) & ((Y < BAND) | (not text))] = DK
        if f not in (hearse, choice, morning, again, road, pinch, falls) and not page and t > m - 6: v[(RND * 6 < t - m + 6) & ((Y < BAND) | (not text))] = DK
        if p.css: v = TURN[v]
        o[j, :1792] = (v[:, 0::4] << 6 | v[:, 1::4] << 4 | v[:, 2::4] << 2 | v[:, 3::4]).reshape(-1); o[j, 1832] = p.fx; o[j, 1833] = int(p.shake); o[j, 1836] = 0 if p.song is None else TU.NAMES.index(p.song) + 2; o[j, 1837] = p.css
    return o
def main(which):
    from multiprocessing import Pool
    from PIL import Image
    from paint import PAL
    J = [(n, i, list(range(a, min(m, a + 40)))) for n in which for i, (_, m, _) in enumerate(CUTS[n]) for a in range(0, m, 40)]
    with Pool(5) as q: R = q.map(shoot, J, 1)
    out = {n: np.concatenate([r for r, j in zip(R, J) if j[0] == n]) for n in which}
    for n, o in out.items():
        at = []; b = 0
        for _, m, _ in CUTS[n]: k = 4 if len(CUTS[n]) > 1 else min(m, 16); at += [b + int(m * (i + .6) / k) for i in range(k)]; b += m
        s = Image.new('RGB', (4 * 262, -(-len(at) // 4) * 172))
        for i, a in enumerate(at): d = o[a, :1792].reshape(56, 32); v = np.stack([d >> 6, d >> 4 & 3, d >> 2 & 3, d & 3], -1).reshape(56, 128); s.paste(Image.fromarray(PAL[1 if o[a, 1837] else 0][v]).resize((256, 168), 0), (i % 4 * 262, i // 4 * 172))
        s.save('build/reel_%s.png' % n); print('%s: %d pictures, %.0f s' % (n, len(o), len(o) / 25))
    if set(which) == set(CUTS): np.savez_compressed('build/reels.npz', names=np.array(list(out)), **out)
if __name__ == '__main__': os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); main(sys.argv[1:] or list(CUTS))
