"""Paints what is indoors: a sheet of 2048 x 256 dots for each of the four ages, and what is solid on it.
The top 64 rows hold the houses' rooms, 128 dots each (56 rows show); under them, rows 72 to 239, lie the caves, which scroll.   py tools/rooms.py -> build/in0.png, in1.png"""
import numpy as np, math, random
import paint as P
from paint import G, Y, B, R, W, PAL
IH = 256; I = [np.full((IH, W), B, np.uint8) for _ in (0, 1)]; S = [np.ones((IH, W), bool) for _ in (0, 1)]; LATE = False       # (as in paint.py: 0, 1 are manners; LATE: they are the Crown Age and the Gone)
yy, xx, CHK, QTR = P.yy[:IH], P.xx[:IH], P.CHK[:IH], P.QTR[:IH]; wob, fine = P.wob[:IH], P.fine[:IH]
NH = len(P.HOUSES); HERMIT = NH; CY, CH = 72, 168                                          # caves: first row, how many
#        x, width, its floor's lines, how wide
CAVES = [(0, 384, [[(60, 240), (60, 190), (96, 160), (70, 120), (120, 104), (192, 112), (262, 100), (322, 122), (296, 170), (330, 200), (330, 240)], [(96, 160), (160, 178), (206, 160)]], 15),
         (384, 256, [[(448, 240), (448, 196), (500, 176), (470, 130), (430, 112)], [(500, 176), (560, 176), (596, 150), (590, 110)], [(560, 176), (600, 212)]], 17),
         (640, 640, [[(690, 240), (690, 190), (740, 160), (720, 112), (800, 100), (860, 140), (840, 196), (910, 214), (960, 180), (950, 122), (1020, 100), (1080, 132), (1060, 190), (1120, 212), (1180, 180), (1170, 130), (1230, 150), (1230, 240)], [(860, 140), (900, 110)], [(1080, 132), (1120, 110)]], 14),
         (1280, 256, [[(1330, 240), (1330, 200)] + [(1408 + (96 - i * 5.2) * math.cos(2.55 + i * .55), 150 + (62 - i * 3.3) * math.sin(2.55 + i * .55)) for i in range(15)]], 11)]
DRUM = (1408, 146);  RUBBLE = (192, 112); POOL = (548, 176); COAT = (590, 112)
#        which mound, or house; where one stands inside; which room
DOORS = [(('h', i), (i * 128 + 64, 50), i) for i in range(NH)] + [(('m', 0), (NH * 128 + 64, 50), NH), (('m', 1), (60, 232), NH + 1), (('m', 2), (330, 232), NH + 1), (('m', 3), (448, 232), NH + 2), (('m', 4), (690, 232), NH + 3), (('m', 5), (1230, 232), NH + 3), (('m', 6), (1330, 232), NH + 4)]
ROOMS = [(i * 128, 0, i * 128, 0) for i in range(NH + 1)] + [(x, CY, x + w - 128, CY + CH - 56) for x, w, _, _ in CAVES] + [(i * 128, 0, i * 128, 0) for i in range(NH + 1, NH + 4)]
DOORS2 = [(('c', i), ((NH + 1 + i) * 128 + 64, 50), NH + 5 + i) for i in range(3)]         # houses that only the Crown Age has
def layout(k): return k if k in (0, HERMIT) else 1 + (k * 4 + 2) % 11 if k < NH else (4, 10, 6)[k - HERMIT - 1]      # in the later ages a room is furnished as another was
PAGES = [(160, 180, 11, 6), (602, 212, 12, 7), (846, 192, 12, 8), (2 * 128 + 64, 34, 12, 9)]
# who is at home:  age, room, x and y in it, drawing (0 old, 1 woman, 2 man, 3 child, 4 hooded, 255 nothing to draw), what they say or do
FOLK = [(0, 0, 32, 30, 255, 'bed'), (0, 1, 40, 28, 1, 'baker'), (0, 2, 84, 28, 0, 'elder'), (0, 3, 44, 36, 3, 'child'), (0, 4, 84, 30, 1, 'honey'), (0, 5, 42, 30, 2, 'farmer'), (0, 6, 84, 30, 0, 'digger'), (0, 7, 44, 32, 1, 'weaver'),
        (0, 8, 86, 32, 2, 'fisher'), (0, 9, 42, 30, 0, 'eyes'), (0, 10, 84, 32, 2, 'shepherd'), (0, 11, 44, 30, 1, 'ear'), (0, 12, 84, 30, 4, 'hermit'), (1, 3, 44, 36, 0, 'child2'), (1, 4, 84, 30, 4, 'honey2'), (1, 9, 42, 30, 4, 'map2'), (1, 10, 84, 32, 4, 'eyes2')]
