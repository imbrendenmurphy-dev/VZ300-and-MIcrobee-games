"""The paintings of the castle, wing by wing (castle.py has the plan), standing and turned over.   py tools/paint.py [wing ...] -> build/land.npz, build/wings/*.png
What is solid and what is painted come from the same cells (4 x 4 dots).  Each wing is painted four times: what differs is what moves (a piece at a time, when there is time: view.asm, living).  Flames flicker by themselves (arms.asm, flames).  Colours by their part: LT light, MD middle, DK dark, HOT blood and flame.
Standing: yellow, green, blue, red.  Turned: buff, cyan, magenta, orange.  HOT is never solid in the scenery except in a flame."""
import numpy as np, math, os, sys
from castle import *
import castle
from PIL import Image
W, H = 1024, 384                                                                            # a wing, in dots
MD, LT, DK, HOT = 0, 1, 2, 3; TURN = np.array([1, 0, 2, 3], np.uint8)          # turned over: light and middle change places in the second set of colours
PAL = [np.array([[48, 210, 0], [193, 229, 0], [76, 58, 180], [154, 50, 54]], np.uint8), np.array([[191, 200, 173], [65, 175, 113], [200, 78, 240], [212, 127, 0]], np.uint8)]
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); CHK = (Y + X) % 2 == 0; QTR = (Y % 2 == 0) & ((X + (Y % 4)) % 4 == 0); EIG = (Y % 4 == 0) & ((X + (Y % 8)) % 8 == 0); RND = np.random.RandomState(5).rand(H, W)
def noise(sx, sy, seed):
    r = np.random.RandomState(seed); g = r.rand(int(H / sy) + 3, int(W / sx) + 3); x, y = X / sx, Y / sy; i, j = x.astype(int), y.astype(int); f, e = x - i, y - j; f, e = f * f * (3 - 2 * f), e * e * (3 - 2 * e)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - e) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * e - .5
N1, N2 = noise(22, 12, 3), noise(7, 4, 6)
def edge(m): p = np.pad(m, 1, mode='edge'); return m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
def dots(m): return np.kron(m, np.ones((4, 4), bool)).astype(bool)
# ---------------------------------------------------------------- behind it all
def lancet(x, y0, y1, w):
    """a pointed window round x, from y0 (its tip) to y1, w dots to each side"""
    d = np.abs(X - x); k = np.clip((Y - y0) / (w * 1.5), 0, 1); return (d < w * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1))) & (Y >= y0) & (Y < y1)
def stars(v, m, moon, ph=0):
    v[m] = DK; v[m & (RND > .988) & ((RND * 9000).astype(int) % 5 != ph)] = LT; v[m & (RND > .976) & (RND < .982)] = MD
    for cx, cy, r in moon:
        d = np.hypot(X - cx, (Y - cy) * 1.5) / r; q = m & (d < 1); v[q] = LT; v[q & (N1 > .12) & CHK] = MD; v[q & (np.hypot(X - cx + r * .35, (Y - cy) * 1.5 + r * .3) / r > 1) & CHK] = MD;
        for kx, ky, kr in [(-.4, -.3, .16), (.1, -.55, .1), (.25, .1, .2), (-.25, .4, .12), (.5, -.2, .09)]: k = np.hypot(X - cx - kx * r, (Y - cy) * 1.5 - ky * r) / r; v[q & (np.abs(k - kr) < .025) & (X + Y < cx + cy + kx * r + ky * r / 1.5 + 2)] = MD; v[q & (k < kr) & QTR] = MD
        h = m & (d >= 1) & (d < 1.45); v[h & QTR] = MD
        c = m & (d < 1.3) & (np.sin((X + ph * 16) * 2 * np.pi / 64 + np.sin(Y * .3) * 1.7) + np.sin(Y * .55) > .85); v[c] = DK; v[c & QTR] = MD              # clouds go by
FLAME = ["""
..h.
..h.
.hh.
.hs.
.ss.
..s.""", """
....
.h..
.hh.
..hh
.sh.
..s.""", """
...h
..h.
..hh
.hh.
.hs.
..s."""]
FLAME = [[l for l in f.split('\n') if l] for f in FLAME]; FLAMES = []
def flame(v, a, b):
    """on a wick at column a (a multiple of 4), its foot above row b"""
    assert a % 4 == 0, a; v[b - 6:b, a - 4:a + 4] = DK; FLAMES.append((a - 4, b - 6))
    for j, l in enumerate(FLAME[0]):
        for i, c in enumerate(l):
            if c != '.': v[b - 6 + j, a - 2 + i] = dict(h=HOT, s=LT)[c]
def candle(v, x, y, arms=1, tall=20):
    v[y - tall:y, x] = LT; v[y - 1, x - 3:x + 4] = LT; v[y - 2, x - 1:x + 2] = LT
    for i in range(-arms, arms + 1):
        a = x + i * 8; b = y - tall - (0 if i else 3)
        if i: v[y - tall + 3, min(x, a):max(x, a) + 1] = LT; v[b:b + 4, a] = LT
        flame(v, a, b)
LIBRARIAN = (600, 272)
OWL = """
..s............s
..ss..........ss
..sis........sis
..siisssssssiiis
..siiiiiiiiiiiis
.siissssiissssiis
.sisoooossooooSis
.sisosossososoSis
.sisoooossooooSis
.siissssiissssiis
.siiiiihhhhiiiiis
..siiiiihhiiiiis
..siisiiiiiisiis
.siiiiisiisiiiiis
.siisiiiiiiiisiis
.sioiiisiisiiiois
.siooiiiiiiiioois
.siooiisiisiioois
..siooiiiiiioois
...siiiiiiiiiis
....ssihhihhss"""
def librarian(v, ph):
    """an owl in spectacles behind a desk of books"""
    x, y = LIBRARIAN; v[y - 38:y, x - 17:x + 18] = DK
    for j, l in enumerate(q for q in OWL.split('\n') if q):
        for i, c in enumerate(l):
            if c != '.': v[y - 32 + j, x - 8 + i + (1 if ph == 3 and j < 11 else 0)] = dict(s=LT, S=LT, i=MD, o=DK, h=HOT)[c] if not (ph == 2 and j in (6, 7) and c in 'os' and 3 < i < 14) else MD
    v[y - 11:y - 9, x - 16:x + 17] = LT; v[y - 9:y, x - 14:x + 15] = MD; v[y - 7:y - 1, x - 12:x + 13] = DK; v[y - 5:y - 3, x - 2:x + 3] = LT
    v[y - 13:y - 11, x + 8:x + 16] = MD; v[y - 15:y - 13, x + 9:x + 15] = LT; v[y - 13:y - 11, x - 15:x - 8] = LT
ORGAN = (600, 176)                                                                          # the way up to the loft: its middle, its floor
def organ(v, ph):
    x, y = ORGAN
    for i in range(9):                                                                      # pipes; they breathe
        a = x - 18 + i * 4; h = (31, 34, 38, 42, 46, 42, 38, 34, 31)[i]; v[y - h - 1:y, a:a + 4] = DK; v[y - h:y - 12, a + 1:a + 3] = MD; v[y - h:y - 12, a + 1] = LT; v[y - h, a + 1:a + 3] = LT; k = y - h + 5 + (i + ph) % 4; v[k:k + 2, a + 1:a + 3] = DK
    v[y - 17:y, x - 9:x + 9] = DK; v[y - 17, x - 7:x + 7] = LT; v[y - 16:y, [x - 9, x + 8]] = LT; v[y - 15:y, x - 7:x + 7][CHK[y - 15:y, x - 7:x + 7]] = HOT
    v[y - 12:y - 10, x - 20:x - 9] = LT; v[y - 12:y - 10, x + 9:x + 20] = LT; v[y - 10:y, x - 19:x - 9] = MD; v[y - 10:y, x + 9:x + 19] = MD; v[y - 8:y, x - 17:x - 11] = DK; v[y - 8:y, x + 11:x + 17] = DK
