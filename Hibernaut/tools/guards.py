"""The six guardians: every clip of every fight as pictures of 128 x 56 dots, each with its own hit boxes; the shapes in the ice; and the films at the beginning and the end.
py tools/guards.py [0-5, 6 = films] -> build/guard<n>.npz, build/guard<n>.png
A clip is a list of (picture, what changes): everything between is worked out.  All clips begin and end in the same pose, so any can follow any.
Boxes: weak (one, where shots hurt it), harm (up to 5).  x0, y0, x1, y1 in dots of the view."""
import numpy as np, math, os, sys
from PIL import Image, ImageDraw
import paint as P, sprites as S
from paint import PAL, edge, grow
W, H, FLOOR = 128, 56, 52
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); CH = (X + Y) % 2 == 0; QT = (Y % 2 == 0) & ((X + Y % 4) % 4 == 0); RND = np.random.RandomState(3).rand(H, W)
def sm(t): t = min(1., max(0., t)); return t * t * (3 - 2 * t)
def poly(p): i = Image.new('1', (W, H)); ImageDraw.Draw(i).polygon([(int(round(a)), int(round(b))) for a, b in p], fill=1); return np.array(i)
def ell(x, y, a, b): return ((X - x) / max(a, .1)) ** 2 + ((Y - y) / max(b, .1)) ** 2 < 1
def seg(ax, ay, bx, by, w):                                                              # a limb, w dots thick
    px, py, qx, qy = X - ax, (Y - ay) * 1.5, bx - ax, (by - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); return np.hypot(px - t * qx, py - t * qy) < w / 2
