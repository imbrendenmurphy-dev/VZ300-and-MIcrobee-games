"""Mile two, two screens high: the iron grave; over the decks, or through the hold that rolls; the moored mines; no light; the screws; the dry dock; down to the hermit."""
from tallkit import *
import mile2
CSS, ORDER = 0, (2, 0, 1); GATE = dict(d=[(56, 30)], b=[(84, 24)]); M = 1
# ---------------------------------------------------------------- ships, far and near
def ship(x, y, x0, base, ln, ht, tilt): u = (x - x0) / ln; yy = y - base - (x - x0) * tilt; dk = -ht * (1 + .35 * np.clip(.2 - u, 0, 1) / .2 + .15 * np.clip(u - .85, 0, 1) / .15); return (u > 0) & (u < 1) & (yy > dk) & (u > .12 * np.clip((yy + ht * 1.2) / ht, 0, 1)), yy - dk, u
@lru_cache(4)
def far(seed, w, sc, base):
    x, y = grid(w, H); t = np.zeros((H, w), np.float32); r = np.random.default_rng(seed); x0 = -20
    while x0 < w - 40:
        ln, ht, tl = int(r.integers(80, 150) * sc), r.integers(18, 34) * sc, (r.random() - .5) * .22; m, dk, u = ship(x, y, x0, base, ln, ht, tl); up = np.zeros_like(m)
        for k in range(3): q = x0 + ln * (.3 + .17 * k); hh = r.integers(12, 28) * sc; up |= (np.abs(x - q - (y - base) * tl) < 4 * sc) & (dk < 0) & (dk > -hh)
        q = x0 + ln * .2; up |= (np.abs(x - q) < .9) & (dk < 0) & (dk > -42 * sc); up |= (dk < 0) & (np.abs(dk + (x - q) * .7) < .7) & (x > q) & (dk > -42 * sc); house = (u > .28) & (u < .72) & (dk < 0) & (dk > -9 * sc); up |= house; t = np.where(m, .62 - .012 * dk, t); t = np.where(up, .8, t); t = np.where(m & (np.abs(dk - 5) < 1) & (x % 7 < 2), 0, t); t = np.where(house & (x % 5 < 2) & (np.abs(dk + 4) < 1), 0, t); x0 += ln + int(r.integers(8, 46))
    return t
