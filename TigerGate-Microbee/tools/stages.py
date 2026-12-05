"""stages.py - the scenery.  Three layers: the far one (480 x 88, quarter speed), the middle one (960 x 112, its top at
line 40) and the floor (320 x 48 at line 152) in perspective.  Below its line 48 the middle layer is solid."""
from cellart import *
FARW, FARH, MIDW, MIDH = 480, 88, 960, 112
B = 111                     # the foot of the middle layer


# ---------------------------------------------------------------- pieces
def peak(cv, cx, top, hw, col, base=None, cap=WHITE, capf=.3, seed=0, hatch=True):
    base = base or cv.h; r = random.Random(seed * 77 + cx); n = 9; L, R = [], []
    for i in range(n + 1):
        t = i / n; y = top + (base - top) * t; e = t ** 1.25
        L.append((cx - 3 - hw * e + r.uniform(-2, 2) * (t > 0), y)); R.append((cx + 3 + hw * e + r.uniform(-2, 2) * (t > 0), y))
    cv.poly(L + R[::-1], col)
    if hatch:
        for k in range(7):
            t = .30 + .1 * k; x = cx + 2 + hw * t ** 1.25 * .45; y = top + (base - top) * t
            cv.line([(x, y), (x + hw * .10, y + (base - top) * .12), (x + hw * .07, y + (base - top) * .2)], 0)
            if k % 2: cv.line([(x - hw * t * .8, y + 4), (x - hw * t * .74, y + 12)], 0)
    if cap:
        yb = top + (base - top) * capf; w = 3 + hw * capf ** 1.25; z = [(cx - w + 2 * w * i / 10, yb + (5 if i % 2 else -3)) for i in range(11)]
        cv.poly([(cx - 3, top), (cx + 3, top)] + z[::-1], cap)


def ridge(cv, y0, amp, col, seed=1, f=(31, 13), x0=0, x1=None, base=None, edge=None):
    x1 = cv.w if x1 is None else x1; base = cv.h if base is None else base
    pts = [(x, y0 - amp * (.6 * math.sin(x / f[0] + seed) + .4 * math.sin(x / f[1] + seed * 2.3))) for x in range(x0, x1 + 1)]
    cv.poly([(x0, base)] + pts + [(x1, base)], col)
    if edge: cv.line(pts, edge)


def cloud(cv, x, y, w, col=WHITE):
    """flat woodblock clouds: bars with round ends"""
    for k, (dx, ww) in enumerate(((.18, .5), (0, .8), (.1, .9), (.35, .5))):
        yy = y + k * 4; cv.rect(x + dx * w, yy, x + (dx + ww) * w, yy + 2, col)
        cv.ell(x + dx * w, yy + 1, 2, 1, col); cv.ell(x + (dx + ww) * w, yy + 1, 2, 1, col)


def sun(cv, x, y, r, col, slits=True):
    cv.ell(x, y, r, r, col)
    if slits:
        for k in range(1, 6):
            yy = y + r * .12 + k * r * .16; cv.rect(x - r, yy, x + r, yy + k * .5, 0)


def pagoda(cv, cx, base, tiers, w, th, col, roofc):
    y = base
    for i in range(tiers):
        bw = w * (1 - i * .17) / 2; cv.rect(cx - bw + 3, y - th, cx + bw - 3, y, col)
        for k in (-.4, 0, .4): cv.rect(cx + bw * k - 1, y - th + 3, cx + bw * k + 1, y - 2, 0)
        r = bw + 6; t = y - th
        cv.poly([(cx - r - 3, t - 2), (cx - r, t + 1), (cx + r, t + 1), (cx + r + 3, t - 2), (cx + bw * .7, t - 5), (cx - bw * .7, t - 5)], roofc)
        y = t - 5
    cv.line([(cx, y), (cx, y - 9)], roofc, 2); cv.rect(cx - 3, y - 6, cx + 3, y - 6, roofc)


def torii(cv, x, base, w, h, col, s=1):
    t = 5 * s
    cv.rect(x + w * .12, base - h, x + w * .12 + t, base, col); cv.rect(x + w * .88 - t, base - h, x + w * .88, base, col)
    cv.poly([(x - 4 * s, base - h - 4 * s), (x + w / 2, base - h - s), (x + w + 4 * s, base - h - 4 * s), (x + w, base - h + 3 * s), (x, base - h + 3 * s)], col)
    cv.rect(x + 2 * s, base - h + 8 * s, x + w - 2 * s, base - h + 11 * s, col)
    cv.rect(x + w / 2 - 2 * s, base - h + 3 * s, x + w / 2 + 2 * s, base - h + 8 * s, col)


