"""The Last Waltz, guardian of the Ballroom: every clip of the fight as pictures of 128 x 56 dots, made the way the Organist's are (organist.py: what a clip is, the boxes, the packing).   py tools/lastwaltz.py -> build/lastwaltz.npz, .png
One ball gown with two people in it, back to back: she has a face and can be hurt; he, on the other side, has only a skull, and a rapier.  They turn: 'turn' counts whole turns, 0 is her, a half is him, and the cloth goes round with them, red hers, green his.  Everything behind them turns in 24 pictures, and every clip is a multiple of 24 long."""
import numpy as np, math, os
import organist as O, ballfolk as B
from organist import X, Y, W, H, FLOOR, MD, LT, DK, HOT, CH, QT, RND, ell, seg, rect, grow, sm, play, warn
HP = 160; LEDGES = [(2, 9, 7), (25, 9, 30)]; KEY = dict(s=LT, i=MD, o=DK, h=HOT)
def blob(v, a, x, y, key=KEY):
    """drawing a, the middle of its feet at x, y"""
    x = int(round(x)) - len(a[0]) // 2; y = int(round(y)) - len(a)
    for j, r in enumerate(a):
        for i, c in enumerate(r):
            if c != '.' and 0 <= x + i < W and 0 <= y + j < FLOOR: v[y + j, x + i] = key[c]
