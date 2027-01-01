"""Paints the land: 2048 x 1024 dots, four times (0 the Green Age, 1 the Grey, 2 the Crown Age, 3 the Gone), and what is solid in it.  py tools/paint.py -> build/land.npz, build/land0.png, land1.png
A dot on the VZ is 2 wide and 3 high, so round things are two thirds as many rows high as they are dots wide."""
import numpy as np, math, random, sys
from PIL import Image
W, H = 2048, 1024
G, Y, B, R = 0, 1, 2, 3             # Grey Age: 0 buff, 1 cyan, 2 magenta, 3 orange
PAL = [np.array([[27, 203, 24], [238, 236, 82], [42, 38, 204], [190, 28, 20]], np.uint8), np.array([[240, 240, 230], [30, 200, 170], [205, 50, 200], [235, 110, 25]], np.uint8)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CHK = ((np.arange(H)[:, None] + np.arange(W)[None]) & 1).astype(bool)
QTR = ((np.arange(H)[:, None] & 1) == 0) & (((np.arange(W)[None] + (np.arange(H)[:, None] & 2)) & 3) == 0)     # one dot in eight
# whatever draws has two manners: 0 alive, in the first four colours; 1 burnt, in the others.  The Crown Age is painted in the first, the Gone in the second, with (AGE) for what is different
img = [np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)]
sol = [np.zeros((H, W), bool), np.zeros((H, W), bool)]
AGE = 0; DRY = False                                                                   # DRY: the Crown Age as it is if the spring was stopped a century before


def noise(sx, sy, seed):
    r = np.random.RandomState(seed); g = r.rand(int(H / sy) + 3, int(W / sx) + 3); x = xx / sx; y = yy / sy; i, j = x.astype(int), y.astype(int); f, e = x - i, y - j; f = f * f * (3 - 2 * f); e = e * e * (3 - 2 * e)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - e) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * e
wob = noise(23, 15, 5) - .5; fine = noise(6, 4, 6) - .5; big = noise(90, 60, 7)


def box(x0, y0, x1, y1): return slice(max(0, int(y0)), max(0, min(H, int(y1)))), slice(max(0, int(x0)), max(0, min(W, int(x1))))
def seg(ax, ay, bx, by):
    """how far (in dots) from the line a-b, rows counted as 1.5"""
    px, py, qx, qy = xx - ax, (yy - ay) * 1.5, bx - ax, (by - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); return np.hypot(px - t * qx, py - t * qy)
_memo = {}
def once(f):
    """worked out once; whoever wants to change it takes a copy"""
    def g(*k):
        q = (f.__name__, repr(k))
        if q not in _memo: _memo[q] = f(*k)
        return _memo[q]
    return g
def poly(pts): return np.minimum.reduce([seg(*a, *b) for a, b in zip(pts, pts[1:])])
@once
def lines(name):
    """how far from the nearest of PATHS, CLIFFS ...: each line only in a box round itself, 200 is far"""
    o = np.full((H, W), 200, np.float32)
    for l in globals()[name]:
        for (ax, ay), (bx, by) in zip(l, l[1:]):
            sl = box(min(ax, bx) - 90, min(ay, by) - 60, max(ax, bx) + 90, max(ay, by) + 60); x, y = xx[sl], yy[sl]
            if x.size: qx, qy = bx - ax, (by - ay) * 1.5; px, py = x - ax, (y - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); o[sl] = np.minimum(o[sl], np.hypot(px - t * qx, py - t * qy))
    return o

# ---------------------------------------------------------------- where things are
Z = 1.6; HX, HY = 1560, 330                                                            # the sleeper: how big, and where the middle of its head is
def T(x, y): return HX + (x - 760) * Z, HY + (y - 134) * Z                              # (it was first drawn on a smaller sheet)
RIVER = [(1100, -10), (1080, 120), (1110, 260), (1070, 400), (1100, 540), (1075, 680), (1090, 800), (1120, 900), (1100, 1040)]
STREAM = [(545, 520), (566, 600), (548, 700), (572, 800), (552, 900), (570, 1040)]     # between the vale and the marsh
RIVERS, STREAMS = [RIVER], [STREAM]
COTTAGE = (210, 680); START = (210, 694); CHEST = (236, 690)
SPOTS = [(92, 116), (704, 900), (1701, 711)]                                           # the hourglass, the blade, the bell
EYES = [(1490, 327), (1630, 327)]
TOWERS = [(420, 590), (900, 108), (660, 620), (1930, 640)]                             # vale, moor, marsh, coast
RING = (800, 130)
#         x, y, age, what: 1 to 3 a scrap, 4 a heart
CHESTS = [(236, 690, 0, 1), (236, 690, 1, 2), (800, 134, 0, 3), (470, 466, 0, 4), (880, 960, 1, 4), (578, 60, 0, 4), (1960, 92, 0, 4)]
LAKE = (462, 722)
CASTLE, MINE, HAND, BROW = (1592, 812), (1734, 806), (1868, 836), (1560, 318)          # the ways in: to its heart and lung (Crown), its hand (Gone); and where the lullaby is sung
WALLS = [[(20, 566), (140, 574), (260, 566), (420, 560), (520, 566)], [(1160, 566), (1300, 580), (1450, 596), (1530, 592)], [(1640, 588), (1800, 600), (2040, 584)], [(604, 852), (700, 842), (820, 856), (970, 846)], [(560, 210), (700, 204), (790, 214)]]
FIELDS = [(330, 850, 120, 60), (60, 800, 48, 90), (250, 610, 120, 50), (1160, 620, 150, 50), (1350, 740, 110, 90), (1180, 900, 160, 70), (1840, 610, 60, 60), (1420, 640, 90, 50), (640, 560, 90, 40)]
CROWNPATHS = [[(1640, 700), (1704, 760), (1694, 838), (1592, 834), (1592, 812)], [(1704, 760), (1734, 806)]]
#            x, y (their feet), drawing, which words: people out of doors, in the Crown Age and in the Gone
# (the side tools) hollows: rings of rock with nothing but a chest inside, some way over the rim: an oak, planted in the Green Age, or a rope between two posts
HOLLOWS = [(80, 622), (700, 132), (1330, 660), (1840, 412)]
#        where one stands at either end (an oak's foot, and its top)
OAKS = [((80, 667), (80, 627)), ((700, 177), (700, 137)), ((1330, 705), (1330, 665)), ((1350, 502), (1350, 458))]
#        the two posts; the ages in which there is something to cross (bit 0 Green)
ROPES = [((402, 722), (452, 722), 5), ((1040, 640), (1136, 640), 5), ((1842, 985), (1942, 988), 8), ((1772, 412), (1820, 412), 15)]
ISLET, HEAD = (462, 722), (1962, 986)
#        the pages of his sketchbook that lie in chests: x, y, sheet (4 Crown, 5 Gone, 11 and 12 indoors there), which
PAGES = [(92, 618, 1, 0), (712, 128, 4, 1), (1342, 656, 5, 2), (1852, 408, 4, 3), (472, 719, 0, 4), (1974, 982, 5, 5)]
# (what one age leaves for the next) the spring that feeds the stream, and where the round stone lies until it is rolled there; a pond that the stream has in the Crown Age, and what lies on its bed
SPRING, PLUG, POND = (554, 537), (531, 551), (560, 945); BROOCH = (560, 947, 4, 7)
LATEHOUSES = [(420, 800, 36, 13), (1200, 760, 38, 14), (1276, 716, 34, 15), (1488, 706, 36, 16), (60, 700, 34, 17), (1840, 806, 36, 18)]      # the first three can be gone into
OUTFOLK = {2: [(1622, 822, 2, 'guard'), (1760, 812, 2, 'miner'), (250, 706, 3, 'child4'), (366, 746, 1, 'plough'), (1572, 640, 4, 'mason'), (1030, 806, 0, 'toll'), (300, 408, 2, 'cutter'), (690, 226, 2, 'sentry'), (1950, 420, 4, 'pilgrim'), (1440, 710, 1, 'carter')], 3: [(1892, 902, 0, 'left'), (238, 704, 3, 'child3'), (820, 120, 4, 'mapper'), (1922, 690, 1, 'gulls'), (1562, 560, 2, 'digger3'), (380, 392, 4, 'wood3'), (1836, 968, 0, 'sailor'), (680, 700, 2, 'marsh3')]}
PATHS = [[(210, 688), (212, 716), (290, 734), (360, 722), (398, 660), (418, 594)], [(212, 716), (150, 740), (120, 800), (160, 880), (260, 910), (330, 890)], [(290, 734), (310, 790), (390, 812), (480, 800), (536, 762)],
         [(210, 688), (170, 620), (232, 560), (186, 500), (110, 456), (90, 392), (200, 376), (330, 384), (336, 300), (230, 284), (100, 272), (88, 190), (96, 132)],
         [(584, 760), (660, 730), (700, 660), (662, 626)], [(700, 660), (780, 600), (762, 518), (764, 470)], [(660, 730), (760, 790), (880, 770), (984, 780), (1050, 790)],
         [(420, 384), (430, 290), (516, 282), (600, 276), (690, 330), (660, 420), (764, 470)], [(690, 330), (820, 300), (900, 220), (902, 114)], [(820, 300), (930, 356), (1000, 350), (1040, 350)], [(900, 220), (810, 176), (802, 140)], [(330, 384), (420, 384)],
         [(1140, 350), (1180, 330), (1236, 262), (1320, 268), (1400, 390), (1470, 384)],
         [(1136, 790), (1190, 770), (1250, 700), (1400, 724), (1560, 690), (1562, 580), (1560, 490), (1530, 440), (1470, 384)], [(1560, 690), (1640, 700), (1692, 708)], [(1640, 700), (1760, 760), (1840, 770), (1932, 700), (1931, 646)],
         [(1932, 700), (1990, 560), (1900, 468), (1920, 380), (1980, 300), (1900, 210), (1960, 100)]]
