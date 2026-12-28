"""Everything drawn for the sailing test: the sea, the sky, the islands from every side and distance, the boat, what floats about.
Day colours: 0 buff, 1 cyan, 2 magenta, 3 orange.  py tools/art.py -> build/look_*.png"""
import numpy as np, math, os, sys, random
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, 'concept')
import mocks as M
from PIL import Image
HZ, SROWS = 25, 31                          # the horizon; rows of sea
FX, FY = 154., 103.                         # dots, rows for one unit at a distance of one
CAMH = 4.7                                  # how high the eye is
def pack(a):
    """dots (H, W) -> bytes (H, W / 4)"""
    a = a.reshape(a.shape[0], -1, 4).astype(np.uint8); return a[..., 0] << 6 | a[..., 1] << 4 | a[..., 2] << 2 | a[..., 3]
def sprite(a, shifts=1):
    """dots, 255 clear, a whole number of cells wide -> for draw.asm"""
    out = b''; n = a.shape[1] // 4 + (shifts > 1)
    for s in range(shifts):
        q = np.full((a.shape[0], n * 4), 255, np.uint8); o = s * 2 if shifts == 2 else 0; q[:, o:o + a.shape[1]] = a; clear = q == 255
        out += np.stack([pack(np.where(clear, 3, 0)), pack(np.where(clear, 0, q))], -1).astype(np.uint8).tobytes()
    size = len(out) // shifts; return bytes((n, a.shape[0], 0, size & 255, size >> 8)) + out
def crop(a, whole=True):
    """cut to what is there, left edge on a cell -> dots, x, y"""
    ys, xs = np.nonzero(a != 255); x0, x1 = xs.min() // 4 * 4, xs.max() // 4 * 4 + 4; return a[ys.min():ys.max() + 1, x0:x1], x0, ys.min()
# ---------------------------------------------------------------- the sea
PERIOD, PHASES, STEP = 16, 16, 11       # each time the loop comes round, the sea must be shown STEP cells further along: so its waves do not stand in files
def sea(night=False):
    r = random.Random(12); W = [(i * 128 * .381966 + r.uniform(-6, 6), (i + r.random() * .8) * PERIOD / 9, r.uniform(2.2, 5.5)) for i in range(9)]; o = []
    for p in range(PHASES):
        I = np.full((SROWS, 128), 1, np.uint8)
        for wi, (a, z, l) in enumerate(W):
            for n in range(9):
                d = z + n * PERIOD - p * PERIOD / PHASES
                if d < 12.5: continue
                y = FY * CAMH / d; j = int(y); w = max(2, l * 34 / d * 1.6); x = a + n * STEP * 4
                if n > 5: continue
                if j < 1 or j >= SROWS: continue
                th = 1 + (y > 20)
                for t in range(th):
                    for i in range(int(w) - t * 3): I[min(SROWS - 1, j - th + 1 + t), int(x + i + t * 2 - w / 2) % 128] = 0
                if y > 5 and j + 1 < SROWS:
                    for i in range(int(w * .7)): I[j + 1, int(x + i + 2 - w / 2) % 128] = 2
        I[0] = 1
        if night: I = np.array([0, 2, 2, 3], np.uint8)[I]; I[0] = 0
        o.append(I)
    return o
# ---------------------------------------------------------------- the sky: half way round, and 32 cells of it again
NIGHT = [1, 0, 2, 3]; NBIRD = [1, 2, 0, 3]; NISLE = [1, 0, 2, 1]; MOONA = 174                   # day colours by night: things, the bird, islands; where the moon hangs
def night_sky():
    r = random.Random(6); I = np.full((HZ, 512), 2, np.uint8)
    for i in range(150): I[int(r.random() ** 1.3 * (HZ - 3)), r.randint(0, 511)] = 1 if i % 3 else 0
    for i in range(16): x, y = r.randint(2, 500), r.randint(2, 14); I[y, x - 1:x + 2] = 1; I[y - 1:y + 2, x] = 1
    return np.concatenate([I, I[:, :128]], 1)
