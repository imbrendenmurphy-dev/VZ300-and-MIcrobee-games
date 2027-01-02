"""The coast (0.16): night sky and moon, a sea that mirrors what stands over it, the lighthouse and its beam, the harbour town on its hill.
Painted in light, not in dots: T is how bright it is, 0 to 1 and more; `dots` turns it into the screen's three colours at the end.  Used by cine.py, intro.py, story.py.
py tools/coast.py -> build/coast.png"""
from scene import *
def light(): return np.zeros((H, W), np.float32)
def dots(T, ox=0, oy=0): return ramp(np.clip(T, 0, 1), X + int(ox), Y + int(oy)).astype(np.uint8)
def over(T, m, tone, rim=True):
    """something solid before what is there already, with a dark edge"""
    if rim: T[grow(m) & ~m] = 0
    T[m] = np.broadcast_to(tone, T.shape)[m]
STARS = [(int(a * 128), b * 46, c) for a, b, c in np.random.default_rng(3).random((70, 3))]
MOON = [None, None]                                                                         # the picture with a moon in it, and where: a beam leaves it alone
def sky(T, i, hz, mx=92, my=None, r=10., cloud=1., dawn=0.):
    """to the horizon hz.  The clouds are behind the moon and lit by it, never in front"""
    my = hz - 25 if my is None else my; s = Y < hz; h = np.clip(hz - Y, 0, 99); e = np.hypot((X - mx) / 1.5, Y - my) - r
    if dawn > 0:                                                                           # the sun instead
        d = np.hypot((X - mx) / 1.5, Y - hz - 9 + 22 * dawn); an = np.arctan2(Y - hz - 9 + 22 * dawn, (X - mx) / 1.5); ray = np.clip(np.sin(an * 15 + i * .02), 0, 1) ** 2; c = smooth(.47, .66, fbm(X / 24 + i * .012, h / 5.)); t = dawn * (.50 * np.exp(-np.clip(d - 9, 0, 99) / 22) + .55 * ray * np.exp(-d / 38) * (d > 12) + .22 * np.exp(-h / 9)) + .12 * c * dawn; t = np.where(d < 9.5, 1.2, t); T[s] = t[s]; return
    near = np.exp(-np.clip(e, 0, 99) / 9); c = smooth(.46, .70, fbm(X / 27 + i * .011 + 7, h / 5.5 + 3)) * cloud; T[s] = (.26 * np.exp(-h / 7) + .22 * near + c * (.10 + .34 * near ** .7))[s]
    for k, (x, y, q) in enumerate(STARS):
        yy = int(hz - 2 - y)
        if 0 <= yy < H and T[yy, x] < .12 and (i + k * 11) % 70 > 4: T[yy, x] = 1 if q > .7 else .5
    MOON[:] = T, None
    if r > 0:
        m = s & (e < 0); MOON[1] = grow(grow(m)) & s; u, v = (X - mx) / 1.5 / r, (Y - my) / r; sea_ = fbm(u * 2.1 + 11, v * 2.1 + 5); t = 1.04 - .34 * smooth(.47, .66, sea_) - .42 * np.clip(.8 * u + .6 * v, 0, 1) ** 1.5; T[grow(m) & ~m & s] = .12; T[m] = np.maximum(t, .5)[m]
def sea(T, i, hz, calm=1., sp=1.):
    """from hz down: what stands over it upside down, drawn out and broken by the waves; nearer, the waves are longer"""
    d = Y - hz; w = d >= 0; z = 1 + d * .16; ph = 20 * np.log1p(np.maximum(d, 0) * .55); q = np.sin(ph - i * .13 * sp + 1.6 * np.sin(X / (7 * z) + i * .03)) + .6 * np.sin(ph * 1.7 + X / (4.5 * z) + i * .09 * sp); x = np.clip(X + q * (.5 + d * .17) * calm, 0, W - 1).astype(int); y = np.clip(hz - 1 - d * .72 - .5 * q, 0, H - 1).astype(int); up = T[y, x]
    t = up * np.clip(.82 - d * .011, .25, 1) * (.72 + .28 * q) + .11 + .055 * q + .05 * np.exp(-d / 3.); T[w] = np.clip(t, 0, 1.2)[w]; T[(d >= 0) & (d < 1)] = .5; return w
