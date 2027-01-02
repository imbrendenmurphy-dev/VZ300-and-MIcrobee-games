"""Mile four, THE GLASS FOREST: crystals that turn; over a mirror, or through a geode; the prism.  Buff, cyan, magenta."""
from scene import *
TITLE = 'THE GLASS FOREST'; css = 1; O = (2, 1, 0)
SEGS = [('a', 420), ('fork', 'u', 'l', 320), ('e', 460), ('h', 460), ('i', 460), ('b', 280)]; PHASES, DEATH = 2, 160
HEX, SPIKE, ICO = prism(6, 1, 2.2, 1.1), prism(5, 1, 3.4, 2.2), ico()
def shard(w, sol, cx, base, up, ln, wd, lean, seed):
    """a crystal grown from floor or ceiling, into a world: five faces side by side"""
    h, wide = w.shape; x, y = np.mgrid[0:h, 0:wide].astype(np.float32)[::-1]; v = (base - y) * up * 1.5; u = x - cx - lean * v; q = np.clip((ln - v) / (ln * .32), 0, 1); hw = wd * np.where(v > ln * .68, q, 1); m = (v > -6) & (v < ln) & (np.abs(u) < hw); f = np.clip(((u / (hw + 1e-3)) + 1) * 2, 0, 3.99); k = f.astype(int); t = np.array([.95, .62, .3, .14])[k]; t = np.where(v > ln * .68, t + .12, t); t = np.where(f - k < .9 / (hw / 2 + .6), .98, t); r = grow(m) & ~m; w[r] = 2; w[m] = ramp(np.clip(t, .05, 1), x, y, O)[m]; sol[m] = True
def forest(n, wide, seed, top, lo, hi, gap, side=2):
    w = np.full((H, wide), 255, np.uint8); s = np.zeros((H, wide), bool); r = np.random.default_rng(seed); x, y = grid(wide, H); fl = 51 + 5 * (fbm(x / 17, seed) - .5); ce = 3 + 5 * (fbm(x / 19, seed + 9) - .5) if side == 2 else -9
    q = 120
    while q < wide - 130:
        up = 1 if side == 1 or r.random() < .55 else -1; big = r.integers(lo, hi)
        for k in range(3): shard(w, s, q + (k - 1) * r.integers(5, 10), 53 if up > 0 else 2, up, big * (1, .62, .5)[k] if k else big * .7, 4 + big * .045 + r.random() * 2, (r.random() - .5) * .5 + (k - 1) * .22, seed)
        shard(w, s, q, 53 if up > 0 else 2, up, big, 5 + big * .06, (r.random() - .5) * .3, seed); q += gap + r.integers(0, 24)
    g = (y > fl) | (y < ce); w[g] = ramp(np.clip(.7 + .4 * (noise(x / 3, y / 2) - .5) - .05 * np.where(y > fl, y - fl, ce - y), .1, 1), x, y, O)[g]; e = g & ~np.roll(g, 1, 0) & (y > 10); w[e] = 0; return w, s | g
WA, _ = forest(0, 960, 4, 1, 24, 40, 74)
def geode():
    w = np.full((H, 800), 255, np.uint8); s = np.zeros((H, 800), bool); x, y = grid(800, H); r = np.random.default_rng(6); c = 28 + 8 * np.sin(x[0] / 52) * smooth(110, 200, x[0])
    for q in range(0, 800, 9):
        for up in (1, -1): b = c[q] + up * 23; shard(w, s, q + r.integers(-3, 4), b, up, 8 + r.integers(0, 10) if q > 110 else 7, 4.5, (r.random() - .5) * .9, 1)
    g = np.abs(y - c) > 21.5; w[g] = ramp(np.clip(.3 + .5 * (noise(x / 4, y / 3) - .4), .05, .8), x, y, O)[g]; return w, s | g
