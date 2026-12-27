"""The Lord, guardian of the Throne and the last of them: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/lord.py -> build/lord.npz, .png
He has been dead so long that nothing is left of him but what he wore, and that he looks.  Between collar and crown there is one great eye, the one on all his banners.  Each point of the crown is a candle.
GRIM: a blow does half as much to him as to the others, and once he is half beaten he never rests, and each of his counts double.
The banners behind him move in 24 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O, drowned as D
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 176; GRIM = 1; LEDGES = [(2, 9, 8), (24, 9, 30)]; PI2 = 2 * math.pi
def poly(pts):
    m = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if b != d: m ^= ((Y >= b) != (Y >= d)) & (X < (c - a) * (Y - b) / (d - b) + a)
    return m
def hall(t):
    v = np.full((H, W), DK, np.uint8)
    for x in (9, 41, 86, 118): k = rect(x - 4, 0, x + 5, FLOOR); v[k & ((X == x - 4) | (X == x + 4))] = MD; v[k & (X > x) & CH] = MD; v[rect(x - 6, 47, x + 7, FLOOR)] = MD; v[rect(x - 6, 0, x + 7, 3)] = MD
    for i, x in enumerate((25, 102)):
        o = 1.4 * np.sin(t * PI2 / 24 + i * 2 + Y * .12) * np.clip(Y / 30, 0, 1); q = (np.abs(X - x - o) < 8) & (Y < 33 - np.abs(X - x - o)); v[q & CH] = HOT; v[q & (np.abs(X - x - o) > 7)] = MD; k = np.hypot(X - x - o, (Y - 13) * 1.4); v[q & (np.abs(k - 5) < .8)] = MD
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    return v
HALLS = [hall(t) for t in range(24)]
class Pic(O.Pic):
    def __init__(s, t=0): s.v = HALLS[t % 24].copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0; s.water = 0; s.pull = 0
def flame(v, x, y, t, r=1.):
    f = (0, 1, 0, -1)[int(t) // 2 % 4] * .6; m = ell(x, y - 2 * r, 1.9 * r, 3 * r) | seg(x, y - 3 * r, x + f, y - 6 * r, 1.5 * r); m &= (Y < FLOOR); v[m] = HOT; v[ell(x, y - 1.2 * r, .9 * r, 1.4 * r) & (Y < FLOOR)] = LT
def crown(p, x, y, tilt, lit, t, r=1.):
    """five candles in a ring of gold; y is where it rests"""
    c, s = math.cos(tilt), math.sin(tilt); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c); m = poly([q(-15 * r, -1), q(-17 * r, -10 * r), q(-9 * r, -5 * r), q(-8 * r, -12 * r), q(-3 * r, -6 * r), q(0, -14 * r), q(3 * r, -6 * r), q(8 * r, -12 * r), q(9 * r, -5 * r), q(17 * r, -10 * r), q(15 * r, -1)]) & (Y < FLOOR)
    p.solid(m, LT, CH & (X > x + 6)); b = seg(*q(-14 * r, -1), *q(14 * r, -1), 3.6 * r) & (Y < FLOOR); p.v[b] = MD
    for a in (-10, -5, 0, 5, 10): k = ell(*q(a * r, -1), 1.2, 1.1) & (Y < FLOOR); p.v[k] = HOT
    for i, (a, b) in enumerate(((-17, -10), (-8, -12), (0, -14), (8, -12), (17, -10))):
        if i < lit: fx, fy = q(a * r, b * r); flame(p.v, fx, fy, t + i * 3)
def robe(p, x, y, fall=0.):
    F = Y < FLOOR; w = 1 + fall * .5
    m = poly([(x - 10, y + 9), (x + 10, y + 9), (x + 27 * w, y + 24), (x + 33 * w, 60), (x - 33 * w, 60), (x - 27 * w, y + 24)]) & F; p.solid(m, MD, CH & (((X - x) * .5 + Y * .06).astype(int) % 4 == 0)); p.v[m & (np.abs(X - x) < 6 + (Y - y) * .06) & CH] = HOT; k = m & (np.abs(np.abs(X - x) - 7 - (Y - y) * .06) < 1.6); p.v[k] = LT; p.v[k & ((Y.astype(int) % 5) == 2)] = DK      # red, edged with ermine
    for s in (-1, 1):                                                                       # the collar
        m = poly([(x + s * 5, y + 13), (x + s * 14, y + 8), (x + s * 25, y - 12), (x + s * 27, y + 6), (x + s * 20, y + 18)]) & F; p.solid(m, LT, CH & ((X - x) * s > 21)); p.v[m & (X.astype(int) % 5 == 1) & (Y.astype(int) % 5 == 2)] = DK
def face(p, x, y, q, t):
    e, lk = q['eye'], q['look']; robe(p, x, y); p.v[ell(x, y, 16.5, 11.5) & (Y < FLOOR)] = DK
    if e > .12:
        m = poly([(x - 15, y)] + [(x - 15 + i * 3, y - 9 * e * math.sin(i / 10 * math.pi)) for i in range(1, 10)] + [(x + 15, y)] + [(x + 15 - i * 3, y + 7.5 * e * math.sin(i / 10 * math.pi)) for i in range(1, 10)]); p.v[m] = LT; ix, iy = x + lk * 2, y - .5 + q['down'] * 2
        p.v[m & ell(ix, iy, 6.4, 6)] = HOT; p.v[m & ell(ix, iy, 2.4 + q['wide'], 4.6)] = DK; p.v[m & ell(ix + 2.4, iy - 2.2, 1.2, 1.1)] = LT; r = m & (np.abs(X - ix) > 9) & (((X + Y * 2).astype(int) % 5) == 0); p.v[r] = HOT
        l = grow(grow(m)) & ~m & (Y < y); p.v[l] = MD
    else: p.v[seg(x - 14, y, x, y + 3, 2) | seg(x, y + 3, x + 14, y, 2)] = MD; [p.v.__setitem__(seg(x + i, y + 2.6 - abs(i) * .18, x + i * 1.15, y + 6 - abs(i) * .18, 1.4), MD) for i in (-9, -4, 1, 6, 10)]
    crown(p, x + q['hat'], y - 11.5, q['hat'] * .03, q['lit'], t)
    if e > .5: p.hit(x - 15, y - 9, x + 15, y + 12)
def hand(p, x, y, s, g, t):
    """long and white, with too many rings: g 0 hangs down, 1 a fist, 2 flat"""
    F = Y < FLOOR; m = ell(x, y - 6, 6, 4) & F; p.solid(m, MD, CH); p.v[m & (Y > y - 4)] = LT; p.solid(ell(x, y, 4.6, 3.8) & F, LT, CH & ((X - x) * s > 1))
    if g == 1:
        for i in range(4): k = ell(x - 4.5 + i * 3, y + 3, 1.7, 2.4) & F; p.v[grow(k) & F] = DK; p.v[k] = LT
        return
    for i in range(4): a = (i - 1.5) * (3.4 if g == 2 else 2.4); k = seg(x + (i - 1.5) * 2.2, y + 2, x + a * 1.3, y + (7.5 if g == 2 else 10) - abs(i - 1.5), 2.2) & F; p.v[grow(k) & F] = DK; p.v[k] = LT; p.v[ell(x + a, y + 4.2, 1.1, .8) & F] = HOT
IDLE = dict(x=64., y=26., eye=1., look=0., down=0., wide=0., hat=0., lit=5., lx=26., ly=36., rx=102., ry=36., lg=0., rg=0.)
def gaze(p, t, q):
    """he looks, and what he looks at burns: here, there, and then straight before him"""
    for t0, a, b in ((16, 4, 60), (42, 68, 124), (68, 38, 90)):
        k = t - t0
        if -11 <= k < 0 and t % 4 < 2: p.v[FLOOR - 1:FLOOR + 1, a:b] = HOT
        if not 0 <= k < 17: continue
        x, y = q['x'] + q['look'] * 2, q['y']; g = min(1, (k + 1) / 3) * min(1, (17 - k) / 3); c = (a + b) / 2; m = poly([(x - 3, y), (x + 3, y), (c + (b - c) * g, FLOOR), (c + (a - c) * g, FLOOR)]) & (Y < FLOOR) & (Y > y); d = m & (p.v != DK); p.v[m & ((X + Y + t).astype(int) % 2 == 0)] = LT; p.v[m & ((X * 3 + Y * 5 + t * 7).astype(int) % 23 == 0)] = HOT; p.v[FLOOR - 1, max(4, int(c + (a - c) * g)):int(c + (b - c) * g)] = HOT
        if 2 <= k < 15:
            for u, w in ((.45, .68), (.68, .86), (.86, 1.)): l, r = [x + (z - x) * (u + w) / 2 for z in (a, b)]; p.hurt(l + 2, y + (FLOOR - y) * u, r - 2, y + (FLOOR - y) * w)
        if k == 0: p.fx = 20
def sword(p, t):
    """from behind the pillars, as long as the hall: low, high, low, high"""
    for t0, s, y in ((14, 1, 46), (34, -1, 32), (54, 1, 46), (72, -1, 32)):
        k = t - t0; e = 0 if s > 0 else 127
        if -9 <= k < 0 and t % 4 < 2: a = 4 if s > 0 else 119; p.v[y - 3:y + 4, a:a + 5] = HOT
        if not 0 <= k < 16: continue
        r = 104 * sm((k + 1) / 4) * (1 - sm((k - 9) / 6)); tip = e + s * r; m = seg(e, y, tip - s * 8, y, 5.4) | poly([(tip - s * 9, y - 2.6), (tip, y), (tip - s * 9, y + 2.8)]); m &= (X > 3) & (X < 124); p.v[grow(m) & (X > 3) & (X < 124)] = DK; p.v[m] = LT; p.v[m & (Y > y) & CH] = MD; g = rect(min(e + s * (r - 96), e + s * (r - 92)), y - 8, max(e + s * (r - 96), e + s * (r - 92)) + 1, y + 9) & (X > 3) & (X < 124) & (Y < FLOOR); p.v[g] = HOT
        a, b = sorted((e, tip)); k < 10 and r > 12 and p.hurt(max(4, a), y - 3, min(124, b), y + 4)
        if k == 0: p.fx = 16
def bell(p, t):
    """the bell is yours, but it was his first.  To the wall, and down"""
    k = t - 14
    if not -12 <= k < 98: return
    A = 1.08; g = A * math.cos(k * PI2 / 44) if k >= 0 else A; up = max(0, -k) * 3 + max(0, k - 86) * 5; x = 64 - 78 * math.sin(g); y = -36 + 78 * math.cos(g) - up; r = lambda a, b: (x + a * math.cos(g) + b * math.sin(g), y - a * math.sin(g) * -1 + b * math.cos(g)); r = lambda a, b: (x + a * math.cos(g) - b * math.sin(g) * 1, y + a * math.sin(g) + b * math.cos(g))
    c = seg(64 - 0, -36 - up, x, y - 12, 1.6) & (Y < FLOOR); p.v[c & (Y.astype(int) % 3 > 0)] = LT
    m = (poly([r(-5, -14), r(5, -14), r(8, -6), r(9, 1), r(14, 7), r(-14, 7), r(-9, 1), r(-8, -6)])) & (Y < FLOOR) & (X > 3) & (X < 124); p.v[grow(m) & (Y < FLOOR) & (X > 3) & (X < 124)] = DK; p.v[m] = LT; p.v[m & CH & ((X - x) * math.cos(g) > 2)] = MD; b = seg(*r(-9, 1), *r(9, 1), 2) & m; p.v[b] = HOT; z = ell(*r(3 * math.sin(k * .3), 9), 2.4, 2.2) & (Y < FLOOR); p.v[z] = MD
    k >= 0 and y > -4 and p.hurt(x - 11, y - 11, x + 11, y + 8)
    if k >= 0 and k % 22 == 11: p.fx = 9; p.shake = 1
def dark(p, t, q):
    """the candles go out, and there are only his hands"""
    for i, (t0, xs) in enumerate(((20, (24,)), (38, (96,)), (56, (60,)), (74, (30, 98)))):
        k = t - t0
        for x in xs:
            if -12 <= k < 0: warn(p, x, t, 9)
            if -5 <= k < 12: y = 44 if k >= 0 else 44 + k * 14; y -= max(0, k - 8) * 12; hand(p, x, y, 1 if x < 64 else -1, 2, t); -2 <= k < 7 and p.hurt(x - 8, max(0, y - 8), x + 8, min(FLOOR, y + 9))
        if k == 0: p.fx = 9; p.shake = 1
def points(p, t, q):
    """his crown's five flames, each to its place, and down"""
    for i, (x1, t0) in enumerate(((16, 26), (40, 50), (64, 34), (88, 58), (112, 42))):
        a, b = ((-17, -10), (-8, -12), (0, -14), (8, -12), (17, -10))[i]; k = t - t0
        if t < 8: continue
        u = sm((t - 8) / 14); x = 64 + a + (x1 - 64 - a) * u; y = 14 + b + (9 - 14 - b) * u
        if -12 <= k < 0: warn(p, x1, t, 6)
        if k < 0: flame(p.v, x, y + 1.5 * math.sin(t * .5 + i), t + i * 3, 1.5)
        elif k < 9: y = 9 + k * k * .55; flame(p.v, x1, min(y, 50), t, 1.8); p.hurt(x1 - 4, y - 9, x1 + 4, y + 2)
        elif k < 24: m = 1 - max(0, k - 18) / 6; [flame(p.v, x1 + d, FLOOR - 1, t + d, (1.5 - abs(d) * .06) * m) for d in (-6, -3, 0, 3, 6)]; k < 20 and p.hurt(x1 - 7, 43, x1 + 7, FLOOR)
        if k == 9: p.fx = 22
