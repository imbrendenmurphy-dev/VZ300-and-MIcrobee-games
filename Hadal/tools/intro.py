"""The intro, how it is played, the story of the hum, and the six who keep the way.  Films for tools/cine.py.  py tools/intro.py CLIP [STEP] -> build/intro_CLIP.png"""
from scene import *
import film as F, cine as C, coast as K, ours, foes
from paint import FONT
CLIPS = [('intro', 900), ('howto', 800), ('hum', 560), ('wardens', 648)]
def words(a, i, *L):
    for t0, t1, y, s, *c in L:
        if t0 < i < t1: C.text(a, s, None, y, *(c or (1,)))
def add(a, tone, order=(2, 0, 1)): v = ramp(np.clip(tone, 0, 1), X, Y, order); k = tone > .03; a[k] = v[k]
def zoomed(rows, s, cx, cy):
    """letters s times as big, about (cx, cy) -> where"""
    m = np.array(rows, bool); h, w = m.shape; u = np.floor((X - cx) / s + w / 2).astype(int); v = np.floor((Y - cy) / s + h / 2).astype(int); k = (u >= 0) & (u < w) & (v >= 0) & (v < h); return k & m[np.clip(v, 0, h - 1), np.clip(u, 0, w - 1)]
def letters(s): m = np.zeros((5, len(s) * 4 - 1), bool); [m.__setitem__((r, i * 4 + k), True) for i, ch in enumerate(s) for r, d in enumerate(FONT[ch]) for k in range(3) if int(d) >> (2 - k) & 1]; return m
# ================================================================ the intro
def sea(a, i, hz, sp=1.):
    """low over the water at night, towards the light"""
    d = Y - hz; w = d > 0; z = 300 / np.maximum(d + 2.2, 1); u = (X - 64) * z / 60; v = z * .8 + i * .75 * sp
    h = np.sin(v * .9 + 1.3 * np.sin(u * .35)) + .7 * np.sin(v * .53 + u * .6 + i * .05) + .5 * np.sin(u * 1.3 - v * .31 - i * .04) + 1.1 * (noise(u * 1.1 + 40, v * 1.4) - .5); near = np.clip(d / 34, 0, 1)
    t = np.clip(.16 + .17 * h * (.35 + near), .02, .8); moon = np.exp(-((X - 92) / (4 + d * .55)) ** 2) * np.clip(h + .35, 0, 1) * .75; t = t + moon; a[w] = ramp(np.clip(t, 0, 1), X, Y)[w]; a[(d > 0) & (d < 1.1)] = 0; return w
def coast(a, i, hz, s, lit):
    """the moon, and the light at the edge of the land; s: how near.  Its beam goes round, and once in a turn looks at us"""
    T = K.light(); h = 15 * s; K.sky(T, i, hz, 96, hz - 22, 9.5); K.headland(T, -40, 30, hz, 7 * s, 5); an = i * .075 - 2.2; x = 40 - 4 * s; K.beam(T, i, x, hz - 3 * s - h * 1.1, an, lit, hz + 1, .7 + .4 * s); K.rocks(T, i, x + 3 * s, hz + 1, 17 * s, 4.4 * s); K.lighthouse(T, i, x, hz - 2.4 * s, h, lit, an, 1); b = K.dots(T); m = Y < hz + 1; a[m] = b[m]
def fall(i, t, sp):
    """straight down between the walls: t how far"""
    cx, cy = 64 + 15 * np.sin(t * .021), 28 + 7 * np.sin(t * .027 + 1); dx, dy = X - cx, (Y - cy) * 1.5; r = np.hypot(dx, dy) + .01; an = np.arctan2(dy, dx) + .16 * np.sin(t * .012); z = 520 / (r + 3); v = z * .42 + t * .42; per = 14 / np.pi
    n = .5 * (fbm(an * per + 40, v / 2.2) + fbm((an + 2 * np.pi) * per + 40, v / 2.2)) if False else fbm(np.cos(an) * 5 + 40, np.sin(an) * 5 + v / 3.1, 4); ridge = 1 - np.abs(2 * n - 1); led = (v % 7 < 1.1) * .32; near = np.clip((r - 7) / 46, 0, 1)
    lump = 1 + .34 * (fbm(np.cos(an) * 2.3 + 9, np.sin(an) * 2.3 + v / 9) - .5); near = np.clip((r * lump - 9) / 44, 0, 1); return np.clip((ridge ** 2.2 * 1.05 + led - .22) * near ** .8 * 1.2, 0, 1), cx, cy
