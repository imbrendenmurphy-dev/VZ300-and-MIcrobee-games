"""Everything that moves, as drawings of colours 0-3 with T = 9 for see-through.  Machines are small 3D models, seen as tools/world.py sees the
ground: a dot is 2 px across, a row 3 px; the ground is squeezed to 3/4, a height to 2/3.   py tools/craft.py  writes build/craft.png"""
import numpy as np, sys
from PIL import Image
G, Y, B, R, T = 0, 1, 2, 3, 9
DENSE = 1                                                   # more points on every part, for drawings larger than in play
S = 5                                                       # looks across a dot and a row
LIGHT = np.array([-.55, -.35, .76])                         # x right, y down the screen, z up
def rot(h, pitch=0, roll=0):
    """model (forward, right, up) -> ground (right, south, up).  h: 0 north, clockwise, in 32nds"""
    a = h * np.pi / 16; f = np.array([np.sin(a), -np.cos(a), 0]); r = np.array([np.cos(a), np.sin(a), 0]); u = np.array([0, 0, 1.])
    p, q = np.radians(pitch), np.radians(roll); f2 = f * np.cos(p) + u * np.sin(p); u2 = u * np.cos(p) - f * np.sin(p); r2 = r * np.cos(q) - u2 * np.sin(q); u3 = u2 * np.cos(q) + r * np.sin(q); return np.stack([f2, r2, u3])
class Model:
    def __init__(s): s.p = []; s.n = []; s.c = []
    def ball(s, c, r, col, n=60):
        n *= DENSE; a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 2 * n), np.linspace(-np.pi / 2, np.pi / 2, n)); q = np.stack([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)], -1).reshape(-1, 3); r = np.array(r, float); s.p.append(q * r + c); m = q / r; s.n.append(m / np.linalg.norm(m, axis=1, keepdims=True)); s.c.append(np.full(len(q), col) if not callable(col) else col(q * r + c))
    def box(s, a, b, col, t=1.):                            # from corner a to corner b; t: how much narrower the back end is
        a, b = np.array(a, float), np.array(b, float); k = 34 * DENSE; u, v = np.meshgrid(np.linspace(0, 1, k), np.linspace(0, 1, k)); u, v = u.ravel(), v.ravel()
        for ax in range(3):
            for e in (0, 1):
                q = np.zeros((len(u), 3)); q[:, ax] = e; q[:, (ax + 1) % 3] = u; q[:, (ax + 2) % 3] = v; w = a + q * (b - a); f = t + (1 - t) * q[:, 0]; m = (a + b) / 2; w[:, 1] = m[1] + (w[:, 1] - m[1]) * f; w[:, 2] = m[2] + (w[:, 2] - m[2]) * f
                n = np.zeros(3); n[ax] = 1 if e else -1; s.p.append(w); s.n.append(np.tile(n, (len(u), 1))); s.c.append(np.full(len(u), col) if not callable(col) else col(w))
    def draw(s, w, h, M, outline=True, lit=.30, at=None):
        """w x h dots, the model's middle in the middle.  Colours of a part: a number, or 10 + dark colour for one that is lit yellow"""
        p = np.concatenate(s.p) @ M; n = np.concatenate(s.n) @ M; c = np.concatenate(s.c).astype(int); cx, cy = at or (w / 2, h / 2)
        X = ((p[:, 0] / 2 + cx) * S).astype(int); Y_ = (((p[:, 1] * .75 - p[:, 2] * .66) / 3 + cy) * S).astype(int); depth = p[:, 1] * .66 + p[:, 2] * .75; ok = (X >= 0) & (X < w * S) & (Y_ >= 0) & (Y_ < h * S); assert ok.mean() > .97, 'drawing too small: %.3f' % ok.mean()
        k = np.where(c >= 10, np.where(n @ LIGHT > lit, Y, c - 10), c); o = np.argsort(depth[ok], kind='stable'); im = np.full((h * S, w * S), T); im[Y_[ok][o], X[ok][o]] = k[ok][o]
        cnt = np.stack([(im == v).reshape(h, S, w, S).sum((1, 3)) for v in range(4)], -1); full = cnt.sum(-1); out = np.where(full >= S * S * .42, np.where(cnt[..., R] >= .36 * full, R, cnt.argmax(-1)), T)
        if outline:                                         # a whole dark edge round everything light: it has to show on sand, leaves and sea alike
            q = np.pad(out, 1, constant_values=T); lt = (q == Y) | (q == R); near = lt[:-2, 1:-1] | lt[2:, 1:-1] | lt[1:-1, :-2] | lt[1:-1, 2:]; out = np.where((out == T) & near, B, out)
            q = np.pad(out, 1, constant_values=T) != T; alone = ~(q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]); out = np.where(alone, T, out)
        return out