def beam(T, i, x, y, an, k=1., hz=99, size=1.):
    """the light goes round: an, its angle, 0 is towards us.  Two beams, back to back, seen because the air is damp"""
    fog = .62 + .6 * fbm(X / 11 - i * .03, Y / 7 + 9); mo = MOON[1] if MOON[0] is T else None; was = None if mo is None else T[mo].copy()
    for a, b in ((an, 1.), (an + np.pi, .8)):
        sx, cz = np.sin(a), np.cos(a); al = (X - x) * np.sign(sx); L = 170 * abs(sx) + 1; w = (1.1 + np.maximum(al, 0) * (.045 + .22 * max(0, cz) ** 2)) * size; pr = np.exp(-((Y - y - al * .03) / w) ** 2 * 1.3); t = (al > 0) * np.clip(1.08 - al / L, 0, 1) * pr * fog * b * (.72 + .5 * max(0, cz)); m = Y < hz; T[m] = np.maximum(T, T * .55 + t * k)[m]
    g = max(0., np.cos(an)) ** 22 * k
    if g > .02: e = np.hypot((X - x) / 1.5, Y - y); dx, dy = np.abs(X - x) / 1.5, np.abs(Y - y); T += g * (1.5 * np.exp(-e / (5.5 * size)) + .95 * np.exp(-dy / 1.1 - dx / 30) + .6 * np.exp(-dx / 1. - dy / 13) + .30 * np.exp(-np.abs(dx - dy) / 1.1 - e / 11))
    if mo is not None: T[mo] = was
def rocks(T, i, x, hz, w, h, seed=7):
    """a skerry, lit from the right, the sea white round its foot"""
    u = (X - x) / w; top = hz - h * np.clip(1 - np.abs(u) ** 1.7, 0, 1) * (.72 + .6 * (fbm(X / 5.5 + seed, seed) - .3)); m = (Y > top) & (Y < hz + 1) & (np.abs(u) < 1); n = fbm(X / 4 + seed, Y / 2.2 + seed); gx = fbm(X / 4 + seed + .35, Y / 2.2 + seed - .3) - n; over(T, m, np.clip(.30 + 3.2 * gx + .5 * ((Y - top) < 1.3), .03, .95)); f = (np.abs(Y - hz - .6 * np.sin(X / 3 + i * .12)) < 1.) & (np.abs(u) < 1.12); T[f] = np.where(fbm(X / 3 + i * .05, seed) > .42, 1, .5)[f]; return m
def lighthouse(T, i, x, base, h, lit=1., an=0., moon=1, bands=True, hut=None):
    """h rows high from its foot to its gallery.  -> where its lamp is"""
    top = base - h; f = np.clip((Y - top) / h, 0, 1); hw = h * (.088 + .06 * f ** 1.6) * 1.5; u = (X - x) / hw; m = (np.abs(u) < 1) & (Y >= top) & (Y < base + .5); t = np.clip(.72 + .42 * u * moon - .30 * u * u, .1, 1)
    if bands: t = np.where((f * (5 if h > 24 else 3) + .03 * u * u).astype(int) % 2 == 1, t * .5, t)
    if h > 24 if hut is None else hut:
        hm = (X > x + hw.max() * .6) & (X < x + hw.max() * .6 + h * .55) & (Y > base - h * .17) & (Y < base + .5); rf = (np.abs(X - x - hw.max() * .6 - h * .27) < (Y - base + h * .34) * 2.1) & (Y > base - h * .32) & (Y <= base - h * .17); over(T, hm, .22); over(T, rf, .6); wn = (np.abs(X - x - hw.max() * .6 - h * .3) < 1.1) & (np.abs(Y - base + h * .085) < .8); T[wn] = 1 if lit > .2 else 0
    over(T, m, t)
    for q in (.27, .52, .77): k = (np.abs(X - x + .1 * h * .3) < max(.6, h * .018)) & (np.abs(Y - top - q * h) < max(.6, h * .035)); T[k] = 0
    gw = h * .165 * 1.5; rl = max(1., h * .05); g = (np.abs(X - x) < gw) & (Y >= top - rl * .6) & (Y < top + rl * .6); over(T, g, np.where(Y < top, 1, .45)); rr = (np.abs(X - x) < gw) & (np.abs(Y - top + rl * 2.1) < .5); T[rr] = .8
    if h > 20: post = (np.abs(X - x) < gw) & (Y > top - rl * 2.1) & (Y < top) & ((X - x).astype(int) % 3 == 0); T[post] = .7
    lw, lh = h * .085 * 1.5, h * .17; ly = top - lh * .62; gl = (np.abs(X - x) < lw) & (Y > top - lh * 1.15) & (Y < top - rl * .5); over(T, gl, .34 + lit * (.55 + .5 * abs(np.cos(an)))); 
    if h > 20: T[gl & (np.abs(np.abs(X - x) - lw * .45) < .5)] = 0
    dm = (Y <= top - lh * 1.15) & (np.hypot((X - x) / 1.5, (Y - top + lh * 1.15) * .9) < lw / 1.5 * 1.25); over(T, dm, np.clip(.65 + .3 * (X - x) / lw * moon, .2, 1)); T[(np.abs(X - x) < .6) & (Y < top - lh * 1.15 - lw * .7) & (Y > top - lh * 1.15 - lw * .7 - max(1.5, h * .07))] = .9; return x, ly
