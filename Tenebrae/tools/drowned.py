"""The Drowned, guardian of the Cistern: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/drowned.py -> build/drowned.npz, .png
A bell-founder, who went down with his largest.  He has had time to grow.  He stands in the water, and in one of his attacks the water comes up to him: then she has to swim (p.water: the row it has reached; ov_fight.asm, flood).  When he breathes in, whoever stands there is drawn to him (p.pull).
The water moves in 24 pictures, and every clip is a multiple of 24 long and begins and ends with the water at SHALLOW."""
import numpy as np, math, os
import organist as O
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 176; LEDGES = [(2, 9, 8), (24, 9, 30)]; SHALLOW = 48; PI2 = 2 * math.pi
def hall():
    v = np.full((H, W), DK, np.uint8); br = ((Y % 7 < 1) | ((X + (Y // 7 % 2) * 7) % 14 < 1)) & (RND > .55); v[br] = MD
    for p in (4, 44, 84, 124):
        r = np.hypot(X - p - 20, np.maximum(0, 20 - Y) * 1.4); m = (r < 22) & (Y < 20) | (np.abs(X - p) > 3.5) & (Y >= 20) & (np.abs(X - p) < 21); v[m] = DK
        v[(np.abs(r - 21) < .9) & (Y < 20)] = MD; m = (np.abs(X - p) < 3.5) & (Y >= 18); v[m] = DK; v[m & (np.abs(X - p) > 2.4)] = MD; v[m & QT] = MD; v[rect(p - 5, 18, p + 6, 20)] = MD
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    return v
HALL = hall()
class Pic(O.Pic):
    def __init__(s): s.v = HALL.copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0; s.water = SHALLOW; s.pull = 0
def planks(v):
    for x0, y, x1 in LEDGES: v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = DK; v[y * 4, x0 * 4:x1 * 4] = LT; v[y * 4 + 1, x0 * 4:x1 * 4] = MD; v[y * 4 + 2, x0 * 4:x1 * 4:2] = MD
def sea(v, t, top):
    """everything below row top is under water: dimmer, and never still"""
    s = top + .9 * np.sin(PI2 * (X / 32 + t / 24)) + .5 * np.sin(PI2 * (X / 14 - t / 12)); m = (Y > s) & (Y < FLOOR) & (X > 3) & (X < 124); v[m & (v == LT) & CH] = MD; w = m & (v == DK) & (Y.astype(int) % 6 == 3) & (np.sin(PI2 * (X / 21 + Y / 13 + t / 24 * (1 - 2 * (Y.astype(int) // 6 % 2)))) > .72); v[w] = MD; e = (np.abs(Y - s) < .8) & (X > 3) & (X < 124) & (Y < FLOOR); v[e] = LT; v[(np.abs(Y - s - 1.5) < .6) & m & CH] = MD
def weed(p, x, y, n, sway, t, i, w=2.4):
    """a strand of it, n long, from x, y down"""
    m = np.zeros((H, W), bool); a = (x, y)
    for j in range(1, 6): b = (x + sway * j / 5 + 2.2 * math.sin(PI2 * t / 24 + i + j * .9) * j / 5, y + n * j / 5); m |= seg(*a, *b, w * (1 - j * .1)); a = b
    p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m & (Y < FLOOR)] = MD; p.v[m & (Y < FLOOR) & ((Y.astype(int) + i) % 5 == 0)] = LT
def face(p, x, y, q, t):
    e, j, lk = q['eye'], q['jaw'], q['look']
    m = ell(x, y + 29, 27, 14) & (Y < FLOOR); p.solid(m, MD, CH & (np.abs(X - x) > 12)); p.v[m & (np.abs(X - x) < 1)] = DK                                   # shoulders, a leather apron
    for i in range(3): p.v[ell(x + 4, y + 21 + i * 5, 1.3, 1) & (Y < FLOOR)] = LT
    for i in range(7): s = -1 if i % 2 else 1; weed(p, x + s * (11 + i * .9), y - 9 + i, 26 - i, s * 5, t, i, 3)                                                # what his hair has become
    p.solid(ell(x, y + 10 + j * .8, 11.5, 7.5) & (Y < FLOOR), LT, CH & (X > x + 3)); m = ell(x, y - 1, 16, 14); p.solid(m, LT, CH & ((X > x + 8) | (Y > y + 8) & (np.abs(X - x) > 8)))
    for i, (dx, dy, r) in enumerate(((-9, -10, 2.6), (-4, -12, 2), (-12, -5, 2), (11, 6, 2.2), (8, 9.5, 1.7), (3, -11.5, 1.5))): k = ell(x + dx, y + dy, r, r * .75); p.v[k] = DK; p.v[ell(x + dx, y + dy, r - 1, (r - 1) * .75)] = MD                    # barnacles
    k = ell(x + 6.5, y - 1.5, 5.2, 4.1); p.v[k] = DK                                         # a fish's eye, wide awake
    if e > .2: p.v[ell(x + 6.5, y - 1.5, 4.3, 3.3 * e)] = LT; p.v[ell(x + 6.5 + lk, y - 1.3, 2.6, 2.2 * e)] = HOT; p.v[ell(x + 6.5 + lk, y - 1.3, 1.1, 1 * e)] = DK
    else: p.v[seg(x + 2, y - .5, x + 11, y - .5, 1.6)] = LT
    p.v[ell(x - 6.5, y - 1.5, 4.8, 3.6)] = DK; b = math.sin(PI2 * t / 24)                      # and somebody else lives in the other
    if e > .2: m = seg(x - 6, y - 1, x - 9 - b, y + 2.5, 3) | seg(x - 9 - b, y + 2.5, x - 13 - 2 * b, y + 1.5 + b, 2.6); p.v[grow(m)] = DK; p.v[m] = MD; p.v[ell(x - 13.4 - 2 * b, y + 1.2 + b, 1.2, 1)] = HOT
    p.v[seg(x + 1, y - 7 + q['rage'] * 1.5, x + 12, y - 7.5 - q['rage'], 1.7)] = DK; p.v[ell(x - .5, y + 3.5, 3, 2) & CH] = MD; p.v[ell(x - 2, y + 4.4, 1, .8) | ell(x + 1.4, y + 4.4, 1, .8)] = DK
    k = ell(x, y + 9 + j * .55, 6.5 + j * .28, .9 + j * .72); p.v[grow(k)] = MD; p.v[k] = DK
    if j > 1.5: p.v[k & (Y < y + 9.8 - j * .16) & (X.astype(int) % 4 > 0)] = LT; p.v[ell(x, y + 10 + j * .85, 4, j * .3)] = HOT
    for i in range(5): weed(p, x - 8 + i * 4, y + 13 + j * 1.2, 9 + (i % 2) * 3, 0, t, i + 3, 2)                                                                # a beard of the same
    if e > .5 and q['away'] < .5: p.hit(x - 13, y - 9, x + 13, y + 13 + j)
def hand(p, x, y, s, grip=0.):
    """pale, and webbed; s: from which side it comes"""
    a = seg(x + s * 26, y + 26, x + s * 5, y + 3, 8) & (Y < FLOOR); p.solid(a, MD, CH & (Y > y + 12)); p.solid(ell(x, y, 6, 4.8) & (Y < FLOOR), LT, CH & (Y > y + 1))
    for i in range(4):
        f = ell(x - s * 4, y - 3.4 + i * 2.3, 3.2, 1.4) if grip > .5 else seg(x + (i - 1.5) * 2, y - 2, x + (i - 1.5) * 4.6 - s * 2, y - 9 + abs(i - 1.5) * 1.6, 2.1)
        p.v[grow(f) & (Y < FLOOR)] = DK; p.v[f & (Y < FLOOR)] = LT
IDLE = dict(x=64., y=22., look=0., eye=1., jaw=0., rage=0., lx=16., ly=70., rx=112., ry=70., lg=0., rg=0., away=0.)
def chain(p, ax, ay, bx, by):
    n = max(2, int(math.hypot(bx - ax, by - ay) / 4))
    for i in range(n): u = i / n; x, y = ax + (bx - ax) * u, ay + (by - ay) * u; k = ell(x, y, 1.9, 1.5) if i % 2 else ell(x, y, 1.1, 2); p.v[grow(k) & (Y < FLOOR)] = DK; p.v[k & (Y < FLOOR)] = LT if i % 2 else MD
def anchor(p, t):
    """down it comes, and then along the bottom: jump"""
    for t0, s in ((14, 1), (54, -1)):
        k = t - t0; xa = 20 if s > 0 else 108
        if -11 <= k < 4: warn(p, xa, t, 9)
        if not 0 <= k < 38: continue
        y = -18 + 66 * min(1, (k + 1) / 6) ** 2 if k < 34 else 48 - 18 * (k - 33); x = xa + s * max(0, min(24, k - 9)) * 3.6; chain(p, x - s * 16 * min(1, k / 9), -2, x, y - 15)
        m = seg(x, y - 13, x, y + 2, 3.2) | seg(x - 6, y - 10, x + 6, y - 10, 2.2) | (np.abs(np.hypot(X - x, (Y - y + 5) * 1.3) - 10) < 1.8) & (Y > y - 4); m |= seg(x - 10, y - 5, x - 6, y - 4, 2.6) | seg(x + 10, y - 5, x + 6, y - 4, 2.6); r = np.abs(np.hypot(X - x, (Y - y + 15) * 1.4) - 2.8) < 1; m = (m | r) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT; p.v[m & CH & (X > x)] = MD
        if 2 <= k < 34: p.hurt(x - 8, 40, x + 9, FLOOR) if k > 5 else p.hurt(x - 8, y - 12, x + 9, y + 5)
        if k in (5, 9, 17, 25): p.fx = {5: 9, 9: 17}.get(k, 17)
def wave(p, t):
    """he strikes the water.  Up on a ledge, or over it in time"""
    for t0, s in ((16, 1), (54, -1)):
        k = t - t0
        if -10 <= k < 2 and t % 4 < 2: p.v[FLOOR - 1:FLOOR + 1, 4:16 if s > 0 else 124] = HOT if s > 0 else p.v[FLOOR - 1:FLOOR + 1, 4:124]; s < 0 and p.v.__setitem__((slice(FLOOR - 1, FLOOR + 1), slice(112, 124)), HOT)
        if not 0 <= k < 38: continue
        x = -4 + 3.7 * k if s > 0 else 132 - 3.7 * k; d = (X - x) * s; h = 19 * min(1, (k + 3) / 8); m = (Y > FLOOR - h * np.exp(-np.where(d < 0, (d / 13) ** 2, (d / 4.5) ** 2))) & (Y < FLOOR) & (X > 3) & (X < 124); m |= (np.abs(np.hypot(X - x - s * 3, (Y - FLOOR + h - 3.5) * 1.3) - 4.4) < 1.3) & (d > -2) & (Y < FLOOR - h * .45); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = MD; p.v[m & ((X * s - Y * 1.6 - t * 2) % 7 < 2)] = LT; e = m & ~np.vstack([np.zeros((1, W), bool), m[:-1]]); p.v[e] = LT
        for i in range(4): p.v[ell(x + s * (5 + i * 2.6), FLOOR - h - 2 + (i * 5 + t * 3) % 9, 1.2, 1) & (Y < FLOOR)] = LT
        p.hurt(x - 7, FLOOR - 13, x + 7, FLOOR)
        if k in (0, 12, 24): p.fx = 11
def bell(p, t):
    """his largest.  The sound goes out over the water, both ways: jump, each time"""
    a = .5 * math.sin(PI2 * (t - 14) / 24) if 12 <= t < 88 else .1 * math.sin(PI2 * t / 24); x, y = 27, 6 if t < 86 else 6 - (t - 86) * 4
    if t > 5:
        y -= max(0, 12 - t) * 5; c, s = math.cos(a), math.sin(a); u, w = (X - x) * c + (Y - y) * 1.5 * s, -(X - x) * s + (Y - y) * 1.5 * c; m = (w > 0) & (w < 25) & (np.abs(u) < 5 + 2.2 * np.sin(w * .13) + np.maximum(0, w - 14) * .62); p.v[grow(m)] = DK; p.v[m] = LT; p.v[m & CH & (u > 2)] = MD; p.v[m & (np.abs(w - 19) < .9)] = HOT; p.v[m & (np.abs(w - 5) < .8)] = MD; k = np.hypot(u - 6 * math.sin(a * 2.4), w - 27) < 3; p.v[grow(k)] = DK; p.v[k] = MD; chain(p, x, y - 8, x, y)
    for t0 in (20, 44, 68):
        k = t - t0
        if -8 <= k < 2: warn(p, 64, t, 10)
        if not 0 <= k < 20: continue
        r = 4 + k * 3.2
        for i, c in ((0, HOT), (3, LT)): m = (np.abs(np.hypot(X - 64, (Y - 46) * 1.2) - r + i) < .9) & (Y > 38 + i) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = c
        for s in (-1, 1): p.hurt(64 + s * r - 3, 42, 64 + s * r + 4, FLOOR)
        if k == 0: p.fx = 21
def fish(p, x, y, s, t, i):
    b = 1.6 * math.sin(t * .9 + i); m = ell(x, y, 8, 3.8) | seg(x - s * 7, y, x - s * 11, y - 3.4 + b, 2.2) | seg(x - s * 7, y, x - s * 11, y + 3.4 + b, 2.2) | seg(x - s, y - 3, x - s * 4, y - 6, 2); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT; p.v[m & CH & (Y > y)] = MD; p.v[ell(x + s * 5, y - 1, 1.3, 1)] = HOT; p.v[seg(x + s * 4, y + 1.6, x + s * 8, y + 1.2, 1)] = DK; p.hurt(x - 8, y - 3, x + 9, y + 4)
def flood(p, t):
    """the water comes up.  Swim; there is company; and his face is as low as it will ever be"""
    p.water = int(round(SHALLOW - 36 * sm((t - 6) / 28) + 36 * sm((t - 96) / 20)))
    for i, (t0, s, y) in enumerate(((34, 1, 45), (42, -1, 26), (58, 1, 36), (68, -1, 46), (74, 1, 22))):
        k = t - t0
        if 0 <= k < 44: x = -8 + 3.4 * k if s > 0 else 136 - 3.4 * k; -6 < x < 134 and fish(p, x, y + 2 * math.sin(k * .3 + i), s, t, i)
def swallow(p, t):
    """he breathes in.  Run; or strike, and then run"""
    for t0 in (12, 56):
        k = t - t0
        if 4 <= k < 28:
            p.pull = 64
            for i in range(9): a = i * 2.4; r = 60 - (k * 5 + i * 17) % 52; x, y = 64 + r * math.cos(a) * 1.1, 38 + r * .28 * math.sin(a); p.v[seg(x, y, x + 5 * math.cos(a) * 1.1, y + 1.4 * math.sin(a), 1.2) & (Y < FLOOR)] = LT
        if 14 <= k < 30: warn(p, 64, t, 16)
        if 27 <= k < 35: p.hurt(48, 24, 80, FLOOR)
        if k == 4: p.fx = 26
        if k == 27: p.fx = 3
def splash(p, x, t, t0):
    k = t - t0
    if 0 <= k < 10:
        for i in range(8): a = (i - 3.5) * .33; p.v[ell(x + (12 + k * 2.6) * math.sin(a), 48 - k * 3.4 * math.cos(a) + k * k * .3, 1.5, 1.2) & (Y < FLOOR)] = LT
UP_ = dict(lx=22, ly=18, rx=106, ry=18)
CLIPS = dict(
    awake=(72, [(0, dict(IDLE, y=78, eye=0)), (22, dict(y=78, eye=0)), (42, dict(y=20, eye=0)), (50, dict(eye=0)), (54, dict(eye=1, look=-2)), (60, dict(look=2)), (64, dict(look=0, jaw=4)), (71, dict(IDLE))]),
    idle=(72, [(0, IDLE), (14, dict(x=57, y=27, look=-1.6)), (30, dict(x=55, y=29, look=1.6, jaw=1)), (46, dict(x=72, y=29, look=1)), (58, dict(x=71, y=26, look=-1.6, jaw=0)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(x=70, y=15, jaw=7, eye=.3, rage=-1)), (9, dict(x=58, y=17, jaw=5, eye=1)), (15, dict(x=66, y=20, jaw=2, rage=1)), (23, dict(IDLE))]),
    dead=(120, [(0, dict(IDLE)), (5, dict(y=14, jaw=8, eye=1, rage=-1)), (22, dict(x=70, y=17, ly=24, ry=24, lx=20, rx=108)), (38, dict(x=58, y=20, jaw=5)), (50, dict(x=64, y=24, jaw=2, eye=.5, ly=16, ry=16)), (62, dict(eye=0, jaw=0, y=34)), (92, dict(y=78, ly=46, ry=30)), (104, dict(ly=66, ry=64)), (119, dict(y=80, ly=70, ry=70))]),
    anchor=(96, [(0, dict(IDLE)), (8, dict(ry=14, rx=104, rg=1, y=18, look=-2)), (14, dict(rx=98, ry=30, y=22)), (24, dict(rx=112, ry=70, look=-1, y=28, x=68)), (40, dict(look=2, y=28)), (46, dict(ly=14, lx=24, lg=1, y=18, x=62)), (54, dict(lx=30, ly=30)), (62, dict(lx=16, ly=70, look=1, y=28, x=58)), (82, dict(look=-2, y=28)), (95, dict(IDLE))]),
    wave=(96, [(0, dict(IDLE)), (10, dict(lx=20, ly=12, y=17, look=-3, jaw=2)), (16, dict(lx=16, ly=46, y=23)), (26, dict(ly=70, y=28, x=66)), (42, dict(y=28, look=0, jaw=0)), (48, dict(rx=108, ry=12, y=17, look=3, jaw=2)), (54, dict(rx=112, ry=46, y=23)), (64, dict(ry=70, y=28, x=60)), (84, dict(y=28, look=0, jaw=0)), (95, dict(IDLE))]),
    bell=(96, [(0, dict(IDLE)), (10, dict(x=72, y=20, look=-3, jaw=1)), (22, dict(x=76, y=28, jaw=0)), (70, dict(x=74, y=29, look=-2)), (84, dict(y=24)), (95, dict(IDLE))]),
    flood=(120, [(0, dict(IDLE)), (6, dict(ly=14, ry=14, y=16, jaw=4, lx=22, rx=106)), (28, dict(ly=30, ry=30, y=26, jaw=0)), (40, dict(ly=70, ry=70, x=58, y=30, look=-2)), (62, dict(x=72, y=32, look=2)), (84, dict(x=58, y=30, look=-2)), (100, dict(x=62, y=26, look=0)), (119, dict(IDLE))]),
    swallow=(96, [(0, dict(IDLE)), (10, dict(y=16, jaw=1, rage=1)), (16, dict(y=26, jaw=11)), (38, dict(y=27, jaw=12)), (40, dict(y=32, jaw=0, rage=-1)), (48, dict(y=29)), (54, dict(y=18, jaw=1, rage=1)), (60, dict(y=26, jaw=11)), (82, dict(y=27, jaw=12)), (84, dict(y=32, jaw=0, rage=0)), (95, dict(IDLE))]))
FX = dict(awake={6: 11, 24: 11, 44: 21}, hurt={0: 4}, dead={1: 6, 20: 11, 40: 11, 60: 20, 78: 11, 100: 21}, anchor={6: 17, 46: 17}, wave={6: 20, 44: 20}, flood={6: 22, 24: 11, 40: 11, 98: 11}); SHAKE = dict(awake=((24, 34),), anchor=((19, 23), (59, 63)), wave=((16, 19), (54, 57)), flood=((6, 20),), dead=((62, 72),))
def clip(c):
    n, keys = CLIPS[c]; assert n % 24 == 0, c; o = []
    for t, q in enumerate(play(keys, n)):
        q = {**IDLE, **q}; p = Pic(); b = PI2 * t / 24; x, y = q['x'] + 1.2 * math.sin(b), q['y'] + .8 * math.cos(b); face(p, x, y, q, t); hand(p, q['lx'], q['ly'], -1, q['lg']); hand(p, q['rx'], q['ry'], 1, q['rg']); planks(p.v)
        f = dict(anchor=anchor, wave=wave, bell=bell, flood=flood, swallow=swallow).get(c)
        if f: f(p, t)
        if c == 'awake': splash(p, 64, t, 28); splash(p, 40, t, 34); splash(p, 88, t, 34)
        if c == 'wave': splash(p, 16, t, 16); splash(p, 112, t, 54)
        sea(p.v, t, p.water)
        if c in ('dead', 'flood', 'awake'):
            for i in range(12):                                                              # bubbles
                k = (t * 1.6 + i * 23) % 60; yy = FLOOR - k; yy > p.water + 1 and (c != 'dead' or t > 58) and p.v.__setitem__(ell((i * 37) % 112 + 8 + 2 * math.sin(k * .3), yy, 1.6, 1.2), LT)
        if c == 'awake' and t < 66 or c == 'dead': p.weak = None
        if c == 'dead': p.harm = []; t > 104 and p.v.__setitem__(((X * 7 + Y * 13) % 16 < (t - 104) * 1.2) & (Y != FLOOR), DK)
        if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
        p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(any(a <= t < b_ for a, b_ in SHAKE.get(c, ()))); o.append(p)
    return o
def build():
    from multiprocessing import Pool
    with Pool(5) as p: return dict(zip(CLIPS, p.map(clip, CLIPS, 1)))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('drowned', build())
