"""HALCYON: concept pictures at the VZ's real 128 x 64 dots and four colours a picture.   py concept/mocks.py -> mocks.png, sailing.gif
Drawn by hand-written code, not by a running game."""
import numpy as np, math, random, os
from PIL import Image
W, H = 128, 64
G, Y, B, R = 0, 1, 2, 3         # colour set 0: green yellow blue red      colour set 1: buff cyan magenta orange
PAL = [np.array([[48, 210, 0], [193, 229, 0], [76, 58, 180], [154, 50, 54]], np.uint8), np.array([[191, 200, 173], [65, 175, 113], [200, 78, 240], [212, 127, 0]], np.uint8)]
HERE = os.path.dirname(os.path.abspath(__file__))
xx, yy = np.meshgrid(np.arange(W), np.arange(H)); BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
TX = np.tile(BAY, (H // 4, W // 4)); CHK = (xx + yy) & 1 == 0
def new(c): return np.full((H, W), c, np.uint8)
def dot(I, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H: I[y, x] = c
def ell(x, y, rx, ry=None): return ((xx - x) / rx) ** 2 + ((yy - y) / (ry or rx * 2 / 3)) ** 2 < 1
def line(I, x0, y0, x1, y1, c, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        for k in range(w): dot(I, x0 + (x1 - x0) * i / n + k, y0 + (y1 - y0) * i / n, c)
def poly(p):
    m = np.zeros((H, W), bool)
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        if y0 != y1: m ^= (yy + .5 > min(y0, y1)) & (yy + .5 <= max(y0, y1)) & (xx < x0 + (yy + .5 - y0) * (x1 - x0) / (y1 - y0))
    return m
def rim(m):
    p = np.pad(m, 1); return ~m & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
def art(I, s, x, y, k, flip=False):
    for j, r in enumerate(s.split()):
        for i, c in enumerate(r[::-1] if flip else r):
            if c != '.': dot(I, x + i, y + j, k[c])
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302""".split()))
def say(I, s, x, y, c, k=1):
    if x is None: x = (W - len(s) * 4 * k + k) // 2
    for i, ch in enumerate(s):
        for j, d in enumerate(F[ch]):
            for b in range(3):
                if int(d) >> (2 - b) & 1: I[y + j * k:y + j * k + k, x + (4 * i + b) * k:x + (4 * i + b) * k + k] = c
def noise(sx, sy, seed, w=W, h=H):
    r = np.random.RandomState(seed); g = r.rand(int(h / sy) + 3, int(w / sx) + 3); X, V = np.meshgrid(np.arange(w) / sx, np.arange(h) / sy); i, j = X.astype(int), V.astype(int); f, e = X - i, V - j; f = f * f * (3 - 2 * f); e = e * e * (3 - 2 * e)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - e) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * e
def panel(I, hearts, most, bg, full, text, tc):
    I[56:] = bg
    for i in range(most): art(I, ".#.#. ##### ##### .###. ..#..", 3 + i * 7, 58, {'#': full if i < hearts else tc})
    say(I, text, 126 - len(text) * 4, 58, tc)

# ------------------------------------------------------------------------------------------------ sailing
HZ = 25
WAVES = [(random.Random(i).random() * 256, random.Random(i + 999).random(), random.Random(i + 77).randint(2, 6)) for i in range(46)]
def boat(I, x, y, t, k, lean=0.):
    """from behind; k: hull, sail, line, trim"""
    hu, sa, li, tr = k; x += .5
    mx = x + lean * 14
    s = poly([(mx - 2, y - 27), (mx + 13 + lean * 5, y - 22), (mx + 17 + lean * 4, y - 8), (mx - 1, y - 7), (mx - 6, y - 16)]); I[rim(s)] = li; I[s] = sa
    e = ell(mx + 6, y - 15, 5, 4) & s; I[e] = tr; I[ell(mx + 7.5, y - 15.5, 3.6, 3) & e] = sa                   # a moon on the sail
    line(I, mx - 1, y - 28, x - 1, y, li); art(I, "TTT TTTT TT", mx, y - 31 + (t // 3) % 2, {'T': tr})
    h = poly([(x - 13, y - 3), (x + 13, y - 3), (x + 9, y + 5), (x - 9, y + 5)]); I[rim(h)] = li; I[h] = hu; I[int(y) - 2, int(x) - 11:int(x) + 12] = tr if tr != hu else li
    art(I, ".LLLL. LOOOOL LOOOOL .LHHL. LOOOOL LOOOOL", int(x) - 9, int(y) - 9, {'L': li, 'O': tr, 'H': sa})                 # whoever steers
def isle(I, x, w, h, k, seed, light=False, t=0):
    top, land, li, sand = k; r = np.random.RandomState(seed); a = np.zeros(W)
    for n in range(4): c, s, m = x + (r.rand() - .5) * w * .7, w * (.12 + .16 * r.rand()), h * (.5 + .5 * r.rand()); a = np.maximum(a, m * np.exp(-((np.arange(W) - c) / s) ** 2))
    m = (yy > HZ - 1 - a[None]) & (yy < HZ) & (a[None] > .8); I[rim(m) & (yy < HZ)] = li; I[m] = land
    sh = m & (np.roll(a, 3) - a > .5)[None]; I[sh] = li; I[m & ~sh & (yy < HZ - a[None] + 1.4)] = top
    I[(yy >= HZ - 1) & (yy < HZ + (w > 25)) & (abs(xx - x) < w * .52)] = sand
    if light:
        q = int(x + w * .3); I[HZ - 15:HZ - 2, q - 1:q + 3] = top; I[HZ - 11:HZ - 9, q - 1:q + 3] = sand; I[HZ - 6:HZ - 4, q - 1:q + 3] = sand; I[HZ - 17:HZ - 15, q - 2:q + 4] = li; I[HZ - 15:HZ - 2, q + 3:q + 4] = li
        if t // 4 % 2: line(I, q + 5, HZ - 17, q + 15, HZ - 20, sand); line(I, q + 5, HZ - 16, q + 15, HZ - 15, sand)
def sea(I, t, turn, foam, dark, wind=0):
    for a, v, l in WAVES:                                   # each comes from the horizon towards us
        d = (v + t * .035) % 1; z = d ** 2.2; y = HZ + 2 + z * 34
        if y > 55: continue
        x = ((a - turn * 4) % 256 - 128) * (.45 + z * 1.5) + 64; n = l * (.5 + z * 3)
        line(I, x, y, x + n, y, foam)
        if z > .1: line(I, x + 1, y + 1, x + n + 1, y + 1, dark)
def sail(t=0, night=False, turn=0., near=1.):
    if night:
        I = new(B); r = random.Random(5)
        for i in range(40): dot(I, (r.randint(0, 255) - turn * 4) % 256, r.randint(0, 20), Y if i % 3 else G)
        mx = 34 - turn * 4; I[ell(mx, 10, 9, 6)] = Y; I[ell(mx - 3, 9, 2.2, 1.5) | ell(mx + 3, 12, 1.6, 1)] = G
        for y in range(HZ + 1, 56): w = 2 + (y - HZ) * .22; o = math.sin(y * 1.7 + t * .8) * w * .6; (y + t // 2) % 3 and line(I, mx - w + o, y, mx + w + o, y, Y)
        isle(I, 92 - turn * 4, 38 * near, 11 * near, (G, G, B, Y), 4, True, t); I[HZ, :] = np.where(I[HZ] == B, G, I[HZ]); sea(I, t, turn, G, B); k = (R, Y, B, R)
    else:
        I = new(Y); I[TX < np.clip((yy - 1) / 20, 0, 1)] = G; I[yy >= 20] = G
        for cx, cy, s in ((20, 9, 1.), (118, 6, .8), (190, 11, 1.3), (232, 7, .9)):
            cx = (cx - turn * 4) % 256 - 20; m = ell(cx, cy, 13 * s, 3 * s) | ell(cx - 4 * s, cy - 2 * s, 7 * s, 4 * s) | ell(cx + 5 * s, cy - 1, 6 * s, 3 * s); I[m] = G; I[rim(m) & (yy > cy)] = Y
        I[yy >= HZ] = Y; isle(I, 88 - turn * 4, 46 * near, 15 * near, (G, Y, B, R), 11, True, t); isle(I, 14 - turn * 4, 17, 6, (Y, Y, B, R), 3)
        sea(I, t, turn, G, B); k = (R, G, B, R)
    return I, k
def sailing(t=0, night=False, turn=0., near=1., gust=True):
    I, k = sail(t, night, turn, near); y = 47 + math.sin(t * .35) * 1.6; fo = G
    for s in (-1, 1):                                                   # the wake
        for j in range(9): line(I, 63 + s * (10 + j * 2.4 + (t + j) % 2), y + 3 + j * .8, 63 + s * (14 + j * 3), y + 3 + j * .8, fo)
    boat(I, 60, y, t, k, math.sin(t * .2) * .12 + turn * .02)
    if gust:                                                            # a gust to catch: a curl drawn on the air
        gx = 130 - t * 5 % 170; c = fo if night else B
        for i in range(26): dot(I, gx + i, 33 + math.sin(i * .25) * 1.5, c)
        for i in range(12): a = i * .5; dot(I, gx + 26 + math.sin(a) * (4 - i * .25), 33 - 3 + math.cos(a) * (3 - i * .2) + 1, c)
    art(I, "..KK... .KKKK.. KKWKK.. ..OOO.. ..OO... ...O...", 30 + math.sin(t * .25) * 6, 30 + math.cos(t * .3) * 2, {'K': k[2] if not night else G, 'W': k[1], 'O': k[0]})           # the halcyon
    panel(I, 4, 5, B, R if not night else R, 'WIND NE  CALLOW', Y if night else G); I[56] = Y if night else G
    return I
# ------------------------------------------------------------------------------------------------ on land
HERO = """...LLLLL... ..LTTTTTL.. .LTTTTTTTL. .LSSSSSSTL. ..LSLSSLSL. ..LSSSSSL.. .LCCSSSCCL. LSLCCCCCLSL LSLCCCCCLSL .LLSSSSSLL. ..LCCLCCL.. ..LLL.LLL.."""
def tree(I, x, y, r=6):
    m = ell(x, y, r, r * .72); I[ell(x + 1, y + r * .72, r * .8, 2)] = B; I[rim(m)] = B; I[m] = G; I[m & ((xx - x) + (yy - y) * 1.5 > r * .5)] = B; I[m & (xx - x + (yy - y) * 1.5 > r * .5) & CHK] = G; I[ell(x - r * .35, y - r * .3, r * .4, r * .28)] = Y
def palm(I, x, y):
    line(I, x, y, x + 2, y - 9, R, 2)
    for a, b in ((-7, 1), (-6, -3), (7, 0), (6, -4), (1, -5)): line(I, x + 2, y - 9, x + 2 + a, y - 9 + b, B); line(I, x + 2, y - 10, x + 2 + a, y - 10 + b, G)
def shore(low):
    I = new(B); n = noise(9, 6, 8) * 9 - 4.5; n2 = noise(5, 4, 2)
    d = np.minimum(np.hypot((xx - 34) / 1.25, (yy - 22) * 1.35) - 33, np.hypot((xx - 60) / 1.3, (yy - 8) * 1.4) - 24) + n; e = np.hypot(xx - 112, (yy - 34) * 1.5) - 11 + n * .6      # the island, the rock beyond
    path = np.abs(yy - 34 - np.sin(xx * .09) * 4) * 1.6 + n * .5
    wet = np.minimum(np.minimum(d - 9, e - 7), np.where((xx > 60) & (xx < 112), path - 7, 99)) if low else np.minimum(d - 1.5, e - 1.5)
    sand = np.minimum(d, e)
    r = random.Random(3)
    for i in range(46): x, y = r.randint(0, 127), r.randint(0, 55); line(I, x, y, x + r.randint(2, 6), y, G if i % 4 else Y)
    if not low: I[(wet < 5) & (wet >= 3.4)] = G
    I[wet < 2.4] = G if low else Y; I[wet < 1] = Y
    if low: I[(wet < 0) & (sand > 0) & (TX > .74)] = R; I[(wet < 0) & (sand > 0) & (n2 > .8)] = B
    I[sand < 0] = Y; I[(d < -5)] = G; I[(d < -5) & (n2 > .74) & CHK] = Y; I[(d >= -5) & (d < -4)] = B
    m = ell(114, 28, 11, 9); I[rim(m)] = B; I[m] = R; I[m & (n2 > .5) & (xx < 114)] = Y; I[m & (yy > 31) & CHK] = B
    if low: c = ell(107, 34, 4.4, 5) & (yy < 36); I[rim(c)] = Y; I[c] = B; art(I, "BBBBBBBB BRRRRRRB BYYBBYYB BRRYYRRB BRRRRRRB BBBBBBBB", 82, 26, dict(B=B, R=R, Y=Y))
    # the light, the house, the jetty
    q = 54; I[2:21, q - 1:q + 9] = B; I[4:20, q:q + 8] = Y; I[8:11, q:q + 8] = R; I[14:17, q:q + 8] = R; I[0:4, q + 1:q + 7] = Y; I[4, q - 2:q + 10] = B; I[4:20, q + 6:q + 8] = np.where(CHK[4:20, q + 6:q + 8], B, I[4:20, q + 6:q + 8])
    h = poly([(16, 13), (20, 4), (38, 4), (42, 13)]); I[rim(h)] = B; I[h] = R; I[h & (yy % 3 == 0) & ((xx + yy) % 4 < 2)] = B; I[13:21, 18:40] = B; I[13:20, 19:39] = Y; I[15:20, 27:31] = B; I[15:17, 21:24] = B; I[15:17, 34:37] = B
    for t in ((8, 10, 7), (4, 24, 6), (66, 14, 5)): tree(I, *t)
    palm(I, 13, 38)
    I[35:38, 60:78] = R; I[35:38, 60:78:4] = B; I[38, 60:78] = B
    by = 44 if not low else 46; m = ell(80 if not low else 74, by, 9, 4); I[rim(m)] = Y if not low else B; I[m] = R; I[ell(80 if not low else 74, by, 6, 2)] = B; line(I, 80 if not low else 74, by, 80 if not low else 74, by - 12, Y if not low else B)
    art(I, HERO, 40 if not low else 92, 28 if not low else 31, dict(L=B, T=R, S=Y, C=G if not low else R))
    panel(I, 4, 5, B, R, 'HIGH' if not low else 'EBB', Y); I[56] = Y
    s = 86; [line(I, s + i * 3, 58, s + i * 3, 62, Y if low or i < 6 else G) if (i < 6) != low or i < 2 else dot(I, s + i * 3, 62, Y) for i in range(6)]
    return I
# ------------------------------------------------------------------------------------------------ fishing, magic, the chart
def fishing(t=0):
    I = new(B); I[:9] = G; I[:9][TX[:9] < .3] = Y; I[9] = Y; r = random.Random(2)
    for i in range(16): x = r.randint(0, 127); line(I, x, 10 + i % 3, x + 5, 10 + i % 3, G)
    m = poly([(8, 5), (44, 5), (38, 14), (14, 14)]); I[rim(m)] = B; I[m] = R; I[6, 9:43] = Y; art(I, HERO, 24, 0, dict(L=B, T=R, S=Y, C=G)); I[5:12, 20:40] = np.where(m[5:12, 20:40], R, I[5:12, 20:40]); I[6, 9:43] = Y
    for i in range(60): a = i / 59; dot(I, 38 + a * 40 + math.sin(a * 3.1) * 6, 2 + a * 35, Y)
    for x in (6, 14, 24, 98, 108, 120):
        for j in range(r.randint(8, 24)): dot(I, x + math.sin(j * .5 + x) * 1.6, 55 - j, G); dot(I, x + 1 + math.sin(j * .5 + x) * 1.6, 55 - j, G if j % 3 else B)
    I[(yy > 52 + np.sin(xx * .12) * 1.8)] = Y; I[(yy > 53 + np.sin(xx * .12) * 1.8) & (TX > .7)] = R
    f = ell(91, 38, 14, 6.5); tl = poly([(102, 38), (112, 31), (110, 38), (113, 46)]); I[rim(f | tl)] = Y; I[f | tl] = R; I[f & (yy > 39)] = Y; I[f & (xx > 88) & ((xx + yy * 2) % 6 < 2)] = B; I[ell(82, 36, 2.5, 1.8)] = Y; dot(I, 82, 36, B); line(I, 78, 41, 83, 41, B); I[poly([(88, 32), (96, 26), (100, 33)])] = R
    for x, y, s in ((30, 26, 0), (42, 30, 0), (34, 34, 0), (112, 20, 1), (58, 47, 0)): art(I, "..GGG..G .GYGGGGG GGGGGGGG .GGGGG.G ..GGG...", x, y, dict(G=G, Y=B), bool(s))
    for i in range(4): dot(I, 76 - i % 2, 30 - i * 4, G)
    I[56:] = B; I[56] = Y; say(I, 'PULL', 3, 58, Y); I[58:63, 22:98] = Y; I[59:62, 23:97] = B; I[59:62, 23:74] = G; I[59:62, 80:97] = R; I[57:64, 73:75] = Y; say(I, '2.4 M', 105, 58, Y); return I
def conch():
    I = new(G); a = np.arctan2((yy - 26) * 1.5, xx - 36); d = np.hypot(xx - 36, (yy - 26) * 1.5); I[(np.sin(a * 2 + d * .22) > .55) & (d > 19)] = Y
    m = ell(36, 52, 22, 15); I[rim(m)] = B; I[m] = R; hd = ell(36, 25, 13, 11); I[rim(hd)] = B; I[hd] = G; hr = (hd & (yy < 21)) | (ell(36, 17, 16, 5)); I[rim(hr) & (yy < 24)] = B; I[hr] = R; I[21, 21:52] = B
    line(I, 28, 27, 32, 27, B); line(I, 39, 27, 43, 27, B); I[ell(28, 30, 2, 1.2) | ell(43, 30, 2, 1.2)] = R
    c = ell(42, 38, 12, 7); I[rim(c)] = B; I[c] = G; I[c & (np.sin(np.hypot(xx - 47, (yy - 38) * 1.5) * 1.3) > .5)] = B; I[ell(33, 37, 4, 3)] = R; I[ell(28, 42, 5, 3) | ell(50, 44, 5, 3)] = G; I[rim(ell(28, 42, 5, 3))] = B; I[rim(ell(50, 44, 5, 3))] = B
    I[8:38, 66:126] = B; I[9:37, 67:125] = G; say(I, 'EBB AND FLOW', 72, 11, B)
    for y in (20, 24, 28, 32): I[y, 70:122] = Y
    for i, (d, on) in enumerate(((3, 1), (3, 1), (1, 1), (0, 0), (2, 0))):
        x, y = 72 + i * 10, (18, 21, 25, 28)[d]; q = [["..#..", ".###.", "#####", "..#..", "..#.."], ["..#..", ".##..", "#####", ".##..", "..#.."], ["..#..", "..##.", "#####", "..##.", "..#.."], ["..#..", "..#..", "#####", ".###.", "..#.."]][d]; art(I, ' '.join(q), x, y, {'#': R if on else B})
    I[42:55, 66:126] = B; say(I, 'WHAT WAS UNDER', 69, 43, G); say(I, 'COMES UP TO SEE', 67, 49, Y)
    panel(I, 4, 5, B, R, 'BREATH', G); I[58:63, 60:98] = G; I[59:62, 61:97] = B; I[59:62, 61:84] = Y; return I
def chart():
    I = new(Y); n = noise(3, 2, 6); I[(TX < .08)] = G
    for i in range(6): I[2:58:2, 4 + i * 15] = B; I[3 + i * 11, 4:80:2] = B
    r = np.random.RandomState(21); names = {(1, 2)}
    for j in range(5):
        for i in range(5):
            x, y = 11.5 + i * 15, 8.5 + j * 11; hid = (i, j) in ((4, 0), (3, 0), (4, 1), (0, 4), (4, 4), (0, 0))
            if hid: I[int(y) - 4:int(y) + 6, int(x) - 6:int(x) + 8] = np.where(CHK[int(y) - 4:int(y) + 6, int(x) - 6:int(x) + 8], B, Y); continue
            s = 2 + r.rand() * 3.4; m = ell(x + r.rand() * 4 - 2, y + r.rand() * 2 - 1, s + 1, s * .7 + n[int(y), int(x)]) | ell(x + r.rand() * 5 - 2, y, s * .7, s * .5); I[rim(m)] = B; I[m] = G
            if (i, j) in ((3, 2), (1, 0), (2, 4)): I[m] = R
    art(I, "..B.. .BBB. BBBBB RRRRR .RRR.", 33, 28, dict(B=B, R=R)); [dot(I, 38 + i * 2, 33 - i * .9, R) for i in range(9)]
    line(I, 58, 24, 62, 28, R, 2); line(I, 62, 24, 58, 28, R, 2)
    I[:, 84:] = B; m = ell(106, 13, 14, 9.5); I[m] = Y; I[ell(112, 12, 12, 9) & m] = B; I[rim(m)] = np.where(TX[rim(m)] < .5, G, I[rim(m)]); say(I, 'TIDE 2:10', 89, 27, Y); say(I, 'PEARLS 34', 89, 35, G); say(I, 'FISH  9/24', 87, 42, G); say(I, 'MOORED 2/5', 87, 49, R); I[60:] = B; I[59] = Y; return I
def ebb():
    I = new(G); I[TX < np.clip((26 - yy) / 34, 0, 1)] = B; m = ell(98, 14, 21, 14); I[rim(m)] = B; I[m] = G; I[(ell(92, 10, 5, 3) | ell(104, 18, 6, 3) | ell(106, 7, 3, 2)) & (TX > .4)] = Y
    fl = 42 + noise(20, 9, 3)[0] * 5; r = random.Random(4)
    for x, w, h in ((14, 13, 26), (47, 8, 17), (122, 9, 21)):      # islands, on their stalks
        top = 42 - h; s = (np.abs(xx - x) < w * (.45 + ((yy - top) / h - .4) ** 2)) & (yy >= top) & (yy < 45); I[rim(s)] = B; I[s] = R; I[s & (xx > x + w * .1) & CHK] = B; c = ell(x, top, w * .8, 3); I[rim(c)] = B; I[c] = Y
        [line(I, x + d, top - 1, x + d, top - 5, B) or I.__setitem__(ell(x + d, top - 6, 3, 2.4), Y) for d in (-4, 3)]
    I[(yy > fl)] = R; I[(yy > fl) & (TX < np.clip((yy - 44) / 14, 0, .9))] = G; I[(yy > fl) & (yy < fl + 1)] = B
    h = poly([(56, 36), (92, 31), (89, 47), (63, 49)]); I[rim(h)] = B; I[h] = R; I[h & ((yy - xx // 9) % 4 == 0)] = B; I[ell(74, 43, 5, 4) & h] = B; line(I, 70, 36, 64, 14, B, 2); line(I, 60, 20, 74, 17, B); I[poly([(66, 21), (75, 18), (76, 27), (69, 30)]) & (TX > .2)] = G
    for x, y in ((106, 47), (30, 48), (12, 51)): [line(I, x, y, x + d, y - 6 - (d & 1) * 2, B if d else Y) for d in (-3, 0, 3)]
    art(I, ".LLL. LTTTL LSSSL LCCCL .LCL. .L.L.", 41, 45, dict(L=B, T=R, S=G, C=Y)); I[52, 39:47] = B
    I[56:] = B; I[56] = Y; say(I, 'AND THE SEA WENT OUT, AND OUT.', 5, 58, G); return I
def title():
    I = new(B); r = random.Random(9)
    for i in range(46): dot(I, r.randint(0, 127), r.randint(0, 40), Y if i % 3 else G)
    I[ell(104, 35, 13, 8.7)] = Y; I[(ell(100, 32, 4, 2.4) | ell(109, 38, 4, 2.4) | ell(108, 30, 2, 1.4)) & (TX > .35)] = G
    for i in range(60): a = i / 59; i % 3 and dot(I, 28 + a * 63, 33 + a * 3 + math.sin(a * 3.14) * 9, Y)      # the line that holds the moon
    y = 46; a = 11 * np.exp(-((xx - 22) / 14) ** 2) + 5 * np.exp(-((xx - 44) / 9) ** 2); m = (yy > y - a) & (yy < y + 1) & (a > 1); I[m] = G; I[m & (xx > 26) & CHK] = B; I[24:37, 24:29] = Y; I[28:30, 24:29] = R; I[33:35, 24:29] = R; I[22:24, 23:30] = R
    I[y + 1] = G
    for v in range(y + 2, 64): w = 6 + (v - y) * .9; o = math.sin(v * 2.1) * 4; line(I, 104 - w + o, v, 104 + w + o, v, Y) if v % 3 else None
    for i in range(24): x = r.randint(0, 127); v = r.randint(y + 3, 62); line(I, x, v, x + 4, v, G)
    L = {'H': '1001 1001 1001 1111 1111 1001 1001 1001', 'A': '0110 1111 1001 1001 1111 1111 1001 1001', 'L': '1000 1000 1000 1000 1000 1000 1111 1111', 'C': '0111 1111 1000 1000 1000 1000 1111 0111', 'Y': '1001 1001 1001 1111 0110 0110 0110 0110', 'O': '0110 1111 1001 1001 1001 1001 1111 0110', 'N': '1001 1101 1101 1111 1111 1011 1011 1001'}
    m = np.zeros((H, W), bool)
    for i, ch in enumerate('HALCYON'):
        for j, q in enumerate(L[ch].split()):
            for b, c in enumerate(q):
                if c == '1': m[5 + j * 2:7 + j * 2, 7 + i * 17 + b * 3:10 + i * 17 + b * 3] = True
    for d in ((1, 0), (2, 1), (1, 1)): I[np.roll(m, d, (1, 0))] = R
    I[rim(m | (I == R) & (yy < 24))] = B; I[m] = Y; I[m & (yy > 13)] = G; I[m & (yy == 13) & CHK] = G
    bx, by = 66, 49; I[poly([(bx - 6, by), (bx + 7, by), (bx + 4, by + 4), (bx - 4, by + 4)])] = R; I[poly([(bx, by - 13), (bx + 7, by - 2), (bx, by - 2)])] = Y; line(I, bx - 1, by - 14, bx - 1, by, R); return I
def big(I, s, k=(4, 6)): return np.repeat(np.repeat(PAL[s][I], k[1], 0), k[0], 1)
if __name__ == '__main__':
    P = [(title(), 0), (sailing(6), 1), (sailing(9, True, 1.), 0), (shore(False), 0), (shore(True), 0), (fishing(), 0), (conch(), 1), (chart(), 0), (ebb(), 1)]
    A = np.zeros((3 * 384 + 32, 3 * 512 + 32, 3), np.uint8) + 16
    for i, (I, s) in enumerate(P): y, x = 8 + i // 3 * 392, 8 + i % 3 * 520; A[y:y + 384, x:x + 512] = big(I, s)
    Image.fromarray(A).save(os.path.join(HERE, 'mocks.png'))
    n = 100; fr = [Image.fromarray(big(sailing(t, t >= n, math.sin((t % n) * .05) * 5 * (t % n > 20), .55 + (t % n) / n * .75), int(t < n)), 'RGB') for t in range(2 * n)]
    pal = Image.new('P', (1, 1)); pal.putpalette([int(v) for v in np.concatenate(PAL).ravel()] * 1 + [0] * (768 - 24)); fr = [f.quantize(palette=pal, dither=0) for f in fr]
    fr[0].save(os.path.join(HERE, 'sailing.gif'), save_all=True, append_images=fr[1:], duration=40, loop=0)