def cog(v, m, gx, gy, r, n, ph, way):
    t = np.arctan2((Y - gy) * 1.5, X - gx) * n + way * ph * np.pi / 2; p = np.hypot(X - gx, (Y - gy) * 1.5); q = m & (p < r + 4 * (np.sin(t) > 0)); v[q] = DK; v[q & QTR] = MD; v[edge(q) & m] = MD
    v[q & (np.abs(p - r * .72) < 1.2)] = MD; h = q & (p < r * .62) & (p > r * .36) & (np.sin(t) > .1); v[h] = MD; v[q & (p < r * .2)] = LT; v[q & (p < r * .1)] = DK
# ---------------------------------------------------------------- the rooms of the other wings.  m: the room; a, b, c, d: its place in dots; x, y: from its corner; ph: which of the four paintings
def column(v, m, p, w=6, foot=True):
    """a column round x = p"""
    q = m & (np.abs(X - p) < w); v[q] = DK; v[q & (np.abs(X - p + w - 1) < 1)] = LT; v[q & (X - p > 2 - w) & (X - p < 0) & CHK] = MD; v[q & (X - p >= w - 2)] = MD
def blob(v, rows, x, y, flip=False, key=dict(s=LT, i=MD, o=DK, h=HOT)):
    """a small drawing, its feet's middle at x, y"""
    for j, l in enumerate(rows):
        for i, ch in enumerate(l[::-1] if flip else l):
            if ch != '.' and 0 <= y - len(rows) + j < H and 0 <= x - len(l) // 2 + i < W: v[y - len(rows) + j, x - len(l) // 2 + i] = key[ch]
