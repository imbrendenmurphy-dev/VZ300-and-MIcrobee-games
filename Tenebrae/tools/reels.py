"""The hearse, the last candle, and what the other films draw with.  (The opening and how it began: legend.py.  The three ways it can end: endings.py.)  128 x 56 dots, 25 pictures a second, words and all.   py tools/reels.py [name ...] -> build/reels.npz, build/reel_NAME.png
A reel is a row of scenes: a function of the picture's number, how many pictures, what is said.  Words stand in the dark band below, where the game puts its own; the picture then has 35 rows.  (ov_tale.asm shows them.)"""
import numpy as np, math, os, sys, re
import organist as O, portrait as A, lord as L, sprites as S, outside as OUT, pages as G
from organist import W, H, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm
from portrait import poly, turner
X, Y = O.X.copy(), O.Y.copy(); PI2 = 2 * math.pi; BAND = 35; TURN = OUT.TURNC
exec(re.search(r"GL = .*?\.split\(\)\)\)", open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build.py'), encoding='utf8').read(), re.S).group(0))
THINGS = 56; SCORE = 'LEVEL     THINGS     OF %d    %%' % THINGS                       # ov_tale.asm puts her numbers in
class Pic(O.Pic):
    def __init__(s): s.v = np.full((H, W), DK, np.uint8); s.fx = s.shake = s.css = 0; s.song = None; s.weak = None; s.harm = []
class zoom:
    """everything drawn inside is this much larger, about cx, cy"""
    def __init__(s, k, cx, cy): s.k = k, cx, cy
    def __enter__(s):
        k, cx, cy = s.k
        for m in (O, A, L): m.X = (X - cx) / k + cx; m.Y = (Y - cy) / k + cy
    def __exit__(s, *a):
        for m in (O, A, L): m.X = X; m.Y = Y
def rnd(n, seed): return np.random.RandomState(seed).rand(n)
def write(v, s, x, y):
    for i, c in enumerate(s):
        for j, d in enumerate(F[c]):
            for k in (2, 1, 0):
                a, b = y + j, x + i * 4 + 2 - k
                if int(d) >> k & 1 and 0 <= a < H and 0 <= b < W: v[a, b] = LT
def say(v, text, t):
    v[BAND] = LT; v[BAND + 1:] = DK; n = max(0, int(t * 1.4))
    for i, l in enumerate(text.split('|')): assert len(l) <= 31, l; write(v, l[:max(0, n)], 4, 37 + 6 * i); n -= len(l)
def blit(v, a, x, y, k=1, only=None):
    """a drawing of sprites.py, its lower left at x, y"""
    h = len(a) * k
    for j, r in enumerate(a):
        for i, c in enumerate(r):
            if c == '.': continue
            y0, x0 = int(y) - h + j * k, int(x) + i * k; q = v[max(0, y0):max(0, y0 + k), max(0, x0):max(0, x0 + k)]; q[:] = S.KEYS[0][c] if only is None else only
def stars(v, t, rows=30, seed=3, n=34):
    for i, (a, b) in enumerate(rnd(2 * n, seed).reshape(-1, 2)):
        if (t + i * 7) % 60 > 3: v[int(b * rows), int(a * 128)] = LT if i % 4 == 0 else MD
def moon(v, x, y, r=7.):
    m = ell(x, y, r, r / 1.45); v[grow(m)] = DK; v[m] = LT; v[ell(x - r * .3, y - 1, r * .25, r * .16) | ell(x + r * .3, y + 1.4, r * .3, r * .2)] = MD
def flame(v, x, y, t, r=1.): L.flame(v, x, y, t, r)
def smoke(v, x, y, k):
    """k pictures after it went out"""
    for i in range(int(min(k, 16))):
        a = y - i * .9; b = x + math.sin(i * .5 + k * .16) * (i * .16)
        if 0 <= a < H and 0 <= b < W and k < 34 and (i + k) % 3 and (k < 18 or i > k - 18): v[int(a), int(b)] = MD
def glow(v, x, y, r, where=None):
    d = np.hypot(X - x, (Y - y) * 1.5); e = v == DK; e &= True if where is None else where; v[e & (d < r) & QT] = MD; v[e & (d < r * .55) & CH & (Y % 2 == 0)] = MD
# ---------------------------------------------------------------- before the title: fifteen candles, and fourteen go out
SPOT = [(64 + s * (7 - i) * 6.4, 27 + (7 - i) * 2.6) for i in range(7) for s in (-1, 1)] + [(64, 26)]      # in the order in which they go out
def logo(v, k):
    a = S.logo(); g = rnd(18 * 104, 9).reshape(18, 104)
    for j, r in enumerate(a):
        for i, c in enumerate(r):
            if c != '.' and g[j, i] < k: v[4 + j, 12 + i] = S.KEYS[0][c]
def hearse(t):
    """240: they go out from the lowest upwards, left and right by turns; the last one shows us the name, and then it is dark"""
    p = Pic(); v = p.v; out = [36 + i * 9 for i in range(14)] + [212]; n = sum(t < q for q in out); light = n / 15 if n > 1 else .42 * (n > 0)
    if light: glow(v, 64, 40 - (n == 1) * 10, 26 + 52 * light + (t // 2 % 3))
    for s in (-1, 1): v[seg(64, 32, 64 + s * 48, 51, 1.6)] = MD if n < 5 else LT
    v[rect(17, 50, 112, 51)] = MD; v[rect(63, 32, 66, 55)] = MD; v[rect(52, 54, 77, 56)] = MD
    for i, (x, y) in enumerate(SPOT):
        x = int(x); y = int(y) + 2; v[y:y + 5, x - 1:x + 1] = LT if t < out[i] or n > 4 else MD; v[y + 5, x - 2:x + 2] = MD
        if t < out[i]: flame(v, x - .5, y - .4, t + i * 5, .72 if i < 14 else .9)
        elif i < 14 or t > 212: smoke(v, x, y - 1, t - out[i])
        if t == out[i]: p.fx = 1
    logo(v, sm((t - 150) / 40))
    if t in (212,): p.fx = 9
    if 212 <= t < 220: p.shake = 1
    if t > 212: k = (t - 212) / 27; q = np.arange(H)[:, None] > 23; v[q & (RND < k)] = DK
    if t < 8: v[RND * 8 > t] = DK
    return p
# ---------------------------------------------------------------- what the others draw with
def ilse(p, x, y, k, t, **q):
    with zoom(k, x, y): A.lady(p, np.ones((H, W), bool), x, y, dict(A.IDLE, bell=0, **q), t)
def bell(p, x, y, a, k=1.):
    q = turner(x, y, a); s = lambda l: [q(b * k, c * k / 1.35) for b, c in l]; v = p.v
    half = [(5, 2), (10, 6), (13, 14), (15, 25), (18, 33), (22, 38)]; m = poly(s([(-b, c) for b, c in half[::-1]] + half)); cl = q(-a * 26 * k, 41 * k / 1.35); c = ell(*cl, 4.4 * k, 3.2 * k); p.solid(c, MD, CH)
    p.solid(m, LT, None); u = (X - x) * math.cos(a) + (Y - y) * math.sin(a); w = -(X - x) * math.sin(a) + (Y - y) * math.cos(a); v[m & (u > 6 * k) & CH] = MD; v[m & (u > 13 * k)] = MD; v[m & (np.abs(w - 24 * k / 1.35) < 1)] = HOT; v[m & (np.abs(w - 9 * k / 1.35) < .7)] = MD
    v[poly(s([(-3, -4), (3, -4), (4, 3), (-4, 3)]))] = MD
# ---------------------------------------------------------------- the last candle
def candle(v, x, y, t, k=1., lit=1):
    v[rect(x - 5 * k, y, x + 5 * k, y + 60)] = LT; v[rect(x + 2 * k, y, x + 5 * k, y + 60) & CH] = MD; v[rect(x + 4 * k, y, x + 5 * k, y + 60)] = MD; v[ell(x - 3 * k, y + 2, 1.4 * k, 5 * k)] = LT; v[rect(x - .5, y - 2, x + .5, y)] = MD
    if lit: flame(v, x, y - 1, t, 1.9 * k)
def choice(t):
    p = Pic(); glow(p.v, 92, 14, 52 + t // 3 % 2); ilse(p, 40, 15, 1.05, t, look=1.1, eye=1 if t > 2 else 0); candle(p.v, 94, 20, t % 24, .9); p.v[BAND] = LT; p.v[BAND + 1:] = DK; return p
def moth(v, x, y, t): blit(v, S.MOTH[t // 2 % len(S.MOTH)], x, y)
CUTS = dict(
    hearse=[(hearse, 240, '')],
    choice=[(choice, 24, None)])
def shoot(a):
    n, i, ts = a; f, m, text = CUTS[n][i]; o = np.zeros((len(ts), 2048), np.uint8)
    import tunes as TU
    for j, t in enumerate(ts):
        p = f(t); v = p.v
        if text: say(v, text, t - 12)
        if f not in (hearse, choice) and t < 5: v[(RND * 5 > t + .5) & ((Y < BAND) | (not text))] = DK
        if f not in (hearse, choice) and t > m - 6: v[(RND * 6 < t - m + 6) & ((Y < BAND) | (not text))] = DK
        if p.css: v = TURN[v]
        o[j, :1792] = (v[:, 0::4] << 6 | v[:, 1::4] << 4 | v[:, 2::4] << 2 | v[:, 3::4]).reshape(-1); o[j, 1832] = p.fx; o[j, 1833] = int(p.shake); o[j, 1836] = 0 if p.song is None else TU.NAMES.index(p.song) + 2; o[j, 1837] = p.css
    return o
def main(which):
    from multiprocessing import Pool
    from PIL import Image
    from paint import PAL
    J = [(n, i, list(range(a, min(m, a + 40)))) for n in which for i, (_, m, _) in enumerate(CUTS[n]) for a in range(0, m, 40)]
    with Pool(5) as q: R = q.map(shoot, J, 1)
    out = {n: np.concatenate([r for r, j in zip(R, J) if j[0] == n]) for n in which}
    for n, o in out.items():
        at = []; b = 0
        for _, m, _ in CUTS[n]: k = 4 if len(CUTS[n]) > 1 else min(m, 16); at += [b + int(m * (i + .6) / k) for i in range(k)]; b += m
        s = Image.new('RGB', (4 * 262, -(-len(at) // 4) * 172))
        for i, a in enumerate(at): d = o[a, :1792].reshape(56, 32); v = np.stack([d >> 6, d >> 4 & 3, d >> 2 & 3, d & 3], -1).reshape(56, 128); s.paste(Image.fromarray(PAL[1 if o[a, 1837] else 0][v]).resize((256, 168), 0), (i % 4 * 262, i // 4 * 172))
        s.save('build/reel_%s.png' % n); print('%s: %d pictures, %.0f s' % (n, len(o), len(o) / 25))
    if set(which) == set(CUTS): np.savez_compressed('build/reels.npz', names=np.array(list(out)), **out)
if __name__ == '__main__': os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); main(sys.argv[1:] or list(CUTS))
