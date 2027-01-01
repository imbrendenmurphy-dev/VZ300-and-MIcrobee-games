"""Down the king's shaft, to what beats there; and the night before the game begins."""
from brush import *
from scenes1 import body, roll, valley, stars
from scenes2 import castle, cottage, glow
# ---------------------------------------------------------------- one long way down: the picture is a window on a sheet 256 units wide, and the cage hangs in the middle of it
HEART = 1120.
def beat(f): p = (f % 26) / 26.; return math.exp(-((p - .10) / .055) ** 2) + .7 * math.exp(-((p - .30) / .06) ** 2)
def cam(f, n): return -14 + (HEART - 84) * ease((f - 60) / 330.) + 14
def shaft(f, n):
    c = cam(f, n); I, css, _ = plate('Shaft', f); deep = clamp((c - 560) / 260.); cage = 92 + c if c + 92 > 118 else 118
    if c < 190: castle(I, 34, int((124 - c) / 3), f); castle(I, 96, int((126 - c) / 3), f + 9)
    r = random.Random(15)
    for i in range(46):                                                                  # stones, roots, red glass
        sx, sy = r.choice((r.uniform(4, 96), r.uniform(160, 252))), r.uniform(150, HEART - 210); q = sy - c; z = r.uniform(4, 9)
        if -12 < q < 204:
            if i % 3: m, t = ball(sx, q, z, z * .8); shade(I, m, t * .8 + .0, (B, R, R, Y) if i % 2 else (B, G, G, Y), .6); I[rim(m)] = B
            else:
                for a in (-.6, 0, .5): m = cap(sx, q, sx + math.sin(a) * z * 2, q - math.cos(a) * z * 1.9, 2.8, .8)[0]; I[rim(m)] = B; I[m] = R; I[m & (X < sx + math.sin(a) * z)] = Y
                (f + i * 5) % 40 < 4 and [dot(I, (sx + d) / 2, (q - z * 1.5 + e) / 3, Y) for d, e in ((0, 0), (4, 0), (-4, 0), (0, 5), (0, -5))]
    for i, (sy, side) in enumerate(((235, -1), (330, 1), (430, -1), (540, 1))):               # galleries, somebody digging in each
        q = sy - c
        if -40 < q < 230:
            dx = 128 + side * 74; up = f // 5 % 3; art(I, ('.YY.', 'BYYB', '.RR.', 'RRRR', '.RR.', '.BB.', '.YY.'), dx / 2 - 2, q / 3 - 6, dict(Y=Y, B=R, R=G), side < 0)
            e = ((9, -15), (13, -9), (12, -1))[up]; I[cap(dx + side * 3, q - 9, dx + side * e[0], q + e[1] - 3, 1.2)[0]] = Y; I[cap(dx + side * (e[0] - 3), q + e[1] - 6, dx + side * (e[0] + 3), q + e[1] + 1, 1.6)[0]] = R
            m, t = ball(dx + side * 21, q - 6, 6, 7); shade(I, m, t, (R, R, Y), .5)
            up == 2 and [dot(I, (dx + side * (15 + a)) / 2, (q - 8 - b) / 3, Y) for a, b in ((0, 6), (3, 10), (6, 5), (-3, 3))]
    hy = HEART - c                                                                       # where it opens: a hall, and the heart in it
    if hy < 300: J, _, _ = plate('HeartD', f); d = int(round((hy - 84) / 3.)); J = np.roll(J, d, 0); J[:max(0, d)] = B; k = ((X - 128) / 100) ** 2 + ((V - hy - 2) / 88) ** 2 < 1; I[k] = J[k]
    if c > 0 or f > 30:                                                                  # the cage, a man, his lamp
        q = cage - c - 60 * deep * clamp((c - 900) / 120); w = 1.5 * math.sin(f * .13)
        if q > -20:
            m = (abs(X - 126 - w) < 10) & (abs(V - q + 11) < 14); I[m & (abs(V - q - 2) < 2)] = Y; I[m & (abs(abs(X - 126 - w) - 9) < 1.3)] = Y; I[m & (abs(V - q + 23) < 1.6)] = Y; art(I, ('YYY', 'RRR', 'YYY', 'GGG', 'GGG', 'B.B'), (124 + w) / 2 - 1, q / 3 - 6, dict(Y=Y, G=G, R=R, B=R)); I[disc(133 + w, q - 5, 3.4)] = Y
    T = ((14, 74, 'THE KING BUILT ON WARM GROUND.'), (92, 176, 'HE SENT MEN FOR ITS RED GLASS.'), (200, 288, 'DEEP DOWN, THE SHAFT BREATHES.'), (372, 999, 'NOBODY TOLD THE KING.'))
    for a, b, s_ in T:
        if a <= f < b: say(I, s_, f - a)
    return I, css
