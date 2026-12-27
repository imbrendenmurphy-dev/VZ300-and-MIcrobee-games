"""The Organist: every clip of the fight as pictures of 128 x 56 dots, each with its own hit boxes.   py tools/organist.py -> build/organist.npz, build/organist.png
A clip is a list of (picture, what changes): everything between is worked out.  All begin and end in the same pose, so any can follow any.  (The way of doing it is HIBERNAUT's, tools/guards.py.)
Boxes: weak (one, where the blade hurts him), harm (up to 5).  x0, y0, x1, y1 in dots of the view."""
import numpy as np, math, os
from PIL import Image, ImageDraw
from paint import PAL, edge
W, H, FLOOR = 128, 56, 52; MD, LT, DK, HOT = 0, 1, 2, 3; HP = 176; LEDGES = [(2, 8, 8), (24, 8, 30)]
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); CH = (X + Y) % 2 == 0; QT = (Y % 2 == 0) & ((X + Y % 4) % 4 == 0); RND = np.random.RandomState(3).rand(H, W)
def grow(m): p = np.pad(m, 1); return p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
def sm(t): t = min(1., max(0., t)); return t * t * (3 - 2 * t)
def ell(x, y, a, b): return ((X - x) / max(a, .1)) ** 2 + ((Y - y) / max(b, .1)) ** 2 < 1
def seg(ax, ay, bx, by, w): px, py, qx, qy = X - ax, (Y - ay) * 1.5, bx - ax, (by - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); return np.hypot(px - t * qx, py - t * qy) < w / 2
def rect(x0, y0, x1, y1): return (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
def play(keys, n):
    names = {k for _, d in keys for k in d}; out = []; tr = {k: [(t, d[k]) for t, d in keys if k in d] for k in names}
    for t in range(n):
        q = {}
        for k, l in tr.items():
            a = l[0]
            for b in l:
                if b[0] <= t: a = b
            nx = [b for b in l if b[0] > t]; q[k] = a[1] if not nx or t < a[0] else a[1] + (nx[0][1] - a[1]) * sm((t - a[0]) / (nx[0][0] - a[0]))
        out.append(q)
    return out
PIPES = [(i * 8, 6 + int(15 * abs(math.sin(i * .45 + .75))) + (i % 2) * 2) for i in range(16)]                       # x, the row of its mouth
def backdrop(blow=(), t=0):
    v = np.full((H, W), DK, np.uint8)
    for x, y in PIPES:
        m = rect(x + 1, 0, x + 7, y); v[m & (X < x + 2)] = MD; v[m & (X >= x + 5) & CH] = MD; v[rect(x + 1, y, x + 7, y + 1)] = MD; v[rect(x + 2, y + 1, x + 6, y + 2)] = DK
    v[rect(0, 30, 128, 52) & QT & (RND > .45)] = MD                                       # the loft's dark panelling
    for x in range(0, 128, 16): v[30:52, x] = MD
    v[29] = MD
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :4] = DK; v[:FLOOR, 124:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    for x0, y, x1 in LEDGES: v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = DK; v[y * 4, x0 * 4:x1 * 4] = LT; v[y * 4 + 1, x0 * 4:x1 * 4] = MD; v[y * 4 + 2, x0 * 4:x1 * 4:2] = MD
    return v
class Pic:
    def __init__(s): s.v = backdrop(); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0
    def solid(s, m, light=LT, shade=None):
        s.v[grow(m) & (Y < FLOOR)] = DK; s.v[m] = light
        if shade is not None: s.v[m & shade] = MD if light == LT else DK
        e = m & ~np.vstack([np.zeros((1, W), bool), m[:-1]]); s.v[e] = LT
    def hurt(s, x0, y0, x1, y1):
        x0, y0, x1, y1 = [int(round(q)) for q in (max(0, x0), max(0, y0), min(127, x1), min(FLOOR, y1))]
        if x1 > x0 and y1 > y0: s.harm.append((x0, y0, x1, y1))
    def hit(s, x0, y0, x1, y1): s.weak = tuple(int(min(127, max(0, round(q)))) for q in (x0, y0, x1, y1))
def great_candle(p, t, lit):                                                             # the first of the fifteen, over the keys; its flame goes out with him
    p.v[rect(61, 0, 67, 5)] = LT; p.v[rect(65, 0, 67, 5)] = MD
def hand(p, x, y, op, way, t, red=0):
    """bones, from a lace cuff: way 1 its thumb is on the right"""
    cx, cy = x - way * 1, y - 7; m = ell(cx, cy, 6, 3.4); p.solid(m, LT, CH & (Y > cy)); p.v[m & (np.abs(X - cx) % 3 < 1) & (Y > cy - 1)] = DK       # the cuff
    p.solid(ell(x, y - 1, 5, 4), LT, CH & (X * way < x * way - 1))
    for i in range(4): a = (i - 1.5) * (1.5 + 1.6 * op); b = 6.5 - abs(i - 1.4) * .9; m = seg(x + (i - 1.5) * 2.2, y + 1, x + a * 1.5, y + b, 2.3); p.solid(m, LT); p.v[ell(x + (i - 1.5) * 2 + a * .3, y + 3.2, .8, .7)] = MD
    m = seg(x + way * 4, y, x + way * (7 + 2 * op), y + 3, 2.2); p.solid(m, LT)
    if red: p.v[(Y > y + 5) & (Y < y + 8) & (np.abs(X - x) < 9) & (p.v == LT)] = HOT
def head(p, x, y, jaw, eye, tilt=0, t=0, away=0):
    for s in (-1, 1):                                                                    # a powdered wig, long out of fashion
        for i in range(3): p.solid(ell(x + s * (13 - i * .5), y - 4 + i * 5, 4.5, 3.4), MD, QT)
    p.solid(ell(x, y - 7, 13, 6), MD, QT)
    if away > .5: p.solid(ell(x, y, 12, 11), MD, QT); return
    p.solid(ell(x, y + 9 + jaw, 6.5, 3.5) | rect(x - 6, y + 6 + jaw, x + 7, y + 9 + jaw), LT, CH & (Y > y + 9 + jaw))                                   # jaw
    m = ell(x, y, 11.5, 10); p.solid(m, LT, CH & (X > x + 5)); p.v[m & (Y > y + 7.5) & (np.abs(X - x) > 6)] = DK
    for s in (-1, 1):
        k = ell(x + s * 5 + tilt, y + .5, 3.9, 3.1); p.v[k] = DK
        if eye > .2: p.v[ell(x + s * 5 + tilt * 1.6, y + .8, 1.5, 1.4 * eye)] = HOT
    p.v[ell(x + tilt, y + 5, 1.4, 1.5)] = DK
    if jaw > 1.2: k = rect(x - 6, y + 7.5, x + 7, y + 7.5 + jaw); p.v[k] = DK; p.v[k & (np.abs(X - x) < 5) & (Y > y + 8.5)] = HOT; p.v[k & (Y < y + 8.6) & (X % 3 > 0)] = LT; p.v[k & (Y > y + 6.4 + jaw) & (X % 3 > 0)] = LT; return
    for i in range(-5, 6, 2): p.v[int(np.clip(y + 8, 0, H - 1)), int(np.clip(x + i, 0, W - 1))] = DK; 0 <= y + 7 + jaw < H and p.v.__setitem__((int(y + 7 + jaw), int(np.clip(x + i, 0, W - 1))), LT if jaw < 1.2 else p.v[int(y + 7 + jaw), int(np.clip(x + i, 0, W - 1))])
IDLE = dict(x=64., y=15., jaw=0., eye=1., lx=36., ly=32., rx=92., ry=32., lo=.4, ro=.4, lr=0., rr=0., away=0., arms=1.)
def draw(p, q, t):
    b = 2 * math.pi * t / 24; x, y = q['x'], q['y'] + .8 * math.sin(b)
    m = (ell(x, y + 22, 24, 11) | ell(x, y + 34, 18, 14)) & (Y < FLOOR); p.solid(m, MD, ~(QT | (np.abs(X - x) > 16) & CH)); p.v[m & (np.abs(X - x) < 1)] = LT; p.v[m & (np.abs(X - x - (Y - y - 14) * .4) < 1)] = MD; p.v[m & (np.abs(X - x + (Y - y - 14) * .4) < 1)] = MD    # his coat
    for s, hx, hy in ((-1, q['lx'], q['ly']), (1, q['rx'], q['ry'])):                    # sleeves
        a, c = (x + s * 18, y + 19), (hx, hy - 9); e = ((a[0] + c[0]) / 2 + s * 7, max(a[1], c[1]) * .5 + min(a[1], c[1]) * .5 + 4); m = seg(*a, *e, 9) | seg(*e, *c, 7); p.solid(m & (Y < FLOOR), MD, CH)
    m = ell(x - 3, y + 14, 4, 4) | ell(x + 3, y + 14, 4, 4) | ell(x, y + 18, 3, 4); p.solid(m, LT, CH & (X > x)); head(p, x, y, q['jaw'], q['eye'], 1.6 * math.sin(b / 2), t, q['away'])
    k = q['arms']; hand(p, q['lx'], q['ly'] + 1.6 * math.sin(b * 2) * k, q['lo'], 1, t, q['lr']); hand(p, q['rx'], q['ry'] - 1.6 * math.sin(b * 2) * k, q['ro'], -1, t, q['rr'])
    if q['eye'] > .5 and q['away'] < .5: p.hit(x - 11, y - 8, x + 11, y + 11 + q['jaw'])
    for r, hx, hy in ((q['lr'], q['lx'], q['ly']), (q['rr'], q['rx'], q['ry'])):
        if r > .5: p.hurt(hx - 8, hy - 6, hx + 8, hy + 8)
def warn(p, x, t, w=5):
    if t % 6 < 3: p.v[FLOOR - 1:FLOOR + 1, max(4, int(x) - w):int(x) + w + 1] = HOT
def note(p, x, y, i):
    p.solid(ell(x, y, 4, 2.8), HOT); p.v[ell(x - 1, y - 1, 1.2, .8)] = LT; m = rect(x + 3, y - 10, x + 4.5, y); p.v[grow(m)] = np.where(p.v[grow(m)] == HOT, HOT, DK); p.v[m] = LT
    if i % 2: p.v[rect(x + 3, y - 10, x + 8, y - 8)] = LT
    p.hurt(x - 3, y - 2, x + 4, y + 3)
def notes(p, t):
    for i, x in enumerate((26, 88, 50, 112, 70, 14, 98, 38)):
        k = t - 18 - i * 6
        if -14 <= k < 0: warn(p, x, t)
        elif 0 <= k and k * 3 < FLOOR: note(p, x + 3 * math.sin(k * .5), 2 + k * 3, i)
def chords(p, t):
    """pipes that blow fire: a warning on the floor, then a column of it"""
    for x, a in ((20, 10), (64, 10), (108, 10), (42, 42), (86, 42)):
        k = t - a
        if 0 <= k < 15: warn(p, x, t, 7); p.v[rect(x - 5, 14, x + 6, 15)] = HOT if k % 6 < 3 else LT
        elif 15 <= k < 29:
            low = min(FLOOR, 14 + (k - 14) * 12); w = 7.5 + 1.2 * np.sin(Y * .9 - t * 2.2) - (2 if k > 26 else 0); m = (np.abs(X - x) < w) & (Y >= 13) & (Y < low); p.v[grow(m)] = DK; p.v[m] = HOT; p.v[m & (np.abs(X - x + 1.5 * np.sin(Y * .7 - t * 1.7)) < w * .45)] = LT; p.hurt(x - 6, 14, x + 6, low)
            if low >= FLOOR: p.v[rect(x - 10, FLOOR - 2, x + 11, FLOOR) & CH] = HOT
        if k == 15: p.fx = 22
CLIPS = dict(
    awake=(48, [(0, dict(IDLE, y=17, away=1, eye=0, ly=30, ry=30)), (20, dict(away=1, y=17, eye=0)), (21, dict(away=0, eye=0)), (30, dict(eye=0, y=20)), (34, dict(eye=1, jaw=3)), (42, dict(jaw=3)), (47, dict(IDLE))]),
    idle=(72, [(0, IDLE), (18, dict(y=15)), (30, dict(y=31, eye=1, lx=30, rx=98)), (52, dict(y=31, lx=30, rx=98)), (64, dict(IDLE)), (71, dict(IDLE))]),
    hurt=(20, [(0, dict(IDLE, y=15, x=64)), (3, dict(y=8, x=70, jaw=4, eye=.4, lx=26, ly=18, rx=106, ry=18, lo=1, ro=1)), (12, dict(y=9, x=62, jaw=2, eye=1, lx=26, ly=20, rx=106, ry=20)), (19, dict(IDLE))]),
    dead=(84, [(0, dict(IDLE)), (6, dict(y=9, jaw=5, eye=1, lx=22, ly=14, rx=108, ry=14, lo=1, ro=1, x=64)), (30, dict(y=10, jaw=5, eye=1, lx=24, ly=16, rx=104, ry=16, x=66)), (40, dict(eye=0, jaw=2, lx=30, ly=43, rx=98, ry=43, y=20)), (56, dict(y=40, x=60, jaw=0, eye=0)), (83, dict(y=40, x=60, jaw=0, eye=0))]),
    slam=(72, [(0, dict(IDLE)), (13, dict(lx=28, ly=12, lo=1, lr=0, jaw=1)), (19, dict(lx=28, ly=11, lr=0)), (20, dict(lr=1)), (23, dict(lx=28, ly=44, lo=1, lr=1)), (31, dict(lx=28, ly=44, lr=1)), (32, dict(lr=0, rx=92, ry=32)), (42, dict(rx=100, ry=12, ro=1, rr=0, lx=30, ly=40)), (47, dict(rx=100, ry=11, rr=0)), (48, dict(rr=1)), (51, dict(rx=100, ry=44, rr=1)), (58, dict(rx=100, ry=44, rr=1)), (59, dict(rr=0)), (71, dict(IDLE))]),
    sweep=(72, [(0, dict(IDLE)), (14, dict(rx=117, ry=42, ro=1, rr=0, x=70)), (21, dict(rx=117, ry=43, rr=0, x=72)), (22, dict(rr=1)), (50, dict(rx=10, ry=43, rr=1, x=56, y=17)), (51, dict(rr=0)), (71, dict(IDLE))]),
    chords=(72, [(0, dict(IDLE)), (10, dict(lx=30, ly=26, rx=98, ry=26, lo=0, ro=0, jaw=0, y=12)), (60, dict(lx=30, ly=26, rx=98, ry=26, y=12)), (71, dict(IDLE))]),
    notes=(96, [(0, dict(IDLE)), (12, dict(jaw=5, y=13, lx=24, ly=22, rx=104, ry=22, lo=1, ro=1)), (74, dict(jaw=5, y=13, lx=24, ly=22, rx=104, ry=22)), (95, dict(IDLE))]),
    bite=(72, [(0, dict(IDLE)), (12, dict(x=70, y=9, jaw=5)), (18, dict(x=70, y=9, jaw=6, lx=20, ly=14)), (27, dict(x=34, y=32, jaw=6, lx=12, ly=12)), (30, dict(x=32, y=34, jaw=0, lx=12, ly=12)), (46, dict(x=32, y=34, jaw=0, lx=12, ly=13)), (71, dict(IDLE))]))
FX = dict(awake={2: 21, 34: 12}, hurt={0: 4}, dead={1: 6, 14: 12, 28: 12, 40: 9, 56: 9}, slam={8: 12, 23: 9, 40: 12, 51: 9}, sweep={8: 12, 24: 17}, chords={2: 21, 34: 21}, notes={6: 20, 30: 20, 54: 20}, bite={8: 12, 27: 3, 30: 9}); SHAKE = dict(slam=((23, 28), (51, 56)), dead=((40, 46), (56, 62)), bite=((30, 33),), chords=((25, 38), (57, 70)))
def build():
    out = {}
    for c, (n, keys) in CLIPS.items():
        o = []
        for t, q in enumerate(play(keys, n)):
            p = Pic(); great_candle(p, t, c != 'dead'); fl = [(0, 1), (1, 0), (-1, 1), (0, 0)][t // 2 % 4]
            lit = c != 'dead' or t < 44
            draw(p, {**IDLE, **q}, t)
            if c == 'notes': notes(p, t)
            if c == 'chords': chords(p, t)
            if c == 'slam' and 8 <= t < 23: warn(p, 28, t, 9)
            if c == 'slam' and 36 <= t < 51: warn(p, 100, t, 9)
            if c == 'sweep' and 10 <= t < 22: warn(p, 112, t, 9)
            if c == 'bite':
                if 10 <= t < 25: warn(p, 32, t, 11)
                if 22 <= t < 31: p.hurt(q['x'] - 11, q['y'] - 6, q['x'] + 11, q['y'] + 14)
            if c == 'dead':
                p.weak = None; p.harm = []
                for i in range(int(max(0, t - 40) * 1.2)): a = (i * 37 % 100) / 100; b = (i * 61 % 100) / 100; k = t - 40 - i / 1.2; x, y = 20 + a * 88, 46 - b * 30 + k * .9; p.v[rect(x, y, x + 2, y + 1.5) & (Y < FLOOR)] = LT if i % 3 else MD
                if t > 62: p.v[((X * 7 + Y * 13) % 16 < t - 62) & (Y != FLOOR)] = DK      # and it is dark
            if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
            p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(any(a <= t < b for a, b in SHAKE.get(c, ()))); o.append(p)
        out[c] = o
    return out
def pack(o):
    """-> uint8 pictures of 2K: 1792 of dots, then: how many boxes, the weak one's x0 y0 x1 y1 (0 if none), five of harm, at 40 the sound, at 41 whether it shakes, at 42 the row down to which the water has come up (0 none), at 43 where it draws us to (0 nowhere)"""
    out = np.zeros((len(o), 2048), np.uint8)
    for i, p in enumerate(o):
        a = p.v; out[i, :1792] = (a[:, 0::4] << 6 | a[:, 1::4] << 4 | a[:, 2::4] << 2 | a[:, 3::4]).reshape(-1); assert len(p.harm) <= 5; m = [len(p.harm), *(p.weak or (0, 0, 0, 0))] + [q for b in p.harm for q in b]; out[i, 1792:1792 + len(m)] = m; out[i, 1832] = p.fx; out[i, 1833] = p.shake; out[i, 1834] = getattr(p, 'water', 0); out[i, 1835] = getattr(p, 'pull', 0)
    return out
def save(name, C):
    np.savez_compressed('build/%s.npz' % name, names=np.array(list(C)), **{n: pack(o) for n, o in C.items()}); s = Image.new('RGB', (6 * 262, len(C) * 172))
    for j, (n, o) in enumerate(C.items()):
        for k in range(6):
            p = o[min(len(o) - 1, (k * 2 + 1) * len(o) // 12)]; im = Image.fromarray(PAL[0][p.v]).resize((256, 168), 0); d = ImageDraw.Draw(im)
            for b in p.harm: d.rectangle([b[0] * 2, b[1] * 3, b[2] * 2, b[3] * 3], outline=(255, 255, 255))
            if p.weak: d.rectangle([p.weak[0] * 2, p.weak[1] * 3, p.weak[2] * 2, p.weak[3] * 3], outline=(0, 0, 0))
            s.paste(im, (k * 262, j * 172))
    s.save('build/%s.png' % name); print(name + ':', sum(map(len, C.values())), 'pictures')
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); save('organist', build())
