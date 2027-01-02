"""Mile one, two screens high: the drowned quarter; the underground; the nave, or the aqueduct; the trench, swallowed, and out by the only way there is; the tall weed; down to the lantern."""
from tallkit import *
import film as F
CSS, ORDER = 0, (2, 0, 1); GATE = dict(t=[(28, 19), (84, 19)], h=[(58, 36)], b=[(84, 24)])
def rays(p, k): return k * np.clip(np.sin((X + Y * .9) / 15 + p * .03) + .6 * np.sin((X + Y * .9) / 6.3 - p * .021) - .5, 0, 1) * np.clip(1 - Y / 84, 0, 1)
# ================================================================ a: the city, from the light down to its streets
def skyline(seed, gap, lo, hi, wlo, whi, base, w):
    r = np.random.default_rng(seed); m = np.zeros((H, w), np.float32); x = 0
    while x < w:
        k = int(r.integers(wlo, whi)); h = int(r.integers(lo, hi)); top = base - h; e = min(w, x + k); m[max(0, top):, x:e] = .7; m[max(0, top):, x:min(w, x + 2)] = 1; kind = int(r.integers(5)); step = 0
        if kind == 0: m[max(0, top - 13):top, x + k // 2:x + k // 2 + 1] = .9; m[max(0, top - 5):top, x + k // 2 - 1:x + k // 2 + 2] = .8
        if kind in (1, 4) and h > 40:                                                      # set back twice, as the tallest are
            for q, z in ((h // 3, k // 6), (h // 6, k // 3)): m[top:top + q, x:x + z] = 0; m[top:top + q, e - z:e] = 0; m[top:top + q, x + z:min(w, x + z + 2)] = 1
        if kind == 2:
            for i in range(k): q = int(8 * np.sqrt(max(0, 1 - (2 * i / k - 1) ** 2))); m[max(0, top - q):top, min(w - 1, x + i)] = .8
        if kind == 3:
            for i in range(k): q = int(i * 9 / k); m[max(0, top):top + q, min(w - 1, x + i)] = 0              # broken off
        for yy in range(top + 4, H, 5):
            for xx in range(x + 3, e - 2, 4):
                if r.random() < .72: m[yy:yy + 2, xx] = 0
        x += k + int(r.integers(1, gap))
    return m
FAR = skyline(5, 7, 26, 72, 9, 18, 104, 560); MID = skyline(12, 40, 40, 96, 15, 30, H, 900)
def tower(s, t, x, w, top, broken=0, lean=0.):
    """a building one can run into: from its roof to the ground, lit from the left, its windows dark"""
    h, L = s.shape; yy, xx = np.mgrid[0:h, 0:L].astype(np.float32); u = xx - x - lean * (h - yy); r = top + (broken * noise(u / 3.1, x) if broken else 0) ; m = (u >= 0) & (u < w) & (yy >= r); v = yy - top; q = .86 - .62 * u / w; q = np.where((u % 5 >= 2) & (u % 5 < 4) & (v % 7 >= 3) & (v % 7 < 6) & (u > 1) & (u < w - 2) & (v > 3), .04, q); q = np.where(v < 2, 1, q); s |= m; t[m] = q[m]
def deck(s, t, x0, x1, y, h=5):
    """an elevated line, in pieces"""
    yy, xx = np.mgrid[0:s.shape[0], 0:s.shape[1]].astype(np.float32); m = (xx >= x0) & (xx < x1) & (yy >= y) & (yy < y + h) & (noise(xx / 11, y) > .17); s |= m; q = np.where(yy < y + 1, 1, np.where(yy > y + h - 2, .2, .62 - .3 * (xx % 9 < 1))); t[m] = q[m]
def city():
    n = 860; x, y = grid(n, H); s = y > 105 - 5 * fbm(x / 19, 3) - 3 * noise(x / 5, 9); t = np.full(s.shape, -1., np.float32)
    for q in ((150, 20, 74, 9), (268, 32, 44, 0), (392, 22, 66, 8)): tower(s, t, *q)
    deck(s, t, 180, 268, 44); tower(s, t, 640, 14, 62, 10); return s, painted(s, t)
CS, CITY = city()
def lay_sky(a, m, p, rim, k):
    f = cut(m, p)
    if rim: a[f > .1] = 2
    lay(a, f > .1, np.where(f > .95, k * 1.25, f * k), p)
def a_(p):
    a = water(p); lay_sky(a, FAR, p // 2, 0, .2); lay_sky(a, MID, p, 1, .4)
    v = noise((X + 2 * p) / 9, Y / 1.7 + p * .06) + .5 * noise((X + p) / 4 + 9, Y / 1.2 - p * .05); k = v * 1.1 - Y / 8.5; m = k > .4; lay(a, m, np.clip(k * .55, .2, .5))                                     # the sea from below
    snow(a, p); s = put(a, CITY, 2 * p); say(a, p, 12, 78, 'THE DROWNED QUARTER', 'HOLD SPACE TO FIRE'); return a, s
# ================================================================ e: the underground.  The booking hall above, the line below, wells between them
WELLS = [(214, 46), (372, 52), (548, 50), (700, 44)]; TR = [(64, 78), (132, 24), (200, 62), (262, 9)]                        # (step at which it comes in, its roof)
def under(p):
    x = X + p; a = dark(); hall = Y < 56; t = np.where((x % 12 < 1) | ((Y + 2) % 8 < 1), 0, .15); lay(a, t > 0, t, p)
    for y0, r in ((52, 46), (108, 48)): q = x % 96 - 48; m = (np.abs(np.hypot(q / 40, (Y - y0) / r) - 1) < .06) & (Y < y0) & (Y > y0 - 50); a[grow(m)] = 2; lay(a, m, .36, p)
    for i in range(9):
        for y0 in (13, 70):
            lx = i * 104 + (60 if y0 < 56 else 8) - p; e = np.hypot((X - lx) / 1.5, Y - y0); k = (a != 1) & (e < 12); a[k] = ramp(np.clip(.52 - e / 23, 0, 1), X + p, Y)[k]; a[e < 1.7] = 1
    x = X + 2 * p; slab = (Y > 51) & (Y < 58)
    for w0, w in WELLS: slab &= ~((x > w0 + (Y - 51) * .8) & (x < w0 + w - (57 - Y) * .8))
    s = (Y < 4 + 2 * (x % 64 < 8)) | slab | (Y > 107); rimmed(a, s, np.where(Y > 107, .35 + .6 * (Y < 109) + .3 * (x % 10 < 4), np.where(Y > 50, .42 + .55 * (Y < 53) - .25 * (x % 16 < 1), .3 + .6 * (Y > 2) - .25 * (x % 16 < 1))), 2 * p)
    for w0, w in WELLS:                                                                    # their railings, and the steps down
        for i in range(6): xx = w0 - 2 * p + w + 2 + i * 4; m = (np.abs(X - xx) < 1) & (Y > 47) & (Y < 52); a[m] = 0
    for t0, y0 in TR:
        q = p - t0
        if -24 < q < 74:
            x0 = 134 - 5 * q; u = X - x0; v = Y - y0
            if q < 0: c = (np.abs(v - 10) < 1 + (X - 88) * .18) & (X > 100 - 2 * q) & (a == 2) & ((X + Y).astype(int) % 2 == 1) & (np.abs(v - 10) < 9); a[c] = 1; continue
            beam = (u < 0) & (u > -52) & (np.abs(v - 12) < 2 - u * .12) & ((X + Y) % 2 < 1) & (a != 1) & ~s; a[beam] = 1; m = (u > 6 - np.clip(v, 0, 6)) & (u < 208) & (v >= 0) & (v < 21) & ~((u % 69 > 66) & (u > 9)); t = .55 - .014 * v; t = np.where((v > 3) & (v < 10) & (u > 12) & ((u - 12) % 14 < 10), 1, t); t = np.where(np.abs(v - 13.5) < .8, .1, t); t = np.where(v < 1.2, 1, t); t = np.where(v > 18, .15 + .7 * (np.hypot((u % 17) - 8, (v - 19) * 1.5) < 3), t); rimmed(a, m, t, -x0, -y0); a[(np.abs(u - 4) < 1.8) & (np.abs(v - 12.5) < 1.8)] = 1; s = s | m
    say(a, p, 60, 58, 'THE UNDERGROUND', 'KEEP OFF THE LINE')
    return a, s
# ================================================================ m: the nave.  Bells on long ropes, and what is left of the columns
@lru_cache(1)
def navew():
    x, y, s, t = blank(width(0, 'm')); s |= (y > 105) | (y < 2 + 17 * np.abs(np.cos((x - 20) * np.pi / 104)) ** 3)
    for k, cx in enumerate(spots(0, 'm', 100)[::2]): h = (50, 40)[k % 2]; s |= (np.abs(x - cx) < 8) & (y > 106 - h + 2.5 * noise(x / 2, k)); s |= (np.abs(x - cx) < 11) & (np.abs(y - 102) < 3); s |= (np.abs(x - cx) < 10.5) & (np.abs(y - 109 + h) < 2)
    t = np.where(y > 105, np.where(y < 107, 1, .45 - .3 * (x % 16 < 1)), t); return painted(s, t)
BELLS = [(x, i * 1.9, (46, 58)[i % 2]) for i, x in enumerate(spots(0, 'm', 100)[1::2])]
def nave(p):
    a = dark(); x = X + p; u = x % 74 - 37; ins = (np.abs(u) < 14) & (Y > 16 + 20 * (np.abs(u) / 14) ** 2) & (Y < 90); r = np.hypot(u, (Y - 34) * 1.5); rose = (np.abs(r - 11) < 1.2) | ((np.abs(np.sin(np.arctan2((Y - 34) * 1.5, u) * 4)) * r < 1.1) & (r < 11)); lead = rose | (np.abs(u) < .8) & (Y > 44) | (np.abs(Y - 47) < .7) | (np.abs(Y - 68) < .7) | (np.abs(np.abs(u) - 7) < .6) & (Y > 47); a[:] = ramp(np.where(ins & ~lead, .25 + .15 * ((x // 7 + Y // 6) % 3), 0), x, Y)
    c = (X + 1.5 * p) % 111 - 55; m = np.abs(c) < 5.5 + 5 * np.exp(-(Y / 9) ** 2); a[grow(m)] = 2; lay(a, m, np.clip(.36 - .055 * c, .05, .65) - .2 * (np.abs(Y - 52) < 1), int(1.5 * p)); k = np.clip(np.sin((X - Y * .8 + p) / 11), 0, 1) ** 6 * np.clip(1 - Y / 104, 0, 1) * .5; a[(a == 2) & (k > bayer(X, Y))] = 0
    g = (np.abs(Y - 53) < 2.2) & (np.abs((X + p) % 148 - 74) > 28); a[grow(g)] = 2; lay(a, g, .3, p); s = lay_in(a, navew(), 2 * p)
    for bx, ph, ln in BELLS:
        bx -= 2 * p
        if -70 < bx < W + 70:
            an = .5 * np.sin(p * .06 + ph); ex, ey = bx + ln * 1.5 * np.sin(an), 2 + ln * np.cos(an); tube(a, [(bx, 0), (ex, ey - 6)], 1.3, own=.6); q, w = (X - ex) * np.cos(an) - (Y - ey) * 1.5 * np.sin(an), (X - ex) * np.sin(an) + (Y - ey) * 1.5 * np.cos(an); m = (w > -11) & (w < 11) & (np.abs(q) < 6 + 5 * np.clip((w + 11) / 22, 0, 1) ** 2 + 2 * (w > 8)); sat(m, a, .74 - .045 * q - .3 * (np.abs(w - 4) < .8) - .25 * (np.abs(w + 5) < .7)); s = s | m; a[np.hypot(X - ex - 5 * np.sin(an * 2), (Y - ey - 8) * 1.5) < 2.8] = 1
    say(a, p, 8, 54, 'THE NAVE', 'THE BELLS STILL SWING'); return a, s
# ================================================================ n: the aqueduct.  Three tiers of arches, and it is still coming down
@lru_cache(1)
def aqw():
    x, y, s, t = blank(width(0, 'n')); s |= y > floor(x[0], 105, 3, 7)
    for k, cx in enumerate(spots(0, 'n', 100)):
        if k % 2: s |= (y < (44, 52)[k // 2 % 2] - np.abs(x - cx) * .5 + 4 * noise(x / 3, k)) & (np.abs(x - cx) < 24) & ~((np.hypot((x - cx - 16) / 11, (y - 34) / 22) < 1))
        else: h = (56, 64)[k // 2 % 2]; s |= (np.abs(x - cx) < 9 + 2 * (y > 98)) & (y > 108 - h + 3 * noise(x / 2, k)); s |= (np.abs(x - cx) < 12) & (np.abs(y - 111 + h) < 2.2); s |= (np.abs(x - cx) < 11) & (np.abs(y - 80) < 1.6)
    t = np.where(s & (y < 104) & ((y % 8 < 1) | ((x + 5 * (y // 8 % 2)) % 11 < 1)), .2, t); return painted(s, t)
FALL = [(x + 52, i * 37) for i, x in enumerate(spots(0, 'n', 100)[:-1])]; FALLS = 104
def fell(p, ph): q = (p + ph) % FALLS; return -10 + (q * .3 if q < 14 else 4.2 + (q - 14) * 1.5)
def aqueduct(p):
    a = water(p, .15, .25)
    for sp, w, tn in ((.5, 38, .16), (1, 62, .32)):
        o = int(p * sp); u = (X + o) % w - w / 2; m = np.zeros((H, W), bool)
        for top, ht in ((10, 34), (44, 34), (78, 40)) if sp < 1 else ((24, 42), (66, 50)): r = w * .37; m |= (Y > top) & (Y < top + ht) & ~((np.hypot(u / r, (Y - top - 20) / 14) < 1) | ((np.abs(u) < r) & (Y > top + 20)))
        a[grow(m) & ~m] = 2; lay(a, m, tn + .12 * ((Y - 24) % 42 < 1.5), o)
    s = lay_in(a, aqw(), 2 * p)
    for fx, ph in FALL:
        x0, y0 = fx - 2 * p, fell(p, ph)
        if -24 < x0 < W + 24 and y0 < 116: m = rect(X, Y, x0, y0, 17, 11, .03 * (p + ph)); sat(m, a, .8 - .025 * (X - x0) - .04 * (Y - y0), -int(x0), -int(y0)); s = s | m
    snow(a, p, 40, .3); say(a, p, 8, 54, 'THE AQUEDUCT', 'STILL FALLING'); return a, s
# ================================================================ t: the great trench; what is lying across it; inside it; and out
FX, MY, MH = 560, 60, 25                                                                   # its face: where it begins (dots of the trench), the middle of its mouth, how far that is open
def trench():
    n = 900; x, y = grid(n, H); xs = x[0]; fl = 106 - 14 * (fbm(xs / 27, 3) - .35) - 5 * fbm(xs / 7, 9); ce = 3 + 13 * fbm(xs / 23, 40) - 3; s = (y > fl) | (y < ce)
    for x0, up, h, w in ((376, 0, 46, 18), (482, 1, 40, 17)): z = np.clip(1 - np.abs(xs - x0 + 3 * np.sin(xs / 3)) / w, 0, 1) ** .75 * h; s |= (y < ce + z) if up else (y > fl - z)
    return s, n
def face(s):
    n = s.shape[1]; x, y = grid(n, H); u = x - FX; v = (y - MY) * 1.5; half = MH - 3 * smooth(0, 60, u); front = FX + 34 - 34 * np.sqrt(np.clip(1 - (v / 104) ** 2, 0, 1)); f = (x > front) & (np.abs(y - MY) > np.where(u >= 26, half, half + 7 * np.clip(1 - u / 26, 0, 1) ** 2)); s = s & (x < front) | f; teeth = np.zeros(s.shape, bool)
    for k, x0 in enumerate(range(FX + 10, FX + 108, 15)):
        for up in (-1, 1):
            z = x - x0 - (7 if up > 0 else 0); ln = (13, 9, 11, 7)[k % 4]; b = (MY + up * half - y) * up; teeth |= (b > -2) & (b < ln * (1 - np.abs(z) / 5.4)) & (np.abs(z) < 5.4)
    return s | teeth, teeth, front
@lru_cache(1)
def trenchw():
    s, n = trench(); s, teeth, front = face(s); x, y = grid(n, H); t = np.where(teeth, 1 - .1 * (x % 5), -1.); t = np.where((x > front) & s & ~teeth, np.clip(relief(s, x, y) * .8 + .16 * np.sin(x / 5 + 2.4 * np.sin(y / 6)), .1, .92), t); return painted(s, t.astype(np.float32))
def eye(a, p):
    """it has seen us: an eye as tall as a house"""
    ex, ey = FX + 47 - 2 * p, 17; d = np.hypot((X - ex) / 1.5, Y - ey); lid = np.abs(Y - ey) < 13 * np.sqrt(np.clip(1 - ((X - ex) / 25) ** 2, 0, 1)) * (smooth(150, 176, p) if p < 236 else 1); a[d < 15] = np.where(lid[d < 15], a[d < 15], 2); m = lid & (d < 17); a[grow(m)] = 2; lay(a, m, np.clip(1.05 - d / 26, .3, 1), -int(ex), -ey); ix = ex - 6 + 4 * np.sin(p * .09); a[m & (np.hypot((X - ix) / 1.5, Y - ey) < 7)] = 0; a[m & (np.abs(X - ix) < 3.2) & (np.abs(Y - ey) < 11)] = 2; a[m & (np.hypot((X - ix - 5) / 1.5, Y - ey + 4) < 1.7)] = 1
def levi(a, x0, y0, t):
    """something very long goes by behind it all"""
    u = X - x0; ln = 460.; w = np.clip(u / ln, 0, 1); c = y0 + 9 * np.sin(u * .016 - t * .05) * (.3 + w); r = 34 * np.clip(w * 9, 0, 1) ** .5 * np.clip((1 - w) * 1.35, 0, 1) ** .7 + .01; v = (Y - c) / r; m = (np.abs(v) < 1) & (u > 0) & (u < ln); nz = np.sqrt(np.clip(1 - v * v, 0, 1)); tone = .3 * np.clip(-v * .9 + .1, 0, 1) ** 1.3 + .1 * noise(u / 9, v * 5) + .07 * (np.abs(np.sin(u / 7 + v)) < .3) * (v > .25) + .03; tone[(u < 58) & (np.abs(v - .32 - u * .003) < .07)] = 0; a[grow(m)] = 2; lay(a, m, tone, -int(round(x0)))
    fin = (np.abs(u - 150 - (Y - c) * .8) < 24 - (Y - c - r * .5) * .6) & (Y > c + r * .5) & ~m; lay(a, fin, .16, -int(round(x0)))
    for i in range(20):
        q = 74 + i * 18; z = q / ln; cy = y0 + 9 * np.sin(q * .016 - t * .05) * (.3 + z) + 7; b = np.sin(t * .13 - i * .55); m = (np.hypot((X - x0 - q) / 1.5, Y - cy) < 1.7) & (b > -.2); a[m] = 1 if b > .4 else 0
    ex, ey = x0 + 40, y0 - 9 + 2 * np.sin(.6 - t * .05); e = np.hypot((X - ex) / 1.4, Y - ey); a[e < 6.6] = 2; a[e < 5.2] = 1; a[(np.abs(X - ex + 1) < 1.6) & (e < 4.6)] = 2
def deep(p):
    a = dark(); r = 99 + 7 * fbm((X[0] + p) / 21, 77) + 3 * fbm((X[0] + p) / 6, 78); m = Y > r - 14 * fbm((X[0] + p) / 40, 31); lay(a, m, np.clip(.2 - (Y - r) * .01, 0, .3), p); snow(a, p, 90, .12); m2 = Y > 107.5 + 3 * fbm((X[0] + 2 * p) / 12, 5) - 1; lay(a, m2, np.clip(.5 - (Y - 106) * .07, .1, 1), 2 * p); return a, m2
# ---------------------------------------------------------------- the last of the gut is a narrow one, and one goes through it faster and faster
G0, A0 = F.GUT - 360, F.ABYSS - 360; SQ = 332                                              # where it begins to hurry (steps of the gut)
_o = np.concatenate([[0], np.cumsum(2 + 9 * smooth(SQ, SQ + 40, np.arange(0, 460, .25)))]) * .25
def OFF(q): return float(np.interp(q, np.arange(len(_o)) * .25, _o))
FUN = 2 * SQ + 118
def squeeze(x, top, bot, hv): k = smooth(FUN, FUN + 110, x); w = 13.2 + .9 * np.sin(x / 7.); return top * (1 - k) + (28 - w) * k, bot * (1 - k) + (28 + w) * k, hv * (1 - k)
G = made('filmG', 'film', ('x = np.arange(W) + 2. * q; br', 'x = np.arange(W) + OFF(q); br'), ('    return top, bot, hv\ndef inside', '    return squeeze(x, top, bot, hv)\ndef inside'), ('x = X + 2 * q; top, bot, hv', 'x = X + OFF(q); top, bot, hv'), ('w = ramp(np.clip(t, .05, 1), X + 2 * q, Y, O)', 'w = ramp(np.clip(t, .05, 1), X + int(OFF(q)), Y, O)'), ('c = k * 38 + off - q * sp + 60', 'c = (k * 38 + off - OFF(q) * sp / 2 + 60)'), ('for k in range(-2, 24):', 'for k in range(-2, 40):')); G.OFF = OFF; G.squeeze = squeeze
def behind_it(a, q):
    """what one has just come out of, from behind; q steps ago.  Not solid"""
    x0 = 62 - 2.1 * q - .01 * q * q
    if x0 < -34: return
    w = .5 * np.sin(q * .9) * np.exp(-q / 14); u, v = (X - x0) / 92, (Y - 60) / 53; m = ((X - x0 + 88) / 92) ** 2 + ((Y - 60) / (52 + 3 * w)) ** 2 < 1; t = .55 - .0045 * (X - x0 + 88) * .6 - .3 * v + .3 * (fbm((X - x0) / 9 + 60, Y / 7) - .5); t = np.where(np.abs(np.sin((Y - 60) / 9 + (X - x0) * .02)) < .1, t * .5, t); sat(m, a, t, -int(x0))
    for sg in (-1, 1): f = tube(a, [(x0 - 20, 60 + sg * 34), (x0 + 4, 60 + sg * (43 + 4 * np.sin(q * .3))), (x0 + 24, 60 + sg * (48 + 9 * np.sin(q * .3)))], [9, 6, 1.5], .8, .2, bands=.3)
    op = 3 + 11 * max(0, 1 - q / 16) + 2.2 * np.sin(q * 1.3) * np.exp(-q / 22); e = np.hypot((X - x0) / .62, (Y - 60) * 1.); th = np.arctan2(Y - 60, (X - x0) / .62); ring = e < op + 9; a[grow(ring)] = 2; lay(a, ring, np.clip(.62 + .4 * np.sin(th * 11 + .3 * np.sin(e)) - .03 * (e - op), .05, 1), 0); a[np.abs(e - op - 9) < .8] = 1; a[e < op] = 2
    for i in range(34):                                                                    # and what came out with us
        t0 = i * .8; g = q - t0 * .55
        if g > 0: d = 9 * g ** .72 + i % 5 * 2; x, y = x0 + 6 + d, 60 + (i * 7 % 11 - 5) * .16 * d - g * .25; r = 1.5 + (i % 4) * .9 + g * .1; e2 = np.hypot((X - x) / 1.4, Y - y); a[e2 < r] = 2; a[np.abs(e2 - r) < .75] = 1 if i % 3 else 0
def rear(k): q = k / 2; return 62 - 2.1 * q - .01 * q * q                                  # where that is, k pictures after the first from outside
def outinc(first):
    """for src/game.asm: the sub is not to be seen until it is shot out.  first: the film's first picture from outside.  Where the sub is, picture by picture; left of which cell it is still inside"""
    x, v = 38, []
    for k in range(18): x += 0 if k < OUTH else 6 if k < 12 else max(1, 17 - k); v.append(x & ~1)
    return 'OUTL equ %d\nOUTH equ %d\nOUTP equ %d\nOUTN equ %d\nOUTC equ %d\noutx: db %s\noutc: db %s\n' % (OUTL, OUTH, first, len(v), 30, ','.join(map(str, v)), ','.join(str(max(OUTL, int(rear(k) // 4))) for k in range(30)))
OUTL, OUTH = 7, 6                                                                                   # (src/game.asm keeps eight cells from this one on)
def t_(s0):
    """s0: the scene's own step.  To G0 the trench (as film.py's 360 on), to A0 inside, then the deep"""
    if s0 < G0:
        p = s0 - 50; a = water(p, .1, .22); behind(a, p); lx = 150 - (s0 - 140) * 2.1
        if -480 < lx < 130: levi(a, lx, 50, s0)
        snow(a, p, 80); b = cut(trenchw(), 2 * p); s = b != 255; a[grow(s) & ~s] = 2; a[s] = b[s]; e = FX + 47 - 2 * p
        if -40 < e < 170: eye(a, p)
        d = smooth(G0 - 30, G0 - 2, s0)
        if d: k = (X > 70 - 60 * d) & (bayer(X, Y) < d) & s; a[k & ~grow(~s)] = 2
        return a, s, 0
    if s0 < A0:
        k = s0 - G0; k = k if k % 1 else int(k); a5, s5, css = G.inside(k); a = np.full((H, W), 2, np.uint8); s = np.ones((H, W), bool); a[32:88] = a5; s[32:88] = s5; o = int(OFF(k)); fast = smooth(SQ + 14, SQ + 50, k)
        for rows in (slice(0, 32), slice(88, H)): dd = np.where(Y < 32, 32 - Y, Y - 87); t = .4 + .3 * (np.sin(dd * .72 + 3 * fbm((X + o) / 12, 7) - k * .05) * .5 + .5) - .012 * dd; w = ramp(np.clip(t, .05, 1), X + o, Y, (2, 1, 0)); a[rows] = w[rows]
        if fast:                                                                           # the water goes with us, and so do the bubbles
            for i in range(int(26 * fast)): y = 48 + (i * 7) % 25; x = int((i * 47.3 - k * (15 + i % 4 * 3)) % 190) - 40; a[y, max(0, x):max(0, x + 6 + i % 9)] = 0 if i % 3 else 1
            bubbles_in(a, k, int(12 * fast))
        if k < 14: a[np.random.default_rng(int(2 * k)).random((H, W)) > (k + 2) / 15] = 2
        if s0 > A0 - 9: bubbles(a, s0, (s0 - A0 + 9) * 16, 7)
        say(a, k, 22, 58, 'IT HAS SWALLOWED US', 'WAIT FOR THE WALLS'); say(a, k, SQ - 40, 58, 'THERE IS A WAY OUT', 'BUT ONLY THE ONE')
        return a, s, 1
    q = s0 - A0; a, s = deep(s0 + 360); behind_it(a, q); say(a, q, 10, 26, 'PFFFFT')
    if q < 9: bubbles(a, s0, int(90 * (1 - q / 9)), 9)
    return a, s, 0
def bubbles_in(a, k, n):
    for i in range(n): x, y = int((i * 53.7 - k * 11) % 160) - 16, 50 + (i * 11) % 21; e = np.abs(np.hypot((X - x) / 1.3, Y - y) - 1 - i % 3 * .8) < .6; a[e] = 0
# ================================================================ h: the tall weed
TRUNK = [(x, 1 - 2 * (i % 2), (62, 54, 66, 48)[i % 4], i * 1.3) for i, x in enumerate(spots(0, 'h', 100))]
def weed(p):
    a = water(p, .2, .36)
    for i in range(9):
        cx, cy = (i * 71 - p * .7) % 240 - 50, 16 + i * 29 % 80
        for j in range(16):
            an = j * 2.4 + p * .05; xx, yy = int(cx + (5 + j) * np.cos(an) * 1.3), int(cy + (3 + j * .4) * np.sin(an * 1.3))
            if 0 <= xx < W - 1 and 0 <= yy < H: a[yy, xx:xx + 2] = 0
    for sp, n, wd in ((.5, 17, 1), (1., 25, 2)):
        for i in range(26):
            x0 = i * n * (1 + sp) - p * sp + 6
            if -14 < x0 < W + 14:
                yy = np.arange(H); c = x0 + (3 + 3 * sp) * np.sin(yy * .075 + p * .05 + i) + sp * np.sin(yy * .4 - p * .1)
                for y in range((i * 23) % 52, H): q = int(c[y]); lf = (y * 3 // 4 + i) % 6; l, r = max(0, q - (wd * 2 if lf < 2 else 0)), min(W - 1, q + wd - 1 + (wd * 2 if 3 <= lf < 5 else 0)); z = np.arange(l, r + 1); a[y, l:r + 1] = np.where((z + y) % 2 < (1 if sp < 1 else 2), 0, a[y, l:r + 1]) if r >= l else a[y, l:r + 1]
    x = X[0] + 2 * p; f = 106 + 5 * (fbm(x / 14, 5) - .5); s = Y > f; rimmed(a, s, np.clip(.9 - (Y - f) * .1, .1, 1), 2 * p)
    for x0, up, ln, ph in TRUNK:
        x0 -= 2 * p
        if -46 < x0 < W + 46:
            n = 20; u = np.linspace(0, 1, n); b = 109 if up > 0 else 0; px = x0 + 9 * np.sin(p * .04 + ph) * u ** 1.6 + 3.5 * np.sin(u * 9 + p * .06 + ph) * u; py = b - up * ln * u; m = tube(a, np.stack([px, py], -1), np.linspace(6.4, 3, n), .9, .2, bands=.3)
            for j in range(3, n, 2): q = -1 if j % 4 < 2 else 1; m |= tube(a, [(px[j], py[j]), (px[j] + q * 9, py[j] - 3 * up + 2 * np.sin(p * .1 + j))], [2.4, .5], own=.6)
            s = s | m
    say(a, p, 66, 56, 'BETTER OUT THAN IN', 'NOW THE TALL WEED')
    return a, s
# ================================================================ b: down to where it lives.  The lower half is the picture the fight goes on with
def b_(p):
    q = p if p % 1 else int(p); a5, s5, _, _ = F.flight(1120 + q); r = F.FLY - 200 + p; a = dark(); s = np.zeros((H, W), bool); snow(a, r, 90, .12); a[56:], s[56:] = a5, s5
    v = fbm((X + p) / 19, Y / 12); k = Y < 40 - 26 * fbm((X[0] + p) / 30, 60); lay(a, k & (a == 2), np.clip((v - .4) * .8, 0, .25) * np.clip(1 - Y / 44, 0, 1), p); return a, s
RAW = dict(a=a_, e=under, m=nave, n=aqueduct, t=t_, h=weed, b=b_)
def LIMIT(c, p): return (32, 32) if c == 't' and 262 <= p < A0 + 2 else None
