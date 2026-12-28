"""The islands as one walks on them: 256 x 224 dots, each at high and low water, by day and by night; the cave; the people.   py tools/land.py -> build/look_land_*.png
A painting on the card is 16 units of 2K: the picture, the same two dots further along, what is solid (64 x 56 cells of 4 x 4 dots), and a page for who is there (build.py).
Cells: 0 free, 1 solid, 2 deep water, 16 and more: a place where something happens (Z)."""
import numpy as np, math, os, sys, random, importlib.util
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, 'tools')
import art as A, hero as HE
_s = importlib.util.spec_from_file_location('mocks_land', 'concept/mocks.py'); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
W, H = M.W, M.H = 256, 224; G, Y, B, R = 0, 1, 2, 3
xx, yy = M.xx, M.yy = np.meshgrid(np.arange(W), np.arange(H)); V = yy * 1.5; TX = M.TX = np.tile(M.BAY, (H // 4, W // 4)); CHK = M.CHK = (xx + yy) & 1 == 0
Z = dict(BOAT=16, FISH=17, VENT=18, **{'D%d' % i: 20 + i for i in range(10)}, **{'S%d' % i: 30 + i for i in range(10)}, DOOR=20, SPOT=30); Z.update(HOUSE=Z['S0'], LAMP=Z['S1'], CAVEIN=Z['D0'], CAVEOUT=Z['D0'])
def fbm(s, seed): return sum(M.noise(s / k, s / k / 1.5, seed + k, W, H) / k for k in (1, 2, 4)) / 1.75 - .5
def blob(x, y, rx, ry, wob, n): return (np.hypot((xx - x) / rx, (V - y * 1.5) / ry) - 1) * min(rx, ry) + n * wob       # below 0: inside; about dots
class Paint:
    def __init__(s): s.I = np.full((H, W), B, np.uint8); s.solid = np.zeros((H, W), bool); s.deep = np.zeros((H, W), bool); s.bed = np.zeros((H, W), bool); s.glow = np.zeros((H, W), bool); s.zones = []; s.up = []
    def z(s, n, x0, y0, x1, y1): s.zones.append((Z[n], x0 // 4, y0 // 4, (x1 + 3) // 4, (y1 + 3) // 4))
    def block(s, x0, y0, x1, y1): s.solid[y0:y1, x0:x1] = True
    def kinds(s):
        """64 x 56 cells: 0 free, 1 solid, 2 deep, 3 deep but one can walk on the bottom with the anchor"""
        f = lambda m: m.reshape(56, 4, 64, 4).mean((1, 3)); c = np.where(f(s.deep) > .4, 2, 0); c = np.where((c == 2) & (f(s.bed) > .4), 3, c); c = np.where(f(s.solid) > .4, 1, c); c[:, 0] = c[:, -1] = c[0] = c[-1] = 1
        for z, x0, y0, x1, y1 in s.zones: c[y0:y1, x0:x1] = 0
        return c.astype(np.uint8)
    def cells(s):
        """the same, with 16 and more where something happens (Z)"""
        c = s.kinds()
        for z, x0, y0, x1, y1 in reversed(s.zones): c[y0:y1, x0:x1] = z
        return c
    def tree(s, x, y, r):
        s.up.append(('tree', x, y, r)); M.tree(s.I, x, y, r); s.solid |= M.ell(x, y + 1, r + 1, r * .8 + 1)
    def rock(s, x, y, rx, ry, seed=1, solid=True):
        s.up.append(('rock', x, y, max(rx, ry))); n = M.noise(5, 4, seed, W, H); m = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 < .8 + n * .5; I = s.I; I[M.rim(m)] = B; l = (x - xx) / rx * .6 + (y - yy) / ry * .8 + (n - .5) * .8
        I[m] = R; I[m & (l > .25)] = Y; I[m & (l < -.35) & CHK] = B
        if solid: s.solid |= m
def ground(p, d, grass, seed):
    """sand to where d is 0, grass from grass on; tufts, flowers"""
    I = p.I; n = M.noise(5, 4, seed, W, H); r = random.Random(seed); I[d < 0] = Y; I[(d < -2) & (TX > .93) & (n > .5)] = R; g = d < grass; I[g] = G; I[M.rim(g) & (d < 0)] = B; I[g & (n > .80) & CHK] = Y
    for i in range(90):
        x, y = r.randint(6, W - 8), r.randint(6, H - 8)
        if d[y, x] < grass - 7:
            if i % 3: M.art(I, "Y.Y .Y.", x, y, dict(Y=Y))
            elif i % 2: M.art(I, ".R. RYR .R.", x, y, dict(Y=Y, R=R))
            else: M.art(I, "B.B .B.", x, y, dict(B=B))
def water(p, wet, d, low, seed):
    """wet: the edge of the water now; d: where it is at high water.  Between the two the bottom is bare"""
    I = p.I; r = random.Random(seed); n2 = M.noise(6, 4, seed + 5, W, H); w = wet > 0; p.deep |= w
    for i in range(330): x, y = r.randint(0, W - 1), r.randint(0, H - 1); q = r.randint(2, 7); M.line(I, x, y, x + q, y, G if i % 5 else Y) if wet[y, x] > 9 and wet[y, min(W - 1, x + q)] > 7 else None
    I[w & (wet < 1.6)] = Y; I[w & (wet > 3.2) & (wet < 4.6)] = G; I[w & (wet > 7) & (wet < 7.8) & (n2 > .5)] = G
    if low:
        b = ~w & (d > 0); I[b] = Y; I[b & (xx % 4 == 1) & (yy % 3 == 1)] = R; I[b & (xx % 4 == 3) & (yy % 6 == 2) & (n2 > .45)] = R; I[b & (n2 > .84)] = B; I[b & (n2 > .84) & M.rim(~(b & (n2 > .84)))] = G; I[b & (d < 1.4)] = R
        for i in range(60):
            x, y = r.randint(4, W - 6), r.randint(4, H - 6)
            if b[y, x] and b[y + 2, x + 3]: M.art(I, (".R. RRR R.R", "G.. .GG GG.", "BB BY")[i % 3], x, y, dict(R=R, G=G, B=B, Y=Y))
def boat(p, x, y, low):
    I = p.I; m = M.ell(x, y, 10, 4.5); I[M.rim(m)] = B if low else Y; I[m] = R; I[M.ell(x, y - .5, 7, 2.4)] = B; M.line(I, x - 5, y, x + 5, y, Y); M.line(I, x, y, x, y - 15, Y if not low else B); M.line(I, x + 1, y, x + 1, y - 15, B); M.art(I, "RRR RR", x + 2, y - 15, dict(R=R)); p.solid |= M.ell(x, y, 11, 5)
def house(p, x, y, home=True):
    """its door at x, y"""
    p.up.append(('house', x, y, 0))
    I = p.I; h = M.poly([(x - 17, y - 11), (x - 12, y - 24), (x + 10, y - 24), (x + 16, y - 11)]); I[M.rim(h)] = B; I[h] = R; I[h & (yy % 3 == 0) & ((xx + yy) % 4 < 2)] = B; I[y - 28:y - 21, x + 5:x + 9] = B; I[y - 27:y - 22, x + 6:x + 8] = Y
    I[y - 11:y + 1, x - 14:x + 14] = B; I[y - 10:y, x - 13:x + 13] = Y; I[y - 7:y, x - 3:x + 3] = B; I[y - 6:y, x - 2:x + 2] = R; I[y - 3, x + 1] = Y
    for q in (-10, 6): I[y - 8:y - 4, x + q:x + q + 5] = B; I[y - 7:y - 5, x + q + 1:x + q + 4] = Y; p.glow[y - 7:y - 5, x + q + 1:x + q + 4] = True
    p.block(x - 17, y - 24, x + 17, y); home and p.z('HOUSE', x - 3, y, x + 3, y + 3)
def light(p, x, y):
    """the lamp: its door at x, y"""
    p.up.append(('lamp', x, y, 0))
    I = p.I; I[y - 42:y + 1, x - 8:x + 8] = np.where(np.abs(xx[y - 42:y + 1, x - 8:x + 8] - x + .5) < 5.5 + (yy[y - 42:y + 1, x - 8:x + 8] - y + 42) * .055, B, I[y - 42:y + 1, x - 8:x + 8])
    for j in range(y - 41, y):
        w = 4.6 + (j - y + 42) * .055; q = np.abs(xx[j] - x + .5) < w; k = (j - y + 41) // 7 % 2; I[j][q] = R if k else Y; s = q & (xx[j] > x + w * .35); I[j][s & CHK[j]] = B
    I[y - 44:y - 42, x - 8:x + 8] = B; I[y - 51:y - 44, x - 5:x + 5] = B; I[y - 50:y - 44, x - 4:x + 4] = G; I[y - 50:y - 44, [x - 1, x]] = B; h = M.poly([(x - 7, y - 51), (x - 1, y - 57), (x + 1, y - 57), (x + 7, y - 51)]); I[h] = R; I[M.rim(h)] = B
    I[y - 8:y + 1, x - 3:x + 3] = B; I[y - 7:y + 1, x - 2:x + 2] = R; p.block(x - 8, y - 50, x + 8, y + 1); p.z('LAMP', x - 3, y + 1, x + 3, y + 4)
def callow(low):
    p = Paint(); n = fbm(34, 3); d = np.minimum(blob(104, 96, 88, 118, 34, n), blob(150, 60, 62, 70, 26, n)); reef = blob(64, 205, 21, 17, 14, n)
    path = np.abs(xx - 92 + (V - 262) * .5 - np.sin(V * .07) * 7) - 11 + n * 10; path = np.where((yy > 150) & (yy < 206), path, 99)
    wet = np.minimum(np.minimum(d - 17, reef - 9), path) if low else np.minimum(d, reef + 11); water(p, wet, d, low, 4); ground(p, d, -13, 6)
    r = blob(150, 40, 44, 40, 22, n) < 0; r &= d < -8                                                       # the rock the lamp stands on
    p.I[r] = np.where(M.noise(6, 5, 12, W, H) > .72, Y, G)[r]; e = r & ~np.roll(r, -7, 0); p.I[e] = R; p.I[e & (xx % 7 < 1)] = B; p.I[np.roll(e, 1, 0) & ~r] = B; stair = (np.abs(xx - 146) < 8) & e; p.I[stair] = np.where(yy % 2 == 0, B, Y)[stair]; p.solid |= e & ~stair
    for x, y, k in ((40, 60, 8), (28, 84, 7), (66, 40, 8), (88, 28, 7), (52, 128, 7), (124, 132, 8), (176, 86, 7), (112, 60, 6), (150, 152, 6), (76, 150, 7), (30, 108, 6), (104, 18, 6)): p.tree(x, y, k)
    house(p, 78, 96); light(p, 146, 58); I = p.I
    I[108:122, 30:62] = np.where((yy[108:122, 30:62] % 4) < 2, R, B); [M.art(I, ".G. GGG .Y.", x, y, dict(G=G, Y=Y)) for x in (33, 41, 49, 56) for y in (108, 114)]; p.block(30, 108, 62, 122)       # the garden
    I[127:134, 178:228] = R; I[127:134, 178:228:5] = B; I[134, 178:228] = B; I[126, 178:228] = B                                                                          # the jetty
    for x in (190, 206, 222): I[134:138, x:x + 2] = B if low else R
    p.deep[127:134, 176:228] = False; p.solid[124:127, 184:230] = True; p.solid[134:137, 184:230] = True; boat(p, 239, 131, low); p.z('BOAT', 220, 128, 228, 134); p.z('FISH', 204, 128, 216, 134)
    p.rock(182, 112, 7, 5, 5); p.rock(120, 172, 6, 4, 6); p.rock(28, 136, 6, 4, 7)
    p.rock(52, 207, 6, 5, 9); p.rock(76, 211, 5, 3, 3)
    if low: p.solid[210:220, 60:70] = False; p.deep[206:220, 60:70] = False; I[214:220, 60:70] = np.where(yy[214:220, 60:70] % 2 == 0, B, Y); p.z('D0', 60, 214, 70, 219)
    return p
def gull(low):
    p = Paint(); n = fbm(30, 17); d = blob(118, 118, 96, 122, 40, n); cove = blob(190, 122, 30, 46, 14, n); d = np.maximum(d, -cove)
    wet = np.where(cove < 0, np.maximum(blob(230, 126, 30, 30, 10, n) * -1, d - 14), d - 14) if low else d; wet = np.where((cove < 3) & low, np.where(xx > 214, 6, -6), wet) if low else wet
    water(p, wet, d, low, 9); ground(p, d, -16, 21); I = p.I
    n2 = M.noise(7, 9, 4, W, H); c = np.minimum(blob(112, 62, 62, 62, 26, n), blob(168, 56, 48, 42, 16, n)); m = c < 0; f = m & ~np.roll(m, -20, 0); t = m & ~f                          # white cliffs: the top, and the face below it
    I[t] = np.where(n2 > .66, Y, G)[t]; I[f] = Y; I[f & ((xx * 3 + (n2 * 22).astype(int)) % 11 < 2)] = B; I[f & (yy % 5 == 0) & (n2 > .55)] = R; I[f & CHK & (np.roll(m, -5, 0) == 0)] = B; I[M.rim(m)] = B; I[t & np.roll(f, -1, 0)] = B; p.solid |= m
    for x, y in ((90, 34), (128, 40), (160, 34), (104, 52), (150, 52), (70, 44)): M.art(I, ".YYY.. YYBYR. YYYY.. .BYYBB", x, y, dict(Y=Y, B=B, R=R))                                    # nobody home but gulls
    x, y = 186, 103; q = M.ell(x, y - 5, 8, 8) & (yy < y + 1); I[M.rim(q) & (yy <= y)] = R; I[q] = B; p.solid |= M.ell(x, y - 5, 10, 10) & (yy < y)
    if low: p.z('CAVEIN', x - 4, y - 3, x + 4, y + 1)
    else: I[y - 3:y + 1, x - 7:x + 7] = np.where((yy[y - 3:y + 1, x - 7:x + 7] % 2 == 0), G, B)
    for a in ((40, 104, 7), (52, 86, 6), (150, 164, 7), (96, 178, 6)): p.tree(*a)
    for i, a in enumerate(((60, 160, 9, 6), (118, 142, 8, 6), (140, 186, 7, 4), (84, 122, 7, 5), (152, 130, 6, 5))): p.rock(*a, seed=i + 3)
    boat(p, 47, 184, True); p.z('BOAT', 56, 180, 64, 188); return p
def cave(high):
    p = Paint(); n = fbm(22, 40); I = p.I
    fl = np.minimum.reduce([blob(128, 176, 26, 40, 14, n), blob(120, 128, 58, 50, 18, n), blob(128, 54, 48, 40, 14, n)]); fl = np.minimum(fl, np.where((abs(xx - 128) < 34) & (yy > 60) & (yy < 120), -5, 99)); f = fl < 0
    n2 = M.noise(5, 4, 8, W, H); I[:] = B; I[(n2 > .72) & (TX > .6)] = R; w = ~f & np.roll(f, -11, 0); I[w] = R; I[w & ((xx + (n2 * 9).astype(int)) % 7 == 0)] = B; I[w & (n2 > .7)] = Y; I[M.rim(w | f) & ~f] = B; I[f] = Y; I[f & (TX > .55)] = R; I[f & (TX > .9)] = B; I[f & (n2 > .8)] = R; p.solid |= ~f
    pit = f & (np.abs(yy - 84 - np.sin(xx * .15) * 2) < 13); low = f & (V > 268 + n * 14); r = random.Random(2)
    I[pit] = B; I[pit & ~np.roll(pit, 3, 0)] = R; I[M.rim(pit) & f] = B; p.deep |= pit
    if high:
        for q in (pit, low): I[q] = B; I[M.rim(~q) & q] = Y; p.deep |= q
        for i in range(260): x, y = r.randint(60, 200), r.randint(60, 220); (pit | low)[y, x] and (pit | low)[y, min(255, x + 5)] and M.line(I, x, y, x + 4, y, G)
        I[69:100, 122:136] = B; I[69:100, 123:135] = R; I[69:100, 126:128] = Y; I[69:100, 131] = B; p.deep[64:104, 121:137] = False                       # the log floats: a bridge
    else:
        I[88:94, 104:150] = R; I[88, 104:150] = Y; I[94, 104:150] = B; I[89:94, 146:150] = Y; I[low & (n2 > .6)] = B
        q = (abs(xx - 128) < 8) & (yy > 198) & f; I[q & (TX > .3)] = G; p.z('CAVEOUT', 116, 200, 140, 208); p.solid[196:212, 114:142] = False
    for x, y in ((96, 116), (160, 118), (92, 150), (152, 146), (100, 44), (158, 46)): p.rock(x, y, 5, 4, x)
    return p
def jetty(p, x0, x1, y, low):
    """planks from the shore out to the east or the west; its far end is where the boat lies"""
    I = p.I; I[y - 4:y + 3, x0:x1] = R; I[y - 4:y + 3, x0:x1:5] = B; I[[y - 5, y + 3], x0:x1] = B; p.deep[y - 4:y + 3, x0:x1] = False; p.solid[y - 7:y - 4, x0:x1] = True; p.solid[y + 3:y + 6, x0:x1] = True
    for x in range(x0 + 6, x1 - 4, 14): I[y + 4:y + 7, x:x + 2] = B if low else R
def tom(low):
    """an island that is a very old turtle: the shell, the head to the east, four flippers"""
    p = Paint(); n = fbm(30, 29); sh = blob(112, 110, 84, 128, 9, n); head = blob(222, 108, 23, 25, 3, n); neck = np.where((xx > 180) & (xx < 212), np.abs(V - 163) - 17 + n * 4, 99); fl = np.minimum.reduce([blob(a, b, c, e, 5, n) for a, b, c, e in ((172, 40, 24, 20), (174, 182, 24, 20), (46, 34, 20, 17), (44, 190, 22, 17))])
    d = np.minimum.reduce([sh, head, neck, fl]); wet = np.minimum.reduce([sh - (0 if low else -13), head, np.where(low, neck, neck + 5), fl if low else fl + 14]); I = p.I
    water(p, wet, np.where(wet > 0, wet, -9), False, 31); skin = wet <= 0; I[skin] = G; I[skin & (n > .12) & CHK] = Y; I[skin & (TX > .9)] = B; I[M.rim(skin) & (wet < 1.5)] = B                             # skin
    s = sh < -13; rim = (sh < 0) & ~s; I[rim & (wet <= 0)] = Y; I[rim & (wet <= 0) & (((np.degrees(np.arctan2(V - 165, xx - 112)) + 360) % 12) < 1.6)] = B; I[rim & (wet <= 0) & (TX > .8)] = R                                        # the edge of the shell, bare at low water
    g = sh < -20; I[s] = R; I[s & CHK] = B; I[g] = G; r = random.Random(5); q = M.noise(6, 5, 77, W, H); I[g & (q > .78) & CHK] = Y
    hx = [(112 + i * 34, 110 + j * 30 + (i % 2) * 15) for i in range(-3, 4) for j in range(-3, 4)]; D = np.sort(np.stack([np.hypot(xx - a, (yy - b) * 1.25) for a, b in hx]), 0); seam = (D[1] - D[0] < 2.6) & s & (q > .3); I[seam] = R; I[seam & CHK] = B       # the plates of the shell, under the grass
    for i in range(46):
        x, y = r.randint(30, 190), r.randint(20, 200)
        if sh[y, x] < -26: M.art(I, (".R. RYR .R.", "Y.Y .Y.", "B.B .B.")[i % 3], x, y, dict(Y=Y, R=R, B=B))
    for x, y, k in ((72, 62, 8), (92, 48, 7), (136, 54, 8), (60, 100, 7), (150, 96, 8), (76, 146, 8), (128, 164, 7), (158, 140, 6)): p.tree(x, y, k)
    I[M.rim(head < 0)] = B; I[104:107, 226:233] = B; I[107, 228:231] = B; I[113, 236:244] = B; I[112, 243:246] = B; I[108:110, 242] = B                                                      # his eye is shut
    for a in ((97, 112, 6, 5), (116, 84, 5, 4)): p.rock(*a, seed=a[0])
    p.deep[(head < 0)] = False; p.solid |= (head < 0) & (xx > 218); jetty(p, 8, 40, 117, low); boat(p, 14, 126, False) if False else None; p.solid[112:121, 8:12] = True
    m = (np.abs(yy - 116) < 4) & (xx > 36) & (xx < 60); p.deep[m] = False; I[m & (sh > -20)] = Y; boat(p, 18, 130, low and False); p.z('BOAT', 12, 112, 24, 120); p.z('FISH', 28, 112, 36, 120); return p
def post(low):
    p = Paint(); n = fbm(28, 51); d = blob(120, 104, 74, 88, 26, n); bar = np.where(yy > 120, np.abs(xx - 96 - np.sin(yy * .06) * 14) - 13 + n * 10, 99); isl = blob(92, 200, 24, 16, 8, n)
    wet = np.minimum(np.minimum(d - 12, bar), isl - 5) if low else np.minimum(d, isl + 14); water(p, wet, d, low, 44); ground(p, d, -12, 52); I = p.I
    house(p, 118, 84, False); I[60:64, 100:134] = np.where((xx[60:64, 100:134] // 2 + yy[60:64, 100:134]) % 3 > 0, Y, B); M.art(I, "BBBBBBBBB BYYYYYYYB BYBYYYBYB BYYBYBYYB BYYYBYYYB BYYYYYYYB BBBBBBBBB", 114, 66, dict(B=B, Y=Y))      # an envelope over the door
    I[84:98, 146:154] = B; I[85:97, 147:153] = R; I[88, 148:152] = B; I[83, 147:153] = B; I[92:94, 149:151] = Y; p.block(145, 88, 155, 98)                              # the pillar box
    for x, y, k in ((72, 74, 7), (84, 56, 7), (160, 64, 7), (170, 96, 6), (66, 112, 6)): p.tree(x, y, k)
    path = (np.abs(xx - 118 - np.clip(yy - 100, 0, 30) * .9) < 5) & (yy > 84) & (yy < 128) & (d < -4); I[path & (TX > .3)] = Y
    jetty(p, 172, 236, 118, low); p.solid[112:121, 232:236] = True; boat(p, 226, 130, low); p.z('BOAT', 220, 112, 232, 120); p.z('FISH', 196, 112, 212, 120); q = (np.abs(yy - 117) < 4) & (xx > 150) & (xx < 176); p.deep[q] = False; I[q & (d > -3)] = Y
    p.rock(74, 134, 6, 4, 4); p.rock(142, 134, 6, 4, 8); p.rock(104, 206, 5, 3, 2); return p
def brothers(low):
    """two gardens and a wall; the sea goes round the end of it"""
    p = Paint(); n = fbm(30, 63); d = np.minimum(blob(84, 96, 62, 104, 22, n), blob(172, 98, 62, 104, 22, n)); bay = blob(128, 196, 70, 34, 16, n)
    wet = np.minimum(d - 10, bay) if low else d; water(p, wet, d, low, 64); ground(p, d, -12, 66); I = p.I
    house(p, 72, 78, False); house(p, 184, 78, False); I[54:67, 168:201] = np.where(I[54:67, 168:201] == R, G, I[54:67, 168:201])                                                             # one roof is red, the other is not
    for x0 in (40, 188):
        I[102:118, x0:x0 + 28] = np.where((yy[102:118, x0:x0 + 28] % 4) < 2, R, B); p.block(x0, 102, x0 + 28, 118); [M.art(I, ".G. GGG .Y.", x, y, dict(G=G, Y=Y)) for x in range(x0 + 2, x0 + 26, 7) for y in (102, 109)]
    for x, y, k in ((44, 56, 7), (96, 48, 7), (212, 54, 7), (156, 50, 7), (100, 136, 7), (160, 138, 7), (222, 118, 6)): p.tree(x, y, k)
    w = (np.abs(xx - 128) < 5) & (yy > 6) & (yy < 176); I[w] = Y; I[w & (yy % 4 == 0)] = B; I[w & (yy % 4 > 0) & ((xx + (yy // 4 % 2) * 4) % 8 == 0)] = B; e = w & (xx > 130); I[e & CHK] = R; I[M.rim(w)] = B; p.solid |= w
    M.art(I, "YYYYYYYYYYY YBYBYBYBYBY YYYYYYYYYYY", 110, 110, dict(Y=Y, B=B))
    jetty(p, 8, 44, 130, low); p.solid[124:133, 8:12] = True; boat(p, 18, 143, low); p.z('BOAT', 12, 124, 24, 132); p.z('FISH', 28, 124, 40, 132); q = (np.abs(yy - 129) < 4) & (xx > 40) & (xx < 64); p.deep[q] = False; I[q & (d > -3)] = Y
    if low: p.rock(98, 190, 6, 4, 3); p.rock(156, 194, 6, 4, 6)
    return p
def night(p):
    """half of everything goes dark, but for what is lit"""
    q = Paint(); q.__dict__.update(p.__dict__); I = p.I.copy(); g = I == G; y = I == Y; r = I == R; I[g & CHK] = B; I[r & CHK] = B; I[y & CHK] = B; I[p.deep & (p.I == G)] = B; I[p.glow] = Y; q.I = I; return q
def packed(p, who, spot):
    """64 sectors: the picture, the same two dots further along, the cells, who is here and where what happens (src/land.asm: paint)"""
    I = p.I; k = p.kinds().reshape(56, 16, 4); assert len(who) <= 12 and len(p.zones) <= 12, (len(who), len(p.zones)); w = (bytes([len(who)]) + bytes(v for q in who for v in q)).ljust(50, b'\0') + bytes([len(p.zones)]) + bytes(v for q in p.zones for v in q)
    o = A.pack(I).tobytes() + A.pack(np.roll(I, -2, 1)).tobytes() + (k[..., 0] << 6 | k[..., 1] << 4 | k[..., 2] << 2 | k[..., 3]).astype(np.uint8).tobytes().ljust(1024, b'\0') + w.ljust(510, b'\0') + bytes(spot); assert len(o) == 59 * 512, len(o); return o.ljust(32768, b'\0')
# ---------------------------------------------------------------- who walks about.  L blue, T red, S yellow, C green
K = dict(L=B, T=R, S=Y, C=G)
def fig(s, flip=False, w=None):
    q = s.split(); w = max(map(len, q)); a = np.full((len(q), (w + 3) // 4 * 4), 255, np.uint8)
    for j, r in enumerate(q):
        for i, c in enumerate(r[::-1] if flip else r):
            if c != '.': a[j, i] = K[c]
    return a
FIG = {}
FIG.update({'B%d' % i: b for i, b in enumerate(HE.BLADE)}); FIG.update({'ARC%d' % i: a[0] for i, a in enumerate(HE.ARC)})
FIG.update(LAMPA=fig(' '.join(['SSSSSSSS'] * 6)), LAMPB=fig("....S....SS....S.... .....S...SS...S..... ......S.SSSS.S...... .......SSSSSS....... SSSS..SSSSSSSS..SSSS ..SSSSSSSSSSSSSSSS.. SSSS..SSSSSSSS..SSSS .......SSSSSS....... ......S.SSSS.S...... .....S...SS...S..... ....S....SS....S...."))      # Callow's lamp, and as it flashes
FIG.update(HCONCH=HE.CONCHER, HOLD=HE.HOLD, SHD=HE.SHD, SHS=HE.SHS, SPARK=HE.SPARK,
    NAN=fig("...LLLL... ..LSSSSL.. .LSSSSSSL. .LSLSSLSL. .LSSSSSSL. ..LLSSLL.. .LTTTTTTL. LTTTCCTTTL LSTCCCCTSL .LTCCCCTL. .LTTTTTTL. .LLLLLLLL."), BRANN=fig("..LLLLLL.. .LCCCCCCL. LCCCCCCCCL .LSLSSLSL. .LSSSSSSL. .LTTTTTTL. ..LTTTTL.. .LLTTTTLL. LSCLTTLCSL .LCCLLCCL. .LCCCCCCL. .LLL..LLL."),
    PELL=fig("..LLLLLL.. .LLSSSSLL. LTTTTTTTTL .LSLSSLSL. .LSLSSLSL. ..LSSSSL.. .LCCCCCCL. LCCSSSSCCL LSCSTTSCSL .LCSSSSCL. .LCCCCCCL. ..LL..LL.."), CAT=fig("L...L....... LL.LL.....LL LTLTL....LTL LSTSL....LTL LTTTLLLLLTL .LTTTTTTTL. .LTLTTTLTL. .LL.LLL.LL."),
    HOB=fig("..LLLLLL.. .LTTTTTTL. .LSSSSSSL. .LSLSSLSL. LSSSLLSSSL LSSSSSSSSL .LSSSSSSL. .LTTSSTTL. LSTTTTTTSL .LTTTTTTL. .LCCLLCCL. .LLL..LLL."), NOB=fig("..LLLLLL.. .LCCCCCCL. .LSSSSSSL. .LSLSSLSL. LSSSLLSSSL LSSSSSSSSL .LSSSSSSL. .LCCSSCCL. LSCCCCCCSL .LCCCCCCL. .LTTLLTTL. .LLL..LLL."),
    TUP=fig("...LLLL. ..LLLSLL SSSLLLLL ..LSSLLL ..LTTLLL ..LTTTLL ...LTTL. ...LLLLL ..LTTTTL ..LTTTTL ..LTTTTL ..LLLLLL"), GMAP=fig("LLLLLLLLLLLL LSSSSLSSSSSL LSCCSLSSTSSL LSCCSLSTSSSL LSSSTLTSCCSL LSSSSLSSCCSL LSSSSLSSSSSL LLLLLLLLLLLL"),
    TOM=fig("...LLLL... .LLSSSSLL. LSSLLLSSSL LSSLLLLSSL LSSLLLSSSL .LLSSSSLL. ...LLLL..."), GROD=fig(".........LL ........LTL .......LTL. ......LTL.. .....LTL... ..LLLTL.... .LSLTL..... .LLTL...... .LTL....... LTL........ LL........."), GPEN=fig("......LLL .....LSSL ....LSSL. ...LSSL.. ..LTSL... .LTTL.... LLLL..... L........"), GLETTER=fig("LLLLLLLLLL LLSSSSSSLL LSLSSSSLSL LSSLLLLSSL LSSSTTSSSL LSSSSSSSSL LLLLLLLLLL"), GSTAMP=fig("LLLLLLLLL LSSSSSSSL LSTTSTTSL LSTTTTTSL LSSTTTSSL LSSSTSSSL LSSSSSSSL LLLLLLLLL"),
    CHEST=fig("LLLLLLLLLLLL LTTTTTTTTTTL LTSTTTTTTSTL LLLLLSSLLLLL LTTTTSSTTTTL LTSTTTTTTSTL LLLLLLLLLLLL"), CHESTO=fig("LLLLLLLLLLLL LSSSSSSSSSSL LTTTTTTTTTTL LLLLLLLLLLLL LTTTTSSTTTTL LTSTTTTTTSTL LLLLLLLLLLLL"),
    CRAB0=fig(".TT......TT. TT.LLLLLL.TT T.LTTTTTTL.T .LTSLTTLSTL. .LTTTTTTTTL. ..LTTTTTTL.. .L.L.LL.L.L."), CRAB1=fig("TT........TT TT.LLLLLL.TT .TLTTTTTTLT. .LTSLTTLSTL. .LTTTTTTTTL. ..LTTTTTTL.. L.L.L..L.L.L"), CRABU=fig(".L..L..L..L. ..L.L..L.L.. ..LLLLLLLL.. .LSSSSSSSSL. TLSSSSSSSSLT TT.LSSSSL.TT ....LLLL...."),
    GULL0=fig("LL........LL SSLL.LL.LLSS .SSSLSSLSSS. ...SSSSSS... ....SLLS.... .....TT....."), GULL1=fig(".....LL..... ....LSSL.... ..SSSSSSSS.. SSSSSLLSSSSS SLL..TT..LLS LL........LL"),
    HEART=fig(".L.L. LTLTL LTTTL .LTL. ..L.."), PEARL=fig(".LL. LSSL LSCL .LL."), PUFF=fig("..SS..S. .SCCSS.S SCC.CCS. .S.CCS.. SSCC.CSS .S.SS.S."), LENS=fig("..LLLL.. .LSSCCL. LSSCCCCL LSCCCCSL LCCCCSSL .LCCSSL. ..LLLL.."), GSWORD=fig("..L.. .LSL. .LSL. .LSL. .LSL. LTTTL ..L.. ..L.."), GCONCH=fig(".LLLLL.. LSSTSSL. LSTLTSSL LSSTTSSL .LSSSSL. ..LLLL.."))
FIG.update(CLOTH=fig(".LLLLLLLLLLLL. LSSTSSTTSSTSSL LSTSSTTSSTSSTL .LSTSSTTSSTSL. ..LLSSTTSSLL.. ....LLLLLL.... ...L......L... ....L....L.... .....L..L....."), BRAM=fig("..C..L.....C.... .CLC.CL..C.LC... ..LCLLCLCLCCL.C. C.CLTCLLTCLLCLL. .CLLCLCCLCTLCLC. CLTCLCLCLLCLTCL. .LCLCTLCTCLCLLC. LCLLCLLCLLCCLCL. .L.CL.LLC.LL.LC. ..L.L.L..L.L.L.."), POST=fig("...LLLL... ..LSSSSL.. ..LTTTTL.. ..LSSSSL.. ...LTTL... ...LTTL... ...LTTL... ...LTSL... ...LTTL... ..LLLLLL.."))
def sheet(I, k=(2, 3)): return np.repeat(np.repeat(np.concatenate([M.PAL[0], [[255, 255, 255]] * 252]).astype(np.uint8)[I], k[1], 0), k[0], 1)