def bubbles(a, i, n, sp, seed=0):
    for k in range(int(n)):
        x = (k * 61.3 + seed) % 128 + 3 * np.sin(i * .2 + k); y = 60 - (i * sp * (1 + k % 3 * .4) + k * 23.7) % 70; r = k % 4
        for dx, dy in (((0, 0),), ((0, 0), (1, 0)), ((0, 1), (1, 0), (2, 0), (3, 1), (1, 2), (2, 2)), ((0, 0),))[r]:
            if 0 <= y + dy < H and 0 <= x + dx < W: a[int(y + dy), int(x + dx)] = 1
def ahead(a, i, s, x, y):
    """our boat from in front, s its size"""
    e = np.hypot((X - x) / 1.5, Y - y) / s
    for k in range(3): an = i * .3 + k * 2.094; q = (np.abs((X - x) / 1.5 * np.sin(an) - (Y - y) * np.cos(an)) < 1.3 * s) & (e < 12.5); rimmed(a, q, np.full((H, W), .3))
    for sg in (-1, 1): f = (np.abs(Y - y - 1.5 * s) < 1.1 * s) & ((X - x) / 1.5 * sg > 0) & ((X - x) / 1.5 * sg < 15 * s); rimmed(a, f, np.where(Y < y + 1.5 * s, .9, .35))
    t = (np.abs(X - x) / 1.5 < 3.6 * s) & (Y < y) & (Y > y - 14 * s); rimmed(a, t, np.clip(.8 - (X - x) / (12 * s), .1, 1)); a[(np.abs(X - x) / 1.5 < 2.6 * s) & (np.abs(Y - y + 13 * s) < .9 * s)] = 3
    ball(a, x, y, 13.5 * s, 9 * s, 1., -.4, -.7, .2); a[(e > 7.6) & (e < 8.2)] = 2
    for k in range(6): an = k * 1.047 + .5; b = np.hypot((X - x) / 1.5 - 6.6 * s * np.cos(an), Y - y - 6.6 * s * np.sin(an)) < .7 * s; a[b] = 1
    a[e < 4.7] = 2; a[e < 4.1] = 1; add(a, np.clip(1 - (e - 4) / (13 + 2 * np.sin(i * .5)), 0, 1) ** 2 * .7 * (e > 4.1) * (bayer(X, Y) < .5))
def scales(x, y): u = x / 7.; v = y / 4.; o = (np.floor(v) % 2) * .5; fu, fv = (u + o) % 1 - .5, v % 1; return np.clip(.95 - 1.2 * np.hypot(fu * 1.3, fv - .1), 0, 1)
def bigeye(a, i, op, x=80, y=28):
    r = 46.; u, v = (X - x) / (r * 1.25), (Y - y) / (r * .56 * max(op, .02)); m = u * u + np.abs(v) ** 1.5 < 1; a[grow(grow(m)) & ~m] = 2; e = np.hypot((X - x + 5 + 2 * np.sin(i * .05)) / 1.5, Y - y); an = np.arctan2(Y - y, (X - x + 5) / 1.5); a[m] = ramp(np.clip(.86 - .5 * np.abs(v) - .25 * (fbm(X / 5, Y / 3) > .6), 0, 1), X, Y)[m]
    iris = m & (e < 18); a[iris] = 3; a[iris & (np.sin(an * 22 + .3 * np.sin(e)) > .35) & (e > 8)] = 1; a[iris & (e > 16.6)] = 2; a[m & (np.abs((X - x + 5) / 1.5) < 2.5 + 1.5 * np.sin(i * .06) ** 2) & (np.abs(Y - y) < 13)] = 2; a[m & (np.hypot((X - x - 4) / 1.5, Y - y + 7) < 2.4)] = 1
