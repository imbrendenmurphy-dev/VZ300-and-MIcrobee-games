"""The Cook, guardian of the Kitchens: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/cook.py -> build/cook.npz, .png
He has cooked for the house for four hundred years, and tasted everything.  In one of his attacks the hall is the pot (p.water, as with the Drowned): first there is fire under it, then the lid comes down."""
import numpy as np, math, os
import organist as O, drowned as D
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 168; LEDGES = [(2, 9, 8), (24, 9, 30)]; PI2 = 2 * math.pi
def hall():
    v = np.full((H, W), DK, np.uint8); t = (Y > 24) & (Y < FLOOR) & ((Y % 8 < 1) | ((X + (Y // 8 % 2) * 5) % 10 < 1)) & (RND > .4) & CH; v[t] = MD; v[24] = MD
    v[4:6, 4:124] = MD
    for i, x in enumerate((11, 25, 103, 117)):
        v[6:10, x] = MD; k = ell(x, 13, 4.4, 3.4) & (Y > 11) if i % 2 else ell(x, 13, 3.4, 3); v[k] = MD; v[k & CH & (X < x)] = LT; i % 2 or v.__setitem__(seg(x, 10, x, 20, 1.2), MD)
    for x in (18, 110): k = seg(x, 6, x, 13, 1.2) | (np.abs(np.hypot(X - x + 2, Y - 14) - 2.6) < .9) & (Y > 13); v[k] = LT
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    return v
HALL = hall()
class Pic(O.Pic):
    def __init__(s): s.v = HALL.copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0; s.water = 0; s.pull = 0
def face(p, x, y, q, t):
    e, j, lk, pf = q['eye'], q['jaw'], q['look'], q['puff']; F = Y < FLOOR
    m = ell(x, y + 32, 33, 17) & F; p.solid(m, LT, CH & (np.abs(X - x) > 20)); a = m & (np.abs(X - x) < 15) & (Y > y + 22); p.v[a & CH] = MD                                                          # white coat, and an apron that was
    for i, (dx, dy) in enumerate(((-9, 27), (-3, 30), (7, 26), (11, 31))): p.v[ell(x + dx, y + dy, 2.4 - i % 2, 1.7) & m] = HOT
    p.solid(ell(x, y + 14, 15, 6.5) & F, LT, CH & (Y > y + 16))                                # chins
    h = seg(x, y - 11, x + q['hat'], y - 20, 24) & (Y < y - 9); p.solid(h, LT, (X.astype(int) % 6 == 0) & (Y > y - 22)); b = ell(x + q['hat'] * 1.3, y - 23, 17, 7.5) | ell(x - 12 + q['hat'], y - 21, 8, 6) | ell(x + 12 + q['hat'], y - 21, 8, 6); p.solid(b, LT, CH & (Y > y - 20) & (X > x + 6)); p.v[rect(x - 12, y - 11, x + 13, y - 9) & F] = MD
    m = ell(x, y + 1, 18.5 + pf, 12.5) | ell(x - 13 - pf, y + 6, 7 + pf, 6.5) | ell(x + 13 + pf, y + 6, 7 + pf, 6.5); m &= Y > y - 9; p.solid(m, LT, CH & ((X > x + 12) & (Y > y - 3)))
    for s in (-1, 1): p.v[ell(x + s * (14 + pf), y + 5, 3.4, 2.5) & CH] = HOT                   # cheeks
    for s in (-1, 1):                                                                       # little eyes, deep in
        k = ell(x + s * 7, y - 2.5, 4.4, 2.8); p.v[k] = DK
        if e > .2: p.v[ell(x + s * 7 + lk * .7, y - 2.3, 2.2, 2 * e)] = HOT; p.v[ell(x + s * 7 + lk * .7, y - 2.3, .8, .8 * e)] = LT
        else: p.v[seg(x + s * 4, y - 2, x + s * 10, y - 1.6, 1.4)] = LT
        p.v[seg(x + s * 2.5, y - 5 + q['rage'] * 1.6, x + s * 12, y - 6.5 - q['rage'], 2.3)] = MD
    p.solid(ell(x, y + 2.5, 4.4, 3.3), LT, CH & (X > x + 1)); p.v[ell(x, y + 3, 1.7, 1.2) & CH] = HOT
    k = ell(x, y + 9.5 + j * .5, 7 + j * .3, .8 + j * .62); p.v[grow(k)] = DK; p.v[k] = DK
    if j > 1.5: p.v[k & (Y < y + 9.8 - j * .1) & (X.astype(int) % 3 > 0)] = LT; p.v[ell(x + 1, y + 10 + j * .85, 4.4, j * .3)] = HOT
    for s in (-1, 1):                                                                       # a moustache somebody has waxed
        mu = seg(x + s, y + 6.3, x + s * 10, y + 8.2, 3.6) | seg(x + s * 10, y + 8.2, x + s * 16, y + 4.8 - q['rage'], 2.6) | seg(x + s * 16, y + 4.8 - q['rage'], x + s * 17, y + 1.6 - q['rage'], 1.8); p.v[grow(mu) & F] = DK; p.v[mu & F] = MD
    if e > .5 and q['away'] < .5: p.hit(x - 14, y - 8, x + 14, y + 14 + j * .5)
def hand(p, x, y, s, what, t):
    what = 2 if what > .6 else 0
    a = seg(x + s * 25, y + 24, x + s * 5, y + 3, 10) & (Y < FLOOR); p.solid(a, LT, CH & (Y > y + 10))
    if what == 2: h = seg(x, y, x - s * 3, y - 18, 2); p.v[grow(h)] = DK; p.v[h] = MD; k = ell(x - s * 5, y - 20, 7, 4.6); p.solid(k, LT, CH & (Y > y - 20))                                           # the ladle
    p.solid(ell(x, y, 6.6, 5.2) & (Y < FLOOR), LT, CH & (Y > y + 1.5))
    for i in range(4):
        f = ell(x - s * 4, y - 3.4 + i * 2.3, 3.6, 1.5) if what else seg(x + (i - 1.5) * 2.4, y - 2, x + (i - 1.5) * 4.4 - s, y - 7 + abs(i - 1.5) * 1.4, 2.9); p.v[grow(f) & (Y < FLOOR)] = DK; p.v[f & (Y < FLOOR)] = LT
IDLE = dict(x=64., y=25., look=0., eye=1., jaw=0., rage=0., puff=0., hat=0., lx=14., ly=72., rx=114., ry=72., lg=0., rg=0., away=0.)
def flames(v, x0, x1, base, h, t, up=1):
    """fire along a line, h dots high at most"""
    k = h * (.62 + .25 * np.sin(X * .55 + t * 1.9) + .18 * np.sin(X * .23 - t * 1.3)); d = (base - Y) * up; m = (X >= x0) & (X < x1) & (d >= 0) & (d < k) & (Y < FLOOR) & (Y >= 0); v[m] = HOT; v[m & (d < k * .45)] = LT; v[m & (d < k * .2) & CH] = HOT; return m
def chop(p, t):
    """the board is the floor, from one end to the other.  Keep behind it, or slip under"""
    for t0, s in ((12, 1), (54, -1)):
        for i in range(6):
            x = 20 + i * 17.6 if s > 0 else 108 - i * 17.6; k = t - t0 - i * 6
            if -8 <= k < 0 and t % 4 < 2: p.v[FLOOR - 1:FLOOR + 1, int(x) - 7:int(x) + 8] = HOT
            if not -4 <= k < 4: continue
            y = (52 if 0 <= k < 3 else 52 - 16 * (k - 2) if k > 2 else 52 + k * 13); m = rect(x - 7, y - 19, x + 8, y); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m & (Y < FLOOR)] = LT; p.v[m & CH & (Y > y - 4)] = MD; p.v[ell(x + 4, y - 16, 1.5, 1.2) & (Y < FLOOR)] = DK; h = seg(x - 3, y - 20, x - 3, y - 34, 3.4); p.v[grow(h) & (Y < FLOOR)] = DK; p.v[h & (Y < FLOOR)] = HOT; p.v[ell(x - 3, y - 30, 6, 4.4)] = LT
            if 0 <= k < 3: p.hurt(x - 6, 34, x + 7, FLOOR)
            if k == 0: p.fx = 10
            if k == 0 and i % 2: p.shake = 1
def flambe(p, t, q):
    """he takes a mouthful of spirits, and there is a candle.  Down on the floor, and lower than that"""
    for t0, s in ((20, -1), (58, 1)):
        k = t - t0; x, y = q['x'], q['y'] + 11
        if -8 <= k < 0: warn(p, 64 + s * 40, t, 18)
        if not 0 <= k < 24: continue
        r = min(1, (k + 1) / 5) * (1 if k < 19 else (24 - k) / 5) * 60; d = (X - x) * s; w = 3 + d * .16 + 1.6 * np.sin(X * .5 - t * 2 * s) + 1.2 * np.sin(X * .21 + Y * .5 + t); c = y + d * .02; m = (d > 5) & (d < r + 3 * np.sin(Y * .9 + t)) & (np.abs(Y - c) < w) & (X > 3) & (X < 124) & (Y < 44); p.v[grow(m) & (X > 3) & (X < 124) & (Y < FLOOR)] = DK; p.v[m] = HOT; p.v[m & (np.abs(Y - c) < w * .55)] = LT; p.v[m & (np.abs(Y - c) < w * .3) & CH] = HOT
        a, b = sorted((x + s * 10, x + s * r)); k > 1 and r > 14 and p.hurt(max(3, a), 27, min(124, b), 42)
        if k == 0: p.fx = 22
        if k == 9: p.fx = 22
def plates(p, t):
    """from the pile: low ones to jump, high ones to duck.  They come from both sides in turn"""
    for i, (t0, s, y) in enumerate(((10, 1, 47), (24, -1, 34), (38, 1, 47), (50, -1, 47), (62, 1, 34))):
        k = t - t0
        if -8 <= k < 0 and t % 4 < 2: p.v[y - 2:y + 3, 4:8] = HOT if s > 0 else p.v[y - 2:y + 3, 4:8]; s < 0 and p.v.__setitem__((slice(y - 2, y + 3), slice(120, 124)), HOT)
        if not 0 <= k < 32: continue
        x = -8 + 4.4 * k if s > 0 else 136 - 4.4 * k
        if not -8 < x < 136: continue
        b = 1.1 * math.sin(k * 1.4); m = ell(x, y + b * .4, 8.4, 2.9); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT; p.v[ell(x, y + b * .4 - .4, 4.6, 1.3)] = MD
        for n in (1, 2): p.v[int(y) - 1 + n, max(3, int(x - s * (11 + n * 3)) - 2):max(3, int(x - s * (11 + n * 3)) + 2)] = MD
        p.hurt(x - 7, y - 2, x + 8, y + 3)
        if k == 0: p.fx = 2
def fat(p, t):
    """hot fat on the floor, and a flame to it: the ends, the middle, and the ends again.  Up on a ledge is no better the first time"""
    for t0, zones in ((12, ((4, 42), (86, 124))), (40, ((36, 92),)), (66, ((4, 42), (86, 124)))):
        k = t - t0
        for x0, x1 in zones:
            if -10 <= k < 0: p.v[FLOOR - 1:FLOOR + 1, x0:x1] = np.where((np.arange(x0, x1) + t) % 4 < 2, HOT, LT)
            if 0 <= k < 20: h = 27 * min(1, (k + 1) / 4) * (1 if k < 15 else (20 - k) / 5); flames(p.v, x0, x1, FLOOR - 1, h, t); k < 17 and p.hurt(x0 + 2, 34 if k > 1 else 44, x1 - 2, FLOOR)
        if k == 0: p.fx = 9
def pot(p, t):
    """soup.  Swim: up from the fire, then down from the lid"""
    s = 52 - 42 * sm((t - 6) / 26) + 42 * sm((t - 100) / 16); p.water = 0 if s > 50 else int(round(s)); k = t - 40; L = 0
    if 28 <= t < 98: L = -14 + 14 * sm((t - 28) / 10) + 27 * sm((t - 76) / 8) - 42 * sm((t - 90) / 8)
    if p.water:
        D.sea(p.v, t, p.water)
        for i in range(6): a = i * 1.9 + t * .08; x = 14 + i * 20 + 4 * math.sin(a); y = p.water + 9 + (i * 13) % 26 + 2 * math.cos(a * 2); y < 47 and p.v.__setitem__(ell(x, y, 3.4, 2.1) if i % 3 else seg(x - 5, y - 1, x + 5, y + 1, 3), HOT if i % 3 == 0 else MD)
    if 28 <= k + 40 < 40 and t % 4 < 2: p.v[FLOOR - 2:FLOOR + 1, 4:124] = HOT
    if 0 <= k < 26:
        h = 15 * min(1, (k + 1) / 4) * (1 if k < 21 else (26 - k) / 5); flames(p.v, 4, 124, FLOOR - 1, h, t); k < 23 and p.hurt(4, 45, 124, FLOOR)
        if k in (0, 13): p.fx = 22
    if L > -13:
        m = (Y < L + 2.5 * np.sin((X - 4) / 120 * math.pi)) & (X > 3) & (X < 124); p.v[m] = LT; p.v[m & CH & (Y > L - 7)] = MD; p.v[m & (Y > L + 2.5 * np.sin((X - 4) / 120 * math.pi) - 1.6)] = DK; p.v[m & (Y < L - 9) & (np.abs(X - 64) > 9)] = np.where(CH, DK, MD)[m & (Y < L - 9) & (np.abs(X - 64) > 9)]
        if 66 <= t < 77 and t % 4 < 2: p.v[max(0, int(L)):max(1, int(L) + 3), 4:124] = HOT
        if L > 12: p.hurt(4, 0, 124, L - 1)
        if t == 82: p.fx = 21
def steam(p, x, y, t, t0):
    k = t - t0
    if 0 <= k < 14:
        for s in (-1, 1): m = np.zeros((H, W), bool); [m.__ior__(ell(x + s * (20 + k * 1.6 + i * 6), y - 2 - i * 3 - k * .6, 4 + k * .25, 2.6 + k * .2)) for i in range(3)]; p.v[m & (RND * 14 > k)] = LT
CLIPS = dict(
    awake=(72, [(0, dict(IDLE, y=84, eye=0)), (20, dict(y=84, eye=0)), (36, dict(y=30, eye=0, hat=3)), (44, dict(y=24, eye=0, hat=-2)), (50, dict(eye=1, look=-3, hat=0)), (57, dict(look=3)), (62, dict(look=0, rage=1, jaw=5, puff=1)), (71, dict(IDLE))]),
    idle=(72, [(0, IDLE), (16, dict(x=56, y=28, look=-2, hat=2)), (28, dict(x=55, y=29, look=1, jaw=1.6)), (36, dict(jaw=0)), (48, dict(x=72, y=28, look=2, hat=-2)), (60, dict(x=72, y=27, look=-1, puff=1)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(x=70, y=19, jaw=8, eye=.3, rage=-1, hat=-5, puff=2)), (9, dict(x=58, y=21, jaw=5, eye=1, hat=5)), (15, dict(x=66, y=24, jaw=2, rage=1.5, hat=-2, puff=1)), (23, dict(IDLE))]),
    dead=(120, [(0, dict(IDLE)), (5, dict(y=18, jaw=8, rage=-1, hat=-6)), (20, dict(x=70, y=22, ly=20, ry=20, lx=20, rx=108, puff=3, hat=5)), (40, dict(x=58, y=22, puff=6, jaw=0)), (56, dict(x=64, y=22, puff=9, rage=-1)), (62, dict(puff=0, jaw=9, eye=.4, y=27)), (74, dict(eye=0, jaw=4, y=34, ly=40, ry=40)), (98, dict(y=84, ly=72, ry=72)), (119, dict(y=84))]),
    chop=(96, [(0, dict(IDLE)), (10, dict(y=20, look=-3, rage=1, x=66)), (16, dict(look=-3, y=23)), (46, dict(look=3)), (52, dict(look=3, x=60)), (88, dict(look=-3)), (95, dict(IDLE))]),
    flambe=(96, [(0, dict(IDLE)), (8, dict(puff=3, y=21)), (16, dict(puff=6, y=20, look=-2, rage=1)), (20, dict(puff=1, jaw=5, y=23, look=-2, x=70)), (42, dict(puff=0, jaw=5, y=23)), (46, dict(jaw=0, puff=3, y=21, look=2, x=64)), (54, dict(puff=6, y=20)), (58, dict(puff=1, jaw=5, y=23, x=58)), (80, dict(puff=0, jaw=5, y=23)), (86, dict(jaw=0)), (95, dict(IDLE))]),
    plates=(96, [(0, dict(IDLE)), (6, dict(look=-3, jaw=1.8, y=27)), (20, dict(look=3)), (34, dict(look=-3)), (48, dict(look=3)), (60, dict(look=-3)), (80, dict(look=0, jaw=0)), (95, dict(IDLE))]),
    fat=(96, [(0, dict(IDLE)), (6, dict(ry=20, rx=108, rg=2, y=21)), (12, dict(ry=34, rx=102, y=24)), (22, dict(ry=72, rx=114)), (34, dict(ly=20, lx=20, lg=2, y=21, rage=1)), (40, dict(ly=34, lx=26, y=24)), (50, dict(ly=72, lx=14)), (60, dict(y=20, jaw=4)), (68, dict(y=25, jaw=0)), (88, dict(rage=0, y=26)), (95, dict(IDLE))]),
    pot=(120, [(0, dict(IDLE)), (6, dict(ry=22, rx=106, rg=2, y=20, jaw=2)), (26, dict(ry=30, y=27, jaw=0)), (36, dict(ry=72, look=-2, x=58, y=29)), (54, dict(look=2, x=70, y=30)), (68, dict(look=0, x=64, y=33, jaw=1.6)), (92, dict(y=34, jaw=0)), (106, dict(y=27, rage=1)), (119, dict(IDLE))]))
FX = dict(awake={22: 22, 34: 10, 62: 21}, hurt={0: 4}, dead={1: 6, 20: 26, 40: 26, 57: 9, 76: 20, 98: 21}, flambe={8: 26, 46: 26}, fat={4: 2, 32: 2}, pot={6: 11, 26: 17, 100: 11}); SHAKE = dict(awake=((36, 42),), dead=((57, 66), (90, 96)), pot=((82, 86),), fat=((12, 14), (40, 42), (66, 68)))
def clip(c):
    n, keys = CLIPS[c]; assert n % 24 == 0, c; o = []
    for t, q in enumerate(play(keys, n)):
        q = {**IDLE, **q}; p = Pic(); b = PI2 * t / 24; x, y = q['x'], q['y'] + .9 * math.cos(b); face(p, x, y, q, t); hand(p, q['lx'], q['ly'], -1, q['lg'], t); hand(p, q['rx'], q['ry'], 1, q['rg'], t); D.planks(p.v)
        f = dict(chop=chop, plates=plates, fat=fat, pot=pot).get(c)
        if f: f(p, t)
        if c == 'flambe': flambe(p, t, q)
        if c == 'pot': D.planks(p.v)
        if c == 'awake': steam(p, x, y, t, 58)
        if c == 'hurt': steam(p, x, y, t, 3)
        if c == 'dead':
            steam(p, x, y, t, 22); steam(p, x, y, t, 40); steam(p, x, y, t, 57); p.weak = None; p.harm = []; t > 104 and p.v.__setitem__(((X * 7 + Y * 13) % 16 < (t - 104) * 1.2) & (Y != FLOOR), DK)
            if 57 <= t < 76: p.v[ell(64 + (t - 57) * 2.4, 6 - (t - 57) * 1.6 + (t - 57) ** 2 * .17, 9, 5) & (Y < FLOOR)] = LT       # his hat
        if c == 'awake' and t < 66: p.weak = None
        if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
        p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(p.shake or any(a <= t < b_ for a, b_ in SHAKE.get(c, ()))); o.append(p)
    return o
def build():
    from multiprocessing import Pool
    with Pool(5) as p: return dict(zip(CLIPS, p.map(clip, CLIPS, 1)))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('cook', build())