_at = {k: (x, y) for a, k, x, y, _, _ in FOLK if a == 0}
FOLK += [(a, k, *_at[layout(k)], art, w) for a, k, art, w in [(2, 0, 255, 'bed'), (3, 0, 255, 'bed'), (2, 1, 1, 'baker4'), (2, 2, 0, 'elder4'), (2, 4, 1, 'honey'), (2, 5, 2, 'farmer4'), (2, 7, 1, 'weaver4'), (2, 8, 2, 'fisher4'), (2, 9, 4, 'monk'), (2, 10, 2, 'shepherd4'), (2, 11, 1, 'widow'), (2, 12, 4, 'hermit4'),
         (2, 13, 1, 'inn'), (2, 14, 2, 'smith'), (2, 15, 0, 'scribe'), (3, 1, 3, 'child5'), (3, 4, 4, 'honey'), (3, 6, 0, 'digger5'), (3, 8, 2, 'fisher5'), (3, 11, 1, 'widow5'), (3, 12, 4, 'hermit5')]]


def put(a, x, y, c):
    if 0 <= x < W and 0 <= y < IH: I[a][int(y), int(x)] = c
def rect(a, x0, y0, x1, y1, c, edge=B, other=None):
    s = (slice(y0, y1), slice(x0, x1)); I[a][s] = c
    if other is not None: I[a][s] = np.where(CHK[s], other, c)
    if edge is not None: I[a][y0, x0:x1] = I[a][y1 - 1, x0:x1] = edge; I[a][y0:y1, x0] = I[a][y0:y1, x1 - 1] = edge
def solid(a, x0, y0, x1, y1, v=True): S[a][y0:y1, x0:x1] = v
F0 = lambda a: Y if a == 0 else 0
def table(a, x, y, k=0):
    if a: rect(a, x - 9, y - 4, x + 5, y, R); put(a, x + 7, y, B); put(a, x + 8, y - 1, B); solid(a, x - 10, y - 4, x + 6, y); return
    rect(a, x - 12, y - 9, x + 12, y - 3, R); rect(a, x - 11, y - 3, x - 8, y + 1, R); rect(a, x + 8, y - 3, x + 11, y + 1, R)
    for i in range(3): rect(a, x - 9 + i * 7, y - 8, x - 5 + i * 7, y - 5, (Y, G, Y)[(i + k) % 3])
    solid(a, x - 12, y - 6, x + 12, y)
def bed(a, x, y):
    if a: rect(a, x - 8, y - 6, x + 8, y, R, B, 0); solid(a, x - 8, y - 6, x + 8, y); return
    rect(a, x - 8, y - 17, x + 8, y, G); rect(a, x - 6, y - 16, x + 6, y - 11, Y); rect(a, x - 8, y - 10, x + 8, y, R); I[a][y - 8, x - 7:x + 7] = Y; solid(a, x - 8, y - 14, x + 8, y)
def shelf(a, x, y, k):
    r = random.Random(k); rect(a, x - 10, y - 15, x + 10, y, F0(a) if a else R)
    for j in (0, 1):
        for i in range(-8, 8):
            if a == 0 or r.random() < .25: c = r.choice((Y, G, Y, B) if a == 0 else (R, B)); I[a][y - 13 + j * 6:y - 9 + j * 6, x + i] = c
        I[a][y - 9 + j * 6, x - 9:x + 9] = B
    solid(a, x - 10, y - 10, x + 10, y)
