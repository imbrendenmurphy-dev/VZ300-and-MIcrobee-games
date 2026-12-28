"""The islands as they look from the sea: from every side, at every distance.   py tools/isles.py -> build/look_isles.png
Kept in build/isles_NAME.pkl, and seen anew only if this file changed; several cores at once."""
import numpy as np, math, os, sys, random, zlib, pickle
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'concept'))
import mocks as M; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NSIZE, NSIDE, NEAR, FAR = 32, 32, 190., 1500.    # how many distances, how many sides; the distances (units of half a metre)
FX, FY = 154., 103.                         # as in art.py: dots, rows for one unit at a distance of one
# ---------------------------------------------------------------- islands: a map of heights, seen from every side
N = 192; SPAN = 120.                        # dots of map, units (half metres) from the middle to its edge
gx, gy = np.meshgrid((np.arange(N) + .5) / N * 2 - 1, (np.arange(N) + .5) / N * 2 - 1); gx, gy = gx * SPAN, gy * SPAN
SAND, GRASS, ROCK, TREE, WALL, ROOF, WHITE, BAND = range(8)
def rough(seed, s=26):
    return sum(M.noise(s / k, s / k, seed + k, N, N) / k for k in (1, 2, 4)) / 1.75 - .5
def base(seed, r=94, wob=34): return np.clip((r + rough(seed) * wob * 2 - np.hypot(gx, gy)) / 30, 0, 1)
def hill(x, y, r, h, p=2.): return h * np.exp(-(np.hypot(gx - x, gy - y) / r) ** p)
def finish(h, mat, seed, trees, low, high):
    r = random.Random(seed); n = 0
    while n < trees:
        x, y = r.uniform(-80, 80), r.uniform(-80, 80); i, j = int((x / SPAN + 1) * N / 2), int((y / SPAN + 1) * N / 2)
        if not low < h[j, i] < high or mat[j, i] not in (GRASS,): n += .02; continue
        d = np.hypot(gx - x, gy - y); R = r.uniform(4, 6.5); m = d < R; h[m] = np.maximum(h[m], h[j, i] + 3 + np.sqrt(R * R - d[m] ** 2) * 1.2); mat[m] = TREE; n += 1
def tower(h, mat, x, y, r, top, m): q = np.hypot(gx - x, gy - y) < r; h[q] = top; mat[q] = m
def callow():
    b = base(3); h = b * 5 + b * (hill(-34, 22, 34, 34) + hill(4, -20, 26, 14)); mat = np.where(h < 4, SAND, np.where(h > 27, ROCK, GRASS)); finish(h, mat, 5, 16, 5, 18)
    q = (abs(gx - 10) < 9) & (abs(gy - 32) < 7); h[q] = 14; mat[q] = WALL; q = (abs(gx - 10) < 10.5) & (abs(gy - 32) < 8.5); q2 = q & True; hh = 21 - abs(gy - 32) * .8; h[q2] = np.maximum(h[q2], hh[q2]); mat[q2] = ROOF
    return h, mat, [(58, 0, 44., 5.)]                              # x, y, how high, how wide: the light
def gull():
    b = base(17, 80, 40); h = b * 4 + b * (hill(-20, 0, 17, 50, 4) + hill(24, 14, 13, 34, 4) + hill(8, -36, 10, 22, 4)); return h, np.where(h < 3.6, SAND, np.where((h > 43) | ((h > 28) & (gx > 5)) | ((h > 18) & (gy < -20)), WHITE, np.where(h > 8, ROCK, GRASS))), []
def turtle():
    b = base(29, 78, 14); h = b * 3 + hill(0, 0, 58, 30, 3.2) * b; q = np.hypot((gx - 82) / 1.3, gy) < 13; mat = np.where(h < 3.5, SAND, GRASS); h[q] = 17 - np.hypot((gx - 82) / 1.3, gy)[q] * .4; mat[q] = ROCK; finish(h, mat, 8, 13, 9, 31)
    return h, mat, []
def post():
    b = base(51, 72, 30); h = b * 4 + b * hill(-30, 20, 30, 12); mat = np.where(h < 3.2, SAND, GRASS); finish(h, mat, 12, 9, 4, 14)
    q = (abs(gx - 14) < 12) & (abs(gy - 6) < 9); h[q] = 14; mat[q] = WALL; q = (abs(gx - 14) < 13.5) & (abs(gy - 6) < 10.5); hh = 24 - abs(gy - 6) * .9; h[q] = np.maximum(h[q], hh[q]); mat[q] = ROOF; tower(h, mat, -34, -30, 4, 40, WHITE); tower(h, mat, -34, -30, 2.4, 46, ROOF); return h, mat, []