def leaves(cv, x0, y0, x1, y1, col, seed=0, n=40, r=(5, 10), holes=1.5):
    q = random.Random(seed)
    for _ in range(n): cv.ell(q.uniform(x0, x1), q.uniform(y0, y1), q.uniform(*r), q.uniform(*r) * .55, col)
    for _ in range(int(n * holes)):
        x, y = q.uniform(x0 - 4, x1 + 4), q.uniform(y0 - 2, y1 + 4)
        if cv.get(x, y) == col: cv.line([(x - 2, y), (x, y + 1), (x + 2, y)], 0)


def trunk(cv, pts, col, w):
    cv.line(pts, col, w); cv.line([(x + w * .25, y) for x, y in pts], 0)


def lantern_stone(cv, x, base, col=GREY):
    cv.rect(x - 10, base - 4, x + 10, base, col); cv.rect(x - 4, base - 24, x + 4, base - 5, col); cv.rect(x - 1, base - 22, x + 1, base - 7, 0)
    cv.rect(x - 9, base - 28, x + 9, base - 25, col); cv.rect(x - 7, base - 39, x + 7, base - 29, col); cv.rect(x - 4, base - 37, x + 4, base - 31, 0)
    cv.poly([(x - 13, base - 40), (x + 13, base - 40), (x + 6, base - 46), (x - 6, base - 46)], col); cv.ell(x, base - 48, 2, 3, col)


def eave(cv, x0, x1, y, h, col, line=0, step=8):
    """a tiled temple roof with turned-up corners, lit"""
    cv.poly([(x0 - 8, y + h - 6), (x0 - 2, y + h), (x1 + 2, y + h), (x1 + 8, y + h - 6), (x1 - 14, y + 3), (x1 - 18, y), (x0 + 18, y), (x0 + 14, y + 3)], col)
    cv.rect(x0 + 14, y + 3, x1 - 14, y + 3, line)
    for x in range(int(x0) + 8, int(x1) - 4, step):
        cv.line([(x, y + h - 2), (x + (4 if x < (x0 + x1) / 2 - 8 else -4 if x > (x0 + x1) / 2 + 8 else 0), y + 5)], line)
    cv.rect(x0 + 1, y + h - 1, x1 - 1, y + h - 1, line)


def tiger(c, x, y, r, col, hole=0):
    """a tiger's head, the sign of the gate"""
    w = lambda k: max(1, int(r / k))
    for k in (-1, 1): c.ell(x + k * r * .72, y - r * .72, r * .34, r * .34, col); c.ell(x + k * r * .72, y - r * .72, r * .14, r * .14, hole)
    c.ell(x, y, r, r * .95, col)
    for k in (-1, 1):
        c.poly([(x + k * r * .2, y - r * .05), (x + k * r * .62, y - r * .32), (x + k * r * .55, y + r * .04)], hole)
        for t in (-.1, .2, .48): c.line([(x + k * r, y + r * t), (x + k * r * .68, y + r * (t + .06))], hole, w(10))
        c.line([(x + k * r * .12, y + r * .36), (x + k * r * .4, y + r * .55)], hole, w(9))
        c.line([(x + k * r * .25, y - r * .92), (x + k * r * .18, y - r * .55)], hole, w(9))
    c.line([(x, y - r * .95), (x, y - r * .5)], hole, w(9)); c.poly([(x - r * .18, y + r * .18), (x + r * .18, y + r * .18), (x, y + r * .36)], hole)
    for k in (-1, 1): c.poly([(x + k * r * .22, y + r * .52), (x + k * r * .34, y + r * .5), (x + k * r * .26, y + r * .78)], hole)


# ---------------------------------------------------------------- the floor
HOR, FEET = 55., 32.
def ppu(y): return 32 * (y + HOR) / (FEET + HOR)
def near(wx, u, k=1., off=0., t=.62):
    v = wx * k + off; f = v - math.floor(v); return min(f, 1 - f) * u / k < t
def floor(tex):
    """tex(world x, line, pixels a unit, x) -> lit?   [16 phases, 48, 320]"""
    out = np.zeros((16, 48, 320), np.uint8)
    for p in range(16):
        for y in range(48):
            u = ppu(y + .5)
            for x in range(320): out[p, y, x] = bool(tex((x + .5 - 160) / u + p / 16, y, u, x))
    return out


