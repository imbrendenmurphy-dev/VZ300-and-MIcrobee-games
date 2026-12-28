"""The films' pictures: 64 x 128 dots of 0 to 3 and which colour set.   py tools/scenes.py -> build/look_film_NAME.png"""
import numpy as np, math, os, sys, random, functools
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, 'tools')
import art as A
M = A.M; ell, poly, rim, line, xx, yy, TX, CHK, dot = M.ell, M.poly, M.rim, M.line, M.xx, M.yy, M.TX, M.CHK, M.dot; G, Y, B, R = 0, 1, 2, 3
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., t))); NP = np.array(A.NIGHT, np.uint8)
def put(I, a, x, y):
    for j in range(a.shape[0]):
        for i in range(a.shape[1]):
            if a[j, i] != 255 and 0 <= y + j < 64 and 0 <= x + i < 128: I[y + j, x + i] = a[j, i]
@functools.lru_cache(None)
def _sea(n): return A.sea(n)
@functools.lru_cache(None)
def _sky(n): return A.night_sky() if n else A.sky()
def sheet(I, L, night, dy=0):
    L = np.roll(L, dy, 0); m = L != 255; I[m] = (NP[L.clip(0, 3)] if night else L)[m]
def game(f, night, hd=0, lean=0, trim=0, dy=0, boat=True, still=1.):
    """the sailing view as src/sea.asm makes it"""
    I = np.zeros((64, 128), np.uint8); o = (hd & 127) * 4; I[:25] = _sky(night)[:, o:o + 128]; p = int(f * still); q = _sea(night)[p % 16]; I[25:56] = np.roll(q, -4 * ((hd - 11 * (p // 16)) & 31), 1)
    if night: put(I, A.moon(), (A.MOONA - hd) * 4 + 52, 3); put(I, A.glitter(f // 8 & 1), (A.MOONA - hd) * 4 + 52 - 4, 26)
    I[56] = 0; I[57:] = 2; return I
def boat(I, f, night, lean=0, trim=0, dy=0, wake=True):
    y = int(round(1.2 + 1.2 * math.sin(f / 4 % 16 * math.pi / 8))) + dy
    for L in ((A.wake(f >> 1 & 1),) if wake else ()) + (A.sail(lean, 0, trim), A.hull(lean)): sheet(I, L, night, y)
    I[56] = 0; I[57:] = 2
# ---------------------------------------------------------------- the whale.  The same view as the game's, so that it seems to go on
HOME = 186
def whale(f, n):
    I = game(f, True, HOME, still=.12); wl = 41; r = random.Random(f // 2)
    if 40 <= f < 75:                                                                    # rings on the water
        t = (f - 40) / 35
        for k in (0, 6): m = ell(92, wl + 1, 4 + t * 30 - k, 1 + t * 5 - k * .2) if t * 30 > k else None; m is not None and I.__setitem__(rim(m) & (yy > 27) & (yy < 56), Y)
    if 62 <= f < 235:                                                                   # its back: long, with the moon along the top
        up = ease((f - 62) / 55) * (1 - ease((f - 190) / 40)); cx = 124 - (f - 62) * .22; h = 21 * up; x = xx - cx
        top = wl - h * np.clip(1 - np.abs(x / 46.) ** 2.4, 0, 1) + (x > 20) * (x - 20) * .10 * up; m = (yy >= top) & (yy < wl) & (np.abs(x) < 46)
        I[m] = G; I[m & (yy < top + 1.5)] = Y; I[m & (yy > top + h * .45) & (TX < (yy - top - h * .45) / max(1, h * .7))] = B; I[rim(m) & (yy < wl)] = B
        for k in range(6): y = wl - 1 - k * 2; g = m & (yy == y) & (x < -14 + k * 2) & (x > -44) & ((xx + k) % 9 < 7); I[g] = B if k % 2 else Y                        # the pleats of its throat
        if up > .75:
            ex, ey = int(cx - 22), int(wl - h * .52); shut = 118 <= f < 124; I[ell(ex, ey, 3.6, 2.4)] = B; (I.__setitem__(ell(ex, ey, 2.2, 1.5), Y), dot(I, ex + (-1 if f > 100 else 0), ey, B)) if not shut else line(I, ex - 2, ey, ex + 2, ey, Y)
        I[wl, max(0, int(cx - 46 * (up > .1))):int(cx + 46)] = Y
        for i in range(16): x0 = cx + r.uniform(-48, 48); line(I, x0, wl + r.randint(0, 3), x0 + r.randint(2, 6), wl + r.randint(0, 3), G if i % 2 else Y)
        if 128 <= f < 160:                                                              # it breathes out
            t = (f - 128) / 32; q = random.Random(4)
            for i in range(70):
                a = q.uniform(-.5, .5); s = q.uniform(.4, 1); u = min(1, t * 2.2) * s; dot(I, cx - 6 + a * 22 * u * (1 + t), wl - h - 22 * u + 26 * max(0, t - .3) ** 1.5 * (.5 + s), Y if i % 3 else G)
    if 226 <= f < 300:                                                                  # its tail, very slowly
        up = ease((f - 226) / 28) * (1 - ease((f - 268) / 30)); y = wl - 24 * up; cx = 84; s = min(1, up * 1.3); m = (np.abs(xx - cx) < 2 + (yy - y) * .16) & (yy > y) & (yy < wl)
        for k in (-1, 1): m |= poly([(cx, y + 5), (cx + k * 8 * s, y - 3), (cx + k * 23 * s, y - 6 * s), (cx + k * 15 * s, y + 3), (cx + k * 4, y + 7)]) & (yy < wl)
        I[m] = G; e = m & ~np.roll(m, 1, 0); I[e] = Y; I[m & (xx > cx + 1) & CHK] = B; I[rim(m) & (yy < wl)] = B; q = random.Random(9)
        if up > .3:
            for i in range(22): x0 = cx + q.uniform(-20, 20) * s; dy = (f * .9 + q.random() * 18) % 18; y1 = y + 2 + dy; y1 < wl and dot(I, x0, y1, Y)
        I[wl, int(cx - 14):int(cx + 14)] = Y
    if 296 <= f < 325: t = (f - 296) / 29; m = ell(84, wl + 1, 6 + t * 34, 1.5 + t * 6); I[rim(m) & (yy > 27) & (yy < 56) & (TX > t * .8)] = Y
    boat(I, f, True, -1 if 100 < f < 250 else 0, wake=False, dy=-int(round(2 * math.sin(max(0, min(1, (f - 100) / 120)) * 9.4)))); return I, 0
# ---------------------------------------------------------------- the glass goes
def tower(I, x, y, w, top, lit, f=0):
    """a lighthouse, its foot at x, y"""
    h = y - top; q = np.abs(xx - x) < w * (.62 + .38 * (yy - top) / h); m = q & (yy > top) & (yy <= y); k = ((yy - top) * 7 // max(1, h)) % 2; I[rim(m) & (yy <= y)] = B; I[m] = np.where(k == 1, R, Y)[m]; I[m & (xx > x + w * .3) & CHK] = B
    g = (np.abs(xx - x) < w * .62) & (yy <= top) & (yy > top - w * .8); I[g] = Y if lit else B; I[g & (np.abs(xx - x) < 1)] = B; I[int(top)] = np.where(np.abs(xx[0] - x) < w * .85, B, I[int(top)]); r = poly([(x - w * .9, top - w * .8), (x, top - w * 1.5), (x + w * .9, top - w * .8)]); I[r] = R; I[rim(r)] = B
def rays(I, x, y, a, far=140, w=.10, c=Y):
    """a hand of light, turning in the plane of the picture"""
    dx, dy = xx - x, (yy - y) * 1.5; d = np.hypot(dx, dy); q = np.abs((np.arctan2(dy, dx) - a + math.pi) % (2 * math.pi) - math.pi); m = (q < w) & (d > 5) & (d < far); I[m & (TX > np.clip(d / far - .25, 0, .85)) & ((I == B) | (I == G) & (yy < 40))] = c
def beam(I, x, y, a, far=140, w=.10, c=Y):
    """a lighthouse's: it goes round level, a = 0 to the right, a quarter turn on towards us, then left, then away over the sea.  So it is never under the lamp's island: away
    from us it is short, thin and sinks a little to the horizon; towards us it is short, wide and rises; straight at us the lamp flares"""
    co, si = math.cos(a), math.sin(a); r = far * abs(co) * (1 + .25 * si); k = 1 if co > 0 else -1; d = (xx - x) * k; t = d / max(r, 1)
    ax = y + t * (-7 * si if si > 0 else -5 * si); hw = .5 + t * (far * w * .62) * (1 + .7 * si); m = (d > 3) & (t < 1) & (np.abs(yy - ax) < hw)
    I[m & (TX > np.clip(t * 1.1 - .2, 0, .9)) & ((I == B) | (I == G) & (yy < 40))] = c
    if si > .9:
        q = (si - .9) * 10; I[(np.abs(xx - x) * .667 + np.abs(yy - y) < 2 + 5 * q) & ((np.abs(xx - x) < 1.2) | (np.abs(yy - y) < .8) | (np.hypot((xx - x) * .667, yy - y) < 1 + 2.6 * q))] = c
def nightsky(I, seed=5, n=46):
    r = random.Random(seed); I[:] = B; [dot(I, r.randint(0, 127), r.randint(0, 40), Y if i % 3 else G) for i in range(n)]
def waves(I, f, y0, seed=2, c=(G, Y), n=26):
    r = random.Random(seed)
    for i in range(n): y = r.randint(y0 + 2, 63); x = (r.randint(0, 160) + f * .12 * (1 + (y - y0) * .1)) % 160 - 20; line(I, x, y, x + r.randint(2, 6), y, c[i % 4 == 0])
def bigull(I, x, y, wing, s=1., glass=False, flip=False):
    k = -1 if flip else 1; up = math.sin(wing); m = ell(x, y, 7 * s, 3.4 * s) | ell(x + k * 7 * s, y - 2.5 * s, 3.4 * s, 2.6 * s); w = poly([(x - 3 * s, y), (x + 4 * s, y), (x - k * 5 * s, y - 13 * s * up - 1), (x - k * 9 * s, y - 12 * s * up)]); m |= w | poly([(x - k * 6 * s, y - 1), (x - k * 12 * s, y - 2.5), (x - k * 12 * s, y + 2)])
    I[rim(m)] = B; I[m] = Y; I[w & CHK] = G; line(I, x + k * 10 * s, y - 2 * s, x + k * 13 * s, y - 1.6 * s, R, 1); dot(I, x + k * 8 * s, y - 3 * s, B)
    if glass: q = ell(x + k * 14 * s, y + 1.5 * s, 3.8 * s, 3.2 * s); I[rim(q)] = B; I[q] = G; I[ell(x + k * 13 * s, y + .5 * s, 1.6 * s, 1.2 * s)] = Y
def opening(f, n):
    I = np.zeros((64, 128), np.uint8)
    if f < 92:                                                                          # Callow, and its light going round
        nightsky(I); m = ell(100, 12, 9, 6); I[m] = Y; I[(ell(97, 11, 2.4, 1.5) | ell(103, 14, 1.8, 1.2))] = G; h = 14 * np.exp(-((xx - 38) / 30.) ** 2) + 6 * np.exp(-((xx - 70) / 14.) ** 2); g = (yy > 44 - h) & (yy < 45) & (h > .8)
        a = f * .11; beam(I, 40, 14, a); beam(I, 40, 14, a + math.pi); I[g] = G; I[g & (xx > 44) & CHK] = B; I[45] = np.where(np.abs(xx[45] - 45) < 48, Y, G); I[46:] = B; tower(I, 40, 33, 5, 18, True); waves(I, f, 45)
        if f > 40: t = (f - 40) / 52; bigull(I, 128 - t * 74, 24 - 8 * math.sin(t * 2.4), f * .7, .55, flip=True)
    elif f < 178:                                                                       # in the lamp room
        k = f - 92; I[:] = B; gone = k >= 58; c = (52, 29)
        if not gone:
            d = np.hypot(xx - c[0], (yy - c[1]) * 1.5); a = np.arctan2((yy - c[1]) * 1.5, xx - c[0]) + k * .05; I[(np.cos(a * 6) > .35) & (d > 17) & (TX > d / 90.)] = Y
        for x in (6, 34, 70, 98, 124): I[:46, x:x + 2] = R
        I[46:] = R; I[46] = Y; I[(yy > 50) & CHK] = B; I[38:46, 44:61] = R; I[38, 44:61] = Y; I[39:46:2, 45:60] = B
        if not gone: q = ell(52, 29, 11, 8.6); I[rim(q)] = B; I[q] = G; [I.__setitem__(rim(ell(52, 29, r, r * .75)) & q, Y) for r in (3, 6, 9)]; I[ell(48, 25, 3, 1.6)] = Y
        elif k < 66: [line(I, 52 + math.cos(a) * 4, 29 + math.sin(a) * 3, 52 + math.cos(a) * 11, 29 + math.sin(a) * 8, Y) for a in np.arange(0, 6.28, .8)]
        t = ease(k / 22) if k < 58 else 1 - ease((k - 62) / 22) * 1.4; x = 128 - 34 * t; tilt = 2 * (22 < k < 34) + (34 <= k < 44) * -1; y = 34 + tilt
        if k < 58:                                                                      # it looks at it, first with one eye and then with the other
            b = ell(x + 6, y + 8, 14, 9); hd = ell(x - 8 - (k > 48) * 6, y - 3, 7, 5.5); m = b | hd | poly([(x - 9, y - 3), (x + 2, y - 2), (x + 2, y + 10), (x - 9, y + 8)]); I[rim(m)] = B; I[m] = Y; I[b & (yy > y + 9) & CHK] = G; hx = x - 8 - (k > 48) * 6; I[poly([(hx - 6, y - 5), (hx - 14, y - 2), (hx - 6, y)])] = R; I[ell(hx - 1 + (k > 34) * -2, y - 4, 1.6, 1.3)] = B; line(I, x + 3, y + 16, x + 3, 46, R); line(I, x + 8, y + 16, x + 8, 46, R)
            if 24 < k < 34: M.say(I, '?', int(x) - 4, int(y) - 17, Y)
        else: bigull(I, 128 - t * 50, 34 - (k - 58) * .7, k * .9, 1.3, True)
        if not gone and k > 52: I[TX < .5] = np.where(I[TX < .5] == B, Y, I[TX < .5]) if k > 55 else I[TX < .5]
    else:                                                                               # off, across the moon.  The light is out
        k = f - 178; nightsky(I, 8); m = ell(74, 25, 24, 16.5); I[m] = Y; I[(ell(66, 20, 5, 3) | ell(82, 31, 6, 4) | ell(80, 17, 3, 2)) & (TX > .35)] = G; h = 9 * np.exp(-((xx - 14) / 16.) ** 2); I[(yy > 54 - h) & (yy < 55)] = G; I[55] = G; I[56:] = B; tower(I, 14, 46, 2.6, 36, False); waves(I, f, 55, n=9)
        x = 20 + k * 1.7; y = 34 - 10 * math.sin(k / 70 * 2.2); s = 1.05 - k * .006; w = I.copy(); bigull(I, x, y, k * .55, s, True); q = I != w; I[q & m & (I == Y)] = R
    return I, 0
# ---------------------------------------------------------------- landfall at Gull Rock
def landfall(f, n):
    t = ease(f / 125) * 1.; z = 1 + 1.9 * t; I = np.zeros((64, 128), np.uint8); I[:] = 0; sk = A.sky(); I[:25] = sk[:, 60:188]; hz = 25 + int(5 * t); I[25:hz + 1] = 0
    X = (xx - 66) / z; pr = [(-50, 0), (-44, 4), (-38, 12), (-30, 15), (-24, 13), (-18, 17), (-6, 18.5), (2, 15), (8, 9), (14, 11), (22, 15.5), (30, 14), (36, 7), (44, 3), (52, 0)]; h = np.interp(X[0], *zip(*pr)) * z * .72 + M.noise(4 * z, 3, 5)[0] * 2.2 * (np.abs(X[0]) < 46); m = (yy > hz - h[None]) & (yy <= hz) & (h[None] > .6)
    d = yy - (hz - h[None]); I[m] = 0; st = ((X * 2 + 40).astype(int) * 7 + (yy / z).astype(int) * 0) % 5; I[m & (st == 1) & (d > 2)] = 2; I[m & (np.gradient(h)[None] < -.35) & CHK] = 2; I[m & (d < 2.2 * z ** .5)] = 1; I[rim(m) & (yy <= hz)] = 2
    c = ell(66 + 21 * z, hz, 4 * z, 5.5 * z) & (yy <= hz); I[c] = 2                      # the cave, under water but for its brow
    b = (yy > hz) & (yy < hz + 1 + 2.4 * z * t + 1) & (np.abs(X) < 50); I[yy > hz] = 1; I[b] = 3; I[rim(b) & (yy > hz + 1)] = 0; r = random.Random(3)
    for i in range(34):
        y = r.uniform(0, 1); v = (y + f * .010 * (1 - t * .75)) % 1; j = hz + 5 + 3 * t * z * .6 + v * v * 30; x = 64 + (r.uniform(-90, 90)) * (.4 + v); w = 2 + v * 9
        if j < 56: line(I, x, j, x + w, j, 0); v > .3 and line(I, x + 2, j + 1, x + w * .8, j + 1, 2)
    for i in range(7):                                                                  # gulls, who live here
        a = f * (.05 + i * .006) + i * 2.1; x, y = 66 + math.cos(a) * (18 + i * 5) * z * .6, 13 + math.sin(a) * 5 + i % 3; q = math.sin(f * .6 + i) > 0; M.art(I, "2.2 .2." if q else ".2. 2.2", x, y, {'2': 2}) if z < 2 else M.art(I, "2...2 02.20 ..2.." if q else "..2.. 02.20 2...2", x, y, {'2': 2, '0': 0})
    k = f - 112
    for L in ((A.wake(f >> 1 & 1),) if f < 118 else ()) + ((A.sail(0, 0, f < 60),) if k < 0 else ()) + (A.hull(0),): sheet(I, L, False, int(round(math.sin(f * .3))) - int(6 * t))
    if k >= 0: line(I, 65, 19 + 0, 65, 38, 2, 2); M.art(I, "33333333 .333333.", 62, 36 + min(4, k // 3), {'3': 0})        # the sail comes down
    I[56] = 0; I[57:] = 2
    if f > 40: M.say(I, 'GULL ROCK'[:max(0, (f - 40) // 3)], 46, 58, 0)
    return I, 1
# ---------------------------------------------------------------- Old Tom wakes
def tomfilm(f, n):
    """from low over the water: the moon, an island like any other; then its near end lifts, and opens an eye"""
    I = np.zeros((64, 128), np.uint8)
    if f < 190:
        nightsky(I, 11, 60); m = ell(30, 13, 10, 6.7); I[m] = Y; I[(ell(27, 12, 2.6, 1.6) | ell(34, 15, 1.9, 1.3))] = G; w = 46 + round(.8 * math.sin(f * .12)); up = ease((f - 70) / 70); breath = .8 * math.sin(f * .07)
        h = (17 + breath) * np.sqrt(np.clip(1 - ((xx - 52) / 44.) ** 2, 0, 1)); s = (yy > w - h) & (yy < w); I[s] = G; I[s & (xx > 56) & CHK] = B; I[s & (yy < w - h + 1.6)] = Y
        for k in (-26, -9, 9, 26): c = np.abs(xx - 52 - k * (1 - (w - yy) / 60.)) < .8; I[s & c] = B
        I[s & (np.abs(yy - (w - 8)) < .6)] = B; I[s & (yy > w - 3)] = R
        for x, r in ((30, 4), (42, 5), (58, 4.4), (70, 4)): y = w - 17 * math.sqrt(max(0, 1 - ((x - 52) / 44) ** 2)) - breath; q = ell(x, y - 3, r, r * .8); I[rim(q)] = B; I[q] = G; I[q & (xx < x)] = Y; line(I, x, y, x, y + 2, R)
        if 10 < f < 66:                                                                 # the conch, from somebody very small on his back
            line(I, 50, w - 21, 50, w - 18, R, 2); dot(I, 50, w - 22, Y); t = (f - 10) % 19 / 19
            for k in (0, .5): r = 3 + ((t + k) % 1) * 26; q = rim(ell(52, w - 22, r, r * .66)); I[q & (yy < w - 20) & (TX > (t + k) % 1)] = Y
        hx, hy = 103, w + 9 - 27 * up; nk = poly([(84, w), (90, w - 9), (hx - 4, hy + 5), (hx + 5, hy + 7), (102, w)]) & (yy < w)
        if up > .05:
            hd = (ell(hx, hy, 13, 8.4) | ell(hx + 9, hy + 2.4, 8, 5)) & (yy < w); m = hd | nk; I[m] = G; I[m & (xx < hx - 3) & CHK] = B; I[rim(m) & (yy < w)] = B; I[hd & (yy < hy - 5.5)] = Y; line(I, hx + 5, hy + 5, hx + 16, hy + 4, B) if hy + 5 < w else None
            o = ease((f - 142) / 16)
            if hy < w - 4:
                if o < .15: line(I, hx + 2, hy - 1, hx + 8, hy - 1, B)
                else: q = ell(hx + 5, hy - 1, 3.8, 3 * o); I[rim(q)] = B; I[q] = Y; dot(I, hx + 5, hy - 1, B); dot(I, hx + 6, hy - 1, B)
            r = random.Random(4)
            for i in range(26):                                                         # water runs off him
                x = hx + r.uniform(-13, 15); y = hy + 6 + (f * 1.1 + r.random() * 30) % 30; f < 176 and y < w and dot(I, x, y, Y if i % 3 else G)
        I[w:] = B; I[w, 8:118] = Y; waves(I, f, w, 7)
        if 72 < f < 150: t = (f - 72) / 78; q = rim(ell(103, w + 3, 8 + t * 40, 1.5 + t * 7)); I[q & (yy > w)] = Y
        return I, 0
    k = f - 190; I[:] = G; I[CHK & (yy < 24)] = Y; I[(TX > .82)] = B                   # and the eye itself, with the moon in it.  And who else is
    r = random.Random(9)
    for i in range(11): a = -2.9 + i * .26; line(I, 64 + math.cos(a) * 47, 34 + math.sin(a) * 25, 64 + math.cos(a) * 60, 34 + math.sin(a) * 34, B, 2)
    o = ease(k / 14) * (0 if 60 <= k < 64 else .4 if k in (58, 59, 64, 65) else 1); e = ell(64, 34, 42, 21 * max(.04, o)); I[rim(e) | rim(rim(e) | e)] = B; I[e] = Y
    ir = ell(64 + 3 * math.sin(k * .04), 34, 19, 14.6) & e; I[ir] = R; I[ir & CHK & (yy > 34)] = B; q = ell(64 + 3 * math.sin(k * .04), 34, 12, 9.4) & e; I[q] = B; mo = ell(58 + 3 * math.sin(k * .04), 30, 4, 2.8) & e; I[mo] = Y
    if o > .6: x = int(68 + 3 * math.sin(k * .04)); I[37:41, x:x + 3] = G; I[35:37, x:x + 3] = Y; I[34, x:x + 3] = R                                     # that is us
    return I, 0
FILMS = [('open', opening, 250), ('landfall', landfall, 150), ('whale', whale, 350), ('tom', tomfilm, 325)]
if __name__ == '__main__':
    from PIL import Image
    for n, fn, c in FILMS:
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        t = [np.repeat(np.repeat(M.PAL[s][np.pad(I, 1, constant_values=2)], 3, 0), 2, 1) for I, s in (fn(int(i * (c - 1) / 19), c) for i in range(20))]; Image.fromarray(np.concatenate([np.concatenate(t[i:i + 4], 1) for i in range(0, 20, 4)])).save('build/look_film_%s.png' % n)
