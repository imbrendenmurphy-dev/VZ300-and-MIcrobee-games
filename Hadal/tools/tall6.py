"""Mile six, two screens high: the field of bones; the veil, or the throat; drifters; the garden of arms; one body; the walls that look back; down to who is there."""
from tallkit import *
import mile6
CSS, ORDER = 0, (2, 0, 1); GATE = dict(e=[(56, 30)], b=[(84, 24)]); M = 5
# ================================================================ a: the field of bones
RIB = [(172 + 30 * i, (62, 78, 86, 84, 74, 58)[i]) for i in range(6)]
@lru_cache(1)
def bonew():
    x, y = grid(width(M, 'a') + 60, H); g = y > floor(x[0], 103, 5, 23); b = np.zeros_like(g)
    for i, (cx, ry) in enumerate(RIB): q = np.hypot((x - cx - 44) / 50, (y - 106) / ry); b |= (np.abs(q - 1) * 50 < 4.4 * (.5 + .5 * np.clip((106 - y) / ry, 0, 1))) & (x < cx + 44) & (y > (72, 62, 68, 60, 70, 66)[i] + 4 * noise(x / 1.5, i)) & (y < 107)
    sp = 11 + ((x - 266) / 60) ** 2 * 2.6; b |= (np.abs(y - sp) < 3.4 + 2.4 * ((x % 17) < 6)) & (x > 162) & (x < 370) & ((x % 17) < 14)
    for i, (cx, ry) in enumerate(RIB): b |= (np.abs(x - cx - 12 + (y - sp) * .35) < 2.2) & (y > sp) & (y < sp + (16, 22, 14, 24, 18, 12)[i] + 3 * noise(x, i))      # and what still hangs from the spine
    sk = (np.hypot((x - 458) / 52, (y - 84) / 34) < 1) | (np.hypot((x - 412) / 40, (y - 100) / 14) < 1); eye = np.hypot((x - 446) / 15, (y - 76) / 10) < 1; nose = np.hypot((x - 412) / 5, (y - 90) / 4) < 1; b |= sk & ~eye & ~nose & ~((np.abs(y - 99) < 1.8) & (x < 450)) & ~((x % 9 < 1.4) & (y > 95) & (y < 104) & (x < 446))
    s = g | b; return np.where(s, ramp(np.clip(relief(s, x, y) * np.where(b, 1.25, .62) + np.where(b, .16, 0), 0, 1), x, y), 255).astype(np.uint8)