CLIPS = dict(
    awake=(96, [(0, dict(IDLE, eye=0, lit=0, y=30, ly=70, ry=70)), (22, dict(eye=0, y=30, lit=0)), (23, dict(lit=1)), (24, dict(lit=1.01)), (56, dict(lit=5, eye=0, y=29, ly=70, ry=70)), (64, dict(eye=.4)), (72, dict(eye=1, y=24, look=-3, ly=38, ry=38)), (80, dict(look=3, wide=0)), (86, dict(look=0, wide=2)), (95, dict(IDLE))]),
    idle=(72, [(0, IDLE), (14, dict(x=57, y=30, look=-2, hat=1)), (22, dict(eye=1)), (24, dict(eye=.2)), (27, dict(eye=1)), (34, dict(x=57, y=31, look=2)), (48, dict(x=71, y=31, look=2, hat=-1)), (58, dict(x=71, y=30, look=-2)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(x=69, y=20, eye=.3, hat=6, wide=2, ly=22, ry=22)), (9, dict(x=60, y=22, eye=.6, hat=-5)), (15, dict(x=66, y=25, eye=1, hat=2)), (23, dict(IDLE))]),
    dead=(144, [(0, dict(IDLE)), (5, dict(y=19, eye=1, wide=3, hat=5, ly=20, ry=20)), (16, dict(y=23, hat=-3, lit=5, look=-3)), (28, dict(look=3, lit=4)), (40, dict(look=-2, lit=3)), (52, dict(look=0, lit=2, ly=40, ry=40)), (64, dict(lit=1, eye=.7, down=1, y=26)), (76, dict(lit=0, eye=.35)), (86, dict(eye=0, ly=74, ry=74)), (143, dict(eye=0))]),
    gaze=(96, [(0, dict(IDLE)), (5, dict(eye=.3, y=24)), (11, dict(eye=1, look=-3, wide=-1, down=1)), (34, dict(look=-3)), (40, dict(look=3)), (60, dict(look=3)), (65, dict(look=0, down=2)), (86, dict(look=0, down=2, wide=-1)), (95, dict(IDLE))]),
    sword=(96, [(0, dict(IDLE)), (8, dict(lx=8, ly=40, rx=118, ry=30, lg=1, rg=1, look=-3)), (24, dict(look=3, y=28)), (44, dict(look=-3)), (62, dict(look=3, y=29)), (86, dict(lx=10, rx=116, look=0)), (95, dict(IDLE))]),
    bell=(120, [(0, dict(IDLE)), (8, dict(ly=10, ry=10, lx=34, rx=94, y=28, wide=1)), (14, dict(look=-3))] + [(14 + 22 * i, dict(look=(-3, 3)[i % 2])) for i in range(1, 5)] + [(108, dict(ly=12, ry=12, look=0)), (119, dict(IDLE))]),
    dark=(96, [(0, dict(IDLE)), (8, dict(ly=-20, ry=-20, lit=5, y=28)), (9, dict(lit=0)), (20, dict(look=-3)), (38, dict(look=3)), (56, dict(look=0, down=1)), (74, dict(look=0, wide=2)), (86, dict(lit=0, ly=-20, ry=-20, down=0)), (87, dict(lit=5)), (95, dict(IDLE))]),
    points=(96, [(0, dict(IDLE)), (6, dict(ly=18, ry=18, lg=2, rg=2, y=26)), (7, dict(lit=5)), (8, dict(lit=0)), (26, dict(look=-3, y=29)), (34, dict(look=0)), (42, dict(look=3)), (50, dict(look=-1)), (58, dict(look=1)), (74, dict(ly=30, ry=30)), (84, dict(lit=0)), (85, dict(lit=5)), (95, dict(IDLE))]))
