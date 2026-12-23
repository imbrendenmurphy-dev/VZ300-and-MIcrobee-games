"""The shots of the teaser film.  Each is a function (k = picture number, n = pictures) -> Pic."""
import math, functools
import numpy as np
from r3d import *
from hud import *
import models as M
FPS = 25.09
FOX, STAR, SHR, ROOK, TAL, TUR, CAR, CON = M.fox(), M.starling(), M.shrike(), M.rook(), M.talon(), M.turret(), M.carrier(), M.condor()
TUR1 = M.turret('MOW', 'W'); ROCKS = [M.rock(i) for i in range(5)]; LEGS = [M.heron(i * math.pi / 6) for i in range(12)]
S = M.SWAP1
ease = lambda k: .5 - .5 * math.cos(math.pi * min(1, max(0, k)))
lerp = lambda a, b, k: a + (b - a) * k


def facing(v, roll=0):
    return rot(math.degrees(math.atan2(v[0], v[2])), math.degrees(math.atan2(v[1], math.hypot(v[0], v[2]))), roll)


class Foe:
    """pos(t) in the world, or relative to the camera's rail; kill = the picture it dies in"""
    def __init__(f, mesh, pos, kill=None, size=1.0, roll=0, pts=100, r=13, face=None): f.mesh, f.pos, f.kill, f.size, f.roll, f.pts, f.r, f.face = mesh, pos, kill, size, roll, pts, r, face


def fight(p, cam, k, foes, css=0, base=0, shield=1.0, talk=None, cam_at=None, rest=(64, 26), wing=(1, 1, 1, 1), move=None, warn=None):
    """draws the foes, the player's shots and the cockpit.  Everything here is what the game itself would draw or stream as sprites"""
    sw = S if css else None; score = base; aim = None
    order = sorted((f for f in foes if f.kill is not None and f.kill >= k - 3), key=lambda f: f.kill)
    for f in foes:
        dead = f.kill is not None and k >= f.kill; q = f.pos(min(k, f.kill) if dead else k); w = f.pos(k + 1)
        if dead: score += f.pts
        s = cam.pt(q)
        if not dead:
            v = np.subtract(w, q); R = f.face(k) if f.face else facing(v if v @ v > 1e-9 else (0, 0, -1), f.roll(k) if callable(f.roll) else f.roll)
            draw(p, cam, f.mesh, q, R, f.size, swap=sw, amb=.3, flat=16 * f.size)
            c = cam.to(q)
        elif s and k < f.kill + 14: g = f.size * cam.f * f.r / 4 / s[2]; boom(p, s[0], s[1], min(60, max(5, g)), (k - f.kill) / 14, int(f.kill), 'WWOM' if css else 'YYRB')
    if order:                                               # the gunsight: glides from the last target to the next, leading it
        f = order[0]; past = [g.kill for g in foes if g.kill is not None and g.kill < f.kill - 3]; t0 = max(past) + 3 if past else 0
        def at(f, kk): c = cam_at(kk) if cam_at else cam; q = c.pt(f.pos(kk)); return (q[0], q[1]) if q else rest
        tx, ty = at(f, min(k + 1, f.kill)); u = ease((k - t0) / max(6., min(16., f.kill - t0 - 6)))
        prev = [g for g in foes if g.kill is not None and past and g.kill == max(past)]; ox, oy = at(prev[0], prev[0].kill) if prev else rest
        ax, ay = lerp(ox, tx, u), lerp(oy, ty, u); ax, ay = min(120, max(8, ax)), min(47, max(5, ay)); fk = f.kill - k
        for d in (0, 6, 12):
            z = (6 - (fk - d)) / 6
            if 0 <= z < 1 and u > .8: bolts(p, ax, ay, z, css)
        sight(p, ax, ay, css, u > .9)
    else: sight(p, rest[0], rest[1], css)
    p.y1 = H; hud(p, css, score, shield, 3, talk, 1 - .45 * abs(math.sin(k * .11)), wing)
    if warn: say(p, warn, None, 45, 'W' if css else 'Y', 'O' if css else 'R')
    return p


def card(p, k, no, name, css=0):
    """the stage's name, wiped on and off over the first pictures"""
    if k > 52: return
    a = min(1, k / 9) if k < 40 else 1 - (k - 40) / 12
    f, e, d = ('WWC', 'M', 'O') if css else ('YYG', 'B', 'R')
    if a > 0: banner(p, name, 34, 7, 10, f, e, d, wipe=a); g = 'STAGE %d' % no; say(p, g, None, 28, f[0], e) if a > .5 else None


def view(css=0, fill=None, hud_=True):
    p = Pic(fill or ('M' if css else 'B'), css); p.y1 = 52 if hud_ else H; return p


# ================================================================ cutscenes and title
def limb(p, y, css_from, k=0, sun_x=None, rise=0.0):
    """the planet's edge at the bottom, in the other four colours; the rows between flicker from one set to the other"""
    for j in range(css_from, H): p.css[j] = 1
    for j in range(css_from - 7, css_from): p.css[j] = 1 if (j - css_from) % 3 == 1 and j > css_from - 6 or j == css_from - 1 else 0
    R = 210.; cy = y + R * ASP; d = np.hypot(XC - 64, (YC - cy) / ASP) - R; rows = YY >= css_from
    g = np.clip(1 - d / 16, 0, 1); p.paint(rows & (d > 0), g * .98, 'MOW')
    lat = np.arcsin(np.clip((XC - 64) / R, -1, 1)) * R + k * .12; n = np.sin(lat * .11 + (YC) * .3) + np.sin(lat * .23 - YC * .5 + 2) + np.sin(lat * .047 + 1)
    l = np.clip(.75 + d / 60 - .0 * n, 0, 1); m = rows & (d <= 0); p.paint(m, l, 'MCW'); p.a[m & (n > .9) & (d < -3)] = IDX['O']; p.a[rows & (d <= 0) & (d > -2.2)] = IDX['W']


