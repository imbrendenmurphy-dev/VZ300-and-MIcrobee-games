"""The castle from outside, as it stands around its rooms on the map of the whole: walls, roofs and the rock it is built on.  Eight dots to a wing's 64 x 8, like the map itself.
front(t): with its lamps lit; faint(t): what is left of it when one looks inside; fade(t): from the one to the other.   py tools/outside.py -> build/outside.png"""
import numpy as np, os
MD, LT, DK, HOT = 0, 1, 2, 3; H, W = 56, 128; TOPROW, LAND = 7, 50                          # where the rooms begin; the rows below LAND are for words
Y, X = np.mgrid[0:H, 0:W]; NFADE = 20; TURNC = np.array([1, 0, 2, 3], np.uint8)
STONE = (Y % 4 == 0) & (X % 4 == 0) | (Y % 4 == 2) & (X % 4 == 2)
SPIRES = [(4, 2, 4, 9), (27, 3, 4, 9), (37, 2, 4, 9), (48, 0, 8, 9), (59, 2, 4, 9), (71, 2, 4, 9), (80, 0, 5, 9), (90, 2, 4, 9)]      # middle, tip, half as wide as this, down to
def body():
    m = np.zeros((H, W), bool); m[19:50] = True; m[7:19, :96] = True
    m[6, 4:32][np.arange(28) % 4 < 2] = True; m[17:19, 96:] = True                           # battlements
    m |= (((X - 112) / 11.) ** 2 + ((Y - 19) / 8.) ** 2 < 1) & (Y < 19); m[8:12, 112] = True      # the Glasshouse's dome
    for x, y, r, b in SPIRES:
        roof = min(8, (b - y) * 6 // 10 + 1); m |= (np.abs(X - x) <= (Y - y) * r / roof) & (Y >= y) & (Y <= y + roof); m |= (np.abs(X - x) <= r - 1) & (Y > y + roof) & (Y <= b)
    foot = 43 + (np.sin(np.arange(W) * .21) * 1.6 + np.sin(np.arange(W) * .083 + 2) * 2.4 + 3.4).round().astype(int); rock = Y >= 43; m &= ~rock | (Y <= foot[None]) | False
    m &= ~((Y > 31) & (X > 97 + (Y - 31) * -.1 + 22 - (Y - 31) * 1.7))                       # under the Glasshouse there is only air, and a cliff
    return m
BODY = body()
def rim(m): p = np.pad(m, 1, mode='edge'); return m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
def flat(v, t):
    if t: v = v.copy(); v[:LAND] = v[:LAND][::-1]; v = TURNC[v]
    return v
def moon(v, lit):
    m = ((X - 122) / 4.6) ** 2 + ((Y - 5) / 3.4) ** 2 < 1; v[m & ~BODY] = LT if lit else MD; v[m & ~BODY & (((X - 124) / 4.2) ** 2 + ((Y - 4) / 3.) ** 2 < 1)] = DK
    r = np.random.RandomState(7)
    for _ in range(26):
        x, y = r.randint(0, W), r.randint(0, 17)
        if not BODY[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any() and v[y, x] == DK: v[y, x] = MD
def faint(t=0):
    v = np.full((H, W), DK, np.uint8); v[BODY & STONE] = MD; v[rim(BODY)] = MD; moon(v, 0); return flat(v, t)
def front(t=0):
    v = np.full((H, W), DK, np.uint8); b = BODY & (Y < 44); v[b & (Y % 3 == 0) & ((X + Y // 3 * 3) % 6 < 5)] = MD; v[b & (X % 32 == 0)] = MD; v[BODY & (Y >= 43) & ((X * 3 + Y * 5) % 7 < 3)] = MD
    for x, y, r, bt in SPIRES:
        roof = min(8, (bt - y) * 6 // 10 + 1); q = (np.abs(X - x) <= (Y - y) * r / roof) & (Y >= y) & (Y <= y + roof); v[q] = MD; v[q & (X > x) & ((X + Y) % 2 == 0)] = DK
        if bt > 12: v[y + roof + 2:y + roof + 4, x] = HOT
    def window(x, y, w=1, h=3, c=HOT): v[y - 1:y + h + 1, x - 1:x + w + 1] = DK; v[y:y + h, x:x + w] = c
    for x in range(5, 30, 7): v[10:15, x] = DK; v[12, x - 1:x + 2] = DK                       # loops for archers
    for x in range(38, 60, 5): window(x, 11, 2, 5)
    k = ((X - 80) / 5.4) ** 2 + ((Y - 12) / 3.7) ** 2; v[k < 1.4] = DK; v[(k < 1.4) & (k > .75)] = LT; v[10:13, 80] = HOT; v[12, 80:84] = HOT       # the clock
    for x in (68, 91): window(x, 12)
    for x in range(4, 30, 7): window(x, 24)
    k = ((X - 48) / 6.) ** 2 + ((Y - 24) / 4.) ** 2; v[k < 1.2] = DK; v[(k < 1.2) & (k > .75)] = LT; v[(k < .75) & (((X - 48) == 0) | (Y == 24) | (np.abs(X - 48) == np.abs(Y - 24)))] = HOT      # the rose window
    for x in (36, 60): window(x, 23, 1, 4)
    for x in range(68, 94, 6): window(x, 23)
    g = BODY & (X > 97) & (Y < 31); v[g] = DK; v[g & (X % 5 == 2)] = LT; v[g & (Y % 6 == 0) & (X % 5 != 2)] = MD; v[g & (Y == 18)] = LT      # panes
    for x in range(6, 92, 11): window(x, 36, 2, 2)
    a = ((X - 22) / 6.) ** 2 + ((Y - 43) / 8.) ** 2 < 1; a &= Y < 44; v[a] = DK; v[rim(a) & (Y < 43)] = LT; v[a & (Y > 39) & (Y % 2 == 1)] = MD; v[33:43, 86:92] = DK; v[33, 86:92] = LT; v[35:43, [86, 91]] = LT; v[38:42, 88:90] = HOT      # where the Cistern runs out; the kitchen door
    v[rim(BODY)] = LT; v[(~BODY)] = DK; moon(v, 1); return flat(v, t)
def fade(t):
    """NFADE pictures"""
    a, b = front(t), faint(t); g = np.random.RandomState(5).rand(H, W) * .55 + .45 * np.hypot((X - 64) / 64, (Y - 25) / 25) / 1.42; o = []
    for i in range(NFADE): k = max(0, i - 5) / (NFADE - 6); o.append(np.where(g < k * 1.02, b, a)); (i > 3) and None
    return o
def pattern(t):
    """the stone, a byte for each of four rows"""
    v = np.full((4, 4), DK, np.uint8); v[STONE[:4, :4]] = MD; v = TURNC[v] if t else v; return bytes(int(r[0]) << 6 | int(r[1]) << 4 | int(r[2]) << 2 | int(r[3]) for r in v)
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import sys; sys.path.insert(0, 'tools'); from PIL import Image; import pages, paint
    row = lambda t: np.hstack([paint.PAL[t][q] for q in (front(t), fade(t)[12], pages.whole(t))]); Image.fromarray(np.vstack([row(0), row(1)])).resize((128 * 3 * 4, 56 * 2 * 6), 0).save('build/outside.png')
