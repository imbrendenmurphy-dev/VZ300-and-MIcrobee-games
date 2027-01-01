"""The mapmaker; the four ages."""
from brush import *
from scenes1 import body, roll, name
def glow(x, y, f, r=95): return np.exp(-(np.hypot(X - x, (V - y) * 1.05) / (r * (1 + .05 * math.sin(f * 1.3) + .04 * math.sin(f * 2.9 + 1)))) ** 2)
def outl(I, m, c=B): I[rim(m)] = c
# ---------------------------------------------------------------- the old man draws, by a candle
def desk(f, n):
    I, c, _ = plate('Desk', f); say(I, 'ONE OLD MAN KNEW BETTER.', f - 20); return I, c
# ---------------------------------------------------------------- what he draws
# ---------------------------------------------------------------- what he draws
def curve(p, n=26):
    p = [p[0]] + list(p) + [p[-1]]; o = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, False): o.append(tuple(.5 * (2 * p[i][k] + (p[i + 1][k] - p[i - 1][k]) * t + (2 * p[i - 1][k] - 5 * p[i][k] + 4 * p[i + 1][k] - p[i + 2][k]) * t * t + (3 * p[i][k] - p[i - 1][k] - 3 * p[i + 1][k] + p[i + 2][k]) * t ** 3) for k in (0, 1)))
    return o + [p[-1]]
