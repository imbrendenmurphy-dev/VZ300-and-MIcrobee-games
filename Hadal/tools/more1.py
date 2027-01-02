"""Mile one, further: under the streets, where the trains still run; the nave, or the aqueduct; the kelp."""
from scene import *
import film as F
CLIPS = dict(e=480, m=400, n=400, h=440)
def tiles(p, k=1.):
    x = X + p; t = np.where((x % 12 < 1) | ((Y + 2) % 8 < 1), 0, .15 * k); a = dark(); lay(a, t > 0, t, p); q = x % 96 - 48; m = (np.abs(np.hypot(q / 40, (Y - 52) / 44) - 1) < .07); a[grow(m)] = 2; lay(a, m, .36 * k, p); return a
TRAINS = [(64, 0), (132, 1), (200, 0)]
def under(p):
    a = tiles(p); x = X + 2 * p
    for i in range(9):                                                                     # lamps on the wall
        lx = i * 104 + 60 - p; e = np.hypot((X - lx) / 1.5, Y - 13); k = (a != 1) & (e < 11); a[k] = ramp(np.clip(.5 - e / 22, 0, 1), X + p, Y)[k]; a[e < 1.6] = 1
    s = (Y < 4 + 2 * (x % 64 < 8)) | (Y > 51); rimmed(a, s, np.where(Y > 51, .35 + .6 * (Y < 53) + .3 * (x % 10 < 4), .3 + .6 * (Y > 2) - .25 * (x % 16 < 1)), 2 * p)
    for t0, up in TRAINS:
        q = p - t0
        if -24 < q < 70:
            y0 = 8 if up else 31; x0 = 134 - 5 * q; u = X - x0; v = Y - y0
            if q < 0: c = (np.abs(Y - y0 - 9) < 1 + (X - 128 + 40) * .16) & (X > 100 - 2 * q) & (a == 2) & (X + Y).astype(int) % 2 == 1; a[c.astype(bool) & (np.abs(Y - y0 - 9) < 8)] = 1; continue
            beam = (u < 0) & (u > -46) & (np.abs(v - 11) < 2 - u * .11) & ((X + Y) % 2 < 1) & (a != 1) & ~s; a[beam] = 1; m = (u > 5 - np.clip(v, 0, 5)) & (u < 188) & (v >= 0) & (v < 18) & ~((u % 63 > 60) & (u > 9)); t = .55 - .015 * v; t = np.where((v > 3) & (v < 9) & (u > 12) & ((u - 12) % 13 < 9), 1, t); t = np.where((np.abs(v - 11.5) < .8), .1, t); t = np.where(v < 1.2, 1, t); t = np.where(v > 15, .15 + .7 * (np.hypot((u % 16) - 8, (v - 16) * 1.5) < 3), t); rimmed(a, m, t, -x0, -y0); a[(np.abs(u - 4) < 1.6) & (np.abs(v - 11) < 1.6)] = 1; s = s | m
    say(a, p, 8, 60, 'THE UNDERGROUND', 'KEEP OFF THE LINE')
    if p > 400: say(a, p, 402, 74, 'UP: THE NAVE', 'DOWN: THE AQUEDUCT')
    return a, s