def art(t): return [l for l in t.split('\n') if l]
def clockwork(v, m, a, b, c, d, ph):
    v[m & EIG & (N1 > -.1)] = MD; r = np.random.RandomState(a + b); n = 0
    for gy in range(b + 22, d - 8, 44):
        for gx in range(a + 26 + (n % 2) * 26, c - 12, 62): cog(v, m, gx + r.randint(-6, 7), gy + r.randint(-5, 6), r.randint(17, 33), 10 + 2 * r.randint(0, 3), ph, 1 if (gx // 62 + n) % 2 else -1)
        n += 1
    for px in range(a + 90, c - 60, 150):                                                   # pendulums, out of step
        L = min(d - b - 26, 90); t = (0, .28, 0, -.28)[(ph + px // 150) % 4]; ex, ey = px + L * np.sin(t), b + L * np.cos(t); u = np.clip((Y - b) / max(1, ey - b), 0, 1); q = m & (np.abs(X - px - u * (ex - px)) < 1) & (Y < ey); v[q] = MD; q = m & (np.hypot(X - ex, (Y - ey) * 1.5) < 8); v[q] = DK; v[q & CHK] = MD; v[edge(q)] = LT
def dial(v, m, cx, cy, ph):
    """the great clock, asleep: its guardian's own face (tools/escapement.py)"""
    p = np.hypot(X - cx, (Y - cy) * 1.5); t = np.arctan2((Y - cy) * 1.5, X - cx); q = m & (p < 66); v[q] = DK; fr = (t * 16 / (2 * np.pi) + ph / 4) % 1; q = m & (p < 56 + 8 * np.clip(1 - fr * 1.5, 0, 1)); v[q] = MD; v[m & (p < 53)] = DK; v[m & (p < 51)] = LT; v[m & (p < 49.5)] = DK; v[m & (p < 49) & CHK] = MD
    v[m & (p < 47) & (p > 41) & (np.abs((t / (2 * np.pi) * 12 + .5) % 1 - .5) < .07)] = LT
    for s in (-1, 1):
        q = m & (np.abs(X - cx - s * 17) < 9) & (np.abs(Y - cy + 7 - ((X - cx - s * 17) / 9) ** 2 * -2.5) < 1.1); v[q] = LT; q = m & (np.abs(X - cx - s * 17) < 9) & (np.abs(Y - cy + 13 + s * 0 - (X - cx - s * 17) * s * -.12) < .9); v[q] = DK       # shut
        A = np.radians(104 + (0, 3, 0, -3)[ph]); U = (X - cx) * s * np.sin(A) - (Y - cy - 8) * 1.5 * np.cos(A); V = np.abs((X - cx) * s * np.cos(A) + (Y - cy - 8) * 1.5 * np.sin(A)); q = m & (U > 0) & (U < 45) & (V < np.where(U < 28, 2, np.minimum((U - 28) * 1.2 + 2, (46 - U) * .7))); v[grow_(q) & m] = DK; v[q] = LT
    v[m & (p < 200) & (np.hypot(X - cx, (Y - cy - 3) * 1.5) < 5)] = DK; v[m & (np.hypot(X - cx, (Y - cy - 3) * 1.5) < 3)] = MD; q = m & (np.abs(X - cx) < 13) & (np.abs(Y - cy - 18) < 1.2); v[q] = DK
def finer(draw):
    """draw(picture) as in a guardian's film, but on a grid twice as fine -> 104 x 256 colours, 9 where there is nothing"""
    import organist as O, lastwaltz as L, prompter as R, gardener as A, ossuary as B, drowned as C, cook as E, gargoyle as G, lord as N; keep = [(g, n, getattr(g, n)) for g in (O, L, R, A, B, C, E, G, N) for n in ('X', 'Y', 'W', 'H', 'CH', 'QT')]; h, w = 104, 256; q, p = np.mgrid[0:h, 0:w]
    for g in (O, L, R, A, B, C, E, G, N): g.X, g.Y = p / 2, q / 2; g.W, g.H = w, h; g.CH = (p + q) % 2 == 0; g.QT = (q % 2 == 0) & ((p + q % 4) % 4 == 0)
    s = O.Pic.__new__(O.Pic); s.v = np.full((h, w), 9, np.uint8); s.weak = None; s.harm = []; s.fx = s.shake = 0; draw(s, L, R, A, B, C, E); [setattr(g, n, o) for g, n, o in keep]; return s.v, p, q
def hostess(v, m, cx, floor, ph):
    """the Last Waltz (tools/lastwaltz.py) before she is woken: a gown on nobody, as it seems, twice as tall as in the fight.  Now and then it opens its eyes"""
    s, p, q = finer(lambda s, L, R, A, B, C, E: L.draw(s, dict(L.IDLE, eye=float(ph == 3), y=17, lx=48, ly=34, rx=80, ry=34, fan=0, lean=(0, 1, 0, -1)[ph]), 0, 1))
    a = v[floor - 104:floor, cx - 128:cx + 128]; k = s != 9; o = np.array([DK, MD, DK, MD], np.uint8)[np.minimum(s, 3)]; o[(s == HOT) & ((p + q) % 2 == 0)] = DK; o[(s == MD) & (q % 2 == 0) & (p % 4 == q % 4)] = MD; a[k] = o[k]
def moonface(v, cx, cy, ph):
    """the Prompter (tools/prompter.py) asleep: he plays the moon"""
    s, p, q = finer(lambda s, L, R, A, B, C, E: R.face(s, 64, 26, dict(R.IDLE, eye=float(ph == 3), jaw=(0, 1, 2, 0)[ph]), 0)); y, x = cy - 50, cx - 128; k = s[max(0, -y):, max(0, -x):] != 9; a = v[max(0, y):y + 104, max(0, x):x + 256]; a[k] = np.array([MD, LT, DK, MD], np.uint8)[np.minimum(s, 3)][max(0, -y):, max(0, -x):][k]
def outside(v, cx, top, ph):
    """the Gardener's Wife (tools/gardener.py) looking in, asleep on her feet, before the iron is painted over her"""
    s, p, q = finer(lambda s, L, R, A, B, C, E: A.face(s, 64, 26, dict(A.IDLE, eye=float(ph == 3), jaw=(0, 0, 1.5, 0)[ph]), ph * 6)); s[90:] = 9; a = v[top:top + 104, cx - 128:cx + 128]; k = s != 9; o = np.array([MD, LT, DK, MD], np.uint8)[np.minimum(s, 3)]; o[(s == MD) & ((p + q) % 2 == 0)] = DK; a[k] = o[k]
def bonehouse(v, cx, top, ph):
    """the Ossuary (tools/ossuary.py), put away and quiet; but listen"""
    def draw(s, L, R, A, B, C, E): s.__class__ = B.Pic; B.body(s, dict(B.IDLE, eye=float(ph == 3), y=23, lx=34, rx=94, ly=32, ry=32), ph * 6)
    s, p, q = finer(draw); s[102:] = 9; a = v[top:top + 104, cx - 128:cx + 128]; k = s != 9; o = np.array([MD, MD, DK, HOT], np.uint8)[np.minimum(s, 3)]; o[(s == MD) & ((p + q) % 2 == 0)] = DK; e = (s == LT) & ~np.vstack([np.zeros((1, 256), bool), (s == LT)[:-1]]); o[e & (p % 2 == 0)] = LT; a[k] = o[k]
def sunken(v, cx, top, ph):
    """the Drowned (tools/drowned.py) at the bottom of the pool, before the water is painted over him; his chin is on the pillar"""
    def draw(s, L, R, A, B, C, E): C.face(s, 64, 16, dict(C.IDLE, eye=float(ph == 3), jaw=(0, 0, 1.5, 0)[ph]), ph * 6)
    s, p, q = finer(draw); s[100:] = 9; a = v[top:top + 104, cx - 128:cx + 128]; k = s != 9; a[k] = np.array([MD, LT, DK, HOT], np.uint8)[np.minimum(s, 3)][k]
def perched(v, cx, top, ph):
    """the Gargoyle (tools/gargoyle.py), stone, on the wall before the moon, under the ledge with his candle"""
    import gargoyle as G; s, p, q = finer(lambda s, *_: G.face(s, 64, 26, dict(G.IDLE, eye=float(ph == 3), look=0, wing=0, stone=1), 0)); s[102:] = 9; a = v[top:top + 104, cx - 128:cx + 128]; k = s != 9; a[k] = np.array([MD, LT, DK, HOT], np.uint8)[np.minimum(s, 3)][k]; e = (s == LT) & ((p + q) % 2 == 0); a[e] = MD
def enthroned(v, cx, top, ph):
    """the Lord (tools/lord.py) asleep, on the turned castle's floor: in the standing one he hangs from the roof"""
    import lord as N
    def draw(s, *_): N.face(s, 64, 28, dict(N.IDLE, eye=float(ph == 3), lit=0), 0); N.hand(s, 40, 44, 1, 0, 0); N.hand(s, 88, 44, -1, 0, 0)
    s, p, q = finer(draw); s[102:] = 9; s = s[:104][::-1]; a = v[top:top + 104, cx - 128:cx + 128]; k = s != 9; a[k] = np.array([MD, LT, DK, HOT], np.uint8)[np.minimum(s, 3)][k]; e = (s == LT) & ((p + q) % 2 == 0); a[e] = MD
def flat(draw):
    """draw(picture) as in a guardian's film, dot for dot -> 56 x 128 colours, 9 where there is nothing"""
    import organist as O; s = O.Pic.__new__(O.Pic); s.v = np.full((56, 128), 9, np.uint8); s.weak = None; s.harm = []; s.fx = s.shake = 0; draw(s); return s.v
def hung(v, cx, cy, ph):
    """the Portrait (tools/portrait.py), where it has hung for a hundred years: behind the ledge with its candle.  Its eyes follow whoever goes by"""
    import portrait as N; s = flat(lambda s: N.face(s, 64, 26, dict(N.IDLE, look=(0, -1.2, 0, 1.2)[ph]), 0, 0)); a = v[cy - 26:cy + 24, cx - 64:cx + 64]; k = s[:50] != 9; a[k] = s[:50][k]
def filed(v, cx, top, ph):
    """the Index (tools/index.py) asleep, on the turned library's floor: in the standing one it hangs from the roof"""
    import index as N; s = flat(lambda s: N.face(s, 64, 27, dict(N.IDLE, eye=float(ph == 3), mad=0), 0))[:52][::-1]; a = v[top:top + 52, cx - 64:cx + 64]; k = s != 9; a[k] = s[k]
def larder(v, cx, top, ph):
    """the Cook (tools/cook.py), asleep on his feet between two fires, behind the shelf with his candle"""
    s, p, q = finer(lambda s, L, R, A, B, C, E: E.face(s, 64, 32, dict(E.IDLE, eye=float(ph == 3), jaw=(0, 1, 2.4, 1)[ph], puff=(0, 0, 1.5, 0)[ph]), 0)); s[102:] = 9; a = v[top:top + 104, cx - 128:cx + 128]; k = s != 9; o = np.array([DK, MD, DK, HOT], np.uint8)[np.minimum(s, 3)]; o[(s == MD) & ((p + q) % 2 == 0)] = MD; e = (s == LT) & ~np.vstack([np.zeros((1, 256), bool), (s == LT)[:-1]]); o[e] = LT; a[k] = o[k]
def grow_(m): p = np.pad(m, 1); return p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
def sky(v, m, a, b, c, d, x, y, ph):
    stars(v, m, [(a + (c - a) * 3 // 4, b + 44, 40)] if c - a > 300 else [], ph); t = d - 20 - 10 * np.floor(noise(23, 400, 11) * 5) - ((X // 6) % 3 == 0) * 4; q = m & (Y > t); v[q] = DK; v[q & QTR] = MD; v[m & (np.abs(Y - t) < 1)] = MD
    for i, sx in enumerate(range(a + 40, c - 30, 96)):                                      # far towers, a light or two still in them
        w = 5 + i * 5 % 6; sy = d - 52 - i * 7 % 20; q = m & (np.abs(X - sx) < w) & (Y > sy); v[q] = DK; v[q & CHK & (X > sx)] = MD; v[edge(q) & m] = MD; s = m & (Y <= sy) & (Y > sy - w * 2.4) & (np.abs(X - sx) < (Y - sy + w * 2.4) * .45); v[s] = DK; v[edge(s) & m] = MD
        lit = (i + ph) % 4 != 0; v[sy + 6:sy + 9, sx - 1:sx + 1] = HOT if lit else MD; v[sy + 6, sx - 1:sx + 1] = LT if lit else MD
def tower(v, m, a, b, c, d, x, y, ph):
    br = (y % 8 < 1) | ((x + (y // 8 % 2) * 8) % 16 < 1); v[m & br & (N1 > .02) & CHK] = MD
    for i, cx in enumerate(range(a + 36, c - 20, 56)):
        for sy in range(b + 18, d - 40, 52): f = lancet(cx, sy, sy + 30, 8) & m; q = lancet(cx, sy + 3, sy + 28, 5) & m; v[f] = LT; v[q] = DK; v[q & (RND > .95)] = LT; v[q & (np.abs(X - cx) < 1)] = MD; g = q & (np.sin(Y * .5 + X * .2 + ph * np.pi / 2) > .93); v[g] = MD
THRONE_ = art("""
.......ss.......
......shhs......
..s...shhs...s..
..ss.shhhhs.ss..
..sisshhhhssis..
..siihhhhhhiis..
..siihhsshhiis..
..siihshhshiis..
..siihhsshhiis..
..siihhhhhhiis..
..siihhhhhhiis..
..siihhhhhhiis..
ssssihhhhhhissss
siisihhhhhhisiis
siisssssssssssis
siissiiiiiissiis
sss.sssssssss.ss
s...siiiiiis...s""")
def throne(v, m, a, b, c, d, x, y, ph):
    v[m & EIG & (N1 > .02)] = MD
    for i, p in enumerate(range(a + 20, c, 72)):
        column(v, m, p, 8); q = m & (np.abs(X - p) < 11) & ((y < 5) | (Y > d - 7)); v[q] = MD; v[q & ((y == 4) | (Y == d - 6))] = LT
        cx = p + 36
        if cx > c - 20: continue
        o = np.round(2 * np.sin(ph * np.pi / 2 + i + Y * .09) * np.clip(y / (d - b), 0, 1)); L = min(d - b - 40, 92); q = m & (np.abs(X - cx - o) < 13) & (y > 8) & (y < L - np.abs(X - cx - o)); v[q & CHK] = HOT; v[q & ~CHK] = DK; v[edge(q) & m] = LT      # long banners, a crowned eye
        k = np.hypot(X - cx - o, (y - L * .42) * 1.4); v[q & (np.abs(k - 8) < 1)] = LT; v[q & (k < 3)] = LT
def stage(v, m, a, b, c, d, x, y, ph):
    v[m] = DK; q = m & (y > 14) & (Y < d - 40); v[q & (RND > .985)] = LT; k = np.hypot(X - a - (c - a) * .6, (y - 60) * 1.5) / 30; v[q & (k < 1)] = LT; v[q & (k < .8) & CHK] = MD; v[q & (np.abs(k - 1.12) < .05)] = MD      # a paper moon
    v[q & (np.abs(X - a - (c - a) * .6) < 1) & (y < 40)] = MD
    for i in range(4): t = d - 34 + i * 8 + 3 * np.sin((X + (ph * 6 if i % 2 else -ph * 6)) * 2 * np.pi / 24); q = m & (Y > t) & (Y < t + 9); v[q] = DK; v[q & (Y < t + 2)] = LT if i == 1 else MD; v[q & (Y > t + 3) & QTR] = MD                             # and a sea of painted boards
    for i in range(0, 2):                                                                  # the curtain, drawn to the sides
        q = m & ((X < a + 26 - y * .06) if i == 0 else (X > c - 26 + y * .06)); f = ((X + i * 3 + (ph == 2)) // 2) % 4; v[q] = np.where(CHK, HOT, DK)[q]; v[q & (f == 0)] = DK; v[q & (f == 2) & CHK] = LT
    v[m & (y < 14) & CHK] = HOT; v[m & (y >= 12) & (y < 14)] = LT
def stalls(v, m, a, b, c, d, x, y, ph):
    v[m & EIG & (N1 > 0)] = MD
    for lv, by in enumerate(range(b + 50, d - 60, 56)):                                    # boxes, and who is still sitting in them
        for i, cx in enumerate(range(a + 30, c - 20, 58)):
            f = m & (np.abs(X - cx) < 19) & (Y > by - 26) & (Y < by + 10) & (((X - cx) / 19) ** 2 + ((Y - by) / 26) ** 2 < 1.02); v[f] = DK; v[edge(f) & m] = MD; q = m & (np.abs(X - cx) < 21) & (Y >= by + 2) & (Y < by + 11); v[q] = DK; v[q & CHK] = HOT; v[q & (Y == by + 2)] = LT; v[q & (Y == by + 10)] = MD
            for k in (-8, 7):
                if (i * 3 + lv + k) % 3: v[by - 7:by + 2, cx + k - 2:cx + k + 3] = MD; v[by - 5, [cx + k - 1, cx + k + 1]] = LT if (i + lv + ph + k) % 4 else DK
    for i, sx in enumerate(range(a + 40, c - 10, 14)):                                     # the stalls themselves: rows of backs, some of them taken
        v[d - 11:d, sx:sx + 10] = DK; v[d - 11, sx + 1:sx + 9] = MD; v[d - 10:d, [sx, sx + 9]] = MD; v[d - 8:d - 1, sx + 2:sx + 8][CHK[:7, :6]] = HOT
        if i % 3 == 1: v[d - 17:d - 11, sx + 3:sx + 8] = MD; v[d - 18, sx + 4:sx + 7] = MD; v[d - 15, [sx + 4, sx + 6]] = LT if (i // 3 + ph) % 4 else MD
def salon(v, m, a, b, c, d, x, y, ph):
    dm = (np.abs((x + (y // 12 % 2) * 6) % 12 - 6) + np.abs(y % 12 - 6)) == 5; v[m & dm & (N1 > -.12) & (Y < d - 18) & CHK] = MD; v[m & (Y == d - 18)] = MD; e = m & (Y > d - 16) & (Y < d - 3) & (x % 30 > 3) & (x % 30 < 26); v[edge(e)] = MD
    for i, cx in enumerate(range(a + 44, c - 24, 76)):                                      # mirrors; what is in them is not always what is before them
        cy = d - 38; k = ((X - cx) / 13) ** 2 + ((Y - cy) / 16) ** 2; q = m & (k < 1.25); v[q] = LT; v[q & (k < 1)] = DK; s = q & (k < .9) & ((X + Y * 2 - ph * 9 + i * 20) % 36 < 5); v[s] = MD; v[m & (np.abs(X - cx) < 5) & (Y > cy - 21) & (Y < cy - 16)] = MD
        if (i + ph) % 4 == 0: v[cy - 4:cy + 9, cx - 3:cx + 4] = MD; v[cy - 9:cy - 3, cx - 2:cx + 3] = MD; v[cy - 7, [cx - 1, cx + 1]] = HOT
DANCE1, DANCE2 = art("""
....ii...ii....
...iiii.iisi...
...isii.iiii...
....ii...ii....
...iiiisiiii...
..iiisiiiiiii..
..iiiisiiiii...
...iii..iiii...
...iii..iiii...
..iiiii.iiii...
..iisiii.iii...
.iiiisii.ii.i..
.iisiiiii.i.i..
iiiiisiii.i..i.
iisiiiisi.i..i.
iiiiiiiii.ii.ii"""), art("""
.....ii.ii.....
....iiiiisi....
....isiiiii....
.....ii.ii.....
....iiisiii....
...iiisiiiii...
...iiiisiiii...
....iii.iii....
....iiiiiii....
...iiiiiiii....
...iisiiiii....
..iiiisiii.i...
.iiisiiiii.i...
.iiiiisiii.i...
iiisiiiisi..i..
iiiiiiiiiii.ii.""")
def ball(v, m, a, b, c, d, x, y, ph):
    v[m & EIG & (N1 > -.02)] = MD
    for i, cx in enumerate(range(a + 40, c, 80)):
        w = lancet(cx, b + 40, d - 40, 18) & m; f = lancet(cx, b + 35, d - 37, 22) & m; v[f] = DK; v[edge(f)] = LT; v[f & ~w & lancet(cx, b + 37, d - 38, 20) & CHK] = MD; stars(v, w, [], ph); v[w & (np.abs(X - cx) < 1)] = MD; v[w & (y % 24 < 1)] = MD
        column(v, m, cx + 40, 7); v[m & (np.abs(X - cx - 40) < 10) & ((y < 5) | (Y > d - 6))] = MD
        if cx + 40 < c: v[m & (np.abs(y - 26 + ((X - cx - 0) / 40) ** 2 * 12) < 1) & (np.abs(X - cx) < 40)] = MD
    v[m & (Y >= d - 34) & (Y < d - 32)] = MD
    for i, sx in enumerate(range(a + 30, c - 30, 54)):                                      # the dancers: round and round, a step for each painting
        k = (ph + i) % 4; blob(v, DANCE1 if k % 2 else DANCE2, sx + (0, 5, 8, 4)[k], d - 6 - (k == 1), k > 1, dict(i=MD, s=LT))
LEAF = art("""
...s...
..sis..
.siiis.
.siiis.
siisiis
.siiis.
..sis..
...i...
...i...""")
def glass(v, m, a, b, c, d, x, y, ph):
    stars(v, m, [(a + (c - a) // 3, b + 50, 34)] if c - a > 300 else [], ph); mid = (a + c) / 2
    if a == 792: outside(v, a + (c - a) // 2, b + 4, ph)
    for p in range(a, c + 1, 48): v[m & (np.abs(X - p - (mid - p) * .22 * np.clip(1 - y / 90., 0, 1) ** 2) < 1)] = MD                                                   # iron ribs, leaning together
    v[m & (y % 32 < 1)] = MD; v[m & (y % 96 == 32)] = LT; r = np.random.RandomState(a)
    for i in range((c - a) // 11):                                                          # and everything that has grown since
        px = a + 4 + i * 11; ht = r.randint(18, 76); s = ph * np.pi / 2 + i * 1.3
        for j in range(0, ht, 1):
            q = int(round(px + 5 * np.sin(j * .07 + i) + 2.2 * (j / ht) * np.sin(s)))
            if a + 4 < q < c - 5 and d - 1 - j > b: v[d - 1 - j, q] = MD
            if j % 9 == 5 and a + 8 < q < c - 9: k = 1 if j // 9 % 2 else -1; v[d - 1 - j, q:q + 5 * k:k] = MD; v[d - 2 - j, q + 2 * k:q + 5 * k:k] = MD
        if a + 8 < q < c - 9 and ht > 40 and d - ht > b + 4: blob(v, LEAF, q, d - ht + 5, False, dict(s=MD, i=HOT if i % 3 == 0 else DK)); v[d - ht, q] = LT
def roots(v, m, a, b, c, d, x, y, ph):
    v[m & QTR & (N2 > .18)] = MD; v[m & (N1 > .22) & CHK] = MD
    for i, px in enumerate(range(a + 10, c - 10, 23)):                                      # roots, feeling about
        L = 18 + i * 37 % 40; o = 5 * np.sin(y * .11 + i * 2) + 2 * (y / L) * np.sin(ph * np.pi / 2 + i); q = m & (y < L) & (np.abs(X - px - o) < 1 + 3 * np.clip(1 - y / L, 0, 1)); v[q] = MD; v[q & (np.abs(X - px - o + 1) < 1)] = DK
    for i, px in enumerate(range(a + 26, c - 16, 61)):                                      # things that shine by themselves
        h = 5 + i % 3 * 3; v[d - h:d, px:px + 2] = MD; q = m & (np.hypot(X - px - .5, (Y - d + h) * 1.7) < 6) & (Y < d - h + 1); v[q] = LT if (i + ph) % 4 else MD; v[q & CHK & (Y > d - h - 2)] = DK
def cistern(v, m, a, b, c, d, x, y, ph):
    v[m & EIG & (N1 > .05)] = MD
    for i, p in enumerate(range(a + 30, c + 30, 88)):
        arch = m & (np.abs(np.hypot(X - p - 44, (np.maximum(0, 46 - y)) * 1.2) - 40) < 1.6) & (y < 46); v[arch] = MD; v[m & (np.abs(np.hypot(X - p - 44, (np.maximum(0, 46 - y)) * 1.2) - 36) < .8) & (y < 46) & CHK] = LT; column(v, m & (y > 40), p, 7); v[m & (np.abs(X - p) < 10) & (np.abs(y - 41) < 2)] = MD
    for i, p in enumerate(range(a + 20, c - 8, 37)):                                        # it drips
        yy = b + (i * 13 + ph * (d - b) // 4) % max(1, d - b - 6); v[yy:yy + 4, p] = np.where(m[yy:yy + 4, p], LT, v[yy:yy + 4, p]); v[b:b + 3, p - 1:p + 2] = MD
POT = art("""
...i...
...i...
..iii..
.i...i.
sssssss
siiiiis
siiiiis
siiiiis
.siiis.""")
def kitchen(v, m, a, b, c, d, x, y, ph):
    t = m & (Y > d - 46) & ((y % 10 < 1) | ((x + (y // 10 % 2) * 6) % 12 < 1)); v[t & (N1 > -.1) & CHK] = MD; v[m & (Y == d - 47)] = MD; v[m & (Y <= d - 47) & EIG & (N1 > .05)] = MD
    v[m & (y >= 12) & (y < 14)] = MD
    for i, px in enumerate(range(a + 14, c - 8, 26)): blob(v, POT if i % 3 else [l.replace('s', 'i') for l in POT[:4]] + ['..iii..', '...i...', '.i.i...', '.iii...'], px + round(1.4 * np.sin(ph * np.pi / 2 + i)), b + 23, False, dict(s=LT, i=MD))
    for i, cx in enumerate(range(a + 74, c - 40, 148)):                                     # the fires have not gone out
        f = lancet(cx, d - 44, d, 27) & m; q = lancet(cx, d - 39, d, 22) & m; v[f] = DK; v[f & ~q & CHK] = MD; v[edge(f) & m] = LT; v[q] = DK; h = 15 + 7 * np.sin(X * .55 + ph * 2.1 + i) + 5 * np.sin(X * .23 - ph * 1.6); z = q & (Y > d - 4 - h * np.clip(1 - np.abs(X - cx) / 20, 0, 1)) & (Y < d - 3); v[z & (CHK | (Y % 3 == 0))] = HOT; v[z & (Y > d - 5 - h * .4 * np.clip(1 - np.abs(X - cx) / 14, 0, 1)) & CHK] = LT; v[d - 4:d - 2, cx - 18:cx + 19] = MD
        blob(v, [l[0] + l[1] * 2 + l[1:-1] * 2 + l[-1] for l in POT[4:]], cx, d - 20, False, dict(s=MD, i=DK)); v[d - 40:d - 24, cx] = MD
NEW = {SKY: sky, TOWER: tower, THRONE: throne, STAGE: stage, STALLS: stalls, SALON: salon, BALL: ball, GLASS: glass, ROOTS: roots, CISTERN: cistern, KITCHEN: kitchen}
def water(v, m, ph):
    top = m & ~np.vstack([np.zeros((3, W), bool), m[:-3]]); s = np.sin((X + ph * 8) * 2 * np.pi / 32) + .6 * np.sin((X - ph * 5.33) * 2 * np.pi / 21.33 + Y); deep = m & (v == LT); v[m & CHK & (v != LT)] = DK; v[deep] = MD
    v[m & (Y % 5 == 2) & (np.sin((X + Y * 7 + ph * 8 * (1 - 2 * (Y // 5 % 2))) * 2 * np.pi / 32) > .75)] = MD; v[top] = np.where(s > -.2, LT, MD)[top]
def furnish(v, w, wing, ph):
    """candles where there is floor for them, and lights from the ceilings; by rule, so that no wing is dark"""
    c = w.cells(0); free = np.ones(CW, bool); n = 0; quiet = {SKY, CISTERN, GLASS, STALLS, STAGE, KITCHEN}
    for x0, y0, x1, y1, k in w.rooms:
        a, z = x0 * 4, x1 * 4; near = [q[0] for q in w.beds[0]] + ([w.bell[0]] if w.bell else []) + [q[1] for q in w.items[0]]
        for x in range(x0 + 13, x1 - 6, 26 if k in (THRONE, BALL) else 34):
            if n > 30 or k in (GLASS, STALLS, STAGE, KITCHEN): break
            if any(abs(x - q) < 8 for q in near) or not (c[y1, x - 3:x + 4] == ROCK).all() or not (c[y1 - 9:y1, x - 4:x + 5] == AIR).all(): continue
            arms = 1 if k in (THRONE, SALON, CRYPT) else 0; candle(v, x * 4, y1 * 4, arms, 20 if arms else 14); n += 1 + 2 * arms
        if k in (THRONE, BALL, STALLS, SALON) and y1 - y0 > 20:
            for x in range(x0 + 27, x1 - 10, 54):
                if n > 33: break
                l = 28 if k != SALON else 18; u = y0 * 4; X0 = x * 4
                if not (c[y0:y0 + 11, x - 4:x + 5] == AIR).all(): continue
                v[u:u + l, X0] = MD; v[u + l, X0 - 12:X0 + 13] = LT; v[u + l + 2, X0 - 8:X0 + 9] = MD
                for i in (-8, 0, 8): flame(v, X0 + i, u + l)
                n += 3
def backs(v, ph, wing):
    for x0, y0, x1, y1, k in castle.W.get(wing, SOLIDROCK).rooms:
        a, b, c, d = x0 * 4, y0 * 4, x1 * 4, y1 * 4; m = (X >= a) & (X < c) & (Y >= b) & (Y < d); x, y = X - a, Y - b; h = d - b
        if k == GALLERY:
            v[m & EIG & (N1 > -.05)] = MD; bay = 64
            for i in range((c - a) // bay + 1):
                cx = a + 32 + i * bay; w = lancet(cx, b + 10, d - 22, 15) & m; f = lancet(cx, b + 6, d - 19, 18) & m
                v[f] = DK; v[f & ~lancet(cx, b + 7, d - 20, 17)] = LT; v[f & ~w & lancet(cx, b + 7, d - 20, 17) & CHK] = MD; stars(v, w, [(330, 62, 46)], ph)
                v[w & (np.abs(X - cx) < 1)] = MD; v[w & ((Y - b) % 14 < 1)] = MD; v[w & (np.abs(np.hypot(X - cx, (Y - b - 24) * 1.5) - 8) < .8)] = LT; v[(np.abs(X - cx) < 20) & (Y >= d - 19) & (Y < d - 17) & m] = LT
                p = cx + 32; q = m & (np.abs(X - p) < 6); v[q] = DK; v[q & (np.abs(X - p + 5) < 1)] = LT; v[q & (X - p > -4) & (X - p < 0) & CHK] = MD; v[q & (X - p > 4)] = MD; v[m & (np.abs(X - p) < 8) & ((y < 5) | (y > h - 5)) & (y % 5 != 3)] = MD; v[m & (np.abs(X - p) < 8) & ((y == 0) | (y == h - 5))] = LT
            e = m & (y > h - 16) & (y < h - 4) & (((x - 32 + 32) % 64 > 9) & ((x) % 64 < 55)); v[e & ((y == h - 15) | (y == h - 5))] = MD; v[e & (x % 9 == 0)] = MD
        if k == CHAPEL:
            v[m & EIG & (N1 > 0)] = MD; cx, cy = 656, 72
            for i in range(5):                                                       # ribs, meeting overhead
                p = a + 28 + i * 62; q = m & (np.abs(X - p) < 5) & (y > 34); v[q] = DK; v[q & (np.abs(X - p + 4) < 1)] = LT; v[q & (X > p - 2) & (X < p + 2) & CHK] = MD; v[q & (X - p > 3)] = MD
                arc = m & (y <= 36) & (np.abs(np.abs(X - p) - (36 - y) ** 2 / 36) < 1); v[arc] = MD
            r = np.hypot(X - cx, (Y - cy) * 1.5); t = np.arctan2((Y - cy) * 1.5, X - cx); q = r < 50; v[q] = DK; v[q & (r > 46)] = LT; v[q & (r > 42) & (r <= 46) & CHK] = MD      # the rose
            pet = q & (r < 42) & (r > 13); sp = np.abs(np.sin(t * 6)); v[pet & (sp > .32)] = HOT; v[pet & (sp > .32) & (r > 28) & CHK] = LT; v[pet & (sp > .32) & (r <= 28) & ~CHK] = DK; swp = pet & (sp > .32) & (((t + np.pi) / (2 * np.pi) * 12).astype(int) % 4 == ph); v[swp] = LT; v[swp & QTR] = HOT; v[pet & (np.abs(r - 28) < 1)] = DK; v[pet & (sp < .16)] = MD; v[q & (r <= 13) & (r > 11)] = LT; v[q & (r <= 10) & CHK] = LT
            beam = m & (Y > cy + 30) & (np.abs(X - cx - (Y - cy) * .1) < 30 + (Y - cy) * .25) & ((X - (X - cx) * .2) % 22 < 9); v[beam & EIG] = LT
            for i in range(3): v[d - 9:d - 7, a + 74 + i * 0:a + 74] = MD
        if k == CLOCK and wing != KEEP:
            clockwork(v, m, a, b, c, d, ph)
            if wing == TOP and x0 == 112 and y0 == 8: dial(v, m, 776, 108, ph)
        elif k == CLOCK:
            v[m & EIG & (N1 > -.1)] = MD
            for gx, gy, r, n in [(890, 70, 34, 12), (952, 120, 40, 14), (886, 176, 30, 10), (948, 232, 44, 16), (884, 296, 34, 12), (960, 330, 26, 10)]:
                cog(v, m, gx, gy, r, n, ph, 1 if gx > 920 else -1)
            a2 = (0, .3, 0, -.3)[ph]; px, py = 918 + 62 * np.sin(a2), 196 + 62 * np.cos(a2) / 1.5                            # the pendulum
            u = np.clip(((X - 918) * (px - 918) + (Y - 196) * 1.5 * (py - 196) * 1.5) / 62 ** 2, 0, 1); q = m & (np.hypot(X - 918 - u * (px - 918), (Y - 196 - u * (py - 196)) * 1.5) < 1.1); v[q] = MD; q = m & (np.hypot(X - px, (Y - py) * 1.5) < 8); v[q] = DK; v[q & CHK] = MD; v[edge(q)] = LT
            for i in range(0, 90, 12): v[b + i * 4 - 1:b + i * 4 + 1, a:a + 3] = LT
        if k == LIBRARY:
            for sx in range(a, c, 40):
                r = np.random.RandomState(sx)
                for sy in range(b, d - 4, 13):
                    v[sy + 12:sy + 13, sx + 2:sx + 38] = MD; q = sx + 3
                    while q < sx + 35:
                        w = r.randint(1, 4); t = r.randint(6, 11); u = r.rand()
                        if u < .84: z = v[sy + 12 - t:sy + 12, q:q + w]; z[:] = LT if u < .05 else MD; z[2:3] = DK; z[:, 1::2] = np.where(r.rand() < .6, DK, z[:, 1::2]); z[4:7:2] = HOT if .55 < u < .60 else z[4:7:2]
                        q += w + (1 if r.rand() < .55 else 0)
                v[b:d, sx:sx + 2] = MD; v[b:d, sx + 1] = DK; v[b:d:2, sx + 1] = MD; v[b:d, sx + 39] = DK
            q = m & (((np.hypot(((X + 40) % 160) - 80, (Y - d + 10) * 1.5)) > 62)); v[q & ~QTR] = DK; q = m & ~q; v[q & (Y > d - 24) & CHK & (v == MD)] = DK     # it is dark away from the lamps
            r = np.random.RandomState(31)
            for i in range(9):                                                       # something looks out between the books, now and then
                ex, ey = a + 12 + i * 34 + r.randint(0, 14), b + 9 + r.randint(0, 2) * 26; v[ey - 2:ey + 3, ex - 2:ex + 8] = DK
                if (i + ph) % 4 != 3: v[ey:ey + 2, ex] = v[ey:ey + 2, ex + 1] = v[ey:ey + 2, ex + 4] = v[ey:ey + 2, ex + 5] = LT; v[ey + 1, ex + ph % 2] = v[ey + 1, ex + 4 + ph % 2] = DK
            for i in range(3):                                                       # and some books will not stay on their shelves
                ex, ey = a + 60 + i * 110, b + 38 + (0, 2, 3, 1)[(ph + i) % 4]; w = (0, 2, 3, 1)[ph]; v[ey - 5:ey + 5, ex - 8:ex + 9] = DK
                for j in range(1, 7): v[ey - w * j // 5 + 1:ey - w * j // 5 + 4, [ex - j, ex + j]] = LT if j < 6 else MD
                v[ey + 1:ey + 5, ex] = MD
        if k == CRYPT:
            br = ((y % 8 < 1) | ((x + (y // 8 % 2) * 8) % 16 < 1)); v[m & br & (N1 > -.02) & CHK] = MD
            for cx in range(a + 40, c - 20, 72):
                q = lancet(cx, b + 12, d - 6, 15) & m; f = lancet(cx, b + 9, d - 6, 18) & m; v[f] = DK; v[f & ~q & CHK] = MD; v[edge(f) & m] = MD; i = (cx // 72) % 3
                if i == 0:                                                           # skulls on their shelves
                    for sy in (d - 40, d - 27, d - 14):
                        for sx in range(cx - 12, cx + 11, 8): v[sy:sy + 4, sx + 1:sx + 6] = LT; v[sy + 4:sy + 6, sx + 2:sx + 5] = MD; v[sy + 2, sx + 2] = v[sy + 2, sx + 4] = HOT if (sx // 8 + sy // 13 * 3) % 4 == ph else DK
                        v[sy + 7, cx - 14:cx + 15] = MD
                elif i == 1:                                                         # somebody stone
                    v[d - 36:d - 8, cx - 5:cx + 6] = MD; v[d - 36:d - 8, cx - 5:cx + 6][CHK[d - 36:d - 8, cx - 5:cx + 6]] = DK; v[d - 42:d - 35, cx - 3:cx + 4] = MD; v[d - 41:d - 36, cx - 1:cx + 2] = DK; v[d - 26:d - 12, cx] = LT; v[d - 24, cx - 3:cx + 4] = LT; v[d - 36:d - 8, cx - 5] = MD; v[d - 36:d - 8, cx + 5] = MD
        if k == RELIC:
            v[m & EIG] = MD
            for i in range(4):                                                       # empty niches
                cx = a + 20 + i * 37; q = lancet(cx, b + 8, d - 8, 10) & m; v[q & QTR] = MD; v[edge(q)] = MD
        if k == WALLS:
            stars(v, m, [(150, 206, 64)], ph); t = 262 - 10 * np.floor(noise(17, 400, 8) * 6) - ((X // 4) % 2) * 3; q = m & (Y > t + 10); v[q] = DK; v[q & QTR] = MD; v[m & (np.abs(Y - t - 10) < 1)] = MD
            for sx, sy, w in [(58, 178, 7), (208, 190, 9), (246, 214, 6), (98, 214, 5)]:       # far towers
                q = m & (np.abs(X - sx) < w) & (Y > sy); v[q] = DK; v[q & CHK & (X > sx)] = MD; v[edge(q) & m] = MD; s = m & (Y <= sy) & (Y > sy - w * 2.6) & (np.abs(X - sx) < (Y - sy + w * 2.6) * .5); v[s] = DK; v[edge(s) & m] = MD; lit = (sx // 2 + ph) % 4 != 0; v[sy + 6:sy + 9, sx - 1:sx + 1] = HOT if lit else MD; v[sy + 6, sx - 1:sx + 1] = LT if lit else MD
        if k in NEW: NEW[k](v, m, a, b, c, d, X - a, Y - b, ph)
        if wing == DANCE and x0 == 190: hostess(v, m, 872, d, ph)
        if wing == TOMBS and x0 == 6 and y0 == 62: bonehouse(v, 516, 250, ph)
        if wing == LAKE and x0 == 8: sunken(v, 592, 228, ph)
        if wing == THR and y0 == 8: enthroned(v, 824, 32, ph)
        if wing == OUTER and y0 == 8: perched(v, 720, 80, ph)
        if wing == FIRES and x0 == 128 and y0 == 52: larder(v, 672, 223, ph)
        if k == STAGE: moonface(v, a + (c - a) * 6 // 10, b + 60, ph)
def props(v, turned, ph):
    """things that stand or hang; turned over they are upside down with everything else"""
    for x, y, n in [(116, 30, 1), (228, 30, 1), (372, 30, 1)]: candle(v, x, y * 4, n, 22)
    for x, y in [(556, 44), (740, 44)]: candle(v, x, y * 4, 1, 26)
    for x in (400, 480, 560, 640, 720): candle(v, x, 68 * 4, 0, 14)
    for x in (120, 340, 520, 700): candle(v, x, 90 * 4, 1, 14)
    for x in (340, 456): candle(v, x, 46 * 4, 0, 14)
    filed(v, 644, 200, ph); hung(v, 240, 50, ph); librarian(v, ph)
    for x, y0, l in [(180, 24, 16), (308, 24, 16), (592, 24, 40), (724, 24, 40)]:          # chandeliers
        v[y0:y0 + l, x] = MD; v[y0 + l, x - 12:x + 13] = LT; v[y0 + l + 2, x - 8:x + 9] = MD
        for k in (-8, 0, 8): flame(v, x + k, y0 + l)
    for x, y0 in [(90, 24), (346, 24)]:                                         # banners
        a = np.full((36, 13), 9, np.uint8); h, w = a.shape; q, p = np.mgrid[0:h, 0:w]; m = q < h - np.abs(p - 6); a[m] = HOT; a[m & ((p + q) % 2 == 0)] = DK; a[m & ((p == 0) | (p == w - 1))] = LT; a[(np.abs(p - 6) + np.abs(q - 14) < 4) & m] = LT; a[0] = LT
        for j in range(h):                                                                 # there is a draught
            o = int(round(1.6 * j / h * math.sin(ph * math.pi / 2 + j * .16))); d = v[y0 + 8 + j, x + 32 + o:x + 45 + o]; d[a[j] != 9] = a[j][a[j] != 9]
SOLIDROCK = castle.Wing()                                                                   # the two corners where there is no wing
def paint(wing, turned, ph=0):
    w = castle.W.get(wing, SOLIDROCK); FLAMES.clear(); v = np.full((H, W), DK, np.uint8); backs(v, ph, wing); wet = np.zeros((CH, CW), bool)
    for x0, y0, x1, y1 in w.water: wet[y0:y1, x0:x1] = w.cells(0)[y0:y1, x0:x1] != ROCK
    if wet.any(): water(v, dots(wet), ph)
    if wing == KEEP: props(v, turned, ph)
    else: furnish(v, w, wing, ph)
    if turned: v = v[::-1].copy()
    elif wing == KEEP: organ(v, ph)
    if w.bell:
        bx, by = w.bell[0] * 4, w.bell[1 + turned] * 4                                      # the bell's rope; the bell itself moves, so the game draws it
        for j in range(max(0, by - (152 if turned else 100)), by - 42): v[j, bx - 1:bx + 1] = LT if j % 3 else MD
        v[by - 42:by - 40, bx - 14:bx + 14] = LT; v[by - 40:by, [bx - 21, bx + 20]] = MD; v[by - 40:by, [bx - 20, bx + 19]] = LT; v[by - 42:by - 40, bx - 21:bx + 21] = LT; v[by - 39, bx - 19:bx + 19] = MD
        import sprites as S; g = S.FIRE[0]; key = S.KEYS[0]                                 # the bell at rest, where the game draws it when it swings
        for j, l in enumerate(g):
            for i, ch in enumerate(l):
                if ch != '.': v[by - 14 - len(g) + 1 + j, bx - len(l) // 2 + i] = key[ch]
    for x, y in w.beds[turned]:
        x *= 4; y *= 4; a = v[y - 9:y, x - 13:x + 13]; a[:] = DK; a[1] = LT; a[2:8, [0, -1]] = LT; a[8] = MD; a[3:7, 2:-2][CHK[3:7, 2:24]] = MD; a[4, 8:18] = LT; a[3:7, 11:13] = LT
    c = w.cells(turned); solid = dots(c == ROCK); r = np.random.RandomState(9)
    v[solid] = DK; bw = (X + (Y // 8 % 2) * 12) % 24; q = solid & ((Y % 8 < 1) | (bw < 1)); v[q & (N1 > -.25)] = MD; v[solid & (N1 > .1) & CHK & (Y % 8 > 1) & (bw > 1)] = MD; v[solid & (N2 > .3)] = MD
    top = solid & ~np.vstack([np.ones((1, W), bool), solid[:-1]]); un = lambda d: np.vstack([np.zeros((d, W), bool), top[:-d]]) & solid; v[top] = LT; v[un(1)] = MD; v[un(2)] = DK; v[un(3) & (X % 8 < 5)] = MD; v[un(4)] = DK
    side = solid & (~np.hstack([np.ones((H, 1), bool), solid[:, :-1]]) | ~np.hstack([solid[:, 1:], np.ones((H, 1), bool)])); v[side & ~top] = MD; bot = solid & ~np.vstack([solid[1:], np.ones((1, W), bool)]); v[bot] = MD
    for x0, y, x1 in w.ledges:
        y = 95 - y if turned else y; a = v[y * 4:y * 4 + 5, x0 * 4:x1 * 4]
        if not (c[y, x0:x1] == LEDGE).any(): continue
        a[0] = LT; a[1] = MD; a[2] = DK; a[2, 1::3] = MD; a[3] = DK; a[3, 2:-2:8] = MD; v[y * 4 + 2:y * 4 + 8, x0 * 4 + 1:x0 * 4 + 3] = MD; v[y * 4 + 2:y * 4 + 8, x1 * 4 - 3:x1 * 4 - 1] = MD
    for y, x in zip(*np.nonzero((c == VINE) & ~np.hstack([np.zeros((CH, 1), bool), (c == VINE)[:, :-1]]))):
        for j in range(y * 4, y * 4 + 4): v[j, x * 4:x * 4 + 8] = DK; v[j, [x * 4 + 2, x * 4 + 5]] = LT if j % 6 < 4 else DK; v[j, x * 4 + 3:x * 4 + 5] = LT if j % 6 in (0, 3) else DK
        if y + 1 < CH and c[y + 1, x] == AIR and not turned or y and c[y - 1, x] == AIR and turned: j = y * 4 if not turned else y * 4; v[j:j + 4, x * 4 + 1:x * 4 + 7] = DK; v[j:j + 4, [x * 4 + 1, x * 4 + 6]] = HOT; v[[j, j + 3], x * 4 + 2:x * 4 + 6] = HOT      # its last link is a red ring: here one takes hold
    for y, x in zip(*np.nonzero(c == HARM)): a = v[y * 4 - 3:y * 4 + 4, x * 4:x * 4 + 4]; a[:] = DK; a[0:, 1] = LT; a[3:, 0] = a[3:, 2] = MD; a[0:2, 1] = HOT
    for y, x in zip(*np.nonzero(c == GRILLE)): a = v[y * 4:y * 4 + 4, x * 4:x * 4 + 4]; a[:] = DK; a[:, 1] = LT; a[:, 2] = MD; a[(y % 4 == 0) * 1:(y % 4 == 0) * 2] = LT
    for y, x in zip(*np.nonzero(c == VEIL)): v[y * 4:y * 4 + 4, x * 4:x * 4 + 4] = np.where(CHK[:4, :4] ^ (ph % 2 == 1), HOT, DK)
    for y, x in zip(*np.nonzero((c == BRIAR) & ~np.hstack([np.zeros((CH, 1), bool), (c == BRIAR)[:, :-1]]) & ~np.vstack([np.zeros((1, CW), bool), (c == BRIAR)[:-1]]))):
        n = int((c[y, x:x + 8] == BRIAR).sum()) * 4; a = v[y * 4:y * 4 + 8, x * 4:x * 4 + n]; q, p = np.mgrid[0:8, 0:n]; a[:] = DK      # thorns: three stems that cross, spines, a rose or two
        for i in range(3): s = np.round(3.5 + 3.4 * np.sin(p[0] * (.55 + .1 * i) + i * 2.1 + .25 * (ph % 2))).astype(int); a[s, p[0]] = (MD, LT, MD)[i]; a[np.clip(s[1::4] - 1, 0, 7), p[0][1::4]] = LT
        for k in range(3, n - 1, 7): a[(k * 5) % 6:(k * 5) % 6 + 2, k:k + 2] = HOT
    fl = []                                                                                 # the flames nothing stands in front of
    for x, y in FLAMES:
        f = [l for l in FLAME[0]]; y = H - 6 - y if turned else y; f = f[::-1] if turned else f; w = np.array([[dict(h=HOT, s=LT).get(k, DK) for k in '..' + l + '..'] for l in f])
        if (v[y:y + 6, x:x + 8] == w).all() and x // 4 % 16 != 15 and y % 128 < 123: fl.append((x // 4, y))
    if turned: v = TURN[v]
    return v, c, sorted(set(fl))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from multiprocessing import Pool; os.makedirs('build/wings', exist_ok=True); some = [int(q) for q in sys.argv[1:]] or list(range(12)); J = [(w, t, k) for w in some for t in (0, 1) for k in range(4)]
    with Pool(6) as p: R = dict(zip(J, p.starmap(paint, J, 2)))
    for w in some:
        for t in (0, 1): Image.fromarray(PAL[t][R[w, t, 0][0]]).save('build/wings/%02d%s.png' % (w, 'turned' if t else 'standing'))
        print('%-18s' % NAMES.get(w, 'rock'), *('pieces that move %3d, flames %2d  ' % (sum(any((q[y:y + 32, x:x + 66] != R[w, t, 0][0][y:y + 32, x:x + 66]).any() for q in (R[w, t, k][0] for k in (1, 2, 3))) for y in range(0, H, 32) for x in range(0, W, 64)), len(R[w, t, 0][2])) for t in (0, 1)))
    old = dict(np.load('build/land.npz')) if len(sys.argv) > 1 else {}                      # (some wings only: the others stay as they are)
    np.savez('build/land.npz', **old | {'%s%d_%d' % (n, w, t): (np.array([R[w, t, k][0] for k in range(4)]) if n == 'img' else np.array(R[w, t, 0][i])) for w in some for t in (0, 1) for i, n in enumerate(('img', 'cell', 'fl'))})