# the helicopter's sizes: dots across, rows, how many times the first size, blades (dots, rows, reach), rows from its middle up to the blades
SIZES = dict(small=(20, 14, 1., 24, 12, 21, 3), mid=(24, 18, 1.3, 28, 14, 25, 4), big=(28, 20, 1.6, 32, 16, 30, 5)); HW, HH, SCALE, RW, RH, REACH, ROTUP = SIZES['small']; LIT = .86
def size(n): global HW, HH, SCALE, RW, RH, REACH, ROTUP; HW, HH, SCALE, RW, RH, REACH, ROTUP = SIZES[n]
POSES = [(0, 0), (-15, 0), (0, -24), (-15, -24), (0, 24), (-15, 24), (13, 0)]      # pitch, roll:  level, forward, both of them banking left and right, backing
def heli():
    m = Model(); D = 10 + B
    if SCALE > 1: return bigheli(m)
    m.ball((2.5, 0, 0), (8.6, 4.1, 4.2), D); m.ball((6.6, -.5, 2.4), (2.4, 2.1, 2.2), Y)                                              # body, glass
    m.box((-15, -1.6, -.2), (-3, 1.6, 2.8), lambda p: np.where((p[:, 0] < -7.5) & (p[:, 0] > -11.5), R, B), .8)                       # boom, with our red band
    m.box((-16, -.9, 1), (-13, .9, 7), B); m.box((-15, -3.6, 1.2), (-12.4, 3.6, 2.4), B)                                             # fin, tailplane
    m.box((-1, -8, -1.8), (3.2, 8, -.2), B); m.box((-2, -9, -3), (4.5, -6.4, -.6), B); m.box((-2, 6.4, -3), (4.5, 9, -.6), B)         # stub wings and pods
    m.box((-2, -2.2, 3), (4, 2.2, 5.4), D); m.p = [p * SCALE for p in m.p]; return m                                                                                 # engines
LIVERY = dict(big='', mid='deck tail')                      # where it is red: "deck" the engines' top, "tail" all the boom and fin, "pods" under the wings
def bigheli(m, whole=True):
    """room for more: a slimmer waist, a canopy in two panes, engines either side of the mast; red where LIVERY says, else a band on the boom"""
    red = LIVERY['big' if SCALE > 1.5 else 'mid']; deck, tail, pods = (k in red for k in ('deck', 'tail', 'pods'))
    m.ball((2, 0, -.4), (8.2, 3.5, 3.6), B); m.ball((7.6, 0, 1.6), (3.4, 2.5, 2.6), lambda p: np.where(np.abs(p[:, 0] - 7.4) < .55, B, Y))
    if not whole: m.box((-7.6, -1.2, .2), (-4, 1.2, 2.8), lambda p: np.where(p[:, 0] < -6, Y, R))                                          # a burning stump
    else: m.box((-15.5, -1.1, .4), (-4, 1.1, 2.6), lambda p: np.where((p[:, 0] < (-5 if tail else -8)) & (p[:, 0] > (-13 if tail else -11.5)), R, B), .8)
    if whole: m.box((-16.5, -.8, 1), (-13.6, .8, 7), R if tail else B); m.box((-15.4, -3.4, 1.4), (-13, 3.4, 2.4), B)
    m.box((-1, -7.6, -1.8), (2.4, 7.6, -.4), B)
    for a, b in ((-8.8, -6.4), (6.4, 8.8)): m.box((-2, a, -2.8), (4.4, b, -.6), R if pods else B)
    if deck: m.box((-4.5, -2.6, 2.2), (3, 2.6, 4.6), R)
    else: m.box((-4, -2.6, 2.2), (2.6, 2.6, 4.6), lambda p: np.where((np.abs(p[:, 1]) < .75) & (p[:, 2] > 4), Y, B))
    m.p = [p * SCALE for p in m.p]; return m