LTR = None
def split():
    """the five letters of the title's own lettering, each by itself"""
    global LTR
    if LTR is None:
        G = np.array([np.asarray(F.LG[y]) for y in range(24)], bool); full = G.any(0); LTR = []; n = G.shape[1]; x = 0; runs = []
        while x < n:
            if full[x]:
                b = x
                while x < n and full[x]: x += 1
                runs.append((b, x))
            x += 1
        if len(runs) != 5: runs = [(round(n * k / 5), round(n * (k + 1) / 5)) for k in range(5)]
        LTR = [(b, G[:, b:e]) for b, e in runs]
    return LTR
def intro(i):
    a = dark(); css = 0
    if i < 232:                                                                            # over the sea, and into it
        k = float(smooth(168, 226, i)); hz = 34 - 1.5 * float(smooth(0, 150, i)) + 1.2 * np.sin(i * .045) - 74 * k ** 2.2 + 9 * float(smooth(150, 180, i)); lit = i < 138 or i < 150 and i % 6 < 3
        if hz > -6: sea(a, i, hz, 1.1); coast(a, i, hz, .75 + .95 * (i / 200.) ** 1.3, 1. if lit else .1)
        i > 196 and K.plunge(a, i, i - 196); i > 206 and bubbles(a, i, (i - 206) * 2, 2.3)
        words(a, i, (26, 92, 49, 'THE SEA IS SIX MILES DEEP'), (104, 166, 49, 'NOBODY HAS SEEN THE FLOOR'))
    elif i < 296:                                                                          # the light stays behind
        t = i - 232; a[:] = ramp(np.clip(.62 * (1 - t / 58.) - Y / 130 + F.rays(i * 3, .8 * (1 - t / 64.)), 0, 1), X, Y + 3 * t); bubbles(a, i, 46 - t * .4, 2.3)
        for k in range(34):                                                                # a shoal gets out of the way
            an = k * 2.4; d = 6 + k % 7 * 3 + max(0, t - 18) ** 1.35 * .9; x, y = 64 + np.cos(an) * d * 1.5, 26 + np.sin(an) * d * .8
            if 0 <= x < W - 3 and 0 <= y < H: a[int(y), int(x):int(x) + 3] = 1; a[int(y), int(x) + (0 if np.cos(an) > 0 else 2)] = 0
    elif i < 548:                                                                          # down, mile after mile
        t = i - 296; far = 1.6 * t + .010 * t * t; tone, cx, cy = fall(i, far, 1.); m, j = divmod(t, 42); css = int(m == 3); o = (2, 1, 0) if css else (2, 0, 1); a[:] = ramp(tone * (1 - .1 * m if m < 5 else .5), X, Y, o)
        s = .5 * 1.105 ** j; z = zoomed(letters(str(m + 1)), s * 1.5, cx + (64 - cx) * min(1, j / 30), cy + (28 - cy) * min(1, j / 30)) if j < 40 else nosol(); z2 = z & (bayer(X, Y) < (1.4 if j < 30 else 1 - (j - 30) / 11)); a[grow(z) & ~z & (j < 30)] = 2; a[z2] = 0 if css else 1
        if t < 40: C.text(a, 'DOWN', None, 3, 1)
        if j < 3 and m: a[bayer(X, Y) < (.75, .45, .2)[j]] = 0 if css else 1
        if t > 236: fade(a, (t - 236) / 15., i)
    elif i < 668:                                                                          # one lamp, coming at us
        t = i - 548; motes(a, i, 26); s = .035 * 1.0305 ** t * (1 + max(0, t - 96) * .06); x, y = 64 - 10 * np.cos(t * .035) * (1 - t / 130.), 28 - 5 * np.sin(t * .04) * (1 - t / 130.)
        if t > 8: (ahead(a, i, s, x, y) if s > .16 else add(a, np.clip(1 - np.hypot((X - x) / 1.5, Y - y) / (2 + 9 * s), 0, 1) * 1.3))
        words(a, i, (560, 634, 5, 'ONE LAMP IS LEFT'))
        if t > 106: a[bayer(X, Y) < (t - 106) / 11.] = 1
    elif i < 790:                                                                          # what it finds
        t = i - 668; sx, sy = 4 + 10 * float(smooth(0, 40, t)) - 5 * float(smooth(74, 84, t)), 24 + 2 * np.sin(i * .09); up = .30 * np.sin(t * .07 + 1.7); b = (X > sx + 21) & (np.abs(Y - sy - 6 - (X - sx - 21) * up) < 2 + (X - sx - 21) * .27); op = float(smooth(56, 72, t)) * (1 - .9 * (100 < t < 104)); body = np.hypot((X - 92) / 66, (Y - 28) / 44) < 1
        a[body] = ramp(np.clip(scales(X + 2 * np.sin(Y / 9), Y) * .22, 0, 1), X, Y)[body]; k = b & body; a[k] = ramp(np.clip(scales(X + 2 * np.sin(Y / 9), Y) * 1.15, 0, 1), X, Y)[k]; k = b & ~body & (bayer(X, Y) < .4); a[k] = 1
        if op > .02: bigeye(a, i, op, 84 + (np.random.default_rng(i).integers(-1, 2) if 56 < t < 78 else 0))
        C.sub(a, sx, sy, t=i); motes(a, i, 20); words(a, i, (752, 786, 3, 'IT SEES YOU'))
        if t < 7: a[bayer(X, Y) < 1 - t / 7.] = 1
    elif i < 812:                                                                          # and shuts its mouth
        t = i - 790; bigeye(a, i, 1.); g = 30 * (t / 9.) ** 2 if t < 9 else 30
        C.sub(a, 9 + t // 2, 24 + 2 * np.sin(i * .09), t=i)
        for sg in (0, 1): d = (Y if sg == 0 else H - 1 - Y); tooth = d < g - 2 - 15 * np.abs(((X + 9 * sg) / 18.) % 1 - .5) * 2 + 7; a[grow(tooth) & ~tooth] = 2; a[tooth] = ramp(np.clip(1.05 - .035 * (g - d) - .5 * np.abs(((X + 9 * sg) / 18.) % 1 - .5), .1, 1), X, Y)[tooth]
        if t >= 9: a[:] = 2; t < 11 and a.__setitem__(bayer(X, Y) < .8, 1)
    else:                                                                                  # its name, letter by letter
        t = i - 812; L = split(); hit = [6 + 9 * k for k in range(5)]; shake = max([0] + [3 - (t - h) for h in hit if 0 <= t - h < 3]); T = F.title((i - 900) % 200)[0]
        if t < 60:
            for k, (x0, g) in enumerate(L):
                q = t - hit[k]
                if q < -5: continue
                s = 1 if q >= 0 else 1 + .34 * (-q) ** 1.35; cx, cy = 8 + x0 + g.shape[1] / 2, 20 + (shake * (-1) ** t if q >= 0 else 0); m = zoomed(g, s, cx, cy); a[grow(m)] = 2; tone = np.clip(1.05 - (Y - 8) / 27 + .7 * (0 <= q < 4), .32, 1); a[m] = ramp(tone, X, Y)[m]
                if 0 <= q < 9:                                                             # sparks where it lands
                    for z in range(12): an = z * .55 + k; x, y = cx + np.cos(an) * (8 + q * 3.2), 31 - abs(np.sin(an)) * q * 1.6 + q * q * .22; 0 <= x < W and 0 <= y < H and a.__setitem__((int(y), int(x)), 1)
            if any(t == h for h in hit): a[(bayer(X, Y) < .3) & (a == 2)] = 0
        else: a = T.copy(); q = np.zeros((H, W), bool); q[8:32] = True; b = (np.random.default_rng(9).random((H, W)) < 1 - (t - 60) / 26.) & ~q; a[b] = 2
        if 58 <= t < 63: a[bayer(X, Y) < (.95, .8, .55, .3, .15)[t - 58]] = 1
    fade(a, 1 - smooth(0, 22, i), i); return a.astype(np.uint8), css
# ================================================================ how it is played
def key(a, x, y, s, down, w=None):
    w = w or 4 * len(s) + 7; m = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + 11); e = m & ((X < x + 1) | (X >= x + w - 1) | (Y < y + 1) | (Y >= y + 10)); a[grow(m)] = 2; a[e] = 1; dy = 1 if down else 0
    if down: a[m & ~e] = 1
    elif True: a[m & (Y >= y + 9)] = 0
    C._text(a, s, x + (w - 4 * len(s) + 1) // 2, y + 3, 2 if down else 1, 1, None)
def stick(a, x, y, dx, dy, fire):
    b = (np.abs(X - x) < 9) & (np.abs(Y - y - 6) < 3); rimmed(a, b, np.full((H, W), .4)); tube(a, [(x, y + 3), (x + dx * 3, y - 5 + dy)], 2.2); a[np.hypot((X - x - dx * 3) / 1.5, Y - y + 6 - dy) < 2.6] = 1; a[(np.abs(X - x - 6) < 1.6) & (np.abs(Y - y - 3) < 1)] = 1 if fire else 3
def blit(a, g, x, y):
    for j in range(g.shape[0]):
        for k in range(g.shape[1]):
            if g[j, k] != 255 and 0 <= x + k < W and 0 <= y + j < H: a[y + j, x + k] = g[j, k]
def shot(a, x, y): x, y = int(x), int(y); 0 <= y < H - 1 and (a.__setitem__((slice(y, y + 2), slice(max(0, x), max(0, min(W, x + 4)))), 1))
def water(i): a = dark(); a[:] = ramp(np.clip(.05 + .1 * np.clip(np.sin((X + Y * .8) / 9 + i * .03) - .5, 0, 1) - Y / 900, 0, 1), X, Y); motes(a, i, 26); r = 52 + 2 * np.sin((X + i) / 9) + 1.2 * np.sin((X + i) / 3.7); lay(a, Y > r, .5, i); return a
def howto(i):
    import stages as St
    k = (0, 200, 350, 490, 650, 800); s = next(q for q in range(5) if i < k[q + 1]); t = i - k[s]; n = k[s + 1] - k[s]; a = water(i)
    if s == 0:                                                                             # steering
        d = (t - 24) // 34 if t >= 24 else -1; on = d if 0 <= d < 4 and (t - 24) % 34 < 26 else -1; P = [(76, 28)]
        for q in range(t): e = (q - 24) // 34 if q >= 24 else -1; h = 0 <= e < 4 and (q - 24) % 34 < 26; x, y = P[-1]; P.append((x + (.95 if e == 3 else -.95 if e == 2 else 0) * h, y + (-.55 if e == 0 else .55 if e == 1 else 0) * h))
        x, y = P[-1]; C.sub(a, x, y - 4, t=i); [key(a, kx, ky, c, on == q) for q, (kx, ky, c) in enumerate(((17, 12, 'Q'), (17, 25, 'A'), (4, 38, 'M'), (30, 38, ',')))]; C.text(a, 'STEER YOUR BOAT', None, 2, 1)
        if on >= 0: C.text(a, ('UP', 'DOWN', 'LEFT', 'RIGHT')[on], 34 if on < 2 else 46, 15 if on == 0 else 28 if on == 1 else 41, 0)
        if t > 164: C.text(a, 'OR JOYSTICK', 58, 45, 1)
    elif s == 1:                                                                           # the gun
        C.text(a, 'SPACE OR FIRE TO SHOOT', None, 2, 1); y = 22 + 9 * np.sin(t * .05); key(a, 46, 41, 'SPACE', t % 12 < 7, 36)
        for q in range(5):
            x0 = 150 + q * 30 - t * 1.5; yy = 15 + (q * 11) % 21; dead = 30 + 25 * q
            if t < dead: blit(a, foes.QUICK[q % 3][0](t + q * 5, 0), int(x0), int(yy))
            else: burst(a, 150 + q * 30 - dead * 1.5 + 8, yy + 4, t - dead, 8)
        yy = np.interp(t, [0] + [30 + 25 * q - 12 for q in range(5)] + [n], [22] + [15 + (q * 11) % 21 - 1 for q in range(5)] + [22]); C.sub(a, 12, yy, t=i)
        for z in range(9):
            x = 36 + ((t * 5.2 + z * 14) % 92)
            if x < 112: shot(a, x, np.interp(t - (x - 36) / 5.2, [0] + [30 + 25 * q - 12 for q in range(5)] + [n], [22] + [15 + (q * 11) % 21 - 1 for q in range(5)] + [22]) + 5)
    elif s == 2:                                                                           # sonar
        C.text(a, 'S IS YOUR SONAR', None, 2, 1); key(a, 10, 41, 'S', 62 <= t < 74); go = t - 64; R = max(0, go) * 2.6; sx, sy = 40, 22; C.text(a, 'IT CLEARS THE WATER' if t > 76 else 'TOO MANY OF THEM', 34, 44, 0)
        for q in range(9):
            an = q * .72 - 1.2; dd = 66 - min(t, 64) * .42 + (q % 3) * 7; x, y = sx + 22 + np.cos(an) * dd * (1 if np.cos(an) > 0 else .55), 28 + np.sin(an) * dd * (.33 if np.sin(an) > 0 else .16); hit = go - np.hypot(x - sx - 11, (y - sy - 5) * 1.5) / 2.6
            if hit < 0: blit(a, (foes.SLOW if q % 3 == 0 else foes.QUICK)[q % 6][0](t + q * 5, 0), int(x) - 8, int(y) - 5)
            else: burst(a, x, y, hit, 7)
        for q in range(14):
            x, y = 118 - (t * 1.1 + q * 17) % 84, 12 + (q * 13) % 30
            if go < 0 or np.hypot(x - sx - 11, (y - sy - 5) * 1.5) > R: a[np.hypot((X - x) / 1.4, Y - y) < 1.5] = 3
        C.sub(a, sx, sy, t=i)
        if go > 0: e = np.hypot(X - sx - 11, (Y - sy - 5) * 1.5); a[np.abs(e - R) < 1.6] = 1; a[np.abs(e - R * .8) < .8] = 0
    elif s == 3:                                                                           # the one at the end
        q = St.reel.one(0, '1', (t + 30) % 400); a = q[0].astype(np.uint8).copy(); x0, y0, x1, y1 = q[3]; ty = (y0 + y1) / 2 if x0 < 255 else 20
        if not hasattr(howto, 'Y'):
            L = [20.]
            for j in range(n): b = St.reel.one(0, '1', (j + 30) % 400)[3]; L.append(L[-1] + ((b[1] + b[3]) / 2 - L[-1]) * .15 if b[0] < 255 else L[-1])
            howto.Y = L
        yy = howto.Y[t]; C.sub(a, 4, yy - 5, t=i)
        for z in range(2): x = 27 + (t * 4 + z * 12) % 24; shot(a, x, yy)
        if x0 < 255 and t % 9 < 5: a[np.abs(np.hypot((X - (x0 + x1) / 2) / 1.4, Y - ty) - 4 - t % 9 * 1.6) < .8] = 1
        C.text(a, 'RED HURTS YOU', None, 2, 1); C.text(a, 'HIT THEM WHERE IT GLOWS', None, 48, 1)
    else:                                                                                  # two ways
        nn = dict(St.MODS[0].LENS)['e']; import tall; top = 2 * int(round(28 * (1 - float(smooth(60, 116, t))))); a = tall.one(0, 'e', nn - n - 90 + t)[0][top:top + 56].astype(np.uint8).copy(); C.sub(a, 14, 24 - 8 * np.sin(np.pi * float(smooth(50, 126, t))), t=i)    # (the place is two screens high: up from its lower half)
        if t < 70: C.text(a, 'YOU CHOOSE THE WAY', None, 1, 1)
    fade(a, 1 - smooth(0, 9, t), i); fade(a, smooth(n - 10, n - 1, t), i); return a, 0
# ================================================================ the story: the hum
def hull(a, x, y, s, tilt=0., lamps=True):
    c, q = np.cos(tilt), np.sin(tilt); u, v = ((X - x) * c + (Y - y) * 1.5 * q) / s, (-(X - x) * q + (Y - y) * 1.5 * c) / s; b = (np.abs(u) < 16 - (v + 4) * .55) & (v > -4) & (v < 4); r = ((u > -9) & (u < -1) & (v > -10) & (v <= -4)) | ((np.abs(u + 5) < 1.3) & (v > -16) & (v < -10)) | ((np.abs(u - 9) < .5) & (v > -14) & (v < -4)); m = b | r; a[grow(m) & ~m] = 2; a[m] = ramp(np.where(v < -2.8, .9, .38), X, Y)[m]
    if lamps: a[r & (np.abs(v + 7) < 1) & ((u * 1.3).astype(int) % 2 == 0)] = 1
    return m
def hum(i):
    a = dark(); css = 0
    if i < 190:                                                                            # a bell that nobody rings
        T = K.light(); hz = 34; K.sky(T, i, hz, 100, 10, 8.5); K.headland(T, -60, 34, hz, 8, 9); K.sea(T, i, hz, 1.2); x, y = 46, 38 + 1.5 * np.sin(i * .09); q = .32 * np.sin(i * .13) * float(smooth(30, 70, i)); c, z = np.cos(q), np.sin(q); u, v = (X - x) * c + (Y - y) * 1.5 * z, -(X - x) * z + (Y - y) * 1.5 * c
        for k in range(4): r = (i * .8 + k * 22) % 88; e = np.hypot(X - x, (Y - 41) * 4.2); T += .75 * (np.abs(e - r) < 1.8 + r * .02) * (Y > hz + .5) * (1 - r / 92) * float(smooth(30, 60, i))
        a = K.dots(T)
        fr = (np.abs(np.abs(u) - (v + 34) * .24) < 1) & (v > -32) & (v < 0) | (np.abs(v + 12) < .8) & (np.abs(u) < 6); rimmed(a, fr, np.full((H, W), .8)); bell = (np.abs(u - 2 * np.sin(i * .26)) < 2 + (v + 27) * .33) & (v > -27) & (v < -14); rimmed(a, bell, np.clip(.8 - u * .08, .2, 1)); fl = (np.abs(u) < 12 - np.abs(v - 3) * .8) & (np.abs(v - 2) < 5); rimmed(a, fl, np.clip(.8 - v * .12, .1, 1)); a[np.hypot(u, v + 33) < 2.2] = 1 if i % 50 < 25 else 0
        words(a, i, (22, 100, 2, 'THE BELLS RANG'), (52, 100, 49, 'THERE WAS NO WIND'), (112, 184, 49, 'IT CAME FROM BELOW'))
    elif i < 380:                                                                          # the fleet goes to look
        t = i - 190; T = K.light(); hz = 25; K.sky(T, i, hz, 106, 8, 6.5); S_ = ((16, .55, 128), (50, .78, 108), (92, 1.1, 84)); glow = float(smooth(40, 130, t))
        for k, (x0, s, t0) in enumerate(S_): t < t0 + 6 and K.beam(T, i, x0 + t * .12 - 5 * s, hz - 7 * s, 1.2 + .9 * np.sin(t * .05 + k * 2), .8, hz + 1, .6 * s)
        K.sea(T, i, hz, .8); e = np.hypot((X - 70) / 2.1, (Y - 46) * 1.5); T += (Y > hz + 1) * glow * (.75 * np.exp(-e / 13) + .5 * (np.sin(e * .55 - t * .22) > .72) * np.exp(-e / 26)); a = K.dots(T)
        for k, (x0, s, t0) in enumerate(S_):
            g = max(0, t - t0); x = x0 + t * .12; wl = hz + 1 + 4 * k; w = float(smooth(0, 60, g)); f = a.copy(); m = grow(hull(f, x, wl - 2.5 * s + .9 * np.sin(i * .08 + k) + g * .42 * w, s, -1.05 * w, g < 34)); m &= Y < wl + .7 * np.sin(X / 4 + i * .2); a[m] = f[m]; fo = (np.abs(Y - wl) < 1) & (np.abs(X - x) < 18 * s * (1 - .8 * w)) & (g < 70); a[fo & (noise(X / 2 + i * .3, k) > .35)] = 1
            for z in range(16): u = (t * 1.3 + z * 7) % 26; 6 < g < 78 and a.__setitem__((int(np.clip(wl - np.sin(u / 26 * np.pi) * (3 + z % 4), 0, 55)), int(np.clip(x + (z - 8) * 1.6 * s * (1 - .5 * w), 0, 127))), 1)
        words(a, i, (204, 276, 49, 'A FLEET WENT OUT TO SEE'), (292, 372, 49, 'THE FLEET WENT DOWN'))
    else:                                                                                  # where all the lights are
        t = i - 380; z = 1 + 1.5 * float(smooth(0, 180, t)) ** 1.5; rr = np.hypot((X - 64) / 1.5, (Y - 30) / .55) / z; aa = np.arctan2((Y - 30) / .55, (X - 64) / 1.5); a[:] = ramp(np.clip(.62 * np.exp(-rr / 15.) * (.55 + .45 * np.sin(2 * aa - 2.1 * np.log(rr + 1.5) * 2 - t * .045)) + .10 * np.exp(-rr / 34), 0, 1), X, Y)
        for k in range(420):
            r = (4 + (k * 7.31) % 62) * z; an = k * 2.39996 * 1.9098593 % (2 * np.pi) + np.sin(k * 12.9898) ** 5 + .55 * np.log(r / z + 1) * 3 + t * .9 / (r / z + 9); x, y = 64 + np.cos(an) * r, 30 + np.sin(an) * r * .36
            if 0 <= x < W - 1 and 0 <= y < H and (t + k * 3) % 23 > 1: a[int(y), int(x)] = 1 if k % 3 else 0; k % 7 == 0 and a.__setitem__((int(y), int(x) + 1), 1)
        op = float(smooth(108, 130, t)) * (1 - float(smooth(166, 172, t))); hole = np.hypot((X - 64) / 1.5, (Y - 30) / .6) < 7.5 * z; a[hole] = 2; op > .03 and C.eye(a, 64, 30, op, i, 7.5 * z)
        words(a, i, (394, 470, 3, 'DOWN THERE IT IS NOT DARK'), (482, 548, 3, 'IT SHINES WITH OUR LAMPS'))
    e = 0 if i < 190 else 190 if i < 380 else 380; n = 190 if i < 380 else 180; fade(a, 1 - smooth(0, 10, i - e), i); fade(a, smooth(n - 10, n - 1, i - e), i); return a, css
# ================================================================ the six
WHO = ['THE LANTERN', 'THE HERMIT', 'THE WORM', 'THE PRISM', 'THE ENGINE', 'THE ONE BELOW']
def wardens(i):
    import stages as St
    m, t = divmod(i, 108); a, _, css, _ = St.reel.one(m, '1', (60, 90, 70, 0, 80, 40)[m] + t); a = a.astype(np.uint8).copy(); c = 0 if css else 1
    if 12 < t < 98: C.text(a, 'MILE ' + C.NUM[m], None if m else 4, 2, c)
    s = WHO[m]; n = min(len(s), max(0, (t - 18) // 2)); x0 = 4
    if 18 < t < 98: C.text(a, s[:n], x0, 47, c) if n else None
    if t < 9: k = np.abs(Y - 28) > t * 3.3; a[k] = 2; a[np.abs(np.abs(Y - 28) - t * 3.3) < 1] = c
    fade(a, smooth(98, 107, t), i); return a, int(css)
def one(c, i): a, css = dict(intro=intro, howto=howto, hum=hum, wardens=wardens)[c](i); return a.astype(np.uint8), css
if __name__ == '__main__':
    import sys; from concurrent.futures import ProcessPoolExecutor; c = sys.argv[1]; st = int(sys.argv[2]) if len(sys.argv) > 2 else 20; a0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b0 = int(sys.argv[4]) if len(sys.argv) > 4 else dict(CLIPS)[c]
    with ProcessPoolExecutor(3) as ex: r = list(ex.map(one, *zip(*[(c, i) for i in range(a0, b0, st)]), chunksize=8))
    png([q[0] for q in r], [q[1] for q in r], (sys.argv[5] if len(sys.argv) > 5 else 'build/intro_%s.png' % c), 7, 1)
