"""The three endings: it sleeps on; it is woken gently, and goes; it is woken badly.  Each last picture is left standing under the words, so it keeps to one set of colours, and its foot is free."""
from brush import *
from scenes1 import body, roll, valley, person, face
from scenes2 import castle, cottage, oak, walker
from scenes4 import note, rays, dark
def small(I, x, y, f, col=R, flip=False): art(I, ('.CC.', 'CYYC', '.YY.', 'BCCB', '.CC.', '.BB.' if f // 5 % 2 else 'B..B'), x, y - 5, dict(C=col, Y=Y, B=B), flip)
# ================================================================ sung to its end
def sing(f, n):
    """Wren on the brow, the village below, and the song goes out over it"""
    I, css, _ = plate('PSing', f); top = 172 - 66 * np.exp(-((X[0] - 70) / 52) ** 2) - 2 * np.sin(X[0] * .2); m = V > top[None]; shade(I, m, .12 + .55 * np.exp(-(V - top[None]) / 7) + .2 * (noise(11, 7, 201) - .5), (B, G, Y), .8); person(I, 34, 36, f)
    for i in range(9): t = ((f + i * 14) % 126) / 126.; f > 8 and (f - t * 126) > 4 and note(I, 92 + 178 * t, 74 - 46 * math.sin(t * 3.0) + 10 * math.sin(t * 11 + i), .6 + .55 * t, (Y, Y, G)[i % 3], B, i % 2 == 0)
    say(I, 'YOU SING IT TO ITS END.', f - 16); return I, css
def hush(f, n):
    """its face: the last crease goes out of it, and flowers come up (they are in tools/easel/Nights.cs)"""
    I, c, _ = plate('PHush', f); say(I, 'THE LAST FROWN GOES OUT OF IT.', f - 14); return I, c
def years(f, n):
    """seasons pass over it, and children climb it"""
    q = f / n; se = q * 6 % 4; k = int(se); u = se - k; I, c, a = plate('Years', f)
    for i in range(int(1 + q * 5.9)): house(I, (100, 82, 116, 66, 90, 50)[i], (52, 50, 51, 52, 53, 49)[i], True, R, Y)
    for i in range(3): small(I, int(a[i][0]) - 2, int(a[i][1]) + 1, f + i * 3, (R, B, R)[i])                       # they run up it, and roll down
    r = random.Random(k)
    for i in range((14, 0, 40, 60)[k]): x, y = (r.uniform(0, 128) + f * (.4 if k == 2 else .1)) % 128, (r.uniform(0, 56) + f * r.uniform(.4, .9)) % 56; dot(I, x, y, (Y if c[int(y)] == 0 else G) if k == 3 else R)
    if u < .10: I[:55] = np.where(TX[:55] < .5 - u * 5, np.where(c[:55, None] == 0, Y, G), I[:55])
    say(I, 'AND THE YEARS GO BY, AND BY.', f - 12); return I, c
def last(f, n):
    """night again; one light in the window; it breathes"""
    I, c, a = plate('PLast', f); small(I, int(a[1][0]), int(a[1][1]) + 1, 0); x0, y0 = a[0][0], a[0][1]
    if f > 20:
        for i in range(3): p = ((f + i * 25) % 75) / 75.; q = 1 + int(p * 2.4); x, y = int(x0 + 2 + 14 * p + 4 * math.sin(p * 7)), int(y0 - 7 - 20 * p); [(dot(I, x + j, y, Y), dot(I, x + j, y + 2 * q, Y), dot(I, x + 2 * q - j, y + j, Y)) for j in range(2 * q + 1)]
    if f < 10: I[TX > f / 10.] = B
    return I, c
SLEEP = [(sing, 130), (hush, 105), (years, 150), (last, 95)]
# ================================================================ backwards, softly
def peep(f, n):
    """one eye, and it is kind.  Buff, cyan, magenta, orange"""
    I, c, _ = plate('Peep', f); say(I, 'IT OPENS ONE EYE. IT SMILES.', f - 26, G, B, Y); return I, c

def rise(f, n): I, c, _ = plate('Rise', f); say(I, 'THEN, WITH GREAT CARE ...', f - 18, G, B, Y); return I, c
def over(f, n):
    """its feet, from among the houses: buff, cyan, magenta, orange"""
    I, c, _ = plate('Steps', f); r = random.Random(3); hit = f < 8 or 76 <= f < 88
    for i in range(26):                                                                  # earth falls from the foot that is up
        q = (f * 4 + i * 37) % 150; x0 = 60 + 25 * ease((f - 66) / 46.) if f < 112 else 196 if f > 118 or f < 78 else -99; u = r.uniform(-24, 40); 34 < f and q / 3 < 46 and dot(I, (x0 + u) / 2, q / 3, B if i % 2 else R)
    for x in (48, 90): small(I, x, 54, f if x == 48 else f + 4, Y)
    say(I, 'IT STEPS OVER EVERY ROOF.', f - 14, G, B, Y); return I, c
def sea(f, n): I, c, _ = plate('SeaWalk', f); say(I, 'AND WALKS INTO THE MORNING.', f - 20, G, B, Y); return I, c
def island(f, n):
    """one more island than on the maps"""
    I, css, k = plate('Isle', f); x0, y0 = k[0][0], k[0][1]
    for i in range(3): p = ((f + i * 25) % 75) / 75.; q = 1 + int(p * 2.4); x_, y_ = int(x0 + 3 + 16 * p + 4 * math.sin(p * 7)), int(y0 - 8 - 15 * p); [(dot(I, x_ + j, y_, B), dot(I, x_ + j, y_ + 2 * q, B), dot(I, x_ + 2 * q - j, y_ + j, B)) for j in range(2 * q + 1)]
    for i in range(3):
        gx = (f * (1.2 + i * .2) + i * 71) % 290 - 16; gy = 22 + i * 13 + 5 * math.sin(f * .07 + i); g = (f // 5 + i) % 2; [dot(I, gx // 2 + dx, gy // 3 + dy, B) for dx, dy in ((-3, -g), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -g))]
    top = 172 - 34 * np.exp(-((X[0] - 26) / 34) ** 2); m = V > top[None]; shade(I, m, .5 + .5 * np.exp(-(V - top[None]) / 7) + .3 * (noise(9, 6, 222) - .5), (B, R, G), .8); I[m & (V < top[None] + 3)] = B; J = new(0); J[:] = 9; person(J, 12, 46, f); I[J < 9] = np.array([G, G, B, R], np.uint8)[J[J < 9]]; return I, css
GENTLY = [(peep, 105), (rise, 140), (over, 160), (sea, 175), (island, 80)]
# ================================================================ with the bell
def clang(f, n):
    I, c, _ = plate('Clang', f)
    if f % 15 < 3: I[I == B] = Y
    say(I, 'YOU RING IT AND YOU RING IT.', f - 6); return I, c
def glare(f, n):
    """both of them, all at once"""
    I, c, _ = plate('Glare', f); say(I, 'IT REMEMBERS THE SPADES.', f - 18); return I, c
def wrath(f, n):
    g = int(30 + f * 1.0); I, c, a = plate('Wrath', f); bolt = g % 47 < 4 and g > 60
    if 76 < g < 130:                                                                     # it roars
        hx, hy = a[0][0] * 2, a[0][1] * 3
        for k in range(3): q = (g * 3 + k * 26) % 78; m = abs(np.hypot(X - hx - 12, (V - hy) * 1.3) - 16 - q) < 1.7; I[m & (X > hx + 14) & (abs(V - hy) < (X - hx) * .7)] = Y
    if 176 <= g < 204:                                                                   # dust and stones
        q = random.Random(9); u = g - 175
        for _ in range(90): vx, vy = q.uniform(-2.4, 2.4), q.uniform(-3.4, -.6); dot(I, int(a[1][0] + vx * u * .8), int(a[1][1] - 2 + vy * u * .5 + u * u * .05), q.choice((Y, Y, B, R)))
    if bolt:
        r = random.Random(g // 47); x = r.uniform(20, 108); y = 0
        while y < 34: x2 = x + r.uniform(-5, 5); [dot(I, lerp(x, x2, j / 5.) + w, y + j, B) for j in range(6) for w in (0, 1)]; x = x2; y += 5
    r = random.Random(8)
    for i in range(80): q = (f * 5.5 + r.uniform(0, 60)) % 60; x = (r.uniform(0, 150) - q * .5); [x + j * -.4 >= 0 and q + j < 55 and I[int(q + j), int(min(127, max(0, x - j * .4)))] == R and dot(I, x - j * .4, q + j, B) for j in range(3)]
    say(I, 'AND THE KING, AND HIS CASTLE.', f - 14) if f < 150 else say(I, 'IT DOES NOT LOOK DOWN.', f - 150)
    if g > 236: k = TX < (g - 236) / 30.; k[56:] = False; I[k] = B
    return I, c
def after(f, n):
    """rain; a footprint as big as the village green, full of water; somebody with a rolled map"""
    I, c, _ = plate('Foot', f); r = random.Random(4); person(I, 12, 54, f)
    for i in range(70): q = (f * 3.4 + r.uniform(0, 60)) % 60; x_ = r.uniform(0, 140) - q * .3; dot(I, x_, q, G if i % 3 else Y); dot(I, x_ - .4, q + 1, G)
    return I, c
BADLY = [(clang, 45), (glare, 75), (wrath, 200), (after, 80)]
SHOTS = SLEEP + GENTLY + BADLY