def deepback(p, k=1.):
    a = dark(); a[:] = ramp(np.clip(.03 + .16 * k * smooth(.5, .8, fbm((X + p * .5) / 30, (Y + 4 * np.sin(p * .02)) / 20)), 0, .3), X + p // 2, Y)
    for i in range(int(p * .5 - 60) // 56, int(p * .5 + W + 60) // 56 + 1): x = i * 56 - p * .5 + 10; q = np.hypot((X - x) / 44, (Y - 104) / (76 - i * 17 % 30)); m = (np.abs(q - 1) < .07) & (X < x + 4); lay(a, m, .2 * k, p // 2)
    return a
def bones(p): a = deepback(p); snow(a, p, 60); s = lay_in(a, bonew(), 2 * p); say(a, p, 14, 76, 'MILE SIX', 'HADAL'); say(a, p, 120, 50, 'NOTHING LIVES HERE'); return a, s
# ================================================================ u: the veil
def curtains(p):
    a = dark(); x = X + 1.5 * p; t = np.zeros((H, W), np.float32)
    for i, (l, sp, am) in enumerate(((43, .05, 9), (27, -.07, 6), (71, .03, 13))): q = x + am * np.sin(Y / 15 + p * sp + i) + 7 * np.sin(Y / 34 - p * .02 * (i + 1)); t += .24 * np.clip(np.sin(q * 2 * np.pi / l), 0, 1) ** 5 * np.clip(1.1 - Y / 94, 0, 1)
    a[:] = ramp(np.clip(t, 0, .44), np.floor(x), Y); return a
@lru_cache(1)
def spirew():
    x, y, s, t = blank(width(M, 'u')); s |= y > floor(x[0], 105, 3, 71)
    for i, cx in enumerate(spots(M, 'u', 100)):
        up = i % 2 == 0; top = (46, 40, 52, 44)[i % 4]; v = (y - top) if up else (112 - top - y)
        for dx, dd in ((0, 0), (15, 18), (-13, 27)): s |= (np.abs(x - cx - dx - 5 * np.sin(y / 15 + i)) < 1.8 + .13 * (v - dd) + 1.6 * np.sin(v * .6)) & (v > dd)
    return painted(s)
def veil(p): a = curtains(p); s = lay_in(a, spirew(), 2 * p); say(a, p, 8, 52, 'THE VEIL', 'NO SUN MADE THIS'); return a, s
# ================================================================ l: the throat
VALVE = spots(M, 'l', 100); LO, HI = 2 * reel.WIN[M]['l'][0] + 128, 2 * reel.WIN[M]['l'][1]
def throat(q):
    x = np.arange(W) + 2. * q; k = smooth(LO, LO + 60, x) * (1 - smooth(HI - 60, HI, x)); c = 56 + 17 * np.sin((x - LO) / 57) * k; half = 38 + 3 * np.sin(x / 17 - q * .16) + 2.4 * np.sin(q * .06)
    for i, vx in enumerate(VALVE): half = half - np.exp(-((x - vx) / 13) ** 2) * (6 + 11 * (.5 - .5 * np.cos((q + i * 31) * 2 * np.pi / 84)))
    a = dark(); xx = X + 2 * q
    for i in range(-1, 6): d = X - i * 44 + (q % 44) - 14 * (1 - ((Y - 56) / 56) ** 2); m = np.abs(d) < 4.4; a[grow(m)] = 2; lay(a, m, np.clip(.3 - .045 * d, .05, .4), q)
    d = np.abs(Y - c) - half; s = d > 0; t = .34 + .34 * np.sin(d * .6 + 4 * fbm(xx / 14, Y / 10) - q * .1) - .008 * d + .4 * np.exp(-d / 1.5); t[np.abs(fbm(xx / 9, Y / 7 + 60) - .5) < .035] = 0; sat(s, a, t, 2 * q); a[s & (d < 1.2)] = 1
    for q0 in range((int(2 * q) - 6) // 27, (int(2 * q) + W + 6) // 27 + 1):                # teeth in rings
        k_ = q0 * 27 - 2 * q; i = q0; up = 1 if i % 2 else -1; j = int(np.clip(k_, 0, W - 1)); e = c[j] + up * half[j]; n = 6 + i % 3 * 2.4; v = up * (e - Y); m = (np.abs(X - k_) < 4 * (1 - np.clip(v / n, 0, 1)) + .3) & (v > -1) & (v < n); a[m] = 1; s = s | m
    say(a, q, 8, 52, 'THE THROAT', 'IT SWALLOWS SLOWLY'); return a, s
# ================================================================ h: drifters
JEL = [(x, (28, 78, 48, 88, 22, 62)[i % 6], (17, 22, 14)[i % 3], i * 1.3) for i, x in enumerate(spots(M, 'h', 64))]
def drift(p):
    a = deepback(1000 + p, .7); snow(a, p, 70); s = nosol()
    for i in range(9): x, y = (i * 47 - p * .7) % 190 - 30, 14 + i * 31 % 86 + 4 * np.sin(p * .05 + i); m = (np.hypot((X - x) / 7, (Y - y) / 4.6) < 1) & (Y < y + 1); lay(a, m, .3, 0); a[(np.abs(X - x) < 6) & (Y > y + 1) & (Y < y + 13) & (X.astype(int) % 3 == int(x) % 3) & (Y % 2 < 1)] = 0
    for x0, y0, r, ph in JEL:
        x = x0 - 2 * p
        if -34 < x < W + 34:
            b = np.sin(p * .09 + ph); y = y0 + 9 * np.sin(p * .03 + ph) - 2 * b; rx, ry = r * (1 + .12 * b), r * .72 * (1 - .12 * b)
            for j in range(6): u = np.linspace(0, 1, 11); px = x + (j - 2.5) * rx * .32 + 4 * np.sin(u * 5 - p * .12 + j + ph) * u; py = y + u * r * 1.5; m = tube(a, np.stack([px, py], -1), np.linspace(1.9, .7, 11), own=.5 if j % 2 else .85); s = s | (m & (Y < y + r * .9))
            u, v = (X - x) / rx, (Y - y) / ry; q = u * u + v * v; m = (q < 1) & (v < .28 + .1 * np.sin(u * 9 + p * .2)); t = np.clip(.25 - .4 * u - .55 * v, .08, 1); t = np.where(q > .82, 1, t); t = np.where((np.abs(np.sin(np.arctan2(v - .4, u) * 5)) < .13) & (q < .84), .85, t); sat(m, a, t, -round(x), -round(y)); s = s | m
    say(a, p, 10, 60, 'DRIFTERS', 'THEY DO NOT CARE'); return a, s
# ================================================================ g: the garden of arms
ARMS = [(x, 1 - 2 * (i % 2), (64, 56, 70, 58)[i % 4], i * 1.4, (8.5, 7.4, 9)[i % 3]) for i, x in enumerate(spots(M, 'g', 92))]
def garden(p):
    a = deepback(700 + p, .8); s = ground(a, p, nosol(), 106, 3, 81, 5)
    for i in range(6): x0 = (i * 46 + 20 - p) % 276 - 44; b = a.copy(); m = mile6arm(b, x0, 108, 1, 58, p, i * 1.7, 4.4, .8); k = m & ~s; a[k] = np.where(b[k] == 1, 0, np.where((X + Y)[k] % 2 < 1, b[k], 2))
    for x0, up, ln, ph, rr in ARMS:
        x0 = x0 - 2 * p
        if -80 < x0 < W + 80: s = s | mile6arm(a, x0, 110 if up > 0 else 1, up, ln * .84, p, ph, rr)
    say(a, p, 100, 50, 'IT KNOWS YOU ARE HERE'); return a, s
def mile6arm(a, x, base, up, ln, p, ph, r, sway=1.):
    n = 26; u = np.linspace(0, 1, n); an = .22 * np.sin(p * .042 + ph) * sway + 1.2 * u ** 1.5 * np.sin(p * .053 + ph * 2 - u * 1.6) * sway; pts = np.stack([x + np.cumsum(np.sin(an)) * ln / n * 1.4, base - up * np.cumsum(np.cos(an)) * ln / n], -1); m = tube(a, pts, np.linspace(r, 1.3, n), 1., .16)
    for i in range(1, n - 2, 2): a[(np.hypot(X - pts[i, 0] + 1.5, (Y - pts[i, 1]) * 1.5) < max(.9, r * .34 * (1 - i / n))) & m] = 2
    return m
# ================================================================ i: it is all one body
COIL = [(x, i % 2 == 0, (58, 52, 62)[i % 3], i * 1.7) for i, x in enumerate(spots(M, 'i', 104))]
def coils(p):
    a = curtains(400 + p); a[(a != 2) & (Y > 70)] = 2; s = ground(a, p, nosol(), 107, 2, 121)
    for c, up, h, ph in COIL:
        c -= 2 * p
        if -70 < c < W + 70:
            h = h * (.78 + .22 * np.sin(p * .05 + ph)); u = np.linspace(-1, 1, 21); w = 34 + 3 * np.sin(p * .05 + ph); q = np.cos(u * 1.57) ** .8; py = (112 - h * q) if up else (h * q - 1); m = tube(a, np.stack([c + u * w, py], -1), 10.4, .95, .2, bands=.3, phase=-p * .5 * (1 if up else -1)); s = s | m; sg = 1 if up else -1
            for j in range(2, 19, 2): q = tube(a, [(c + u[j] * w, py[j] - sg * 6.4), (c + u[j] * w - 4, py[j] - sg * 11)], [2.4, .5], own=.9); s = s | q
    say(a, p, 10, 60, 'IT IS ALL ONE BODY'); return a, s
# ================================================================ e: the walls that look back
EYES = [(x, i % 2, (13, 10, 15, 11.5)[i * 3 % 4], (i * 37) % 90) for i, x in enumerate(spots(M, 'e', 52))]
def lidk(p, ph): t = (p + ph) % 90; return float(smooth(18, 28, t) - smooth(66, 74, t))
def place(i, p): x0, top, r, ph = EYES[i]; return x0 - 2 * p, (19 if top else 93), r, lidk(p, ph)
def shots(p):
    """which eyes fire at step p: -> [(x, y)]"""
    return [(x - 9, y) for i in range(len(EYES)) for x, y, r, k in [place(i, p)] if (p + EYES[i][3]) % 90 == 46 and 46 < x < 122]
def eyes(p):
    a = deepback(1300 + p, .5); x = X + 2 * p; f = 90 + 7 * np.sin(x / 41.) + 5 * (fbm(x / 11, 131) - .5); c = 22 + 7 * np.sin(x / 37. + 2) + 5 * (fbm(x / 10, 141) - .5); s = (Y > f) | (Y < c); d = np.where(Y > 56, Y - f, c - Y); t = .5 + .3 * np.sin(d * .7 + 4 * fbm(x / 11, Y / 8) - p * .06) - .012 * d; t = np.where(d < 1.3, 1, t); sat(s, a, t, 2 * p)
    for i in range(len(EYES)):
        ex, ey, r, k = place(i, p)
        if -20 < ex < W + 20:
            u, v = X - ex, (Y - ey) * 1.5; q = np.hypot(u, v); m = q < r + 3; sat(m, a, np.clip(.66 - .035 * u - .035 * v, .15, 1), -round(ex), -ey); s = s | m; al = np.abs(v) < np.sqrt(np.clip(1 - (u / r) ** 2, 0, 1)) * r * .78 * k; a[(np.abs(v) < 1) & (np.abs(u) < r)] = 2
            if k > .1:
                a[al] = 1; tt = (p + EYES[i][3]) % 90; an = np.arctan2((56 - ey) * 1.5, 24 - ex); lx, ly = r * .32 * np.cos(an), r * .32 * np.sin(an); e = np.hypot(u - lx, v - ly); a[al & (e < r * .5)] = 3 if 36 < tt < 50 else 0; a[al & (e < r * .24)] = 2; a[al & (np.hypot(u - lx + 2, v - ly + 2) < 1.2)] = 1      # red: it is about to
    say(a, p, 10, 60, 'THE WALLS LOOK BACK', 'RED: IT FIRES'); return a, s
RAW = dict(a=bones, u=veil, l=throat, h=drift, g=garden, i=coils, e=eyes, b=lambda p: room(mile6, p, lambda a, q: a.__setitem__(slice(0, 56), deepback(1600 + q)[:56])))