def sea(p, k=1.):
    a = water(p, .15, .2 * k); f = cut(far(3, 560, .75, 88), p // 2); lay(a, f > .1, f * .17, p // 2); f = cut(far(8, 1000, 1.2, 108), p); a[grow(f > .1)] = 2; lay(a, f > .1, f * .34, p); return a
def iron(s, x, y): return np.where(s, np.clip(plates(x, y) + .16 * (noise(x / 9, y / 7) - .5) - .3 * (fbm(x / 9, y / 6, 2) > .64), .1, .9), -1.)
def edged(s, t): up = s & ~np.roll(s, 1, 0); up[0] = False; lf = s & ~np.roll(s, 1, 1); return np.where(up | lf, 1, t).astype(np.float32)
# ================================================================ a: among the wrecks
@lru_cache(1)
def yardw():
    x, y, s, t = blank(width(M, 'a')); g = y > floor(x[0], 104, 4, 3); xs = spots(M, 'a', 112); m = np.zeros_like(s)
    for k, cx in enumerate(xs):
        if k % 4 == 0: h, dk, u = ship(x, y, cx - 34, 118, 84, 52, -.12); m |= h; m |= (np.abs(x - cx - 14 - (y - 60) * .12) < 2) & (y > 40) & (y < 70)                         # a bow, standing up out of the mud
        if k % 4 == 1: m |= (np.abs(x - cx - 2 * np.sin(y / 9)) < 1.6) & (y < 40) & (y % 5 < 4); m |= rect(x, y, cx, 44, 5, 30, 0) | rect(x, y, cx, 32, 22, 3.4, 0) | ((np.abs(np.hypot((x - cx) / 1.1, (y - 44) * 1.3) - 19) < 3.2) & (y > 47))      # an anchor
        if k % 4 == 2: m |= rect(x, y, cx, 84, 74, 7, -.95) | rect(x, y, cx - 10, 72, 34, 4, .5) | rect(x, y, cx + 8, 100, 30, 14, .1)                  # a mast across the way
        if k % 4 == 3: m |= rect(x, y, cx, 14, 46, 36, .22) | rect(x, y, cx + 6, 40, 8, 26, .2)                                            # what hangs from the wreck above
    s = g | m; return painted(s, edged(m, iron(m & ~g, x, y)))
def yard(p): a = sea(p); snow(a, p, 40); s = lay_in(a, yardw(), 2 * p); say(a, p, 14, 76, 'MILE TWO', 'THE IRON GRAVE'); return a, s
# ================================================================ u: over the decks of the greatest of them
@lru_cache(1)
def deckw():
    n = width(M, 'u'); x, y, s, t = blank(n); s |= y > 102 + 2 * np.sin(x / 60); m = s.copy()
    for k, cx in enumerate(spots(M, 'u', 108)):
        if k % 3 == 0: m |= rect(x, y, cx, 94, 44, 20, 0) | rect(x, y, cx + 2, 78, 32, 14, 0) | rect(x, y, cx + 4, 64, 20, 14, 0) | (np.abs(x - cx - 4) < 1.4) & (y > 40) & (y < 60) | rect(x, y, cx + 4, 46, 18, 2, 0)      # her bridge
        if k % 3 == 1: m |= (np.abs(np.abs(x - cx) - 20) < 1.3) & (y < 34) | (np.abs(y - 36 + ((x - cx) / 12) ** 2 * 0) < 1.6) & (np.abs(x - cx) < 22) | (((x - cx) / 26) ** 2 + ((y - 38) / 13) ** 2 < 1) & (y > 38)                    # a boat, still on its ropes
        if k % 3 == 2: m |= rect(x, y, cx + 6, 96, 40, 18, 0) | (((x - cx - 6) / 17) ** 2 + ((y - 87) / 10) ** 2 < 1) | rect(x, y, cx - 18, 76, 46, 4, .42) | rect(x, y, cx - 15, 84, 46, 4, .42)                                    # guns that look up
    t = edged(m, iron(m, x, y)); t = np.where((np.abs(y - 63) < 2) & m & (x % 6 < 4), 0, t); t = np.where((np.abs(y - 79) < 1.4) & m & (x % 7 < 3), 0, t); return painted(m, t)
def decks(p):
    a = sea(420 + p, .7); snow(a, p, 40); x = X + p
    for i in range(5):                                                                     # her rigging, beyond
        c = (i * 92 - p) % 400 - 90; m = np.abs(X - c) < 1.4; m |= (np.abs(Y - 20 - np.abs(X - c) * .5) < .7) & (np.abs(X - c) < 64) | (np.abs(Y - 34) < .9) & (np.abs(X - c) < 15); a[m & (a != 1)] = np.where((X + Y)[m & (a != 1)] % 2 < 1, 0, 2)
    x = X + 2 * p; r = (np.abs(Y - 96) < .6) & (Y < 102) | (x % 11 < 1) & (Y > 96) & (Y < 102); a[r] = 0; s = lay_in(a, deckw(), 2 * p); say(a, p, 8, 56, 'THE DECKS', 'NOBODY AT THE GUNS'); return a, s
# ================================================================ l: the hold.  A drum of iron as high as the sea is deep, and it turns
def roll(p): return p * .026 + .8 * np.sin(p * .04)
RINGS = spots(M, 'l', 104)
def hold(p):
    th = roll(p); an = np.arcsin(np.clip((Y - 55.5) / 58, -1, 1)); s_ = (an + th) * 66 + 3000; x = X + 2 * p; a = dark(); c = np.cos(an); t = (.1 + .26 * c * (.75 + .25 * np.sin(s_ / 50 + .6))) * (.75 + .5 * noise(x / 9, s_ / 7)); t = np.where((s_ % 27.6 < 1.3) | (x % 40 < 1), 0, t); r = x % 80 - 8; t = np.where(np.abs(r) < 4, .58 * c + .1 - .1 * (np.abs(r) > 3), t); pipe = np.abs(s_ % 69 - 13) < 3; t = np.where(pipe & (np.abs(r) >= 4), .5 * c + .2 - .08 * (s_ % 69 - 13), t)
    po = np.hypot(x % 80 - 48, (s_ % 69 - 44) * 1.2); t = np.where(po < 10, .72 * c, t); t = np.where(po < 7.6, 0, t); t = np.where((po < 6.6) & ((x + s_) % 5 < 2), .42, t); a[:] = ramp(np.clip(t * .56, 0, .42), x, np.floor(s_)); edge = (Y < 4 + (x % 40 < 6) * 2) | (Y > 107 - (x % 40 < 6) * 2); g = np.zeros((H, W), bool)
    for i, bx in enumerate(RINGS):
        d = x - bx
        if np.abs(d).min() < 9: yc = 55.5 + 27 * np.sin(th + i * 1.9); g |= (np.abs(d) < 5) & (np.abs(Y - yc) > 21) | (np.abs(d) < 7) & (np.abs(np.abs(Y - yc) - 22) < 1.8)
    m = edge | g; tt = np.where(g, np.clip(.55 - .25 * (s_ % 16 < 1.2) + .3 * (np.abs(Y - 55.5) % 9 < 1), .1, 1), .6 - .4 * (x % 20 < 1.2)); rimmed(a, m, tt, 2 * p); a[g & ~np.roll(g, 1, 1)] = 1; say(a, p, 8, 56, 'THE HOLD', 'SHE IS ROLLING'); return a, m
# ================================================================ e: the mines, at every depth
MINES = [(x + d, y, i * 1.1 + j) for i, x in enumerate(spots(M, 'e', 62)) for j, (d, y) in enumerate(((0, (22, 58, 90)[i % 3]), (20, (76, 16, 44)[i % 3])))]
def mines(p):
    a = sea(700 + p, .8); snow(a, p, 40); s = ground(a, p, nosol(), 106, 3, 13)
    for x0, y0, ph in MINES:
        x = x0 - 2 * p; y = y0 + 5 * np.sin(p * .05 + ph)
        if -20 < x < W + 20:
            for yy in range(int(y) + 6, 107):
                xx = int(x + 3.5 * np.sin((yy - y) * .07 + p * .04 + ph) * (1 - (yy - y) / 112))
                if 0 <= xx < W and a[yy, xx] != 1: a[yy, xx] = 0 if yy % 3 else 2
            q = np.arctan2((Y - y) * 1.5, X - x) - .3 * np.sin(p * .05 + ph); r = np.hypot(X - x, (Y - y) * 1.5); sp = (r < 13.4) & (np.abs(np.sin(q * 4)) * r < 1.4); sat(sp, a, .9); m = r < 9.6; sat(m, a, .5 - .042 * (X - x) - .05 * (Y - y) * 1.5); a[np.hypot(X - x + 3, (Y - y + 2.4) * 1.5) < 2] = 1; a[(np.abs(Y - y - .5) < .6) & m & (X.astype(int) % 3 < 2)] = 2; s = s | m | sp
    say(a, p, 8, 60, 'MOORED, NOT FORGOTTEN'); return a, s
# ================================================================ d: without light
@lru_cache(1)
def passw():
    n = width(M, 'd'); x, y, s, t = blank(n); lo, hi = 2 * reel.WIN[M]['d'][0] + 128, 2 * reel.WIN[M]['d'][1]; k = smooth(lo, lo + 60, x) * (1 - smooth(hi - 60, hi, x)); c = 56 + 15 * np.sin((x - lo) / 62.) * k; s |= np.abs(y - c) > 34 + 3 * (np.sin(x / 11) > .3)
    for i, bx in enumerate(spots(M, 'd', 106)): g = c + (16, -16, 14, -13)[i % 4]; s |= (np.abs(x - bx) < 6) & (np.abs(y - g) > 17)
    e = s & ~(np.roll(s, 1, 0) & np.roll(s, -1, 0) & np.roll(s, 1, 1) & np.roll(s, -1, 1)); return s, painted(s, edged(s, iron(s, x, y))), e
def unlit(a, p, s, e): x = X + int(2 * p); a[e & (noise(x * .9, Y * .9) > .72)] = 0; return a, s
def echoes(a, p, s): q = np.hypot(X - 30, (Y - 56) * 1.5); a[((q - p * 5) % 60 < 1.6) & (a == 2)] = 0; bg = (a == 2) & (((X + p) % 22 < 1) | ((Y + 3) % 14 < 1)) & ~grow(s); a[bg & ((X + Y) % 2 < 1)] = 0; return a, s
def dark_(p): a = dark(); snow(a, p, 24); w = passw(); a, s = unlit(a, p, cut(w[0], 2 * p), cut(w[2], 2 * p)); say(a, p, 80, 110, 'NO LIGHT DOWN HERE', 'S OR BUTTON 2: SONAR'); return a, s
def lit_(p): a = dark(); s = lay_in(a, passw()[1], 2 * p); a, s = echoes(a, p, s); say(a, p, 80, 110, 'NO LIGHT DOWN HERE', 'THE WALLS ANSWER'); return a, s
# ================================================================ h: the screws, as high as houses
PROPS = [(x, i % 2, (62, 58, 66)[i % 3], 3 + i % 3, 1 - 2 * (i % 2), i * 1.1) for i, x in enumerate(spots(M, 'h', 126))]
def screws(p):
    a = sea(1100 + p, .4); x = X + 2 * p; m = Y < 5 + 2 * np.sin(x / 44); g = Y > 106; s = m | g; rimmed(a, s, np.where(m, .3 + .6 * (Y > 4) - .25 * (x % 18 < 1), .85 - .1 * (Y - 106)), 2 * p)
    for i in range(6): xx = i * 61 + 20 - p; h = (np.abs(X - xx) < 3) | (np.abs(X - xx) < 12) & (Y < 14) | (np.abs(X - xx) < 7) & (np.abs(Y - 60) < 3); k = h & ~s & (a != 1); a[k] = np.where((X + Y)[k] % 2 < 1, 0, 2)
    for x0, dn, R, n, d, ph in PROPS:
        x1 = x0 - 2 * p; y1 = 110 if dn else 2
        if -R - 6 < x1 < W + R + 6: r = np.hypot(X - x1, (Y - y1) * 1.5); th = np.arctan2((Y - y1) * 1.5, X - x1) - d * p * .033 - ph + r * .009 * d; w = np.cos(th * n); wide = .1 + .6 * np.clip(np.sin(np.clip(r / R, 0, 1) * np.pi * .94), 0, 1) ** .7; b = (r < R) & (w > 1 - wide); t = .5 + .42 * np.sin(th * n) * d + .22 * (r / R) - .4 * (np.abs(w - 1 + wide) < .04); sat(b, a, np.where(b & (r > R - 3), 1, t)); hb = r < 13; sat(hb, a, .95 - r * .06); a[r < 3] = 2; s = s | b | hb
    say(a, p, 8, 60, 'THE SCREWS', 'THEY TURN IN THE CURRENT'); return a, s
# ================================================================ i: the dry dock
HOOKS = [(x, (50, 64, 44, 58)[i % 4], i * 1.4, i % 3) for i, x in enumerate(spots(M, 'i', 104))]
@lru_cache(1)
def dockw():
    x, y, s, t = blank(width(M, 'i')); s |= (y > 105) | (y < 4)
    for i, cx in enumerate(spots(M, 'i', 104)): cx += 50; h = (12, 20, 9, 16)[i % 4]; s |= rect(x, y, cx, 106 - h / 2, 22, h, 0) | rect(x, y, cx, 106 - h, 30, 3, 0)
    return painted(s, edged(s, iron(s, x, y)))
def dock(p):
    a = dark(); x = X + p; q = x % 84; v = Y % 37; g = (q < 4) | (np.abs((q - 4) * 37 / 80 - v) < 1.1) | (np.abs(37 - (q - 4) * 37 / 80 - v) < 1.1) | (v < 1.6); hx = X + p // 2; hull = (Y > 30 + 16 * np.cos((hx - 60) / 90.)) & (Y < 88); a[hull] = ramp(np.clip(.13 + .1 * ((hx % 30 < 1) | (Y % 17 < 1)), 0, 1), hx, Y)[hull]; lay(a, g, .28, p); snow(a, p, 30); s = lay_in(a, dockw(), 2 * p)
    for x0, ln, ph, k in HOOKS:
        bx = x0 - 2 * p
        if -80 < bx < W + 80:
            an = .52 * np.sin(p * .052 + ph); ex, ey = bx + ln * 1.5 * np.sin(an), 3 + ln * np.cos(an); m = tube(a, [(bx, 1), (ex, ey - 4)], 1.6, own=.55, bands=.4); u, v = (X - ex) * np.cos(an) - (Y - ey) * 1.5 * np.sin(an), (X - ex) * np.sin(an) + (Y - ey) * 1.5 * np.cos(an)
            if k == 0: r = np.hypot(u, v - 8); m2 = (np.abs(r - 11) < 3.2) & ~((u > 0) & (v < 6)) | (np.hypot(u, v + 6) < 5)
            elif k == 1: m2 = (np.abs(u) < 2.6) & (v > -8) & (v < 18) | (np.abs(np.hypot(u / 1.25, v - 2) - 14) < 2.6) & (v > 6) | (np.abs(v + 3) < 1.8) & (np.abs(u) < 9) | (np.abs(np.hypot(u, v + 11) - 3.4) < 1.6)
            else: m2 = (np.abs(u) < 17) & (np.abs(v - 5) < 10)
            t = .75 - .025 * u - .02 * v; t = np.where((k == 2) & ((np.abs(u) % 9 < 1.2) | (np.abs(v - 5) > 8.4)), 1, t); sat(m2, a, t); s = s | m2
    say(a, p, 8, 60, 'THE DRY DOCK', 'MIND THE HOOKS'); return a, s
def b_(p):
    q = p if p % 1 else int(p); a5, s5, *_ = mile2.one('b', max(0, q)); a = sea(1500 + p, .3); a[Y > 34 + 20 * noise((X + p) / 13, 5)] = 2; snow(a, p, 60); a[56:] = a5; s = nosol(); s[56:] = s5; return a, s
RAW = {'a': yard, 'u': decks, 'l': hold, 'e': mines, 'd': dark_, 'd+': lit_, 'h': screws, 'i': dock, 'b': b_}
