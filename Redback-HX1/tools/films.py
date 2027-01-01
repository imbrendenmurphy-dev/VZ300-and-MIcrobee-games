"""The films, the briefings and the map one chooses from.  A picture is one unit of 2K: 56 rows, a row that says how long (pictures, 25 a second), what sound (sfx number) and flags (1 new words below, 2 wait for fire), and 7 rows for the words.
py tools/films.py   -> build/films.png, a sheet of them"""
import numpy as np, sys
from PIL import Image, ImageDraw
import craft, game
from craft import T, Model, rot
from world import G, Y, B, R, RGB
W, H = 128, 56; BAY = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16; BT = np.tile(BAY, (14, 32)); yy, xx = np.mgrid[0:H, 0:W]
GLY = {}
def pack(a): a = a.reshape(a.shape[0], -1, 4).astype(np.uint8); return (a[..., 0] << 6 | a[..., 1] << 4 | a[..., 2] << 2 | a[..., 3])
def words(t):
    assert len(t) <= 32, (t, len(t)); t = t.center(32)[:32]; o = np.full((7, 32), 0xAA, np.uint8)
    for i, c in enumerate(t): o[1:6, i] = GLY[c]
    return o
def unit(im, dur=2, snd=0, text=None, wait=0):
    assert im.shape == (H, W) and im.max() < 4, (im.shape, im.max()); u = np.zeros((64, 32), np.uint8); u[:56] = pack(im); u[56, :3] = dur, snd, (text is not None) | 2 * wait
    if text is not None: u[57:] = words(text)
    return u.tobytes()
