#!/usr/bin/env python3
"""The title film -> build/media/film.bin    (528 pictures, 21 s, 12 pictures a beat, 48 a bar)

  bars 0-1   the globe turns, the home towns light up, and we dive in
  bars 2-5   eight fighters, half a bar each: portrait, name, home
  bars 6-7   four quick fights
  bar  8     the curtain opens on Maxwell Sable
  bar  9-10  a fist, the logo, everybody

  film.py                 make it all
  film.py --sheet out.png  only a contact sheet
"""
import math, os, pickle, sys, wave
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import portraits as P, screens as S, fighters as F, filmplay as FP
import voice as V
from pack import CONTINENTS, STAGES, _stage, all_stages
from cache import cached
G, Y, B, R = 0, 1, 2, 3
H, W = 56, 128
YY, XX = np.mgrid[0:H, 0:W]
CHK = (XX + YY) % 2 == 0
BEAT, BAR, NPIC = 12, 48, 528
rnd = np.random.RandomState(3)


def ease(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3


def put(a, src, mask, x, y):
    h, w = src.shape; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x]; a[y0:y1, x0:x1][m] = src[y0 - y:y1 - y, x0 - x:x1 - x][m]


# the captions, by hand: 6 x 7, two-pixel strokes and open middles (Impact, shrunk this far, fills in: H, R and M were blobs)
CAPS = dict(
    A='.####.|##..##|##..##|######|##..##|##..##|##..##', B='#####.|##..##|##..##|#####.|##..##|##..##|#####.',
    C='.####.|##..##|##....|##....|##....|##..##|.####.', D='#####.|##..##|##..##|##..##|##..##|##..##|#####.',
    E='######|##....|##....|#####.|##....|##....|######', F='######|##....|##....|#####.|##....|##....|##....',
    G='.#####|##....|##....|##.###|##..##|##..##|.#####', H='##..##|##..##|##..##|######|##..##|##..##|##..##',
    K='##..##|##..##|##.##.|####..|##.##.|##..##|##..##',
    L='##....|##....|##....|##....|##....|##....|######', M='##..##|######|######|##..##|##..##|##..##|##..##',
    N='##..##|###.##|######|##.###|##..##|##..##|##..##', O='.####.|##..##|##..##|##..##|##..##|##..##|.####.',
    P='#####.|##..##|##..##|#####.|##....|##....|##....', R='#####.|##..##|##..##|#####.|####..|##.##.|##..##',
    S='.#####|##....|##....|.####.|....##|....##|#####.', T='######|######|..##..|..##..|..##..|..##..|..##..',
    U='##..##|##..##|##..##|##..##|##..##|##..##|.####.', V='##..##|##..##|##..##|##..##|##..##|.####.|..##..',
    W='##..##|##..##|##..##|##..##|######|######|##..##', Y='##..##|##..##|##..##|.####.|..##..|..##..|..##..')
BROAD = dict(M='##....##|###..###|########|##.##.##|##....##|##....##|##....##', W='##....##|##....##|##....##|##.##.##|########|###..###|##....##')
BROADER = dict(M='###....###|####..####|##########|###.##.###|###....###|###....###|###....###', W='###....###|###....###|###....###|###.##.###|##########|####..####|###....###')
TALL = {9: (2, 1, 1, 1, 1, 1, 2), 11: (2, 1, 1, 2, 2, 1, 2), 12: (2, 1, 2, 2, 2, 1, 2), 16: (3, 2, 2, 3, 2, 2, 2)}
WIDE = {6: (1,) * 6, 7: (1, 1, 1, 2, 1, 1), 8: (2, 1, 1, 1, 1, 2), 10: (2, 1, 2, 2, 1, 2)}


def cap(ch, w, h):
    if ch == 'I': return np.ones((h, 3 + (w > 8)), bool)
    if ch in 'MW' and w > 6: return S.drawn((BROAD if w < 10 else BROADER)[ch]).repeat(TALL[h], 0)
    return S.drawn(CAPS[ch]).repeat(TALL[h], 0).repeat(WIDE[w], 1)


