"""World 2 (the drowned city running into the foundry) and the three flying stages.  Each: -> (colours [H, W], heights in rows [H, W])
py tools/world2.py   paints all five worlds: build/w1.npz ... and a small picture of each"""
import numpy as np, sys, os
from PIL import Image
import world as A
from world import G, Y, B, R, RGB, fbm, smooth, dist, blob, box, house, tower, tank, chimney, pipes, crane, ship, tree, rock, carrier, pad, derrick, pylon, wall, palm
SIZE = dict(w1=(2048, 1024), w2=(1408, 1024), s1=(224, 2048), s2=(224, 2048), s3=(224, 2048)); WORLDS = list(SIZE)
CARRIER2 = (168, 880); PAD2 = (800, 452)
A.RAMPS.update(ash=[B, B, Y], metal=[B, G], slab=[G, Y], street=[B, Y, Y]); A.NAMES[:] = list(A.RAMPS); A.ID.update({n: k for k, n in enumerate(A.NAMES)}); ID = A.ID
def iso(x, y, a, b): return x + 2 * a - 2 * b, y + a + b
def start(w, h): A.setsize(w, h); return A.XX, A.YY


# ---------------------------------------------------------------- pieces
def slab(s, x, y, w, d, h, k):
    """a block of flats: bands of windows, something on the roof"""
    A.shadow(s, x, y, w, d, min(8, h // 2)); top = (Y, G, Y, G)[k % 4]; box(s, x, y, w, d, h, top=top, left=B, right=Y)
    for r in range(3, h - 1, 3):
        for i in range(1, w): s.d.point((x + 2 * w - 2 * d + 2 * i * 0 + 2 * d - 2 * (i * d // w), y + w + (i * d // w) - r), fill=B)           # the right face: dark windows
        for i in range(1, d, 2): s.d.point((x - 2 * d + 2 * (i * w // d), y + d + (i * w // d) - r), fill=Y if (i * 7 + r * 3 + k) % 5 < 2 else G)
    cx, cy = x + w - d, y + (w + d) // 2 - h
    if k % 5 == 0: box(s, cx, cy - 2, 2, 2, 3, top=Y, left=B, right=G)
    elif k % 5 == 1: s.line([(cx, cy), (cx, cy - 7)], B); s.line([(cx - 2, cy - 5), (cx + 2, cy - 5)], B)
    elif k % 5 == 2: s.d.ellipse([cx - 6, cy - 3, cx + 6, cy + 3], outline=B)
    elif k % 5 == 3: s.d.rectangle([cx - 4, cy - 1, cx + 3, cy + 1], fill=B); s.d.point([(cx - 2, cy), (cx, cy), (cx + 2, cy)], fill=Y)
def broken(s, x, y, w, d, h, k):
    """what is left of one: the corner still stands"""
    box(s, x, y, w, d, max(2, h // 5), top=G, left=B, right=Y); box(s, x, y, max(2, w // 2), max(2, d // 3), h, top=Y, left=B, right=Y, windows=2); box(s, x - 2 * (d // 3), y + d // 3, max(2, w // 4), max(2, d // 3), h // 2, top=Y, left=B, right=Y, windows=2)
    r = np.random.default_rng(k)
    for _ in range(9): a, b = r.integers(1, w), r.integers(1, d); px, py = iso(x, y, a, b); s.d.point([(px, py - 2), (px + 1, py - 2)], fill=(B, Y)[_ % 2])
def skyway(s, x, y, n, h):
    """a road on legs along (2, 1)"""
    for k in range(4, n, 9): a = x + 2 * k - 6; b = y + k + 3; s.d.rectangle([a, b - h, a + 2, b + 2], fill=B); s.line([(a, b - h), (a, b + 2)], Y)
    s.roof([(x, y), (x + 2 * n, y + n), (x + 2 * n - 12, y + n + 6), (x - 12, y + 6)], h); u = y - h
    s.poly([(x - 12, u + 6), (x + 2 * n - 12, u + n + 6), (x + 2 * n - 12, u + n + 9), (x - 12, u + 9)], B); s.poly([(x, u), (x + 2 * n, u + n), (x + 2 * n - 12, u + n + 6), (x - 12, u + 6)], Y); s.line([(x, u), (x + 2 * n, u + n)], B); s.line([(x - 12, u + 6), (x + 2 * n - 12, u + n + 6)], B)
    for k in range(2, n, 5): s.line([(x - 6 + 2 * k, u + 3 + k), (x - 6 + 2 * k + 4, u + 5 + k)], B)
def cooling(s, x, y, r, h):
    s.roof([(x - r, y), (x, y - r // 2), (x + r, y), (x, y + r // 2)], h)
    for k in range(h + 1):
        t = k / h; q = int(round(r * (1 - .42 * np.sin(t * 2.3)))); ry = max(1, q // 2); u = y - k; s.line([(x - q, u), (x + q, u)], Y); s.line([(x + q // 3, u + (k == 0)), (x + q, u)], B)
        if k % 2: s.d.point([(x + q // 3 - j, u) for j in range(1, q // 2, 2)], fill=B)
        s.d.point((x - q, u), fill=B)
    q = int(round(r * (1 - .42 * np.sin(2.3)))); s.d.ellipse([x - q, y - h - q // 2, x + q, y - h + q // 2], fill=B, outline=Y)
def shed(s, x, y, w, d, h, k=0):
    """a long works hall with a saw-tooth roof"""
    A.shadow(s, x, y, w, d, 5); box(s, x, y, w, d, h, top=G, left=B, right=Y, windows=2)
    for i in range(2, w, 4): a = iso(x, y - h, i, 0); b = iso(x, y - h, i, d); s.poly([a, b, (b[0] + 3, b[1] + 1), (a[0] + 3, a[1] + 1)], B); s.line([(a[0] - 1, a[1]), (b[0] - 1, b[1])], Y)
def dome(s, x, y, r, h):
    """the hive: a ribbed shell with cells"""
    for k in range(h): q = np.sqrt(max(0, 1 - (k / h) ** 2)) * r; s.roof([(x - q, y), (x - q * .7, y - q * .35), (x, y - q / 2), (x + q * .7, y - q * .35), (x + q, y), (x + q * .7, y + q * .35), (x, y + q / 2), (x - q * .7, y + q * .35)], k)
    for v in range(y - h - r // 2, y + r // 2 + 1):
        for u in range(x - r, x + r + 1):
            a = (u - x) / r; best = None
            for k in np.linspace(h, 0, h * 2 + 1):
                q2 = 1 - (k / h) ** 2; yy = (v + k - y) * 2 / r
                if a * a + yy * yy <= q2: best = (k, yy); break
            if best is None or not (0 <= u < A.W and 0 <= v < A.H): continue
            k, yy = best; an = np.arctan2(yy, a); lat = k / h; row = int(lat * 7); cell = (an / .42 + row % 2 * .5) % 1; rim = cell < .16 or (lat * 7) % 1 < .18; lit = -.6 * a + .7 * lat - .1 * yy
            s.im.putpixel((u, v), B if rim or (lit < .1 and (u + v) % 2) else Y if lit > .28 else G)


# ---------------------------------------------------------------- world 2
def city():
    X, Y_ = start(*SIZE['w2']); W, H = SIZE['w2']; rng = np.random.default_rng(77); n1 = fbm(rng, 170); n2 = fbm(rng, 50); n3 = fbm(rng, 14, 2)
    mat = np.full((H, W), ID['water'], np.uint8); hgt = np.zeros((H, W)); wave = np.sin(Y_ * 1.2 + 2.5 * np.sin(X / 15 + n2 * 9)) + n3 * 1.6; light = np.where(wave > 1.75, 1., .1)
    foundry = smooth(700, 850, X + (n1 - .5) * 200 + (Y_ - 512) * .12)                # 0 city, 1 foundry
    shore = X - 250 - 50 * np.sin(Y_ / 120) - (n2 - .5) * 60 + np.where(Y_ > 760, (Y_ - 760) * .55, 0)
    # the ground beyond: terraces of ash stepping up to the east, pits
    m = fbm(np.random.default_rng(3), 130, 4) + .42 * smooth(900, 1380, X) - .55 * np.exp(-blob(1220, 560, 210) ** 2) - .4 * np.exp(-blob(960, 830, 170) ** 2) - .3 * np.exp(-blob(980, 250, 170) ** 2); ter = np.zeros((H, W))
    for k, lv in enumerate((.60, .74, .86)): ter += smooth(lv, lv + .012, m) * 9
    dry = foundry > .5 + (n2 - .5) * .5; hgt = np.where(dry, ter * smooth(.5, .9, foundry), 0)
    chan = dist([(1420, 210), (1290, 270), (1150, 300), (1080, 420), (1110, 560), (1010, 640), (900, 690), (830, 800), (760, 1040)]) + (n2 - .5) * 8; hgt = np.where(chan < 26, 0, hgt); road = np.min([dist([(790, 450), (900, 470), (1000, 520), (1180, 520), (1330, 600)]), dist([(1000, 520), (980, 380), (980, 240), (1150, 180)]), dist([(1000, 520), (1000, 700), (960, 830), (1120, 900), (1330, 880)])], 0)
    hgt = np.where(road < 16, 0, hgt); hgt = np.where(blob(1220, 560, 120) < 1, 0, hgt); hgt = np.where(blob(*PAD2, 60) < 1, 0, hgt)
    s_ = np.gradient(hgt, axis=1); mat[dry] = ID['ash']; lip = np.zeros((H, W), bool); lip[:-2] = (hgt[:-2] - hgt[2:]) > 5; light = np.where(dry, .30 + .07 * np.round(hgt / 9) + (n3 > .66) * .3 + (n2 - .5) * .25, light); light = np.where(dry & lip, 1, light)
    plates = dry & (fbm(np.random.default_rng(8), 90, 3) > .55) & (hgt < 1); a, b = (X / 2 + Y_) / 2, (Y_ - X / 2) / 2; seam = ((a % 9) < 1) | ((b % 9) < 1); mat[plates] = ID['metal']; light = np.where(plates, np.where(seam, 0, .78 - .3 * (n3 > .6)), light)
    edge = (np.abs(foundry - .5) < .22) & (n3 > .45) & dry; mat[edge] = ID['green']; light = np.where(edge, .5, light)
    rd = dry & (road < 6.5); mat[rd] = ID['grey']; light = np.where(rd, .55, light); light = np.where(rd & (road > 4.8), .02, light)
    fl = (chan < 9) & dry; mat[fl] = ID['foam']; light = np.where(fl, 1, light); crust = (chan >= 9) & (chan < 14) & dry; mat[crust] = ID['black']; sk = fl & (np.sin(Y_ * .9 + 2 * np.sin(X / 8)) + n3 * 1.5 > 1.6); mat[sk] = ID['slab']; light = np.where(sk, .2, light)
    img = A.raise_up(mat, light, hgt); s = A.Scene(img, hgt); taken = []
    def free(x, y, r): return all(abs(x - p) > r + c or abs(y - q) * 2 > r + c for p, q, c in taken)
    def keep(x, y, r): taken.append((x, y, r))
    s.add(0, carrier, *CARRIER2); keep(*CARRIER2, 135); s.add(0, pad, *PAD2); keep(*PAD2, 46); roofs = []
    for x, y in RESERVED2: keep(x, y, 22)
    at = lambda a, x, y: a[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))]
    # the sky road through it all
    sky = (330, 170, 190, 17); s.add(sky[1] + 95, lambda s: None)
    for a in range(0, 200, 10): x, y = iso(sky[0], sky[1], a, 3); keep(x, y, 12)
    s.add(sky[1] + 60, skyway, *sky)
    # blocks: a grid along the ground's axes, lots of 15, streets of 8
    P = 23
    for a in range(-10, 50):
        for b in range(-26, 30):
            x, y = iso(300, 120, a * P, b * P); cx, cy = x, y + 15; k = (a * 7 + b * 13) % 97
            if not (-30 < x < W + 30 and -20 < y < H) or at(shore, cx, cy) < 26 or at(foundry, cx, cy) > .42 + .2 * (k % 5 - 2) / 2: continue
            if at(chan, cx, cy) < 44 or at(road, cx, cy) < 30: continue
            if not free(cx, cy, 26): continue
            tall = 1 if at(n1, cx, cy) > .5 else 0; r = rng.random(); z = at(foundry, cx, cy)
            s.add(y - 2, lambda s, x, y, k: (s.poly([iso(x, y, -2, -2), iso(x, y, 17, -2), iso(x, y, 17, 17), iso(x, y, -2, 17)], (G, Y)[k % 3 == 0], (B, 1 + k % 2)), s.line([iso(x, y, -2, 17), iso(x, y, 17, 17), iso(x, y, 17, -2)], Y)), x, y, k)
            if r < .16 + z * .9: h = int(rng.integers(10, 24)); s.add(y + 30, broken, x, y, 15, 15, h, k)
            elif r < .30:
                for i in range(5): t = iso(x, y, rng.integers(2, 14), rng.integers(2, 14)); s.add(t[1], tree, int(t[0]), int(t[1]), int(rng.integers(9)))
                t = iso(x, y, 8, 8); s.add(t[1] - 6, lambda s, x, y: s.d.ellipse([x - 9, y - 4, x + 9, y + 4], fill=B, outline=Y), *t)
            elif r < .62:
                h = int(rng.integers(14, 30) if tall else rng.integers(8, 17)); s.add(y + 30, slab, x, y, 15, 15, h, k); roofs.append((x, y + 15, h))
            else:
                for i, j in ((0, 0), (8, 0), (0, 8), (8, 8)):
                    if rng.random() < .85: h = int(rng.integers(5, 13) + 8 * tall * rng.random()); t = iso(x, y, i, j); s.add(t[1] + 14, slab, t[0], t[1], 7, 7, h, k + i + j)
    # boats sunk in the streets, the harbour
    for x, y, n in [(150, 300, 30), (190, 560, 26)]: s.add(y + n, ship, x, y, n)
    for x, y in [(232, 420), (252, 432)]: s.add(y, crane, x, y)
    # the foundry
    def put(f, x, y, r, *a): s.add(y + r // 3, f, x, y, *a); keep(x, y, r)
    put(dome, 1220, 548, 96, 66, 40)
    for x, y in [(960, 180), (1010, 205), (1290, 800), (1340, 825)]: put(cooling, x, y, 30, 17, 30)
    for x, y, w, d in [(900, 560, 34, 12), (1060, 800, 40, 13), (1100, 130, 30, 12), (1320, 380, 30, 11), (880, 330, 26, 12)]: s.add(y + w + d, shed, x, y, w, d, 11); keep(x + w - d, y + (w + d) // 2, 50)
    for x, y, w, d, h in [(1060, 640, 16, 9, 12), (1300, 150, 22, 10, 11), (900, 850, 14, 10, 9), (1180, 960, 24, 11, 10), (1100, 420, 10, 8, 12), (960, 410, 10, 8, 8), (1250, 320, 14, 10, 9)]:
        if free(x + w - d, y + (w + d) // 2, 20): s.add(y + w + d, house if h % 2 else shed, x, y, w, d, h); keep(x + w - d, y + (w + d) // 2, 2 * w)
    for k in range(9): x, y = [(1040, 330), (1060, 340), (1080, 350), (1150, 720), (1170, 730), (1190, 740), (900, 930), (920, 940), (940, 950)][k]; put(chimney, x, y, 8, 22 + k % 3 * 4)
    for i, (x, y) in enumerate([(1290, 690), (1316, 703), (1268, 701), (1294, 714), (930, 740), (956, 753), (1180, 400), (1206, 413)]): put(tank, x, y, 14, 11, 9)
    for x, y, n, d in [(930, 620, 30, 1), (1040, 220, 34, 1), (1240, 740, 30, -1), (1000, 880, 26, 1), (1100, 470, 24, -1)]: s.add(y + n // 2, pipes, x, y, n, d)
    for k in range(8): x, y = 1380 - 40 * k, 640 + 9 * k * (k % 2) - 4 * k; s.add(y, pylon, x, y, 0, 0)
    for x, y in rng.integers((0, 20), (W, H - 6), (1500, 2)):
        if at(foundry, x, y) > .6 and dry[y, x] and at(chan, x, y) > 18 and at(road, x, y) > 10 and free(x, y, 3) and rng.random() < .45: s.add(y, rock, int(x), int(y), int(rng.integers(3)))
    o = s.flush(); np.save('build/roofs.npy', np.array(roofs)); return o, s.top
RESERVED2 = [(520, 330), (420, 620), (620, 700), (560, 520), (900, 240), (1010, 760), (1130, 620), (1310, 560), (1100, 260), (700, 250), (860, 620), (1240, 900)]


# ---------------------------------------------------------------- the flying stages: 224 across, 2,048 from the far end (top) to the start
def passage(amp, width, ph=0.):
    """-> the middle of the way and half its width, for every row"""
    y = np.arange(2048.); c = 112 + amp * np.sin(y / 118 + ph) * .7 + amp * np.sin(y / 61 + 1.3 + ph) * .3; w = width + 7 * np.sin(y / 83 + 2 + ph); return c, w
def faces(mat, light, bands, end, Y_, n2):
    # a rock face: dark, with ledges, a light edge at its foot and its top
    for o, a, b in bands:
        m = (o > a) & (o < b) & ~end; st = (o - a) + 3 * np.sin(Y_ * .33 + n2 * 20); mat = np.where(m, ID['cliff'], mat).astype(np.uint8); light = np.where(m, np.where(st % 5 < 1, .75, .22), light); e = (o >= b) & (o < b + 1.6) & ~end; mat = np.where(e, ID['foam'], mat).astype(np.uint8); light = np.where(e, 1, light)
    return light, mat
def canyon():
    X, Y_ = start(*SIZE['s1']); rng = np.random.default_rng(11); n2 = fbm(rng, 40); n3 = fbm(rng, 14, 2); c, w = passage(46, 35); off = np.abs(X - c[:, None]) + (n2 - .5) * 16 - w[:, None] - 3; end = (Y_ < 120) | (Y_ > 1980); w += 6
    jung = smooth(900, 300, Y_ + (n2 - .5) * 260); mat = np.full(X.shape, ID['sand'], np.uint8); light = .9 - (n3 > .66) * .35; green = jung > .5; mat[green] = ID['green']; light = np.where(green, .6 + (n3 - .5) * .9, light)
    low = smooth(0, 11, off) * (1 - end); up = smooth(30, 37, off) * (1 - end); hgt = low * 21 + up * 9; s_ = np.gradient(hgt, axis=1); hi = hgt > 4; jtop = hi & green; mat[hi] = ID['rock']; light = np.where(hi, .86 + .4 * np.clip(s_, -1, 1) - (n3 > .6) * .3, light); mat[jtop] = ID['green']; light = np.where(jtop, .6 + (n3 - .5), light); light, mat = faces(mat, light, [(off, 0, 10), (off, 30, 37)], end, Y_, n2)
    r = np.abs(X - c[:, None] - 14 * np.sin(Y_ / 40)) + (n2 - .5) * 8; wat = r < 11; mat[wat] = ID['water']; light = np.where(wat, np.where(np.sin(Y_ * 1.3 + 2 * np.sin(X / 9)) + n3 * 1.5 > 1.7, 1, .1), light); bank = (r >= 11) & (r < 13); mat[bank] = ID['foam']; light = np.where(bank, 1, light); hgt = np.where(r < 14, 0, hgt)
    s = A.Scene(A.raise_up(mat, light, hgt), hgt)
    for x, y in [(70, 1690), (150, 1510), (76, 1330), (146, 1170), (80, 1010), (148, 850), (78, 700), (146, 560), (80, 420), (140, 290)]: s.add(y + 7, lambda s, x, y: (box(s, x, y - 7, 6, 6, 24, top=Y, left=B, right=Y, ld=(Y, 2)), s.line([(x - 8, y - 14), (x - 2, y - 9)], B)), int(c[y] + (x - 112) * .55), y)            # pillars of rock in the way
    for x, y in rng.integers((0, 130), (224, 2040), (900, 2)):
        o = off[y, x]
        if r[y, x] < 16 or -6 < o < 6: continue
        if jung[y, x] > .5: s.add(y, tree, int(x), int(y), int(rng.integers(9)))
        elif rng.random() < .25: s.add(y, rock if rng.random() < .7 else palm, *((int(x), int(y), int(rng.integers(3))) if 0 else (int(x), int(y))), *(() if 0 else ())) if 0 else s.add(y, rock, int(x), int(y), int(rng.integers(3)))
    return s.flush(), s.top
def strait():
    X, Y_ = start(*SIZE['s2']); rng = np.random.default_rng(12); n2 = fbm(rng, 46); n3 = fbm(rng, 14, 2); c, w = passage(34, 58, 1.); off = np.abs(X - c[:, None]) + (n2 - .5) * 34 - w[:, None]
    wave = np.sin(Y_ * 1.15 + 2.6 * np.sin(X / 16 + n2 * 9)) + n3 * 1.6; mat = np.full(X.shape, ID['water'], np.uint8); light = np.where(wave > 1.72, 1., .1); isle = off > 0; hgt = smooth(4, 13, off) * 22 + smooth(28, 33, off) * 8
    sh = (off > -7) & ~isle; mat[sh] = ID['shallow']; light = np.where(sh, .5, light); mat[isle] = ID['green']; light = np.where(isle, .55 + (n3 - .5) * .9, light); be = (off > 0) & (off < 4.5); mat[be] = ID['foam']; light = np.where(be, 1, light); light, mat = faces(mat, light, [(off, 4.5, 13)], off < 0, Y_, n2)
    st = np.zeros(X.shape)
    for x, y in [(int(c[y_] + s_), y_) for s_, y_ in ((-16, 1690), (16, 1570), (-14, 1450), (14, 1330), (-18, 1210), (16, 1090), (-14, 970), (18, 850), (-16, 730), (14, 610), (-18, 490), (16, 370), (-14, 250), (16, 150))]: d = blob(x, y, 15) + (n2 - .5) * .8; st = np.maximum(st, np.where(d < 1, 24, 0)); ring = (d >= 1) & (d < 1.35) & ~isle; mat[ring] = ID['foam']; light = np.where(ring, 1, light)
    k = st > 0; mat[k] = ID['rock']; light = np.where(k, .8 - (n3 > .55) * .3, light); hgt = np.maximum(hgt, st); s = A.Scene(A.raise_up(mat, light, hgt), hgt)
    for x, y, n in [(86, 1850, 24), (104, 1220, 26), (96, 590, 24)]: s.add(y + n, ship, x, y, n)
    for x, y in [(70, 1450), (150, 800)]: s.add(y + 12, lambda s, x, y: ([s.d.rectangle([x + a, y - 2 + b, x + a + 1, y + 8 + b], fill=B) for a, b in ((-16, 0), (14, 0), (-1, 7), (-1, -6))], box(s, x, y - 8, 8, 8, 4, top=G, left=B, right=Y, base=5), derrick(s, x, y - 7)), x, y)
    for x, y in rng.integers((0, 20), (224, 2040), (1100, 2)):
        if off[y, x] > 9: s.add(y, tree, int(x), int(y), int(rng.integers(9)))
    return s.flush(), s.top
def trench():
    X, Y_ = start(*SIZE['s3']); rng = np.random.default_rng(13); n2 = fbm(rng, 40); n3 = fbm(rng, 14, 2); c = np.full(2048, 112.); t = np.arange(2048.); c += np.clip(np.sin(t / 88) * 76, -40, 40); off = np.abs(X - c[:, None]) - 46 - 8 * (np.floor(Y_ / 64) % 3 == 0); end = (Y_ < 110) | (Y_ > 1990)
    a, b = (X / 2 + Y_) / 2, (Y_ - X / 2) / 2; seam = ((a % 9) < 1) | ((b % 9) < 1); mat = np.full(X.shape, ID['metal'], np.uint8); light = np.where(seam, 0., .72 - .3 * (n3 > .58)); hgt = (np.clip(off / 9, 0, 1) * 22. + (off > 26) * 8) * ~end
    hi = (off > 0) & ~end; mat[hi] = ID['grey']; light = np.where(hi, np.where(seam, 0, .45 + .3 * (n2 > .5)), light); ribs = (off > 0) & (off < 10) & ~end; mat[ribs] = ID['black']; rb = ribs & (Y_ % 16 < 2); mat[rb] = ID['foam']; light = np.where(rb, 1, light); ed = ((np.abs(off - 11) < 1.1) | (np.abs(off) < .8)) & ~end; mat[ed] = ID['foam']; light = np.where(ed, 1, light)
    fl = np.abs(X - c[:, None]) < 7; mat[fl] = ID['foam']; light = np.where(fl, np.where((Y_ % 12) < 2, 0, 1), light); mat[fl & ((Y_ % 12) < 2)] = ID['black']; gu = (np.abs(X - c[:, None]) >= 7) & (np.abs(X - c[:, None]) < 10); mat[gu] = ID['black']
    s = A.Scene(A.raise_up(mat, light, hgt), hgt); k = 0
    for y in range(180, 1940, 88):
        k += 1
        if (y - 230 + 30) % 138 < 60: continue
        side = -1 if k % 2 else 1; x = int(c[y] + side * 27); h = (26, 12, 26, 14, 8)[k % 5]; s.add(y + 9, box, x, y - 7, 8, 7, h, (Y, G)[k % 2], B, Y, None, None, B, 0, 3)
        x = int(c[y + 40] + side * 90); s.add(y + 46, chimney, max(6, min(216, x)), y + 20, 16); x = int(c[y] - side * 92)
        if 20 < x < 204: s.add(y, tank, x, y - 26, 9, 7)
    for k, y in enumerate(range(230, 1760, 138)):           # half a wall across, in turn from the left and from the right
        m = int(c[y]); a, b = ((m - 62, m + 12) if k % 2 else (m - 12, m + 62))
        s.add(y + 1, lambda s, a, b, y: (s.roof([(a, y - 6), (b, y - 6), (b, y), (a, y)], 24), s.d.rectangle([a, y - 30, b, y - 24], fill=Y, outline=B), s.d.rectangle([a, y - 23, b, y], fill=B), [s.d.rectangle([x, y - 20, x + 4, y - 3], fill=R) for x in range(a + 4, b - 5, 11)], s.line([(a, y), (b, y)], Y)), a, b, y)
    for y in (420, 1010, 1600): s.add(y + 60, lambda s, y: (s.poly([(20, y - 26), (204, y - 26), (204, y - 20), (20, y - 20)], Y), s.line([(20, y - 20), (204, y - 20)], B), s.line([(20, y - 27), (204, y - 27)], B), [s.line([(x, y - 27), (x + 6, y - 20)], B) for x in range(20, 200, 7)]), y)
    return s.flush(), s.top
PAINT = dict(w1=A.world, w2=city, s1=canyon, s2=strait, s3=trench)
def paint(n):
    A.setsize(*SIZE[n]); o, h = PAINT[n](); assert o.shape == SIZE[n][::-1]; np.savez('build/%s.npz' % n, art=o, top=np.clip(h, 0, 66).astype(np.uint8)); im = Image.fromarray(RGB[o]); im.resize((o.shape[1] // 2 * 2, o.shape[0] // 2 * 3)).save('build/%s.png' % n); return n
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: print(*ex.map(paint, sys.argv[1:] or WORLDS))
