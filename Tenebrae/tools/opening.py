"""What is shown when the machine is switched on: the opening, the title, and the films that explain (the bell, the guardians).  25 pictures a second, 55 rows: the whole screen over the
panel but for the last row, whose place in the card's unit is taken by what belongs to the picture (tools/show.py).
py tools/opening.py [intro title ...] -> build/open_NAME.png.   (tools/show.py puts all of it together.)"""
import numpy as np, math, os, sys
from reels import *
import castle as Q, logo as LG, voices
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
def sky(t):
    """150: the moon, clouds over it, bats across it; and the sea far below"""
    p = Pic(); v = p.v; d = 30 * sm((t - 70) / 80); stars(v, t, 50, 3, 46); m = ell(74, 22 - d, 17, 12.6); v[grow(m)] = DK; v[m] = LT
    for a, b, r in ((-6, -4, 4), (5, 2, 5), (-2, 6, 3), (8, -5, 2.4)): v[ell(74 + a, 22 - d + b, r, r * .7) & CH] = MD
    clouds(v, t * 3, 14 - d, 5); y = H - 1 - 24 * sm((t - 80) / 70); w = Y > y; v[w] = MD; v[w & (Y < y + 1.4)] = LT; v[w & ((X.astype(int) + (Y - y).astype(int) * 5 + t // 2) % 12 < 4)] = DK; v[w & (np.abs(X - 74 - 3 * np.sin(Y + t * .2)) < 8) & (Y.astype(int) % 2 == 0)] = LT
    for i in range(7): x = -20 + (t - 24 - i * 5) * 1.9; y = 26 - d * .5 + 6 * math.sin(i * 1.9 + t * .1) + i % 3 * 4 - (x - 40) * .08; x > -14 and x < 128 and bat(v, x, y, t + i * 2)
    if t < 10: v[RND * 10 > t] = DK
    return p
def nearer(t):
    """144: the castle over the sea, nearer and nearer, in the storm"""
    p = Pic(); v = p.v; u = t / 143.; k = .38 * (6.2 / .38) ** (u * u * .55 + u * .45); a, m = scaled(FRONT, k, 48 + 0 * u, 24 + 1.0 * u, 64, 34 - 6 * u); _, b = scaled(np.where(SHAPE, LT, DK), k, 48, 24 + u, 64, 34 - 6 * u); s = b & (scaled(SHAPE.astype(np.uint8), k, 48, 24 + u, 64, 34 - 6 * u)[0] == 1)
    hit = t % 66 in (36, 37, 38, 41, 42); stars(v, t, 40); clouds(v, t * 4, 4, 6); w = (Y > 45 + 14 * u) & ~s; v[w] = MD; v[w & ((X.astype(int) + Y.astype(int) * 5 + t) % 9 < 3)] = DK
    if hit: v[~s & ~w & ((X + Y) % 2 < 1)] = LT; bolt(v, 100 - t * .2, t // 66 + 2, 34)
    v[grow(s) & ~s] = DK; v[s] = a[s]
    if hit: v[s & (v == MD)] = LT; v[s & (v == DK) & QT] = MD
    p.shake = int(hit); return p
def belfry(t):
    """146: a rope that moves by itself; and the bell"""
    p = Pic(); v = p.v
    for x in (12, 30, 98, 116): v[:, x] = MD; v[(X > x) & (X < x + 5) & QT] = MD
    for x in (21, 107): m = (np.abs(X - x) < 6) & (Y > 12) & (Y < 44); v[m] = DK; v[(ell(x, 15, 5, 3) | rect(x - 4, 15, x + 5, 42)) & ((X.astype(int) * 7 + Y.astype(int) * 3) % 31 == 0)] = LT
    v[1:4] = LT; v[3:5, ::2] = MD; w = max(0, t - 14); a = .72 * sm(w / 24) * math.sin(w * PI2 / 72 + .2); bell(p, 64, 1, a, .98); r = 64 + 30 * math.sin(a) + 8
    for q in (36, 72, 108):
        if q <= t < q + 5: p.shake = 1
        e = t - q
        if 0 <= e < 18: d = np.hypot(X - 64, (Y - 24) * 1.5); v[(np.abs(d - 34 - e * 4) < 1.3) & (v != HOT)] = LT; e < 2 and v.__setitem__((v == DK) & CH, MD)
    return p
def dive(t):
    """144: down through the whole castle, the real one"""
    u = t / 143.; p = Pic(); x = [1590, 1590, 1700, 1420, 1080]; y = [390, 470, 600, 690, 476]; q = 4 * (u * .8 + .2 * sm(u)); i = min(3, int(q)); f = sm(q - i); p.v[:] = view(0, x[i] + (x[i + 1] - x[i]) * f, y[i] + (y[i + 1] - y[i]) * f, t)
    n = 5; r = view(0, 1590, 390); t < n and p.v.__setitem__(RND < 1 - t / n, DK); return p
def rises(t):
    """156: the lid, her eyes, and there she stands"""
    if t < 60:
        p = bed(76); v = p.v; k = 14 * sm((t - 22) / 26); v[:] = Pic().v; full = bed(30 if k > 8 else 60 if k > 4 else 76).v; v[:] = full; t in (22, 48) and setattr(p, 'fx', 12); p.fx = 9 if t == 48 else p.fx; p.shake = int(48 <= t < 52)
        if t < 6: v[RND * 6 > t] = DK
        return p
    if t < 104: q = wakes(26 + (t - 60) if t < 90 else 98 + (t - 90) * 2); q.fx = 15 if t == 64 else 0; return q
    p = Pic(); v = p.v; k = t - 104; hit = k in (26, 27, 28, 31, 32)                        # the window behind her, and the storm in it
    arch = (np.abs(X - 64) < 34) & (Y > 4 + (X - 64) ** 2 * .012) & (Y < 50); v[arch] = DK; stars(v, k, 40); v[~arch] = DK; clouds(v, k * 3, 8, 4); v[~arch] = DK; v[grow(grow(arch)) & ~arch] = MD; v[~arch & ~grow(grow(arch)) & QT] = MD
    if hit: v[arch & CH] = LT; bolt(v, 88, 9, 42); v[~arch] = DK
    v[(np.abs(np.abs(X - 64) - 12) < .6) & arch] = MD; v[(np.abs(Y - 24) < .6) & arch] = MD; v[50:] = MD; v[50] = LT; v[52:][CH[52:]] = DK
    a = S.POSES[20 if k % 24 > 11 else 0]; z = np.zeros((H, W), bool); g = Pic(); g.v[:] = 9; blit(g.v, a, 64 - len(a[0]) * 1.5, 51, 3); m = g.v != 9; v[grow(m)] = DK; v[m] = g.v[m]; p.shake = int(hit); return p
def six(t):
    """192: six of the twelve, 32 pictures each"""
    who = [('organist', 'slam', 14), ('escapement', 'saw', 16), ('ossuary', 'club', 14), ('cook', 'chop', 12), ('gargoyle', 'swoop', 14), ('lord', 'sword', 14)][t // 32]; k = t % 32; p = Pic(); d = np.load('build/%s.npz' % who[0]); o = d[who[1]][min(len(d[who[1]]) - 1, who[2] + k)][:1792].reshape(56, 32); p.v[:] = np.stack([o >> 6, o >> 4 & 3, o >> 2 & 3, o & 3], -1).reshape(56, 128)
    if k < 3: p.v[:] = np.where(RND < .5, LT, p.v) if k == 0 else p.v
    p.shake = int(k < 5); return p
def over(t):
    """78: the bell again, and all of it turns"""
    p = Pic(); k = sm((t - 14) / 58); a = FRONT.copy(); b = OUT.front(1); p.v[:] = turnover(a, b, k); p.css = 16 * (k > .5); p.shake = int(10 < t < 60); return p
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
    s = np.zeros((H, W), bool); s[top:] = SHAPE[:H - top]; f = np.full((H, W), DK, np.uint8); f[top:] = FRONT[:H - top]; r = rnd(len(LAMPS), 5)
    for (y, x), q in zip(LAMPS, r):
        if y < H - top and (q * 97 + t) % 50 < 3: f[y + top, x] = MD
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
def over_(t): return over(t)
# ---------------------------------------------------------------- what reels.py tells, with the words on the panel instead
def told(n, i):
    """scene i of film n, as it comes and goes there"""
    f, m, text = CUTS[n][i]; k = sum(c[1] for c in CUTS[n][:i]); last = i == len(CUTS[n]) - 1
    def g(t):
        p = f(t % 24 if last and n != 'prologue' else t); v = p.v; still = last and n != 'prologue'
        if not still and t < 5: v[RND * 5 > t + .5] = DK
        if f not in (morning, again, road, pinch, falls) and not still and t > m - 6: v[RND * 6 < t - m + 6] = DK
        if p.css: v[:] = TURN[v]
        if f is tolls and p.fx == 9: p.fx = 99                                              # (there the noise is the bell)
        return p
    return g
def lines(n):
    """-> what the panel says in film n: (picture, words)"""
    o = []; a = 0
    for i, (_, m, text) in enumerate(CUTS[n]):
        m = PAGE.get(n, m) if i == len(CUTS[n]) - 1 else m; t = [q for q in (text or '').split('|') if q and '%' not in q]; o += [(a + 6 + int(k * (m - 6) / len(t)), q) for k, q in enumerate(t)] if i < len(CUTS[n]) - 1 or n == 'prologue' else []; a += m if i < len(CUTS[n]) - 1 else 0
        if not t and i < len(CUTS[n]) - 1 or (n == 'prologue' and not t): o.append((a - m, ' '))
    return o
PAGE = dict(out=384, burn=312, carry=384)                                                   # how long the last page of an ending is
def tale(n): return [(told(n, i), PAGE[n] if n in PAGE and i == len(CUTS[n]) - 1 else m) for i, (f, m, _) in enumerate(CUTS[n])]
FILMS = dict(intro=[(sky, 150), (nearer, 144), (belfry, 146), (dive, 144), (rises, 60), (lambda t: rises(t + 60), 44), (lambda t: rises(t + 104), 52), (six, 192), (over, 80), (arrives, 68)], title=[(title, 399)], title2=[(title2, 201)], bell=[(bells, 411)], guardians=[(twelve, 720)],
    story=tale('prologue'), out=tale('out'), burn=tale('burn'), carry=tale('carry'), test=[(voices.film, voices.LONG)])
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
    with Pool(5) as q: R_ = q.map(shoot, J, 1)
    out = {}
    for n in which:
        for z, k in enumerate(('', '_css', '_fx')): out[n + k] = np.concatenate([r[z] for r, j in zip(R_, J) if j[0] == n])
        L = LENGTH[n]; out[n] = out[n][:L]; out[n + '_css'] = out[n + '_css'][:L]; out[n + '_fx'] = out[n + '_fx'][:L]; o = out[n]; at = []; b = 0; assert len(o) == L
        for _, q in FILMS[n]: k = max(4, min(12, q // 34)) if len(FILMS[n]) < 3 else 4; at += [b + int(q * (i + .55) / k) for i in range(k)]; b += q
        s = Image.new('RGB', (6 * 262, -(-len(at) // 6) * 169))
        for i, a in enumerate(at): d = o[a].reshape(ROWS, 32); v = np.stack([d >> 6, d >> 4 & 3, d >> 2 & 3, d & 3], -1).reshape(ROWS, 128); s.paste(Image.fromarray(PAL[int(out[n + '_css'][a])][v]).resize((256, 165), 0), (i % 6 * 262, i // 6 * 169))
        s.save('build/open_%s.png' % n); print('%s: %d pictures, %.0f s' % (n, len(o), L / 25))
    if set(which) == set(FILMS): np.savez_compressed('build/opening.npz', **out)
if __name__ == '__main__': os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); main(sys.argv[1:] or list(FILMS))
