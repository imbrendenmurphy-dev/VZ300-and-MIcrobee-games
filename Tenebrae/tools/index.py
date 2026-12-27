"""The Index, guardian of the Library: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/index.py -> build/index.npz, .png
The catalogue: a cabinet of small drawers, with everybody in it.  It has a long white finger to show where you are, a stamp for those who are late, and one drawer with your name on it.  In the turned castle its books rain upwards.
The hall moves in 24 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O, drowned as D
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 176; LEDGES = [(2, 9, 8), (24, 9, 30)]; PI2 = 2 * math.pi
def poly(pts):
    m = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if b != d: m ^= ((Y >= b) != (Y >= d)) & (X < (c - a) * (Y - b) / (d - b) + a)
    return m
def hall(t):
    v = np.full((H, W), DK, np.uint8); r = np.random.RandomState(8)
    for x0 in (4, 34, 64, 94):                                                              # shelves; it is dark in the middle, where he stands
        for sy in range(0, 48, 12):
            v[sy + 11, x0:x0 + 29] = MD; q = x0 + 1
            while q < x0 + 27:
                w = r.randint(1, 4); h = r.randint(5, 10); u = r.rand()
                if u < .72: z = v[sy + 11 - h:sy + 11, q:q + w]; z[:] = MD; z[:, 1::2] = DK; z[2:3] = DK; u < .05 and z.__setitem__(slice(3, 5), HOT)
                q += w + (r.rand() < .5)
        v[:FLOOR, x0 + 29:x0 + 30] = MD
    v[rect(0, 0, 128, 47) & (np.abs(X - 64) < 34) & ~QT & (v == MD) & CH] = DK
    for i, (x, y) in enumerate(((16, 16), (110, 28), (20, 29))):                            # something between the books
        v[y - 2:y + 3, x - 2:x + 7] = DK; (t + i * 9) % 24 > 2 and v.__setitem__((slice(y, y + 2), [x, x + 1, x + 4, x + 5]), LT); (t + i * 9) % 24 > 2 and v.__setitem__((y + 1, [x + (t // 6) % 2, x + 4 + (t // 6) % 2]), DK)
    v[47:FLOOR] = DK; v[47] = MD; v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    return v
HALLS = [hall(t) for t in range(24)]
class Pic(O.Pic):
    def __init__(s, t=0): s.v = HALLS[t % 24].copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0; s.water = 0; s.pull = 0
def book(p, x, y, w, open_=0., c=MD):
    """shut and lying, or open and flapping"""
    F = Y < FLOOR
    if open_ > 0:
        f = 5 * (open_ - .5); m = (poly([(x, y), (x - w, y - f - 2), (x - w, y - f + 2), (x, y + 4)]) | poly([(x, y), (x + w, y - f - 2), (x + w, y - f + 2), (x, y + 4)])) & F; p.v[grow(m) & F] = DK; p.v[m] = LT; p.v[m & (np.abs(X - x) > 2) & (Y.astype(int) % 2 == 0) & (np.abs(X - x) < w - 1)] = MD; p.v[rect(x - 1, y, x + 1, y + 5) & F] = HOT; return
    m = rect(x - w, y, x + w, y + 5) & F; p.v[grow(m) & F] = DK; p.v[m] = c; p.v[m & (Y >= y + 1) & (Y < y + 4) & (X > x + w - 3)] = LT; p.v[m & (X < x - w + 2)] = LT
def drawer(p, x, y, w, h, out=0.):
    """its front; pulled out it is nearer, larger, and full of cards"""
    F = Y < FLOOR; w += out * 1.5; h += out * .6; y += out * 1.6
    if out > .15:
        for i in range(int(2 + out * 3)): m = rect(x - w + 1 + i % 2, y - h - 1 - i * 1.4, x + w - 1 - i % 2, y - h + 1) & F; p.v[m] = LT if i % 2 == 0 else DK
        p.v[rect(x - 1, y - h - 2 - out * 3, x + 3, y - h) & F] = HOT
    m = rect(x - w, y - h, x + w, y + h) & F; p.v[grow(m) & F] = DK; p.v[m] = MD; p.v[m & ((Y < y - h + 1) | (X < x - w + 1))] = LT; p.v[rect(x - w * .5, y - h + 2, x + w * .5, y - h + 4) & m] = LT; p.v[rect(x - 1, y + h - 3, x + 1, y + h - 1) & m] = HOT if out > .5 else DK
def face(p, x, y, q, t):
    """x: its middle, y: the row between the eyes and the mouth"""
    F = Y < FLOOR; e, j, lk = q['eye'], q['jaw'], q['look']; pull = q['pull']; T = y - 17; B = min(FLOOR - 2, y + 20)
    for i, (dx, w, dy, c) in enumerate(((2, 15, 0, MD), (-2, 12, 5, HOT), (3, 10, 10, MD))): book(p, x + dx + q['lean'] * (i + 1), T - 9 - dy + 3, w, 0, c)                                     # what nobody has put back
    lx, ly = x - 17 + q['lean'], T - 4; p.v[rect(lx - 1, ly - 5, lx + 1, ly + 1)] = LT; k = poly([(lx - 6, ly - 4), (lx - 3, ly - 9), (lx + 4, ly - 9), (lx + 7, ly - 4)]); p.solid(k, HOT); p.v[rect(lx - 4, ly - 4, lx + 5, ly - 3)] = LT                       # a reading lamp
    for s in (-1, 1): m = (seg(x + s * 20, B - 2, x + s * 23, FLOOR - 1, 5) | ell(x + s * 23, FLOOR - 1.5, 4, 2)) & F; p.solid(m, MD); p.v[m & (Y > FLOOR - 2)] = LT                                                              # claw feet
    m = rect(x - 25, T, x + 25, B) & F; p.solid(m, MD, CH & (X > x + 18)); p.v[rect(x - 27, T - 2, x + 27, T + 1)] = LT; p.v[rect(x - 26, T + 1, x + 26, T + 2)] = DK; p.v[rect(x - 26, B - 2, x + 26, B) & F] = LT; p.v[rect(x - 23, T + 2, x + 23, B - 2) & F] = DK
    for r, yy in enumerate((T + 6, B - 6)):                                                 # the drawers
        for i in range(4):
            if r == 0 and i in (1, 2): continue
            if r == 1 and yy - 4 < y + 9 + j: continue
            dx = -17 + i * 11.4; k = pull if (r, i) in ((0, 0), (1, 3)) else 0; drawer(p, x + dx, yy, 4.6, 3.4, k)
    drawer(p, x - 17.4, y + 1, 4.4, 3.4, 0); drawer(p, x + 17.4, y + 1, 4.4, 3.4, 0)
    for s in (-1, 1):                                                                       # two of them are eyes
        cx, cy = x + s * 6, y - 7; m = rect(cx - 5, cy - 4.5, cx + 5, cy + 4.5); p.v[m] = LT; k = rect(cx - 4, cy - 3.5, cx + 4, cy + 3.5); p.v[k] = DK
        if e > .15: a = ell(cx, cy, 3.9, 3.4 * e); p.v[a] = LT; p.v[ell(cx + lk, cy + q['down'], 2, 2.3 * e)] = HOT; p.v[ell(cx + lk, cy + q['down'], .8, 1)] = DK
        else: p.v[rect(cx - 3, cy, cx + 3, cy + 1)] = MD
        b = seg(cx - s * 5, cy - 5 + q['mad'] * 2.2, cx + s * 5, cy - 6 - q['mad'], 2.2); p.v[b] = LT; p.v[grow(b) & ~b & (Y > cy - 6)] = np.where(p.v[grow(b) & ~b & (Y > cy - 6)] == LT, LT, DK)
    p.v[rect(x - 2, y - 1, x + 2, y + 1)] = LT; p.v[rect(x - 1, y - 1, x + 1, y)] = DK          # a keyhole for a nose
    m = rect(x - 11, y + 2, x + 11, y + 7 + j) & F; p.v[grow(m) & F] = LT; p.v[m] = DK            # and one is a mouth: teeth of card
    if j > 1: p.v[rect(x - 7, y + 5 + j * .4, x + 7, y + 7 + j) & F] = HOT
    for i in range(6): a = x - 10 + i * 3.6; p.v[rect(a, y + 2, a + 2.6, y + 4.4 + (i % 2)) & F] = LT; j > 1 and p.v.__setitem__(rect(a + 1, y + 5.4 + j - (i % 2), a + 3.4, y + 7 + j) & F, LT)
    if j <= 1: p.v[rect(x - 10, y + 5, x + 10, y + 6)] = MD
    if e > .5: p.hit(x - 14, y - 12, x + 14, y + 9 + j)
def hand(p, x, y, s, g, t):
    """in a white cuff, as printers draw it: g 0 at rest, 1 it points down, 2 a fist"""
    F = Y < FLOOR; c = rect(x - 5, y - 11, x + 6, y - 6) & F; p.solid(c, MD); p.v[rect(x - 6, y - 7, x + 7, y - 5) & F] = LT; m = ell(x, y - 1, 6, 4.8) & F; p.solid(m, LT, CH & ((X - x) * s > 3))
    if g == 1:
        for i in range(3): k = ell(x + s * (1.4 + i * 2.2), y + 2.4, 1.6, 2.2) & F; p.v[grow(k) & F] = DK; p.v[k] = LT
        k = seg(x - s * 3.4, y + 1, x - s * 3.4, y + 11, 3.4) & F; p.v[grow(k) & F] = DK; p.v[k] = LT; p.v[seg(x - s * 3.4, y + 10, x - s * 3.4, y + 12, 1.6) & F] = HOT; return
    for i in range(4): k = (ell(x - 4.5 + i * 3, y + 3, 1.7, 2.3) if g == 2 else seg(x + (i - 1.5) * 2.3, y + 1, x + (i - 1.5) * 2.9, y + 7 - abs(i - 1.5), 2.3)) & F; p.v[grow(k) & F] = DK; p.v[k] = LT
IDLE = dict(x=64., y=25., eye=1., look=0., down=0., jaw=0., mad=.6, lean=0., pull=0., lx=22., ly=30., rx=106., ry=30., lg=0., rg=0., hands=1.)
def drawers(p, t, q):
    """they come out as far as the walls.  Below: up on a ledge.  Above: down, and duck"""
    for t0, y in ((16, 45), (40, 30), (64, 45)):
        k = t - t0
        if -11 <= k < 0 and t % 4 < 2:
            for a in (4, 119): p.v[y - 3:y + 4, a:a + 5] = HOT
        if not 0 <= k < 17: continue
        r = 36 * sm((k + 1) / 4) * (1 - sm((k - 10) / 6))
        for s in (-1, 1):
            a, b = sorted((64 + s * 24, 64 + s * (24 + r))); m = rect(a, y - 4, b, y + 4) & (X > 3) & (X < 124); p.v[grow(m) & (Y < FLOOR) & (X > 3) & (X < 124)] = DK; p.v[m] = MD; p.v[m & (Y < y - 2) & (X.astype(int) % 3 > 0)] = LT; p.v[m & (Y > y + 2)] = LT; e = 64 + s * (24 + r); f = rect(e - 2, y - 6, e + 3, y + 6) & (Y < FLOOR) & (X > 3) & (X < 124); p.v[grow(f) & (Y < FLOOR) & (X > 3) & (X < 124)] = DK; p.v[f] = LT; p.v[ell(e + s * 2, y + 1, 1.4, 1.4) & (X > 3) & (X < 124)] = HOT
            k < 11 and r > 6 and p.hurt(max(4, a), y - 4, min(124, b + (s > 0) * 3), y + 5)
        if k == 0: p.fx = 16
LINE = ((16, 14), (38, 24), (60, 34), (82, 44), (104, 54), (27, 70), (49, 79), (71, 88), (93, 97))      # (the second line falls between the words of the first: no place is safe from both)
def finger(p, t):
    """it reads: along the line, from left to right, and it presses hard.  Where it has been it does not look again; and then the next line"""
    for x, t0 in LINE:
        k = t - t0
        if -12 <= k < 0: warn(p, x, t, 6)
    for i, (x, t0) in enumerate(LINE):
        k = t - t0
        if k == 0: p.fx = 9
        a = -7 if i in (0, 5) else -6
        if a <= k < 5 or i in (4, 8) and 0 <= k < 10:
            y = 41 if 0 <= k < 4 else 41 - 13 * (1 - sm((k + 4) / 4)) if k < 0 else 41 - (k - 3) * 9
            fx = x if k >= -2 or i in (0, 5) else x + (LINE[i - 1][0] - x) * sm((-2 - k) / 4); hand(p, fx + 3.4, y, 1, 1, t)
            if -2 <= k < 4: p.hurt(x - 6, max(0, y - 6), x + 6, FLOOR)
        if 0 <= k < 6:
            for d in (-1, 1): p.v[seg(x + d * (4 + k * 2), FLOOR - 1, x + d * (6 + k * 2), FLOOR - 3, 1.6) & (Y < FLOOR) & (X > 3) & (X < 124)] = LT
def cards(p, t):
    """he goes through them looking for you; and they come down as leaves do"""
    for i in range(7):
        k = t - 14 - i * 8
        if not 0 <= k < 42: continue
        s = -1 if i % 2 else 1; x1 = 64 + s * (12 + (i * 17) % 48); u = min(1, k / 12); x = 64 + (x1 - 64) * u + 7 * math.sin(max(0, k - 12) * .26 + i) * (k > 12); y = 28 - 23 * math.sin(u * 1.6) if k < 12 else 5 + (k - 12) * 1.62; a = .5 * math.cos(max(0, k - 12) * .26 + i) if k > 12 else k * .5; c, z = math.cos(a), math.sin(a); f = lambda u_, v_: (x + u_ * c - v_ * z, y + u_ * z + v_ * c); m = poly([f(-6.5, -3.4), f(6.5, -3.4), f(6.5, 3.4), f(-6.5, 3.4)]) & (Y < FLOOR) & (X > 3) & (X < 124); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT; p.v[seg(*f(-5, -1.4), *f(5, -1.4), 1.2) & m] = HOT; p.v[seg(*f(-5, 1.2), *f(3, 1.2), 1.1) & m] = MD
        if k > 3 and len(p.harm) < 5: p.hurt(x - 5, y - 3, x + 5, y + 4)
        if k == 0: p.fx = 26
WORD = ['X..XXX.XXX.XXX', 'X..X.X..X..X..', 'X..XXX..X..XX.', 'X..X.X..X..X..', 'XX.X.X..X..XXX']
def stamp(p, t):
    """LATE.  Here, there, and in the middle, and the floor shakes: be somewhere else, and off the ground is no better"""
    for x, t0 in ((26, 20), (102, 44), (64, 70)):
        k = t - t0
        if -13 <= k < 0: warn(p, x, t, 17)
        if 0 <= k < 26:                                                                     # what it says
            for j, l in enumerate(WORD):
                for i, ch in enumerate(l):
                    if ch == 'X' and (k < 18 or (i + j + k) % 3): p.v[FLOOR - 6 + j, x - 7 + i] = LT
        if not -9 <= k < 13: continue
        y = FLOOR - 1 if 0 <= k < 6 else -8 + (FLOOR + 7) * sm((k + 9) / 9) ** 2 if k < 0 else FLOOR - 1 - (k - 5) * 9; F = (Y < FLOOR) & (X > 3) & (X < 124)
        m = rect(x - 17, y - 8, x + 18, y) & F; p.solid(m, MD, CH & (X > x + 8)); p.v[rect(x - 17, y - 2, x + 18, y) & F] = HOT; p.v[rect(x - 17, y - 8, x + 18, y - 7) & F] = LT; h = (rect(x - 3, y - 18, x + 4, y - 8) | ell(x, y - 20, 6.5, 5)) & F; p.solid(h, LT, CH & (X > x + 1)); hand(p, x, y - 21, 1, 2, t)
        if -4 <= k < 6: p.hurt(x - 17, max(0, y - 20), x + 17, min(FLOOR, y))
        if k == 0: p.fx = 9; p.shake = 1
        if k == 1: p.shake = 1
def rain(p, t):
    """upwards, as they do here: off the floor, and past you.  Between them there is room"""
    for i, (x, t0) in enumerate(((14, 14), (62, 14), (110, 14), (38, 36), (86, 36), (50, 58), (74, 58))):
        k = t - t0
        if -13 <= k < 0: warn(p, x, t, 9)
        for j in range(3):
            n = k - j * 5
            if 0 <= n < 24:
                y = FLOOR - 5 - n * 2.5; y > -6 and book(p, x + 2 * math.sin(n * .4 + j), y, 8, .5 + .5 * math.sin(n * .9 + j * 2))
        if 0 <= k < 30: lo = FLOOR - max(0, k - 10) * 2.5; hi = FLOOR - 7 - k * 2.5; lo > max(0, hi) and p.hurt(x - 8, max(0, hi), x + 8, lo)
        if k == 0: p.fx = 17
CLIPS = dict(
    awake=(96, [(0, dict(IDLE, eye=0, mad=0, hands=0, y=27)), (20, dict(eye=0)), (26, dict(eye=1)), (36, dict(look=-2)), (46, dict(look=2)), (54, dict(look=0, mad=0, pull=0)), (60, dict(pull=1, down=0)), (68, dict(pull=1, down=1.2)), (74, dict(pull=0, down=0, mad=.6, hands=0)), (76, dict(jaw=5, hands=1, y=23, lean=1.5)), (86, dict(jaw=5, lean=-1.5)), (95, dict(IDLE))]),
    idle=(72, [(0, IDLE), (14, dict(x=58, y=29, look=-1.6, lean=-1.5)), (30, dict(x=58, y=30, look=1.6, pull=.8)), (38, dict(pull=0, x=64, y=27)), (50, dict(x=70, y=30, lean=1.5)), (62, dict(x=69, y=29, look=-1.6, lean=.5)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(x=70, y=20, jaw=6, eye=.4, mad=-1, lean=5, pull=1.4, ly=20, ry=20)), (9, dict(x=60, y=23, jaw=3, eye=1, lean=-4)), (15, dict(x=66, y=25, lean=2, jaw=1, pull=.6)), (23, dict(IDLE))]),
    dead=(144, [(0, dict(IDLE)), (5, dict(y=19, jaw=6, mad=-1, lean=5, pull=1.4)), (14, dict(y=23, lean=-5, pull=.4)), (24, dict(y=20, lean=5, pull=1.4, look=-2)), (34, dict(y=24, lean=-4, pull=.4, look=2)), (44, dict(y=22, lean=3, pull=1.4, look=0, jaw=4)), (60, dict(eye=1, jaw=2, lean=0, ly=44, ry=44, y=27)), (74, dict(eye=.4)), (82, dict(eye=0, jaw=0, pull=0)), (143, dict(eye=0, y=27, ly=74, ry=74))]),
    drawers=(96, [(0, dict(IDLE)), (8, dict(ly=8, ry=8, y=24, mad=1, jaw=2)), (34, dict(jaw=2, down=1)), (52, dict(jaw=2, down=0)), (82, dict(ly=8, ry=8, jaw=2)), (95, dict(IDLE))]),
    finger=(120, [(0, dict(IDLE)), (7, dict(ly=-14, look=-2, y=26)), (54, dict(look=2)), (62, dict(look=-2)), (92, dict(look=2)), (102, dict(ly=-14, look=0)), (119, dict(IDLE))]),
    cards=(120, [(0, dict(IDLE)), (10, dict(jaw=6, y=30, down=1, pull=1)), (40, dict(jaw=6, look=-1.5, y=30)), (68, dict(jaw=6, look=1.5, y=30, pull=1)), (84, dict(jaw=0, pull=0, down=0)), (119, dict(IDLE))]),
    stamp=(96, [(0, dict(IDLE)), (9, dict(ry=-16, y=26, look=-2)), (32, dict(look=2)), (56, dict(look=0, down=0)), (62, dict(down=-1.4, y=30)), (84, dict(ry=-16, y=29, down=0)), (95, dict(IDLE))]),
    rain=(96, [(0, dict(IDLE)), (9, dict(ly=12, ry=12, y=20, jaw=3, down=-1.4)), (72, dict(ly=12, ry=12, y=21, jaw=3, down=-1.4)), (95, dict(IDLE))]))
FX = dict(awake={26: 12, 60: 16, 74: 12, 78: 24}, hurt={0: 4}, dead={1: 6, 14: 16, 24: 16, 34: 16, 44: 16, 60: 26, 74: 26, 92: 17, 108: 26, 122: 15}, drawers={6: 12}, finger={6: 12}, cards={8: 24}, stamp={6: 12}, rain={6: 24}); SHAKE = dict(dead=((14, 16), (24, 26), (34, 36)))
def clip(c):
    n, keys = CLIPS[c]; assert n % 24 == 0, c; o = []
    for t, q in enumerate(play(keys, n)):
        q = {**IDLE, **q}; p = Pic(t); b = PI2 * t / 24; x, y = q['x'], q['y'] + .7 * math.cos(b)
        if c == 'awake' and t < 24: y = q['y']
        if c == 'stamp' and 56 <= t < 84: x += 0                                            # (he stamps himself last)
        face(p, x, y, q, t)
        if q['hands'] > .5:
            q['ly'] > -12 and hand(p, q['lx'], q['ly'] + 1.2 * math.sin(b), 1, 2 if c == 'drawers' else 0, t); q['ry'] > -12 and hand(p, q['rx'], q['ry'] - 1.2 * math.sin(b), -1, 2 if c == 'drawers' else 0, t)
        D.planks(p.v)
        if c == 'drawers': drawers(p, t, q)
        if c in ('finger', 'cards', 'stamp', 'rain'): dict(finger=finger, cards=cards, stamp=stamp, rain=rain)[c](p, t)
        if c == 'dead':
            p.weak = None; p.harm = []
            for i in range(26):                                                             # every card there is, and hers among them
                k = t - 40 - i * 2.6
                if not 0 <= k < 44: continue
                a = i * 2.4; xx = 64 + 46 * math.sin(a) * min(1, k / 14) + 4 * math.sin(k * .3 + i); yy = 26 - 20 * math.sin(min(1, k / 14) * 1.6) + max(0, k - 14) * 1.5; m = (seg(xx - 4, yy + math.sin(k * .3 + i) * 1.6, xx + 4, yy - math.sin(k * .3 + i) * 1.6, 4)) & (Y < FLOOR) & (X > 3) & (X < 124); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT if i % 6 else HOT
            for i in range(int(max(0, min(26, (t - 72) / 2.2)))): z = 10 + (i * 37) % 108; m = rect(z - 4, FLOOR - 1 - i % 3, z + 5, FLOOR - i % 3); p.v[m] = LT if i % 3 else MD
            t > 128 and p.v.__setitem__(((X * 7 + Y * 13) % 16 < (t - 128) * 1.2) & (Y != FLOOR), DK)
        if c == 'awake' and t < 84: p.weak = None
        if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
        p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(p.shake or any(a <= t < b_ for a, b_ in SHAKE.get(c, ()))); o.append(p)
    return o
def build():
    from multiprocessing import Pool
    with Pool(5) as p: return dict(zip(CLIPS, p.map(clip, CLIPS, 1)))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('index', build())