WG, _ = geode(); WM, _ = forest(0, 800, 12, 1, 20, 30, 86, 1)
def backs(p, k=1.):
    a = dark(); a[:] = ramp(np.clip(.03 + .13 * np.sin((X * .8 + p * .5 + Y * 1.4) / 17) ** 8 + .05 * (Y / 56), 0, .3), X + p // 2, Y, O)
    for i in range(8):                                                                     # far ones, slowly turning
        x = i * 52 + 20 - p * .5
        if -30 < x < W + 30: turned(a, SPIKE, rot(.2 + i, p * .02 + i, .3 * np.sin(i * 2.) + .2), x, 14 + (i * 19) % 30, 8.5 + i % 3 * 2, O, .34 * k, .05, edge=False)
    return a
def glints(a, p, n=9):
    for i in range(n):
        x, y = int((i * 43.7 - 2 * p) % 260), (i * 29) % 52 + 2; k = (p + i * 11) % 40
        if x < W - 3 and x > 2 and k < 6:
            r = 3 - int(abs(k - 3)); a[y, max(0, x - r):x + r + 1] = 0; a[max(0, y - r // 2 - 0):y + r // 2 + 1, x] = 0
FREE = [(210, 27, 15, 0), (330, 20, 13, 1), (452, 34, 16, 0), (570, 24, 14, 2), (690, 30, 17, 1), (800, 22, 13, 0)]
def floaters(a, p, lst, s):
    for i, (x, y, r, k) in enumerate(lst):
        x = x - 2 * p
        if -40 < x < W + 40: m, _ = turned(a, (ICO, HEX, SPIKE)[k], rot(p * .031 + i, p * .043, i + p * .02), x, y + 4 * np.sin(p * .05 + i), r * (1, .72, .5)[k], O, 1., .1); s = s | m
    return s
def lake(p):
    """what is above the water is seen again below it"""
    b = backs(p + 400); s = put(b, np.where(np.arange(H)[:, None] < 56, WM, 255), 2 * p); lst = [(240, 14, 8, 0), (380, 12, 8, 2), (500, 15, 8, 1), (620, 12, 8, 0)]; s = floaters(b, p, lst, s); a = dark(); hz = 40; a[:hz] = b[56 - hz - 4:52]; s2 = np.zeros((H, W), bool); s2[:hz] = s[56 - hz - 4:52]
    for y in range(hz, H): d = y - hz; sx = int(round(1.6 * np.sin(d * 1.1 + p * .23) * (1 + d * .12))); row = a[max(0, hz - 1 - int(d * 1.6)), np.clip(np.arange(W) + sx, 0, W - 1)].copy(); k = (np.arange(W) + p + d * 2) % 3 < 1; row[k & (row == 0)] = 1; row[(d % 4 == 3)] = 2; a[y] = row
    a[hz] = np.where(noise((X[0] + 2 * p) / 6, p * .1) > .35, 0, 1); s2[hz:] = True; return a, s2
# ---------------------------------------------------------------- the prism
def pose(t):
    w = 2 * np.pi * t / LOOP; return 92 + 6 * np.sin(w) - 9 * (smooth(126, 144, t) - smooth(160, 188, t)), 28 + 8 * np.sin(w * 2) , w
def core(t): return max(smooth(34, 44, t) - smooth(84, 94, t), smooth(120, 130, t) - smooth(156, 166, t))
def boss(a, t, whole=True, tl=None, grown=1.):
    q = t % LOOP if tl is None else tl; cx, cy, w = pose(q); box = NONE; s = nosol()
    if whole:
        R = rot(.5 * np.sin(w * 2), w * 4, .4 * np.sin(w)); m, fs = turned(a, ICO, R, cx, cy, 31 * grown, O, 1., .08); s |= m; hot = [f for f in fs if f[0] in (0, 5, 11, 14, 17, 19)]
        if hot and grown == 1:
            f = max(hot, key=lambda f: f[1] - .004 * (f[2] - cx))
            if f[1] > .72: a[np.hypot((X - f[2]) / 1.4, Y - f[3]) < 4.8] = 2; e = np.hypot((X - f[2]) / 1.4, Y - f[3]); a[e < 4] = 3; a[e < 1.7 + .3 * np.sin(t * .7)] = 0; box = boxed(f[2] - 11, f[3] - 6, f[2] + 7, f[3] + 6)
        for i in range(3): an = w * 3 + i * 2.094; m, _ = turned(a, SPIKE, rot(an, w * 5 + i, .5), cx + 42 * np.cos(an) * grown, cy + 19 * np.sin(an) * grown, 5.2, O, 1., .2); s |= m
    else:
        op = core(q); parts = []
        for i in range(9): an = w * 3 + i * 2 * np.pi / 9; rr = 17 + 9 * op + 3 * np.sin(w * 6 + i); z = np.sin(an + i * .7); parts.append((z, cx + 1.25 * rr * np.cos(an), cy + .78 * rr * np.sin(an) , i))
        def bits(front):
            nonlocal s
            for z, x, y, i in sorted(parts):
                if (z > 0) == front: m, _ = turned(a, (HEX, SPIKE, ICO)[i % 3], rot(w * 5 + i, w * 3 + i, i), x, y, (9.5, 6.4, 11)[i % 3], O, 1., .14); s |= m
        bits(False); e = np.hypot((X - cx) / 1.4, Y - cy); g = np.sin(np.arctan2(Y - cy, (X - cx) / 1.4) * 8 + t * .25); m = e < 7.5 + 2.6 * g * op; a[grow(m)] = 2; a[m] = 3 if op > .5 else 1; a[e < 4 + np.sin(t * .5)] = 0; a[e < 1.8] = 3 if op > .5 else 2; s |= e < 8
        if op < .5: bits(True)
        else: box = boxed(cx - 13, cy - 7, cx + 11, cy + 7)
    return s, box
def arena(p):
    a = dark(); w = 2 * np.pi / 200; a[:] = ramp(np.clip(.2 * np.clip(np.sin((X + p) * w * 6 + Y * .33), 0, 1) ** 6, 0, .3), X + p, Y, O)
    for i in range(7): c = (i * 200 / 7 - p) % 200 - 36; h = 13 + i * 5 % 14; m = (np.abs(X - c - (56 - Y) * .15 * (-1) ** i) < 4.5 * np.clip((Y - 50 + h) / 7, 0, 1)); lay(a, m, np.where(X - c - (56 - Y) * .15 * (-1) ** i < 0, .42, .16), p, 0, O)
    r = 51 + wave(X[0] + 2 * p, (1.4, 10, 0), (1, 24, 1)); m = Y > r; rimmed(a, m, np.clip(.95 - (Y - r) * .14, .1, 1), 2 * p, 0, O); motes(a, p, 26, 0); return a, m
def one(c, i):
    if c in 'ehi': import more4; return more4.one(c, i)
    box = NONE
    if c == 'a':
        a = backs(i); s = put(a, WA, 2 * i); s = floaters(a, i, [(x, y - 5, r * .5, k) for x, y, r, k in FREE[1:]], s); glints(a, i); say(a, i, 14, 76, 'MILE FOUR', TITLE, cold=True)
        if i > 330: say(a, i, 332, 80, 'UP: THE MIRROR', 'DOWN: THE GEODE', cold=True)
    elif c == 'u': a, s = lake(i)
    elif c == 'l': a = backs(500 + i, .8); s = put(a, WG, 2 * i); glints(a, i, 14)
    elif c == 'b':
        a, s = arena(i % 200 if i >= 80 else i + 120); q = i - 80
        if i > 100: k = smooth(20, 180, q); h, _ = boss(a, 0, True, tl=q, grown=max(.06, k)); s = s | h if q > 100 else s
        if 60 < i < 130 and i % 20 < 15: warning(a, 8, 1)
    elif c in '12': a, s = arena(i); h, box = boss(a, i, c == '1'); s = s | h
    else:
        a, _ = arena(i); s = nosol(); cx, cy, _w = pose(0); k = i / 60.
        for j in range(16): an = j * 2.399; d = 8 + 46 * k * (1 + j % 3 * .4); turned(a, (HEX, SPIKE, ICO)[j % 3], rot(i * .09 + j, i * .07, j), cx + d * np.cos(an), cy + d * .6 * np.sin(an) + 10 * k * k, 6 * max(.12, 1 - k * .3), O) if k < 2.4 else None
        bursts(a, cx, cy, i, 7, 30, 3, 26); say(a, i, 96, 52, 'IT RINGS FOR A LONG TIME', cold=True); fade(a, smooth(146, 159, i), i)
    if c in ('a', 'u', 'l'): joint(a, i, 420 if c == 'a' else 320)
    if c == 'b': joint(a, i, 280, last=False)
    return a.astype(np.uint8), s, css, box
