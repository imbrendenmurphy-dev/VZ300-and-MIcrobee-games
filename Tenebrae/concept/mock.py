"""TENEBRAE: mock screens of what is not built yet, 128 x 64 dots in the VZ's own colours.   py concept/mock.py  -> mocks.png, and real.png from the look test's own screenshots"""
import numpy as np, math, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(HERE, '..', 'look'); sys.path[:0] = [L, os.path.join(L, 'tools')]; os.chdir(L)
import build as B, sprites as S, paint as P
W, H = 128, 64; Y, X = np.mgrid[0:H, 0:W].astype(float); CHK = (X + Y) % 2 == 0; QTR = (Y % 2 == 0) & ((X + Y % 4) % 4 == 0); MD, LT, DK, HOT = range(4)
B.F['>'] = '42124'
def text(v, s, x, y, c=LT):
    for ch in s:
        for j, d in enumerate(B.F[ch]):
            for k in range(3):
                if int(d) >> (2 - k) & 1: v[y + j, x + k] = c
        x += 4
def put(v, a, x, y, z=1):
    for j, r in enumerate(a):
        for i, c in enumerate(r):
            if c != '.': v[y + j * z:y + j * z + z, x + i * z:x + i * z + z] = S.KEYS[0][c]
def panel(v, life, right): v[56] = LT; v[57:] = DK; text(v, 'LIFE', 0, 58); [v.__setitem__((slice(58, 62), slice(20 + 4 * i, 23 + 4 * i)), HOT) for i in range(life)]; text(v, right, 127 - 4 * len(right), 58)
def ell(x, y, a, b): return ((X - x) / a) ** 2 + ((Y - y) / b) ** 2 < 1
def body(v, m, c=LT, shade=None): v[P.edge(m) | (P.edge(~m) & ~m)] = DK; v[m] = c; (shade is not None) and v.__setitem__(m & shade & CHK, MD)
def seg(ax, ay, bx, by, w): px, py, qx, qy = X - ax, (Y - ay) * 1.5, bx - ax, (by - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); return np.hypot(px - t * qx, py - t * qy) < w / 2
def organist():
    v = np.full((H, W), DK, np.uint8)
    for i in range(15):                                                              # the pipes, which are what it breathes with
        x = 34 + i * 6; h = 4 + int(9 * abs(math.sin(i * .42 + .4))); v[h:46, x:x + 5] = DK; v[h:46, x] = MD; v[h:46, x + 4] = MD; v[h:46, x + 1:x + 3][CHK[h:46, x + 1:x + 3]] = MD; v[h, x:x + 5] = LT; v[34:37, x + 1:x + 4] = DK; v[33, x + 1:x + 4] = LT
    m = ell(84, 20, 17, 14) | ((np.abs(X - 84) < 10) & (Y > 26) & (Y < 38)); body(v, m, LT, X > 88)
    for ex in (77, 91): v[ell(ex, 20, 5, 4)] = DK; v[ell(ex + (-1), 20, 2, 1.6)] = HOT
    v[ell(84, 27, 2, 2)] = DK
    for x in range(76, 93, 3): v[32:36, x] = DK
    v[31:33, 75:94] = DK
    for s in (-1, 1):                                                                # its hands
        hx = 84 + s * 30 - (8 if s < 0 else 0); hy = 40 if s < 0 else 33; a = seg(84 + s * 12, 38, hx, hy, 5); body(v, a & ~m, LT, Y > hy)
        for k in range(4): body(v, seg(hx, hy, hx + (k - 1.5) * 5 - 3, hy + 9 + (k % 2) * 2, 2.6))
    v[52] = LT; v[53:56] = MD; v[53:56][CHK[53:56]] = DK; put(v, S.HIT1, 14, 35); put(v, S.BLADE[0], 28, 35); v[48:51, 60:63] = HOT; v[42:45, 48:51] = HOT; v[43, 49] = v[49, 61] = LT
    panel(v, 5, 'THE ORGANIST'); return v
def gear():
    v = np.full((H, W), DK, np.uint8); v[0] = LT; v[7] = MD; text(v, 'ILSE VARR', 2, 2); text(v, 'LEVEL 14', 94, 2); put(v, S.STAND, 2, 12, 2); v[47:49, 4:44] = MD
    for i, (a, b, c) in enumerate([('HAND', 'BELL ROPE', 0), ('COAT', 'MOURNING', 0), ('RING', 'WAX SEAL', 0), ('ROD', 'SNUFFER', 1)]): text(v, a, 48, 10 + i * 7, MD); text(v, b, 72, 10 + i * 7, HOT if c else LT)
    text(v, '>', 66, 31, HOT); v[38] = MD
    for i, (a, b) in enumerate([('STR', '21'), ('GUARD', '17'), ('LUCK', '9')]): text(v, a, 48, 41 + i * 6, MD); text(v, b, 72, 41 + i * 6)
    text(v, 'NEXT', 88, 41, MD); text(v, '340', 108, 41); text(v, 'WAX', 88, 47, MD); text(v, '1125', 108, 47); text(v, 'CANDLES PUT OUT   7 OF 15', 14, 59, LT); return v
