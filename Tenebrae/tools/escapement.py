"""The Escapement, guardian of the Clock Tower: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/escapement.py -> build/escapement.npz, .png
A dial with a face, hung in the works: a toothed rim that jerks on tick by tick, an anchor rocking over it like horns, its two hands for a moustache, and the great candle's flame for a nose.  Everything turns in twelve pictures, and every clip is a multiple of twelve long."""
import numpy as np, math, os
import organist as O
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn, pack
HP = 176; LEDGES = [(2, 9, 7), (25, 9, 30)]; FACE = 16.                                  # the dial is so far across, from its middle
def tick(t): k = t % 12; return t // 12 + sm(k / 3)                                       # a jerk, then still: how many teeth
def wheel(v, gx, gy, r, n, a, col=MD, spokes=0):
    p = np.hypot(X - gx, (Y - gy) * 1.5); th = np.arctan2((Y - gy) * 1.5, X - gx) * n + a * 2 * math.pi; q = p < r + 3 * (np.sin(th) > 0); v[q] = DK; e = q & (p > r - 1.6); v[e] = col
    v[(p < r - 1.6) & (p > 3) & (np.sin(np.arctan2((Y - gy) * 1.5, X - gx) * 4 + a * 8 * math.pi / n) > .93)] = col; v[(p < 3) & (p > 1.4)] = col