def prologue(k, n):
    """Vesper at dawn; something slides across its sun"""
    p = Pic('B', 0); c = Cam(yaw=k * .02, pitch=6, cy=30); stars(p, c, 'YYG'); u = ease(k / n)
    sx, sy, r = 86 - 10 * u, 24, 13; g = np.hypot(XC - sx, (YC - sy) / ASP); a = np.arctan2((YC - sy) / ASP, XC - sx)
    cover = ease((k - 70) / 80.); ox = sx + 46 - 46 * cover
    p.paint(g < r + 9 + 2 * np.sin(a * 8 + k * .15), np.clip(1 - (g - r) / 10, 0, .8), 'BR'); p.a[g < r] = IDX['Y']
    if cover > 0:
        d = np.hypot(XC - ox, (YC - sy) / ASP); m = d < 14.5; p.a[m] = IDX['B']; rim = m & (d > 12.8); p.paint(rim, .75, 'BR'); 
        p.a[m & (np.abs(YC - sy - 1.5) < .8) & (XC < ox + 9) & (d < 13)] = IDX['R']
        for i in range(-3, 4): p.line(ox + i * 3, sy - 9.4 + abs(i) * .8, ox + i * 3.6, sy - 13 + abs(i) * 1.3, 'B' if cover > .75 and g[13, 80] < 20 else 'R', .8)
    limb(p, 52, 46, k)
    for t0, t1, s in ((8, 62, 'VESPER. THE LAST SUN STILL LIT.'), (76, 134, 'THE CORVID THRONE WANTS IT.')):
        if t0 <= k < t1: say(p, s[:int((k - t0) * 1.3)], (W - width(s)) // 2, 4, 'Y', None)
    return p


def pilots(k, n):
    """five helmets, one after the other, each on its own colours"""
    who = min(4, k * 5 // n); q = k - who * n // 5; m = n / 5.; bg = ['G', 'R', 'G', 'R', 'B'][who]; p = Pic('B', 0); u = ease(q / 7.)
    s = (XC * .9 + YC * 1.6 + k * 1.5) % 26 < 13; p.a[s] = IDX['B']; edge = 52 + (YC - 32) * -.35; panel = XC < edge + 4; p.a[panel] = IDX[bg]; st = (XC + YC * 1.5 - k * 2) % 18 < 6; p.paint(panel & st, .5, bg + ('B' if bg != 'B' else 'R')); p.a[np.abs(XC - edge - 5) < 1.2] = IDX['Y']
    helmet(p, who, lerp(-30, 26, u) + q * .05, 33, 16, k / FPS); nm, call, line = PILOT[who][:3]
    x0 = int(lerp(140, 70, u)); say(p, call, x0, 12, 'Y'); w = {6: 6.5, 5: 8.5, 3: 13}[len(nm)]; banner(p, nm, 20, w, 13, 'YYG', 'B', 'R' if who != 2 else None, x=x0 - 2, slant=.12)
    if q > 9:
        a, b = line.split(' ', 2)[:2], line.split(' ', 2)[2:]; say(p, ' '.join(a), 70, 40, 'G'); say(p, ' '.join(b), 70, 47, 'G')
    if q < 2: p.a[:] = IDX['Y'] if q == 0 else p.a
    return p


def emblem(p, cx, cy, s, c='Y', ear='R', eye='B'):
    """the squadron's badge: a fox's face, cut with straight edges"""
    q = lambda *v: [(cx + v[i] * s, cy + v[i + 1] * s * ASP) for i in range(0, len(v), 2)]
    poly(p, q(-1, -1.25, -.35, -.55, .35, -.55, 1, -1.25, 1.05, .05, 0, 1.25, -1.05, .05), c); poly(p, q(-.85, -.85, -.5, -.45, -.8, -.15), ear); poly(p, q(.85, -.85, .5, -.45, .8, -.15), ear)
    poly(p, q(-1.05, .05, -.3, .3, 0, 1.25), ear); poly(p, q(1.05, .05, .3, .3, 0, 1.25), ear); poly(p, q(-.66, -.08, -.2, .2, -.55, .2), eye); poly(p, q(.66, -.08, .2, .2, .55, .2), eye); poly(p, q(-.16, .88, .16, .88, 0, 1.25), eye)


def logo(p, k, full=True):
    if k < 0: return
    x = -int(130 * (1 - ease(k / 9.)))
    banner(p, 'FOX FORCE', 2, 11.4, 13, 'YYYG', 'B', 'R', x=5 + x, slant=.2)
    if k > 7:
        u = ease((k - 7) / 8.); g = big('FIVE', 15, 19, 'YYYGG', 'B', 'R', .2); p.art([''.join(r) for r in g], int(lerp(135, 50, u)), 18)
        emblem(p, lerp(-20, 28, u), 28.5, 13.5)
    if 22 < k: 
        s = ((k - 22) * 5) % 210; m = np.abs(XC + YC * 1.2 - s) < 3; f = m & ((p.a == IDX['Y'])) & (YY < 40) & (p.css[:, None] == 0); p.a[f] = IDX['G']


def title(k, n, press=True, fly=True):
    """the five come up from behind the planet; the name lands"""
    p = Pic('B', 0); c = Cam(yaw=k * .03, cy=30); stars(p, c, 'YG', .7); limb(p, 50, 45, k)
    T0 = 96 if fly else -40
    if fly and k < 96:
        for i in (2, 1, 3, 0, 4):
            t = (k - 8 - abs(i - 2) * 7) / 25.09
            if t < 0: continue
            z = 3 + 9 * t + 5 * max(0, t - 1.2) ** 3; x = (i - 2) * (3.4 + .16 * z); y = 6.5 - 5.2 * ease(t / 1.1) + .035 * z + max(0, t - 2.0) ** 2 * 7 - .5 * abs(i - 2)
            q = c.pt((x, y, z)); draw(p, c, FOX, (x, y, z), rot((i - 2) * 3, 10 * max(0, t - 1.6), (i - 2) * 6 + 9 * math.sin(k * .09 + i)), 1.25, flat=30, amb=.3)
            e = c.pt((x, y - .1, z - 2.6))
            if e: f = c.f / e[2]; p.disc(e[0], e[1], (.75 + .25 * (k % 3)) * f, 'R', 1 / (z - 3.2) if z > 4 else None); p.disc(e[0], e[1], .55 * f, 'Y', 1 / (z - 3.2) if z > 4 else None)
    if fly and T0 - 3 <= k < T0: p.a[:45] = IDX['Y']
    logo(p, k - T0)
    if press and k > T0 + 40 and (k // 12) % 4 != 3: p.rect(37, 55, 92, 62, 'M'); say(p, 'PRESS  FIRE', None, 56, 'W')
    return p


# ================================================================ the stages
def tunnel(k, n):
    """stage 1 begins in the carrier's launch tube"""
    p = view(); z = .05 * k ** 2.05 if k else 0.; c = Cam((0, 0, z), roll=8 * math.sin(k * .12)); L = 230.
    q = c.pt((0, 0, L)); 
    if q: stars(p, c); 
    m = Mesh()
    for i in range(int(z // 8), int(z // 8) + 16):
        a = i * 8.
        if a > L: break
        for s in range(8):
            t0, t1 = s * math.pi / 4 + .39, (s + 1) * math.pi / 4 + .39; P = lambda t, z: (7 * math.cos(t), 5.5 * math.sin(t), z)
            lit = s in (0, 3); m.face([P(t0, a), P(t1, a), P(t1, a + 8), P(t0, a + 8)], ('GY' if i % 2 else 'BG') if lit else ('BRY' if (i + s) % 2 else 'BR'), .5 if lit else .1)
            if i % 3 == 0: m.face([P(t0, a), P(t1, a), tuple(.86 * v for v in P(t1, a)[:2]) + (a,), tuple(.86 * v for v in P(t0, a)[:2]) + (a,)], 'Y', 1)
    draw(p, c, m.build(), fog=(25, 130)); 
    if k < 36: say(p, ['3', '2', '1', 'GO!'][min(3, k // 10)], None, 14, 'Y', 'R')
    if k > n - 3: p.a[:52] = IDX['Y']
    p.y1 = H; hud(p, 0, 0, 1, 3, (0, ('FOX FORCE, SOUND OFF.', 'FIVE, YOU ARE WITH ME.'))); return p


for _i, _f in enumerate(STAR.f): STAR.f[_i] = (_f[0], 'CCW' if _f[1] != 'Y' else 'W', _f[2] + .1, _f[3])
DUST = Dust(); DUST1 = Dust(46, (70, 40, 90), 8)


def s1(k, n):
    """SCRAMBLE: a dogfight over Vesper, the carrier overhead"""
    v = 1.1
    def C(k): return Cam((2.5 * math.sin(k * .05), 0, k * v), yaw=7 * math.sin(k * .035), pitch=-3 + 4 * math.sin(k * .03), roll=14 * math.sin(k * .035 + .6))
    p = view(); c = C(k); stars(p, c, 'YYG'); 
    f = lambda n_, l: .16 * np.sin(n_[..., 0] * 9 + 3 * np.sin(n_[..., 1] * 7)) * (l > .05)
    sphere(p, c, (-90, -330, 420 + k * v), 300, 'BGY', np.array([-.4, .7, -.5]), 0, f)
    DUST.draw(p, c, (0, 0, 2.4), 'YG')
    draw(p, c, CAR, (-15 + 0 * k, 13, 70 + k * .55), rot(8, 0, -8), 1.0, fog=None)
    if 70 < k < 118: x = -30 + (k - 70) * 1.5; w = (x, 4 + 3 * math.sin(k * .1), 22 + k * v + (k - 70) * .5); draw(p, c, FOX, w, facing((1.5, .3 * math.cos(k * .1), .9), 40 * math.sin(k * .09)), 1.1, flat=30); s = c.pt(w)
    fo = [Foe(SHR, lambda k: (9 * math.sin(k * .06 + 1), 2 + 3 * math.sin(k * .09), 46 - k * .6 + k * v), 38, 1.6, lambda k: 25 * math.sin(k * .06)), Foe(SHR, lambda k: (-14 + k * .22, -2 + 4 * math.sin(k * .07), 56 - k * .5 + k * v), 62, 1.6, -20),
          Foe(SHR, lambda k: (-43 + (k - 60) * 1.35, 3 + 3 * math.sin(k * .1), 21 + (k - 60) * .45 + k * v), 98, 1.2, 35), Foe(ROOK, lambda k: (14 - .10 * k, 6 - .03 * k, 78 - k * .5 + k * v), 126, 1.5, 8, 500, 18)]
    fight(p, c, k, fo, 0, 1200, .92 if k < 80 else .8, (1, ("BEHIND YOU! NO, WAIT.", "THAT ONE'S MINE.")) if 98 < k < 144 else None, C); card(p, k, 1, 'SCRAMBLE'); return p


RNG = np.random.default_rng(4); FL = RNG.uniform(0, 6.283, (64, 4)); BELT = RNG.uniform(-1, 1, (46, 5))
def s2(k, n):
    """MURMURATION: a flock of drones in the rings of Halcyon"""
    v = .95
    def C(k): return Cam((0, 3, k * v), yaw=-6 + 9 * math.sin(k * .03), pitch=2 * math.sin(k * .05), roll=-16 * math.sin(k * .03 + .5))
    p = view(1); c = C(k); stars(p, c, 'W', .55)
    pos = np.array((210, 55, 520 + k * v)); band = lambda n_, l: .16 * np.sin(n_[..., 1] * 17 + .6 * np.sin(n_[..., 0] * 5)) * (l > .04)
    sphere(p, c, pos, 190, 'MOW', np.array([-.7, .35, -.5]), 0, band)
    # its rings: a flat disc, seen nearly edge on
    D = np.stack([(XC - c.cx) / c.f, -(YC - c.cy) / (c.f * ASP), np.ones((H, W))], -1) @ c.R.T; nr = np.array([.22, .96, -.16]); nr /= np.linalg.norm(nr); dn = D @ nr; t = ((pos - c.p) @ nr) / np.where(abs(dn) < 1e-6, 1e-6, dn); hit = c.p + D * t[..., None] - pos; r = np.linalg.norm(hit, axis=-1)
    q = (t > 0) & (r > 235) & (r < 430) & (1 / np.maximum(t, .01) > p.z) & (YY < 52); p.paint(q, np.clip(.62 + .4 * np.sin(r * .085), 0, 1), 'MCW')
    for i, b in enumerate(BELT):
        z = ((b[2] + 1) * 75 - k * v * .0) % 150; z = (z - k * v) % 150 + k * v + 1; draw(p, c, ROCKS[i % 5], (b[0] * 60, -13 + b[1] * 6 - 5, z), rot(k * b[3] * 5, k * b[4] * 6), 2.2 + 2 * abs(b[3]), amb=.12)
    A = lambda k: np.array((26 * math.sin(k * .045 + .8), 7 + 6 * math.sin(k * .07), 62 - 26 * ease((k - 40) / 90.) + k * v))
    def bird(i):
        a, b, cc, d = FL[i]; rr = 6 + 2.4 * math.sin(b * 3)
        def f(k): u = k * .11 + a; g = A(k - 6 * (i % 7) / 7); w = 1 + .5 * math.sin(k * .06); return (g[0] + rr * 2.6 * w * math.sin(u) * math.cos(b), g[1] + rr * 1.0 * math.sin(u * 2 + b), g[2] + rr * 1.6 * math.cos(u) * math.sin(b + 1))
        return f
    fo = [Foe(STAR, bird(i), (34 + 9 * i if i < 12 else None), 1.75, lambda k, i=i: 40 * math.sin(k * .2 + i), 50, 16) for i in range(64)]
    fight(p, c, k, fo, 1, 14350, .8 if k < 95 else .66, (3, ('SIXTY OF THEM, FLYING', 'AS ONE. FIND THE LEADER.')) if 58 < k < 112 else None, C); card(p, k, 2, 'MURMURATION', 1); return p


@functools.lru_cache(None)
def deck():
    """the dreadnought's back"""
    r = np.random.default_rng(12); m = []
    for z in range(0, 420, 14):
        q = Mesh(); q.face([(-30, 0, z), (30, 0, z), (30, 0, z + 14), (-30, 0, z + 14)], 'BRY' if z // 14 % 2 else 'BR', -.28 if z // 14 % 2 else .1)
        for s in (-1, 1): q.face([(s * 30, 0, z), (s * 30, 0, z + 14), (s * 46, -16, z + 14), (s * 46, -16, z)], 'BR', 0); q.face([(s * 28.5, .05, z), (s * 30, .05, z), (s * 30, .05, z + 14), (s * 28.5, .05, z + 14)], 'Y', 1)
        q.face([(-1.2, .06, z), (1.2, .06, z), (1.2, .06, z + 7), (-1.2, .06, z + 7)], 'G', 1)
        for _ in range(3):
            x = r.uniform(5, 25) * r.choice([-1, 1]); w, h, d = r.uniform(1.5, 4), r.uniform(1, 6), r.uniform(3, 9); q.box(x - w, 0, z + 2, x + w, h, z + 2 + d, 'BRY', 0, 'RY', 'bf')
        m.append((z, q.build()))
    return m


def s3(k, n):
    """THE LONG SHADOW: an attack run down the dreadnought"""
    v = 1.75
    def C(k): x = 9 * math.sin(k * .045); return Cam((x, 8.5 + 2.2 * math.sin(k * .06), k * v), yaw=11 * math.cos(k * .045) * .6, pitch=-7, roll=-17 * math.sin(k * .045 + .1), cy=24)
    p = view(); c = C(k); stars(p, c)
    sphere(p, c, (-420, 120, 900 + k * v), 150, 'BGY', np.array([-.9, .3, -.1]))
    for z, m in deck():
        if -16 < z - k * v < 170: draw(p, c, m, sun=np.array([-.6, .7, -.4]), fog=(60, 260))
    bz = 395.; t = Mesh(); t.box(-9, 0, bz, 9, 13, bz + 20, 'BRY', 0, 'RY').box(-15, 13, bz, 15, 19, bz + 12, 'BRY', .1, 'Y')
    for i in range(-3, 4): t.face([(i * 4 - 1.4, 16.5, bz - .1), (i * 4 + 1.4, 16.5, bz - .1), (i * 4 + 1.4, 14.6, bz - .1), (i * 4 - 1.4, 14.6, bz - .1)], 'G', 1)
    draw(p, c, t.build())
    face = lambda k: rot(0)
    fo = [Foe(TUR, lambda k, x=x, z=z: (x, 0, z), kk, 1.7, 0, 200, 16, face) for x, z, kk in ((-9, 100, 34), (13, 138, 54), (-15, 190, 78), (8, 226, 98), (-6, 285, 126))]
    fo += [Foe(SHR, lambda k: (30 - .5 * k, 17 - .03 * k, 45 + k * v), None, 1.2, 20)]
    for x, z, kk in ((-9, 100, 34), (13, 138, 54), (-15, 190, 78), (8, 226, 98), (-6, 285, 126)):
        for t0 in (kk - 26, kk - 14):
            u = (k - t0) / 13.
            if 0 < u < 1: a = np.array((x, 3., z)); b = np.array(C(k).p) + (6 if x < 0 else -6, 2, 0); q = c.pt(a + (b - a) * u); (p.disc(q[0], q[1], 60 / q[2] + .8, 'Y'), p.disc(q[0], q[1], 30 / q[2] + .5, 'G')) if q and q[2] > 2 else None
    fight(p, c, k, fo, 0, 31600, .7 if k < 60 else .52, (2, ('BRIDGE AHEAD. GUNS HOT.', 'I DO NOT DO SECOND RUNS.')) if 84 < k < 134 else None, C); card(p, k, 3, 'LONG SHADOW'); return p


PIL = np.random.default_rng(9).uniform(0, 1, (60, 4))
def s4(k, n):
    """CINDER: walkers in the lava fields"""
    v = 1.5
    def C(k): x = 10 * math.sin(k * .04); return Cam((x, 7 + 1.6 * math.sin(k * .07), k * v), yaw=9 * math.cos(k * .04) * .5, pitch=-2, roll=-15 * math.sin(k * .04 + .2), cy=27)
    p = view(1); c = C(k); D = np.stack([(XC - c.cx) / c.f, -(YC - c.cy) / (c.f * ASP), np.ones((H, W))], -1) @ c.R.T; el = D[..., 1] / np.hypot(D[..., 0], D[..., 2]); az = np.arctan2(D[..., 0], D[..., 2]); vis = YY < 52
    p.paint(vis & (el >= 0), np.clip(1.0 - el * 1.9 + .05 * np.sin(az * 9), 0, 1), 'MOW'); mt = .055 + .05 * np.abs(np.sin(az * 5 + .6)) + .03 * np.abs(np.sin(az * 13)); p.paint(vis & (el >= 0) & (el < mt), .5, 'MO')
    cone = (np.abs(az - .25) < .26) & (el < .30 - np.abs(az - .25) * .95) & (el > 0); p.a[vis & cone] = IDX['M']; p.a[vis & cone & (np.abs(az - .25 - .03 * np.sin(el * 40)) < .012 + .03 * (el > .24))] = IDX['W']
    g = el < 0; t = np.where(g, -c.p[1] / np.where(g, D[..., 1], -1), 0); gx = c.p[0] + D[..., 0] * t; gz = c.p[2] + D[..., 2] * t; p.a[vis & g] = IDX['M']
    band = np.floor(gz / 9) % 2 == 0; far = t > 75; p.paint(vis & g & (band | far), np.where(far, .75, .5)[vis & g & (band | far)] if False else .5, 'MO'); p.a[vis & g & (np.abs(gx - 16 * np.sin(gz * .05) - 4) < 2.6)] = IDX['O']; p.a[vis & g & (np.abs(gx - 16 * np.sin(gz * .05) - 4) < 1.3)] = IDX['W']
    for i, b in enumerate(PIL):
        z = i * 7.5 + 10
        if 2 < z - k * v < 150:
            x = (12 + 45 * b[0]) * (1 if i % 2 else -1) + 6 * math.sin(z * .05); m = Mesh(); h = 6 + 16 * b[1]; r = 2 + 2.5 * b[2]; pts = [(math.cos(a) * r, math.sin(a) * r) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]
            for a, bb in zip(pts, pts[1:] + pts[:1]): m.face([(a[0], 0, a[1]), (bb[0], 0, bb[1]), (bb[0] * .45, h, bb[1] * .45), (a[0] * .45, h, a[1] * .45)], 'MOW', -.1)
            draw(p, c, m.build(), (x, 0, z), amb=.15)
    leg = lambda ph: LEGS[int(ph) % 12]
    fo = []
    for x, z, kk in ((-8, 95, 44), (15, 135, 72), (-14, 205, 118), (7, 262, 138)): fo.append(Foe(leg(k * .45 + x), lambda k, x=x, z=z: (x, 0, z - .12 * k), kk, 1.0, 0, 750, 26, lambda k, x=x: rot(180 + x)))
    fo += [Foe(SHR, lambda k: (-26 + .42 * k, 14 - .02 * k, 50 + k * v - .1 * k), 93, 1.1, 25)]
    up = [Foe(f.mesh, (lambda q: lambda k: np.add(q(k), (0, 0, 0)))(f.pos), f.kill, f.size, f.roll, f.pts, f.r, f.face) for f in fo]
    fight(p, c, k, up, 1, 52800, .64 if k < 70 else .45, (2, ('THREE IS HIT. KEEP GOING.', 'THAT IS AN ORDER, KIT.')) if 96 < k < 140 else None, C, wing=(1, 1, 0, 1)); card(p, k, 4, 'CINDER', 1); return p


def s5(k, n):
    """GHOST LIGHT: the duel in the nebula"""
    def C(k): return Cam((0, 0, k * 1.3), yaw=26 * math.sin(k * .026), pitch=9 * math.sin(k * .04), roll=30 * math.sin(k * .026 + .8))
    p = view(1); c = C(k); D = np.stack([(XC - c.cx) / c.f, -(YC - c.cy) / (c.f * ASP), np.ones((H, W))], -1) @ c.R.T; D /= np.linalg.norm(D, axis=-1)[..., None]; x, y, z = D[..., 0], D[..., 1], D[..., 2]
    w = np.sin(x * 5 + 1.5 * np.sin(y * 6) + k * .006) + .8 * np.sin(y * 9 + 2 * np.sin(x * 4 + 1)) + .5 * np.sin(x * 17 + y * 11) + .35 * np.sin(y * 23 - x * 9); fl = .5 * max(0, math.sin(k * .8)) * (k % 53 < 7); p.paint(YY < 52, np.clip(.34 + .2 * w + fl, 0, 1), 'MMCCW')
    stars(p, c, 'W', .3); DUST.draw(p, c, (0, 0, 2.8), 'W')
    d = lambda k: 34 - 20 * math.exp(-((k - 66) / 20.) ** 2) - 8 * math.exp(-((k - 128) / 16.) ** 2)
    def T(k): q = C(k); return q.p + q.R @ np.array((13 * math.sin(k * .085), 5.5 * math.sin(k * .13 + .5), d(k)))
    tf = lambda k: C(k).R @ rot(180 + 26 * math.cos(k * .085), 0, k * 5.0)
    fo = [Foe(TAL, T, None, 1.45, 0, 0, 14, tf)]
    q = c.pt(T(k)); 
    fight(p, c, k, fo, 1, 70100, max(.2, .6 - .002 * k), (2 if False else 4, ('...ONLY FIVE OF YOU LEFT?', 'NO. I COUNT FOUR.')) if False else None, C, wing=(1, 1, 0, 1), rest=(64, 26) if not q else (min(118, max(8, 64 + (q[0] - 64) * .86)), min(46, max(6, 26 + (q[1] - 26) * .8))))
    if q:
        for t0 in range(18, n, 17):
            u = (k - t0) / 6.
            if 0 <= u < 1: p.y1 = 52; bolts(p, q[0] + (4 if t0 % 2 else 0), q[1], u, 1)
            if 1 <= u < 2.0: boom(p, q[0], q[1], 7, (u - 1), t0, 'WWOM')
        for t0 in range(10, n, 23):
            u = (k - t0) / 9.
            if 0 < u < 1: p.y1 = 52; [p.disc(q[0] + (64 + s * 60 - q[0]) * u, q[1] + (58 - q[1]) * u, 1.2 + 4 * u, 'O') for s in (-1, 1)]; [p.disc(q[0] + (64 + s * 60 - q[0]) * u, q[1] + (58 - q[1]) * u, .5 + 2 * u, 'W') for s in (-1, 1)]
    p.y1 = H; p.rect(24, 1, 104, 4, 'O'); p.rect(24, 1, 24 + int(80 * max(.1, 1 - k / (n * 1.05))), 4, 'W'); say(p, 'THE TALON', None, 6, 'W', 'M'); card(p, k, 5, 'GHOST LIGHT', 1); return p


def rookery(p, c, pos, r, k=0, sun=np.array([-.7, .5, -.5]), wound=0.0, pz=True):
    """the enemy's battle moon: a black sun in a crown of spires, split by the Spillway"""
    sun = sun / np.linalg.norm(sun)
    def tex(n, l):
        la, lo = n[..., 1], np.arctan2(n[..., 0], -n[..., 2]); a = np.floor(la * 13); b = np.floor((lo + a * .37) * 5); g = np.sin(a * 12.9 + b * 78.2) * 43758.5; g = g - np.floor(g)
        return (g - .5) * .30 * (l > .19) - .30 * (np.abs(la * 13 - np.round(la * 13)) < .07) + np.where((l <= .19) & (g > .93), .5, 0)
    up = np.array([0, 1., 0])
    for i in range(12):                                     # the crown
        a = i * math.pi / 6 + .2; base = np.array([math.sin(a) * .55, .80, -math.cos(a) * .55]); tip = base * (1.42 if i % 2 else 1.26) ; m = Mesh(); s = np.cross(base, up); s /= np.linalg.norm(s); m.face([tuple(base * .97 - s * .07), tuple(base * .97 + s * .07), tuple(tip)], 'BRY', .1); draw(p, c, m.build(), pos, None, r)
    m = sphere(p, c, pos, r, 'BRRY', sun, .17, tex, 1.0, pz)
    q = c.to(pos); dx = (XC - c.cx) / c.f; dy = -(YC - c.cy) / (c.f * ASP); L = np.sqrt(dx * dx + dy * dy + 1); D = np.stack([dx / L, dy / L, 1 / L], -1); b = D @ q; h = b - np.sqrt(np.maximum(b * b - (q @ q - r * r), 0)); nn = ((D * h[..., None] - q) / r) @ c.R.T
    slot = m & (np.abs(nn[..., 0] * .5 + nn[..., 1] * .86 + .12) < .018 + .55 / max(1, r * c.f / max(1, q[2]))) & (nn[..., 2] < .2); p.a[slot] = IDX['Y']
    eye = m & (np.hypot(nn[..., 0] - .42, nn[..., 1] + .384) < .10); p.a[eye] = IDX['G']; return m


def s6(k, n):
    """THE ROOKERY: every ship there is, and the thing they came for"""
    v = 1.0
    def C(k): return Cam((3 * math.sin(k * .04), 0, k * v), yaw=6 * math.sin(k * .03), pitch=2 + 2 * math.sin(k * .05), roll=12 * math.sin(k * .03 + .7))
    p = view(); c = C(k); stars(p, c); rookery(p, c, np.array((40, 30, 560 - 1.1 * k + k * v)), 175, k); DUST.draw(p, c, (0, 0, 2.4), 'YG')
    draw(p, c, CON, (-150, 62, 330 + k * v * .8), rot(62, 0, -10), 1.0); draw(p, c, CAR, (-34, -10, 95 + k * v * .72), rot(14, 2, 4), 1.1); draw(p, c, CAR, (52, -24, 150 + k * v * .8), rot(-12, 2, -4), 1.0)
    for i in range(9):                                      # the big ships' guns
        t = (k * .9 + i * 13) % 34; a = np.array((-34 + i * 9 % 80, -8, 110 + k * v * .72 + i * 3)); b = np.array((-150 + 45 * (i % 5), 58, 330 + k * v * .8))
        if t < 9: s, e = c.pt(a + (b - a) * t / 9), c.pt(a + (b - a) * min(1, t / 9 + .12)); p.line(s[0], s[1], e[0], e[1], 'G' if i % 2 else 'Y', .8, z=1 / 100) if s and e else None
        elif t < 16 and i % 3 == 0: s = c.pt(b); boom(p, s[0], s[1], 7, (t - 9) / 7, i, z=1 / 90)
    for i, (x, y) in enumerate(((-9, -5), (9, -4.5), (-1, 6.5))):
        if i == 1 and False: continue
        w = (c.p[0] + x + 1.5 * math.sin(k * .07 + i), y + math.sin(k * .09 + i * 2), k * v + 19 + 2 * i); draw(p, c, FOX, w, rot(0, 0, 16 * math.sin(k * .07 + i)), 1.0, flat=12)
    fo = [Foe(ROOK, lambda k: (18 - .05 * k, 9 - .03 * k, 90 - .55 * k + k * v), 46, 1.2, 6, 500, 18), Foe(SHR, lambda k: (-20 + .16 * k, 12 - .05 * k, 85 - .4 * k + k * v), 72, 1.3, 20), Foe(SHR, lambda k: (24 - .2 * k, 0 + .02 * k, 90 - .4 * k + k * v), 96, 1.3, -20), Foe(ROOK, lambda k: (-12 + .02 * k, 8, 100 - .4 * k + k * v), 130, 1.3, -6, 500, 18)]
    fight(p, c, k, fo, 0, 88450, .9 if k < 60 else .74, (0, ('ONE WAY IN. ONE WAY OUT.', 'FIVE, TAKE THE SPILLWAY.')) if 84 < k < 140 else None, C, wing=(1, 1, 0, 1)); card(p, k, 6, 'THE ROOKERY'); return p


# ---------------------------------------------------------------- the canyon
def cx(z): return 15 * math.sin(z * .0145) + 6 * math.sin(z * .037 + 1)
def cy(z): return 5 * math.sin(z * .011 + .5)
CW, CT = 11., 17.
@functools.lru_cache(None)
def seg(i):
    r = np.random.default_rng(1000 + i); z0, z1 = i * 9., i * 9. + 9; a, b = (cx(z0), cy(z0)), (cx(z1), cy(z1)); m = Mesh(); P = lambda q, x, y, z: (q[0] + x, q[1] + y, z); o = i % 2
    m.face([P(a, -CW, 0, z0), P(a, CW, 0, z0), P(b, CW, 0, z1), P(b, -CW, 0, z1)], 'BR', .3 if o else -.2)
    m.face([P(a, -3.6, .05, z0), P(a, 3.6, .05, z0), P(b, 3.6, .05, z1), P(b, -3.6, .05, z1)], 'G', 1); f = .5 + .3 * math.sin(i * 1.3); m.face([P(a, -2.2, .1, z0), P(a, 2.2, .1, z0), P(b, 2.2, .1, z1), P(b, -2.2, .1, z1)], 'Y', 1)       # stolen light, running to the core
    for s in (-1, 1):
        for y0, y1, l in ((0, 6, -.1), (6, 7, .7), (7, 13, -.05), (13, CT, .12)):
            m.face([P(a, s * CW, y0, z0), P(a, s * CW, y1, z0), P(b, s * CW, y1, z1), P(b, s * CW, y0, z1)], 'BRY' if y0 != 6 else ('Y' if (i % 3) else 'BR'), (l + (.16 if o else 0) + (-.36 if s > 0 else .06)) if y0 != 6 else 1)
        m.face([P(a, s * CW, CT, z0), P(a, s * 40, CT, z0), P(b, s * 40, CT, z1), P(b, s * CW, CT, z1)], 'RY', .1 if o else -.15)
        if r.random() < .62: w, y, h, d = r.uniform(1.2, 3.4), r.uniform(0, 9), r.uniform(2.5, 7), r.uniform(3, 7); x = s * CW; m.box(a[0] + min(x, x - s * w), a[1] + y, z0 + 1, a[0] + max(x, x - s * w), a[1] + y + h, z0 + 1 + d, 'BRY', .08, 'Y', 'f')
        if r.random() < .35: x = s * (CW + r.uniform(2, 12)); h = r.uniform(3, 12); m.box(a[0] + x - 1.5, a[1] + CT, z0, a[0] + x + 1.5, a[1] + CT + h, z0 + 4, 'BRY', .05, 'Y', 'fb')
    if i % 11 == 7: y = 10.5 if i % 2 else 5.5; m.box(a[0] - CW, a[1] + y, z0, a[0] + CW, a[1] + y + 2.6, z0 + 4, 'BRY', .25, 'RY', 'lrf'); [m.face([(a[0] + x - .9, a[1] + y + 2, z0 - .05), (a[0] + x + .9, a[1] + y + 2, z0 - .05), (a[0] + x + .9, a[1] + y + .7, z0 - .05), (a[0] + x - .9, a[1] + y + .7, z0 - .05)], 'Y', 1) for x in (-8, -4, 0, 4, 8)]
    return m.build()


def s7(k, n):
    """THE SPILLWAY: the canyon run"""
    v = 2.35
    def z_(k): return 20 + k * v
    def C(k):
        z = z_(k); i = z / 9.; h = 7.5
        for j in range(int(i) - 1, int(i) + 5):              # duck under or climb over the bridges
            if j % 11 == 7: zz = j * 9 + 2; w = math.exp(-((z - zz + 5) / 15.) ** 2); h += w * ((4.6 if j % 2 else 12.5) - 7.5)
        x = cx(z) + 3 * math.sin(k * .05); la = z + 30; yaw = math.degrees(math.atan2(cx(la) - x, 30)); cur = (cx(z + 40) - 2 * cx(z + 20) + cx(z)); return Cam((x, cy(z) + h, z), yaw=yaw, pitch=math.degrees(math.atan2(cy(la) + 7.2 - cy(z) - h, 30)), roll=max(-34, min(34, cur * 7)), cy=26, fov=82)
    p = view(); c = C(k); stars(p, c); i0 = int(c.p[2] // 9)
    for i in range(i0 - 1, i0 + 21): draw(p, c, seg(i), sun=np.array([-.75, .62, -.25]), fog=(70, 235), amb=.12)
    G = lambda x, y, z: (cx(z) + x, cy(z) + y, z)
    fo = [Foe(TUR, lambda k, x=x, z=z: G(x, 0, z), kk, 1.5, 0, 250, 15, lambda k: rot(0)) for x, z, kk in ((-7, 152, 38), (7, 215, 66), (-6.5, 330, 112), (7, 440, 172))]
    fo += [Foe(SHR, lambda k: G(5 * math.sin(k * .09), 8 + 2.5 * math.sin(k * .13), z_(k) + 34 - 8 * math.sin(k * .04)), 90, 1.15, lambda k: 30 * math.sin(k * .09)), Foe(SHR, lambda k: G(6 * math.sin(k * .1 + 2), 9 + 2.5 * math.sin(k * .12), z_(k) + 38), 138, 1.15, lambda k: 30 * math.sin(k * .1))]
    left = max(0, 9.9 - k / FPS); fight(p, c, k, fo, 0, 104900, .74 - .0016 * k, (3, ('WALLS ARE CLOSING.', 'STAY LOW. STAY FAST.')) if 60 < k < 104 else None, C, wing=(0, 0, 0, 1), warn='CORE %d.%d KM' % (int(left), int(left * 10) % 10) if k > 56 and k % 20 < 14 else None); card(p, k, 7, 'THE SPILLWAY'); return p


def core(k, n):
    """the star in its cage, and one shot at it"""
    p = view(); z = k * 1.1; c = Cam((0, 0, z), roll=k * .5 - 20, fov=80); Z = 150.; q = c.pt((0, 0, Z)); d = Z - z; m = Mesh()
    for i in range(int(z // 14), 13):
        a = i * 14.
        for s in range(10):
            t0, t1 = s * math.pi / 5, (s + 1) * math.pi / 5; r0, r1 = 26, 26; P = lambda t, z: (r0 * math.cos(t), r0 * math.sin(t), z); m.face([P(t0, a), P(t1, a), P(t1, a + 14), P(t0, a + 14)], 'BRY', .25 if (i + s) % 2 else -.1)
    draw(p, c, m.build(), sun=np.array([0, 0, 1.]), amb=.25)
    g = np.hypot(XC - q[0], (YC - q[1]) / ASP); a = np.arctan2((YC - q[1]) / ASP, XC - q[0]); r = c.f * 11 / d; vis = YY < 52; p.paint(vis & (g < r * 1.9 + 3 * np.sin(a * 7 + k * .5)), np.clip(1.5 - g / r * .75, 0, 1), 'RGY'); p.a[vis & (g < r)] = IDX['Y']
    for i in range(3): e = np.abs(np.hypot((XC - q[0]) * math.cos(k * .1 + i * 1.05) + (YC - q[1]) / ASP * math.sin(k * .1 + i * 1.05), ((YC - q[1]) / ASP * math.cos(k * .1 + i * 1.05) - (XC - q[0]) * math.sin(k * .1 + i * 1.05)) * 2.6) - r * 1.7) < .7 + r * .07; p.a[vis & e] = IDX['B']
    if k > n * .45:
        u = (k - n * .45) / (n * .4)
        if u < 1:
            for s in (-1, 1): p.disc(lerp(64 + 50 * s, q[0], u ** .6), lerp(52, q[1], u ** .6), 1 + 5 * (1 - u), 'G'); p.disc(lerp(64 + 50 * s, q[0], u ** .6), lerp(52, q[1], u ** .6), .5 + 2.5 * (1 - u), 'Y')
        else: p.a[(np.sin(a * 11 + k) > .1) & vis] = IDX['Y']; p.a[vis & (g < r + (k - n * .85) * 14)] = IDX['Y']
    sight(p, q[0], q[1], 0, True); p.y1 = H; hud(p, 0, 121300, .31, 2, (0, ('KIT. TURN IT LOOSE.',)) if k < n * .6 else None, wing=(0, 0, 0, 1)); return p


def escape(k, n):
    """looking back: the Rookery goes, five foxes come home (there were four)"""
    p = Pic('B', 0); c = Cam(yaw=2 * math.sin(k * .03), roll=6 * math.sin(k * .025), cy=30); stars(p, c); B = 26
    if k < B + 8: rookery(p, c, np.array((0, 8, 330.)), 120 , k)
    q = c.pt((0, 8, 330.)); g = np.hypot(XC - q[0], (YC - q[1]) / ASP); a = np.arctan2((YC - q[1]) / ASP, XC - q[0])
    if k < B:
        for i in range(k // 3): boom(p, q[0] + 24 * math.sin(i * 2.4) * (i % 5) / 4, q[1] + 15 * math.cos(i * 1.7) * (i % 4) / 3, 8, ((k - i * 3) / 12.) if k - i * 3 < 12 else 2, i)
        m = (g < 30) & (np.abs(np.sin(a * 3 + 1)) < k / 60.); p.a[m] = IDX['Y']
    else:
        u = (k - B) / 60.; r = 130 * (1 - math.exp(-u * 2.2)); wob = r * (1 + .1 * np.sin(a * 7) + .07 * np.sin(a * 13 + 2)); m = g < wob
        if u < 1.6: p.paint(m, np.clip(1.35 - u * .9 - g / np.maximum(1, wob) * .45, 0, 1), 'BBRYY')
        ring = np.abs(np.hypot(XC - q[0], (YC - q[1]) / ASP * 3.2) - r * 1.25) < 1.6; p.a[ring & (u < .5)] = IDX['Y']
        st = np.hypot(XC - q[0], (YC - q[1]) / ASP); p.a[st < 9 + math.sin(k * .3)] = IDX['Y']                       # the star, free again
        if k < B + 3: p.a[:] = IDX['Y']
    for i in (0, 4, 1, 3, 2):                               # four in line abreast; the fifth, given up for lost, slides into the gap
        t = (k - 20 - (i == 1) * 40) / 25.09
        if t < 0: continue
        z = 15 + 70 * math.exp(-t * 1.5) - max(0, (k - 122) / 25.) ** 2 * 26; x = (i - 2) * 4.5; y = -5.2 + 1.4 * abs(i - 2) + .5 * math.sin(k * .08 + i * 1.7)
        if z > 2: draw(p, c, FOX, (x, y, z), rot(180 + (i - 2) * 4, 8, (i - 2) * -5 + 7 * math.sin(k * .07 + i)), 1.2, flat=28, amb=.3)
    if k > 88: s = 'FOUR WENT IN. FIVE CAME OUT.' if False else 'FOX FORCE, SOUND OFF.'; say(p, s[:int((k - 88) * 1.2)], (W - width(s)) // 2, 57, 'Y', 'B')
    return p
