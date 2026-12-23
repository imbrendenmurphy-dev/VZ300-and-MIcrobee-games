"""The film around the flying: the opening, the scenes between the stages, the ending.   LIST: every shot in order, CLIPS: how they are cut.
py fox5/tools/cuts.py          contact sheet of the new shots -> fox5/build/cuts.png"""
import os, sys, math, pickle, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FOX5 = os.path.dirname(HERE); ROOT = os.path.dirname(FOX5)
for p_ in (os.path.join(ROOT, 'tools'), HERE):
    if p_ not in sys.path: sys.path.insert(0, p_)
from shots import *
import shots, tune
type_ = lambda s, k: s[:max(0, int(k * 1.3))]
def words(p, k, L, y=57, c='Y', bg='B'):
    """L: (from, to, words): typed out along the bottom"""
    for a, b, s in L:
        if a <= k < b:
            t = type_(s, k - a)
            if t: say(p, t, (W - width(s)) // 2, y, c, bg)
def flash(p, k, at, c='Y'):
    if at <= k < at + 2: p.a[:] = IDX[c]

def alarm(k, n):
    p = Pic('B'); u = (math.sin(k * .26) + 1) / 2; p.paint(YY > 0, np.clip((YC - 40) / 40 + .35 * u * np.clip(1 - np.abs(XC - 64 - 70 * math.sin(k * .13)) / 40, 0, 1), 0, 1), 'BR'); p.rect(0, 47, W, 49, 'R')
    for i in range(5):
        x = 13 + i * 25.5; p.rect(int(x) - 9, 8, int(x) + 10, 47, 'R'); p.rect(int(x) - 8, 9, int(x) + 9, 46, 'B'); say(p, str(i + 1), int(x) - 1, 11, 'Y'); go = 84 + 7 * i
        if k < go + 10: helmet(p, i, x, 36 - max(0, k - go) ** 1.7, 6.6, .3 + k * .04)
    p.rect(0, 0, W, 8, 'B'); p.disc(64, 3.5, 3 + 3 * u, 'R'); p.disc(64, 3.5, 1 + 2 * u, 'Y'); p.rect(0, 49, W, 64, 'B')
    words(p, k, [(4, 46, 'THE THRONE IS AT VESPER.'), (50, 96, 'EVERY FOX TO YOUR SHIP.'), (100, 144, 'BRING THE SUN BACK.')]); return p
def condor(k, n):
    p = Pic('B'); c = Cam(yaw=k * .03, pitch=2, roll=-4, cy=30); stars(p, c, 'YYG'); limb(p, 52, 47, k); u = k / n
    draw(p, c, CAR, (-22 + 6 * u, -5, 88), rot(24, 0, 12 * u), 1.0, amb=.2)
    if k > 96:
        for i in range(4):
            q = c.pt((-22 + 6 * u + 9 * math.sin(i * 2.4), -4 + 3 * math.cos(i * 1.7), 84)); t = (k - 96 - i * 9) / 16.
            if q and 0 < t < 1: boom(p, q[0], q[1], 10, t, i)
        s, e = c.pt((40, 14, 150)), c.pt((-20, -4, 88)); (k % 9 < 4) and s and e and p.line(s[0], s[1], e[0], e[1], 'Y', 1.2)
    draw(p, c, CON, (lerp(330, 34, ease(k / 110.)), 34, 235), rot(-62, 0, 8), 1.0, amb=.2, sun=np.array([-.5, .8, -.4])); p.a[56:64] = IDX['B']; p.css[56:64] = 0
    words(p, k, [(8, 60, 'BEHIND THEM CAME THE CONDOR.'), (68, 140, 'IT IS TWO MILES LONG.')]); return p
def table(p, k, who, line=True):
    p.rect(0, 46, W, 64, 'R'); p.paint(YY >= 46, np.clip((YC - 46) / 18, 0, 1), 'BR'); X, Y = 64, 25; m = (np.abs(XC - X) < (46 - YC) * .1 + 26) & (YC < 46); p.paint(m & (YC > 6) & ((YY + k // 2) % 9 > 0), .25, 'BG'); g = np.hypot(XC - X, (YC - Y) / ASP); p.a[np.abs(g - 22) < .7] = IDX['G']
    for q in (-.6, -.2, .2, .6): y = Y + 22 * q * ASP; w = 22 * math.sqrt(1 - q * q); p.line(X - w, y, X + w, y, 'G', .6)
    for i in range(3):
        q = math.cos(k * .035 + i * math.pi / 3)
        if abs(q) > .08: e = (np.abs(np.hypot((XC - X) / q, (YC - Y) / ASP) - 22) < .9 / abs(q)) & (g < 22); p.a[e] = IDX['G']
    if line: u = ease((k - 30) / 30.); p.line(X - 20, Y - 5, X - 20 + 40 * u, Y - 5 + 11 * u, 'Y', 1.8); (k // 6) % 2 and p.disc(X + 20, Y + 6, 2.5, 'Y')
    for w, x in who: helmet(p, w, x, 45, 8.6, .4 + k * .02)
    p.y1 = H; p.rect(0, 56, W, 64, 'B')
def brief(k, n):
    p = Pic('B'); table(p, k, ((1, 12), (0, 34), (3, 94), (2, 116)), False); [p.disc(64 + 30 * math.cos(k * .05 + i * .5) , 25 + 9 * math.sin(k * .05 + i * .5) * ASP, 1.4, 'Y') for i in range(9)]
    words(p, k, [(4, 64, 'THEIR SCOUTS NEST IN THE RINGS.'), (70, 144, 'BLIND THEM. THEN THE CONDOR.')]); return p
def oneway(k, n):
    p = Pic('B'); table(p, k, ((1, 12), (0, 34), (3, 94))); words(p, k, [(4, 62, 'IT DRINKS SUNS THROUGH HERE.'), (68, 118, 'ONE SHIP CAN FIT. A SMALL ONE.'), (122, 144, 'KIT.')]); return p
def abreast(k, n):
    import s2
    p = Pic('M', 1); c = Cam((0, 3, k * .9), yaw=-10 + k * .06, pitch=2, roll=-8, cy=26); s2.giant(p, c, k); s2.belt(type('Q', (), dict(draw=lambda s, m, pos, R=None, sc=1, amb=.1, **kw: draw(p, c, m, pos, R, sc, amb=amb)))(), c, k, 26)
    for i in (0, 4, 1, 3, 2):
        t = (k - 6 - 7 * abs(i - 2)) / 25.; u = ease(t / 2.)
        if t > 0: draw(p, c, FOX, c.p + c.R @ np.array(((i - 2) * (3.5 + 2.4 * u), -7 + 8 * u - .4 * abs(i - 2) + .4 * math.sin(k * .08 + i), 9 + 14 * u)), c.R @ rot(0, 0, 10 * math.sin(k * .06 + i)), 1.15, swap=S, flat=20, amb=.3)
    p.a[56:64] = IDX['M']; words(p, k, [(20, 74, 'THE FLOCK HAS GONE DARK.'), (80, 144, 'FIVE WENT IN. FIVE CAME OUT.')], c='W', bg='M'); return p
def shadow(k, n):
    p = Pic('B'); c = Cam(cy=30); stars(p, c); sx = 40; g = np.hypot(XC - sx, (YC - 24) / ASP); p.paint(g < 26, np.clip(1.3 - g / 26, 0, 1), 'BRY'); p.a[g < 13] = IDX['Y']
    draw(p, c, CON, (lerp(210, -46, k / n), 9, 180), rot(80, 0, 0), 1.0, amb=0., sun=np.array([0, 0, 1.]), swap={x: 'BR' for x in ('RGY', 'BRY', 'BR', 'BGY', 'Y', 'R', 'G', 'RY')}); p.a[56:64] = IDX['B']; words(p, k, [(10, 96, 'AND NOW ITS SHADOW.')]); return p
def breakup(k, n):
    p = Pic('B'); c = Cam(roll=-8 + k * .03, cy=32); stars(p, c); B = 132
    if k < B + 6: draw(p, c, CON, (0, 6 - .02 * k, 170), rot(68, 4 + k * .03, 16 + k * .07), 1.0, amb=.2)
    for i in range(26):
        t = (k - i * 5) / 18.; r = i * 2.4
        if 0 < t < 1: q = c.pt((60 * math.sin(r), 5 + 5 * math.cos(i * 1.7), 150)); boom(p, q[0], q[1], (9, 14, 20)[i % 3], t, i)
    if k >= B:
        u = (k - B) / 45.; g = np.hypot(XC - 64, (YC - 28) / ASP); a = np.arctan2(YC - 28, XC - 64); r = 120 * (1 - math.exp(-u * 2.6)); w = r * (1 + .1 * np.sin(a * 7) + .07 * np.sin(a * 13 + 2)); u < 1.3 and p.paint(g < w, np.clip(1.3 - u - g / np.maximum(1, w) * .45, 0, 1), 'BBRYY'); flash(p, k, B)
    for i in range(5):
        t = k / 25.; z = 60 - 9 * t - i * 2
        if z > 5: draw(p, c, FOX, (-14 + i * 6, -9 + (i % 2) * 2 + 1.2 * t, z), rot(190, 4, 12 * math.sin(k * .06 + i)), 1.0, flat=30, amb=.3)
    p.y1 = H; p.rect(0, 56, W, 64, 'B'); words(p, k, [(20, 100, 'THE BRIDGE IS GONE. GET CLEAR!'), (140, 192, 'ONE DOWN. FOUR HUNDRED TO GO.')]); return p
def down(k, n):
    p = Pic('M', 1); c = Cam(cy=30); p.paint(YY >= 0, np.clip(YC / 62 + .04 * math.sin(k * .1), 0, 1), 'MOW'); x = XC + k * 1.2; m = YC > 52 + 5 * np.sin(x * .13) + 3 * np.sin(x * .37 + 1); p.a[m] = IDX['M']; u = ease(k / 110.); X, Y = lerp(10, 84, u), lerp(4, 38, u ** 1.5)
    for i in range(26): t = i / 25.; r = (k // 2 - i) % 7; p.disc(X * t - 14 * (1 - t), Y * t ** 1.3 + math.sin(i * 2.1 + k * .2), 7 * (1 - t) + 1.6, 'M' if (i + k // 3) % 3 else 'O')
    if k < 118: draw(p, c, FOX, ((X - 64) / c.f * 16, -(Y - 30) / (c.f * ASP) * 16, 16), rot(75, -28, 35 + k * 2.4), 1.1, swap=S, amb=.35); boom(p, X - 3, Y, 6, .25 + .1 * (k % 3), k // 3, 'WWOM')
    elif k < 140: boom(p, X, Y + 6, 20, (k - 118) / 22., 5, 'WWOM')
    p.rect(0, 56, W, 64, 'M'); words(p, k, [(10, 62, 'CORSAC! EJECT!'), (68, 116, 'KEEP GOING, KIT.')], c='W', bg='M'); return p
def lockers(k, n):
    p = Pic('B'); p.paint(YY > 0, np.clip((YC - 40) / 40, 0, 1), 'BR'); p.rect(0, 47, W, 49, 'R')
    for i in range(5):
        x = 13 + i * 25.5; p.rect(int(x) - 9, 8, int(x) + 10, 47, 'R'); p.rect(int(x) - 8, 9, int(x) + 9, 46, 'B'); say(p, str(i + 1), int(x) - 1, 11, 'Y')
        if i != 2: k > 12 + 14 * i and helmet(p, i, x, 36, 6.6, .3)
        else: p.paint((np.abs(XC - x) < 8) & (YC > 17) & (YC < 46), .5, 'BR'); p.line(x - 3, 43, x + 4, 40, 'Y', 1.4)
    if k > 84: g = np.hypot(XC - 64, (YC - 28) / ASP); p.a[(g > lerp(130, 26, ease((k - 84) / 50.))) & (YY < 50)] = IDX['B']
    p.rect(0, 50, W, 64, 'B'); words(p, k, [(24, 90, 'NOBODY TOUCHES HIS LOCKER.'), (98, 150, 'THE TALON DID THIS.'), (154, 192, 'THEN WE HUNT THE TALON.')]); return p
def mask(k, n):
    p = Pic('B'); s = (XC * 1.2 - YC * 2 + k) % 22 < 8; p.paint(s, .5, 'BR'); g = np.hypot(XC - 64, (YC - 30) / ASP); p.paint(g < 44 + 3 * math.sin(k * .1), np.clip(1 - g / 44, 0, .6), 'BRR'); y0 = 30 * (1 - ease(k / 24.)); q = lambda *v: [(64 + v[i], 32 + y0 + v[i + 1] * ASP) for i in range(0, len(v), 2)]; o = 1 if k % 70 > 3 else .15
    poly(p, q(-46, 48, -34, 26, -12, 18, 12, 18, 34, 26, 46, 48), 'BR', .6)
    for d in (-1, 1):
        for i in range(4): j = 2 * math.sin(k * .09 + i); poly(p, q(d * (14 + i * 3), 20, d * (34 + i * 7 + j), -2 + i * 7, d * (22 + i * 4), 26), 'R' if i % 2 else 'B')
    poly(p, q(-20, -12, -10, -30, 10, -30, 20, -12, 18, 8, 0, 34, -18, 8), 'BRY', .30); poly(p, q(0, -34, 5, -26, 0, 0, -5, -26), 'R'); poly(p, q(-9, 2, 9, 2, 4, 20, 0, 36, -3, 20), 'Y'); poly(p, q(2, 2, 9, 2, 4, 20, 0, 36), 'R')
    for d in (-1, 1): poly(p, q(d * 4, -2, d * 17, -2 - 7 * o, d * 15, -1), 'Y'); o == 1 and poly(p, q(d * 7, -2.5, d * 13, -6, d * 12, -1.5), 'G')
    p.y1 = H; p.rect(0, 56, W, 64, 'B'); words(p, k, [(26, 80, 'OUR SUN WENT OUT, LITTLE FOX.'), (86, 138, 'WE ONLY WANTED TO BE WARM.'), (144, 192, 'YOURS WILL LAST US AN AGE.')]); return p
def signal(k, n):
    p = Pic('M', 1); g = np.random.default_rng(4); X = XC + k * .15; w = np.sin(X * .07 + 1.5 * np.sin(YC * .12)) + .8 * np.sin(YC * .19 + 2 * np.sin(X * .05 + 1)); p.paint(YY >= 0, np.clip(.4 + .22 * w, 0, 1), 'MMCCW'); c = Cam(cy=30)
    for i in range(9): draw(p, c, ROCKS[i % 5], (g.uniform(-22, 22) - .03 * k, g.uniform(-9, 9), g.uniform(22, 50)), rot(i * 50 + k, i * 31 + k), 1.4)
    draw(p, c, FOX, (-1, 0, 13), rot(140 + .2 * k, 12, 55 + .3 * k), 1.0, swap=S, amb=.3); q = c.pt((-1, 1.6, 12))
    for i in range(3): r = (k * .5 + i * 8) % 24; e = np.abs(np.hypot(XC - q[0], (YC - q[1]) / ASP) - r) < .8; p.a[e & (XC > q[0]) & (YC < q[1])] = IDX['W']
    p.rect(0, 56, W, 64, 'M'); words(p, k, [(24, 144, '...FOX THREE... ANYONE?')], c='W', bg='M'); return p
def home(k, n):
    """they sound off: five of them"""
    p = Pic('B', 0); q = k // 48; o = (0, 1, 3, 4, 2); r = k % 48; who = o[min(4, q)]; bg = ['G', 'R', 'G', 'R', 'B'][who]; s = (XC * .9 - YC * 1.6 + k * 1.5) % 26 < 13; p.a[s] = IDX['B']; edge = 58 + (YC - 32) * .35; m = XC > edge - 4; p.a[m] = IDX[bg]; st = (XC - YC * 1.5 + k * 2) % 18 < 6; p.paint(m & st, .5, bg + ('B' if bg != 'B' else 'R')); p.a[np.abs(XC - edge + 5) < 1.2] = IDX['Y']
    helmet(p, who, lerp(150, 98, ease(r / 7.)) - r * .05, 33, 16, k / FPS); a = ('FOX ONE.', 'FOX TWO.', 'FOX THREE.', 'FOX FOUR.', 'FOX FIVE.')[who]; b = ('STILL HERE.', 'I HEAR YOU!', 'MISS ME?', 'PRESENT.', 'I DID IT.')[who]
    say(p, type_(a, r - 4), 6, 22, 'Y', 'B'); say(p, type_(b, r - 14), 6, 34, 'G', 'B'); return p
def thanks(k, n):
    p = Pic('B'); c = Cam(yaw=k * .03, cy=30); stars(p, c, 'YG', .7); limb(p, 50, 45, k); g = np.hypot(XC - 64, (YC - lerp(58, 45, ease(k / 100.))) / ASP); p.paint((g < 22) & (YY < 50), np.clip(1.6 - g / 22, 0, 1), 'BRY'); limb(p, 50, 45, k)
    banner(p, 'THE SUN IS OURS', 3, 7, 11, 'YYG', 'B', 'R'); words(p, k, [(24, 100, 'FOX FORCE FIVE'), (106, 192, 'THANK YOU FOR FLYING.')], 17, 'Y', None); return p
def lost(k, n):
    p = Pic('B'); c = Cam(yaw=k * .05, cy=30); stars(p, c, 'YYG'); g = np.hypot(XC - 96, (YC - 16) / ASP); r = 9 * (1 - ease(k / 120.)); p.a[g < r] = IDX['Y']; p.paint((g >= r) & (g < r * 1.7), .5, 'BR'); draw(p, c, FOX, c.p + c.R @ np.array((-3 + k * .02, 0, 13 + k * .05)), rot(150 + k, 20, 50 + k * .8), 1.0, amb=.12, flat=30)
    for i in range(6): p.disc(30 + 9 * math.sin(i * 2.4 + k * .02) + k * .1, 28 + 7 * math.cos(i * 1.9 + k * .03), .9, 'R')
    p.rect(0, 56, W, 64, 'B'); words(p, k, [(10, 66, 'FOX FIVE IS DOWN.'), (74, 144, 'AND THE LIGHT GOES OUT.')]); return p

# ---------------------------------------------------------------- the pages with live numbers: the engine writes them into windows (build.py: WIN) that the film keeps dark
def side(p, k, x0, c='R', slope=.35):
    """the right part, behind a slanting edge; stripes run through it"""
    e = x0 + (YC - 32) * slope; m = XC > e; p.paint(m & ((XC - YC * 1.5 + k * 2) % 18 < 6), .5, c + 'B'); p.a[np.abs(XC - e) < 1.3] = IDX['Y']; return m
def tally(k, n):
    """STAGE CLEAR: our ship rolls past, fireworks, and the sums (windows)"""
    p = Pic('B'); c = Cam(yaw=0, cy=30); Z = 16.; m = XC > 84 - (YC - 12) * .25
    g = np.random.default_rng(7)
    for i in range(130):                                                        # stars rushing by
        x, y, z = g.uniform(-4, 44), g.uniform(-22, 18), (g.uniform(0, 60) - k * .9) % 60 + 2; a, b = c.pt((x, y, z)), c.pt((x, y, z + 1.6))
        if a and b: p.line(a[0], a[1], b[0], b[1], 'YG'[i % 2], .8)
    for i, t0 in enumerate((2, 30, 60, 78, 96, 114, 146, 170, 178, 188, 200, 212, 224)):
        t = (k - t0) / 16.
        if 0 < t < 1: boom(p, 88 + (i * 17) % 38, 16 + (i * 11) % 20, 9 + i % 3 * 3, t, i, 'YYRG' if i % 2 else 'YGGB')
    u = ease(k / 26.); w = ease((k - 156) / 14.); r = 360 * ease((k - 40) / 40.) + 360 * ease((k - 138) / 34.); q = np.array((lerp(26, 9.2, u) + .8 * math.sin(k * .06), -.1 + .8 * math.sin(k * .09) + 1.5 * w, 26 - 3 * w))
    e = c.pt(q + np.array((0, 0, -2.6))); draw(p, c, FOX, q, rot(24 + 8 * math.sin(k * .05), 6, r + 12 * math.sin(k * .07)), 2.1, flat=30, amb=.3)
    if e: p.disc(e[0], e[1], 1.6 + k % 3 * .7, 'R'); p.disc(e[0], e[1], 1.1, 'Y')
    p.a[~m & (YY >= 12)] = IDX['B']; p.a[(np.abs(XC - 84 + (YC - 12) * .25) < 1.2) & (YY >= 12)] = IDX['Y']; p.rect(0, 0, W, 13, 'B'); p.a[12:13] = IDX['R']
    banner(p, 'STAGE CLEAR', 1, 9.4, 10, 'YYYG' if k % 48 > 3 else 'YYYY', 'B', 'R', wipe=min(1, k / 14.))
    if 14 < k: s = ((k - 14) * 4) % 200; f = (np.abs(XC + YC * 1.2 - s) < 3) & (p.a == IDX['Y']) & (YY < 12); p.a[f] = IDX['G']
    for t, x, y, s in ((28, 8, 22, 'HITS'), (34, 51, 22, 'OF'), (64, 8, 30, 'BONUS'), (138, 8, 38, 'CLEAN'), (72, 8, 46, 'SCORE')):
        if k >= t: say(p, type_(s, k - t + 1), x, y, 'G')
    if k >= 160:
        p.rect(84, 37, W, 64, 'B'); a = 'Y' if 168 <= k < 172 else 'R'
        for x0, y0, x1, y1 in ((85, 38, 122, 39), (85, 60, 122, 61), (85, 38, 86, 61), (121, 38, 122, 61)): p.rect(x0, y0, x1, y1, a)
        say(p, 'RANK', 96, 40, 'G')
    return p
def tales(k, n):
    """FOX TALES: the table (a window for each line), and the five who fill it"""
    p = Pic('B'); who = min(4, k // 48); r = k % 48; m = side(p, k, 92, 'GRGRB'[who] if who < 4 else 'R'); x = lerp(150, 109, ease(r / 7.)) - r * .04
    if r > 42: x += (r - 42) ** 2 * 1.4
    helmet(p, who, x, 35 + .8 * math.sin(k * .26), 12.5, k / FPS); p.a[~m & (XC < 92 + (YC - 32) * .35 - 1.3)] = IDX['B']
    g = np.random.default_rng(3)
    for i in range(16): X = (g.uniform(0, 140) - k * g.uniform(.4, 1.4)) % 140 - 6; Y = int(g.uniform(13, 63)); X < 14 and p.dot(X, Y, 'YG'[i % 2])
    p.rect(0, 0, W, 12, 'B'); banner(p, 'FOX TALES', 1, 9.4, 10, 'YYYG', 'B', 'R', wipe=min(1, k / 12.)); s = (k * 4) % 210; p.a[(np.abs(XC + YC * 1.2 - s) < 3) & (p.a == IDX['Y']) & (YY < 12)] = IDX['G']
    for i in range(8):
        if k >= 12 + 8 * i: say(p, str(i + 1), 9, 14 + 6 * i, 'G')
    return p

# name of the clip, its shots (name, pictures: 48 a bar), what follows (240 demo, 241 new game, 242 the stage, 243 the score table): on fire, at the end; its music: a bar of tune.B each
tune.B += [('D2', 0, 'A4 . . . . . F4 . E4 . . . D4 . . .', tune.HALF), ('A#1', 1, 'D5 . . . . . A#4 . A4 . . . F4 . . .', tune.HALF), ('G2', 0, 'A#4 . . . A4 . . . G4 . . . . . . .', tune.HALF), ('A1', 1, 'A4 . . . . . . . C#5 . . . . . . .', tune.HALF),     # 25 the lockers
           ('D2', 0, '- - D4 . F4 . A4 . - - G4 . F4 . E4 .', tune.MAIN), ('C2', 1, '- - C4 . E4 . G4 . - - F4 . E4 . C4 .', tune.MAIN)]                                                                                                                      # 29 the plan
CLIPS = [('attract', [('prologue', 144), ('title', 192), ('pilots', 240), ('s1', 96), ('s2', 96), ('s3', 96), ('s4', 96), ('s5', 96), ('s6', 96), ('s7', 144), ('end', 192)], 241, 240,
          [(0, 'p'), (1, 'lp'), (2, 'lpb'), (3, 'bpd'), (4, 'lbpd'), (5, 'lbpd!'), (8, 'lbpd'), (5, 'lbd!'), (6, 'lbd'), (7, 'lbd'), (9, 'lbd'), (10, 'lbd'), (11, 'lbd!'), (12, 'lbd'), (13, 'lbd!'), (14, 'lbd'), (5, 'lbd!'), (6, 'lbd'), (9, 'lbd!'), (10, 'lbd'),
           (15, 'lpb!'), (16, 'lpbd'), (7, 'lbd!'), (8, 'lbd'), (17, 'lbd!'), (18, 'lbd'), (20, 'lbd'), (5, 'lbpd!'), (6, 'lbpd'), (7, 'lbpd'), (24, 'lpb!')]),
         ('after1', [('condor', 144), ('brief', 144)], 242, 242, [(0, 'pb'), (1, 'lpb'), (16, 'lpbd'), (29, 'lbd!'), (30, 'lbd'), (4, 'lbd')]),
         ('after2', [('abreast', 144), ('shadow', 96)], 242, 242, [(21, 'lpb!'), (22, 'lpb'), (23, 'lpbd'), (0, 'pb'), (16, 'lpbd')]),
         ('after3', [('breakup', 192)], 242, 242, [(11, 'lbd!'), (13, 'lbd'), (14, 'lbd'), (5, 'lbpd!')]),
         ('after4', [('down', 144), ('lockers', 192)], 242, 242, [(12, 'lbd!'), (13, 'lbd'), (16, 'lpb!'), (25, 'lp'), (26, 'lpb'), (27, 'lpb'), (28, 'lpbd')]),
         ('after5', [('mask', 192), ('signal', 144)], 242, 242, [(0, 'pb'), (15, 'lpb'), (16, 'lpb'), (1, 'lpb'), (25, 'lp'), (2, 'lpb'), (4, 'lpb')]),
         ('after6', [('oneway', 144)], 242, 242, [(29, 'lbd!'), (30, 'lbd'), (4, 'lbd')]),
         ('ending', [('core', 96), ('escape', 144), ('home', 240), ('thanks', 192)], 243, 243, [(0, 'p'), (4, 'pb'), (21, 'lpbd!'), (22, 'lpb'), (23, 'lpb'), (5, 'lbpd!'), (6, 'lbpd'), (7, 'lbpd'), (8, 'lbpd'), (9, 'lbpd'), (5, 'lbpd!'), (6, 'lbpd'), (7, 'lbpd'), (24, 'lpb!')]),
         ('launch', [('alarm', 144)], 242, 242, [(3, 'bpd!'), (3, 'bpd'), (4, 'lbpd')]),
         ('over', [('lost', 144)], 243, 243, [(25, 'lp!'), (27, 'lp'), (28, 'lp')]),
         ('tally', [('tally', 240)], 244, 244, [(5, 'lbpd!'), (6, 'lbpd'), (7, 'lbpd'), (8, 'lbpd!'), (24, 'lpb!')]),            # (244: whatever the engine said)
         ('tales', [('tales', 240)], 241, 244, [(21, 'lpbd!'), (22, 'lpbd'), (9, 'lbpd!'), (10, 'lbpd'), (24, 'lpb!')])]
LIST = [s for c in CLIPS for s in c[1]]; ORDER = [b for c in CLIPS for b in c[4]]
for c in CLIPS: assert sum(n for _, n in c[1]) == 48 * len(c[4]), c[0]
N = dict(LIST); assert len(N) == len(LIST)
import sound
KILLS = {m: [(k, s) for k, s in L if k < N[m] - 10] for m, L in sound.KILLS.items()}
KILLS.update(condor=[(96, 1.), (105, .8), (114, .9), (123, 1.2)], breakup=[(5 * i, .5 + .15 * (i % 3)) for i in range(2, 25, 2)] + [(132, 3.4)], down=[(2, 1.), (118, 1.8)])
SILENT = ('condor', 'breakup', 'down')                         # bangs without our guns
SAY = [('title', 100, 'Fox Force Five.', 'Hazel', 0, .84), ('alarm', 102, 'Fox Force, launch!', 'Hazel', 2, .9), ('core', 6, 'Kit. Turn it loose.', 'Hazel', 0, .9), ('escape', 86, 'Fox Force, sound off.', 'Hazel', 1, .9)]
RADIO = [('s1', 40), ('s3', 40), ('s6', 60), ('condor', 8), ('condor', 68), ('brief', 4), ('brief', 70), ('abreast', 20), ('abreast', 80), ('shadow', 10), ('breakup', 20), ('down', 10), ('down', 68), ('lockers', 24), ('lockers', 98), ('lockers', 154), ('signal', 24), ('signal', 40), ('signal', 56), ('signal', 88), ('signal', 104),
         ('oneway', 4), ('oneway', 68), ('oneway', 122), ('home', 4), ('home', 52), ('home', 100), ('home', 148), ('home', 196), ('alarm', 4), ('alarm', 50), ('lost', 10), ('lost', 74)]


def end(k, n): return shots.title(k, n, True, False)
def one(a): m, k, n = a; p = (globals()[m] if m in globals() else getattr(shots, m))(k, 144 if m in ('s1', 's2', 's3', 's4', 's5', 's6') else 192 if m == 's7' else n); return p.a.astype(np.uint8), p.css
def full():
    f = os.path.join(FOX5, 'build', 'film_%s.pkl' % hashlib.md5(b''.join(open(q, 'rb').read() for q in [__file__, os.path.join(HERE, 's2.py')] + [os.path.join(ROOT, 'tools', n) for n in ('shots.py', 'hud.py', 'models.py', 'r3d.py')])).hexdigest())
    if not os.path.exists(f):
        from concurrent.futures import ProcessPoolExecutor
        import cuts
        todo = [(m, k, n) for m, n in LIST for k in range(n)]
        with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as e: r = list(e.map(cuts.one, todo, chunksize=6))
        pickle.dump(r, open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
if __name__ == '__main__':
    import film
    film.sheet([one((m, k, n)) for m, n in LIST if m not in dir(shots) and m != 'end' for k in range(n // 10, n, n // 5)], os.path.join(FOX5, 'build', 'cuts.png'), 10)
