"""The attract sequence, the streamed title, the story, the moorings tied, the sea going out, the two ends.  64 x 128 dots of 0 to 3 and a colour set (one, or one a row).
py tools/scenes2.py [NAME ...] -> build/look_film_NAME.png"""
import numpy as np, math, os, sys, random, functools
import scenes as S
from scenes import A, M, ell, poly, rim, line, xx, yy, TX, CHK, dot, G, Y, B, R, ease, put, tower, beam, rays, waves, bigull, game, boat, sheet
sin, cos, pi = math.sin, math.cos, math.pi; say = M.say; lerp = lambda a, b, t: a + (b - a) * t; clamp = lambda t: min(1., max(0., t))
def new(c=B): return np.full((64, 128), c, np.uint8)
def shake(I, a, f): return np.roll(I, (int(round(sin(f * 2.3) * a)), int(round(cos(f * 3.1) * a))), (0, 1)) if a else I
def stars(I, f, seed=5, n=60, h=44, dy=0):
    r = random.Random(seed)
    for i in range(n): x, y, p = r.randint(0, 127), r.randint(0, h), r.random(); (f * .05 + p * 7) % 7 > .5 and dot(I, x, y - dy, Y if i % 3 else G)
def ball(I, x, y, r, clip=64):
    """the moon"""
    m = ell(x, y, r) & (yy < clip); I[m] = Y
    for a, b, c in ((-.38, -.3, .24), (.33, .3, .3), (.25, -.38, .13), (-.2, .42, .16), (-.62, .16, .1)): I[ell(x + a * r, y + b * r * .67, max(.8, c * r)) & m & (TX > .32)] = G
    I[m & (xx > x + r * .55) & (TX > .75)] = G; return m
