"""The turning points of the story, about nine seconds each: the hourglass is found, the eyes close, and what each of the five parts of the lullaby does.  All end dark."""
from brush import *
from scenes1 import body, roll, valley, person, LINE
from scenes2 import castle, cottage, oak, outl, glow, walker
from scenes3 import heart, beat
def dark(I, f, n, k=14):
    if f > n - k: I[TX < (f - n + k) / (k - 2.)] = B
    return I
def note(I, x, y, s, c, line=B, two=False):
    """a note of music, its head at x, y"""
    ms = [disc(x, y, 6 * s, 4.6 * s), cap(x + 5 * s, y, x + 5 * s, y - 23 * s, 1.3 * s)[0]] + ([disc(x + 17 * s, y - 3 * s, 6 * s, 4.6 * s), cap(x + 22 * s, y - 3 * s, x + 22 * s, y - 26 * s, 1.3 * s)[0], cap(x + 5 * s, y - 22 * s, x + 22 * s, y - 25 * s, 2.6 * s)[0]] if two else [cap(x + 5 * s, y - 22 * s, x + 14 * s, y - 13 * s, 2.4 * s, 1.)[0]]); M = np.any(ms, 0)
    if line is not None: I[rim(M)] = line
    I[M] = c
def rays(I, x, y, f, ramp, k=.9, n=9, far=170.):
    a = np.arctan2(V - y, X - x); d = np.hypot(X - x, V - y); shade(I, np.ones_like(I, bool), k * (np.sin(a * n + f * .06) > .1) * np.clip(1 - d / far, 0, 1) + .5 * np.exp(-(d / 34) ** 2), ramp, .9)
def sandglass(I, x, y, s, f, sand, run=.5, an=0.):
    """the hourglass; s: 1 is as high as half the picture; run: how much has fallen"""
    c, q = math.cos(an), math.sin(an); u = ((X - x) * c + (V - y) * q) / s; v = ((V - y) * c - (X - x) * q) / s; wd = 3 + 23 * np.clip(np.sin(np.clip(abs(v) / 34, 0, 1) * math.pi * .62) ** .8, 0, 1); gl = (abs(u) < wd) & (abs(v) < 34); I[gl] = B; I[rim(gl)] = Y
    m = gl & (((v < 0) & (v > -29 + 25 * run - .16 * abs(u))) | ((v > 0) & (v > 34 - 25 * run + abs(u) * .4)) | ((v > 0) & (abs(u) < 1.5 / min(1, s)) & (run < 1))); shade(I, m, .5 + .5 * (np.random.RandomState(f).rand(H, W) - .5) - u * .012, sand, .8)
    for e in (-1, 1): k = (abs(v - e * 38) < 4.6) & (abs(u) < 31); shade(I, k, .55 - u * .014, (B, R, Y), .6); I[rim(k)] = B; k = (abs(u - e * 27.5) < 2.4) & (abs(v) < 34); I[k] = R; I[k & (u * e < 27.5)] = Y
def spark(I, x, y, r, c=Y): [dot(I, (x + a) / 2, (y + b) / 3, c) for d in range(int(r)) for a, b in ((2 * d, 0), (-2 * d, 0), (0, 3 * d), (0, -3 * d))]
# ================================================================ the hourglass
def unearth(f, n):
    """the hole under the bent tree; it comes up out of the ground, and shines"""
    I, c, a = plate('Unearth', f); up = ease((f - 44) / 34); x, y = a[0][0] * 2, a[0][1] * 3; r = random.Random(3)
    if f < 44:                                                                           # what flies from the spade
        t = (f % 15) / 15.
        for i in range(14): u = t - .3 + i * .012; u > 0 and dot(I, (134 + (40 + i * 5) * u * 1.9) / 2, (120 - (90 + i * 7) * u + 190 * u * u) / 3, R if i % 3 else Y)
    else:
        for i in range(12): a = i * 2.4 + f * .03; q = (f * 1.7 + i * 19) % 90; f % 3 and spark(I, x + math.cos(a) * (26 + q), y + math.sin(a) * (26 + q), 1 + (i % 2))
    say(I, 'HE BURIED IT WHERE NOBODY DIGS.', f - 50); return I, c
