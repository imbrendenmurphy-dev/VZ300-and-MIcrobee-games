"""The Ossuary, guardian of the Catacombs: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/ossuary.py -> build/ossuary.npz, .png
Forty thousand dead, tidily put away, and one heart among them that never stopped.  They have made it a cage of ribs, with three skulls to look out; for anything else they need they take themselves apart: a serpent of backbones, a wave of ribs, two walls.
Its heart beats every 12 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 104; LEDGES = [(2, 9, 8), (24, 9, 30)]
def wall():
    """shelves of skulls, going back a long way into the dark"""
    v = np.full((H, W), DK, np.uint8)
    for r, y in enumerate((4, 15, 26, 37, 48)):
        for x in range(8 + r % 2 * 5, 124, 11):
            if RND[y, x] > .8: continue
            m = ell(x, y - 1, 4, 3) & (QT | ((Y < y - 2) & CH)); v[m] = MD; v[y - 1, [x - 2, x + 2]] = DK
        v[y + 4, 4:124] = MD; v[y + 4, 4:124:3] = DK
    for x in (42, 86): m = rect(x - 3, 0, x + 4, FLOOR); v[m] = DK; v[m & (X < x - 2)] = MD; v[m & (X > x + 2)] = MD
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    for x0, y, x1 in LEDGES: v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = DK; v[y * 4, x0 * 4:x1 * 4] = LT; v[y * 4 + 1, x0 * 4:x1 * 4] = MD; v[y * 4 + 2, x0 * 4:x1 * 4:2] = MD
    return v
WALL = wall()
class Pic(O.Pic):
    def __init__(s): s.v = WALL.copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0
    def bone(s, m, c=LT):
        m = m & (Y < FLOOR); s.v[grow(m) & (Y < FLOOR)] = DK; s.v[m] = c
def femur(p, ax, ay, bx, by, w=2.6):
    """a long bone, a knob at each end"""
    d = max(1e-3, math.hypot(bx - ax, (by - ay) * 1.5)); nx, ny = -(by - ay) * 1.5 / d, (bx - ax) / d / 1.5; m = seg(ax, ay, bx, by, w)
    for x, y in ((ax, ay), (bx, by)):
        for k in (-1, 1): m |= ell(x + k * nx * w * .7, y + k * ny * w * .7, w * .75, w * .55)
    p.bone(m)
def skull(p, x, y, r, jaw=0., eye=1., look=0.):
    """r dots from its middle to its ear"""
    k = r / 9; p.bone(ell(x, y + 6.2 * k + jaw, 5 * k, 2.4 * k)); m = ell(x, y - .5 * k, r, 6.6 * k) | (np.abs(X - x) < 5.6 * k) & (Y > y) & (Y < y + 6 * k); p.solid(m & (Y < FLOOR), LT, CH & (X > x + r * .55))
    for s in (-1, 1):
        p.v[ell(x + s * 3.9 * k + look * .4, y + .3 * k, 2.7 * k, 2 * k)] = DK
        if eye > .3 and r > 5: p.v[ell(x + s * 3.9 * k + look, y + .5 * k, 1.2 * k, 1. * k * eye)] = HOT
    p.v[ell(x + look * .3, y + 3.3 * k, 1. * k, .9 * k)] = DK
    if r > 5: p.v[rect(x - 4 * k, y + 5 * k, x + 4.6 * k, y + 5.8 * k + jaw) & ((X.astype(int) % 2 == 0) | (Y > y + 5.6 * k))] = DK
IDLE = dict(x=64., y=22., open=0., jaw=0., look=0., lx=36., ly=30., rx=92., ry=30., up=0., away=0., eye=1.)
def body(p, q, t):
    """a backbone from the vault, three skulls on it, the ribs, the heart, two arms"""
    b = 2 * math.pi * t / 24; x, y, o = q['x'] + 1.2 * math.sin(b), q['y'] + .7 * math.cos(b), q['open']; h = 1 if t % 12 < 3 else 0
    for i in range(14):                                                                     # the backbone, up into the dark
        vy = y - 10 - i * 4; vx = x + (64 - x) * i / 13
        if vy > -3: p.bone(ell(vx, vy, 3.4, 1.5) | seg(vx - 5, vy, vx + 5, vy, 1.3))
    for s, hx, hy in ((-1, q['lx'], q['ly']), (1, q['rx'], q['ry'])):                    # arms, of whatever was the right length
        a = (x + s * 15, y - 6); e = ((a[0] + hx) / 2 + s * 8, (a[1] + hy) / 2 - 4); femur(p, *a, *e, 3); femur(p, *e, hx, hy, 2.6); p.solid(ell(hx, hy + 2, 4.4, 3.2) & (Y < FLOOR), LT, CH & (Y > hy + 2))
        for i in (-1, 0, 1): p.bone(seg(hx + i * 3, hy + 4, hx + i * 4.4, hy + 9, 1.6))
    m = ell(x, y + 7, 17, 14) & (Y < FLOOR); p.v[grow(m)] = DK; g = o * 7                      # the cage: dark inside
    hr = 7 + h; k = ell(x - 2.4, y + 5, hr * .62, hr * .5) | ell(x + 2.4, y + 5, hr * .62, hr * .5) | (np.abs(X - x) < hr * (1 - (Y - y - 5) / (hr * 1.05))) & (Y >= y + 5) & (Y < y + 5 + hr); p.v[k] = HOT; p.v[ell(x - 3, y + 4, 1.4, 1)] = LT; p.v[k & (np.abs(X - x - 3 - (Y - y - 5) * .5) < .6)] = DK
    p.v[seg(x + 1, y + 1, x + 2, y - 7, 2.4)] = HOT
    for i in range(6):                                                                      # and the ribs over it; they open like hands
        ry = y - 4 + i * 4.2; rw = (13, 16, 17.5, 17, 15, 11.5)[i]
        for s in (-1, 1):
            m = np.zeros((H, W), bool)
            for j in range(6):
                f = lambda u: (x + s * (g * (.55 + .45 * u) + rw * math.sin(u * 1.62 + .08) if u else g * 1.1 + 1.5), ry + 2.6 * math.sin(u * 3.1) - u * 3.4)
                m |= seg(*f(j / 6), *f((j + 1) / 6), 2.1)
            p.v[grow(m) & (Y < FLOOR) & (p.v != HOT)] = DK; p.v[m & (Y < FLOOR)] = LT if i % 2 == 0 else MD; p.v[m & (Y < FLOOR) & (np.abs(X - x) > 13)] = MD
    if o < .4: p.bone(rect(x - 1.5, y - 5, x + 2.5, y + 18))
    for s, r, dy in ((-1, 6.5, -11), (1, 6.5, -11), (0, 9, -14)): skull(p, x + s * 13, y + dy - (s != 0) * math.sin(b + s) * .8, r, q['jaw'] * (1 if s == 0 else .4), q['eye'], q['look'])
    if o > .6 and q['away'] < .5: p.hit(x - 12, y - 5, x + 12, y + 17)
def vert(p, x, y, a, r=4.6):
    """one piece of a serpent"""
    c, s = math.cos(a), math.sin(a); p.solid(ell(x, y, r, r * .72) & (Y < FLOOR), LT, CH & (Y > y + 1))
    for k in (-1, 1): p.bone(seg(x, y, x - k * s * (r + 4) - c * 2, y + k * c * (r + 3) / 1.5, 1.7), MD)
def serpent(p, t):
    """up through the floor, over, and down again: under the arch it is quite safe"""
    for t0, xa, xb in ((16, 20, 104), (62, 112, 28)):
        k = t - t0
        if -14 <= k < 6: warn(p, xa, t, 8)
        if -4 <= k < 16: warn(p, xb, t, 8)
        if not 0 <= k < 38: continue
        L = []
        for i in range(17):
            u = k / 20 - i * .053
            if 0 <= u <= 1: a = math.pi * u; L.append((xa + (xb - xa) * (1 - math.cos(a)) / 2, FLOOR + 2 - 46 * math.sin(a) ** .8 if 0 < a < math.pi else FLOOR + 2, i, (1 if xb > xa else -1)))
        for x, y, i, s in reversed(L):
            if i: vert(p, x, y, math.atan2(-math.cos(math.pi * abs(x - xa) / abs(xb - xa)) * 1.4, s))
            else: skull(p, x, y, 8, 3 * (t % 4 < 2), 1, s * 1.5)
        for x0, x1 in ((xa - 9, xa + 10), (xb - 9, xb + 10)):
            w = [y for x, y, _, _ in L if x0 - 3 <= x <= x1 + 3 and y < FLOOR]
            if w: p.hurt(x0 + 2, max(8, min(w)), x1 - 2, FLOOR)
        top = [(x, y) for x, y, _, _ in L if min(xa, xb) + 12 < x < max(xa, xb) - 12]
        if top: p.hurt(min(x for x, _ in top), min(y for _, y in top) - 3, max(x for x, _ in top), 20)
        if k == 1: p.fx = 9
        if k == 20: p.fx = 12
def wave(p, t):
    """ribs through the floor, one after another, from the middle or from the ends: jump it"""
    for t0, out in ((14, 1), (52, 0)):
        k = t - t0
        if -10 <= k < 0: warn(p, 64, t, 7) if out else (warn(p, 10, t, 6), warn(p, 118, t, 6))
        for s in (-1, 1):
            hs = []
            for i in range(10):
                j = k - i * 3
                if not 0 <= j < 9: continue
                d = 4 + i * 6; x = 64 + s * (d if out else 62 - d); h = 15 * math.sin(math.pi * (j + 1) / 10); p.bone(seg(x, FLOOR, x + s * (3 if out else -3), FLOOR - h, 3.2) | seg(x + s * (3 if out else -3), FLOOR - h, x + s * (8 if out else -8), FLOOR - h - 3, 1.8)); hs += [(x, h)] * (h > 7)
            if hs: p.hurt(min(x for x, _ in hs) - 3, FLOOR - 11, max(x for x, _ in hs) + 4, FLOOR)
        if 0 <= k < 30 and k % 9 == 0: p.fx = 16
def walls(p, t):
    """the shelves come in from both sides.  In the middle there is room; and there is the heart"""
    if t < 10 or t > 88: return
    r = sm((t - 22) / 22) if t < 62 else 1 - sm((t - 62) / 20); d = -2 + 40 * r; j = (t % 4 < 2) if t < 22 else 0
    if t < 40 and t % 4 < 2: p.v[FLOOR - 1:FLOOR + 1, 4:42] = HOT; p.v[FLOOR - 1:FLOOR + 1, 86:124] = HOT
    for s in (-1, 1):
        e = d + 3 * j; m = ((X < 4 + e) if s < 0 else (X > 123 - e)) & (Y < FLOOR) & (Y > 3); p.v[m] = DK
        for r_, y in enumerate(range(8, 52, 10)):
            for i in range(5):
                x = (4 + e - 6 - i * 11) if s < 0 else (123 - e + 6 + i * 11)
                if -6 < x < 134: skull(p, x, y, 5.5, 0, 0)
            f = (Y == y + 5) & m; p.v[f] = MD
        if e > 3: x = 4 + e if s < 0 else 123 - e; p.v[(np.abs(X - x) < 1) & (Y > 3) & (Y < FLOOR)] = LT
        if d > 4: p.hurt(3, 8, 3 + d, FLOOR) if s < 0 else p.hurt(124 - d, 8, 125, FLOOR)
    if t in (22, 34, 44, 62): p.fx = 12 if t != 44 else 9
def club(p, t):
    """thighbones, thrown to come back: low going, high coming"""
    for t0, s in ((14, 1), (50, -1)):
        k = t - t0
        if -10 <= k < 4 and t % 4 < 2: p.v[(np.abs(Y - 47) < 1) & (X % 8 < 4) & ((X > 74) if s > 0 else (X < 54)) & (X > 4) & (X < 124)] = HOT; p.v[(np.abs(Y - 47) < 1) & (X % 8 < 4) & ((X < 54) if s > 0 else (X > 74)) & (X > 4) & (X < 124)] = HOT
        if not 0 <= k < 36: continue
        a = math.pi * k / 18                                                                 # a ring: down on one side, along the floor to the other wall, and back overhead
        u = k / 36; x = 64 + s * 52 * math.sin(2 * math.pi * u); y = 47 if u < .25 or u >= .75 else 30; y = 47 if .02 < u < .22 else 47 - 17 * sm((u - .22) / .08) if u < .5 else 30 if u < .7 else 30 + 17 * sm((u - .7) / .08); r = k * 1.1; femur(p, x - 9 * math.cos(r), y - 4 * math.sin(r), x + 9 * math.cos(r), y + 4 * math.sin(r), 3.6)
        p.hurt(x - 8, y - 4, x + 9, y + 4)
        if k % 9 == 0: p.fx = 2
def bounce(p, t):
    """three heads, after her: they bounce, and between two bounces there is a way under"""
    for i, (t0, xa, v) in enumerate(((14, 30, 1), (34, 98, -1), (54, 30, 1))):
        k = t - t0
        if -10 <= k < 0: warn(p, xa, t, 6)
        if not 0 <= k < 40: continue
        fall = 9.
        if k < fall: x, y = xa, 4 + 42 * (k / fall) ** 2
        else: u = (k - fall) % 16 / 16; x = xa + v * (k - fall) * 3; y = 46 - 26 * 4 * u * (1 - u)
        if not -8 < x < 136: continue
        skull(p, x, y, 7.5, 2 * (t % 6 < 3), 1, v * 1.5); p.hurt(x - 6, y - 5, x + 6, y + 6)
        if k >= fall and (k - fall) % 16 == 0: p.fx = 9
ARMS = dict(lx=36, ly=30, rx=92, ry=30)
CLIPS = dict(
    awake=(72, [(0, dict(IDLE, y=-34, eye=0)), (18, dict(y=-34, eye=0)), (38, dict(y=24)), (44, dict(y=20)), (50, dict(eye=0)), (54, dict(eye=1, look=-2)), (60, dict(look=2, jaw=3)), (71, dict(IDLE))]),
    idle=(72, [(0, IDLE), (10, dict(open=0)), (18, dict(y=28, open=1, x=58, look=-2, lx=26, rx=94)), (38, dict(y=30, x=70, look=2, open=1, lx=34, rx=104)), (54, dict(y=28, open=1, x=64, look=0)), (64, dict(open=0)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE, open=1)), (3, dict(x=70, y=16, jaw=5, open=1, lx=26, ly=16, rx=108, ry=16)), (10, dict(x=58, y=18, jaw=4, open=.3)), (16, dict(x=66, jaw=1)), (23, dict(IDLE))]),
    dead=(120, [(0, dict(IDLE)), (5, dict(y=14, jaw=6, open=1, lx=20, ly=12, rx=108, ry=12)), (24, dict(x=70, y=18, open=1)), (40, dict(x=58, y=22, jaw=5, open=1.3)), (52, dict(x=64, y=26, open=1.6, eye=0, jaw=2)), (119, dict(y=26, open=1.6))]),
    serpent=(120, [(0, dict(IDLE)), (12, dict(y=14, ly=16, ry=16, lx=30, rx=98, jaw=3)), (40, dict(y=20, open=0, jaw=1)), (50, dict(y=27, open=1)), (58, dict(y=27, open=1)), (64, dict(y=16, open=0)), (98, dict(y=26, open=1)), (110, dict(y=26, open=1)), (119, dict(IDLE))]),
    wave=(96, [(0, dict(IDLE)), (8, dict(y=12, ly=14, ry=14)), (14, dict(y=22, lx=48, rx=80, ly=32, ry=32, jaw=4)), (30, dict(y=24, open=1, jaw=1)), (44, dict(open=1, y=24)), (48, dict(y=13, lx=20, rx=108, ly=16, ry=16, open=0)), (54, dict(y=20, lx=20, rx=108, ly=32, ry=32)), (68, dict(y=27, open=1)), (84, dict(y=27, open=1)), (95, dict(IDLE))]),
    walls=(96, [(0, dict(IDLE)), (12, dict(lx=16, ly=18, rx=112, ry=18, y=16, jaw=3)), (24, dict(lx=16, rx=112, open=0)), (42, dict(lx=46, rx=82, ly=30, ry=30, y=24, open=1, jaw=0)), (66, dict(y=26, open=1, lx=46, rx=82)), (78, dict(open=0)), (95, dict(IDLE))]),
    club=(96, [(0, dict(IDLE)), (10, dict(y=14, lx=30, ly=18, rx=98, ry=14, jaw=1)), (14, dict(rx=84, ry=34)), (24, dict(y=18, open=0)), (34, dict(y=26, open=1)), (46, dict(open=1, y=26, lx=30, ly=14)), (50, dict(lx=44, ly=34, open=0)), (62, dict(y=20)), (72, dict(open=1, y=27)), (86, dict(open=1, y=27)), (95, dict(IDLE))]),
    bounce=(120, [(0, dict(IDLE)), (10, dict(y=13, jaw=6, lx=24, ly=18, rx=104, ry=18)), (24, dict(y=18, jaw=4, open=0)), (44, dict(y=26, open=1, jaw=1)), (60, dict(open=1, y=28, x=68)), (80, dict(open=1, y=28, x=60)), (104, dict(open=1, y=26, x=64)), (119, dict(IDLE))]))
FX = dict(awake={18: 12, 38: 9, 56: 12}, hurt={0: 4}, dead={1: 6, 16: 12, 28: 12, 40: 12, 52: 9, 60: 4, 70: 9, 82: 9}, serpent={6: 12}, wave={4: 12, 44: 12}, walls={6: 17}, club={6: 12}, bounce={6: 20}); SHAKE = dict(awake=((38, 42),), walls=((12, 22), (44, 47)), serpent=((16, 20), (62, 66)), dead=((52, 60), (70, 74), (82, 85)))
def clip(c):
    for n, keys in (CLIPS[c],):
        assert n % 24 == 0, c; o = []
        for t, q in enumerate(play(keys, n)):
            q = {**IDLE, **q}; p = Pic()
            if c == 'dead' and t >= 52:                                                       # everybody goes home
                h = max(0, 1 - (t - 52) / 40)
                for i in range(46):
                    a, b_, k = (i * 37 % 100) / 100, (i * 61 % 100) / 100, t - 52 - (i % 9); x0, y0 = 64 + (a - .5) * 40, 8 + b_ * 34; x = x0 + (a - .5) * max(0, k) * 2.6; y = min(FLOOR - 2 - (i % 4) * 2.5 * (1 - abs(x - 64) / 70), y0 + .12 * max(0, k) ** 2 - .8 * max(0, k))
                    if 3 < x < 124: skull(p, x, y, 5.2 if i % 3 else 7.5, 0, 0) if i % 2 else femur(p, x - 6, y - (2 if y < 46 else 0), x + 6, y, 2.4)
                if t < 84: r = 7 * h + 1 + (t % 12 < 3); p.v[grow(ell(64, 31, r + 1, r * .8 + 1))] = DK; p.v[ell(62, 30, r * .6, r * .5) | ell(66, 30, r * .6, r * .5) | ell(64, 32.5, r * .6, r * .6)] = HOT
            else: body(p, q, t)
            {'serpent': serpent, 'wave': wave, 'walls': walls, 'club': club, 'bounce': bounce}.get(c, lambda *a: 0)(p, t)
            if c == 'awake' and t < 62: p.weak = None
            if c == 'dead':
                p.weak = None; p.harm = []
                if t > 104: p.v[((X * 7 + Y * 13) % 16 < (t - 104) * 1.2) & (Y != FLOOR)] = DK
            if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
            p.harm = p.harm[:5]; p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(any(a <= t < b for a, b in SHAKE.get(c, ()))); o.append(p)
        return o
def build():
    from multiprocessing import Pool
    with Pool(5) as p: return dict(zip(CLIPS, p.map(clip, CLIPS, 1)))
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('ossuary', build())