def headland(T, x0, x1, hz, h, seed=2, tone=.16):
    """land far off"""
    u = (X - x0) / (x1 - x0); top = hz - h * np.clip(np.sin(np.pi * np.clip(u, 0, 1)), 0, 1) ** .6 * (.6 + .7 * fbm(X / 13 + seed, seed)); m = (Y > top) & (Y < hz) & (u > 0) & (u < 1); T[m] = (tone + .22 * ((Y - top) < 1.1) + .22 * (fbm(X / 6 + seed, Y / 3) - .5))[m]; return m
# ---------------------------------------------------------------- the town: house by house, from the top of the hill to the quay.  x, its foot over the quay, width, height, roof, how far off
def _town():
    r = np.random.default_rng(12); L = []
    for row, (foot, n, x0, x1, dim) in enumerate(((21, 9, 20, 88, .6), (11, 11, 5, 102, .85), (0, 12, 0, 106, 1.))):
        x = x0
        while x < x1: w = int(r.integers(7, 13)); h = int(r.integers(5, 8)) + (2 if row == 2 else 0); L.append((x, foot + int(2.5 * np.sin(x / 15.)) * (row < 2), w, h, int(r.integers(0, 3)), dim)); x += w + int(r.integers(0, 3)) * (row < 2)
    return L
TOWN = _town(); SPIRE = (57, 20, 6, 6)
def _lamps():
    L = []; front = np.full(200, -99)
    for n, (x, f, w, h, k, dim) in enumerate(TOWN):
        for a in range(x + 2, x + w - 2, 3):
            for b in range(f + 2, f + h - 1, 4):
                hid = any(x2 - 1 <= a + 1 and a <= x2 + w2 and b <= f2 + h2 + 2 for x2, f2, w2, h2, _, d2 in TOWN if d2 > dim)
                if not hid and (a * 7 + b * 5 + n) % 6 > 0: L.append((a, b))
    return sorted(L, key=lambda q: (q[0] * 37 + q[1] * 61) % 101)