def plan():
    v = np.full((H, W), DK, np.uint8); r = np.random.RandomState(3); text(v, 'STANDING', 2, 1); text(v, '61.4%', 106, 1); v[7] = MD
    rooms = [(8, 40, 20, 8), (28, 36, 22, 12), (50, 40, 30, 8), (36, 24, 14, 12), (50, 28, 26, 8), (80, 20, 10, 36), (56, 12, 20, 12), (90, 24, 22, 8), (90, 44, 26, 8), (16, 28, 16, 8), (60, 48, 16, 6), (100, 32, 14, 12), (22, 18, 10, 10), (84, 10, 4, 10)]
    for i, (x, y, w, h) in enumerate(rooms):
        a = v[y:y + h, x:x + w]; a[:] = DK
        if i % 5 != 4: a[::1][CHK[y:y + h, x:x + w]] = MD
        a[0] = a[-1] = LT; a[:, 0] = a[:, -1] = LT
    for x, y, w, h in [(27, 42, 2, 3), (49, 42, 2, 3), (49, 31, 2, 3), (79, 31, 2, 3), (89, 26, 2, 3), (89, 47, 2, 3), (42, 35, 3, 2), (65, 23, 3, 6), (99, 35, 2, 3), (31, 31, 6, 2), (26, 27, 2, 2)]: v[y:y + h, x:x + w] = DK
    for x, y in [(12, 43), (84, 50), (62, 17), (104, 27)]: v[y:y + 3, x:x + 4] = HOT
    v[31:33, 60:63] = LT; text(v, 'M ,: OTHER WAY UP', 30, 58); v[56] = MD; return v
def shop():
    v = np.full((H, W), DK, np.uint8)
    for sx in range(60, 128, 22):
        r = np.random.RandomState(sx)
        for sy in range(0, 36, 12):
            v[sy + 11, sx:sx + 20] = MD; q = sx
            while q < sx + 18: w = r.randint(1, 4); t = r.randint(5, 9); v[sy + 11 - t:sy + 11, q:q + w] = MD; q += w + 1
    v[(X > 55) & (Y < 36) & ~QTR & (np.hypot(X - 100, (Y - 16) * 1.5) > 26)] = DK
    m = ell(32, 17, 17, 15) | ((np.abs(X - 32) < 24) & (Y > 27) & (Y < 37)) | ell(20, 5, 5, 7) | ell(44, 5, 5, 7); body(v, m, MD, None); v[m & (Y > 26) & CHK] = DK
    for ex in (24, 40): v[ell(ex, 15, 8, 6.5)] = LT; v[ell(ex, 15, 5.5, 4.4)] = DK; v[ell(ex + 1, 15, 3, 2.6)] = HOT; v[13:15, ex + 1:ex + 3] = LT
    v[ell(32, 22, 2.6, 4)] = LT; v[(np.abs(Y - 34 + np.abs(X - 32) * .4) < .8) & (np.abs(X - 32) < 12)] = LT
    v[36] = LT; v[37:] = DK; text(v, 'THE LIBRARIAN: YOU WERE DEAD.', 2, 39); text(v, 'HOW IS IT? NEVER MIND. BUY.', 2, 45); text(v, '> SILVER PIN   400 WAX', 6, 53, LT); text(v, '  A CLUE       150 WAX', 6, 59, MD); return v
def sheet(out, l, n):
    w, h = l[0].size; o = Image.new('RGB', (n * (w + 8) - 8, -(-len(l) // n) * (h + 8) - 8))
    for i, a in enumerate(l): o.paste(a, (i % n * (w + 8), i // n * (h + 8)))
    o.save(os.path.join(HERE, out))
sheet('mocks.png', [Image.fromarray(P.PAL[0][f()]).resize((512, 384), 0) for f in (organist, gear, plan, shop)], 2)
sheet('real.png', [Image.open('build/t/%s.png' % n).convert('RGB') for n in ('p_gal', 'w1_9', 'p_wall', 'd2', 'd5', 'd8', 'p_t_gal', 'p_t_wall', 'd9')], 3)
for n in ('standing', 'turned'): Image.open('build/%s.png' % n).save(os.path.join(HERE, n + '.png'))
