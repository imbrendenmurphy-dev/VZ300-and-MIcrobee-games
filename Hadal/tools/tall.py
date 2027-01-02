"""The flights of the six miles, two screens high: one(mile, film, picture) -> dots (112 rows), what is solid, colours, between which rows the camera may be.
The scenes are painted in tall1.py to tall6.py; here one comes in behind the other, and at a fork both ways are seen, one above a ledge and one below it, until the film has split
(there the two films are still the same picture); then the ledge slides out of sight, and each way has the whole height.   py tools/tall.py out.png  1a:100 1e:300 ..."""
import sys, numpy as np
import tallkit as K, reel, scene as Z
from tallkit import *
_text = text
import tall1, tall2, tall3, tall4, tall5, tall6
T = [tall1, tall2, tall3, tall4, tall5, tall6]; END = 2 * 60
def raw(m, c, p):
    """a scene by itself -> dots, solid, colours, its words"""
    S.CAP = []; Z.CAP = []; q = p if p % 1 else int(p); r = T[m].RAW[c](q); w = S.CAP + Z.CAP; S.CAP = Z.CAP = None; return r[0].astype(np.uint8).copy(), r[1].copy(), r[2] if len(r) > 2 else T[m].CSS, w
def cy(p, low): return 55 + (-64 if low else 64) * float(smooth(4, 60, p))
def ledge(a, s, xb, c, order):
    u = X - xb - 4; k = np.clip(u / 26, 0, 1); th = 3.6 * k ** .6 + 1.4 * noise(u / 6 + 90, 3) * k; m = (u > 0) & (np.abs(Y - c) < th); rimmed(a, m, np.clip(.45 + .55 * (Y - c < -th + 1.2) + .5 * (fbm(u / 6 + 70, Y / 4) - .5), .08, 1), -int(xb), 0, order); return s | m
def limits(m, c, p):
    c = c[0]; s1 = reel.WIN[m][c][1]; r = getattr(T[m], 'LIMIT', lambda c, p: None)(c, p)
    if c == 'b' or reel.NEXT[m].get(c) == ['b'] and p >= s1 - 46: return 56, 56
    return r or (0, 56)
def holes(m, c): return getattr(T[m], 'GATE', {}).get(c, [(28, 19), (84, 19)])
def text(a, s, x, y, c):
    """over scenery: a dark rim two dots wide"""
    b = np.full_like(a, 255); _text(b, s, x, y, c, 1, None); m = b != 255; a[grow(grow(m))] = 2; a[m] = c
def words(a, L, ys):
    for pp, n, lines, cold in L:
        for j, t in enumerate(lines): [text(a, t, None, y + 9 * j, 0 if j or cold else 1) for y in ys]
def one(m, c, i):
    p = reel.step(m, c, i); f = c; c = c[0]; o = T[m].ORDER; a, s, css, L = raw(m, f, p); s0, s1 = reel.WIN[m][c]; nx = reel.NEXT[m].get(c)
    if c in reel.FORK[m] and p < 60:
        k, sib = reel.FORK[m][c]; b, z, _, w = raw(m, sib, p); h = cy(p, k); up = Y < h; mine = up if k == 0 else ~up; a = np.where(mine, a, b); s = np.where(mine, s, z); s = ledge(a, s, -2 * p, h, o)
    if nx and p >= s1 - IN:
        q = p - (s1 - IN); xb = W - 2 * q; R = [raw(m, n, reel.WIN[m][n][0] + q) for n in nx]
        if len(nx) == 2: up = Y < 55; b, z = np.where(up, R[0][0], R[1][0]), np.where(up, R[0][1], R[1][1])
        else: b, z = R[0][:2]
        L += [w for r in R for w in r[3]]; hard = X >= xb; near = grow(grow(s | z)); a = np.where(np.where(near, hard, (X - xb) / 26 + .5 > bayer(X - int(xb), Y)), b, a); s = np.where(hard, z, s); H_ = [(27, 19), (84, 19)] if len(nx) == 2 else holes(m, nx[0]); s = gate(a, s, xb, H_, o)
        if len(nx) == 2: s = ledge(a, s, xb, 55, o)
    elif c != reel.FLOW[m][0][0] and p < s0 + IN + 26: s = gate(a, s, W - 2 * (p - s0), [(27, 19), (84, 19)] if c in reel.FORK[m] else holes(m, c), o)
    if nx and len(nx) == 2 and -46 < p - (s1 - IN) < 26:
        text(a, 'UP: ' + reel.WAYS[m][0], None, 44, o[2]); text(a, 'DOWN: ' + reel.WAYS[m][1], None, 62, o[2])      # (above the ledge and below it)
    words(a, L, (51,) if limits(m, c, p) == (32, 32) else (16, 72))
    if c == reel.FLOW[m][0][0] and i < 20: fade(a, 1 - (i + 1) / 21, i)
    return a.astype(np.uint8), s.astype(bool), css, limits(m, c, p)
if __name__ == '__main__':
    from PIL import Image
    from concurrent.futures import ProcessPoolExecutor
    L = [(int(q[0]) - 1, q[1:].split(':')[0], int(q.split(':')[1])) for q in sys.argv[2:]]
    with ProcessPoolExecutor(6) as ex: r = list(ex.map(one, *zip(*L)))
    n = 8; im = np.zeros((-(-len(L) // n) * 228, n * 196, 3), np.uint8)
    for j, (a, s, css, lim) in enumerate(r): c = np.array(Image.fromarray(PAL[css][a]).resize((192, 224), 0)); y, x = j // n * 228, j % n * 196; im[y:y + 224, x:x + 192] = c
    Image.fromarray(im).save(sys.argv[1])
