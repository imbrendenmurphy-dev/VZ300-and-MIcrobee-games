"""Mile two, further: the moored mines; the great screws; the dry dock, where the hooks swing."""
from scene import *
import mile2 as M
CLIPS = dict(e=480, h=480, i=480)
def ground(p, a, base=50, k=5, seed=3, top=None):
    x = X[0] + 2 * p; f = base + k * (fbm(x / 21, seed) - .5) + 2 * (fbm(x / 6, seed + 4) - .5); s = Y > f; t = np.clip(.95 - (Y - f) * .1 + .5 * (fbm((X + 2 * p) / 5, Y / 4) - .5), .1, 1)
    if top is not None: c = top + k * (fbm(x / 17, seed + 9) - .5); s2 = Y < c; t = np.where(s2, np.clip(.2 + .8 * (c - Y < 1.2) + .3 * (fbm((X + 2 * p) / 5, Y / 4) - .5), .1, 1), t); s = s | s2
    rimmed(a, s, t, 2 * p); return s
MINES = [(150, 30, 0), (196, 17, 1), (236, 38, 2), (286, 22, 3), (330, 9, 4), (346, 41, 5), (404, 27, .5), (444, 13, 1.5), (486, 37, 2.5), (538, 20, 3.5), (572, 44, 4.5), (606, 10, 5.5), (648, 31, 0), (700, 18, 1), (736, 40, 2), (786, 26, 3), (828, 42, 4), (866, 15, 5), (910, 34, 1)]
def mines(p):
    a = M.sea(700 + p, .8); motes(a, p, 26); s = ground(p, a, 52, 4, 13)
    for x0, y0, ph in MINES:
        x = x0 - 2 * p; y = y0 + 3.4 * np.sin(p * .055 + ph)
        if -20 < x < W + 20:
            for yy in range(int(y) + 5, 53):                                               # its chain: only to be seen
                xx = int(x + 2.5 * np.sin((yy - y) * .09 + p * .04 + ph) * (1 - (yy - y) / 60))
                if 0 <= xx < W: a[yy, xx] = 0 if yy % 3 else 2
            q = np.arctan2((Y - y) * 1.5, X - x) - .3 * np.sin(p * .05 + ph); r = np.hypot(X - x, (Y - y) * 1.5); sp = (r < 11.4) & (np.abs(np.sin(q * 4)) * r < 1.4); rimmed(a, sp, .9); m = r < 8; rimmed(a, m, np.clip(.45 - .05 * (X - x) - .06 * (Y - y) * 1.5, .06, 1)); a[np.hypot(X - x + 2.4, (Y - y + 2) * 1.5) < 1.8] = 1; a[(np.abs(Y - y - .5) < .6) & m & (X.astype(int) % 3 < 2)] = 2; s = s | m | sp
    say(a, p, 8, 60, 'MOORED, NOT FORGOTTEN'); return a, s
PROPS = [(176, 1, 30, 4, 1, 0), (268, 0, 29, 3, -1, 1), (366, 1, 33, 5, 1, 2), (462, 0, 32, 4, -1, .4), (560, 1, 28, 3, 1, 1.2), (648, 0, 33, 5, -1, 2), (742, 1, 31, 4, 1, .8), (836, 0, 30, 3, -1, .2), (928, 1, 31, 4, 1, 1.4)]
def screws(p):
    a = M.sea(1100 + p, .4); x = X + 2 * p; m = (Y < 4 + 1.5 * np.sin(x / 44)); g = Y > 52; s = m | g; rimmed(a, s, np.where(m, .3 + .6 * (Y > 3) - .25 * (x % 18 < 1), .85 - .1 * (Y - 52)), 2 * p)
    for i in range(6): xx = i * 47 + 20 - p; h = (np.abs(X - xx) < 2) | ((np.abs(X - xx) < 8) & (Y < 8)); k = h & ~s & (a != 1); a[k] = np.where((X + Y)[k] % 2 < 1, 0, 2)
    for x0, dn, R, n, d, ph in PROPS:
        x1 = x0 - 2 * p; R -= 5; y1 = 55 if dn else 1
        if -R - 6 < x1 < W + R + 6:
            r = np.hypot(X - x1, (Y - y1) * 1.5); th = np.arctan2((Y - y1) * 1.5, X - x1) - d * p * .042 - ph + r * .012 * d; w = np.cos(th * n); wide = .1 + .75 * np.clip(np.sin(np.clip(r / R, 0, 1) * np.pi * .94), 0, 1) ** .7; b = (r < R) & (w > 1 - wide); lead = np.sin(th * n) * d; t = .5 + .42 * lead + .22 * (r / R) - .4 * (np.abs(w - 1 + wide) < .05); tip = b & (r > R - 2); rimmed(a, b, np.clip(np.where(tip, 1, t), .08, 1)); hb = r < 8; rimmed(a, hb, np.clip(.95 - r * .09, .1, 1)); a[r < 2] = 2; s = s | b | hb
    say(a, p, 8, 60, 'THE SCREWS', 'THEY TURN IN THE CURRENT'); return a, s