def brothers():
    b = np.clip((np.maximum(54 - np.hypot(gx + 40, gy * .7), 54 - np.hypot(gx - 40, gy * .7)) + rough(63) * 40) / 26, 0, 1); h = b * 4 + b * (hill(-46, 18, 26, 26) + hill(46, -10, 26, 27)); mat = np.where(h < 3.4, SAND, np.where(h > 25, ROCK, GRASS)); finish(h, mat, 14, 12, 4, 20)
    for x, m in ((-34, ROOF), (36, WHITE)): q = (abs(gx - x) < 9) & (abs(gy + 26) < 8); h[q] = np.maximum(h[q], 20 - abs(gy + 26)[q] * .8); mat[q] = m
    q = (abs(gx) < 3) & (abs(gy) < 74); h[q] = 11; mat[q] = WHITE; return h, mat, []
def derived(key):
    """an island seen from the sea, made out of its painting: where it is dry at high water, what stands on it (Paint.up)"""
    import areas as AR, land as L
    p = AR.BY[key].painting(1); dry = ~p.deep; I = p.I; i = np.clip(((gx / SPAN + 1) * 128).astype(int), 0, 255); j = np.clip(((1 - (gy / SPAN + 1) / 2) * 224).astype(int), 0, 223)     # north is up on the painting
    dry[:, :46] &= ~(np.abs(np.arange(224)[:, None] - 124) < 40) | False; f = sum(np.roll(np.roll(dry.astype(float), a, 0), c, 1) for a in (-6, -3, 0, 3, 6) for c in (-6, -3, 0, 3, 6)) / 25; b = f[j, i] * (np.maximum(abs(gx), abs(gy)) < SPAN - 4); seed = sum(map(ord, key)); h = np.clip(b * 1.6 - .5, 0, 1) * 5
    mat = np.where((I == L.G)[j, i], GRASS, SAND); mat = np.where(h < 2.5, SAND, mat); X = lambda x: (x / 128 - 1) * SPAN; Y = lambda y: (1 - y / 112) * SPAN; lights = []; rough_ = rough(seed, 14); n = sum(u[0] == 'house' for u in p.up)
    if key not in FLAT: h = h + b * hill(X(150), Y(80), 40, 11)
    for k, x, y, r in p.up:
        x, y = X(x), Y(y); d = np.hypot(gx - x, gy - y); g = float(h[int((y / SPAN + 1) * N / 2) % N, int((x / SPAN + 1) * N / 2) % N])
        if k == 'cliff': m = np.clip((r * .95 + rough_ * 24 - np.hypot(gx - x, (gy - y) * 1.15)) / 7, 0, 1); top = HIGH.get(key, 44); h = np.maximum(h, m * (top + rough_ * 34 - d * SLOPE.get(key, .15))); mat = np.where(m > .2, SHADE.get(key, ROCK), mat)
        elif k == 'tree': m = d < 6.5; h[m] = np.maximum(h[m], g + 4 + np.sqrt(np.maximum(0, 42 - d[m] ** 2)) * 1.5); mat[m] = TREE
        elif k == 'rock': m = d < r * .8; h[m] = np.maximum(h[m], g + r * .8 - d[m] * .5); mat[m] = ROCK
        elif k in ('house', 'stall', 'works'):
            w, q, top = dict(house=(10, 7, 15), stall=(20, 9, 11), works=(20, 14, 40))[k]; m = (abs(gx - x) < w) & (abs(gy - y) < q); h[m] = g * .6 + top; mat[m] = WALL if k != 'works' else ROOF; m = (abs(gx - x) < w - 1.6) & (abs(gy - y) < q - 1.6); hh = g * .6 + top + 9 - abs(gy - y) * 1.1; h[m] = np.maximum(h[m], hh[m]); mat[m] = ROOF
            if k == 'works': tower(h, mat, x + 12, y, 4, 72, ROOF)
        elif k == 'lamp': lights.append((x, y, 70., 5.))
        elif k == 'light': lights.append((x, y, 26., 3.))
        elif k == 'ship':
            u, v = (gx - x), (gy - y); big = r > 60; w = r * .95; m = (abs(u) < w) & (abs(v) < (16 if big else 13) * (1 - (abs(u) / w) ** 4 * .6)); h[m] = 34 if big else 18 + u[m] * .16; mat[m] = np.where(np.abs(v[m]) > 9, WHITE if big else ROOF, ROOF)
            if big: q = (abs(u) < 55) & (abs(v) < 9); h[q] = 52; mat[q] = WHITE; [tower(h, mat, x + o, y, 6, 80, ROOF) for o in (-30, 0, 30)]
            else: [tower(h, mat, x + o, y, 2.6, t, ROOF) for o, t in ((-24, 60), (18, 74))]
        elif k == 'frame': tower(h, mat, x - 14, y, 3, 34, ROOF); tower(h, mat, x + 14, y, 3, 34, ROOF); m = (abs(gx - x) < 17) & (abs(gy - y) < 3); h[m] = 40; mat[m] = ROOF
        elif k == 'bench': m = (abs(gx - x) < 13) & (abs(gy - y) < 3); h[m] = g + 8; mat[m] = ROOF
        elif k == 'door': m = (abs(gx - x) < 9) & (abs(gy - y) < 3.4); h[m] = 32; mat[m] = ROOF
        elif k == 'whale': m = np.clip(1 - (gx / 92) ** 2 - (gy / 56) ** 2, 0, 1); h = np.sqrt(m) * 46; mat = np.where(h > 26, GRASS, ROCK); m = np.hypot(gx + 40, gy) < 4; h[m] = 70; mat[m] = WHITE; m = (np.hypot(gx + 40, gy) < 13); h = np.where(m & (h < 68), np.maximum(h, 44), h); q = np.hypot(gx - 88, gy - 30) < 16; h[q] = 24; mat[q] = GRASS
    return h, mat.copy(), lights
