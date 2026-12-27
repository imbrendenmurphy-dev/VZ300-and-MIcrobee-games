"""The Portrait, guardian of the Long Gallery: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/portrait.py -> build/portrait.npz, .png
It is of Ilse Varr, bell-ringer, painted a hundred years ago: red hair, a green coat, and the bell behind her.  It has had the hundred years; she has not.  It is only paint, so it can reach out, drip, be painted over, and be a picture of something else.
The hall moves in 24 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O, drowned as D
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 164; LEDGES = [(2, 9, 8), (24, 9, 30)]; PI2 = 2 * math.pi; FW, FH = 21, 18             # half of the frame's canvas
def poly(pts):
    m = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if b != d: m ^= ((Y >= b) != (Y >= d)) & (X < (c - a) * (Y - b) / (d - b) + a)
    return m
def hall(t):
    v = np.full((H, W), DK, np.uint8); s = np.random.RandomState(4)
    for x in (22, 106):                                                                     # two windows, and the night
        d = np.abs(X - x); m = (d < 11) & (Y > 4 + d * d * .12) & (Y < 44); v[m] = MD; m = (d < 9.4) & (Y > 6 + d * d * .13) & (Y < 43); v[m] = DK
        for _ in range(9): a, b = s.randint(-8, 9), s.randint(8, 42); v[b, x + a] = (MD, LT)[s.randint(2)]
        v[m & (X == x)] = MD; v[m & (Y.astype(int) % 12 == 6)] = MD
    k = ell(108, 17, 6, 4.4) & (np.abs(X - 106) < 9); v[k] = LT; v[k & (X > 110) & CH] = MD
    for i in range(2):                                                                      # a cloud goes by, 24 pictures from window to window and on
        for x in (22, 106): a = (X - x + 9 - t * 18 / 24 + i * 9) % 18; m = (np.abs(X - x) < 9) & (np.abs(X - x) > 0) & (np.abs(Y - 19 - i * 11) < 1) & (a < 7); v[m] = MD
    for i, (x, y) in enumerate(((44, 6), (84, 7), (40, 38), (88, 37))):                     # her relations, watching
        v[rect(x - 4, y - 4, x + 5, y + 6)] = MD; v[rect(x - 3, y - 3, x + 4, y + 5)] = DK; v[ell(x, y, 2.4, 2.4)] = MD; l = (0, 0, 1, 1, 0, 0, -1, -1)[(t // 3 + i) % 8]; (t + i * 7) % 24 > 1 and v.__setitem__((y, [x - 1 + (l > 0), x + 1 + (l > 0) - (l < 0)]), LT)
    v[46:FLOOR][(X[46:FLOOR] % 8 < 1) | (Y[46:FLOOR] == 46)] = MD
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    return v
HALLS = [hall(t) for t in range(24)]
class Pic(O.Pic):
    def __init__(s, t=0): s.v = HALLS[t % 24].copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0; s.water = 0; s.pull = 0
def turner(x, y, a): c, s = math.cos(a), math.sin(a); return lambda u, v: (x + u * c - v * s, y + u * s + v * c)
def box(q, a, b, c, d): return poly([q(a, b), q(c, b), q(c, d), q(a, d)])
def frame(p, x, y, a, cord=1):
    """gilt, on a cord and a nail -> the canvas"""
    q = turner(x, y, a); F = Y < FLOOR; o = box(q, -FW - 5, -FH - 4, FW + 5, FH + 4) & F; i = box(q, -FW, -FH, FW, FH) & F
    if cord:
        for s in (-1, 1): p.v[seg(64, -10, *q(s * 14, -FH - 3), 1.3) & F & ~o] = LT
    p.solid(o, LT); u = (X - x) * math.cos(a) + (Y - y) * math.sin(a); w = -(X - x) * math.sin(a) + (Y - y) * math.cos(a); p.v[o & ((np.abs(u).astype(int) + np.abs(w).astype(int)) % 4 == 1)] = MD; p.v[grow(i) & o] = DK
    for s in (-1, 1):
        for r in (-1, 1): k = ell(*q(s * (FW + 3), r * (FH + 2)), 3.4, 2.8) & F; p.v[k] = LT; p.v[ell(*q(s * (FW + 3), r * (FH + 2)), 1.3, 1) & F] = HOT
    p.v[i] = DK; return i
def lady(p, m, x, y, q, t):
    """herself, inside m only.  age: 0 as she was, 1 as she ought to be by now"""
    e, lk, j, age = q['eye'], q['look'], q['jaw'], q['age']; bone = age > .8; v = p.v; hair = HOT if age < .45 else LT
    def on(k, c): v[k & m] = c
    b = ell(x + 13, y - 9, 6, 5) & (Y < y - 7) | rect(x + 5, y - 8, x + 21, y - 6); q.get('bell', 1) and (on(b, MD), on(ell(x + 13, y - 4.6, 1.6, 1.3), MD))                                               # her bell
    s = ell(x, y + 21, 19, 11); on(grow(s), DK); on(s, MD); on(s & (np.abs(X - x) > 11) & CH, HOT); on(s & (np.abs(X - x) < 1), LT); on(poly([(x - 6, y + 10), (x + 6, y + 10), (x, y + 17)]), LT if age < .6 else MD)      # the coat, the cloak
    for i in range(5):                                                                       # hair, all down her shoulders
        w = 1.5 * math.sin(PI2 * t / 24 + i); k = seg(x - 9 - i * .6, y - 6 + i, x - 12 + w, y + 14 - i, 5 - age * 2) | seg(x + 9 + i * .4, y - 6 + i, x + 11 + w, y + 9 - i, 4.4 - age * 2); on(k, hair)
    k = ell(x, y - 5, 12.5, 9.5); on(k, hair); on(k & ((X * 2 + Y).astype(int) % 7 == 0), DK); on(rect(x - 3, y + 6, x + 4, y + 12), LT)
    f = ell(x + .5, y + 1, 9, 10.5) & (Y < y + 11.5) & ~((X < x + 2) & (Y < y - 6 + (X - x) * -.3)); on(grow(f), DK); on(f, LT)
    if bone: on(f & (np.abs(X - x) > 5.5) & (Y > y + 4.5), DK)
    if age > .35 and not bone: on(f & (np.abs(X - x) > 5) & CH, MD); on(f & (np.abs(Y - y - 5.5 + np.abs(X - x) * .5) < .5) & (np.abs(X - x) > 3), MD)                                             # lines
    for d in (-4.2, 4.6):
        on(ell(x + d, y - .6 + bone * .8, 3.2, 2.4 + bone * .9), DK)
        if e > .2 and not bone: on(ell(x + d, y - .6, 2.5, 1.9 * e), LT if age < .1 and q['mad'] < .5 else HOT); on(ell(x + d + lk, y - .5, 1.1, 1.5 * e), DK if q['mad'] < .5 else LT)
        elif bone: on(ell(x + d, y - .4, 1, .9), HOT)
        else: on(seg(x + d - 2.5, y, x + d + 2.5, y, 1.2), MD)
        if not bone: on(seg(x + d - 3, y - 3.8 - (d > 0) * q['mad'] * 1.2 + (d < 0) * 0, x + d + 3, y - 3.8 - (d < 0) * 0 - (d < 0) * q['mad'] * -1.2, 1.2), DK)
    on(ell(x + .7, y + 4, 1.3 if bone else .8, 1.2), DK); k = ell(x + .6, y + 7.5 + j * .3, 3.2 + j * .2, .9 + j * .8); on(k, DK if j > .6 or bone else HOT)
    if j > 1.4 or bone: on(k & (X.astype(int) % 2 == 0) & (Y < y + 7.3), LT)
    if q['mad'] < .5: on(ell(x + 6.5, y + 11, 1.2, 1), HOT)
def sea(p, m, x, y, t, k):
    """what the canvas shows when it is the other picture: a ship, a bad night"""
    v = p.v; v[m] = DK; h = y + 2 + 3.4 * np.sin((X - x) * .22 + t * .52) + 1.2 * np.sin((X - x) * .6 - t * .5); v[m & (Y > h)] = MD; v[m & (Y > h) & (Y < h + 1.6)] = LT; v[m & (Y > h + 5) & CH] = DK
    a = .32 * math.sin(t * PI2 / 24); q = turner(x - 3, y + 1 + 2 * math.sin(t * PI2 / 24 + 1), a); s = poly([q(-9, -3), q(9, -3), q(6, 3), q(-6, 3)]); v[s & m] = LT; v[seg(*q(0, -3), *q(0, -15), 1.4) & m] = LT; v[poly([q(1, -14), q(8, -5), q(1, -5)]) & m] = HOT; v[m & ell(x + 13, y - 11, 4, 3)] = LT
IDLE = dict(x=64., y=23., tilt=0., eye=1., look=0., jaw=0., mad=0., age=0., sea=0., blank=0.)
def face(p, x, y, q, t, cord=1):
    m = frame(p, x, y, q['tilt'], cord); a = q['tilt']
    if q['blank'] > .98: p.v[m & QT] = MD; return m
    if q['sea'] > 0:                                                                        # one picture runs down over the other
        sea(p, m, x, y, t, 0); up = m & (Y > y - FH + 2 * FH * q['sea'] + 3 * np.sin(X * .7)); keep = p.v.copy()
        if up.any() and q['sea'] < 1: p.v[m] = DK; lady(p, m, x, y, q, t); keep[up] = p.v[up]; p.v[:] = keep
    else: lady(p, m, x + 14 * math.sin(a) * 0, y, q, t)
    if q['blank'] > 0: b = m & (Y < y - FH + 2 * FH * q['blank'] + 3 * np.sin(X * .9)); p.v[b] = DK; p.v[b & QT] = MD
    if q['eye'] > .5 and q['sea'] < .3 and q['blank'] == 0: p.hit(x - 13, y - 13, x + 13, y + 14)
    return m
def arm(p, x0, y0, x, y, s, g, t):
    """hers, green to the wrist, and longer than it was painted"""
    F = Y < FLOOR; ex, ey = (x0 + x) / 2 + s * 5, min(y0, y - 9) - 3; m = (seg(x0, y0, ex, ey, 8) | seg(ex, ey, x, y - 7, 7)) & F; p.solid(m, MD, CH & (Y > ey)); k = seg(x - 4, y - 7, x + 4, y - 7, 3) & F; p.v[k] = LT; p.solid(ell(x, y - 1, 5.4, 4.2) & F, LT, CH & ((X - x) * s > 2))
    for i in range(4): a = (i - 1.5) * (2.2 + g); k = seg(x + (i - 1.5) * 2.4, y + 1, x + a * 1.35, y + 7.5 - abs(i - 1.5), 2.3) & F; p.v[grow(k) & F] = DK; p.v[k] = LT; p.v[ell(x + a * 1.35, y + 7 - abs(i - 1.5), 1.1, 1) & F] = HOT
def reach(p, t, q):
    """out of the picture: left, right, and then both"""
    for t0, xs in ((16, (24,)), (38, (104,)), (62, (34, 94))):
        k = t - t0
        if not -12 <= k < 20: continue
        for x in xs:
            s = -1 if x < 64 else 1; k < 0 and warn(p, x, t, 9)
            u = sm((k + 12) / 8); d = sm((k + 2) / 3); b = sm((k - 11) / 8); y = (22 - 10 * math.sin(u * 3.1)) * (1 - d) + 45 * d; hx = q['x'] + s * 16 + (x - q['x'] - s * 16) * u; hx += (q['x'] + s * 16 - hx) * b; y += (24 - y) * b; b < .95 and arm(p, q['x'] + s * 16, q['y'] + 9, hx, y, s, 1 - d, t)
            if -1 <= k < 10: p.hurt(hx - 8, max(0, y - 8), hx + 8, min(FLOOR, y + 9))
        if k == 0: p.fx = 9; p.shake = 1
def brush(p, t):
    """she is being painted over: one long stroke along the floor, one at the height of her head, one along the floor.  What is wet burns"""
    for t0, s, y in ((16, 1, 47), (44, -1, 28), (72, 1, 47)):
        k = t - t0; e = 4 if s > 0 else 123
        if -11 <= k < 0 and t % 4 < 2: a = 4 if s > 0 else 119; p.v[int(y) - 4:int(y) + 5, a:a + 5] = HOT
        if not 0 <= k < 24: continue
        x = e + s * min(k * 8.2, 130); tail = max(0, k - 5) * 8.2; a, b = sorted((e + s * min(tail, 119), max(4, min(123, x)))); m = (X >= a) & (X <= b) & (np.abs(Y - y) < 4 + .9 * np.sin(X * .8)) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR) & (X > 3) & (X < 124)] = DK; p.v[m] = HOT; p.v[m & ((Y - int(y)).astype(int) % 3 == 0) & ((X.astype(int) + t) % 9 < 6)] = LT
        for i in range(int(a) + 3, int(b), 11): L = 2 + (i * 7) % 5; z = rect(i, y + 3, i + 2, min(FLOOR, y + 4 + L)); p.v[z] = HOT
        if 0 < x < 127:                                                                     # the brush, and nobody holding it
            m = poly([(x - 3, y - 4.5), (x + 3, y - 4.5), (x + 4, y + 2), (x, y + 5), (x - 4, y + 2)]) & (Y < FLOOR); p.solid(m, LT, CH); p.v[rect(x - 3, y - 7, x + 4, y - 4)] = MD; h = seg(x, y - 7, x - s * 8, y - 25, 3); p.solid(h, LT, CH)
        b - a > 5 and p.hurt(a, y - 4, b, min(FLOOR, y + 4))
        if k == 0: p.fx = 17
def waves(p, t):
    """the sea in the picture comes out of it, both ways along the floor"""
    for t0 in (30, 58):
        k = t - t0
        if -10 <= k < 0: warn(p, 64, t, 14)
        if -4 <= k < 14:                                                                    # it pours over the frame
            m = (np.abs(X - 64) < 9 + 1.6 * np.sin(Y * .5 + t)) & (Y > 40) & (Y < min(FLOOR, 41 + (k + 4) * 3)); p.v[m] = MD; p.v[m & ((X + Y * 2 - t * 5).astype(int) % 5 == 0)] = LT; 0 <= k and p.hurt(56, 42, 72, FLOOR)
        if not 0 <= k < 26: continue
        for s in (-1, 1):
            x = 64 + s * (4 + k * 2.7); d = (X - x) * s; h = 11 * np.clip(1 - np.abs(d + 5) / 11, 0, 1) ** .7 + 1.5 * np.sin(X * .6 + t); m = (d < 6) & (d > -16) & (Y > FLOOR - h) & (Y < FLOOR) & (X > 3) & (X < 124); p.v[grow(m) & (Y < FLOOR) & (X > 3) & (X < 124)] = DK; p.v[m] = MD; p.v[m & ((Y < FLOOR - h + 2) | (d > 2) & CH)] = LT; c = ell(x + s * 2, FLOOR - 9, 3.4, 2.6) & (X > 3) & (X < 124); p.v[c] = LT
            if 6 < x < 121: a, b = sorted((x - s * 11, x + s * 5)); p.hurt(max(4, a), 43, min(123, b), FLOOR)
        if k == 0: p.fx = 11
def drips(p, t):
    """the paint has not dried in a hundred years: from the roof, and where it lands it lies a while"""
    for i, x in enumerate((18, 74, 110, 46, 92, 28, 64, 104, 14, 52)):
        k = t - 14 - i * 6
        if -12 <= k < 0: warn(p, x, t, 6); L = (k + 12) * .8; p.v[seg(x, 0, x, L, 3 - .1 * L) & (Y < FLOOR)] = HOT
        elif 0 <= k < 9:
            y = 9 + k * k * .56; m = (ell(x, y, 3.6, 3.6) | poly([(x - 2.6, y - 1.5), (x, y - 10), (x + 2.6, y - 1.5)])) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = HOT; p.v[ell(x - 1.2, y - .6, 1.1, 1.2)] = LT; p.hurt(x - 4, y - 6, x + 4, y + 4)
        elif 9 <= k < 20:
            m = ell(x, FLOOR, 8 * min(1, (k - 7) / 3), 3.6 * min(1, (20 - k) / 4)) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = HOT; p.v[m & (Y < FLOOR - 1) & CH] = LT; k < 17 and p.hurt(x - 7, 48, x + 7, FLOOR)
        if k == 9: p.fx = 26
CLIPS = dict(
    awake=(96, [(0, dict(IDLE, eye=0, y=20)), (24, dict(eye=0)), (30, dict(eye=1)), (42, dict(look=-1.4)), (54, dict(look=1.4)), (62, dict(look=0, mad=0)), (66, dict(mad=1, jaw=0)), (74, dict(jaw=3, y=26, tilt=.05)), (84, dict(jaw=2, tilt=-.04)), (95, dict(IDLE, mad=1))]),
    idle=(72, [(0, dict(IDLE, mad=1)), (16, dict(y=28, x=58, tilt=.07, look=-1)), (34, dict(y=30, x=58, tilt=-.04, look=1)), (50, dict(y=29, x=70, tilt=.05, look=1)), (60, dict(y=27, x=70, tilt=-.05, look=-1)), (71, dict(IDLE, mad=1))]),
    hurt=(24, [(0, dict(IDLE, mad=1)), (3, dict(tilt=.22, x=69, y=19, jaw=4, eye=.4, age=.5)), (9, dict(tilt=-.14, x=60, y=21, jaw=3, eye=1)), (15, dict(tilt=.07, x=66, jaw=1, age=.4)), (23, dict(IDLE, mad=1))]),
    dead=(144, [(0, dict(IDLE, mad=1)), (5, dict(tilt=.2, y=19, jaw=5)), (14, dict(tilt=-.12, y=22, jaw=3, age=.2)), (30, dict(tilt=.04, mad=0, jaw=1, age=.42, look=-1)), (44, dict(age=.5, look=1, y=24, jaw=0)), (60, dict(age=.75, tilt=0, look=0, eye=1)), (70, dict(age=1, eye=.9)), (84, dict(age=1, blank=0)), (104, dict(blank=1)), (143, dict(blank=1))]),
    reach=(96, [(0, dict(IDLE, mad=1)), (8, dict(y=20, look=-1.5, jaw=2)), (28, dict(look=-1.5, tilt=-.05)), (36, dict(look=1.5, tilt=.05, y=20)), (52, dict(look=0, tilt=0, y=24)), (62, dict(y=27, jaw=4)), (78, dict(y=27, jaw=2)), (95, dict(IDLE, mad=1))]),
    brush=(96, [(0, dict(IDLE, mad=1)), (10, dict(y=20, look=-1.5)), (38, dict(look=1.5, y=17)), (50, dict(look=1.5, y=17, jaw=2)), (66, dict(look=-1.5, y=20)), (95, dict(IDLE, mad=1))]),
    swing=(120, [(0, dict(IDLE, mad=1)), (10, dict(y=20, jaw=3)), (119, dict(IDLE, mad=1))]),
    waves=(96, [(0, dict(IDLE, mad=1)), (6, dict(sea=.01, jaw=0)), (20, dict(sea=1, y=22, jaw=0)), (84, dict(sea=1, y=22)), (91, dict(sea=0)), (95, dict(IDLE, mad=1))]),
    drips=(96, [(0, dict(IDLE, mad=1)), (10, dict(y=27, jaw=4, x=64)), (30, dict(x=58, look=-1)), (56, dict(x=70, look=1)), (78, dict(x=64, y=27, jaw=3, look=0)), (95, dict(IDLE, mad=1))]))
FX = dict(awake={30: 12, 66: 24, 74: 12}, hurt={0: 4}, dead={1: 6, 30: 26, 60: 26, 84: 17, 118: 26, 126: 15, 127: 9}, reach={6: 12}, brush={6: 12}, swing={8: 24}, waves={6: 17}, drips={8: 12}); SHAKE = dict(dead=((126, 131),), swing=((94, 99),))
def swung(t):
    """on its cord, to and fro across the hall, and then off the nail -> x, y, tilt, where it hurts"""
    A = .95; R = 60.
    if t < 14: g = -A * sm(t / 14) ; return 64 + (R + 0) * math.sin(-g) * -1, 23 + 20 - (1 - math.cos(g)) * R * 1.5 - 20 * (1 - sm(t / 14)), -g * .55, 0
    if t < 80: g = -A * math.cos((t - 14) * PI2 / 44); return 64 + R * math.sin(g), 43 - (1 - math.cos(g)) * R * 1.5, -g * .55, 1
    if t < 88: u = sm((t - 80) / 8); g = -A * math.cos(66 * PI2 / 44); return 64 + R * math.sin(g) * (1 - u), (43 - (1 - math.cos(g)) * R * 1.5) * (1 - u) + 10 * u, -g * .55 * (1 - u), 0
    if t < 94: k = t - 88; return 64, 10 + k * k * .82, 0, 2
    if t < 106: return 64, 30 + (.8 if t % 4 < 2 and t < 99 else 0), 0, 0
    return 64, 30 - 7 * sm((t - 106) / 13), 0, 0
def clip(c):
    n, keys = CLIPS[c]; assert n % 24 == 0, c; o = []
    for t, q in enumerate(play(keys, n)):
        q = {**IDLE, **q}; p = Pic(t); b = PI2 * t / 24; x, y = q['x'], q['y'] + .7 * math.cos(b); q['tilt'] += .015 * math.sin(b) if c != 'swing' else 0; h = 0
        if c == 'awake' and t < 24: q['tilt'] = 0; y = q['y']
        if c == 'swing': x, y, q['tilt'], h = swung(t)
        if c == 'dead' and t >= 110:                                                        # off its nail
            k = t - 110; y += min(30 - y, k * k * .3) if k < 17 else 30 - y; q['tilt'] = 0 if k < 17 else 0
        face(p, x, y, q, t, not (c == 'swing' and 88 <= t < 106 or c == 'dead' and t >= 110)); D.planks(p.v)
        if c in ('reach',): reach(p, t, dict(q, x=x, y=y))
        if c in ('brush', 'waves', 'drips'): dict(brush=brush, waves=waves, drips=drips)[c](p, t)
        if c == 'swing':
            if t < 14: warn(p, 64, t, 30)
            if 78 <= t < 90: warn(p, 64, t, 26)
            if h == 1 and 18 <= t < 80: p.hurt(x - 15, y - 12, x + 15, min(FLOOR, y + FH)); t % 22 == 3 and setattr(p, 'fx', 26)
            if h == 2: p.hurt(42, y - 14, 86, min(FLOOR, y + 23))
            if t == 94: p.fx = 9
            if 94 <= t < 104:                                                               # dust, and a hard landing
                for i in range(8): a = 64 + (i - 3.5) * (8 + (t - 94)); p.v[ell(a, FLOOR - 2 - (i % 3), 2.2, 1.6) & (Y < FLOOR) & (X > 3) & (X < 124)] = LT if i % 2 else MD
        if c == 'dead': p.weak = None; p.harm = []; t > 128 and p.v.__setitem__(((X * 7 + Y * 13) % 16 < (t - 128) * 1.2) & (Y != FLOOR), DK)
        if c == 'awake' and t < 84: p.weak = None
        if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
        p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(p.shake or any(a <= t < b_ for a, b_ in SHAKE.get(c, ()))); o.append(p)
    return o
def build():
    from multiprocessing import Pool
    with Pool(5) as p: return dict(zip(CLIPS, p.map(clip, CLIPS, 1)))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('portrait', build())