def ramp(v, cols): v = np.clip(v, 0, .9999) * (len(cols) - 1); i = v.astype(int); return np.array(cols)[i + (v - i > BT[:v.shape[0], :v.shape[1]])]
def put(im, a, x, y):
    """drawing a, its middle at x, y"""
    h, w = a.shape; x0, y0 = int(x - w // 2), int(y - h // 2); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 > X0 and Y1 > Y0: c = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; im[Y0:Y1, X0:X1] = np.where(c == T, im[Y0:Y1, X0:X1], c)
def shade(im, a, x, y): b = np.where(a != T, B, T); h, w = a.shape; u, v = np.mgrid[0:h, 0:w]; b[(u + v) % 2 == 0] = T; put(im, b, x, y)


# ---------------------------------------------------------------- things seen close: lit in three tones
def close(m, w, h, yaw, pitch=0, roll=0, elev=20, k=1., cols=None):
    """model m from the side: yaw in 32nds (8: nose to the right), the eye elev degrees up"""
    M = rot(yaw, pitch, roll); p = np.concatenate(m.p) @ M * k; n = np.concatenate(m.n) @ M; c = np.concatenate(m.c).astype(int); e = np.radians(elev); S = 4
    X = ((p[:, 0] / 2 + w / 2) * S).astype(int); V = (((p[:, 1] * np.sin(e) - p[:, 2] * np.cos(e)) / 3 + h / 2) * S).astype(int); D = p[:, 1] * np.cos(e) + p[:, 2] * np.sin(e); ok = (X >= 0) & (X < w * S) & (V >= 0) & (V < h * S); o = np.argsort(D[ok], kind='stable')
    lit = n @ np.array([-.5, .35, .79]); ci = np.full((h * S, w * S), T); li = np.zeros((h * S, w * S)); ci[V[ok][o], X[ok][o]] = (c % 10)[ok][o] if False else c[ok][o]; li[V[ok][o], X[ok][o]] = lit[ok][o]
    cnt = np.stack([(ci == v).reshape(h, S, w, S).sum((1, 3)) for v in range(20)], -1); full = cnt.sum(-1) - cnt[..., T]; who = np.where(np.arange(20) == T, 0, cnt).argmax(-1); lm = np.where(ci != T, li, 0).reshape(h, S, w, S).sum((1, 3)) / np.maximum(full, 1); b = np.tile(BAY, (h // 4 + 1, w // 4 + 1))[:h, :w]; v = np.clip(lm * .5 + .5, 0, .999)
    def tone(cs): q = v * (len(cs) - 1); i = q.astype(int); return np.array(cs)[i + (q - i > b)]
    out = np.full((h, w), T)
    for col in range(20):
        mk = (who == col) & (full >= 6)
        if mk.any() and col != T: out[mk] = tone({B: [B, B, B, G], R: [B, R, R, R], Y: [B, Y, Y, Y], G: [B, G, G]}[col % 10])[mk]
    q = np.pad(out, 1, constant_values=T) != T; near = q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]; return np.where((out == T) & near, B, out)
def bigred():
    craft.DENSE = 3; m = Model(); D = B; m.ball((2, 0, -.4), (8.2, 3.5, 3.6), D); m.ball((7.6, 0, 1.4), (3.6, 2.6, 2.7), lambda p: np.where((np.abs(p[:, 0] - 7.6) < .35) | (p[:, 2] < .6), B, Y)); m.box((-15.5, -1.1, .4), (-4, 1.1, 2.6), lambda p: np.where(p[:, 0] < -5, R, B), .7)
    m.box((-16.8, -.5, 1), (-13.6, .5, 7.4), R); m.box((-15.4, -3.4, 1.4), (-13, 3.4, 2.), B); m.box((-4.5, -2.6, 2.2), (3, 2.6, 4.8), R); m.box((-.5, -.5, 4.8), (.5, .5, 6.6), B); m.box((-1, -7.4, -1.8), (2.4, 7.4, -1.2), B)
    for a, b in ((-8.4, -6.4), (6.4, 8.4)): m.box((-2, a, -2.8), (4.4, b, -.9), B)
    for e in (-1, 1): m.box((-4, e * 2.6 - .25, -5.4), (6, e * 2.6 + .25, -4.9), B); m.box((-2, e * 2.4 - .2, -5), (-1.5, e * 2.4 + .2, -3), B); m.box((3.5, e * 2.4 - .2, -5), (4, e * 2.4 + .2, -3), B)
    m.box((10, -.4, -3), (13, .4, -2.2), B); craft.DENSE = 1; return m
HELI = bigred(); CACHE = {}
def chopper(im, x, y, k=3.2, yaw=8, pitch=0, roll=0, f=0, elev=16):
    """our helicopter large, its blades turning"""
    key = (k, yaw, pitch, roll, elev); w, h = int(22 * k) // 2 * 2, int(12 * k) // 2 * 2
    if key not in CACHE: CACHE[key] = close(HELI, w, h, yaw, pitch, roll, elev, k)
    put(im, CACHE[key], x, y); M = rot(yaw, pitch, roll); hub = np.array([0, 0, 6.8]) @ M * k; e = np.radians(elev); hx, hy = x + hub[0] / 2, y + (hub[1] * np.sin(e) - hub[2] * np.cos(e)) / 3
    for j in range(2):
        a = f * 1.9 + j * np.pi / 2
        for r in np.linspace(-20, 20, 260):
            q = np.array([np.cos(a) * r, np.sin(a) * r, 0]) @ M * k; u, v = int(hx + q[0] / 2), int(round(hy + (q[1] * np.sin(e) - q[2] * np.cos(e)) / 3))
            if 0 <= u < W and 0 <= v < H and (j == 0 or u % 2): im[v, u] = B if j == 0 else Y
def drone(im, x, y, k=3., f=0):
    """one of theirs from the side, its nose to the left: a blind fat head, an eye slung under it, rockets"""
    pi = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(pi); q = k / 3.; P = lambda a, b: (x + a * q, y + b * q); big = q > .7; w = max(1, int(1.6 * q))
    d.polygon([P(4, -2), P(13, -13), P(18, -13), P(13, -1)], fill=B)                                                       # the far wing
    d.polygon([P(-27, -2), P(-24, -6), P(-16, -8), P(-6, -6), P(28, -3), P(30, 0), P(28, 2), P(-8, 4), P(-22, 4), P(-27, 1)], fill=R, outline=B); d.polygon([P(24, -2), P(33, -13), P(37, -13), P(31, 0)], fill=R, outline=B)
    if big: d.line([P(-23, -5), P(-15, -7), P(-6, -5), P(20, -3)], fill=Y); d.line([P(-13, 3), P(-13, -6)], fill=B); d.line([P(18, -2), P(18, 2)], fill=B)
    d.ellipse([*P(-22, 3), *P(-13, 9)], fill=B, outline=Y if big else B); d.ellipse([*P(-21, 5), *P(-17, 8)], fill=Y)
    d.polygon([P(-3, -1), P(10, -1), P(6, 14), P(-3, 14)], fill=Y, outline=B)                                                # the near wing
    if big:
        for a in (-9, 0): d.rectangle([*P(a, 12 + a * .3), *P(a + 14, 14.5 + a * .3)], fill=R, outline=B)
    a = (8, 5, 1, 5)[f % 4]; d.line([P(31, -a), P(31, a)], fill=B, width=w); im[:] = np.array(pi)
FORT = craft.fortmodel()
def fortress(im, x, y, k=1.6, yaw=26):
    key = ('f', k, yaw)
    if key not in CACHE: CACHE[key] = close(FORT, int(46 * k) // 2 * 2, int(26 * k) // 2 * 2, yaw, 0, 0, 22, k)
    put(im, CACHE[key], x, y)


# ---------------------------------------------------------------- places
def dusk(hz=38, sun=(92, 30, 15), water=1, t=0, s0=.15):
    """an evening: dark above, yellow at the edge of the land, a red sun in bands"""
    v = yy / hz; im = ramp(np.clip((v - s0) * 1.1 / (1 - s0) * .85, 0, 1), [B, B, Y, Y])
    if sun: sx, sy, r = sun; d = np.hypot((xx - sx) * 2, (yy - sy) * 3) / (2 * r); m = (d < 1) & (yy < hz); im[m] = R; im[m & (yy > sy) & ((yy - sy) % 4 == 3)] = Y
    if water:
        low = yy >= hz; wave = np.sin(xx * .5 + yy * 2.1 + t) + np.sin(xx * .23 - yy * 1.3 + t * .7); im[low] = B
        if sun: im[low & (np.abs(xx - sun[0]) < 6 + (yy - hz) * .9) & (wave > .1)] = R
        im[low & (wave > 1.45)] = Y
    return im
def ridge(im, base, amp, seed, col, t=0, edge=None):
    x = np.arange(W) + t; h = base - amp * (np.sin(x / 19 + seed) * .5 + np.sin(x / 7.3 + seed * 2) * .22 + np.sin(x / 41 + seed * 3) * .5 + .4); m = yy >= h[None]; im[m] = col
    if edge is not None: im[(yy >= h[None]) & (yy < h[None] + 1)] = edge
def skyline(im, hz, seed, t=0):
    r = np.random.default_rng(seed); x = -int(t)
    while x < W + 260:
        w, h = int(r.integers(7, 17)), int(r.integers(6, 27)); a, b = max(0, x), min(W, x + w)
        if b > a:
            im[max(0, hz - h):hz, a:b] = B; im[max(0, hz - h), a:b] = Y
            for v in range(hz - h + 3, hz - 1, 3):
                for u in range(a + 1, b - 1, 2):
                    if (u + int(t)) * 7 % 11 + v * 5 % 7 < 5: im[max(0, v), u] = Y
        x += w + int(r.integers(1, 6))
def crop(art, x, y): x, y = int(np.clip(x, 0, art.shape[1] - W)), int(np.clip(y, 0, art.shape[0] - H)); return art[y:y + H, x:x + W].copy()
MID = None; craft.size('mid'); ROT = [craft.rotor(k) for k in range(5)]
def flyover(art, top, pts, n, hd=None, foes=(), dur=2, things=None):
    """the game's own view, along pts"""
    global MID
    craft.size('mid'); MID = MID or craft.heli(); P = np.array(pts, float); t = np.linspace(0, len(P) - 1, n); i = np.minimum(t.astype(int), len(P) - 2); q = P[i] + (P[i + 1] - P[i]) * (t - i)[:, None]; o = []
    for f, (x, y) in enumerate(q):
        u, v = P[i[f] + 1] - P[i[f]]; h = int(round(np.arctan2(u / 2, -v) * 16 / np.pi)) % 32 if hd is None else hd; cx, cy = np.clip(x - 64, 0, art.shape[1] - W), np.clip(y - 34, 0, art.shape[0] - H); im = crop(art, cx, cy)
        for a, fx, fy in things or (): put(im, a, fx - cx, fy - cy)
        if (h, 'm') not in CACHE: CACHE[h, 'm'] = craft.pose(MID, h, -15, 0)
        z = int(top[int(np.clip(y, 0, art.shape[0] - 1)), int(np.clip(x, 0, art.shape[1] - 1))]); al = max(12, z + 5); a = CACHE[h, 'm']; shade(im, a, x - cx + 1 + (al - z) // 4, y - cy - z); put(im, a, x - cx, y - cy - al); put(im, ROT[f * 2 % 5], x - cx, y - cy - al - craft.ROTUP); o.append(im)
    return o
def burst(im, x, y, r, f, seed=1):
    """a big explosion, f 0 to 1"""
    g = np.random.default_rng(seed); s = (.25 + f) * r; d = np.full((H, W), 9.)
    for _ in range(16): a, q, z = g.random() * 6.28, g.random() ** .5 * .8, .3 + .35 * g.random(); d = np.minimum(d, np.hypot((xx - x) * 2 - np.cos(a) * q * s * 2, (yy - y) * 3 - np.sin(a) * q * s * 2 + f * 20) / (z * s * 2))
    k = d + f * .7; im[d < 1] = B; im[(d < 1) & (k < .95)] = R; im[(d < 1) & (k < .62)] = Y; im[(d < 1) & (f > .55) & ((xx + yy) % 2 == 0) & (k > 1.1)] = Y
SUBTITLE = 'HX-1'
LET = dict(I=[((5, 0), (5, 12))], G=[((10, 1), (3, 0)), ((3, 0), (0, 4)), ((0, 4), (0, 8)), ((0, 8), (3, 12)), ((3, 12), (10, 11)), ((10, 11), (10, 6)), ((10, 6), (6, 6))], U=[((0, 0), (0, 9)), ((0, 9), (3, 12)), ((3, 12), (7, 12)), ((7, 12), (10, 9)), ((10, 9), (10, 0))], R=[((0, 12), (0, 0)), ((0, 0), (8, 0)), ((8, 0), (9, 2)), ((9, 2), (9, 5)), ((9, 5), (0, 6)), ((4, 6), (10, 12))], E=[((9, 0), (0, 0)), ((0, 0), (0, 12)), ((0, 12), (9, 12)), ((0, 6), (7, 6))], D=[((0, 0), (0, 12)), ((0, 0), (6, 0)), ((6, 0), (10, 4)), ((10, 4), (10, 8)), ((10, 8), (6, 12)), ((6, 12), (0, 12))], B=[((0, 0), (0, 12)), ((0, 0), (8, 0)), ((8, 0), (9, 3)), ((9, 3), (7, 6)), ((0, 6), (8, 6)), ((8, 6), (10, 9)), ((10, 9), (9, 12)), ((9, 12), (0, 12))],
           A=[((0, 12), (5, 0)), ((5, 0), (10, 12)), ((2, 8), (8, 8))], C=[((10, 1), (3, 0)), ((3, 0), (0, 4)), ((0, 4), (0, 8)), ((0, 8), (3, 12)), ((3, 12), (10, 11))], K=[((0, 0), (0, 12)), ((9, 0), (0, 7)), ((3, 5), (10, 12))], W=[((0, 0), (3, 12)), ((3, 12), (6, 4)), ((6, 4), (9, 12)), ((9, 12), (12, 0))], S=[((10, 1), (2, 0)), ((2, 0), (0, 3)), ((0, 3), (1, 6)), ((1, 6), (9, 6)), ((9, 6), (10, 9)), ((10, 9), (8, 12)), ((8, 12), (0, 11))],
           P=[((0, 0), (0, 12)), ((0, 0), (8, 0)), ((8, 0), (10, 3)), ((10, 3), (8, 7)), ((8, 7), (0, 7))], O=[((3, 0), (7, 0)), ((7, 0), (10, 4)), ((10, 4), (10, 8)), ((10, 8), (7, 12)), ((7, 12), (3, 12)), ((3, 12), (0, 8)), ((0, 8), (0, 4)), ((0, 4), (3, 0))], N=[((0, 12), (0, 0)), ((0, 0), (10, 12)), ((10, 12), (10, 0))], T=[((0, 0), (10, 0)), ((5, 0), (5, 12))], H=[((0, 0), (0, 12)), ((10, 0), (10, 12)), ((0, 6), (10, 6))])
LET.update({'X': [((0, 0), (10, 12)), ((10, 0), (0, 12))], '-': [((1, 6), (8, 6))], '1': [((2, 3), (6, 0)), ((6, 0), (6, 12)), ((2, 12), (10, 12))]})
def logo(t, w, h, sx, sy, th, gap, lean=.2):
    """drawn letters -> how much of each dot they cover"""
    K = 6; im = Image.new('L', (w * K, h * K)); d = ImageDraw.Draw(im); wid = lambda c: (12 if c == 'W' else 10) * sx if c != ' ' else 6 * sx; tot = sum(wid(c) + gap for c in t) - gap; x = (w - tot - 12 * sy * lean) / 2; y = (h - 12 * sy) / 2
    for c in t:
        for (x0, y0), (x1, y1) in LET.get(c, []):
            p = [((x + a * sx + (12 - b) * sy * lean) * K, (y + b * sy) * K) for a, b in ((x0, y0), (x1, y1))]; d.line(p, fill=255, width=int(th * K * (1 if abs(y1 - y0) > 1 else .68)))
            for a, b in p: r = th * K * .36; d.ellipse([a - r, b - r, a + r, b + r], fill=255)
        x += wid(c) + gap
    return np.array(im).reshape(h, K, w, K).mean((1, 3)) / 255
def outline(im, m, dark=B):
    q = np.pad(m, 1); near = q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:] | q[:-2, :-2] | q[2:, 2:] | q[:-2, 2:] | q[2:, :-2]; im[near & ~m] = dark
def titled(im, two=True, glint=-99):
    m = np.zeros((H, W), bool); m[1:25] = logo('REDBACK', W, 24, 1.28, 1.45, 3.6, 4.4) > .5; outline(im, m); im[m] = R; im[m & (yy < 9)] = Y; im[m & (yy >= 9) & (yy < 12) & ((xx + yy) % 2 == 0)] = Y; im[m & (np.abs(xx + yy - glint) < 4)] = Y
    if two: n = np.zeros((H, W), bool); n[26:39] = logo(SUBTITLE, W, 13, 1.1, .8, 2.6, 4.5, .15) > .45; outline(im, n); im[n] = Y
    return im
def portrait(f=0, talk=0):
    """a pilot: helmet, dark visor with the sky in it, mask"""
    im = ramp(np.clip(.15 + .25 * np.sin(xx / 30) + yy / 120, 0, 1), [B, B, G]); pi = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(pi); d.polygon([(28, 56), (38, 46), (90, 46), (100, 56)], fill=G, outline=B); d.ellipse([40, 2, 88, 48], fill=Y, outline=B); d.pieslice([40, 2, 88, 48], 250, 290, fill=R); d.rectangle([38, 22, 44, 36], fill=B); d.rectangle([84, 22, 90, 36], fill=B)
    d.rounded_rectangle([45, 15, 83, 31], 6, fill=B, outline=Y); d.polygon([(50, 29), (58, 17), (64, 17), (56, 29)], fill=G); d.polygon([(61, 29), (69, 17), (71, 17), (63, 29)], fill=G); d.rounded_rectangle([54, 32 + talk, 74, 45 + talk], 4, fill=B, outline=G); [d.line([(58 + 4 * k, 36 + talk), (58 + 4 * k, 41 + talk)], fill=Y) for k in range(4)]; d.line([(74, 41 + talk), (92, 50)], fill=B, width=2)
    d.polygon([(61, 6), (67, 6), (62, 12), (66, 12)], fill=B); return np.array(pi).astype(int)
THUMBS = {}
def thumb(art, w, h):
    k = (id(art.base if art.base is not None else art), w, h)
    if k not in THUMBS: THUMBS[k] = thumb_(art, w, h)
    return THUMBS[k].copy()
def thumb_(art, w, h):
    H0, W0 = art.shape; ys = (np.arange(H0) * h // H0); xs = np.arange(W0) * w // W0; o = np.bincount(((ys[:, None] * w + xs[None]) * 4 + art).ravel(), minlength=h * w * 4).reshape(h, w, 4).astype(float)
    o /= o.sum(-1, keepdims=True); b = np.tile(BAY, (h // 4 + 1, w // 4 + 1))[:h, :w] * .5 + .25; cs = o.cumsum(-1); return np.where(o.max(-1) > .55, o.argmax(-1), (cs > b[..., None]).argmax(-1))


# ---------------------------------------------------------------- the films
class Reel(list):
    def hold(s, im, t, secs, snd=0): s.append(unit(im, int(secs * 25), snd, t))
    def run(s, ims, t=None, dur=2, snd=0):
        for k, im in enumerate(ims): s.append(unit(im, dur, snd if k == 0 else 0, t if k == 0 else None))
def dot(im, x, y): im[max(0, y - 2):min(42, y + 3), max(0, x - 2):x + 3] = B; im[max(0, y - 1):min(42, y + 2), max(0, x - 1):x + 2] = R
def mark(im, x, y, on, r=6):
    if on:
        for a in (-1, 1):
            for k in range(4):
                for p, q in ((x + a * r, y + a * k), (x + a * (r - k), y - r * 2 // 3), (x + a * (r - k), y + r * 2 // 3)):
                    if 0 <= p < W and 0 <= q < H: im[int(q), int(p)] = R
def briefing(wl, m, k, sprites):
    """the land from high up with what we want on it, blinking; then the first of it, close"""
    art, top = wl[m['world']]; r = Reel(); says = list(m['says'])
    if m.get('stage'):
        t = thumb(art[:, ::1].T[:, ::-1], W, 40); im = np.full((H, W), B); im[8:48] = t; im[7] = im[48] = Y; r.hold(im, '%d  %s' % (k + 1, m['name']), 2.5, 8); pts = [(112 + (m['ways'][j][0] - 112), m['ways'][j][1]) for j in range(3, 8)]
        r.run(flyover(art, top, pts, 50), says[0]); [r.run(flyover(art, top, [m['ways'][j] for j in range(8 + 5 * q, 13 + 5 * q)], 44), t) for q, t in enumerate(says[1:])]; return r
    w = 96 if art.shape[1] > 1500 else 78; base = np.full((H, W), B); base[:] = ramp(np.full((H, W), .12), [B, G]); t = thumb(art, w, 52); x0 = (W - w) // 2; base[2:54, x0:x0 + w] = t; base[1, x0 - 1:x0 + w + 1] = base[54, x0 - 1:x0 + w + 1] = Y; base[1:55, x0 - 1] = base[1:55, x0 + w] = Y
    n = len(m.get('targets', [])) + len(m.get('people', [])); spots = [(x0 + t_[1] * w // art.shape[1], 2 + t_[2] * 52 // art.shape[0]) for t_ in m['all_'][:n]]
    for j in range(8):
        im = base.copy(); [mark(im, x, y, j % 2) for x, y in spots]; r.append(unit(im, 9, 3 if j % 2 else 0, ('%d  %s' % (k + 1, m['name']) if j == 0 else says[0] if j == 4 else None)))
    im = base.copy(); [mark(im, x, y, 1) for x, y in spots]; r.append(unit(im, 30))
    for q, t in enumerate(says[1:]):
        name, x, y = m['all_'][min(q * 2, n - 1)][:3]; h = int(top[y, x]); kind = game.KINDS[name]; pic = sprites[kind[1]]; im = flyover(art, top, [(x - 90, y + 40), (x - 24, y + 12)], 40, things=[(pic, x, y - h - 2)] + [(sprites[game.KINDS[t_[0]][1]], t_[1], t_[2] - int(top[t_[2], t_[1]])) for t_ in m['all_'] if t_[0] != name and t_[0][0] != '+' and abs(t_[1] - x) < 140 and abs(t_[2] - y) < 70]); r.run(im, t); r.append(unit(im[-1], 28))
    return r
def make(wl, M, glyph, GL):
    for c in GL: GLY[c] = glyph(c)
    sp = craft.bank(); reels = {}
    import scan; r = Reel(); r.hold(scan.picture('open', 1100)[0][:H], 'PRESS FIRE', 10); reels['title'] = r      # for a card loader too slow for the real one
    for k, m in enumerate(M): b = briefing(wl, m, k, sp); reels['before%d' % k] = b
    # ---- the end
    r = Reel(); art, top = wl['w2']; x, y = 1220, 530
    for f in range(20): im = ramp(np.clip(1.1 - np.hypot((xx - 64) * 2, (yy - 28) * 3) / 130, 0, 1), [B, B, Y]); fortress(im, 64 + f % 2 * 2, 29); [burst(im, 64 + a, 30 + b, 16, (f - d) / 12, d) for a, b, d in ((-16, 0, 4), (18, 5, 8)) if 0 <= f - d < 12]; r.append(unit(im, 2, 7 if f in (4, 8) else 0, 'THE IRON GENERAL FALLS.' if f == 0 else None))
    for f in range(56): im = crop(art, x - 64 + (f % 3 - 1 if f < 40 else 0), y - 36); [burst(im, 64 + a, 30 + b, c, (f - d) / 26, d + 1) for a, b, c, d in ((-20, 4, 18, 3), (22, -6, 18, 10), (-4, -12, 20, 17), (0, 2, 44, 26)) if 0 <= f - d < 26]; r.append(unit(im, 2, 7 if f in (3, 10, 17, 26) else 0, 'AND THE FOUNDRY WITH HER.' if f == 0 else None))
    for f in range(30): r.append(unit(portrait(f, f // 3 % 2 if f < 22 else 0), 3, 3 if f == 0 else 0, 'JOB DONE. SEND THE OTHER HALF.' if f == 0 else None))
    for f in range(70): im = dusk(38, (80, 28, 16), 1, f * .5); u = f / 69; chopper(im, 50 + 34 * u, 24 - 6 * u + np.sin(f / 7), 2.4 - 1.9 * (int(u * 9) / 9), 8 if u < .3 else 4, -9, 0, f); r.append(unit(im, 2, 0, 'NOBODY SALUTES A HIRED GUN.' if f == 0 else 'BUT THE MONEY IS GOOD.' if f == 45 else None))
    im = dusk(38, (80, 28, 16)); e = np.zeros((H, W), bool); e[14:34] = logo('THE END', W, 20, 1., 1.1, 2.8, 4) > .5; outline(im, e); im[e] = Y; r.append(unit(im, 250, 8, ' ')); reels['after%d' % (len(M) - 1)] = r
    # ---- the map one chooses from: a picture for each (reached, chosen)
    menu = []; th = {n: thumb(wl[n][0], W, 42) if n[0] == 'w' else thumb(wl[n][0].T[:, ::-1], W, 30) for n in wl}; N = len(M)
    for reached in range(N):
        for ch in range(N):
            m = M[ch]; im = np.full((H, W), B)
            if m.get('stage'): im[6:36] = th[m['world']]; im[5] = im[36] = Y
            else:
                im[0:42] = th[m['world']]; a = wl[m['world']][0]; n = len(m.get('targets', [])) + len(m.get('people', [])); [dot(im, t[1] * W // a.shape[1], t[2] * 42 // a.shape[0]) for t in m['all_'][:n]]
            im[42] = Y; im[43:] = B
            for j in range(N):
                x = 5 + j * 11; c = R if j == ch else G if j < reached else Y if j == reached else B; y0 = 45 if j != ch else 44; im[49, x + 7:x + 11 if j < N - 1 else x + 7] = Y if j < reached else B
                im[y0:y0 + (9 if j != ch else 11), x:x + 8] = Y if c != Y else R if 0 else Y; im[y0 + 1:y0 + (8 if j != ch else 10), x + 1:x + 7] = c
                if M[j].get('stage'): im[48:51, x + 2:x + 6] = B if c != B else Y
            menu.append(unit(im, 2, 0, '%d  %s' % (ch + 1, m['name'])))
    return menu, reels
def sheet(reels, menu, out):
    u = lambda b: (lambda a: np.stack([a >> 6, a >> 4 & 3, a >> 2 & 3, a & 3], -1).reshape(64, 128))(np.frombuffer(b, np.uint8).reshape(64, 32)); pics = []
    for n, r in reels.items():
        last = None; k = list(range(0, len(r), max(1, len(r) // 11)))
        pics += [u(r[i]) for i in k]
    pics += [u(x) for x in menu[::13]]; c = 10; rows = -(-len(pics) // c); o = np.full((rows * 66, c * 130), 2); 
    for i, p in enumerate(pics): p = p.copy(); p[56] = B; o[i // c * 66:i // c * 66 + 64, i % c * 130:i % c * 130 + 128] = p
    Image.fromarray(RGB[o]).resize((c * 130, rows * 66 * 3 // 2), Image.NEAREST).save(out)