HOOKS = [(170, 26, 0, 0), (250, 20, 1.2, 1), (322, 29, 2.6, 0), (404, 23, 4, 2), (478, 28, 5.2, 0), (556, 21, .7, 1), (630, 29, 2, 2), (712, 24, 3.3, 0), (788, 27, 4.7, 1), (866, 22, .3, 0), (940, 28, 1.9, 2)]
def dockw():
    x, y = grid(2 * 480 + 140, H); m = (y > 51) | (y < 3)
    for i, cx in enumerate(range(210, 990, 81)): h = (6, 9, 5, 10, 7)[i % 5]; m |= rect(x, y, cx, 53 - h / 2, 18, h, 0) | rect(x, y, cx, 53 - h, 24, 2.4, 0)
    return m
DS = dockw(); DOCK = world(DS, DS)
def dock(p):
    a = dark(); x = X + p; q = x % 72; g = (q < 4) | (np.abs((q - 4) * 26 / 68 - (Y % 26)) < 1.1) | (np.abs(26 - (q - 4) * 26 / 68 - (Y % 26)) < 1.1) | (Y % 26 < 1.6); lay(a, g, .3, p); hx = X + p // 2; hull = (Y > 14 + 9 * np.cos((hx - 60) / 70.)) & (Y < 42); a[hull & ~g] = ramp(np.full((H, W), .13), hx, Y)[hull & ~g]; motes(a, p, 18); s = put(a, DOCK, 2 * p)
    for x0, ln, ph, k in HOOKS:
        bx = x0 - 2 * p; ln *= .68
        if -50 < bx < W + 50:
            an = .7 * np.sin(p * .068 + ph); ex, ey = bx + ln * 1.5 * np.sin(an), 2 + ln * np.cos(an); m = tube(a, [(bx, 1), (ex, ey - 3)], 1.3, own=.55, bands=.4); u, v = (X - ex) * np.cos(an) + (Y - ey) * 1.5 * np.sin(an) * -1, (X - ex) * np.sin(an) + (Y - ey) * 1.5 * np.cos(an)
            if k == 0: r = np.hypot(u, v - 5); m2 = ((np.abs(r - 7) < 2.3) & ~((u > 0) & (v < 4))) | (np.hypot(u, v + 4) < 3.6)
            elif k == 1: m2 = (np.abs(u) < 1.9) & (v > -6) & (v < 12) | (np.abs(np.hypot(u / 1.25, v - 1) - 9.5) < 1.9) & (v > 4) | (np.abs(v + 2) < 1.3) & (np.abs(u) < 6) | (np.abs(np.hypot(u, v + 8) - 2.6) < 1.2)
            else: m2 = (np.abs(u) < 11) & (np.abs(v - 3) < 6.5)
            t = np.clip(.75 - .035 * u - .03 * v, .15, 1); t = np.where((k == 2) & ((np.abs(u) % 8 < 1) | (np.abs(v - 3) > 5.2)), 1, t); rimmed(a, m2, t); s = s | m2
    say(a, p, 8, 60, 'THE DRY DOCK', 'MIND THE HOOKS'); return a, s
FN = dict(e=mines, h=screws, i=dock)
one = lambda c, i: more_one(FN, CLIPS, c, i, 0)