CLIFFS = [[(1000, -10), (1010, 180), (985, 330), (995, 390), (1005, 560), (975, 700), (985, 820), (1010, 1040)], [(520, -10), (535, 120), (512, 262), (522, 330), (540, 420), (540, 530)], [(540, 512), (650, 524), (762, 512), (880, 502), (1000, 540)],
          [(-10, 508), (120, 494), (260, 502), (400, 516), (540, 506)], [(200, 436), (330, 430), (400, 440), (530, 426)], [(-10, 336), (120, 326), (262, 332)], [(170, 232), (330, 244), (420, 236), (520, 226)],
          [(632, -10), (640, 90), (622, 190)], [(740, 236), (840, 246), (870, 160)], [(560, 380), (580, 330)], [(800, 400), (880, 430), (1000, 420)], [(1240, -10), (1222, 120), (1240, 270), (1230, 380), (1250, 480)], [(1130, 470), (1250, 480), (1400, 474), (1560, 484), (1720, 476), (1900, 470), (2060, 480)],
          [(1850, 170), (1960, 180), (2060, 170)], [(1780, 860), (1830, 930)], [(1330, 880), (1450, 900), (1560, 940)], [(640, 960), (800, 940), (900, 920), (980, 930)], [(60, 960), (200, 950), (300, 970)]]
BOULDERS = [(516, 287), (762, 520), (984, 786), (997, 356), (1237, 268), (1560, 491)]    # the cracked stones: one in each of these gaps
HOUSES = [(210, 680, 40, 0), (286, 716, 36, 1), (336, 702, 44, 2), (312, 758, 34, 3), (370, 774, 40, 4), (122, 722, 36, 5), (160, 860, 38, 6), (300, 880, 36, 7), (1240, 860, 40, 8), (1300, 830, 34, 9), (640, 440, 36, 10), (1770, 200, 38, 11)]
MOUNDS = [(462, 336), (134, 172), (300, 600), (800, 752), (934, 184), (1160, 180), (1792, 356)]     # ways underground: the hermit; the old tunnel, both ends; the marsh; under the river, both ends; the ear
ROCKS1 = [(74, 122), (112, 126), (96, 98)]
@once
def region():
    """0 vale 1 wood 2 moor 3 marsh 4 the banks and the body 5 crags 6 coast, with ragged edges"""
    x, y = xx + wob * 40, yy + wob * 26; g = np.where(y < 506, 1, 0); g = np.where(x > 530, np.where(y < 516, 2, 3), g); g = np.where(x > 1040, 4, g); g = np.where((x > 1240) & (y < 476), 5, g); return np.where((x > 1240) & (np.hypot((x - 2048) / 420, (y - 1024) / 230) < 1), 6, g)


# ---------------------------------------------------------------- the sleeper: heights, then light
@once
def sleeper(age):
    global xx, yy
    keep = xx, yy; xx, yy = (xx - HX) / Z + 760, (yy - HY) / Z + 134
    try: return sleeper_(age)
    finally: xx, yy = keep