FAR = {k: MD for k in 'sih'} | dict(o=DK)
def backdrop(t):
    v = np.full((H, W), DK, np.uint8); v[(Y < 44) & QT & (RND > .72)] = MD
    for cx in (20, 64, 108):                                                             # the windows, and a sky full of nothing
        p = (np.abs(X - cx) < 13) & (Y > 16) & (Y < 44) | (((X - cx) / 13) ** 2 + ((Y - 17) / 13) ** 2 < 1) & (Y <= 17); q = (np.abs(X - cx) < 11) & (Y > 16) & (Y < 43) | (((X - cx) / 11) ** 2 + ((Y - 17) / 11.4) ** 2 < 1) & (Y <= 17); v[p] = MD; v[q] = DK; v[q & (RND > .985)] = LT; v[q & ((X == cx) | (Y % 12 == 5))] = MD
    for cx in (42, 86): v[rect(cx - 3, 0, cx + 4, FLOOR)] = DK; v[0:FLOOR, cx - 3] = MD; v[0:FLOOR, cx + 3] = MD; v[rect(cx - 1, 0, cx + 1, FLOOR) & CH] = MD; v[rect(cx - 5, 0, cx + 6, 3)] = MD
    for i in range(6): k = (t // 6 + i) % 4; x = (i * 24 + t) % 144 - 8; blob(v, B.COUPLE[(0, 1, 2, 1)[k]], x, FLOOR - 1, FAR)      # everybody is still here
    v[FLOOR:] = DK; v[FLOOR] = LT; f = (Y > FLOOR) & (((X - 64) / np.maximum(Y - 40, 1) * 6 // 8 + (Y - FLOOR) // 2) % 2 == 0); v[f] = MD; v[:FLOOR, :4] = DK; v[:FLOOR, 124:] = DK; v[:FLOOR, 3] = v[:FLOOR, 124] = MD
    for x0, y, x1 in LEDGES: v[y * 4 - 1:y * 4 + 5, x0 * 4 - 1:x1 * 4 + 1] = DK; v[y * 4, x0 * 4:x1 * 4] = LT; v[y * 4 + 1, x0 * 4:x1 * 4] = MD; v[y * 4 + 2, x0 * 4:x1 * 4:2] = MD
    return v
class Pic(O.Pic):
    def __init__(s, t): s.v = backdrop(t); s.weak = None; s.harm = []; s.fx = 0; s.shake = 0
def fan(p, x, y, ang, r=13, op=1.):
    """a fan, open by so much, its handle at x, y"""
    dx, dy = X - x, (Y - y) * 1.5; d = np.hypot(dx, dy); a = (np.arctan2(dx, -dy) - math.radians(ang) + math.pi) % (2 * math.pi) - math.pi; m = (d < r) & (np.abs(a) < .18 + .85 * op) & (Y < FLOOR); p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = HOT; p.v[m & (d > r - 2)] = LT; p.v[m & (np.abs((a * 3.4) % 1 - .5) > .36)] = LT; p.v[m & (d < r * .4)] = LT
def her(p, x, y, w, q):
    """her face: porcelain, and a red mask before the eyes"""
    m = ell(x, y, 9 * w, 9.4); p.v[grow(m)] = DK; p.v[m] = LT; p.v[m & CH & (X > x + 5 * w)] = MD; k = (np.abs(Y - y + 1.2 + .5 * np.abs(X - x) / 6) < 2.9) & m; p.v[k] = HOT
    for s in (-1, 1):
        ex = x + s * 4 * w + q['look']; e = q['eye']
        if e > .2: g = ell(ex, y - 1.6, 2.4 * w, 1.9 * e); p.v[g & m] = DK; p.v[ell(ex + q['look'] * .5, y - 1.5, .9, .9) & m] = LT
        else: p.v[rect(ex - 2 * w, y - 1.5, ex + 2 * w + .5, y - .5) & m] = DK
    j = q['jaw']; k = ell(x, y + 5.4 + j * .3, 2.2 * w + j * .35, 1.1 + j * .55) & (Y < y + 9.5 + j * .5); p.v[k] = HOT
    if j > 1.5: p.v[ell(x, y + 5.6 + j * .3, 1.4 * w + j * .3, .4 + j * .45) & k] = DK
def him(p, x, y, w, q):
    """a skull with a moustache, and hollow eyes that have caught fire"""
    m = ell(x, y - 1, 9.2 * w, 8.6) | rect(x - 5 * w, y + 4, x + 5 * w + 1, y + 9.5); p.v[grow(m)] = DK; p.v[m] = LT; p.v[m & CH & (X < x - 5 * w)] = MD
    for s in (-1, 1):
        g = ell(x + s * 4 * w, y - 1, 3 * w, 2.7); p.v[g] = DK
        if q['eye'] > .2: p.v[ell(x + s * 4 * w + q['look'] * .5, y - .8, 1.3 * w, 1.2)] = HOT
        b = seg(x + s, y + 4.4, x + s * 8 * w, y + 2.8, 2.6); p.v[grow(b) & m] = DK; p.v[b] = MD
    p.v[ell(x, y + 2, 1, 1.2)] = DK; p.v[(Y >= y + 6.5) & (Y < y + 9) & m & ((X - x) % 2 < 1)] = DK
def head(p, x, y, q):
    a = 2 * math.pi * q['turn']; c, s = math.cos(a), math.sin(a); r = q['lean']
    for k in (-1, 0, 1): m = seg(x + k * 2 - s * 3, y - 8, x + k * 8 - s * 9 + r, y - 17 - (k == 0) * 2, 3.4); p.solid(m, HOT if k == 0 else LT)      # feathers
    m = ell(x, y - 5, 11.5, 8) | ell(x - s * 4, y, 11, 9); p.solid(m, MD, QT)              # their hair, grown together
    for i in range(5): t_ = i * 1.26 + a; math.cos(t_) > 0 and p.v.__setitem__(rect(x + 10 * math.sin(t_) - .5, y - 9, x + 10 * math.sin(t_) + 1.4, y - 7.5), LT)                                  # pearls
    if c > .12: her(p, x + s * 7, y, .35 + .65 * c, q)
    elif c < -.12: him(p, x - s * 7, y, .35 - .65 * c, q)
    if c > .45 and q['eye'] > .5: p.hit(x + s * 7 - 10, y - 9, x + s * 7 + 10, y + 10)
def gown(p, x, yw, q):
    """the skirt, from the waist down: folds and colours go round"""
    v = np.clip((Y - yw) / max(1, FLOOR - yw), 0, 1); hw = 6 + (19 + 9 * q['flare']) * v ** (.62 - .2 * q['flare']); top = (Y >= yw); lift = 5 * q['flare'] * np.abs((X - x) / 34) ** 2
    m = top & (np.abs(X - x) < hw) & (Y < FLOOR - lift); f = np.arcsin(np.clip((X - x) / hw, -.999, .999)) + 2 * math.pi * q['turn']; hers = np.cos(f) > 0; p.v[grow(m) & (Y < FLOOR)] = DK; p.v[m] = np.where(hers, HOT, MD)[m]; g = np.sin(f * 7); p.v[m & (g > .86) & (v > .12)] = LT; p.v[m & (g < -.8) & (v > .2)] = DK
    h = m & (Y >= FLOOR - lift - 3); p.v[h] = LT; p.v[h & CH & (Y < FLOOR - lift - 1)] = DK; e = m & (np.abs(X - x) > hw - 1.6); p.v[e] = LT; s = m & (np.abs(v - .55 - .06 * np.sin(f * 7)) < .035); p.v[s] = LT
def arm(p, sx, sy, hx, hy, bend=5):
    mx, my = (sx + hx) / 2 + (bend if hx > sx else -bend), (sy + hy) / 2 + 3; m = seg(sx, sy, mx, my, 5) | seg(mx, my, hx, hy, 4); p.solid(m & (Y < FLOOR), LT, CH & (Y > my - 1)); p.solid(ell(hx, hy, 2.8, 2.4) & (Y < FLOOR), LT)
IDLE = dict(x=64., y=15., turn=0., look=0., eye=1., jaw=0., lean=0., flare=0., lx=38., ly=24., rx=90., ry=24., fa=30., fo=1., fan=1., low=0.)
def draw(p, q, t, still=0):
    b = 2 * math.pi * t / 24 * (not still); x, y = q['x'] + 1.6 * math.sin(b) * (1 - still), q['y'] + .8 * math.sin(2 * b) * (1 - still); q = {**q, 'lean': q['lean'] + 2 * math.sin(b)}
    yw = min(FLOOR - 5, y + 21); gown(p, x, yw, q); c = math.cos(2 * math.pi * q['turn'])
    m = (np.abs(X - x) < 8.5 - 4 * np.clip((Y - y - 10) / 12, 0, 1)) & (Y > y + 9) & (Y <= yw + 1) & (Y < FLOOR); p.solid(m, HOT if c > 0 else MD); p.v[m & (np.abs(X - x) < 1)] = LT; p.v[m & (np.abs(np.abs(X - x) - (Y - y - 10) * .35) < .8)] = LT                                                                                # bodice, or waistcoat
    m = rect(x - 2, y + 7, x + 3, y + 12); p.solid(m, LT)
    arm(p, x - 7, y + 13, x + q['lx'] - 64, y + q['ly'] - 15); arm(p, x + 7, y + 13, x + q['rx'] - 64, y + q['ry'] - 15)
    if q['fan'] > .5: fan(p, x + q['lx'] - 64, y + q['ly'] - 16, -q['fa'], 12, q['fo']); fan(p, x + q['rx'] - 64, y + q['ry'] - 16, q['fa'], 12, q['fo'])
    head(p, x, y, q)
def flying(p, t):
    """both fans, round and round the hall, one opposite the other"""
    for i in (0, 1):
        k = t - 20
        if 0 <= k < 56:
            a = k / 56 * 4 * math.pi + i * math.pi; g = sm(k / 8) * (1 - sm((k - 48) / 8)); x = 64 + (26 + 28 * g) * math.cos(a) * (1 if g > 0 else 1); y = 24 + 10 * g + 13 * g * math.sin(a); fan(p, x, y + 3, k * 50 + i * 90, 9, 1); 5 < k < 51 and p.hurt(x - 5, y - 3, x + 5, y + 5)
def lustre(p, x, y):
    for i in range(0, int(max(0, y - 14)), 4): p.v[i:i + 2, int(x)] = LT; p.v[i + 2:i + 4, int(x)] = MD
    blob(p.v, B.LUSTRE[0], x, y)
def lustres(p, t):
    """one, two, three"""
    for x, t0 in ((20, 20), (46, 28), (84, 36), (108, 52), (82, 60), (44, 68)):
        k = t - t0
        if -14 <= k < 5: warn(p, x, t, 8)
        if -8 <= k < 0: lustre(p, x, 2 + (k + 8) * 1.5 + (k % 2))
        elif 0 <= k < 8:
            y = min(FLOOR, 14 + k * k * 1.3); lustre(p, x, y) if y < FLOOR else blob(p.v, B.SPLAT[0], x, FLOOR); y > 16 and p.hurt(x - 8, y - 9, x + 8, y)
        elif 8 <= k < 14: blob(p.v, B.SPLAT[0], x - k + 8, FLOOR); blob(p.v, B.SPLAT[0], x + k - 7, FLOOR)
        if k == 6: p.fx = 9
def guests(p, t):
    """some of the others come over"""
    for t0, d in ((12, 1), (38, -1), (62, 1)):
        k = t - t0; x = (-8 if d > 0 else 136) + d * k * 2.7
        if -10 <= k < 4: warn(p, 10 if d > 0 else 118, t, 6)
        if 0 <= k < 54: blob(p.v, B.COUPLE[(0, 1, 2, 1)[k // 4 % 4]], x, FLOOR - (k % 8 < 3)); p.hurt(x - 5, FLOOR - 13, x + 5, FLOOR)
THRUSTS = ((26, 1, 46), (42, -1, 46), (58, 1, 31), (58, -1, 46), (74, -1, 31), (74, 1, 46))
def rapier(p, q, t):
    for t0, d, y in THRUSTS:
        k = t - t0; x0 = q['x'] + d * 22
        if -11 <= k < 0 and k % 4 < 2: p.v[(np.abs(Y - y) < 1) & ((X - x0) * d > 0) & (X % 6 < 3) & (X > 4) & (X < 124)] = HOT
        if -8 <= k < 9:
            l = 10 if k < 0 else 48 if k < 6 else 48 - (k - 5) * 11; m = seg(x0, y, x0 + d * l, y, 2.2); p.v[grow(m)] = DK; p.v[m] = LT; p.v[seg(x0, y - 3, x0, y + 3, 3)] = HOT
            if 0 <= k < 6: p.hurt(min(x0, x0 + d * l), y - 2, max(x0, x0 + d * l), y + 2)
        if k == 0: p.fx = 16
CLIPS = dict(
    awake=(72, [(0, dict(IDLE, turn=.5, eye=0, lx=52, ly=38, rx=76, ry=38, fan=0, y=17)), (22, dict(turn=.5, eye=0, lx=52, ly=38, rx=76, ry=38)), (40, dict(turn=1, eye=0, y=17, fan=0, flare=.5)), (41, dict(fan=1, fo=0)), (46, dict(eye=0, fo=0)), (50, dict(eye=1, fo=1, jaw=0, flare=0)), (60, dict(jaw=2)), (71, dict(IDLE, turn=1))]),
    idle=(72, [(0, IDLE), (12, dict(look=-1.5, y=15)), (26, dict(y=30, look=0, lx=30, rx=98, ly=28, ry=28)), (46, dict(y=30, look=1, lx=30, rx=98, ly=28, ry=28)), (60, dict(IDLE)), (71, dict(IDLE))]),      # a curtsey
    hurt=(24, [(0, dict(IDLE)), (3, dict(y=9, x=70, jaw=5, eye=.5, turn=.08, lx=26, ly=10, rx=102, ry=10, fa=60)), (12, dict(y=10, x=60, jaw=3, turn=-.1, eye=1)), (23, dict(IDLE))]),
    dead=(96, [(0, dict(IDLE)), (6, dict(y=10, jaw=5, turn=0)), (44, dict(y=12, jaw=5, turn=5, flare=1, lx=22, ly=8, rx=106, ry=8, fan=1)), (45, dict(fan=0)), (52, dict(turn=5.5, flare=.3, y=15, jaw=0, eye=1)), (58, dict(turn=6, eye=0, y=16)), (95, dict(turn=6, eye=0))]),
    whirl=(96, [(0, dict(IDLE)), (12, dict(y=10, turn=.5, lx=48, ly=6, rx=80, ry=6, fa=20, x=64)), (22, dict(turn=2, flare=1, x=64)), (36, dict(x=98, turn=4, y=14)), (56, dict(x=30, turn=7, y=14)), (68, dict(x=64, turn=9, flare=1, y=14, lx=48, ly=6, rx=80, ry=6)), (74, dict(y=31, flare=0, lx=34, ly=26, rx=94, ry=26, jaw=2, turn=9)), (86, dict(y=31, look=1, jaw=2)), (95, dict(IDLE, turn=9))]),
    fans=(96, [(0, dict(IDLE)), (10, dict(lx=48, ly=26, rx=80, ry=26, fo=.2)), (18, dict(lx=26, ly=16, rx=102, ry=16, fo=1, y=13, jaw=2, fan=1)), (20, dict(fan=0)), (74, dict(fan=0, lx=26, ly=16, rx=102, ry=16, y=20)), (76, dict(fan=1, fo=1)), (95, dict(IDLE))]),
    lustres=(96, [(0, dict(IDLE)), (10, dict(lx=42, ly=2, rx=86, ry=2, fo=0, fa=10, jaw=4, y=16)), (46, dict(lx=36, ly=6, rx=92, ry=6, fo=0, y=22, jaw=4)), (78, dict(lx=42, ly=2, rx=86, ry=2, fo=0, y=20, jaw=2)), (95, dict(IDLE))]),
    guests=(120, [(0, dict(IDLE)), (10, dict(lx=24, ly=20, rx=104, ry=20, fa=80, y=12, jaw=2)), (40, dict(y=26, fa=80, turn=0)), (60, dict(y=12, turn=1)), (100, dict(y=26, lx=24, rx=104, fa=80, turn=1, jaw=1)), (119, dict(IDLE, turn=1))]),
    rapier=(96, [(0, dict(IDLE, fan=1)), (12, dict(turn=.5, y=16, fan=0, lx=44, ly=36, rx=84, ry=36, fo=0)), (13, dict(fan=0)), (82, dict(turn=.5, y=16, fan=0, lx=44, ly=36, rx=84, ry=36, fo=0)), (88, dict(fan=1, fo=.5)), (95, dict(IDLE, turn=1))]))
FX = dict(awake={24: 26, 40: 12, 50: 20}, hurt={0: 4}, dead={1: 6, 10: 26, 20: 26, 32: 26, 45: 4, 62: 10, 70: 20, 78: 9}, whirl={6: 26, 22: 17, 36: 17, 50: 17, 64: 17, 74: 10}, fans={8: 15, 20: 17, 34: 17, 48: 17, 62: 17, 76: 15}, lustres={4: 20}, guests={4: 20, 12: 10, 38: 10, 62: 10}, rapier={6: 26}); SHAKE = dict(lustres=tuple((t0 + 6, t0 + 8) for t0 in (20, 28, 36, 52, 60, 68)), dead=((78, 81),))
def ending(p, t):
    """nobody was in it.  The gown sinks; two masks lie side by side"""
    k = t - 60; yw = min(FLOOR - 4, 33 + k * .9); q = dict(IDLE, flare=min(1., k / 16), turn=6); gown(p, 64, yw, q); e = dict(IDLE, eye=0)
    for f, d, t0 in ((her, -1, 60), (him, 1, 60)):
        h = t - t0; y = min(FLOOR - 8, 16 + h * h * .22); x = 64 + d * min(13, 2 + h * .9); f(p, x, y - (3 * math.sin((h - 12) / 6 * math.pi) if 12 <= h < 18 else 0), .8, e)
def build():
    out = {}
    for c, (n, keys) in CLIPS.items():
        assert n % 24 == 0, c; o = []
        for t, q in enumerate(play(keys, n)):
            q = {**IDLE, **q}; still = c == 'awake' and t < 22; p = Pic(t)
            if c == 'dead' and t >= 60: ending(p, t)
            else: draw(p, q, t, still)
            if c == 'whirl':
                if 6 <= t < 24: warn(p, 64, t, 32)
                if 24 <= t < 70: p.hurt(q["x"] - 24, 42, q["x"] + 24, FLOOR); p.weak = p.weak if math.cos(2 * math.pi * q['turn']) > .6 else None
            if c == 'fans': flying(p, t)
            if c == 'lustres': lustres(p, t)
            if c == 'guests': guests(p, t)
            if c == 'rapier': rapier(p, q, t)
            if c == 'dead':
                p.weak = None; p.harm = []
                for i in range(int(max(0, min(t, 80) - 44))):                             # petals
                    k = t - 44 - i; a = (i * 37 % 100) / 100; k > 0 and p.v.__setitem__(rect(8 + a * 112 + 3 * math.sin(k * .4 + i), k * 1.6, 10 + a * 112 + 3 * math.sin(k * .4 + i), k * 1.6 + 1.5) & (Y < FLOOR), HOT if i % 3 else LT)
                if t > 78: p.v[((X * 7 + Y * 13) % 16 < (t - 78)) & (Y != FLOOR)] = DK
            if c == 'awake' and t < 10: p.v[((X * 7 + Y * 13) % 10 >= t) & (Y != FLOOR)] = DK
            p.fx = FX.get(c, {}).get(t, p.fx); p.shake = int(any(a <= t < b for a, b in SHAKE.get(c, ()))); o.append(p)
        out[c] = o
    return out
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O.save('lastwaltz', build())
