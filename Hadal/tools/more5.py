"""Mile five, further: the line, still making something; steam; the saws."""
from scene import *
import mile5 as M
CLIPS = dict(e=460, h=460, i=460)
def frame(p, a, y0=4, y1=52):
    x = X + 2 * p; m = (Y < y0) | (Y > y1); rimmed(a, m, np.where(Y > 28, .95 - .2 * (Y - y1), .35 + .6 * (Y > y0 - 1.6)) - .3 * (x % 20 < 1), 2 * p); return m
HANG = [(150 + i * 58, (9, 15, 11, 17, 8, 13)[i % 6], i % 3) for i in range(22)]; CART = [(190 + i * 71, (7, 11, 6, 9, 12)[i % 5]) for i in range(10)]
def line(p):
    """things hang from a chain that runs towards us; under it a belt runs the other way"""
    a = M.back(900 + p, .7); s = frame(p, a, 4, 51); x = X + 3 * p; ch = (Y > 4) & (Y < 7) & (x % 6 < 4); a[(Y > 3) & (Y < 8)] = 2; a[ch] = 1; s = s | (Y < 7)
    for x0, y, k in HANG:
        c = x0 - 3 * p + 20
        if -16 < c < W + 16:
            c += 1.6 * np.sin(p * .11 + x0); rod = (np.abs(X - c) < 1.2) & (Y > 5) & (Y < y); rimmed(a, rod, .8); u, v = X - c, Y - y
            if k == 0: m = (np.abs(u) < 8) & (v >= 0) & (v < 10); t = np.where((np.abs(u) > 6.4) | (v < 1.2) | (v > 8.8) | (np.abs(np.abs(u) * 1.35 - np.abs(v - 5) * 0 - v + 1) < .8), 1, .32)
            elif k == 1: q = np.hypot(u, (v - 6) * 1.5); m = q < 9; t = np.where((q > 7) | (q < 2.4), .95, .3) + .3 * (np.abs(np.sin(np.arctan2(v - 6, u) * 3 + p * .1)) < .2)
            else: m = ((np.abs(u) < 3.4) & (v >= 0) & (v < 12)) | ((np.abs(u) < 7) & (v > 2) & (v < 5)) | (np.hypot(u, (v + .5) * 1.5) < 4.4); t = .75 - .09 * u          # a man of iron, not finished
            rimmed(a, m, np.clip(t, .08, 1), -round(c), -y); s = s | m | rod
    for x0, h in CART:
        c = x0 - 1.5 * p
        if -16 < c < W + 16: y = 51 - h; u, v = X - c, Y - y; m = (np.abs(u) < 7) & (v >= 0) & (v < h); t = np.where((v < 1.2), 1, .62 - .05 * u - .35 * (np.abs((v % 6) - 3) < .7)); rimmed(a, m, np.clip(t, .08, 1), -round(c), -y); s = s | m
    b = (Y > 50.5) & (Y < 52); a[b] = np.where((X + int(1.5 * p)) % 8 < 5, 1, 2)[b]; say(a, p, 10, 60, 'THE LINE', 'NOBODY TOLD IT TO STOP'); return a, s
JETS = [(150 + i * 44, i % 3 == 1, (i * 29) % 64, (22, 19, 25, 18, 23)[i % 5]) for i in range(18)]
def steam(p):
    a = dark(); x = X + p
    for y0, w in ((12, 3), (22, 2), (37, 3), (44, 2)): m = np.abs(Y - y0 - 3 * np.sign(np.sin(x / 37. + y0))) < w; a[grow(m)] = 2; lay(a, m, np.clip(.2 - .06 * (Y - y0), .04, .24), p)
    q = (x % 74 < 3) & ((Y + X) % 2 < 1); a[q] = 0; s = frame(p, a, 4, 51); j_ = nosol()
    for x0, top, ph, h in JETS:
        c = x0 - 2 * p
        if -18 < c < W + 18:
            t = (p + ph) % 64; k = smooth(24, 29, t) - smooth(42, 50, t); by = 5 if top else 50; sg = 1 if top else -1; v = (Y - by) * sg; m = (np.abs(X - c) < 5) & (v > -2) & (v < 4); rimmed(a, m, np.clip(.8 - .12 * (X - c), .1, 1)); s = s | m
            if 8 < t < 24:                                                                 # it hisses first
                for j in range(5): xx, yy = int(c + 3 * np.sin(j * 2 + t)), int(by + sg * (4 + (t * 1.3 + j * 3) % 10)); (0 <= xx < W and 0 <= yy < H) and a.__setitem__((yy, xx), 1)
            if k > .03:
                z = 4 + h * k; w = 2 + .15 * v + 1.3 * np.sin(v * .8 - p * 1.3); m = (np.abs(X - c) < w) & (v > 3) & (v < z); a[grow(m)] = 2; n = noise(X / 2.2, Y / 2. - sg * p * 1.2); a[m] = np.where(n > .42, 1, 0)[m]; j_ |= m
    say(a, p, 10, 60, 'STEAM', 'IT HISSES FIRST'); return a, s | j_
SAWS = [(160 + i * 56, (0, 2.2, 4.1, 1.2, 5.3)[i % 5], (11, 9, 12.5)[i % 3], (.055, .07, .048)[i % 3]) for i in range(14)]
def saws(p):
    a = M.back(1300 + p, .6); s = frame(p, a, 4, 52)
    for x0, ph, r, v in SAWS:
        x = x0 - 2 * p
        if -20 < x < W + 20:
            m = (np.abs(X - x) < 1.6) & ~s; a[(np.abs(X - x) < 2.8) & ~s] = 2; a[m & (Y % 3 < 2)] = 0; y = 28 + 16 * np.sin(p * v + ph); d = np.hypot(X - x, (Y - y) * 1.5); q = np.arctan2((Y - y) * 1.5, X - x) - p * .35; z = (q * 11 / (2 * np.pi)) % 1; m = d < r + 3.4 * (1 - z); t = .5 + .3 * np.clip((-.6 * (X - x) - .7 * (Y - y) * 1.5) / r, -1, 1); t = np.where(d > r - 1, 1, t); t = np.where(np.abs(d - r * .6) < .7, .1, t); t = np.where((np.abs(np.sin(q * 1.5)) * d < 1.2) & (d < r * .6), .1, t); rimmed(a, m, np.clip(t, .08, 1), -round(x), -round(y)); a[d < 1.8] = 2; s = s | m
            if abs(np.sin(p * v + ph)) > .93:                                              # sparks where it bites
                for j in range(7): xx, yy = int(x - 4 - (p * 3 + j * 5) % 16), int((51 if np.sin(p * v + ph) > 0 else 5) - np.sign(np.sin(p * v + ph)) * ((j * 3 + p) % 7)); (0 <= xx < W and 0 <= yy < H) and a.__setitem__((yy, xx), 1)
    say(a, p, 10, 60, 'THE SAWS'); return a, s
FN = dict(e=line, h=steam, i=saws)
one = lambda c, i: more_one(FN, CLIPS, c, i, 0)