def heart(I, x, y, f, z):
    b = beat(f); s = (1 + .11 * b) * z; r0 = random.Random(3)
    for i in range(5):                                                                   # what holds it
        a = (-2.5, -1.9, -1.25, -.75, 2.4)[i]; p = [(x + math.cos(a) * (30 + 24 * j) * z + 7 * math.sin(j * 1.7 + i), y + math.sin(a) * (30 + 22 * j) * z) for j in range(5)]
        for w in (3, 0):
            for q, e in zip(p, p[1:]): m, l = cap(*q, *e, (10 - i % 2 * 3) * (1 + .25 * b) + w); I.__setitem__(m, B) if w else shade(I, m, l, (B, R, R, Y) if i % 2 else (B, G, G, Y), .7)
    parts = [ball(x - 17 * s, y - 14 * s, 27 * s, 25 * s), ball(x + 17 * s, y - 14 * s, 27 * s, 25 * s), cap(x - 4 * s, y, x + 2 * s, y + 27 * s, 33 * s, 12 * s)]; M = parts[0][0] | parts[1][0] | parts[2][0]; L = np.zeros((H, W))
    for m, l in parts: L = np.where(m, np.maximum(L, l), L)
    u, v = (X - x) / (46 * s), (V - y) / (46 * s); L = .62 - .42 * (u + v) + .28 * b; I[rim(rim(M) | M)] = B; I[rim(M)] = B; shade(I, M, L, (B, R, R, R, Y), .8)
    for a, k in ((.3, 1), (-.5, -1), (1.1, 1)):                                              # its veins
        m = M & (abs(V - y - (X - x) * a - 6 * np.sin((X - x) * .13 + k) + 6 * k) < 1.6); I[m] = B
    for i in range(2):                                                                   # the beat goes through the dark
        q = (f - 3 - i * 5) % 26; rr = 50 + q * 7; d = np.hypot((X - x), (V - y) * 1.15); m = (abs(d - rr) < 2.6) & ~M & (TX < .5 - q * .02) & (I == B); I[m] = R
DEEP = [(shaft, 480)]
# ================================================================ the night before
def home(f, n):
    I, c, a = plate('PHome', f); x, y = int(a[1][0]), int(a[1][1]); I[y - 4:y + 2, x - 1:x + 7] = B; art(I, ('YYYYYY', 'RRRRRR', 'RRYRRR', 'RRRRRR'), x, y - 3, dict(Y=Y, R=R)); say(I, 'YOU SLEEP BESIDE HIS FIRE.', f - 14); return I, c
def bed(f, n):
    I, c, _ = plate('Bed', f); say(I, 'THEN THE GROUND SHAKES.', f - 66); return I, c
def stir(f, n):
    """its hand comes up, and scratches its nose"""
    I, c, k = plate('PStir', f); u = ease((f - 8) / 24) - ease((f - 84) / 22); r = random.Random(4)
    for i in range(34):                                                                  # stones and trees fall off it
        t0 = r.uniform(8, 70); t = f - t0; q = r.random(); e = r.uniform(-.5, .5)
        if 0 < t < 26: a = lerp(k[0], k[1], q) if i % 2 else lerp(k[1], k[2], q); y = a[1] + t * t * .09; y < 46 and dot(I, a[0] + e * t, y, Y if i % 2 else G)
    say(I, 'THE HILL SCRATCHES ITS NOSE.', f - 34); return I, c
def leaves(f, n):
    I, css, _ = plate('PLeaves', f); x = X[0] + f * .5; top = 156 - 7 * np.sin(x * .017 + 1) - 3 * np.sin(x * .05); m = V > top[None]; ox = 60 + f * .95; oy = float(np.interp(ox, X[0], top)); lg = np.exp(-(np.hypot(X - ox - 18, V - oy + 14) / 40) ** 2); shade(I, m, .10 + .3 * np.exp(-(V - top[None]) / 6) + .9 * lg, (B, G, Y), .8, tex(-round(f * .25))); I[~m & (TX < lg * .75 - .22) & (I == B)] = Y
    s = math.sin(f * .3); b = abs(math.cos(f * .3)) * 1.5
    for a, c in ((cap(ox - 2, oy - 14, ox - 2 + 5 * s, oy, 3, 2.4), B), (cap(ox - 2, oy - 14, ox - 2 - 5 * s, oy, 3, 2.4), B), (cap(ox - 3, oy - 30 - b, ox - 2, oy - 11 - b, 6, 10), G), (cap(ox - 13, oy - 33 - b, ox - 11, oy - 17 - b, 6), R), (cap(ox, oy - 30 - b, ox + 14, oy - 24 - b, 2.8), G), (disc(ox + 1, oy - 39 - b, 7), Y), (cap(ox + 5, oy - 35 - b, ox + 7, oy - 24 - b, 4, 1.4), Y), (cap(ox - 4, oy - 44 - b, ox + 5, oy - 45 - b, 5, 4), R), (cap(ox - 5, oy - 45 - b, ox - 15, oy - 38 - b, 4, 2), R)): k = a[0] if isinstance(a, tuple) else a; I[rim(k)] = B; I[k] = c
    I[cap(ox + 22, oy - 46 - b, ox + 12 + 6 * max(0, s), oy, 1.2)[0]] = R; I[cap(ox + 14, oy - 24 - b, ox + 17 + s * 1.5, oy - 17 - b, .9)[0]] = B; k = disc(ox + 17 + s * 1.5, oy - 12 - b, 4.4, 5); I[rim(k)] = B; I[k] = Y if f % 13 else R
    say(I, 'BY MORNING HE IS GONE.', f - 24)
    if f > n - 16: I[TX < (f - n + 16) / 15.] = B
    return I, css
NIGHT = [(home, 105), (bed, 125), (stir, 115), (leaves, 135)]
SHOTS = DEEP + NIGHT