FLAT = ('bazaar', 'sieve', 'whale', 'salt', 'choir', 'door'); HIGH = dict(tooth=78, cinder=64, whistle=48, salt=34); SLOPE = dict(tooth=.7, cinder=.6); SHADE = dict(tooth=WHITE, salt=WHITE, cinder=ROCK)
import world as WO, functools
ISLES = [('CALLOW', callow), ('GULL ROCK', gull), ('OLD TOM', turtle), ('LAST POST', post), ('BROTHERS', brothers)] + [(p[1], functools.partial(derived, p[0])) for p in WO.PLACES[5:]]
LIGHT = (-.62, .50, .60)                    # where the sun is: x east, y north, up
def views(k, sides=None):
    """-> [side][size] dots (255 clear), the middle of the island always in the middle of the middle cell, the last row on the water"""
    h, mat, lights = ISLES[k][1](); dy, dx = np.gradient(h, SPAN * 2 / N); ln = np.sqrt(dx * dx + dy * dy + 1); lum = (-dx * LIGHT[0] - dy * LIGHT[1] + LIGHT[2]) / ln
    out = []; Q = 300
    for s in sides or range(NSIDE):
        a = s / NSIDE * 2 * math.pi                                   # the island is seen from this bearing (0 north, east next)
        out.append([])
        ex, ey = math.sin(a), math.cos(a); rx, ry = -ey, ex           # from the island to the eye; what is to our right as we look at it
        v = np.linspace(-SPAN * 1.3, SPAN * 1.3, Q)[:, None]          # nearest first
        for z in range(NSIZE):
            d = NEAR * (FAR / NEAR) ** (z / (NSIZE - 1)); k2 = min(15, int(math.ceil((SPAN * FX / d - 2) / 4))); W = (2 * k2 + 1) * 4; px = (np.arange(W) + .5 - W / 2) * d / FX
            wx, wy = px[None] * rx - v * ex * -1 * -1, px[None] * ry - v * ey; wx, wy = px[None] * rx + -v * ex, px[None] * ry + -v * ey; i = np.round((wx / SPAN + 1) * N / 2 - .5).astype(int); j = np.round((wy / SPAN + 1) * N / 2 - .5).astype(int)
            ok = (i >= 0) & (i < N) & (j >= 0) & (j < N); i, j = i.clip(0, N - 1), j.clip(0, N - 1); H = np.where(ok, h[j, i], 0) * (1 if SPAN * FX / d <= W / 2 else np.clip((W / 2 - abs(np.arange(W) + .5 - W / 2)) / 9, 0, 1)[None]); MM = mat[j, i]; L = lum[j, i]
            R = 24; FY_ = min(FY, (R - 1.4) * d / max([h.max()] + [q[2] for q in lights])); I = np.full((R, W), 255, np.uint8); T = M.TX[:R, :W]
            for y in range(R):
                e = (R - 1 - y + .35) * d / FY_; hit = H > max(e, .8); any_ = hit.any(0); f = hit.argmax(0); c = np.arange(W); m = MM[f, c]; l = L[f, c]; near = v[f, 0]
                col = np.full(W, 1); lit = (l > .42) | (l > .10) & (T[y] < .3); col = np.where(np.isin(m, (GRASS, ROCK, TREE)), np.where(lit, 1, 2), col)
                col = np.where((m == ROCK) & (l > .72), 0, col); col = np.where((m == GRASS) & (l > .80) & (T[y] < .35), 0, col); col = np.where((m == TREE) & (l > .75), 0, col)
                col = np.where(m == SAND, 3, col); col = np.where(m == WHITE, np.where(lit, 0, 2), col); col = np.where(m == WALL, np.where(lit, 0, 2), col); col = np.where(m == ROOF, 3, col); I[y] = np.where(any_, col, 255)
            for x, yy, top, w in lights:                              # the lighthouse is thin: drawn, so that it is never lost
                sx = (x * rx + yy * ry) * FX / d + W / 2; depth = -(x * ex + yy * ey); w2 = max(2, w * 2 * FX / d); hidden = np.where((v[:, 0] > 1e9), 0, 0)
                for y in range(R):
                    e = (R - 1 - y + .35) * d / FY_
                    if e > top: continue
                    for q in range(int(round(sx - w2 / 2)), int(round(sx + w2 / 2))):
                        if 0 <= q < W and not (H[v[:, 0] < depth - 6, q] > e).any(): f = e / top; I[y, q] = 2 if f > .88 or (w2 >= 4 and q >= sx + w2 / 2 - 1.2) else 3 if .28 < f < .46 or .62 < f < .78 else 0
            m = I != 255; edge = M.rim(m)
            if d < 900: I[edge] = 2                                   # a line round it: cyan and buff would melt into the sky
            t = np.nonzero((I != 255).any(1))[0]; I = I[t.min():] if len(t) else I[-1:]; out[-1].append(I)
    return out