def fir(x, y, s=9): return [(x, y), (x, y - s * 1.7), (x - s * .5, y - s * .5), (x + s * .5, y - s * .5), (x, y - s * 1.7)]
_x = np.linspace(-20, 540, 90); INK = [curve([(-6, 96), (22, 104), (40, 84), (66, 92), (84, 118), (112, 120), (132, 138), (170, 134), (196, 150), (262, 146)]), [(26 + v * .40, 74 - float(body(v)) * .62) for v in _x if 0 < 26 + v * .40 < 256], curve([(26, 74), (90, 80), (160, 76), (240, 74)]), [(38, 132), (38, 120), (47, 111), (56, 120), (56, 132), (38, 132)], *[fir(x, y) for x, y in ((18, 142), (74, 150), (90, 142), (106, 152), (146, 116), (160, 110), (176, 118), (224, 116))], curve([(206, 160), (214, 122), (204, 100), (212, 84)]), curve([(214, 160), (222, 122), (212, 100), (220, 84)])]
LENS_ = [len(s) for s in INK]; MARKS = [(98, 134), (190, 126), (234, 98)]
def chart(t, marks=3, red=9):
    """the map, the first t of it (0 to 1) drawn -> picture, where the pen is"""
    I = new(Y); shade(I, np.ones_like(I, bool), .95 - .5 * np.exp(-np.minimum(np.minimum(X, 256 - X), np.minimum(V, 168 - V)) / 9.) + .13 * (noise(20, 14, 51) - .5), (R, Y), .7); left = int(sum(LENS_) * t); pen = INK[0][0]
    for s in INK:
        k = s[:left]; left -= len(k)
        for (a, b), (c, d) in zip(k, k[1:]):
            u = max(abs(c - a) / 2, abs(d - b) / 3, 1)
            for q in np.linspace(0, 1, int(u) + 1): dot(I, (a + (c - a) * q) // 2, (b + (d - b) * q) // 3, B)
        if k: pen = k[-1]
        if left <= 0: break
    if t > .30:                                                                          # washed with colour behind the pen
        e = clamp((t - .30) * 3); h = 74 - body((X[0] - 26) / .40) * .62; m = (I == Y) & (V > h[None] + 3) & (V < 74) & (X > 26) & (X < 26 + 216 * e); I[m & (TX < .75 - (V - h[None]) / 46)] = G; m = (I == Y) & (V > 77) & (X < 26 + 216 * e) & (noise(17, 9, 55) > .62); I[m & (TX < .4)] = G
    if t > .9:
        a = np.arctan2(V - 34, X - 28); d = np.hypot(X - 28, V - 34); k = (d < 17) & (d < 5.5 + 11 * abs(np.cos(a * 2)) ** 9); I[k] = R; I[k & (np.sin(a * 4) > 0)] = B
    if t > .62: I[(X > 41) & (X < 53) & (V > 121) & (V < 131)] = G; I[45 // 1, 23] = B
    if t > .98: m = (I == Y) & (X > 208) & (X < 214) & (V > 90) & (V < 158); I[m] = B; I[m & (np.sin(V * .9) > .6)] = Y
    for x, y in MARKS[:marks]:
        for s in (-1, 1): I[cap(x - 9, y - 9 * s, x + 9, y + 9 * s, 2.7)[0]] = R
    return I, pen
def inking(f, n):
    t = clamp((f - 6) / 112.); mk = sum(f >= q for q in XS); I, (px, py) = chart(t, mk)
    if mk and f - XS[mk - 1] < 3: I = np.roll(I, (f % 2) * 2 - 1, 0)
    if t < 1 or f < XS[0] - 6: a = 3 * math.sin(f * 1.1)
    else: k = min(2, mk); q = MARKS[k]; p = MARKS[k - 1] if k else (px, py); e = ease((f - (XS[k] - 10)) / 9) if f < XS[2] + 4 else 1; px, py = lerp(p[0], q[0], e), lerp(p[1], q[1], e) - 26 * math.sin(e * math.pi); a = 0; f > XS[2] + 6 and (py := py - (f - XS[2] - 6) * 9)
    g = np.hypot(X - 226, V - 20) / (1 + .03 * math.sin(f * 1.3) + .03 * math.sin(f * 2.9)); k = (I == Y) & (g > 120); I[k & (TX < (g - 120) / 190)] = R; m = cap(px + 5, py + 3, px + 58 + a, py - 34, 1.5, 11)[0]; I[m & (TX < .5)] = R                                    # the candle; the quill's shadow
    m = cap(px, py, px + 40 + a, py - 62, 1.5, 11)[0] & ((V < py - 14) | (abs(X - px - (py - V) * .6) < 3)); I[m] = G; I[m & (np.sin(X * .5 + V * .9) > .72)] = Y; I[rim(m)] = B; I[cap(px, py, px + 36 + a, py - 56, 1.1)[0]] = B
    say(I, 'HE DREW WHERE THREE THINGS LIE.' if f < 132 else 'WITH THEM, IT COULD SLEEP ON.', f - 14 if f < 132 else f - 132); return I, 0
XS = (134, 148, 162)
def tear(f, n):
    C, _ = chart(1.); I, c_, _ = plate('PSing', f); a = 88 + 12 * np.sin(V * .13) + 5 * np.sin(V * .41 + 1); b = 176 + 11 * np.sin(V * .11 + 2) + 5 * np.sin(V * .47); out = []
    for i, (w, dx, dy, rt, t0) in enumerate(((lambda x, v, A, B_: x < A, -1.5, .3, -.007, 26), (lambda x, v, A, B_: (x >= A) & (x < B_), .2, -1.1, .004, 14), (lambda x, v, A, B_: x >= B_, 1.6, .5, .008, 14))):
        t = max(0, f - t0); sh = 1.5 * (f % 2) if 4 < f < t0 + 2 else 0; cx, cy = (44, 132, 216)[i], 84; an = rt * t; ox, oy = dx * t + sh + .02 * dx * t * t, dy * t + .012 * t * t; u, v = X - cx - ox, V - cy - oy; c, s = math.cos(an), math.sin(an); x, y = u * c + v * s + cx, v * c - u * s + cy; A = 88 + 12 * np.sin(y * .13) + 5 * np.sin(y * .41 + 1); B_ = 176 + 11 * np.sin(y * .11 + 2) + 5 * np.sin(y * .47); m = w(x, y, A, B_) & (x > 0) & (x < 256) & (y > 0) & (y < 166); I[np.roll(np.roll(m, 2, 0), 1, 1) & ~m & (t > 0)] = B; ix, iy = np.clip(x // 2, 0, 127).astype(int), np.clip(y // 3, 0, 63).astype(int); I[m] = C[iy, ix][m]; I[edge(m) & (t > 0)] = R
    say(I, 'SO HE TORE THE MAP IN THREE.', f - 10); return I, 0
def walker(I, cx, foot, ph, f):
    """Wren, walking to the right"""
    s, c = math.sin(ph), math.cos(ph); hip = (cx, foot - 30 - 2 * abs(c)); parts = []; d = lambda q, a, l: (q[0] + math.sin(a) * l, q[1] + math.cos(a) * l)
    def limb(q, a, b, l1, l2, r, col): k = d(q, a, l1); e = d(k, b, l2); parts.append((cap(*q, *k, r)[0] | cap(*k, *e, r * .9)[0], col)); return e
    e = limb(hip, -.5 * s, -.5 * s - .7 * max(0, c), 15, 13, 5, R); parts.append((cap(*e, e[0] + 6, e[1] + 1, 4)[0], B)); limb((cx, hip[1] - 26), .6 * s, .6 * s + .3, 12, 11, 4, R); sp = (cx + 13, hip[1] - 18)
    parts.append((cap(sp[0] + 3, sp[1] + 3, sp[0] - 40, sp[1] - 40, 2)[0], Y)); parts.append((cap(sp[0] - 40, sp[1] - 40, sp[0] - 50, sp[1] - 50, 8, 7)[0], G)); parts.append((cap(cx - 2, hip[1] - 25, cx, hip[1], 10, 11)[0], R)); parts.append((cap(cx - 13, hip[1] - 22, cx - 14, hip[1] - 6, 8)[0], G))
    e = limb(hip, .5 * s, .5 * s - .7 * max(0, -c), 15, 13, 5.5, R); parts.append((cap(*e, e[0] + 7, e[1] + 1, 4.2)[0], B)); limb((cx + 2, hip[1] - 24), .5, 1.9, 12, 9, 4.4, Y); hy = hip[1] - 45
    for i in range(12): w = math.sin(f * .5 - i * .55) * (1 + i * .5); parts.append((disc(cx - 8 - i * 4, hip[1] - 31 + w - i * .7, 4.6 - i * .15), R))
    parts.append((disc(cx + 1, hy, 14, 14), Y)); parts.append((disc(cx - 3, hy - 4, 16, 13) & ~disc(cx + 8, hy + 6, 11, 11), R)); parts.append((cap(cx - 14, hy - 2, cx - 17, hy + 8, 5, 3)[0], R))
    M = np.zeros((H, W), bool); J = I.copy()
    for m, col in parts: I[rim(m)] = B; I[m] = col; M |= m
    I[rim(M)] = B; dot(I, (cx + 9) / 2, hy / 3 + .4, B); dot(I, (cx + 9) / 2, hy / 3 + 1.2, B); I[(X > cx - 12) & (X < cx + 12) & (abs(V - hip[1] + 3) < 1.6)] = Y
def ridge(f, n):
    I, c, _ = plate('PRidge', f); par, y0, a = 2.6, 158, .55; x = X[0] + f * par; top = y0 - roll(x, 3.3, a); m = V > top[None]; I[rim(m)] = B; shade(I, m, .34 + .6 * np.exp(-(V - top[None]) / 6) + .2 * (noise(14, 7, 64, f * par) - .5), (B, G, G, Y), .7, tex(-round(f * par / 2))); r = random.Random(21)
    for i in range(10): wx = r.uniform(0, 640); q = (wx - f * par) / 2; -9 < q < W + 9 and tree(I, int(q), int((y0 - roll(np.array([wx]), 3.3, a)[0]) / 3) + 2, r.randint(10, 13), B, B, G)
    px = 92 + 20 * ease(f / n); ft = 160 - float(roll(np.array([px + f * 2.6]), 3.3, .55)[0]) + 4; walker(I, px, ft, f * .33, f); r = random.Random(1)
    for i in range(5):                                                                   # scraps of paper on the wind
        q = (f * (3.1 + i * .4) + i * 61) % 330 - 30; y = 40 + i * 19 + 9 * math.sin(f * .16 + i * 2); a = math.sin(f * .3 + i); m = abs(X - 256 + q) + 0 < 5 + 0 * a; m = cap(256 - q - 5, y - 4 * a, 256 - q + 5, y + 4 * a, 3.4)[0]; I[rim(m)] = B; I[m] = Y
    say(I, 'AND HE LEFT YOU HIS SPADE.', f - 16); return I, c
MAPMAKER = [(desk, 150), (inking, 200), (tear, 75), (ridge, 135)]
# ================================================================ the four ages
def glass(f, n):
    I, c, _ = plate('Glass', f); say(I, 'HIS GLASS TURNS THE AGES.', f - 22); return I, c
def oak(I, x, y, s, leaf, bark, dk, bare=False):
    """x, y: its foot, in units"""
    I[cap(x, y, x, y - 34 * s, 5 * s, 4 * s)[0]] = bark
    for a, l in ((-.9, 26), (-.45, 34), (.1, 34), (.55, 32), (1., 24)):
        e = (x + math.sin(a) * l * s, y - 30 * s - math.cos(a) * l * s); I[cap(x, y - 28 * s, *e, 2.6 * s, 1.2)[0]] = bark
        if bare: I[cap(*e, e[0] + 7 * s, e[1] - 9 * s, 1.2)[0]] = bark; I[cap((x + e[0]) / 2, (y - 28 * s + e[1]) / 2, (x + e[0]) / 2 - 8 * s, (y - 40 * s + e[1]) / 2, 1.2)[0]] = bark
    if not bare:
        M = np.zeros((H, W), bool); L = np.zeros((H, W))
        for a, l, r in ((-1.2, 25, 14), (-.6, 34, 16), (0, 38, 18), (.6, 34, 16), (1.2, 26, 14), (0, 20, 18)): m, q = ball(x + math.sin(a) * l * s, y - 34 * s - math.cos(a) * l * s * .8, r * s); L = np.where(m, q, L); M |= m
        shade(I, M, L + .3 * (NO[:H, :W] - .5), leaf, .7); I[rim(M)] = dk
def castle(I, x, y, f):
    """x, y: the middle of its foot, in dots"""
    for a, b, h in ((-13, -9, 13), (-8, 8, 8), (-3, 3, 17), (9, 13, 13)):
        for i in range(a, b + 1):
            for j in range(h): dot(I, x + i, y - j, B if i in (a, b) or (j == h - 1 and (i - a) % 2) or (h == 8 and j < 5 and abs(i) < 2) else Y if (i * 3 + j) % 7 else R)
        if h > 8:
            for j in range(5): dot(I, x + (a + b) // 2, y - h - j, B)
            for i in range(6):
                for j in range(3 - i // 2): dot(I, x + (a + b) // 2 + 1 + i, y - h - 4 + j + round(.8 * math.sin(f * .5 - i * .9)), R)
def cottage(I, x, y, st, f):
    """near; x, y the middle of its foot, in units.  st 0 lived in, 1 a ruin"""
    if st == 0:
        w = (abs(X - x) < 27) & (V < y) & (V > y - 30); I[w] = Y; I[rim(w)] = B; I[w & (X > x + 16) & (TX < .4)] = R; k = poly([(x - 38, y - 27), (x - 22, y - 60), (x + 22, y - 60), (x + 38, y - 27)]); I[rim(k)] = B; I[k] = R; I[k & ((V % 9 < 2.9) & ((X + (V // 9) * 7) % 14 < 2.5))] = B; I[(abs(X - x + 1) < 6) & (V < y) & (V > y - 21)] = B
        for e in (-17, 14): I[(abs(X - x - e) < 5) & (abs(V - y + 17) < 5)] = B; I[(abs(X - x - e) < 3) & (abs(V - y + 17) < 3)] = G
        I[(abs(X - x - 15) < 5) & (V > y - 74) & (V < y - 56)] = R
        for i in range(5): a = ((f + i * 13) % 65) / 65; m = disc(x + 15 + 26 * a, y - 76 - 40 * a, 3 + 8 * a); I[m & (TX < .75 - .7 * a)] = Y
    else:
        for a, b, h in ((-28, -14, 26), (-14, 6, 12), (6, 18, 20), (18, 28, 33)): w = (X > x + a) & (X < x + b) & (V < y) & (V > y - h - 3 * np.sin(X * 1.3)); I[w] = R; I[w & (TX < .45)] = G; I[rim(w) & (V < y)] = B
        I[cap(x - 24, y - 26, x + 6, y - 44, 1.8)[0]] = B; I[(abs(X - x + 1) < 6) & (V < y) & (V > y - 14)] = B
def sky(I, a, f):
    if a == 0: shade(I, np.ones_like(I, bool), .95 - V / 128., (Y, Y, B, B), .9)
    elif a == 1: shade(I, np.ones_like(I, bool), .95 - V / 120., (Y, R, R, B), .8)
    elif a == 2: shade(I, np.ones_like(I, bool), .02 + .62 * noise(70, 12, 71, f * .8) - V / 420., (G, R, R, B), .45)
    else: shade(I, np.ones_like(I, bool), .98 - V / 100., (G, G, Y, Y), .8)
def age(a, f):
    I, c, k = plate('Age%d' % a, f)
    if a == 2:
        r = random.Random(8)
        for i in range(60): dot(I, (r.uniform(0, 128) + f * .3 * r.uniform(.5, 1.5)) % 128, (r.uniform(0, 54) + f * r.uniform(.3, .8)) % 54, G if i % 3 else B)
    if a == 3:
        for i in range(4):
            gx = (f * (1.2 + i * .2) + i * 71) % 290 - 16; gy = 22 + i * 12 + 5 * math.sin(f * .07 + i); g = (f // 5 + i) % 2
            for dx, dy in ((-3, -g), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -g)): dot(I, gx // 2 + dx, gy // 3 + dy, B)
    if a < 2:                                                                            # somebody at work
        q = k[2][0] + 6 * math.sin(f * .04); y = int(k[2][1]) + (f // 6 % 2); art(I, ('.BB.', 'BRRB', '.YY.', 'BRRB', 'BRRB', '.BB.'), q, y - 4, dict(B=B, R=R if a == 0 else Y, Y=Y)); [dot(I, q + 4 + (i if f // 6 % 2 else 0), y - 4 + i * (f // 6 % 2) + (3 - i) * (1 - f // 6 % 2) - (1 - f // 6 % 2) * 2, B) for i in range(4)]
    return I, c
AGES_ = ('THE GREEN AGE. IT SLEEPS.', 'THE CROWN AGE. MEN DIG IN IT.', 'THE GREY AGE. IT LOOKS BACK.', 'THE GONE AGE. IT WALKED AWAY.')
def _age(a):
    def shot(f, n):
        I, c = age(a, f + 14); c = c.copy(); say(I, AGES_[a], f - 12, *((G, B, Y) if a > 1 else ()))
        if f < 14:                                                                       # the new age falls over the old one, like sand
            y = int(64 * ease((f + 1) / 14.)); J, d = glass(94, 95) if a == 0 else age(a - 1, 104 + f)
            if a: say(J, AGES_[a - 1], 99, *((G, B, Y) if a > 2 else ()))
            I[y:] = J[y:]; c[y:] = d[y:]
            if y < 63: q = np.random.RandomState(f).rand(5, W); s = slice(max(0, y - 5), y); I[s] = np.where(q[:len(I[s])] < .45, Y, I[s]); I[y] = Y
        return I, c
    shot.__name__ = 'age%d' % a; return shot
age0, age1, age2, age3 = (_age(a) for a in range(4)); AGES = [(glass, 95), (age0, 100), (age1, 100), (age2, 100), (age3, 110)]
SHOTS = MAPMAKER + AGES