TUMBLE = [(h, -5 - 28 * np.cos(h * np.pi / 8), 36 * np.sin(h * np.pi / 8)) for h in range(0, 32, 2)]          # shot down, without its tail: it reels twice in a turn
def pose(m, h, a, b):
    """dark, with a light rim all round: the dark shows on sand and leaves, the rim on the sea"""
    o = m.draw(HW, HH, rot(h, a, b), outline=False, lit=LIT)
    if SCALE > 1: q = np.pad(o, 1, constant_values=T) == T; o = np.where((o == Y) & (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]), B, o)      # the glass has a dark frame
    q = np.pad(o, 1, constant_values=T) != T; near = q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]; return np.where((o == T) & near, Y, o)
def rotor(k):
    """two blades, dark with a light edge, and the shine behind each tip"""
    w, h = RW, RH; o = np.full((h, w), T); a = k * np.pi / 5 + .2; steep = abs(np.cos(a)) <= .45
    pt = lambda t, r: (int(np.clip(np.floor(np.cos(t) * r / 2 + w / 2), 0, w - 1)), int(np.clip(np.floor(np.sin(t) * r * .25 + h / 2), 0, h - 1)))
    for r in np.linspace(-REACH, REACH, 300): x, y = pt(a, r); o[y, x] = B; o[y, min(x + 1, w - 1)] = B if steep else o[y, min(x + 1, w - 1)]
    for r in np.linspace(-REACH, REACH, 300):
        x, y = pt(a, r); x2, y2 = (min(x + 2, w - 1), y) if steep else (x, min(y + 1, h - 1)); o[y2, x2] = Y if o[y2, x2] == T else o[y2, x2]
    for t in np.linspace(.15, .8, 40):
        for e in (0, np.pi): x, y = pt(a - t + e, REACH); o[y, x] = (Y, B)[(x // 2 + y) % 2] if o[y, x] == T else o[y, x]
    return o
def hull(kind, h):
    m = Model(); D = R
    if kind == 'tank': m.box((-9, -5.5, 1.6), (9, 5.5, 5), D); m.box((-9.5, -7, 0), (9.5, -4, 3.6), B); m.box((-9.5, 4, 0), (9.5, 7, 3.6), B); return m.draw(16, 9, rot(h), at=(8, 5.4))
    if kind == 'gun': m.ball((0, 0, 0), (9, 9, 3.2), B); m.ball((0, 0, 1), (7, 7, 3.2), R); return m.draw(16, 9, rot(h), at=(8, 5.4))
    if kind == 'truck': m.box((-10, -4, 1.5), (3, 4, 8.5), 10 + R); m.box((4, -4, 1.5), (9.5, 4, 6.5), R); m.box((-9, -4.4, 0), (-5, 4.4, 2), B); m.box((4, -4.4, 0), (8, 4.4, 2), B); return m.draw(16, 10, rot(h), at=(8, 6.6))
    m.box((-14, -4.5, 0), (9, 4.5, 3), D, 1); m.ball((9, 0, 1.5), (7, 4.4, 1.8), D); m.box((-6, -3, 3), (3, 3, 7), 10 + B); return m.draw(20, 10, rot(h), at=(10, 6.2))
def turret(h, twin=0):
    m = Model(); m.ball((0, 0, 7), (4.6, 4.2, 3), 10 + R)
    for q in ((-1.8, 1.8) if twin else (0,)): m.box((3, q - .8, 7), (13 if not twin else 11, q + .8, 9.2 if not twin else 12), B)
    return m.draw(16, 10, rot(h), at=(8, 7))
def boom(k):
    """an explosion, 6 pictures"""
    rng = np.random.default_rng(5); w, h = 20, 13; o = np.full((h, w), T); r = (4, 8, 10.5, 11, 10, 8)[k]; hole = (0, 0, 0, 4, 7, 9)[k]; lift = (0, 0, 0, .6, 1.4, 2.2)[k]; lumps = [(rng.random() * 6.28, rng.random() ** .5 * .62, .35 + .3 * rng.random()) for _ in range(9)]
    for y in range(h):
        for x in range(w):
            u, v = (x + .5 - w / 2) * 2, (y + .5 - h / 2 - .5 + lift) * 3; d = min(np.hypot(u - np.cos(a) * q * r * 1.2, (v - np.sin(a) * q * r)) / (s * r * 1.5) for a, q, s in lumps); c = np.hypot(u, v) / r
            if d < 1: o[y, x] = (Y if d < .72 else R) if k < 2 else (Y if d < .45 else R if d < .8 else B) if k == 2 else (R if d < .4 else B) if k == 3 else B
            if c * r < hole and (x + y) % 2: o[y, x] = T
            if k >= 4 and (x + 2 * y) % 3 == 0: o[y, x] = T
    return o
def fire(k):
    """a burning well: flame and a leaning column of smoke, 13 x 18 dots"""
    w, h = 13, 18; o = np.full((h, w), T)
    for i in range(14):
        t = ((i + k / 4) % 14) / 14; cx = 4 + 5.2 * t ** 1.3 + np.sin(i * 2.4) * 1.1 * t; cy = h - 5 - t * 11.5; r = 1.1 + 2.5 * t
        for y in range(h):
            for x in range(w):
                d = np.hypot((x + .5 - cx), (y + .5 - cy) * 1.5) / r
                if d < 1 and not (t > .7 and (x + y) % 2): o[y, x] = B
    f = [(0, 2), (1, 3), (1, 3), (0, 3), (0, 2), (0, 1)]; j = (0, 1, 0, -1)[k]
    for r, (a, b) in enumerate(f):
        for x in range(4 - b + (j if r > 2 else 0), 4 + b + (j if r > 2 else 0)): o[h - 1 - r, x] = Y if abs(x + .5 - 4) < b - 1 else R
    return o
def wreck(): 
    a = '...BB....B....', '..BRBB..BB..B.', '.BBYBRBBYBBB..', 'BBRBBBBBBBRBBB', '.BBBBYBBBBBBB.', '...BBBB.BBB...'; return art(a)
def drum(): return art(('.BBBB.', 'BYYYYB', 'BRRRRB', 'BYYYRB', 'BRRRRB', 'BYYYRB', '.BBBB.'))
def crate(): return art(('.BBBBBBBB.', 'BRRRYYRRRB', 'BRRRYYRRRB', 'BYYYYYYYYB', 'BRRRYYRRRB', 'BRRRYYRRRB', '.BBBBBBBB.'))
def man(k): return art((('.B....B', 'BYB.BYB', '.BYYYB.', '.BYYYB.', '..BYB..', '.BY.YB.', '.BB.BB.'), ('..BBB..', '.BYYYB.', '..BYB..', 'BYYYYYB', '.BBYBB.', '.BY.YB.', '.BB.BB.'))[k])
def rope(): return art(['BY', 'YB'] * 6)
def canvas(w, h, f):
    from PIL import ImageDraw
    im = Image.new('P', (w, h), T); d = ImageDraw.Draw(im); f(d); return np.array(im).astype(int)
def radar(): return canvas(28, 20, lambda d: (d.polygon([(4, 12), (14, 7), (24, 12), (14, 17)], fill=Y, outline=B), d.polygon([(4, 12), (14, 17), (14, 19), (4, 14)], fill=B), d.polygon([(14, 17), (24, 12), (24, 14), (14, 19)], fill=R), d.line([(14, 7), (14, 12)], fill=B, width=2), d.ellipse([3, 0, 19, 9], fill=R, outline=B), d.ellipse([6, 1, 14, 6], fill=Y), d.line([(11, 4), (22, 1)], fill=B), d.point([(22, 1), (22, 0)], fill=R)))
def bunker():
    """a drone hangar dug in: sloped armour, a dark door, an aerial"""
    return canvas(30, 20, lambda d: (d.polygon([(1, 12), (15, 5), (29, 12), (15, 19)], fill=B), d.polygon([(4, 9), (15, 3), (26, 9), (15, 15)], fill=R, outline=B), d.polygon([(2, 12), (4, 9), (15, 15), (15, 18)], fill=Y, outline=B), d.polygon([(15, 15), (26, 9), (28, 12), (15, 18)], fill=R, outline=B), d.polygon([(6, 12), (11, 14), (11, 16), (6, 13)], fill=B), d.polygon([(11, 8), (15, 6), (19, 8), (15, 10)], fill=Y, outline=B), d.line([(21, 8), (21, 1)], fill=B), d.point([(20, 1), (22, 1)], fill=R)))
def mast(): return canvas(18, 26, lambda d: (d.polygon([(1, 21), (9, 17), (17, 21), (9, 25)], fill=R, outline=B), d.line([(5, 21), (9, 1)], fill=B), d.line([(13, 21), (9, 1)], fill=B), d.line([(6, 15), (12, 15)], fill=B), d.line([(7, 10), (11, 10)], fill=B), d.line([(5, 17), (12, 11)], fill=B), d.ellipse([1, 4, 7, 9], fill=Y, outline=B), d.ellipse([11, 6, 17, 11], fill=R, outline=B), d.rectangle([8, 0, 10, 2], fill=R)))
def core(): return canvas(24, 20, lambda d: (d.polygon([(1, 13), (12, 8), (23, 13), (12, 19)], fill=B), d.rectangle([4, 4, 19, 13], fill=R), d.ellipse([4, 9, 19, 16], fill=R, outline=B), d.ellipse([4, 0, 19, 7], fill=Y, outline=B), d.ellipse([9, 2, 14, 5], fill=R, outline=B), d.line([(4, 4), (4, 13)], fill=B), d.line([(19, 4), (19, 13)], fill=B), [d.line([(x, 8), (x, 13)], fill=Y) for x in (7, 10, 13, 16)]))
def dronemodel():
    """a pilotless aircraft: a red delta with a light spine, two dark fins"""
    m = Model()
    for k in range(12): t = k / 11; x = 9.5 - 20.5 * t; m.box((x - 2.2, -1.4 - 12.2 * t, 4), (x, 1.4 + 12.2 * t, 6), lambda p: np.where(np.abs(p[:, 1]) < 1.6, Y, R))
    m.ball((8.5, 0, 5), (3, 2, 2), Y)
    for e in (-1, 1): m.box((-13, e * 7 - 1.2, 5), (-9.5, e * 7 + 1.2, 10), B)
    return m
def drone(h): return dronemodel().draw(24, 15, rot(h), at=(12, 9))
def fortmodel():
    """their command unit: a fortress on four tracks"""
    m = Model()
    for a in (-34, 4):
        for e in (-1, 1): m.box((a, e * 20 - 5, 0), (a + 30, e * 20 + 5, 9), B); m.box((a + 2, e * 20 - 5.4, 7), (a + 28, e * 20 + 5.4, 10), Y)
    m.box((-33, -16, 6), (33, 16, 16), 10 + R); m.box((-24, -12, 16), (14, 12, 24), R); m.box((-18, -8, 24), (2, 8, 32), 10 + R); m.box((-17, -8.3, 27), (1, 8.3, 29.5), B)
    for e in (-1, 1): m.ball((20, e * 9, 18), (7, 5, 5), R); m.box((25, e * 9 - 1.2, 18), (44, e * 9 + 1.2, 20.6), B)
    m.box((-14, -.7, 32), (-12.6, .7, 42), B); m.ball((-5, 0, 34), (5, 5, 3.4), Y); return m
def fort(): return fortmodel().draw(52, 34, rot(13), at=(26, 21))
def art(rows): return np.array([[{'.': T, 'G': G, 'Y': Y, 'B': B, 'R': R}[c] for c in r] for r in rows])
def arrow(h):
    """the panel's compass, 8 x 7 dots on blue, 8 ways"""
    n = art(('...RR...', '..RRRR..', '.RRRRRR.', '...YY...', '...YY...', '...YY...', '........')); q = art(('..RRRRR.', '....RRR.', '...YYRR.', '..YY..R.', '.YY.....', 'YY......', '........')); e = art(('....R...', '....RR..', 'YYYYRRR.', 'YYYYRRRR', 'YYYYRRR.', '....RR..', '....R...'))
    o = (n, q, e, q[::-1], n[::-1], q[::-1, ::-1], e[:, ::-1], q[:, ::-1])[h]; return np.where(o == T, B, o)
def bank():
    """name -> pictures.  The helicopter is apart: its own bank and drawing routine"""
    d = {}
    for k in range(5): d['rotor%d' % k] = rotor(k * 2 % 5)
    for n in ('tank', 'truck', 'boat'):
        for h in range(4): d['%s%d' % (n, h)] = hull(n, (4, 12, 20, 28)[h])
    d['gun0'] = hull('gun', 0)
    for h in range(8): d['turret%d' % h] = turret(h * 4)
    for k in range(6): d['boom%d' % k] = boom(k)
    for k in range(4): d['fire%d' % k] = fire(k)
    d['wreck'] = wreck(); d['drum'] = drum()
    for h in range(4): d['drone%d' % h] = drone((4, 12, 20, 28)[h])
    for n, f in (('radar', radar), ('bunker', bunker), ('mast', mast), ('core', core), ('fort', fort), ('rope', rope)): d[n] = f()
    for k in range(2): d['man%d' % k] = man(k)
    d['crate'] = crate(); return d
def show(a, bg): from_ = np.where(a == T, bg, a); return from_
if __name__ == '__main__':
    from world import RGB; m = heli(); K = 3; pics = []
    for p, (a, b) in enumerate(POSES): pics.append([show(pose(m, h, a, b), (Y, G, B)[p % 3]) for h in range(0, 32, 2)])
    r0 = rotor(0); body = [[x for x in row] for row in pics]; sheet = np.vstack([np.hstack(r) for r in body]); d = bank(); lst = list(d.items()); rows = []; row = []; wid = 0
    for n, a in lst:
        c = np.full((22, 24), Y); c[:a.shape[0], :a.shape[1]] = show(a, Y)
        row.append(c); 
        if len(row) == 13: rows.append(np.hstack(row)); row = []
    if row: rows.append(np.hstack(row + [np.full((22, 24), Y)] * (13 - len(row))))
    s2 = np.vstack(rows); w = max(sheet.shape[1], s2.shape[1]); f = lambda x: np.pad(x, ((0, 0), (0, w - x.shape[1])), constant_values=B); a = np.vstack([f(sheet), f(s2)]); Image.fromarray(np.repeat(np.repeat(RGB[a], 3 * 2, 0), 2 * 2, 1)).save('build/craft.png')

