"""cellart.py - pictures made of 8 x 8 cells with one ink and one paper.

Two drawing planes: P, flat dark fills (colours 0-7, or CLEAR where the layer behind shows), and I, lit lines and shapes
(colours 1-15).  On the monochrome output only the ink is lit, so whatever tells something is drawn in I."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from pal import *
CLEAR = 255
RGB = np.array(PAL, float)
DIST = np.array([[((RGB[a] - RGB[b]) ** 2 * [.3, .5, .2]).sum() for b in range(16)] for a in range(16)])


class Cv:
    def __init__(s, w, h, p=CLEAR):
        s.w, s.h = w, h
        s.P = Image.new('L', (w, h), p); s.I = Image.new('L', (w, h), 0)
        s.dp, s.di = ImageDraw.Draw(s.P), ImageDraw.Draw(s.I)
    # flat fills (and what was lit there goes)
    def prect(s, x0, y0, x1, y1, c): s.dp.rectangle([x0, y0, x1, y1], fill=c); s.di.rectangle([x0, y0, x1, y1], fill=0)
    def ppoly(s, pts, c): s.dp.polygon(pts, fill=c); s.di.polygon(pts, fill=0)
    # lit (c = 0: a dark hole in the lit part)
    def rect(s, x0, y0, x1, y1, c):
        if x1 >= x0 and y1 >= y0: s.di.rectangle([x0, y0, x1, y1], fill=c)
    def poly(s, pts, c): s.di.polygon([(float(a), float(b)) for a, b in pts], fill=c)
    def ell(s, cx, cy, rx, ry, c): s.di.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    def line(s, pts, c, w=1): s.di.line([(float(a), float(b)) for a, b in pts], fill=c, width=int(w), joint='curve')
    def px(s, x, y, c):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < s.w and 0 <= y < s.h: s.I.putpixel((x, y), c)
    def get(s, x, y):
        x, y = int(x), int(y)
        return s.I.getpixel((x, y)) if 0 <= x < s.w and 0 <= y < s.h else 0
    def arr(s): return np.array(s.P), np.array(s.I)
    def fig(s, fr, x, y, col=None, flip=False):
        """a fighter's picture (0, 1, 16 + colour)"""
        if flip: fr = fr[:, ::-1]
        for r, c in zip(*np.nonzero(fr)):
            v = int(fr[r, c]); s.px(x + c, y + r, 0 if v == 1 else (v - 16 if col is None else col))
    def view(s, back=BLACK):
        P, I = s.arr(); v = np.where(I > 0, I, np.where(P == CLEAR, back, P)); return Image.fromarray(np.array(PAL, np.uint8)[v])


def encode(cv, back=None):
    """back: the paper of cells that are lit all over (None: their own colour, or the sky if that is a bright one)
    -> bits[rows, cols, 8], paper, ink, clear[rows, cols] (0 opaque, 1 the layer behind is its paper, 2 empty)"""
    P, I = cv.arr(); R, C = cv.h // 8, cv.w // 8; sky = int(np.bincount(P.ravel()).argmax())
    bits = np.zeros((R, C, 8), np.uint8); pap = np.zeros((R, C), np.uint8); ink = np.zeros((R, C), np.uint8); clr = np.zeros((R, C), np.uint8)
    solid = []
    for r in range(R):
        for c in range(C):
            p = P[r * 8:r * 8 + 8, c * 8:c * 8 + 8]; i = I[r * 8:r * 8 + 8, c * 8:c * 8 + 8]
            t = (p == CLEAR) & (i == 0)
            if t.all(): clr[r, c] = 2; continue
            if t.any() or (p == CLEAR).sum() >= 32:
                clr[r, c] = 1; v = np.where(i > 0, i, p)[~t]; v = v[v != CLEAR]
                ink[r, c] = np.bincount(v).argmax() or DARK; bits[r, c] = np.packbits(~t, 1).ravel(); continue
            inks, ps = np.unique(i[i > 0]), np.unique(p[i == 0])
            if len(ps) == 0:
                solid.append((r, c)); q = int(inks[np.argmax([(i == k).sum() for k in inks])]); ps = np.array([back if back is not None else q if q < 8 else sky & 7])
            if len(ps) == 1 and len(inks) <= 1 and ps[0] < 8:
                pap[r, c] = ps[0]; ink[r, c] = inks[0] if len(inks) else (GREY if ps[0] != GREY else 0); bits[r, c] = np.packbits(i > 0, 1).ravel()
            else:
                v = np.where(i > 0, i, p); u, n = np.unique(v, return_counts=True); lit = [(i[v == k] > 0).mean() for k in u]
                best = None
                for a in set(int(k) & 7 for k in u) | set(int(k) for k in ps):
                    for j, b in enumerate(u):
                        if a == b: continue
                        d = np.minimum(DIST[u, a], DIST[u, b]); e = (d * n).sum() + (0 if a in ps else 300) + (200 if lit[j] < .5 else 0)
                        if best is None or e < best[0]: best = (e, a, int(b))
                _, a, b = best; pap[r, c], ink[r, c] = a, b; m = (DIST[v, b] < DIST[v, a]) | (v == b); bits[r, c] = np.packbits(m, 1).ravel()
            if pap[r, c] == ink[r, c] and not bits[r, c].any(): ink[r, c] = 0 if pap[r, c] else GREY
    on = bits.any(2) & (clr < 2)                # a cell with nothing lit: the ink of what may come into it when the layer moves
    for r, c in np.argwhere(~on & (clr == 0)):
        for d in (1, -1):
            if 0 <= c + d < C and on[r, c + d] and ink[r, c + d] != pap[r, c]: ink[r, c] = ink[r, c + d]; break
    if back is None:
        S = set(solid)
        for r, c in solid:
            for d in (1, -1):
                if 0 <= c + d < C and (r, c + d) not in S: pap[r, c] = pap[r, c + d] if ink[r, c + d] == ink[r, c] else pap[r, c]; break
    return bits, pap, ink, clr


