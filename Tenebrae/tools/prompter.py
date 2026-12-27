"""The Prompter, guardian of the Theatre: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/prompter.py -> build/prompter.npz, .png
He lives in the prompt box in the middle of the stage.  His neck is the script itself, a long scroll with the lines still running along it, and he knows how the play ends.  He whispers, and it happens: the hook, the storm, the curtain, a cardboard Ilse.  Everything behind him moves in 24 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O, sprites as S
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 176; LEDGES = [(2, 9, 7), (25, 9, 30)]; KEY = dict(s=LT, i=MD, o=DK, h=HOT)
def backdrop(t, shut=0.):
    v = np.full((H, W), DK, np.uint8); v[(Y < 34) & (RND > .985)] = LT; k = np.hypot(X - 94, (Y - 17) * 1.5) / 12; v[k < 1.25] = DK; v[k < 1] = LT; v[(k < .8) & CH] = MD; v[(np.abs(X - 94) < 1) & (Y < 9)] = MD      # the paper moon on its string
    for i in range(3):                                                                    # a sea of painted boards
        w = 30 + i * 6 + 2.5 * np.sin((X + (t if i % 2 else -t)) * 2 * np.pi / 24); q = (Y > w) & (Y < FLOOR); v[q] = DK; v[q & (Y < w + 1.6)] = MD; v[q & (Y > w + 3) & QT & (RND > .5)] = MD
    for s in (0, 1):                                                                      # the curtain, drawn to the sides
        e = 13 + 51.5 * shut - Y * .05; q = (X < e) if s == 0 else (X > 127 - e); f = (X // 2 + (0 if s == 0 else 1)) % 4; v[q] = np.where(CH, HOT, DK)[q]; v[q & (f == 0)] = DK; v[q & (f == 2) & CH] = LT; v[(np.abs(X - (e if s == 0 else 127 - e)) < .8)] = LT
    f = 5 + 2 * np.abs(np.sin(X * math.pi / 16)); v[Y < f] = np.where(CH, HOT, DK)[Y < f]; v[(Y >= f - .5) & (Y < f + .8)] = LT                                                                   # and what hangs above it
    v[FLOOR:] = DK; v[FLOOR] = LT; v[FLOOR + 1:][(X[FLOOR + 1:] % 12 > 0)] = np.where(CH, MD, DK)[FLOOR + 1:][(X[FLOOR + 1:] % 12 > 0)]; v[:FLOOR, :3] = DK; v[:FLOOR, 125:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    for x0, y, x1 in LEDGES: v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = DK; v[y * 4, x0 * 4:x1 * 4] = LT; v[y * 4 + 1, x0 * 4:x1 * 4] = MD; v[y * 4 + 2, x0 * 4:x1 * 4:2] = MD
    return v
class Pic(O.Pic):
    def __init__(s, t, shut=0.): s.v = backdrop(t, shut); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0
def face(p, x, y, q, t):
    """old, bald, and all spectacles"""
    e, j, lk = q['eye'], q['jaw'], q['look']
    for s in (-1, 1): p.solid(ell(x + s * 14, y - 1, 4, 5), MD, QT); p.solid(ell(x + s * 12.5, y + 1, 3, 3.4), LT)      # what hair he has; his ears
    p.solid(ell(x, y + 7 + j * .8, 7.5, 5) | rect(x - 7, y + 3, x + 8, y + 7 + j * .8), LT, CH & (X > x + 4)); m = ell(x, y - 1.5, 12, 10.5); p.solid(m, LT, CH & (X > x + 7)); p.v[(np.abs(Y - y + 8) < .6) & (np.abs(X - x) < 6)] = MD; p.v[(np.abs(Y - y + 10) < .6) & (np.abs(X - x) < 4)] = MD
    a = seg(x + 9, y - 6, x + 20, y - 15, 2.4); p.solid(a, LT); p.v[seg(x + 14, y - 10, x + 20, y - 15, 1.2)] = MD                          # a quill behind his ear
    for s in (-1, 1):
        g = ell(x + s * 5.6, y - 1.5, 5, 4); p.v[ell(x + s * 5.6, y - 1.5, 6.2, 5)] = MD; p.v[g] = DK
        if e > .2: p.v[ell(x + s * 5.6 + lk, y - 1.2, 2.4, 2 * e)] = LT; p.v[ell(x + s * 5.6 + lk * 1.4, y - 1.1, 1.3, 1.2 * e)] = HOT
        else: p.v[rect(x + s * 5.6 - 3, y - 1, x + s * 5.6 + 3.5, y)] = LT
        b = seg(x + s * 2, y - 7 + q['rage'], x + s * 9, y - 7.5 - q['rage'], 1.8); p.v[b] = DK
    p.v[seg(x, y - 1, x - .5, y + 3.6, 2.2)] = LT; p.v[rect(x - 2, y + 3.4, x + 2.5, y + 4.4)] = MD
    k = ell(x, y + 7 + j * .5, 3 + j * .35, .8 + j * .62); p.v[k] = DK
    if j > 1.5: p.v[ell(x, y + 7.8 + j * .8, 2 + j * .2, j * .3)] = HOT; p.v[k & (Y < y + 7.4 - j * .1) & (X % 3 > 0)] = LT
    if e > .5: p.hit(x - 12, y - 9, x + 12, y + 11)
def neck(p, x, y, q, t):
    """the script: from the box to his chin"""
    x0, y0, w = 64., 47., 4.2; bx = x + (x0 - x) * .15 + 7 * math.sin(2 * math.pi * t / 24) * q['wave']; n = 40; L = 0; px, py = x0, y0; pts = []
    for i in range(n + 1):
        u = i / n; a = (1 - u) ** 2; b = 2 * u * (1 - u); c = u * u; X0 = a * x0 + b * (x0 * .3 + bx * .7) + c * x; Y0 = a * y0 + b * (min(y0, max(y + 20, 40))) + c * (y + 7); L += math.hypot(X0 - px, Y0 - py); pts.append((X0, Y0, L)); px, py = X0, Y0
    m = np.zeros((H, W), bool); ink = m.copy(); rim = m.copy()
    for X0, Y0, l in pts:
        d = (np.abs(X - X0) < w + .8) & (np.abs(Y - Y0) < 1.3); m |= d; rim = (rim & ~d) | d & (np.abs(X - X0) > w - .3); ink = (ink & ~d) | (d & (np.abs(X - X0) < w - 1.4 - (int(l + t * .5) // 3 % 3)) & (int(l + t * .5) % 3 == 0))
    m &= Y < FLOOR; p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT; p.v[rim & m] = MD; p.v[ink & m] = DK
def box(p, op):
    """the prompt box: a shell with its back to the audience"""
    m = (((X - 64) / 17) ** 2 + ((Y - FLOOR) / 11) ** 2 < 1) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = MD; a = np.arctan2(FLOOR - Y, (X - 64) * .65); p.v[m & (np.abs((a * 9 / math.pi) % 1 - .5) < .14)] = DK; p.v[m & ~(((X - 64) / 15.4) ** 2 + ((Y - FLOOR) / 9.6) ** 2 < 1)] = LT; h = (((X - 64) / 9) ** 2 + ((Y - FLOOR) / 7) ** 2 < 1) & (Y < FLOOR); p.v[h] = DK; op and p.v.__setitem__(h & (Y > FLOOR - 3) & CH, HOT)
def glove(p, x, y, s, point=0.):
    """a white glove, and no arm.  s: which hand; point 1: a finger up"""
    p.solid(ell(x, y, 4.6, 3.8) & (Y < FLOOR), LT, CH & (Y > y + 1)); p.solid(rect(x - 3.5, y + 3, x + 4, y + 6) & (Y < FLOOR), MD)
    for i in range(3): l = 6.5 if i == 1 and point > .5 else 4 if point <= .5 else 1.5; p.v[seg(x + (i - 1) * 2.6, y - 2, x + (i - 1) * 3, y - 2 - l, 2)] = LT
    p.v[seg(x + 1.2, y - 2, x + 1.3, y - 5, .7)] = DK; p.v[seg(x - 1.4, y - 2, x - 1.5, y - 5, .7)] = DK; p.v[seg(x - s * 4, y, x - s * 6.5, y - 2.4, 2)] = LT
IDLE = dict(x=64., y=17., look=0., eye=1., jaw=0., rage=0., wave=1., lx=34., ly=30., rx=94., ry=30., lp=0., rp=1., hands=1.)
def draw(p, q, t, still=0):
    b = 2 * math.pi * t / 24 * (not still); x, y = q['x'] + 2 * math.sin(b) * q['wave'], q['y'] + math.cos(2 * b) * .8 * q['wave']; neck(p, x, y, q, t); box(p, q['eye'] > .2)
    if q['hands'] > .5: glove(p, q['lx'], q['ly'] + 1.6 * math.sin(b), -1, q['lp']); glove(p, q['rx'], q['ry'] - 1.6 * math.sin(b), 1, q['rp'])
    face(p, x, y, q, t)
def hook(p, t):
    """off with her: a crook from the wings, low, from either side; then one for whoever sits on a ledge"""
    for t0, d, y, far in ((16, 1, 46, 92), (40, -1, 46, 36), (62, 1, 31, 38), (62, -1, 31, 90)):
        k = t - t0
        if -12 <= k < 4 and k % 4 < 2: p.v[(np.abs(Y - y) < 1) & (X % 8 < 4) & ((X < far) if d > 0 else (X > far)) & (X > 4) & (X < 124)] = HOT
        if 0 <= k < 24:
            r = sm(k / 9) if k < 14 else 1 - sm((k - 14) / 9); x = (-8 + (far + 8) * r) if d > 0 else (136 - (136 - far) * r); m = seg(-9 if d > 0 else 137, y, x, y, 2.6); c = np.hypot(X - x, (Y - y + 4) * 1.4); m |= (np.abs(c - 6) < 1.5) & ((X - x) * d > -1.5) | (np.abs(c - 6) < 1.5) & (Y < y - 5); m &= Y < FLOOR; p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT; p.v[m & (np.abs(Y - y) < 2) & ((X * d - x * d) % 8 < 2)] = HOT
            if d > 0: p.hurt(3, y - 2, x + 6, y + 2)
            else: p.hurt(x - 6, y - 2, 125, y + 2)
        if k == 0: p.fx = 17
def bolt(p, x, t):
    pts = [(x + (0, 6, -4, 5, -2)[i], 5 + i * 11.75) for i in range(5)]
    m = np.zeros((H, W), bool)
    for a, b in zip(pts, pts[1:]): m |= seg(*a, *b, 5)
    m &= Y < FLOOR; p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = LT if t % 2 else HOT; p.hurt(x - 5, 5, x + 6, FLOOR)
def storm(p, t):
    """painted lightning, on strings"""
    for x, t0 in ((24, 20), (104, 28), (46, 36), (84, 44), (20, 56), (64, 56), (108, 56), (42, 72), (86, 72)):
        k = t - t0
        if -14 <= k < 0: warn(p, x, t, 6); k > -7 and p.v.__setitem__(rect(x - 1, 0, x + 1, 12 + k), MD)
        if 0 <= k < 6: bolt(p, x, k)
        if k == 0: p.fx = 9
def shutness(t): return .72 * sm((t - 22) / 12) * (1 - sm((t - 66) / 16))
def double(p, t):
    """the part of Ilse Varr is played by a piece of cardboard"""
    for t0, d in ((10, 1), (62, -1)):
        k = t - t0
        if not 0 <= k < 50: continue
        r = sm(k / 14) * (1 - sm((k - 36) / 12)); x = (-20 + 50 * r) if d > 0 else (148 - 50 * r); hit = 20 <= k < 32; a = S.POSES[(16 if hit else 0) + (d < 0)]; w = len(a[0]) * 2
        if 6 <= k < 20: warn(p, 52 if d > 0 else 76, t, 16)
        a = [''.join(c * 2 for c in l) for l in a for _ in (0, 1)]; tilt = math.sin(k * .8) * 1.4 * (k < 14 or k > 36); yb = FLOOR - 1; m = np.zeros((H, W), bool); v = p.v.copy()
        for j, l in enumerate(a):
            for i, c in enumerate(l):
                xx, yy = int(x - w // 2 + i + tilt * (len(a) - j) / 12), yb - len(a) + j
                if c != '.' and 0 <= xx < W and 0 <= yy < FLOOR: m[yy, xx] = 1; v[yy, xx] = KEY[c]
        p.v[grow(grow(m)) & (Y < FLOOR)] = LT; p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = v[m]; p.v[rect(x - 1, FLOOR - 2, x + 2, FLOOR)] = MD                   # cut out along the line
        if 0 < r: x > 0 and x < 128 and p.hurt(x - 8, FLOOR - 26, x + 8, FLOOR)
        if hit:
            y = FLOOR - 18 + (k - 20) * .5; s = seg(x + d * 12, y, x + d * 38, y + 2, 3.4); p.v[grow(s)] = DK; p.v[s] = LT; p.v[seg(x + d * 11, y - 4, x + d * 11, y + 4, 3)] = HOT; k < 28 and p.hurt(min(x + d * 10, x + d * 40), y - 4, max(x + d * 10, x + d * 40), y + 9)
        if k == 20: p.fx = 16
        if k == 0: p.fx = 10
CLIPS = dict(
    awake=(72, [(0, dict(IDLE, y=52, eye=0, hands=0, wave=0)), (20, dict(y=52, eye=0, wave=0)), (36, dict(y=20, eye=0, wave=1, look=0)), (42, dict(eye=0, hands=0)), (43, dict(hands=1, lx=48, ly=44, rx=80, ry=44)), (48, dict(eye=1, jaw=0, y=15)), (58, dict(jaw=5, rage=1)), (71, dict(IDLE))]),
    idle=(72, [(0, IDLE), (12, dict(look=-1.5, x=60)), (26, dict(y=30, x=58, look=0, lx=26, ly=40)), (40, dict(y=31, x=70, look=1.5, jaw=1.5, rx=100, ry=40)), (50, dict(y=30, x=68, look=0)), (71, dict(IDLE))]),
    hurt=(24, [(0, dict(IDLE)), (3, dict(x=72, y=10, jaw=5, eye=.4, wave=2, lx=26, ly=16, rx=106, ry=16)), (9, dict(x=56, y=12, eye=1, rage=-1)), (15, dict(x=68, jaw=2)), (23, dict(IDLE))]),
    dead=(120, [(0, dict(IDLE)), (6, dict(y=10, jaw=6, wave=2, rage=-1, lx=24, ly=14, rx=106, ry=14, lp=0, rp=0)), (30, dict(x=78, y=14, jaw=6, eye=1)), (40, dict(x=50, y=12, jaw=2)), (52, dict(x=64, y=20, eye=.4, jaw=0, wave=0)), (58, dict(eye=0)), (70, dict(y=58, x=64, lx=50, ly=44, rx=78, ry=44)), (76, dict(ly=62, ry=62)), (119, dict(y=60))]),
    hook=(96, [(0, dict(IDLE)), (8, dict(jaw=4, rp=1, rx=100, ry=16, y=13)), (30, dict(jaw=1, look=2)), (36, dict(jaw=4, lp=1, lx=28, ly=16, rp=0)), (56, dict(jaw=1, look=-2)), (62, dict(jaw=5, look=0, lp=1, rp=1, y=20)), (86, dict(jaw=0, y=20)), (95, dict(IDLE))]),
    storm=(96, [(0, dict(IDLE)), (10, dict(jaw=5, y=22, lx=22, ly=14, rx=106, ry=14, lp=0, rp=0, rage=1)), (48, dict(jaw=3, y=26, x=60)), (76, dict(jaw=5, y=22, x=68)), (95, dict(IDLE))]),
    curtain=(96, [(0, dict(IDLE)), (10, dict(lx=26, ly=24, rx=102, ry=24, lp=0, rp=0, jaw=3)), (20, dict(lx=22, rx=106, y=14)), (36, dict(lx=50, ly=20, rx=78, ry=20, y=12, x=64, jaw=1)), (50, dict(y=27, wave=.4, lx=50, rx=78, ly=16, ry=16)), (64, dict(y=27, lx=50, rx=78)), (82, dict(lx=26, rx=102, y=17, wave=1)), (95, dict(IDLE))]),
    double=(120, [(0, dict(IDLE)), (10, dict(x=74, jaw=3, look=-2, lx=36, ly=10, rx=98)), (46, dict(x=76, jaw=1, look=-2, lx=36, ly=10, rx=98)), (62, dict(x=54, jaw=3, look=2, lx=30, ly=30, rx=92, ry=10)), (100, dict(x=52, jaw=1, look=2, rx=92, ry=10)), (119, dict(IDLE))]),
    lunge=(96, [(0, dict(IDLE)), (14, dict(x=80, y=9, jaw=5, rage=1, wave=0)), (22, dict(x=82, y=8, wave=0)), (28, dict(x=26, y=38, jaw=6)), (40, dict(x=25, y=39, jaw=0)), (52, dict(x=48, y=9, jaw=5)), (60, dict(x=46, y=8)), (66, dict(x=102, y=38, jaw=6)), (78, dict(x=103, y=39, jaw=0)), (95, dict(IDLE))]))
FX = dict(awake={22: 10, 36: 12, 52: 20}, hurt={0: 4}, dead={1: 6, 12: 12, 24: 12, 40: 12, 70: 9, 88: 17}, hook={6: 20}, storm={6: 20}, curtain={6: 20, 22: 17, 34: 9, 66: 17}, double={4: 20}, lunge={8: 12, 24: 3, 28: 9, 56: 12, 62: 3, 66: 9}); SHAKE = dict(lunge=((28, 31), (66, 69)), curtain=((34, 36),), storm=((56, 59),), dead=((70, 73),))
def build():
    out = {}
    for c, (n, keys) in CLIPS.items():
        assert n % 24 == 0, c; o = []
        for t, q in enumerate(play(keys, n)):
            q = {**IDLE, **q}; shut = shutness(t) if c == 'curtain' else sm((t - 84) / 18) if c == 'dead' else 0.; p = Pic(t, 0. if c == 'dead' else shut)
            if c == 'awake' and t < 36 or c == 'dead' and t >= 60:                       # down in his box: only what sticks out of it
                draw(p, dict(q, hands=0), t, 1) if q['y'] < 50 else box(p, 0); box(p, 0) if q['y'] > 34 else None
                if c == 'dead' and t < 76: glove(p, q['lx'], q['ly'], -1); glove(p, q['rx'], q['ry'], 1)
            else: draw(p, q, t)
            if c == 'curtain':
                e = 13 + 51.5 * shut
                if 4 <= t < 24 and t % 6 < 3: p.v[FLOOR - 1:FLOOR + 1, 4:46] = HOT; p.v[FLOOR - 1:FLOOR + 1, 82:124] = HOT
                if 24 <= t < 76 and e > 20: p.hurt(3, 6, e - 5, FLOOR); p.hurt(132 - e, 6, 125, FLOOR)
            if c == 'hook': hook(p, t)
            if c == 'storm': storm(p, t)
            if c == 'double': double(p, t)
            if c == 'lunge':
                if 12 <= t < 27: warn(p, 26, t, 13)
                if 48 <= t < 65: warn(p, 102, t, 13)
                if 24 <= t < 31 or 62 <= t < 69: p.hurt(q['x'] - 11, q['y'] - 6, q['x'] + 11, q['y'] + 14)
            if c == 'dead':
                p.weak = None; p.harm = []
                for i in range(int(max(0, min(t, 100) - 10) * .5)):                       # the whole play comes loose
                    k = t - 10 - i * 2; a = (i * 37 % 100) / 100; x = 10 + a * 108 + 5 * math.sin(k * .3 + i); y = k * 1.1 - 4; k > 0 and p.v.__setitem__(rect(x, y, x + 5, y + 3) & (Y < FLOOR), LT); k > 0 and p.v.__setitem__(rect(x + 1, y + 1, x + 4, y + 2) & (Y < FLOOR), DK)
                if shut > 0: b = backdrop(t, shut); m = (X < 13 + 51.5 * shut - Y * .05) | (X > 114 - 51.5 * shut + Y * .05); m &= Y < FLOOR; p.v[m] = b[m]             # and the curtain
                if t > 104: p.v[((X * 7 + Y * 13) % 16 < (t - 104) * 1.2) & (Y != FLOOR)] = DK
            if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
            p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(any(a <= t < b for a, b in SHAKE.get(c, ()))); o.append(p)
        out[c] = o
    return out
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('prompter', build())
