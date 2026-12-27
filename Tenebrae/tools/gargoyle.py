"""The Gargoyle, guardian of the Outer Wall: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/gargoyle.py -> build/gargoyle.npz, .png
For six hundred years the rain has run through him.  He still has it in his mouth; he has wings that were never meant to be used, and he can be stone again whenever he likes, which is worst when he is above.
The sky moves in 24 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O, drowned as D
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 172; LEDGES = [(2, 9, 8), (24, 9, 30)]; PI2 = 2 * math.pi
def poly(pts):
    m = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if b != d: m ^= ((Y >= b) != (Y >= d)) & (X < (c - a) * (Y - b) / (d - b) + a)
    return m
def hall():
    v = np.full((H, W), DK, np.uint8); s = np.random.RandomState(11)
    for _ in range(46): v[s.randint(0, 34), s.randint(4, 124)] = (MD, LT)[s.randint(2)]
    m = ell(98, 13, 13, 9.5); v[ell(98, 13, 17, 12.5) & QT] = MD; v[m] = LT; v[m & (np.abs((Y + (X * .1).astype(int)) % 7 - 3) < 1) & (np.abs(X - 98) > 3)] = MD
    for x, y, w in ((14, 25, 4), (31, 31, 3), (47, 27, 3), (84, 30, 3), (113, 27, 4)):          # towers, far below
        k = rect(x - w, y, x + w + 1, FLOOR); v[k] = DK; v[k & CH & (X > x)] = MD; r = (Y <= y) & (Y > y - w * 2.4) & (np.abs(X - x) < (Y - y + w * 2.4) * .5); v[r] = MD; v[rect(x - w, y, x - w + 1, FLOOR)] = MD; v[y + 4, x - 1] = HOT
    for x in range(4, 124, 20): k = rect(x, 47, x + 11, FLOOR); v[k] = DK; v[k & (Y < 48)] = MD; v[k & QT] = MD                                                                               # battlements
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    return v
HALL = hall()
class Pic(O.Pic):
    def __init__(s): s.v = HALL.copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0; s.water = 0; s.pull = 0
def wing(p, x, y, s, w, f):
    """w: 0 folded, 1 spread; f: up (1) or down (-1)"""
    F = Y < FLOOR; A = (x + s * 9, y + 13); E = (x + s * (17 + 9 * w), y - 5 - 5 * w * f); T = [(x + s * (21 + 33 * w), y + 3 - 14 * w * f), (x + s * (22 + 24 * w), y + 17 - 6 * w * f), (x + s * (19 + 12 * w), y + 27 - w * 2)]
    m = poly([A, E, *T]) & F
    for a, b in ((T[0], T[1]), (T[1], T[2])): m &= ~ell((a[0] + b[0]) / 2 + s * 2, (a[1] + b[1]) / 2, 5 + 2 * w, 4 + w)
    p.v[grow(m) & F] = DK; p.v[m] = DK; p.v[m & CH] = MD
    for t in T: b = seg(*E, *t, 1.7) & F; p.v[b] = MD
    b = (seg(*A, *E, 3.4) | seg(*E, *T[0], 2.2)) & F; p.v[grow(b) & F & ~m] = DK; p.v[b] = MD; p.v[seg(E[0], E[1], E[0] + s, E[1] - 5, 2.4)] = LT
def face(p, x, y, q, t):
    e, j, lk, r = q['eye'], q['jaw'], q['look'], q['rage']; F = Y < FLOOR; stone = q['stone'] > .5
    for s in (-1, 1): wing(p, x, y, s, q['wing'], q['flap'])
    m = (ell(x, y + 24, 16, 14) | ell(x - 11, y + 19, 7, 7) | ell(x + 11, y + 19, 7, 7)) & F; p.solid(m, MD, QT); p.v[m & (np.abs(X - x) < 7) & (Y > y + 15) & ((Y.astype(int) % 4) == 0)] = LT                    # chest
    for s in (-1, 1):                                                                       # he holds on to the wall
        a = seg(x + s * 14, y + 20, x + s * 18, min(FLOOR - 3, y + 34), 7) & F; p.solid(a, MD, QT)
        for i in range(3): c = ell(x + s * 18 + (i - 1) * 4, min(FLOOR - 1, y + 36), 1.9, 2.6) & F; p.v[grow(c) & F] = DK; p.v[c] = LT
    for s in (-1, 1):                                                                       # horns, and ears
        h = seg(x + s * 7, y - 7, x + s * 14, y - 12, 4.6) | seg(x + s * 14, y - 12, x + s * 15, y - 19, 2.8); p.v[grow(h)] = DK; p.v[h] = LT; p.v[h & (Y.astype(int) % 3 == 0)] = MD
        h = poly([(x + s * 10, y - 4), (x + s * 23, y - 8 + r), (x + s * 13, y + 4)]); p.solid(h, MD); p.v[ell(x + s * 14.5, y - 2.4, 2.4, 1.4)] = DK
    m = ell(x, y - 1, 13, 9) | ell(x, y + 6, 11, 6); p.solid(m, MD, QT & (X > x + 5) if not stone else CH & (X > x)); p.v[m & (Y < y - 6) & (np.abs(X - x) < 6) & CH] = LT
    k = ell(x, y + 10 + j * .5, 8 + j * .15, 1 + j * .72); p.solid(ell(x, y + 11 + j * 1.05, 8.5, 3) & F, MD); p.v[k & F] = DK                                       # a mouth made for rain
    if j > 1.5:
        p.v[ell(x, y + 11 + j * .8, 4.6, j * .34) & F] = HOT
        for i in (-5, 5): p.v[seg(x + i, y + 9.4, x + i * .9, y + 12.6, 1.8) & F] = LT
        for i in (-3, 3): p.v[seg(x + i, y + 10.4 + j * 1.0, x + i, y + 8 + j * 1.0, 1.7) & F] = LT
    else:
        for i in (-6, 6): p.v[seg(x + i, y + 10, x + i, y + 6.5, 2) & F] = LT                # tusks
    n = ell(x, y + 4, 7, 4.2); p.solid(n, LT, CH & (Y > y + 5)); p.v[ell(x - 2.8, y + 4.6, 1.3, 1.3)] = DK; p.v[ell(x + 2.8, y + 4.6, 1.3, 1.3)] = DK                                                 # snout
    for s in (-1, 1):
        k = ell(x + s * 6.6, y - 2, 4.2, 2.6); p.v[k] = DK
        if e > .2: p.v[ell(x + s * 6.6 + lk * .7, y - 1.8, 2.3, 2 * e)] = HOT; p.v[ell(x + s * 6.6 + lk * .7, y - 1.8, .8, .8)] = LT
        b = seg(x + s * 1.5, y - 3.6 + r * 1.2, x + s * 12, y - 6 - r * .8, 3); p.v[b] = LT
    if e > .5 and not stone: p.hit(x - 13, y - 8, x + 13, y + 14 + j * .5)
IDLE = dict(x=64., y=25., look=0., eye=1., jaw=0., rage=0., wing=.35, flap=0., stone=0., fly=0.)
def flyer(p, x, y, s, t):
    """on the wing, from the side"""
    f = math.sin(t * PI2 / 8); F = Y < FLOOR
    for d in (3, -2):
        E = (x - s * (3 - d), y - 9 - 5 * f); T = [(x - s * (24 - d), y - 12 - 11 * f), (x - s * (24 - d), y - 1 - 5 * f), (x - s * (14 - d), y + 1)]; m = poly([(x + s * (6 + d), y), E, *T]) & F; p.v[grow(m) & F] = DK; p.v[m & CH] = MD
        for a in T: p.v[seg(*E, *a, 1.8) & F] = MD
        p.v[(seg(x + s * (6 + d), y, *E, 3) | seg(*E, *T[0], 2.2)) & F] = MD
    m = (ell(x, y, 14, 5) | seg(x - s * 10, y, x - s * 27, y - 3, 3)) & F; p.solid(m, MD, QT); h = ell(x + s * 15, y - 1, 7.5, 5.4) | ell(x + s * 21, y + 1, 4, 3.2); p.solid(h & F, MD, None); p.v[ell(x + s * 21.5, y, 3, 1.8) & F] = LT
    p.v[ell(x + s * 16, y - 2, 1.9, 1.5)] = HOT; k = seg(x + s * 13, y - 5, x + s * 6, y - 10, 2.6); p.v[grow(k)] = DK; p.v[k] = LT
    for i in (0, 5): k = seg(x + s * (2 + i), y + 4, x + s * (7 + i), y + 6.5, 2); p.v[k & F] = LT
    a, b = sorted((x - s * 8, x + s * 23)); 6 < x < 122 and p.hurt(max(3, a), y - 5, min(124, b), y + 5); a, b = sorted((x - s * 12, x + s * 24)); p.hit(a, y - 8, b, y + 7) if 10 < x < 118 else None
def spout(p, t, q):
    """what he was made for: along the whole wall, and back.  Over its foot, or up on a ledge"""
    for t0, s in ((20, 1), (58, -1)):
        k = t - t0; x, y = q['x'], q['y'] + 13; gx = 64 - s * 52 + s * k * 3.5
        if -10 <= k < 0: warn(p, 64 - s * 52, t, 8)
        if not 0 <= k < 30: continue
        n = 40; r = np.linspace(0, 1, n)
        for i, u in enumerate(r):
            cx = x + (gx - x) * u; cy = y + (FLOOR - 1 - y) * (u ** 1.6); w = 2.2 + u * 1.6; m = ell(cx, cy, w + .8, w) & (Y < FLOOR) & (X > 3) & (X < 124); p.v[m] = LT
            if (i + t * 3) % 5 == 0: p.v[ell(cx, cy, 2.4, 1.2) & m] = MD
        for i in range(7): a = (i * 53 + t * 31) % 100 / 100; d = (i - 3) * 3.4; p.v[ell(gx + d, FLOOR - 2 - a * (11 - abs(d) * .6), 1.5, 1.2) & (X > 3) & (X < 124)] = LT
        k > 0 and p.hurt(gx - 6, 43, gx + 6, FLOOR)
        if k in (0, 14): p.fx = 11
def swoop(p, t):
    """low, along the wall: up on a ledge, or over him; and then head-high: down.  He can be struck as he goes by"""
    for t0, s, y in ((22, 1, 46), (56, -1, 31)):
        k = t - t0
        if -9 <= k < 0 and t % 4 < 2: a = 4 if s > 0 else 119; p.v[int(y) - 4:int(y) + 4, a:a + 5] = HOT
        if 0 <= k < 32: flyer(p, 64 + s * (-88 + 5.6 * k), y + 1.2 * math.sin(k * .7), s, t)
        if k in (0, 12): p.fx = 26
def gale(p, t):
    """he beats his wings: first toward one end of the wall, then toward the other; and there the ironwork is broken, and sharp"""
    for t0, s in ((16, 1), (54, -1)):
        k = t - t0; e = 124 if s > 0 else 3; h = 15 * min(1, max(0, (k + 12) / 6)) * (1 if k < 32 else max(0, (38 - k) / 6))
        if -12 <= k < 38 and h > 1:
            for i in range(4): b = seg(e - s * (1 + i * 4), FLOOR, e - s * (3 + i * 4), FLOOR - h + i % 2 * 4, 2.2) & (Y < FLOOR); p.v[grow(b) & (Y < FLOOR)] = DK; p.v[b] = HOT if k < 0 and t % 4 < 2 else LT; p.v[b & (Y < FLOOR - h + 5)] = HOT
            if k >= 0: a, b = sorted((e, e - s * 13)); p.hurt(a, 40, b, FLOOR)
        if 0 <= k < 32:
            p.pull = 122 if s > 0 else 6
            for i in range(9): y = 4 + (i * 17) % 46; x = (i * 41 + t * 9 * s) % 150 - 14; m = rect(x, y, x + 12 + i % 3 * 5, y + 1) & (X > 3) & (X < 124); p.v[m] = LT if i % 2 else MD
            if k % 10 == 0: p.fx = 26
def bolt(v, x, t):
    a = x; y = 0
    for i in range(7): b = x + (0 if i == 6 else ((i * 7 + t * 5 + x) % 13 - 6)); m = seg(a, y, b, y + 7.5, 3.4) & (Y < FLOOR); v[grow(m) & (Y < FLOOR)] = HOT; v[m] = LT; a = b; y += 7.5
def storm(p, t):
    """lightning; and then it runs along the wet stones, both ways.  Over it"""
    for i in range(16): x = (i * 37 + t * 5) % 120 + 4; y = (i * 23 + t * 9) % 46; p.v[seg(x, y, x - 1.5, y + 3, 1.2)] = MD
    for i, (t0, x) in enumerate(((20, 28), (46, 100), (72, 64))):
        k = t - t0
        if -12 <= k < 0: warn(p, x, t, 7)
        if 0 <= k < 5:
            if k < 2: m = (p.v == DK) & (Y < 40) & CH; p.v[m] = MD
            bolt(p.v, x, t); p.hurt(x - 5, 4, x + 5, FLOOR)
        if k == 0: p.fx = 9; p.shake = 1
        if 3 <= k < 30:
            for s in (-1, 1):
                a = x + s * (k - 1) * 3.4
                if 6 < a < 121: m = np.zeros((H, W), bool); [m.__ior__(seg(a + d, FLOOR - 1, a + d + (1.5, -2, 1)[n], FLOOR - 5 - (t + n) % 3 * 1.6, 2)) for n, d in enumerate((-3, 0, 3))]; m &= Y < FLOOR; p.v[grow(m) & (Y < FLOOR)] = HOT; p.v[m] = LT; p.hurt(a - 3, 46, a + 3, FLOOR)
CLIPS = dict(
    awake=(72, [(0, dict(IDLE, y=27, eye=0, stone=1, wing=0)), (22, dict(eye=0, stone=1)), (28, dict(eye=1, stone=1)), (36, dict(look=-3)), (43, dict(look=3, stone=0)), (50, dict(look=0, wing=.1, y=28)), (56, dict(wing=1, flap=1, y=22, jaw=6, rage=1)), (64, dict(wing=1, flap=-.4, jaw=7)), (71, dict(IDLE))]),
    idle=(72, [(0, IDLE), (14, dict(x=56, y=29, look=-2, wing=.5, flap=.4)), (28, dict(x=56, y=30, look=1, jaw=1.8, flap=-.3)), (36, dict(jaw=0, wing=.3)), (48, dict(x=72, y=29, look=2, flap=.4)), (60, dict(x=71, y=28, look=-1, wing=.5, flap=0)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(x=70, y=19, jaw=6, eye=.3, rage=-1, wing=1, flap=1)), (9, dict(x=59, y=21, jaw=4, eye=1, flap=-.6)), (15, dict(x=66, y=24, jaw=1.8, rage=1, wing=.6, flap=.3)), (23, dict(IDLE))]),
    dead=(120, [(0, dict(IDLE)), (5, dict(y=18, jaw=7, rage=-1, wing=1, flap=1)), (14, dict(y=20, flap=-.8)), (23, dict(y=16, flap=1, x=69)), (32, dict(y=21, flap=-.8, x=60)), (42, dict(y=24, wing=.4, flap=0, x=64, jaw=5, stone=0)), (52, dict(jaw=3, eye=.5, wing=.2, stone=1)), (60, dict(eye=0, jaw=3, stone=1, wing=.2)), (119, dict(eye=0, stone=1))]),
    spout=(96, [(0, dict(IDLE)), (8, dict(y=20, rage=1, jaw=0, look=-3)), (17, dict(y=24, x=60, jaw=5)), (50, dict(y=24, x=68, jaw=5, look=3)), (55, dict(jaw=2, y=22)), (58, dict(jaw=5, y=24)), (88, dict(x=60, jaw=5, look=-3)), (95, dict(IDLE))]),
    swoop=(120, [(0, dict(IDLE)), (6, dict(wing=1, flap=-1, y=31)), (12, dict(flap=1, y=14, wing=1)), (18, dict(y=-48, flap=-.6)), (90, dict(y=-48, flap=1)), (106, dict(y=27, wing=1, flap=1, jaw=0)), (112, dict(wing=.5, flap=0)), (119, dict(IDLE))]),
    gale=(96, [(0, dict(IDLE)), (10, dict(wing=1, flap=1, rage=1, y=24))] + [(16 + 5 * i, dict(flap=(-1, 1)[i % 2], y=(28, 24)[i % 2], look=-3 if i < 7 else 3)) for i in range(15)] + [(95, dict(IDLE))]),
    storm=(96, [(0, dict(IDLE)), (10, dict(y=20, jaw=6, wing=1, flap=.8, rage=1)), (24, dict(jaw=1, wing=.5, flap=0, y=26)), (38, dict(y=21, jaw=6, wing=1, flap=.8)), (50, dict(jaw=1, wing=.5, flap=0, y=27)), (64, dict(y=21, jaw=6, wing=1, flap=.8)), (76, dict(jaw=1, wing=.5, flap=0, y=27)), (95, dict(IDLE))]),
    stone=(120, [(0, dict(IDLE)), (6, dict(y=31, wing=.8, flap=-1)), (13, dict(y=-46, flap=1, stone=0)), (14, dict(x=64)), (15, dict(x=32, stone=1, wing=0, eye=0)), (27, dict(y=-46, x=32)), (31, dict(y=28)), (40, dict(y=28, stone=1, eye=0)), (41, dict(stone=0, eye=1, jaw=1.8)), (56, dict(y=28, x=32, jaw=0, wing=.6, flap=-1)), (63, dict(y=-46, flap=1, stone=0, x=32)), (64, dict(x=32)), (65, dict(x=96, stone=1, wing=0, eye=0)), (77, dict(y=-46, x=96)), (81, dict(y=28)), (90, dict(y=28, stone=1, eye=0)), (91, dict(stone=0, eye=1, jaw=1.8)), (104, dict(y=28, x=96, wing=.4)), (112, dict(y=22, wing=1, flap=1)), (119, dict(IDLE))]))
FX = dict(awake={28: 12, 43: 12, 56: 24}, hurt={0: 4}, dead={1: 6, 14: 24, 52: 12, 72: 12, 84: 9, 92: 9}, spout={8: 24}, swoop={10: 26, 96: 26}, storm={8: 24}, stone={9: 26, 41: 12, 60: 26, 91: 12}); SHAKE = dict(dead=((84, 90), (94, 98)), stone=((31, 36), (81, 86)))
def clip(c):
    n, keys = CLIPS[c]; assert n % 24 == 0, c; o = []
    for t, q in enumerate(play(keys, n)):
        q = {**IDLE, **q}; p = Pic(); b = PI2 * t / 24; x, y = q['x'], q['y'] + (.9 * math.cos(b) if q['stone'] < .5 else 0)
        for i in range(3): a = int(t / 24 * 128 + i * 43) % 128; p.v[8 + i * 9, [z % 128 for z in range(a, a + 16 + i * 5) if 4 <= z % 128 < 124]] = MD       # clouds go by
        if c == 'storm' : storm(p, t)
        if y > -40: face(p, x, y, q, t)
        D.planks(p.v)
        if c == 'storm': p.harm = []; storm(p, t)
        if c == 'spout': spout(p, t, q)
        if c == 'swoop': swoop(p, t)
        if c == 'gale': gale(p, t)
        if c == 'stone':
            for t0, a in ((27, 32), (77, 96)):
                if t0 - 12 <= t < t0 + 1: warn(p, a, t, 16)
                if t0 <= t < t0 + 6: p.hurt(a - 15, max(0, y - 8), a + 15, FLOOR)
                if t == t0 + 4: p.fx = 9
                k = t - t0 - 4
                if 0 <= k < 8:
                    for i in range(8): p.v[ell(a + (i - 3.5) * (4 + k), FLOOR - 1 - (5 - abs(i - 3.5)) * math.sin(k / 8 * math.pi) * 1.4, 1.6, 1.2) & (Y < FLOOR) & (X > 3) & (X < 124)] = LT
        if c == 'dead':
            p.weak = None; p.harm = []; cr = min(1, max(0, (t - 56) / 26))
            if t < 84:                                                                      # he cracks
                for i in range(8): a = i * 2.4; r = 26 * cr; m = seg(x + 3 * math.cos(a), y + 6 + 3 * math.sin(a), x + r * math.cos(a), y + 8 + r * .8 * math.sin(a), 1.6) if cr else None; m is not None and p.v.__setitem__(m & (p.v != DK) & (Y < FLOOR), DK)
            else:                                                                           # and he goes to pieces, over the wall
                a = p.v.copy(); k = t - 84; p.v[:] = HALL; g = np.random.RandomState(5)
                for by in range(0, 52, 6):
                    for bx in range(4, 124, 8):
                        z = a[by:by + 6, bx:bx + 8]; w = z.shape
                        if abs(bx + 4 - x) > 30 or by < y - 20 or (z == DK).mean() > .7: continue
                        nx, ny = int(bx + (bx + 4 - x) * k * .03), int(by + k * (g.rand() - .2) * 1.2 + k * k * .11)
                        if 4 <= nx < 120 and ny + w[0] < FLOOR: p.v[ny:ny + w[0], nx:nx + 8] = z
                D.planks(p.v); t > 104 and p.v.__setitem__(((X * 7 + Y * 13) % 16 < (t - 104) * 1.2) & (Y != FLOOR), DK)
        if c == 'awake' and t < 64: p.weak = None
        if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
        p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(p.shake or any(a <= t < b_ for a, b_ in SHAKE.get(c, ()))); o.append(p)
    return o
def build():
    from multiprocessing import Pool
    with Pool(5) as p: return dict(zip(CLIPS, p.map(clip, CLIPS, 1)))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('gargoyle', build())