def phases(enc, n):
    """-> [rows, cols, n, 8]: each cell as it looks with the layer moved 0, 8/n ... pixels left.  What comes in from the next
    cell is matched to the two colours in force: this cell's own, from half way on (four phases) the next one's."""
    bits, pap, ink, clr = enc; R, C, _ = bits.shape
    lit = np.unpackbits(bits, axis=2).reshape(R, C, 8, 8); lit = np.where((clr == 2)[:, :, None, None], 0, lit)
    V = np.where(lit > 0, ink[:, :, None, None], np.where(clr > 0, 255, pap)[:, :, None, None]).transpose(0, 2, 1, 3).reshape(R * 8, C * 8).astype(int)
    L = lit.transpose(0, 2, 1, 3).reshape(R * 8, C * 8); V = np.concatenate([V, V[:, -8:]], 1); L = np.concatenate([L, L[:, -8:]], 1); out = np.zeros((R, C, n, 8), np.uint8)
    for k in range(n):
        s = k * 8 // n
        for r in range(R):
            for c in range(C):
                q = c + 1 if n == 4 and k >= 2 and c + 1 < C else c
                v = V[r * 8:r * 8 + 8, c * 8 + s:c * 8 + s + 8]; l = L[r * 8:r * 8 + 8, c * 8 + s:c * 8 + s + 8]
                if clr[r, q]: m = (v != 255) & (l > 0)
                else:
                    i, p = int(ink[r, q]), int(pap[r, q]); w = np.where(v == 255, p, v); d = DIST[w, i] - DIST[w, p]; m = (w == i) if i == p else d < 0
                    if i == p: m = l > 0
                out[r, c, k] = np.packbits(m, 1).ravel()
    return out


POP = np.array([bin(i).count('1') for i in range(256)])
def quantise(tiles, weights, k, fixed=0):
    """tiles [n, m] distinct byte rows -> (kept rows, index of the kept row for each).  The least visible mergers
    first; the first `fixed` tiles are never given up."""
    n = len(tiles)
    if n <= k: return tiles, np.arange(n)
    D = np.zeros((n, n), np.float32)
    for i in range(n): D[i] = POP[tiles[i] ^ tiles].sum(1)
    big = 1e9; D[np.arange(n), np.arange(n)] = big
    alive = np.ones(n, bool); to = np.arange(n); cost = np.full(n, np.inf); who = np.zeros(n, int); W = np.array(weights, float)
    def upd(i):
        d = np.where(alive, D[i], big); j = int(d.argmin()); who[i] = j; cost[i] = np.inf if i < fixed else d[j] * W[i]
    for i in range(n): upd(i)
    for _ in range(n - k):
        i = int(np.where(alive, cost, np.inf).argmin()); j = who[i]; alive[i] = False; to[i] = j; W[j] += W[i]
        for t in np.nonzero(alive & (who == i))[0]: upd(t)
        upd(j)
    keep = np.nonzero(alive)[0]; pos = {v: q for q, v in enumerate(keep)}
    def root(i):
        while not alive[i]: i = to[i]
        return i
    return tiles[keep], np.array([pos[root(i)] for i in range(n)])
