"""Storyboard panels that are not in the teaser: bosses, set pieces, the cutscenes between stages.   py tools/panels.py -> build/panels.png"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *
from r3d import rgb
rs = lambda s: np.random.default_rng(s)
def cap(p, who, *t): p.y1 = H; hud(p, 0, 0, 1, (), (who, t))
def sub(p, s, y=57): say(p, s, None, y, 'Y', 'B')


def bombers():
    p = view(); c = Cam((0, 0, 0), roll=-10); stars(p, c); draw(p, c, CAR, (10, 7, 78), rot(-70, 0, 0), 1.0)
    for i, (x, y, z) in enumerate(((-15, -1, 34), (-1, -6, 26), (15, -5, 36))): draw(p, c, ROOK, (x, y, z), rot(-28, 10, 14), 1.25, amb=.3); s = c.pt((x, y - 1.5, z + 6)); e = c.pt((x + 5, y + 5, z + 30)); p.line(s[0], s[1], e[0], e[1], 'Y', 1.2, .6)
    sight(p, 58, 34, 0, True); p.y1 = H; hud(p, 0, 9800, .55, ((.2, .5), (-.3, .6), (.1, .4)), None); return p
def flock_in():
    p = view(1); c = Cam((0, 0, 0), roll=20); r = rs(5); stars(p, c, 'W', .5)
    for i in range(90): a = r.uniform(0, 6.28); z = r.uniform(13, 70); q = 7 + r.uniform(0, 7); draw(p, c, STAR, (q * 1.4 * math.cos(a), q * math.sin(a), z), rot(180 + 50 * math.sin(a), 0, math.degrees(a) + 90), 1.5, swap=S, amb=.3, flat=20)
    draw(p, c, STAR, (0, -.5, 22), rot(180, 0, 0), 5.5, swap={'CCW': 'OOW', 'W': 'W', 'BR': 'O'}, amb=.4); p.y1 = 52; sight(p, 64, 27, 1, True); p.y1 = H; hud(p, 1, 27250, .4, ((0, .5), (.4, 0), (-.4, .1), (.1, -.5), (-.2, -.4))); return p
def bridge():
    p = view(); c = Cam((0, 13, 352), pitch=6, roll=8, cy=30); stars(p, c); t = Mesh(); bz = 395.
    for z, m in deck():
        if 340 < z < 395: draw(p, c, m, sun=np.array([-.6, .7, -.4]))
    t.box(-9, 0, bz, 9, 13, bz + 20, 'BRY', 0, 'RY').box(-15, 13, bz, 15, 22, bz + 12, 'BRY', .12, 'Y').face([(-15, 22, bz), (0, 30, bz + 6), (15, 22, bz)], 'BRY', .1)
    for i in range(-3, 4): t.face([(i * 4 - 1.5, 19.5, bz - .1), (i * 4 + 1.5, 19.5, bz - .1), (i * 4 + 1.5, 16, bz - .1), (i * 4 - 1.5, 16, bz - .1)], 'G' if i not in (1, 2) else 'Y', 1)
    draw(p, c, t.build()); q = c.pt((6, 18, bz)); boom(p, q[0], q[1], 17, .35, 3); q = c.pt((-7, 8, bz)); boom(p, q[0], q[1], 10, .5, 4); sight(p, 60, 24, 0, True); p.y1 = H; hud(p, 0, 48800, .4); return p
def break_up():
    p = Pic('B'); c = Cam((0, 0, 0), roll=-8, cy=32); stars(p, c); draw(p, c, CON, (0, 6, 170), rot(68, 4, 16), 1.0, amb=.2)
    for i, (x, y, z) in enumerate(((-30, 6, 150), (15, 8, 160), (44, 4, 150), (-8, 2, 140), (70, 6, 165))): q = c.pt((x, y, z)); boom(p, q[0], q[1], (15, 22, 12, 9, 10)[i], (.3, .25, .5, .6, .2)[i], i + 3)
    for i in range(4): draw(p, c, FOX, (-9 + i * 5, -7 - (i % 2) * 2, 26 + i * 3), rot(200, 5, 20), 1.0, flat=30, amb=.3)
    sub(p, 'ONE DOWN. FOUR HUNDRED TO GO.'); return p
def lava():
    p = s4(66, 144); p.a[:52] = IDX['M']; p.z[:] = 0; k = 66; p.y1 = 52; c = Cam((0, 5, 0), pitch=6, roll=-9, cy=30); D = np.stack([(XC - c.cx) / c.f, -(YC - c.cy) / (c.f * ASP), np.ones((H, W))], -1) @ c.R.T; el = D[..., 1] / np.hypot(D[..., 0], D[..., 2]); vis = YY < 52
    p.paint(vis & (el >= 0), np.clip(1 - el * 1.5, 0, 1), 'MOW'); t = -c.p[1] / np.where(el < 0, D[..., 1], -1); gz = D[..., 2] * t; p.paint(vis & (el < 0) & (np.floor(gz / 5) % 2 == 0), .5, 'MO'); draw(p, c, M.heron(.9), (-2, 0, 17), rot(172), 1.0, amb=.25); draw(p, c, M.heron(2.2), (19, 0, 44), rot(200), 1.0, amb=.25); draw(p, c, M.heron(.2), (-24, 0, 52), rot(170), 1.0, amb=.25)
    draw(p, c, FOX, (6.5, 6.4, 22), rot(6, 0, -62), 1.0, swap=S, amb=.3); sight(p, 57, 15, 1, True); p.y1 = H; hud(p, 1, 58300, .5, ((0, .3), (.3, .6), (-.4, .7))); return p
def corsac():
    p = Pic('M', 1); c = Cam(cy=30); p.paint(YY >= 0, np.clip(YC / 62, 0, 1), 'MOW'); r = rs(2); m = YC > 52 + 5 * np.sin(XC * .13) + 3 * np.sin(XC * .37 + 1); p.a[m] = IDX['M']
    for i in range(26): t = i / 25; p.disc(14 + 66 * t + 2 * math.sin(i * 2.1), 7 + 26 * t ** 1.4 + r.uniform(-1, 1), 6.2 * (1 - t) + 1.6, 'M' if i % 3 else 'O')
    draw(p, c, FOX, (4.0, -1.6, 16), rot(75, -28, 35), 1.15, swap=S, amb=.35); q = c.pt((2.2, -.6, 16)); boom(p, q[0], q[1], 7, .3, 4, 'WWOM'); say(p, 'CORSAC: KEEP GOING.', None, 57, 'W', 'M'); return p
def claws():
    p = s5(66, 144); q = view(1); q.a[:] = p.a; c = Cam((0, 0, 0)); k = 140; g = s5(100, 144); p.a[:52] = g.a[:52]; p.z[:] = 0; p.y1 = 52; draw(p, c, TAL, (1, -1, 9.5), rot(172, -4, 22), 1.5, swap=S, amb=.3); p.y1 = H; p.rect(24, 1, 104, 4, 'O'); p.rect(24, 1, 62, 4, 'W'); say(p, 'THE TALON', None, 6, 'W', 'M'); p.y1 = 52
    for s in (-1, 1): p.disc(64 + s * 36, 38, 5, 'O'); p.disc(64 + s * 36, 38, 2.4, 'W')
    p.y1 = H; return p
def unmask():
    p = Pic('B'); s = (XC * 1.2 - YC * 2) % 22 < 8; p.paint(s, .5, 'BR'); g = np.hypot(XC - 64, (YC - 30) / ASP); p.paint(g < 44, np.clip(1 - g / 44, 0, .6), 'BRR'); q = lambda *v: [(64 + v[i], 32 + v[i + 1] * ASP) for i in range(0, len(v), 2)]
    poly(p, q(-46, 48, -34, 26, -12, 18, 12, 18, 34, 26, 46, 48), 'BR', .6)
    for d in (-1, 1):
        for i in range(4): poly(p, q(d * (14 + i * 3), 20, d * (34 + i * 7), -2 + i * 7, d * (22 + i * 4), 26), 'R' if i % 2 else 'B')
    poly(p, q(-20, -12, -10, -30, 10, -30, 20, -12, 18, 8, 0, 34, -18, 8), 'BRY', .30); poly(p, q(0, -34, 5, -26, 0, 0, -5, -26), 'R'); poly(p, q(-9, 2, 9, 2, 4, 20, 0, 36, -3, 20), 'Y'); poly(p, q(2, 2, 9, 2, 4, 20, 0, 36), 'R')
    for d in (-1, 1): poly(p, q(d * 4, -2, d * 17, -9, d * 15, -1), 'Y'); poly(p, q(d * 7, -2.5, d * 13, -6, d * 12, -1.5), 'G')
    sub(p, 'WE ONLY WANTED TO BE WARM.'); return p
def towers():
    v = view(); c = Cam((0, 9, 0), pitch=-3, roll=14, cy=26); stars(v, c); r = rs(3)
    for z in range(-6, 200, 12):
        for x in range(-90, 90, 18): m = Mesh(); m.face([(x, 0, z), (x + 18, 0, z), (x + 18, 0, z + 12), (x, 0, z + 12)], 'BRY', -.1 if (x // 18 + z // 12) % 2 else -.5); draw(v, c, m.build(), fog=(50, 220))
    for x, z, h in ((-13, 34, 17), (12, 52, 21), (-30, 72, 22), (30, 88, 26), (0, 105, 26)):
        m = Mesh(); m.box(x - 2, 0, z, x + 2, h, z + 4, 'BRY', .05, 'Y'); m.box(x - 3.4, h, z - 1.4, x + 3.4, h + 2.5, z + 5.4, 'BRY', .2, 'Y'); draw(v, c, m.build()); q = c.pt((x, h + 5.5, z)); w = 170 / q[2]; v.disc(q[0], q[1], w + 1, 'G'); v.disc(q[0], q[1], w * .5 + .5, 'Y')
        if z in (34, 52): e = c.pt((x * .1, 7, 6)); v.line(q[0], q[1], e[0], e[1], 'G', 1, 3)
    draw(v, c, FOX, (4, 9, 21), rot(0, 0, 40), 1.0, flat=30, amb=.3); sight(v, 38, 14, 0, True); v.y1 = H; hud(v, 0, 97650, .6, ((.2, .4), (-.3, .3), (0, .8)), wing=(1, 0, 1)); return v
def gate():
    p = view(); z = 200.; c = Cam((cx(z), cy(z) + 7, z), roll=9, fov=82); c.p[2] = z; stars(p, c); a = z + 34
    c = Cam((cx(z), cy(z) + 7, z), yaw=math.degrees(math.atan2(cx(a) - cx(z), 34)), roll=9, fov=82)
    for i in range(21, 27): draw(p, c, seg(i), sun=np.array([-.75, .62, -.25]), amb=.12)
    m = Mesh(); X, Y = cx(a), cy(a); m.box(X - 11, Y + 9.6, a, X + 11, Y + 24, a + 3, 'BRY', .15, 'Y'); m.box(X - 11, Y - 1, a, X + 11, Y + 3.4, a + 3, 'BRY', .1, 'Y')
    for i in range(-5, 6): m.face([(X + i * 2 - .9, Y + 9.6, a - .1), (X + i * 2 + .9, Y + 9.6, a - .1), (X + i * 2, Y + 7.4, a - .1)], 'Y', 1); m.face([(X + i * 2 - .9, Y + 3.4, a - .1), (X + i * 2 + .9, Y + 3.4, a - .1), (X + i * 2, Y + 5.2, a - .1)], 'Y', 1)
    draw(p, c, m.build()); say(p, 'CORE 1.2 KM', None, 45, 'Y', 'R'); sight(p, 64, 24, 0); p.y1 = H; hud(p, 0, 117400, .34, wing=(0, 0, 1)); return p
def fire():
    p = Pic('B'); c = Cam((0, 0, 0), roll=12, cy=30, fov=84); m = Mesh()
    for i in range(12):
        for s in range(8): t0, t1 = s * math.pi / 4 + .39, (s + 1) * math.pi / 4 + .39; P = lambda t, z: (9 * math.cos(t), 7.5 * math.sin(t), z); m.face([P(t0, i * 7), P(t1, i * 7), P(t1, i * 7 + 7), P(t0, i * 7 + 7)], 'BRY', .35 if (i + s) % 2 else .02)
    draw(p, c, m.build(), sun=np.array([0, 0, -1.]), amb=.2); g = np.hypot(XC - 64, (YC - 30) / ASP); a = np.arctan2((YC - 30) / ASP, XC - 64); f = 30 * (1 + .18 * np.sin(a * 5) + .12 * np.sin(a * 11 + 1) + .08 * np.sin(a * 17)); q = g < f; p.paint(q, np.clip(1.5 - g / f * 1.2, 0, 1), 'RYY')
    draw(p, c, FOX, (-2.6, -2.2, 12), rot(180, -4, -24), 1.0, amb=.15, sun=np.array([0, .2, 1.])); draw(p, c, FOX, (3.6, 1.4, 17), rot(180, 0, 18), 1.0, amb=.15, sun=np.array([0, .2, 1.])); return p
def briefing():
    p = Pic('B'); p.rect(0, 46, W, 64, 'R'); p.paint(YY >= 46, np.clip((YC - 46) / 18, 0, 1), 'BR'); cxx, cyy = 64, 25
    m = (np.abs(XC - 64) < (46 - YC) * .1 + 26) & (YC < 46); p.paint(m & (YC > 6), .25, 'BG'); g = np.hypot(XC - cxx, (YC - cyy) / ASP); p.a[np.abs(g - 22) < .7] = IDX['G']
    for k in (-.6, -.2, .2, .6): y = cyy + 22 * k * ASP; w = 22 * math.sqrt(1 - k * k); p.line(cxx - w, y, cxx + w, y, 'G', .6)
    for k in (.35, .8): e = np.abs(np.hypot((XC - cxx) / k, (YC - cyy) / ASP) - 22) < .9 / k; p.a[e] = IDX['G']
    p.line(cxx - 20, cyy - 5, cxx + 20, cyy + 6, 'Y', 1.8); p.disc(cxx + 9, cyy - 7, 2.5, 'Y')
    for who, x in ((1, 12), (0, 34), (3, 94), (2, 116)): helmet(p, who, x, 45, 8.6, .4)
    p.y1 = H; p.rect(0, 56, W, 64, 'B'); sub(p, 'IT DRINKS SUNS THROUGH HERE.', 58); return p
def empty():
    p = Pic('B'); p.paint(YY > 0, np.clip((YC - 40) / 40, 0, 1), 'BR'); p.rect(0, 47, W, 49, 'R')
    for i in range(5):
        x = 13 + i * 25.5; p.rect(int(x) - 9, 8, int(x) + 10, 47, 'R'); p.rect(int(x) - 8, 9, int(x) + 9, 46, 'B'); say(p, str(i + 1), int(x) - 1, 11, 'Y')
        if i != 2: helmet(p, i, x, 36, 6.6, .3)
        else: p.paint((np.abs(XC - x) < 8) & (YC > 17) & (YC < 46), .5, 'BR'); p.line(x - 3, 43, x + 4, 40, 'Y', 1.4)
    sub(p, 'NOBODY TOUCHES HIS LOCKER.'); return p
def wreck():
    p = Pic('M', 1); g = rs(4); w = np.sin(XC * .07 + 1.5 * np.sin(YC * .12)) + .8 * np.sin(YC * .19 + 2 * np.sin(XC * .05 + 1)); p.paint(YY >= 0, np.clip(.4 + .22 * w, 0, 1), 'MMCCW'); c = Cam(cy=30)
    for i in range(9): draw(p, c, ROCKS[i % 5], (g.uniform(-22, 22), g.uniform(-9, 9), g.uniform(22, 50)), rot(i * 50, i * 31), 1.4)
    draw(p, c, FOX, (-1, 0, 13), rot(140, 12, 55), 1.0, swap=S, amb=.3); q = c.pt((-1, 1.6, 12)); 
    for r in (8, 13, 18): e = np.abs(np.hypot(XC - q[0], (YC - q[1]) / ASP) - r) < .8; p.a[e & (XC > q[0]) & (YC < q[1])] = IDX['W']
    say(p, '...FOX THREE... ANYONE?', None, 57, 'W', 'M'); return p
def scores():
    p = title(1200, 0, False, False); p.a[17:45] = IDX['B']; p.css[:] = 0; p.a[45:] = IDX['B']; p.a[:] = IDX['B']; banner(p, 'FOX TALES', 1, 10, 12, 'YYG', 'B', 'R')
    for i, (n, s, r) in enumerate((('BPM', '248600', 'ACE'), ('VIX', '201150', 'ACE'), ('FEN', '176300', 'FOX'), ('SIL', '150000', 'FOX'), ('KIT', '096450', 'CUB'))): y = 19 + i * 8; say(p, str(i + 1), 20, y, 'R'); say(p, n, 32, y, 'YYGGG'[i]); say(p, s, 56, y, 'YYGGG'[i]); say(p, r, 94, y, 'R')
    return p
ALL = ['bombers', 'flock_in', 'bridge', 'break_up', 'lava', 'corsac', 'claws', 'unmask', 'towers', 'gate', 'fire', 'briefing', 'empty', 'wreck', 'scores']
def one(n): p = globals()[n](); return p.a, p.css
if __name__ == '__main__':
    import film; film.sheet([one(n) for n in ALL], 'build/panels.png', 3, 2)
