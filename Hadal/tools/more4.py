"""Mile four, further: the lamps, whose light burns; crystals that grow as one comes near; glass that goes round."""
from scene import *
import mile4 as M
from mile4 import O, HEX, SPIKE, ICO, backs, glints
CLIPS = dict(e=460, h=460, i=460)
def shore(p, a, seed, top=False, base=52):
    x = X + 2 * p; f = base + 4 * (fbm(x[0] / 17, seed) - .5); s = Y > f; d = Y - f
    if top: c = 3 + 4 * (fbm(x[0] / 19, seed + 5) - .5); s = s | (Y < c); d = np.where(Y < 28, c - Y, d)
    rimmed(a, s, np.clip(.75 + .5 * (noise(x / 3, Y / 2) - .5) - .06 * d, .1, 1), 2 * p, 0, O); a[s & (d < 1)] = 0; return s
LAMPS = [(170, 1, 1, 0), (262, 0, -1, 1), (352, 1, -1, 2), (440, 0, 1, .5), (532, 1, 1, 1.4), (620, 0, -1, 2.3), (708, 1, -1, .3), (800, 0, 1, 1.1), (884, 1, 1, 2)]
def lamps(p):
    a = backs(700 + p, .8); s = shore(p, a, 33, True); hot = nosol()
    for x0, dn, d, ph in LAMPS:
        x = x0 - 2 * p; y = 47 if dn else 8
        if -60 < x < W + 60:
            an = d * p * .036 + ph
            for k in (0, 1):                                                               # two beams, opposite; each reaches so far
                c, q = np.cos(an + k * np.pi), np.sin(an + k * np.pi); u = (X - x) * c + (Y - y) * 1.5 * q; v = np.abs(-(X - x) * q + (Y - y) * 1.5 * c); m = (u > 6) & (u < 37) & (v < 1.7) & ~s; hot |= m; g = (u > 6) & (u < 40) & (v < 5.5) & ~m & (a != 3) & ((X + Y) % 2 < 1); a[g] = 1; a[m] = 3; a[m & (v < .8) & ((u - p * 2) % 9 < 5)] = 0
            m, _ = turned(a, ICO, rot(p * .03 + ph, an, .4), x, y, 10.5, O, 1.1, .16); s = s | m
    glints(a, p); say(a, p, 10, 60, 'THE LAMPS', 'THEIR LIGHT BURNS', cold=True); return a, s | hot
def grown(a, x, base, up, ln, wd, lean, p):
    """mile4.shard, but alive"""
    v = (base - Y) * up * 1.5; u = X - x - lean * v; q = np.clip((ln - v) / (ln * .32 + .01), 0, 1); hw = wd * np.where(v > ln * .68, q, 1); m = (v > -6) & (v < ln) & (np.abs(u) < hw); f = np.clip((u / (hw + 1e-3) + 1) * 2, 0, 3.99); k = f.astype(int); t = np.array([.95, .62, .3, .14])[k]; t = np.where(v > ln * .68, t + .12, t); t = np.where(f - k < .9 / (hw / 2 + .6), .98, t); rimmed(a, m, np.clip(t, .05, 1), -round(x), 0, O); return m
GROW = [(150 + i * 47, i % 2, (35, 30, 38, 32, 28, 36, 31)[i % 7], (.18, -.22, .1, -.12, .25)[i % 5]) for i in range(17)]
def growing(p):
    a = backs(1000 + p, .7); s = shore(p, a, 47, True)
    for i, (x0, top, ln, lean) in enumerate(GROW):
        x = x0 - 2 * p
        if -40 < x < W + 30:
            k = smooth(0, 1, (118 - x) / 62.); z = 3 + (ln - 3) * k + 1.5 * k * np.sin(p * .2 + i); b = 1 if top else 54; up = -1 if top else 1
            for d, r in ((-7, .55), (7, .45)): s = s | grown(a, x + d, b, up, max(2, z * r), 4, lean + d * .035, p)
            s = s | grown(a, x, b, up, z, 6.5, lean, p)
            if 0 < k < .9:                                                                 # it glitters where it grows
                ex, ey = int(x + lean * z), int(b - up * z / 1.5)
                for j in range(4): xx, yy = ex + int(5 * np.sin(j * 2 + p)), ey + int(3 * np.cos(j * 3 + p * 1.3)); (0 <= xx < W and 0 <= yy < H) and a.__setitem__((yy, xx), 0)
    say(a, p, 10, 60, 'IT IS GROWING', 'TOWARDS US', cold=True); return a, s
RING = [(180, 28, 2, 1), (306, 27, 3, -1), (430, 29, 2, 1), (556, 27, 3, -1), (682, 28, 3, 1), (806, 28, 2, -1)]
def orrery(p):
    a = dark(); a[:] = ramp(np.clip(.16 * np.clip(np.sin(np.hypot((X + p * .5) % 150 - 75, (Y - 28) * 1.5) * .28), 0, 1) ** 8, 0, .3), X, Y, O); motes(a, p, 40, 0); s = shore(p, a, 61, True, 53)
    for j, (x0, y0, n, d) in enumerate(RING):
        x = x0 - 2 * p
        if -60 < x < W + 60:
            r = np.hypot(X - x, (Y - y0) * 1.5); k = (np.abs(r - 33) < .8) & ((np.arctan2(Y - y0, X - x) * 20 + p * d).astype(int) % 3 < 1) & (a == 2); a[k] = 1; m, _ = turned(a, HEX, rot(p * .05, p * .04 * d, j), x, y0, 4.8, O, 1., .2); s = s | m
            for i in range(n): an = d * p * .04 + i * 2 * np.pi / n + j; m, _ = turned(a, (SPIKE, ICO)[i % 2], rot(p * .06 + i, p * .05, i + p * .03), x + 33 * np.cos(an), y0 + 22 * np.sin(an), (3.4, 6.2)[i % 2], O, 1., .14); s = s | m
    say(a, p, 10, 60, 'GLASS MOONS', 'FLY WITH THEM', cold=True); return a, s
FN = dict(e=lamps, h=growing, i=orrery)
one = lambda c, i: more_one(FN, CLIPS, c, i, 1)
