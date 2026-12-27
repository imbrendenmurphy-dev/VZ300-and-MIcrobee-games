"""The Gardener's Wife, guardian of the Glasshouse: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/gardener.py -> build/gardener.npz, .png
She is outside, and very large; whoever is in the glasshouse is what she grows there.  Her face looks in where the panes are broken; her gloves come in with whatever the garden needs: shears, a watering can, seeds, a bell jar.  Roses have grown out of one of her eyes.
The wind outside moves in 24 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 168; LEDGES = [(2, 9, 8), (24, 9, 30)]; HOLE = [(38, 60), (34, 40), (41, 30), (36, 14), (48, 9), (58, 2), (72, 5), (84, 3), (90, 15), (94, 28), (88, 38), (93, 60)]
def inside(poly):
    m = np.zeros((H, W), bool)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if y0 != y1: m ^= ((Y >= min(y0, y1)) & (Y < max(y0, y1)) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0)))
    return m
def night(t):
    """what is outside: a sky, and hedges bowing"""
    v = np.full((H, W), DK, np.uint8); v[RND > .985] = LT; k = np.hypot(X - 19, (Y - 13) * 1.5); v[k < 10.5] = LT; v[(k < 10.5) & (np.hypot(X - 23, (Y - 11) * 1.5) < 9)] = DK
    for i in range(9): x = i * 16 + 2 * math.sin(2 * math.pi * (t / 24 + i * .3)); m = ell(x, 50, 11, 11 + i * 5 % 7); v[m] = DK; v[m & QT] = MD; v[m & ~ell(x, 51, 11, 11 + i * 5 % 7)] = MD
    return v
def panes(v, t):
    """iron and glass, all but the hole in the middle; the floor; pots along it"""
    h = inside(HOLE); g = ~h & (Y < FLOOR); v[g & ((X + Y * 2) % 23 < 1) & (Y < 40)] = MD
    for x in (4, 32, 64, 96, 123): m = g & (np.abs(X - x) < 1.6); v[m] = MD; v[g & (np.abs(X - x + 1) < .6)] = LT
    for y in (6, 21): v[g & (np.abs(Y - y) < 1)] = MD
    e = grow(h) & ~h & (Y < FLOOR); v[e] = LT
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    for i, x in enumerate((12, 24, 104, 116)):                                               # what else she grows
        s = 1.6 * math.sin(2 * math.pi * (t / 24 + i * .4)); v[seg(x, 48, x + s, 41, 1.6)] = MD; v[ell(x + s, 40.5, 2.6, 1.9)] = HOT; v[ell(x + s, 40.5, 1, .8)] = LT; v[rect(x - 3, 48, x + 4, FLOOR)] = MD; v[rect(x - 4, 47, x + 5, 48)] = LT
    for x0, y, x1 in LEDGES: v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = DK; v[y * 4, x0 * 4:x1 * 4] = LT; v[y * 4 + 1, x0 * 4:x1 * 4] = MD; v[y * 4 + 2, x0 * 4:x1 * 4:2] = MD
    return v
class Pic(O.Pic):
    def __init__(s, t): s.v = night(t); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0
def rose(p, x, y, r, o=0.):
    a = np.arctan2((Y - y) * 1.4, X - x); d = np.hypot(X - x, (Y - y) * 1.4); m = d < r * (1 + .16 * np.sin(a * 5 + o)); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = HOT; p.v[m & (np.abs((d / r * 2.2 + a / (2 * math.pi) + 9) % 1 - .5) < .17) & (d > 1)] = DK; p.v[d < r * .22] = LT
def face(p, x, y, q, t):
    """round, kind, and long dead.  A straw hat with a rose on it; another where her left eye was"""
    e, j, lk = q['eye'], q['jaw'], q['look']; b = 2 * math.pi * t / 24
    for s in (-1, 1): p.solid(ell(x + s * 15.5, y + 3 + math.sin(b + s), 5, 9), MD, QT)                                                               # her hair
    p.solid(ell(x, y + 24, 13, 12), MD, CH & (X > x)); p.solid(ell(x - 5, y + 15.5, 6, 3) | ell(x + 5, y + 15.5, 6, 3), LT, CH & (Y > y + 16))                    # a dress, a collar
    m = ell(x, y + 1, 15, 13) | ell(x, y + 6 + j * .5, 11.5, 8.5); p.solid(m, LT, CH & (X > x + 9)); p.v[m & ell(x - 9, y + 5.5, 3.4, 2.2) & CH] = HOT; p.v[m & ell(x + 9, y + 5.5, 3.4, 2.2) & CH] = HOT
    ex = x + 6; g = ell(ex, y, 4.4, 3.2)                                                    # the eye she has
    if e > .2: p.v[g] = DK; p.v[ell(ex, y, 3.7, 2.6 * e)] = LT; p.v[ell(ex + lk, y + .2, 1.8, 1.7 * e)] = HOT; p.v[ell(ex + lk, y + .2, .8, .7)] = DK
    else: p.v[seg(ex - 4, y + .6, ex + 4, y + .6, 1.6)] = DK; p.v[seg(ex - 4, y + 1.8, ex + 4, y + 1.8, 1)] = MD
    p.v[seg(ex - 4, y - 4.5 + q['rage'] * 1.5, ex + 5, y - 5.2 - q['rage'], 1.8)] = DK
    for k in range(3): a = k * 2.1 + 2.4; r = 7.5 + k; p.v[seg(x - 6 + 4 * math.cos(a), y + 3 * math.sin(a), x - 6 + r * math.cos(a) * 1.2, y + r * math.sin(a), 1.7)] = MD                # and what has grown out of the other
    rose(p, x - 6, y, 5.6, b); p.v[ell(x, y + 4.8, 1.6, 1.3) & (Y > y + 4)] = DK
    k = ell(x, y + 9.2 + j * .35, 4.6 - j * .1, 1.3 + j * .62); p.v[grow(k) & m] = HOT; p.v[k] = DK
    if j > 1.4: p.v[k & (Y < y + 9.6 - j * .15) & (X % 3 > 0)] = LT; p.v[ell(x, y + 10.4 + j * .8, 2.6, j * .3)] = HOT
    else: p.v[(np.abs(Y - y - 9.4 + ((X - x) / 5) ** 2 * 1.4) < .7) & (np.abs(X - x) < 6)] = DK
    w = 2.4 * math.sin(b) * .6; m = ell(x, y - 9 - w * .2, 25, 4.6); p.solid(m, MD, CH & ((X.astype(int) // 3) % 2 == 0)); p.v[m & ~ell(x, y - 9.9 - w * .2, 25, 4.6)] = LT; m = ell(x, y - 14, 13, 8.5) & (Y < y - 9); p.solid(m, MD, CH & ((X.astype(int) // 3) % 2 == 0)); p.v[rect(x - 12.5, y - 12, x + 13, y - 9)] = HOT; rose(p, x + 9, y - 12, 4.2)
    if e > .5: p.hit(x - 13, y - 7, x + 13, y + 13 + j * .6)
def glove(p, x, y, s, grip=0.):
    """a gardening glove, up to the elbow; s: from which side.  grip 1: shut round something"""
    a = seg(x + s * 34, y - 13, x + s * 6, y - 1, 8.5) & (Y < FLOOR); p.solid(a, MD, CH & (Y > y - 4)); p.v[a & (np.abs((X - x) * s - 11) < 1.2)] = LT; m = ell(x, y, 7, 5.4) & (Y < FLOOR); p.solid(m, LT, CH & (Y > y + 2))
    for i in range(4):
        if grip > .5: f = ell(x - s * 4.5, y - 3.6 + i * 2.5, 3.2, 1.5)
        else: f = seg(x - s * 4, y - 3.4 + i * 2.3, x - s * 11, y - 5.5 + i * 3.6, 2.6)
        p.v[grow(f) & (Y < FLOOR)] = DK; p.v[f & (Y < FLOOR)] = LT
    if grip <= .5: p.solid(seg(x + s * 1, y - 4, x - s * 3, y - 9, 2.8), LT)
IDLE = dict(x=64., y=21., look=0., eye=1., jaw=0., rage=0., lx=20., ly=70., rx=108., ry=70., lg=0., rg=0.)
def shears(p, x, y, s, op):
    """the shears, their points at x: open by so much"""
    for k in (-1, 1):
        m = seg(x, y + k * (1 + 6 * op), x - s * 26, y + k * .6, 3.6); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m & (Y < FLOOR)] = LT; p.v[m & (np.abs(Y - y) < 1.4) & CH & (Y < FLOOR)] = MD
        h = seg(x - s * 26, y + k * .6, x - s * 42, y - k * (1.5 + 4 * op), 4); p.v[grow(h) & (Y < FLOOR)] = DK; p.v[h & (Y < FLOOR)] = HOT
    p.solid(ell(x - s * 26, y, 2.4, 2) & (Y < FLOOR), LT)
def prune(p, t):
    """high, so duck; then low, so jump; and again from the other side"""
    for t0, s, y in ((14, 1, 38), (36, -1, 47), (58, 1, 47), (72, -1, 38)):
        k = t - t0
        if -12 <= k < 6 and k % 4 < 2: p.v[(np.abs(Y - y) < 1) & (X % 8 < 4) & ((X < 96) if s > 0 else (X > 32)) & (X > 4) & (X < 124)] = HOT
        if not 0 <= k < 22: continue
        r = sm(k / 10) if k < 15 else 1 - sm((k - 15) / 7); x = -4 + 96 * r if s > 0 else 132 - 96 * r; op = 1. if k < 10 else 1 - sm((k - 10) / 2) if k < 15 else .1; shears(p, x, y, s, op); glove(p, x - s * 42, y, -s, 1.)
        if 4 <= k < 16: y0, y1 = (y - 9, 43) if y < 43 else (46, y + 4); p.hurt(3, y0, x, y1) if s > 0 else p.hurt(x, y0, 125, y1)
        if k == 11: p.fx = 3
def can(p, x, y, tip, s=1):
    """a watering can; tip: how far it pours"""
    a = tip * .5; f = lambda dx, dy: (x + s * (dx * math.cos(a) - dy * 1.5 * math.sin(a)), y + (dx * math.sin(a) / 1.5 + dy * math.cos(a)))
    b = [f(-8, -5), f(8, -5), f(8, 5), f(-8, 5)]; m = np.zeros((H, W), bool)
    for i in range(6): u = i / 5; m |= seg(*f(-7, -4 + 8 * u), *f(7, -4 + 8 * u), 3.4)
    sp = seg(*f(7, 3), *f(17, -4), 2.6) | seg(*f(16, -7), *f(18, -1), 3); h = (np.abs(np.hypot(X - f(-3, -6)[0], (Y - f(-3, -6)[1]) * 1.5) - 7) < 1.2) & (Y < f(0, -4)[1]); p.v[grow(m | sp | h) & (Y < FLOOR)] = DK; p.v[h] = LT; p.v[m] = MD; p.v[m & CH & (Y > y)] = DK; p.v[(m | sp) & ~np.vstack([np.zeros((1, W), bool), (m | sp)[:-1]])] = LT; p.v[sp & CH] = LT; p.v[seg(*f(-7, 0), *f(7, 0), 1.2)] = HOT; return f(18, -4)
def pour(p, t):
    """boiling, and it comes across in strides: when the can tips back, that is the moment to pass"""
    if not 6 <= t < 114: return
    s = 1; x = -24 + 6 * (t - 6) if t < 12 else 12 + (t - 12) * .92 if t < 106 else 98 + (t - 106) * 6; k = (t - 16) % 30; on = 16 <= t < 106 and k < 19; tip = sm((t - 10) / 6) * (sm(k / 4 + .4) if on else 1 - sm((k - 19) / 5)); y = 9; tx, ty = can(p, x, y, tip); glove(p, x - 10, y - 4, -1, 1.)
    if 8 <= t < 106 and not on or t < 18: warn(p, tx + 6, t, 6)
    if on:
        for i in range(-3, 4):
            u = np.clip((Y - ty) / (FLOOR - ty), 0, 1); m = (np.abs(X - tx - 3 - i * (1 + 1.3 * u) - 4 * np.sqrt(u)) < .9) & (Y > ty) & (Y < FLOOR) & ((Y * 1.0 + i * 5 - t * 5) % 9 < 6); p.v[m] = LT if i % 2 else HOT
        for i in range(4): p.v[ell(tx + 7 + (i - 1.5) * 5, FLOOR - 2 - (t * 3 + i * 5) % 7, 1.6, 1.2)] = LT
        p.hurt(tx + 1, 8, tx + 13, FLOOR)
        if k in (0, 6, 12): p.fx = 11
def thorn(p, x, h, k):
    """up it comes, all thorns"""
    y = FLOOR - h; r = 2 * math.sin(k * .5); m = np.zeros((H, W), bool)
    for i in range(12):
        u, w = i / 12, (i + 1) / 12; a = lambda q: (x + 4 * math.sin(q * 7 + x) * (1 - q) + r * q, FLOOR - h * q); m |= seg(*a(u), *a(w), 5 * (1 - u) + 1.6)
        if i % 2: ax, ay = a(u); s = 1 if i % 4 == 1 else -1; m |= seg(ax, ay, ax + s * 6, ay - 2.5, 1.8)
    m &= Y < FLOOR; p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = MD; p.v[m & (np.abs(X - x) > 4)] = LT; p.v[m & ~np.hstack([np.zeros((H, 1), bool), m[:, :-1]])] = LT; h > 14 and rose(p, x + r, y, 4.4)
def sow(p, t):
    """a handful of seeds, and they are in a hurry"""
    for j, (t0, xs) in enumerate(((14, (18, 50, 82)), (44, (34, 66, 98, 116)))):
        k = t - t0
        for x in xs:
            if 0 <= k < 10: p.v[ell(x + (64 - x) * (1 - k / 10), 12 + k * 4, 1.5, 1.2)] = HOT
            if 8 <= k < 22: warn(p, x, t, 5)
            if 20 <= k < 44: h = 30 * sm((k - 20) / 4) * (1 - sm((k - 36) / 8)); h > 2 and thorn(p, x, h, k); 22 <= k < 38 and p.hurt(x - 5, FLOOR - h + 2, x + 6, FLOOR)
        if k == 20: p.fx = 16
def jar(p, t):
    """under glass, where it is warm: with something in it"""
    for t0, x in ((16, 34), (54, 94)):
        k = t - t0
        if -10 <= k < 8 and t % 4 < 2: p.v[FLOOR - 1:FLOOR + 1, x - 25:x + 26] = HOT
        if not 0 <= k < 36: continue
        d = -50 + 50 * sm(k / 8) ** 2 if k < 26 else -50 * sm((k - 26) / 9); w = 26; yt = 12 + d; o = lambda e: (((X - x) / (w - e)) ** 2 + ((Y - yt - 17) / (17 - e)) ** 2 < 1) & (Y <= yt + 17) | (np.abs(X - x) < w - e) & (Y > yt + 17) & (Y < FLOOR + d); m = o(0) & ~o(1.6); p.v[grow(m) & (Y < FLOOR)] = DK
        if 8 <= k < 26:
            for i in range(16): a = i * 2.4 + t * .5; bx, by = x + (6 + i % 5 * 4) * math.cos(a), 34 + (4 + i % 4 * 3.4) * math.sin(a * 1.3); p.v[ell(bx, by, 2, 1.2)] = HOT; p.v[ell(bx, by - 1, 1.2, .8)] = LT       # bees
        p.v[m & (Y < FLOOR)] = LT; p.v[o(4) & ~o(5.4) & (X < x - w * .5) & (Y > yt + 6) & (Y < yt + 26)] = LT; p.solid(ell(x, yt - 1.5, 4.5, 3), LT); -1 < k and glove(p, x + (12 if x > 64 else -12), yt - 5, 1 if x > 64 else -1, 1.)
        if 7 <= k < 26: p.hurt(x - w + 3, 16, x + w - 3, FLOOR)
        if k == 7: p.fx = 9
        if k in (12, 20): p.fx = 23
def petals(p, t):
    """she blows, and the garden comes along"""
    n = 0
    for i in range(20):
        k = t - 16 - i * 3; a = (.5, 2.55, 1.05, 2.0, .2, 2.95, .8, 2.3)[i % 8]
        if not 0 <= k < 30: continue
        x, y = 64 + k * 3 * math.cos(a) * 1.25, 34 + min(k * 3 * math.sin(a) * .5, 13) + 2 * math.sin(k * .6 + i)
        if not 4 < x < 124: continue
        m = seg(x - 3 * math.cos(k * .7 + i), y - 1.6 * math.sin(k * .7 + i), x + 3 * math.cos(k * .7 + i), y + 1.6 * math.sin(k * .7 + i), 3.6) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = HOT; p.v[ell(x, y, 1.2, .8)] = LT
        if n < 5 and k > 4: p.hurt(x - 3, y - 2, x + 4, y + 3); n += 1
CLIPS = dict(
    awake=(72, [(0, dict(IDLE, y=70, eye=0, rx=108, ry=70)), (22, dict(y=70)), (40, dict(y=24, eye=0)), (48, dict(eye=0, jaw=0)), (52, dict(eye=1, look=-2)), (58, dict(look=2)), (63, dict(look=0, jaw=3, y=22)), (71, dict(IDLE))]),
    idle=(72, [(0, IDLE), (14, dict(x=58, y=27, look=-1.5)), (28, dict(x=56, y=29, look=1.5, jaw=1)), (44, dict(x=71, y=29, look=1)), (56, dict(x=70, y=26, look=-1.5, jaw=0)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(x=69, y=14, jaw=5, eye=.3, rage=-1)), (9, dict(x=59, y=17, jaw=4, eye=1)), (15, dict(x=66, y=20, jaw=2, rage=1)), (23, dict(IDLE))]),
    dead=(120, [(0, dict(IDLE)), (5, dict(y=13, jaw=6, eye=1, rage=-1)), (20, dict(x=70, y=17)), (34, dict(x=57, y=19, jaw=5)), (48, dict(x=64, y=22, jaw=2, eye=.6)), (60, dict(eye=0, jaw=0, y=26)), (76, dict(y=30)), (100, dict(y=74)), (119, dict(y=74))]),
    prune=(96, [(0, dict(IDLE)), (10, dict(x=72, y=17, look=-2, jaw=2)), (30, dict(x=60, look=2, y=23)), (52, dict(x=70, look=-2, y=23)), (70, dict(x=58, look=2, y=18)), (95, dict(IDLE))]),
    pour=(120, [(0, dict(IDLE)), (12, dict(look=-3, y=25, x=68, jaw=1)), (60, dict(look=0, y=29, x=62)), (100, dict(look=3, x=58, y=25)), (119, dict(IDLE))]),
    sow=(96, [(0, dict(IDLE)), (8, dict(y=15, rx=92, ry=16, rg=1)), (14, dict(rx=76, ry=14, rg=0, jaw=3)), (26, dict(rx=112, ry=-14, y=27, look=2)), (38, dict(lx=36, ly=16, lg=1, y=17)), (45, dict(lx=52, ly=14, lg=0, jaw=3, look=0)), (58, dict(lx=16, ly=-14, y=28, look=-2)), (84, dict(jaw=1, lx=16, rx=112)), (95, dict(IDLE, ly=-14, ry=-14))]),
    jar=(96, [(0, dict(IDLE)), (12, dict(x=74, y=19, look=-3, jaw=2)), (40, dict(x=78, y=26, look=-3)), (52, dict(x=56, y=19, look=3, jaw=2)), (78, dict(x=50, y=26, look=3)), (95, dict(IDLE))]),
    petals=(96, [(0, dict(IDLE)), (10, dict(y=14, jaw=0, rage=1)), (15, dict(y=27, jaw=5, rage=0)), (40, dict(x=60, jaw=5)), (70, dict(x=68, y=28, jaw=5)), (80, dict(jaw=0, y=24)), (95, dict(IDLE))]))
FX = dict(awake={10: 9, 30: 12, 60: 24}, hurt={0: 4}, dead={1: 6, 14: 12, 26: 12, 40: 12, 60: 20, 90: 17}, prune={4: 20}, pour={4: 20}, sow={8: 20}, jar={4: 20}, petals={10: 26, 34: 26, 58: 26}); SHAKE = dict(awake=((10, 14), (22, 26)), jar=((23, 26), (61, 64)), dead=((94, 100),))
def build():
    out = {}
    for c, (n, keys) in CLIPS.items():
        assert n % 24 == 0, c; o = []
        for t, q in enumerate(play(keys, n)):
            q = {**IDLE, **q}; p = Pic(t); b = 2 * math.pi * t / 24; x, y = q['x'] + 1.2 * math.sin(b), q['y'] + .8 * math.cos(b); face(p, x, y, q, t); panes(p.v, t)
            if c == 'sow': glove(p, q['lx'], q['ly'], -1, q['lg']); glove(p, q['rx'], q['ry'], 1, q['rg'])
            {'prune': prune, 'pour': pour, 'sow': sow, 'jar': jar, 'petals': petals}.get(c, lambda *a: 0)(p, t)
            if c == 'awake' and t < 60: p.weak = None
            if c == 'dead':
                p.weak = None; p.harm = []
                for i in range(int(max(0, min(t, 96) - 8) * .6)):                         # everything she ever grew lets go of its petals
                    k = t - 8 - i / .6; a = (i * 37 % 100) / 100; px = 8 + a * 112 + 5 * math.sin(k * .25 + i); py = k * 1.1 - 4; k > 0 and p.v.__setitem__(ell(px, py, 2.4, 1.4) & (Y < FLOOR), HOT)
                if t > 104: p.v[((X * 7 + Y * 13) % 16 < (t - 104) * 1.2) & (Y != FLOOR)] = DK
            if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
            p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(any(a <= t < b for a, b in SHAKE.get(c, ()))); o.append(p)
        out[c] = o
    return out
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('gardener', build())