BELLS = [(190, 0, 20), (300, 1.4, 25), (418, 3, 19), (520, 4.4, 26), (640, .8, 21), (740, 2.2, 25), (846, 3.6, 22)]
def nv():
    x, y = grid(2 * 400 + 160, H); s = (y > 50) | (y < 1 + 9 * np.abs(np.cos((x - 20) * np.pi / 74)) ** 3)
    for cx, h in ((242, 9), (356, 12), (470, 8), (580, 13), (696, 10)): s |= rect(x, y, cx, 52 - h / 2, 13, h + 6, .06); s |= rect(x, y, cx, 52 - h, 19, 3, .06)
    for cx in range(150, 900, 57): s |= rect(x, y, cx, 49, 15, 4, .1 * ((cx // 57) % 3 - 1))
    return s
NS = nv(); NAVE = world(NS, NS)
def nave(p):
    a = dark(); x = X + p; u = x % 58 - 29; v = Y - 8; inside_ = (np.abs(u) < 11) & (v > 11 * (np.abs(u) / 11) ** 2) & (Y < 42); rib = (np.abs(np.hypot(u, (Y - 20) * 1.5) - 8) < 1.2) | (np.abs(np.abs(u) - 0) < .8) & (Y > 26) | (np.abs(Y - 27) < .7) | (np.abs(np.sin(np.arctan2((Y - 20) * 1.5, u) * 3)) * np.hypot(u, (Y - 20) * 1.5) < 1) & (np.hypot(u, (Y - 20) * 1.5) < 8); a[:] = ramp(np.where(inside_ & ~rib, .27 + .14 * ((x // 6 + Y // 5) % 3), 0), x, Y)
    c = (X + 1.5 * p) % 87 - 43; m = np.abs(c) < 5; a[np.abs(c) < 6] = 2; lay(a, m, np.clip(.4 - .06 * c, .05, .7), int(1.5 * p)); k = np.clip(np.sin((X - Y * .8 + p) / 9), 0, 1) ** 6 * np.clip(1 - Y / 60, 0, 1) * .5; b = (a == 2) & (k > bayer(X, Y)); a[b] = 0; s = put(a, NAVE, 2 * p)
    for bx, ph, ln in BELLS:
        bx -= 2 * p; ln *= .8
        if -40 < bx < W + 40:
            an = .62 * np.sin(p * .075 + ph); ex, ey = bx + ln * 1.5 * np.sin(an), 2 + ln * np.cos(an); a |= 0; tube(a, [(bx, 0), (ex, ey - 4)], 1.1, own=.6); q, w = (X - ex) * np.cos(an) - (Y - ey) * 1.5 * -np.sin(an) * -1, (X - ex) * np.sin(an) + (Y - ey) * 1.5 * np.cos(an); m = (w > -7) & (w < 7) & (np.abs(q) < 4 + 3.2 * np.clip((w + 7) / 14, 0, 1) ** 2 + 1.4 * (w > 5)); rimmed(a, m, np.clip(.72 - .07 * q - .3 * (np.abs(w - 3) < .8), .1, 1)); s = s | m; cl = np.hypot(X - ex - 3 * np.sin(an * 2), (Y - ey - 5) * 1.5) < 2; a[cl] = 1
    say(a, p, 8, 54, 'THE NAVE', 'THE BELLS STILL SWING'); return a, s
def aq():
    x, y = grid(2 * 400 + 160, H); s = y > 51 - 2 * fbm(x / 13, 7)
    for i, cx in enumerate(range(170, 900, 92)): top = (36, 31, 39, 30, 37, 34, 38)[i % 7]; s |= (np.abs(x - cx) < 7 + 1.5 * (y > 46)) & (y > top + 2 * noise(x / 2, i)); s |= (np.abs(x - cx) < 10) & (np.abs(y - top - 2) < 1.6); d = (x - cx - 46); s |= (y < (8, 4, 9, 5, 7, 9, 4)[i % 7] + 2 * noise(x / 3, i + 5)) & (np.abs(d) < 34)
    return s
AS = aq(); AQ = world(AS, AS)
FALL = [(214, 0), (262, 30), (310, 12), (402, 44), (446, 20), (494, 58), (588, 6), (632, 36), (680, 22), (770, 50), (818, 16), (864, 60)]
def aqueduct(p):
    a = dark(); a[:] = ramp(np.clip(.12 - Y / 380 + F.rays(p, .2), 0, 1), X, Y)
    for sp, w, top, tn in ((.5, 34, 20, .17), (1, 56, 12, .33)): o = int(p * sp); u = (X + o) % w - w / 2; h = np.hypot(u / (w * .36), (Y - top - 17) / 13); m = (Y > top) & ~((h < 1) | ((np.abs(u) < w * .36) & (Y > top + 17))); m &= ~((Y > top + 12) & (Y < top + 13)); a[grow(m) & ~m] = 2; lay(a, m, tn + .14 * (Y < top + 1.5), o)
    s = put(a, AQ, 2 * p)
    for fx, ph in FALL:                                                                    # what is left of it is coming down
        q = (p + ph) % 76; x0 = fx - 2 * p; y0 = -9 + (q * .32 if q < 12 else 3.8 + (q - 12) * 1.35)
        if -20 < x0 < W + 20 and y0 < 60: m = rect(X, Y, x0, y0, 13, 8, .04 * q); rimmed(a, m, np.clip(.8 - .03 * (X - x0) - .05 * (Y - y0), .1, 1), -x0, -y0); s = s | m
    F.snow(a, p, 1, .3, 30); say(a, p, 8, 54, 'THE AQUEDUCT', 'STILL FALLING'); return a, s
TRUNK = [(160, 1, 34, 0), (222, -1, 30, 1), (280, 1, 28, 2.2), (334, -1, 36, 3), (396, 1, 36, 4.1), (452, -1, 26, 5), (506, 1, 30, .6), (566, -1, 34, 1.9), (622, 1, 34, 2.8), (690, -1, 30, 4), (746, 1, 30, 5.2), (806, -1, 34, .3), (868, 1, 30, 1.6)]
def kelp(p):
    a = dark(); a[:] = ramp(np.clip(.17 - Y / 330 + F.rays(p, .32), 0, 1), X, Y)
    for i in range(5):                                                                     # a shoal, turning
        cx, cy = (i * 71 - p * .7) % 220 - 40, 14 + i * 7 % 26
        for j in range(16): an = j * 2.4 + p * .05; xx, yy = int(cx + (5 + j) * np.cos(an) * 1.3), int(cy + (3 + j * .4) * np.sin(an * 1.3)); (0 <= xx < W - 1 and 0 <= yy < H) and a.__setitem__((yy, slice(xx, xx + 2)), 0)
    for sp, n, tn, wd in ((.5, 19, .3, 1), (1., 27, .55, 2)):
        for i in range(24):
            x0 = i * n * (1 + sp) - p * sp + 6
            if -8 < x0 < W + 8:
                yy = np.arange(H); c = x0 + (2 + 2 * sp) * np.sin(yy * .13 + p * .05 + i) + sp * np.sin(yy * .4 - p * .1)
                for y in range((i * 11) % 17, H): q = int(c[y]); lf = (y * 3 // 4 + i) % 6; l, r = q - (wd * 2 if lf < 2 else 0), q + wd - 1 + (wd * 2 if 3 <= lf < 5 else 0); l, r = max(0, l), min(W - 1, r); a[y, l:r + 1] = np.where((np.arange(l, r + 1) + y) % 2 < (1 if tn < .5 else 2), 0, a[y, l:r + 1]) if r >= l else a[y, l:r + 1]
    x = X[0] + 2 * p; f = 51 + 4 * (fbm(x / 14, 5) - .5); s = Y > f; rimmed(a, s, np.clip(.9 - (Y - f) * .1, .1, 1), 2 * p)
    for x0, up, ln, ph in [(q[0], q[1], q[2] - 11, q[3]) for q in TRUNK]:                                                           # trunks as thick as we are, and they lean about
        x0 -= 2 * p
        if -40 < x0 < W + 40:
            u = np.linspace(0, 1, 14); b = 54 if up > 0 else 1; px = x0 + (6 * np.sin(p * .04 + ph)) * u ** 1.6 + 2.5 * np.sin(u * 7 + p * .06 + ph) * u; py = b - up * ln * u; m = tube(a, np.stack([px, py], -1), np.linspace(4.6, 2.6, 14), .9, .2, bands=.3)
            for j in range(3, 14, 2): q = -1 if j % 4 < 2 else 1; m |= tube(a, [(px[j], py[j]), (px[j] + q * 7, py[j] - 3 * up + 2 * np.sin(p * .1 + j))], [2.2, .5], own=.6)
            s = s | m
    say(a, p, 8, 60, 'IT LET US GO', 'IN THE TALL WEED'); return a, s
FN = dict(e=under, m=nave, n=aqueduct, h=kelp)
one = lambda c, i: more_one(FN, CLIPS, c, i, 0)