def sleeper_(age):
    h = np.zeros((H, W), np.float32)
    def ell(cx, cy, rx, ry, top, p=.5):
        nonlocal h
        q = 1 - ((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2; h = np.maximum(h, top * np.clip(q, 0, 1) ** p)
    def limb(pts, r, top):
        nonlocal h; h = np.maximum(h, top * np.sqrt(np.clip(1 - (poly(pts) / r) ** 2, 0, 1)))
    ell(780, 400, 128, 130, 26); ell(780, 262, 176, 46, 30); limb([(624, 262), (596, 330), (606, 410)], 34, 26); limb([(936, 262), (964, 330), (954, 410)], 34, 26)
    for s, c in ((1, 606), (-1, 954)):                                                  # hands, fingers spread on the ground
        ell(c, 430, 32, 20, 22)
        for k in range(5): limb([(c + s * (k * 14 - 26), 436), (c + s * (k * 17 - 30 + (24 if k == 4 else 0)), 474 - abs(k - 1.6) * 5 - (16 if k == 4 else 0))], 8, 17)
    ell(760, 226, 50, 24, 30); ell(760, 134, 112, 84, 40, .42)
    q = h.copy()
    def bump(cx, cy, rx, ry, a):
        nonlocal q; d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2; q += a * np.exp(-d * 1.6)
    for ex, ey in ((716, 132), (804, 132)):
        bump(ex, ey - 15, 38, 7, 10); bump(ex, ey, 32, 11, -9 if age else -5)
        if not age: bump(ex, ey - 1, 24, 7, 8)
        bump(ex, ey + 26, 28, 14, 6)
    bump(760, 146, 10, 30, 13); bump(760, 166, 19, 9, 11); bump(748, 172, 5, 3, -7); bump(772, 172, 5, 3, -7)
    bump(760, 184, 40, 4, 5); bump(760, 191, 34, 4 if not age else 7, -8 if not age else -14); bump(760, 199, 30, 5, 6)
    bump(648, 140, 12, 22, 9); bump(872, 140, 12, 22, 9)
    q += (noise(16, 11, 31 + age) - .5) * (3 if not age else 5) * (h > 1); return h > .8, q
def light(q):
    gy, gx = np.gradient(q); gy /= 1.5; n = np.sqrt(gx * gx + gy * gy + 1); return (-gx * -.62 + -gy * -.62) * -1 / n, np.hypot(gx, gy)


def cracks(I, m, seed, c=B, w=.035): I[(np.abs(noise(13, 9, seed) - .5) < w) & m] = c
def water(a, d, seed, bank=5):
    """d < 0 is water, in dots from its edge; in the Grey Age it is a dry bed"""
    I = img[a]
    if a == 0:
        I[d < bank] = Y; I[(d < bank) & (d > bank / 2) & CHK] = G; I[d < 0] = B; wave = (np.sin(yy * 1.3 + xx * .16 + wob * 9) > .93) & (noise(9, 3, seed) > .60) & (d < -3); I[wave] = G; I[wave & (fine > .15)] = Y; sol[0][d < -1] = True
    else: I[d < bank] = B; I[(d < bank) & CHK & (d > 0)] = 0; I[d < 0] = R; I[(d < -4) & CHK] = 0; cracks(I, d < -2, seed + 1)
def stream(a, crown):
    d = lines('STREAMS') + wob * 8 + fine * 3 - 15
    if crown: d = np.minimum(d, (np.hypot((xx - POND[0]) / 36, (yy - POND[1]) / 22) + wob * .2 - 1) * 28)
    if not (crown and DRY): water(a, d, 71); return
    I = img[a]; b = d < 0; I[d < 5] = G; I[(d < 5) & CHK] = Y; I[b] = Y; I[b & (np.abs(d + 1) < 1)] = B; I[b & (fine > .12) & CHK & (d < -2)] = R; I[b & QTR & (d < -5)] = R; cracks(I, d < -3, 72, B, .025); I[(d < -9) & (noise(12, 7, 73) > .80)] = B
@once
def pools():
    """how far from the marsh's pools: they keep off the paths, but close round the second scrap's islet"""
    p = lines('PATHS'); d = (.50 - noise(46, 30, 61)) * 110 + 8 + np.clip(34 - p, 0, 60); d = np.where((xx > 600) & (xx < 960) & (yy > 545) & (yy < 1000), d, 60)
    for x, y in TOWERS[2:3] + [(880, 960), MOUNDS[3]]: d = np.maximum(d, 40 - np.hypot(xx - x, (yy - y) * 1.5))
    s = np.hypot(xx - SPOTS[1][0], (yy - SPOTS[1][1]) * 1.5) + wob * 8; return np.minimum(d, np.abs(s - 48) - 18)
@once
def cliffs():
    """walls of rock, with a gap wherever a path goes through: (rock, how many rows above its foot)"""
    p = lines('PATHS'); w = lines('CLIFFS'); m = (w + wob * 9 + fine * 4 < 13) & (p > 15); up = np.zeros((H, W), np.int16); run = np.zeros(W, np.int16)
    for y in range(H - 1, -1, -1): run = np.where(m[y], run + 1, 0); up[y] = run
    return m, up


@once
def crags():
    """the cliffs, and the hollows (which are no business of whatever grows)"""
    m = cliffs()[0].copy()
    for x, y in HOLLOWS: m |= np.abs(np.hypot((xx - x) / 40, (yy - y) / 24) - 1) * 32 + wob * 7 + fine * 3 < 11
    up = np.zeros((H, W), np.int16); run = np.zeros(W, np.int16)
    for y in range(H - 1, -1, -1): run = np.where(m[y], run + 1, 0); up[y] = run
    return m, up
def inside_hollow(x, y): return any(abs(x - u) < 55 and abs(y - v) < 40 for u, v in HOLLOWS)


def ground(manners):
    reg = region(); cl, up = crags(); pd = lines('PATHS') + wob * 7 + fine * 5; crown, gone = AGE == 2, AGE == 3
    if crown: pd = np.minimum(pd, lines('CROWNPATHS') + wob * 5 + fine * 4) - 2
    for a in manners:
        I = img[a]; I[:] = 0; r = np.random.RandomState(40 + a); meadow = (big > .60)
        tuft = r.rand(H, W) < np.choose(reg, (.0045, .009, .004, .009, .0045, .003, .003))
        if a == 0:
            I[meadow & QTR] = Y; I[(reg == 2) & QTR] = Y; I[(reg == 2) & (big > .55) & CHK] = Y; I[(reg == 5) & (big < .42) & CHK] = Y; I[(reg == 3) & (noise(30, 20, 8) > .55) & QTR] = B
            sand = (np.hypot((xx - 2048) / 330, (yy - 1024) / 185) + wob * .2); I[(sand < 1.1) & CHK] = Y; I[sand < 1] = Y; I[(sand < 1) & (r.rand(H, W) < .01)] = R
            for dy, dx in ((0, 0), (0, 2), (1, 1)): I[np.roll(tuft, (dy, dx), (0, 1))] = B if dy or a else Y
            fl = (r.rand(H, W) < .02) & (noise(40, 26, 9) > np.choose(reg, (.70, .85, .45, .9, .70, .75, .95))); I[fl] = R; I[np.roll(fl, 1, 1)] = Y
        else:
            I[(big > .62) & QTR] = R; I[(reg == 2) & CHK & (big > .5)] = R; I[(reg == 3) & QTR] = R; I[(reg == 5) & (big < .42) & CHK] = B
            cracks(I, (noise(24, 16, 15) > .62) & (reg != 2), 12, R, .02); peb = r.rand(H, W) < .003; I[peb] = B; I[np.roll(peb, 1, 1)] = R
        on, q = sleeper(a); s, st = light(-q if gone else q); s = s + fine * .10
        if gone:                                                                       # where it lay: a hollow, dark towards the light
            I[on] = np.where(QTR[on], B, 0); I[on & CHK & (big > .45)] = R; I[on & (s > .20)] = 0; dk = s < -.10; I[on & dk & CHK] = R; I[on & (s < -.30)] = R; I[on & (s < -.30) & CHK] = B; I[on & (s < -.55)] = B; e = on & ~(np.roll(on, 2, 0) & np.roll(on, 3, 1) & np.roll(on, -3, 1) & np.roll(on, -2, 0)); I[e] = B; I[~on & np.roll(on, 3, 0) & CHK] = B
        elif a == 0: I[on & (s > .30) & CHK] = Y; I[on & (s > .52)] = Y; I[on & (s < -.30) & CHK] = B; I[on & (s < -.60)] = B
        if crown:                                                                      # they cut stone from its shoulders, in steps
            for u, v, w in ((1352, 560, 70), (1800, 566, 80), (1420, 860, 60)): m = on & (np.hypot(xx - u, (yy - v) * 1.5) + wob * 26 < w); t = (np.hypot(xx - u, (yy - v) * 1.5) + wob * 26) / 9 % 1; I[m] = Y; I[m & (t > .55) & CHK] = R; I[m & (t > .85)] = B
        if a and not gone:
            I[on] = np.where(QTR[on], R, 0); I[on & (s > .30)] = 0; I[on & (s < -.12) & CHK] = R; dk = s < -.30; I[on & dk] = R; I[on & dk & CHK] = B; I[on & (s < -.60)] = B
            I[on & (np.abs(noise(26, 18, 14) - .5) < .012) & (noise(24, 16, 16) > .55)] = B
        if a == 0:
            I[pd < 9] = G; I[(pd < 8.5) & CHK & (pd > 6)] = Y; I[pd <= 6] = Y; st_ = (r.rand(H, W) < .02) & (pd < 5); I[st_] = B; I[np.roll(st_, 1, 1) & (pd < 5)] = G
            if crown: cob = (pd < 6) & ((yy % 4 == 0) | ((xx + yy // 4 % 2 * 4) % 8 == 0)); I[cob] = R; I[(pd >= 6) & (pd < 7.5)] = B
        else: I[(pd < 8) & CHK] = R; I[pd < 3.5] = R; I[(pd < 5) & QTR] = 0
        water(a, pools(), 63, 4); stream(a, crown); rd = lines('RIVERS') + wob * 12 + fine * 4; water(a, rd - 28, 21)
        d = (np.hypot((xx - 2070) / 230, (yy - 1040) / 120) + wob * .25 + fine * .06 - 1) * 110
        if not gone: water(a, d, 81, 9)
        else:                                                                          # the sea has come back, and something stands in it
            I[d < 9] = B; I[(d < 9) & CHK & (d > 0)] = 0; I[d < 0] = Y; I[(d < -2) & (np.sin(yy * 1.3 + xx * .16 + wob * 9) > .8) & (noise(9, 3, 81) > .5)] = 0; I[(d < -30) & QTR] = B; sol[a] |= d < -1; hx_, hy_ = (xx - 1962) / 34, (yy - 990) / 22; m = (hx_ ** 2 + hy_ ** 2 < 1) & (hy_ < .55); I[(hx_ ** 2 + (hy_ - .1) ** 2 < 1.35) & (hy_ < .75)] = B; I[m] = R; I[m & CHK & (hx_ + hy_ > .1)] = B; I[m & (hx_ + hy_ < -.7)] = 0; I[m & (abs(abs(hx_) - .38) < .16) & (abs(hy_ + .1) < .09)] = B; I[m & (abs(hx_) < .07) & (abs(hy_ - .15) < .22)] = B
        if a: I[rd < 2.4 + wob * 5] = Y
        lk = np.hypot((xx - LAKE[0]) / 46, (yy - LAKE[1]) / 30) + wob * .34 + fine * .08
        if a == 0: water(0, (lk - 1) * 40, 23)
        else: I[lk < 1.1] = R; I[(lk < 1) & CHK] = 0; cracks(I, lk < 1, 24); I[lk < .5] = Y; I[(lk < .56) & (lk >= .5)] = B; sol[1] |= lk < .52
        if a == 0:                                                                     # an islet in the lake
            k = np.hypot((xx - ISLET[0]) / 17, (yy - ISLET[1]) / 9) + wob * .2; I[k < 1.25] = Y; I[k < 1] = G; I[(k < 1) & QTR] = Y; sol[0] &= ~(k < 1.1)
        else:                                                                          # (and water that stays round it when the lake is dry, wide enough that the glass cannot nudge us on to the islet)
            k = np.hypot((xx - ISLET[0]) / 36, (yy - ISLET[1]) / 21) + wob * .15; I[k < 1.06] = B; I[k < 1] = Y; sol[a] |= k < 1.02
        if AGE < 2 and a: k = np.hypot((xx - HEAD[0]) / 46, (yy - HEAD[1]) / 25) + wob * .1; I[k < 1.07] = R; I[k < 1.03] = B; I[k < 1] = Y; I[(k < .9) & (np.sin(yy * 1.3 + xx * .16) > .85) & (noise(9, 3, 81) > .5)] = 0; sol[a] |= k < 1.02
        if gone: sol[a] &= ~(np.hypot((xx - HEAD[0]) / 27, (yy - HEAD[1]) / 11) < 1)
        # the cliffs: a face of rock below, turf or ash above
        top = cl & (up > 11); face = cl & ~top; I[top] = G if a == 0 else 0; I[top & CHK] = Y if a == 0 else R; I[face] = R if a else Y; I[face & CHK & (fine < 0)] = B if a else R; I[face & (up < 4)] = B if a else R
        st_ = face & ((np.sin(xx * 1.05 + wob * 14) > .72) | (np.sin(xx * .47 + yy * .25) > .97)); I[st_] = B; I[cl & (up == 1)] = B; I[cl & (up == 12)] = Y if a == 0 else 0; I[cl & (up == 11)] = B
        e = cl & ~(np.roll(cl, 1, 0) & np.roll(cl, 1, 1) & np.roll(cl, -1, 1)); I[e] = B; sh = ~cl & np.roll(cl, 2, 0) & CHK; I[sh] = B; sol[a] |= cl


# ---------------------------------------------------------------- things that stand on it.  Each is drawn by its own dice
class Pen:
    def __init__(s, a, x, y): s.a, s.x, s.y, s.I, s.S = a, int(x), int(y), img[a], sol[a]
    def put(s, dx, dy, c):
        x, y = s.x + int(dx), s.y + int(dy)
        if 0 <= x < W and 0 <= y < H: s.I[y, x] = c
    def solid(s, x0, y0, x1, y1): s.S[box(s.x + x0, s.y + y0, s.x + x1, s.y + y1)] = True
    def mask(s, f, x0, y0, x1, y1):
        """f(dx, dy) -> bool on a small grid, as whole-picture places"""
        sl = box(s.x + x0, s.y + y0, s.x + x1, s.y + y1); return sl, f(xx[sl] - s.x, yy[sl] - s.y)
    def blob(s, lobes, fill, edge=B, lift=None):
        """a union of round lobes (x, y, r) with an outline"""
        x0 = min(l[0] - l[2] for l in lobes) - 2; x1 = max(l[0] + l[2] for l in lobes) + 3; y0 = min(l[1] - l[2] * .7 for l in lobes) - 2; y1 = max(l[1] + l[2] * .7 for l in lobes) + 3
        f = lambda e: lambda dx, dy: np.logical_or.reduce([(dx - l[0]) ** 2 + ((dy - l[1]) * 1.5) ** 2 < (l[2] + e) ** 2 for l in lobes])
        sl, m = s.mask(f(0), x0, y0, x1, y1); _, o = s.mask(f(1.4), x0, y0, x1, y1); v = s.I[sl]; v[o] = edge; v[m] = fill; return sl, m, v


def oak(a, x, y, k, big_=1.0):
    r = random.Random(k); p = Pen(a, x, y); w = r.uniform(8.5, 13) * big_; h = w * .8
    lobes = [(0, -h * .95, w * .72)] + [(math.cos(t) * w * .58 + r.uniform(-1, 1), -h * .9 + math.sin(t) * w * .36, w * r.uniform(.36, .50)) for t in [i * 6.283 / 6 + r.random() for i in range(6)]]
    if a == 0:
        for dx in range(int(-w), int(w) + 4):
            for dy in range(-2, 3):
                if (dx - 2) ** 2 / (w * w) + dy * dy / 6 < 1 and (p.x + dx + p.y + dy) & 1: p.put(dx, dy, B)
        for dy in range(-5, 1):
            for dx in range(-2, 3): p.put(dx, dy, B if abs(dx) == 2 else R)
        sl, m, v = p.blob(lobes, G); X, Yy = xx[sl] - p.x, yy[sl] - p.y; c = CHK[sl]; q = X * .6 + (Yy + h * .95) * 1.3 + fine[sl] * 9
        v[m & (q > w * .30) & c] = B; v[m & (q > w * .80)] = B; v[m & (q < -w * .42) & c] = Y; v[m & (q < -w * .80)] = Y
        if k % 9 == 0:
            for _ in range(7): p.put(r.uniform(-w * .6, w * .6), -h + r.uniform(-w * .3, w * .3), R)
    elif k % 5 < 3: bare(p, r, w)
    elif k % 5 == 3:                                                                   # the last leaves
        for dy in range(-6, 1):
            for dx in range(-2, 2): p.put(dx, dy, B)
        sl, m, v = p.blob([(l[0] * .9, l[1], l[2] * .85) for l in lobes], R); X, Yy = xx[sl] - p.x, yy[sl] - p.y; q = X * .6 + (Yy + h * .95) * 1.3 + fine[sl] * 9; v[m & (q > w * .3) & CHK[sl]] = B; v[m & (q < -w * .4) & CHK[sl]] = 0
    else:                                                                              # a stump
        for dy in range(-5, 1):
            for dx in range(-4, 5): p.put(dx, dy, B if abs(dx) == 4 or dy == 0 else R)
        for dx in range(-4, 5):
            for dy in range(-8, -3):
                d = (dx / 4.6) ** 2 + ((dy + 6) / 2.4) ** 2
                if d < 1: p.put(dx, dy, B if d > .55 or (dx, dy) == (0, -6) else 0)
    if a == 0 or k % 5 == 3: p.solid(-w * .75, -h * 1.0, w * .75, 0)
    else: p.solid(-5, -5, 6, 1)
def stump(a, x, y, k):
    p = Pen(a, x, y)
    for dy in range(-8, 1):
        for dx in range(-4, 5):
            d = (dx / 4.6) ** 2 + ((dy + 6) / 2.4) ** 2
            if d < 1: p.put(dx, dy, B if d > .55 or (dx, dy) == (0, -6) else Y if a == 0 else 0)
            elif dy >= -5: p.put(dx, dy, B if abs(dx) == 4 or dy == 0 else R)
    p.solid(-5, -5, 6, 1)
def castle(x, y):
    """the king's hall, on its chest; y is the doorstep"""
    p = Pen(0, x, y)
    def block(x0, x1, top, bot, shade=0):
        for dy in range(top, bot + 1):
            for dx in range(x0, x1 + 1):
                if dy < top + 3 and (dx - x0) % 6 > 3: continue
                e = dx in (x0, x1) or dy in (top, top + 5, bot) or (dy == top + 3 and (dx - x0) % 6 > 3); br = dy % 5 == 0 and (dx * 3 + dy) % 7 < 5 or (dx + dy // 5 % 2 * 4) % 9 == 0
                p.put(dx, dy, B if e else R if br or (dx > x1 - (x1 - x0) * .28 and (dx + dy) & 1) or (shade and (dx + dy) & 1) else Y)
    def roof(cx, w, base, h):
        for i in range(h):
            q = int((i + 1) * w / h)
            for dx in range(-q, q + 1): p.put(cx + dx, base - h + i, B if abs(dx) >= q or i == h - 1 or (i % 4 == 3 and dx % 3) or (dx > q * .3 and (dx + i) & 1) else R)
        for i in range(7): p.put(cx, base - h - i, B)
        for i in range(5):
            for j in range(6 - i): p.put(cx + 1 + j, base - h - 6 + i, Y if i % 2 else R)
    block(-34, 34, -66, -30, 1); block(-12, 12, -80, -40); roof(0, 15, -78, 14)
    for cx in (-46, 46): block(cx - 9, cx + 9, -60, -16); roof(cx, 12, -58, 13)
    block(-70, 70, -30, 0)
    for cx in (-70, 70, -22, 22): block(cx - 8, cx + 8, -42, 0)
    for cx in (-70, 70): roof(cx, 11, -40, 12)
    for cx in (-70, 70, -46, 46): [p.put(cx + i, dy - (30 if abs(cx) == 46 else 14), B) for i in (0, 1) for dy in range(-6, 0)]
    for dy in range(-18, 1):
        for dx in range(-9, 10):
            d = (dx / 9) ** 2 + (min(0, dy + 9) / 9) ** 2
            if d <= 1: p.put(dx, dy, B if d < .72 else R)
    p.solid(-79, -62, 79, 0)
def mine(x, y):
    """timber round a black hole, a heap of spoil and a cart"""
    mound(0, x, y); p = Pen(0, x, y)
    for dy in range(-15, 1):
        for dx in range(-9, 10):
            if abs(dx) > 6 or dy < -12: p.put(dx, dy, B if abs(dx) in (6, 9) or dy in (-15, -12) else Y if dy % 3 else R)
            else: p.put(dx, dy, B)
    for dy in range(1, 12):
        for dx in (-4, 4): p.put(dx, dy, B)
        if dy % 3 == 0: [p.put(dx, dy, R) for dx in range(-6, 7) if abs(dx) != 4]
    for q in (30, 42): rock(0, x - q, y + 2 + q // 14, q, 6)
def walls():
    """the king's walls: across the country, open where a road goes through"""
    d = lines('WALLS'); p = np.minimum(lines('PATHS'), lines('CROWNPATHS')); wet = np.minimum(np.minimum(lines('RIVERS') - 32, lines('STREAMS') - 19), pools()); far = np.minimum.reduce([np.hypot(xx - x, (yy - y) * 1.5) - q for (x, y), q in [(t, 34) for t in TOWERS] + [((m[0], m[1]), 40) for m in MOUNDS] + [((h[0], h[1] - 8), 34) for h in HOUSES] + [((x, y), 66) for x, y in HOLLOWS]]); m = (d < 6) & (p > 17) & (wet > 0) & (far > 0) & ~cliffs()[0] & (yy > 24)
    foot = np.zeros((H, W), np.int16); run = np.zeros(W, np.int16)
    for y in range(H - 1, -1, -1): run = np.where(m[y], 1, np.where(run > 0, run + 1, 0)); run = np.where(run > 11, 0, run); foot[y] = run
    w = foot > 0; I = img[0]; I[w] = Y; I[w & (yy % 4 == 0)] = R; I[w & ((xx + yy // 4 % 2 * 4) % 8 == 0)] = R; I[w & (xx % 9 > 5) & (foot > 8)] = B; I[w & (foot == 8)] = B; e = w & ~(np.roll(w, 1, 0) & np.roll(w, -1, 0) & np.roll(w, 1, 1) & np.roll(w, -1, 1)); I[e] = B; I[~w & np.roll(w, 2, 0) & CHK] = B; sol[0] |= w & (foot < 9)
def fields():
    ok = (np.minimum(lines('PATHS'), lines('CROWNPATHS')) > 15) & ~sol[0] & (pools() > 14) & (lines('RIVERS') > 44) & (lines('STREAMS') > 32) & (np.hypot((xx - LAKE[0]) / 46, (yy - LAKE[1]) / 30) > 1.4) & (lines('CLIFFS') > 26)
    for i, (x, y, w, h) in enumerate(FIELDS):
        sl = box(x, y, x + w, y + h); m = ok[sl]; I = img[0][sl]; u = yy[sl].astype(int) + (xx[sl].astype(int) // 7 * (i % 3 - 1)) // 3; v = np.where(u % 4 == 0, B if i % 2 else R, np.where(u % 4 == 2, Y, np.where(CHK[sl], G, Y))); I[m] = v[m]
def bridges():
    """whole, in the Crown Age: over the river twice, and the stream"""
    for x0, x1, y0, y1 in ((1040, 1144, 338, 360), (1034, 1140, 778, 802), (532, 592, 752, 770)):
        I = img[0]; sl = box(x0, y0, x1, y1); u, v = xx[sl].astype(int) - x0, yy[sl].astype(int) - y0; h = y1 - y0; c = np.where((u % 8 == 0) & (v % 2 == 0) | (v % 5 == 2) & ((u + v) % 3 > 0), R, Y); c = np.where((v < 4) | (v >= h - 4), np.where((u % 6 < 2) | (v == 3) | (v == h - 4) | (v == h - 1) | (v == 0), B, R), c); I[sl] = c; sol[0][sl] = (v < 4) | (v >= h - 4); I[box(x0 + 6, y1, x1 - 6, y1 + 3)] = B
def hand(x, y):
    """what it left behind, in stone, half sunk; the way in is between two fingers"""
    h = np.zeros((H, W), np.float32); sl = box(x - 110, y - 90, x + 110, y + 70); X, V = xx[sl] - x, (yy[sl] - y) * 1.5; g = np.zeros_like(X)
    def limb(ax, ay, bx, by, r, top):
        nonlocal g; px, py, qx, qy = X - ax, V - ay, bx - ax, by - ay; t = np.clip((px * qx + py * qy) / (qx * qx + qy * qy), 0, 1); d = np.hypot(px - t * qx, py - t * qy) / r; g = np.maximum(g, top * np.sqrt(np.clip(1 - d * d, 0, 1)))
    limb(0, -46, 0, -30, 46, 30); limb(4, -100, 2, -60, 30, 24)
    for q in ((-34, -20, -44, 40, 11), (-17, -14, -21, 56, 11), (19, -14, 23, 58, 11), (36, -20, 48, 44, 11), (-44, -50, -78, -8, 12)): limb(*q, 24)
    g = np.where((abs(X) < 10) & (V > 0), 0, g); gy, gx = np.gradient(g); gy /= 1.5; s = (gx * .62 + gy * .62) / np.sqrt(gx * gx + gy * gy + 1); m = g > 2; I = img[1][sl]; c = CHK[sl]
    I[m] = 0; I[m & (s < -.18) & c] = R; I[m & (s < -.38)] = R; I[m & (s < -.52) & c] = B; I[m & (s < -.7)] = B; e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); I[e] = B; I[m & (np.abs(noise(15, 10, 91)[sl] - .5) < .03)] = B; sol[1][sl] |= m; p = Pen(1, x, y)
    for dy in range(-14, 1):
        for dx in range(-8, 9):
            d = (dx / 8) ** 2 + (min(0, dy + 7) / 7) ** 2
            if d <= 1: p.put(dx, dy, B if d < .7 else R)
    sol[1][box(x - 9, y, x + 10, y + 50)] = False; I = img[1][box(x - 9, y + 1, x + 10, y + 46)]; I[:] = 0; I[QTR[box(x - 9, y + 1, x + 10, y + 46)]] = R
def later(things, age):
    """what of it still stands in the Crown Age (2), or the Gone (3)"""
    out = []; clear = [(CASTLE[0], CASTLE[1] - 30, 104, 66), (MINE[0], MINE[1], 58, 32)] + [(x + w / 2, y + h / 2, w / 2 + 10, h / 2 + 12) for x, y, w, h in FIELDS] + [(1092, 350, 60, 30), (1092, 790, 60, 30)] if age == 2 else [(HAND[0], HAND[1], 100, 80)]; clear += [(*POND, 48, 32)] * (age == 2) + [(x, y, 20, 18) for x, y, _, _ in OUTFOLK[age]] + [(MINE[0] - 30, 812, 60, 26)] * (age == 2); w = lines('WALLS'); cp = lines('CROWNPATHS'); r_ = region()
    for y, kind, x, y_, k, kw in things:
        edge = y < 30 or y > 1015 or x < 12 or x > W - 12
        if not edge:
            if any(abs(x - u) < a and abs(y - v) < b for u, v, a, b in clear) or age == 2 and (w[y_, x] < 22 or cp[y_, x] < 20): continue
            if age == 2 and kind in (oak, pine):
                if k % 10 < (3 if r_[y_, x] == 1 else 5): out.append((y, stump, x, y_, k, {})); continue
                if k % 10 < 6: continue
            if age == 3 and kind in (oak, pine, willow, reeds) and k % 10 < 5: continue
        out.append((y, kind, x, y_, k, kw))
    return out
def bare(p, r, w):
    def branch(x, y, t, l, n):
        for i in range(int(l * 2)):
            x += math.cos(t) * .5; y += math.sin(t) * .36; p.put(x, y, B)
            if n > 2: p.put(x + 1, y, B)
            if n == 3: p.put(x - 1, y, R)
        if n > 0:
            for q in (-1, 1): branch(x, y, t + q * r.uniform(.35, .8), l * r.uniform(.55, .8), n - 1)
    branch(0, 0, -1.571 + r.uniform(-.15, .15), w * .75, 3)
    for dx in range(-4, 5): p.put(dx, 1, B)
def pine(a, x, y, k, z=1.0):
    r = random.Random(k); p = Pen(a, x, y); h = int(r.randint(17, 23) * z); w = r.uniform(7, 9.5) * z
    if a == 1:
        for dy in range(-h, 1):
            p.put(0, dy, B); p.put(1, dy, B if dy % 3 else R)
            if dy % 4 == 0 and dy > -h + 3 and r.random() < .8:
                l = int((dy + h) / h * w * .8) + 1; sd = r.choice((-1, 1))
                for i in range(l): p.put(sd * i + (sd > 0), dy + i // 3, B)
        p.solid(-4, -4, 5, 1); return
    for dx in range(-int(w), int(w) + 3):
        for dy in (-1, 0, 1):
            if (p.x + dx + p.y + dy) & 1: p.put(dx + 1, dy, B)
    for dy in (-3, -2, -1, 0): p.put(-1, dy, B); p.put(0, dy, R); p.put(1, dy, B)
    for dy in range(-h, -2):
        t = (dy + h) / (h - 3); tier = (t * 3.2) % 1.0; ww = max(.8, w * (t * .72 + tier * .30))
        for dx in range(int(-ww) - 1, int(ww) + 2):
            e = abs(dx) > ww - .6 or (tier > .82 and abs(dx) > ww * .35); p.put(dx, dy, B if e or (dx > ww * .25 and (p.x + dx + p.y + dy) & 1) else Y if dx < -ww * .35 and tier < .6 and dy % 2 == 0 else G)
    p.solid(-w * .7, -h * .55, w * .7 + 1, 0)
def rock(a, x, y, k, w=9):
    r = random.Random(k); p = Pen(a, x, y); lobes = [(r.uniform(-w * .4, w * .4), -w * .42 + r.uniform(-1, 1), w * r.uniform(.5, .7)) for _ in range(3)]
    sl, m, v = p.blob(lobes, Y if a == 0 else 0); X, Yy = xx[sl] - p.x, yy[sl] - p.y; q = X * .7 + (Yy + w * .42) * 1.5 + fine[sl] * 7; c = CHK[sl]
    v[m & (q > w * .15) & c] = R; v[m & (q > w * .5)] = R; v[m & (q > w * .8)] = B
    p.solid(-w * .85, -w * .7, w * .85, 1)
def house(a, x, y, w, k):
    """y is the doorstep"""
    p = Pen(a, x, y); h = w // 2; hw = w // 2; wall = 11; door = (-6, 4, -8)[k % 3]
    for dy in range(-wall, 1):                                                         # walls
        for dx in range(-hw + 3, hw - 2):
            e = dx in (-hw + 3, hw - 3) or dy == 0
            if a == 0: c = B if e else Y
            else:
                top = -wall + int(5 * abs(math.sin(dx * .37 + k * 2))) + (4 if abs(dx) < 5 else 0)
                if dy < top: continue
                c = B if e or dy == top else (R if (dx + dy * 2) % 7 < 2 else 0)
            p.put(dx, dy, c)
    for dy in range(-8, 1):
        for dx in range(6): p.put(door + dx, dy, B if a or dx in (0, 5) or dy == -8 else R)
    for wx in (-hw + 7, hw - 12):
        if abs(wx - door) > 6:
            for dy in range(-8, -3):
                for dx in range(6): p.put(wx + dx, dy, B if dx in (0, 5) or dy in (-8, -4) or a else G if (dx + dy) & 1 else Y)
    if a == 0:
        for i in range(h - 4):                                                         # the roof: rows of tiles, no two alike
            ww = hw - 3 + int(i * .30) if k % 2 else hw - 6 + int(i * .55); yy_ = -wall - (h - 4) + i + 1
            for dx in range(-ww, ww + 1):
                t = i % 4 == 3 or (i % 4 != 3 and (dx + (i // 4) * 3 + k) % 7 == 0); p.put(dx, yy_, B if abs(dx) == ww or i == 0 or i == h - 5 or t else (Y if i < 3 and dx < 0 else R))
        for dy in range(-wall - h - 1, -wall - h + 5):                                   # a chimney
            for dx in range(5): p.put(hw - 13 + dx, dy, B if dx in (0, 4) or dy == -wall - h - 1 else Y)
    else:
        for i in range(0, w - 8, 5):                                                    # burnt rafters
            for j in range(4 + (i * 7 + k) % 5): p.put(-hw + 4 + i + j // 2, -wall - 5 + j, B)
    p.solid(-hw + 2, -wall - (h // 2 if a == 0 else -1), hw - 2, 0)
def mound(a, x, y):
    """a heap of rock with a way in; y is the doorstep"""
    p = Pen(a, x, y); lobes = [(-12, -7, 11), (12, -7, 11), (-4, -12, 12), (6, -13, 11)]; sl, m, v = p.blob(lobes, Y if a == 0 else 0); X, V = xx[sl] - p.x, yy[sl] - p.y; q = X * .8 + (V + 9) * 1.6 + fine[sl] * 12
    v[m & (q > 2) & CHK[sl]] = R; v[m & (q > 13)] = R; v[m & (np.abs(noise(9, 6, 77)[sl] - .5) < .05)] = B
    for dy in range(-13, 1):
        for dx in range(-7, 8):
            d = (dx / 7) ** 2 + (min(0, dy + 6) / 7) ** 2
            if d <= 1: p.put(dx, dy, B if d < .62 else (R if a == 0 else R))
    p.solid(-22, -14, 23, 0)
def late_door(h): return h[0] + (-6, 4, -8)[h[3] % 3] + 3 & ~1
def door_x(i): return HOUSES[i][0] + (-6, 4, -8)[HOUSES[i][3] % 3] + 3
def tower(a, x, y):
    p = Pen(a, x, y)
    for dy in range(-40, 1):
        hw = 9 if dy > -30 else 12
        if a and dy < -27 and (dy + 40) < 6 + (hash((dy,)) & 0): continue
        for dx in range(-hw, hw + 1):
            if a and dy < -20 + int(6 * math.sin(dx * .8)): continue
            bat = dy < -36 and (dx + 12) % 6 < 2
            if bat: continue
            e = abs(dx) == hw or dy in (-30, 0) or dy == -40; br = dy % 4 == 0 or (dx + (dy // 4 % 2) * 4) % 8 == 0
            p.put(dx, dy, B if e or (br and (dx > 0 or dy % 4 == 0 and dx % 3)) else R if dx > 4 and (dx + dy) & 1 else Y if a == 0 else 0)
    for dy in range(-10, 1):
        for dx in range(-3, 4):
            if dy > -10 or abs(dx) < 3: p.put(dx, dy, B)
    p.solid(-9, -14, 10, -1)
def stone(a, x, y, k):
    r = random.Random(k); p = Pen(a, x, y); h = r.randint(10, 15); w = r.randint(3, 4); lean = r.uniform(-.2, .2)
    if a and k % 3 == 0: h //= 2
    for dy in range(-h, 1):
        for dx in range(-w, w + 1):
            if dy == -h and abs(dx) > w - 2: continue
            c = B if abs(dx) == w or dy in (-h, 0) else (R if dx > 0 and (dx + dy) & 1 else (Y if a == 0 else 0)); p.put(dx + lean * -dy, dy, c)
    if h > 8: [p.put(q + lean * 6, -6 - (q & 1), R) for q in range(-1, 2)]
    p.solid(-w - 1, -5, w + 2, 1)
def grave(a, x, y, k):
    p = Pen(a, x, y)
    for dy in range(-7, 1):
        for dx in range(-3, 4):
            if dy == -7 and abs(dx) > 1 or dy == -6 and abs(dx) > 2: continue
            p.put(dx, dy, B if abs(dx) == 3 or dy == 0 or dy == -7 or (dx == 0 and dy < -2) or (dy == -4 and abs(dx) < 2) else (Y if a == 0 else 0))
    p.solid(-4, -3, 4, 1)
def fence(a, x0, y, x1, k):
    r = random.Random(k)
    for x in range(x0, x1, 7):
        if a and r.random() < .5: continue
        p = Pen(a, x, y)
        for dy in range(-6, 1): p.put(0, dy, B); p.put(1, dy, Y if a == 0 else R)
        for dx in range(2, 7): p.put(dx, -4, Y if a == 0 else R); p.put(dx, -3, B); p.put(dx, -1, B)
        p.solid(0, -3, 7, 1)
def crops(a, x, y, w, h):
    for j in range(0, h, 4):
        for i in range(w):
            if a == 0: img[0][y + j, x + i] = B if (i + j) % 5 else R; img[0][y + j + 1, x + i] = Y if i % 3 else G; img[0][y + j + 2, x + i] = Y
            elif (i * 7 + j * 3) % 5 < 2: img[1][y + j, x + i] = R
def eye(x, y):
    """shut in the Green Age, a long crease with lashes of rock; open in the Grey"""
    p = Pen(0, x, y)
    for dx in range(-33, 34):
        c = int(round(6 * math.sqrt(max(0, 1 - (dx / 34) ** 2))))
        for t in range(3): p.put(dx, c + t, B)
        if dx % 6 == 0: [p.put(dx + (dx > 0) * t - (dx < 0) * t, c + 2 + t, B) for t in range(4)]
    p.solid(-33, 1, 34, 8); p = Pen(1, x, y)
    for dx in range(-36, 37):
        up = 13 * math.sqrt(max(0, 1 - (dx / 36) ** 2)); lo = 10 * math.sqrt(max(0, 1 - (dx / 36) ** 2))
        for dy in range(-16, 14):
            if -up <= dy <= lo: p.put(dx, dy, Y if dy > -up + 3 or (dx + dy) & 1 else B)
            elif -up - 2.6 <= dy <= lo + 2: p.put(dx, dy, B)
    p.solid(-35, -10, 36, 11)


def place():
    """what grows where"""
    out = []; r = random.Random(77); near = {}; pd = lines('PATHS'); wet = np.minimum(np.minimum(lines('RIVERS') - 28, lines('STREAMS') - 15), pools()); on, _ = sleeper(0); cl, _ = cliffs(); reg = region()
    lk = np.hypot((xx - LAKE[0]) / 46, (yy - LAKE[1]) / 30); sea = np.hypot((xx - 2070) / 230, (yy - 1040) / 120); rockd = lines('CLIFFS')
    keep = [(COTTAGE, 34), (RING, 52)] + [(t, 32) for t in TOWERS] + [(s, 34) for s in SPOTS] + [((c[0], c[1]), 20) for c in CHESTS] + [((h[0], h[1] - 8), 32) for h in HOUSES] + [((e[0], e[1] + 4), 58) for e in EYES] + [((1560, 412), 54), ((1560, 370), 40), ((254, 756), 34), ((170, 764), 36), ((1780, 856), 44)] + [(b, 30) for b in BOULDERS] + [((m[0], m[1] - 4), 38) for m in MOUNDS]
    def add(x, y): near.setdefault((x // 40, y // 40), []).append((x, y))
    def ok(x, y, gap):
        if not (6 < x < W - 6 and 14 < y < H - 2) or pd[y, x] < 17 or wet[y, x] < 14 or lk[y, x] < 1.45 or sea[y, x] < 1.15 or rockd[y, x] < 24 or any(math.hypot(x - c[0], (y - c[1]) * 1.5) < d for c, d in keep): return False
        return all(math.hypot(x - q[0], (y - q[1]) * 1.5) > gap for i in (-1, 0, 1) for j in (-1, 0, 1) for q in near.get((x // 40 + i, y // 40 + j), ()))
    def grow(n, kind, inside, gap, box_=(8, 16, W - 8, H - 3), **kw):
        for _ in range(n * 14):
            if n <= 0: return
            x, y = r.randint(box_[0], box_[2]), r.randint(box_[1], box_[3])
            if inside(x, y) and ok(x, y, gap): out.append((y, kind, x, y, r.randint(0, 9999), kw)); add(x, y); n -= 1
    # the edges are woods too thick to pass
    for x in range(4, W, 15):
        if abs(x - 1100) > 30: out.append((17, pine, x, 17 + x * 7 % 9, x, {})); out.append((28, pine, x + 8, 27 + x * 5 % 11, x + 1, {})); add(x, 24)
        if abs(x - 1100) > 34 and abs(x - 570) > 20 and x < 1850: out.append((1023, pine, x, 1022 - x * 3 % 4, x + 3, {})); add(x, 1020)
    for y in range(36, H, 11):
        for x, q in ((5, 5), (W - 5, 9)):
            if x < 99 or y < 900: out.append((y, pine, x + (y * 5 % 5) - 2, y, y + q, {})); add(x, y)
    for i, (x, y) in enumerate(ROCKS1): out.append((y, rock, x, y, 500 + i, dict(w=8))); add(x, y)
    for i in range(9): t = i * .698 + .3; x, y = int(RING[0] + 42 * math.cos(t)), int(RING[1] + 25 * math.sin(t)); out.append((y, stone, x, y, 40 + i, {}))
    for i in range(20): x, y = 1730 + (i % 5) * 23 + (i * 5 % 4), 826 + (i // 5) * 18; out.append((y, grave, x, y, i, {})); add(x, y)
    old = lambda f: lambda x, y: f((x - HX) / Z + 760, (y - HY) / Z + 134)
    hair = old(lambda x, y: ((x - 760) / 128) ** 2 + ((y - 134) / 96) ** 2 > .74 and ((x - 760) / 136) ** 2 + ((y - 132) / 104) ** 2 < 1.30 and y < 128)
    beard = old(lambda x, y: abs(x - 760) < 78 - (y - 204) * .6 and 207 < y < 268); body = (1230, 90, 1900, 900)
    grow(190, pine, hair, 13, body); grow(80, oak, beard, 14, body, big_=.8)
    at = lambda *g: lambda x, y: reg[y, x] in g
    wood = (8, 16, 530, 500); grow(330, oak, at(1), 21, wood); grow(170, pine, at(1), 16, wood)
    vale = (8, 510, 540, 1018); grow(70, oak, lambda x, y: big[y, x] < .55, 27, vale); grow(44, pine, lambda x, y: True, 26, vale); grow(16, rock, lambda x, y: True, 30, vale, w=7)
    moor = (540, 30, 1010, 510); grow(60, rock, at(2), 24, moor, w=8); grow(26, stone, at(2), 40, moor); grow(24, pine, at(2), 34, moor); grow(14, rock, at(2), 40, moor, w=13)
    marsh = (590, 530, 985, 1010); grow(60, reeds, at(3), 14, marsh); grow(36, willow, at(3), 28, marsh); grow(14, rock, at(3), 30, marsh, w=6)
    east = (1130, 30, 2040, 1010); grow(80, oak, lambda x, y: not on[y, x] and reg[y, x] == 4, 25, east); grow(90, pine, lambda x, y: x > 1140 and reg[y, x] in (4, 5), 27, east); grow(50, rock, at(5), 22, east, w=9); grow(40, oak, lambda x, y: on[y, x] and y > 480, 32, east); grow(50, rock, at(4, 6), 30, east, w=7); grow(22, pine, at(6), 30, east)
    return out
def reeds(a, x, y, k):
    r = random.Random(k); p = Pen(a, x, y)
    for i in range(r.randint(4, 7)):
        dx = i * 2 - 6 + r.randint(0, 1); h = r.randint(6, 12)
        for t in range(h // (1 + a)): p.put(dx + t * r.choice((0, 0, 1)) // 4, -t, B)
        if not a: p.put(dx, -h, R); p.put(dx, -h - 1, R)
def willow(a, x, y, k):
    """drooping, over a crooked trunk"""
    r = random.Random(k); p = Pen(a, x, y); w = r.uniform(8, 12)
    if a: bare(p, r, w); p.solid(-5, -5, 6, 1); return
    for dy in range(-9, 1):
        for dx in range(-2, 3): p.put(dx, dy, B if abs(dx) == 2 else R)
    sl, m, v = p.blob([(0, -14, w * .75), (-w * .5, -12, w * .5), (w * .5, -12, w * .5)], G)
    for dx in range(int(-w), int(w) + 1):
        for dy in range(-13, -13 + r.randint(5, 11)): p.put(dx, dy, B if dx % 3 == 0 else (Y if dx < 0 and dy % 3 else G))
    p.solid(-w * .7, -10, w * .7, 0)


def crooked(a):
    """the tree on the first scrap: bent right over, with one long arm"""
    x, y = 100, 112; p = Pen(a, x, y); pts = [(0, 0), (-2, -6), (3, -12), (12, -15), (22, -14)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for i in range(24):
            t = i / 23; qx, qy = ax + (bx - ax) * t, ay + (by - ay) * t
            for o in range(-2, 3): p.put(qx + o, qy, B if abs(o) == 2 else R)
            p.put(qx, qy - 1, B); p.put(qx, qy + 1, B)
    if a == 0:
        for q in ((24, -16, 7), (13, -20, 6), (2, -17, 5)): sl, m, v = p.blob([(q[0], q[1], q[2]), (q[0] + 4, q[1] + 1, q[2] * .7)], G); v[m & CHK[sl] & (yy[sl] - p.y > q[1])] = B; v[m & CHK[sl] & (yy[sl] - p.y < q[1] - 1)] = Y
    p.solid(-4, -4, 5, 1)
def well(a):
    """what the second scrap shows: a round well with a red roof, two stones beside it"""
    x, y = SPOTS[2][0] + 20, SPOTS[2][1] - 6; p = Pen(a, x, y)
    for dy in range(-6, 2):
        for dx in range(-9, 10):
            d = (dx / 9.5) ** 2 + ((dy + 2) / 4.2) ** 2
            if d < 1: p.put(dx, dy, B if d > .74 or d < .36 else (Y if a == 0 else 0))
    if a == 0:
        for sx in (-8, 8): [p.put(sx, dy, B) for dy in range(-15, -2)]
        for dy in range(-22, -14):
            for dx in range(-(dy + 23) - 3, dy + 23 + 4): p.put(dx, dy, B if abs(dx) == dy + 26 or dy == -15 or (dx + dy * 3) % 6 == 0 else R)
    p.solid(-9, -6, 10, 2); stone(a, x - 42, y - 10, 71); stone(a, x - 30, y - 16, 74); rock(a, x + 4, y + 22, 9, 6)
def islet(a):
    """what the second scrap shows: a boat drawn up beside one leaning stone, water all round"""
    x, y = SPOTS[1]; p = Pen(a, x + 12, y - 5)
    for dx in range(-11, 12):
        up = int(abs(dx) ** 2 * .035)
        for dy in range(-3 - up, 2 - up // 2):
            if not a or (dx * 3 + dy) % 5: p.put(dx, dy, B if dy in (-3 - up, 1 - up // 2) or abs(dx) == 11 or dx % 7 == 3 else R)
    p.solid(-9, -3, 10, 1); stone(a, x - 13, y - 5, 71)
def spring(a):
    """where the stream comes out from under the cliff; and the round stone, beside it or on it"""
    from sprites import ROCK as K
    p = Pen(a, *SPRING)
    for dy in range(-9, 3):
        for dx in range(-11, 12):
            d = (dx / 11.5) ** 2 + ((dy + 1) / 8.5) ** 2 if dy < 0 else (dx / 11.5) ** 2
            if d < 1: p.put(dx, dy, (Y if (dx + dy * 2) % 5 else R) if d > .55 and dy < 1 else B if not DRY or dy < 0 else Y)
    if not DRY:
        for dx in (-4, 0, 4): [p.put(dx + dy % 2, dy, G if dy % 3 else Y) for dy in range(-3, 9)]
    if AGE == 2:
        q = Pen(a, *(SPRING if DRY else PLUG))
        for j, row in enumerate(K): [q.put(i - len(row) // 2, j - len(K) + 1, dict(G=G, Y=Y, B=B, R=R)[c]) for i, c in enumerate(row) if c != '.']
def shut_house(a, state):
    """the last house but one of LATEHOUSES.  0 fallen in, because it stood shut   1 its door open, in the Crown Age   2 what has moved in since: bees"""
    x, y, w, k = LATEHOUSES[4]; p = Pen(a, x, y); door = (-6, 4, -8)[k % 3]
    if state == 0: house(1, x, y, w, k); return
    if state == 2: house_at(a, x, y, w, k)
    for dy in range(-8, 1):
        for dx in range(6): p.put(door + dx, dy, B)
    for dy in range(-9, 2):
        for dx in range(3): p.put(door - 3 + dx, dy, B if dx == 0 or dy in (-9, 1) else R)                    # the door itself, back against the wall
    if state == 2:
        for cx, cy, r in ((9, -12, 6), (-1, -23, 7), (12, -24, 4)):                        # combs, hanging out of it
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy * 2 < r * r: p.put(cx + dx, cy + dy, B if dx * dx + dy * dy * 2 > (r - 1.3) ** 2 or (dx + dy % 2 * 2) % 4 == 0 and dy % 2 else Y)
            for i in (-2, 1): [p.put(cx + i, cy + r - 2 + t, Y) for t in range(4 + i % 3)]
        q = random.Random(12)
        for _ in range(26):
            u, v = q.randint(-25, 25), q.randint(-34, 6)
            if abs(u) < 25: p.put(u, v, B); p.put(u + 1, v, R)
def house_at(a, x, y, w, k):
    """a whole house, in whichever colours"""
    keep = img[0], sol[0]; img[0], sol[0] = img[a], sol[a]
    try: house(0, x, y, w, k)
    finally: img[a], sol[a] = img[0], sol[0]; img[0], sol[0] = keep if a else (img[0], sol[0])
def bridge(a):
    """where the way over the stream was"""
    for x, s in ((536, 1), (588, -1)):
        for y in (754, 768):
            p = Pen(a, x, y)
            for dy in range(-9, 1): [p.put(dx, dy, B if dx in (0, 3) or dy == -9 else R) for dx in range(4)]
            for i in range(0, 8): p.put(s * i + (4 if s > 0 else 0), -5 + i // 3, B)


def dress(a, things):
    """everything that stands on the ground"""
    now = AGE or a; hx, hy = LATEHOUSES[4][:2]
    if now: things = [t for t in things if not (abs(t[2] - hx) < 30 and -34 < t[3] - hy < 6)]
    things = [t for t in things if not (abs(t[2] - PLUG[0]) < 20 and -4 < t[3] - PLUG[1] < 16)]
    q = [(t[0], (lambda t: lambda: t[1](a, *t[2:5], **t[5]))(t)) for t in things] + [(h[1], (lambda h: lambda: house(a, *h))(h)) for h in HOUSES] + [(t[1], (lambda t: lambda: tower(a, *t))(t)) for t in TOWERS] + [(m[1], (lambda m: lambda: mound(a, *m))(m)) for m in MOUNDS]
    q += [(112, lambda: crooked(a)), (SPOTS[2][1] - 6, lambda: well(a)), (SPOTS[1][1] - 5, lambda: islet(a))]
    if now in (0, 2): q += [(SPRING[1] - 20, lambda: spring(a))]
    if now in (1, 3): q += [(hy, lambda: shut_house(1, 0))]
    if AGE != 2: q += [(754, lambda: bridge(a)), (741, lambda: fence(a, 228, 741, 278, 3)), (776, lambda: fence(a, 228, 776, 278, 4)), (751, lambda: fence(a, 142, 751, 198, 5))]
    if AGE == 2: q += [(CASTLE[1], lambda: castle(*CASTLE)), (MINE[1], lambda: mine(*MINE))] + [(y, (lambda x, y, w, k: lambda: house(0, x, y, w, k))(x, y, w, k)) for x, y, w, k in LATEHOUSES]
    if AGE == 3: q += [(HAND[1], lambda: hand(*HAND))]
    for _, f in sorted(q, key=lambda t: t[0]): f()
    s = sol[a]; s[:20] = True; s[-4:] = True; s[:, :12] = True; s[:, -12:] = True
    now = AGE or a
    if now == 0:                                                                       # soft earth, where an acorn would grow
        for (x, y), _ in OAKS: d = np.hypot((xx - x) / 10, (yy - y + 1) / 5.5); m = d < 1; img[0][m] = R; img[0][m & ((yy % 3 == 0) | CHK & (d > .7))] = B; s[(xx > x - 8) & (xx < x + 8) & (yy > y - 5) & (yy < y + 5)] = False
    for p, q, ages in ROPES:
        if ages >> now & 1:
            for (x, y), k in ((p, 1), (q, -1)):
                s[y - 6:y + 5, x - 8:x + 8] = False; u = Pen(a, x + 6 * k, y - 1)
                for dy in range(-13, 1): [u.put(dx, dy, B if dx in (-1, 2) or dy == 0 else R if dy > -12 else Y) for dx in range(-1, 3)]
                u.put(0, -14, B); u.put(1, -14, B)
    for t in TOWERS: s[t[1] - 1:t[1] + 10, t[0] - 8:t[0] + 8] = False                     # room at the door
    for x, y in [(door_x(i) & ~1, h[1]) for i, h in enumerate(HOUSES)] + MOUNDS + [(late_door(h), h[1]) for h in LATEHOUSES[:3] if AGE == 2] + [(late_door(LATEHOUSES[4]), LATEHOUSES[4][1])] * (now > 0): s[y:y + 12, x - 8:x + 8] = False
    for x, y, _, _ in OUTFOLK.get(AGE, ()): s[y - 3:y + 1, x - 4:x + 4] = True


def paint():
    """-> the four ages, what is solid in each"""
    global AGE, DRY, ground_only
    AGE = 0; ground((0, 1)); things = [t for t in place() if t[2] < 16 or not (inside_hollow(t[2], t[3]) or any(abs(t[2] - x) < 20 and -14 < t[3] - y < 20 for x, y in [p for o in OAKS for p in o] + [p for q in ROPES for p in q[:2]]))]; ground_only = [i.copy() for i in img]
    for a in (0, 1): crops(a, 232, 742, 44, 28); crops(a, 144, 752, 52, 24); crops(a, 190, 890, 50, 14)
    for e in EYES: eye(*e)
    for a in (0, 1): dress(a, things)
    I, S = list(img), list(sol); X = []
    for AGE, DRY in ((2, False), (3, False), (2, True)):
        a = AGE & 1; img[a] = np.zeros((H, W), np.uint8); sol[a] = np.zeros((H, W), bool); ground((a,))
        if not DRY: ground_only.append(img[a].copy())
        if AGE == 2:
            keep = img[1], sol[1]; img[1], sol[1] = img[1].copy(), sol[1].copy(); [eye(*e) for e in EYES]; img[1], sol[1] = keep; fields(); walls(); bridges()
        dress(a, later(things, AGE))
        if DRY: X.append(('spring', 4, 2, img[a], sol[a]))
        else: I.append(img[a]); S.append(sol[a])
    DRY = False
    for AGE, sheet, state in ((2, 4, 1), (1, 1, 2), (3, 5, 2)):                            # the house by itself: its door open, and what moves in
        a = AGE & 1; img[a], sol[a] = I[AGE].copy(), S[AGE].copy(); shut_house(a, state); X.append(('shed', sheet, AGE, img[a], sol[a]))
    AGE = 0; img[:], sol[:] = I[:2], S[:2]; return I, S, X


def from_afar(a, land):
    """the land as it looks from high up: on the sleeper no trees, and its lines drawn as broad as they must be to show at a sixteenth of the size"""
    age, a = a, a & 1; on, q = sleeper(a); s, _ = light(-q if age == 3 else q); I = land.copy(); base = ground_only[age]; I[on] = base[on]; u0, v0 = xx - HX, yy - HY
    if a == 0: I[on] = G; I[on & (s > .24)] = Y; I[on & (s < -.22) & CHK] = B; I[on & (s < -.42)] = B
    e = np.zeros_like(on); n = 11
    for dx, dy in ((n, 0), (-n, 0), (0, 7), (0, -7), (7, 5), (-7, 5), (7, -5), (-7, -5)): e |= ~np.roll(on, (dy, dx), (0, 1))
    I[on & e] = B
    if age == 3: I[on & ~e & (s < -.2)] = B; I[on & ~e & (s >= -.2) & CHK] = R; m = (abs(xx - HAND[0]) < 80) & (abs(yy - HAND[1] + 10) < 60); I[m] = land[m]; return I
    if age == 2: m = (abs(xx - CASTLE[0]) < 90) & (yy > CASTLE[1] - 100) & (yy < CASTLE[1] + 6); I[m] = land[m]
    for ex, ey in EYES:
        u, v = (xx - ex) / 50, (yy - ey)
        if a == 0: I[(abs(u) < 1) & (abs(v - 11 * np.sqrt(np.clip(1 - u * u, 0, 1))) < 8)] = B
        else: k = u * u + (v / 27) ** 2; I[k < 1.4] = B; I[k < .9] = Y; I[(u * 50 / 15) ** 2 + (v / 13) ** 2 < 1] = B
        I[(abs(u) < 1.15) & (abs(v + 42 - 7 * u * u) < 7)] = B
    I[(abs(u0) < 13) & (v0 > -10) & (v0 < 54)] = Y if a == 0 else 0; I[(abs(u0 + 17) < 6) & (v0 > -12) & (v0 < 58)] = B; I[(abs(u0) < 32) & (abs(v0 - 62) < 6)] = B
    m = abs(u0) / 72; I[(m < 1) & (abs(v0 - 95 - (7 if a == 0 else -8) * m * m) < (7 if a == 0 else 12))] = B
    return I
def cells(s): return s.reshape(H // 4, 4, W // 4, 4).sum((1, 3)) >= 6


def room(c, stones=()):
    """where the hero can stand (x halved): feet 8 dots wide, 3 rows; stones: the cracked ones that still lie there"""
    s = np.repeat(np.repeat(c, 4, 0), 4, 1); x = np.arange(0, W, 2); bad = s[:, np.clip(x - 4, 0, W - 1)] | s[:, x] | s[:, np.clip(x + 3, 0, W - 1)]; f = ~(bad | np.roll(bad, 2, 0))
    for bx, by in stones: f[by - BR:by + BR, (bx - BD) // 2 + 1:(bx + BD) // 2] = False
    return f
BD, BR = 22, 13                                                                        # how near one may come to a stone's middle: dots, rows
def doors(rooms, D):
    """rooms: the land with the sheet of rooms under it, for each age.  D: rooms.DOORS -> (x, y outside, x, y inside, which room): where one stands"""
    out = []
    for (kind, i), (ix, iy), k in D:
        x, y = (door_x(i) & ~1, HOUSES[i][1]) if kind == 'h' else (late_door(LATEHOUSES[i]), LATEHOUSES[i][1]) if kind == 'c' else MOUNDS[i]; q = [v for v in range(y - 2, y + 9) if all(f[v:v + 3, x // 2].all() for f in rooms)]; assert q, ('no room at the door', kind, i); out.append((x, q[0], ix, iy, k))
    return out
def ways(links, ages=15): return [((y, x // 2), (iy + H - 3, ix // 2), ages) for x, y, ix, iy, _ in links]
def tools(): return [((p[1], p[0] // 2), (q[1], q[0] // 2), 14) for p, q in OAKS] + [((p[1], p[0] // 2), (q[1], q[0] // 2), m) for p, q, m in ROPES]
from flood import many


def proof(c, inn, D, coat, drum, folk):
    """can the quest be broken?  Every step must be possible with what one has, and the next impossible without.  c, inn: solid cells of the land, and indoors"""
    both = [np.vstack([c[a], inn[a]]) for a in range(4)]; r1 = [room(q, BOULDERS) for q in both[:2]]; r2 = [room(q) for q in both[:2]]; home = (0, *START); links = doors(r1 + [room(q) for q in both[2:]], D); w_ = ways(links)
    A, Bb, Cc, Bt = many([(r1, home, False, w_), (r1, home, True, w_), (r2, home, True, w_), (r1, home, True, w_ + tools())]); bad = []
    def at(f, x, y, a, n=3): return bool(f[a][y - n:y + n + 1, x // 2 - n:x // 2 + n + 1].any())
    def say(what, got, want):
        if got != want: bad.append((what, got))
    ch = lambda f, i, n=5: at(f, CHESTS[i][0], CHESTS[i][1] + 4, CHESTS[i][2], n)
    say('first scrap', ch(A, 0), True); say('hourglass', at(A, *SPOTS[0], 0), True); say('vale lookout', at(A, TOWERS[0][0], TOWERS[0][1] + 3, 0), True); say('wood heart', ch(A, 3), True)
    for n, f, w in (('without the glass', A, False), ('with it', Bb, True)):
        say('blade ' + n, at(f, *SPOTS[1], 0), w); say('marsh lookout ' + n, at(f, TOWERS[2][0], TOWERS[2][1] + 3, 0), w); say('coat ' + n, at(f, coat[0], coat[1] + H + 4, 0, 5), w); say('through the old tunnel ' + n, bool(f[:, H + 72:H + 150, 96].any()), w)
    say('second scrap', ch(Bb, 1), True); say('marsh heart', ch(Bb, 4), True)
    for n, f, w in (('without the blade', Bb, False), ('without it, with oaks and ropes', Bt, False), ('with it', Cc, True)):
        say('third scrap ' + n, ch(f, 2), w); say('bell ' + n, at(f, *SPOTS[2], 0), w); say('moor lookout ' + n, at(f, TOWERS[1][0], TOWERS[1][1] + 3, 0), w); say('coast lookout ' + n, at(f, TOWERS[3][0], TOWERS[3][1] + 3, 0), w); say('the ear ' + n, bool(f[1][drum[1] + H - 14:drum[1] + H + 15, drum[0] // 2 - 8:drum[0] // 2 + 9].any()), w)
        for i, e in enumerate(EYES): say('eye %d ' % i + n, at(f, e[0], e[1] + 16, 1, 4), w)
        for i in (5, 6): say('heart %d ' % i + n, ch(f, i), w)
    for i, (x, y, ix, iy, k) in enumerate(links):
        for a in (0, 1): say('door %d, age %d' % (i, a), bool(Cc[a][y, x // 2] and Cc[a][iy + H - 3, ix // 2]), True)
    for a, k, x, y, _, w in folk:
        if a < 2: say('talk to %s' % w, at(Cc, k * 128 + x, y + H + 6, a, 4), True)
    for x, y, ix, iy, k in links:                                                       # nobody may be able to walk into a door by chance at the start
        say('start', abs(x - START[0]) < 6 and abs(y - START[1]) < 4, False)
    return bad, (A, Bb, Cc), links


def proof_later(c, inn, links, D2, folk, pages, X, hidden, marks):
    """the same for what comes after the hill sleeps, with all that one has then.  -> what is wrong, where one gets to, the doors of the Crown Age only, where one gets to with oaks and ropes"""
    r = [room(np.vstack([c[a], inn[a]])) for a in range(4)]; bad = []; links2 = doors(r[2:3], D2); w_ = ways(links) + ways(links2, 4); vs = [np.vstack([c[a], inn[a]]) for a in range(4)]
    for _, sheet, a, _, s, *_ in X:                                                    # and with all done that one age can do for the next
        k = slice(0, H // 4) if sheet < 6 else slice(H // 4, None); m = s != (c[a] if sheet < 6 else inn[a]); vs[a][k][m] = s[m]
    D, E, F_, V = many([(r[:3], (0, *START), True, w_), (r, (0, *START), True, w_), (r, (0, *START), True, w_ + tools()), ([room(q) for q in vs], (0, *START), True, w_ + tools())])
    at = lambda f, a, x, y, n=3: bool(f[a][y - n:y + n + 1, x // 2 - n:x // 2 + n + 1].any())
    for f, a, x, y, what in [(D, 2, *CASTLE, 'castle'), (D, 2, *MINE, 'mine'), (E, 3, *HAND, 'hand'), (E, 0, EYES[0][0], EYES[0][1] + 14, 'closed eye'), (E, 0, *BROW, 'brow')]:
        if not at(f, a, x, y + 3): bad.append(what)
    for a in OUTFOLK:
        for x, y, _, w in OUTFOLK[a]:
            if not at(E, a, x, y + 6, 4): bad.append(w)
        for t in TOWERS:
            if not at(E, a, t[0], t[1] + 3): bad.append(('lookout', a, t))
    for t in TOWERS:
        for a in range(4):
            if not (r[a][t[1] + 8, t[0] // 2] and at(E, a, t[0] + 22, t[1] + 6)): bad.append(('bird', a, t))
    for a, k, x, y, _, w in folk:
        if a > 1 and not at(E, a, k * 128 + x, y + H + 6, 4): bad.append(('talk to', w, a))
    for i, (x, y, s, n) in enumerate(pages):
        a, y = (s, y) if s < 2 else (s - 2, y) if s < 6 else (s - 9, y + H)
        if not at(F_, a, x, y + 4) or at(E, a, x, y + 4) != (i >= len(PAGES)): bad.append(('page', n, at(F_, a, x, y + 4), at(E, a, x, y + 4)))
    for i, (p, q) in enumerate(OAKS):
        if not at(E, 0, *p): bad.append(('soft earth', i))
    if not at(E, 0, *SPRING, 13): bad.append('the spring')
    for a in (1, 2, 3):
        if not at(E, a, late_door(LATEHOUSES[4]), LATEHOUSES[4][1] + 4): bad.append(('the shut house', a))
        if not at(V, a, late_door(LATEHOUSES[4]), LATEHOUSES[4][1] + 4): bad.append(('the open house', a))
    for x, y, s, n in hidden:                                                           # a brooch in the pond, a tin behind the wall
        a, y = (s - 2, y) if s < 6 else (s - 9, y + H)
        if at(F_, a, x, y, 13) or not at(V, a, x, y + 4): bad.append(('hidden', n, at(F_, a, x, y, 13), at(V, a, x, y + 4)))
    for x, y, k in marks:
        for a in (2, 3):
            if not at(E, a, x, y + H): bad.append(('mark', k, a))
    lost = sum(int((F_[a] & room(vs[a]) & ~V[a]).sum()) for a in range(4))
    if lost: bad.append(('cut off by it', lost))
    return bad, E, links2, F_, V


def prove():
    """py tools/paint.py proof: from what was painted last, without painting it again"""
    import rooms as I_; c = np.load('build/land.npz')['sol']; z = np.load('build/indoors.npz'); inn, ic = z['img'], z['sol']; e = np.load('build/extra.npz'); X = [(k.split('_')[0], int(k.split('_')[2]), {4: 2, 5: 3, 11: 2, 12: 3}.get(int(k.split('_')[2]), 1), None, e[k.replace('_0_', '_1_')]) for k in e.files if '_0_' in k]
    bad, (A, Bb, Cc), links = proof(c, ic, I_.DOORS, I_.COAT, I_.DRUM, I_.FOLK); bad2, E, links2, F_, V = proof_later(c, ic, links, I_.DOORS2, I_.FOLK, PAGES + I_.PAGES, X, [BROOCH, I_.TIN], I_.MARKS); bad += bad2
    np.savez_compressed('build/indoors.npz', img=inn, sol=ic, doors=np.array(links), doors2=np.array(links2)); np.savez_compressed('build/walk.npz', a=A, b=Bb, c=Cc, e=E, f=F_, v=V); s = str(bad or 'the quest holds'); open('build/proof.txt', 'w').write(s + '\n'); print('proof: ' + s); return c, E


if __name__ == '__main__' and sys.argv[1:] == ['proof']: prove()
elif __name__ == '__main__':
    import time; t = time.time(); I4, S4, X4 = paint(); c = np.array([cells(s) for s in S4])
    np.savez_compressed('build/land.npz', far=np.array([from_afar(a, I4[a]) for a in range(4)]), img=np.array(I4), sol=c); print('painted, %.0f s' % (time.time() - t))
    for a in range(4): Image.fromarray(PAL[a & 1][I4[a]]).resize((W, H * 3 // 2), 0).save('build/land%d.png' % a)
    import rooms as I_; inn, ic = I_.paint_in(); X = [(n, sh, a, i, cells(s), None) for n, sh, a, i, s in X4] + I_.lit(inn, ic); np.savez_compressed('build/extra.npz', **{'%s_%d_%d' % (n, k, sh): v for n, sh, a, i, s, u in X for k, v in enumerate((i, s, u)) if v is not None}); np.savez_compressed('build/indoors.npz', img=inn, sol=ic)
    c, E = prove(); print('of the land one can stand on: ' + ', '.join('%s %.0f%%' % (n, 100 * E[a][:H].mean()) for a, n in enumerate(('green', 'grey', 'crown', 'gone'))))
    for a in range(4):
        v = PAL[a & 1][I4[a]].copy(); v[np.repeat(~E[a][:H] & room(c[a]), 2, 1)] //= 2; Image.fromarray(v).resize((W // 2, H * 3 // 4), Image.LANCZOS).save('build/v%d.png' % a)
