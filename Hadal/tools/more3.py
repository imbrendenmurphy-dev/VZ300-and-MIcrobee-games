"""Mile three, further: the ash plain and its geysers; basalt that rises and sinks; and somebody very tall, walking."""
from scene import *
import mile3 as M
from more2 import ground
CLIPS = dict(e=480, h=480, i=440)
GEY = [(160, 0, 38), (218, 30, 32), (270, 52, 40), (330, 14, 34), (384, 40, 40), (440, 4, 36), (492, 26, 40), (550, 48, 34), (606, 18, 40), (660, 36, 36), (716, 8, 40), (776, 30, 34), (836, 12, 36), (890, 44, 38), (944, 22, 34)]
def geyser(q, per=66):
    """0 quiet, below 0 it is about to, up to 1 how high"""
    q = q % per; return smooth(20, 25, q) - smooth(40, 48, q) if q >= 20 else -(q > 6) * (q - 6) / 14.
def ash(p):
    a = M.farvents(900 + p); a[(a == 0) & ((X + Y) % 3 < 1)] = 2; r = np.random.default_rng(4)
    for i in range(40): x, y = int((r.integers(0, 300) - p * (1 + i % 3 * .5)) % 150) - 10, int((r.integers(0, 60) + p * .35 + 2 * np.sin(p * .05 + i)) % 60) - 2; (0 <= x < W and 0 <= y < H and a[y, x] == 2) and a.__setitem__((y, x), 0)
    x = X + 2 * p; f = 49 + 3 * (fbm(x[0] / 17, 53) - .5)
    for gx, *_ in GEY: d = np.abs(x[0] - gx); f = f - 5 * np.clip(1 - d / 15, 0, 1) + 4 * np.clip(1 - d / 4, 0, 1)
    s = Y > f; fire = nosol()
    for gx, ph, h in GEY:
        c = gx - 2 * p; k = geyser(p + ph)
        if -16 < c < W + 16:
            if k < 0:
                for j in range(int(-k * 14)): yy, xx = int(46 - (p * 1.7 + j * 5.3) % (6 + 12 * -k)), int(c + 4 * np.sin(j * 2.1 + p * .4)); (0 <= yy < H and 0 <= xx < W) and a.__setitem__((yy, xx), 1)
            elif k > .03: top = 48 - (h - 10) * k; w = 2.6 + 1.6 * np.sin(Y * .6 + p * .9) * .5 + 5 * np.exp(-((Y - top - 2) / 3.4) ** 2); m = (np.abs(X - c) < w) & (Y > top) & (Y < 50); fire |= m; a[grow(m)] = 2; a[m] = 3; a[m & (np.abs(X - c) < w * .4) & ((Y + p * 3) % 7 < 4)] = 1
    rimmed(a, s, np.clip(.9 - (Y - f) * .1 + .6 * (fbm(x / 5, Y / 3) - .5), .1, 1), 2 * p); say(a, p, 8, 60, 'THE ASH PLAIN', 'IT BUBBLES FIRST'); return a, s | fire
def basalt(p):
    a = dark(); v = fbm((X + p * .5) / 15, Y / 10 + 3); a[:] = ramp(np.clip((v - .42) * .8, 0, .26), X + p // 2, Y)
    for i in range(18):                                                                    # far ones, still
        c = i * 22 - p * .5; h = 14 + (i * 13) % 17; m = (np.abs(X - c) < 9) & ((Y > 56 - h) if i % 3 else (Y < h - 5)); a[grow(m)] = 2; lay(a, m, np.where(X - c < -3, .34, .16), -round(c))
    s = nosol(); wd = 18; k0 = int(2 * p) // wd - 1
    for k in range(k0, k0 + 10):
        x0 = k * wd - 2 * p; amp = min(1, max(0, (k - 7) / 4)); mid = 28 + 8 * np.sin(k * .55) * amp; g = 18.5 + 2 * np.sin(k * 1.7); wv = 6.5 * np.sin(p * .05 + k * .8) * amp
        for top in (0, 1):
            e = mid - g + wv * .8 if top else mid + g + wv; u = X - x0; m = (u >= 0) & (u < wd) & ((Y < e) if top else (Y > e)); cap = m & ((Y > e - 4) if top else (Y < e + 4)); t = np.where(u < 5, .62, np.where(u < 13, .36, .16)); t = np.where((u % 18 < 1) | (np.abs(u - 5) < .6) | (np.abs(u - 13) < .6), .02, t); t = np.where((Y + k * 5) % 13 < 1, t * .3, t); t = np.where(cap, (.5 if top else .95) - .1 * (u > 12), t); a[m] = ramp(np.clip(t, .02, 1), X + 2 * p, Y)[m]; ed = m & ((Y > e - 1.1) if top else (Y < e + 1.1)); a[ed] = 1; s |= m
    a[grow(s) & ~s] = 2; M.embers(a, p, 14); say(a, p, 8, 60, 'BASALT', 'IT IS BREATHING'); return a, s
LEGS = [(150, 0), (206, 1.7), (262, 3.3), (330, 5), (388, .8), (446, 2.6), (512, 4.2), (570, 5.9), (626, 1.2), (692, 3), (748, 4.7), (806, .6), (862, 2.2)]
def walker(p):
    a = M.farvents(1400 + p); s = ground(p, a, 51, 3, 63)
    for i in range(4):                                                                     # its body, a long way up; and the legs beyond
        c = (i * 90 + 40 - p) % 360 - 110; b = 6 * np.sin(p * .04 + i); m = tube(a, [(c, 0), (c + 14 + b, 22), (c + 2 - b, 50)], [3.6, 2.6, 1], .34, .05)
    x = X + 1.5 * p; bd = Y < 7 + 3 * np.sin(x / 27) + 1.6 * np.sin(x / 8 + p * .05); rimmed(a, bd, np.clip(.25 + .75 * (Y > 5 + 3 * np.sin(x / 27)) + .4 * (fbm(x / 6, Y / 4) - .5), .1, 1), int(1.5 * p)); s = s | bd
    for x0, ph in LEGS:
        x0 -= 2 * p
        if -44 < x0 < W + 44:
            k = .5 + .5 * np.sin(p * .07 + ph); fx, fy = x0 - 12 + 20 * k, 33 - 14 * smooth(.35, .95, k); kx, ky = x0 + 15 + 3 * k, 11 - 2 * k; m = tube(a, [(x0, 3), (kx, ky)], [6, 4.6], 1., .16, bands=.2) | tube(a, [(kx, ky), ((kx + fx) / 2 + 3, (ky + fy) / 2 - 1), (fx, fy)], [5, 3.6, 1.1], 1., .16, bands=.2); q = np.hypot(X - kx, (Y - ky) * 1.5) < 5.6; rimmed(a, q, .95); s = s | m | q
            for j in range(3): hx, hy = kx + (fx - kx) * (.25 + .22 * j), ky + (fy - ky) * (.25 + .22 * j); tube(a, [(hx, hy), (hx + 7, hy - 2)], [1.2, .4], own=.8)
    say(a, p, 8, 60, 'DO NOT LOOK UP', 'IT HAS NOT SEEN US'); return a, s
FN = dict(e=ash, h=basalt, i=walker)
one = lambda c, i: more_one(FN, CLIPS, c, i, 0)