def lapse(f, n):
    """a hundred years go by over the cottage"""
    q = clamp((f - 14) / 104.); sp = .05 + .42 * math.sin(q * math.pi); T = 14 + f * .05 + (104 / math.pi) * .42 * (1 - math.cos(q * math.pi)); I, c, _ = plate('Lapse', f)
    r = random.Random(int(T * .5))
    for i in range(int(50 * sp * 2)): dot(I, r.uniform(0, 128), r.uniform(22, 54), (R, Y, G, Y)[int(T * .5) % 4])
    say(I, 'TURN IT: A HUNDRED YEARS FALL.', f - 12); return dark(I, f, n), c
GLASS = [(unearth, 105), (lapse, 140)]
# ================================================================ the bell, and the eyes
def bell(f, n): I, c, _ = plate('Bell', f); say(I, 'IT KNEW THAT BELL.', f - 10); return I, c
def lids(f, n):
    """both eyes, from above the nose, grow heavy.  Buff, cyan, magenta, orange"""
    I, c, _ = plate('Lids', f)
    if f > 104:                                                                          # it breathes out: seeds and leaves
        r = random.Random(4)
        for i in range(60): t = f - 104 - r.uniform(0, 36); t > 0 and dot(I, (128 + r.uniform(-1, 1) * 5.4 * t) / 2, (170 + r.uniform(-34, 12) - r.uniform(-.2, 2.6) * t) / 3, (G, Y, G)[i % 3])
    say(I, 'AND BOTH ITS EYES GREW HEAVY.', f - 20, G, B, Y) if f < 112 else say(I, 'IT BREATHED OUT.', f - 112, G, B, Y); return dark(I, f, n), c
EYES = [(bell, 75), (lids, 180)]
# ================================================================ the ear: red sand
def spiral(f, n):
    """the first part of the song goes round and round, out of the ear"""
    I, c, _ = plate('Spiral', f)
    for i in range(5):
        t = ((f + i * 18) % 90) / 90.; r = 6 + 128 * t ** 1.8; q = 2.2 * t * math.pi + i * 1.9; note(I, 128 + math.cos(q) * r, 88 + math.sin(q) * r * .7, .35 + 1.5 * t, (Y, G)[i % 2], B, i % 2 == 0)
    say(I, 'THE EAR REMEMBERS THE TUNE.', f - 12); return I, c
def crown(f, n):
    """red sand falls, and a castle stands up out of it"""
    I, c, k = plate('CrownUp', f); t = clamp((f - 12) / 84.); x, y = k[0][0], k[0][1]; r = random.Random(f * 9)
    if 12 < f < 98: [dot(I, x + r.gauss(0, 17), y - abs(r.gauss(0, 3)), G if y > 2 and i % 3 else B) for i in range(46)]                                        # dust, while it grows
    r = random.Random(2)
    for i in range(int(130 * (1 - clamp((f - 60) / 50.)))): z = (f * r.uniform(3, 5) + r.uniform(0, 190)) % 190; dot(I, (r.uniform(0, 256) + 3 * math.sin(z * .1)) / 2, z / 3, (B if c[min(63, int(z / 3))] else R) if i % 4 else Y)
    say(I, 'RED SAND. AN AGE OF CROWNS.', f - 14); return dark(I, f, n), c
EAR = [(spiral, 85), (crown, 135)]
# ================================================================ the lung: one breath, and everything leans
def mill(I, x, y, s, a):
    k = poly([(x - 9 * s, y), (x + 9 * s, y), (x + 5.5 * s, y - 34 * s), (x - 5.5 * s, y - 34 * s)]); I[rim(k)] = B; shade(I, k, .8 - (X - x) / (22 * s), (R, Y, Y), .6); k = disc(x, y - 34 * s, 7 * s, 7 * s); I[rim(k)] = B; I[k] = R; I[(abs(X - x) < 2.4 * s) & (V < y) & (V > y - 10 * s)] = B
    for i in range(4): q = a + i * math.pi / 2; c, z = math.cos(q), math.sin(q); I[cap(x, y - 34 * s, x + c * 27 * s, y - 34 * s + z * 27 * s, 1.4 * s)[0]] = B; k = cap(x + c * 10 * s - z * 3 * s, y - 34 * s + z * 10 * s + c * 3 * s, x + c * 26 * s - z * 3 * s, y - 34 * s + z * 26 * s + c * 3 * s, 3 * s)[0]; I[k] = Y; I[rim(k)] = B
