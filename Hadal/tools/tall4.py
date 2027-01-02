"""Mile four, two screens high: the glass forest; over a mirror, or through a geode; the lamps; what grows; glass moons; down to the prism.  Buff, cyan, magenta."""
from tallkit import *
import mile4
from mile4 import shard
CSS, ORDER = 1, (2, 1, 0); O = ORDER; GATE = dict(b=[(84, 24)], h=[(56, 30)]); M = 3
HEX, SPIKE, ICO = prism(6, 1, 2.2, 1.1), prism(5, 1, 3.4, 2.2), ico()
def backs(p, k=1.):
    a = dark(); a[:] = ramp(np.clip(.03 + .13 * np.sin((X * .8 + p * .5 + Y * 1.2) / 21) ** 8 + .05 * (Y / 112), 0, .3), X + p // 2, Y, O)
    for i in range(int(p * .5 - 40) // 44, int(p * .5 + W + 40) // 44 + 1): x = i * 44 + 20 - p * .5; turned(a, SPIKE, rot(.2 + i, p * .02 + i, .3 * np.sin(i * 2.) + .2), x, 18 + (i * 37) % 76, 12 + i % 3 * 4, O, .34 * k, .05, edge=False)
    return a
def glints(a, p, n=16):
    for i in range(n):
        x, y = int((i * 43.7 - 2 * p) % 260), (i * 29) % 106 + 3; k = (p + i * 11) % 40
        if x < W - 4 and x > 3 and k < 6: r = 4 - int(abs(k - 3)); a[y, max(0, x - r):x + r + 1] = 0; a[max(0, y - r // 2):y + r // 2 + 1, x] = 0
def rough(x, y, base, seed, top=None):
    f = floor(x[0], base, 3, seed); s = y > f; d = y - f
    if top is not None: c = floor(x[0], top, 3, seed + 9); s2 = y < c; d = np.where(s2, c - y, d); s = s | s2
    return s, d
def shore(p, a, seed, base=105, top=5): x = X + 2 * p; s, d = rough(x, Y, base, seed, top); sat(s, a, .75 + .5 * (noise(x / 3, Y / 2) - .5) - .04 * d, 2 * p, 0, O); a[s & (d < 1)] = 0; return s
def forest(n, seed, L, base=106, top=None):
    """L: (dot, 1 up from the floor or -1 down from the roof, rows high)"""
    w = np.full((H, n), 255, np.uint8); s = np.zeros((H, n), bool); r = np.random.default_rng(seed); x, y = grid(n, H); g, d = rough(x, y, base, seed, top)
    for q, up, hh in L:
        ln = hh * 1.5; b = base + 2 if up > 0 else (top or 4) - 2
        for dx, k, lean in ((-13, .52, -.3), (12, .62, .26), (-6, .76, -.1), (6, .4, .5)): shard(w, s, q + dx, b, up, ln * k, 5 + ln * .035, lean, seed)
        shard(w, s, q, b, up, ln, 6 + ln * .06, (r.random() - .5) * .22, seed)
    w[g] = ramp(np.clip(.7 + .4 * (noise(x / 3, y / 2) - .5) - .03 * d, .1, 1), x, y, O)[g]; w[g & (d < 1)] = 0; return w, s | g
def turning(a, p, L, s):
    for i, (x, y, r, k) in enumerate(L):
        x = x - 2 * p
        if -50 < x < W + 50: m, _ = turned(a, (ICO, HEX, SPIKE)[k], rot(p * .031 + i, p * .043, i + p * .02), x, y + 6 * np.sin(p * .05 + i), r * (1, .72, .5)[k], O, 1., .1); s = s | m
    return s
# ================================================================ a: the forest
XA = spots(M, 'a', 104)
@lru_cache(1)
def fa(): return forest(width(M, 'a'), 4, [(x, (1, -1)[i // 2 % 2], (56, 0, 50, 0, 66, 0, 58)[i % 7]) for i, x in enumerate(XA) if i % 2 == 0], 105, 4)[0]
def glass(p): a = backs(p); s = lay_in(a, fa(), 2 * p); s = turning(a, p, [(x, (58, 40, 66)[i % 3], (21, 25, 19)[i % 3], (0, 2, 1)[i % 3]) for i, x in enumerate(XA[1::2])], s); glints(a, p); say(a, p, 14, 76, 'MILE FOUR', 'THE GLASS FOREST', cold=True); return a, s
# ================================================================ u: over the mirror.  What is above the water is seen again below it
HZ = 84
@lru_cache(1)
def fu(): return forest(width(M, 'u'), 12, [(x, 1, (50, 58, 44)[i % 3]) for i, x in enumerate(spots(M, 'u', 108)[::2])], 106)[0]
def mirror(p):
    b = backs(p + 400); w = np.full_like(fu(), 255); k = H - HZ; w[:HZ - 1] = fu()[k - 5:H - 6]; s = lay_in(b, w, 2 * p); s = turning(b, p, [(x, (34, 22)[i % 2], (22, 26)[i % 2], (0, 2)[i % 2]) for i, x in enumerate(spots(M, 'u', 108)[1::2])], s); a = b.copy(); s[HZ:] = True
    for y in range(HZ, H): d = y - HZ; sx = int(round(1.6 * np.sin(d * .9 + p * .23) * (1 + d * .1))); row = b[max(0, HZ - 1 - int(d * 2.4)), np.clip(np.arange(W) + sx, 0, W - 1)].copy(); q = (np.arange(W) + p + d * 2) % 3 < 1; row[q & (row == 0)] = 1; row[d % 4 == 3] = 2; a[y] = row
    a[HZ] = np.where(noise((X[0] + 2 * p) / 6, p * .1) > .35, 0, 1); glints(a[:HZ + 1], p, 0); say(a, p, 8, 52, 'THE MIRROR', 'NO WIND, EVER', cold=True); return a, s
# ================================================================ l: the geode
@lru_cache(1)
def fl():
    n = width(M, 'l'); w = np.full((H, n), 255, np.uint8); s = np.zeros((H, n), bool); x, y = grid(n, H); r = np.random.default_rng(6); lo, hi = 2 * reel.WIN[M]['l'][0] + 128, 2 * reel.WIN[M]['l'][1]; k = smooth(lo, lo + 60, x[0]) * (1 - smooth(hi - 60, hi, x[0])); c = 56 + 17 * np.sin((x[0] - lo) / 58) * k
    for q in range(0, n, 11):
        for up in (1, -1): big = q // 11 % 9 == (4 if up > 0 else 0); shard(w, s, q + r.integers(-4, 5), c[q] + up * 40, up, 30 if big and k[q] > .9 else 11 + r.integers(0, 12), 7 if big else 5.5, (r.random() - .5) * .8, 1)
    g = np.abs(y - c) > 38; w[g] = ramp(np.clip(.34 + .5 * (noise(x / 5, y / 4) - .4) - .008 * (np.abs(y - c) - 38), .05, .8), x, y, O)[g]; return w
def geode(p): a = backs(500 + p, .8); s = lay_in(a, fl(), 2 * p); glints(a, p, 24); say(a, p, 8, 52, 'THE GEODE', 'IT GREW IN THE DARK', cold=True); return a, s
# ================================================================ e: the lamps.  Two beams each, and they go round
LAMPS = [(x, i % 2, 1 - 2 * (i // 2 % 2), i * 1.1) for i, x in enumerate(spots(M, 'e', 126))]
def lamps(p):
    a = backs(700 + p, .8); s = shore(p, a, 33); hot = nosol()
    for x0, dn, d, ph in LAMPS:
        x = x0 - 2 * p; y = 92 if dn else 19
        if -84 < x < W + 84:
            an = d * p * .028 + ph; post = (np.abs(X - x) < 2.6) & ((Y > y) if dn else (Y < y)); sat(post, a, .5, 0, 0, O); s = s | post
            for k in (0, 1): c, q = np.cos(an + k * np.pi), np.sin(an + k * np.pi); u = (X - x) * c + (Y - y) * 1.5 * q; v = np.abs(-(X - x) * q + (Y - y) * 1.5 * c); m = (u > 9) & (u < 64) & (v < 2) & ~s; hot |= m; g = (u > 9) & (u < 70) & (v < 5 + u * .05) & ~m & ~s & (a != 3) & ((X + Y) % 2 < 1); a[g] = 1; a[m] = 3; a[m & (v < .9) & ((u - p * 2) % 11 < 6)] = 0
            m, _ = turned(a, ICO, rot(p * .03 + ph, an, .4), x, y, 16, O, 1.1, .16); s = s | m
    glints(a, p); say(a, p, 10, 60, 'THE LAMPS', 'THEIR LIGHT BURNS', cold=True); return a, s | hot
# ================================================================ h: it grows towards us
GROW = [(x, i % 2, (76, 66, 84, 72)[i % 4], (.12, -.16, .08, -.1, .18)[i % 5]) for i, x in enumerate(spots(M, 'h', 92))]
def grown(a, x, base, up, ln, wd, lean): v = (base - Y) * up * 1.5; u = X - x - lean * v; q = np.clip((ln - v) / (ln * .32 + .01), 0, 1); hw = wd * np.where(v > ln * .68, q, 1); m = (v > -6) & (v < ln) & (np.abs(u) < hw); f = np.clip((u / (hw + 1e-3) + 1) * 2, 0, 3.99); k = f.astype(int); t = np.array([.95, .62, .3, .14])[k]; t = np.where(v > ln * .68, t + .12, t); t = np.where(f - k < .9 / (hw / 2 + .6), .98, t); rimmed(a, m, np.clip(t, .05, 1), -round(x), 0, O); return m
def growing(p):
    a = backs(1000 + p, .7); s = shore(p, a, 47)
    for i, (x0, top, ln, lean) in enumerate(GROW):
        x = x0 - 2 * p
        if -50 < x < W + 40:
            k = float(smooth(0, 1, (124 - x) / 70.)); z = 4 + (ln - 4) * k + 2 * k * np.sin(p * .2 + i); b = 3 if top else 108; up = -1 if top else 1
            for d, r in ((-15, .4), (13, .5), (-8, .66), (8, .74)): s = s | grown(a, x + d, b, up, max(2, z * r), 6, lean + d * .018)
            s = s | grown(a, x, b, up, z, 10, lean)
            if 0 < k < .9:                                                                 # it glitters where it grows
                ex, ey = int(x + lean * z), int(b - up * z / 1.5)
                for j in range(7): xx, yy = ex + int(8 * np.sin(j * 2 + p)), ey + int(5 * np.cos(j * 3 + p * 1.3)); (0 <= xx < W and 0 <= yy < H) and a.__setitem__((yy, xx), 0)
    say(a, p, 10, 60, 'IT IS GROWING', 'TOWARDS US', cold=True); return a, s
# ================================================================ i: glass moons
RING = [(x, (56, 52, 60)[i % 3], 2 + i % 2, 1 - 2 * (i % 2)) for i, x in enumerate(spots(M, 'i', 160))]
def orrery(p):
    a = dark(); a[:] = ramp(np.clip(.16 * np.clip(np.sin(np.hypot((X + p * .5) % 200 - 100, (Y - 56) * 1.5) * .22), 0, 1) ** 8, 0, .3), X, Y, O); snow(a, p, 50); s = shore(p, a, 61)
    for j, (x0, y0, n, d) in enumerate(RING):
        x = x0 - 2 * p
        if -90 < x < W + 90:
            r = np.hypot(X - x, (Y - y0) * 1.5)
            for rr in (57, 30): k = (np.abs(r - rr) < .8) & ((np.arctan2(Y - y0, X - x) * 30 + p * d).astype(int) % 3 < 1) & (a == 2); a[k] = 1
            m, _ = turned(a, HEX, rot(p * .05, p * .04 * d, j), x, y0, 9, O, 1., .2); s = s | m
            for i in range(n): an = d * p * .032 + i * 2 * np.pi / n + j; m, _ = turned(a, (SPIKE, ICO)[i % 2], rot(p * .06 + i, p * .05, i + p * .03), x + 57 * np.cos(an), y0 + 38 * np.sin(an), (6, 11)[i % 2], O, 1., .14); s = s | m
            an = -d * p * .05 + j; m, _ = turned(a, ICO, rot(p * .06, p * .05, j), x + 30 * np.cos(an), y0 + 20 * np.sin(an), 5, O, 1., .14); s = s | m
    say(a, p, 10, 60, 'GLASS MOONS', 'FLY WITH THEM', cold=True); return a, s
RAW = dict(a=glass, u=mirror, l=geode, e=lamps, h=growing, i=orrery, b=lambda p: room(mile4, p, lambda a, q: a.__setitem__(slice(0, 56), backs(1500 + q)[:56]), order=O))
def LIMIT(c, p): return (0, 48) if c == 'u' and 60 <= p < reel.WIN[M]['u'][1] - IN else None