def hearth(a, x, y):
    rect(a, x - 11, y - 16, x + 11, y, R if a == 0 else 0, B, Y if a == 0 else R); rect(a, x - 6, y - 9, x + 6, y, B)
    if a == 0:
        for d, h in ((-3, 3), (-2, 5), (-1, 4), (0, 7), (1, 5), (2, 6), (3, 3)): I[a][y - 1 - h:y - 1, x + d] = R; I[a][y - 1 - h // 2:y - 1, x + d] = Y
    solid(a, x - 11, y - 10, x + 11, y)
def barrel(a, x, y):
    if a and (x // 8) % 2: return
    rect(a, x - 5, y - 9, x + 5, y, R if a == 0 else 0); I[a][y - 7, x - 4:x + 4] = Y if a == 0 else R; I[a][y - 3, x - 4:x + 4] = Y if a == 0 else R; put(a, x - 5, y - 9, F0(a)); put(a, x + 4, y - 9, F0(a)); solid(a, x - 5, y - 5, x + 5, y)
def rubble(a, x, y, k, w=8):
    r = random.Random(k)
    for _ in range(w):
        u, v, q = x + r.randint(-w, w), y + r.randint(-w // 2, 0), r.randint(2, 3); rect(a, u - q, v - q, u + q + 1, v + 1, F0(a) if r.random() < .6 else R)
    solid(a, x - w, y - w // 2, x + w, y + 1)
def rug(a, x, y, w, h, k):
    for v in range(-h, h + 1):
        for u in range(-w, w + 1):
            d = (u / w) ** 2 + (v / h) ** 2 if k % 2 else max(abs(u) / w, abs(v) / h) ** 2
            if d > 1 or (a and (P.fine[y + v, x + u] > .05)): continue
            put(a, x + u, y + v, B if d > .82 else R if a else (G if d > .55 or (u + v * 2 + k) % 6 < 2 else R))


def house_room(k):
    x0 = k * 128; pk = layout(k) if LATE else k; w = (112, 100, 116, 96, 108, 100, 104, 96, 108, 96, 100, 104, 92)[pk]; l, r = x0 + 64 - w // 2, x0 + 64 + w // 2; r_ = r; den = k == HERMIT
    for a in (0, 1) if k <= HERMIT else (0,):
        sl = (slice(15, 52), slice(l, r)); f = np.full((37, r - l), F0(a), np.uint8); v = np.arange(15, 52)[:, None]; u = np.arange(l, r)[None]
        if den: f[(fine[sl] > .16) & CHK[sl]] = R; f[fine[sl] < -.33] = B
        else: f[(v % 6 == 2) & (u % 3 > 0)] = R; f[(v % 6 != 2) & ((u + (v // 6 * 17)) % 31 == 0)] = R
        if a: f[(np.abs(P.noise(17, 11, 90 + k)[sl] - .5) < .03)] = B; f[QTR[sl] & (P.big[sl] > .5)] = R
        I[a][sl] = f; S[a][sl] = False
        for x in range(l, r):                                                           # the back wall
            top = 2 + (int(6 * abs(math.sin(x * .21 + k)) + (x * 7 % 3)) if a else 0) + (int(2 * math.sin(x * .3)) if den else 0)
            for y in range(max(0, top), 15):
                beam = (x - l) % 19 in (0, 1) and not den; I[a][y, x] = B if y in (top, 14) or beam else (R if y > 11 else (Y if (x + y) & 1 else R) if a == 0 else (0 if (x + y) & 1 else R)) if not den else (R if (x + y * 2 + int(wob[y, x] * 20)) % 5 < 2 else F0(a))
        for x in (l, l + 1, r - 2, r - 1): I[a][15:52, x] = B
        S[a][15:52, l:l + 3] = True; S[a][15:52, r - 3:r] = True; S[a][:17] |= (xx[:17] >= x0) & (xx[:17] < x0 + 128)
        I[a][52:56, x0 + 57:x0 + 71] = F0(a); I[a][54:56, x0 + 57:x0 + 71] = np.where(CHK[54:56, x0 + 57:x0 + 71], G if a == 0 else R, F0(a))   # the way out
        if not den: rug(a, x0 + 64, 33, 15 + k % 3 * 2, 7, k)
        L, M = l + 14, r - 15
        for q in ((0,), (1,)) if a == 0 and not den else ():                              # windows
            wx = x0 + (50 if q[0] == 0 else 72); rect(a, wx, 4, wx + 8, 11, G); I[a][7, wx:wx + 8] = B
        if LATE and a == 0 and not den:                                                 # the king's colours
            for i in range(10):
                h = 12 - abs(i * 2 - 9) // 3; I[a][3:h, x0 + 59 + i] = R if i // 2 % 2 else Y; I[a][h, x0 + 59 + i] = B
        n = x0
        plan = {0: ((bed, n + 20, 32), (shelf, n + 100, 17, 1), (table, n + 98, 40)), 1: ((hearth, n + 96, 17), (table, n + 40, 40, 1), (barrel, n + 102, 46), (barrel, n + 92, 48)), 2: ((shelf, n + 24, 17, 2), (shelf, n + 104, 17, 3), (table, n + 30, 40, 2), (hearth, n + 84, 17)),
                3: ((bed, n + 92, 33), (bed, n + 28, 33), (barrel, n + 98, 47)), 4: ((shelf, n + 30, 17, 4), (barrel, n + 24, 40), (barrel, n + 34, 44), (barrel, n + 24, 48), (hearth, n + 98, 17)), 5: ((hearth, n + 30, 17), (table, n + 94, 38), (barrel, n + 24, 47)), 6: ((bed, n + 28, 33), (shelf, n + 100, 17, 6), (barrel, n + 104, 46)),
                7: ((bed, n + 98, 33), (shelf, n + 30, 17, 7), (rubble if a else table, n + 92, 47, 7)), 8: ((shelf, n + 30, 17, 8), (table, n + 32, 42, 1), (hearth, n + 98, 17)), 9: ((bed, n + 98, 33), (hearth, n + 84, 17), (barrel, n + 28, 47)), 10: ((hearth, n + 32, 17), (barrel, n + 28, 44), (bed, n + 104, 33)), 11: ((shelf, n + 96, 17, 9), (table, n + 94, 41, 2), (hearth, n + 28, 17)),
                12: ((barrel, n + 32, 26), (rubble, n + 34, 44, 5), (hearth, n + 64, 17))}[pk]
        for f_, *z in plan: f_(a, *z)
        if a and k % 2 == 0: rubble(a, x0 + 88, 46, 30 + k, 7)
        if a and LATE:                                                                  # what grows where nobody sweeps
            q = random.Random(k + 60)
            for _ in range(16):
                u, v = q.randint(l + 6, r_ - 8), q.randint(20, 49)
                for t in range(-3, 4): put(a, u + t, v - abs(t) // 2 - q.randint(0, 2), B if t % 2 else R)


def dist(ls):
    o = np.full((IH, W), 200, np.float32)
    for l in ls:
        for (ax, ay), (bx, by) in zip(l, l[1:]): qx, qy = bx - ax, (by - ay) * 1.5; px, py = xx - ax, (yy - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); o = np.minimum(o, np.hypot(px - t * qx, py - t * qy))
    return o
def cave(n):
    x0, w, ls, rad = CAVES[n]; ear = n == 3; sl = (slice(CY, CY + CH), slice(x0, x0 + w)); d = dist(ls); inn = (xx >= x0 + 3) & (xx < x0 + w - 3) & (yy >= CY + 14) & (yy < CY + CH)
    for a in (0, 1):
        o = (d + (wob * 3 if ear else wob * 13 + fine * 5) + (0 if a == 0 or ear else fine * 3) < rad) & inn; face = np.zeros_like(o); up = np.zeros((IH, W), np.int16); run = np.full(W, 99)
        for y in range(IH - 1, -1, -1): run = np.where(o[y], 0, run + 1); up[y] = run                           # rows above the floor
        face = ~o & (up <= 11); J = np.full((IH, W), B, np.uint8); J[(P.noise(11, 7, 33)[:IH] > .72) & QTR] = R
        J[face] = R if ear or a else Y; J[face & CHK & (up > 6)] = B; J[face & CHK & (up <= 6) & (fine > .1)] = Y if ear and a == 0 else R
        if not ear: J[face & ((np.sin(xx * .9 + wob * 12) > .8))] = B
        J[face & (up == 1)] = B; J[face & (up == 11)] = B
        f = F0(a); J[o] = f; J[o & (fine > .12) & CHK] = R; J[o & QTR & (wob > .1)] = R
        if ear: J[o & (np.sin(d * .9) > .5) & CHK] = R; J[o & (np.abs(d - rad + 3) < 1)] = R
        else:
            peb = np.random.RandomState(n + 5).rand(IH, W) < .006; J[o & peb] = B; J[o & np.roll(peb, 1, 1)] = B
        J[o & (np.roll(~o, 1, 1) | np.roll(~o, -1, 1) | np.roll(~o, -1, 0))] = B
        I[a][sl] = J[sl]; S[a][sl] = ~o[sl]
def cave_things():
    x, y = RUBBLE
    for i, (u, v) in enumerate(() if LATE else ((-9, -12), (4, -13), (12, -6), (-14, -4), (0, -5), (-6, 3), (9, 4), (-1, 12), (12, 13), (-12, 12))):         # the roof has come down, in the Green Age
        rect(0, x + u - 6, y + v - 5, x + u + 6, y + v + 4, Y, B); s = (slice(y + v - 1, y + v + 3), slice(x + u - 1, x + u + 5)); I[0][s] = np.where(CHK[s], R, Y)
    if not LATE: solid(0, x - 18, y - 28, x + 18, y + 30)
    for a, u in [(a, u) for a in ((0, 1) if LATE else (1,)) for u in (-26, 22)]: rect(a, x + u, y - 14, x + u + 4, y + 9, R, B); solid(a, x + u, y + 4, x + u + 4, y + 9)                                      # ... and been propped since
    m = np.hypot((xx - POOL[0]) / 26, (yy - POOL[1]) / 30) + wob * .2
    for a in (0, 1):
        o = ~S[a] & (m < 1)
        if a == 0: I[0][o] = B; I[0][o & (np.sin(yy * 1.3 + xx * .2) > .85)] = G; S[0] |= m < .92
        else: I[1][o & CHK] = R; I[1][o & (np.abs(P.noise(12, 8, 71)[:IH] - .5) < .05)] = B
        for cx, cy in ((900, 112), (1120, 112), (210, 160)):                             # still water that both ages have
            q = np.hypot((xx - cx) / 15, (yy - cy) / 8) < 1; e = np.hypot((xx - cx) / 17, (yy - cy) / 10) < 1; I[a][e & ~S[a]] = B; I[a][q & ~S[a]] = B if a == 0 else Y; I[a][q & ~S[a] & (yy % 4 == 0) & (np.sin(xx * .4 + yy) > .2)] = G if a == 0 else 0; S[a] |= q
        x, y = DRUM; q = np.hypot((xx - x) / 13, (yy - y) / 9); I[a][q < 1.15] = B; I[a][q < 1] = R; I[a][(q < .85) & CHK] = Y; I[a][q < .45] = Y if a == 0 else 0; I[a][q < .2] = B; S[a] |= q < .9
def bottoms():
    for a in (0, 1): S[a][52:72] = True; S[a][236:] = True; S[a][:, :3] = True; S[a][:, -3:] = True


def paint_in():
    """-> the four ages' sheets, and their solid cells"""
    global LATE
    out, so = [], []
    for LATE in (False, True):
        if LATE: I[:] = [np.full((IH, W), B, np.uint8) for _ in (0, 1)]; S[:] = [np.ones((IH, W), bool) for _ in (0, 1)]
        for k in range(NH + 4 if LATE else NH + 1): house_room(k)
        for n in range(len(CAVES)): cave(n)
        cave_things(); bottoms()
        for a, k, x, y, art, _ in FOLK:
            if art < 255 and a // 2 == LATE: solid(a & 1, k * 128 + x - 4, y - 3, k * 128 + x + 4, y + 1)
        out += list(I); so += [s.reshape(IH // 4, 4, W // 4, 4).sum((1, 3)) >= 6 for s in S]
    return np.array(out), np.array(so)


# ---------------------------------------------------------------- paint that shows only by lamplight, on the walls of the dark caves; and a wall that is not one
#        where one stands before it (x, a row of the floor), what is painted; one of them is another in the Gone Age, and opens
MARKS = [(192, 114, 'spring'), (518, 178, 'bees'), (903, 214, 'hand'), (1402, 104, 'eyes')]
NICHE = (903, 164); TIN = (903, 163, 12, 6)
ART = dict(spring="""
...######.................
..#......#...#....#....#..
.#..##....#.#.#..#.#..#.#.
.#.#......##...##...##....
.#........#...............
..#......#....#......#....
...######....###....###...
..............#..#...#..#.
.............###.....#.##.
..#....#....#.......#.....
.#.#..#.#..#.#..#..#.#..#.
#...##...##...##..#...##..""", bees="""
......####......#....#....
.....######....#.#..#.#...
....########....#....#....
...##########.....#.......
..############...#.#..#...
...#........#.....#..#.#..
...#..####..#.........#...
...#.##..#..#...#.........
...#.##..#..#..#.#...#....
...#.##..#..#...#...#.#...
...#.##..#..#........#....
...###...####.............""", hand="""
.......#..#..#............
......##.##.##..#.........
......##.##.##.##.........
......##.##.##.##.........
......##.##.##.##.........
..##..###########.........
..###.###########.........
...##############.........
....#############.........
.....###########..........
......#########...........
.......#######............""", glass="""
...#..#..#.......########.
..##.##.##..#.....#....#..
..##.##.##.##......#..#...
..##.##.##.##.......##....
..##.##.##.##.......##....
#..##########......#..#...
##.##########.....#.##.#..
.############....#.####.#.
..###########....########.
...#########..............
....#######...............
.....#####................""", eyes="""
..........................
.#.......#......#.......#.
..#.....#........#.....#..
...#####..........#####...
.#...#...#......#...#...#.
..........................
.........................
.......#..........#.......
.......##........##.......
.........########.........
..........................
...........#..............""")
def lit(sheets, so):
    """-> what the later ages' caves are with a lamp, and with the wall open: (which, sheet, age, picture, what is solid, what it may lie over)"""
    out = []; under = None
    for a in (2, 3):
        for i, (x, y, k) in enumerate(MARKS):
            if k == 'hand' and a == 2: k = 'glass'
            I_ = sheets[a].copy(); top = y; row = so[a][:, x // 4]
            while not row[top // 4]: top -= 1
            for v, l in enumerate(ART[k].strip().split('\n')):
                for u, c in enumerate(l):
                    X, V = x - 13 + u, top - 24 + v
                    if c == '#': I_[V, X] = G if a == 2 else Y
            out.append(('mark%d' % i, 9 + a, a, I_, so[a], None))
            if k == 'hand': under = I_
    J = sheets[3].copy(); s = np.repeat(np.repeat(so[3], 4, 0), 4, 1); x, y = NICHE; o = (np.hypot((xx - x) / 19, (yy - y) / 10) + wob * .3 < 1) | (abs(xx - x) < 7 + wob * 3) & (yy >= y) & (yy < MARKS[2][1]); up = np.zeros((IH, W), np.int16); run = np.full(W, 99); o |= ~s
    for v in range(IH - 1, -1, -1): run = np.where(o[v], 0, run + 1); up[v] = run
    n = (abs(xx - x) < 26) & (yy > y - 26) & (yy < MARKS[2][1]) & s; f = n & ~o & (up <= 11); J[n & ~o & (yy < y + 14)] = B; J[f & (yy < y + 14)] = R; J[f & (yy < y + 14) & CHK & (up > 6)] = B; J[f & (yy < y + 14) & ((up == 1) | (up == 11))] = B; m = n & o; J[m] = 0; J[m & QTR] = R; J[m & (fine > .12) & CHK] = R; J[m & (np.roll(~o, 1, 1) | np.roll(~o, -1, 1))] = B
    cx = abs(xx - x) < 6; t = s & ~(m | (cx & (yy >= y) & (yy < MARKS[2][1]))); out.append(('niche', 12, 3, J, t.reshape(IH // 4, 4, W // 4, 4).sum((1, 3)) >= 6, under)); return out


if __name__ == '__main__':
    from PIL import Image; i, c = paint_in()
    for a in range(4): v = PAL[a & 1][i[a]]; Image.fromarray(np.vstack([np.hstack([v[:56, k * 128:k * 128 + 128] for k in range(j, j + 5)]) if j < 10 else np.hstack([v[:56, 1280:1920]]) for j in (0, 5, 10)])).resize((1280, 504), 0).save('build/in%d.png' % a); Image.fromarray(v[72:240, :1536]).resize((1536, 252), 0).save('build/cave%d.png' % a)