_w = {}
def word(a, t, cx, y, h=12, c=Y, w=None, shadow=R, scale=1.0):
    """fat letters, blue ink, a red shadow; cx = the middle"""
    k = (t, h, w)
    if k not in _w:
        q = w or max(6, int(h * .62))
        _w[k] = np.hstack([np.hstack([cap(ch, q, h) if ch != ' ' else np.zeros((h, q // 2), bool), np.zeros((h, 1 + (h > 9)), bool)]) for ch in t])
    m = _w[k]
    if scale != 1.0:
        im = Image.fromarray((m * 255).astype(np.uint8)); m = np.asarray(im.resize((max(1, int(m.shape[1] * scale)), max(1, int(m.shape[0] * scale))), Image.BILINEAR)) > 127
    x = int(round(cx - m.shape[1] / 2)); M = np.zeros((H, W), bool); put(M, m, m, x, y)
    sh = np.roll(np.roll(M, 1, 0), 1, 1); sh[0] = False; sh[:, 0] = False
    a[S.grow(M | sh, 1, 1, 1, 1)] = B; a[sh] = shadow; a[M] = c


def small(a, t, x, y, c=Y, ink=True):
    """the game's own little letters"""
    from art import FONT as FT
    M = np.zeros((H, W), bool)
    for i, ch in enumerate(t):
        for r, row in enumerate(FT.get(ch, ['...'] * 5)):
            for q, v in enumerate(row):
                xx = x + i * 4 + q
                if v not in '. 0' and 0 <= xx < W and 0 <= y + r < H: M[y + r, xx] = True
    if ink: a[S.grow(M, 1, 1, 1, 1)] = B
    a[M] = c


# ---------------------------------------------------------------- the globe
def land():
    im = Image.new('L', (720, 360), 0); d = ImageDraw.Draw(im)
    for p in CONTINENTS: d.polygon([((x + 180) * 2, (90 - y) * 2) for x, y in p], fill=1)
    d.rectangle([0, 336, 720, 360], fill=1)
    return np.asarray(im)


HOMES = [(134, -24), (-98, 39), (25, 36), (136, 35), (31, 27), (-22, 64), (-99, 19), (76, 27)]


def globe(a, cy, cx, r, lon, lat0=.35, pins=8):
    """r in columns"""
    x = (XX + .5 - cx) / r; y = -(YY + .5 - cy) * 1.5 / r; q = x * x + y * y; on = q < 1
    z = np.sqrt(np.clip(1 - q, 0, 1))
    y2 = y * math.cos(lat0) + z * math.sin(lat0); z2 = -y * math.sin(lat0) + z * math.cos(lat0)
    la = np.degrees(np.arcsin(np.clip(y2, -1, 1))); lo = (np.degrees(np.arctan2(x, z2)) + lon + 180) % 360
    L = land_[np.clip(((90 - la) * 2).astype(int), 0, 359), np.clip((lo * 2).astype(int), 0, 719)] > 0
    light = -.55 * x + .5 * y + .67 * z
    c = np.where(L, Y, G)
    c = np.where((light < .35) & CHK, np.where(L, R, B), c); c = np.where(light < .02, np.where(L & CHK, R, B), c)
    coast = L & ~(np.roll(L, 1, 0) & np.roll(L, 1, 1)); c = np.where(coast & (light > .02), B, c)
    a[on] = c[on]
    rim = ~on & (((XX + .5 - cx) / (r + 1.5)) ** 2 + ((YY + .5 - cy) * 1.5 / (r + 1.5)) ** 2 < 1); a[rim] = Y
    for k in range(pins):
        lo_, la_ = HOMES[k]; p, t = math.radians(la_), math.radians(lo_ - lon)
        px, py, pz = math.cos(p) * math.sin(t), math.sin(p), math.cos(p) * math.cos(t)
        yy, zz = py * math.cos(lat0) - pz * math.sin(lat0), py * math.sin(lat0) + pz * math.cos(lat0)
        if zz > .1:
            c_, r_ = int(cx + px * r), int(cy - yy * r / 1.5)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if 0 <= r_ + dy < H and 0 <= c_ + dx < W: a[r_ + dy, c_ + dx] = Y if dx == dy == 0 else R


land_ = land()
STARS = [(rnd.randint(0, 128), rnd.randint(0, 56), rnd.randint(0, 40)) for _ in range(60)]


def s_globe(k):
    a = np.full((H, W), B, np.uint8)
    for x, y, p in STARS:
        if (k + p) % 40 > 5: a[y, x] = Y if p % 3 else G
    z = max(0, (k - 70) / 26); r = 30 + 6 * math.sin(k / 96 * 3) + 260 * z ** 3
    cy = 24 + 4 * (1 - z)
    globe(a, cy, 64, r, -170 + k * 4.2, .3, pins=min(8, k // 6))
    if 8 <= k < 42: word(a, 'EIGHT FIGHTERS', 64, 40 + 20 * (1 - ease((k - 8) / 6)), 11)
    if 46 <= k < 76: word(a, 'ONE CROWN', 64, 40 + 20 * (1 - ease((k - 46) / 6)), 12)
    if k > 91: a[:] = np.where(CHK if k < 94 else True, Y, a)
    return a, 0


# ---------------------------------------------------------------- the fighters
_c = {}
def cut(i, beaten=False):
    """a portrait and where it is solid"""
    if (i, beaten) not in _c:
        a, b = P.face(i, beaten), P.face(i, beaten, bg=R); _c[i, beaten] = (a, a == b)
    return _c[i, beaten]


def arena(i, cam, ph=0, y0=1):
    """128 x 56 of an arena: rows 10-63 of the game's screen, and one more line of sky and floor"""
    A = np.array(STG[i][2 + ph], np.uint8); q = A[9 + (0 if y0 else 1):, int(cam):int(cam) + W]
    return q[-H:].copy() if q.shape[0] >= H else np.vstack([q[:H - q.shape[0]], q])


PLACE = ['AUSTRALIA', 'USA', 'GREECE', 'JAPAN', 'EGYPT', 'ICELAND', 'MEXICO', 'INDIA', '???']


def s_fighter(i, k):
    a = arena(i, 8 + k * 2 if i % 2 == 0 else 56 - k * 2, (k // 6) % 2)
    if STAGES[i][3]: a = np.array([Y, G, B, R], np.uint8)[a]
    # speed lines behind the portrait: every other row darkened, sliding
    side = i % 2
    band = (YY + k) % 4 == 0; a[band & ((XX // 6 + YY * 5 + k * 3) % 7 < 4)] = B
    f, m = cut(i)
    if side: f, m = f[:, ::-1], m[:, ::-1]
    t = ease((k + 1) / 7); push = max(0, k - 7) * .35
    x = (-56 + 60 * t + push) if not side else (128 - 60 * t - push)
    M = np.zeros((H, W), bool); put(M, m, m, x, 12); a[S.grow(M, 2, 2, 1, 1)] = B if k % 8 < 6 else Y
    put(a, f, m, x, 12)
    if k >= 5:
        n = P.NAMES[i]; q = ease((k - 4) / 4)
        word(a, n, (94 if not side else 34) + (1 - q) * (60 if not side else -60), 17, 16, w=10 if len(n) < 6 else 8)
    if k >= 9:
        c = PLACE[i]; small(a, c, (94 if not side else 34) - len(c) * 2, 38)
    if k < 2: a[:] = np.where(CHK | (k == 0), Y, a)
    return a, 0


# ---------------------------------------------------------------- the fights
def sprite(a, i, frame, x, y=49, flip=False, col=B, dy=0):
    fr = BUILT[i][1][F.FR[frame]]; r = np.array(fr['rows'], np.uint8); ax = fr['ax']
    if flip: r = r[:, ::-1]; ax = r.shape[1] - 1 - ax
    put(a, np.array([0, 1, col, 0], np.uint8)[r], r > 0, x - ax, y + fr['below'] + 1 - r.shape[0] - dy)


def spark(a, x, y, k):
    for n in range(10):
        t = n * math.pi / 5 + .3
        for q in range(2, 5 + k * 3):
            xx, yy = int(x + math.cos(t) * q * 1.3), int(y + math.sin(t) * q * .8)
            if 0 <= xx < W and 0 <= yy < H: a[yy, xx] = Y if q > 3 else R


FIGHTS = [(0, 1, 1, 'SB_W', 'SB_S', 'CB_S'), (3, 6, 3, 'SP1_W', 'SP1_S', 'JB'), (5, 2, 5, 'SA_W', 'SP1_S', 'SB_S'), (4, 7, 4, 'SP2_W', 'SP2_S', 'SA_S')]


def s_fight(n, k):
    p, q, st, wind, strike, back = FIGHTS[n]; flip = n % 2
    # someone steps in, winds up, lands it; the other goes flying
    cam = 30 + (k if not flip else -k) * .5; shake = 0
    x1, x2, d2 = 34 + min(k, 8) * 2.2, 84, 0; f1, f2 = ('WALK1' if k % 6 < 3 else 'WALK2') if k < 7 else 'IDLE', 'IDLE' if k % 8 < 4 else 'IDLE2'
    if 7 <= k < 11: f1 = wind; f2 = 'BLOCK' if n == 2 else f2
    if k >= 11:
        f1 = strike if k < 17 else 'IDLE'; x1 += min(k - 11, 4) * 2.4; f2 = 'HIT' if k < 22 else 'DOWN'
        t = max(0, k - 12); x2 += t * 4.2; d2 = max(0, t * 5.0 - t * t * .5); shake = (k % 2) * 2 if k < 16 else 0
        if k == 11 or k == 12: x2 = 84
    a = arena(st, max(0, cam) , (k // 6) % 2)
    if flip: x1, x2 = 127 - x1, 127 - x2
    sprite(a, q, f2, x2, flip=not flip, col=R, dy=d2); sprite(a, p, f1, x1, flip=bool(flip), col=B)
    if 11 <= k < 15: spark(a, (x1 + x2) / 2 + (6 if not flip else -6), 27, k - 11)
    if shake: a = np.roll(a, shake, 0); a[:shake] = B
    if k == 11: a = np.array([Y, B, G, R], np.uint8)[a]
    return a, STAGES[st][3]


# ---------------------------------------------------------------- the ringmaster
def s_sable(k):
    a = np.full((H, W), B, np.uint8)
    o = ease((k - 6) / 16) * 46                          # how far the curtain is open
    d = np.hypot(XX - 64, (YY - 30) * 1.5); a[(d < 44) & CHK] = R; a[d < 36] = Y if k % 24 != 12 else R
    a[(d < 36) & (YY % 4 == 0) & CHK] = G
    f, m = cut(8); y = 56 - 46 * ease((k - 10) / 12)
    M = np.zeros((H, W), bool); put(M, m, m, 36, y); a[S.grow(M, 1, 1, 1, 0)] = B
    if k < 26: a[M] = B                                  # a shape, then the man
    else: put(a, f, m, 36, y)
    cur = np.abs(XX - 63.5) > 18 + o - (YY / 55.) ** 2 * -6
    fold = ((XX + (YY // 9)) % 9)
    a[cur] = np.where(fold < 2, B, np.where((fold < 4) & CHK, B, R))[cur]
    fr = YY < 5 + 2 * np.abs(np.sin(XX / 8.)); a[fr] = np.where((XX // 2) % 3 == 0, R, Y)[fr]
    if k >= 28: word(a, 'BEAT THE BOSS', 64, 43 + 14 * (1 - ease((k - 28) / 4)), 11)
    if k > 45: a[:] = B
    return a, 0


# ---------------------------------------------------------------- fist, logo, everybody
def fist(size):
    n = 40; d = P.Ink(P.G); d.im.paste(9, (0, 0) + d.im.size)
    d.blob([(10, 20), (14, 9), (28, 6), (44, 9), (48, 22), (47, 38), (38, 48), (20, 48), (10, 38)], Y, 2)
    for x in (12, 21, 30, 39): d.blob([(x, 12), (x + 4, 8), (x + 8.4, 12), (x + 8, 27), (x + 4, 30), (x + .6, 27)], Y, 1.6)
    d.blob([(9, 30), (18, 28), (33, 31), (36, 37), (30, 41), (15, 40)], Y, 1.8); d.curve([(28, 33), (32, 36), (28, 39)], 1.3)
    d.curve([(14, 14), (17, 12)], 1.2, R); d.curve([(23, 13), (26, 12)], 1.2, R)
    im = d.im.resize((max(2, int(56 * size)), max(2, int(66 * size / 1.5))), Image.NEAREST); a = np.asarray(im)
    return a, a != 9


LOGO = S.logo()
LINE = [[4, 0, 5, 1, 2], [6, 3, 8, 7, 5]]


def s_end(k):
    a = np.full((H, W), B, np.uint8)
    ang = np.arctan2((YY - 28) * 1.5, XX - 63.5) + (0 if k < 12 else (k - 12) * .012)
    ray = np.floor((ang + math.pi) / (2 * math.pi) * 24) % 2 == 0
    if k < 12:                                           # the punch
        a[ray & CHK] = R; f, m = fist(.12 + 3.0 * (k / 11) ** 3); put(a, f, m, 64 - f.shape[1] / 2, 28 - f.shape[0] / 2)
        return a, 0
    j = k - 12
    if j < 3: a[:] = Y; return a, j % 2
    a[ray & CHK & (YY > 26)] = R
    if j >= 14:
        late = j >= 36                                   # five of them, then the other four and the ringmaster
        t0 = 36 if late else 14
        for n in (0, 4, 1, 3, 2):
            i = LINE[late][n]; t = ease((j - t0 - n) / 6)
            if t <= 0: continue
            pose = 'WIN' if (j - t0) % 48 > 30 and n % 2 == 0 else ('IDLE' if (j // 6 + n) % 2 else 'IDLE2')
            sprite(a, i, pose, 14 + n * 25, 61 + 36 * (1 - t), flip=n > 2, col=B if n % 2 == 0 else R)
    s = 1 + 2.2 * (1 - ease((j - 2) / 6))                 # the logo slams down
    L = LOGO
    if s > 1.02:
        im = Image.fromarray(LOGO).resize((int(128 * s), int(27 * s)), Image.NEAREST); L = np.asarray(im)
    y = 0 if j >= 14 else 13 - 13 * ease((j - 9) / 5); y += (j % 2) if 8 <= j < 12 else 0
    put(a, L, np.ones(L.shape, bool), 64 - L.shape[1] / 2, y - (L.shape[0] - 27) / 2)
    if 40 <= j < 52:                                     # a glint along the letters
        x = (j - 40) * 13; g = (np.abs(XX - x + YY) < 4) & (YY < 26) & (a == Y); a[g] = G
    if j >= 46 and (j // 8) % 2 == 0: word(a, 'PRESS FIRE', 64, 45, 9, G)
    return a, 0


def frame(k):
    if k < 96: return s_globe(k)
    if k < 288: return s_fighter((k - 96) // 24, (k - 96) % 24)
    if k < 384: return s_fight((k - 288) // 24, (k - 288) % 24)
    if k < 432: return s_sable(k - 384)
    return s_end(k - 432)


# ---------------------------------------------------------------- the music: two voices, three levels
def music():
    PIC = 2 * FP.FIELD_ENC / FP.CLOCK; b = 12 * PIC; e = b / 2; bar = 4 * b; T = V.Two(11 * bar + .1); on = T.tone
    def kick(t): T.drum(0, t, 190, 45, .06); T.drum(1, t, 190, 45, .06)
    def snare(t, d=.08): T.noise(0, t, d)
    def hat(t): T.noise(0, t, .012, 1)
    # bars 0-1: a gong, a drone, a march building
    T.noise(0, 0, .25, 4); on(1, 0, 2 * bar, 'A1', 'thin')
    for k in range(16):
        if k % 2 == 0 or k > 9: T.drum(1, k * e, 170, 48, .09)
    mel = [('A3', 3), ('E4', 1), ('D4', 1), ('C4', 1), ('B3', 2), ('C4', 3), ('G4', 1), ('F4', 1), ('E4', 3)]
    T.seq(0, e * .6, e, mel, 'brass', gap=.92)
    for k in range(12): snare(2 * bar - 12 * b / 8 + k * b / 8, .02 + .003 * k)
    # bars 2-5: a riff that hits on every new face
    roots = ['A2', 'A2', 'C3', 'C3', 'D3', 'D3', 'F3', 'E3']
    lead = [[('A4', 1), (None, .5), ('A4', .5), ('C5', 1), ('E5', 1)], [('D5', 1), (None, .5), ('C5', .5), ('A4', 2)],
            [('C5', 1), (None, .5), ('C5', .5), ('E5', 1), ('G5', 1)], [('F#5', 1), (None, .5), ('E5', .5), ('C5', 2)],
            [('D5', 1), (None, .5), ('D5', .5), ('F5', 1), ('A5', 1)], [('G5', 1), (None, .5), ('F5', .5), ('D5', 2)],
            [('F5', 1), ('E5', 1), ('F5', 1), ('A5', 1)], [('G#5', 1), ('B5', 1), ('G#5', .5), ('E5', .5), ('B4', 1)]]
    for h in range(8):
        t = 2 * bar + h * 2 * b
        for k in range(8): on(1, t + k * e / 2, e / 2 * .85, V.hz(roots[h]) * (2 if k in (3, 6) else 1), 'bass')
        T.seq(0, t, e, lead[h], 'pluck', gap=.95, bend=-.6)
        kick(t); snare(t + .06, .07); snare(t + b, .09); hat(t + 1.5 * b)
    # bars 6-7: faster, a call and an answer; a crack on each blow (picture 11 of 24)
    for h in range(4):
        t = 6 * bar + h * 2 * b; r = ['A2', 'C3', 'D3', 'E3'][h]
        for k in range(16): on(1, t + k * e / 4, e / 4 * .8, V.hz(r) * (2 if k % 4 == 2 else 1), 'bass')
        T.seq(0, t, e / 2, [(['A4', 'C5', 'D5', 'E5'][h], 1), (['C5', 'E5', 'F5', 'G#5'][h], 1), (['E5', 'G5', 'A5', 'B5'][h], 1.5)], 'pluck')
        T.noise(0, t + 11 * PIC, .10, 4); T.drum(1, t + 11 * PIC, 240, 40, .13); T.noise(0, t + 22 * PIC, .04, 6)
    # bar 8: the ringmaster: a slow, crooked waltz step and a drum roll
    t = 8 * bar
    for k, n in enumerate(['C5', 'B4', 'C5', 'Eb5', 'D5', 'C#5', 'D5', 'F#5']): on(0, t + k * e * .75, e * .6, n, 'pluck', bend=.5)
    for k in range(6): on(1, t + k * e, e * .5, ['C3', 'F#2'][k % 2], 'bass')
    for k in range(16): snare(t + 3 * b + k * b / 16, .015 + .002 * k)
    # bar 9: the punch; then a roll (the title screen has the announcer: src/front.asm); bar 10: the last chord
    t = 9 * bar; q = T.sl(t, b); tt = np.arange(q.stop - q.start) * V.DT; p = np.cumsum(60 + 700 * (tt / b) ** 3) * V.DT % 1; T.v[1][q] = np.where(p < .3, .5, -.5)
    kick(t + b); T.noise(0, t + b + .06, .16, 3)
    t = 10 * bar
    kick(t); T.noise(0, t + .06, .12, 3)
    s = T.sl(t + .18, bar - .5); k = np.arange(s.stop - s.start) * V.DT
    f = np.array([V.hz(n) for n in ('A3', 'C#4', 'E4', 'A4')])[(k / (b / 8)).astype(int) % 4]
    T.v[0][s] = np.where(np.cumsum(f) * V.DT % 1 < .5 - .42 * k / k[-1], .5, -.5); on(1, t + .06, bar - .4, 'A2', 'bass')
    for k in range(20): snare(9 * bar + 1.5 * b + k * b / 8, .015 + .0018 * k)
    for k in range(5): on(1, 9 * bar + 1.5 * b + k * e, e * .7, 'E2', 'bass')
    return T.out()


def sheet(fr, fn, ks, cols=6):
    from PIL import Image as I
    ims = []
    for k in ks: a, c = fr[k]; ims.append(P.PAL[c][a])
    while len(ims) % cols: ims.append(np.zeros((H, W, 3), np.uint8))
    g = np.zeros((H, 3, 3), np.uint8)
    rows = [np.hstack(sum([[m, g] for m in ims[i:i + cols]], [])) for i in range(0, len(ims), cols)]
    a = np.vstack(sum([[r, np.zeros((2, r.shape[1], 3), np.uint8)] for r in rows], []))
    I.fromarray(a).resize((a.shape[1] * 3, int(a.shape[0] * 4.5)), I.NEAREST).save(fn)


BUILT = F.build_all()
STG = cached('stages', ('arenas.py', 'worldtour.py', 'stage.py', 'pack.py'), all_stages)


def main():
    if '--sheet' in sys.argv:
        ks = [4, 24, 40, 60, 80, 90] + [96 + 24 * i + 14 for i in range(8)] + [288 + 24 * n + k for n in range(4) for k in (9, 13, 19)] + [394, 404, 420, 434, 440, 443, 450, 462, 480, 500, 514]
        sheet({k: frame(k) for k in ks}, sys.argv[sys.argv.index('--sheet') + 1], ks); return
    os.makedirs(V.OUT, exist_ok=True); V.speak_all()
    fr = [frame(k) for k in range(NPIC)]
    r = FP.build(os.path.join(V.OUT, 'film.bin'), [(a, np.full(64, c, np.uint8)) for a, c in fr], music(), V.FS)
    pb = FP.playback(r['levels'], r['times']); pb = V.filt(pb, 44100, 80, 6000)
    w = wave.open(os.path.join(V.OUT, 'film.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
    w.writeframes((np.clip(pb * .6, -1, 1) * 32000).astype('<i2').tobytes()); w.close()


if __name__ == '__main__':
    main()
