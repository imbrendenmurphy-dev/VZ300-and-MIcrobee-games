"""The three ways it can end, drawn anew for 1.8: solid things with light on them (tools/ray.py), the castle, the great nave, her face.  25 pictures a second, 55 rows, the whole screen.
A film is a row of scenes: a function of the picture's number, how many pictures, what the panel says meanwhile [(from picture, words)].  The last scene of each is its last page: PAGE pictures
that go round for ever, so whatever moves in it must be back where it was.   py tools/endings.py [NAME[:scene] ...] -> build/end_NAME.png, a sheet to look at"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reels import *
np.seterr(all="ignore")
import ray as Y3, keep3d as K3, ilse3d as I3, nave3d as N3
from ray import V, View, rot, about, unit, quant, down, hash3, BAY
ROWS = 55; PAGE = 384; X5, Y5 = X[:ROWS], Y[:ROWS]; U = X5 + .5 - 64; T_ = (Y5 + .5 - 27.5) * 1.5         # U, T_: dots from the middle, the same measure both ways
def lay(p, a): p.v[:ROWS] = a; p.v[ROWS:] = a[-1:]; return p
def ease(a, b, t): return sm((t - a) / (b - a))
def dissolve(v, k, c=DK, seed=0): v[:ROWS][np.roll(RND, seed * 7, 1)[:ROWS] < k] = c
def dots(v, x, y, c, w=1, h=1):
    for a, b, q in zip(np.atleast_1d(x), np.atleast_1d(y), np.broadcast_to(c, np.size(x))):
        a, b = int(a), int(b)
        if 0 <= b < ROWS and 0 <= a < W: v[b:min(ROWS, b + h), a:a + w] = q
def disc(x, y, r): return (X5 + .5 - x) ** 2 + ((Y5 + .5 - y) * 1.5) ** 2 < r * r
class Flat:
    """a figure of flat pieces, measured in dots both ways from (x, y), k times as large; mirrored if k is negative.  Whatever is laid down gets a dark line round it if line is set"""
    def __init__(s, v, x, y, k=1., line=DK, turn=0.): s.v = v; s.k = abs(k); s.m = 1 if k > 0 else -1; q = (X5 + .5 - x) / s.k * s.m; w = -(Y5 + .5 - y) * 1.5 / s.k; c, n = math.cos(turn), math.sin(turn); s.x = q * c + w * n; s.y = -q * n + w * c; s.line = line; s.all = np.zeros(X5.shape, bool)
    def lay(s, m, c):
        if s.line is not None: g = grow(m) & ~m & s.all; s.v[:ROWS][g] = s.line
        s.v[:ROWS][m] = c if np.ndim(c) == 0 else c[m]; s.all |= m
    def rod(s, a, b, r0, r1, c):
        ex, ey = b[0] - a[0], b[1] - a[1]; h = np.clip(((s.x - a[0]) * ex + (s.y - a[1]) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1); s.lay((s.x - a[0] - h * ex) ** 2 + (s.y - a[1] - h * ey) ** 2 < (r0 + (r1 - r0) * h) ** 2, c)
    def poly(s, pts, c):
        m = np.zeros(X5.shape, bool); n = len(pts)
        for i in range(n):
            (a, b), (e, f) = pts[i], pts[(i + 1) % n]
            if b != f: m ^= ((b > s.y) != (f > s.y)) & (s.x < (e - a) * (s.y - b) / (f - b) + a)
        s.lay(m, c)
    def chain(s, pts, r0, r1, c):
        m = np.zeros(X5.shape, bool); n = len(pts) - 1
        for i in range(n):
            a, b = pts[i], pts[i + 1]; ex, ey = b[0] - a[0], b[1] - a[1]; h = np.clip(((s.x - a[0]) * ex + (s.y - a[1]) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1); m |= (s.x - a[0] - h * ex) ** 2 + (s.y - a[1] - h * ey) ** 2 < (r0 + (r1 - r0) * (i + h) / n) ** 2
        s.lay(m, c)
def rimlight(v, m, side=1, c=LT):
    """the edge of m that looks to the light"""
    q = np.roll(m, side, 1); v[:ROWS][m & ~np.roll(m, -side, 1)] = c
def shut_(v, t, n, a=5, b=6):
    """a cut that is not quite one"""
    if t < a: dissolve(v, 1 - (t + .5) / a)
    if b and t > n - b: dissolve(v, (t - n + b) / b, seed=1)
# ================================================================ IT IS PUT OUT
def in_her_eye(t):
    """110: so near that nothing else is there; and the flame in it"""
    p = Pic(); k = .86 + .62 * (t / 110.) ** 1.3; fl = .06 * math.sin(t * .7) + .04 * math.sin(t * 1.9); x = (U + 1.5 * math.sin(t * .04)) / k; y = -(T_ + 1) / k
    b = 1 - .9 * max(0, 1 - abs(t - 40) / 3.) if 36 < t < 44 else 1.; b *= 1 - .38 * ease(66, 104, t); xx = np.clip(x / 52, -1, 1); up = 23 * b * (1 - np.abs(xx + .12 * (1 - xx * xx)) ** 2.3) - 2 * (1 - b); dn = -16.5 * (.55 + .45 * b) * (1 - np.abs(xx - .15 * (1 - xx * xx)) ** 2.0); o = (y < up) & (y > dn) & (abs(x) < 52)
    L = .60 + .16 * np.cos(x * .035 + .5) - .0075 * np.abs(y - 6) + .1 * fl; crease = np.abs(y - (up + 6.5 + 2 * (1 - b))) < 1.5; L = np.where(crease & (abs(x) < 47), .08, L); L = np.where((y > up) & (y < up + 5.5), L + .10, L); br = (np.abs(y - (33 - .008 * (x + 8) ** 2)) < 4.2 - .03 * np.abs(x - 6)) & (abs(x) < 50); L = np.where(br, np.where(np.sin(x * 1.1 + y * 1.4) > .1, .02, .5), L); L = np.where((y < dn - 5) & (y > dn - 7.5) & (abs(x) < 34), .34, L)
    a = quant(L, np.ones(L.shape)); r = np.hypot(x - 1, y - 1.5 + 0 * b); th = np.arctan2(y - 1.5, x - 1); a[o] = np.where((np.abs(xx) > .72) & (BAY > .5), HOT, LT)[o]
    i = o & (r < 19); q = .50 + .30 * np.cos(th * 17 + np.sin(r * .5) * 1.2) * (r > 9.5) + .30 * ((r - 10) / 9) * (y < 2); q = np.where(r > 17, .0, q); a[i] = quant(q, np.zeros(q.shape))[i]; a[o & (r < 9.6)] = DK
    fx, fy = 1 + 10 * fl * 0, 1.; u = x - fx; w = y - fy; s = fl * 9 * np.clip((w + 2) / 10, 0, 1); f = o & (np.abs(u - s) < 3.5 * np.sqrt(np.clip((w + 3.5) / 3, 0, 1)) * np.clip(1 - (w - 1) / (7.5 + 9 * fl), 0, 1)) & (w > -3.5); a[f] = HOT; a[o & (np.abs(u - s) < 1.6 * np.clip(1 - w / 5, 0, 1)) & (w > -2.4)] = LT; a[o & (np.abs(u) < 1.4) & (w < -3) & (w > -8)] = LT
    g = o & (np.hypot(x + 9, y - 9) < 2.8); a[g] = LT; ln = (np.abs(y - up) < 1.6 + .9 * (1 - xx * xx)) & (abs(x) < 53); a[ln] = DK; a[(np.abs(y - dn) < .8) & (abs(x) < 50) & (y > dn - 1)] = DK
    for j in range(15):                                                                     # lashes
        c = -46 + j * 6.6; q = c / 52; y0 = 23 * b * (1 - abs(q + .12 * (1 - q * q)) ** 2.3) - 2 * (1 - b); l = 8 - abs(c) * .05; z = np.clip((y - y0) / l, 0, 1); a[(np.abs(x - c - (c * .13) * z ** 1.5) < 1.15 - .6 * z) & (y > y0) & (y < y0 + l)] = DK
    if t > 60:                                                                              # and a tear
        z = min(1., (t - 60) / 20); ty = -15.5 - max(0, t - 80) ** 1.7 * .075; tx = 13 + max(0, t - 80) * .06; q = np.hypot((x - tx) / 2.4, (y - ty) / (3.6 * z)) < 1; a[grow(q)] = DK; a[q] = LT
        if t > 80: a[(np.abs(x - tx) < .8) & (y < -15.5) & (y > ty) & (BAY > .4)] = LT
    lay(p, a); shut_(p.v, t, 110); return p
def blows(t):
    """105: she bends over it, and it is out"""
    p = Pic(); OUT_ = 62; lean = ease(0, 48, t); puff = ease(40, 52, t) - ease(66, 80, t); lit = t < OUT_; f_ = 1. if t < 48 else 1 - .55 * (t - 48) / 14 + .25 * math.sin(t * 2.3)
    v = View((.25, -.1, -4.3), (.25, -.12, 0), 1.35); M = rot(.10 + .20 * lean, -1.12, 0); I3.head(v, (-1.55 + .30 * lean, .42 - .10 * lean, 0), M, 1., look=(.3, -.8), lid=.72 - .3 * puff - .5 * ease(70, 95, t), jaw=.55 * puff, warm=1 if lit else 0, back=1.)
    cx = 1.62; cy = -.92; v.cone((cx, -4, -.35), .27, .27, 4 + cy, None, lambda q, P: (np.full(len(q), 1.05), np.zeros(len(q)), np.zeros(len(q)))); v.cone((cx, cy, -.35), .025, .02, .16, None, .05)
    if lit:
        b = 0 if t < 48 else (t - 48) / 14.; z = v.dot((cx, cy + .22, -.35)); s = v.f / z[2] * 64 * .46; a = (Y3.PX - z[0]) / s; w = (z[1] - Y3.PY) * 1.5 / s; a = a - b * 1.1 * np.clip(w, 0, 2) - (.1 * math.sin(t * .8)) * w * w; h = 1.45 * (1 - .45 * b); m = (w > -.2) & (w < h) & (np.abs(a) < .33 * np.sqrt(np.clip((w + .2) / .45, 0, 1)) * np.clip(1 - (w - .3) / (h - .3), 0, 1) ** .8); v.t[m] = 1; v.id[m] = 9999; v.a[m] = 0; v.h[m] = 1; v.e[m] = .5; i = m & (np.abs(a) < .15) & (w < .8 * h); v.e[i] = 1
        L = v.light(.05, [], [(V(cx - .15, cy + .5, -1.0), 2.3 * f_, 2.5)])
    else: L = v.light(.06, [((.25, .7, -.8), .62)], rim=.3) * min(1., .55 + (t - OUT_) / 60)
    a = v.seen(L, 1.); a = I3.eyes(v, a) if lit or t > 72 else a; lay(p, a)
    if not lit:
        k = t - OUT_; x0, y0, _ = v.dot((cx, cy + .16, -.35))
        for i in range(min(46, k * 2)): h = i * 1.0; y = y0 - h; xx = x0 + 1 + math.sin(i * .22 - t * .16) * (.4 + i * .11) + i * .10; w = 1 + i // 14; (i + t // 2) % 4 and dots(p.v, xx, y, LT if i < 16 else MD, w)
    shut_(p.v, t, 105, 5, 12); t == OUT_ and setattr(p, 'fx', 8); return p
def night(v, t, moon, on=1., amb=.05, sun=(-.8, .45, -.35), g=1.25, glow=.42, hot=0): L = v.light(amb, [(sun, g)]); q, h = K3.heaven(v, t, moon, glow=glow, hot=hot); return K3.dress(v, L + q, v.h + h)
def goes_dark(t):
    """135: window after window, from the ground up; the bell's tower last"""
    p = Pic(); a = -.62 + .95 * t / 135.; d = 13.2 + 2.6 * t / 135.; y = 1.7 + 3.8 * t / 135.; v = View((math.sin(a) * d, y, -math.cos(a) * d), (0, 6.0, 0), 1.05)
    def on(c, k): s = 14 + c[1] * 7.4 + 8 * hash3(k, 5); s = 112 if K3.BLOCKS[k][3] == 'keep' else s; return float(np.clip(1 - (t - s) / 12, 0, 1))
    K3.castle(v, on); K3.sea(v, t, moon=unit(V(-.15, .42, 1))); m = night(v, t, unit(V(-.15, .42, 1)), g=1.25 - .5 * ease(30, 120, t)); lay(p, m); shut_(p.v, t, 135); t in (20, 44, 66, 90, 118) and setattr(p, 'fx', 10); return p