def backdrop(t):
    v = np.full((H, W), DK, np.uint8); v[(Y < 50) & QT & (RND > .6)] = MD; a = tick(t)
    wheel(v, 12, 16, 17, 12, a); wheel(v, 116, 14, 18, 12, -a); wheel(v, 36, 44, 13, 10, -a); wheel(v, 95, 45, 12, 10, a)
    for x in (30, 98): v[0:30, x] = np.where(Y[0:30, x] % 4 < 2, MD, DK)
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][CH[FLOOR + 1:]] = MD; v[:FLOOR, :4] = DK; v[:FLOOR, 124:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    for x0, y, x1 in LEDGES: v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = DK; v[y * 4, x0 * 4:x1 * 4] = LT; v[y * 4 + 1, x0 * 4:x1 * 4] = MD; v[y * 4 + 2, x0 * 4:x1 * 4:2] = MD
    return v
class Pic(O.Pic):
    def __init__(s, t): s.v = backdrop(t); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0
def clockhand(p, x, y, ang, l, w=2.4, red=0, tail=3):
    """one of its hands: ang in degrees, 0 up, 90 to the right; it ends in a spade"""
    a = math.radians(ang); dx, dy = math.sin(a), -math.cos(a) / 1.5; U = (X - x) * math.sin(a) - (Y - y) * 1.5 * math.cos(a); V = np.abs((X - x) * math.cos(a) + (Y - y) * 1.5 * math.sin(a))
    m = (U > -tail) & (U < l) & (V < w / 2) | (U > l - 8) & (U < l + 2) & (V < np.where(U < l - 5, U - l + 8, (l + 2 - U) * .5) * 1.1 + .5); m &= Y < FLOOR
    p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = HOT if red else LT; return x + dx * l, y + dy * l
def face(p, x, y, q, t):
    r = FACE; a = tick(t) + q['spin']; P = np.hypot(X - x, (Y - y) * 1.5); th = np.arctan2((Y - y) * 1.5, X - x)
    rock = 8 * math.sin(math.pi * tick(t)) if q['eye'] > .1 else 0                       # the anchor
    m = seg(x, y - 21, x, y - 8, 3); p.solid(m & (Y < FLOOR), MD)
    for s in (-1, 1):
        ex, ey = x + s * 19, y - 11 + s * rock / 5; m = seg(x, y - 15, x + s * 12, y - 16 + s * rock / 8, 4.5) | seg(x + s * 12, y - 16 + s * rock / 8, ex, ey, 4); p.solid(m & (Y < FLOOR), LT, CH & (Y > y - 15)); p.v[ell(ex, ey + 1, 1.5, 1.2)] = HOT
    fr = (th * 10 / (2 * math.pi) + a) % 1; m = (P < r + 3.4 + 5 * np.clip(1 - fr * 1.5, 0, 1)) & (Y < FLOOR); p.solid(m, MD); p.v[m & (P > r + 3.4)] = LT               # sixty teeth would be too many: ten, raked
    m = (P < r) & (Y < FLOOR); p.v[(P < r + 1.4) & (Y < FLOOR)] = DK; p.v[m] = LT
    n = np.abs(((th / (2 * math.pi) * 12) + .5) % 1 - .5) < .09; p.v[m & (P > r - 4) & (P < r - 1.5) & n] = DK
    for s in (-1, 1):                                                                    # keyholes for eyes
        kx, ky = x + s * 5.5 + q['look'], y - 2.8; e = q['eye']
        if e < .2: p.v[rect(kx - 2.5, ky + .5, kx + 3, ky + 1.5) & m] = DK; continue
        k = ell(kx, ky - .4, 3.1, 2.3 * e) | (np.abs(X - kx) < 1 + (Y - ky) * .35) & (Y > ky) & (Y < ky + 3.6 * e); p.v[k & m] = DK; p.v[ell(kx + q['look'] * .4, ky - .3, 1.4, 1.1 * e) & m] = HOT
        b = seg(kx - 3.5, ky - 3.4 - s * q['rage'], kx + 3.5, ky - 3.4 + s * q['rage'], 1.4); p.v[b & m] = DK
    j = q['jaw']; k = rect(x - 5 - (j > 2), y + 6.6, x + 6 + (j > 2), y + 7.7 + j * .8) & (P < r + 1); p.v[k] = DK
    if j > 1.5: p.v[k & (Y > y + 7.5) & (Y < y + 6.4 + j * .8) & (np.abs(X - x) < 4)] = HOT; p.v[k & (Y < y + 7.6) & ((X - x) % 4 < 2)] = LT; p.v[k & (Y > y + 6.4 + j * .8) & ((X - x) % 4 >= 2)] = LT
    if q['flame'] > .1: fl = q['flame']; f = [(0, 0), (1, -1), (0, 1), (-1, 0)][t // 2 % 4]; p.v[ell(x, y + 1.2, 2.6, 2.6)] = DK; p.v[ell(x + f[0] * .4, y + .6 - fl, 1.6, 2.4 * fl)] = HOT; p.v[rect(x - .5, y + .6, x + 1.5, y + 3)] = MD
    else: p.v[ell(x, y + 1.5, 1.6, 1.4)] = DK
def bob(p, bx, by, x, y, red=0):
    m = seg(x, y, bx, by, 2); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m & (Y < FLOOR)] = MD; m = np.hypot(X - bx, (Y - by) * 1.5) < 8.5; p.solid(m & (Y < FLOOR), HOT if red else LT, None); d = np.hypot(X - bx, (Y - by) * 1.5); p.v[m & (d < 6) & (d > 4.6)] = DK; p.v[m & (d < 2.4)] = LT if red else MD
def cogs(p, x, y, r, a):
    P = np.hypot(X - x, (Y - y) * 1.5); th = np.arctan2((Y - y) * 1.5, X - x); m = P < r + 2.2 * (np.sin(th * 8 + a) > 0); p.v[grow(m) & (Y < FLOOR)] = DK; m &= Y < FLOOR; p.v[m] = LT; p.v[m & (P < r - 3)] = DK; p.v[m & (P < r - 2.5) & (np.abs(np.sin(th * 2 + a / 4)) < .4)] = MD; p.v[m & (P < 2.6)] = HOT; p.hurt(x - 6, y - 4.5, x + 6, y + 5)
def weight(p, x, y):
    for i in range(0, int(max(0, y - 13)), 4): p.v[i:i + 2, int(x)] = LT; p.v[i + 2:i + 4, int(x)] = MD
    p.solid(rect(x - 5, y - 11, x + 6, y) & (Y < FLOOR), LT, CH & (X > x)); p.v[rect(x - 5, y - 9, x + 6, y - 8)] = DK; p.v[rect(x - 5, y - 3, x + 6, y - 2)] = HOT; p.v[rect(x - 1, y - 13, x + 2, y - 11)] = LT
IDLE = dict(x=64., y=17., look=0., eye=1., jaw=0., rage=0., flame=1., spin=0., h1=-104., h2=104., l1=18., l2=18., out=0., bx=64., by=41., bl=1.)
def draw(p, q, t, red=0, bobred=0):
    b = 2 * math.pi * t / 24; x, y = q['x'], q['y'] + (.7 * math.sin(b) if q['eye'] > .1 else 0)
    if q['bl'] > .5: bx = q['bx'] + 3 * math.sin(math.pi * t / 12) * (not bobred and q['eye'] > .1); bob(p, bx, q['by'], x, y + 8, bobred)
    face(p, x, y, q, t); o = q['out']; hx = q.get('hx1', x); m = 3 * math.sin(math.pi * t / 6) * (q['eye'] > .1)                                                  # the moustache
    if o < .5: clockhand(p, x - 2, y + 3.6, q['h1'] + m, q['l1']); clockhand(p, x + 2, y + 3.6, q['h2'] - m, q['l2'])
    if q['eye'] > .5: p.hit(x - 12, y - 8, x + 12, y + 9)
def stabs(p, q, t):
    """its hands leave it, hang over the floor, and come down one after the other; the third time both, crossed over"""
    for i, (x, t0) in enumerate(((22, 10), (104, 22), (44, 40), (84, 40))):
        k = t - t0
        if 0 <= k < 14: warn(p, x, t, 5)
        if -4 <= k < 24:
            y = -14 + 20 * sm((k + 4) / 9) if k < 14 else min(FLOOR - 17, 6 + (k - 13) * 11) if k < 19 else FLOOR - 17 - 60 * sm((k - 19) / 6); clockhand(p, x, y, 180, 24, 3, k >= 10, 4)
            if 14 <= k < 20: p.hurt(x - 4, y - 2, x + 5, min(FLOOR, y + 18))
        if k == 15: p.fx = 9
        elif k == 0: p.fx = 26
def rolling(p, t):
    """wheels let loose from both sides, low; and one that bounces"""
    for t0, d, bounce in ((14, 1, 0), (34, -1, 0), (52, 1, 1), (62, -1, 0)):
        k = t - t0; x0 = -8 if d > 0 else 136
        if -12 <= k < 0: warn(p, 10 if d > 0 else 118, t, 6)
        if 0 <= k < 48:
            x = x0 + d * k * 3.1; y = FLOOR - 6.5 - (abs(math.sin(k * math.pi / 15)) * 17 if bounce else 0)
            if -10 < x < 138: cogs(p, x, y, 7.6, d * k * 1.2)
        if k == 0: p.fx = 10
def weights(p, t):
    for i, x in enumerate((64, 26, 102, 46, 82, 14, 114)):
        k = t - 12 - i * 9
        if -10 <= k < 4: warn(p, x, t, 5)
        if -8 <= k < 0: weight(p, x, -2 + (k + 8) * 1.2)
        elif 0 <= k < 22:
            y = min(FLOOR, 8 + k * k * 1.1) if k < 12 else FLOOR - (k - 12) ** 2 * .7; y > 1 and weight(p, x, y)
            if y > 12 and k < 8: p.hurt(x - 5, y - 9, x + 6, y)
        if k == 7: p.fx = 9
CLIPS = dict(
    awake=(60, [(0, dict(IDLE, eye=0, flame=0, y=20, h1=-20, h2=8, l1=14, l2=11)), (18, dict(eye=0, flame=0, y=20, h1=-20, h2=8)), (26, dict(h1=-104, h2=104, l1=17, l2=17, eye=0, flame=0)), (30, dict(eye=0, flame=1, y=20)), (36, dict(eye=1, jaw=4, rage=1)), (52, dict(jaw=4, y=15, rage=1)), (59, dict(IDLE))]),
    idle=(72, [(0, IDLE), (14, dict(look=-1.5, y=17, by=41)), (28, dict(y=33, look=0, by=48, bl=1)), (40, dict(look=1.5)), (54, dict(y=33, look=0, by=48)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(y=10, x=69, jaw=5, eye=.35, spin=.4, h1=-60, h2=60)), (8, dict(x=60, spin=.2)), (13, dict(y=11, x=66, jaw=3, eye=1, rage=2, h1=-65, h2=65)), (23, dict(IDLE))]),
    dead=(96, [(0, dict(IDLE)), (6, dict(y=12, jaw=5, eye=1, x=64, spin=0)), (40, dict(y=16, jaw=5, eye=1, x=65, spin=9, h1=-104 - 720, h2=104 + 720)), (48, dict(y=16, eye=.3, flame=1, jaw=2, x=62)), (54, dict(flame=0, eye=0, spin=9.4)), (62, dict(y=38, x=60, jaw=0, h1=-160 - 720, h2=170 + 720, by=47)), (95, dict(y=38, x=60, spin=9.4))]),
    pendulum=(84, [(0, dict(IDLE, bl=1)), (10, dict(y=10, jaw=1, rage=1)), (72, dict(y=10, jaw=1, rage=1)), (83, dict(IDLE))]),
    stabs=(72, [(0, dict(IDLE)), (6, dict(y=12, jaw=3, h1=-180, h2=180, l1=2, l2=2)), (60, dict(y=12, jaw=3, h1=-180, h2=180, l1=2, l2=2, rage=1.5)), (71, dict(IDLE))]),
    wheels=(108, [(0, dict(IDLE)), (10, dict(y=13, jaw=4, rage=1, spin=0)), (92, dict(y=13, jaw=4, spin=6, rage=1)), (107, dict(IDLE, spin=6))]),
    weights=(96, [(0, dict(IDLE)), (10, dict(y=20, jaw=2, rage=1)), (84, dict(y=20, jaw=2)), (95, dict(IDLE))]),
    saw=(84, [(0, dict(IDLE)), (12, dict(y=6, rage=2, spin=0, jaw=0, by=30)), (20, dict(y=6, x=64, spin=1, by=30, rage=2)), (26, dict(y=36, x=64, spin=3, jaw=3, by=44)), (40, dict(x=45, y=36, spin=8)), (58, dict(x=83, y=36, spin=16, rage=2)), (66, dict(x=70, y=36, spin=18, jaw=3)), (83, dict(IDLE, spin=20))]))
FX = dict(awake={18: 26, 30: 12, 38: 25}, hurt={0: 4}, dead={1: 6, 10: 26, 22: 26, 34: 26, 48: 12, 62: 9, 70: 9}, pendulum={8: 26, 24: 8, 40: 8, 56: 8}, wheels={4: 26}, weights={3: 26}, saw={6: 26, 26: 9, 34: 12, 46: 12, 58: 12}); SHAKE = dict(dead=((62, 70),), stabs=((25, 28), (37, 40), (55, 60)), saw=((26, 31),), weights=tuple((19 + i * 9, 21 + i * 9) for i in range(7)))
def build():
    out = {}
    for c, (n, keys) in CLIPS.items():
        assert n % 12 == 0, c; o = []
        for t, q in enumerate(play(keys, n)):
            q = {**IDLE, **q}; still = c == 'awake' and t < 20 or c == 'dead' and t >= 54; T = 0 if still else t; p = Pic(T); swing = c == 'pendulum' and 14 <= t < 70
            if c == 'pendulum':                                                          # twice across the hall and back, its lowest point in the middle
                k = sm((t - 6) / 10) * (1 - sm((t - 68) / 12)); a = math.cos((t - 16) * math.pi / 18) * (1 if t >= 16 else sm((t - 6) / 10)); q['bx'] = 64 + 52 * a * k; q['by'] = 41 + k * (4.5 - 13 * a * a)
                if 4 <= t < 16: warn(p, 112, t, 9)
                if t < 16: q['bx'] = 64 + 52 * sm((t - 5) / 11); q['by'] = 41 - 9 * sm((t - 5) / 11)
            draw(p, q, T, 0, swing)
            if swing: p.hurt(q['bx'] - 7, q['by'] - 5, q['bx'] + 7, q['by'] + 5)
            if c == 'stabs': stabs(p, q, t)
            if c == 'wheels': rolling(p, t)
            if c == 'weights': weights(p, t)
            if c == 'saw':
                if 6 <= t < 26: warn(p, 64, t, 20)
                if 22 <= t < 67: p.hurt(q['x'] - 15, q['y'] - 9, q['x'] + 15, q['y'] + 13)
                if 27 <= t < 66:
                    for i in range(5): d = (t * 7 + i * 13) % 17; z = -1 if (t // 2 + i) % 2 else 1; p.v[rect(q['x'] + z * (9 + d), FLOOR - 1 - (i * 3 + t) % 9, q['x'] + z * (9 + d) + 2, FLOOR - (i * 3 + t) % 9)] = HOT if i % 2 else LT      # sparks
            if c == 'dead':
                p.weak = None; p.harm = []
                for i in range(int(max(0, t - 40) * 1.0)):                               # its teeth, its springs
                    k = t - 40 - i; a = (i * 37 % 100) / 100 * 2 * math.pi; x, y = 62 + math.cos(a) * k * 2.6, 20 + math.sin(a) * k * 1.4 + k * k * .09; p.v[rect(x, y, x + 3, y + 2) & (Y < FLOOR)] = (LT, MD, HOT)[i % 3]
                if t > 72: p.v[((X * 7 + Y * 13) % 16 < (t - 72) * .75) & (Y != FLOOR)] = DK          # and it is dark
            if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
            p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(any(a <= t < b for a, b in SHAKE.get(c, ()))); o.append(p)
        out[c] = o
    return out
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('escapement', build())
