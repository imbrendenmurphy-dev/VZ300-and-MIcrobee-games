"""What is shown when the machine is switched on: the opening, the title, and the films that explain (the bell, the guardians).  25 pictures a second, 55 rows: the whole screen over the
panel but for the last row, whose place in the card's unit is taken by what belongs to the picture (tools/show.py).
py tools/opening.py [intro title ...] -> build/open_NAME.png.   (tools/show.py puts all of it together.)"""
import numpy as np, math, os, sys
from reels import *
import castle as Q, logo as LG, voices, endings as E3, legend as L3
ROWS = 55
def land(w): 
    if w not in land.m:
        z = np.load('build/land.npz'); a = np.empty((4, 1152, 4096), np.uint8)
        for k in range(12): cx, cy = Q.slot(k, w); a[:, cy * 384:cy * 384 + 384, cx * 1024:cx * 1024 + 1024] = z['img%d_%d' % (k, w)]
        land.m[w] = a
    return land.m[w]
land.m = {}
def view(w, x, y, t=0): x = int(np.clip(x, 0, 4096 - W)); y = int(np.clip(y, 0, 1152 - H)); return land(w)[t // 6 % 4, y:y + H, x:x + W].copy()
def scaled(a, k, cx, cy, ox=64, oy=28, b=None):
    """picture a, k times as large, its point (cx, cy) at (ox, oy)"""
    x = np.round((X - ox) / k + cx).astype(int); y = np.round((Y - oy) / k + cy).astype(int); m = (x >= 0) & (x < a.shape[1]) & (y >= 0) & (y < a.shape[0]); v = np.full((H, W), DK, np.uint8); v[m] = a[y[m], x[m]]; return v, m
def clouds(v, t, y0=10, n=5, seed=4, c=MD):
    for i, (a, b, d) in enumerate(rnd(3 * n, seed).reshape(-1, 3)):
        x = (a * 200 - t * (.12 + .2 * b) + 4000) % 200 - 36; y = y0 + (i * 4) % 15; m = ell(x, y, 22 + 12 * d, 2.2) | ell(x + 9, y - 1.6, 11, 2.4) | ell(x - 10, y + 1, 13, 1.6); v[m & (v != HOT) & CH] = c
def bat(v, x, y, t, k=1): a = S.FLIT[t // 3 % len(S.FLIT)]; blit(v, a, x, y, k)
def bolt(v, x, seed, y1=30):
    r = rnd(24, seed)
    for i in range(int(y1 / 3)): nx = x + (r[i] - .5) * 9; v[seg(x, i * 3, nx, i * 3 + 3, 1.4)] = LT; x = nx
def turnover(a, b, k):
    """a turns about its middle row and is b"""
    c = math.cos(math.pi * k); s = a if c > 0 else b; v = np.full((H, W), DK, np.uint8)
    for y in range(H):
        q = 25 + (y - 25) / max(.03, abs(c))
        if 0 <= q < H: v[y] = s[int(q)]
    return v
# ---------------------------------------------------------------- the opening
def six(t):
    """192: six of the twelve, 32 pictures each"""
    who = [('organist', 'slam', 14), ('escapement', 'saw', 16), ('ossuary', 'club', 14), ('cook', 'chop', 12), ('gargoyle', 'swoop', 14), ('lord', 'sword', 14)][t // 32]; k = t % 32; p = Pic(); d = np.load('build/%s.npz' % who[0]); o = d[who[1]][min(len(d[who[1]]) - 1, who[2] + k)][:1792].reshape(56, 32); p.v[:] = np.stack([o >> 6, o >> 4 & 3, o >> 2 & 3, o & 3], -1).reshape(56, 128)
    if k < 3: p.v[:] = np.where(RND < .5, LT, p.v) if k == 0 else p.v
    p.shake = int(k < 5); return p
def arrives(t):
    """68: dark; a flash; the name"""
    p = titled(t); v = p.v
    if t < 14: v[:] = DK; t in (10, 11, 12) and v.__setitem__(CH, LT)
    elif t < 24: g = (t - 14) / 10; v[(RND > g)] = LT if t % 2 else DK
    p.shake = int(12 <= t < 26); return p
# ---------------------------------------------------------------- the title, 400 pictures, and round again
LOGO = np.array([list(q) for q in LG.logo()]); LX, LY = 2, 4
def titled(t, n=400):
    p = Pic(); v = p.v; t %= n; hit = t % 200 in (110, 111, 112, 116, 117) and t > 200; top = 29; stars(v, t, 32, 6, 34)
    m = np.hypot(X - 66, (Y - 19) * 1.5) < 25; v[m] = MD; v[m & ~grow(~m) & CH] = DK; v[m & (np.hypot(X - 60, (Y - 15) * 1.5) < 23) & QT] = DK        # a moon that is nearly dead
    for a, b, q in ((-9, -5, 5), (8, 1, 6), (-3, 8, 4), (13, -7, 3)): v[ell(66 + a, 19 + b, q, q * .7)] = DK
    for i, (a, b, d) in enumerate(rnd(15, 4).reshape(-1, 3)):                               # clouds that are where they were after n pictures
        x = (a * 200 - t * 200. / n * (1 + i % 2) + 4000) % 200 - 36; y = 9 + i * 5 % 21; c = ell(x, y, 20 + 12 * d, 2) | ell(x + 9, y - 1.6, 11, 2.2) | ell(x - 10, y + 1, 13, 1.4); v[c] = DK; v[c & CH] = MD
    F3, s = L3.spires(); f = F3.copy()
    for (y, x), q in zip(np.argwhere(F3 == HOT), rnd(2000, 5)):
        if (q * 97 + t / 9) % 12 < 1: f[y, x] = DK                                          # somebody walks past a window
    if hit: v[(v == DK) & CH] = MD; bolt(v, 24, 5, 26)
    v[grow(s) & ~s] = DK; v[s] = f[s]
    if hit: v[s & (v == MD)] = LT
    for x in (4, 123): v[rect(x - 3, 43, x + 3, 56)] = DK; v[rect(x - 2, 44, x + 2, 56)] = LT; v[rect(x + 1, 44, x + 2, 56)] = MD; flame(v, x - .4, 43, t % 24 + x, 1.1)
    for i in range(3):
        k = (t - 60 - i * 9) % n
        if k < 90: bat(v, 128 - k * 1.7, 37 + 5 * math.sin(k * .09 + i) + i * 3, k + i)
    h, w = LOGO.shape; q = v[LY:LY + h, LX:LX + w]; big = np.zeros((H, W), bool); big[LY:LY + h, LX:LX + w] = LOGO != '.'; v[grow(big)] = DK
    for c, k in (('s', LT), ('h', HOT)): q[LOGO == c] = k
    sh = (X - Y * .8 - ((t % 200) * 1.6 - 50)); v[LY:LY + h, LX:LX + w][(LOGO == 'h') & (np.abs(sh) < 3.4)[LY:LY + h, LX:LX + w]] = LT          # light runs over it
    k = t % 100 - 40
    if 0 <= k < 9: r_ = (1, 2, 3, 3, 2, 2, 1, 1, 0)[k]; y, x = LY + 2, LX + 11; v[y, x - r_ * 2:x + r_ * 2 + 1] = LT; v[max(0, y - r_):y + r_ + 1, x] = LT     # and a spark on the hilt
    return p
def title(t): return titled(t)
def title2(t): return titled(t + 200)
# ---------------------------------------------------------------- the bell explained: 410
INSIDE = [G.whole(0), G.whole(1)]; FADES = OUT.fade(0)
def bells(t):
    p = Pic(); v = p.v
    if t < 50: v[:] = OUT.front(0)
    elif t < 90: k = min(OUT.NFADE - 1, (t - 50) // 2); f = FADES[k]; w = INSIDE[0]; g = np.random.RandomState(5).rand(H, W) * .55 + .45 * np.hypot((X - 64) / 64, (Y - 25) / 25) / 1.42; v[:] = np.where(g < max(0, k - 5) / 14 * 1.02, w, f)
    elif t < 174: v[:] = INSIDE[0]
    else: k = sm((t - 184) / 56); v[:] = turnover(INSIDE[0], INSIDE[1], k); p.css = 16 * (k > .5); p.shake = int(172 <= t < 236)
    y0 = 50; v[y0:] = DK
    if t >= 340: v[(RND < (t - 340) / 66)] = DK
    if 90 < t < 174 and t // 6 % 2: x, y = 48 + 16, 7 + 12 + 1; v[y - 1:y + 2, x - 1:x + 2] = HOT
    if t < 8: v[RND * 8 > t] = DK
    return p
# ---------------------------------------------------------------- twelve who keep the candles: 60 pictures each
TWELVE = ['organist', 'escapement', 'lastwaltz', 'prompter', 'gardener', 'ossuary', 'drowned', 'cook', 'gargoyle', 'lord', 'portrait', 'index']
def twelve(t):
    n = TWELVE[t // 60]; k = t % 60; p = Pic(); d = np.load('build/%s.npz' % n); c = str(d['names'][4 + (t // 60) % 3]); o = d[c]; q = o[min(len(o) - 1, 12 + k)]; b = q[:1792].reshape(56, 32); p.v[:] = np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], -1).reshape(56, 128); p.css = 16 * (n in ('lord', 'index'))
    if k < 4: p.v[(np.abs(Y - 28) > 7 * (k + 1))] = DK
    return p
# ---------------------------------------------------------------- all of them.  (How it began, and the opening around the six: tools/legend.py; the endings: tools/endings.py)
def lines(n):
    """-> what the panel says in film n: (picture, words)"""
    return E3.lines(n) if n in E3.CUTS3 else L3.lines()
FILMS = dict(intro=L3.INTRO + [(six, 192), (L3.turns_over, 80), (arrives, 68)], title=[(title, 399)], title2=[(title2, 201)], bell=[(bells, 411)], guardians=[(twelve, 720)],
    story=L3.story(), **{n: E3.film(n) for n in E3.CUTS3}, test=[(voices.film, voices.LONG)])
LENGTH = {n: sum(q[1] for q in f) // 3 * 3 for n, f in FILMS.items()}                       # in pictures of 40 ms
def shoot(a):
    """-> the pictures, their colours, their noises"""
    n, i, first, ts = a; f = FILMS[n][i][0]; o = []; css = []; fx = np.zeros(len(ts), np.uint8)
    for j, t in enumerate(ts):
        p = f(t); fx[j] = p.fx
        v = p.v.astype(np.uint8); y = int(p.shake and (first + t) % 2); v = np.pad(v, ((0, 1), (0, 0)), 'edge')[y:y + ROWS]; css.append(p.css > 0); o.append((v[:, 0::4] << 6 | v[:, 1::4] << 4 | v[:, 2::4] << 2 | v[:, 3::4]).reshape(-1))
    return np.array(o, np.uint8).reshape(-1, ROWS * 32), np.array(css, np.uint8), fx
def main(which):
    from multiprocessing import Pool
    from PIL import Image
    from paint import PAL
    J = [(n, i, sum(q[1] for q in FILMS[n][:i]), list(range(a, min(m, a + 40)))) for n in which for i, (_, m) in enumerate(FILMS[n]) for a in range(0, m, 40)]
    with Pool(7) as q: R_ = q.map(shoot, J, 1)
    out = {}
    for n in which:
        for z, k in enumerate(('', '_css', '_fx')): out[n + k] = np.concatenate([r[z] for r, j in zip(R_, J) if j[0] == n])
        L = LENGTH[n]; out[n] = out[n][:L]; out[n + '_css'] = out[n + '_css'][:L]; out[n + '_fx'] = out[n + '_fx'][:L]; o = out[n]; at = []; b = 0; assert len(o) == L
        for _, q in FILMS[n]: k = max(4, min(12, q // 34)) if len(FILMS[n]) < 3 else 4; at += [b + int(q * (i + .55) / k) for i in range(k)]; b += q
        s = Image.new('RGB', (6 * 262, -(-len(at) // 6) * 169))
        for i, a in enumerate(at): d = o[a].reshape(ROWS, 32); v = np.stack([d >> 6, d >> 4 & 3, d >> 2 & 3, d & 3], -1).reshape(ROWS, 128); s.paste(Image.fromarray(PAL[int(out[n + '_css'][a])][v]).resize((256, 165), 0), (i % 6 * 262, i // 6 * 169))
        s.save('build/open_%s.png' % n); print('%s: %d pictures, %.0f s' % (n, len(o), L / 25))
    old = dict(np.load('build/opening.npz')) if os.path.exists('build/opening.npz') else {}; old.update(out)
    if all(n in old for n in FILMS): np.savez_compressed('build/opening.npz', **old)          # the others stay as they were
if __name__ == '__main__': os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); main(sys.argv[1:] or list(FILMS))