def moon():
    a = np.full((13, 20), 255, np.uint8); y, x = np.mgrid[:13, :20]; e = lambda cx, cy, r: (x - cx) ** 2 + ((y - cy) * 1.5) ** 2 < r * r; a[e(9.5, 6, 9.6)] = 1; a[e(6, 4, 2.6) | e(13, 8, 3) | e(12, 3, 1.6)] = 0; return a
def glitter(f):
    a = np.full((29, 28), 255, np.uint8); r = random.Random(f + 3)
    for y in range(29):
        if (y + f) % 2: continue
        w = 3 + y * .36; o = 14 + r.uniform(-1, 1) * w * .4; a[y, max(0, int(o - w)):min(28, int(o + w))] = 1
    return a
def sky():
    W = 512; r = random.Random(4); X, Y = np.meshgrid(np.arange(W), np.arange(HZ)); T = np.tile(M.BAY, (HZ // 4 + 1, W // 4))[:HZ]
    I = np.full((HZ, W), 1, np.uint8); I[T < np.clip((Y - 5) / 15, 0, 1)] = 0; I[Y >= 20] = 0
    for i in range(9):
        cx = i * W / 9 + r.uniform(-14, 14); cy = r.uniform(5, 11); s = r.uniform(.8, 1.5); m = np.zeros((HZ, W), bool); b = np.zeros((HZ, W), bool)
        for q in range(5):
            dx = (X - cx - (q - 2) * 7 * s + W / 2) % W - W / 2; h = (3.6 - abs(q - 2) * 1.1) * s; m |= (dx / (6.5 * s)) ** 2 + ((Y - cy) / max(1.2, h)) ** 2 < 1
        m &= Y <= cy + 1.5; b = m & ~np.roll(m, -1, 0); I[m] = 0; I[np.roll(b, 1, 0) & ~m] = 1; I[m & (Y >= cy + .5) & ((X + Y) % 2 == 0)] = 1
    return np.concatenate([I, I[:, :128]], 1)
# ---------------------------------------------------------------- the boat.  All on a 128 x 64 sheet; the waterline is row 49, the keel at x = 64
SX, SY = 64, 49
def clear(): return np.full((64, 128), 255, np.uint8)
def hull(lean):
    I = clear(); q = lean * .9; P = [(SX - 11, SY - 3 + q), (SX + 11, SY - 3 - q), (SX + 8, SY + 5 - q * .5), (SX - 8, SY + 5 + q * .5)]; h = M.poly(P); I[M.rim(h)] = 2; I[h] = 3
    for x in range(-10, 11):
        y = int(round(SY - 3 - q * x / 11)); I[y, SX + x] = 0; I[y + 1, SX + x] = 2
        if abs(x) < 8: I[y + 4, SX + x] = 2
    M.line(I, SX, SY - 1, SX, SY + 5, 2)                                    # the rudder
    M.art(I, ".OOOO. OOOOOO LHHHHL .BBBB. BBHHBB LBBBBL", SX - 8 - lean, SY - 8, dict(O=3, L=2, H=0, B=2)); return I
def sail(lean, side, trim):
    """no higher than the horizon: what we steer for must be seen above it"""
    lean = -lean if side else lean; I = clear(); mx = -lean * 1.8; X = SX + 1; top = SY - 25; f = lambda y: X + mx * (SY - 5 - y) / 20
    if trim: P = [(f(top + 1), top + 1), (f(top) + 8, top + 3), (f(top) + 14 - lean, top + 9), (f(SY) + 14, SY - 10), (f(SY) + 9, SY - 6), (f(SY) - 2, SY - 6), (f(SY - 14) - 2, SY - 14)]
    else: P = [(f(top + 1), top + 1), (f(top) + 5, top + 5), (f(top) + 7, top + 10), (f(SY) + 9, SY - 11), (f(SY) + 12, SY - 7), (f(SY), SY - 7), (f(SY - 14), SY - 14)]
    s = M.poly(P); I[M.rim(s)] = 2; I[s] = 0; a, b = f(SY - 15) + (6 if trim else 4), SY - 15 + (0 if trim else 1); e = M.ell(a, b, 4.2 if trim else 2.8, 3.3 if trim else 2.4) & s; I[e] = 3; I[M.ell(a + 1.6, b - .5, 3 if trim else 2, 2.4 if trim else 1.6) & e] = 0
    if not trim: M.line(I, f(top + 6) + 2, top + 7, f(SY) + 4, SY - 9, 2)     # it hangs in a fold
    M.line(I, f(top), top, f(SY - 4), SY - 4, 2, 2); M.art(I, "TTT TTTT", int(f(top)) + 2, top - 1, dict(T=3))
    if side: I = I[:, ::-1]; I = np.roll(I, 1, 1)                            # over on the other side
    return I
def wake(f):
    I = clear(); r = random.Random(f)
    for s in (-1, 1):
        for j in range(10): x = SX + s * (8 + j * 2.6 + (f + j) % 2); M.line(I, x, SY + 2 + j * .5, x + s * 3, SY + 2 + j * .5, 0)
    for i in range(9): x = SX + r.randint(-9, 6); y = SY + 5 + i % 2; M.line(I, x, y, x + r.randint(1, 4), y, 0)
    return I
def splash(f):
    I = clear(); r = random.Random(3)
    for i in range(34): a = r.uniform(.15, math.pi - .15); d = (7 + r.random() * 7) * (1 + f * .5); x, y = SX + math.cos(a) * d * 1.5, SY + 5 - math.sin(a) * d * (.9 - f * .3) + f * 2; M.dot(I, x, y, 0); M.dot(I, x + 1, y, 0)
    return I
def curl(w, f):
    """a gust: a ring of air with a tail, bright, with a dark edge"""
    h = max(3, round(w * .68)); a = np.full((h + 2, (w + 5) // 4 * 4), 255, np.uint8); H, W = a.shape; S = 6; m = np.zeros((H, W), bool)
    for i in range(400):
        t = i / 399; an = t * 4.3 * math.pi / 1.6 + f * 1.57 + .6; r = (1 - t * .72); x = W / 2 + math.cos(an) * r * (w / 2 - .5); y = H / 2 + math.sin(an) * r * (h / 2 - .2)
        for e in range(1 + (w > 12)): 
            X, Y = int(x + e), int(y)
            if 0 <= X < W and 0 <= Y < H: m[Y, X] = True
    p = np.pad(m, 1); rim = ~m & (p[2:, 1:-1] | p[:-2, 1:-1] | p[1:-1, 2:] | p[1:-1, :-2]); a[rim] = 2 if w > 8 else 255; a[m] = 0; return a
CURLS = [5, 7, 10, 14, 20, 28]; BARRELS = [2, 3, 5, 8, 11, 16]
def barrel(w):
    h = max(2, round(w * .75)); W = (w + 3) // 4 * 4; a = np.full((h, W), 255, np.uint8); a[:, :w] = 3
    if w > 4:
        a[0, 0] = a[0, w - 1] = 255; a[-1, :w] = 0; a[:-1, w - 1] = 2; a[h // 3, :w] = 2; a[1:-1, 0] = 2
        if w > 7: a[0, 1:w - 1] = 2; a[h * 2 // 3, 1:w - 1] = 2; a[h // 3 + 1:h * 2 // 3, 2:4] = 0
    return a
def bird(f):
    I = clear(); M.art(I, ("2......2 22.22.22 .222222. ..2102.. ..3331.. ...33..." if f else "...22... ..2222.. .222222. 22210222 2.3331.2 ...33...").replace(' ', ' '), 64, 20, {'2': 2, '1': 1, '0': 0, '3': 3}); return I
NORTH = [(int(round((14 + 8.6 * math.sin(i * math.pi / 8)) / 2)) * 2 - 2, int(round(8 - 4.9 * math.cos(i * math.pi / 8))) - 2) for i in range(16)]   # where the N is, sixteen ways round
def flash():
    """Callow's lamp from far off at night: coming, full, and what the water makes of it (dots of the night: 0 green, 1 yellow, 255 clear)"""
    x, y = np.meshgrid(np.arange(24) - 11.5, np.arange(9) - 4.); r = np.hypot(x, y * 1.5); a = np.full((9, 24), 255, np.uint8); b = a.copy()
    a[r < 3.4] = 0; a[r < 2] = 1; a[(y == 0) & (np.abs(x) < 6)] = 1
    b[(np.abs(x) * np.abs(y) < 5) & (r < 9.5)] = 0; b[(np.abs(x) * np.abs(y) < 2.2) & (r < 8)] = 1; b[r < 4.6] = 1; b[(y == 0)] = 1; w = np.full((5, 24), 255, np.uint8)
    for j, (l, k) in enumerate(((3, 21), (6, 18), (8, 15), (5, 14), (10, 13))): w[j, l:k] = j % 2 ^ 1
    return a, b, w
def compass():
    """the dial: we are in the middle and sail up; the N goes round us -> the dial, the N"""
    a = np.full((17, 28), 255, np.uint8); x, y = np.meshgrid(np.arange(28), np.arange(17)); d = np.hypot((x - 14) / 12.6, (y - 8) / 8.4); a[d < 1] = 2; a[d < .87] = 0
    for i in range(4, 16, 4): u, v = NORTH[i]; a[v + 2, u + 1:u + 3] = 1
    put = lambda a, s, u, v: [a.__setitem__((v + j, u + i), int(ch)) for j, r in enumerate(s.split()) for i, ch in enumerate(r) if ch != '.']
    put(a, "..2.. .232. .232. 23332 .222.", 12, 6); n = np.full((5, 4), 255, np.uint8); put(n, "3..3 33.3 3333 3.33 3..3", 0, 0); return a, n
def swells():
    """a crest, 64 cells round: a row of foam and one of shade"""
    r = np.random.RandomState(2); n = np.convolve(np.tile(r.rand(128), 3), np.ones(7) / 7, 'same')[128:256]; a = np.where(n > .42, 0, 1); b = np.where(np.roll(n, 2) > .47, 2, 1); return [np.concatenate([v, v])[None] for v in (a, b)]
def big(a, k=(4, 6)):
    P = np.concatenate([M.PAL[1], np.zeros((252, 3), np.uint8) + 60]); return np.repeat(np.repeat(P[a], k[1], 0), k[0], 1)
if __name__ == '__main__':
    os.makedirs('build', exist_ok=True); s = sky(); q = sea(); Image.fromarray(big(np.concatenate([s, np.concatenate([q[0]] * 5, 1)]), (2, 3))).save('build/look_sky.png')
    Image.fromarray(np.concatenate([big(np.concatenate([np.full((1, 128), 3), q[i]]), (3, 4)) for i in (0, 2, 4, 6)])).save('build/look_sea.png')
    F = []
    for tr in (0, 1):
        for l in (-2, -1, 0, 1, 2):
            I = np.concatenate([s[:, :128], q[3]] + [np.full((8, 128), 2)]).astype(np.uint8)
            for L in (sail(l, tr and l < 0, tr), wake(l & 1), hull(l)): I[L != 255] = L[L != 255]
            F.append(I[4:58, 30:100])
    Image.fromarray(np.concatenate([np.concatenate([big(f, (4, 6)) for f in F[i:i + 5]], 1) for i in (0, 5)])).save('build/look_boat.png')