def glit(I, x, hz, f, w=5., c=Y, k=.9):
    for v in range(hz + 1, 64):
        if (v * 7 + f // 3) % 5 != 0: q = w + (v - hz) * k; o = sin(v * 2.1 + f * .23) * (2 + (v - hz) * .16); a = q * (.55 + .45 * sin(v * 1.7 + f * .31)); line(I, x - a + o, v, x + a + o, v, c)
def deep(I, hz, f, sp=.012, n=44, c=(G, Y), seed=3):
    """the sea, coming towards us"""
    r = random.Random(seed)
    for i in range(n):
        v = (r.random() + f * sp) % 1; j = hz + 1 + v * v * (64 - hz); x = 64 + r.uniform(-110, 110) * (.35 + v * 1.1); w = 1 + v * 8
        line(I, x, j, x + w, j, c[i % 4 == 0]); v > .5 and line(I, x + 2, j + 1, x + w * .7, j + 1, c[0])
def cord(I, P, f=0, w=1, c=(Y, R)):
    """a rope through these points"""
    d = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1)); s = abs(x1 - x0) > abs(y1 - y0)
        for i in range(n): x, y = lerp(x0, x1, i / n), lerp(y0, y1, i / n); [dot(I, x + (0 if s else k), y + (k if s else 0), c[int(d + k + f) // 3 % 2]) for k in range(w)]; d += 1
def hang(x0, y0, x1, y1, sag, n=16, tw=0, f=0): return [(lerp(x0, x1, t), lerp(y0, y1, t) + sag * 4 * t * (1 - t) + tw * sin(t * 9.4 + f * .9) * sin(t * pi)) for t in (i / n for i in range(n + 1))]
def sboat(I, x, y, s=1., tilt=0., who=True, day=False, flip=1, k=None):
    """our boat from the side"""
    hu, sa, li = k or ((3, 0, 2) if day else (R, Y, B)); q = lambda a, b: (x + flip * (a * cos(tilt) - b * sin(tilt)) * s, y + (a * sin(tilt) + b * cos(tilt)) * s * .8)
    h = poly([q(-10, -3), q(11, -4), q(7, 3), q(-7, 3)]); I[rim(h)] = li; I[h] = hu
    w = poly([q(1, -25), q(4, -24), q(13, -7), q(1, -6)]); I[rim(w)] = li; I[w] = sa; w2 = poly([q(-1, -22), q(-1, -6), q(-7, -6)]); I[w2] = sa; e = ell(*q(5.5, -11), 2.6 * s) & w; s > .7 and I.__setitem__(e, hu); s > .7 and I.__setitem__(ell(*q(6.4, -11.6), 2 * s) & e, sa); line(I, *q(0, -26), *q(0, -3), li)
    if who: a, b = q(-5, -6); I[ell(a, b - 1, 1.8 * s, 1.6 * s)] = sa; line(I, a - s * 1.6, b - 2.2 * s, a + s * 1.6, b - 2.2 * s, hu, 1); I[ell(a, b + 1.6 * s, 1.8 * s, 1.3 * s) & ~h] = hu
# the letters of the title, drawn with a pen: strokes through these points (x, y, how wide), in dots; a dot is taller than it is wide
PEN = {'H': [[(2.6, .6, 3.6), (3.4, 5, 2.6), (3.2, 11, 2.7), (2.2, 15.6, 3.8)], [(13, .2, 3.8), (12.2, 5, 2.7), (12.4, 11, 2.7), (13.6, 15.6, 3.8)], [(-.4, 9.8, 1.2), (2.6, 7.4, 2.2), (7.6, 8.4, 2.6), (12, 8.6, 2.4), (16, 5.6, 1.2)]],
       'A': [[(4.6, 2.2, 1.2), (6.6, .7, 2.4), (8.6, 2.6, 3.4), (10.8, 8.5, 3.6), (13.4, 14.4, 3.8), (15.6, 15.6, 1.8)], [(8, 1.6, 2), (5.6, 8, 1.9), (2.6, 13.8, 2.2), (.6, 15.6, 2.8)], [(3.2, 11.4, 1.4), (6.4, 10.2, 2), (10.6, 11, 2)]],
       'L': [[(1.6, .8, 1.6), (4.4, .6, 3.4), (4.4, 5, 2.8), (4, 11, 2.9), (3.2, 14.6, 3)], [(1.4, 15.6, 1.6), (4.4, 14.6, 2.6), (8.4, 15.4, 3.2), (12, 14.4, 2.4), (13.8, 11.2, 1.2)]],
       'Y': [[(-.2, 1.2, 1.4), (2.2, .8, 3.2), (4.6, 4.4, 3.6), (7.6, 8.8, 3)], [(15.2, .3, 2.6), (12.4, 2.8, 1.9), (8.8, 8, 2.2), (7.6, 12, 3), (5.8, 15.2, 2.8), (2.6, 15.6, 1.8), (1.4, 13.6, 1.4)]],
       'N': [[(1, 15.6, 3), (2.8, 13, 2), (3, 6, 2), (2.6, 1.6, 2.4)], [(.2, .6, 1.6), (2.8, .9, 3.2), (6, 5.4, 3.7), (10, 10.8, 3.7), (13, 15.4, 2.6)], [(13, 15.4, 2), (13, 8, 2), (13.2, 2.6, 2.2), (15.8, .3, 2.6)]]}
LX = dict(zip(range(7), (4, 21, 38, 55, 71, 87, 105)))
@functools.lru_cache(None)
def letter(ch, Z=8):
    """20 x 18 dots, the first two columns to its left"""
    v, u = np.mgrid[0:18 * Z, 0:20 * Z]; v = (v + .5) / Z; u = (u + .5) / Z - 2; el = lambda x, y, a, b, t=0.: (((u - x) + (v - y) * t) / a) ** 2 + ((v - y) / b) ** 2 < 1
    if ch == 'C': m = el(7.6, 8.2, 7.6, 8.2) & ~el(11.2, 7.4, 6.6, 6.5)          # the moon, nearly new
    elif ch == 'O': m = el(8, 8.2, 8, 8.2) & ~el(8.1, 8.2, 4.5, 6.3, .28)
    else:
        m = np.zeros(u.shape, bool)
        for P in PEN[ch]:
            Q = [P[0]] + P + [P[-1]]
            for p0, p1, p2, p3 in zip(Q, Q[1:], Q[2:], Q[3:]):
                for t in np.arange(0, 1.001, .04): x, y, w = (.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)); m |= el(x, y, w / 2, max(.62, w * .36))
    return m.reshape(18, Z, 20, Z).mean((1, 3)) > .48
def logo(I, off, shine=-99, k=(Y, G, R, B), sea=8.5, f=0):
    """off: how far each letter still is from its place (rows), None: not there.   sea: how high the water stands in them"""
    m = np.zeros((64, 128), bool)
    for i, ch in enumerate('HALCYON'):
        if off[i] is None: continue
        L = letter(ch); o = 1 + int(off[i])
        for j in range(18):
            if 0 <= j + o < 63: m[j + o, LX[i] - 2:LX[i] + 18] |= L[j][:128 - LX[i] + 2]
    sh = np.zeros_like(m)
    for d in ((1, 0), (1, 1)): sh |= np.roll(m, d, (0, 1))
    w = sea + 1.3 * np.sin(xx * .16 + f * .09); I[rim(m | sh)] = k[3]; I[sh] = k[2]; I[m] = k[0]; I[m & (yy > w)] = k[1]; I[m & (np.abs(yy - w) < .7) & CHK] = k[1]
    q = m & (np.abs(xx + yy * .7 - shine) < 5); I[q] = k[0]; I[m & (np.abs(xx + yy * .7 - shine) < 2)] = k[3]
def subtitle(I, n=99, c=Y, bg=B, plate=False, halo=False):
    """the second line of the title, its first n letters; clear of whatever is behind it"""
    if n <= 0: return
    J = np.zeros((64, 128), np.uint8); say(J, 'THE LONG EBB'[:int(n)], 40, 20, 1); m = J > 0; I[m | rim(m)] = bg
    if halo: w = 40 + 4 * min(12, int(n)); I[19:26, 38:w] = bg; I[20:25, 37:w + 1] = bg          # (the lamp's light goes behind the words, not through them)
    if plate: I[19:26, 37:90] = bg; I[20:25, 36:91] = bg
    I[m] = c
def island(I, x, y, w, h, c=G, d=B, seed=1, top=None):
    p = h * np.clip(1 - ((xx - x) / w) ** 2, 0, 1) ** .6 + (M.noise(5, 4, seed)[seed % 9] * 2 - 1); m = (yy > y - p) & (yy <= y) & (np.abs(xx - x) < w); I[rim(m) & (yy <= y)] = d; I[m] = c; I[m & (xx > x + w * .15) & CHK] = d; top is not None and I.__setitem__(m & (yy < y - p + 1.6), top); return m
def cap(I, f, t0, *lines, y=52, c=Y, bg=B, speed=1.6):
    """words, letter by letter"""
    n = int((f - t0) * speed)
    if n < 0: return
    for i, l in enumerate(lines):
        x = (128 - len(l) * 4) // 2; I[y + i * 7 - 1:y + i * 7 + 6, max(0, x - 2):min(128, x + len(l) * 4 + 1)] = bg; say(I, l[:max(0, n)], x, y + i * 7, c); n -= len(l)
@functools.lru_cache(None)
def land(key, st=1, night=False):
    import areas as AR, land as L
    a = AR.BY[key]; I = (L.night(a.painting(st)) if night else a.painting(st)).I.copy()
    for w, x, y in [q[:3] for q in a.whos(st, night)]:
        if isinstance(w, int) and 0 < w <= len(a.people) and a.people[w - 1][0] in L.FIG: stamp(I, a.people[w - 1][0], x, y)
    return I
def figure(n):
    import land as L, areas; return L.FIG[n]
def stamp(I, n, x, y, k=1, flip=False, c=None):
    a = figure(n); a = a[:, ::-1] if flip else a; a = np.repeat(np.repeat(a, k, 0), k, 1); h, w = a.shape; x, y = int(x - w // 2), int(y - h); u0, v0 = max(0, -x), max(0, -y); a = a[v0:, u0:]; t = I[max(0, y):max(0, y) + a.shape[0], max(0, x):max(0, x) + a.shape[1]]; a = a[:t.shape[0], :t.shape[1]]; m = a != 255; t[m] = a[m] if c is None else np.array(c, np.uint8)[a[m]]
def view(key, x, y, st=1, night=False): P = land(key, st, night); x, y = int(np.clip(x, 0, 128)), int(np.clip(y, 0, 160)); return P[y:y + 64, x:x + 128].copy()
def merrin(I, x, y, n=0, w=0, k=1):
    import hero as HE
    a = HE.pose('dulr'[w], n)
    a = np.repeat(np.repeat(a, k, 0), k, 1); put(I, a, int(x - a.shape[1] // 2), int(y - a.shape[0]))
def blower(I, x, y, k=1, side=False):
    """Merrin with the conch at the mouth: from the front, or looking right"""
    import hero as HE
    if not side: a = HE.CONCHER; a = np.repeat(np.repeat(a, k, 0), k, 1); return put(I, a, int(x - a.shape[1] // 2), int(y - a.shape[0]))
    merrin(I, x, y, 0, 3, k); a = np.repeat(np.repeat(HE.SHELL, k, 0), k, 1); put(I, a, int(x + 2 * k), int(y - 11 * k)); h = HE.fig("LLLL LCSS .LLL"); h = np.repeat(np.repeat(h, k, 0), k, 1); put(I, h, int(x + k), int(y - 6 * k))
def ringbig(I, x, y, r, tight, f, strands=4, glow=False):
    """the ring in the sea bed, close to; the rope through it.  strands: how much still holds"""
    o, i = ell(x, y, r, r * .72), ell(x, y, r * .66, r * .46); q = o & ~i; I[rim(q)] = B; I[q] = Y if glow else G; I[q & (yy > y + r * .18) & CHK] = R if glow else B; I[q & (xx < x - r * .4) & (yy < y)] = Y; b = poly([(x - 9, y + r * .66), (x + 9, y + r * .66), (x + 14, 63), (x - 14, 63)]); I[rim(b)] = B; I[b] = R; I[b & (yy % 4 == 0)] = B
    top = y - r * .58
    for s in range(4):
        a = (s - 1.5) * 3.2
        if s < strands: cord(I, [(x + a * .5, -1), (x + a * .6, top - 9), (x + a * 1.6 + tight * sin(f * .8 + s), top - 3), (x + a * 1.3, top + 6)], f * .2 + s * 2, 2)
        else: cord(I, [(x + a * 1.3, top + 5), (x + a * 2.2, top - 2), (x + a * 3.5 + sin(f * .4 + s), top - 7 - s)], s, 2)
    k = ell(x, top - 1, 9, 5) if strands > 1 else ell(x, top - 1, 5, 3.4); I[rim(k)] = B; I[k] = Y; I[k & ((xx + yy * 2) % 6 < 2)] = R
# ================================================================ THE ROPE: out of the dark, straight after switching on
def ruin(I, d, bed, f):
    """the Drowned Stair, under Tamber: a gate half sunk in the sea bed, its steps, and what has fallen.  Dim, so that the rope is what one looks at.  d: how deep the picture's top is"""
    V = yy + d; C = (xx + yy + int(d)) % 2 == 0; bk = lambda w, h, o=0: ((V.astype(int) % h) == 0) | (((xx + (V.astype(int) // h) * (w // 2) + o) % w) == 0)
    def stone(m, lit=None, joints=None):
        I[rim(m)] = B; I[m] = np.where(C, G, B)[m]
        if lit is not None: I[m & lit] = G
        if joints is not None: I[m & joints] = B
    wall = (xx < 47) & (V > 199 + 3 * np.sin(xx * .9) * (xx % 9 < 5) + np.maximum(0, xx - 34) * 1.1 + np.maximum(0, 6 - xx) * .8) & (V < 226) & ~bed; stone(wall, None, bk(9, 5))
    arch = ell(24, 199 - d, 17, 14) & (V <= 199) | (np.abs(xx - 24) < 17) & (V > 199) & (V < 222); hole = ell(24, 200 - d, 10.5, 9) & (V <= 200) | (np.abs(xx - 24) < 10.5) & (V > 200) & (V < 224)
    a = np.arctan2((V - 199) * 1.5, xx - 24); vous = np.where(V <= 199, np.abs((a * 9 / pi) % 1) < .16, V.astype(int) % 6 == 0); gone = (xx > 31) & (V < 191 + (xx - 31) * .3); stone(arch & ~hole & ~gone, (xx > 24) & (V <= 199) | (xx > 36), vous)
    I[hole] = B; key = poly([(21, 183 - d), (28, 183 - d), (27, 192 - d), (22, 192 - d)]); stone(key, xx > 23)
    for i in range(6):                                                                   # the steps come up out of the dark, towards us
        y = 205 + i * 3.6; w = 7.5 + max(0, i - 2) * 3.4; m = (np.abs(xx - 24 - max(0, i - 2) * 1.4) < w) & (V >= y) & (V < y + 3.6) & ~((i == 4) & (xx > 33) & (xx < 38)); I[m] = B; I[m & (V < y + 1.1) & ((TX < (.2, .45, .75, 1, 1, 1)[i]))] = G; I[m & (V >= y + 1.1) & (V < y + 2.8) & C & (i > 2)] = G
    for x, h, k in ((121, 23, 1),):                                          # a pillar that still stands
        m = (np.abs(xx - x) < 4.6) & (V > 224 - h - (xx - x) * (.5 if k else -.7)) & (V < 226) & ~bed; stone(m, (xx < x - 1), (xx - x) % 3 == 2); c = (np.abs(xx - x) < 6.6) & (V > 221 - h) & (V < 224 - h) & (k == 1); stone(c, V < 222.2 - h)
    q = poly([(90, 208 - d), (113, 217 - d), (111, 223 - d), (88, 214 - d)]); u = V - 208 - (xx - 90) * .39; stone(q, u < 1.6, ((xx - 88) % 8 == 0)); e = ell(89, 211 - d, 3, 3.6); stone(e, C | True); I[ell(89, 211 - d, 1.2, 1.5)] = B      # and one that does not
    r = random.Random(6)
    for x, y, h in ((3, 222, 13), (7, 224, 9), (44, 222, 12), (48, 221, 7), (87, 221, 9), (110, 225, 12), (126, 225, 15)):                                 # weed
        for j in range(h): x1 = x + sin(j * .45 + f * .16 + x) * j * .22; dot(I, x1, y - d - j, G); j % 3 == 1 and dot(I, x1 + (1 if j % 2 else -1), y - d - j, G)
    for i in range(9):                                                                   # a shoal, in at the gate and out again
        u = f * .035 + i * .16; x, y = 30 + 27 * cos(u) + r.uniform(-3, 3), 203 + 9 * sin(u * 2) + r.uniform(-3, 3) - d; k = 1 if sin(u) > 0 else -1; line(I, x, y, x + 2, y, Y if i % 3 else R); dot(I, x + (3 if k > 0 else -1), y - (f // 3 + i) % 2, Y if i % 3 else R)
def rope(f, n):
    I = new()
    if f < 175:                                                                          # the moon comes up, and something comes with it
        hz = 45; t = ease(f / 165); y = lerp(66, 21, t); stars(I, f, 5, 60, hz - 1); ball(I, 64, y, 25, hz)
        pull = ease((f - 105) / 50); h = 11 * pull * np.exp(-np.abs(xx - 64) / 7.) * (1 + .1 * sin(f * .9)); sea = yy > hz - h; I[sea] = B; e = sea & ~np.roll(sea, 1, 0); I[e] = Y
        if y < hz - 12: glit(I, 64, hz, f, 9 * t, Y, .7)
        waves(I, f, hz, 2, n=22); bot = y + 25 * .66
        if f > 80 and bot < hz: cord(I, [(64, bot), (64 + (sin(f * 1.7) * .6 if f > 120 else 0), hz - 11 * pull)], f * .3, 2)
        r = random.Random(2)
        for i in range(24):
            v = (f * .05 + r.random()) % 1; x = 64 + r.uniform(-9, 9) * v; f > 110 and dot(I, x, hz - 11 * pull + v * v * 16, G if i % 2 else Y)
        return I, 0
    if f < 320:                                                                          # down it, down it
        k = f - 175; d = lerp(-34, 176, ease(k / 140)); wy = yy + d
        sky = wy < 0; stars(I, f, 5, 50, 63); w = ~sky; I[w] = B; I[(np.abs(wy) < 1)] = Y; g = w & (np.abs(xx - 64 + (wy * .22)) < 10 + wy * .24) & (TX > .45 + wy / 260.); I[g] = G
        r = random.Random(8)
        for i in range(40): x = (r.randint(0, 150) + k * r.choice((-1, 1)) * r.uniform(.4, 1.1)) % 150 - 10; y = r.uniform(12, 170) - d; s = r.choice((2, 3)); 0 < y < 62 and (line(I, x, y, x + s, y, Y if i % 3 else R), dot(I, x + s // 2, y - 1, Y if i % 3 else R))
        for i in range(30): y = (r.uniform(10, 220) - k * .5) - d; 0 < y < 63 and y + d > 3 and I.__setitem__(rim(ell(64 + r.uniform(-26, 26), y, 1.2, 1.)), Y)
        if 30 < k < 125: q = sin(k * .1) * 3; x = 160 - k * 1.7; y = 92 - d; m = ell(x, y, 24, 9) | poly([(x + 18, y), (x + 38, y - 8 + q), (x + 33, y), (x + 38, y + 8 + q)]); I[rim(m)] = B; I[m] = G; I[m & (yy > y + 2) & CHK] = B; dot(I, x - 15, y - 2, Y); line(I, x - 23, y + 3, x - 12, y + 4, Y)       # somebody large, passing
        b = wy > 214 - 7 * np.cos((xx - 64) * .05) + M.noise(9, 7, 4) * 5; I[b] = R; I[b & CHK & (M.noise(6, 5, 7) > .5)] = B; e = b & ~np.roll(b, 1, 0); I[e] = Y
        d > 110 and ruin(I, d, b, f)
        cord(I, [(64 + sin(yk * .12 + f * .2) * .8, yk) for yk in range(-1, int(min(64, 208 - d)) + 1, 5)] + [(64, min(63, 208 - d))], f * .3, 2)
        if 208 - d < 64: q = ell(64, 210 - d, 7, 5) & ~ell(64, 210 - d, 4, 2.6); I[rim(q)] = B; I[q] = Y
        return I, 0
    if f < 425:                                                                          # the knot
        k = f - 320; cuts = (22, 44, 62, 76); left = 4 - sum(k >= c for c in cuts); hit = min([k - c for c in cuts if k >= c] + [99]); r = random.Random(1); I[(M.noise(9, 7, 3) > .62) & (TX > .6)] = G
        [dot(I, 64 + r.uniform(-60, 60), (r.uniform(0, 64) - k * .3) % 64, G) for i in range(26)]; ringbig(I, 64, 38, 25, 1 + (4 - left) * .8, f, left)
        if hit < 7: [line(I, 64 + cos(a) * (6 + hit * 3), 21 + sin(a) * (4 + hit * 2), 64 + cos(a) * (10 + hit * 5), 21 + sin(a) * (7 + hit * 3.4), Y) for a in np.arange(.2, 6.2, .7)]
        if k in (76, 77, 80): I[:] = Y
        if k > 80: I[:20, 50:80] = np.where(np.isin(I[:20, 50:80], (Y, R)) & (yy[:20, 50:80] < 18 - (k - 80) * 1.2), B, I[:20, 50:80])
        return shake(I, 2 if hit < 4 else 0, f), 0
    if f < 510:                                                                          # off it goes; and the sea after it
        k = f - 425; hz = 47; stars(I, f, 5, 60, hz); y = 24 - k * k * .016; x = 64 + k * .35; ball(I, x, y, 25 - k * .12, hz); cord(I, hang(x, y + 15, 64 + 26 * sin(k * .25), min(hz, y + 40 + k * .2), 4, 14, 5, k), 0, 2) if y > -40 else None
        I[hz] = Y; waves(I, f, hz, 2, n=16); tower(I, 15, hz, 2.6, 35, True); u = max(0, k - 20) / 62
        if u > 0:
            c = hz - 58 * u ** 1.6 + 5 * np.sin(xx * .06 + 1) + 4 * np.abs(((xx + k * 2) % 22) - 11) * .16; w = (yy > c) & (yy < 64) & ((xx > 30 - k) | (u > .5)); I[w] = B; q = (yy - c); I[w & (q < 3 + 4 * u)] = Y; I[w & (q >= 3 + 4 * u) & (np.sin(q * .5 - k * .4 + xx * .07) > .62)] = G; I[w & (q < 9 * u + 2) & (q > 3) & CHK] = Y
        if k > 76: I[TX < (k - 76) / 8] = Y
        return shake(I, 1 if k > 34 else 0, f), 0
    if f < 700:                                                                          # daylight, and us
        k = f - 510; hd = int(10 * sin(k * .035) + 8); air = [(30, 26), (84, 32), (140, 34)]; dy = 0
        for a, l in air:
            if a <= k < a + l: dy = -int(17 * sin((k - a) / l * pi))
        ln = -2 if cos(k * .035) > .5 else 2 if cos(k * .035) < -.5 else 0; I = game(f, False, hd, still=1.4); r = random.Random(4)
        isl = (k - 90) / 95
        if isl > 0: w = 10 + isl * 34; island(I, 96 - hd * .5, 25, w, w * .55, 0, 2, 4, 1); I[25] = np.where(np.abs(xx[0] - 96 + hd * .5) < w + 2, 3, I[25])
        for a, l in air:                                                                 # the swell we leap from
            v = (k - a + 14) / 18
            if 0 < v < 1.15: j = 27 + v * v * 30; h = 1 + v * 7; m = (yy > j - h + np.abs(xx - 64) * .05) & (yy < j) & (yy > 25); I[m] = 0; I[m & (yy < j - h + 2 + np.abs(xx - 64) * .05)] = 1; I[(np.abs(yy - j) < 1) & CHK] = 2
        for i, (a, sx) in enumerate(((14, -26), (64, 22), (118, -14), (166, 10))):       # and gusts to catch
            v = (k - a) / 26
            if 0 <= v < 1: w = A.CURLS[min(5, int(v * 6))]; q = A.curl(w, k // 3 & 3); put(I, q, int(64 + sx * (.4 + v) - w // 2), int(26 + v * v * 22 - q.shape[0] // 2))
        if any(0 <= k - a - l < 9 for a, l in air): sheet(I, A.splash(k >> 1 & 1), False)
        boat(I, f, False, int(np.clip(ln, -2, 2)) // 2, trim=1, dy=dy, wake=dy == 0); b = A.bird(k // 4 & 1); sheet(I, np.roll(b, (int(-9 + 3 * sin(k * .11)), int(26 * sin(k * .045))), (0, 1)), False); I[56:] = np.where(I[56:] == 0, 2, 2)
        return I, 1
    k = f - 700; i = min(7, k // 18); t = (k % 18) / 18 if k < 126 else (k - 126) / 24                                   # and all that is waiting out there
    key, st, nt, x, y, vx, vy = (('tamber', 1, 0, 40, 40, 50, 20), ('whistle', 1, 0, 60, 10, 30, 60), ('gloam', 1, 1, 10, 60, 80, 0), ('perpetua', 1, 0, 70, 0, 50, 60), ('cinder', 1, 1, 80, 60, 0, -60), ('stair1', 0, 0, 20, 40, 40, 40), ('ebb4', 0, 0, 60, 60, 60, 0), ('kiln3', 0, 0, 56, 56, 0, 8))[i]
    I = view(key, x + vx * t, y + vy * t, st, bool(nt))
    if i == 5: stamp(I, 'BAILIFF%d' % (k // 5 & 1), 64, 50, 2)
    if i == 7: I[:] = np.where(I == Y, R, I); stamp(I, 'KEEPER%d' % (k // 4 & 1), 64, 56 + int(8 * (1 - ease(t * 2))), 4)
    if k % 18 < 2 and k < 128: I[:] = Y if k % 18 == 0 else I
    return I, 1 if i in (1, 6) else 0
# ================================================================ THE TITLE.  It runs; nothing in it stands still
def title(f, n, words='PRESS SPACE TO SET SAIL'):
    I = new(); hz = 43; stars(I, f, 9, 56, 40); mx, my = 100, 34 - 7 * f / n; ball(I, mx, my, 13); sh = 30 < f % 260 < 60 and f > 80
    if 330 <= f < 352: k = f - 330; line(I, 20 + k * 4, 2 + k * 1.3, 8 + k * 4, k * 1.3 - 2, Y)
    I[hz + 1:] = B; I[hz] = G; m = island(I, 20, hz, 24, 13, G, B, 3); lx, ly = 18, 21; a = f * .055; beam(I, lx, ly, a, 150, .11); beam(I, lx, ly, a + pi, 150, .11); m = island(I, 20, hz, 24, 13, G, B, 3); tower(I, 18, 33, 3.2, 23, True); tug = sin(f * .13) > .93
    cord(I, hang(39, hz, mx - 9, my + 5, -5 + 1.2 * sin(f * .09), 20, .8 if tug else .25, f), f * .12, 1); deep(I, hz, f, .0045, 40); glit(I, mx, hz, f, 4, Y, .55)
    if 380 < f < 470:                                                                    # we have company
        k = (f - 380) / 90; up = sin(k * pi); y = 53 - 15 * up; x = 34; q = (np.abs(xx - x) < 1.6 + (yy - y) * .1) & (yy > y) & (yy < 53); [q.__ior__(poly([(x, y + 3), (x + s * 6, y - 2), (x + s * 15, y - 3), (x + s * 10, y + 2), (x + s * 2, y + 5)]) & (yy < 53)) for s in (-1, 1)]; I[rim(q) & (yy < 53)] = B; I[q] = G; I[q & (yy < y + 1)] = Y; I[53, 26:43] = Y
    bx = -14 + f * .165 if f < 590 else 84; by = 53 + 1.6 * sin(f * .11); t = .10 * cos(f * .11); lp = [(a, 34) for a in (150, 300, 430, 540)]
    for a0, l in lp:
        if a0 <= f < a0 + l: v = (f - a0) / l; by -= 13 * sin(v * pi); t = -.3 * cos(v * pi)
        if 0 <= f - a0 - l < 10: q = f - a0 - l; [line(I, bx + s * (8 + q * 1.4 + j * 3), 57 - (3 - abs(q - 4)) * (1.6 - j * .4), bx + s * (9 + q * 1.4 + j * 3), 58, Y) for s in (-1, 1) for j in range(3)]
    I[int(min(62, 60)), max(0, int(bx - 24)):max(0, int(bx - 8))] = Y; sboat(I, bx, by, .85, t)
    off = [None if f < 6 + i * 7 else -26 * (1 - min(1, (f - 6 - i * 7) / 6)) if f < 12 + i * 7 else (2, 1, -1, 0)[min(3, (f - 12 - i * 7) // 2)] for i in range(7)]; sw = (a % pi); logo(I, off, (f % 130) * 2.2 - 20, sea=10 - 4.5 * cos(f * 2 * pi / n), f=f); subtitle(I, (f - 60) * .4, halo=True)
    k = (f - 60) / 70
    if 0 < k < 1: x = 132 - 74 * ease(k); bigull(I, x, 27 - 5 * sin(k * 3), f * .7, .34, flip=True)
    if f > 70 and f % 50 < 38: s = 'S: SOUND TEST' if f // 50 % 3 == 1 else words; I[56:63, 16:112] = np.where(CHK[56:63, 16:112], B, I[56:63, 16:112]); I[56:63, 17:110] = B; say(I, s, None, 57, Y)
    if any(f == 12 + i * 7 for i in range(7)): I = np.roll(I, 1, 0)
    return I, 0
# ================================================================ THE MOORINGS: the story, as a play with paper and string
def string(I, x, y): line(I, x, 0, x, y, G)
def cloud(I, x, y, s=1.): q = ell(x, y, 11 * s, 4 * s) | ell(x - 6 * s, y - 2 * s, 6 * s, 4 * s) | ell(x + 4 * s, y - 3 * s, 7 * s, 5 * s); I[rim(q)] = B; I[q] = Y; I[q & (yy > y) & CHK] = G
def paper(I, f, lev=44, c=G, a=1.):
    """three rows of paper waves"""
    for j in range(3): y = lev + j * 6; w = yy > y + 2.4 * a * np.abs(np.sin((xx + (f * .5 + 30) * (1 if j % 2 else -1) + j * 9) * .2)); I[w] = (c, B, c)[j] if j != 1 else B; e = w & ~np.roll(w, 1, 0); I[e] = Y
def moorings(f, n):
    I = new(); r = random.Random(3)
    for x in range(0, 128, 8): I[:3 + (x // 8 % 2), x:x + 8] = R; I[3 + (x // 8 % 2), x:x + 8] = Y                 # the little stage
    if f < 190:
        y = 20 + 1.6 * sin(f * .06); [(line(I, x, 4, x, q, G), M.art(I, ".Y. YYY .Y.", x - 1, q, dict(Y=Y))) for x, q in ((12, 14), (30, 26), (98, 12), (116, 24))]; string(I, 64, y - 9); X = [14, 40, 66, 92, 116]
        for i, x in enumerate(X):
            t = ease((f - 40 - i * 14) / 18)
            if t > 0: cord(I, [(64 + (i - 2) * 4, y + 9), (lerp(64, x, t), lerp(y + 9, 46, t))], 0, 1)
        ball(I, 64, y, 15); paper(I, f, 44 + 2 * sin(f * .04)); [island(I, x, 47 + sin(f * .06 + i), 9, 6, G, B, i + 2, Y) for i, x in enumerate(X)]; cap(I, f, 20, 'THE MOON IS TIED TO THE SEA.', y=57)
    elif f < 370:
        k = f - 190; I[4:] = B; hop = [min(1, max(0, (k - 14 - i * 20) / 12)) for i in range(5)]
        for i in range(5):
            x = 14 + i * 25; y = lerp(-20, 28, ease(hop[i])) + sin(k * .1 + i) * 1.2; string(I, x, y - 12) if y > 12 else None; q = np.zeros((64, 128), bool); q[max(0, int(y - 13)):max(0, int(y + 14)), max(0, x - 11):x + 11] = True; I[rim(q)] = B; I[q] = (G, Y, G, Y, G)[i]; b = (Y, G, Y, G, Y)[i]
            if y > 10:
                yb = int(y)
                if i == 0: [I.__setitem__((slice(yb - 4 + j * 4, yb - 2 + j * 4), slice(x - 8 + j * 3, x + 8)), B) for j in range(4)]                       # a stair
                elif i == 1: [I.__setitem__(ell(x + a, yb + c, 3, 2.4), B) for a, c in ((-5, -5), (4, -2), (-3, 5), (6, 7))]; line(I, x - 9, yb + 11, x + 8, yb + 11, R)   # holes
                elif i == 2: q = ell(x, yb - 2, 6, 5); I[q] = b; I[ell(x, yb - 2, 3, 2.4)] = R; line(I, x - 8, yb + 9, x + 8, yb + 9, B, 1); line(I, x, yb + 3, x, yb + 9, B)      # a lamp
                elif i == 3: q = poly([(x - 9, yb + 2), (x + 9, yb + 2), (x + 6, yb + 9), (x - 6, yb + 9)]); I[q] = R; [I.__setitem__((slice(yb - 7, yb + 2), slice(x + a, x + a + 3)), B) for a in (-5, 1)]                                                                                     # a ship
                else: q = poly([(x - 9, yb + 10), (x - 3, yb - 5), (x + 3, yb - 5), (x + 9, yb + 10)]); I[q] = B; [dot(I, x + sin(k * .3 + j) * 4, yb - 6 - (k * .4 + j * 2) % 7, R) for j in range(6)]                                                                                         # a volcano
        paper(I, f, 50); cap(I, f, 200, 'FIVE KNOTS,', 'IN FIVE DROWNED PLACES.', y=48)
    elif f < 560:
        k = f - 370; t = ease((k - 60) / 90); y = 18 - 5 * t + 2 * sin(k * .3 * (1 + t)); string(I, 64, y - 9); X = [14, 40, 66, 92, 116]; L = [40, 58, 76, 200, 200]
        for i, x in enumerate(X):
            if k < L[i]: cord(I, [(64 + (i - 2) * 4, y + 9), (x, 40)], 0, 1)
            else: q = min(1, (k - L[i]) / 26); cord(I, hang(64 + (i - 2) * 4, y + 9, 64 + (i - 2) * (13 - 9 * q), y + 9 + 24 * (.4 + .6 * q), 4 * (1 - q), 12, 2 * (1 - q), k), 0, 1)
        ball(I, 64, y, 15); lev = 44 - 13 * t; [island(I, x, 46, 9, 9, G, B, i + 2, Y) for i, x in enumerate(X)]; I[36:42, 38:43] = R; I[33:36, 37:44] = Y; paper(I, k * (1 + 2 * t), lev, G, 1 + 2 * t)
        hx, hy = lerp(140, 100, ease(k / 30)) - 10 * t, 30; cap(I, f, 380, 'SOMEBODY IS UNTYING THEM.', 'THE TIDES RUN WILD.', y=48)
    elif f < 730:
        k = f - 560; x = lerp(34, 140, (k / 150) ** 1.2); [(line(I, a, 4, a, q, G), M.art(I, ".Y. YYY .Y.", a - 1, q, dict(Y=Y))) for a, q in ((20, 12), (52, 20), (90, 10), (112, 22))]
        paper(I, f, 44); island(I, 14, 45, 18, 9, G, B, 3, Y); tower(I, 8, 37, 3, 25, k < 100 or k % 9 < 4); string(I, x, 18); sboat(I, x, 43 + 1.5 * sin(k * .15), .9, .1 * sin(k * .15), True, k=(R, Y, B))
        hx, hy = lerp(x - 5, 60, ease((k - 60) / 40)), lerp(33, 44 + sin(k * .15), ease((k - 60) / 40)); hy -= 9 * sin(clamp((k - 60) / 40) * pi)
        if k > 60: I[ell(hx, hy, 4.4, 1.2)] = Y; I[ell(hx, hy - 1.6, 2.4, 2)] = R                                                          # his hat stays behind
        cap(I, f, 570, 'YOUR GRANDAD WENT TO LOOK.', 'HIS HAT CAME BACK.', y=48)
    else:
        k = f - 730; a = k * .05; I[4:] = B; rays(I, 64, 30, a, 150, .2); rays(I, 64, 30, a + pi, 150, .2); stars(I, f, 5, 30, 40); y = lerp(74, 46, ease(k / 26)); face(I, 64, y, k); cap(I, f, 760, 'NOW THERE IS ONLY YOU.', y=57)
        if k > 40: q = ease((k - 40) / 26); bigull_(I, lerp(140, 85, q), lerp(6, 33, q), k)
    return I, 0
def face(I, x, y, f, c=(Y, R, G, B)):
    """Merrin, half-length: hat, a grin, the shell"""
    s, h, j, l = c; y = int(y); b = poly([(x - 19, y + 18), (x - 14, y + 1), (x + 14, y + 1), (x + 19, y + 18)]); I[rim(b)] = l; I[b] = j; I[b & (np.abs(xx - x) < 1.5)] = l; q = ell(x, y - 10, 13, 10.5); I[rim(q)] = l; I[q] = s
    hr = ell(x, y - 14, 14.5, 10) & (yy < y - 13) | ell(x, y - 18, 11, 8) & (yy < y - 13); I[rim(hr)] = l; I[hr] = h; I[y - 14:y - 12, x - 16:x + 17] = h; I[y - 12, x - 15:x + 16] = l
    bl = f % 70 in (0, 1, 2)
    for a in (-5, 5): (line(I, x + a - 1, y - 8, x + a + 1, y - 8, l) if bl else I.__setitem__(ell(x + a, y - 8, 1.8, 2.1), l)); bl or dot(I, x + a - 1, y - 9, s)
    line(I, x - 3, y - 4, x + 3, y - 4, l); dot(I, x - 4, y - 5, l); dot(I, x + 4, y - 5, l); dot(I, x - 8, y - 5, h); dot(I, x + 8, y - 5, h)
def bigull_(I, x, y, f):
    """Tuppence, sitting: a kingfisher"""
    b = ell(x, y, 6, 6); h = ell(x - 3, y - 6, 4.6, 3.8); q = b | h; I[rim(q)] = B; I[q] = G; I[b & (xx < x)] = R; I[poly([(x - 7, y - 7), (x - 15, y - 5 - (f % 40 < 4)), (x - 7, y - 4)])] = Y; dot(I, x - 4, y - 7, B); dot(I, x - 5, y - 7, Y); line(I, x + 5, y + 3, x + 11, y + 8, G, 2)
# ================================================================ HOW TO SAIL
def keycap(I, x, y, s, down, day=True):
    w = len(s) * 4 + 3; a, b = (0, 2) if day else (Y, B); y += down; I[y:y + 9, x:x + w] = a if not down else 3; I[y, x:x + w] = b; I[y + 8, x:x + w] = b; I[y:y + 9, [x, x + w - 1]] = b; not down and I.__setitem__((slice(y + 9, y + 10), slice(x, x + w)), b); say(I, s, x + 2, y + 2, b)
def howto(f, n):
    if f < 420:
        t = f % 140; p = f // 140; ln = 0; dy = 0; tr = 0; hd = 20
        if p == 0: hd = int(20 + 13 * sin(f * .045)); ln = 1 if cos(f * .045) > .3 else -1 if cos(f * .045) < -.3 else 0
        if p == 1: tr = 1 if 30 < t < 135 else 0
        if p == 2:
            tr = 1 if t < 52 or t > 88 else 0
            if 54 <= t < 88: dy = -int(19 * sin((t - 54) / 34 * pi))
        I = game(f, False, hd, still=1 + 1.2 * tr)
        if p == 1:
            for a, sx in ((44, -18), (74, 12), (104, -8)):
                v = (t - a) / 24
                if 0 <= v < 1: w = A.CURLS[min(5, int(v * 6))]; q = A.curl(w, f // 3 & 3); put(I, q, int(64 + sx * (.4 + v) - w // 2), int(26 + v * v * 22 - q.shape[0] // 2))
        if p == 2:
            v = (t - 26) / 30
            if 0 < v < 1.1: j = 27 + v * v * 30; h = 1 + v * 7; m = (yy > j - h + np.abs(xx - 64) * .05) & (yy < j) & (yy > 25); I[m] = 0; I[m & (yy < j - h + 2 + np.abs(xx - 64) * .05)] = 1; I[(np.abs(yy - j) < 1) & CHK] = 2
            if 88 <= t < 97: sheet(I, A.splash(f >> 1 & 1), False)
        boat(I, f, False, ln, trim=tr, dy=dy, wake=dy == 0); I[56:] = 2; s = ('LEFT AND RIGHT: STEER', 'HOLD SPACE, AND CATCH THE CURLS', 'LET GO ON A SWELL: FLY!')[p]; say(I, s[:max(0, int((t - 4) * 1.4))], (128 - len(s) * 4) // 2, 58, 0)
        if p == 0: keycap(I, 5, 30, 'M', ln < 0); keycap(I, 112, 30, ',', ln > 0)
        else: keycap(I, 4, 30, 'SPACE', tr)
        return I, 1
    k = f - 420; p = k // 90; t = k % 90; I = view(('gull', 'callow')[p], (40, 60)[p], (70, 60)[p], 0 if p == 0 or t > 52 else 1)
    if p == 0:
        x = 64; crab = 96 - min(14, t * .3) if t < 44 else 82 + min(26, (t - 44) * 4)
        t < 60 and stamp(I, 'CRAB%d' % (t // 5 & 1) if t < 44 else 'CRABU', crab, 38); merrin(I, x, 40, 1 if t % 44 < 38 else 0, 3)
        if 38 < t < 50: [dot(I, x + 12 + 7 * cos(a), 34 + 9 * sin(a), Y) for a in np.arange(-1.3, 1.3, .08) if a < (t - 38) * .3 - 1.2]; [line(I, 80 + cos(a) * 3, 34 + sin(a) * 2, 80 + cos(a) * 8, 34 + sin(a) * 5, R) for a in np.arange(0, 6.2, .8)] if t > 43 else None
        s = 'SPACE: SWORD. STAND STILL: SHIELD'[:]
        s = 'SPACE: THE SWORD'
    else:
        blower(I, 64, 40)
        for q in (0, .5): r = ((t * .03 + q) % 1); m = rim(ell(66, 33, 4 + r * 50, 3 + r * 33)); I[m & (TX > r)] = Y
        s = 'RETURN: THE CONCH TURNS THE TIDE'
    I[55:] = B; I[55] = Y; say(I, s[:int(t * 1.4)], (128 - len(s) * 4) // 2, 58, Y); return I, 0
# ================================================================ a mooring is tied (which)
def moor(w, f, n):
    I = new(); r = random.Random(w)
    if f < 78:                                                                           # the end comes round, and through, and tight
        k = f; I[(M.noise(9, 7, 3 + w) > .62) & (TX > .6)] = G; hit = k - 52; gl = hit >= 0; ringbig(I, 64, 38, 25, .6 if gl else 0, f if not gl or hit < 10 else 0, 4, gl)
        if k < 52: I[:20] = np.where(np.isin(I[:20], (Y, R)), B, I[:20]); a0 = -2.4 + ease(k / 50) * 5.5; P = [(64 + 34 * cos(a0 - j * .16) * (1 - k / 90), 22 + 20 * sin(a0 - j * .16) * (1 - k / 90)) for j in range(12)]; cord(I, P, f * .3, 2)
        if 0 <= hit < 12: [line(I, 64 + cos(a) * (8 + hit * 4), 21 + sin(a) * (5 + hit * 3), 64 + cos(a) * (13 + hit * 6), 21 + sin(a) * (8 + hit * 4), Y) for a in np.arange(.2, 6.2, .5)]
        if hit in (0, 1): I[:] = Y
        return shake(I, 1 if 0 <= hit < 5 else 0, f), 0
    k = f - 78; hz = 46; stars(I, f, 5 + w, 50, hz); y = 19 - 3 * ease(k / 20) * (1 if k < 20 else 0) + (2 * sin(k * 1.2) * math.exp(-k * .06)); ball(I, 64, y, 14); X = [12, 38, 64, 90, 116]; I[hz:] = B
    for i, x in enumerate(X):
        if i < w: tw = (2.2 * math.exp(-k * .04) if i == w - 1 else .3 * math.exp(-k * .05)); cord(I, hang(64 + (i - 2) * 4, y + 9, x, hz - 5, 0, 16, tw, k * 2), k * .2 if i == w - 1 else 0, 1 + (i == w - 1 and k < 40))
        if i < w or k // 3 % 2: pass
    I[hz] = G; [island(I, x, hz, 10, 6 + (i % 2) * 2, G if i < w else R, B, i + 2, Y if i < w else None) for i, x in enumerate(X)]; deep(I, hz, f, .003, 26); x = X[w - 1]; q = clamp((k - 14) / 40)
    if w == 1:                                                                           # the water leaves the stair
        for j in range(5): I[hz - 5 + j, x - 5 + j:x + 5] = Y if j % 2 else B
        [dot(I, x + r.uniform(-12, 12), hz + 1 + (k * .5 + r.random() * 16) % 16, Y) for i in range(18)]
    if w == 2: [M.art(I, "Y.Y .Y." if (k // 3 + i) % 2 else ".Y. Y.Y", x + (i % 7 - 3) * 6 * q * (1 + q) + sin(k * .1 + i) * 3, hz - 8 - q * (12 + i * 1.9), dict(Y=Y)) for i in range(14)]                          # all the birds of the rock
    if w == 3: [(I.__setitem__(ell(x + a, hz + b, 1.6, 1.4), Y), k // 4 % 3 == i % 3 and I.__setitem__(rim(ell(x + a, hz + b, 3.4, 2.8)), G)) for i, (a, b) in enumerate(((-9, -1), (-4, -6), (3, -7), (8, -2), (-13, -4), (13, -5), (0, -2))) if k > 14 + i * 7]
    if w == 4:                                                                           # her horn
        h = poly([(x - 15, hz - 9), (x + 13, hz - 9), (x + 9, hz), (x - 12, hz)]); I[rim(h)] = B; I[h] = Y; I[h & (yy > hz - 5)] = R; [I.__setitem__((slice(hz - 18, hz - 9), slice(x + a, x + a + 4)), R) for a in (-8, 0)]; [I.__setitem__(ell(x - 6 + j * 2 + k * .1 * j, hz - 21 - j * 2.4, 1.4 + j * .5) & CHK, Y) for j in range(int(q * 7))]
        for a in (.0, .5): v = ((k * .02 + a) % 1); 20 < k and I.__setitem__(rim(ell(x, hz - 12, 5 + v * 46, 4 + v * 30)) & (yy < hz) & (TX > v), Y)
    if w == 5:                                                                           # and the mountain sits down
        c = poly([(x - 13, hz), (x - 4, hz - 13), (x + 4, hz - 13), (x + 13, hz)]); I[c] = R; I[c & CHK & (xx > x)] = B; v = 1 - q
        for i in range(30): u = (k * .03 + r.random()) % 1; v > .05 and dot(I, x + r.uniform(-12, 12) * u * v, hz - 13 - 24 * v * u * (2 - 2 * u) * 1.6, Y if i % 2 else R)
        for j in range(6): I[ell(x - j * 4 * q, hz - 17 - j * 3.4 * q, 2 + j * .5) & CHK] = Y if q > .3 else B
    return I, 0
# ================================================================ THE SEA GOES OUT
ISL = [(18, 15, 7, 2), (52, 9, 5, 4), (92, 18, 10, 3), (134, 11, 6, 6), (172, 14, 8, 5), (214, 17, 9, 7), (250, 10, 6, 8)]
def seabed(I, cx, base, lev, f, lit=True):
    """islands on their stalks.  base: the row where the sea used to stand; lev: where it stands now"""
    fl = 57 + 3 * np.sin((xx + cx) * .05) + 1.5 * np.sin((xx + cx) * .13)
    for x, w, h, sd in ISL:
        x -= cx
        if -30 < x < 158:
            s = (np.abs(xx - x + 2 * np.sin(yy * .3 + sd)) < w * .28 + np.maximum(0, base + 6 - yy) * .5 + np.maximum(0, yy - 50) * .5) & (yy > base - 1) & (yy < 60); I[rim(s) & (yy > base)] = B; I[s] = R; I[s & ((yy + sd) % 5 == 0)] = B; I[s & (xx < x - w * .1)] = np.where(CHK, Y, R)[s & (xx < x - w * .1)]; island(I, x, base + 1, w, h, G, B, sd, Y)
            if sd == 3: tower(I, int(x + 3), base - h + 2, 3, base - h - 9, True)
            if sd == 7: I[ell(x, base - h + 1, 4, 3) & (yy < base - h + 2)] = R
    b = yy > fl; I[b] = Y; I[b & (np.sin((xx + cx) * .2 + yy * 1.3) > .8)] = R; e = b & ~np.roll(b, 1, 0); I[e] = B
    x = 112 - cx; h = poly([(x - 13, 52), (x + 6, 47), (x + 13, 53), (x + 9, 58), (x - 9, 59)]); I[rim(h)] = B; I[h] = R; I[h & (yy % 3 == 0)] = B; line(I, x, 48, x + 5, 36, R)                                  # the wreck one fished over
    x = 193 - cx
    for i in range(6): q = rim(ell(x + i * 5, 58, 4, 9 - abs(i - 2))) & (yy < 58); I[q] = Y                                                                                               # and what was down there
    if lev < 63: w = yy > lev + np.sin(xx * .15 + f * .2) * .8; k = I[w]; I[w] = np.where(CHK[w], B, np.where(k == B, B, G)); e = w & ~np.roll(w, 1, 0); I[e] = Y
def ebbfilm(f, n):
    I = new(); stars(I, f, 5, 50, 40)
    if f < 100:                                                                          # one breath into the shell
        ball(I, 100, 16, 10); hz = 42; I[hz] = G; deep(I, hz, 40 - f * .5 if f > 40 else f, .004, 30); t = ease((f - 40) / 60); g = yy > 48 - 5 * np.clip((60 - xx) / 60., -1, 1) + t * 0; I[g] = Y; I[g & (TX > .9)] = R; e = g & ~np.roll(g, 1, 0); I[e] = Y; d = g & (xx > 128 - t * 80) ; I[d & (np.sin(xx * .5 + yy) > .7)] = R; blower(I, 34, 57, 2, True)
        for q in (0, .33, .66): v = (f * .02 + q) % 1; f > 14 and I.__setitem__(rim(ell(56, 42, 4 + v * 90, 3 + v * 60)) & (TX > v), Y)
        return I, 0
    k = f - 100; ball(I, 104, 13, 9); lev = lerp(27, 66, ease(k / 130)); cx = 0 if k < 120 else ease((k - 120) / 125) * 140; seabed(I, cx, 27, lev, f)
    if lev < 62: r = random.Random(3); [(dot(I, x, y, Y), dot(I, x + 1, y, Y)) for x, y in ((r.randint(0, 127), lev + 3 + r.uniform(0, 30) * (1 - k / 140)) for _ in range(14)) if y < 60]
    if k > 130: x = 60 + (k - 130) * .1; merrin(I, x, 61, 1 if k // 5 % 2 else 0, 3)
    return I, 0
# ================================================================ THE TWO ENDS
def people(I, L):
    for n, x, y in L: stamp(I, n, x, y)
CRED_T = [('THE MOON KEEPS TO ITS ROPE.', ''), ('THE SEA KEEPS TO ITS SHORE.', ''), ('AND THERE IS ALWAYS', 'A LITTLE MORE OF IT.')]
def credits(I, k, L, y=50, c=Y, bg=B):
    i = k // 62
    if i < len(L): cap(I, k % 62, 2, *[q for q in L[i] if q], y=y, c=c, bg=bg, speed=2.2)
def endtie(f, n):
    if f < 90: return moor_end(f, True)
    I = new()
    if f < 210:                                                                          # it comes back, with all that belongs in it
        k = f - 90; stars(I, f, 5, 40, 40); ball(I, 104, 13, 9); lev = lerp(66, 27, ease((k - 10) / 95)); seabed(I, 0, 27, lev, f)
        if lev < 60: x = -30 + k * 1.3; y = min(60, lev + 14); m = ell(x, y, 15, 5) | poly([(x - 12, y), (x - 24, y - 5), (x - 21, y), (x - 24, y + 5)]); m &= yy > lev; I[rim(m)] = B; I[m] = G; dot(I, x + 9, y - 1, Y)
        return I, 0
    if f < 430:                                                                          # morning.  Somebody is coming home
        k = f - 210; I[:] = 1; I[TX < np.clip((30 - yy) / 40., 0, 1) * .8] = 0; hz = 30; sy = 32 - 14 * ease(k / 160); I[ell(66, sy, 9) & (yy < hz)] = 3; [I.__setitem__((np.abs(yy - v) < 1) & (np.abs(xx - 66) < 8), 1) for v in (hz - 3, hz - 7) if sy > 20]; I[hz:] = 1; I[hz] = 0
        r = random.Random(5)
        for i in range(36): v = (r.random() + k * .004) % 1; j = hz + 1 + v * v * 33; x = r.uniform(-10, 128); line(I, x, j, x + 1 + v * 6, j, 0 if i % 3 else 2)
        for v in range(hz + 1, 60): (v + k // 4) % 3 and line(I, 66 - 2 - (v - hz) * .2 + sin(v + k * .2) * 2, v, 66 + 2 + (v - hz) * .2 + sin(v + k * .2) * 2, v, 3)
        t = ease(k / 170); x, y = lerp(86, 70, t), lerp(hz + 2, 52, t); s = lerp(.22, 1.05, t); sboat(I, x, y + sin(k * .15), s, .07 * sin(k * .15), True, True, -1); p = poly([(-2, 47), (34, 47), (34, 51), (-2, 51)]); I[rim(p)] = 2; I[p] = 3; [I.__setitem__((slice(51, 62), slice(a, a + 2)), 2) for a in (6, 18, 30)]
        stamp(I, 'NAN', 12, 47); stamp(I, 'BRANN', 26, 47 - (k > 120 and k // 5 % 2)); k > 40 and bird2(I, 64 + 46 * cos(k * .05), 14 + 5 * sin(k * .1), k)
        return I, 1
    k = f - 430; I = game(f, False, 20 + k // 12, still=1.); boat(I, f, False, 0, trim=1, wake=True); b = A.bird(k // 4 & 1); sheet(I, np.roll(b, (-6, int(24 * sin(k * .04))), (0, 1)), False); I[56:] = 2
    if k < 190: credits(I, k, CRED_T, y=6 if 0 else 57 if k < 124 else 50, c=0, bg=2)
    else: big = 'HALCYON'; logo(I, [0] * 7, (k - 190) * 5, (0, 0, 2, 2)); subtitle(I, (k - 200) * .5, 0, 2, True); say(I, 'FOR THE VZ200 AND VZ300', 18, 58, 0)
    return I, 1
def bird2(I, x, y, f): M.art(I, "2...2 .2.2. ..2.." if f // 4 % 2 else "..... 22.22 ..2..", int(x), int(y), {'2': 2})
def moor_end(f, tie):
    I = new(); I[(M.noise(9, 7, 6) > .62) & (TX > .6)] = R
    if tie: J, c = moor(6, min(f, 77), 78); return J, c
    k = f; ringbig(I, 64, 38, 25, 1, f, 4 if k < 40 else 0, k < 40)
    if k >= 40:
        I[:22] = np.where(np.isin(I[:22], (Y, R)), B, I[:22]); u = (k - 40) / 40; y = 34 - 80 * u * u
        q = ell(64, 38, 25, 18) & ~ell(64, 38, 16.5, 11.5); I[q & (yy < 24)] = G; y > -30 and cord(I, hang(64, y - 30, 64 + 6 * sin(k * .5), y, 0, 14, 7, k), f, 2)
    return I, 0
CRED_G = [('SHE WAS NEVER DANGEROUS.', ''), ('SHE ONLY WANTED TO SEE', 'WHAT ELSE THERE IS.'), ('AND EVERYBODY WALKED OVER', 'TO SAY SO.')]
def endgo(f, n):
    if f < 90: return moor_end(f, False)
    I = new()
    if f < 230:                                                                          # small, and smaller; and the rope after her like the tail of a kite
        k = f - 90; stars(I, f, 5, 70, 63); t = ease(k / 135); x, y, r = lerp(64, 98, t), lerp(24, 10, t), lerp(24, 3, t); cord(I, hang(x - r * .2, y + r * .6, x - 26 * (1 - t * .7) + 6 * sin(k * .08), y + r * .6 + 34 * (1 - t * .75), 0, 22, 5 * (1 - t) + 1.2, k * .5), 0, 2 if t < .5 else 1); ball(I, x, y, r); seabed(I, 0, 40, 99, f)
        x = 38; merrin(I, 20, 63, 0, 1); return I, 0
    if f < 450:                                                                          # hills
        k = f - 230; I[:] = 1; I[TX < np.clip((26 - yy) / 40., 0, 1) * .8] = 0; I[ell(30, 14, 8) ] = 3; cset = np.ones(64, np.uint8); cset[30:] = 0; g = yy >= 30; I[g] = G; h = yy > 30 - 5 * np.sin((xx + 20) * .05) ** 2; cx = k * .12
        for x, w, hh, sd in ISL: x = x * .8 - cx + 6; m = (yy > 40 - (hh + 9) * np.clip(1 - ((xx - x) / (w * 1.6)) ** 2, 0, 1)) & (np.abs(xx - x) < w * 1.6) & (yy >= 30) & (yy < 41); I[m] = Y; I[m & (yy > 36 + sd % 3)] = np.where(CHK, G, Y)[m & (yy > 36 + sd % 3)]; I[rim(m) & (yy >= 30) & (yy < 41)] = B
        for x, w, hh, sd in ISL: x = x * .8 - cx + 6; m = (yy > 30 - (hh + 3) * np.clip(1 - ((xx - x) / (w * .9)) ** 2, 0, 1)) & (np.abs(xx - x) < w * .9) & (yy < 30); I[m] = 1; I[m & CHK] = 2; I[rim(m) & (yy < 30)] = 2; sd == 3 and [I.__setitem__((slice(int(30 - hh - 11), int(30 - hh - 2)), slice(int(x), int(x) + 4)), 0) if 0 < x < 120 else None]
        r = random.Random(4); [M.art(I, ("Y.Y .Y.", "R", "B.B .B.")[i % 3], r.randint(0, 124), r.randint(42, 62), dict(Y=Y, R=R, B=B)) for i in range(40)]
        t = ease(k / 170); L = [('NAN', 30, 58), ('HOB', lerp(-10, 48, t), 52), ('NOB', lerp(140, 62, t), 52), ('UMBER', lerp(-24, 14, t), 50), ('REED', lerp(150, 84, t), 49), ('WICK', lerp(160, 108, t), 54), ('ASH', lerp(170, 120, t), 48)]
        people(I, [(a, x, y - (k // 5 + i) % 2 * (t < .97)) for i, (a, x, y) in enumerate(L) if -8 < x < 136]); merrin(I, 44, 62, 0, 3); x = lerp(150, 58, ease((k - 40) / 150)); stamp(I, 'HAT', x, 62 - (k // 5 % 2) * (x > 59)) if x < 140 else None
        return I, cset
    k = f - 450; cset = np.ones(64, np.uint8); cset[34:] = 0; I[:] = 1; I[TX < np.clip((28 - yy) / 40., 0, 1) * .8] = 0; I[34:] = G; I[33] = 2; r = random.Random(7)                                              # a boat makes a good bench
    [M.art(I, ("Y.Y .Y.", "R", "B.B .B.")[i % 3], r.randint(0, 124), r.randint(38, 48), dict(Y=Y, R=R, B=B)) for i in range(26)]
    h = poly([(40, 34), (88, 33), (80, 44), (48, 44)]); I[rim(h)] = B; I[h] = R; I[h & (yy % 4 == 0)] = B; I[8:33, 63:65] = 2; sw = 2 * sin(k * .05); s = poly([(65, 9), (69 + sw, 12), (80 + sw, 30), (65, 31)]); I[rim(s) & (yy < 33)] = 2; I[s] = 0; I[ell(72 + sw * .5, 24, 3, 2.6)] = 3
    [M.art(I, ".3. 333 .3.", a, 30 - (i % 2), {'3': 3}) for i, a in enumerate((45, 51, 57))]; bird2(I, 61, 4, 0) if k % 60 > 8 else bird2(I, 61, 3, 4); merrin(I, 100, 47, 0, 2); stamp(I, 'NAN', 30, 46); stamp(I, 'HAT', 18, 47); I[48:] = B
    if k < 190: credits(I, k, CRED_G, y=50, c=Y, bg=B)
    else: J = new(1); logo(J, [0] * 7, (k - 190) * 5, (0, 0, 2, 2)); subtitle(J, (k - 200) * .5, 0, 2, True); q = J != 1; I[:27][q[:27]] = J[:27][q[:27]]; say(I, 'FOR THE VZ200 AND VZ300', 18, 54, Y)
    return I, cset
# ================================================================ THE SOUND TEST (which: 0 the speaker, 1 the cassette socket, 2 both)
HEARD = [(0, 60, 'LOW NOTES'), (60, 116, 'HIGH NOTES'), (116, 206, 'FOUR VOICES'), (206, 252, 'DRUMS'), (252, 325, 'THE SEA, AND A WHALE'), (325, 350, 'AND NOW THE GAME ITSELF')]
def test(w, f, n):
    I = new(); say(I, 'SOUND TEST', None, 2, Y); I[9] = R; sp, ca = w != 1, w != 0; b = f % 12 / 12.; on = f < 325
    q = poly([(42, 32), (86, 32), (94, 42), (34, 42)]); I[rim(q)] = B; I[q] = Y; I[q & (yy > 39)] = G                            # the machine
    for j in range(3): I[33 + j * 2, 46 + (j & 1):83:3] = B
    m = ell(20, 27, 13, 9.5); I[m] = Y if sp else R; I[ell(20, 27, 10.5, 7.6)] = B; r = 5.5 + (1.2 * sin(f * 1.9) if sp and on else 0); I[ell(20, 27, r, r * .68)] = Y if sp else R; I[ell(20, 27, 2, 1.4)] = B   # its own speaker
    c = Y if ca else R; q = (np.abs(xx - 108) < 14.5) & (np.abs(yy - 27) < 8.5); I[q] = c; I[q & (np.abs(xx - 108) < 11) & (np.abs(yy - 26) < 4)] = B                      # a cassette, and a lead to it
    for a in (102, 114):
        I[ell(a, 26, 3.4, 2.6)] = c; t = f * .25 if ca and on else 0; line(I, a - 1.5 * cos(t), 26 - 1.2 * sin(t), a + 1.5 * cos(t), 26 + 1.2 * sin(t), B)
    I[32:34, 102:115] = B; cord(I, hang(88, 36, 106, 36, 5, 10), f * .5 if ca and on else 0, 1, (c, B if ca and on else c))
    for k in range(3):                                                                    # it comes out here
        v = (b + k / 3) % 1; z = 11 + v * 24
        if sp and on: q = rim(ell(20, 27, z + 3, (z + 3) * .7)) & (xx > 20 + z * .6) & (xx < 60) & (yy < 32) & (yy > 18); I[q & (TX > v * .8)] = G
        if ca and on: q = rim(ell(108, 27, z + 5, (z + 5) * .7)) & (xx < 108 - z * .7) & (xx > 66) & (yy < 32) & (yy > 18); I[q & (TX > v * .8)] = G
    for a, e, s in HEARD:
        if a <= f < e: say(I, s, None, 12, Y)
    for k, s in enumerate(('1 SPEAKER', '2 CASSETTE', '3 BOTH')):
        x = (3, 47, 95)[k]; ww = len(s) * 4 + 3
        if k == w: I[44:53, x - 1:x + ww] = Y; say(I, s, x + 1, 46, B)
        else: say(I, s, x + 1, 46, G)
    say(I, 'SPACE: TO THE TITLE', None, 57, Y); return I, 0
ATTRACT = [('rope', rope, 850), ('title', title, 600), ('titlego', functools.partial(title, words='SPACE:SAIL ON  N:NEW'), 600), ('moorings', moorings, 880), ('howto', howto, 600)] + [('sound%d' % w, functools.partial(test, w), 350) for w in (0, 1, 2)]
FILMS = [('moor%d' % w, functools.partial(moor, w), 190) for w in (1, 2, 3, 4, 5)] + [('ebb', ebbfilm, 360), ('endtie', endtie, 680), ('endgo', endgo, 700)]
if __name__ == '__main__':
    from PIL import Image
    for n, fn, c in ATTRACT + FILMS:
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        t = []
        for i in range(30):
            I, s = fn(int(i * (c - 1) / 29), c); s = np.full(64, s) if np.isscalar(s) else s; J = np.stack([M.PAL[int(s[y])][I[y]] for y in range(64)]); J = np.pad(np.repeat(np.repeat(J, 3, 0), 2, 1), ((2, 2), (2, 2), (0, 0))); t.append(J)
        Image.fromarray(np.concatenate([np.concatenate(t[i:i + 6], 1) for i in range(0, 30, 6)]).astype(np.uint8)).save('build/look_film_%s.png' % n)
