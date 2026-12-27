"""What is shown a page at a time: the map of each castle, one dot for 8 x 8, and the Librarian close by, eyes open and shut.  -> 128 x 56 dots each"""
import numpy as np, paint as P, castle as K, outside as OUT
from paint import MD, LT, DK, HOT
def squares(c):
    """of the whole castle: in which of the 64 x 18 squares, 64 x 64 dots each, is there anything to see"""
    return np.array([[(c[y:y + 16, x:x + 16] != K.ROCK).sum() >= 40 for x in range(0, c.shape[1], 16)] for y in range(0, c.shape[0], 16)])
def chart(k, t):
    """wing k in castle t"""
    w = K.W[k]; c = w.cells(t); v = np.full((56, 128), DK, np.uint8); z = c.reshape(48, 2, 128, 2); a = (z != K.ROCK).any((1, 3)); v[:48][a] = MD; n = np.pad(a, 1, mode='edge'); v[:48][a & ~(n[:-2, 1:-1] & n[2:, 1:-1] & n[1:-1, :-2] & n[1:-1, 2:])] = LT
    v[:48][(z == K.LEDGE).any((1, 3)) & (v[:48] == MD)] = DK; q = (z == K.WATER).any((1, 3)) & (v[:48] == MD); q[:, ::2] = False; q[::2] = False; v[:48][q] = LT
    for b in (K.CRACK, K.GRILLE, K.VEIL, K.BRIAR): v[:48][(z == b).any((1, 3))] = HOT
    for x, y in w.beds[t]: v[y // 2 - 1, x // 2 - 1:x // 2 + 2] = HOT                        # a coffin: a red dash
    if w.bell: x, y = w.bell[0], w.bell[1 + t]; v[y // 2 - 4:y // 2 - 1, x // 2 - 1:x // 2 + 2] = LT; v[y // 2 - 2, x // 2] = HOT
    if not t and k == K.KEEP: x, y = P.LIBRARIAN; v[y // 8 - 3:y // 8 - 1, x // 8 - 1:x // 8 + 2] = LT; v[y // 8 - 2, x // 8] = DK
    return P.TURN[v] if t else v
TOPROW = OUT.TOPROW                                                                         # of the whole castle's page: where the castle begins (ov_menu.asm)
def whole(t):
    """castle t on one page, a dot for 8 x 8 cells, inside its own walls (outside.py).  Only the squares that count: what has not been seen is walled up (ov_menu.asm)"""
    c = K.world(t); v = OUT.faint(t); a = (c.reshape(36, 8, 128, 8) != K.ROCK).mean((1, 3)) > .3; a &= np.kron(squares(c), np.ones((2, 2), bool)); m = v[TOPROW:TOPROW + 36]; md, lt = (LT, MD) if t else (MD, LT); m[P.edge(np.kron(a, np.ones((1, 1), bool))) & ~a] = DK; m[a] = md; n = np.pad(a, 1); m[a & ~(n[:-2, 1:-1] & n[2:, 1:-1])] = lt
    for k, w in K.W.items():
        cx, cy = K.slot(k, t)
        for x, y in w.beds[t]: m[(cy * 96 + y - 3) // 8, cx * 32 + x // 8] = HOT
    return v
def owl(shut):
    v = np.full((56, 128), DK, np.uint8); Y, X = np.mgrid[0:56, 0:128].astype(float); r = np.random.RandomState(4); chk = (X + Y) % 2 == 0
    for sy in (0, 13, 26):                                                                  # shelves behind
        x = 0
        while x < 46: w = r.randint(1, 4); t = r.randint(6, 11); v[sy + 12 - t:sy + 12, x:x + w] = MD; v[sy + 14 - t, x:x + w] = DK; x += w + 1
        v[sy + 12, :46] = MD
    e = lambda x, y, a, b: ((X - x) / a) ** 2 + ((Y - y) / b) ** 2 < 1; bd = e(23, 38, 17, 17); hd = e(23, 17, 16, 12) | ((np.abs(X - 11 - (Y - 3) * .3) < (Y - 1) * .45) & (Y > 1) & (Y < 11)) | ((np.abs(X - 35 + (Y - 3) * .3) < (Y - 1) * .45) & (Y > 1) & (Y < 11))
    for m in (bd, hd): v[P.edge(np.kron(m, np.ones((1, 1), bool))) | m] = MD; v[m & ~(np.pad(m, 1)[:-2, 1:-1] & np.pad(m, 1)[2:, 1:-1] & np.pad(m, 1)[1:-1, :-2] & np.pad(m, 1)[1:-1, 2:])] = LT
    v[bd & ~hd & (Y > 29) & (np.abs(X - 23) < 10) & ((X + (Y // 3) * 2) % 4 < 1) & (Y % 3 < 2)] = LT; v[bd & ~hd & (np.abs(X - 23) > 11) & chk] = DK; v[hd & (Y < 10) & chk & (np.abs(X - 23) < 9)] = DK
    for cx in (16, 30):
        q = e(cx, 17, 7, 6); v[q] = LT; q = e(cx, 17, 5.6, 4.7); v[q] = DK if not shut else MD
        if shut: v[17:19, cx - 4:cx + 5] = DK
        else: v[e(cx, 17, 3.9, 3.3)] = LT; v[e(cx, 17, 2, 2)] = DK; v[15:16, cx - 1:cx] = LT
    v[16:18, 22:25] = LT; v[21:27, 21:26] = HOT; v[25:27, [21, 25]] = MD; v[26, [22, 24]] = MD                                                # spectacles, a beak
    v[41:] = DK; v[41] = LT; v[:41, 47:] = DK; v[:41, 46] = LT; v[38:41, 2:12] = LT; v[39, 3:11] = DK; v[36:38, 4:14] = MD; v[37, 5:13] = LT
    return v