def rect(x0, y0, x1, y1): return (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
class Pic:
    def __init__(s, back): s.v = back.copy(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0; s.mask = np.zeros((H, W), bool)
    def solid(s, m, light=0, shade=None, rim=True):
        """a body: a dark line round it, light from above on the left"""
        s.v[grow(m)] = 2; s.v[m] = light
        if shade is not None: s.v[m & shade] = 2
        if rim: e = m & ~np.vstack([np.zeros((1, W), bool), m[:-1]]); s.v[e] = 1 - light
        s.mask |= m
    def put(s, m, c): s.v[m] = c
    def eye(s, x, y, a, o, look=0):
        s.v[grow(ell(x, y, a, a * .67))] = 2; m = ell(x, y, a, max(.3, a * .67 * o)); s.v[m] = 3
        if o > .3: s.v[ell(x + look, y, a * .3, a * .42 * o)] = 1
    def hurt(s, x0, y0, x1, y1):
        x0, y0, x1, y1 = [int(round(q)) for q in (max(0, x0), max(0, y0), min(127, x1), min(FLOOR, y1))]
        if x1 > x0 and y1 > y0: s.harm.append((x0, y0, x1, y1))
    def hit(s, x0, y0, x1, y1): s.weak = tuple(int(min(127, max(0, round(q)))) for q in (x0, y0, x1, y1))
def play(keys, n=None):
    """-> the values at each picture"""
    n = n or keys[-1][0]; names = {k for _, d in keys for k in d}; out = []; tr = {k: [(t, d[k]) for t, d in keys if k in d] for k in names}
    for t in range(n):
        q = {}
        for k, l in tr.items():
            a = l[0]
            for b in l:
                if b[0] <= t: a = b
            nx = [b for b in l if b[0] > t]; q[k] = a[1] if not nx or t < a[0] else a[1] + (nx[0][1] - a[1]) * sm((t - a[0]) / (nx[0][0] - a[0]))
        out.append(q)
    return out
def ledge(v, x0, y, x1): v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = 2; v[y * 4, x0 * 4:x1 * 4] = 1; v[y * 4 + 1, x0 * 4:x1 * 4] = 0; v[y * 4 + 2, x0 * 4:x1 * 4:2] = 0
def backdrop(n, look, ledges, cold=False):
    import ark; full = np.full((P.H, P.W), 2, np.uint8); ark.BACK[n](full, not cold, None, np.random.RandomState(12 + n)); v = full[look[1]:look[1] + H, look[0]:look[0] + W].copy()
    if not cold: v[v == 1] = 0; v[v == 3] = 0; v[(v == 0) & ~(QT | (RND > .75))] = 2
    else: v[(v == 0) & (RND > .3) & (np.arange(H)[:, None] < 40) & False] = 2
    v[FLOOR:] = 2; v[FLOOR] = 1; v[FLOOR + 1:][CH[FLOOR + 1:]] = 0; v[:FLOOR, :4] = 2; v[:FLOOR, 124:] = 2; v[:FLOOR, 3] = v[:FLOOR, 124] = 0
    for l in ledges: ledge(v, *l)
    return v
def drop(p, x, y, r=4):                                                                  # something that falls: red, a light rim
    m = ell(x, y, r, r * .8); p.v[grow(m)] = 2; p.v[m] = 3; p.v[m & (Y < y - 1)] = 1; p.hurt(x - r + 1, y - r * .8 + 1, x + r - 1, y + r * .8)
def warn(p, x, t):                                                                       # where it will come down: a light on the floor that blinks
    if t % 6 < 3: p.v[FLOOR - 1, max(4, int(x) - 5):int(x) + 6] = 3; p.v[FLOOR, max(4, int(x) - 5):int(x) + 6] = 3
def rain(p, t, at, start, gap, v=3.5, r=4):
    for i, x in enumerate(at):
        k = t - start - i * gap
        if -14 <= k < 0: warn(p, x, t)
        elif 0 <= k and k * v - 4 < FLOOR: drop(p, x, k * v - 4, r)
        elif 0 <= k * v - 4 - FLOOR < 10:
            for j in (-1, 1): q = k * v - 4 - FLOOR; p.v[rect(x + j * q - 1, FLOOR - 4 + q * .2, x + j * q + 1, FLOOR - 2 + q * .2)] = 3
# ================================================================ Old Mother
class Mother:
    name = 'OLD MOTHER'; reg = 0; look = (480, 46); ledges = [(1, 7, 8), (10, 10, 15)]; hp = 26; n = 4
    idle = dict(x=94., y=22., jaw=1., eye=1., tail=-40., k=1.45, roar=0.)
    def draw(s, p, q, t):
        k = q['k']; wave = 1.4 * math.sin(t * 2 * math.pi / 32); cx, cy = q['x'], q['y'] + 1.2 * math.sin(t * 2 * math.pi / 32); b = P.beast(W, H, cx, cy, k, q['jaw'], wave)
        up = Y < b['at'][1]; p.solid(b['body'], 0, CH & ~b['ribs']); p.v[b['ribs'] & edge(b['ribs'])] = 1; p.solid(b['head'], 0, CH & (Y > b['at'][1] + 9 * k), rim=False); p.v[b['head'] & up & CH] = 1; p.v[edge(b['head'])] = 1; p.v[b['throat'] & (q['jaw'] > 2)] = 3; p.v[b['teeth']] = 1; p.mask |= b['teeth']
        ex, ey = b['at']; p.eye(ex, ey, 3.6 * k, q['eye'], -1.2 * k)
        if q['eye'] > .6: p.hit(ex - 5 * k, ey - 4 * k, ex + 5 * k, ey + 4 * k)
        if q['jaw'] > 3 or q['x'] < 84: p.hurt(cx - 25 * k, cy - 3 * k, cx + 4 * k, cy + 13 * k)
        if q['tail'] > -20:                                                              # her tail comes along the floor
            x = q['tail']
            for i in range(5): m = ell(x + i * 9, FLOOR + 1, 7, 10 - i * 1.4); p.solid(m & (Y < FLOOR), 0, CH & (Y > FLOOR - 5)); p.v[m & (Y < FLOOR) & (np.abs(X - x - i * 9) < 1.5)] = 3
            p.hurt(x - 4, FLOOR - 8, x + 40, FLOOR)
        if q['roar'] > .3:
            for i in range(4): a = ((t * 2 + i * 9) % 36) / 36; m = np.abs(np.hypot((X - cx + 20 * k) / 1.5, Y - cy - 6) - 8 - 40 * a) < .8; p.v[m & (X < cx - 14 * k) & (np.abs(Y - cy - 6) < 20)] = 1
    clips = dict(
        jaws=[(0, dict(x=94, y=22, jaw=1)), (14, dict(x=102, y=16, jaw=5, fx=12)), (22, dict(x=102, y=16, jaw=6)), (31, dict(x=52, y=34, jaw=6.5, shake=1)), (35, dict(x=48, y=36, jaw=0, fx=9)), (44, dict(x=48, y=36, jaw=0, shake=0)), (62, dict(x=94, y=22, jaw=1))],
        tail=[(0, dict(tail=140, y=22, eye=1)), (12, dict(y=18, tail=140, fx=12)), (13, dict(tail=136)), (45, dict(tail=-46, y=18)), (46, dict(tail=-46)), (56, dict(y=22))],
        stones=[(0, dict(jaw=1, roar=0)), (10, dict(jaw=6, roar=1, fx=9, shake=1)), (40, dict(jaw=6, roar=1, shake=1)), (50, dict(jaw=1, roar=0, shake=0)), (84, dict(jaw=1))],
        twice=[(0, dict(x=94, y=22, jaw=1)), (12, dict(x=103, y=14, jaw=5, fx=12)), (21, dict(x=60, y=16, jaw=6.5)), (25, dict(x=56, y=17, jaw=0, fx=9, shake=1)), (36, dict(x=100, y=30, jaw=5, shake=0)), (46, dict(x=52, y=35, jaw=6.5, shake=1)), (50, dict(x=48, y=36, jaw=0, fx=9, shake=0)), (70, dict(x=94, y=22, jaw=1))])
    def extra(s, p, c, t):
        if c == 'stones': rain(p, t, (30, 84, 54, 14, 70, 40), 16, 9)
# ================================================================ the Gardener
class Gardener:
    name = 'THE GARDENER'; reg = 1; look = (740, 150); ledges = [(2, 9, 8), (24, 9, 30)]; hp = 40; n = 4
    idle = dict(x=64., y=12., eye=1., lx=34., ly=20., rx=94., ry=20., op=.5, saw=0., low=0.)
    def shears(s, p, sx, sy, x, y, op, danger):
        ex, ey = (sx + x) / 2 + (6 if x > sx else -6), min(sy, y) - 6
        for a in (seg(sx, sy, ex, ey, 5), seg(ex, ey, x, y, 4)): p.solid(a, 0, CH & (X % 4 < 2))
        p.solid(ell(ex, ey, 4, 3), 1)
        for j in (-1, 1): m = poly([(x + j, y - 1), (x + j * (3 + 7 * op), y + 7), (x + j * (1 + 4 * op), y + 15), (x, y + 5)]); p.solid(m, 1); p.v[edge(m) & (danger > 0)] = 3
        p.solid(ell(x, y, 3.4, 2.4), 0)
        if danger: p.hurt(x - 7 * op - 2, y, x + 7 * op + 2, y + 14)
    def draw(s, p, q, t):
        x, y = q['x'], q['y'] + 1.5 * math.sin(t * 2 * math.pi / 32); p.v[3, 4:124] = 0; p.v[4, 4:124] = 1; p.v[5, 4:124:3] = 0; p.solid(rect(x - 3, 4, x + 3, y), 0)
        s.shears(p, x - 14, y + 2, q['lx'], q['ly'], q['op'], q['ly'] > 27); s.shears(p, x + 14, y + 2, q['rx'], q['ry'], q['op'], q['ry'] > 27)
        m = ell(x, y + 4, 22, 13) & (Y < y + 9); p.solid(m, 0, CH & (Y > y + 2)); p.v[m & (np.abs(Y - y - 3) < .6)] = 1
        for i in range(5): m = ell(x - 16 + i * 8, y - 7 - (i % 2) * 2, 5, 4); p.solid(m, 0); p.v[ell(x - 16 + i * 8, y - 7 - (i % 2) * 2, 1.6, 1.1)] = 1        # (things grow on it)
        p.solid(ell(x, y + 9, 10, 7), 1); p.eye(x, y + 9, 7, q['eye'], 1.5 * math.sin(t * 2 * math.pi / 32))
        if q['eye'] > .6: p.hit(x - 8, y + 3, x + 8, y + 16)
        if q['saw'] > 0:                                                                 # a round blade that runs along the floor
            sx = q['saw']; a = np.arctan2((Y - FLOOR) * 1.5, X - sx) + t * .9; r = np.hypot(X - sx, (Y - FLOOR) * 1.5); m = (r < 12 + 3 * (np.sin(a * 8) > 0)) & (Y < FLOOR); p.solid(m, 1); p.v[m & (r > 9)] = 3; p.v[m & (np.abs(np.sin(a * 2)) < .3)] = 2; p.solid(seg(x + 8, y + 10, sx, FLOOR - 4, 3), 0); p.hurt(sx - 11, FLOOR - 8, sx + 11, FLOOR)
    clips = dict(
        stab=[(0, dict(lx=34, ly=20, rx=94, ry=20, op=.5)), (12, dict(lx=22, ly=8, op=1, fx=12)), (20, dict(lx=22, ly=8)), (24, dict(lx=22, ly=38, op=0, fx=3, shake=1)), (32, dict(lx=22, ly=38, shake=0, rx=104, ry=8, op=1)), (40, dict(lx=34, ly=20, rx=104, ry=8, op=1)), (44, dict(rx=104, ry=38, op=0, fx=3, shake=1)), (52, dict(rx=104, ry=38, shake=0)), (66, dict(lx=34, ly=20, rx=94, ry=20, op=.5))],
        middle=[(0, dict(lx=34, ly=20, rx=94, ry=20, op=.5)), (12, dict(lx=52, ly=9, rx=76, ry=9, op=1, fx=12)), (21, dict(lx=52, ly=9, rx=76, ry=9)), (25, dict(lx=52, ly=38, rx=76, ry=38, op=0, fx=9, shake=1)), (36, dict(lx=52, ly=38, rx=76, ry=38, shake=0)), (54, dict(lx=34, ly=20, rx=94, ry=20, op=.5))],
        mow=[(0, dict(saw=0, x=64)), (10, dict(x=74, fx=8, saw=0)), (11, dict(saw=136)), (12, dict(saw=136, x=74)), (46, dict(saw=-16, x=54)), (47, dict(saw=0)), (58, dict(x=64))],
        seeds=[(0, dict(y=12, eye=1)), (10, dict(y=8, fx=12)), (60, dict(y=8)), (82, dict(y=12))])
    def extra(s, p, c, t):
        if c == 'seeds': rain(p, t, (16, 28, 40, 112, 100, 88, 64), 14, 7, 3)
# ================================================================ the Shoal
_r = np.random.RandomState(8); FISH = _r.rand(260, 4)
class Shoal:
    name = 'THE SHOAL'; reg = 2; look = (600, 200); ledges = [(4, 9, 10), (22, 9, 28)]; hp = 40; n = 4
    idle = dict(ball=1., x=64., y=22., r=1., spear=0., sx=150., wall=0., gap=64., ring=0., rr=60., heart=1.)
    def draw(s, p, q, t):
        a, b, c, d = FISH.T; ang = a * 2 * np.pi + t * 2 * np.pi / 32 * (1 if True else 0) * np.where(b > .5, 1, 1); rad = np.sqrt(b)
        px = q['x'] + np.cos(ang) * (10 + 22 * rad) * q['r'] * 1.15; py = q['y'] + np.sin(ang + c) * (5 + 13 * rad) * q['r']; w = q['spear']                          # a ball ...
        if w > 0: sx, sy = q['sx'] + (a - .5) * 46, FLOOR - 7 + (b - .5) * 13 * (1 - np.abs(a - .4)); px, py = px + (sx - px) * w, py + (sy - py) * w
        w = q['wall']                                                                    # ... two walls with a way between
        if w > 0: wx = np.where(a < .5, q['gap'] - 17 - b * 60, q['gap'] + 17 + b * 60); wy = (c * 60 + t * 3 * (d + .5)) % 56 - 2; px, py = px + (wx - px) * w, py + (wy - py) * w
        w = q['ring']
        if w > 0: rx, ry = 64 + np.cos(ang) * (q['rr'] + 5 * c), 30 + np.sin(ang) * (q['rr'] * .62 + 4 * c); px, py = px + (rx - px) * w, py + (ry - py) * w
        if q['heart'] > .4:
            x, y = q['x'], q['y']; m = ell(x, y, 8, 5.5); p.v[grow(m)] = 2; p.v[m] = 3; p.v[ell(x - 1, y - 1, 3 + math.sin(t * 2 * math.pi / 16), 2)] = 1; p.hit(x - 9, y - 7, x + 9, y + 7)
        v = p.v; left = np.sin(ang) > 0
        for i in range(len(px)):
            x, y = int(px[i]), int(py[i])
            if not (4 <= x < 120 and 0 <= y < FLOOR): continue
            if q['heart'] > .4 and abs(x + 2 - q['x']) < 9 and abs(y - q['y']) < 6: continue
            col = 1 if d[i] > .6 else 0; v[y, x:x + 4] = col; v[max(0, y - 1), x + 1:x + 3] = col
            if y + 1 < FLOOR: v[y + 1, x:x + 4] = 2
            v[y, x + (3 if left[i] else 0)] = 3 if d[i] > .85 else col
            p.mask[y, x:x + 4] = True
        if q['spear'] > .8: p.v[ell(q['sx'] - 24, FLOOR - 7, 3, 2)] = 3; p.hurt(q['sx'] - 23, FLOOR - 11, q['sx'] + 20, FLOOR)
        if q['wall'] > .85: p.hurt(4, 0, q['gap'] - 18, FLOOR); p.hurt(q['gap'] + 18, 0, 124, FLOOR)
        if q['ring'] > .85 and q['rr'] < 58: r = q['rr']; p.hurt(4, 0, 64 - r + 4, FLOOR); p.hurt(64 + r - 4, 0, 124, FLOOR); p.hurt(4, 0, 124, 30 - r * .62 + 3)
        if q['ball'] > .5 and q['spear'] < .2 and q['wall'] < .2 and q['ring'] < .2 and q['y'] > 26: p.hurt(q['x'] - 26 * q['r'], q['y'] - 14 * q['r'], q['x'] + 26 * q['r'], q['y'] + 14 * q['r'])
    clips = dict(
        spear=[(0, dict(spear=0, sx=158, heart=1, r=1)), (14, dict(spear=1, sx=158, heart=0, fx=11)), (18, dict(sx=158)), (44, dict(sx=-34)), (45, dict(sx=-34, spear=1)), (62, dict(spear=0, heart=1))],
        gap=[(0, dict(wall=0, gap=34, heart=1)), (18, dict(wall=.8, heart=0, fx=11)), (24, dict(wall=1)), (34, dict(wall=1, gap=34)), (60, dict(gap=94, wall=1)), (64, dict(gap=94, wall=1)), (80, dict(wall=0, heart=1))],
        ring=[(0, dict(ring=0, rr=60, heart=1)), (18, dict(ring=1, rr=60, heart=0, fx=11)), (40, dict(rr=27, ring=1)), (56, dict(rr=27, ring=1)), (64, dict(rr=60, ring=1)), (80, dict(ring=0, heart=1))],
        dive=[(0, dict(x=64, y=22, r=1)), (12, dict(x=104, y=16, r=.7, fx=11)), (20, dict(x=104, y=16)), (28, dict(x=92, y=38, r=.7)), (50, dict(x=30, y=38, r=.7)), (58, dict(x=24, y=16)), (76, dict(x=64, y=22, r=1))])
    def extra(s, p, c, t): pass
# ================================================================ the Smelt
class Smelt:
    name = 'THE SMELT'; reg = 3; look = (840, 264); ledges = [(1, 10, 8), (10, 7, 16)]; hp = 44; n = 4
    idle = dict(x=94., y=20., door=1., l=0., r=0., wave=0., slag=0., lx=0.)
    def draw(s, p, q, t):
        x, y = q['x'], q['y'] + math.sin(t * 2 * math.pi / 16) * .8
        for i, (dx, lift) in enumerate(((-13, q['l']), (13, q['r']))):                   # two great legs
            fx, fy = x + dx * 1.25 + (q['lx'] if i == 0 else 0), FLOOR - 1 - lift; kx, ky = (x + dx + fx) / 2 + (-7 if i == 0 else 7), (y + 12 + fy) / 2 - 3
            for a in (seg(x + dx * .8, y + 10, kx, ky, 8), seg(kx, ky, fx, fy - 3, 7)): p.solid(a, 0, CH & (Y % 4 < 2))
            p.solid(ell(kx, ky, 5, 3.6), 1); m = poly([(fx - 11, fy), (fx - 8, fy - 6), (fx + 8, fy - 6), (fx + 11, fy)]); p.solid(m, 0); p.v[m & (Y > fy - 2)] = 3 if lift > 3 else 1
            if i == 0 and lift > 2: p.hurt(fx - 10, fy - 6, fx + 10, fy)
        p.solid(rect(x + 8, y - 26, x + 16, y - 6), 0, CH & (X > x + 12)); p.solid(rect(x + 6, y - 18, x + 18, y - 15), 1)
        for i in range(3): k = (t * 1.5 + i * 11) % 32; p.v[ell(x + 12 + k * .4, y - 26 - k * .5, 2 + k * .2, 1.6 + k * .14) & CH] = 0
        m = ell(x, y + 2, 25, 16); p.solid(m, 0, CH & ((X - x) * .7 + (Y - y) > 8)); p.v[m & (np.abs(np.abs(X - x) - 19) < .8)] = 2
        for i in range(8): a = i * math.pi / 4 + .39; p.v[ell(x + 21 * math.cos(a), y + 2 + 13 * math.sin(a), 1.4, 1)] = 1
        o = q['door']; m = ell(x - 5, y + 3, 13, 9); p.v[grow(m)] = 2; p.v[m] = 1; m = ell(x - 5, y + 3, 11, 7.4); p.v[m] = 2                                         # its fire door
        f = m & (np.abs(Y - y - 3) < 8 * o); p.v[f] = 3; p.v[f & (np.sin(X * .9 + t * .8) * 3 + 3 > (y + 9 - Y) * .9)] = 1
        for i in range(-2, 3): p.v[m & (np.abs(X - x + 5 - i * 4) < .6)] = 2
        if o > .5: p.hit(x - 17, y - 5, x + 7, y + 11)
        if q['wave'] > 0:                                                                # the floor carries the blow both ways
            for j in (-1, 1):
                wx = x - 16 + q['lx'] + j * q['wave']; m = poly([(wx - 6, FLOOR), (wx - j * 2, FLOOR - 9), (wx + 6, FLOOR)]); p.v[grow(m)] = 2; p.v[m] = 3; p.v[m & (Y > FLOOR - 4)] = 1
                if 4 < wx < 124: p.hurt(wx - 5, FLOOR - 7, wx + 5, FLOOR)
        if q['slag'] > 0:
            h = 5 * q['slag']; m = (Y > FLOOR - h + np.sin(X * .25 + t * .5)) & (Y < FLOOR) & (X > 3) & (X < 124); p.v[m] = 3; p.v[m & (np.sin(X * .3 - t * .3 + Y) > .5)] = 1
            if h > 2.5: p.hurt(4, FLOOR - h, 124, FLOOR)
    clips = dict(
        stomp=[(0, dict(l=0, lx=0, x=94, y=20, door=1, wave=0)), (12, dict(l=20, lx=-6, y=16, door=0, fx=8)), (22, dict(l=22, lx=-20, y=16)), (25, dict(wave=0)), (26, dict(l=0, lx=-22, y=22, fx=9, shake=1, wave=1)), (27, dict(wave=4)), (50, dict(wave=96, shake=0)), (51, dict(wave=0)), (52, dict(lx=-22, l=0, y=20)), (57, dict(l=6)), (62, dict(l=0, lx=0, door=1))],
        walk=[(0, dict(x=94, l=0, r=0, door=1, lx=0)), (8, dict(l=12, door=0, fx=8)), (14, dict(x=76, l=0, r=9, fx=9, shake=1)), (20, dict(x=74, r=0, l=12, shake=0)), (28, dict(x=52, l=0, r=9, fx=9, shake=1)), (34, dict(x=50, r=0, shake=0)), (42, dict(x=50, l=0)), (48, dict(l=5)), (54, dict(l=0, r=8, x=74)), (60, dict(r=0, l=5)), (68, dict(x=94, l=0, r=0, door=1))],
        spit=[(0, dict(door=1, y=20)), (10, dict(door=.2, y=24, fx=8)), (16, dict(door=1, y=18, fx=13)), (60, dict(door=1, y=20)), (72, dict(y=20))],
        slag=[(0, dict(slag=0, y=20, door=1)), (16, dict(slag=.3, y=14, fx=13, shake=1)), (24, dict(slag=.35)), (30, dict(slag=1, shake=0)), (56, dict(slag=1, y=14)), (66, dict(slag=0, y=20)), (72, dict(y=20))])
    def extra(s, p, c, t):
        if c == 'spit':
            for i in range(4):
                k = t - 16 - i * 7
                if k >= 0:
                    x, y = 80 - k * (3.2 - .55 * i), 22 - 3.4 * k * (.8 + .1 * i) + .17 * k * k * 1.1
                    if y < FLOOR - 3: drop(p, x, y, 4.6)
                    elif y < FLOOR + 14: m = ell(x, FLOOR, 7, 3) & (Y < FLOOR); p.v[m] = 3; p.hurt(x - 6, FLOOR - 3, x + 6, FLOOR)
# ================================================================ the Cantor
class Cantor:
    name = 'THE CANTOR'; reg = 4; look = (722, 208); ledges = [(3, 10, 9), (23, 10, 29)]; hp = 44; n = 4
    idle = dict(x=64., y=18., mouth=.25, wing=0., bar=0., by=40., cl=0., cr=0.)
    def draw(s, p, q, t):
        x, y = q['x'], q['y'] + 1.4 * math.sin(t * 2 * math.pi / 32); fl = q['wing'] + .22 * math.sin(t * 2 * math.pi / 16)
        for j in (-1, 1):                                                                # wings of pipes
            for i in range(7):
                bx, by = x + j * (9 + i * 6.4), y - 2 - i * (1.2 + 2.2 * fl); l = 11 + 9 * math.sin(i * .55 + .5); m = rect(bx - 2.6, by - l * .5, bx + 2.6, by + l * .62); p.solid(m, 0, CH & (X > bx + .5)); p.v[rect(bx - 2.6, by - l * .5, bx + 2.6, by - l * .5 + 1.2)] = 1; p.v[rect(bx - 1, by - l * .5 + 3, bx + 1.4, by - l * .5 + 5)] = 2
        m = poly([(x - 9, y - 11), (x, y - 16), (x + 9, y - 11), (x + 11, y + 3), (x + 5, y + 15), (x - 5, y + 15), (x - 11, y + 3)]); p.solid(m, 0, CH & (np.abs(X - x) > 6)); p.v[m & (np.abs(X - x) < .8) & (Y < y - 5)] = 1
        for j in (-1, 1): e = ell(x + j * 5, y - 5, 3, 1.6); p.v[e] = 2; p.v[ell(x + j * 5, y - 5, 1.3, 1)] = 1; p.v[seg(x + j * 3, y - 14, x + j * 12, y - 22 + 2 * fl, 1.6)] = 0; p.mask |= seg(x + j * 3, y - 14, x + j * 12, y - 22 + 2 * fl, 1.6)
        o = q['mouth']; m = ell(x, y + 5, 5.5, 1 + 5.5 * o); p.v[grow(m)] = 2; p.v[m] = 3; p.v[ell(x, y + 5 + o, 2.8, .4 + 2.6 * o)] = 1
        if o > .5: p.hit(x - 8, y - 2, x + 8, y + 13)
        if q['bar'] > 0:                                                                 # a note held: a beam right across
            by = q['by']; hot = q['bar'] > .9; m = np.abs(Y - by - 1.4 * np.sin(X * .3 + t * 1.3)) < (3 if hot else .6); p.v[m & (X > 3) & (X < 124) & (hot | (X % 4 < 2))] = 3; p.v[m & hot & (np.abs(Y - by - 1.4 * np.sin(X * .3 + t * 1.3)) < 1.2)] = 1
            if hot: p.hurt(4, by - 3, 124, by + 4)
        for e, j in ((q['cl'], 0), (124 - q['cr'], 1)):
            if (e > 5) if j == 0 else (e < 119):
                m = (np.abs(X - e - 1.6 * np.sin(Y * .4 + t)) < 2.6) & (Y < FLOOR); p.v[m] = 3; p.v[m & (np.abs(X - e - 1.6 * np.sin(Y * .4 + t)) < 1)] = 1; p.hurt(e - 3, 0, e + 4, FLOOR)
    clips = dict(
        low=[(0, dict(mouth=.25, bar=0, by=45, wing=0)), (6, dict(mouth=.8, bar=.5, fx=13)), (22, dict(bar=.5, wing=.6)), (23, dict(bar=1)), (31, dict(bar=1)), (32, dict(bar=0, mouth=.6)), (56, dict(mouth=.25, wing=0))],
        highlow=[(0, dict(mouth=.25, bar=0, by=33, wing=0)), (6, dict(mouth=.8, bar=.5, fx=13)), (20, dict(bar=.5, wing=.6)), (21, dict(bar=1)), (34, dict(bar=1)), (35, dict(bar=0)), (36, dict(by=33, bar=0)), (37, dict(by=46, bar=.5, fx=13)), (50, dict(bar=.5)), (51, dict(bar=1)), (59, dict(bar=1)), (60, dict(bar=0, mouth=.6)), (76, dict(mouth=.25, wing=0, by=46))],
        close=[(0, dict(cl=0, cr=0, mouth=.25)), (8, dict(cl=8, cr=8, mouth=.9, fx=13)), (18, dict(cl=10, cr=10)), (44, dict(cl=48, cr=48)), (50, dict(cl=48, cr=48)), (60, dict(cl=0, cr=0)), (72, dict(mouth=.25))],
        notes=[(0, dict(mouth=.25, y=18, wing=0)), (8, dict(mouth=1, y=14, wing=1, fx=13)), (64, dict(mouth=1, y=14, wing=1)), (86, dict(mouth=.25, y=18, wing=0))])
    def extra(s, p, c, t):
        if c == 'notes': rain(p, t, (20, 108, 34, 94, 50, 78, 64, 20, 108), 12, 6, 3)
# ================================================================ Eleven
FR = {n: np.array([[dict(o=2, s=0, i=1, h=3).get(c, 9) for c in r] for r in a], np.uint8) for n, a in dict(stand=S.STAND, r1=S.RUN1, r2=S.RUN2, r3=S.RUN3, jump=S.JUMP, up=S.UP, diag=S.DIAG).items()}
class Eleven:
    name = 'ELEVEN'; reg = 6; look = (440, 40); ledges = [(3, 9, 10), (14, 7, 19)]; hp = 40; n = 4; cold = True
    idle = dict(x=100., y=52., f=0., face=1., bolts=0., ice=0.)
    def draw(s, p, q, t):
        run = q['f'] == 1; fr = FR['stand' if q['f'] < .5 else ('r1', 'r2', 'r3', 'r2')[t // 2 % 4] if q['f'] < 1.5 else 'jump' if q['f'] < 2.5 else 'diag']; a = np.kron(fr, np.ones((2, 2), np.uint8)); h, w = a.shape
        if q['face'] > .5: a = a[:, ::-1]
        x, y = int(round(q['x'])) - w // 2, int(round(q['y'])) - h; bob = int(round(.6 + .6 * math.sin(t * 2 * math.pi / 16))) if q['f'] < .5 else 0
        for j in range(h):
            yy = y + j + (bob if j < 12 else 0)
            if 0 <= yy < FLOOR:
                for i in range(w):
                    if a[j, i] != 9 and 4 <= x + i < 124: p.v[yy, x + i] = a[j, i]; p.mask[yy, x + i] = True
        side = 1 if q['face'] > .5 else -1; bx = q['x'] + side * 11
        for i in range(3): p.v[max(0, y + 11 + i):y + 12 + i, int(bx) - 3 + i:int(bx) + 3 - i] = 1                       # (what he carries on his back: the damper)
        if q['f'] < .5 or q['f'] > 2.5: p.hit(q['x'] - 11, y, q['x'] + 11, y + h)
        if 1 <= q['f'] <= 2.4: p.hurt(q['x'] - 9, y + 4, q['x'] + 9, y + h)
        if q['ice'] > 0:                                                                 # spikes out of the floor, one after another
            for i in range(9):
                xx = 12 + i * 10; k = q['ice'] * 16 - (8 - i); hgt = 11 * sm(min(k, 5 - k) * .8 + .2) if 0 < k < 5 else 0
                if hgt > 1: m = poly([(xx - 5, FLOOR), (xx - 1, FLOOR - hgt), (xx + 5, FLOOR)]) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = 2; p.v[m] = 0; p.v[m & (X > xx)] = 1; p.v[m & (Y < FLOOR - hgt + 3)] = 3; p.hurt(xx - 4, FLOOR - hgt + 1, xx + 4, FLOOR) if hgt > 3 and len(p.harm) < 5 else 0
    clips = dict(
        bolts=[(0, dict(f=0, x=100)), (6, dict(x=104, fx=8)), (62, dict(x=104)), (68, dict(x=100))],
        dash=[(0, dict(f=0, x=100, face=1)), (12, dict(x=110, fx=12, f=0)), (13, dict(f=1)), (14, dict(f=1, x=110)), (32, dict(x=18, f=1)), (33, dict(f=0, face=0)), (34, dict(x=18, f=0, face=0)), (50, dict(x=18, f=0, face=0, fx=12)), (51, dict(f=1)), (52, dict(x=18, f=1, face=0)), (68, dict(x=100, f=1, face=0)), (69, dict(f=0, face=1)), (76, dict(f=0, x=100, face=1))],
        spikes=[(0, dict(ice=0, y=52, f=0, x=100)), (8, dict(f=0, y=52, fx=7)), (9, dict(f=2)), (17, dict(y=30, f=2)), (24, dict(y=52, f=2, fx=9, shake=1)), (25, dict(f=0, ice=.01, shake=1)), (56, dict(ice=1, shake=0, f=0)), (57, dict(ice=0)), (64, dict(f=0))],
        leap=[(0, dict(x=100, y=52, f=0, face=1)), (8, dict(f=0, fx=7)), (9, dict(f=2)), (20, dict(x=64, y=28, f=2)), (31, dict(x=28, y=52, f=2, fx=9, shake=1)), (32, dict(f=0, shake=0)), (33, dict(face=0)), (34, dict(face=0, f=0, x=28)), (52, dict(x=28, y=52, f=0, fx=7)), (53, dict(f=2)), (64, dict(x=64, y=28, f=2)), (75, dict(x=100, y=52, f=2, fx=9)), (76, dict(f=0, face=1)), (84, dict(f=0))])
    def extra(s, p, c, t):
        if c == 'bolts':
            for i, hy in enumerate((44, 31, 44, 44)):
                k = t - 10 - i * 11
                if 0 <= k and 88 - k * 4.4 > -4: x = 88 - k * 4.4; m = poly([(x - 7, hy), (x, hy - 3), (x + 6, hy), (x, hy + 3)]); p.v[grow(m)] = 2; p.v[m] = 3; p.v[m & (X < x)] = 0; p.hurt(x - 6, hy - 2, x + 5, hy + 2)
                if k == 0: p.fx = 2
GUARDS = [Mother, Gardener, Shoal, Smelt, Cantor, Eleven]
def clip(g, back, name, keys):
    """-> [Pic]; step values (fx, shake) come at their picture and are not worked out between"""
    out = []; n = keys[-1][0]; vals = play([(t, {k: v for k, v in d.items() if k not in ('fx',)}) for t, d in keys], n); fx = {t: d['fx'] for t, d in keys if 'fx' in d}
    for t in range(n):
        q = dict(g.idle, **vals[t]); p = Pic(back); steps = {'f', 'face'}
        for k in steps & set(q):                                                         # (a pose has nothing between)
            l = [d[k] for tt, d in keys if k in d and tt <= t]; q[k] = l[-1] if l else g.idle[k]
        g.draw(p, q, t); p.body = p.mask.copy(); g.extra(p, name, t); p.fx = fx.get(t, p.fx); p.shake = int(q.get('shake', 0) > .5); out.append(p)
    return out
def build(i):
    """-> clips: name, [Pic].  0 it wakes  1 waiting  2 hurt  3 the end of it  4 calm  5 ... attacks"""
    g = GUARDS[i](); cold = getattr(g, 'cold', False); back = backdrop(g.reg, g.look, g.ledges, cold); dark = np.full((H, W), 2, np.uint8); r = np.random.RandomState(5); out = []
    def frame(t, **k): p = Pic(back); g.draw(p, dict(g.idle, **k), t); return p
    base = [frame(t) for t in range(32)]; o = []; openers = {'jaw': 6, 'mouth': 1., 'door': 1., 'roar': 1.}; quiet = {k: 0. for k in ('eye', 'door', 'mouth', 'heart') if k in g.idle}
    for t in range(80):                                                                  # out of the dark
        p = frame(t, **quiet) if t < 26 else frame(t, **{k: g.idle[k] * sm((t - 26) / 14) for k in quiet}) if t < 40 else frame(t, **{k: g.idle[k] + (openers[k] - g.idle[k]) * sm((t - 46) / 6) * sm((74 - t) / 8) for k in openers if k in g.idle}); a = sm(t / 34) * 1.05; p.v[(RND > a) & (Y < FLOOR)] = 2; p.weak = None; p.harm = []; p.fx = {4: 12, 26: 14, 47: 9}.get(t, 0); p.shake = int(47 <= t < 68); o.append(p)
    out.append(('wakes', o)); out.append(('waits', base)); o = []
    for t in range(18): p = frame(t); d = int(round(3 * math.sin(t * 2.2) * (1 - t / 18))); p.v[:FLOOR, 4:124] = np.roll(p.v[:FLOOR, 4:124], d, 1); p.v[(p.mask & (RND > .75)) & (t < 12)] = 3; p.weak = None; p.harm = []; p.fx = 3 if t == 0 else 0; p.shake = int(t < 10); o.append(p)
    out.append(('hurt', o)); o = []
    for t in range(74):                                                                  # it goes to pieces, and they go out one by one
        p = frame(t, **{k: v * sm((40 - t) / 30) for k, v in dict(eye=1., door=1., mouth=1., heart=1.).items() if k in g.idle}); a = sm((t - 14) / 46) * 1.05; gone = p.mask & (RND < a); v = p.v; v[gone] = back[gone]; v[p.mask & ~gone & (RND < a + .14) & (t > 14)] = 3
        if t < 56:
            for j in range(3):
                q = r.randint(20, 108), r.randint(6, 44), r.randint(4, 10)
                if p.mask[min(FLOOR - 1, q[1]), q[0]]: m = ell(*q[:2], q[2], q[2] * .67); v[m & CH] = 1; v[edge(m)] = 3
        p.weak = None; p.harm = []; p.fx = 9 if t % 14 == 0 and t < 56 else 0; p.shake = int(t < 56 and t % 14 < 7); o.append(p)
    out.append(('ends', o)); o = []
    for t in range(96):                                                                  # calm: its eyes half shut, it breathes; and goes its way
        k = {n_: g.idle[n_] * (1 - .55 * sm(t / 20)) for n_ in ('eye', 'heart') if n_ in g.idle}; k.update({n_: 0. for n_ in ('door', 'mouth', 'jaw') if n_ in g.idle}); s_ = sm((t - 36) / 56)
        if i == 5: k = dict(f=1. if t > 40 else 0., x=100 + 40 * s_, face=0.)
        elif i == 2: k = dict(k, y=22 - 40 * s_, x=64 + 10 * math.sin(t * .08), heart=1. if t < 40 else 0.)
        elif i == 1 or i == 4: k = dict(k, y=g.idle['y'] - 52 * s_, **(dict(ly=20 - 52 * s_, ry=20 - 52 * s_) if i == 1 else {}))
        else: k = dict(k, x=g.idle['x'] + 82 * s_)
        p = frame(t, **k); p.weak = None; p.harm = []; p.fx = 14 if t == 8 else 0; o.append(p)
    out.append(('calm', o))
    for n, keys in g.clips.items(): out.append((n, clip(g, back, n, keys)))
    return g, out
def mural(i):
    def f(v, w, q):
        g = GUARDS[i](); p = Pic(np.full((H, W), 2, np.uint8)); g.draw(p, g.idle, 0); x, y = g.look; a = v[y:y + H, x:x + W]; m = p.mask; big = m
        for _ in range(3): big = grow(big)
        ragged = big & ~(edge(big) & (RND > .5)); s = p.v
        if not w: a[big] = 1; a[big & (RND > .82) & CH] = 0; a[m] = np.where(s[m] == 3, 2, s[m]); a[m & (s == 1)] = 0; a[m & (s == 0) & CH] = 2; a[m & (s == 0) & ~CH] = 1; a[edge(big)] = 0; a[big & (np.abs((X * .8 + Y * 1.4) % 57 - 20) < .8)] = 0
        else: a[ragged] = 2; a[big & QT] = 3; a[edge(big) & (RND > .3)] = 0
    return f
MURALS = {g.reg: mural(i) for i, g in enumerate(GUARDS) if g.reg != 6}
# ================================================================ the films: 0 the ark goes by (opening)   1 everybody wakes   2 let them sleep   3 home, with the guardians
def ark(p, cx, cy, k, lights, t):
    """the Long Winter: a long hull of rings, a dome for each region"""
    m = ell(cx, cy, 58 * k, 7 * k); p.solid(m, 1 if lights < 2 else 0, CH & (Y > cy + 1.5 * k)); p.v[m & (np.abs((X - cx) % (8 * k)) < 1)] = 2
    for i in range(8):
        x = cx - 46 * k + i * 13 * k; d = ell(x, cy - 4 * k, 5.6 * k, 6.5 * k) & (Y < cy - 3 * k); p.solid(d, 0, CH & (X > x + 1)); on = i < lights; p.v[ell(x, cy - 6 * k, 2.2 * k, 2 * k)] = 3 if on else 2
    p.solid(poly([(cx + 52 * k, cy - 6 * k), (cx + 70 * k, cy - 9 * k), (cx + 70 * k, cy + 9 * k), (cx + 52 * k, cy + 6 * k)]), 1); p.v[rect(cx + 70 * k, cy - 6 * k, cx + 70 * k + 2, cy + 6 * k)] = 2
STAR = np.random.RandomState(4).rand(H, W * 3)
def stars(p, t, sp=.25): a = STAR[:, int(t * sp):int(t * sp) + W]; p.v[a > .985] = 0; p.v[a > .995] = 1
N3 = np.kron(np.random.RandomState(9).rand(16, 40), np.ones((5, 9)))
def world(p, cx, cy, r, t, warm=False):
    d = np.hypot((X - cx) / 1.5, Y - cy); m = d < r; n = np.sin((X + t * .15) * .17 + 2 * np.sin(Y * .2)) + np.sin(Y * .31 + (X + t * .15) * .06); p.v[m] = 1; p.v[m & (n > .3)] = 0; p.v[m & (np.hypot((X - cx + r * .5) / 1.5, Y - cy + r * .3) > r * .95) & CH] = 2; p.v[m & (np.hypot((X - cx + r * .8) / 1.5, Y - cy + r * .4) > r * 1.12)] = 2; p.v[edge(m)] = 1
    p.v[m & (np.hypot((X - cx + r * .8) / 1.5, Y - cy + r * .4) > r * 1.12) & (RND > .97)] = 3
def tree(p, x, y, h, t): b = seg(x, y, x + math.sin(t * .05 + x), y - h, 2 + h * .08); p.v[b] = 0; [p.v.__setitem__(ell(x + dx * h * .3 + math.sin(t * .05 + x), y - h + dy * h * .2, h * .32, h * .2) & (CH | (Y < y - h)), 0) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]; p.v[ell(x, y - h, h * .2, h * .12) & QT] = 1
def films():
    out = []; dark = np.full((H, W), 2, np.uint8); o = []
    for t in range(150):                                                                 # it comes by, dark, and one small light is in it
        p = Pic(dark); stars(p, t); k = .55 + .5 * sm(t / 150); ark(p, 150 - t * .75, 30, k, 0, t); x = 150 - t * .75 - 46 * k
        if t > 90 and t % 20 < 14: p.v[ell(x, 30 - 6 * k, 2.2 * k, 2 * k)] = 3
        fade(p, t, 150); p.fx = 14 if t == 92 else 0; o.append(p)
    out.append(o); o = []
    for t in range(150):                                                                 # wake: down it comes, a light in every dome, and more all over the hills
        p = Pic(dark)
        if t < 80: stars(p, t, .1); world(p, 64, 92, 58, t); ark(p, 70 - t * .1, 14 + t * .12, .8 - t * .003, t / 9, t)
        else:
            u = t - 80; hill(p, t); ark(p, 62, 23 + 4 * sm(u / 30), .56, 9, t)
            for i in range(min(40, u)): a = FISH[i]; x = 62 + (a[0] - .5) * 2 * (18 + u * .7); p.v[rect(x, 43 + a[1] * 9, x + 1.5, 46 + a[1] * 9)] = 1 if a[2] > .3 else 3
        fade(p, t, 150); p.fx = 13 if t in (6, 40) else 5 if t == 100 else 0; o.append(p)
    out.append(o); o = []
    for t in range(130): p = Pic(dark); stars(p, t, .3); world(p, 20 - t * .3, 60, 34 - t * .1, t); ark(p, 72 + t * .1, 24, .9 - t * .004, max(0, 8 - t / 12), t); fade(p, t, 130); p.fx = 14 if t == 100 else 0; o.append(p)
    out.append(o); o = []; G = [GUARDS[i]() for i in range(5)]
    for t in range(200):                                                                 # home: they come down with us, one after another, into a green place
        p = Pic(dark); hill(p, t, 30)
        for i, g in enumerate(G):
            u = t - 8 - i * 34
            if 0 <= u < 70:
                q = Pic(dark); qd = dict(g.idle, **{n: v for n, v in dict(eye=.6, jaw=.5, mouth=.1, door=.6).items() if n in g.idle}); g.draw(q, qd, t); a = q.v[::2, ::2]; m = grow(q.mask)[::2, ::2]; h, w = a.shape; x0, y0 = int(140 - u * 3.1), (20, 2, 6, 21, 1)[i] + int(1.5 * math.sin(u * .4))
                for y in range(h):
                    for x in range(w):
                        if m[y, x] and 0 <= x + x0 < W and 0 <= y + y0 < 50: p.v[y + y0, x + x0] = a[y, x]
        if t > 150: put_hero(p, 64 - 9, 49, t)
        fade(p, t, 200); p.fx = 5 if t % 34 == 8 and t < 170 else 14 if t == 176 else 0; o.append(p)
    out.append(o); return out
def put_hero(p, x, y, t):
    a = np.array([[dict(o=2, s=1, i=0, h=3).get(c, 9) for c in r] for r in S.STAND])
    for j in range(a.shape[0]):
        for i in range(a.shape[1]):
            if a[j, i] != 9: p.v[y - a.shape[0] + j, x + i] = a[j, i]
def hill(p, t, y0=42):
    p.v[(Y < 34) & QT & (RND > .5)] = 0; m = ell(22, 12, 9, 6); p.v[m] = 1
    for b, a, c, col in ((30, 5, .05, 0), (40, 3, .09, 0)):
        h = b + a * np.sin(X * c + b); m = Y > h; p.v[m] = 2; p.v[m & (CH if b > 35 else QT)] = col; p.v[m & (Y < h + 1)] = 1 if b > 35 else 0
    for i, x in enumerate((8, 26, 104, 118)): tree(p, x, 48 + i % 2 * 4, 12 + i * 2, t)
    m = Y > 49; p.v[m] = 2; p.v[m & CH] = 0; p.v[49] = 1
def fade(p, t, n):
    a = min(1, t / 10, (n - 1 - t) / 10)
    if a < 1: p.v[((X * 7 + Y * 13) % 8) / 8 >= a] = 2
GAP = [0]
def runs(m):
    """where the glow goes, a run of bytes at a time: how far on from the end of the last, 160 - 5 x its length (a jump into glow's row of 32); 255 ends"""
    b = m.reshape(H, W // 4, 4).mean(2) >= .5
    for gap in range(2, 9):
        c = b.copy()
        for y in range(H):
            on = np.flatnonzero(c[y])
            for p, q in zip(on, on[1:]):
                if q - p <= gap: c[y, p:q] = True
        o = []; at = 0
        for y in range(H):
            e = np.flatnonzero(np.diff(np.concatenate([[0], c[y].astype(int), [0]])))
            for p, q in zip(e[::2], e[1::2]):
                p += y * 32; q += y * 32
                while p - at > 255: o += [255, 160]; at += 255
                o += [p - at, 160 - 5 * (q - p)]; at = q
        if len(o) + 2 <= 214: GAP[0] = max(GAP[0], gap); return o + [0, 255]
    raise SystemExit('too many runs')
def pack(o):
    """-> uint8 pictures of 2K: 1792 of dots, then: how many boxes, the weak one's x0 y0 x1 y1 (0 if none), five of harm, at 40 the sound, at 41 whether it shakes, from 42 its body for the glow of a hit (runs)"""
    out = np.zeros((len(o), 2048), np.uint8)
    for i, p in enumerate(o):
        a = p.v; out[i, :1792] = (a[:, 0::4] << 6 | a[:, 1::4] << 4 | a[:, 2::4] << 2 | a[:, 3::4]).reshape(-1); h = p.harm[:5]; m = [len(h), *(p.weak or (0, 0, 0, 0))] + [q for b in h for q in b]; out[i, 1792:1792 + len(m)] = m; out[i, 1832] = p.fx; out[i, 1833] = p.shake; r = runs(getattr(p, 'body', p.mask)); out[i, 1834:1834 + len(r)] = r
    return out
def one(i):
    if i == 6: F = films(); C = [('film%d' % j, o) for j, o in enumerate(F)]; warm = [0, 1, 0, 1]
    else: g, C = build(i); warm = [0 if getattr(g, 'cold', False) else 1] * len(C)
    np.savez_compressed('build/guard%d.npz' % i, names=np.array([n for n, _ in C]), **{n: pack(o) for n, o in C}); cols = 8; s = Image.new('RGB', (cols * 262, len(C) * 172))
    for j, (n, o) in enumerate(C):
        for k in range(cols):
            p = o[min(len(o) - 1, (k * 2 + 1) * len(o) // (2 * cols))]; im = Image.fromarray(PAL[warm[j]][p.v]).resize((256, 168), 0); d = ImageDraw.Draw(im)
            for b in p.harm[:5]: d.rectangle([b[0] * 2, b[1] * 3, b[2] * 2, b[3] * 3], outline=(255, 255, 255))
            if p.weak: d.rectangle([p.weak[0] * 2, p.weak[1] * 3, p.weak[2] * 2, p.weak[3] * 3], outline=(0, 0, 0))
            s.paste(im, (k * 262, j * 172))
    s.save('build/guard%d.png' % i); return i, sum(len(o) for _, o in C), max(len(p.harm) for _, o in C for p in o)
if __name__ == '__main__':
    from multiprocessing import Pool; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ns = [int(a) for a in sys.argv[1:]] or range(7)
    with Pool(4) as p: print('guardian, pictures, most boxes:', p.map(one, ns, 1))