FX = dict(awake={23: 22, 31: 22, 39: 22, 47: 22, 56: 22, 70: 20}, hurt={0: 4}, dead={1: 6, 28: 26, 40: 26, 52: 26, 64: 26, 76: 26, 90: 26, 104: 15, 112: 9, 120: 15}, bell={4: 17}, dark={8: 26, 87: 22}, points={7: 22}, gaze={6: 12}); SHAKE = dict(dead=((112, 116),))
def clip(c):
    n, keys = CLIPS[c]; assert n % 24 == 0, c; o = []
    for t, q in enumerate(play(keys, n)):
        q = {**IDLE, **q}; p = Pic(t); b = PI2 * t / 24; x, y = q['x'], q['y'] + .8 * math.cos(b); q['lit'] = int(q['lit'] + .02); lk = q
        if c == 'dead' and t >= 92:                                                         # there was never anybody in it
            k = t - 92; u = sm(k / 22); m0 = p.v.copy(); robe(p, x, y + 30 * u, u); yy = min(47, y - 11.5 + k * k * .12); xx = x + max(0, k - 20) * .9; crown(p, xx, yy + 3, min(1.5, max(0, k - 17) * .07), 0, t)
        else:
            face(p, x, y, q, t); hand(p, q['lx'], q['ly'] + 1.2 * math.sin(b), 1, 1 if q['lg'] == 1 else 2 if q['lg'] > 1 else 0, t); hand(p, q['rx'], q['ry'] - 1.2 * math.sin(b), -1, 1 if q['rg'] == 1 else 2 if q['rg'] > 1 else 0, t)
        if c == 'dark' and 9 <= t < 87:                                                     # all but the eye
            d = min(1, (t - 8) / 4, (88 - t) / 4); e = ell(x, y, 16.5, 11); m = ~e & (Y < FLOOR) & (((X * 7 + Y * 13) % 16) < d * 17); p.v[m] = DK
        D.planks(p.v)
        if c in ('gaze', 'points'): dict(gaze=gaze, points=points)[c](p, t, q)
        if c == 'sword': sword(p, t)
        if c == 'bell': bell(p, t)
        if c == 'dark': dark(p, t, q)
        if c == 'dead': p.weak = None; p.harm = []; t > 128 and p.v.__setitem__(((X * 7 + Y * 13) % 16 < (t - 128) * 1.2) & (Y != FLOOR), DK)
        if c == 'awake' and t < 88: p.weak = None
        if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
        p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(p.shake or any(a <= t < b_ for a, b_ in SHAKE.get(c, ()))); o.append(p)
    return o
def build():
    from multiprocessing import Pool
    with Pool(5) as p: return dict(zip(CLIPS, p.map(clip, CLIPS, 1)))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('lord', build())