def breath(f, n):
    """in: grass, smoke, hats and birds lean to the hole in its side; out: all of it flies back"""
    a = f / n; lean = 1.0 * ease((f - 26) / 30) * (1 - ease((f - 92) / 12)) - 1.5 * ease((f - 100) / 12) * (1 - ease((f - 178) / 30)); sw = 13 * ease((f - 26) / 66) - 19 * ease((f - 98) / 70); I, css, k_ = plate('Breath', f); hx, hy = k_[0][0] * 2, k_[0][1] * 3                              # the mine's mouth
    r = random.Random(12)
    for i in range(44):                                                                  # what the wind carries
        q = r.random(); u = (f * (.012 + .02 * r.random()) + q) % 1; yy = r.uniform(30, 150)
        if lean > .2: px, py = lerp(-20, hx, u), lerp(yy, hy, u * u); c = 7 * lean
        elif lean < -.2: px, py = lerp(hx, -30, u), lerp(hy, yy - 20, u ** .6); c = 11 * lean
        else: continue
        L = cap(px, py, px + c * 1.6, py + (hy - yy) * .05 * lean, 1.5)[0]; I[L] = (B, R, B)[i % 3]
    mill(I, 40, 152, 1.25, f * .05 + sw * .32)
    for i in range(12):                                                                  # poplars, bent
        bx = 74 + i * 25 + 3 * math.sin(i * 5); by = 153 - 3 * math.sin(i) + (i % 3) * 3; bx < 238 and [(I.__setitem__(rim(q), B), shade(I, q, s_, (B, G, G, Y), .7)) for q, s_ in (cap(bx, by - 6, bx + lean * 13, by - 30 + 5 * abs(lean), 4.6, 2.4),)]
    for i in range(3):                                                                   # three hats
        t = clamp((f - 100 - i * 7) / 60.); px, py = hx - 210 * t, hy - 10 - (70 + i * 22) * math.sin(t * math.pi * .8) + i * 6; 0 < t < 1 and (I.__setitem__(rim(disc(px, py, 9, 4)), B), I.__setitem__(disc(px, py, 9, 4) | disc(px, py - 5, 5, 5), R))
    if 98 < f < 116: I[:55] = np.roll(I[:55], f % 2, 1)
    say(I, 'IT DREW ONE LONG, SLOW BREATH.', f - 14) if f < 100 else say(I, 'AND IT LET IT GO.', f - 104); return dark(I, f, n), css
LUNG = [(breath, 215)]
# ================================================================ the heart: black sand
def still(f, n):
    """the beat slows; the red runs out of it"""
    I, c, _ = plate('Heart', f)
    for i in range(6): t = ((f + i * 14) % 84) / 84.; note(I, 128 + (i - 2.5) * 30 + 9 * math.sin(f * .1 + i), 60 - 66 * t + 10, .75, Y, B, i % 2 == 0) if f > 14 else None
    say(I, 'THE KING HEARD THE DRUMS STOP.', f - 14); return I, c
def fall(f, n):
    """the castle comes down, the hill gets up behind it and is gone"""
    I, css, _ = plate('Crash', f); t = clamp((f - 14) / 110.); r = random.Random(5)
    for i in range(44):                                                                  # stones
        a = f - 30 - r.uniform(0, 52); vx, vy, x0 = r.uniform(-.9, .9), r.uniform(.3, 1.5), r.uniform(38, 90); y = 46 - vy * a + a * a * .045
        if a > 0 and y < 49: dot(I, x0 + vx * a, y, Y); dot(I, x0 + vx * a + 1, y, R); dot(I, x0 + vx * a, y + 1, B)
    if f > 30:
        for i in range(int(70 * (1 - t))): dot(I, r.gauss(64, 26), 49 - abs(r.gauss(0, 5)) * (1 + t), Y if i % 3 else R)
    for i in range(int(170 * clamp(f / 40.))): z = (f * r.uniform(2.6, 4.4) + r.uniform(0, 190)) % 190; dot(I, (r.uniform(0, 256) + 3 * math.sin(z * .1)) / 2, z / 3, B)
    say(I, 'BLACK SAND. AND THEN, NOTHING.', f - 34); return dark(I, f, n), css
