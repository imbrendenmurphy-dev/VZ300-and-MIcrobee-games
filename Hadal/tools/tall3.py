"""Mile three, two screens high: the chimneys; the fall; the gallery, or the river of fire; the ash plain; basalt that breathes; somebody very tall, walking; down to the worm."""
from tallkit import *
import mile3
CSS, ORDER = 0, (2, 0, 1); GATE = dict(b=[(84, 24)], h=[(56, 30)]); M = 2; PE = mile3.PE
def smoke(a, x, top, p, i, big=1., tone=.5):
    up = top - Y; w = (2.5 + up * .24) * big * 1.6; c = x - up * .5 + 4 * np.sin(up / 8 - p * .13 + i) * np.clip(up / 12, 0, 1.4); d = np.abs(X - c) / w; m = (up > 0) & (d < 1); n = fbm((X - c) / 5 + i * 9, (Y + p * 1.3) / 5); t = tone * (1 - d) * np.clip(1.25 - up / 70, 0, 1) * (n * 2.1 - .35); lay(a, m & (a == 2) & (t > .03), t, -round(x), int(p * 1.3))
def far(p):
    a = dark(); a[:] = ramp(np.clip(.03 + .22 * smooth(60, 116, Y) + .1 * (fbm((X + p // 2) / 24, Y / 14) - .45), 0, .3), X + p // 2, Y)
    for i in range(int(p * .5 - 60) // 52, int(p * .5 + W + 60) // 52 + 1):
        x = i * 52 - p * .5 + 20 + (i * 17) % 23; top = 30 + (i * 29) % 46; w = 4 + (Y - top) * .17 + 1.4 * noise(Y / 4, i); m = (np.abs(X - x) < w) & (Y > top); a[grow(m) & ~m] = 2; lay(a, m, np.clip(.36 - (X - x) / (w + 1) * .16, .1, .5), -round(x)); smoke(a, x, top, p, i, .7, .22)
    return a
# ================================================================ a: the chimneys
XA = spots(M, 'a', 110); VENTS = [(x, (52, 40, 62, 46)[i % 4]) for i, x in enumerate(XA) if i % 3 != 2]
@lru_cache(1)
def ventw():
    x, y, s, t = blank(width(M, 'a')); s |= y > floor(x[0], 104, 5, 13)
    for i, (vx, top) in enumerate(VENTS): w = 5 + (y - top) * .2 + 5 * (noise(y / 4., i * 9) - .5); s |= (np.abs(x - vx - 3 * np.sin(y / 9 + i)) < w) & (y > top); s |= (np.abs(x - vx - 17) < 3 + (y - top - 22) * .16) & (y > top + 22)
    s |= y < 3 + 9 * (fbm(x / 21, 33) - .3)
    for i, cx in enumerate(XA[2::3]): s |= y < (60, 52)[i % 2] - np.abs(x - cx - 2 * np.sin(y / 8)) * 2.4 + 5 * noise(x / 4, i)
    return painted(s)
def chimneys(p):
    a = far(p)
    for k, (vx, top) in enumerate(VENTS):
        if -60 < vx - 2 * p < W + 70: smoke(a, vx - 2 * p, top, p, k, 1.2, .75)
    embers(a, p, 24); s = lay_in(a, ventw(), 2 * p); say(a, p, 14, 76, 'MILE THREE', 'THE CHIMNEYS'); say(a, p, 170, 56, 'IT GOES STRAIGHT DOWN'); return a, s
# ================================================================ f: the fall.  The picture is as wide as the shaft
SH = H + 564; SHELF = [(182, 1, 64), (262, 0, 56), (342, 1, 60), (422, 0, 60), (502, 1, 54)]; RUNS = [(262, 51, 40), (422, 55, 42), (502, 80, 40)]
@lru_cache(1)
def shaftw():
    y, x = np.mgrid[0:SH, 0:W].astype(np.float32); L = (5 + 8 * (fbm(y / 14, 3) - .4)) * smooth(98, 120, y) * (1 - smooth(SH - 132, SH - 112, y)); R = 126 - 7 * fbm(y / 11, 8) + 20 * smooth(SH - 128, SH - 110, y); s = (x < L) | (x > R) | (y > SH - 8 + 3 * noise(x / 9, 4)) | (y < 4 + 2 * noise(x / 8, 9))
    for q, right, ln in SHELF: u = (W - x) if right else x; th = 9 * np.clip(1 - u / ln, 0, 1) ** .5 + 1.5 * noise(x / 4, q); s |= (u < ln) & (y > q - th * .35) & (y < q + th * 1.35)
    return painted(s)
def down(p): f = lambda q: 2 * q - 18 if q >= 18 else q * q / 18.; return f(p) if p < 150 else SH - H - f(PE - p)
def fall(p0):
    p = min(max(p0, 0), PE); sh = int(-2 * p0 if p0 < 0 else -2 * (p0 - PE) if p0 > PE else 0); oy = int(min(SH - H, max(0, down(p)))); hy = int(oy * .5); a = dark(); t = (fbm(X / 11, (Y + hy) / 17) - .4) * .7 + .1 * np.abs(X - 64) / 64; a[:] = ramp(np.clip(t, 0, .34), X, Y + hy); m = np.abs(X - 64) > 46 - 12 * noise((Y + hy) / 9, 60); lay(a, m, np.clip(.2 + .22 * (fbm(X / 5, (Y + hy) / 5) - .3), .03, .5), 0, hy)
    for i in range(30):                                                                    # the water goes by
        x = (i * 47) % 126; y = (i * 31.7 - oy * (1.2 + i % 3 * .3)) % 140 - 14
        for q in range(4 + i % 5):
            if 0 <= y + q < H and a[int(y + q), x] == 2: a[int(y + q), x] = 0
    w = shaftw()[oy:oy + H]; s = w != 255; a[grow(s) & ~s] = 2; a[s] = w[s]
    for q, x0, ln in RUNS:
        yy = q - oy
        if -ln - 8 < yy < H: c = x0 + 1.2 * np.sin((Y + oy) / 3 - p * .5); m = (np.abs(X - c) < 2.4 + np.clip((Y - yy) / 14, 0, 1.4)) & (Y > yy - 1) & (Y < yy + ln); a[grow(m) & ~m] = 2; a[m] = 3; a[m & (np.abs(X - c) < 1) & ((Y - p * 3) % 9 < 4)] = 1; s = s | m
    if sh: b, z = dark(), nosol(); u = slice(max(0, sh), min(W, W + sh)); v = slice(max(0, -sh), min(W, W - sh)); b[:, u], z[:, u] = a[:, v], s[:, v]; a, s = b, z
    return a, s
# ================================================================ u: the gallery
@lru_cache(1)
def galw():
    x, y, s, t = blank(width(M, 'u')); s |= (y > floor(x[0], 103, 6, 4)) | (y < floor(x[0], 9, 6, 44))
    for i, cx in enumerate(spots(M, 'u', 104)):
        w = 4 + 3 * noise(y / 5, i * 7); d = np.abs(x - cx - 2 * np.sin(y / 11))
        if i % 3 == 0: top = 50; s |= (d < w + (y - top) * .16) & (y > top)
        if i % 3 == 1: top = 60; s |= (d < w + (top - y) * .16) & (y < top)
        if i % 3 == 2: s |= (d < w + np.abs(y - 56) * .16) & (np.abs(y - 56) > 24)          # the two that nearly met
    return painted(s)
def gallery(p):
    a = far(400 + p)
    for i in range(6):                                                                     # galleries beyond galleries
        c = i * 86 - p + 30; m = np.abs(X - c) < 5 + np.abs(Y - 56) * .13 + 2 * noise(Y / 5, i); a[grow(m) & ~m] = 2; lay(a, m, np.clip(.3 - (X - c) * .02, .08, .42), p)
    embers(a, p, 24); s = lay_in(a, galw(), 2 * p); say(a, p, 8, 52, 'THE GALLERY', 'NOBODY CARVED IT'); return a, s
# ================================================================ l: the river of fire
XL = spots(M, 'l', 104); LEAP = [(x + 46, i * 23) for i, x in enumerate(XL)]
@lru_cache(1)
def riverw():
    x, y, s, t = blank(width(M, 'l')); s |= y < floor(x[0], 9, 6, 70)
    for i, cx in enumerate(XL): s |= y < (58, 66, 50)[i % 3] - np.abs(x - cx - 1.5 * np.sin(y / 7)) * 3.4 + 4 * noise(x / 3, i); s |= y < 30 - np.abs(x - cx - 17) * 3 + 3 * noise(x / 3, i + 5)
    return painted(s)
def river(p):
    a = dark(); a[:] = ramp(np.clip(.02 + .36 * smooth(44, 100, Y) * (.6 + .5 * fbm((X + p) / 13, (Y + p * .4) / 9)), 0, .45), X + p, Y); embers(a, p, 40, 1.6); s = lay_in(a, riverw(), 2 * p); x = X + 2 * p; r = 96 + 2 * np.sin(x[0] / 9 + p * .1) + 1.4 * np.sin(x[0] / 4 - p * .17) + 1.5 * np.sin(x[0] / 31 - p * .05); m = Y > r
    for q, ph in LEAP:                                                                     # leaps of fire, and what follows them up
        k = (p + ph) % 70 / 50.
        if k < 1:
            h = 40 * 4 * k * (1 - k); bx = q - 14 + 28 * k; m |= np.hypot((x - bx) / 1.5, Y - (100 - h)) < 4.6
            for j in (1, 2): kk = max(0, k - .07 * j); m |= np.hypot((x - q + 14 - 28 * kk) / 1.5, Y - (100 - 160 * kk * (1 - kk))) < 3.6 - j
    a[grow(m) & ~m] = 2; a[m] = 3; d = Y - r; a[m & (d > 0) & (d < 1.2)] = 1; a[m & (d > 3) & (fbm(x / 13 + p * .03, Y / 3 + 30) > .68)] = 1; a[m & (d > 3) & (fbm(x / 11 - p * .02, Y / 2.6 + 60) > .72)] = 2; say(a, p, 8, 52, 'THE FIRE', 'DO NOT TOUCH IT'); return a, s | m
# ================================================================ e: the ash plain
GEY = [(x, (0, 30, 52, 14, 40)[i % 5], (66, 78, 58, 74)[i % 4]) for i, x in enumerate(spots(M, 'e', 84))]; geyser = lambda q: more3().geyser(q)
def more3(): import more3 as m; return m
def ash(p):
    a = far(900 + p); a[(a == 0) & ((X + Y) % 3 < 1)] = 2; r = np.random.default_rng(4)
    for i in range(80):
        x, y = int((r.integers(0, 300) - p * (1 + i % 3 * .5)) % 150) - 10, int((r.integers(0, 116) + p * .35 + 2 * np.sin(p * .05 + i)) % 116) - 2
        if 0 <= x < W and 0 <= y < H and a[y, x] == 2: a[y, x] = 0
    x = X + 2 * p; f = 104 + 4 * (fbm(x[0] / 17, 53) - .5)
    for gx, *_ in GEY: d = np.abs(x[0] - gx); f = f - 9 * np.clip(1 - d / 20, 0, 1) + 5 * np.clip(1 - d / 4, 0, 1)
    s = Y > f; fire = nosol()
    for gx, ph, h in GEY:
        c = gx - 2 * p; k = geyser(p + ph)
        if -20 < c < W + 20:
            if k < 0:
                for j in range(int(-k * 22)): yy, xx = int(96 - (p * 1.7 + j * 5.3) % (8 + 22 * -k)), int(c + 5 * np.sin(j * 2.1 + p * .4)); (0 <= yy < H and 0 <= xx < W) and a.__setitem__((yy, xx), 1)
            elif k > .03: top = 102 - h * k; w = 3 + 1.2 * np.sin(Y * .5 + p * .9) + 8 * np.exp(-((Y - top - 3) / 5) ** 2); m = (np.abs(X - c) < w) & (Y > top) & (Y < 104); fire |= m; a[grow(m)] = 2; a[m] = 3; a[m & (np.abs(X - c) < w * .4) & ((Y + p * 3) % 9 < 5)] = 1
    sat(s, a, .9 - (Y - f) * .07 + .6 * (fbm(x / 5, Y / 3) - .5), 2 * p); say(a, p, 8, 60, 'THE ASH PLAIN', 'IT BUBBLES FIRST'); return a, s | fire
# ================================================================ h: basalt, as high as the sea.  It breathes
def basalt(p):
    a = dark(); a[:] = ramp(np.clip((fbm((X + p * .5) / 19, Y / 14 + 3) - .42) * .8, 0, .26), X + p // 2, Y)
    for i in range(int(p * .5) // 20 - 1, int(p * .5) // 20 + 8): c = i * 20 - p * .5; h = 24 + (i * 23) % 34; m = (np.abs(X - c) < 9) & ((Y > H - h) if i % 3 else (Y < h - 5)); a[grow(m)] = 2; lay(a, m, np.where(X - c < -3, .34, .16), -round(c))
    s = nosol(); wd = 18; k0 = int(2 * p) // wd - 1; end = 2 * reel.WIN[M]['h'][1] // wd
    for k in range(k0, k0 + 10):
        x0 = k * wd - 2 * p; amp = float(min(1, max(0, (k - 7) / 5)) * min(1, max(0, (end + 1 - k) / 4))); mid = 56 + 24 * np.sin((k - 7) * .36) * amp; g = 44 - 15 * amp + 3 * np.sin(k * 1.7); wv = 8 * np.sin(p * .045 + k * .7) * amp
        for top in (0, 1):
            e = mid - g + wv * .8 if top else mid + g + wv; u = X - x0; m = (u >= 0) & (u < wd) & ((Y < e) if top else (Y > e)); cap = m & ((Y > e - 5) if top else (Y < e + 5)); t = np.where(u < 5, .62, np.where(u < 13, .36, .16)); t = np.where((u % 18 < 1) | (np.abs(u - 5) < .6) | (np.abs(u - 13) < .6), .02, t); t = np.where((Y + k * 5) % 17 < 1, t * .3, t); t = np.where(cap, (.5 if top else .95) - .1 * (u > 12), t); a[m] = ramp(np.clip(t, .02, 1), X + int(2 * p), Y)[m]; a[m & ((Y > e - 1.1) if top else (Y < e + 1.1))] = 1; s |= m
    a[grow(s) & ~s] = 2; embers(a, p, 24); say(a, p, 8, 60, 'BASALT', 'IT IS BREATHING'); return a, s
# ================================================================ i: the walker.  Under its feet, and over what it has kicked loose
XI = spots(M, 'i', 104); LEGS = [(x, i * 1.7) for i, x in enumerate(XI[::2])]
@lru_cache(1)
def kicked():
    x, y, s, t = blank(width(M, 'i')); s |= y > floor(x[0], 105, 4, 63)
    for i, cx in enumerate(XI[1::2]): h = (46, 38)[i % 2]; s |= (((x - cx) / 17) ** 2 + ((y - 108) / h) ** 2 + .5 * (fbm(x / 7, y / 6 + i) - .5) < 1)
    return painted(s)
def walker(p):
    a = far(1400 + p)
    for i in range(4):                                                                     # its body, a long way up; and the legs beyond
        c = (i * 110 + 40 - p) % 440 - 130; b = 9 * np.sin(p * .04 + i); tube(a, [(c, 0), (c + 20 + b, 44), (c + 2 - b, 104)], [5, 3.6, 1.2], .34, .05)
    x = X + 1.5 * p; e = 14 + 5 * np.sin(x / 31) + 1.8 * np.sin(x / 8 + p * .05); bd = Y < e; sat(bd, a, .25 + .75 * (Y > e - 2) + .4 * (fbm(x / 6, Y / 4) - .5), int(1.5 * p)); s = lay_in(a, kicked(), 2 * p) | bd
    for x0, ph in LEGS:
        x0 -= 2 * p
        if -56 < x0 < W + 56:
            k = .5 + .5 * np.sin(p * .06 + ph); fx, fy = x0 - 16 + 26 * k, 72 - 22 * float(smooth(.35, .95, k)); kx, ky = x0 + 20 + 4 * k, 24 - 3 * k; m = tube(a, [(x0, 4), (kx, ky)], [8.5, 6.4], 1., .16, bands=.2) | tube(a, [(kx, ky), ((kx + fx) / 2 + 4, (ky + fy) / 2 - 1), (fx, fy)], [7, 5, 1.3], 1., .16, bands=.2); q = np.hypot(X - kx, (Y - ky) * 1.5) < 7.6; rimmed(a, q, .95); s = s | m | q
            for j in range(5): hx, hy = kx + (fx - kx) * (.18 + .16 * j), ky + (fy - ky) * (.18 + .16 * j); tube(a, [(hx, hy), (hx + 9, hy - 3)], [1.3, .4], own=.8)
    say(a, p, 8, 60, 'DO NOT LOOK UP', 'IT HAS NOT SEEN US'); return a, s
RAW = dict(a=chimneys, f=fall, u=gallery, l=river, e=ash, h=basalt, i=walker, b=lambda p: room(mile3, p))