class Stage:
    """particles: 1 petals, 2 leaves, 3 embers.  anims: (name, frames, [cells]) filled in by build.py"""
    def __init__(s, sky, back):
        s.far = Cv(FARW, FARH, sky); s.mid = Cv(MIDW, MIDH); s.mid.prect(0, 48, MIDW, MIDH, back)
        s.particles = 0; s.back = back; s.moving = None


# A moving thing: s.moving = (frames, ticks a frame, boxes of cells (column, row, width, height), draw(canvas, frame))
def s1():
    """The Rope Bridge, at sunrise"""
    s = Stage(BLUE, BLUE); f = s.far; m = s.mid
    sun(f, 92, 34, 30, SALMON)
    cloud(f, 150, 10, 60); cloud(f, 20, 8, 44); cloud(f, 330, 14, 56); cloud(f, 420, 6, 40)
    for k, (x, t, w) in enumerate([(30, 48, 60), (190, 30, 92), (300, 50, 60), (392, 36, 80)]): peak(f, x, t, w, TEAL, seed=k, cap=WHITE if t < 45 else None)
    ridge(f, 80, 4, GREEN, seed=2)
    # the far side of the gorge: wooded bluffs, and mist down in the gap
    for x0, x1, sd in ((-20, 168, 1), (304, 448, 2), (488, 608, 3), (760, 980, 4)):
        r = random.Random(sd)
        m.poly([(x0, 60)] + [(x, 30 + r.randint(0, 5) + (14 if x in (x0, x1) else 0)) for x in range(x0, x1 + 1, 12)] + [(x1, 60)], GREEN)
        leaves(m, x0 + 12, 22, x1 - 12, 34, GREEN, sd, (x1 - x0) // 5, (8, 14)); m.rect(x0 - 8, 48, x1 + 8, 63, 0)
        m.poly([(x0, 48), (x1, 48), (x1 - 10, 55), (x1 - 26, 52), (x1 - 40, 58), ((x0 + x1) // 2, 54), (x0 + 30, 58), (x0 + 12, 53)], GREEN)
    for x in range(0, MIDW, 96):
        for dx, y, w in ((8, 66, 32), (52, 74, 24)): m.rect(x + dx, y, x + dx + w, y, TEAL)
    m.rect(448, 8, 455, 81, GREEN); m.rect(488, 8, 495, 81, GREEN)
    def fall(c, fr):
        for y in range(8, 80):
            for x in range(456, 488): c.px(x, y, WHITE if (y - fr * 2 + (x * 5) % 16) % 8 < (3 if x % 3 else 6) else 0)
        c.rect(456, 8, 456, 79, WHITE); c.rect(487, 8, 487, 79, WHITE)
    m.prect(456, 8, 487, 79, BLUE); s.moving = (4, 2, [(57, 1, 4, 9)], fall); fall(m, 0)
    # the bridge: posts, sagging ropes, the edge of the planks
    for x in range(MIDW):
        sag = 5 * math.sin(math.pi * (x % 96) / 96)
        for y in (82, 96): m.px(x, y + sag * .8, YELLOW); m.px(x, y + sag * .8 + 1, YELLOW)
        if x % 16 == 4:
            for y in range(int(84 + sag * .8), int(96 + sag * .8)): m.px(x, y, YELLOW)
    m.rect(0, 104, MIDW, 107, YELLOW); m.rect(0, 106, MIDW, 106, 0); m.rect(0, 108, MIDW, B, 0)
    for x in range(0, MIDW, 96):
        m.rect(x, 72, x + 7, B, YELLOW); m.rect(x + 2, 76, x + 2, B, 0); m.rect(x + 5, 80, x + 5, B, 0); m.rect(x, 78, x + 7, 79, 0)
        m.poly([(x, 72), (x + 7, 72), (x + 5, 68), (x + 2, 68)], YELLOW)
    torii(m, 880, B, 72, 92, SALMON, 1.3)
    def tex(wx, y, u, x):
        if y < 3: return y == 1
        return y % 8 == 7 or near(wx, u, .5, .25 * (y // 8 % 2))
    s.floor = floor(tex); s.fink, s.fpap = YELLOW, BROWN
    return s


def s2():
    """The Outer Court, in the afternoon: a long wall, gate halls, cherry trees, stone lanterns"""
    s = Stage(TEAL, RED); f = s.far; m = s.mid
    sun(f, 330, 30, 26, YELLOW); cloud(f, 40, 12, 60); cloud(f, 210, 8, 50); cloud(f, 400, 10, 60)
    for k, (x, t, w) in enumerate([(20, 46, 70), (130, 30, 84), (250, 50, 60), (410, 40, 76)]): peak(f, x, t, w, BLUE, seed=k + 20, cap=WHITE if t < 45 else None)
    ridge(f, 82, 4, GREEN, seed=4)
    # the wall: tiled coping, plaster with timber and crests
    m.rect(0, 36, MIDW, 47, GREY)
    for x in range(0, MIDW, 8): m.rect(x + 3, 39, x + 3, 47, 0); m.ell(x + 7, 46, 1, 1, 0)
    m.rect(0, 38, MIDW, 38, 0)
    for y in (50, 100, 108): m.rect(0, y, MIDW, y + 1, YELLOW)
    for x in range(0, MIDW, 48):
        m.rect(x + 3, 52, x + 4, 107, YELLOW)
        cx = x + 28; m.ell(cx, 74, 7, 7, YELLOW); m.ell(cx, 74, 5, 5, 0); m.rect(cx - 1, 68, cx, 80, YELLOW); m.rect(cx - 6, 73, cx + 5, 74, YELLOW)
    for gx in (384, 816):
        m.prect(gx, 48, gx + 111, B, BLACK); m.rect(gx - 8, 36, gx + 119, 47, 0); eave(m, gx - 12, gx + 123, 8, 26, GREY)
        m.rect(gx, 35, gx + 111, 47, SALMON); m.rect(gx + 2, 41, gx + 109, 41, 0)
        for x in range(gx + 8, gx + 104, 16): m.rect(x, 36, x + 1, 46, 0)
        for x in (gx, gx + 104): m.rect(x, 48, x + 7, B, SALMON); m.rect(x + 2, 50, x + 2, B, 0)
        m.rect(gx + 8, 48, gx + 103, 50, SALMON); m.rect(gx + 55, 51, gx + 56, B, SALMON)
        for x in range(gx + 16, gx + 100, 16):
            for y in range(60, 110, 16): m.ell(x + 3, y, 2, 2, YELLOW)
    for tx, sd in ((60, 7), (660, 8)):
        trunk(m, [(tx, B), (tx + 6, 90), (tx - 2, 66), (tx + 8, 44)], YELLOW, 7)
        m.line([(tx, 66), (tx - 26, 46)], YELLOW, 3); m.line([(tx + 4, 58), (tx + 30, 44)], YELLOW, 3)
        m.rect(tx - 56, 36, tx + 56, 47, 0); leaves(m, tx - 46, 12, tx + 46, 44, PINK, sd, 46, (8, 15), 1.2)
    ls = (244, 340, 580, 772)
    for tx in ls: lantern_stone(m, tx, B)
    def flame(c, fr):
        for tx in ls: c.rect(tx - 4, B - 37, tx + 4, B - 31, 0); c.ell(tx + (0, 1, -1)[fr], B - 33, 2, 2, YELLOW); c.line([(tx, B - 34), (tx + (0, 1, -1)[fr], B - 37)], YELLOW, 2)
    flame(m, 0); s.moving = (3, 4, [((tx - 8) // 8, 9, 2, 1) for tx in ls], flame)
    def tex(wx, y, u, x):
        if y < 3: return y == 1
        return y in (10, 20, 33, 47) or near(wx, u)
    s.floor = floor(tex); s.fink, s.fpap = CYAN, BLUE; s.particles = 1
    return s


def hang(c, x, fr):
    """a paper lantern in a 24 x 40 box at x, 0"""
    c.rect(x, 0, x + 23, 39, 0); c.rect(x + 11, 0, x + 12, 8, YELLOW); c.rect(x + 7, 9, x + 16, 10, YELLOW)
    c.ell(x + 11.5, 21, 10.5, 10, YELLOW)
    for y in ((15, 20, 25) if fr else (13, 16, 19, 22, 25, 28)): c.rect(x + 1, y, x + 22, y, 0)
    if not fr: c.rect(x + 10, 13, x + 13, 29, 0)
    c.rect(x + 7, 32, x + 16, 33, YELLOW); c.rect(x + 11, 34, x + 12, 39, YELLOW)


def s3():
    """The Lantern Hall, by night"""
    s = Stage(BLACK, RED); f = s.far; m = s.mid
    f.rect(0, 0, FARW, 5, RED); f.rect(0, 7, FARW, 8, YELLOW)
    for x in range(0, FARW, 24): f.rect(x + 2, 10, x + 13, 15, YELLOW); f.rect(x + 4, 12, x + 11, 13, 0)
    f.rect(0, 18, FARW, 19, YELLOW)
    for x0 in (8, 208, 408):                    # paper screens; between them round windows and the moon
        for x in range(x0, x0 + 97, 16): f.rect(x, 24, x + 1, 79, TEAL)
        for y in range(24, 80, 11): f.rect(x0, y, x0 + 97, y + (1 if y in (24, 79) else 0), TEAL)
    for cx in (156, 356):
        f.ell(cx, 50, 34, 30, YELLOW); f.ell(cx, 50, 31, 27, 0)
        f.ell(cx + 8, 42, 14, 13, WHITE); f.ell(cx + 2, 39, 11, 11, 0)
        f.line([(cx - 30, 58), (cx - 10, 54), (cx + 8, 62), (cx + 30, 56)], TEAL, 2); f.line([(cx - 20, 66), (cx, 62), (cx + 24, 66)], TEAL)
    f.rect(0, 84, FARW, 87, RED)
    # a carved beam across, pillars with gold bands, low screens
    m.rect(0, 40, MIDW, 47, SALMON); m.rect(0, 42, MIDW, 42, 0); m.rect(0, 46, MIDW, 46, 0)
    for x in range(0, MIDW, 32):
        m.rect(x + 2, 56, x + 3, 101, YELLOW); m.rect(x + 28, 56, x + 29, 101, YELLOW); m.line([(x + 8, 92), (x + 14, 84), (x + 20, 92), (x + 26, 84)], YELLOW)
    m.rect(0, 54, MIDW, 55, YELLOW)
    for y in (70, 109): m.rect(0, y, MIDW, y, YELLOW)
    m.rect(0, 102, MIDW, 103, YELLOW)
    for x in (80, 320, 560, 800):
        m.rect(x, 0, x + 23, B, SALMON)
        for d in (3, 8, 15, 20): m.rect(x + d, 0, x + d, B, 0)
        for y in (56, 96): m.rect(x, y, x + 23, y + 7, YELLOW); m.rect(x, y, x + 23, y, 0); m.rect(x, y + 3, x + 23, y + 3, 0); m.rect(x, y + 7, x + 23, y + 7, 0)
    ls = [160, 240, 400, 480, 640, 720, 880]
    def glow(c, fr):
        for x in ls: hang(c, x, fr)
    glow(m, 0); s.moving = (2, 8, [(x // 8, 0, 3, 5) for x in ls], glow)
    def tex(wx, y, u, x):
        if y < 3: return y == 1
        return near(wx, u) or y in (13, 30) and near(wx, u, 1, .5, 3) or y == 47
    s.floor = floor(tex); s.fink, s.fpap = YELLOW, BROWN
    return s


def s4():
    """The Cliff Path, at dusk"""
    s = Stage(MAGENTA, MAGENTA); f = s.far; m = s.mid
    sun(f, 130, 36, 32, YELLOW); cloud(f, 20, 10, 56); cloud(f, 250, 10, 60); cloud(f, 350, 24, 60); cloud(f, 420, 6, 50)
    for k, (x, t, w) in enumerate([(60, 52, 70), (220, 40, 90), (330, 54, 60), (430, 44, 80)]): peak(f, x, t, w, BLUE, seed=k + 40, cap=None)
    pagoda(f, 222, 42, 3, 26, 6, SALMON, SALMON); torii(f, 320, 60, 30, 18, SALMON, .7)
    ridge(f, 80, 5, TEAL, seed=5)
    for x in range(0, MIDW, 120):               # mist in the valley
        for dx, y, w in ((10, 58, 40), (64, 66, 32)): m.rect(x + dx, y, x + dx + w, y, SALMON)
    def willow(x0, x1, sd):
        q = random.Random(sd); leaves(m, x0, 2, x1, 14, GREEN, sd, (x1 - x0) // 4, (8, 14))
        for x in range(x0, x1, 6): m.line([(x, 8), (x + 2, 24), (x, 26 + q.randint(0, 18))], GREEN, 2)
    willow(8, 130, 51); willow(520, 620, 52)
    trunk(m, [(700, B), (692, 84), (708, 60), (690, 38), (720, 16)], YELLOW, 7)
    for cx, cy, w in ((676, 24, 38), (736, 10, 34), (726, 38, 40)): leaves(m, cx - w, cy - 4, cx + w, cy + 4, GREEN, cx + cy, 14, (9, 15))
    for x in range(MIDW):                       # the lip of the path: grass
        h = 3 + 2 * math.sin(x * math.pi / 24) + 2 * math.sin(x * math.pi / 12 + 1)
        if (x % 48 * 7) % 5 < 2: m.rect(x, B - h - 4 * (x % 48 in (5, 6, 30)), x, B, LIME)
    for x in range(24, MIDW, 96):
        for k in (-2, -1, 0, 1, 2): m.line([(x + k, B), (x + k * 3, 94 + k * k * 2), (x + k * 5, 88 + k * k * 2)], LIME)
    torii(m, 872, B, 72, 92, SALMON, 1.3)
    def tex(wx, y, u, x):
        if y < 4: return y == 2 or y == 1 and near(wx, u, 2, 0, 1.5)
        fr = wx - math.floor(wx); q = .3 + .13 * math.sin(y * .33 + 2)
        if abs(fr - q) * u < .7: return 4 < y < 22 or 28 < y < 44
        return y in (12, 26, 40) and .45 + .1 * (y == 26) < fr < .85 or y in (20, 34) and fr < .22
    s.floor = floor(tex); s.fink, s.fpap = LIME, GREEN; s.particles = 2
    return s


def banner(c, x, fr):
    """a war banner in a 24 x 56 box at x, 48"""
    c.rect(x, 48, x + 23, 103, 0); q = lambda y: x + 4 + 2 * math.sin(y / 9 + fr * math.pi / 2) * ((y - 48) / 48)
    for y in range(56, 98): c.rect(q(y), y, q(y) + 15, y, SALMON)
    c.rect(x, 50, x + 23, 52, YELLOW); c.rect(x, 48, x + 1, 54, YELLOW); c.rect(x + 22, 48, x + 23, 54, YELLOW); c.rect(x + 6, 53, x + 7, 55, YELLOW); c.rect(x + 16, 53, x + 17, 55, YELLOW)
    k = q(70); c.ell(k + 7.5, 70, 6, 6, 0); c.line([(k + 4, 67), (k + 11, 67)], SALMON, 2); c.line([(k + 4, 71), (k + 11, 71)], SALMON, 2); c.line([(k + 7, 66), (k + 7, 75)], SALMON, 2)
    for t in (86, 91): c.rect(q(t) + 2, t, q(t) + 13, t, 0)
def torch(c, x, fr):
    c.rect(x, 48, x + 23, 69, 0); a = (0, 3, -3, 1)[fr]
    c.poly([(x + 5, 69), (x + 4 + a, 61), (x + 9, 63), (x + 12 + a, 50), (x + 15, 62), (x + 19 - a, 59), (x + 18, 69)], YELLOW); c.poly([(x + 9, 69), (x + 12 - a * .6, 60), (x + 15, 69)], 0)


def s5():
    """The Inner Gate, at night"""
    s = Stage(BLACK, BLUE); f = s.far; m = s.mid; r = random.Random(60)
    for _ in range(80): f.px(r.randrange(FARW), r.randrange(60), WHITE)
    for _ in range(12): x, y = r.randrange(6, FARW - 6), r.randrange(6, 50); f.rect(x - 1, y, x + 1, y, WHITE); f.rect(x, y - 1, x, y + 1, WHITE)
    f.ell(340, 28, 24, 24, YELLOW); f.ell(350, 22, 21, 21, 0)
    for k, (x, t, w) in enumerate([(40, 54, 70), (180, 46, 80), (300, 58, 60), (430, 50, 80)]): peak(f, x, t, w, BLUE, seed=k + 60, cap=None)
    for tx in (104, 248, 400): pagoda(f, tx, 84, 4, 34, 7, TEAL, TEAL)
    ridge(f, 84, 3, TEAL, seed=6)
    # dressed stone
    m.rect(0, 32, MIDW, 47, GREY)
    for x in range(0, MIDW, 24): m.rect(x, 40, x, 47, 0); m.rect(x + 12, 32, x + 12, 39, 0)
    m.rect(0, 39, MIDW, 39, 0)
    for k, y in enumerate(range(48, B, 16)):
        m.rect(0, y + 7, MIDW, y + 7, SKY)
        for x in range(0, MIDW, 48): q = x + 8 + 24 * (k % 2); m.rect(q, max(48, y - 8), q, y + 6, SKY)
    m.rect(0, 108, MIDW, 109, SKY); m.rect(0, 48, MIDW, 48, SKY)
    gx = 400
    m.prect(gx, 48, gx + 159, B, BLACK); m.rect(gx - 24, 20, gx + 183, 47, 0); eave(m, gx - 20, gx + 179, 0, 30, SALMON)
    m.rect(gx, 31, gx + 159, 47, YELLOW); m.rect(gx + 2, 37, gx + 157, 37, 0)
    for x in range(gx + 8, gx + 152, 16): m.rect(x + 3, 38, x + 4, 46, 0)
    for x in (gx, gx + 72, gx + 144): m.rect(x, 48, x + 15, B, SALMON); m.rect(x + 3, 48, x + 3, B, 0); m.rect(x + 12, 48, x + 12, B, 0)
    for x in list(range(gx + 24, gx + 70, 16)) + list(range(gx + 96, gx + 142, 16)):
        for y in range(60, 110, 16): m.ell(x + 3, y, 2, 2, YELLOW)
    bs, ts = [152, 320, 608, 776], [232, 680]
    for x in ts: m.rect(x, 70, x + 23, B, 0); m.rect(x + 10, 72, x + 13, B, YELLOW); m.rect(x + 4, 70, x + 19, 73, YELLOW)
    def move(c, fr):
        for x in ts: torch(c, x, fr)
    for x in bs: banner(m, x, 0)
    move(m, 0); s.moving = (4, 2, [(x // 8, 6, 3, 3) for x in ts], move)
    def tex(wx, y, u, x):
        S = (11, 22, 35, 47)
        if y < 3: return y == 1
        return y in S or near(wx, u, 1, .5 * (sum(y > q for q in S) % 2))
    s.floor = floor(tex); s.fink, s.fpap = GREY, BLACK; s.particles = 3
    return s


def s6():
    """The Tiger Throne, at sunset"""
    s = Stage(RED, BLACK); f = s.far; m = s.mid
    sun(f, 210, 70, 58, YELLOW)
    for k, (x, t, w) in enumerate([(20, 56, 60), (110, 64, 50), (330, 52, 70), (440, 60, 60)]): peak(f, x, t, w, MAGENTA, seed=k + 70, cap=None)
    for x, y in ((80, 16), (96, 22), (112, 14), (300, 12), (316, 20), (400, 26)): f.line([(x - 6, y - 3), (x - 2, y - 2), (x, y), (x + 2, y - 2), (x + 6, y - 3)], SALMON)
    cloud(f, 20, 30, 50, SALMON); cloud(f, 380, 8, 60, SALMON)
    # a low parapet under the open sky, gold rail, pillars, tiger scrolls
    m.rect(0, 36, MIDW, 39, SALMON); m.rect(0, 44, MIDW, 47, SALMON)
    for x in range(0, MIDW, 16): m.rect(x + 6, 40, x + 9, 43, SALMON)
    m.rect(0, 51, MIDW, 51, YELLOW); m.rect(0, 92, MIDW, 93, YELLOW); m.rect(0, 109, MIDW, 109, YELLOW)
    for x in range(0, MIDW, 48):                # a key pattern along the dado
        m.line([(x + 2, 106), (x + 2, 97), (x + 20, 97), (x + 20, 104), (x + 10, 104), (x + 10, 100)], YELLOW)
        m.line([(x + 26, 97), (x + 26, 106), (x + 44, 106), (x + 44, 99), (x + 34, 99), (x + 34, 103)], YELLOW)
    for x in (48, 288, 528, 768):
        m.rect(x, 4, x + 23, B, SALMON); m.rect(x - 4, 0, x + 27, 5, YELLOW)
        for d in (4, 9, 14, 19): m.rect(x + d, 7, x + d, B - 8, 0)
        for y in (48, 88): m.rect(x, y, x + 23, y + 7, YELLOW); m.rect(x, y, x + 23, y, 0); m.rect(x, y + 7, x + 23, y + 7, 0)
        m.rect(x, 104, x + 23, B, YELLOW); m.rect(x, 107, x + 23, 107, 0)
    for x in (152, 400, 640): m.rect(x, 54, x + 39, 90, YELLOW); m.rect(x + 2, 56, x + 37, 88, 0); tiger(m, x + 20, 72, 13, YELLOW)
    gx = 888; m.rect(gx - 8, 20, gx + 64, 47, 0)
    for x in (gx, gx + 50): m.rect(x, 20, x + 5, B, YELLOW)
    m.rect(gx - 6, 14, gx + 61, 19, YELLOW); m.rect(gx + 6, 40, gx + 49, 91, SALMON); tiger(m, gx + 28, 62, 17, 0, SALMON); m.rect(gx + 6, 92, gx + 49, 97, YELLOW)
    def tex(wx, y, u, x):
        S = (11, 22, 35, 47)
        if y < 3: return y == 1
        if y in S or near(wx, u): return True
        return (math.floor(wx) + sum(y > q for q in S)) % 2 == 0 and x % 2 == 0 and y % 2 == 0
    s.floor = floor(tex); s.fink, s.fpap = SALMON, RED
    return s


STAGES = [s1, s2, s3, s4, s5, s6]


def compose(s, pos, mono=False, figs=()):
    """the screen as the engine shows it at rest at scroll position pos (cells), for checking"""
    f, m = s.enc; cells = np.zeros((25, 40, 10), int)
    for r in range(25):
        for c in range(40):
            if r < 19:
                k = None
                if r < 11: x = c + pos // 4; k = f[0][r, x].tolist() + [int(f[1][r, x]), int(f[2][r, x])]
                if r >= 5:
                    x = c + pos; q = m[3][r - 5, x]
                    if q != 2: k = m[0][r - 5, x].tolist() + [int(m[1][r - 5, x]) if q == 0 or k is None else k[8], int(m[2][r - 5, x])]
            else: k = np.packbits(s.floor[(pos * 4) % 16, (r - 19) * 8:(r - 18) * 8, c * 8:c * 8 + 8], 1).ravel().tolist() + [s.fpap, s.fink]
            cells[r, c] = k
    for cl, x in figs:
        for cx, cy, col, ink, mask in cl:
            if 0 <= cx + x < 40: cells[cy + 12, cx + x, :8] = ink; cells[cy + 12, cx + x, 9] = col
    b = np.unpackbits(cells[:, :, :8].astype(np.uint8), axis=2).reshape(25, 40, 8, 8)
    v = np.where(b > 0, cells[:, :, 9][:, :, None, None], cells[:, :, 8][:, :, None, None]); lit = b.transpose(0, 2, 1, 3).reshape(200, 320)
    v = v.transpose(0, 2, 1, 3).reshape(200, 320); out = np.array(PAL, np.uint8)[v]
    if mono: out = np.where(lit[:, :, None] > 0, np.where(v[:, :, None] > 7, [255, 176, 0], [150, 100, 0]), 0).astype(np.uint8)
    return Image.fromarray(out)


if __name__ == '__main__':
    import sys, fighters as F
    foes = ['keeper', 'guard', 'monk', 'scout', 'oni', 'kuro']; pick = [int(a) for a in sys.argv[1:]] or range(1, 7)
    hero = F.cells(F.frame(F.HERO, 'PM'), 0); run = F.cells(F.frame(F.HERO, 'RUN1'), 0)
    for n in pick:
        s = STAGES[n - 1](); s.enc = encode(s.far), encode(s.mid, s.back); im = Image.new('RGB', (3 * 648, 2 * 408))
        foe = F.cells(F.place(F.frame(F.STYLES[foes[n - 1]], 'FIGHT1'), 1), 0)
        for k, pos in enumerate((0, 24, 40, 56, 72, 80)):
            figs = [(foe, 21), (hero, 18)] if k % 2 else [(run, 10)]
            im.paste(compose(s, pos, k == 5, figs).resize((640, 400), 0), (k % 3 * 648, k // 3 * 408))
        im.save('build/stage%d.png' % n); P = phases(s.enc[1], 4).reshape(14, 120, 32)
        print(n, 'mid', [len(np.unique(P[a:b].reshape(-1, 32), axis=0)) for a, b in ((0, 6), (6, 14), (0, 14))], 'far', len(np.unique(phases(s.enc[0], 2).reshape(-1, 16), axis=0)))