def some(a): return views(*a)
def allviews():
    """-> [island][side][distance]"""
    src = open(os.path.abspath(__file__)).read(); src = src[src.index('LIGHT = ('):src.index('def some(')].encode(); out = {}; todo = []; key = {}
    for k, (n, f) in enumerate(ISLES):
        q = f(); key[k] = zlib.crc32(src + np.float32(q[0]).tobytes() + np.uint8(q[1]).tobytes() + repr(q[2]).encode())
        try: c, out[k] = pickle.load(open('build/isles_%d.pkl' % k, 'rb')); assert c == key[k]
        except Exception: todo.append(k)
    if todo:
        jobs = [(k, list(range(s, s + 4))) for k in todo for s in range(0, NSIDE, 4)]
        with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as ex:
            got = {}
            for (q, sd), g in zip(jobs, ex.map(some, jobs)):
                got.setdefault(q, []).extend(g)
                if len(got[q]) == NSIDE: out[q] = got.pop(q); pickle.dump((key[q], out[q]), open('build/isles_%d.pkl' % q, 'wb'))
    return [out[k] for k in range(len(ISLES))]
if __name__ == '__main__':
    import art; from PIL import Image
    ks = [k for k, p in enumerate(WO.PLACES) if p[0] in sys.argv[1:]] or range(5, len(ISLES))
    A = np.full((len(ks) * 27, 5 * 130), 255, np.uint8)
    for r, k in enumerate(ks):
        v = views(k, [0, 6, 12, 20, 26]); y = (r + 1) * 27 - 1
        for i in range(5): I = v[i][(4, 4, 12, 4, 20)[i]]; x = i * 130 + 65 - I.shape[1] // 2; A[y - I.shape[0]:y, x:x + I.shape[1]] = I
    Image.fromarray(art.big(A, (2, 3))).save('build/look_isles.png')