LAMPS = _lamps()
def town(T, i, hz, share=1., dx=0, on=None, day=0., smoke=True):
    """on(k): is lamp k lit; else the first share of them are"""
    hill = (Y > hz - 4 - 24 * np.clip(np.sin(np.pi * np.clip((X - dx + 8) / 128, 0, 1)), 0, 1) ** .7) & (Y < hz); T[hill] = .10 + .3 * day
    def house(x, f, w, h, k, dim):
        x = x + dx; y1 = hz - 1 - f; y0 = y1 - h; rh = 4 if k else 3; m = (X >= x) & (X < x + w) & (Y > y0) & (Y <= y1); c = x + (w - 1) / 2
        if k == 0: rf = (np.abs(X - c) <= (Y - y0 + rh) * (w / 2) / rh) & (Y <= y0) & (Y > y0 - rh); rt = np.where(X > c, .85, .34)
        elif k == 1: rf = (X >= x - 1 + (y0 - Y) * .7) & (X <= x + w - (y0 - Y) * .7) & (Y <= y0) & (Y > y0 - rh); rt = np.where((Y + X.astype(int) // 2) % 2 < 1, .62, .4)
        else: rf = (X >= x) & (X < x + w) & (Y <= y0) & (Y > y0 - rh) & (np.abs(X - c) < w / 2 - np.floor((y0 - Y) / 1.5) * 1.5); rt = np.full((H, W), .5)
        over(T, m | rf, np.where(rf, rt * (.55 + .45 * dim), np.where(X > x + w - 3, .30, .07) * dim + .35 * day)); ch = (X == int(x + w * .7)) & (Y <= y0 - 1) & (Y > y0 - rh - 2); T[ch] = .8 * dim
    for n, q in enumerate(TOWN):
        house(*q)
        if n == 8: x, f, w, h = SPIRE; house(x, f, w, h, 1, .8); c = x + dx + 3; T[(np.abs(X - c) <= (Y - (hz - 1 - f - h - 10)) * .3) & (Y <= hz - 1 - f - h) & (Y > hz - 1 - f - h - 10)] = .75; T[(np.abs(X - c) < .6) & (Y > hz - f - h - 13) & (Y < hz - f - h - 9)] = .9
    for k, (x, b) in enumerate(LAMPS):
        y = int(hz - 1 - b); x = int(x + dx)
        if 0 <= x < W - 1 and 1 <= y < H: T[y - 1:y + 1, x:x + 2] = (1.3 if on(k) else 0) if on else (1.3 if k < share * len(LAMPS) else 0)
    q = (X - dx < 109) & (Y >= hz - 1.5) & (Y < hz); T[q] = np.where(X.astype(int) % 7 == 0, 0, .6)[q]
    for x0, s, k in ((24, 1, 0), (47, -1, 2), (78, 1, 4)):                                  # boats at the quay
        b = .6 * np.sin(i * .08 + k); x = x0 + dx; m = (np.abs(X - x) < 7 - (Y - hz + 2) * .9) & (Y > hz - 2.2 + b) & (Y < hz + 1.2 + b); over(T, m, np.where(Y < hz - 1 + b, .95, .3)); T[(np.abs(X - x - s) < .6) & (Y < hz - 2 + b) & (Y > hz - 13 + b)] = .8; T[(np.abs((X - x - s) * s - (Y - hz + 13 - b) * .55) < .5) & (Y < hz - 2 + b) & (Y > hz - 13 + b)] = .5
def rock(up, seed=0., out=0.):
    """the walls of the deep, both sides, going by: how they stand out, and where they are"""
    y = Y + up; e0 = 20 - out + 15 * (fbm(y / 15 + seed, 3) - .5) * 2 + 5 * (fbm(y / 4.5 + seed, 9) - .5); e1 = 20 - out + 15 * (fbm(y / 15 + seed + 40, 3) - .5) * 2 + 5 * (fbm(y / 4.5 + seed + 40, 9) - .5); m = (X < e0) | (X > W - 1 - e1); g = lambda a, b: fbm(a / 7 + seed, b / 4.2 + seed, 4); return m, np.clip(.45 + 4.2 * (g(X, y) - g(X + 1.3, y + .9)) + .25 * (np.minimum(np.abs(X - e0), np.abs(W - 1 - X - e1)) < 1.5), 0, 1)
def deep(T, i, x, y, r, up=0., k=1., out=0.):
    """underwater, with one light in it at (x, y): it shows the walls"""
    m, t = rock(up, 0., out); e = np.hypot((X - x) / 1.5, Y - y); g = k * np.exp(-e / r); T[:] = np.where(m, t * np.clip(2.1 * g, 0, 1), np.clip(.72 * g ** 2, 0, .9))
def orb(T, x, y, r, i=0):
    e = np.hypot((X - x) / 1.5, Y - y); T += np.clip(1.15 - e / r, 0, 1) ** 1.5 * .7 + 1.2 * (e < r * .2); an = np.arctan2(Y - y, X - x); T += .16 * np.clip(np.sin(an * 9 + i * .04), 0, 1) ** 4 * np.exp(-e / r) * np.clip((e - r * .5) / r, 0, 1)
def cone(T, x, y, k=1., up=.03, wide=.27, far=75.):
    """our lamp, shining ahead"""
    al = X - x; w = 1.5 + np.maximum(al, 0) * wide; e = np.hypot(al / 1.5, Y - y); T += k * (al > 0) * np.exp(-((Y - y - al * up) / w) ** 4) * np.clip(1 - al / far, 0, 1) * .62 + k * (1.3 * (e < 2.2) + .6 * np.exp(-e / 4.))
def lens(T, i, an, k):
    """in the lantern room, before the great lens: it turns, and its light with it.  k: how bright it burns"""
    T[:] = .05; [T.__setitem__((int(y), x), .5) for x, y, q in STARS]; beam(T, i, 64, 27, an, k, 99, 7.); T *= 1.
    for x in range(-8, 140, 24):                                                           # the glazing behind
        for m in (np.abs(X - x) < .9, np.abs(X - x - (Y - 28) * .43) < .5, np.abs(X - x - 24 + (Y - 28) * .43) < .5): T[m] = .34 + .3 * k * np.exp(-np.abs(X[m] - 64) / 30)
    b = (np.abs(X - 64) < 27 - .012 * (Y - 27) ** 2) & (np.abs(Y - 27) < 23); u = (X - 64) / 27.; over(T, b, np.clip(.16 + .16 * np.sqrt(np.clip(1 - u * u, 0, 1)) + .18 * (np.sin(Y * 1.55) > .2) + k * .15, 0, 1))
    for q in range(6):                                                                     # its bull's-eyes, rings of glass round each
        a = an + q * np.pi / 3; c = np.cos(a)
        if c < .12: continue
        cx = 64 + 25 * np.sin(a); e = np.hypot((X - cx) / (13.5 * c), (Y - 27) / 13.); m = b & (e < 1); T[m] = np.clip(.30 + .24 * np.sin(e * 17) + .22 * c + k * (1.25 * np.exp(-e * (3.4 - 1.5 * c)) * c + .25 * c), .02, 1.3)[m]; r = b & (np.abs(e - 1.06) < .07); T[r] = .05; sp = m & (np.hypot((X - cx + 5 * c) / 1.5, Y - 21) < 1.5); T[sp] = 1
    for y0, y1, w in ((0, 4, 34), (50, 56, 40)): m = (Y >= y0) & (Y < y1) & (np.abs(X - 64) < w); over(T, m, np.clip(.62 - ((X - 64) / w) ** 2 * .5 + .3 * (np.abs(X - 64) % 8 < 1), .1, 1))
    tooth = (Y >= 48) & (Y < 50) & (np.abs(X - 64) < 38) & (((X + 38 * an) % 6) < 3); T[tooth] = .9
    g = max([max(0., np.cos(an + q * np.pi / 3)) ** 60 for q in range(6)]) * k; e = np.hypot((X - 64) / 1.5, Y - 27); T += g * (.8 * np.exp(-e / 9) + .5 * np.exp(-np.abs(Y - 27) / 1.5 - np.abs(X - 64) / 50))
def ship(T, i, hz, x=38):
    """the boat that lowers the boat.  -> the tip of its crane"""
    dy = 1.0 * np.sin(i * .07); u = X - x; deck = hz - 6.5 - .0042 * u * u * (1 + .6 * (u > 0)) + dy; rake = (Y - hz) * .5; hull = (Y > deck) & (Y < hz + 1.5) & (u > -33 - rake * .5) & (u < 35 - rake * 1.5); t = np.clip(.62 - .035 * (Y - deck) + .45 * ((Y - deck) < 1.4) - .22 * (np.abs(Y - deck - 4) < .5), .05, 1); over(T, hull, t); T[hull & (np.abs(Y - deck - 2.6) < .6) & (X.astype(int) % 7 == 3)] = 1
    for x0, x1, h0, h1, v in ((-27, -5, 0, 7, .5), (-25, -11, 7, 12, .7)):                 # the house, the bridge on it
        m = (u > x0) & (u < x1) & (Y > hz - 6 + dy - h1 - 1) & (Y <= hz - 6 + dy - h0); over(T, m, np.where(Y < hz - 5 + dy - h1, 1, v - .012 * (x1 - u) * 1.5)); T[m & (np.abs(Y - hz + 6 - dy + (h0 + h1) / 2 + .5) < 1.1) & (u.astype(int) % 4 < 2)] = 1.1 if h0 else 0
    f = (u > -22) & (u < -15) & (Y > hz - 27 + dy) & (Y <= hz - 19 + dy); over(T, f, np.where(np.abs(Y - hz + 24 - dy) < 1.2, .05, .62 - (u + 18) * .07)); sm = np.hypot((X - x + 18 + (hz - 27 - Y) * 1.3 + 3 * np.sin(Y / 3 + i * .1)) / 1.5, 0 * Y) < 1.5 + (hz - 27 - Y) * .22; sm &= Y < hz - 27 + dy; T[sm] = np.maximum(T, .34 * (fbm(X / 4 + i * .05, Y / 3 + i * .12) > .45))[sm]
    for xx, h in ((-8, 30), (12, 22)): T[(np.abs(u - xx) < .7) & (Y > hz - h + dy) & (Y < hz - 6 + dy)] = .75
    q = np.clip((u - 12) / 32., 0, 1); jib = np.abs(Y - (hz - 8 + dy - 17 * q)) < 1.1; T[jib & (u > 12) & (u < 44)] = np.where(X.astype(int) % 3 == 0, .4, 1.)[jib & (u > 12) & (u < 44)]; st = np.abs(Y - (hz - 27 + dy + 2.5 * np.clip((u - 12) / 32, 0, 1))) < .5; T[st & (u > 12) & (u < 44)] = .5; return x + 44, hz - 25 + dy
def plunge(a, i, t):
    """under the water, in a cloud of air: t pictures after it closes over us"""
    u = t / 20.; foam = Y > 56 - 80 * u + 7 * (fbm(X / 6, i * .3) - .5) * 2; d = np.clip(.95 - (Y - (56 - 80 * u)) / 52, .3, 1) * (fbm(X / 5, Y / 4 - i * .5) + .4); a[foam] = ramp(np.clip(np.maximum(d, .6), 0, 1), X, Y)[foam]
    for k in range(30):
        x, y, r = 64 + ((k * 47) % 128 - 64) * (1 + (t - 10) * .012), 78 - (t - 10) * (2.6 + k % 5 * .7) + (k * 29) % 60 - 20, 2 + (k * 7) % 6; e = np.hypot((X - x) / 1.35, Y - y) + .5 * np.sin(np.arctan2(Y - y, X - x) * 3 + i * .5); m = foam & (e < r); a[m] = np.where(e > r - 1.2, 1, np.where(np.hypot((X - x) / 1.35 + r * .4, Y - y + r * .4) < r * .2, 1, 2))[m]
def under(T, i, k, y0=0.):
    """not far down: shafts of light, the surface over us.  k: how much of it is left"""
    sh = np.clip(np.sin((X + (Y - y0) * .8) / 10.5 + i * .02) + .7 * np.sin((X + (Y - y0) * .8) / 4.7 - i * .033) - .25, 0, 1); d = np.maximum(Y - y0, 0); T[:] = k * np.clip(.50 * np.exp(-d / 26) + .42 * sh * np.exp(-d / 30), 0, 1); s = np.abs(Y - y0 - 1.5 * np.sin(X / 9 + i * .09) - np.sin(X / 4 - i * .13)) < 1.2; T[s] = np.maximum(T, 1.1 * k)[s]
def sparks(a, x, y, t, r, n=26):
    """a rocket over the harbour"""
    if 0 <= t < 30:
        for k in range(n):
            an = k * 2.39996; v = r * (.45 + .55 * ((k * 37) % 10) / 10) * (1 - np.exp(-t / 7.))
            for b in range(2): xx, yy = x + np.cos(an) * v * 1.5 * (1 - b * .12), y + np.sin(an) * v * (1 - b * .12) + .012 * t * t; (t < 20 or (k + int(t)) % 3) and 0 <= xx < W and 0 <= yy < H and a.__setitem__((int(yy), int(xx)), 1 - b)
if __name__ == '__main__':
    fr = []
    for i, an in ((0, 1.2), (20, .5), (40, .0)): T = light(); sky(T, i, 44, 24, 13, 9); beam(T, i, 84, 7, an, 1, 44); rocks(T, i, 88, 44, 34, 8); lighthouse(T, i, 84, 39, 28, 1, an, -1); sea(T, i, 44); fr.append(dots(T))
    for i, sh in ((0, 1), (30, .5), (60, 0)): T = light(); sky(T, i, 37, 104, 9, 7); town(T, i, 37, sh); sea(T, i, 37); fr.append(dots(T))
    T = light(); sky(T, 0, 37, dawn=.8); town(T, 0, 37, 1, day=.5); sea(T, 0, 37); fr.append(dots(T)); T = light(); deep(T, 0, 64, 26, 26); orb(T, 64, 26, 9); fr.append(dots(T)); T = light(); sky(T, 0, 30, 100, 10, 0); headland(T, -30, 90, 30, 12); sea(T, 0, 30); fr.append(dots(T)); png(fr, [0] * len(fr), 'build/coast.png', 3, 2)