FREED = [('organist', 0), ('lastwaltz', 2), ('cook', 0), ('gardener', 1), ('ossuary', 2), ('prompter', 0), ('drowned', 0), ('lord', 0)]; STEP = 26
def still(name, clip, k):
    d = np.load('build/%s.npz' % name); o = d[str(d['names'][4 + clip])]; b = o[min(len(o) - 1, k)][:1792].reshape(56, 32); return np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], -1).reshape(56, 128)
KEEP = {}
def freed(t):
    """8 x 26 + 22: they who kept the candles; they need not any longer"""
    p = Pic(); v = p.v; i = min(len(FREED) - 1, t // STEP); k = t - i * STEP
    for j in range(max(0, i - 2), i + 1):
        if j not in KEEP: KEEP[j] = still(*FREED[j], 14); KEEP[j, 'c'] = TURN[KEEP[j]] if FREED[j][0] in ('lord', 'index') else KEEP[j]
        a = KEEP[j, 'c'] if False else KEEP[j]; q = t - j * STEP; y, x = np.mgrid[0:56, 0:128]; n = np.roll(RND, j * 11, 1); free = 9 + (55 - y) / 55. * 0 + y / 55. * 9 + 5 * n
        if q < 27: m = (q < free) & (n * 4 < q + 1); v[m] = a[m]
        g = (hash3(x, y, j) < .055) & (a != DK) & (q >= free); yy, xx = np.nonzero(g); s = q - free[g]; r = hash3(xx, yy, j + 9); ny = yy - s * (.55 + .9 * r) - s * s * .012; nx = xx + np.sin(s * .16 + r * 6.3) * (2 + 5 * r) + s * (r - .4) * .5; wing = ((t + (r * 9).astype(int)) // 2 % 2)
        c = np.where(r > .75, HOT, np.where(r > .35, LT, MD)); dots(v, nx, ny, c)
        big = r > .5; dots(v, nx[big] - 1, ny[big] - wing[big], c[big]); dots(v, nx[big] + 1, ny[big] - wing[big], c[big])
    k == 9 and t < 8 * STEP and setattr(p, 'fx', 26 if i % 2 == 0 else 0); return p
def crumble(t0, seed=0, way=1, speed=1.):
    """-> where every block is, so many pictures after the castle began to come down"""
    def f(t):
        def move(k, c):
            r = K3.RN[k]; s = t0 + 44 * (.5 + way * c[0] / 17) + 10 * r[0] - .9 * c[1] + (26 if K3.BLOCKS[k][3] in ('keep',) or k == K3.N - 99 else 0) + (26 if abs(c[0] + .4) < .1 and c[1] > 11 else 0); q = (t - s) * speed
            if q <= 0: return (V(math.sin(t * 2.1 + k) * .04, 0, 0), None) if t > t0 - 16 else (np.zeros(3), None)
            y = -.0052 * q * q; 
            if c[1] + y < -3.5: return None
            return V((r[1] - .5) * .05 * q + way * .010 * q, y, (r[2] - .7) * .05 * q), about(r[3:6] - .5 + 1e-3, min(2.4, .00035 * q * q * (1 + r[1])) * (1 if r[0] > .5 else -1))
        return move
    return f
def dust(p, v, t, t0, n=30, seed=2, spread=9., size=1.):
    """clouds of it, thinner as they grow; the moon is on the left"""
    a_ = p.v[:ROWS]
    for i, (a, b, c, d) in enumerate(rnd(4 * n, seed).reshape(-1, 4)):
        s = t - t0 - i * 3.0; life = 40 + 34 * d
        if 0 < s < life:
            x, y, z = v.dot(((a - .5) * 2 * spread + (a - .5) * s * .05, .2 + s * .055 * (.4 + d), -3 - b * 2)); r = size * (.5 + 2.6 * (1 - math.exp(-s / 16.))) * (.55 + .6 * c) * v.f / z * 64; q = (X5 + .5 - x) / r; w = -(Y5 + .5 - y) * 1.5 / r; e = q * q + w * w + .22 * np.sin(np.arctan2(w, q) * 5 + i + s * .05); m = (e < 1) & (Y5 < v.dot((0, 0, -4))[1] + 3); k = 1.25 * (1 - s / life) ** .8; l = m & (-q * .7 + w * .7 > .12); a_[m & (BAY < k)] = MD; a_[l & (BAY < k * .85)] = LT; a_[m & ~l & (BAY < k * .3)] = DK
def falls3(t):
    """215: it has stood because it was told to"""
    p = Pic(); u = t / 215.; a = .30 - .34 * u; d = 15.2 + 2.5 * u; v = View((math.sin(a) * d, 1.4 + .9 * u, -math.cos(a) * d), (0, 5.4 - .9 * u, 0), 1.0); T0 = 34; up = -.030 * max(0, t - 96) - .0005 * max(0, t - 96) ** 2; moon = unit(V(-.36, .46, 1))
    K3.castle(v, 0., up, crumble(T0)(t)); K3.sea(v, t, moon=moon); lay(p, night(v, t, moon, sun=(-.8, .55, -.3))); dust(p, v, t, T0 + 10)
    for i, (x, z, w, h) in enumerate(rnd(120, 6).reshape(-1, 4)):                           # what falls into the sea throws it up
        s = t - T0 - 26 - i * 3.6
        if 0 < s < 26: X0, Y0, zz = v.dot(((x - .5) * 19, 0, -4.8 - z)); q = np.arange(14); hh = (s * (1.7 + 1.5 * h) - .066 * s * s) ; dots(p.v, X0 + (q - 6.5) * (.12 + .045 * s) * (1 + w), Y0 - np.maximum(0, hh * (1 - abs(q - 6.5) / 9)) , np.where(q % 3 == 0, MD, LT))
    p.shake = int(T0 - 16 < t < 165 and t % 3 < 2); t in (22, 50, 66, 84, 100, 122, 140) and setattr(p, 'fx', 9); t in (38, 58, 74, 92, 110) and setattr(p, 'fx', 6); shut_(p.v, t, 215, 5, 12); return p
def sinks(t):
    """150: the bell goes down through the water, and there is light up there"""
    p = Pic(); v = p.v; up = ease(105, 150, t); fall = 1 - (1 - min(1, t / 104.)) ** 1.5; cam = 64 * fall; r_ = np.clip(1.05 - (Y5 + cam * .55) / 60 + .75 * up, 0, 2)
    s = np.sin((X5 - 64) / (Y5 + 40 + cam) * 38 + math.sin(t * .03) * 1.2) + .7 * np.sin((X5 - 64) / (Y5 + 40 + cam) * 71 - t * .045); L = np.clip(.10 + .30 * r_ + .20 * s * r_, 0, .97); L *= .75; lay(p, quant(L, np.zeros(L.shape)))
    fl = 47 + 66 - cam                                                                      # the bottom of the sea
    for i, (a, b) in enumerate(rnd(28, 12).reshape(-1, 2)):                                  # stones and beams that sink with it
        y = -14 + (t * (.55 + .5 * b) - i * 7) * 1.0; x = a * 128 + 3 * math.sin(t * .06 + i); y = min(y, fl - 1.5)
        if -5 < y < 60: m = disc(x, y, 1.6 + 2.6 * b); v[:ROWS][grow(m)] = DK; v[:ROWS][m] = MD
    y0 = fl + 1.4 * np.sin(X5 * .09) + .8 * np.sin(X5 * .31); g = Y5 > y0; v[:ROWS][g] = MD; v[:ROWS][g & (Y5 < y0 + 1.2)] = LT; v[:ROWS][g & (Y5 > y0 + 2) & (BAY > .62)] = DK
    ld = t >= 104; a = .55 * math.sin(t * .085) * (1 - .35 * fall) if not ld else .42 + .06 * math.exp(-(t - 104) / 9) * math.cos((t - 104) * .8); by = -34 + 46 * ease(0, 50, t) if t < 104 else 12 + 1.4 * math.exp(-(t - 104) / 6) * math.sin((t - 104) * .9)
    o = Pic(); bell(o, 60 + 7 * math.sin(t * .05) if not ld else 60 + 7 * math.sin(5.2), by, a, .92); m = o.v != DK; m = m | (grow(m) & grow(~m) & m); e = grow(m) & ~m; v[e] = DK; v[m] = o.v[m]
    for i, (a_, b) in enumerate(rnd(60, 15).reshape(-1, 2)):                                 # bubbles
        s_ = (t * (1.1 + .8 * b) + i * 9.7) % 70; x = 60 + (a_ - .5) * (30 + s_ * .5) + 2 * math.sin(s_ * .3 + i); y = by + 26 - s_
        if t > 4 and y > 0: (dots(v, x, y, LT) if b < .55 else [dots(v, x + q, y + w, LT) for q, w in ((1, 0), (0, 1), (2, 1), (1, 2))])
    if ld:
        k = t - 104
        for i, (a_, b) in enumerate(rnd(30, 18).reshape(-1, 2)): s_ = (a_ - .5) * 2; m = disc(62 + s_ * (16 + k * 1.1), fl - 1 - b * k * .16, 3 + k * .10 + 3 * b) & (BAY > .25 + k / 60.); v[:ROWS][m] = LT if i % 2 else MD
        if k < 30: d = np.hypot(U + 2, T_ + 4); v[:ROWS][(np.abs(d - 14 - k * 3.2) < 1.3) & (v[:ROWS] != HOT)] = LT
    if up > .75: dissolve(v, (up - .75) * 4, LT, 2)
    t == 104 and setattr(p, 'fx', 99); t in (6, 40, 72) and setattr(p, 'fx', 23); return p
def cyc(n, t, ph=0.): return math.sin(PI2 * n * t / PAGE + ph)                                # n times there and back while the last page goes round once
def dawn(t, lead=0):
    """the sea and the sun; her stone; those who were let go fly out over the water.  t < 0: before the page begins"""
    p = Pic(); p.css = 16; v = p.v; hz = 31; k = 1 if t >= 0 else ease(-150, -10, t); sx, sy = 86., hz + 11 - 21 * k; r = np.hypot(X5 + .5 - sx, (Y5 + .5 - sy) * 1.5); th = np.arctan2((Y5 + .5 - sy) * 1.5, X5 + .5 - sx); up = Y5 < hz
    ray = .5 + .5 * np.cos(th * 14 + PI2 * t * 2 / PAGE); L = .80 * np.exp(-np.maximum(0, r - 11) / (30 + 34 * k)) + .26 * (ray > .6) * np.exp(-r / 70) * k + .04; L = np.where(r < 11, 1, L); a = quant(L * .92, np.ones(L.shape)); a[(r >= 11) & (r < 13.2)] = HOT
    for i, (q, b, c) in enumerate(((16, 6, 1), (50, 11, 2), (108, 4, 1), (126, 13, 2), (74, 2, 1))):         # clouds with a bright edge below
        x = (q - t * c * 170 / PAGE) % 170 - 22; m = ell(x, b, 17 + 3 * (i % 3), 1.7)[:ROWS] | ell(x + 8, b - 1.4, 9, 1.9)[:ROWS] | ell(x - 9, b + .6, 10, 1.3)[:ROWS]; a[m] = LT if i % 2 else DK; a[m & (BAY > .5) & (i % 2 == 0)] = MD; a[np.roll(m, 1, 0) & ~m & up] = LT
    y = Y5 - hz; w = ~up; a[w] = MD; s = np.sin(X5 / (np.abs(y) + 5) * 4.4 + np.floor(y) * 2.4 + PI2 * t * (1 + np.floor(y) % 3) * 2 / PAGE); a[w & (s > .72)] = DK; g = np.abs(X5 + .5 - sx) - (3.5 + y * .95) - 3.4 * np.sin(np.floor(y) * 5.1 + PI2 * t * (5 + np.floor(y) % 4) / PAGE); a[w & (g < 0)] = LT; a[w & (g < -2 - y * .3) & (s > .2) & (np.floor(y) % 2 == 1)] = HOT; a[w & (y < 1)] = LT
    e = 27.5 + np.clip(X5 - 36, 0, 99) ** 1.55 * .10 + .8 * np.sin(X5 * .35) + .5 * np.sin(X5 * .83); m = Y5 > e; a[grow(m)] = LT; a[m] = DK; a[m & ((X5 * 5 + Y5 * 11).astype(int) % 23 < 3)] = MD; a[m & (X5 > 60 + (Y5 - 40) * .4) & (BAY > .55)] = MD; lay(p, a); v = p.v
    f = Flat(v, 26, 31, 1., None)                                                             # the stone, and what she fought with
    f.poly([(-10, -3), (-10, 15), (-8.5, 19), (-5, 22), (0, 23), (5, 22), (8.5, 19), (10, 15), (10, -3)], MD); f.poly([(-8, -2), (-8, 14.5), (-6.5, 18), (-4, 20), (0, 21), (4, 20), (6.5, 18), (8, 14.5), (8, -2)], LT); f.poly([(6, -2), (6, 15), (8, 14), (8, -2)], HOT)
    for q in ([(22, 20), (22, 21), (22, 22), (22, 23)], [(26, 20), (26, 21), (27, 22), (27, 23), (28, 22), (29, 21), (29, 20)]):
        for x, y1 in q: v[y1, x] = MD
    v[26, 20:32] = HOT; v[28, 21:31] = HOT
    f = Flat(v, 50, 35, 1.12, None); f.poly([(-2.6, -3), (-2.6, 20), (2.6, 20), (2.6, -3)], MD); f.poly([(-1.2, -3), (-1.2, 20), (1.2, 20), (1.2, -3)], LT); f.poly([(-6, 18.5), (-7, 21.5), (7, 21.5), (6, 18.5)], MD); f.poly([(-1.8, 21), (-1.8, 28), (1.8, 28), (1.8, 21)], MD); f.rod((0, 29.5), (0, 29.6), 2.6, 2.6, MD); f.rod((0, 29.5), (0, 29.6), 1., 1., LT)
    rb = [(0, 23)] + [(2.4 * i, 23 + i * .3 + 1.7 * math.sin(i * .9 - PI2 * t * 12 / PAGE)) for i in range(1, 7)]; f.chain(rb, 1.5, .8, DK)      # her ribbon, in the wind
    for i in range(19): x = 1 + i * 3.2; y1 = 30 + (i * 5) % 6 + max(0, x - 40) * .22; b = 1.3 * cyc(8, t, i * .55); v[seg(x, y1 + 2, x + b, y1 - 3 - i % 3, 1.)] = LT if i % 3 else HOT
    if k > .35:
        for i, (q, b, c, d) in enumerate(rnd(4 * 34, 31).reshape(-1, 4)):                    # all of them, small, going out to the sun
            z = ((t / PAGE * (2 if i % 3 else 3) + q) % 1.) ; x = -6 + z * (sx + 4 - -6) ** 1.0 + 6 * math.sin(z * 9 + i); y = 30 - 26 * b * (1 - z * .55) - 10 * z * (1 - z) + 3 * math.sin(z * PI2 * 3 + i) - 0; y = y * (1 - z ** 3) + (sy + 1) * z ** 3; f_ = (t + i * 3) // 2 % 2
            if z < .97: c_ = DK if r[int(np.clip(y, 0, 54)), int(np.clip(x, 0, 127))] < 26 else LT; dots(v, x, y, c_); z < .72 and (dots(v, x - 1, y - f_, c_), dots(v, x + 1, y - f_, c_)); z < .3 and (dots(v, x - 2, y - 2 * f_, c_), dots(v, x + 2, y - 2 * f_, c_))
    q = t % PAGE if t >= 0 else None                                                          # and one that stays, on the stone
    if t >= 0: o = 1 if t % 48 < 40 else 0; moth(v, 19, 17, 0 if o else t)
    elif t > -90: z = ease(-90, -4, t); moth(v, 100 - 81 * z + 9 * math.sin(t * .13) * (1 - z), 6 + 11 * z + 6 * math.sin(t * .21) * (1 - z), t)
    if t < -142: dissolve(v, (-t - 142) / 8, LT, 2)
    return p
# ================================================================ IT BURNS ON
def warm3(t):
    """115: from below, as one lights a face to frighten children; and then it is not play"""
    p = Pic(); g = ease(58, 74, t); sm_ = ease(48, 100, t); z = 4.1 - 1.15 * ease(0, 110, t); fl = 1 + .10 * math.sin(t * 1.1) + .07 * math.sin(t * 2.7); v = View((0, -.16, -z), (0, -.10, 0), 1.35); b = 1 - max(0, 1 - abs(t - 60) / 4.)
    I3.head(v, (0, .06, 0), rot(.10 - .16 * sm_, .30 * (1 - ease(10, 60, t)) + .03 * math.sin(t * .05), .04 * math.sin(t * .04)), 1., look=(-.4 * (1 - ease(20, 40, t)), -.7 * (1 - ease(30, 56, t))), lid=max(.05, b * (.72 + .30 * g)), smile=.95 * sm_, jaw=.35 * ease(84, 104, t), glare=float(t > 60), flame=(0, -.02) if t < 56 else None)
    lx = .9 * (1 - ease(20, 70, t)); L = v.light(.05, [], [(V(lx, -1.7, -2.1), 2.1 * fl, 2.5)], rim=.08); lay(p, I3.eyes(v, v.seen(L, 1.)))
    for i, (a, b_) in enumerate(rnd(44, 41).reshape(-1, 2)): q = (t * (.5 + .9 * b_) + i * 13) % 60; q < 56 * ease(10, 90, t) and dots(p.v, a * 128 + 3 * math.sin(q * .2 + i), 55 - q, HOT if q > 20 else LT)      # sparks
    shut_(p.v, t, 115); t == 60 and setattr(p, 'fx', 21); return p
def throne(v, c, sit=1, t=0, kr=0, eyes_=1):
    """a high chair, and who sits in it"""
    c = np.asarray(c, float); R = lambda q, P: (np.full(len(q), .32), np.ones(len(q)), np.zeros(len(q))); G = .95
    for i in range(3): v.box(c + V(0, .16 + .3 * i, .5 * i - .4), (2.7 - .5 * i, .16, 1.7 - .3 * i), None, .8)
    c = c + V(0, .9, .6); v.box(c + V(0, 1.7, .55), (.95, 1.75, .12), None, R)
    for s in (-1, 1): v.cone(c + V(s * 1.02, 0, .5), .14, .12, 3.9, None, G); v.cone(c + V(s * 1.02, 3.9, .5), .2, 0, .8, None, G); v.box(c + V(s * .9, .95, -.1), (.12, .1, .6), None, G)
    v.cone(c + V(0, 3.4, .55), .5, 0, 1.3, None, G); v.box(c + V(0, .5, 0), (.9, .5, .55), None, .5)
    if sit:
        k = V(0, 0, 0); D = lambda q, P: (np.full(len(q), .30), np.zeros(len(q)), np.zeros(len(q))); v.cone(c + V(0, .95, .1), .42, .24, 1.05, None, D); v.ball(c + V(0, 2.02, .06), (.42, .16, .22), None, D); v.box(c + V(0, .75, -.45), (.42, .2, .5), None, D); v.cone(c + V(0, -.5, -.85), .55, .36, 1.3, None, D)      # her coat, over her knees
        for s in (-1, 1): v.ball(c + V(s * .5, 1.55, -.05), (.12, .5, .14), None, D); v.box(c + V(s * .72, 1.12, -.3), (.1, .1, .42), None, D); v.ball(c + V(s * .74, 1.14, -.75), .11, None, 1.1)
        v.ball(c + V(0, 2.52, 0), (.26, .34, .28), None, lambda q, P: (np.full(len(q), .4), np.zeros(len(q)), np.full(len(q), .8))); v.ball(c + V(0, 2.62, .12), (.40, .46, .3), None, lambda q, P: (np.zeros(len(q)), np.ones(len(q)), np.full(len(q), .5))); [v.ball(c + V(s * .30, 2.15, .08), (.12, .65, .16), None, R) for s in (-1, 1)]
        if kr: I3.crown(v, c + V(0, 2.72 + 1.2 * (1 - kr), .04), None, .33, 10 if kr == 1 else 0, t)
def flown(t):
    """190: up the nave, and the candles take fire as she passes; there is a chair at the end, and it is not empty"""
    p = Pic(); u = ease(0, 178, t); z = 1.5 + 49.3 * (.35 * t / 190. + .65 * u); y = 2.0 + .55 * math.sin(t * .05) + .5 * u; v = View((.55 * math.sin(t * .045) * (1 - u), y, z), (0, 2.5 + .35 * u, z + 9), 1.05, .10 * math.sin(t * .045 + .6) * (1 - u)); N3.nave(v, 58); lamps = []; near = z
    for k in range(int(z // 5) - 1, 11):
        for s in (-1, 1): d = k * 5 + 2.5 - z - 17 + s * 1.2; g = float(np.clip(-d / 3, 0, 1)); g *= 1 if t > 8 else 0; g = g * (1 + .5 * max(0, 1 - abs(d + 3) / 2.5)); d > -28 and N3.candle3(v, (s * 1.95, 0, k * 5 + 2.5), g, t + k * 5 + s, 1.1); g > 0 and lamps.append((V(s * 1.95, 2.4, k * 5 + 2.2), 1.05 * g, 2.7))
    throne(v, (0, 0, 55), 1, t, 0); lamps.append((V(0, 3.6, 51), .9 * ease(90, 150, t) + .1, 4.)); L = v.light(.055, [], lamps, fog=.012); a = K3.dress(v, L, v.h); lay(p, a)
    if t > 120: q = c_ = None; [dots(p.v, *(np.array(v.dot((s * .11, 4.47, 55.3))[:2])), LT if t % 60 > 2 else DK) for s in (-1, 1)]
    if t % 11 == 5 and t < 160: p.fx = 26 if t % 22 == 5 else 1
    shut_(p.v, t, 190, 5, 0); return p
def crowns(t):
    """125: it comes down on her; and she opens her eyes"""
    p = Pic(); dn = ease(6, 60, t); on = t >= 60; q = t - 60; v = View((0, .1, -4.4 + .5 * ease(60, 125, t)), (0, .42 - .12 * ease(60, 125, t), 0), 1.35); I3.head(v, (0, -.25 + (.03 * math.exp(-q / 5) * math.cos(q) if on else 0), 0), rot(-.03, .06 * math.sin(t * .04)), 1., lid=.05 if t < 74 else min(1.05, .05 + (t - 74) / 7.), glare=1, smile=.9 * ease(84, 110, t), warm=1); I3.crown(v, (0, .62 + 1.9 * (1 - dn), .08), rot(-.10), 1.04, max(0, min(10, (t - 88) // 3)) if on else 0, t)
    fl = 1 + .12 * math.sin(t * 1.3); flash = max(0, 1 - q / 7.) if on else 0; lit = ease(86, 118, t); L = v.light(.06, [((.0, .4, -1), .9 * flash)], [(V(-1.9, -1.0, -2.2), 1.5 * fl, 2.3), (V(1.9, -1.0, -2.2), 1.2 * fl, 2.3), (V(0, 2.1, -1.4), .6 * lit * fl, 1.8)], rim=.10); a = I3.eyes(v, v.seen(L, 1.))
    b = v.mask() < .3; r = np.hypot(U, T_ + 8); th = np.arctan2(T_ + 8, U); ray = on and q > 14; s = (np.cos(th * 12 + t * .06) > .35) & (r > 30) & b if ray else np.zeros(b.shape, bool); a[s & (BAY < .60 * ease(74, 90, t))] = HOT      # a glory behind her, and it is red
    if on and q < 4: a[b] = HOT
    lay(p, a); p.shake = int(0 <= q < 10); on and q == 0 and setattr(p, 'fx', 9); t == 74 and setattr(p, 'fx', 21); shut_(p.v, t, 125, 5, 0); return p
COURT = [('organist', 1), ('escapement', 1), ('lastwaltz', 1), ('prompter', 2), ('gardener', 0), ('ossuary', 0), ('drowned', 1), ('cook', 2), ('gargoyle', 0), ('portrait', 1), ('lord', 2)]
def court(t):
    """11 x 13: and all of them wake"""
    i = min(10, t // 13); k = t - 13 * i; p = Pic(); n, c = COURT[i]
    a = still(n, c, 14 + k); m = a if True else a; r = np.hypot(X - 64, (Y - 26) * 1.5); q = k + 1
    if k < 2: a = np.where(a == DK, HOT, a)
    elif k < 5: a = np.where((a == DK) & (RND < .8 - .2 * k), HOT, a)
    p.v[:] = a; p.css = 0
    if i % 2 == 0: p.v[:] = p.v[:, ::-1]
    k == 0 and setattr(p, 'fx', 9 if i % 4 == 0 else 11); p.shake = int(k < 4); return p
def bats(v, t, n, seed, src, t0=0, far=1., c=HOT):
    """out of the castle in a long ribbon"""
    for i, (a, b, d, e) in enumerate(rnd(4 * n, seed).reshape(-1, 4)):
        s = t - t0 - i * 1.1
        if s > 0: w = s * (.6 + .5 * b); x = src[0] + math.sin(a * 6.3 + s * .035) * w * 1.1 * far + (a - .5) * 20; y = src[1] + math.cos(d * 6.3 + s * .05) * w * .36 * far - w * .10; f_ = (int(t) + i * 3) // 2 % 3; k = w > 34; q = c; dots(v, x, y, q); dots(v, [x - 1, x + 1], [y - (f_ > 0), y - (f_ > 0)], q); k and dots(v, [x - 2, x + 2, x - 3, x + 3], [y - 2 * (f_ > 0) + (f_ == 0), y - 2 * (f_ > 0) + (f_ == 0), y - (f_ == 2), y - (f_ == 2)], q)
RED = unit(V(-.10, .52, 1))
def tears_loose(t):
    """215: it has been a rock in the sea long enough"""
    p = Pic(); rise = max(0, t - 36); up = .0002 * rise ** 2 + .010 * rise; a = -.42 + .62 * t / 215.; d = 15.5 + .02 * t; eye = V(math.sin(a) * d, 1.4 + .30 * up, -math.cos(a) * d); v = View(eye, (0, 5.6 + .62 * up, 0), 1.0, .03 * math.sin(t * .05)); hot = 0
    if up > 1.0:                                                                            # what hangs under it
        for i, (x, y, z, r) in enumerate(rnd(4 * 9, 27).reshape(-1, 4)): v.cone(V((x - .5) * 13, up - 1.2, (z - .5) * 5), .5 + 1.3 * r, 0., .1 + 0, None, .5) if False else v.ball(V((x - .5) * 13, up - 2.4 - 2 * y, (z - .5) * 4), (.8 + r, 1.8 + 2 * r, .8 + r), None, K3.crag)
    K3.castle(v, float(ease(0, 70, t)), up); K3.sea(v, t, moon=RED); moon = RED; L = v.light(.05, [((-.8, .45, -.35), 1.05)], [(V(0, up - 3, -3), .7 * ease(60, 120, t), 6)]); q, h = K3.heaven(v, t, RED, size=.30, glow=.30, hot=1); h = np.where((v.id < 0) & (q > .02) & (q < .5), 1., h); z = np.arccos(np.clip(v.d @ unit(RED), -1, 1)); h = np.where((v.id < 0) & (z < .30), (z > .275), h); q = np.where((v.id < 0) & (z < .30), np.where((z > .275), .5, 1.), q)
    hit = t in (37, 38, 39, 118, 119, 122, 123, 170, 171, 174); a_ = K3.dress(v, L + q, v.h + h)
    if hit: b = v.mask() < .5; a_[b & (a_ == DK)] = np.where((X5 + Y5) % 2 < 1, LT, DK)[b & (a_ == DK)]
    lay(p, a_); hit and bolt_(p.v, 100 if t < 100 else 22, t // 40 + 3)
    for i, (x, w, h_, e) in enumerate(rnd(4 * 60, 19).reshape(-1, 4)):                       # the sea runs off it
        s = (t * (1.0 + e) + i * 11) % 40; k = up - 1.0 - s * s * .012 * 1.6
        if up > .5 and k > 0: X0, Y0, z = v.dot(((x - .5) * 15, k, -3 + 2 * w)); dots(p.v, X0, Y0, LT if i % 3 else MD, 1, 2)
    if t > 60: x, y, z = v.dot((-.4, 12 + up, .6)); bats(p.v, t, 46, 33, (x, y + 4), 60)
    p.shake = int((20 < t < 90 or hit) and t % 2); t in (22, 37, 60, 118, 170) and setattr(p, 'fx', 9); t in (48, 90) and setattr(p, 'fx', 6); shut_(p.v, t, 215, 5, 0); return p
def bolt_(v, x, seed):
    r = rnd(24, seed)
    for i in range(13): nx = x + (r[i] - .5) * 9; v[seg(x, i * 3, nx, i * 3 + 3, 1.4)] = LT; x = nx
def wing(v, x, y, k, w, c, e):
    """a bat from in front, wings at w"""
    f = Flat(v, x, y, k, None)
    for s in (-1, 1): f.poly([(s * 1, 1.5), (s * 6, 4 + 5 * w), (s * 13, 1 + 7 * w), (s * 10.5, -2.5 + 4 * w), (s * 8, .2 + 2.5 * w), (s * 5.5, -3 + 1.5 * w), (s * 3, -.8), (s * 1, -2.5)], c)
    f.rod((0, 2), (0, -2), 1.9, 1.2, c); f.poly([(-1.7, 3), (-1.9, 5.6), (-.4, 3.6)], c); f.poly([(1.7, 3), (1.9, 5.6), (.4, 3.6)], c)
    if k > 1.6: [f.rod((s * .8, 2.4), (s * .8, 2.45), .45, .45, e) for s in (-1, 1)]; f.poly([(-.9, 1), (.9, 1), (.6, -.2), (.3, .5), (-.3, .5), (-.6, -.2)], LT)
def swarm(t):
    """50: and they come straight at us, out of the moon"""
    p = Pic(); v = p.v; r = np.hypot(U, T_ + 4); R = 26 + t * 1.5; v[:ROWS][r < R + 14] = np.where((BAY < .5)[:, :], HOT, DK)[r < R + 14]; v[:ROWS][r < R + 5] = HOT; v[:ROWS][r < R] = LT
    for z, a, b, i in sorted([(6 + i * .80 - t * 1.05, a, b, i) for i, (a, b) in enumerate(rnd(130, 51).reshape(-1, 2))], reverse=True):
        if not .5 < z < 44: continue
        k = 9. / z; x = 64 + (a - .5) * 120 * k + 2 * math.sin(t * .2 + i); y = 25 + (b - .5) * 62 * k; w = (0, .6, .9, .4, -.3, -.6)[(t + i * 2) // 2 % 6]; q = .16 + k * .42
        if q < .42: dots(v, [x - 2, x - 1, x, x + 1, x + 2], [y - (w > 0) * 2, y - (w > 0), y, y - (w > 0), y - (w > 0) * 2], DK)
        else: wing(v, x, y, q, w, DK, HOT)
    t > 40 and v.__setitem__(RND < (t - 40) / 8., DK); t in (3, 20) and setattr(p, 'fx', 26); return p
def reigns(t):
    """the moon, the turrets, and she on the highest"""
    p = Pic(); v = p.v; k = 1 if t >= 0 else ease(-110, -8, t); mx, my, mr = 74., 22., 34.; dy = 34 * (1 - k); r = np.hypot(X5 + .5 - mx, (Y5 + .5 - my - dy * .35) * 1.5); a = np.full(r.shape, DK, np.uint8); st = hash3(X5, Y5) < .012; a[st] = MD; a[(r < mr + 20) & (BAY < .75 * (1 - (r - mr) / 20))] = HOT; m = r < mr; a[m] = LT; a[(r >= mr) & (r < mr + 2.2)] = HOT
    for q, b, c in ((-17, -9, 7), (-21, 9, 6), (17, -14, 5), (22, 4, 6), (4, -24, 4)): z = m & (np.hypot(X5 - mx - q, (Y5 - my - dy * .35) * 1.5 - b) < c); a[z & (BAY > .5)] = HOT
    for i, (q, b, c) in enumerate(((10, 33, 1), (60, 38, 2), (120, 30, 1), (150, 35, 2))): x = (q - t * c * 176 / PAGE) % 176 - 24; z = (ell(x, b + dy * .5, 20, 1.6) | ell(x + 9, b - 1.5 + dy * .5, 10, 1.7))[:ROWS]; z &= r > mr + 2; a[z] = DK; a[z & (BAY > .5)] = HOT
    lay(p, a); s = np.zeros(r.shape, bool); D = Y5 - dy                                      # the castle's own towers, black against it
    for x, y, w, h in ((8, 27, 5, 10), (23, 37, 4, 7), (108, 29, 5, 9), (121, 37, 5, 8), (37, 43, 4, 6)): s |= (np.abs(X5 - x) <= (D - y) * w / h) & (D < y + h) & (D >= y); s |= (np.abs(X5 - x) <= w - 1.) & (D >= y + h)
    s |= (D > 49 + 1.5 * ((X5 // 3) % 2)); s |= (np.abs(X5 - 70) < 11.5) & (D >= 46); s |= (np.abs(X5 - 70) < 14) & (D >= 44.5) & (D < 48) | (np.abs(X5 - 70) < 14) & (D >= 42.5) & (D < 45) & ((X5 - 56) // 4 % 2 == 0)
    v[:ROWS][grow(s) & ~s & (r >= mr)] = MD; v[:ROWS][s] = DK; v[:ROWS][s & (BAY > .86)] = MD
    for i, (x, y) in enumerate(((8, 40), (108, 41), (121, 48), (23, 47), (62, 50), (78, 50), (50, 52), (92, 52), (36, 51), (8, 47))): y = int(y + dy); y < 52 and v.__setitem__((slice(y, y + 3), slice(x, x + 2)), HOT if (t + i * 29) % 96 > 3 else MD)
    f = Flat(v, 70, 44.5 + dy, 1.62, None); w = lambda i, q=1.: math.sin(i * .75 - PI2 * t * 14 / PAGE) * q                                  # she: her cloak and her hair in the wind
    n = 10; cl = [(-1.5, 20.5)] + [(-2.5 - i * 2.5, 20 - i * .95 + w(i, .15 + .20 * i)) for i in range(1, n)]; lo = [(-2.5 - i * 2.35, 2.5 + w(i + 1.2, .15 + .24 * i) + i * .50) for i in range(n - 1, -1, -1)]
    f.poly([(x - .5, y + .8) for x, y in cl] + [(x - .6, y - .8) for x, y in lo] + [(3, 0)], DK); f.poly(cl + lo + [(2, 0)], HOT); [f.rod(((cl[i][0]), cl[i][1] - 1.5), (lo[n - 1 - i][0], lo[n - 1 - i][1] + 1.), .28, .28, DK) for i in (2, 4, 6, 8)]
    f.poly([(-4.6, 0), (-2.8, 8), (-2.0, 13), (-3.6, 20), (-1.5, 21.4), (1.5, 21.4), (3.6, 20), (2.0, 13), (2.8, 8), (4.6, 0)], DK); f.poly([(.2, 1), (.1, 12), (.8, 19.5), (1.9, 19.5), (1.0, 13), (1.6, 8), (2.8, 1)], MD)
    f.rod((3, 19.4), (5.6, 14.6), 1.15, .95, DK); f.rod((5.6, 14.6), (7.0, 15.4), .9, .9, DK); f.rod((7.4, 21), (7.4, 0), .42, .42, DK); f.rod((6., 16.6), (8.8, 16.6), .4, .4, DK)      # her hand on the sabre
    ha = [(-1.2, 25.6)] + [(-2.0 - i * 1.9, 25.4 - i * .95 + w(i + .7, .15 + .22 * i)) for i in range(1, 8)]; f.chain(ha, 3.7, 1.1, DK); f.chain(ha, 2.9, .4, HOT)
    f.rod((.3, 21), (.4, 24), 1.2, 1.4, DK); f.rod((.2, 24.4), (.3, 25.8), 2.7, 2.7, DK); f.poly([(2.4, 27), (3.0, 25.4), (4.4, 24.2), (3.2, 23.8), (3.4, 23.0), (2.9, 22.8), (2.9, 21.8), (1.2, 21.6), (.5, 27)], DK); f.poly([(-2.9, 27.6), (-3.8, 32.4), (-1.8, 30), (0, 34), (1.8, 30), (3.8, 32.4), (2.9, 27.6)], DK)      # her head, black against the moon
    for q in (0, 1): X0, Y0 = 70 + (1.3 + .7 * q) * 1.62, 44.5 + dy - 25.0 * 1.62 / 1.5; dots(v, X0, Y0, HOT if t % 96 > 3 else DK)
    for i, (a_, b, c, d) in enumerate(rnd(4 * 24, 61).reshape(-1, 4)):                        # round and round her
        q = PI2 * (t * (1 + i % 3) / PAGE * (2 if i % 2 else 3) + a_); R = 34 + 40 * b; x = 70 + R * math.cos(q); z = math.sin(q); y = 15 + dy + (4 + 10 * c) * z - 7 * d; f_ = (0, .6, .9, .4, -.3, -.6)[(t + i * 4) // 2 % 6]; c_ = DK if np.hypot(x - mx, (y - my - dy * .35) * 1.5) < mr + 3 else HOT
        if z < 0 and abs(x - 68) < 14: continue
        if z < .2 or i % 3: dots(v, [x - 2, x - 1, x, x + 1, x + 2], [y - (f_ > 0) * 2, y - (f_ > 0), y, y - (f_ > 0), y - (f_ > 0) * 2], c_)
        else: wing(v, x, y, .40 + .22 * z, f_, c_, HOT)
    if t in (-100, -58, -16): p.fx = 99
    if t < -104: dissolve(v, (-t - 104) / 6., DK, 2)
    return p
# ================================================================ IT IS CARRIED AWAY
def hound(f, ph, k=1., leap=None, c=LT, d=MD, eye=HOT, near=True):
    """he looks to the right; ph: where in his stride, 0 to 1; leap: stretched out"""
    s = math.sin(ph * PI2); q = math.cos(ph * PI2); arch = 2.2 * s if leap is None else 1.2; hip, chest = (-13, 13.5 + arch * .6), (9, 14 - arch * .4); a = lambda z: math.sin(ph * PI2 + z)
    def leg(o, x, y, th, kn, col, front):
        kx, ky = o[0] + x + 7.2 * math.sin(th), o[1] + y - 7.2 * math.cos(th); fx, fy = kx + 7.4 * math.sin(th - kn), ky - 7.4 * math.cos(th - kn); f.rod((o[0] + x, o[1] + y), (kx, ky), 3.0 if not front else 2.4, 1.5, col); f.rod((kx, ky), (fx, fy), 1.45, 1.0, col); f.rod((fx, fy), (fx + 1.8, fy - .2), 1.1, .9, col)
    if leap is None: L = [(hip, 1, -1, .95 * a(2.6), .5 + .6 * max(0, a(1.0)), d, 0), (chest, 1, -2, .95 * a(-.5), -.3 - .7 * max(0, a(-2.0)), d, 1), (hip, -1, -1, .95 * a(3.3), .5 + .6 * max(0, a(1.7)), c, 0), (chest, -1, -2, .95 * a(.2), -.3 - .7 * max(0, a(-1.3)), c, 1)]
    else: L = [(hip, 1, -1, -1.15, .1, d, 0), (chest, 1, -2, 1.25 + leap * .1, -.1, d, 1), (hip, -1, -1, -1.35, .15, c, 0), (chest, -1, -2, 1.05 + leap * .15, .1, c, 1)]
    for z in L[:2]: leg(*z)
    f.chain([(hip[0] - 2, hip[1] + 2), (hip[0] - 7, hip[1] + 4 + 1.5 * a(1)), (hip[0] - 12, hip[1] + 5 + 3 * a(.4)), (hip[0] - 16, hip[1] + 8 + 4 * a(-.2))], 1.9, .8, c)
    f.chain([hip, (-3, 14.5 + arch), chest], 5.0, 6.0, c); f.rod((-5, 11.5 + arch * .5), (4, 10.5), 2.4, 3.4, d); f.rod((10, 16), (17, 22), 4.6, 3.2, c); f.rod((17.5, 23), (20, 22.8), 3.7, 3.1, c); f.rod((20, 22.4), (26, 21.2), 2.4, 1.6, c); f.rod((21, 20.4), (25, 19.2 - .5 * (leap is not None)), 1.0, .8, d); f.rod((26.4, 21.8), (26.5, 21.8), 1., 1., DK); f.poly([(14.5, 25), (13.0, 31), (18.5, 26.2)], c); f.poly([(16.6, 26), (17.4, 31.4), (20, 25.6)], d)
    for z in L[2:]: leg(*z)
    f.chain([(9.5, 20.5), (6, 17), (1, 19)], 1.6, 1.2, HOT); f.rod((21.0, 23.6), (21.1, 23.6), .8, .8, eye)
def walker(f, ph, c=MD, d=DK, skin=LT, hair=HOT, w=0., lampat=None, t=0):
    """Ilse, walking to the right, 40 high; ph: where in her step"""
    a = ph * PI2; sw = math.sin(a); bob = .5 * abs(math.cos(a))
    for z, col, sg in ((1, d, -1), (0, skin, 1)):
        th = .62 * sg * sw; kn = .75 * max(0, math.sin(a * 1 + (math.pi if sg < 0 else 0) + 2.2)); hx, hy = 0, 17 + bob; kx, ky = hx + 8.2 * math.sin(th), hy - 8.2 * math.cos(th); fx, fy = kx + 8. * math.sin(th - kn), ky - 8. * math.cos(th - kn); f.rod((hx, hy), (kx, ky), 2.3, 1.8, c if col != d else d); f.rod((kx, ky), (fx, fy), 1.8, 1.4, col); f.rod((fx, fy), (fx + 2.6, fy - .2), 1.3, .9, col)
    y = bob; f.rod((1, 27.5 + y), (-3.5 + 3 * -sw * 1.0, 20 + y), 1.7, 1.4, d)
    hm = [(-6.8 - 1.6 * sw + w, 8.5), (-3, 7.4 + .8 * sw), (1.5, 8.2 - .8 * sw), (5.4 + 1.6 * abs(sw), 9.4)]; f.poly([(-3.3, 29.5 + y), (3., 29.5 + y), (2.6, 21 + y)] + hm[::-1] + [(-2.6, 21 + y)], c); f.rod((0, 28.5 + y), (0, 24 + y), 3.5, 2.8, c); f.poly([(1.4, 29 + y), (2.8, 28 + y), (2.4, 21 + y), (4.6, 10), (3.4, 9.6), (1.4, 21 + y)], skin)
    ha = [(-1.4, 36 + y)] + [(-2.4 - i * 1.55, 35.4 - i * 2.5 + y + .7 * math.sin(i * .9 - a * 1 + w)) for i in range(1, 7)]; f.chain(ha, 4.2, 1.3, hair)
    f.rod((.4, 30 + y), (.6, 32 + y), 1.4, 1.4, skin); f.rod((.9, 34.4 + y), (1.0, 36 + y), 3.2, 3.2, skin); f.poly([(3.6, 36 + y), (5.2, 34.4 + y), (3.6, 33.9 + y)], skin); f.poly([(-3.4, 33 + y), (-3.6, 38 + y), (-1, 40.4 + y), (2.6, 40 + y), (4.2, 37.6 + y), (1.4, 38 + y), (-.2, 35.6 + y), (-.6, 32.6 + y)], hair); f.rod((2.6, 35.6 + y), (2.65, 35.9 + y), .55, .55, d)
    f.rod((.5, 27.6 + y), (4.6, 23.4 + y), 1.8, 1.5, c); f.rod((4.6, 23.4 + y), (9.4, 25.4 + y), 1.4, 1.2, c); f.rod((9.6, 25.5 + y), (9.9, 25.6 + y), 1.3, 1.3, skin); return 10.2, 24.6 + y
def lamp_(f, x, y, t, k=1., frame=LT, heart=HOT):
    """the lantern, hanging from (x, y)"""
    f.rod((x, y), (x, y - 1.6 * k), .4, .4, frame); f.poly([(x - 2.8 * k, y - 3.2 * k), (x, y - 1. * k), (x + 2.8 * k, y - 3.2 * k)], frame); f.poly([(x - 2.4 * k, y - 3.2 * k), (x - 2.4 * k, y - 8.6 * k), (x + 2.4 * k, y - 8.6 * k), (x + 2.4 * k, y - 3.2 * k)], heart); f.rod((x, y - 6.8 * k), (x, y - 5.2 * k), .8 * k, .5 * k + .2 * math.sin(t * .9), LT); f.poly([(x - 2.9 * k, y - 8.4 * k), (x - 2.9 * k, y - 9.8 * k), (x + 2.9 * k, y - 9.8 * k), (x + 2.9 * k, y - 8.4 * k)], frame)
def owlet(f, u, c=LT, d=MD, away=False):
    """he from in front, or from behind; u: his wings"""
    for s in (-1, 1): f.poly([(s * 2, 3), (s * 8, 5 + 5 * u), (s * 15, 3 + 9 * u), (s * 14, 0 + 7 * u), (s * 11, -1 + 5 * u), (s * 8, -2.6 + 3 * u), (s * 5, -3), (s * 2, -3)], c); f.poly([(s * 3, 1.5), (s * 8, 3 + 4 * u), (s * 12.5, 2 + 6.6 * u), (s * 8, .6 + 3.4 * u), (s * 3, -.4)], d)
    f.rod((0, 2.5), (0, -3), 3.7, 2.8, c); f.poly([(-2.4, -4), (2.4, -4), (3.2, -8.5), (-3.2, -8.5)], d); f.rod((0, 5), (0, 5.4), 3.7, 3.7, c); [f.poly([(s * 3.4, 6.8), (s * 3.3, 11), (s * 1., 8.6)], c) for s in (-1, 1)]
    if not away: [(f.rod((s * 1.5, 5.8), (s * 1.5, 5.85), 1.35, 1.35, HOT), f.rod((s * 1.5, 5.8), (s * 1.5, 5.85), .6, .6, DK)) for s in (-1, 1)]; f.poly([(-.7, 4.6), (.7, 4.6), (0, 3)], HOT)
def tells(t):
    """120: the one who rang it"""
    p = Pic(); fl = .06 * math.sin(t * .8); turn = ease(52, 80, t); v = View((0, 0, -4.4), (0, 0, 0), 1.3); I3.head(v, (1.50, -.12, .1), rot(.03, .62 - .30 * turn, 0), 1., look=(-.9 + .5 * turn, .1), lid=(.05 if t % 58 in (30, 31) else .95), jaw=0, smile=.1 + .5 * ease(80, 110, t)); L = v.light(.05, [], [(V(-.25, -.45, -1.7), 2.0 * (1 + fl), 2.3)]); a = I3.eyes(v, v.seen(L, 1.)); lay(p, a); v = p.v
    f = Flat(v, 24, 57 - 15 * ease(0, 16, t) - 2 - .8 * math.sin(t * .09), 2.35, DK); bl = t % 47 < 3; tilt = 0            # the Librarian, near
    f.poly([(-10, -12), (-10.5, 2), (-8, 9), (8, 9), (10.5, 2), (10, -12)], MD); f.poly([(4, -12), (6, 2), (7, 8.6), (8, 9), (10.5, 2), (10, -12)], LT); [f.rod((-6 + 4 * (i % 4) + (i // 4 % 2) * 2, 1 - 3.0 * (i // 4)), (-6 + 4 * (i % 4) + (i // 4 % 2) * 2, .2 - 3.0 * (i // 4)), .9, .5, DK) for i in range(12)]
    f.rod((0, 11), (0, 12.6), 9.2, 9.0, MD); f.poly([(-8.8, 15), (-9.6, 24.5), (-2.4, 20)], MD); f.poly([(8.8, 15), (9.6, 24.5), (2.4, 20)], LT)
    for s in (-1, 1): f.rod((s * 4.1, 12.8), (s * 4.1, 12.9), 4.5, 4.5, LT); f.rod((s * 4.1, 12.8), (s * 4.1, 12.9), 3.4, 3.4, HOT if not bl else MD); not bl and (f.rod((s * 4.1 + .9, 12.4), (s * 4.1 + .9, 12.5), 1.9, 1.9, DK), f.rod((s * 4.1 + 1.7, 13.4), (s * 4.1 + 1.7, 13.5), .6, .6, LT)); bl and f.rod((s * 4.1 - 3, 12.6), (s * 4.1 + 3, 12.6), .5, .5, DK)
    o = .9 * max(0, math.sin(t * .9)) if 8 < t < 96 and t % 40 < 30 else 0; f.poly([(-1.6, 11), (1.6, 11), (.2, 6.8)], HOT); o and f.poly([(-1.1, 8.0), (1.1, 8.0), (.1, 6.4 - 1.2 * o)], DK)
    f = Flat(v, 59.5, 57, 1.75, DK); f.poly([(-3, -2), (-3, 12), (3, 12), (3, -2)], LT); f.poly([(1.6, -2), (1.6, 12), (3, 12), (3, -2)], MD); f.poly([(-2.2 - .3, 14.5), (-1.6, 18), (fl * 20, 24), (1.6, 18), (2.2, 14.5), (0, 12.6)], HOT); f.poly([(-1.1, 14.6), (0 + fl * 6, 19.5), (1.1, 14.6), (0, 13.4)], LT); shut_(v, t, 120); t in (10, 54) and setattr(p, 'fx', 24); return p
def caged(t):
    """95: glass round the flame, a ring to hold it by; and up it goes"""
    p = Pic(); dn = ease(4, 34, t); up = ease(58, 95, t); sw = .34 * math.sin(max(0, t - 56) * .16) * ease(56, 70, t); y0 = -1.35 + 1.0 * up; spin = t * .035 + 2.2 * up; v = View((0, .1, -5.2), (0, .1, 0), 1.35); O_ = V(0, 2.2 + 1. * up, 0); M = rot(0, 0, sw) @ rot(0, spin, 0); T3 = lambda q: O_ + M @ (V(*q) + V(0, y0 - O_[1], 0)); lid = 2.6 * (1 - dn); f_ = 1 + .1 * math.sin(t * 1.1); G = lambda q, P: (np.full(len(q), .95), np.zeros(len(q)), np.full(len(q), .1))
    v.cone(T3((0, 0, 0)), .98, .98, .16, M, G); v.cone(T3((0, .16, 0)), .20, .20, .62, M, 1.2); v.cone(T3((0, 1.95 + lid, 0)), 1.12, .22, .62, M, G); v.cone(T3((0, 1.82 + lid, 0)), .98, 1.12, .13, M, G); v.ball(T3((0, 2.68 + lid, 0)), .16, None, 1.)
    for i in range(6): a = i * math.pi / 3; v.cone(T3((.90 * math.sin(a), .16 + lid * 1.0, .90 * math.cos(a))), .055, .055, 1.70, M, G)
    I3.fire(v, T3((0, .92, 0)), .55 * f_, t); L = v.light(.05, [], [(T3((0, 1.15, -.0)), 1.7 * f_, 2.0)], rim=.1); a = v.seen(L, 1.); b = v.mask() < .3; x, y, _ = v.dot(T3((0, 1.1, 0))); th = np.arctan2((Y5 - y) * 1.5, X5 - x); r = np.hypot(X5 - x, (Y5 - y) * 1.5)
    bars = np.cos((th * 1.0 + spin * .8) * 6); g = np.clip(1.15 - r / (56 + 30 * dn), 0, 1) * np.where(bars > -.25 * 1, .62, .12 if dn > .9 else .55); a[b] = quant(g, np.where((r < 26) & (BAY < 1.5 - r / 22), 1., 0.))[b]; lay(p, a)      # its bars throw long shadows, and they turn
    shut_(p.v, t, 95, 5, 0); t == 34 and setattr(p, 'fx', 14); t == 60 and setattr(p, 'fx', 12); return p
def escapes(t):
    """205: out, the whole length of it, and it comes down on both sides"""
    p = Pic(); u = t / 205.; z = -1. + 58 * (.30 * u + .70 * u ** 1.5); j = math.sin(t * .62); y = 1.75 + .16 * abs(j); v = View((.5 * math.sin(t * .11), y, z), (.25 * math.sin(t * .11 + .5), 2.35 - .15 * u, z + 9), 1.05, .10 * math.sin(t * .11 + .3))
    def tilt(s, i): d = i * 5 - z; q = np.clip((13.5 - d) / 13.5, 0, 1.3); return min(.62, 1.18 * q ** 2.1 * (.75 + .5 * hash3(i, s))) if hash3(i, s, 5) > .34 and t > 14 else .03 * q
    N3.nave(v, 62, tilt)
    for i, (a, b, c, d) in enumerate(rnd(4 * 60, 71).reshape(-1, 4)):                        # the vault, in pieces
        Z = 6 + i * 1.0; q = t - (Z - 12) / 62 * 230 - 20 * a
        if 0 < q < 80 and Z > z: h = 9.2 - .0062 * q * q; h = max(.3, h); v.box(((b - .5) * 8.5, h, Z), (.30 + .45 * c, .22 + .3 * d, .35 + .4 * a), about(V(a - .5, b - .5, c - .5) + .01, q * .07 * (h > .31)), .9)
    lamps = [(V(0, 2.5, z + 3.4), 1.25 + .1 * math.sin(t * .9), 4.4)]; L = v.light(.05, [], lamps, fog=.02); a = K3.dress(v, L, v.h); g = v.d @ V(0, 0, 1.); D = v.o + v.d * ((63 - z) / np.maximum(g, .01))[:, None]; dr = down(((np.abs(D[:, 0]) < 2.2) & (D[:, 1] < 4.6 - .5 * D[:, 0] ** 2) & (v.t > 61 - z)).astype(float)) > .5; a[dr] = LT; lay(p, a)      # and there is a door, and it is open
    x, yy, _ = v.dot((.9 * math.sin(t * .05), 3.5 + .25 * math.sin(t * .13), z + 6.2)); f = Flat(p.v, x, yy, .95, DK); owlet(f, (.9, .5, 0, -.5, -.2, .5)[t // 3 % 6], away=True); f.line = None; lamp_(f, 0, -8, t, .85)
    if t > 184: dissolve(p.v, (t - 184) / 20., LT, 2)
    t % 22 == 8 and setattr(p, 'fx', 9); t % 22 == 17 and setattr(p, 'fx', 4); p.shake = int(t > 10 and t % 22 < 14 and t % 2); t < 5 and dissolve(p.v, 1 - (t + .5) / 5); return p
LK = 1.2
def leaps(t):
    """145: across, with nothing underneath"""
    p = Pic(); v = p.v; mx, my, mr = 70 - 4 * t / 145., 27., 38.; r = np.hypot(X5 + .5 - mx, (Y5 + .5 - my) * 1.5); a = np.full(r.shape, DK, np.uint8); st = hash3(X5, Y5) < .012; a[st] = MD; a[(r < mr + 16) & (BAY < .7 * (1 - (r - mr) / 16))] = MD; a[r < mr] = LT
    for q, b, c in ((-15, -12, 7), (13, -20, 6), (20, 12, 8), (-22, 12, 6), (2, 24, 5)): z = (r < mr) & (np.hypot(X5 - mx - q, (Y5 - my) * 1.5 - b) < c); a[z & (BAY > .5)] = MD
    lay(p, a); u = t / 145.; s = np.zeros(r.shape, bool); lx = 34 - 52 * u; rx = 136 - 40 * u ** .8     # what she leaves breaks off; what she comes to is only a hill
    s |= (X5 < lx + 3 * np.sin(Y5 * .6)) & (Y5 > 39 + 26 * ease(20, 145, t) + (X5 // 4 % 2) * 1.6); h = (X5 > rx + (Y5 - 40) * -.55 + 1.5 * np.sin(Y5 * .7)) & (Y5 > 40); v[:ROWS][grow(s | h) & ~(s | h) & (r >= mr)] = MD; v[:ROWS][s | h] = DK; v[:ROWS][(s | h) & (BAY > .8)] = MD
    for i, (a_, b, c, d) in enumerate(rnd(4 * 16, 83).reshape(-1, 4)):                       # stones, slowly
        q = t - 6 - i * 2.0
        if q > 0: x = lx - 4 + a_ * 26 + q * .10 * (b - .2); y = 38 + b * 14 - q * .25 * c + q * q * .0045; k = 1.0 + 2.2 * d; m = (np.abs((X5 - x) * math.cos(q * .05 + i) + (Y5 - y) * 1.5 * math.sin(q * .05 + i)) < k) & (np.abs((Y5 - y) * 1.5 * math.cos(q * .05 + i) - (X5 - x) * math.sin(q * .05 + i)) < k * .8); v[:ROWS][grow(m) & (r >= mr)] = MD; v[:ROWS][m] = DK
    w = -.35 + .75 * u; x = 20 + 82 * u; y = 51 - 30 * u * (1 - u) - 1 * u; turn = .30 - .56 * u; f = Flat(v, x, y, LK, None, turn); hound(f, .2, leap=math.sin(u * 3), c=DK, d=DK, eye=HOT)
    q = lambda i: 1.6 * math.sin(i * .8 - t * .28)                                          # she lies along his back; hair, coat and light stream behind
    f.chain([(-6, 19)] + [(-9 - 3.2 * i, 19 + .5 * i + q(i) * .35 * i) for i in range(1, 7)], 3.2, .8, DK); f.chain([(-3, 21), (2, 23), (8, 26)], 3.0, 2.7, DK); f.rod((-3, 20), (-9, 14), 2.0, 1.5, DK); f.rod((-9, 14), (-14, 16), 1.5, 1.1, DK); ha = [(7, 30)] + [(5 - 3.0 * i, 30.6 + .3 * i + q(i + 2) * .32 * i) for i in range(1, 8)]; f.chain(ha, 3.9, .9, DK); f.chain(ha, 3.0, .4, HOT); f.rod((10, 29.2), (10.6, 29.6), 2.9, 2.7, DK); f.poly([(12.6, 31), (14.6, 29), (12.4, 28)], DK); f.rod((6, 25), (13, 24.4), 1.3, 1.1, DK); f.rod((7, 27), (15, 34.5), 1.3, 1.1, DK); f.rod((15, 34.5), (21, 37), 1.2, 1., DK); lamp_(f, 21.6, 37.4, t, 1.1, DK, HOT)
    for i in range(26):                                                                     # sparks, all along the way it came
        z = t - 1 - i * 2.2
        if z > 0: uu = z / 145.; tt = .30 - .56 * uu; xx = 20 + 82 * uu + LK * (21.6 * math.cos(tt) - 31 * math.sin(tt)); yy = 51 - 30 * uu * (1 - uu) - 1 * uu - LK * (21.6 * math.sin(tt) + 31 * math.cos(tt)) / 1.5; j = i * 2.2; (i + t // 2) % 3 and dots(v, xx + 2 * math.sin(i * 2.1), yy + .010 * j * j + math.sin(i), HOT)
    f = Flat(v, 112 - 12 * u, 8 + 3 * math.sin(t * .08), .62, None); owlet(f, (.9, .6, .1, -.4, -.2, .4)[t // 4 % 6], DK, DK); f.rod((-1.5, 5.8), (-1.5, 5.9), .9, .9, HOT); f.rod((1.5, 5.8), (1.5, 5.9), .9, .9, HOT)
    shut_(v, t, 145, 0, 6); t < 7 and dissolve(v, 1 - (t + 1) / 8., LT, 2); t == 2 and setattr(p, 'fx', 26); t in (26, 60, 96) and setattr(p, 'fx', 6); return p
def behind(t):
    """135: from the other side of the water.  Three stand there, and one light"""
    p = Pic(); v = View((-2.0 - .4 * t / 135, 4.6, -21.), (-2.8, 4.6, 0), 1.10); T0 = 6; moon = unit(V(.42, .40, 1)); up = -.030 * max(0, t - 70) - .0005 * max(0, t - 70) ** 2; K3.castle(v, 0., up, crumble(T0, way=-1)(t + 0)); K3.sea(v, t, moon=moon); lay(p, night(v, t, moon, sun=(.8, .5, -.3))); dust(p, v, t, T0 + 10, 26, 5); x = p.v
    y = 48 + 1.2 * np.sin(X5 * .12) - 4 * np.exp(-((X5 - 34) / 30.) ** 2); g = Y5 > y; x[:ROWS][grow(g) & ~g] = MD; x[:ROWS][g] = DK; x[:ROWS][g & (BAY > .84)] = MD; f = Flat(x, 22, 45.5, 1.22, DK); w = lambda i: .8 * math.sin(i * .9 - t * .2)      # she from behind, the hound sitting, the owl on her shoulder
    f.poly([(-5.5 + w(0) * .5, 1), (-3.2, 16), (-3.8, 28), (3.8, 28), (3.2, 16), (5.6 + w(1) * .5, 1)], MD); [f.rod((s * 1.8, 2), (s * 1.8, -3), 1.5, 1.4, LT) for s in (-1, 1)]; f.chain([(0, 34), (-.4, 30), (-1 + .3 * w(2), 25), (-1.6 + .8 * w(3), 20), (-2 + 1.2 * w(4), 15)], 4.0, 2.0, HOT); f.rod((0, 34), (0, 35), 3.7, 3.6, HOT); f.rod((3.6, 27), (7.6, 21), 1.5, 1.2, MD); lamp_(f, 7.8, 20.6, t, 1.05)
    f.rod((-6.2, 31.5), (-6.2, 28.5), 2.6, 2.2, LT); f.rod((-6.2, 34), (-6.2, 34.1), 2.5, 2.5, LT); [f.poly([(-6.2 + s * 2.4, 35), (-6.2 + s * 2.6, 38.4), (-6.2 + s * .6, 36.4)], LT) for s in (-1, 1)]
    f = Flat(x, 49, 46, 1.22, DK); f.chain([(-4, 1), (-9, 1.5), (-12, 4 + w(1))], 1.5, .7, LT); f.poly([(-6, -1), (-6.5, 5), (-3.4, 13), (0, 19), (4, 19), (5, 11), (6, -1)], LT); f.poly([(1.5, -1), (2.5, 9), (4.4, 15), (5, 11), (6, -1)], MD); f.rod((1.6, 21), (2.4, 21), 3.6, 3.2, LT); f.poly([(-1.6, 22), (-2.4, 28.5), (1, 24.4)], LT); f.poly([(2.8, 24.6), (4.8, 28.8), (5.4, 22.4)], LT)
    p.shake = int(4 < t < 100 and t % 4 == 1); t in (8, 30, 48, 70, 92) and setattr(p, 'fx', 9); t in (18, 58) and setattr(p, 'fx', 6); shut_(x, t, 135); return p
HOMES = []
def _homes():
    r = np.random.RandomState(12); L = []
    for i in range(54):
        d = 1 / (.055 + .70 * ((i + .5) / 54) ** 1.15); L.append((d * (((i * .618) % 1.) - .5 + .12 * (r.rand() - .5)) * 2.7, d, r.rand(), r.rand()))
    return L
HOMES = _homes()
def lone(v, f, t, k=1.):
    """she, with a little dark round her, so that she is seen"""
    z = Flat(v.copy(), 0, 0); z.x, z.y, z.k = f.x, f.y, f.k; q = walker(z, t / 26., t=t); lamp_(z, *q, t, k); v[:ROWS][grow(grow(z.all))] = DK; q = walker(f, t / 26., t=t); lamp_(f, *q, t, k)
def handed_on(t):
    """185: whoever asks for a light is given one"""
    p = Pic(); v = p.v; hz = 17; cam = 2.2 * ease(0, 185, t); a = np.full(X5.shape, DK, np.uint8); st = (hash3(X5, Y5, 1) < .035) & (Y5 < hz - 1); a[st & ((hash3(X5, Y5, 2) * 90 + t).astype(int) % 90 > 3)] = LT; a[st & (hash3(X5, Y5, 3) < .6)] = MD; m = 4.5 + 3 * np.sin(X5 * .045 + 1) + 1.6 * np.sin(X5 * .13); hl = (Y5 > hz - m) & (Y5 < hz); a[hl] = DK; a[(Y5 >= hz - m) & (Y5 < hz - m + 1)] = MD; g = Y5 >= hz; row = np.floor(Y5 - hz); D = 1 / np.maximum(.03, (Y5 - hz + .8) / 38.); wx = (X5 - 64) * D / 55.; wz = D + cam * .25; f_ = np.sin(wx * 1.8 + np.sin(wz * 1.3)) + np.sin(wz * 5.2 + wx * .4); a[g] = np.where((f_ > 1.25) & (BAY > .72), MD, DK)[g]
    rv = np.abs(wx - .9 * np.sin(wz * .55 + .6) - .2) < .16 + .10 * np.sin(wz * 1.7); a[g & rv] = MD; a[g & rv & (np.sin(X5 * .9 + row * 2.1 + t * .2) > .35)] = LT; lay(p, a); who = 24 + 118 * (t / 185.) ** 1.0
    for x, d, q, e in sorted(HOMES, key=lambda h: -h[1]):                                    # the houses, far ones first
        dd = d - cam * .10; k = 1 / dd; X0 = 64 + x * k * 50; Y0 = hz + k * 38; s = 24 + 145 * (min(1, (d / 14.)) ** .62) * (.80 + .3 * q) + abs(x) * 1.2 - 14; on = t > s; z = k * 11
        if not (-10 < X0 < 138) or Y0 > 62: continue
        if z < 1.6: on and dots(v, X0, Y0 - 1, HOT if e < .6 else LT); t < s + 6 and on and dots(v, X0, Y0 - 2, LT); continue
        w = max(1, z * .8); h = max(1, z * .62); q0, q1 = int(X0 - w), int(X0 + w) + 1; b0, b1 = int(Y0 - h), int(Y0) + 1; r = h * 1.0; m = (np.abs(X5 + .5 - X0) < (w + 1.2) * np.clip((Y5 - (b0 - r)) / r, 0, 1)) & (Y5 < b0) ; wall = (X5 >= q0) & (X5 < q1) & (Y5 >= b0) & (Y5 < b1); B = v[:ROWS]; B[grow(wall | m)] = DK; B[wall] = HOT if on else MD; on or B.__setitem__(wall & (BAY > .4), DK); B[m] = MD; on or B.__setitem__(m & (BAY > .6), DK); ww = max(1, int(w * .55)); hh = max(1, int(h * .5)); B[max(0, b0 + int(h * .3)):max(0, b0 + int(h * .3) + hh), max(0, int(X0 - ww / 2)):max(0, int(X0 - ww / 2) + ww)] = LT if on else DK
        if on and t - s < 7 and z > 2.2: rr = np.hypot(X5 - X0, (Y5 - Y0 + h) * 1.5); B[(np.abs(rr - (t - s) * (1 + z * .25)) < 1) & (B == DK)] = HOT
        if on and z > 3: [dots(v, X0 + w * .5 + math.sin(t * .07 + j + x) * (j * .3), b0 - r - 1 - j - (t // 3 % 2), MD) for j in range(0, 7, 2)]
    if t < 74:                                                                              # she goes from door to door
        u = t / 74.; x = -14 + 74 * u; f = Flat(v, x, 57, .95, DK); lone(v, f, t)
    elif t < 150: u = (t - 74) / 76.; k = .95 * (1 - .72 * u); f = Flat(v, 60 + 26 * u - 16 * u * u, 57 - 24 * u ** .7, k, DK); lone(v, f, t, 1.0 + u * .8)
    t in (24, 52, 80, 104, 124, 140, 152, 162) and setattr(p, 'fx', 5); shut_(v, t, 185, 6, 8); return p
def onwards(t):
    """morning, and a road; near things pass quickly and far things slowly, and nobody is in a hurry.  The sun stands where the moon stood when they leapt"""
    p = Pic(); p.css = 16; k = 1 if t >= 0 else ease(-130, -14, t); T1 = t / PAGE; sx, sy, sr = 68., 27 + 40 * (1 - k), 33.; r = np.hypot(X5 + .5 - sx, (Y5 + .5 - sy) * 1.5); th = np.arctan2((Y5 + .5 - sy) * 1.5, X5 + .5 - sx); ray = np.cos(th * 18 - PI2 * T1 * 3) > .1; a = np.where(BAY < np.clip(1.5 - r / (50 + 34 * k), 0, 1), HOT, DK).astype(np.uint8); a[ray & (r > sr + 3) & (BAY < 1.25 * k * (1 - (r - sr) / 44))] = LT; a[r < sr + 2.4] = HOT; a[r < sr] = LT
    for i, (q, b, c) in enumerate(((8, 5, 1), (60, 9, 2), (118, 3, 1), (150, 12, 2))): x = (q - T1 * 172 * c) % 172 - 22; m = (ell(x, b, 16 + 3 * (i % 3), 1.6) | ell(x + 8, b - 1.5, 9, 1.8) | ell(x - 9, b + .6, 10, 1.2))[:ROWS]; a[m] = LT; a[m & (r < sr + 2)] = HOT; a[np.roll(m, 1, 0) & ~m & (r > sr + 2)] = MD
    def ridge(base, amp, n, speed, c, edge, seed, pat=None):
        x = (X5 + T1 * speed * 128) * PI2 / 128; y = base + amp * (np.sin(x * n + seed) + .5 * np.sin(x * 2 * n + seed * 2.3) + .30 * np.sin(x * 5 + seed * 5)); m = Y5 > y; a[m] = c; e = m & ~np.roll(m, 1, 0); a[e] = edge
        if pat is not None: a[m & ~e & pat(X5 + T1 * speed * 128)] = DK
    ridge(38, 2.6, 1, 1, HOT, DK, 1.); ridge(42.5, 1.7, 1, 2, MD, DK, 2.2, lambda x: ((x.astype(int) + Y5.astype(int) * 3) % 8 < 1)); lay(p, a); v = p.v
    for i in range(6):                                                                      # trees, half way off
        x = (i * 64 + 22 * hash3(i) - T1 * 384) % 384 - 20
        if x < 150: h = 6 + 4 * hash3(i, 3); m = (ell(x, 42 - h, 3.6, 3.2) | ell(x - 2.2, 44 - h, 3., 2.4) | ell(x + 2.4, 43.6 - h, 3., 2.4))[:ROWS]; v[:ROWS][(np.abs(X5 - x) < .8) & (Y5 > 42 - h) & (Y5 < 46)] = DK; v[:ROWS][grow(m)] = DK; v[:ROWS][m] = MD; v[:ROWS][m & (X5 > x + .5) & (BAY > .5)] = LT
    a = v[:ROWS]; x_ = X5 + T1 * 128 * 6; y = 47.2 + .6 * np.sin(x_ * PI2 / 64); g = Y5 > y; a[g] = MD; a[g & (Y5 < y + 1.1)] = LT; a[g & (Y5 > y + 1.5) & ((x_.astype(int) * 7 + Y5.astype(int) * 13) % 32 < 4)] = DK; a[g & (Y5 > y + 3) & ((x_.astype(int) + Y5.astype(int) * 9) % 32 < 7)] = LT
    st = t / 24.; ex = -34 * (1 - ease(-120, -30, t)) if t < 0 else 0                       # they come into the picture, and stay in it
    def halo(f, c): z = f.all; o = grow(z) & ~z; v[:ROWS][o] = c
    f = Flat(v, 25 + ex * 2.4, 51.3, 1.06, None); hound_walk(f, st); f = Flat(v, 80 + ex * 3.2, 51.6, 1.16, DK); q = walker(f, st, c=MD, d=DK, skin=LT, hair=HOT, w=.6 * cyc(16, t), t=t); lamp_(f, *q, t * PI2 * 40 / PAGE / .9, 1.15); halo(f, DK)
    f = Flat(v, 108 + 4 * cyc(4, t) - ex * 1.5, 14 + 2.5 * cyc(6, t), .80, None); owlet(f, (.9, .6, .1, -.4, -.2, .4)[t // 4 % 6], DK, MD); moth(v, 40 + ex + 5 * cyc(8, t), 15 + 3 * cyc(12, t, 1), t)
    for i in range(4): x = (i * 96 + 30 * hash3(i, 7) - T1 * 1152) % 384 - 20; h = 6 + 4 * hash3(i, 8); x < 150 and [v.__setitem__(seg(x + j * 1.6, 57, x + j * (2.6 + .4 * cyc(12, t, i)), 57 - h + abs(j) * 1.4, 1.1), DK if j % 2 else HOT) for j in range(-3, 4)]      # grass right in front of us
    if t < -122: dissolve(v, (-t - 122) / 8., LT, 2)
    return p
def hound_walk(f, st):
    """he does not gallop now"""
    a = st * PI2; c, d = DK, MD; hip, chest = (-11, 15), (9, 15.5); w = lambda z: math.sin(a + z)
    def leg(x, y, z, col, back): th = .46 * w(z); kn = (.55 if back else -.25) + .5 * max(0, w(z + 1.9)) * (1 if back else 1); kx, ky = x + 7.4 * math.sin(th + (.12 if back else 0)), y - 7.4 * math.cos(th); fx, fy = kx + 7.2 * math.sin(th - kn), ky - 7.2 * math.cos(th - kn); f.rod((x, y), (kx, ky), 2.8 if back else 2.2, 1.4, col); f.rod((kx, ky), (fx, fy), 1.35, 1., col); f.rod((fx, fy), (fx + 1.8, fy), 1.1, .9, col)
    leg(-10, 14, 2.4, d, 1); leg(9, 14, .8, d, 0); f.chain([(-14, 17), (-18, 19 + w(0)), (-21, 23 + 1.5 * w(.6)), (-21, 27 + 2 * w(1.1))], 1.9, .8, c); f.chain([hip, (-1, 15.5), chest], 4.8, 5.8, c); f.rod((-4, 12.4), (5, 11.6), 2., 3., c); f.rod((10, 18), (15, 25), 4.4, 3.2, c); y = .5 * w(.5); f.rod((15.5, 27 + y), (18, 26.6 + y), 3.7, 3.1, c); f.rod((18, 26.2 + y), (24, 25 + y), 2.4, 1.6, c); f.rod((24.3, 25.7 + y), (24.4, 25.7 + y), 1., 1., MD); f.poly([(12.6, 29 + y), (11.6, 35 + y), (16.6, 30.2 + y)], c); f.poly([(14.8, 30 + y), (16, 35.4 + y), (18.2, 29.6 + y)], d); leg(-12, 14, -.7, c, 1); leg(7.5, 14, -2.3, c, 0); f.chain([(8, 22.5), (9.5, 19.5), (13, 19.5)], 1.5, 1.3, HOT); f.rod((19, 27.6 + y), (19.1, 27.6 + y), .85, .85, HOT)
CUTS3 = dict(out=[(in_her_eye, 110, [(4, 'IT HAS BURNED A HUNDRED YEARS'), (60, 'SO THAT SHE NEED NOT GO')]), (blows, 105, [(4, 'SHE BENDS OVER IT ...'), (66, 'AND THE LAST CANDLE IS OUT')]), (goes_dark, 135, [(8, 'NO WINDOW IS LIT ANY MORE')]), (freed, 229, [(8, 'THEY HAVE KEPT THEIR CANDLES'), (100, 'NOW THEY MAY GO, TOO')]),
    (falls3, 215, [(8, 'NOTHING TELLS IT TO STAND')  , (110, ' ')]), (sinks, 150, [(14, 'NO HAND WILL TOUCH THE BELL')]), (lambda t: dawn(t - 160), 160, [(16, 'AND THEN IT IS MORNING.'), (90, 'THE CASTLE NEVER HAD ONE.')]), (dawn, PAGE, [])],
    burn=[(warm3, 115, [(4, 'IT IS WARM. IT IS HERS.'), (62, 'WHY SHOULD SHE BE THE ONE TO GO?')]), (flown, 190, [(6, 'FOURTEEN CAN BE LIT AGAIN'), (110, 'AND THERE IS A CHAIR')]), (crowns, 125, [(6, 'A CASTLE WANTS A LORD')]), (court, 143, [(4, 'A LORD WANTS A COURT')]), (tears_loose, 215, [(6, 'THE SEA HAS HELD IT LONG ENOUGH'), (130, ' ')]), (swarm, 50, []), (lambda t: reigns(t - 110), 110, [(6, 'AND A LORD WANTS SOMEBODY'), (62, 'TO RING THE BELL')]), (reigns, PAGE, [])],
    carry=[(tells, 120, [(4, 'I RANG, SAYS THE LIBRARIAN'), (62, 'I WANTED TO KNOW HOW IT ENDS')]), (caged, 95, [(4, 'A FLAME NEED NOT GO OUT'), (54, 'IT CAN GO OUTSIDE')]), (escapes, 205, [(10, 'THE CASTLE WILL NOT HAVE IT')  , (120, 'RUN!')]), (leaps, 145, [(4, ' ')]), (behind, 135, [(6, 'NOTHING IS LEFT TO HOLD THEM')]), (handed_on, 184, [(10, 'WHOEVER ASKS FOR A LIGHT'), (96, 'IS GIVEN ONE')]), (lambda t: onwards(t - 130), 130, [(20, 'ONE CANDLE LIT THEM ALL')]), (onwards, PAGE, [])])
ENDS3 = dict(out=['MORNING. NOBODY RANG FOR IT.', 'ILSE VARR SLEEPS.'], burn=['THE CASTLE HAS A LORD AGAIN.', 'IT IS LISTENING FOR A BELL.'], carry=['THE CASTLE IS GONE.', 'ILSE VARR IS NOT.'])      # what the last page says, before her numbers
assert all(sum(q[1] for q in c) % 3 == 0 and c[-1][1] == PAGE and all(len(w) <= 32 for q in c for _, w in q[2]) for c in CUTS3.values())
def scene(f):
    def g(t):
        p = f(t)
        if p.css: p.v[:] = TURN[p.v]
        return p
    return g
def film(n): return [(scene(f), m) for f, m, _ in CUTS3[n]]
def lines(n):
    """-> what the panel says: (picture, words)"""
    o = []; a = 0
    for _, m, w in CUTS3[n]: o += [(a + i, s) for i, s in w] or [(a, ' ')]; a += m
    return o[:-1]
def shown(a): n, i, t = a; p = CUTS3[n][i][0](t); return (TURN[p.v[:ROWS]] if p.css else p.v[:ROWS]).astype(np.uint8), int(p.css > 0)
def look(which, per=6):
    from multiprocessing import Pool
    J = []
    for w in which:
        n, _, i = w.partition(':'); L = [int(i)] if i else range(len(CUTS3[n]))
        for q in L: m = CUTS3[n][q][1]; k = per * (3 if i else 1); J += [(n, q, int(m * (z + .5) / k)) for z in range(k)]
    with Pool(6) as q: R = q.map(shown, J, 1)
    K3.sheet(R, 'build/end_look.png', 6)
if __name__ == '__main__': os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); look(sys.argv[1:] or list(CUTS3))