HEART_ = [(still, 85), (fall, 145)]
# ================================================================ the hand: it can still hold
def palm(f, n):
    """by the shore at night: the hand closes round somebody, and opens again"""
    I, css, _ = plate('Palm', f); L = 130, 110
    for i in range(7): t = ((f + i * 21) % 110) / 110.; f > 66 and note(I, L[0] + 26 * math.sin(i * 2.1 + t * 3), L[1] - 40 - 110 * t, .6, Y, B, i % 2 == 0)
    say(I, 'THE HAND IT LEFT BEHIND ...', f - 12) if f < 100 else say(I, '... STILL KNOWS HOW TO HOLD.', f - 100); return dark(I, f, n), css
HAND = [(palm, 190)]
# ================================================================ the dream: all five
def isle(I, x, y, s, up, k):
    """an island in the air, or its double that hangs from the sky"""
    d = 1 if up else -1; r = 26 * s; q = (V - y) * d; m = (abs(X - x) < r - np.clip(q, 0, 99) * .75 - 2 * np.sin(q * .6 + X * .3)) & (q > 0) & (q < 32 * s); I[rim(m)] = B; shade(I, m, .75 - q / (34 * s) - (X - x) / (r * 4), (B, R, R, G), .7); t = ((X - x) / (r + 2)) ** 2 + (q / 5.) ** 2 < 1; I[rim(t)] = B; I[t] = Y
    for i in range(5):
        tx = int(x / 2 + (i - 2) * r / 5.4); h = 4 + (i * k) % 4
        for j in range(h):
            for z in range(-(j // 2), j // 2 + 1): dot(I, tx + z, y / 3 - d * (h - j), B if z > 0 else Y)
def dream(f, n):
    """buff, cyan, magenta, orange"""
    I, css, _ = plate('Dreamy', f); g = ease((f - 20) / 60.); z = ease((f - 128) / 26); a0 = f * .05 + z * 2
    R0 = lerp(130, 42, g) * (1 - z)
    if g > .5: d = np.hypot(X - 128, V - 80); I[(d < 30 * g + 30 * z + 6 * math.sin(f * .2)) & (TX < .75 - d / (60 + 40 * z))] = G
    for i in range(5): a = a0 + i * 2 * math.pi / 5; note(I, 128 + math.cos(a) * R0 - 3, 84 + math.sin(a) * R0 * .8 + 6, 1.05 + .3 * math.sin(f * .3 + i) * (g > .9), G if i % 2 else R, B, i % 2 == 0)
    if f > 146: d = np.hypot(X - 128, V - 80); I[d < (f - 146) * 11] = G
    say(I, 'FIVE PARTS. ONE OLD SONG.', f - 16, G, B, Y); return I, css
def brow(f, n):
    """up between its closed eyes, somebody small"""
    I, css, _ = plate('PBrow', f); top = 170 - 62 * np.exp(-((X[0] - 128) / 58) ** 2) - 2 * np.sin(X[0] * .2); m = V > top[None]; shade(I, m, .10 + .5 * np.exp(-(V - top[None]) / 7), (B, G, Y), .8); person(I, 63, 36, f)
    for i in range(5): t = ((f + i * 17) % 85) / 85.; note(I, 150 + 70 * t + 8 * math.sin(t * 9 + i), 78 - 70 * t, .6 + .5 * t, Y, B, i % 2 == 0)
    if f < 8: I[TX > f / 8.] = Y
    say(I, 'NOW SOMEBODY HAS TO SING IT.', f - 12); return dark(I, f, n), css
DREAM = [(dream, 158), (brow, 92)]
SHOTS = GLASS + EYES + EAR + LUNG + HEART_ + HAND + DREAM
