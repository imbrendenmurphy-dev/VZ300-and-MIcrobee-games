"""Mile six, further: the drifters; the coils of something; and the wall that looks back."""
from scene import *
import mile6 as M
CLIPS = dict(h=440, i=440, e=440)
JEL = [(150 + i * 52, (16, 36, 24, 42, 12, 30)[i % 6], (10, 13, 8.5)[i % 3], i * 1.3) for i in range(16)]
def drift(p):
    a = M.deepback(1000 + p, .7); motes(a, p, 40); s = nosol()
    for i in range(6):                                                                     # small ones, far off
        x, y = (i * 47 - p * .7) % 190 - 30, 10 + i * 17 % 34 + 3 * np.sin(p * .05 + i); m = (np.hypot((X - x) / 5, (Y - y) / 3.2) < 1) & (Y < y + 1); lay(a, m, .3, 0); k = (np.abs(X - x) < 4) & (Y > y + 1) & (Y < y + 8) & (X.astype(int) % 3 == int(x) % 3) & (Y % 2 < 1); a[k] = 0
    for x0, y0, r, ph in JEL:
        x = x0 - 2 * p
        if -24 < x < W + 24:
            b = np.sin(p * .11 + ph); y = y0 + 5 * np.sin(p * .035 + ph) - 1.4 * b; rx, ry = r * (1 + .12 * b), r * .72 * (1 - .12 * b)
            for j in range(5):                                                             # what it trails: thin, and only two thirds of it counts
                u = np.linspace(0, 1, 9); px = x + (j - 2) * rx * .36 + 2.4 * np.sin(u * 5 - p * .12 + j + ph) * u; py = y + u * r * 1.25; m = tube(a, np.stack([px, py], -1), np.linspace(1.3, .7, 9), own=.5 if j % 2 else .85); s = s | (m & (Y < y + r * .8))
            u, v = (X - x) / rx, (Y - y) / ry; q = u * u + v * v; m = (q < 1) & (v < .28 + .1 * np.sin(u * 9 + p * .2)); t = np.clip(.25 - .4 * u - .55 * v, .08, 1); t = np.where(q > .78, 1, t); t = np.where((np.abs(np.sin(np.arctan2(v - .4, u) * 5)) < .16) & (q < .8), .85, t); rimmed(a, m, t, -round(x), -round(y)); s = s | m
    say(a, p, 10, 60, 'DRIFTERS', 'THEY DO NOT CARE'); return a, s
def coils(p):
    """one body, over and under and over again, and it slides along itself"""
    a = M.veil(400 + p); a[(a != 2) & (Y > 30)] = 2; x = X + 2 * p; r = 52 + 2 * (fbm(x[0] / 15, 121) - .5); g = Y > r; s = g.copy(); rimmed(a, g, np.clip(.7 - .1 * (Y - r), .1, 1), 2 * p)
    for i in range(12):
        c = 176 + i * 78 - 2 * p
        if -50 < c < W + 50:
            up = i % 2 == 0; h = ((30, 27, 33)[i % 3]) * (.74 + .26 * np.sin(p * .06 + i * 1.7)); u = np.linspace(-1, 1, 15); w = 22 + 2 * np.sin(p * .05 + i); py = (56 - h * np.cos(u * 1.57) ** .8) if up else (h * np.cos(u * 1.57) ** .8 - 1); m = tube(a, np.stack([c + u * w, py], -1), 6.6, .95, .2, bands=.3, phase=-p * .5 * (1 if up else -1)); s = s | m
            for j in range(2, 13, 2): yy = py[j] + (-5.4 if up else 5.4); q = tube(a, [(c + u[j] * w, yy + (1 if up else -1)), (c + u[j] * w - 3, yy + (-2.6 if up else 2.6))], [1.8, .5], own=.9); s = s | q
    say(a, p, 10, 60, 'IT IS ALL ONE BODY'); return a, s
EYES = [(150 + i * 38, i % 2, (8.5, 6.5, 10, 7.5)[i * 3 % 4], (i * 37) % 90) for i in range(19)]
def lidk(p, ph): t = (p + ph) % 90; return smooth(18, 28, t) - smooth(66, 74, t)
def place(i, p): x0, top, r, ph = EYES[i]; return x0 - 2 * p, (9 if top else 47), r, lidk(p, ph)
def shots(p):
    """which eyes fire at picture p: -> [(x, y)]"""
    return [(x - 6, y) for i in range(len(EYES)) for x, y, r, k in [place(i, p)] if (p + EYES[i][3]) % 90 == 46 and 46 < x < 122]
def eyes(p):
    a = M.deepback(1300 + p, .5); x = X + 2 * p; f = 45 + 4 * np.sin(x / 31.) + 3 * (fbm(x / 9, 131) - .5); c = 11 + 4 * np.sin(x / 27. + 2) + 3 * (fbm(x / 8, 141) - .5); s = (Y > f) | (Y < c); d = np.where(Y > 28, Y - f, c - Y); t = .5 + .3 * np.sin(d * .9 + 4 * fbm(x / 9, Y / 6) - p * .06) - .02 * d; t = np.where(d < 1.2, 1, t); rimmed(a, s, np.clip(t, .06, 1), 2 * p)
    for i in range(len(EYES)):
        ex, ey, r, k = place(i, p)
        if -14 < ex < W + 14:
            u, v = X - ex, (Y - ey) * 1.5; q = np.hypot(u, v); m = q < r + 2; rimmed(a, m, np.clip(.66 - .05 * u - .05 * v, .15, 1), -round(ex), -ey); s = s | m; al = (np.abs(v) < np.sqrt(np.clip(1 - (u / r) ** 2, 0, 1)) * r * .78 * k); a[(np.abs(v) < 1) & (np.abs(u) < r)] = 2
            if k > .1:
                a[al] = 1; tt = (p + EYES[i][3]) % 90; an = np.arctan2((28 - ey) * 1.5, 24 - ex); lx, ly = r * .32 * np.cos(an), r * .32 * np.sin(an); e = np.hypot(u - lx, v - ly); a[al & (e < r * .5)] = 3 if 36 < tt < 50 else 0; a[al & (e < r * .24)] = 2                   # red: it is about to
    say(a, p, 10, 60, 'THE WALLS LOOK BACK', 'RED: IT FIRES'); return a, s
FN = dict(h=drift, i=coils, e=eyes)
one = lambda c, i: more_one(FN, CLIPS, c, i, 0)
